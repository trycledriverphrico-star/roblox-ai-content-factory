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
    # The Episode 2 production title is explicitly routed to a new underwater
    # temple world; the Godot renderer consumes this theme profile, not just text.
    # World selection must be explicit or semantically named; generic challenge
    # titles must never silently replay the approved Episode 2 underwater world.
    requested_theme = str(manifest.get("world_theme") or manifest.get("brief", {}).get("world_theme") or "").strip().lower()
    title_key = title.lower()
    episode_number_value = manifest.get("episode_number", manifest.get("brief", {}).get("episode_number"))
    episode_number = int(episode_number_value) if episode_number_value is not None else None
    # Legacy explicit IDs such as EPISODE_3 remain supported. Generated IDs
    # like E20261230_123456_abcd are timestamps, not episode ordinals.
    if episode_number is None:
        import re
        episode_match = re.fullmatch(r"(?:episode|ep)[_-]?(\d+)", str(manifest.get("episode_id", "")).lower())
        episode_number = int(episode_match.group(1)) if episode_match else None
    sky_fortress = (
        requested_theme == "sky_fortress"
        or "sky fortress" in title_key
        or "wind citadel" in title_key
        or "last wind beacon" in title_key
        or "sky island rescue" in title_key
    )
    underwater = (
        requested_theme == "underwater_temple"
        or "underwater" in title_key
        or "sunken temple" in title_key
        or "tidal pearl" in title_key
    )
    seven_doors = (
        requested_theme == "seven_doors"
        or "7 doors" in title_key
        or "seven doors" in title_key
        or "safe path" in title_key
    )
    if requested_theme in {"lava_obby", "underwater_temple", "sky_fortress"} and seven_doors:
        raise ValueError("Episode title and explicit world theme do not match; refusing cross-episode course reuse.")
    if episode_number is not None and episode_number >= 4 and not (episode_number == 4 and seven_doors):
        raise ValueError("New episode blocked: this episode number requires its own separately validated world/course renderer.")
    if episode_number == 4 and not seven_doors:
        raise ValueError("Episode 4 is reserved for the separately validated Seven Doors world.")
    if episode_number == 3 and not sky_fortress:
        sky_fortress = True
    if episode_number == 3 and underwater:
        raise ValueError("Episode 3 cannot reuse the approved underwater temple world.")
    if requested_theme and requested_theme not in {"lava_obby", "underwater_temple", "sky_fortress", "seven_doors"}:
        raise ValueError(f"Unsupported world theme: {requested_theme}")
    if seven_doors:
        return {
            "title": "7 DOORS, 1 SAFE PATH!",
            "format": "3D Symbol-Pattern Guessing Obby",
            "world_theme": "seven_doors",
            "logline": "An original RCPH pathfinder reads a repeating symbol clue and crosses a seven-gate floating obby to reach the finish.",
            "premise": "Seven original floating gates each display a symbol clue. The hero notices an alternating circle-star pattern, tests the safe route, reacts when two gates swap positions, and follows the pattern to the finish. Wrong choices trigger harmless cartoon bounce-back effects at a checkpoint; no realistic danger is shown.",
            "characters": [
                {"name": "RCPH Pathfinder", "role": "An original cheerful block-style hero with the channel's compact RCPH chest identity."},
                {"name": "Seven Symbol Gates", "role": "Original floating doors with circle, star and diamond clues that reveal a repeating safe-path pattern."},
                {"name": "Checkpoint Spark", "role": "A friendly cyan marker that safely returns the hero to the last platform after a wrong guess."},
            ],
            "ending": "The seventh gate glows cyan as the hero reaches the finish arch and celebrates solving the pattern.",
            "duration_seconds": duration,
            "scene_beats": [
                {"id": "hook", "purpose": "Reveal the seven-door mystery", "visual": "A fast portrait push-in reveals seven original floating gates, each with a distinct glowing symbol; the RCPH pathfinder points toward the first clue.", "action": "The hero plants both feet, leans forward with anticipation, points at the sequence, then takes a confident first step.", "activity": "discover", "motion_state": "inspect"},
                {"id": "pattern_scan", "purpose": "Read the repeating symbol clue", "visual": "A close readable rack-focus isolates circle, star, circle above three differently shaped gate frames.", "action": "The hero turns head and shoulders between symbols, counts the sequence on fingers, and nods after recognizing the repeat.", "activity": "observe_and_reason", "motion_state": "inspect"},
                {"id": "first_crossing", "purpose": "Commit to the first safe gate", "visual": "The matching cyan route illuminates while decoy symbols dim; the hero remains fully visible against the gate.", "action": "The hero crouches, swings arms, pushes off, travels through a clear airborne arc, lands with bent knees and recovers balance on the matching tile.", "activity": "precision_jump", "motion_state": "jump"},
                {"id": "gate_shuffle", "purpose": "React when the puzzle changes", "visual": "Two gate panels glide laterally on visible tracks while the symbol clue stays fixed overhead.", "action": "The hero takes two quick grounded steps, pivots on a planted foot, tracks the moving gate with the head, then resets stance without sliding.", "activity": "react_and_reorient", "motion_state": "turn"},
                {"id": "decoy_checkpoint", "purpose": "Show a harmless wrong-choice consequence", "visual": "A violet decoy flashes, then a soft cloud-and-spark checkpoint effect appears; no injury or realistic danger.", "action": "The hero makes a brief surprised recoil, bounces gently onto the checkpoint pad, absorbs the landing through knees and arms, then stands and rechecks the clue.", "activity": "recover_and_learn", "motion_state": "recover"},
                {"id": "final_sequence", "purpose": "Apply the pattern across the last gates", "visual": "The final three symbols illuminate in sequence and a cyan path traces toward the finish arch.", "action": "The hero accelerates for two distinct steps, performs a clear take-off and landing, turns through the final open gate, and decelerates naturally.", "activity": "sequence_platforming", "motion_state": "run"},
                {"id": "victory_reveal", "purpose": "Reveal the completed safe path", "visual": "All seven symbols connect into the solved pattern; the finish arch opens with restrained cyan-purple light and a clean hero silhouette.", "action": "The hero reaches the finish deck, plants both feet, looks back at the completed route, raises both arms and gives a joyful thumbs-up.", "activity": "solve_and_celebrate", "motion_state": "dance"},
            ],
            "activity_variety": {"required_distinct_activities": 7, "jumping_is_optional_not_default": False},
        }
    if sky_fortress:
        return {
            "title": "THE LAST WIND BEACON: SKY ISLAND RESCUE",
            "format": "3D Sky Island Mystery Adventure",
            "world_theme": "sky_fortress",
            "logline": "A new sky explorer must restore a fading floating island by finding wind keys, solving an ancient control puzzle, and reigniting its beacon.",
            "premise": "A floating island is slowly losing its light. A fresh explorer follows a mysterious map, searches for three wind keys, solves the beacon console, and rides a rising wind lift to restore the island. The story is built around discovery, collecting, puzzle-solving and a satisfying reveal—not repeated jumping.",
            "characters": [
                {"name": "Hero", "role": "An original cheerful sky-island explorer with an episode-specific face, hair silhouette, outfit and gear"},
                {"name": "Cloud Sprites", "role": "Tiny friendly island helpers who appear after the beacon is restored"},
                {"name": "Wind Beacon", "role": "A fading ancient machine that keeps the floating island bright and stable"},
            ],
            "ending": "The beacon shines again, revealing a hidden sky garden where friendly cloud sprites welcome the hero.",
            "duration_seconds": duration,
            "scene_beats": [
                {"id": "hook", "purpose": "Discover the fading sky island", "visual": "A cinematic aerial reveal shows a floating island, a dim wind beacon, drifting clouds and a sealed sky-garden gate.", "action": "The hero unfolds a glowing map, studies the failing beacon and spots three missing wind-key symbols.", "activity": "explore", "motion_state": "inspect"},
                {"id": "challenge", "purpose": "Find the three wind keys", "visual": "Three wind keys glow in separate island stations beside banners, cloud bridges and turning weather vanes.", "action": "The hero searches each station, collects the three keys and checks them off on the map.", "activity": "collect_items", "motion_state": "collect"},
                {"id": "near_miss", "purpose": "Solve the beacon control puzzle", "visual": "A large wind-console displays three rotating symbols while cyan wind rings pulse around the dormant beacon.", "action": "The hero turns the console dials to match the three key symbols, then watches the beacon begin to glow.", "activity": "solve_puzzle", "motion_state": "interact"},
                {"id": "finish", "purpose": "Ride the wind lift to the beacon", "visual": "A rising wind lift carries the hero past rotating wind gates toward the beacon platform above the clouds.", "action": "The hero steps onto the wind lift, holds the rail and rides upward to the beacon platform.", "activity": "ride_lift", "motion_state": "climb"},
                {"id": "twist", "purpose": "Reveal the hidden sky garden", "visual": "The restored beacon illuminates a secret garden filled with glowing flowers and tiny friendly cloud sprites.", "action": "The cloud sprites emerge and wave as the hero celebrates with a joyful dance and thumbs-up.", "activity": "discover_and_celebrate", "motion_state": "dance"},
            ],
            "activity_variety": {"required_distinct_activities": 4, "jumping_is_optional_not_default": True},
        }
    if underwater:
        return {
            "title": "THE SUNKEN TEMPLE OBBY",
            "format": "3D Underwater Temple Obby Story",
            "world_theme": "underwater_temple",
            "logline": "A cheerful deep-sea explorer navigates ancient ruins, twisting kelp and pearl-powered trials.",
            "premise": "Far below the ocean surface, the hero enters a forgotten temple. Stepped stone ruins, kelp corridors and pearl gates form a route unlike the previous lava obby.",
            "characters": [
                {"name": "Hero", "role": "An original deep-sea explorer with a golden diving helmet and teal expedition suit"},
                {"name": "Pearl Gate", "role": "An ancient temple finish portal powered by a glowing pearl"},
            ],
            "ending": "The pearl gate awakens as the explorer reaches the temple chamber and celebrates a successful expedition.",
            "duration_seconds": duration,
            "scene_beats": [
                {"id": "hook", "purpose": "Reveal a mysterious new world", "visual": "A wide underwater reveal shows the explorer before ancient stepped temple ruins and a glowing pearl gate.", "action": "The explorer surveys the submerged route and prepares to dive into the ruins."},
                {"id": "challenge", "purpose": "Navigate the temple entrance", "visual": "The hero crosses staggered stone steps beneath carved arches as bubbles rise through shafts of blue light.", "action": "The explorer hops between uneven stone landings and passes beneath the first ancient arch."},
                {"id": "near_miss", "purpose": "Overcome a living obstacle maze", "visual": "Tall kelp fronds and branching coral form a twisting corridor around the temple pillars.", "action": "The explorer weaves through the kelp maze and clears a coral-lined gap."},
                {"id": "finish", "purpose": "Reach the pearl chamber", "visual": "A sequence of pearl-lit stepping stones leads to a monumental double-door chamber guarded by a giant pearl.", "action": "The explorer makes the final leap and touches down before the pearl gate."},
                {"id": "twist", "purpose": "Celebrate the completed expedition", "visual": "The temple pearl glows, the ancient doors illuminate, and the explorer celebrates in the underwater victory chamber.", "action": "The explorer raises both arms as bubbles and cyan-purple light fill the temple entrance."},
            ],
        }
    return {
        "title": title,
        "format": "3D Adventure Challenge Story",
        "world_theme": "lava_obby",
        "logline": "A clever adventurer explores a volcanic workshop, gathers energy crystals, solves a control puzzle, rides a moving lift, and opens the finish gate.",
        "premise": "Inside a volcanic adventure workshop, the hero must explore ancient machinery, collect three glowing crystals, restore a control console, cross a moving cargo lift, and unlock the exit. The challenge is about discovery, timing, and problem-solving—not a sequence of jumps.",
        "characters": [
            {"name": "Hero", "role": "A fresh episode-specific adventurer with a distinct face, hair silhouette, headgear, outfit and gear"},
            {"name": "Workshop Keeper", "role": "A friendly guide represented by a glowing hologram"},
        ],
        "ending": "The restored workshop powers the exit gate. The hero celebrates as the volcanic machinery lights up in cyan and gold.",
        "duration_seconds": duration,
        "scene_beats": [
            {"id": "hook", "purpose": "Explore a mysterious workshop", "visual": "A cinematic reveal shows a volcanic workshop with giant gears, suspended chains, crystal lamps and a sealed exit gate.", "action": "The hero walks in, studies a holographic map and points toward the crystal stations.", "activity": "explore", "motion_state": "inspect"},
            {"id": "challenge", "purpose": "Collect energy crystals", "visual": "Three bright energy crystals glow in separate workshop alcoves beside turning machinery.", "action": "The hero searches the alcoves, picks up the crystals one by one and places them in a glowing carry case.", "activity": "collect_items", "motion_state": "collect"},
            {"id": "near_miss", "purpose": "Solve the power-control puzzle", "visual": "A large mechanical console displays three rotating symbols while gears and indicator lights react to each selection.", "action": "The hero turns the console dials into the correct sequence, pauses as the mechanism rumbles, then celebrates when the power indicator turns green.", "activity": "solve_puzzle", "motion_state": "interact"},
            {"id": "finish", "purpose": "Ride the cargo lift to the exit", "visual": "A sturdy moving cargo lift rises beside a giant gear wall toward the newly powered exit platform.", "action": "The hero steps onto the lift, holds the safety rail and rides upward before walking through the open gate.", "activity": "ride_lift", "motion_state": "climb"},
            {"id": "twist", "purpose": "Reveal the workshop's secret", "visual": "The exit opens onto a hidden crystal garden glowing above the lava chamber, with tiny friendly helper bots switching on the lights.", "action": "The hero waves to the helper bots, does a short victory dance and gives a cheerful thumbs-up.", "activity": "discover_and_celebrate", "motion_state": "dance"},
        ],
        "activity_variety": {"required_distinct_activities": 4, "jumping_is_optional_not_default": True},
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

    # Keep each line concise enough for its evenly assigned scene window.
    # Short, conversational phrases reduce rushed delivery and prevent overlap.
    world_theme = story.get("world_theme", "lava_obby")
    underwater = world_theme == "underwater_temple"
    sky_fortress = world_theme == "sky_fortress"
    seven_doors = world_theme == "seven_doors"
    narration = (
        [
            "Seven doors. Find the path!",
            "Circle, star, circle. Next?",
            "Right gate. Jump now!",
            "Gates move. Watch closely!",
            "Wrong gate? Try again!",
            "Two left. Follow clues!",
            "Solved! Safe path found! Did you spot the pattern?",
        ] if seven_doors else
        [
            "A hidden volcanic workshop! What is behind that sealed gate?",
            "Find the three energy crystals and bring them back!",
            "Match the symbols. Can our explorer restore the power?",
            "The cargo lift is moving! Ride it up to the exit!",
            "A secret crystal garden! The workshop is saved!",
        ] if world_theme == "lava_obby" else [
            "This sky island is losing its light... can one explorer save it?",
            "Search the island and collect all three missing wind keys!",
            "Match the three symbols and wake the ancient beacon!",
            "Step onto the wind lift and ride it up to the beacon!",
            "The secret sky garden opens! Friendly cloud sprites appear!",
        ] if sky_fortress else [
            "A sunken temple! Our explorer found a hidden entrance!",
            "Search the ruins and collect the glowing pearls!",
            "Turn the ancient symbols to open the temple mechanism!",
            "Follow the rising current into the pearl chamber!",
            "The temple secret is revealed! Expedition complete!",
        ]
    )
    # Split the requested runtime evenly, assigning any remainder to the final beat.
    count = len(beats)
    base = duration // count
    remainder = duration % count
    cursor = 0
    scenes = []
    motion_states = {
        "hook": "inspect",
        "pattern_scan": "inspect",
        "first_crossing": "jump",
        "gate_shuffle": "turn",
        "decoy_checkpoint": "recover",
        "final_sequence": "run",
        "victory_reveal": "dance",
        "challenge": "collect",
        "near_miss": "interact",
        "finish": "climb",
        "twist": "dance",
    }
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
            "motion_state": motion_states.get(str(beat.get("id", "")), "idle"),
            "activity": beat.get("activity", ""),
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




def _episode_hero_profile(base_profile: dict[str, Any], episode_id: str, title: str) -> dict[str, Any]:
    """Create a deterministic, episode-scoped original hero design (not a recolor)."""
    import hashlib
    digest = hashlib.sha256(f"{episode_id}:{title}".encode("utf-8")).digest()
    archetypes = [
        ("sky_sprinter", "short_spiky", "visor", "sport_jacket", [0.10, 0.24, 0.62], [0.08, 0.08, 0.16]),
        ("neon_explorer", "side_swept", "headband", "utility_vest", [0.28, 0.12, 0.58], [0.045, 0.07, 0.14]),
        ("cloud_runner", "curly_top", "none", "hoodie", [0.06, 0.34, 0.48], [0.12, 0.065, 0.12]),
        ("prism_champion", "tall_quiff", "crown_band", "track_top", [0.42, 0.16, 0.38], [0.06, 0.07, 0.16]),
        ("comet_jumper", "swept_back", "goggles", "padded_vest", [0.18, 0.28, 0.52], [0.08, 0.055, 0.12]),
    ]
    archetype = archetypes[digest[0] % len(archetypes)]
    name, hair_style, headwear, outfit, shirt, hair_color = archetype
    result = json.loads(json.dumps(base_profile))
    result["profile_id"] = f"episode_hero_{episode_id}"
    result["version"] = 2
    result["approval"] = {"scope": "episode_specific_original_design", "reuse_across_all_episodes": False,
                          "channel_identity": "positive_confident_smile_success_aura", "status": "draft_generated"}
    result["identity"] = {"display_name": name.replace("_", " ").title(), "style": "original_friendly_block_avatar",
                          "face": "large_expressive_eyes_visible_nose_eyebrows_and_friendly_smile",
                          "hair": hair_style, "outfit": outfit}
    result["design"] = {"archetype": name, "hair_style": hair_style, "headwear": headwear,
                        "outfit_silhouette": outfit, "face_shape": [0.68 + (digest[1] % 4) * 0.035, 0.62, 0.56 + (digest[2] % 3) * 0.035],
                        "geometry_variant": int(digest[3] % 5), "success_expression": "confident_open_smile", "eye_scale": "large_phone_readable", "nose": "visible_projecting_3d_nose", "mouth": "visible_smile_with_teeth"}
    result["colors"]["shirt"] = shirt
    result["colors"]["hair"] = hair_color
    result["colors"]["pants"] = [0.035, 0.055, 0.13]
    result["colors"]["shoe_upper"] = [0.045, 0.075, 0.18]
    result["colors"]["cyan_accent"] = [0.08, 0.92, 1.0]
    result["dimensions"]["head"] = result["design"]["face_shape"]
    result["dimensions"]["torso"] = [0.82 + (digest[4] % 3) * 0.06, 0.88, 0.42]
    accessory_sets = ["crystal_backpack", "short_cape", "shoulder_bot", "tool_belt"]
    result["design"]["accessory_set"] = accessory_sets[digest[5] % len(accessory_sets)]
    skin_tones = [[0.94, 0.66, 0.43], [0.72, 0.43, 0.28], [0.98, 0.78, 0.60], [0.48, 0.29, 0.20]]
    result["colors"]["skin"] = skin_tones[digest[6] % len(skin_tones)]
    result["dimensions"]["head"] = [0.62 + (digest[7] % 4) * 0.045, 0.58 + (digest[8] % 3) * 0.04, 0.54 + (digest[9] % 3) * 0.04]
    result["constraints"] = {"episode_specific_design": True, "palette_only_variation_forbidden": True,
                             "preserve_positive_smile_and_channel_branding": True, "complete_head_to_toe_body_required": True, "large_eyes_required": True, "visible_nose_required": True, "visible_hands_and_feet_required": True}
    return result


def run_assets(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Package the reusable, original Godot hero/world prototype for this episode."""
    import shutil

    repo_root = Path(__file__).resolve().parent.parent
    source = repo_root / "godot" / "hero_factory_prototype"
    required_hero_files = ("project.godot", "hero_factory.gd", "hero_profile.json")
    missing_hero_files = [name for name in required_hero_files if not (source / name).is_file()]
    if missing_hero_files:
        raise FileNotFoundError(
            "Approved Godot hero package is incomplete; missing: " + ", ".join(missing_hero_files)
        )
    base_hero_profile = json.loads((source / "hero_profile.json").read_text(encoding="utf-8"))
    episode_id = str(manifest.get("episode_id") or folder.name)
    hero_profile = _episode_hero_profile(base_hero_profile, episode_id, str(manifest.get("title") or "Obby Challenge"))
    if not str(hero_profile.get("profile_id", "")).startswith("episode_hero_") or int(hero_profile.get("version", 0)) < 2:
        raise RuntimeError("Approved ROBLOX CHALLENGE PH hero profile is invalid or has an unsupported identity.")
    required_identity = hero_profile.get("identity", {})
    required_colors = hero_profile.get("colors", {})
    if not all(key in required_identity for key in ("face", "hair", "outfit")):
        raise RuntimeError("Approved hero profile is missing face, hair, or outfit identity.")
    if not all(key in required_colors for key in ("shirt", "skin", "pants", "hair", "face_details", "cyan_accent")):
        raise RuntimeError("Approved hero profile is missing required identity colors.")
    required_face = hero_profile.get("design", {})
    required_constraints = hero_profile.get("constraints", {})
    if not all(required_constraints.get(key) is True for key in (
        "complete_head_to_toe_body_required", "large_eyes_required",
        "visible_nose_required", "visible_hands_and_feet_required"
    )):
        raise RuntimeError("Hero profile must require a complete, expressive, head-to-toe character.")
    if not all(required_face.get(key) for key in ("eye_scale", "nose", "mouth")):
        raise RuntimeError("Hero profile is missing large eyes, a visible nose, or a readable mouth.")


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
    _write_json(target / "episode_script.json", script)

    # Each episode receives a distinct hero profile and a renderer-consumed world profile.
    # The positive smile, success aura, and channel identity remain consistent.
    import hashlib
    world_theme = str(story.get("world_theme", "lava_obby"))
    world_names = {"underwater_temple": "Temple of the Tidal Pearl", "lava_obby": "Lava Obby", "sky_fortress": "The Last Wind Beacon: Sky Island Rescue", "seven_doors": "Seven Doors Safe Path Trial"}
    layouts = {
        "underwater_temple": "stepped_ruins_kelp_maze_pearl_chamber",
        "lava_obby": "floating_lava_platforms",
        "sky_fortress": "floating_sky_island_wind_keys_symbol_console_animated_lift_secret_garden_cloud_sprites",
        "seven_doors": "seven_doors_symbol_pattern_trial_seven_gate_course",
    }
    if world_theme not in layouts:
        raise ValueError(f"No validated world profile layout exists for theme: {world_theme}")
    world_profile = {
        "profile_id": f"episode_world_{episode_id}",
        "episode_id": episode_id,
        "theme": world_theme,
        "world_name": world_names[world_theme],
        "layout": layouts[world_theme],
        "reuse_previous_course": False,
    }
    _write_json(target / "episode_hero_profile.json", hero_profile)
    _write_json(target / "episode_world_profile.json", world_profile)
    instance_token = hashlib.sha256(episode_id.encode("utf-8")).hexdigest()[:12]
    hero_instance = {
        "schema_version": 1,
        "instance_id": f"hero_{episode_id}_{instance_token}",
        "episode_id": episode_id,
        "profile_id": hero_profile["profile_id"],
        "profile_version": hero_profile["version"],
        "generation": "fresh_episode_specific_procedural_3d_design",
        "animation_timeline": "episode_script.json",
        "animation_seed": int(instance_token, 16),
        "identity_policy": "new_episode_design_preserve_channel_smile_success_aura_and_branding",
        "design_archetype": hero_profile["design"]["archetype"],
        "geometry_variant": hero_profile["design"]["geometry_variant"],
        "reuse_previous_render": False,
        "created_for_episode": True,
    }
    _write_json(target / "hero_instance.json", hero_instance)

    asset_manifest = {
        "episode_id": manifest.get("episode_id"),
        "title": manifest.get("title"),
        "asset_strategy": "procedural_original_geometry_and_builtin_materials",
        "source_project": "godot/hero_factory_prototype",
        "hero": {
            "profile_id": hero_profile["profile_id"],
            "profile_version": hero_profile["version"],
            "instance_id": hero_instance["instance_id"],
            "instance_file": "hero_instance.json",
            "generation": "fresh_episode_specific_procedural_3d_design",
            "design_profile": "episode_hero_profile.json",
            "design_archetype": hero_profile["design"]["archetype"],
            "geometry_variant": hero_profile["design"]["geometry_variant"],
            "reuse_previous_render": False,
            "type": "original_blocky_3d_character",
            "rig": ["torso", "head", "shoulders", "elbows", "hips", "knees"],
            "materials": "built-in StandardMaterial3D",
            "paid_assets_required": False,
        },
        "environment": {
            "type": world_profile["theme"],
            "world_name": world_profile["world_name"],
            "world_profile": "episode_world_profile.json",
            "layout": world_profile["layout"],
            "course_beats": [beat["id"] for beat in story["scene_beats"]],
            "finish_gate": True,
            "animated_lava_shader": world_theme == "lava_obby",
            "reuse_previous_course": False,
        },
        "limitations": [
            "A fresh procedural hero instance and episode-specific animation timeline are generated for every episode.",
            "Each episode gets a distinct generated face/hair/headwear/outfit silhouette while preserving the channel smile, success aura, and accent identity.",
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
                "motion_state": item.get("motion_state", "idle"),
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
        "assets/godot_project/hero_instance.json",
        "assets/godot_project/episode_hero_profile.json",
        "assets/godot_project/episode_world_profile.json",
        "scenes/scene_plan.json",
    ]



def run_camera(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Create a timed cinematography plan; this is not a rendered camera pass."""
    scene_path = folder / "scenes" / "scene_plan.json"
    if not scene_path.is_file():
        raise FileNotFoundError("Scene plan is required before cinematography planning.")
    scene_plan = json.loads(scene_path.read_text(encoding="utf-8"))
    scenes = scene_plan.get("scenes", [])
    if not scenes:
        raise ValueError("Scene plan contains no scenes.")

    shot_templates = {
        "hook": ("wide_establishing", "slow_push_in", "Show the full lava sea, hero, first platform, and distant gate."),
        "challenge": ("three_quarter_tracking", "forward_track", "Keep the hero and the next two platforms visible; preserve screen direction."),
        "near_miss": ("side_profile_action", "brief_track_then_hold", "Keep the full jump arc and landing platform inside frame; do not cut during flight."),
        "finish": ("low_angle_hero", "gentle_dolly_in", "Frame the hero and finish gate together; hold long enough to read the victory."),
        "twist": ("wide_reveal", "pull_back_and_tilt_up", "Reveal the second, taller obby behind the gate; end on a clear readable silhouette."),
    }
    shots = []
    for scene in scenes:
        beat = scene.get("beat_id", "")
        framing, movement, direction = shot_templates.get(
            beat, ("medium_follow", "steady_follow", "Keep the hero, objective, and landing area readable.")
        )
        shots.append({
            "scene": scene["scene"],
            "beat_id": beat,
            "start_seconds": scene["start_seconds"],
            "end_seconds": scene["end_seconds"],
            "framing": framing,
            "camera_movement": movement,
            "direction": direction,
            "safety_composition": "Vertical 9:16 safe frame; keep hero and critical obstacles away from the extreme edges.",
        })
    result = {
        "episode_id": manifest.get("episode_id"),
        "aspect_ratio": "9:16",
        "resolution": "720x1280",
        "frame_rate": manifest.get("brief", {}).get("frame_rate", 30),
        "camera_style": "smooth cinematic game-camera; readable action over aggressive movement",
        "continuity_rules": [
            "Keep screen direction consistent between adjacent shots.",
            "Show takeoff, airborne arc, and landing in the same continuous shot.",
            "Do not crop the hero, next platform, or finish gate when they are needed to understand the action.",
            "No upside-down or under-the-world camera angles.",
        ],
        "shots": shots,
        "limitation": "This is a camera direction plan only; it does not move or render a live Godot camera.",
    }
    _write_json(folder / "scenes" / "camera_plan.json", result)
    return ["scenes/camera_plan.json"]


def run_thumbnail(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Create an editable SVG concept and a raster thumbnail draft for creator review."""
    import html

    story_path = folder / "story" / "story.json"
    if not story_path.is_file():
        raise FileNotFoundError("Story output is required before thumbnail concept creation.")
    story = json.loads(story_path.read_text(encoding="utf-8"))
    title = str(story.get("title") or manifest.get("title") or "IMPOSSIBLE OBBY")
    sky_fortress = str(story.get("world_theme", "")) == "sky_fortress"
    seven_doors = str(story.get("world_theme", "")) == "seven_doors"
    headline = "7 DOORS. 1 SAFE PATH!" if seven_doors else ("SAVE THE SKY ISLAND" if sky_fortress else "THE LAVA OBBY")
    subline = "CAN YOU SPOT THE PATTERN?" if seven_doors else ("FIND 3 WIND KEYS" if sky_fortress else "THE FINISH IS A TRAP?")
    safe_title = html.escape(title[:48])
    if seven_doors:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#08152f"/><stop offset="1" stop-color="#32105d"/></linearGradient><filter id="glow"><feGaussianBlur stdDeviation="12" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<rect width="1280" height="720" fill="url(#bg)"/>
<g filter="url(#glow)" stroke="#25e4ff" stroke-width="10" fill="#211c58">
<rect x="95" y="235" width="125" height="260" rx="18"/><rect x="250" y="205" width="125" height="290" rx="18"/><rect x="405" y="235" width="125" height="260" rx="18"/><rect x="560" y="205" width="125" height="290" rx="18"/><rect x="715" y="235" width="125" height="260" rx="18"/><rect x="870" y="205" width="125" height="290" rx="18"/><rect x="1025" y="235" width="125" height="260" rx="18"/>
</g>
<g fill="#ffffff" stroke="#9ff7ff" stroke-width="7"><circle cx="157" cy="355" r="28"/><path d="M312 320 l13 28 31 4 -23 22 6 31 -27 -16 -27 16 6 -31 -23 -22 31 -4Z"/><circle cx="467" cy="355" r="28"/><path d="M622 320 l13 28 31 4 -23 22 6 31 -27 -16 -27 16 6 -31 -23 -22 31 -4Z"/><circle cx="777" cy="355" r="28"/><path d="M932 320 l13 28 31 4 -23 22 6 31 -27 -16 -27 16 6 -31 -23 -22 31 -4Z"/><circle cx="1087" cy="355" r="28"/></g>
<ellipse cx="640" cy="650" rx="104" ry="22" fill="#020817" opacity=".65"/>
<path d="M500 642 L640 605 L780 642 L640 682Z" fill="#263c70" stroke="#25e4ff" stroke-width="6"/>
<g transform="translate(640 555)" stroke="#071329" stroke-width="9" stroke-linejoin="round">
  <path d="M-43 -78 L-94 -20 M43 -78 L94 -20" fill="none" stroke="#f2bd91" stroke-width="25" stroke-linecap="round"/>
  <rect x="-48" y="-112" width="96" height="104" rx="13" fill="#176fbd"/>
  <rect x="-39" y="-102" width="78" height="45" rx="7" fill="#25e4ff" stroke="#e9fbff" stroke-width="4"/>
  <text x="0" y="-73" text-anchor="middle" fill="#071329" stroke="none" font-family="DejaVu Sans,Arial,sans-serif" font-size="22" font-weight="900">RCPH</text>
  <path d="M-24 -8 L-34 70 M24 -8 L34 70" fill="none" stroke="#101b36" stroke-width="27" stroke-linecap="round"/>
  <path d="M-50 69 h35 M15 69 h35" fill="none" stroke="#25e4ff" stroke-width="17" stroke-linecap="round"/>
  <circle cx="0" cy="-151" r="43" fill="#e9b98f"/>
  <path d="M-45 -161 Q-38 -207 5 -200 Q44 -197 46 -163 L27 -172 L-20 -171Z" fill="#10182c"/>
  <circle cx="-15" cy="-151" r="6" fill="#10182c" stroke="none"/><circle cx="15" cy="-151" r="6" fill="#10182c" stroke="none"/>
  <path d="M-11 -132 Q0 -123 11 -132" fill="none" stroke="#10182c" stroke-width="5"/>
</g>
<rect x="42" y="42" width="850" height="145" rx="24" fill="#08152f" opacity=".9"/>
<text x="78" y="112" fill="#ffffff" font-family="DejaVu Sans,Arial,sans-serif" font-size="68" font-weight="900">{headline}</text>
<text x="82" y="160" fill="#25e4ff" font-family="DejaVu Sans,Arial,sans-serif" font-size="34" font-weight="800">{subline}</text>
<text x="52" y="690" fill="#ffffff" font-family="DejaVu Sans,Arial,sans-serif" font-size="22">ROBLOX CHALLENGE PH  •  PLAY • JUMP • WIN</text>
</svg>
"""
    elif sky_fortress:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101a36"/><stop offset="1" stop-color="#1766a5"/></linearGradient>
  <linearGradient id="island" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8f7ff"/><stop offset="1" stop-color="#394a86"/></linearGradient>
  <linearGradient id="beacon" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#31dfff"/></linearGradient>
  <filter id="glow"><feGaussianBlur stdDeviation="16" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="1280" height="720" fill="url(#sky)"/>
<g fill="#e8f8ff" opacity=".75">
  <ellipse cx="160" cy="300" rx="120" ry="28"/><ellipse cx="230" cy="285" rx="70" ry="35"/>
  <ellipse cx="1000" cy="240" rx="145" ry="32"/><ellipse cx="1090" cy="220" rx="82" ry="38"/>
  <ellipse cx="760" cy="420" rx="100" ry="22"/>
</g>
<g filter="url(#glow)" stroke="#5de7ff" stroke-width="10" fill="none" opacity=".85">
  <path d="M910 270 V145 Q910 105 950 105 H1060 Q1100 105 1100 145 V270"/>
  <path d="M1005 105 V55 M980 80 L1005 55 L1030 80"/>
</g>
<path d="M250 430 L1040 365 L1190 445 L410 525Z" fill="url(#island)" stroke="#d9f8ff" stroke-width="8"/>
<path d="M410 525 L1190 445 L1115 565 L485 645Z" fill="#26365f" stroke="#9feaff" stroke-width="6"/>
<g fill="#31dfff" filter="url(#glow)">
  <path d="M440 385 l28 -40 28 40 -28 40Z"/><path d="M620 365 l28 -40 28 40 -28 40Z"/><path d="M800 345 l28 -40 28 40 -28 40Z"/>
</g>
<g transform="translate(600 305)" stroke="#101a36" stroke-width="9" stroke-linejoin="round">
  <rect x="-42" y="0" width="84" height="105" rx="12" fill="#26b7e8"/>
  <rect x="-38" y="-67" width="76" height="70" rx="15" fill="#f0c7a2"/>
  <path d="M-24 -42 h12 M12 -42 h12" stroke="#101a36" stroke-width="11"/>
  <path d="M-42 20 L-83 85 M42 20 L83 85 M-20 105 L-35 170 M20 105 L35 170" fill="none" stroke-width="22"/>
  <path d="M-48 25 L-67 82 M48 25 L67 82" fill="none" stroke="#ffd65a" stroke-width="15"/>
</g>
<g fill="#ffd65a" stroke="#fff4c2" stroke-width="5">
  <path d="M740 270 l22 -30 22 30 -22 30Z"/><path d="M820 250 l22 -30 22 30 -22 30Z"/><path d="M900 230 l22 -30 22 30 -22 30Z"/>
</g>
<rect x="42" y="42" width="780" height="170" rx="26" fill="#101a36" opacity=".82"/>
<text x="78" y="122" fill="#ffffff" font-family="DejaVu Sans,Arial,sans-serif" font-size="68" font-weight="900">{headline}</text>
<text x="82" y="178" fill="#ffd65a" font-family="DejaVu Sans,Arial,sans-serif" font-size="38" font-weight="800">{subline}</text>
<text x="52" y="690" fill="#ffffff" opacity=".85" font-family="DejaVu Sans,Arial,sans-serif" font-size="22">ROBLOX CHALLENGE PH  •  PLAY • JUMP • WIN</text>
</svg>
"""
    else:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#101a36"/><stop offset="1" stop-color="#29102c"/></linearGradient>
  <linearGradient id="lava" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb21c"/><stop offset="1" stop-color="#e52d18"/></linearGradient>
  <filter id="glow"><feGaussianBlur stdDeviation="14" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="1280" height="720" fill="url(#bg)"/>
<path d="M0 520 Q150 470 300 530 T600 520 T900 530 T1280 500 V720 H0Z" fill="url(#lava)"/>
<path d="M0 580 Q170 530 330 590 T650 580 T980 590 T1280 560" fill="none" stroke="#ffe36b" stroke-width="12" opacity=".8"/>
<g fill="#60738f" stroke="#d5e6ff" stroke-width="8">
  <path d="M100 450 l180 -35 80 35 -180 35Z"/><path d="M400 390 l170 -32 78 36 -170 34Z"/>
  <path d="M700 330 l170 -32 78 36 -170 34Z"/><path d="M980 270 l180 -35 80 38 -180 36Z"/>
</g>
<g transform="translate(570 235)" stroke="#111827" stroke-width="10" stroke-linejoin="round">
  <rect x="-48" y="0" width="96" height="112" rx="12" fill="#2d9cdb"/>
  <rect x="-42" y="-76" width="84" height="78" rx="16" fill="#f2c9a5"/>
  <rect x="-26" y="-44" width="12" height="12" fill="#111827" stroke="none"/><rect x="14" y="-44" width="12" height="12" fill="#111827" stroke="none"/>
  <path d="M-48 20 L-90 85 M48 20 L90 85 M-24 112 L-40 185 M24 112 L40 185" fill="none" stroke-width="24"/>
</g>
<text x="72" y="115" fill="#ffffff" font-family="DejaVu Sans,Arial,sans-serif" font-size="76" font-weight="900">{headline}</text>
<text x="76" y="175" fill="#ffd65a" font-family="DejaVu Sans,Arial,sans-serif" font-size="42" font-weight="800">{subline}</text>
<text x="76" y="670" fill="#ffffff" opacity=".8" font-family="DejaVu Sans,Arial,sans-serif" font-size="22">{safe_title}</text>
<text x="52" y="710" fill="#ffffff" opacity=".9" font-family="DejaVu Sans,Arial,sans-serif" font-size="22">ROBLOX CHALLENGE PH  •  PLAY • JUMP • WIN</text>
</svg>
"""
    target = folder / "thumbnail" / "thumbnail_concept.svg"
    _write_text(target, svg)

    # Pillow is a required project dependency, so every episode also receives
    # a real 1280x720 raster draft instead of stopping at an SVG-only concept.
    from PIL import Image, ImageDraw, ImageFont

    raster = Image.new("RGB", (1280, 720))
    draw = ImageDraw.Draw(raster)
    top = (16, 26, 54) if sky_fortress else (16, 26, 54)
    bottom = (23, 102, 165) if sky_fortress else (95, 24, 24)
    for y in range(720):
        t = y / 719
        color = tuple(round(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        draw.line((0, y, 1280, y), fill=color)
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    try:
        font_large = ImageFont.truetype(font_path, 66)
        font_medium = ImageFont.truetype(font_path, 38)
        font_small = ImageFont.truetype(font_path, 22)
    except OSError:
        font_large = font_medium = font_small = ImageFont.load_default()

    if seven_doors:
        for idx, x in enumerate([100, 265, 430, 595, 760, 925, 1090]):
            draw.rounded_rectangle((x-55, 245, x+55, 500), radius=16, fill=(35, 28, 92), outline=(40, 225, 255), width=9)
            if idx % 2 == 0:
                draw.ellipse((x-22, 335, x+22, 379), fill=(255,255,255), outline=(110,245,255), width=5)
            else:
                draw.polygon([(x,320),(x+16,350),(x+48,354),(x+24,376),(x+30,408),(x,392),(x-30,408),(x-24,376),(x-48,354),(x-16,350)], fill=(255,255,255), outline=(110,245,255))
        # Add the actual channel hero as the foreground focal point; the prior
        # gate-only thumbnail lacked a character and did not match the video.
        draw.ellipse((535, 625, 745, 680), fill=(5, 12, 34))
        draw.polygon([(500, 642), (640, 605), (780, 642), (640, 682)],
                     fill=(38, 60, 112), outline=(37, 228, 255), width=6)
        draw.line((590, 485, 555, 535), fill=(235, 184, 143), width=24)
        draw.line((690, 485, 725, 535), fill=(235, 184, 143), width=24)
        draw.rounded_rectangle((592, 445, 688, 548), radius=13,
                               fill=(23, 111, 189), outline=(7, 19, 41), width=9)
        draw.rounded_rectangle((601, 455, 679, 500), radius=7,
                               fill=(37, 228, 255), outline=(235, 251, 255), width=4)
        draw.text((640, 468), "RCPH", font=font_small, fill=(7, 19, 41), anchor="mm")
        draw.ellipse((598, 365, 682, 449), fill=(233, 185, 143), outline=(7, 19, 41), width=8)
        draw.pieslice((592, 350, 688, 435), 180, 360, fill=(16, 24, 44), outline=(7, 19, 41), width=6)
        draw.ellipse((620, 402, 632, 414), fill=(16, 24, 44))
        draw.ellipse((648, 402, 660, 414), fill=(16, 24, 44))
        draw.line((615, 535, 606, 625), fill=(16, 27, 54), width=28)
        draw.line((665, 535, 674, 625), fill=(16, 27, 54), width=28)
        draw.line((596, 625, 620, 625), fill=(37, 228, 255), width=16)
        draw.line((660, 625, 684, 625), fill=(37, 228, 255), width=16)
    elif sky_fortress:
        cloud = (226, 247, 255)
        for cx, cy, rx, ry in [(170, 310, 120, 28), (240, 292, 72, 36),
                               (1030, 250, 145, 30), (1110, 228, 82, 38),
                               (760, 420, 100, 22)]:
            draw.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), fill=cloud)
        # Floating island and its dark underside.
        draw.polygon([(250, 430), (1040, 365), (1190, 445), (410, 525)],
                     fill=(196, 233, 249), outline=(220, 250, 255), width=8)
        draw.polygon([(410, 525), (1190, 445), (1115, 565), (485, 645)],
                     fill=(38, 54, 95), outline=(100, 220, 255), width=6)
        # Beacon arch and glowing wind-key crystals.
        draw.rounded_rectangle((910, 95, 1100, 275), radius=54,
                               outline=(82, 226, 255), width=16)
        draw.line((1005, 95, 1005, 48), fill=(255, 255, 255), width=10)
        for x, y in [(468, 370), (648, 350), (828, 330), (762, 270), (842, 250), (922, 230)]:
            draw.polygon([(x, y-34), (x+26, y), (x, y+34), (x-26, y)],
                         fill=(49, 223, 255), outline=(225, 250, 255))
        # Friendly block explorer silhouette.
        draw.rounded_rectangle((555, 245, 645, 345), radius=12,
                               fill=(38, 183, 232), outline=(16, 26, 54), width=8)
        draw.rounded_rectangle((558, 168, 642, 250), radius=14,
                               fill=(240, 199, 162), outline=(16, 26, 54), width=8)
        draw.line((578, 208, 590, 208), fill=(16, 26, 54), width=9)
        draw.line((610, 208, 622, 208), fill=(16, 26, 54), width=9)
        draw.line((570, 275, 530, 340), fill=(255, 214, 90), width=20)
        draw.line((630, 275, 670, 340), fill=(255, 214, 90), width=20)
        draw.line((580, 345, 565, 415), fill=(16, 26, 54), width=22)
        draw.line((620, 345, 635, 415), fill=(16, 26, 54), width=22)
    else:
        draw.polygon([(0, 520), (180, 470), (360, 540), (600, 510),
                      (850, 550), (1080, 490), (1280, 520), (1280, 720), (0, 720)],
                     fill=(230, 65, 28))
        draw.line((0, 580, 1280, 560), fill=(255, 220, 90), width=12)
        for x, y in [(100, 450), (400, 390), (700, 330), (980, 270)]:
            draw.polygon([(x, y), (x+180, y-35), (x+260, y+5), (x+80, y+40)],
                         fill=(96, 115, 143), outline=(213, 230, 255))
        draw.rounded_rectangle((550, 240, 646, 350), radius=12,
                               fill=(45, 156, 219), outline=(17, 24, 39), width=8)
        draw.rounded_rectangle((556, 165, 640, 245), radius=14,
                               fill=(242, 201, 165), outline=(17, 24, 39), width=8)

    draw.rounded_rectangle((42, 36, 900, 145), radius=24, fill=(16, 26, 54))
    draw.text((76, 42), headline, font=font_large, fill=(255, 255, 255))
    draw.text((82, 108), subline, font=font_medium, fill=(255, 214, 90))
    draw.text((52, 680), "ROBLOX CHALLENGE PH  •  PLAY • JUMP • WIN",
              font=font_small, fill=(255, 255, 255))
    raster_path = folder / "thumbnail" / "thumbnail_preview.png"
    raster.save(raster_path, format="PNG", optimize=True)

    spec = {
        "episode_id": manifest.get("episode_id"),
        "concept": ("Original seven-door symbol-pattern guessing obby with a cyan safe path" if seven_doors else ("Original sky explorer above a floating island with a glowing wind beacon and three wind keys" if sky_fortress else "Original block hero above a glowing lava sea with a mysterious finish gate")),
        "headline": headline,
        "supporting_text": subline,
        "canvas": {"width": 1280, "height": 720, "aspect_ratio": "16:9"},
        "export_required": "PNG preview is generated; creator review and approval are still required before platform upload",
        "limitation": "PNG is an automated thumbnail draft, not a creator-approved final; inspect text fit, composition and platform crop before upload.",
    }
    _write_json(folder / "thumbnail" / "thumbnail_spec.json", spec)
    return ["thumbnail/thumbnail_concept.svg", "thumbnail/thumbnail_preview.png", "thumbnail/thumbnail_spec.json"]



def run_voice(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Generate timed, natural-sounding female neural narration with Edge TTS."""
    import shutil
    import subprocess
    import wave
    import struct

    script_path = folder / "script" / "script.json"
    if not script_path.is_file():
        raise FileNotFoundError("Production script is required before voice generation.")
    edge_tts = shutil.which("edge-tts")
    ffmpeg = shutil.which("ffmpeg")
    if not edge_tts:
        raise RuntimeError(
            "Natural female neural narration requires edge-tts. "
            "Install project dependencies with: python -m pip install -e ."
        )
    if not ffmpeg:
        raise RuntimeError("FFmpeg is required to convert neural narration to WAV.")
    script = json.loads(script_path.read_text(encoding="utf-8"))
    scenes = script.get("scenes", [])
    if not scenes:
        raise ValueError("Script contains no narration scenes.")

    voice_name = "en-US-AriaNeural"
    voice_dir = folder / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    sample_rate = 22050
    total_frames = int(float(script["duration_seconds"]) * sample_rate)
    mixed_frames = bytearray(total_frames * 2)
    segment_info = []

    for item in scenes:
        text = str(item.get("narration", "")).strip()
        if not text:
            raise ValueError(f"Scene {item.get('scene')} has no narration.")
        segment_number = int(item["scene"])
        mp3_path = voice_dir / f"scene_{segment_number:02d}.mp3"
        segment_path = voice_dir / f"scene_{segment_number:02d}.wav"
        subprocess.run(
            [
                edge_tts, "--voice", voice_name, "--rate=-6%",
                "--text", text, "--write-media", str(mp3_path),
            ],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        subprocess.run(
            [
                ffmpeg, "-y", "-i", str(mp3_path), "-ac", "1",
                "-ar", str(sample_rate), "-c:a", "pcm_s16le", str(segment_path),
            ],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        with wave.open(str(segment_path), "rb") as wav_file:
            params = wav_file.getparams()
            frames = wav_file.readframes(wav_file.getnframes())
        if params.nchannels != 1 or params.sampwidth != 2 or params.framerate != sample_rate:
            raise ValueError(
                f"Unexpected neural TTS WAV format for scene {segment_number}: "
                f"{params.nchannels}ch/{params.sampwidth * 8}bit/{params.framerate}Hz"
            )
        if not frames or max(abs(sample[0]) for sample in struct.iter_unpack("<h", frames)) < 32:
            raise ValueError(
                f"Neural TTS produced silent or near-silent audio for scene {segment_number}; "
                "refusing to package an empty narration segment."
            )
        start_frame = int(float(item["start_seconds"]) * sample_rate)
        end_frame = int(float(item["end_seconds"]) * sample_rate)
        segment_frames = len(frames) // 2
        if start_frame + segment_frames > end_frame or end_frame > total_frames:
            raise ValueError(
                f"Scene {segment_number} neural narration does not fit its assigned time window. "
                "Shorten the line or adjust the script timing before retrying."
            )
        byte_start = start_frame * 2
        byte_end = byte_start + len(frames)
        mixed_frames[byte_start:byte_end] = frames
        segment_info.append({
            "scene": segment_number,
            "file": segment_path.name,
            "start_seconds": item["start_seconds"],
            "end_seconds": item["end_seconds"],
            "audio_duration_seconds": round(segment_frames / sample_rate, 3),
        })

    narration_path = voice_dir / "narration.wav"
    if not mixed_frames or max(abs(sample[0]) for sample in struct.iter_unpack("<h", mixed_frames)) < 32:
        raise ValueError("Combined narration is silent or near-silent; refusing to write a silent voice track.")
    with wave.open(str(narration_path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(mixed_frames)

    voice_manifest = {
        "episode_id": manifest.get("episode_id"),
        "engine": "Microsoft Edge neural TTS (edge-tts)",
        "voice": voice_name,
        "voice_style": "Natural female English neural voice",
        "sample_rate_hz": sample_rate,
        "duration_seconds": script["duration_seconds"],
        "narration_file": "narration.wav",
        "segments": segment_info,
        "offline": False,
        "network_required": True,
        "limitation": "Neural speech requires internet access; listen for pronunciation and timing before release.",
    }
    _write_json(voice_dir / "voice_manifest.json", voice_manifest)
    return [
        "voice/narration.wav",
        "voice/voice_manifest.json",
        *[f"voice/{item['file']}" for item in segment_info],
        *[f"voice/scene_{int(item['scene']):02d}.mp3" for item in scenes],
    ]

def run_audio(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Create original procedural music and jump cues as separate WAV tracks."""
    import math
    import struct
    import wave

    script_path = folder / "script" / "script.json"
    if not script_path.is_file():
        raise FileNotFoundError("Production script is required before audio design.")
    script = json.loads(script_path.read_text(encoding="utf-8"))
    duration = int(script.get("duration_seconds", 35))
    sample_rate = 22050
    frame_count = duration * sample_rate
    audio_dir = folder / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    music_path = audio_dir / "music_bed.wav"
    chord_roots = (110.0, 146.83, 164.81, 130.81)
    with wave.open(str(music_path), "wb") as music:
        music.setnchannels(1)
        music.setsampwidth(2)
        music.setframerate(sample_rate)
        chunk = bytearray()
        for frame in range(frame_count):
            sec = frame / sample_rate
            root = chord_roots[int(sec // 4) % len(chord_roots)]
            pulse = 0.72 + 0.28 * (0.5 + 0.5 * math.sin(2 * math.pi * 1.5 * sec))
            value = pulse * (
                1250 * math.sin(2 * math.pi * root * sec)
                + 620 * math.sin(2 * math.pi * root * 1.5 * sec)
                + 310 * math.sin(2 * math.pi * root * 2.0 * sec)
            )
            chunk.extend(struct.pack("<h", max(-32767, min(32767, int(value)))))
            if len(chunk) >= 16384:
                music.writeframesraw(chunk)
                chunk.clear()
        if chunk:
            music.writeframesraw(chunk)

    # Episode scripts use semantic beat IDs (hook, pattern_scan, first_crossing, etc.).
    # Keep a distinct original chime on every story beat; stale generic labels silently
    # produced an all-zero SFX WAV even though the file existed and had a valid header.
    scenes = script.get("scenes", [])
    cue_times = []
    cue_frequencies = []
    beat_frequencies = {
        "hook": 1174.0,
        "pattern_scan": 1046.0,
        "first_crossing": 880.0,
        "gate_shuffle": 784.0,
        "decoy_checkpoint": 659.0,
        "final_sequence": 988.0,
        "victory_reveal": 1318.0,
    }
    for item in scenes:
        beat = item.get("beat_id")
        if beat in beat_frequencies:
            cue_times.append(round(float(item["start_seconds"]) + min(2.0, max(0.5, (float(item["end_seconds"]) - float(item["start_seconds"])) * 0.35)), 3))
            cue_frequencies.append(beat_frequencies[beat])
    if not cue_times:
        raise ValueError("No recognized story beats for original SFX; refusing to create a silent effects track.")
    sfx_path = audio_dir / "jump_and_reveal_sfx.wav"
    cue_length = 0.42
    with wave.open(str(sfx_path), "wb") as sfx:
        sfx.setnchannels(1)
        sfx.setsampwidth(2)
        sfx.setframerate(sample_rate)
        chunk = bytearray()
        for frame in range(frame_count):
            sec = frame / sample_rate
            value = 0.0
            for cue, base_frequency in zip(cue_times, cue_frequencies):
                age = sec - cue
                if 0 <= age < cue_length:
                    envelope = math.exp(-age * 8.5)
                    frequency = base_frequency - 0.53 * base_frequency * (age / cue_length)
                    value += 4300.0 * envelope * (
                        math.sin(2 * math.pi * frequency * age)
                        + 0.22 * math.sin(2 * math.pi * frequency * 2.0 * age)
                    )
            chunk.extend(struct.pack("<h", max(-32767, min(32767, int(value)))))
            if len(chunk) >= 16384:
                sfx.writeframesraw(chunk)
                chunk.clear()
        if chunk:
            sfx.writeframesraw(chunk)

    audio_manifest = {
        "episode_id": manifest.get("episode_id"),
        "sample_rate_hz": sample_rate,
        "duration_seconds": duration,
        "tracks": [
            {"file": "music_bed.wav", "role": "original low-volume suspense music bed"},
            {"file": "jump_and_reveal_sfx.wav", "role": "original synthesized jump/reveal chimes"},
        ],
        "cue_times_seconds": cue_times,
        "format": "mono PCM WAV; tracks remain separate for later mix control",
        "limitation": "Procedurally synthesized audio; listen and balance against narration during final mix.",
    }
    _write_json(audio_dir / "audio_manifest.json", audio_manifest)
    return [
        "audio/music_bed.wav",
        "audio/jump_and_reveal_sfx.wav",
        "audio/audio_manifest.json",
    ]



def _caption_chunks(line: str, max_chars: int = 42) -> list[str]:
    """Split captions at balanced word boundaries instead of leaving short orphan phrases."""
    words = line.split()
    chunks: list[str] = []
    while words:
        remaining = " ".join(words)
        if len(remaining) <= max_chars:
            chunks.append(remaining)
            break
        candidates = []
        for split_at in range(1, len(words)):
            left = " ".join(words[:split_at])
            right = " ".join(words[split_at:])
            if len(left) <= max_chars and len(right) <= max_chars and len(left) >= 14 and len(right) >= 14:
                punctuation_break = left.endswith((".", "!", "?", ";", ":", ","))
                candidates.append((0 if punctuation_break else 1, abs(len(left) - len(right)), split_at, left))
        if candidates:
            _, _, split_at, left = min(candidates, key=lambda item: (item[0], item[1], -item[2]))
        else:
            valid = [i for i in range(1, len(words)) if len(" ".join(words[:i])) <= max_chars]
            if not valid:
                chunks.append(words.pop(0))
                continue
            split_at = max(valid)
            left = " ".join(words[:split_at])
        chunks.append(left)
        words = words[split_at:]
    return chunks


def run_captions(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Generate scene-synchronized SRT and WebVTT caption files."""
    script_path = folder / "script" / "script.json"
    voice_path = folder / "voice" / "voice_manifest.json"
    if not script_path.is_file() or not voice_path.is_file():
        raise FileNotFoundError("Script and voice manifest are required.")
    script = json.loads(script_path.read_text(encoding="utf-8"))
    voice = json.loads(voice_path.read_text(encoding="utf-8"))
    if voice.get("episode_id") != manifest.get("episode_id"):
        raise ValueError("Voice manifest episode ID does not match.")
    def ts(value: float, sep: str) -> str:
        ms = max(0, round(value * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        sec, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d}{sep}{ms:03d}"
    cues = []
    used_scene_timing_fallback = False
    for scene in script.get("scenes", []):
        line = " ".join(str(scene.get("caption") or scene.get("narration") or "").split())
        if not line:
            continue
        chunks = _caption_chunks(line, max_chars=42)
        start, end = float(scene["start_seconds"]), float(scene["end_seconds"])
        if end <= start:
            raise ValueError("Invalid caption scene time range.")
        scene_number = int(scene["scene"])
        voice_segment = next(
            (item for item in voice.get("segments", []) if int(item.get("scene", -1)) == scene_number),
            None,
        )
        if voice_segment is None:
            used_scene_timing_fallback = True
            speech_end = end
        else:
            speech_duration = float(voice_segment.get("audio_duration_seconds", 0.0))
            if speech_duration <= 0:
                raise ValueError(f"Voice segment {scene_number} has no valid measured audio duration.")
            # Keep captions on screen for a brief readability hold after the spoken line.
            speech_end = min(end, start + speech_duration + 0.25)
        if speech_end <= start:
            raise ValueError(f"Caption speech window is empty for scene {scene_number}.")
        weights = [len(chunk.split()) for chunk in chunks]
        total, cursor = sum(weights), start
        speech_window = speech_end - start
        for i, (chunk, weight) in enumerate(zip(chunks, weights)):
            finish = speech_end if i == len(chunks)-1 else cursor + speech_window*weight/total
            cues.append({"index": len(cues)+1, "scene": scene_number,
                         "start_seconds": round(cursor,3), "end_seconds": round(finish,3),
                         "text": chunk})
            cursor = finish
    if not cues:
        raise ValueError("No caption text found.")
    out = folder / "captions"
    out.mkdir(parents=True, exist_ok=True)
    srt = "\n\n".join(
        f"{c['index']}\n{ts(c['start_seconds'], ',')} --> {ts(c['end_seconds'], ',')}\n{c['text']}"
        for c in cues) + "\n"
    vtt = "WEBVTT\n\n" + "\n\n".join(
        f"{ts(c['start_seconds'], '.')} --> {ts(c['end_seconds'], '.')}\n{c['text']}"
        for c in cues) + "\n"
    _write_text(out / "captions.srt", srt)
    _write_text(out / "captions.vtt", vtt)
    _write_json(out / "caption_manifest.json", {
        "episode_id": manifest.get("episode_id"), "language": script.get("language", "English"),
        "duration_seconds": script.get("duration_seconds"), "cue_count": len(cues),
        "max_line_characters": 42, "cues": cues, "review_required": True,
        "timing_basis": (
            "scene_duration_fallback_missing_voice_segment" if used_scene_timing_fallback
            else "measured_neural_voice_segment_duration_plus_0.25s_readability_hold"
        ),
        "timing_note": (
            "At least one scene used scene-duration fallback because its measured voice segment was missing; block release for review."
            if used_scene_timing_fallback else
            "Caption cue windows follow measured narration segment duration; verify word-level synchronization before release."
        )
    })
    return ["captions/captions.srt", "captions/captions.vtt", "captions/caption_manifest.json"]


def _build_godot_caption_timeline(script: dict[str, Any], caption_manifest: dict[str, Any]) -> list[dict[str, Any]]:
    """Build the exact timed HUD timeline from the caption cues and scene motion metadata."""
    scenes_by_number = {int(item["scene"]): item for item in script.get("scenes", [])}
    duration = float(script.get("duration_seconds", 0.0))
    timeline: list[dict[str, Any]] = []
    for cue in caption_manifest.get("cues", []):
        scene_number = int(cue["scene"])
        scene = scenes_by_number.get(scene_number)
        if scene is None:
            raise ValueError(f"Caption cue references unknown scene {scene_number}.")
        start = float(cue["start_seconds"])
        end = float(cue["end_seconds"])
        caption = " ".join(str(cue.get("text", "")).split())
        if not caption or start < 0 or end <= start or end > duration:
            raise ValueError(f"Caption cue {cue.get('index')} has invalid text or timing.")
        timeline.append({
            "start_seconds": start,
            "end_seconds": end,
            "beat_id": str(scene.get("beat_id", "challenge")),
            "motion_state": str(scene.get("motion_state", "idle")),
            "caption": caption,
            "narration": str(scene.get("narration", caption)),
        })
    timeline.sort(key=lambda item: (item["start_seconds"], item["end_seconds"]))
    if not timeline:
        raise ValueError("Godot rendering requires at least one validated caption cue.")
    for previous, current in zip(timeline, timeline[1:]):
        if current["start_seconds"] < previous["end_seconds"] - 0.001:
            raise ValueError("Godot caption timeline contains overlapping cue windows.")
    return timeline


def run_render(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Render an episode-specific vertical MP4 and mix the department audio tracks."""
    import importlib.util
    import os
    import shutil
    import subprocess

    script_path = folder / "script" / "script.json"
    voice_path = folder / "voice" / "narration.wav"
    music_path = folder / "audio" / "music_bed.wav"
    sfx_path = folder / "audio" / "jump_and_reveal_sfx.wav"
    caption_path = folder / "captions" / "caption_manifest.json"
    required = (script_path, voice_path, music_path, sfx_path, caption_path)
    missing = [str(path.relative_to(folder)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Render prerequisites missing: " + ", ".join(missing))

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("FFmpeg and ffprobe are required. In Termux run: pkg install ffmpeg")

    script = json.loads(script_path.read_text(encoding="utf-8"))
    scenes = script.get("scenes", [])
    duration = int(script.get("duration_seconds", manifest.get("brief", {}).get("duration_seconds", 35)))
    if not scenes or duration < 15:
        raise ValueError("A valid script with at least 15 seconds of scenes is required.")

    repo_root = Path(__file__).resolve().parent.parent
    renderer_path = repo_root / "scripts" / "render_3d_final.py"
    if not renderer_path.is_file():
        raise FileNotFoundError("The reusable software-3D renderer is missing.")

    spec = importlib.util.spec_from_file_location("obby_episode_renderer", renderer_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the reusable 3D renderer.")
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)

    # Final-quality mode is fail-closed: never substitute the lower-fidelity
    # software renderer when the approved 3D hero is required.
    render_engine = os.environ.get("FACTORY_RENDER_ENGINE", "auto").strip().lower()
    require_approved_hero = os.environ.get("FACTORY_REQUIRE_APPROVED_HERO", "0").strip().lower() in {"1", "true", "yes"}
    godot = shutil.which("godot")
    godot_project = folder / "assets" / "godot_project"
    godot_episode_script_path = godot_project / "episode_script.json"
    use_godot = render_engine == "godot"
    if render_engine not in {"auto", "godot", "software"}:
        raise ValueError("FACTORY_RENDER_ENGINE must be auto, godot, or software.")
    if require_approved_hero and render_engine != "godot":
        raise RuntimeError(
            "Final-quality mode requires FACTORY_RENDER_ENGINE=godot; "
            "software/auto fallback is blocked to prevent a low-quality substitute."
        )
    if render_engine == "godot" and (not godot or not (godot_project / "project.godot").is_file()):
        raise RuntimeError("Godot rendering was requested, but the Godot CLI or packaged project is missing.")
    if require_approved_hero:
        profile_path = godot_project / "hero_profile.json"
        if not profile_path.is_file():
            raise FileNotFoundError("Final-quality mode requires the approved hero_profile.json.")
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
        if profile.get("profile_id") != "roblox_challenge_ph_hero":
            raise RuntimeError("Final-quality mode rejected an unknown or substituted hero profile.")

    fps = int(manifest.get("brief", {}).get("frame_rate", 18))
    frame_count = duration * fps
    renderer.OUT = folder / "renders" / "previews"
    renderer.FR = renderer.OUT / "frames"
    renderer.FR.mkdir(parents=True, exist_ok=True)
    capture_dir = (renderer.OUT / "godot_capture_frames").resolve()
    capture_pattern = str(capture_dir / "frame_%04d.jpg")
    try:
        if use_godot:
            # Feed the actual episode timeline into the Godot scene. Without this
            # file, the prototype would render its generic fallback HUD rather than
            # the current episode's title, motion cues, and timed captions.
            caption_manifest = json.loads(caption_path.read_text(encoding="utf-8"))
            godot_caption_cues = _build_godot_caption_timeline(script, caption_manifest)
            godot_scenes = []
            for scene in scenes:
                scene_caption = str(scene.get("caption") or scene.get("narration") or "").strip()
                if not scene_caption:
                    raise ValueError(f"Godot scene {scene.get('scene')} is missing a fallback caption.")
                godot_scenes.append({
                    # Preserve the numeric scene index: the Godot choreography,
                    # camera, and prop visibility all use it to select each beat.
                    "scene": int(scene["scene"]),
                    "start_seconds": float(scene["start_seconds"]),
                    "end_seconds": float(scene["end_seconds"]),
                    "beat_id": str(scene.get("beat_id", "challenge")),
                    "motion_state": str(scene.get("motion_state", "idle")),
                    "caption": scene_caption,
                    "narration": str(scene.get("narration", scene_caption)),
                })
            _write_json(godot_episode_script_path, {
                "title": str(script.get("title", manifest.get("title", "ROBLOX CHALLENGE PH"))),
                "scenes": godot_scenes,
                "caption_cues": godot_caption_cues,
            })
            shutil.rmtree(capture_dir, ignore_errors=True)
            capture_dir.mkdir(parents=True, exist_ok=True)
            capture_command = [
                godot, "--path", str(godot_project),
                "--fixed-fps", str(fps),
                "--disable-vsync",
                "--audio-driver", "Dummy",
                "--rendering-method", "gl_compatibility",
                "--rendering-driver", "opengl3",
                "--script", "res://capture_probe.gd",
            ]
            xvfb = shutil.which("xvfb-run")
            if xvfb:
                capture_command = [xvfb, "-a", "-s", "-screen 0 1280x1600x24", *capture_command]
            capture_env = dict(os.environ)
            capture_env.update({
                "LIBGL_ALWAYS_SOFTWARE": "1",
                "GODOT_CAPTURE_OUTPUT": str(capture_dir),
                "GODOT_CAPTURE_WIDTH": "720",
                "GODOT_CAPTURE_HEIGHT": "1280",
                "GODOT_CAPTURE_FPS": str(fps),
                "GODOT_CAPTURE_FRAME_COUNT": str(frame_count),
            })
            timeout_seconds = max(180, duration * 30)
            try:
                subprocess.run(
                    capture_command, check=True, capture_output=True, text=True,
                    env=capture_env, timeout=timeout_seconds,
                )
            except subprocess.CalledProcessError as exc:
                detail = (exc.stderr or exc.stdout or str(exc)).strip()
                raise RuntimeError(
                    "Godot viewport frame-sequence capture failed. Command: "
                    + " ".join(capture_command)
                    + "\\n"
                    + detail[-6000:]
                ) from exc
            except subprocess.TimeoutExpired as exc:
                raise RuntimeError(
                    f"Godot viewport capture exceeded {timeout_seconds} seconds."
                ) from exc
            frames = sorted(capture_dir.glob("frame_*.jpg"))
            first_frame = capture_dir / "frame_0000.jpg"
            last_frame = capture_dir / f"frame_{frame_count - 1:04d}.jpg"
            if len(frames) != frame_count or not first_frame.is_file() or not last_frame.is_file():
                raise RuntimeError(
                    "Godot viewport capture produced an incomplete PNG sequence: "
                    f"found={len(frames)}, expected={frame_count}."
                )
            if first_frame.stat().st_size < 1_000 or last_frame.stat().st_size < 1_000:
                raise RuntimeError("Godot viewport capture created an empty or invalid PNG frame.")
            visual_source = "Godot 4 original 3D hero and obby scene captured from the rendered viewport as a fixed-FPS PNG sequence."
        else:
            animation_seconds = 24.0
            beat_titles = {
                "hook": "THE IMPOSSIBLE LAVA OBBY",
                "challenge": "THE COURSE IS SHIFTING!",
                "near_miss": "DON'T MISS THIS JUMP!",
                "finish": "THE FINISH IS SO CLOSE!",
                "twist": "WAIT… ANOTHER LEVEL?!",
            }
            render_beats = []
            for scene in scenes:
                start = float(scene["start_seconds"])
                end = float(scene["end_seconds"])
                if end <= start:
                    raise ValueError(f"Invalid scene time range: scene {scene.get('scene')}")
                scale = animation_seconds / duration
                beat_id = str(scene.get("beat_id", "challenge"))
                caption = str(scene.get("caption") or scene.get("narration") or "").strip()
                render_beats.append((
                    start * scale, end * scale,
                    beat_titles.get(beat_id, beat_id.replace("_", " ").upper()),
                    caption,
                ))
            if not render_beats:
                raise ValueError("No render beats were generated from the script.")
            renderer.BEATS = render_beats
            for old_frame in renderer.FR.glob("frame-*.jpg"):
                old_frame.unlink()
            for frame_number in range(frame_count):
                elapsed = frame_number / fps
                animation_time = elapsed * animation_seconds / duration
                frame = renderer.draw_frame(animation_time)
                frame.save(renderer.FR / f"frame-{frame_number:05d}.jpg", quality=86, optimize=True)
            visual_source = "Existing reusable software-rendered 3D-style obby renderer; not a live Godot capture."

        target = folder / "renders" / "final" / "ROBLOX_CHALLENGE_PH_FINAL.mp4"
        target.parent.mkdir(parents=True, exist_ok=True)
        # Duck the continuous original music under narration, then let it lift during the
        # victory outro. This keeps the final seconds audible without masking spoken lines.
        filter_graph = (
            "[1:a]asplit=2[voice][voice_key];"
            "[2:a]volume=0.75[music_raw];"
            "[music_raw][voice_key]sidechaincompress=threshold=0.025:ratio=8:attack=20:release=600[music];"
            "[3:a]volume=0.42[sfx];"
            "[voice][music][sfx]amix=inputs=3:duration=longest:normalize=0,"
            "loudnorm=I=-16:LRA=11:TP=-3.0,"
            "alimiter=limit=0.60:level=0[aout]"
        )
        command = [ffmpeg, "-y"]
        if use_godot:
            command += ["-framerate", str(fps), "-start_number", "0", "-i", capture_pattern]
        else:
            command += ["-framerate", str(fps), "-i", str(renderer.FR / "frame-%05d.jpg")]
        command += [
            "-i", str(voice_path),
            "-i", str(music_path),
            "-i", str(sfx_path),
            "-filter_complex", filter_graph,
            "-map", "0:v:0", "-map", "[aout]",
            "-t", str(duration),
            "-vf", "scale=720:1280:flags=lanczos,setsar=1",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
            "-movflags", "+faststart", str(target),
        ]
        try:
            subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as exc:
            detail = (exc.stderr or b"").decode("utf-8", errors="replace").strip()
            raise RuntimeError("FFmpeg final encode failed: " + detail[-6000:]) from exc

        probe = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries",
             "format=duration,size:stream=codec_type,width,height",
             "-of", "json", str(target)],
            check=True, capture_output=True, text=True,
        )
        details = json.loads(probe.stdout)
        streams = details.get("streams", [])
        video = next((item for item in streams if item.get("codec_type") == "video"), None)
        audio = next((item for item in streams if item.get("codec_type") == "audio"), None)
        actual_duration = float(details.get("format", {}).get("duration", 0))
        actual_size = int(details.get("format", {}).get("size", 0))
        if not video or not audio or video.get("width") != 720 or video.get("height") != 1280:
            raise RuntimeError("Rendered MP4 failed video/audio stream or 720x1280 validation.")
        if actual_size <= 100_000 or abs(actual_duration - duration) > 1.0:
            raise RuntimeError(
                f"Rendered MP4 failed size/duration validation: {actual_size} bytes, "
                f"{actual_duration:.2f}s (expected {duration}s)."
            )

        _write_json(folder / "renders" / "render_manifest.json", {
            "episode_id": manifest.get("episode_id"),
            "file": "final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
            "duration_seconds": round(actual_duration, 2),
            "resolution": "720x1280",
            "frame_rate": fps,
            "video_codec": "H.264",
            "audio_codec": "AAC",
            "audio_tracks_mixed": ["voice/narration.wav", "audio/music_bed.wav", "audio/jump_and_reveal_sfx.wav"],
            "captions": "Burned into the rendered frames from the script's scene captions.",
            "caption_capture_validation": (
                "Godot capture probe verified every timed episode caption reached the visible HUD label."
                if use_godot else
                "Software renderer composites each timed script caption into its corresponding frame."
            ),
            "visual_source": visual_source,
            "verification": "ffprobe confirmed video and audio streams, dimensions, duration, and file size.",
            "review_required": True,
        })
    finally:
        # Keep storage use low on Android; keep only the final MP4 and manifest.
        shutil.rmtree(renderer.FR, ignore_errors=True)
        if use_godot:
            shutil.rmtree(capture_dir, ignore_errors=True)
            godot_episode_script_path.unlink(missing_ok=True)

    return [
        "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
        "renders/render_manifest.json",
    ]


def _caption_cues_align_to_voice_segments(caption_info: dict[str, Any], voice_info: dict[str, Any]) -> bool:
    """Require caption windows to track measured narration audio, not just scene durations."""
    if caption_info.get("timing_basis") != "measured_neural_voice_segment_duration_plus_0.25s_readability_hold":
        return False
    cues = caption_info.get("cues", [])
    voice_by_scene = {
        int(item["scene"]): item
        for item in voice_info.get("segments", [])
        if isinstance(item, dict) and "scene" in item
    }
    if not cues:
        return False
    for cue in cues:
        try:
            scene_number = int(cue["scene"])
            voice_segment = voice_by_scene[scene_number]
            start = float(cue["start_seconds"])
            end = float(cue["end_seconds"])
            voice_start = float(voice_segment["start_seconds"])
            voice_end = voice_start + float(voice_segment["audio_duration_seconds"]) + 0.251
        except (KeyError, TypeError, ValueError):
            return False
        if start < voice_start - 0.001 or end > voice_end:
            return False
    return True


def run_qa(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Run a technical release-candidate gate; never approves or publishes content."""
    import shutil
    import subprocess

    video = folder / "renders" / "final" / "ROBLOX_CHALLENGE_PH_FINAL.mp4"
    render_manifest_path = folder / "renders" / "render_manifest.json"
    caption_manifest_path = folder / "captions" / "caption_manifest.json"
    required = (video, render_manifest_path, caption_manifest_path)
    missing = [str(path.relative_to(folder)) for path in required if not path.is_file()]
    checks: list[dict[str, Any]] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    record("required_files", not missing, "Missing: " + ", ".join(missing) if missing else "All required render and caption files exist.")
    if missing:
        _write_json(folder / "qa" / "qa_report.json", {
            "episode_id": manifest.get("episode_id"), "status": "FAILED",
            "checks": checks, "human_review_required": True,
            "publishing_state": "NOT_PUBLISHED",
        })
        raise FileNotFoundError("QA prerequisites missing: " + ", ".join(missing))

    render_info = json.loads(render_manifest_path.read_text(encoding="utf-8"))
    caption_info = json.loads(caption_manifest_path.read_text(encoding="utf-8"))
    record("episode_identity", render_info.get("episode_id") == manifest.get("episode_id")
           and caption_info.get("episode_id") == manifest.get("episode_id"),
           "Render and caption manifests must match the current episode ID.")

    expected_duration = int(manifest.get("brief", {}).get("duration_seconds", 0))
    reported_duration = float(render_info.get("duration_seconds", 0))
    record("render_manifest", render_info.get("resolution") == "720x1280"
           and abs(reported_duration - expected_duration) <= 1.0
           and render_info.get("verification") is not None,
           f"Manifest reports {render_info.get('resolution')} and {reported_duration:.2f}s; expected 720x1280 and {expected_duration}s.")

    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        record("ffprobe_streams", False, "ffprobe is unavailable; install FFmpeg before QA.")
    else:
        probe = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries",
             "format=duration,size:stream=codec_type,width,height",
             "-of", "json", str(video)],
            check=True, capture_output=True, text=True,
        )
        details = json.loads(probe.stdout)
        streams = details.get("streams", [])
        video_stream = next((item for item in streams if item.get("codec_type") == "video"), None)
        audio_stream = next((item for item in streams if item.get("codec_type") == "audio"), None)
        actual_duration = float(details.get("format", {}).get("duration", 0))
        actual_size = int(details.get("format", {}).get("size", 0))
        valid = bool(video_stream and audio_stream
                     and video_stream.get("width") == 720
                     and video_stream.get("height") == 1280
                     and actual_size > 100_000
                     and abs(actual_duration - expected_duration) <= 1.0)
        record("ffprobe_streams", valid,
               f"Actual file: {actual_size} bytes, {actual_duration:.2f}s, "
               f"video={video_stream}, audio={'present' if audio_stream else 'missing'}.")

        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            record("audio_true_peak", False, "ffmpeg is unavailable; decoded AAC true-peak verification cannot run.")
        else:
            peak_check = subprocess.run(
                [ffmpeg, "-hide_banner", "-i", str(video), "-filter_complex",
                 "ebur128=peak=true", "-f", "null", "-"],
                check=True, capture_output=True, text=True,
            )
            import re
            peak_match = re.search(
                r"True peak:\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS",
                peak_check.stderr,
                flags=re.DOTALL,
            )
            true_peak_dbfs = float(peak_match.group(1)) if peak_match else None
            peak_valid = true_peak_dbfs is not None and true_peak_dbfs <= -1.0
            record(
                "audio_true_peak",
                peak_valid,
                f"Decoded AAC true peak: {true_peak_dbfs:.1f} dBFS (required <= -1.0 dBFS)."
                if true_peak_dbfs is not None else
                "Could not parse decoded AAC true-peak measurement; audio gate fails closed.",
            )
    cues = caption_info.get("cues", [])
    cue_valid = bool(cues) and all(
        isinstance(cue.get("start_seconds"), (int, float))
        and isinstance(cue.get("end_seconds"), (int, float))
        and 0 <= cue["start_seconds"] < cue["end_seconds"] <= expected_duration + 0.05
        for cue in cues
    )
    record("caption_timing", cue_valid,
           f"{len(cues)} caption cues; all cue ranges must fit within 0–{expected_duration}s.")
    voice_manifest_path = folder / "voice" / "voice_manifest.json"
    voice_info = json.loads(voice_manifest_path.read_text(encoding="utf-8")) if voice_manifest_path.is_file() else {}
    caption_voice_aligned = _caption_cues_align_to_voice_segments(caption_info, voice_info)
    record(
        "caption_narration_alignment",
        caption_voice_aligned,
        "Caption cues must use measured voice-segment durations and remain within each spoken segment plus a 0.25s readability hold.",
    )
    is_godot_render = "Godot 4" in str(render_info.get("visual_source", ""))
    expected_caption_validation = (
        "Godot capture probe verified every timed episode caption reached the visible HUD label."
        if is_godot_render else
        "Software renderer composites each timed script caption into its corresponding frame."
    )
    record(
        "caption_render_path",
        render_info.get("caption_capture_validation") == expected_caption_validation,
        "Render manifest must identify the caption compositing path used for this renderer.",
    )

    # Pixel-level comparison is only a near-duplicate detector, not semantic
    # proof that the hero, course, or world is original. Missing references,
    # extraction failures, or suspiciously similar frames must block the gate.
    from factory.visual_identity import compare_episode_frames
    reference_dir = manifest.get("approved_reference_frames_dir")
    if reference_dir:
        reference_path = Path(reference_dir)
        if not reference_path.is_absolute():
            reference_path = folder / reference_path
    else:
        # Checked-in, provenance-tracked hashes from the two creator-approved
        # preview artifacts. Missing file still fails closed in the comparator.
        reference_path = Path(__file__).resolve().parents[1] / "data" / "approved_episode_visual_references.json"
    comparison = compare_episode_frames(
        video_path=video,
        reference_frames_dir=reference_path,
        ffmpeg_path=shutil.which("ffmpeg"),
        report_path=folder / "qa" / "visual_identity_comparison.json",
    )
    record(
        "visual_pixel_comparison",
        comparison.get("status") == "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW",
        comparison.get("summary", "Visual comparison did not complete."),
    )
    technical_passed = all(item["passed"] for item in checks)
    # Automated metadata checks are not a creative or human playback approval.
    # Fail closed until a separate, explicit reviewer record is supplied.
    human_review = manifest.get("human_review", {})
    required_review_items = (
        "semantic_hero_originality",
        "semantic_world_and_course_originality",
        "full_video_playback_and_motion",
        "narration_music_and_sfx_quality",
        "caption_readability_and_sync",
        "platform_metadata_and_hashtags",
        "watermark_and_branding_check",
    )
    review_items = human_review.get("checks", {}) if isinstance(human_review, dict) else {}
    missing_review_items = [
        item for item in required_review_items
        if not isinstance(review_items, dict) or review_items.get(item) is not True
    ]
    reviewer_approved = (
        isinstance(human_review, dict)
        and human_review.get("status") == "APPROVED"
        and bool(str(human_review.get("reviewer", "")).strip())
        and bool(str(human_review.get("reviewed_at", "")).strip())
        and human_review.get("episode_id") == manifest.get("episode_id")
        and not missing_review_items
    )
    # This task reports automated technical QA only. Creator review is a
    # separate downstream release gate and must not fail the production task.
    status = "PASSED" if technical_passed else "FAILED"
    creator_review_status = "APPROVED" if reviewer_approved else "REQUIRED"
    report = {
        "episode_id": manifest.get("episode_id"),
        "status": status,
        "technical_status": "PASSED" if technical_passed else "FAILED",
        "checks": checks,
        "automated_scope": "File presence, episode identity, render metadata, actual ffprobe streams/dimensions/duration/size, and caption cue timing only.",
        "not_automated": ["Semantic originality of hero, course, obstacles, and world (pixel comparison cannot prove this)", "Full human playback review", "Visual continuity and motion quality", "Narration pronunciation and mix quality", "Caption readability and synchronization", "Creator approval"],
        "human_review_required": not reviewer_approved,
        "creator_review_status": creator_review_status,
        "required_human_review_checks": list(required_review_items),
        "missing_human_review_checks": missing_review_items,
        "reviewer_approval": human_review if reviewer_approved else None,
        "publishing_state": "NOT_PUBLISHED",
        "release_blocked": not reviewer_approved,
    }
    _write_json(folder / "qa" / "qa_report.json", report)
    lines = [f"# QA Report — {report['status']}", "",
             f"Episode: {report['episode_id']}", "",
             *[f"- [{'x' if item['passed'] else ' '}] **{item['name']}** — {item['detail']}" for item in checks],
             "", "**Human playback and creator approval are still required.**",
             "**Publishing state: NOT_PUBLISHED.**",
             "**Missing human-review checks:** " + (", ".join(missing_review_items) if missing_review_items else "None")]
    _write_text(folder / "qa" / "qa_report.md", "\n".join(lines))
    if not technical_passed:
        raise RuntimeError("Automated technical QA failed; inspect qa/qa_report.json. Release remains blocked.")
    return ["qa/qa_report.json", "qa/qa_report.md"]


def run_release(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Prepare a creator-review package; never upload, schedule, or publish."""
    qa_path = folder / "qa" / "qa_report.json"
    story_path = folder / "story" / "story.json"
    script_path = folder / "script" / "script.json"
    if not all(path.is_file() for path in (qa_path, story_path, script_path)):
        raise FileNotFoundError("QA report, story, and script are required before release packaging.")
    qa = json.loads(qa_path.read_text(encoding="utf-8"))
    if qa.get("status") != "PASSED":
        raise ValueError("Release package blocked: technical QA has not passed.")
    required_specialists = {"research_analyst", "executive_producer", "code_preflight", "safe_patcher", "audio_qa", "episode_hero_identity_designer", "video_reuse_auditor"}
    latest_specialists = {
        item.get("worker_id"): item for item in manifest.get("specialist_runs", [])
        if isinstance(item, dict)
    }
    missing_specialists = sorted(
        worker for worker in required_specialists
        if worker not in latest_specialists or latest_specialists[worker].get("status") != "OUTPUTS_VERIFIED"
    )
    if missing_specialists:
        raise ValueError("Release package blocked: specialist evidence missing or failed: " + ", ".join(missing_specialists))
    research_run = latest_specialists.get("research_analyst", {})
    if research_run.get("report_status") == "ORIGINALITY_REVIEW_BLOCKED":
        raise ValueError("Release package blocked: candidate story is too similar to an approved prior episode and must be revised.")

    story = json.loads(story_path.read_text(encoding="utf-8"))
    script = json.loads(script_path.read_text(encoding="utf-8"))
    allowed = {"youtube", "facebook", "tiktok"}
    requested_platforms = manifest.get("brief", {}).get("platforms", [])
    if not requested_platforms or any(item not in allowed for item in requested_platforms):
        raise ValueError("Release platforms must be selected from youtube, facebook, and tiktok.")
    # The channel's standing distribution plan covers all three creator-owned
    # destinations. Prepare metadata for each, while still requiring the creator
    # to select the actual account/destination and approve each action manually.
    platforms = ["youtube", "facebook", "tiktok"]
    title = str(manifest.get("title") or story.get("title") or "Untitled episode").strip()
    logline = str(story.get("logline", "")).strip()
    premise = str(story.get("premise", "")).strip()
    # Platform-specific copy is intentionally adapted to each feed rather
    # than cloning identical metadata across all destinations.
    if story.get("world_theme") == "seven_doors":
        platform_copy = {
            "youtube": {
                "title": "7 Doors, 1 Safe Path! Can You Spot the Pattern?",
                "description": f"{logline} Follow the circle-star clue, avoid the decoy gates, and reach the cyan finish arch. An original family-friendly animated obby challenge from ROBLOX CHALLENGE PH.",
                "hashtags": ["#Shorts", "#Roblox", "#RobloxChallengePH", "#ObbyChallenge", "#PuzzleChallenge"],
                "tags": ["Roblox", "Roblox Challenge PH", "Seven Doors", "Obby Challenge", "Pattern Puzzle", "Gaming Shorts", "Family Friendly"],
            },
            "facebook": {
                "title": "Seven Doors. One Safe Path.",
                "description": f"{premise} Can you solve the circle-star pattern before the final gate? Follow ROBLOX CHALLENGE PH for original animated challenges.",
                "hashtags": ["#FacebookReels", "#Roblox", "#RobloxChallengePH", "#PuzzleChallenge", "#FamilyFriendly"],
            },
            "tiktok": {
                "title": "Circle. Star. Circle. Which Door Is Safe?",
                "description": f"{logline} Spot the repeating clue and choose the safe path. Which gate would you pick?",
                "hashtags": ["#TikTokGaming", "#Roblox", "#RobloxChallengePH", "#ObbyChallenge", "#PuzzleTok"],
            },
        }
    else:
        platform_copy = {
            "youtube": {
                "title": "Can You Save This Sky Island? | Wind Key Challenge",
                "description": f"{logline} Find all three wind keys, solve the beacon puzzle, and reveal the hidden sky garden. Original family-friendly 3D animation from ROBLOX CHALLENGE PH.",
                "hashtags": ["#Shorts", "#Roblox", "#RobloxChallengePH", "#ObbyChallenge", "#GamingShorts"],
                "tags": ["Roblox", "Roblox Challenge PH", "Roblox Obby", "Obby Challenge", "Gaming Challenge", "Roblox Philippines", "Wind Key Challenge", "Sky Island Rescue"],
            },
            "facebook": {
                "title": "The Last Wind Beacon: Sky Island Rescue",
                "description": f"{premise} Watch the explorer restore the beacon and discover the secret garden. Follow ROBLOX CHALLENGE PH for more family-friendly animated challenges.",
                "hashtags": ["#FacebookReels", "#Roblox", "#RobloxChallengePH", "#ObbyChallenge", "#FamilyFriendly"],
            },
            "tiktok": {
                "title": "3 Wind Keys. 1 Fading Beacon. Can You Save It?",
                "description": f"{logline} Which wind key station would you visit first? Follow for the next original animated challenge.",
                "hashtags": ["#TikTokGaming", "#Roblox", "#RobloxChallengePH", "#GamingChallenge", "#SkyIsland"],
            },
        }
    platforms_data = {}
    for platform in platforms:
        copy = platform_copy[platform]
        platforms_data[platform] = {
            "title": copy["title"][:95],
            "description": copy["description"],
            "hashtags": [f"#{tag.lstrip('#')}" for tag in copy["hashtags"]],
            **({"tags": list(copy["tags"])} if "tags" in copy else {}),
            "video_file": "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
            "caption_files": ["captions/captions.srt", "captions/captions.vtt"],
            "thumbnail_draft": "thumbnail/thumbnail_preview.png",
            "thumbnail_warning": "Automated PNG draft; creator must review and approve before posting.",
            "status": "MANUAL_ACTION_REQUIRED",
            "destination": None,
            "privacy": None,
            "publish_at": None,
        }
    package = {
        "episode_id": manifest.get("episode_id"),
        "package_status": "DRAFT_ONLY",
        "publish_state": "NOT_PUBLISHED",
        "requires_creator_approval": True,
        "technical_qa": "PASSED",
        "human_playback_review": "REQUIRED",
        "platforms": platforms_data,
        "source_script_language": script.get("language", "English"),
        "notes": [
            "No platform upload or scheduling integration was invoked.",
            "Confirm the correct creator-owned account and destination manually.",
            "Review the full video, narration, captions, thumbnail, title, description, privacy, and schedule before any post.",
        ],
    }
    _write_json(folder / "release" / "release_package.json", package)
    checklist = [
        f"# Creator Release Review — {title}", "",
        f"Episode: {manifest.get('episode_id')}", "",
        "- [ ] Watch the complete MP4 and approve picture, motion, narration, and sound.",
        "- [ ] Review captions and timing against the actual narration.",
        "- [ ] Review and approve the generated 1280x720 PNG thumbnail; use the SVG as the editable concept source.",
        "- [ ] Check each platform's title, description, and hashtags.",
        "- [ ] Select the correct creator-owned account and destination.",
        "- [ ] Choose privacy and publish-now or an exact scheduled time/timezone.",
        "- [ ] Explicitly approve each destination before any upload or scheduling.",
        "", "**Current state: DRAFT ONLY — NOT PUBLISHED.**",
        "**Platform action: MANUAL ACTION REQUIRED.** No upload or schedule was attempted.",
    ]
    _write_text(folder / "release" / "CREATOR_REVIEW_CHECKLIST.md", "\n".join(checklist))
    return ["release/release_package.json", "release/CREATOR_REVIEW_CHECKLIST.md"]


def run_analytics(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Create a measurement template; never fabricate metrics or access platform accounts."""
    release_path = folder / "release" / "release_package.json"
    if not release_path.is_file():
        raise FileNotFoundError("Creator release package is required before analytics setup.")
    release = json.loads(release_path.read_text(encoding="utf-8"))
    if release.get("publish_state") != "NOT_PUBLISHED":
        raise ValueError("Unexpected release state; analytics template requires explicit status review.")
    platforms = release.get("platforms", {})
    report = {
        "episode_id": manifest.get("episode_id"),
        "measurement_status": "WAITING_FOR_REAL_PLATFORM_METRICS",
        "publish_state": "NOT_PUBLISHED",
        "data_source": "MANUAL_CREATOR_ENTRY_ONLY",
        "metrics": {
            platform: {
                "post_url": None,
                "published_at": None,
                "measurement_window_hours": 24,
                "views": None,
                "average_view_duration_seconds": None,
                "average_percentage_viewed": None,
                "likes": None,
                "comments": None,
                "shares": None,
                "followers_gained": None,
                "notes": "Enter only figures read from the creator's platform analytics; leave unknown values null."
            } for platform in platforms
        },
        "learning_questions": [
            "Which opening moment retained viewers best?",
            "Where did audience retention decline?",
            "Did viewers comment, share, or request another challenge?",
            "What single creative change should be tested in the next episode?"
        ],
        "privacy_note": "Do not enter passwords, private account identifiers, or personal viewer information.",
        "no_fabricated_data": True,
    }
    _write_json(folder / "analytics" / "analytics_template.json", report)
    lines = [
        "# Episode Analytics — Awaiting Real Metrics", "",
        f"Episode: {manifest.get('episode_id')}", "",
        "**Current state: NOT PUBLISHED. No performance data has been collected.**",
        "Enter only real metrics from the creator's own platform dashboards after publication.",
        "", "## Learning questions",
        *[f"- {question}" for question in report["learning_questions"]],
        "", "## Data collection",
        *[f"- {platform}: post URL, publish time, views, average view duration, average percentage viewed, likes, comments, shares, and followers gained." for platform in platforms],
        "", "Do not enter passwords or personal viewer information."
    ]
    _write_text(folder / "analytics" / "ANALYTICS_README.md", "\n".join(lines))
    return ["analytics/analytics_template.json", "analytics/ANALYTICS_README.md"]


HANDLERS = {
    "story": run_story,
    "script": run_script,
    "assets": run_assets,
    "camera": run_camera,
    "thumbnail": run_thumbnail,
    "voice": run_voice,
    "audio": run_audio,
    "captions": run_captions,
    "render": run_render,
    "qa": run_qa,
    "release": run_release,
    "analytics": run_analytics,
}