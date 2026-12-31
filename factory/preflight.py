"""Fail-fast structural preflight for the episode task graph."""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any


ALLOWED_TASK_STATES = {"pending", "running", "passed", "failed", "needs-review", "skipped"}


def validate_task_graph(manifest: dict[str, Any]) -> list[str]:
    """Validate task identity, dependencies, states, and acyclic execution order."""
    if not isinstance(manifest, dict):
        return ["Episode manifest must be a JSON object."]
    errors: list[str] = []
    tasks = manifest.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        return ["Task ledger must be a non-empty list."]

    by_id: dict[str, dict[str, Any]] = {}
    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            errors.append(f"Task at index {index} must be an object.")
            continue
        task_id = task.get("id")
        if not isinstance(task_id, str) or not task_id.strip() or task_id != task_id.strip():
            errors.append(f"Task at index {index} has no valid id (IDs must be non-empty and trimmed).")
            continue
        if task_id in by_id:
            errors.append(f"Duplicate task id: {task_id}")
        by_id[task_id] = task
        task_status = task.get("status", "pending")
        if not isinstance(task_status, str) or task_status not in ALLOWED_TASK_STATES:
            errors.append(f"Task {task_id} has invalid status: {task.get('status')}")
        deps = task.get("depends_on", [])
        if not isinstance(deps, list) or any(
            not isinstance(dep, str) or not dep.strip() or dep != dep.strip() for dep in deps
        ):
            errors.append(f"Task {task_id} dependencies must be a list of non-empty, trimmed task IDs.")
        elif len(deps) != len(set(deps)):
            errors.append(f"Task {task_id} contains duplicate dependencies.")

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
    release = manifest.get("release")
    if not isinstance(release, dict):
        raise ValueError("WORKSTATION PREFLIGHT FAILED: release approval manifest is missing or invalid.")
    release_state = release.get("state")
    if not isinstance(release_state, str) or release_state not in {"NOT_PUBLISHED", "DRAFT_ONLY"}:
        raise ValueError("WORKSTATION PREFLIGHT FAILED: release state must remain DRAFT_ONLY / NOT_PUBLISHED.")
    if release.get("approval_required") is not True:
        raise ValueError("WORKSTATION PREFLIGHT FAILED: approval gate cannot be disabled; explicit creator approval is required.")
    if release.get("approved") is not False:
        raise ValueError("WORKSTATION PREFLIGHT FAILED: creator approval must remain false until explicit human review.")
    platform_states = release.get("platforms", {})
    if not isinstance(platform_states, dict):
        raise ValueError("WORKSTATION PREFLIGHT FAILED: release platform states must be an object.")
    forbidden_states = {"UPLOADED", "SCHEDULED", "PUBLISHED", "RELEASED"}
    for platform, details in platform_states.items():
        if not isinstance(details, dict):
            raise ValueError(f"WORKSTATION PREFLIGHT FAILED: invalid release state for {platform}.")
        platform_status = details.get("status", "NOT_STARTED")
        if not isinstance(platform_status, str):
            raise ValueError(f"WORKSTATION PREFLIGHT FAILED: invalid release status for {platform}.")
        if platform_status.upper() in forbidden_states:
            raise ValueError(f"WORKSTATION PREFLIGHT FAILED: {platform} cannot be uploaded, scheduled, or published by the workstation.")
