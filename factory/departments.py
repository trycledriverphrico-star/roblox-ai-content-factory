"""W3 local Story and Script departments.

These deterministic, offline handlers create real episode artifacts. They do not
call an external AI service, generate audio, render video, or publish content.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(content.rstrip() + "\n", encoding="utf-8")
    temp.replace(path)


def _story_data(manifest: dict[str, Any]) -> dict[str, Any]:
    title = str(manifest.get("title") or "Untitled Obby Challenge").strip()
    duration = int(manifest.get("brief", {}).get("duration_seconds", 35))
    return {
        "title": title,
        "format": "3D Obby Story",
        "logline": "A determined hero crosses a dangerous lava course, only to discover the finish is not what it seemed.",
        "premise": (
            "The hero reaches a floating obby above a vast moving lava sea. "
            "The route looks impossible, and the safe platforms behave in an unexpected way."
        ),
        "characters": [
            {"name": "Hero", "role": "A brave original block-style adventurer"},
            {"name": "The Gate", "role": "A mysterious finish marker that reveals the twist"},
        ],
        "ending": (
            "After the hero reaches the finish, the gate opens to reveal a second course "
            "rising behind it. The challenge was only the beginning."
        ),
        "duration_seconds": duration,
        "scene_beats": [
            {
                "id": "hook",
                "purpose": "Immediate danger and curiosity",
                "visual": "A wide view reveals the tiny hero standing before a narrow path above a huge animated lava sea.",
                "action": "The hero looks from the first platform to the distant finish gate.",
            },
            {
                "id": "challenge",
                "purpose": "Establish the impossible route",
                "visual": "Several floating platforms glow in sequence while the lava moves beneath them.",
                "action": "The hero starts carefully, then speeds up as the first platform begins to fade.",
            },
            {
                "id": "near_miss",
                "purpose": "Build suspense",
                "visual": "A platform drops away behind the hero as the next gap appears wider than expected.",
                "action": "The hero makes a clear jump, hangs briefly in the air, and lands on the next platform.",
            },
            {
                "id": "finish",
                "purpose": "Deliver the apparent victory",
                "visual": "The hero reaches the final platform and the finish gate lights up.",
                "action": "The hero steps through the gate as the camera pushes toward the glowing portal.",
            },
            {
                "id": "twist",
                "purpose": "Create a reason to watch the next episode",
                "visual": "The gate opens and a much taller, harder obby rises in the background.",
                "action": "The hero turns toward the new course as the screen cuts on the reveal.",
            },
        ],
    }


def run_story(folder: Path, manifest: dict[str, Any]) -> list[str]:
    story = _story_data(manifest)
    _write_json(folder / "story" / "story.json", story)
    beats = "\n".join(
        f"{i + 1}. **{beat['id'].replace('_', ' ').title()}** — {beat['visual']} "
        f"Action: {beat['action']}"
        for i, beat in enumerate(story["scene_beats"])
    )
    markdown = (
        f"# {story['title']}\n\n"
        f"**Format:** {story['format']}  \n"
        f"**Logline:** {story['logline']}\n\n"
        f"## Premise\n{story['premise']}\n\n"
        f"## Characters\n- Hero: original block-style adventurer\n"
        f"- The Gate: mysterious finish marker\n\n"
        f"## Scene beats\n{beats}\n\n"
        f"## Unexpected ending\n{story['ending']}\n"
    )
    _write_text(folder / "story" / "story.md", markdown)
    return ["story/story.json", "story/story.md"]


def run_script(folder: Path, manifest: dict[str, Any]) -> list[str]:
    story_path = folder / "story" / "story.json"
    if not story_path.is_file():
        raise FileNotFoundError("Story output is missing; script cannot be generated.")
    story = json.loads(story_path.read_text(encoding="utf-8"))
    duration = int(manifest.get("brief", {}).get("duration_seconds", story.get("duration_seconds", 35)))
    beats = story.get("scene_beats")
    if not isinstance(beats, list) or len(beats) < 3:
        raise ValueError("Story must contain at least three scene beats.")

    narration = [
        "This obby looks impossible. One wrong move, and the hero is out.",
        "The platforms are shifting above a sea of moving lava. There is no easy way across.",
        "The path disappears! The hero has to jump now... and barely makes the landing.",
        "One final leap. The finish gate is finally within reach.",
        "Wait... that is not the end. A bigger obby is rising behind the gate. The real challenge starts now!",
    ]
    # Split the requested runtime evenly, assigning any remainder to the final beat.
    count = len(beats)
    base = duration // count
    remainder = duration % count
    cursor = 0
    scenes = []
    for index, beat in enumerate(beats):
        span = base + (remainder if index == count - 1 else 0)
        start = cursor
        end = cursor + span
        cursor = end
        line = narration[index] if index < len(narration) else "Can the hero survive the next challenge?"
        scenes.append({
            "scene": index + 1,
            "beat_id": beat["id"],
            "start_seconds": start,
            "end_seconds": end,
            "visual_direction": beat["visual"],
            "action": beat["action"],
            "narration": line,
            "caption": line,
        })

    script = {
        "title": story.get("title", manifest.get("title", "Episode")),
        "language": manifest.get("brief", {}).get("language", "English"),
        "duration_seconds": duration,
        "voice_direction": "Clear, energetic female English narration; suspenseful but easy to understand.",
        "scenes": scenes,
        "full_narration": " ".join(scene["narration"] for scene in scenes),
        "production_note": "Text script only. Voice audio, captions files, music, animation, and rendering are separate tasks.",
    }
    _write_json(folder / "script" / "script.json", script)
    rows = "\n".join(
        f"| {s['scene']} | {s['start_seconds']}–{s['end_seconds']}s | {s['visual_direction']} | {s['narration']} |"
        for s in scenes
    )
    markdown = (
        f"# {script['title']} — Production Script\n\n"
        f"**Runtime:** {duration} seconds  \n"
        f"**Language:** {script['language']}  \n"
        f"**Voice direction:** {script['voice_direction']}\n\n"
        "| Scene | Time | Visual direction | Narration / caption |\n"
        "|---:|---:|---|---|\n"
        f"{rows}\n\n"
        "## Full narration\n"
        f"{script['full_narration']}\n\n"
        f"> {script['production_note']}\n"
    )
    _write_text(folder / "script" / "script.md", markdown)
    return ["script/script.json", "script/script.md"]



def run_assets(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Package the reusable, original Godot hero/world prototype for this episode."""
    import shutil

    repo_root = Path(__file__).resolve().parent.parent
    source = repo_root / "godot" / "hero_factory_prototype"
    if not (source / "project.godot").is_file() or not (source / "hero_factory.gd").is_file():
        raise FileNotFoundError("Reusable Godot hero prototype is incomplete in the repository.")

    target = folder / "assets" / "godot_project"
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns(".godot", "*.tmp", ".DS_Store"),
    )

    story_path = folder / "story" / "story.json"
    script_path = folder / "script" / "script.json"
    if not story_path.is_file() or not script_path.is_file():
        raise FileNotFoundError("Story and script outputs are required before asset packaging.")
    story = json.loads(story_path.read_text(encoding="utf-8"))
    script = json.loads(script_path.read_text(encoding="utf-8"))

    asset_manifest = {
        "episode_id": manifest.get("episode_id"),
        "title": manifest.get("title"),
        "asset_strategy": "procedural_original_geometry_and_builtin_materials",
        "source_project": "godot/hero_factory_prototype",
        "hero": {
            "type": "original_blocky_3d_character",
            "rig": ["torso", "head", "shoulders", "elbows", "hips", "knees"],
            "materials": "built-in StandardMaterial3D",
            "paid_assets_required": False,
        },
        "environment": {
            "type": "floating_obby_over_animated_lava_sea",
            "course_beats": [beat["id"] for beat in story["scene_beats"]],
            "finish_gate": True,
            "animated_lava_shader": True,
        },
        "limitations": [
            "This packages the existing reusable prototype; it does not claim a new episode-specific 3D render.",
            "On-device Godot import, visual quality, and performance still require creator verification.",
        ],
    }
    _write_json(folder / "assets" / "asset_manifest.json", asset_manifest)

    scene_plan = {
        "episode_id": manifest.get("episode_id"),
        "title": manifest.get("title"),
        "duration_seconds": script.get("duration_seconds"),
        "aspect_ratio": manifest.get("brief", {}).get("aspect_ratio", "9:16"),
        "resolution": manifest.get("brief", {}).get("resolution", "720x1280"),
        "scenes": [
            {
                "scene": item["scene"],
                "beat_id": item["beat_id"],
                "start_seconds": item["start_seconds"],
                "end_seconds": item["end_seconds"],
                "visual_direction": item["visual_direction"],
                "action": item["action"],
            }
            for item in script["scenes"]
        ],
    }
    _write_json(folder / "scenes" / "scene_plan.json", scene_plan)
    return [
        "assets/asset_manifest.json",
        "assets/godot_project/project.godot",
        "assets/godot_project/main.tscn",
        "assets/godot_project/hero_factory.gd",
        "scenes/scene_plan.json",
    ]


HANDLERS = {
    "story": run_story,
    "script": run_script,
    "assets": run_assets,
}
