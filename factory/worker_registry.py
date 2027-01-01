"""Honest worker capability registry for the Command Center.

A role is ACTIVE only when a dedicated task handler is registered. Broad
handlers that cover several roles are marked PARTIAL; documentation alone
never makes a specialist worker active.
"""
from __future__ import annotations

from typing import Iterable

from factory.worker_contract import COMMON_QUALITY_GATES, WORKSTATION_CONTRACT_VERSION


WORKER_ROLES = [
    ("executive_producer", "Executive Producer / Task Planner", None, "PLANNED"),
    ("production_coordinator", "Production Coordinator / Orchestrator", None, "PARTIAL"),
    ("research_analyst", "Research and Trend Analyst", None, "PLANNED"),
    ("creative_director", "Creative Director / Story Architect", "story", "PARTIAL"),
    ("script_continuity", "Script and Continuity Worker", "script", "PARTIAL"),
    ("hero_builder", "Hero Designer / Hero Builder", "assets", "PARTIAL"),
    ("world_builder", "World and Level Builder", "assets", "PARTIAL"),
    ("prop_builder", "Prop, Puzzle, and Obstacle Builder", "assets", "PARTIAL"),
    ("animation_editor", "Animation Director / Animation Editor", "assets", "PARTIAL"),
    ("camera_director", "Camera and Cinematography Director", "camera", "PARTIAL"),
    ("lighting_vfx", "Lighting and VFX Artist", "assets", "PARTIAL"),
    ("creature_animator", "Secondary Character / Creature Animator", "assets", "PARTIAL"),
    ("voice_director", "Voice and Narration Worker", "voice", "PARTIAL"),
    ("sound_designer", "Music and Sound Design Worker", "audio", "PARTIAL"),
    ("caption_editor", "Caption and Localization Worker", "captions", "PARTIAL"),
    ("video_editor", "Video Editor / Compositor", "render", "PARTIAL"),
    ("thumbnail_designer", "Thumbnail and Brand Designer", "thumbnail", "PARTIAL"),
    ("platform_packager", "Platform Packaging Editor", "release", "PARTIAL"),
    ("code_preflight", "Code Preflight / Build Validator", None, "PLANNED"),
    ("safe_patcher", "Safe Code Patcher / Repair Worker", None, "PLANNED"),
    ("render_engineer", "Godot / Render Engineer", "render", "PARTIAL"),
    ("visual_qa", "Visual QA / Continuity Auditor", "qa", "PARTIAL"),
    ("audio_qa", "Audio QA Auditor", "qa", "PLANNED"),
    ("caption_metadata_qa", "Caption and Metadata Auditor", "qa", "PARTIAL"),
    ("release_gatekeeper", "Release Safety Officer", "release", "PARTIAL"),
    ("analytics_analyst", "Analytics and Learning Analyst", "analytics", "PARTIAL"),
]


def get_worker_registry(registered_handlers: Iterable[str] = ()) -> list[dict[str, str | None]]:
    """Return role status without overstating bundled departments as specialists."""
    handlers = set(registered_handlers)
    registry = []
    for role_id, name, task_id, baseline in WORKER_ROLES:
        status = "PARTIAL" if baseline == "PARTIAL" and task_id in handlers else (
            "PLANNED" if baseline == "PLANNED" or task_id not in handlers else "ACTIVE"
        )
        registry.append({
            "role_id": role_id,
            "name": name,
            "task_id": task_id,
            "contract_version": WORKSTATION_CONTRACT_VERSION,
            "required_quality_gates": list(COMMON_QUALITY_GATES),
            "status": status,
            "note": "Shared department capability; dedicated specialist handler and evidence are not yet separated."
            if status == "PARTIAL" else "Dedicated implementation not yet verified.",
        })
    return registry
