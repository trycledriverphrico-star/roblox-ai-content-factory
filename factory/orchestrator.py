"""W2 dependency-aware task planning and resumable orchestration primitives."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


DEFAULT_MAX_ATTEMPTS = 2


@dataclass(frozen=True)
class Plan:
    ready: tuple[str, ...]
    blocked: dict[str, tuple[str, ...]]
    completed: tuple[str, ...]
    failed: tuple[str, ...]


def build_plan(manifest: dict[str, Any]) -> Plan:
    """Return eligible tasks without changing the manifest."""
    tasks = manifest.get("tasks", [])
    by_id = {task.get("id"): task for task in tasks if task.get("id")}
    completed = tuple(task["id"] for task in tasks if task.get("status") == "passed")
    failed = tuple(task["id"] for task in tasks if task.get("status") == "failed")
    ready = []
    blocked = {}
    for task in tasks:
        task_id = task.get("id")
        state = task.get("status", "pending")
        if not task_id or state in {"passed", "skipped", "running", "needs-review"}:
            continue
        if state not in {"pending", "failed"}:
            continue
        attempts = int(task.get("attempts", 0))
        max_attempts = int(task.get("max_attempts", DEFAULT_MAX_ATTEMPTS))
        if state == "failed" and attempts >= max_attempts:
            blocked[task_id] = ("retry_limit_exhausted",)
            continue
        waiting = tuple(
            dep for dep in task.get("depends_on", [])
            if dep not in by_id or by_id[dep].get("status") != "passed"
        )
        if waiting:
            blocked[task_id] = waiting
        else:
            ready.append(task_id)
    return Plan(tuple(ready), blocked, completed, failed)


def retry_failed(manifest: dict[str, Any]) -> int:
    """Reset failed tasks only; preserve passed tasks and all other states."""
    changed = 0
    for task in manifest.get("tasks", []):
        if task.get("status") == "failed":
            attempts = int(task.get("attempts", 0))
            max_attempts = int(task.get("max_attempts", DEFAULT_MAX_ATTEMPTS))
            if attempts >= max_attempts:
                continue
            task["status"] = "pending"
            task["error"] = None
            changed += 1
    return changed
