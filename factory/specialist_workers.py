"""Dedicated deterministic specialist workers for ROBLOX CHALLENGE PH.

These workers create evidence-backed planning/QA artifacts. They do not claim
external trend access, edit source code, synthesize audio, or publish content.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import wave
import html
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
from pathlib import Path
from typing import Any, Callable

from .preflight import validate_task_graph, preflight_manifest
from .worker_contract import WORKSTATION_CONTRACT_VERSION
from .production_baseline import run_production_baseline_guard


def _write(folder: Path, name: str, payload: dict[str, Any]) -> list[str]:
    target = folder / "specialist_reports" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(target.suffix + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(target)
    return [target.relative_to(folder).as_posix()]


def _result(worker_id: str, status: str, outputs: list[str], evidence: list[str],
            details: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "contract_version": WORKSTATION_CONTRACT_VERSION,
        "worker_id": worker_id,
        "status": status,
        "outputs": outputs,
        "evidence": evidence,
        "details": details or {},
    }


def run_executive_producer(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Create a single source-of-truth execution brief from the locked manifest."""
    tasks = manifest.get("tasks", [])
    ids = [task.get("id") for task in tasks if isinstance(task, dict)]
    duplicates = sorted({item for item in ids if ids.count(item) > 1})
    if duplicates:
        raise ValueError("Duplicate task IDs: " + ", ".join(duplicates))
    plan = {
        "episode_id": manifest.get("episode_id"),
        "title": manifest.get("title"),
        "master_plan_id": manifest.get("content_direction", {}).get("master_plan_id"),
        "creative_promise": manifest.get("creative_promise", "Deliver a clear, original, family-friendly animated challenge."),
        "quality_bar": [
            "Distinct story premise and visual identity; do not reuse prior episode scene order as a template.",
            "Readable, physically motivated character motion with anticipation, contact and recovery.",
            "Clear English narration, synchronized captions, balanced original/cleared music and effects.",
            "Vertical 9:16 composition, safe margins, no watermark, no missing or frozen scenes.",
            "Full technical QA and creator playback review before any release.",
        ],
        "task_order": ids,
        "dependencies": {task.get("id"): list(task.get("depends_on", [])) for task in tasks if isinstance(task, dict)},
        "release_state": "DRAFT_ONLY",
        "published": False,
    }
    return _write(folder, "executive_production_plan.json", plan)


def _fetch_official_research_sources() -> list[dict[str, Any]]:
    """Fetch dated Roblox staff announcements from the official Developer Forum RSS feed."""
    feed_url = "https://devforum.roblox.com/c/updates/45.rss"
    request = urllib.request.Request(
        feed_url,
        headers={"User-Agent": "ROBLOX-CHALLENGE-PH-Research/1.0", "Accept": "application/rss+xml, application/xml, text/xml"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        raw = response.read(2_000_000)
    root = ET.fromstring(raw)
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=365)
    verified: list[dict[str, Any]] = []
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        published_raw = (item.findtext("pubDate") or "").strip()
        description = (item.findtext("description") or "").strip()
        parsed_url = urlparse(link)
        if not title or parsed_url.scheme != "https" or parsed_url.hostname != "devforum.roblox.com":
            continue
        try:
            published = parsedate_to_datetime(published_raw)
            if published.tzinfo is None:
                published = published.replace(tzinfo=timezone.utc)
            published = published.astimezone(timezone.utc)
        except (TypeError, ValueError, OverflowError):
            continue
        if published < cutoff or published > now + timedelta(days=1):
            continue
        clean_description = html.unescape(re.sub(r"<[^>]+>", " ", description))
        clean_description = re.sub(r"\\s+", " ", clean_description).strip()[:500]
        digest = hashlib.sha256(
            f"{title}\\n{link}\\n{published.isoformat()}\\n{clean_description}".encode("utf-8")
        ).hexdigest()
        verified.append({
            "title": title,
            "url": link,
            "published_at": published.isoformat(),
            "publisher": "Roblox Developer Forum — Updates",
            "source_type": "official_staff_updates_rss",
            "feed_url": feed_url,
            "excerpt": clean_description or None,
            "evidence_status": "VERIFIED_OFFICIAL_FEED_ITEM",
            "sha256": digest,
        })
    verified.sort(key=lambda item: item["published_at"], reverse=True)
    return verified[:20]


def _story_originality_audit(folder: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Compare candidate story metadata with approved prior episodes; never claim global uniqueness."""
    story_path = folder / "story" / "story.json"
    if not story_path.is_file():
        return {"status": "BLOCKED_STORY_MISSING", "comparisons": [], "human_review_required": True}
    story = json.loads(story_path.read_text(encoding="utf-8"))
    reference_path = Path(__file__).resolve().parents[1] / "data" / "approved_episode_story_references.json"
    if not reference_path.is_file():
        return {"status": "BLOCKED_REFERENCE_SET_MISSING", "comparisons": [], "human_review_required": True}
    reference_data = json.loads(reference_path.read_text(encoding="utf-8"))
    references = reference_data.get("approved_episode_story_references", [])
    if not references:
        return {"status": "BLOCKED_REFERENCE_SET_EMPTY", "comparisons": [], "human_review_required": True}

    stop = {"the", "a", "an", "and", "or", "to", "of", "in", "on", "with", "is", "by", "as", "our", "one", "must", "new"}
    def tokens(value: str) -> set[str]:
        return {word for word in re.findall(r"[a-z0-9]+", value.lower()) if len(word) > 2 and word not in stop}
    candidate_beats = story.get("scene_beats", [])
    candidate_text = " ".join([
        str(story.get("title", "")), str(story.get("premise", "")), str(story.get("ending", "")),
        *(str(beat.get("visual", "")) + " " + str(beat.get("action", "")) for beat in candidate_beats if isinstance(beat, dict)),
    ])
    candidate_tokens = tokens(candidate_text)
    candidate_activities = [str(beat.get("activity", "")) for beat in candidate_beats if isinstance(beat, dict)]
    comparisons = []
    flagged = []
    for reference in references:
        reference_text = " ".join(str(reference.get(key, "")) for key in ("title", "premise", "ending"))
        reference_tokens = tokens(reference_text)
        union = candidate_tokens | reference_tokens
        lexical = len(candidate_tokens & reference_tokens) / len(union) if union else 0.0
        reference_activities = [str(value) for value in reference.get("activities", [])]
        activity_union = set(candidate_activities) | set(reference_activities)
        activity_overlap = len(set(candidate_activities) & set(reference_activities)) / len(activity_union) if activity_union else 0.0
        same_theme = story.get("world_theme") == reference.get("world_theme")
        potential_duplicate = lexical >= 0.68 or (same_theme and (lexical >= 0.42 or activity_overlap >= 0.75))
        comparison = {
            "reference_episode": reference.get("episode"),
            "reference_title": reference.get("title"),
            "same_world_theme": same_theme,
            "lexical_jaccard": round(lexical, 3),
            "activity_jaccard": round(activity_overlap, 3),
            "potential_duplicate": potential_duplicate,
        }
        comparisons.append(comparison)
        if potential_duplicate:
            flagged.append(reference.get("episode"))
    return {
        "status": "POTENTIAL_DUPLICATE_REQUIRES_REVISION" if flagged else "DISTINCT_FROM_APPROVED_STORY_REFERENCES_REQUIRES_HUMAN_REVIEW",
        "candidate_title": story.get("title"),
        "candidate_world_theme": story.get("world_theme"),
        "candidate_activities": candidate_activities,
        "comparisons": comparisons,
        "flagged_references": flagged,
        "reference_set": "data/approved_episode_story_references.json",
        "human_review_required": True,
        "limitation": "Metadata screening only; it cannot prove global originality or replace human semantic review of story, visuals, hero, course, camera and audio.",
    }


def _load_trend_watchlist() -> dict[str, Any]:
    """Load a dated official Roblox trend baseline; never treat it as live view counts."""
    path = Path(__file__).resolve().parents[1] / "data" / "roblox_2027_trend_watchlist.json"
    if not path.is_file():
        return {"status": "UNAVAILABLE", "signals": [], "limitation": "Trend watchlist file is missing."}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"status": "UNAVAILABLE", "signals": [], "limitation": f"Trend watchlist could not be read: {type(exc).__name__}"}
    source = data.get("source", {})
    if (source.get("publisher") != "Roblox" or source.get("published_at") != "2026-12-15"
            or source.get("url") != "https://corp.roblox.com/newsroom/2026/12/2026-roblox-replay"):
        return {"status": "UNAVAILABLE", "signals": [], "limitation": "Trend source metadata failed validation."}
    signals = data.get("signals", [])
    if not isinstance(signals, list) or not signals:
        return {"status": "UNAVAILABLE", "signals": [], "limitation": "No validated trend signals are available."}
    return {
        "status": "DATED_PLATFORM_SIGNALS",
        "source": source,
        "signals": signals,
        "limitations": data.get("limitations", []),
    }


def run_research_analyst(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Acquire dated official Roblox update sources, audit supplied references, and screen story novelty."""
    supplied = manifest.get("research_sources", [])
    if not isinstance(supplied, list):
        raise ValueError("research_sources must be a list of supplied source records.")
    audited_supplied = []
    for index, source in enumerate(supplied):
        if not isinstance(source, dict):
            raise ValueError(f"Research source {index} must be an object.")
        title = str(source.get("title", "")).strip()
        url = str(source.get("url", "")).strip()
        notes = str(source.get("notes", "")).strip()
        audited_supplied.append({
            "title": title or None, "url": url or None, "notes": notes or None,
            "evidence_status": "SUPPLIED_NOT_INDEPENDENTLY_VERIFIED" if (title or url or notes) else "UNVERIFIED",
        })

    feed_sources: list[dict[str, Any]] = []
    feed_error = None
    try:
        feed_sources = _fetch_official_research_sources()
    except (OSError, urllib.error.URLError, ET.ParseError, ValueError) as exc:
        feed_error = f"{type(exc).__name__}: {exc}"

    originality = _story_originality_audit(folder, manifest)
    trend_watchlist = _load_trend_watchlist()
    if originality["status"] == "POTENTIAL_DUPLICATE_REQUIRES_REVISION":
        research_status = "ORIGINALITY_REVIEW_BLOCKED"
    elif feed_sources:
        research_status = "OFFICIAL_SOURCES_VERIFIED"
    elif feed_error:
        research_status = "RESEARCH_FEED_UNAVAILABLE"
    else:
        research_status = "RESEARCH_BLOCKED_NO_VERIFIED_SOURCES"

    report = {
        "episode_id": manifest.get("episode_id"),
        "research_status": research_status,
        "source_acquisition": {
            "status": "VERIFIED" if feed_sources else "UNAVAILABLE",
            "feed": "https://devforum.roblox.com/c/updates/45.rss",
            "publisher": "Roblox Developer Forum — Updates",
            "verified_source_count": len(feed_sources),
            "failure": feed_error,
            "sources": feed_sources,
        },
        "supplied_sources": audited_supplied,
        "originality_audit": originality,
        "trend_watchlist": trend_watchlist,
        "trend_claims": (
            "DATED_PLATFORM_SIGNALS_ONLY; these are Roblox's published 2026 platform signals and 2027 outlook, not live rankings, episode-specific demand, or view guarantees."
            if trend_watchlist["status"] == "DATED_PLATFORM_SIGNALS" else
            "NONE; no validated trend watchlist is available."
        ),
        "next_action": (
            "Use the dated platform signals as creative hypotheses; verify current demand before each episode, keep the story original, and never promise view counts."
            if trend_watchlist["status"] == "DATED_PLATFORM_SIGNALS" else
            "Retry official research when available; do not invent trend or factual claims."
        ),
    }
    return _write(folder, "research_audit.json", report)


def run_code_preflight(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Run the existing fail-fast graph and release safety validators."""
    errors = validate_task_graph(manifest)
    state = manifest.get("release", {})
    if state.get("state") not in (None, "NOT_PUBLISHED", "DRAFT_ONLY"):
        errors.append("Release state must remain DRAFT_ONLY / NOT_PUBLISHED.")
    if state.get("approval_required") is False:
        errors.append("Creator approval gate cannot be disabled.")
    report = {
        "episode_id": manifest.get("episode_id"),
        "status": "PASSED" if not errors else "FAILED",
        "checks": ["task identity", "dependencies", "cycle detection", "worker contracts", "release safety"],
        "errors": errors,
    }
    outputs = _write(folder, "code_preflight.json", report)
    if errors:
        raise ValueError("Code preflight failed: " + "; ".join(errors))
    return outputs


def run_safe_patcher(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Produce a human-reviewable patch proposal; never writes project source."""
    request = manifest.get("safe_patch_request")
    allowed_roots = ("factory/", "tests/", "docs/", ".github/workflows/")
    proposal = {
        "episode_id": manifest.get("episode_id"),
        "status": "NO_PATCH_REQUEST" if not isinstance(request, dict) else "REVIEW_REQUIRED",
        "source_mutation_performed": False,
        "allowed_path_roots": list(allowed_roots),
        "request": request if isinstance(request, dict) else None,
        "guardrails": [
            "Never edit secrets, credentials, generated media, release state or files outside allowlisted roots.",
            "Require exact target paths, expected current content/hash, proposed diff, tests and rollback plan.",
            "Do not apply changes automatically; creator/reviewer approval is required.",
            "Re-run impacted tests and update Blueprint and Master Plan for architecture changes.",
        ],
    }
    if isinstance(request, dict):
        paths = request.get("paths", [])
        if not isinstance(paths, list) or not paths:
            proposal["status"] = "BLOCKED_INVALID_REQUEST"
            proposal["block_reason"] = "A patch request must identify at least one exact path."
        elif any(not isinstance(path, str) or not path.startswith(allowed_roots) or ".." in Path(path).parts for path in paths):
            proposal["status"] = "BLOCKED_PATH_NOT_ALLOWLISTED"
            proposal["block_reason"] = "One or more requested paths are outside the safe allowlist."
    return _write(folder, "safe_patch_proposal.json", proposal)


def run_audio_qa(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Inspect local PCM WAV evidence; mark compressed/remote audio for human review."""
    candidates = []
    for key in ("audio_file", "voice_file", "mixed_audio_file"):
        value = manifest.get(key)
        if isinstance(value, str) and value.strip():
            candidates.append(value)
    for base in ("audio", "voice"):
        directory = folder / base
        if directory.is_dir():
            candidates.extend(path.relative_to(folder).as_posix() for path in directory.glob("*.wav"))
    candidates = list(dict.fromkeys(candidates))
    checks = []
    for relative in candidates:
        path = (folder / relative).resolve()
        if folder.resolve() not in path.parents or not path.is_file():
            checks.append({"path": relative, "status": "FAILED", "reason": "Missing or unsafe audio path"})
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if path.suffix.lower() != ".wav":
            checks.append({"path": relative, "status": "NEEDS_REVIEW", "sha256": digest,
                           "reason": "Compressed audio requires ffprobe/full listening; not decoded by this offline WAV auditor."})
            continue
        try:
            with wave.open(str(path), "rb") as audio:
                frames, rate, channels, width = audio.getnframes(), audio.getframerate(), audio.getnchannels(), audio.getsampwidth()
                raw = audio.readframes(frames)
            if width not in (1, 2, 3, 4):
                raise ValueError("Unsupported PCM sample width.")
            if width == 1:
                samples = [sample - 128 for sample in raw]
                peak = max((abs(sample) for sample in samples), default=0) / 128
                rms = math.sqrt(sum(sample * sample for sample in samples) / max(1, len(samples))) / 128
                limit = 127
            else:
                import array
                if width == 2:
                    values = array.array("h"); values.frombytes(raw)
                elif width == 4:
                    values = array.array("i"); values.frombytes(raw)
                else:
                    values = [int.from_bytes(raw[i:i+3], "little", signed=True) for i in range(0, len(raw), 3)]
                limit = float(1 << (8 * width - 1))
                peak = max((abs(sample) for sample in values), default=0) / limit
                rms = math.sqrt(sum(sample * sample for sample in values) / max(1, len(values))) / limit
            duration = frames / rate if rate else 0
            status = ("FAILED" if not frames or rate < 16000 or channels not in (1, 2) or rms <= 0.0001 else ("PASSED" if peak < 0.999 else "NEEDS_REVIEW"))
            checks.append({"path": relative, "status": status, "sha256": digest, "duration_seconds": round(duration, 3),
                           "sample_rate_hz": rate, "channels": channels, "peak_linear": round(peak, 6),
                           "rms_linear": round(rms, 6), "clipped": peak >= 0.999,
                           "note": "Numeric WAV checks only; narration clarity, pronunciation, balance and sync still require listening."})
        except (OSError, EOFError, ValueError) as exc:
            checks.append({"path": relative, "status": "FAILED", "sha256": digest, "reason": str(exc)})
    status = "BLOCKED_NO_AUDIO" if not checks else (
        "FAILED" if any(item["status"] == "FAILED" for item in checks) else
        "NEEDS_REVIEW" if any(item["status"] == "NEEDS_REVIEW" for item in checks) else "PASSED"
    )
    return _write(folder, "audio_qa.json", {
        "episode_id": manifest.get("episode_id"), "status": status, "files_checked": checks,
        "human_listening_required": True, "no_audio_fabricated": True,
    })


def run_episode_hero_identity(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Fail closed on missing or recycled episode hero identity evidence."""
    root = folder / "assets" / "godot_project"
    required = {"profile": root / "episode_hero_profile.json", "instance": root / "hero_instance.json",
                "world": root / "episode_world_profile.json", "asset_manifest": folder / "assets" / "asset_manifest.json"}
    missing = [name for name, path in required.items() if not path.is_file()]
    if missing:
        return _write(folder, "episode_hero_identity.json", {"episode_id": manifest.get("episode_id"), "status": "BLOCKED_IDENTITY_EVIDENCE_MISSING", "missing": missing, "human_review_required": True, "release_state": "DRAFT_ONLY"})
    profile, instance, world, asset = [json.loads(required[key].read_text(encoding="utf-8")) for key in ("profile", "instance", "world", "asset_manifest")]
    episode_id = str(manifest.get("episode_id") or "")
    identity = profile.get("identity", {})
    checks = {
        "episode_scoped_profile": str(profile.get("profile_id", "")).startswith("episode_hero_"),
        "episode_instance_matches": instance.get("episode_id") == episode_id,
        "instance_profile_matches": instance.get("profile_id") == profile.get("profile_id"),
        "design_fields_present": (
            bool(profile.get("design", {}).get("archetype"))
            and "geometry_variant" in profile.get("design", {})
            and profile.get("design", {}).get("geometry_variant") is not None
        ),
        "face_hair_outfit_present": all(identity.get(key) for key in ("face", "hair", "outfit")),
        "rcph_mark_preserved": (root / "hero_factory.gd").is_file() and 'channel_logo.text = "RCPH"' in (root / "hero_factory.gd").read_text(encoding="utf-8"),
        "no_prior_render_reuse": instance.get("reuse_previous_render") is False,
        "world_is_episode_scoped": world.get("episode_id") == episode_id and world.get("reuse_previous_course") is False,
    }
    passed = all(checks.values())
    return _write(folder, "episode_hero_identity.json", {"episode_id": episode_id, "status": "METADATA_CHECKS_PASSED_REQUIRES_VISUAL_ORIGINALITY_REVIEW" if passed else "BLOCKED_HERO_IDENTITY", "checks": checks, "profile_id": profile.get("profile_id"), "instance_id": instance.get("instance_id"), "human_review_required": True, "limitation": "Metadata cannot prove visual distinctness; compare the rendered hero against approved prior episodes and review the full video.", "release_state": "DRAFT_ONLY"})

def run_video_reuse_auditor(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Require rendered-frame comparison while retaining semantic human review."""
    source = folder / "qa" / "visual_identity_comparison.json"
    if not source.is_file():
        report = {"episode_id": manifest.get("episode_id"), "status": "BLOCKED_RENDER_COMPARISON_MISSING", "human_review_required": True, "release_state": "DRAFT_ONLY"}
    else:
        comparison = json.loads(source.read_text(encoding="utf-8"))
        status = str(comparison.get("status", ""))
        evidence = comparison.get("samples", comparison.get("comparisons", comparison.get("frame_comparisons", [])))
        passed = status == "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW" and isinstance(evidence, list) and bool(evidence)
        report = {"episode_id": manifest.get("episode_id"), "status": "PIXEL_COMPARISON_PASSED_REQUIRES_SEMANTIC_REVIEW" if passed else "BLOCKED_VIDEO_REUSE_REVIEW", "pixel_comparison_status": status, "comparison_evidence_count": len(evidence) if isinstance(evidence, list) else 0, "human_review_required": True, "limitation": "Sampled pixel hashes do not establish semantic originality of hero, story, world, choreography or camera. Full playback and prior-episode comparison remain mandatory.", "release_state": "DRAFT_ONLY"}
    return _write(folder, "video_reuse_audit.json", report)


SPECIALIST_HANDLERS: dict[str, Callable[[Path, dict[str, Any]], list[str]]] = {
    "executive_producer": run_executive_producer,
    "research_analyst": run_research_analyst,
    "code_preflight": run_code_preflight,
    "safe_patcher": run_safe_patcher,
    "audio_qa": run_audio_qa,
    "production_baseline_guard": run_production_baseline_guard,
    "episode_hero_identity_designer": run_episode_hero_identity,
    "video_reuse_auditor": run_video_reuse_auditor,
}
