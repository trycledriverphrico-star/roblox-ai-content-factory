"""Immutable production baseline and fail-closed guard for ROBLOX CHALLENGE PH."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
BASELINE_VERSION = "rcph-production-baseline-v2"
LOCKED_BASELINE: dict[str, Any] = {
    "channel": "ROBLOX CHALLENGE PH", "hero_chest_mark": "RCPH",
    "palette": ["navy", "purple", "cyan", "white"], "title_style": "Bangers-style",
    "aspect_ratio": "9:16", "minimum_resolution": "720x1280", "target_frame_rate": 30,
    "render_profile": {"container": "mp4", "video_codec": "h264", "width": 720, "height": 1280,
        "frame_rate_num": 30, "frame_rate_den": 1, "pixel_format": "yuv420p",
        "audio_required": True},
    "visual_style": "consistent original 3D animated obby style",
    "hero_identity_policy": "create a visibly distinct new hero character for every episode; never recycle a prior episode hero or video",
    "hero_clothing_identity": "RCPH chest mark remains unchanged and readable on every episode-specific hero",
    "reusable_technical_assets": "shared rig tools and renderer code may be reused only when the rendered hero identity remains visibly distinct",
    "video_reuse_policy": "never reuse a prior episode video; compare final renders against approved episode references before release",
    "motion_quality": "fluid, readable, intentional motion with anticipation, contact and recovery",
    "audio": "intelligible English narration, balanced music and purposeful SFX",
    "captions": "readable synchronized subtitles/captions", "thumbnail": "episode-matched and truthful",
    "watermark": "no unwanted watermark", "release_state": "NOT_PUBLISHED",
    "creator_approval_required": True,
}
def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
def baseline_snapshot() -> dict[str, Any]:
    payload = json.loads(json.dumps(LOCKED_BASELINE))
    return {"version": BASELINE_VERSION, "sha256": hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest(), "locked": payload}
def validate_baseline(manifest: dict[str, Any]) -> list[str]:
    contract = manifest.get("workstation_contract", {})
    if not isinstance(contract, dict) or contract.get("enforced") is not True: return []
    actual, expected = manifest.get("production_baseline"), baseline_snapshot()
    if not isinstance(actual, dict): return ["Missing production_baseline; refusing to run without the locked standard."]
    errors = []
    if actual.get("version") != expected["version"]: errors.append("Production baseline version mismatch.")
    if actual.get("sha256") != expected["sha256"]: errors.append("Production baseline integrity hash mismatch.")
    if actual.get("locked") != expected["locked"]: errors.append("Locked production fields were changed or removed.")
    return errors
def run_production_baseline_guard(folder: Path, manifest: dict[str, Any]) -> list[str]:
    errors = validate_baseline(manifest)
    report = {"worker_id":"production_baseline_guard","baseline_version":BASELINE_VERSION,
        "status":"PASSED" if not errors else "BLOCKED","baseline_sha256":baseline_snapshot()["sha256"],
        "checks":["baseline_present","version_match","integrity_hash","locked_fields_exact"],
        "errors":errors,"downstream_workers_authorized":not errors,"release_state":"NOT_PUBLISHED"}
    target=folder/"specialist_reports"/"production_baseline_guard.json"
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if errors: raise ValueError("PRODUCTION BASELINE GUARD BLOCKED: "+"; ".join(errors))
    return [target.relative_to(folder).as_posix()]
