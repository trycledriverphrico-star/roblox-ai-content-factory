"""W3 execution loop for registered local departments."""
from __future__ import annotations

from pathlib import Path
import json
import hashlib
import traceback
from typing import Any

from .command_center import _now, _read_json, _write_json
from .departments import HANDLERS
from .orchestrator import build_plan
from .preflight import preflight_manifest
from .worker_contract import WORKSTATION_CONTRACT_VERSION
from .artifact_gate import evaluate_artifact_gate
from .specialist_workers import SPECIALIST_HANDLERS
from .production_baseline import run_production_baseline_guard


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



_SPECIALIST_PREREQUISITES = {
    "research_analyst": "story",
    "executive_producer": "script",
    "code_preflight": "script",
    "safe_patcher": "qa",
    "audio_qa": "render",
    "episode_hero_identity_designer": "assets",
    "video_reuse_auditor": "qa",
}


def _run_eligible_specialists(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Run each dedicated specialist automatically once its production evidence exists."""
    completed: list[str] = []
    task_states = {item.get("id"): item.get("status") for item in manifest.get("tasks", [])}
    runs = manifest.setdefault("specialist_runs", [])
    for worker_id, prerequisite in _SPECIALIST_PREREQUISITES.items():
        if task_states.get(prerequisite) != "passed":
            continue
        if any(item.get("worker_id") == worker_id
               for item in runs if isinstance(item, dict)):
            continue
        try:
            outputs = SPECIALIST_HANDLERS[worker_id](folder, manifest)
            verified = _verify_outputs(folder, outputs)
            report_path = folder / outputs[0]
            report = json.loads(report_path.read_text(encoding="utf-8"))
            report_status = report.get("status") or report.get("research_status") or "RECORDED"
            if worker_id == "research_analyst" and report.get("originality_audit", {}).get("status") == "POTENTIAL_DUPLICATE_REQUIRES_REVISION":
                raise ValueError("Originality gate blocked: story duplicates an approved episode reference and must be revised.")
            if worker_id == "audio_qa" and report_status in {"FAILED", "BLOCKED_NO_AUDIO"}:
                raise ValueError(f"Audio QA did not pass: {report_status}")
            if worker_id == "episode_hero_identity_designer" and report_status != "METADATA_CHECKS_PASSED_REQUIRES_VISUAL_ORIGINALITY_REVIEW":
                failed_checks = [name for name, passed in report.get("checks", {}).items() if passed is not True]
                raise ValueError(f"Episode hero identity gate blocked: {report_status}; failed_checks={failed_checks}")
            if worker_id == "video_reuse_auditor" and report_status != "PIXEL_COMPARISON_PASSED_REQUIRES_SEMANTIC_REVIEW":
                raise ValueError(f"Rendered video reuse gate blocked: {report_status}")
            runs.append({
                "worker_id": worker_id,
                "status": "OUTPUTS_VERIFIED",
                "report_status": report_status,
                "outputs": verified,
                "release_state": "DRAFT_ONLY",
                "trigger": "automatic_production_runtime",
                "prerequisite": prerequisite,
            })
            completed.append(worker_id)
            _append_log(folder, f"SPECIALIST PASS {worker_id} report_status={report_status}")
        except Exception as exc:
            runs.append({
                "worker_id": worker_id,
                "status": "FAILED",
                "failure": f"{type(exc).__name__}: {exc}",
                "release_state": "DRAFT_ONLY",
                "trigger": "automatic_production_runtime",
                "prerequisite": prerequisite,
            })
            _append_log(folder, f"SPECIALIST FAIL {worker_id} error={type(exc).__name__}: {exc}")
            print(f"SPECIALIST FAILURE [{worker_id}]: {type(exc).__name__}: {exc}")
    release = manifest.setdefault("release", {})
    release["state"] = "NOT_PUBLISHED"
    release["approval_required"] = True
    release["approved"] = False
    return completed


def run_available_tasks(folder: Path, max_tasks: int = 12) -> dict[str, Any]:
    """Execute only registered handlers whose dependencies have passed."""
    completed: list[str] = []
    specialists_completed: list[str] = []
    failures: list[str] = []

    # Validate the dependency graph and immutable release guard before workers run.
    initial_manifest = _read_json(folder / "episode.json")
    preflight_manifest(initial_manifest)
    if initial_manifest.get("workstation_contract", {}).get("enforced") is True:
        guard_outputs = run_production_baseline_guard(folder, initial_manifest)
        guard_verified = _verify_outputs(folder, guard_outputs)
        initial_manifest.setdefault("specialist_runs", []).append({
            "worker_id": "production_baseline_guard", "status": "OUTPUTS_VERIFIED",
            "outputs": guard_verified, "release_state": "DRAFT_ONLY", "trigger": "mandatory_preflight"
        })
        initial_manifest["production_baseline_guard"] = {
            "status": "PASSED", "baseline_version": initial_manifest["production_baseline"]["version"],
            "report": guard_outputs[0]
        }
        _write_json(folder / "episode.json", initial_manifest)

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
            latest_manifest = _read_json(manifest_path)
            specialists_completed.extend(_run_eligible_specialists(folder, latest_manifest))
            _write_json(manifest_path, latest_manifest)
            failed_originality = any(
                item.get("worker_id") == "research_analyst" and item.get("status") == "FAILED"
                for item in latest_manifest.get("specialist_runs", []) if isinstance(item, dict)
            )
            if failed_originality:
                raise ValueError("Originality gate failed; downstream production is blocked until the story is revised.")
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
    specialists_completed.extend(_run_eligible_specialists(folder, manifest))
    _write_json(folder / "episode.json", manifest)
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
        "specialists_completed": sorted({item.get("worker_id") for item in manifest.get("specialist_runs", []) if isinstance(item, dict) and item.get("status") == "OUTPUTS_VERIFIED" and item.get("trigger") == "automatic_production_runtime"}),
        "failed": failures,
        "ready_unimplemented": unimplemented,
        "blocked": plan.blocked,
        "remaining_ready": list(plan.ready),
        "artifact_gate": manifest.get("artifact_gate"),
    }
