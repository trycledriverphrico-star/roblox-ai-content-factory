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
from .content_direction import MASTERPLAN_ID, MASTERPLAN_PATH, build_action_card
from .production_baseline import baseline_snapshot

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
    ("qa", "Quality Assurance", ["render"]),
    ("release", "Publishing & Scheduling", ["qa"]),
    ("analytics", "Analytics & Learning", ["release"]),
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

def create_episode(title: str, duration: int, platforms: list[str], language: str) -> Path:
    title = title.strip()
    if not title:
        raise ValueError("Episode title cannot be empty.")
    if not 15 <= duration <= 180:
        raise ValueError("Duration must be between 15 and 180 seconds.")
    allowed = {"youtube", "facebook", "tiktok"}
    platforms = list(dict.fromkeys(p.lower() for p in platforms))
    if not platforms or any(p not in allowed for p in platforms):
        raise ValueError("Platforms must be one or more of: youtube, facebook, tiktok.")
    episode_id = "E" + datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:4]
    episode_number = len(_episode_dirs()) + 1
    folder = ROOT / f"{episode_id}_{_slug(title)}"
    folder.mkdir(parents=True, exist_ok=False)
    for name in ("story", "script", "scenes", "assets", "voice", "captions", "audio",
                 "thumbnail", "renders/previews", "renders/final", "qa", "release", "analytics", "logs"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    brief_data = {"duration_seconds": duration, "language": language, "platforms": platforms, "aspect_ratio": "9:16", "resolution": "720x1280", "frame_rate": 30}
    tasks = [{"id": key, "name": name, "worker_id": key, "depends_on": deps, "action_card": build_action_card(key, title, brief_data), "status": "pending", "attempts": 0, "outputs": [], "error": None} for key, name, deps in TASKS]
    manifest = {
        "schema_version": 2, "workstation_contract": {"version": "1.0", "enforced": True},
        "production_baseline": baseline_snapshot(), "episode_id": episode_id, "episode_number": episode_number, "title": title,
        "created_at": _now(), "updated_at": _now(), "status": "IN_PROGRESS",
        "brief": brief_data,
        "content_direction": {"master_plan_id": MASTERPLAN_ID, "master_plan_path": MASTERPLAN_PATH, "status": "LOCKED", "episode_title": title, "worker_action_cards": {task["id"]: task["action_card"] for task in tasks}},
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
    for key in ("schema_version", "episode_id", "title", "brief", "tasks", "release"):
        if key not in m: errors.append(f"Missing manifest field: {key}")
    if not isinstance(m.get("tasks"), list) or not m.get("tasks"):
        errors.append("Task ledger must be a non-empty list.")
    else:
        ids = {t.get("id") for t in m["tasks"]}
        for t in m["tasks"]:
            if t.get("status") not in {"pending", "running", "passed", "failed", "needs-review", "skipped"}:
                errors.append(f"Invalid task status: {t.get('id')}")
            for dep in t.get("depends_on", []):
                if dep not in ids: errors.append(f"Unknown dependency {dep} in task {t.get('id')}")
    brief = m.get("brief", {})
    if not isinstance(brief.get("duration_seconds"), int) or not 15 <= brief["duration_seconds"] <= 180:
        errors.append("Brief duration_seconds must be an integer from 15 to 180.")
    if brief.get("aspect_ratio") != "9:16": errors.append("Expected 9:16 aspect ratio.")
    if not m.get("release", {}).get("approval_required", False):
        errors.append("Publishing approval gate must remain enabled.")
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
    p_status = sub.add_parser("status", help="Show the latest or selected episode status.")
    p_status.add_argument("--episode-dir", type=Path)
    p_plan = sub.add_parser("plan", help="Show tasks ready to run and tasks waiting on dependencies.")
    p_plan.add_argument("--episode-dir", type=Path)
    p_retry = sub.add_parser("retry-failed", help="Reset failed tasks only; keep passed tasks untouched.")
    p_retry.add_argument("--episode-dir", type=Path)
    p_run = sub.add_parser("run", help="Execute registered local departments whose dependencies are passed.")
    p_run.add_argument("--episode-dir", type=Path)
    p_run.add_argument("--max-tasks", type=int, default=12)
    p_workers = sub.add_parser("workers", help="Show honest specialist worker implementation status.")
    p_specialist = sub.add_parser("specialist-run", help="Run one dedicated specialist against the latest or selected episode.")
    p_specialist.add_argument("--worker", required=True, choices=["executive_producer", "research_analyst", "code_preflight", "safe_patcher", "audio_qa", "production_baseline_guard", "episode_hero_identity_designer", "video_reuse_auditor"])
    p_specialist.add_argument("--episode-dir", type=Path)
    p_validate = sub.add_parser("validate", help="Validate the latest or selected episode manifest.")
    p_validate.add_argument("--episode-dir", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "workers":
            from .departments import HANDLERS
            from .worker_registry import get_worker_registry
            from .specialist_workers import SPECIALIST_HANDLERS
            registry = get_worker_registry(HANDLERS, SPECIALIST_HANDLERS)
            for worker in registry:
                print(f"{worker['status']:7} | {worker['name']} [{worker['role_id']}]")
            partial = sum(worker["status"] == "PARTIAL" for worker in registry)
            planned = sum(worker["status"] == "PLANNED" for worker in registry)
            active = sum(worker["status"] == "ACTIVE" for worker in registry)
            print(f"TOTAL: {len(registry)} roles; ACTIVE: {active}; PARTIAL: {partial}; PLANNED: {planned}")
            return 0
        if args.command == "create":
            folder = create_episode(args.episode, args.duration, args.platforms, args.language)
            print("COMMAND CENTER: EPISODE WORKSPACE CREATED")
            _print_status(folder)
            problems = validate(folder)
            if problems:
                print("VALIDATION: FAILED\n" + "\n".join(f"- {e}" for e in problems))
                return 1
            print("VALIDATION: PASSED — manifest, task ledger, and workspace folders are ready.")
            print("NOTE: Story and Script run offline; remaining departments are still being built.")
            return 0
        if args.command == "specialist-run":
            from .specialist_workers import SPECIALIST_HANDLERS
            import hashlib
            folder = args.episode_dir or _latest()
            manifest = _read_json(folder / "episode.json")
            handler = SPECIALIST_HANDLERS[args.worker]
            outputs = handler(folder, manifest)
            verified = []
            for relative in outputs:
                path = (folder / relative).resolve()
                if folder.resolve() not in path.parents or not path.is_file() or path.stat().st_size == 0:
                    raise ValueError(f"Specialist output failed integrity check: {relative}")
                verified.append({"path": relative, "size_bytes": path.stat().st_size,
                                 "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
            runs = manifest.setdefault("specialist_runs", [])
            runs.append({"worker_id": args.worker, "status": "OUTPUTS_VERIFIED",
                         "outputs": verified, "release_state": "DRAFT_ONLY"})
            manifest["release"] = manifest.get("release", {})
            manifest["release"]["state"] = "NOT_PUBLISHED"
            manifest["release"]["approval_required"] = True
            manifest["release"]["approved"] = False
            manifest["updated_at"] = _now()
            _write_json(folder / "episode.json", manifest)
            print(f"SPECIALIST: {args.worker} | OUTPUTS VERIFIED: {len(verified)} | RELEASE: NOT_PUBLISHED")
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
