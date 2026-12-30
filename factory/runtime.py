"""W3 execution loop for registered local departments."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import hashlib
import traceback
from typing import Any

from .command_center import _now, _read_json, _write_json
from .departments import HANDLERS
from .orchestrator import build_plan
from .preflight import preflight_manifest


MAX_PARALLEL_DEPARTMENTS = 3


def _append_log(folder: Path, message: str) -> None:
    log_path = folder / "logs" / "command-center.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(f"[{_now()}] {message}\\n")


def _sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Hash large render artifacts with bounded memory instead of loading them whole."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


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
            "sha256": _sha256_file(candidate),
        })
    return verified


def _run_one(folder: Path, task_id: str, manifest_snapshot: dict[str, Any]) -> list[str]:
    """Run a department against a read-only snapshot; handlers own distinct output folders."""
    return HANDLERS[task_id](folder, manifest_snapshot)


def run_available_tasks(
    folder: Path,
    max_tasks: int = 12,
    max_workers: int = MAX_PARALLEL_DEPARTMENTS,
) -> dict[str, Any]:
    """Run independent ready departments concurrently; keep the heavy render single-slot."""
    if max_tasks < 1:
        raise ValueError("max_tasks must be at least 1.")
    if not 1 <= max_workers <= MAX_PARALLEL_DEPARTMENTS:
        raise ValueError(f"max_workers must be between 1 and {MAX_PARALLEL_DEPARTMENTS}.")
    completed: list[str] = []
    failures: list[str] = []
    started_count = 0

    # Validate the dependency graph and immutable release guard before workers run.
    preflight_manifest(_read_json(folder / "episode.json"))

    while started_count < max_tasks:
        manifest_path = folder / "episode.json"
        manifest = _read_json(manifest_path)
        plan = build_plan(manifest)
        ready = [task_id for task_id in plan.ready if task_id in HANDLERS]
        if not ready:
            break

        # Render is deliberately isolated: no other department overlaps the heavy Godot job.
        batch_size = 1 if "render" in ready else max_workers
        batch = ready[:min(batch_size, max_tasks - started_count)]
        task_by_id = {task["id"]: task for task in manifest["tasks"]}
        for task_id in batch:
            task = task_by_id[task_id]
            task["status"] = "running"
            task["attempts"] = int(task.get("attempts", 0)) + 1
            task["started_at"] = _now()
            task["error"] = None
            _append_log(folder, f"START {task_id} attempt={task['attempts']}")
        manifest["updated_at"] = _now()
        _write_json(manifest_path, manifest)
        started_count += len(batch)

        # Workers receive one immutable-in-practice snapshot. Only this coordinator
        # thread updates episode.json, preventing lost updates between parallel tasks.
        results: dict[str, tuple[list[dict[str, Any]] | None, Exception | None]] = {}
        with ThreadPoolExecutor(max_workers=len(batch), thread_name_prefix="factory-dept") as pool:
            futures = {pool.submit(_run_one, folder, task_id, manifest): task_id for task_id in batch}
            for future in as_completed(futures):
                task_id = futures[future]
                try:
                    outputs = future.result()
                    results[task_id] = (_verify_outputs(folder, outputs), None)
                except Exception as exc:
                    results[task_id] = (None, exc)

        # Commit all results in deterministic DAG order, including successful peers
        # when one task in the same batch fails. Then stop before dependent work.
        manifest = _read_json(manifest_path)
        for task_id in batch:
            task = next(item for item in manifest["tasks"] if item.get("id") == task_id)
            verified, error = results[task_id]
            if error is None:
                assert verified is not None
                task["status"] = "passed"
                task["outputs"] = [item["path"] for item in verified]
                task["output_evidence"] = verified
                task["completed_at"] = _now()
                task["error"] = None
                output_paths = ",".join(item["path"] for item in verified)
                _append_log(folder, f"PASS {task_id} outputs={output_paths}")
                completed.append(task_id)
            else:
                detail = "".join(traceback.format_exception(error))[-6000:]
                task["status"] = "failed"
                task["error"] = f"{type(error).__name__}: {error}"
                task["diagnostic_traceback"] = detail
                task["failed_at"] = _now()
                _append_log(folder, f"FAIL {task_id} error={task['error']}\\n{detail}")
                print(f"DEPARTMENT FAILURE [{task_id}]\\n{detail}")
                failures.append(task_id)
        manifest["updated_at"] = _now()
        _write_json(manifest_path, manifest)
        if failures:
            break

    manifest = _read_json(folder / "episode.json")
    plan = build_plan(manifest)
    unimplemented = [item for item in plan.ready if item not in HANDLERS]
    task_states = [item.get("status") for item in manifest.get("tasks", [])]
    if task_states and all(state == "passed" for state in task_states):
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
    }
