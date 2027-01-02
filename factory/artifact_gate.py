"""Central fail-closed artifact gate for contracted episode workspaces."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any


REQUIRED_ARTIFACTS = (
    "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
    "captions/captions.srt", "captions/captions.vtt",
    "voice/narration.wav", "audio/music_bed.wav",
    "audio/jump_and_reveal_sfx.wav",
    "thumbnail/thumbnail_preview.png", "thumbnail/thumbnail_spec.json",
    "thumbnail/thumbnail_concept.svg",
    "qa/qa_report.json", "release/release_package.json",
    "renders/render_manifest.json", "captions/caption_manifest.json",
    "assets/asset_manifest.json",
)


def evaluate_artifact_gate(folder: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Run machine-checkable artifact QA. Human visual/listening approval remains mandatory."""
    checks: list[dict[str, Any]] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    missing = [name for name in REQUIRED_ARTIFACTS
               if not (folder / name).is_file() or (folder / name).stat().st_size == 0]
    record("required_artifacts", not missing,
           "Missing or empty: " + ", ".join(missing) if missing else "All required package artifacts exist.")

    qa_path = folder / "qa/qa_report.json"
    release_path = folder / "release/release_package.json"
    qa: dict[str, Any] = {}
    release: dict[str, Any] = {}
    try:
        if qa_path.is_file():
            qa = json.loads(qa_path.read_text(encoding="utf-8"))
        qa_checks = qa.get("checks", [])
        record("technical_qa", qa.get("episode_id") == manifest.get("episode_id")
               and qa.get("status") == "PASSED" and bool(qa_checks)
               and all(item.get("passed") is True for item in qa_checks),
               "Episode-matched QA report must be PASSED and every listed check must pass.")
    except (OSError, ValueError, TypeError):
        record("technical_qa", False, "QA report is unreadable or malformed.")

    try:
        if release_path.is_file():
            release = json.loads(release_path.read_text(encoding="utf-8"))
        platforms = release.get("platforms", {})
        expected = {"youtube", "facebook", "tiktok"}
        metadata_ok = expected.issubset(platforms)
        for platform in expected.intersection(platforms):
            item = platforms[platform]
            metadata_ok = metadata_ok and bool(item.get("title")) and bool(item.get("description"))
            metadata_ok = metadata_ok and "#RobloxChallengePH" in item.get("hashtags", [])
            metadata_ok = metadata_ok and item.get("status") == "MANUAL_ACTION_REQUIRED"
            metadata_ok = metadata_ok and item.get("destination") is None
            metadata_ok = metadata_ok and item.get("video_file") == "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4"
            metadata_ok = metadata_ok and item.get("caption_files") == ["captions/captions.srt", "captions/captions.vtt"]
            metadata_ok = metadata_ok and item.get("thumbnail_draft") == "thumbnail/thumbnail_preview.png"
        metadata_ok = metadata_ok and bool(platforms.get("youtube", {}).get("tags"))
        record("platform_metadata", metadata_ok,
               "YouTube/Facebook/TikTok titles, descriptions, hashtags, linked artifacts, YouTube tags and manual-only destinations.")
        safe = (release.get("episode_id") == manifest.get("episode_id")
                and release.get("publish_state") == "NOT_PUBLISHED"
                and release.get("package_status") == "DRAFT_ONLY"
                and release.get("requires_creator_approval") is True)
        record("release_safety", safe, "DRAFT_ONLY / NOT_PUBLISHED and explicit creator approval are mandatory.")
    except (OSError, ValueError, TypeError):
        record("platform_metadata", False, "Release metadata is unreadable or malformed.")
        record("release_safety", False, "Release metadata is unreadable or malformed.")

    for rel, key in (("renders/render_manifest.json", "render"),
                     ("captions/caption_manifest.json", "captions"),
                     ("assets/asset_manifest.json", "asset")):
        try:
            data = json.loads((folder / rel).read_text(encoding="utf-8"))
            valid = data.get("episode_id") == manifest.get("episode_id")
        except (OSError, ValueError, TypeError):
            valid = False
        record(key + "_identity", valid, f"{rel} must be readable and match episode_id.")

    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    media_ok = bool(ffmpeg and ffprobe)
    media_detail = "ffmpeg/ffprobe unavailable; media cannot be verified."
    if media_ok:
        try:
            video = folder / "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4"
            probe = subprocess.run([ffprobe, "-v", "error", "-show_streams", "-show_format",
                                    "-of", "json", str(video)],
                                   check=True, capture_output=True, text=True)
            streams = json.loads(probe.stdout).get("streams", [])
            video_streams = [s for s in streams if s.get("codec_type") == "video"]
            audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
            media_ok = bool(video_streams and audio_streams)
            if media_ok:
                vs = video_streams[0]
                profile = (manifest.get("production_baseline", {}).get("locked", {})
                           .get("render_profile", {}))
                def _rate(value: Any) -> tuple[int, int] | None:
                    try:
                        numerator, denominator = str(value).split("/", 1)
                        denominator_i = int(denominator)
                        return (int(numerator), denominator_i) if denominator_i else None
                    except (ValueError, TypeError):
                        return None
                expected_rate = (int(profile.get("frame_rate_num", 30)),
                                 int(profile.get("frame_rate_den", 1)))
                media_ok = (
                    profile.get("container") == "mp4"
                    and profile.get("video_codec") == "h264"
                    and profile.get("width") == 720 and profile.get("height") == 1280
                    and profile.get("pixel_format") == "yuv420p"
                    and vs.get("codec_name") == "h264"
                    and (vs.get("width"), vs.get("height")) == (720, 1280)
                    and vs.get("pix_fmt") == "yuv420p"
                    and _rate(vs.get("r_frame_rate")) == expected_rate
                    and _rate(vs.get("avg_frame_rate")) == expected_rate
                    and expected_rate == (30, 1)
                )
            # Fully decode the final mux and measure every source track for non-silence.
            if media_ok:
                subprocess.run([ffmpeg, "-v", "error", "-i", str(video), "-f", "null", "-"],
                               check=True, capture_output=True, text=True)
                for rel in ("voice/narration.wav", "audio/music_bed.wav", "audio/jump_and_reveal_sfx.wav"):
                    track = folder / rel
                    audio_probe = subprocess.run([ffprobe, "-v", "error", "-select_streams", "a:0",
                        "-show_entries", "stream=duration", "-of", "json", str(track)],
                        check=True, capture_output=True, text=True)
                    audio_stream = json.loads(audio_probe.stdout).get("streams", [])
                    if not audio_stream or float(audio_stream[0].get("duration") or 0) <= 0:
                        media_ok = False
                        break
                    volume = subprocess.run([ffmpeg, "-hide_banner", "-i", str(track),
                        "-af", "volumedetect", "-f", "null", "-"],
                        check=True, capture_output=True, text=True)
                    match = re.search(r"mean_volume:\s*(-?inf|-?[0-9.]+) dB", volume.stderr)
                    if not match or match.group(1) == "-inf":
                        media_ok = False
                        break
            media_detail = "MP4 must be H.264 yuv420p 720x1280 at exact 30/1 FPS (r_frame_rate and avg_frame_rate), include audio, fully decode, and all narration/music/SFX sources must be non-silent."
        except (OSError, ValueError, TypeError, subprocess.CalledProcessError):
            media_ok = False
            media_detail = "Media probe, decode, or source-audio integrity check failed."
    record("mp4_audio_integrity", media_ok, media_detail)

    caption_ok = False
    try:
        srt = (folder / "captions/captions.srt").read_text(encoding="utf-8")
        vtt = (folder / "captions/captions.vtt").read_text(encoding="utf-8")
        caption_data = json.loads((folder / "captions/caption_manifest.json").read_text(encoding="utf-8"))
        srt_cues = re.findall(r"(?m)^\d+\s*\n\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}\s*\n(.+)$", srt)
        vtt_cues = re.findall(r"(?m)^\d{2}:\d{2}:\d{2}\.\d{3} --> \d{2}:\d{2}:\d{2}\.\d{3}\s*\n(.+)$", vtt)
        caption_ok = (vtt.startswith("WEBVTT") and bool(srt_cues) and bool(vtt_cues)
                      and len(srt_cues) == len(vtt_cues)
                      and len(srt_cues) == int(caption_data.get("cue_count", -1))
                      and caption_data.get("episode_id") == manifest.get("episode_id")
                      and caption_data.get("timing_basis") != "scene_duration_fallback_missing_voice_segment")
    except (OSError, ValueError, TypeError):
        caption_ok = False
    record("caption_integrity", caption_ok,
           "SRT/VTT must parse, contain matching non-empty cues, match manifest cue_count/episode and avoid missing-voice timing fallback.")

    thumb_ok = False
    brand_ok = False
    try:
        from PIL import Image
        with Image.open(folder / "thumbnail/thumbnail_preview.png") as image:
            thumb_ok = image.format == "PNG" and image.size == (1280, 720)
        svg = (folder / "thumbnail/thumbnail_concept.svg").read_text(encoding="utf-8")
        brand_ok = ("ROBLOX CHALLENGE PH" in svg and "PLAY" in svg
                    and "JUMP" in svg and "WIN" in svg)
    except (OSError, ValueError):
        pass
    record("thumbnail_integrity", thumb_ok, "Thumbnail must be a readable 1280x720 PNG.")
    record("thumbnail_branding", brand_ok, "Thumbnail concept must contain ROBLOX CHALLENGE PH and PLAY • JUMP • WIN identity.")
    passed = bool(checks) and all(item["passed"] for item in checks)
    result = {
        "episode_id": manifest.get("episode_id"),
        "contract_version": manifest.get("workstation_contract", {}).get("version"),
        "status": "TECHNICAL_PASSED_AWAITING_HUMAN_REVIEW" if passed else "FAILED",
        "technical_verified": passed,
        "verified": False,
        "human_review_required": True,
        "creator_approval_required": True,
        "release_state": "DRAFT_ONLY",
        "publish_state": "NOT_PUBLISHED",
        "checks": checks,
        "verification_note": "Automated technical checks do not replace creator playback, listening, caption and visual-branding review.",
    }
    (folder / "qa").mkdir(parents=True, exist_ok=True)
    (folder / "qa/artifact_gate_report.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result
