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
    return errors
