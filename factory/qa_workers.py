"""Dedicated deterministic media QA workers for ROBLOX CHALLENGE PH.

These workers produce evidence, not creative approval. Visual hashes detect
near-duplicates only; semantic continuity still requires creator review.
Audio metrics detect structural faults; listening still requires creator review.
"""
from __future__ import annotations

import json
import math
import shutil
import struct
import wave
from pathlib import Path
from typing import Any

from .visual_identity import compare_episode_frames


def _write_report(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def run_visual_qa(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Sample five frames against approved references; never claim semantic review."""
    video = folder / "renders" / "final" / "ROBLOX_CHALLENGE_PH_FINAL.mp4"
    if not video.is_file():
        raise FileNotFoundError("Visual QA requires the final rendered MP4.")
    reference = manifest.get("approved_reference_frames_dir")
    if reference:
        reference_path = Path(reference)
        if not reference_path.is_absolute():
            reference_path = folder / reference_path
    else:
        reference_path = Path(__file__).resolve().parents[1] / "data" / "approved_episode_visual_references.json"
    ffmpeg = shutil.which("ffmpeg")
    comparison = compare_episode_frames(
        video_path=video,
        reference_frames_dir=reference_path,
        ffmpeg_path=ffmpeg,
        report_path=folder / "qa" / "visual_identity_comparison.json",
    )
    status = comparison.get("status")
    passed = status == "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW"
    report = {
        "episode_id": manifest.get("episode_id"),
        "worker": "visual_continuity_qa",
        "status": "PASSED" if passed else "FAILED",
        "checks": [{
            "name": "sampled_frame_reference_comparison",
            "passed": passed,
            "detail": comparison.get("summary", "No comparison summary returned."),
            "comparison_status": status,
            "samples": comparison.get("samples", []),
        }],
        "automated_scope": "Five sampled frames compared with approved references using 64-bit average hashes.",
        "not_automated": [
            "Semantic hero identity and design continuity",
            "World/course/obstacle originality and continuity",
            "Character motion quality, camera quality, and full-video visual review",
        ],
        "semantic_review_required": True,
        "release_blocked_until_creator_review": True,
        "publishing_state": "NOT_PUBLISHED",
    }
    _write_report(folder / "qa" / "visual_qa_report.json", report)
    if not passed:
        raise RuntimeError("Visual continuity QA blocked; inspect qa/visual_qa_report.json.")
    return ["qa/visual_qa_report.json", "qa/visual_identity_comparison.json"]


def _wav_metrics(path: Path) -> dict[str, Any]:
    with wave.open(str(path), "rb") as audio:
        channels = audio.getnchannels()
        width = audio.getsampwidth()
        rate = audio.getframerate()
        frames = audio.getnframes()
        if channels < 1 or width != 2 or rate < 8000 or frames <= 0:
            raise ValueError(f"{path.name}: unsupported or empty PCM WAV format.")
        raw = audio.readframes(frames)
    samples = [sample[0] for sample in struct.iter_unpack("<h", raw)]
    if not samples:
        raise ValueError(f"{path.name}: no decoded samples.")
    peak = max(abs(value) for value in samples)
    active = sum(1 for value in samples if abs(value) >= 32)
    duration = frames / rate
    return {
        "file": path.name,
        "duration_seconds": round(duration, 3),
        "sample_rate_hz": rate,
        "channels": channels,
        "sample_width_bits": width * 8,
        "peak_dbfs": round(20 * math.log10(peak / 32768), 2) if peak else None,
        "active_sample_ratio": round(active / len(samples), 6),
        "clipped_sample_count": sum(1 for value in samples if abs(value) >= 32767),
        "sample_count": len(samples),
    }


def run_audio_qa(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Validate each production stem's decode, duration, activity, and headroom."""
    expected_value = manifest.get("brief", {}).get("duration_seconds", 0)
    if isinstance(expected_value, bool) or not isinstance(expected_value, (int, float)) or expected_value <= 0:
        raise ValueError("Audio QA requires a valid expected episode duration.")
    expected = float(expected_value)
    sources = [
        folder / "voice" / "narration.wav",
        folder / "audio" / "music_bed.wav",
        folder / "audio" / "jump_and_reveal_sfx.wav",
    ]
    missing = [path.relative_to(folder).as_posix() for path in sources if not path.is_file()]
    if missing:
        raise FileNotFoundError("Audio stems missing: " + ", ".join(missing))
    tracks = [_wav_metrics(path) for path in sources]
    checks = []
    for item in tracks:
        duration_ok = abs(item["duration_seconds"] - expected) <= 0.25
        active_ok = item["active_sample_ratio"] >= 0.0001
        clipping_ok = item["clipped_sample_count"] == 0
        checks.append({
            "file": item["file"],
            "duration_passed": duration_ok,
            "audible_activity_passed": active_ok,
            "no_digital_clipping_passed": clipping_ok,
            "passed": duration_ok and active_ok and clipping_ok,
        })
    passed = all(item["passed"] for item in checks)
    report = {
        "episode_id": manifest.get("episode_id"),
        "worker": "audio_qa",
        "status": "PASSED" if passed else "FAILED",
        "expected_duration_seconds": expected,
        "tracks": tracks,
        "checks": checks,
        "automated_scope": "PCM WAV decode, duration, non-silent activity, and digital clipping checks for narration/music/SFX stems.",
        "not_automated": [
            "Pronunciation, voice naturalness, music suitability, SFX appropriateness",
            "Mix balance, perceived loudness, and synchronization while listening",
        ],
        "human_listening_review_required": True,
        "release_blocked_until_creator_review": True,
        "publishing_state": "NOT_PUBLISHED",
    }
    _write_report(folder / "qa" / "audio_qa_report.json", report)
    if not passed:
        raise RuntimeError("Audio QA blocked; inspect qa/audio_qa_report.json.")
    return ["qa/audio_qa_report.json"]


def run_caption_metadata_qa(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Validate caption exports and pre-release story/platform metadata."""
    import re
    caption_path = folder / "captions" / "caption_manifest.json"
    srt_path = folder / "captions" / "captions.srt"
    vtt_path = folder / "captions" / "captions.vtt"
    story_path = folder / "story" / "story.json"
    script_path = folder / "script" / "script.json"
    required = [caption_path, srt_path, vtt_path, story_path, script_path]
    missing = [str(path.relative_to(folder)) for path in required if not path.is_file()]
    checks: list[dict[str, Any]] = []
    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})
    record("required_caption_and_metadata_inputs", not missing, "Missing: " + ", ".join(missing) if missing else "All caption/story/script inputs exist.")
    if missing:
        report = {"episode_id": manifest.get("episode_id"), "worker": "caption_metadata_qa", "status": "FAILED", "checks": checks, "human_review_required": True, "publishing_state": "NOT_PUBLISHED"}
        _write_report(folder / "qa" / "caption_metadata_qa_report.json", report)
        raise FileNotFoundError("Caption/metadata QA inputs missing: " + ", ".join(missing))
    def read_obj(path: Path) -> dict[str, Any]:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError(f"{path.name} must contain a JSON object.")
        return value
    caption = read_obj(caption_path)
    story = read_obj(story_path)
    script = read_obj(script_path)
    cues = caption.get("cues")
    cue_count_ok = isinstance(cues, list) and bool(cues) and caption.get("cue_count") == len(cues)
    record("caption_cue_count", cue_count_ok, f"Manifest count={caption.get('cue_count')}; actual cues={len(cues) if isinstance(cues, list) else 'invalid'}.")
    cue_valid = isinstance(cues, list) and all(
        isinstance(c, dict) and isinstance(c.get("text"), str) and bool(c["text"].strip())
        and isinstance(c.get("start_seconds"), (int, float)) and not isinstance(c.get("start_seconds"), bool)
        and isinstance(c.get("end_seconds"), (int, float)) and not isinstance(c.get("end_seconds"), bool)
        and 0 <= c["start_seconds"] < c["end_seconds"] <= float(manifest.get("brief", {}).get("duration_seconds", 0)) + 0.05
        and len(c["text"]) <= 42
        for c in cues
    )
    record("caption_text_timing_and_line_length", cue_valid, "Every cue must have text, valid in-range timing, and at most 42 characters.")
    srt = srt_path.read_text(encoding="utf-8")
    vtt = vtt_path.read_text(encoding="utf-8")
    srt_ok = srt.count(" --> ") == len(cues) and re.search(r"(?m)^1\n", srt) is not None
    vtt_ok = vtt.startswith("WEBVTT") and vtt.count(" --> ") == len(cues)
    record("srt_export_integrity", srt_ok, "SRT cue count and sequence header must match manifest.")
    record("vtt_export_integrity", vtt_ok, "VTT header and cue count must match manifest.")
    story_ok = all(isinstance(story.get(key), str) and story[key].strip() for key in ("title", "logline", "premise"))
    record("story_metadata_completeness", story_ok, "Story title, logline, and premise are required for truthful platform copy.")
    platforms = manifest.get("brief", {}).get("platforms", [])
    platforms_ok = isinstance(platforms, list) and bool(platforms) and all(p in {"youtube", "facebook", "tiktok"} for p in platforms)
    record("platform_target_metadata", platforms_ok, "At least one supported target platform must be selected.")
    script_ok = script.get("episode_id") == manifest.get("episode_id") and bool(script.get("scenes"))
    record("script_episode_identity", script_ok, "Script identity and scene list must match the episode.")
    passed = all(item["passed"] for item in checks)
    report = {
        "episode_id": manifest.get("episode_id"), "worker": "caption_metadata_qa",
        "status": "PASSED" if passed else "FAILED", "checks": checks,
        "caption_cue_count": len(cues) if isinstance(cues, list) else 0,
        "human_review_required": True,
        "not_automated": ["Word-level caption synchronization and readability on device", "Truthfulness and suitability of final platform copy after packaging", "Creator approval"],
        "publishing_state": "NOT_PUBLISHED",
    }
    _write_report(folder / "qa" / "caption_metadata_qa_report.json", report)
    if not passed:
        raise RuntimeError("Caption/metadata QA blocked; inspect qa/caption_metadata_qa_report.json.")
    return ["qa/caption_metadata_qa_report.json"]
