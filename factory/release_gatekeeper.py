"""Fail-closed release gatekeeper for ROBLOX CHALLENGE PH.

This worker verifies a review package only. It cannot upload, schedule, publish,
approve a creator review, or change the episode out of DRAFT_ONLY.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def run_release_gatekeeper(folder: Path, manifest: dict[str, Any]) -> list[str]:
    package_path = folder / "release" / "release_package.json"
    qa_path = folder / "qa" / "qa_report.json"
    required = [package_path, qa_path]
    missing = [str(path.relative_to(folder)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Release gatekeeper inputs missing: " + ", ".join(missing))

    def read_obj(path: Path, label: str) -> dict[str, Any]:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError(f"{label} must be a JSON object.")
        return value

    package = read_obj(package_path, "Release package")
    qa = read_obj(qa_path, "QA report")
    specialist_paths = {
        "visual_qa": folder / "qa" / "visual_qa_report.json",
        "audio_qa": folder / "qa" / "audio_qa_report.json",
        "caption_metadata_qa": folder / "qa" / "caption_metadata_qa_report.json",
    }
    specialist_reports: dict[str, dict[str, Any]] = {}
    missing_specialists = [str(path.relative_to(folder)) for path in specialist_paths.values() if not path.is_file()]
    if missing_specialists:
        raise FileNotFoundError("Specialist QA evidence missing: " + ", ".join(missing_specialists))
    for role, path in specialist_paths.items():
        specialist_reports[role] = read_obj(path, f"{role} report")
    platforms = package.get("platforms")
    checks: list[dict[str, Any]] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    record("episode_identity", package.get("episode_id") == manifest.get("episode_id") == qa.get("episode_id"),
           "Release package, QA report, and current episode IDs must match.")
    record("technical_qa_passed", qa.get("status") == "PASSED" and qa.get("technical_status") == "PASSED",
           "Final technical QA must pass before release packaging can be accepted.")
    for role, report in specialist_reports.items():
        record(f"{role}_passed", report.get("status") == "PASSED" and report.get("episode_id") == manifest.get("episode_id"),
               f"{role} evidence must pass and belong to the current episode.")
    record("draft_only_state", package.get("package_status") == "DRAFT_ONLY",
           "Release package must remain DRAFT_ONLY.")
    record("not_published_state", package.get("publish_state") == "NOT_PUBLISHED",
           "Release package must remain NOT_PUBLISHED.")
    record("creator_approval_required", package.get("requires_creator_approval") is True,
           "Explicit creator approval must remain mandatory.")
    record("human_playback_review_required", package.get("human_playback_review") == "REQUIRED",
           "Full creator playback/listening review must remain required.")
    platform_entries = list(platforms.values()) if isinstance(platforms, dict) else []
    platform_safe = bool(platform_entries) and all(
        isinstance(item, dict)
        and item.get("status") == "MANUAL_ACTION_REQUIRED"
        and item.get("destination") is None
        and item.get("privacy") is None
        and item.get("publish_at") is None
        for item in platform_entries
    )
    record("platform_actions_not_authorized", platform_safe,
           "Every platform must remain MANUAL_ACTION_REQUIRED with no destination, privacy, or scheduled time set.")
    passed = all(item["passed"] for item in checks)
    report = {
        "episode_id": manifest.get("episode_id"),
        "worker": "release_gatekeeper",
        "status": "PASSED" if passed else "FAILED",
        "checks": checks,
        "specialist_evidence": {role: {"status": report.get("status"), "episode_id": report.get("episode_id")} for role, report in specialist_reports.items()},
        "release_state": "DRAFT_ONLY / NOT_PUBLISHED",
        "creator_approval": "REQUIRED",
        "public_actions_invoked": False,
        "human_review_required": True,
    }
    out = folder / "release" / "release_gatekeeper_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = out.with_suffix(out.suffix + ".tmp")
    temp.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(out)
    if not passed:
        raise RuntimeError("Release gatekeeper blocked; inspect release/release_gatekeeper_report.json.")
    return ["release/release_gatekeeper_report.json"]
