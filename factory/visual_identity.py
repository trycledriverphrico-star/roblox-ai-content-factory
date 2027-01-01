"""Fail-closed pixel-level comparison against approved episode frame references.

This detects near-duplicate frames only. It cannot establish semantic originality;
human review of hero, course geometry, obstacles, and environment remains mandatory.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps

SAMPLE_FRACTIONS = (0.10, 0.30, 0.50, 0.70, 0.90)
MAX_HAMMING_DISTANCE = 3  # Avoid false positives from shared palette/HUD in distinct 3D scenes.
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def average_hash(path: Path) -> int:
    """Return a compact 64-bit average hash for a still image."""
    with Image.open(path) as source:
        image = ImageOps.grayscale(source).resize((8, 8), Image.Resampling.LANCZOS)
        pixels = list(image.getdata())
    mean = sum(pixels) / len(pixels)
    value = 0
    for pixel in pixels:
        value = (value << 1) | int(pixel >= mean)
    return value


def hamming_distance(left: int, right: int) -> int:
    return (left ^ right).bit_count()


def compare_episode_frames(
    video_path: Path,
    reference_frames_dir: Path | None,
    ffmpeg_path: str | None,
    report_path: Path,
) -> dict[str, Any]:
    """Compare five sampled candidate frames to supplied approved-reference frames.

    A missing reference set or tool fails closed. A pixel-distinct result still
    requires semantic review; it is never treated as originality approval.
    """
    report: dict[str, Any] = {
        "status": "BLOCKED_MISSING_REFERENCE_FRAMES",
        "candidate_video": str(video_path),
        "reference_frames_dir": str(reference_frames_dir) if reference_frames_dir else None,
        "algorithm": "64-bit grayscale average hash; nearest-reference Hamming distance",
        "threshold_hamming_distance": MAX_HAMMING_DISTANCE,
        "semantic_originality_verified": False,
        "human_semantic_review_required": True,
        "samples": [],
    }

    def finish(status: str, summary: str) -> dict[str, Any]:
        report["status"] = status
        report["summary"] = summary
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return report

    if not video_path.is_file():
        return finish("BLOCKED_CANDIDATE_VIDEO_MISSING", "Candidate MP4 is missing.")
    if not reference_frames_dir or not reference_frames_dir.exists():
        return finish(
            "BLOCKED_MISSING_REFERENCE_FRAMES",
            "Approved episode reference manifest or frame directory is unavailable.",
        )
    reference_hashes: list[tuple[str, int]] = []
    if reference_frames_dir.is_file() and reference_frames_dir.suffix.lower() == ".json":
        try:
            reference_data = json.loads(reference_frames_dir.read_text(encoding="utf-8"))
            entries = reference_data.get("approved_references", [])
            for entry in entries:
                reference_hash = int(entry["average_hash_hex"], 16)
                if not 0 <= reference_hash < (1 << 64):
                    return finish(
                        "BLOCKED_INVALID_REFERENCE_MANIFEST",
                        "Approved reference hash is outside the unsigned 64-bit range.",
                    )
                reference_hashes.append((
                    f"{entry.get('episode', 'unknown')}:{entry.get('frame_file', 'frame')}",
                    reference_hash,
                ))
        except (OSError, ValueError, TypeError, KeyError) as exc:
            return finish("BLOCKED_INVALID_REFERENCE_MANIFEST", f"Could not read approved reference hashes: {exc}")
    elif reference_frames_dir.is_dir():
        reference_paths = sorted(
            path for path in reference_frames_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
        )
        reference_hashes = [(path.name, average_hash(path)) for path in reference_paths]
    if len(reference_hashes) < 5:
        return finish(
            "BLOCKED_INSUFFICIENT_REFERENCE_FRAMES",
            f"Need at least 5 approved reference frames; found {len(reference_hashes)}.",
        )
    if not ffmpeg_path:
        return finish("BLOCKED_FFMPEG_UNAVAILABLE", "FFmpeg is unavailable for candidate frame extraction.")

    try:
        ffprobe_path = str(Path(ffmpeg_path).with_name("ffprobe"))
        probe = subprocess.run(
            [ffprobe_path, "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)],
            check=True, capture_output=True, text=True, timeout=30,
        )
        duration = float(probe.stdout.strip())
        if duration <= 0:
            raise ValueError("Video duration is not positive.")
        with tempfile.TemporaryDirectory(prefix="episode-visual-qa-") as tmp:
            samples = []
            for index, fraction in enumerate(SAMPLE_FRACTIONS):
                timestamp = max(0.0, duration * fraction)
                frame_path = Path(tmp) / f"candidate_{index + 1}.jpg"
                subprocess.run(
                    [ffmpeg_path, "-y", "-ss", f"{timestamp:.3f}", "-i", str(video_path),
                     "-frames:v", "1", "-q:v", "2", str(frame_path)],
                    check=True, capture_output=True, timeout=45,
                )
                if not frame_path.is_file() or frame_path.stat().st_size < 100:
                    raise RuntimeError(f"Could not extract candidate frame at {timestamp:.2f}s.")
                candidate_hash = average_hash(frame_path)
                nearest_name, nearest_hash = min(
                    reference_hashes,
                    key=lambda item: hamming_distance(candidate_hash, item[1]),
                )
                # min() returns the reference tuple, not the key value.
                # Calculate the distance explicitly; never serialize the raw hash.
                nearest_distance = hamming_distance(candidate_hash, nearest_hash)
                if not 0 <= nearest_distance <= 64:
                    raise ValueError(f"Invalid 64-bit Hamming distance: {nearest_distance}")
                samples.append({
                    "timestamp_seconds": round(timestamp, 3),
                    "nearest_reference_frame": nearest_name,
                    "hamming_distance": nearest_distance,
                    "possible_near_duplicate": nearest_distance <= MAX_HAMMING_DISTANCE,
                })
            report["duration_seconds"] = round(duration, 3)
            report["reference_frame_count"] = len(reference_hashes)
            report["samples"] = samples
            suspicious = [item for item in samples if item["possible_near_duplicate"]]
            if suspicious:
                return finish(
                    "BLOCKED_POSSIBLE_VISUAL_REUSE",
                    f"{len(suspicious)} of 5 sampled frames are near-duplicates of approved references.",
                )
            return finish(
                "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW",
                "No sampled frame crossed the near-duplicate threshold. This does not prove a new hero, course, or world.",
            )
    except Exception as exc:  # Fail closed and preserve diagnostic evidence.
        report["error"] = f"{type(exc).__name__}: {exc}"
        return finish("BLOCKED_COMPARISON_ERROR", "Frame comparison failed; inspect the error in this report.")
