"""ROBLOX CHALLENGE PH Command Center and local task runner."""
from __future__ import annotations
import argparse
import json
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from .orchestrator import build_plan, retry_failed
from .preflight import validate_task_graph

TASKS = [
    ("story", "Story Room", []),
    ("script", "Script Room", ["story"]),
    ("assets", "Hero & World", ["script"]),
    ("camera", "Cinematography", ["assets"]),
    ("voice", "Voice Studio", ["script"]),
    ("captions", "Caption Studio", ["script", "voice"]),
    ("audio", "Music & Sound", ["script"]),
    ("thumbnail", "Thumbnail & Packaging", ["story"]),
    ("render", "Video Render", ["assets", "camera", "voice", "captions", "audio"]),
    ("visual_qa", "Visual Continuity QA", ["render"]),
    ("audio_qa", "Audio QA", ["render"]),
    ("caption_metadata_qa", "Caption & Metadata QA", ["render"]),
    ("qa", "Final Technical QA", ["visual_qa", "audio_qa", "caption_metadata_qa"]),
    ("release", "Draft Release Packaging", ["qa"]),
    ("release_gatekeeper", "Release Safety Gatekeeper", ["release"]),
    ("analytics", "Analytics & Learning", ["release_gatekeeper"]),
]
ROOT = Path("episodes")

def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return slug[:48] or "episode"

def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)

def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

def _episode_dirs() -> list[Path]:
    return sorted((p for p in ROOT.glob("E*_*") if (p / "episode.json").is_file()), reverse=True)

def _latest() -> Path:
    dirs = _episode_dirs()
    if not dirs:
        raise ValueError("Wala pang episode. Gumawa muna gamit ang create command.")
    return dirs[0]

def create_episode(title: str, duration: int, platforms: list[str], language: str, world_theme: str | None = None) -> Path:
    title = title.strip()
    if not title:
        raise ValueError("Episode title cannot be empty.")
    if not 15 <= duration <= 180:
        raise ValueError("Duration must be between 15 and 180 seconds.")
    allowed = {"youtube", "facebook", "tiktok"}
    platforms = list(dict.fromkeys(p.lower() for p in platforms))
    if not platforms or any(p not in allowed for p in platforms):
        raise ValueError("Platforms must be one or more of: youtube, facebook, tiktok.")
    if world_theme is not None and world_theme not in {"lava_obby", "underwater_temple", "sky_fortress"}:
        raise ValueError("World theme must be one of: lava_obby, underwater_temple, sky_fortress.")
    episode_id = "E" + datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:4]
    episode_number = len(_episode_dirs()) + 1
    folder = ROOT / f"{episode_id}_{_slug(title)}"
    tasks = [{"id": key, "name": name, "depends_on": deps,
              "status": "pending", "attempts": 0, "outputs": [], "error": None}
             for key, name, deps in TASKS]
    graph_errors = validate_task_graph({"tasks": tasks})
    if graph_errors:
        raise ValueError("Invalid built-in task graph: " + "; ".join(graph_errors))
    folder.mkdir(parents=True, exist_ok=False)
    for name in ("story", "script", "scenes", "assets", "voice", "captions", "audio",
                 "thumbnail", "renders/previews", "renders/final", "qa", "release", "analytics", "logs"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema_version": 1, "episode_id": episode_id, "episode_number": episode_number, "title": title,
        "created_at": _now(), "updated_at": _now(), "status": "IN_PROGRESS",
        "brief": {"duration_seconds": duration, "language": language, "world_theme": world_theme,
                  "platforms": platforms, "aspect_ratio": "9:16",
                  "resolution": "720x1280", "frame_rate": 30},
        "release": {"state": "NOT_PUBLISHED", "approval_required": True,
                    "approved": False, "platforms": {p: {"status": "NOT_STARTED"} for p in platforms}},
        "tasks": tasks,
        "human_review": {"required": True, "approved": False, "notes": []},
    }
    _write_json(folder / "episode.json", manifest)
    brief = {"episode_id": episode_id, "episode_number": episode_number, "title": title, "duration_seconds": duration,
             "language": language, "platforms": platforms, "created_at": manifest["created_at"]}
    _write_json(folder / "brief.json", brief)
    log = folder / "logs" / "command-center.log"
    log.write_text(f"[{_now()}] CREATED {episode_id}\n", encoding="utf-8")
    return folder

def status(folder: Path) -> dict:
    manifest = _read_json(folder / "episode.json")
    counts = {s: sum(1 for t in manifest["tasks"] if t["status"] == s)
              for s in ("pending", "running", "passed", "failed", "needs-review", "skipped")}
    return {"episode_id": manifest["episode_id"], "title": manifest["title"],
            "status": manifest["status"], "folder": str(folder), "tasks": counts,
            "release": manifest["release"]["state"]}

def validate(folder: Path) -> list[str]:
    errors = []
    manifest_path = folder / "episode.json"
    if not manifest_path.is_file():
        return ["Missing episode.json"]
    try:
        m = _read_json(manifest_path)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Cannot read episode.json: {exc}"]
    if not isinstance(m, dict):
        return ["Episode manifest must be a JSON object."]
    for key in ("schema_version", "episode_id", "title", "brief", "tasks", "release"):
        if key not in m: errors.append(f"Missing manifest field: {key}")
    tasks = m.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        errors.append("Task ledger must be a non-empty list.")
    else:
        valid_tasks = [task for task in tasks if isinstance(task, dict)]
        for index, task in enumerate(tasks):
            if not isinstance(task, dict):
                errors.append(f"Task at index {index} must be an object.")
        task_ids = [
            task.get("id") for task in valid_tasks
            if isinstance(task.get("id"), str) and task.get("id").strip()
            and task.get("id") == task.get("id").strip()
        ]
        ids = set(task_ids)
        if len(task_ids) != len(ids):
            errors.append("Task IDs must be unique.")
        for task in valid_tasks:
            task_id = task.get("id")
            if not isinstance(task_id, str) or not task_id.strip() or task_id != task_id.strip():
                errors.append("Task has no valid id; IDs must be non-empty and trimmed.")
            task_status = task.get("status", "pending")
            if not isinstance(task_status, str) or task_status not in {"pending", "running", "passed", "failed", "needs-review", "skipped"}:
                errors.append(f"Invalid task status: {task_id}")
            dependencies = task.get("depends_on", [])
            if not isinstance(dependencies, list):
                errors.append(f"Task dependencies must be a list: {task_id}")
                continue
            if any(not isinstance(dep, str) or not dep.strip() or dep != dep.strip() for dep in dependencies):
                errors.append(f"Task dependencies must be non-empty, trimmed IDs: {task_id}")
                continue
            if len(dependencies) != len(set(dependencies)):
                errors.append(f"Duplicate task dependencies: {task_id}")
            for dep in dependencies:
                if dep not in ids:
                    errors.append(f"Unknown or invalid dependency {dep!r} in task {task_id}")
    brief = m.get("brief")
    if not isinstance(brief, dict):
        errors.append("Episode brief must be an object.")
    else:
        duration = brief.get("duration_seconds")
        if not isinstance(duration, int) or isinstance(duration, bool) or not 15 <= duration <= 180:
            errors.append("Brief duration_seconds must be an integer from 15 to 180.")
        if brief.get("aspect_ratio") != "9:16":
            errors.append("Expected 9:16 aspect ratio.")
    release = m.get("release")
    if not isinstance(release, dict):
        errors.append("Release approval manifest must be an object.")
    else:
        release_state = release.get("state")
        if not isinstance(release_state, str) or release_state not in {"NOT_PUBLISHED", "DRAFT_ONLY"}:
            errors.append("Release state must remain DRAFT_ONLY / NOT_PUBLISHED.")
        if release.get("approval_required") is not True:
            errors.append("Publishing approval gate must remain explicitly enabled.")
        if release.get("approved") is not False:
            errors.append("Creator approval must remain false until explicit human review.")
        platform_states = release.get("platforms", {})
        if not isinstance(platform_states, dict):
            errors.append("Release platform states must be an object.")
        else:
            forbidden_states = {"UPLOADED", "SCHEDULED", "PUBLISHED", "RELEASED"}
            for platform, details in platform_states.items():
                if not isinstance(details, dict):
                    errors.append(f"Invalid release state for {platform}.")
                    continue
                platform_status = details.get("status", "NOT_STARTED")
                if not isinstance(platform_status, str):
                    errors.append(f"Invalid release status for {platform}.")
                elif platform_status.upper() in forbidden_states:
                    errors.append(f"{platform} cannot be uploaded, scheduled, or published by the workstation.")
    graph_errors = validate_task_graph(m)
    errors.extend(graph_errors)
    for name in ("story", "script", "scenes", "assets", "voice", "captions", "audio",
                 "thumbnail", "renders/previews", "renders/final", "qa", "release", "analytics", "logs"):
        if not (folder / name).is_dir(): errors.append(f"Missing workspace folder: {name}")
    return errors

def _print_status(folder: Path) -> int:
    s = status(folder)
    print(f'{s["episode_id"]} — {s["title"]}')
    print(f'Status: {s["status"]} | Release: {s["release"]}')
    print("Tasks: " + " | ".join(f"{k}={v}" for k, v in s["tasks"].items()))
    print(f'Folder: {s["folder"]}')
    return 0

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m factory", description="ROBLOX CHALLENGE PH Command Center")
    sub = parser.add_subparsers(dest="command", required=True)
    p_create = sub.add_parser("create", help="Create a new episode workspace and task ledger.")
    p_create.add_argument("--episode", required=True, help="Episode title or working title.")
    p_create.add_argument("--duration", type=int, default=35)
    p_create.add_argument("--platforms", nargs="+", default=["youtube", "facebook", "tiktok"])
    p_create.add_argument("--language", default="English")
    p_create.add_argument("--world-theme", choices=["lava_obby", "underwater_temple", "sky_fortress"], default=None, help="Explicitly route story generation to a validated world theme.")
    p_status = sub.add_parser("status", help="Show the latest or selected episode status.")
    p_status.add_argument("--episode-dir", type=Path)
    p_plan = sub.add_parser("plan", help="Show tasks ready to run and tasks waiting on dependencies.")
    p_plan.add_argument("--episode-dir", type=Path)
    p_retry = sub.add_parser("retry-failed", help="Reset failed tasks only; keep passed tasks untouched.")
    p_retry.add_argument("--episode-dir", type=Path)
    p_run = sub.add_parser("run", help="Execute registered local departments whose dependencies are passed.")
    p_run.add_argument("--episode-dir", type=Path)
    p_run.add_argument("--max-tasks", type=int, default=20)
    p_workers = sub.add_parser("workers", help="Show honest specialist worker implementation status.")
    p_validate = sub.add_parser("validate", help="Validate the latest or selected episode manifest.")
    p_validate.add_argument("--episode-dir", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "workers":
            from .departments import HANDLERS
            from .worker_registry import get_worker_registry
            registry = get_worker_registry(HANDLERS)
            for worker in registry:
                print(f"{worker['status']:7} | {worker['name']} [{worker['role_id']}]")
            partial = sum(worker["status"] == "PARTIAL" for worker in registry)
            planned = sum(worker["status"] == "PLANNED" for worker in registry)
            print(f"TOTAL: {len(registry)} roles; PARTIAL: {partial}; PLANNED: {planned}")
            return 0
        if args.command == "create":
            folder = create_episode(args.episode, args.duration, args.platforms, args.language, args.world_theme)
            print("COMMAND CENTER: EPISODE WORKSPACE CREATED")
            _print_status(folder)
            problems = validate(folder)
            if problems:
                print("VALIDATION: FAILED\n" + "\n".join(f"- {e}" for e in problems))
                return 1
            print("VALIDATION: PASSED — manifest, task ledger, and workspace folders are ready.")
            print("NOTE: Story and Script run offline; remaining departments are still being built.")
            return 0
        folder = args.episode_dir or _latest()
        if args.command == "status": return _print_status(folder)
        if args.command == "plan":
            manifest = _read_json(folder / "episode.json")
            plan = build_plan(manifest)
            print(f"ORCHESTRATOR PLAN — {manifest['episode_id']}")
            print("Ready: " + (", ".join(plan.ready) if plan.ready else "none"))
            print("Already passed (will not repeat): " + (", ".join(plan.completed) if plan.completed else "none"))
            print("Failed (use retry-failed to retry): " + (", ".join(plan.failed) if plan.failed else "none"))
            for task_id, deps in plan.blocked.items():
                print(f"Waiting: {task_id} <- {', '.join(deps)}")
            print("PLAN ONLY: no creative/render/publishing task was executed.")
            return 0
        if args.command == "retry-failed":
            manifest_path = folder / "episode.json"
            manifest = _read_json(manifest_path)
            count = retry_failed(manifest)
            manifest["updated_at"] = _now()
            _write_json(manifest_path, manifest)
            print(f"RETRY RESET: {count} failed task(s); passed tasks were preserved.")
            return 0
        if args.command == "run":
            if args.max_tasks < 1:
                raise ValueError("--max-tasks must be at least 1.")
            from .runtime import run_available_tasks
            result = run_available_tasks(folder, max_tasks=args.max_tasks)
            run_manifest = _read_json(folder / "episode.json")
            print(f"WORKSTATION RUN — {run_manifest['episode_id']}")
            print("Completed: " + (", ".join(result["completed"]) if result["completed"] else "none"))
            print("Failed: " + (", ".join(result["failed"]) if result["failed"] else "none"))
            print("Ready but not implemented yet: " + (", ".join(result["ready_unimplemented"]) if result["ready_unimplemented"] else "none"))
            if result["blocked"]:
                for task_id, deps in result["blocked"].items():
                    print(f"Waiting: {task_id} <- {', '.join(deps)}")
            print("Public upload/scheduling are not registered; release drafts remain NOT_PUBLISHED until creator review and explicit approval.")
            return 1 if result["failed"] else 0
        problems = validate(folder)
        from .preflight import validate_task_graph
        try:
            problems.extend(validate_task_graph(_read_json(folder / "episode.json")))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"Preflight could not read task manifest: {exc}")
        if problems:
            print("VALIDATION: FAILED")
            for problem in problems: print(f"- {problem}")
            return 1
        print(f"VALIDATION: PASSED — {folder}")
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"COMMAND CENTER ERROR: {exc}", file=sys.stderr)
        return 1
