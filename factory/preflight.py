"""Fail-fast structural preflight for the episode task graph."""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

from factory.worker_contract import validate_worker_result
from factory.content_direction import validate_content_direction
from factory.production_baseline import validate_baseline


ALLOWED_TASK_STATES = {"pending", "running", "passed", "failed", "needs-review", "skipped"}


def validate_task_graph(manifest: dict[str, Any]) -> list[str]:
    """Validate task identity, dependencies, states, and acyclic execution order."""
    errors: list[str] = []
    errors.extend(validate_content_direction(manifest))
    errors.extend(validate_baseline(manifest))
    tasks = manifest.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        return ["Task ledger must be a non-empty list."]

    by_id: dict[str, dict[str, Any]] = {}
    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            errors.append(f"Task at index {index} must be an object.")
            continue
        task_id = task.get("id")
        if not isinstance(task_id, str) or not task_id.strip():
            errors.append(f"Task at index {index} has no valid id.")
            continue
        if task_id in by_id:
            errors.append(f"Duplicate task id: {task_id}")
        by_id[task_id] = task
        if task.get("status", "pending") not in ALLOWED_TASK_STATES:
            errors.append(f"Task {task_id} has invalid status: {task.get('status')}")
        contracted = manifest.get("workstation_contract", {}).get("enforced") is True
        if contracted and task.get("status") == "passed" and "worker_result" not in task:
            errors.append(f"Task {task_id}: contracted passed task requires worker_result.")
        if "worker_result" in task:
            errors.extend(f"Task {task_id}: {error}" for error in validate_worker_result(
                task.get("worker_result"), task.get("worker_id")
            ))
        deps = task.get("depends_on", [])
        if not isinstance(deps, list) or any(not isinstance(dep, str) for dep in deps):
            errors.append(f"Task {task_id} dependencies must be a list of task IDs.")

    if errors:
        return errors

    indegree = {task_id: 0 for task_id in by_id}
    children: dict[str, list[str]] = defaultdict(list)
    for task_id, task in by_id.items():
        for dep in task.get("depends_on", []):
            if dep not in by_id:
                errors.append(f"Task {task_id} depends on unknown task {dep}.")
                continue
            if dep == task_id:
                errors.append(f"Task {task_id} cannot depend on itself.")
                continue
            indegree[task_id] += 1
            children[dep].append(task_id)

    if errors:
        return errors

    queue = deque(task_id for task_id, degree in indegree.items() if degree == 0)
    visited = 0
    while queue:
        task_id = queue.popleft()
        visited += 1
        for child in children[task_id]:
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)
    if visited != len(by_id):
        cyclic = sorted(task_id for task_id, degree in indegree.items() if degree > 0)
        errors.append("Task dependency cycle detected: " + ", ".join(cyclic))
    return errors


def preflight_manifest(manifest: dict[str, Any]) -> None:
    """Raise a precise error before any worker runs when the graph is unsafe."""
    errors = validate_task_graph(manifest)
    if errors:
        raise ValueError("WORKSTATION PREFLIGHT FAILED:\n- " + "\n- ".join(errors))
    release = manifest.get("release", {})
    if isinstance(release, dict) and release.get("state") not in (None, "NOT_PUBLISHED", "DRAFT_ONLY"):
        raise ValueError("WORKSTATION PREFLIGHT FAILED: release state must remain DRAFT_ONLY / NOT_PUBLISHED.")
    if isinstance(release, dict) and release.get("approval_required") is False:
        raise ValueError("WORKSTATION PREFLIGHT FAILED: creator approval gate cannot be disabled.")
