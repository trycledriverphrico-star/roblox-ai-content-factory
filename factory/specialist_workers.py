"""Dedicated deterministic specialist workers for ROBLOX CHALLENGE PH.

These workers create evidence-backed planning/QA artifacts. They do not claim
external trend access, edit source code, synthesize audio, or publish content.
"""
from __future__ import annotations

import hashlib
import json
import math
import wave
from pathlib import Path
from typing import Any, Callable

from .preflight import validate_task_graph, preflight_manifest
from .worker_contract import WORKSTATION_CONTRACT_VERSION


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


def run_research_analyst(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Audit supplied research references; never invent live trends or sources."""
    sources = manifest.get("research_sources", [])
    if not isinstance(sources, list):
        raise ValueError("research_sources must be a list of supplied source records.")
    audited = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            raise ValueError(f"Research source {index} must be an object.")
        title = str(source.get("title", "")).strip()
        url = str(source.get("url", "")).strip()
        notes = str(source.get("notes", "")).strip()
        audited.append({
            "title": title or None, "url": url or None, "notes": notes or None,
            "evidence_status": "SUPPLIED_NOT_INDEPENDENTLY_VERIFIED" if (title or url or notes) else "UNVERIFIED",
        })
    report = {
        "episode_id": manifest.get("episode_id"),
        "research_status": "SOURCE_AUDIT_ONLY" if audited else "RESEARCH_BLOCKED_NO_SOURCES",
        "sources": audited,
        "originality_checks": [
            "Compare premise, hero silhouette, environment composition, obstacle sequence, camera language and ending against approved episode references.",
            "Reject near-duplicate scene order, copied footage, unlicensed assets and unsupported factual claims.",
            "Require a fresh audience promise and at least one distinctive story mechanic.",
        ],
        "trend_claims": "NONE; no live trend search was performed by this offline worker.",
        "next_action": "Independently verify supplied sources and add dated source notes before making trend or factual claims." if audited else "Add dated, credible source references before making research-backed claims.",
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
            status = "PASSED" if frames and rate >= 16000 and channels in (1, 2) and peak < 0.999 and rms > 0.0001 else "NEEDS_REVIEW"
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


SPECIALIST_HANDLERS: dict[str, Callable[[Path, dict[str, Any]], list[str]]] = {
    "executive_producer": run_executive_producer,
    "research_analyst": run_research_analyst,
    "code_preflight": run_code_preflight,
    "safe_patcher": run_safe_patcher,
    "audio_qa": run_audio_qa,
}
