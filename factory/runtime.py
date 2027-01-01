"""W3 execution loop for registered local departments."""
from __future__ import annotations

from pathlib import Path
import hashlib
import traceback
from typing import Any

from .command_center import _now, _read_json, _write_json
from .departments import HANDLERS
from .orchestrator import build_plan
from .preflight import preflight_manifest
from .worker_contract import WORKSTATION_CONTRACT_VERSION
from .artifact_gate import evaluate_artifact_gate


def _append_log(folder: Path, message: str) -> None:
    log_path = folder / "logs" / "command-center.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(f"[{_now()}] {message}\n")


def _verify_outputs(folder: Path, outputs: list[str]) -> list[dict[str, Any]]:
    if not outputs:
        raise ValueError("Department returned no output files.")
    root = folder.resolve()
    verified: list[dict[str, Any]] = []
    for item in outputs:
        candidate = (folder / item).resolve()
        if root not in candidate.parents:
            raise ValueError(f"Output path escapes episode workspace: {item}")
        if not candidate.is_file():
            raise FileNotFoundError(f"Declared output was not created: {item}")
        if candidate.stat().st_size == 0:
            raise ValueError(f"Output file is empty: {item}")
        verified.append({
            "path": candidate.relative_to(root).as_posix(),
            "size_bytes": candidate.stat().st_size,
            "sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
        })
    return verified


def run_available_tasks(folder: Path, max_tasks: int = 12) -> dict[str, Any]:
    """Execute only registered handlers whose dependencies have passed."""
    completed: list[str] = []
    failures: list[str] = []

    # Validate the dependency graph and immutable release guard before workers run.
    preflight_manifest(_read_json(folder / "episode.json"))

    for _ in range(max_tasks):
        manifest_path = folder / "episode.json"
        manifest = _read_json(manifest_path)
        plan = build_plan(manifest)
        task_id = next((item for item in plan.ready if item in HANDLERS), None)
        if task_id is None:
            break

        task = next(item for item in manifest["tasks"] if item.get("id") == task_id)
        from .content_direction import validate_content_direction
        direction_errors = validate_content_direction(manifest)
        if direction_errors:
            raise ValueError("CONTENT DIRECTION LOCK FAILED: " + "; ".join(direction_errors))
        card = task["action_card"]
        task["worker_execution"] = {
            "master_plan_id": card["master_plan_id"], "action_card_task_id": card["worker_task_id"],
            "mission": card["mission"], "planned_steps": list(card["planned_steps"]),
            "completion_checks": list(card["completion_checks"]), "status": "STARTED", "started_at": _now(),
        }
        task["status"] = "running"
        task["attempts"] = int(task.get("attempts", 0)) + 1
        task["started_at"] = _now()
        task["error"] = None
        manifest["updated_at"] = _now()
        _write_json(manifest_path, manifest)
        _append_log(folder, f"START {task_id} master_plan={card['master_plan_id']} mission={card['mission']} planned_steps={len(card['planned_steps'])} attempt={task['attempts']}")

        try:
            outputs = HANDLERS[task_id](folder, manifest)
            verified = _verify_outputs(folder, outputs)
            # Re-read before committing status so unrelated manifest edits are not overwritten.
            manifest = _read_json(manifest_path)
            task = next(item for item in manifest["tasks"] if item.get("id") == task_id)
            task["status"] = "passed"
            task["outputs"] = [item["path"] for item in verified]
            task["output_evidence"] = verified
            if manifest.get("workstation_contract", {}).get("enforced") is True:
                task["worker_result"] = {
                    "contract_version": WORKSTATION_CONTRACT_VERSION,
                    "worker_id": task.get("worker_id", task_id),
                    "master_plan_id": task.get("action_card", {}).get("master_plan_id"),
                    "action_card_task_id": task.get("action_card", {}).get("worker_task_id"),
                    "status": "passed",
                    "outputs": [item["path"] for item in verified],
                    "evidence": [item["sha256"] for item in verified],
                }
            task["completed_at"] = _now()
            if isinstance(task.get("worker_execution"), dict):
                task["worker_execution"]["status"] = "OUTPUTS_VERIFIED"
                task["worker_execution"]["outputs_verified"] = [item["path"] for item in verified]
                task["worker_execution"]["completed_at"] = task["completed_at"]
            task["error"] = None
            manifest["updated_at"] = _now()
            _write_json(manifest_path, manifest)
            output_paths = ",".join(item["path"] for item in verified)
            _append_log(folder, f"PASS {task_id} master_plan={card['master_plan_id']} action_card={card['worker_task_id']} outputs={output_paths}")
            completed.append(task_id)
        except Exception as exc:
            manifest = _read_json(manifest_path)
            task = next(item for item in manifest["tasks"] if item.get("id") == task_id)
            detail = "".join(traceback.format_exception(exc))[-6000:]
            task["status"] = "failed"
            task["error"] = f"{type(exc).__name__}: {exc}"
            task["diagnostic_traceback"] = detail
            task["failed_at"] = _now()
            if isinstance(task.get("worker_execution"), dict):
                task["worker_execution"]["status"] = "FAILED"
                task["worker_execution"]["failure"] = task["error"]
                task["worker_execution"]["failed_at"] = task["failed_at"]
            manifest["updated_at"] = _now()
            _write_json(manifest_path, manifest)
            _append_log(folder, f"FAIL {task_id} error={task['error']}\\n{detail}")
            print(f"DEPARTMENT FAILURE [{task_id}]\\n{detail}")
            failures.append(task_id)
            break

    manifest = _read_json(folder / "episode.json")
    plan = build_plan(manifest)
    unimplemented = [item for item in plan.ready if item not in HANDLERS]
    task_states = [item.get("status") for item in manifest.get("tasks", [])]
    if task_states and all(state == "passed" for state in task_states):
        if manifest.get("workstation_contract", {}).get("enforced") is True:
            gate = evaluate_artifact_gate(folder, manifest)
            manifest["artifact_gate"] = gate
            manifest["status"] = "AWAITING_CREATOR_REVIEW" if gate["technical_verified"] else "BLOCKED"
        else:
            manifest["status"] = "AWAITING_CREATOR_REVIEW"
    elif any(state == "failed" for state in task_states):
        manifest["status"] = "BLOCKED"
    else:
        manifest["status"] = "IN_PROGRESS"
    manifest["updated_at"] = _now()
    _write_json(folder / "episode.json", manifest)
    return {
        "completed": completed,
        "failed": failures,
        "ready_unimplemented": unimplemented,
        "blocked": plan.blocked,
        "remaining_ready": list(plan.ready),
        "artifact_gate": manifest.get("artifact_gate"),
    }
