"""Central, versioned contract shared by every workstation worker.

Workers implement their specialist task; the control plane owns common
input/output, evidence, retry, and release-quality requirements. This keeps
routine policy changes out of individual worker implementations.
"""
from __future__ import annotations

from typing import Any

WORKSTATION_CONTRACT_VERSION = "1.0"
WORKER_RESULT_REQUIRED_FIELDS = ("contract_version", "worker_id", "status", "outputs", "evidence")
WORKER_RESULT_STATUSES = {"passed", "failed", "needs-review"}
COMMON_QUALITY_GATES = (
    "source_identity",
    "required_outputs",
    "artifact_integrity",
    "visual_review",
    "audio_review",
    "caption_review",
    "metadata_review",
    "release_safety",
)


def get_worker_contract(worker_id: str) -> dict[str, Any]:
    """Return the same centrally governed contract for any specialist worker."""
    if not isinstance(worker_id, str) or not worker_id.strip():
        raise ValueError("worker_id must be a non-empty string.")
    return {
        "contract_version": WORKSTATION_CONTRACT_VERSION,
        "worker_id": worker_id,
        "required_result_fields": list(WORKER_RESULT_REQUIRED_FIELDS),
        "allowed_statuses": sorted(WORKER_RESULT_STATUSES),
        "required_quality_gates": list(COMMON_QUALITY_GATES),
        "release_state": "DRAFT_ONLY",
        "published": False,
    }


def validate_worker_result(result: Any, expected_worker_id: str | None = None) -> list[str]:
    """Validate a worker's standard result envelope; specialist payload stays extensible."""
    errors: list[str] = []
    if not isinstance(result, dict):
        return ["worker_result must be an object."]
    for field in WORKER_RESULT_REQUIRED_FIELDS:
        if field not in result:
            errors.append(f"worker_result missing required field: {field}")
    if errors:
        return errors
    if result.get("contract_version") != WORKSTATION_CONTRACT_VERSION:
        errors.append("worker_result contract_version is unsupported.")
    if result.get("status") == "passed" and (not result.get("master_plan_id") or not result.get("action_card_task_id")):
        errors.append("passed worker_result requires master_plan_id and action_card_task_id.")
    worker_id = result.get("worker_id")
    if not isinstance(worker_id, str) or not worker_id.strip():
        errors.append("worker_result worker_id must be a non-empty string.")
    elif expected_worker_id and worker_id != expected_worker_id:
        errors.append("worker_result worker_id does not match task worker_id.")
    if result.get("status") not in WORKER_RESULT_STATUSES:
        errors.append("worker_result status is invalid.")
    outputs = result.get("outputs")
    if not isinstance(outputs, list) or any(not isinstance(item, str) or not item.strip() for item in outputs):
        errors.append("worker_result outputs must be a list of non-empty paths.")
    evidence = result.get("evidence")
    if not isinstance(evidence, list) or any(not isinstance(item, str) or not item.strip() for item in evidence):
        errors.append("worker_result evidence must be a list of non-empty evidence references.")
    if result.get("status") == "passed" and (not outputs or not evidence):
        errors.append("passed worker_result requires at least one output and one evidence reference.")

    # A successful worker result must satisfy its declared role contract, not
    # merely provide arbitrary non-empty paths. This is a control-plane gate;
    # it does not promote a worker to implemented/ACTIVE.
    if isinstance(worker_id, str) and worker_id in ROLE_CONTRACTS:
        role_contract = ROLE_CONTRACTS[worker_id]
        required_outputs = role_contract.get("outputs", [])
        if result.get("status") == "passed":
            missing_outputs = [path for path in required_outputs if path not in outputs]
            if missing_outputs:
                errors.append(
                    "passed worker_result is missing role-contract outputs: "
                    + ", ".join(missing_outputs)
                )
            if result.get("release_state", "DRAFT_ONLY") != "DRAFT_ONLY":
                errors.append("worker_result must remain DRAFT_ONLY.")
            if result.get("published", False) is not False:
                errors.append("worker_result cannot mark content as published.")
    elif isinstance(worker_id, str) and worker_id and worker_id not in TASK_WORKER_ALIASES:
        errors.append(f"worker_result references unknown workstation role: {worker_id}")
    return errors


# Explicit responsibility map for all 29 workstation roles. This is a contract
# catalogue, not proof that every execution adapter is implemented.
# Legacy department task IDs are orchestration stages, not specialist worker IDs.
# They retain task-level envelopes until migrated to dedicated role handlers.
TASK_WORKER_ALIASES = {"story", "script", "assets", "camera", "voice", "captions", "audio", "thumbnail", "render", "release", "analytics"}

ROLE_CONTRACTS = {
    "executive_producer": {"owner":"Production","inputs":["episode_brief","master_plan"],"outputs":["production_plan.json"],"dependencies":[],"acceptance_criteria":["scope","dependencies","approval_boundary"]},
    "production_coordinator": {"owner":"Operations","inputs":["production_plan","worker_statuses"],"outputs":["orchestration_log.json","queue_state.json"],"dependencies":["executive_producer"],"acceptance_criteria":["dependency_order","bounded_retries","failure_escalation"]},
    "research_analyst": {"owner":"Research","inputs":["episode_brief","approved_episode_index"],"outputs":["research_report.json","originality_audit.json"],"dependencies":[],"acceptance_criteria":["source_traceability","trend_relevance","story_similarity"]},
    "creative_director": {"owner":"Creative","inputs":["research_report","episode_brief"],"outputs":["story_bible.json","creative_direction.json"],"dependencies":["research_analyst"],"acceptance_criteria":["fresh_premise","hook","semantic_originality"]},
    "script_continuity": {"owner":"Writing","inputs":["story_bible","duration","brand_rules"],"outputs":["script.json","continuity_report.json"],"dependencies":["creative_director"],"acceptance_criteria":["timing","continuity","family_friendly"]},
    "hero_builder": {"owner":"Character Art","inputs":["hero_identity_brief","RCPH_brand_rules"],"outputs":["episode_hero_profile.json","hero_instance.json"],"dependencies":["creative_director"],"acceptance_criteria":["new_hero","visual_consistency","RCPH_mark"]},
    "episode_hero_identity_designer": {"owner":"Character QA","inputs":["hero_profile","hero_instance","prior_hero_index"],"outputs":["episode_hero_identity.json"],"dependencies":["hero_builder"],"acceptance_criteria":["identity_evidence","prior_comparison","human_review"]},
    "video_reuse_auditor": {"owner":"Originality QA","inputs":["final_render","approved_render_references"],"outputs":["visual_identity_comparison.json","video_reuse_audit.json"],"dependencies":["render_engineer"],"acceptance_criteria":["frame_similarity","semantic_review","fail_closed"]},
    "world_builder": {"owner":"Environment Art","inputs":["story_bible","world_theme"],"outputs":["episode_world_profile.json","world_assets"],"dependencies":["creative_director"],"acceptance_criteria":["new_world","navigation","episode_scope"]},
    "prop_builder": {"owner":"Props and Puzzles","inputs":["world_profile","script"],"outputs":["prop_manifest.json","puzzle_logic.json"],"dependencies":["world_builder"],"acceptance_criteria":["interaction_readability","solution_validity"]},
    "animation_editor": {"owner":"Animation","inputs":["hero_rig","action_beats"],"outputs":["animation_manifest.json","animation_tracks"],"dependencies":["hero_builder","script_continuity"],"acceptance_criteria":["anticipation","contact","weight","recovery"]},
    "camera_director": {"owner":"Cinematography","inputs":["scene_beats","world_layout"],"outputs":["camera_plan.json","camera_tracks"],"dependencies":["world_builder"],"acceptance_criteria":["shot_variety","action_visibility","screen_direction"]},
    "lighting_vfx": {"owner":"Lighting and VFX","inputs":["world_profile","camera_plan"],"outputs":["lighting_manifest.json","vfx_manifest.json"],"dependencies":["world_builder","camera_director"],"acceptance_criteria":["subject_separation","effect_legibility","performance"]},
    "creature_animator": {"owner":"Secondary Characters","inputs":["character_briefs","scene_beats"],"outputs":["secondary_character_manifest.json","secondary_animation"],"dependencies":["creative_director"],"acceptance_criteria":["consistency","staging","motion_quality"]},
    "voice_director": {"owner":"Voice","inputs":["approved_script","pronunciation_guide"],"outputs":["narration.wav","voice_direction.json"],"dependencies":["script_continuity"],"acceptance_criteria":["intelligibility","pronunciation","sync"]},
    "sound_designer": {"owner":"Audio","inputs":["scene_timeline","narration.wav"],"outputs":["music.wav","sfx_manifest.json","audio_mix.wav"],"dependencies":["voice_director"],"acceptance_criteria":["licensed_audio","mix_balance","sync"]},
    "caption_editor": {"owner":"Localization","inputs":["approved_script","narration_timing"],"outputs":["captions.srt","captions.vtt","caption_manifest.json"],"dependencies":["script_continuity","voice_director"],"acceptance_criteria":["timing","readability","language_quality"]},
    "video_editor": {"owner":"Post Production","inputs":["rendered_scenes","audio_mix","captions"],"outputs":["final.mp4","edit_manifest.json"],"dependencies":["animation_editor","camera_director","sound_designer","caption_editor"],"acceptance_criteria":["continuity","pacing","technical_decode"]},
    "thumbnail_designer": {"owner":"Packaging Art","inputs":["final.mp4","brand_rules"],"outputs":["thumbnail.png","thumbnail_manifest.json"],"dependencies":["video_editor"],"acceptance_criteria":["truthful_frame","mobile_legibility","branding"]},
    "platform_packager": {"owner":"Distribution Prep","inputs":["final.mp4","thumbnail","episode_metadata"],"outputs":["youtube_metadata.json","facebook_metadata.json","tiktok_metadata.json"],"dependencies":["video_editor","thumbnail_designer"],"acceptance_criteria":["platform_format","truthful_claims","hashtags_tags"]},
    "code_preflight": {"owner":"Engineering","inputs":["source_tree","dependency_lock"],"outputs":["preflight_report.json"],"dependencies":[],"acceptance_criteria":["static_checks","dependency_integrity","safe_config"]},
    "safe_patcher": {"owner":"Repair Engineering","inputs":["failure_report","approved_scope"],"outputs":["patch_report.json","regression_results.json"],"dependencies":["code_preflight"],"acceptance_criteria":["minimal_change","rollback","regression_pass"]},
    "render_engineer": {"owner":"Render Engineering","inputs":["scene_assets","camera_tracks","audio_mix"],"outputs":["final.mp4","render_manifest.json"],"dependencies":["animation_editor","camera_director","sound_designer"],"acceptance_criteria":["resolution_fps","complete_decode","reproducibility"]},
    "visual_qa": {"owner":"Visual QA","inputs":["final.mp4","hero_profile","storyboard"],"outputs":["visual_qa.json","contact_sheet.png"],"dependencies":["render_engineer"],"acceptance_criteria":["continuity","motion_review","composition_variety"]},
    "audio_qa": {"owner":"Audio QA","inputs":["final.mp4","narration","music","sfx"],"outputs":["audio_qa.json"],"dependencies":["sound_designer"],"acceptance_criteria":["stream_integrity","levels","human_listening"]},
    "production_baseline_guard": {"owner":"Governance","inputs":["production_baseline","episode_manifest"],"outputs":["production_baseline_guard.json"],"dependencies":[],"acceptance_criteria":["immutable_baseline","draft_only"]},
    "caption_metadata_qa": {"owner":"Metadata QA","inputs":["captions","platform_metadata"],"outputs":["caption_metadata_qa.json"],"dependencies":["caption_editor","platform_packager"],"acceptance_criteria":["caption_sync","truthfulness","platform_compliance"]},
    "release_gatekeeper": {"owner":"Release Safety","inputs":["all_qa_reports","creator_approval"],"outputs":["release_gate.json"],"dependencies":["visual_qa","audio_qa","caption_metadata_qa"],"acceptance_criteria":["all_gates","explicit_approval","no_autopublish"]},
    "analytics_analyst": {"owner":"Learning","inputs":["approved_platform_analytics","episode_metadata"],"outputs":["analytics_report.json","learning_brief.json"],"dependencies":["release_gatekeeper"],"acceptance_criteria":["attribution","privacy","actionable_learning"]},

}
def get_role_contract(worker_id: str) -> dict[str, Any]:
    """Return a role-specific, auditable contract without implying it is implemented."""
    if worker_id not in ROLE_CONTRACTS:
        raise KeyError(f"Unknown workstation worker role: {worker_id}")
    return {
        "contract_version": WORKSTATION_CONTRACT_VERSION,
        "worker_id": worker_id,
        **ROLE_CONTRACTS[worker_id],
        "required_result_fields": list(WORKER_RESULT_REQUIRED_FIELDS),
        "allowed_statuses": sorted(WORKER_RESULT_STATUSES),
        "required_quality_gates": list(COMMON_QUALITY_GATES),
        "release_state": "DRAFT_ONLY",
        "published": False,
        "implementation_status_is_separate": True,
    }

