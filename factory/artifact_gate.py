"""Central fail-closed artifact gate for contracted episode workspaces."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


REQUIRED_ARTIFACTS = (
    "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
    "captions/captions.srt",
    "captions/captions.vtt",
    "voice/narration.wav",
    "audio/music_bed.wav",
    "audio/jump_and_reveal_sfx.wav",
    "thumbnail/thumbnail_preview.png",
    "thumbnail/thumbnail_spec.json",
    "qa/qa_report.json",
    "release/release_package.json",
    "renders/render_manifest.json",
    "captions/caption_manifest.json",
)


def evaluate_artifact_gate(folder: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Validate package integrity and metadata; human approval remains a separate gate."""
    checks: list[dict[str, Any]] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    missing = [name for name in REQUIRED_ARTIFACTS if not (folder / name).is_file()
               or (folder / name).stat().st_size == 0]
    record("required_artifacts", not missing, "Missing or empty: " + ", ".join(missing) if missing else "All required package artifacts exist and are non-empty.")
    qa_path = folder / "qa/qa_report.json"
    release_path = folder / "release/release_package.json"
    if qa_path.is_file():
        qa = json.loads(qa_path.read_text(encoding="utf-8"))
        checks_list = qa.get("checks", [])
        all_checks = bool(checks_list) and all(item.get("passed") is True for item in checks_list)
        record("technical_qa", qa.get("episode_id") == manifest.get("episode_id")
               and qa.get("status") == "PASSED" and all_checks,
               "QA report must match episode, be PASSED, and contain only passing checks.")
    else:
        record("technical_qa", False, "QA report missing.")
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
        metadata_ok = metadata_ok and bool(platforms.get("youtube", {}).get("tags"))
        record("platform_metadata", metadata_ok, "YouTube/Facebook/TikTok metadata, project hashtag, YouTube tags, and manual-only destinations required.")
        safe = (release.get("episode_id") == manifest.get("episode_id")
                and release.get("publish_state") == "NOT_PUBLISHED"
                and release.get("package_status") == "DRAFT_ONLY"
                and release.get("requires_creator_approval") is True)
        record("release_safety", safe, "Package must remain DRAFT_ONLY / NOT_PUBLISHED and require creator approval.")
    else:
        record("platform_metadata", False, "Release package missing.")
        record("release_safety", False, "Release package missing.")
    for rel, key in (("renders/render_manifest.json", "render"),
                     ("captions/caption_manifest.json", "captions")):
        path = folder / rel
        valid = False
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            valid = data.get("episode_id") == manifest.get("episode_id")
        record(key + "_identity", valid, f"{rel} must match episode_id.")
    thumbnail_ok = False
    thumb = folder / "thumbnail/thumbnail_preview.png"
    if thumb.is_file():
        try:
            from PIL import Image
            with Image.open(thumb) as image:
                thumbnail_ok = image.format == "PNG" and image.size == (1280, 720)
        except Exception:
            thumbnail_ok = False
    record("thumbnail_integrity", thumbnail_ok, "Thumbnail must be a readable 1280x720 PNG; composition still requires human review.")
    passed = bool(checks) and all(item["passed"] for item in checks)
    result = {
        "episode_id": manifest.get("episode_id"),
        "contract_version": manifest.get("workstation_contract", {}).get("version"),
        "status": "PASSED" if passed else "FAILED",
        "verified": passed,
        "human_review_required": True,
        "creator_approval_required": True,
        "release_state": "DRAFT_ONLY",
        "publish_state": "NOT_PUBLISHED",
        "checks": checks,
    }
    (folder / "qa").mkdir(parents=True, exist_ok=True)
    (folder / "qa/artifact_gate_report.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result
