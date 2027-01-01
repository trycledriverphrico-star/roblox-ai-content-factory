"""Central change-impact mapping for workstation control-plane changes."""
from __future__ import annotations

from pathlib import PurePosixPath


RULES = (
    (("factory/worker_contract.py", "factory/worker_registry.py", "factory/preflight.py"),
     ("all_workers", "manifest_preflight", "unit_regression", "episode_integration", "release_gate")),
    (("factory/runtime.py", "factory/orchestrator.py", "factory/command_center.py"),
     ("task_orchestration", "worker_envelopes", "unit_regression", "episode_integration", "release_gate")),
    (("factory/departments.py", "scripts/", "godot/"),
     ("production_artifacts", "render_regression", "artifact_qa", "episode_integration", "creator_visual_review")),
    (("factory/artifact_gate.py", "factory/qa", "factory/release"),
     ("artifact_integrity", "metadata_qa", "release_safety", "unit_regression", "episode_integration")),
    (("docs/ROBLOX_CHALLENGE_PH_WORKSTATION_BLUEPRINT.md",
      "docs/ROBLOX_MASTER_PLAN.md",
      "docs/ROBLOX_CHALLENGE_PH_3D_HERO_ANIMATION_FACTORY_MASTER_PLAN.md"),
     ("governance_documentation",)),
    ((".github/workflows/",),
     ("ci_orchestration", "workflow_regression")),
)


def analyze_change_impact(paths: list[str]) -> dict[str, object]:
    """Return affected quality domains and mandatory validation for changed paths."""
    normalized = [str(PurePosixPath(path)) for path in paths]
    impacts: set[str] = set()
    for path in normalized:
        matched = False
        for prefixes, domains in RULES:
            if any(path == prefix or path.startswith(prefix) for prefix in prefixes):
                impacts.update(domains)
                matched = True
        if not matched:
            impacts.add("general_regression")
    if not normalized:
        impacts.add("no_changed_paths_supplied")
    if any(item in impacts for item in ("production_artifacts", "render_regression")):
        impacts.update(("full_episode_integration", "fresh_render_required", "human_artifact_review"))
    if any(item in impacts for item in ("all_workers", "task_orchestration", "artifact_integrity")):
        impacts.add("fail_closed_gate_regression")
    return {
        "changed_paths": normalized,
        "affected_domains": sorted(impacts),
        "required_before_acceptance": sorted(impacts - {"governance_documentation", "ci_orchestration"}),
        "acceptance_policy": "Do not accept until every required validation for the affected domains passes.",
    }
