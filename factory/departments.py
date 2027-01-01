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
    if episode_number is not None and episode_number >= 4:
        raise ValueError("New episode blocked: a new, separately validated world/course renderer is required for Episode 4 and later.")
    if episode_number == 3 and not sky_fortress:
        sky_fortress = True
    if episode_number == 3 and underwater:
        raise ValueError("Episode 3 cannot reuse the approved underwater temple world.")
    if requested_theme and requested_theme not in {"lava_obby", "underwater_temple", "sky_fortress"}:
        raise ValueError(f"Unsupported world theme: {requested_theme}")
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
                {"id": "hook", "purpose": "Reveal the impossible lava obby", "visual": "Colorful floating platforms hang above a glowing lava basin and a distant cyan finish gate.", "action": "The hero steps onto the first platform and studies the route.", "activity": "explore", "motion_state": "inspect"},
                {"id": "challenge", "purpose": "Cross the floating platforms", "visual": "Alternating cyan and purple platforms float over the lava as the camera follows the hero.", "action": "The hero makes controlled jumps across the floating platforms.", "activity": "platform_jumping", "motion_state": "jump"},
                {"id": "obstacle_bridge", "purpose": "Navigate the obstacle bridge", "visual": "A narrow suspended bridge has moving sweep bars and alternating safe panels above the lava.", "action": "The hero times the moving bars, weaves across the bridge, and reaches its far landing.", "activity": "obstacle_bridge", "motion_state": "dodge"},
                {"id": "near_miss", "purpose": "Survive the final lava challenge", "visual": "A broad lava gap separates the obstacle bridge from a stable landing platform.", "action": "The hero makes one carefully timed leap over the lava and lands safely.", "activity": "lava_challenge", "motion_state": "jump"},
                {"id": "finish", "purpose": "Reach the finish gate", "visual": "The cyan finish gate fills the frame as the hero runs across the final safe platform.", "action": "The hero runs through the glowing finish gate.", "activity": "finish_run", "motion_state": "run"},
                {"id": "twist", "purpose": "Celebrate the victory", "visual": "The finish gate shines above the lava basin as the hero celebrates.", "action": "The hero raises both arms and performs a short victory dance.", "activity": "celebrate", "motion_state": "dance"},
            ],
        }
    return {
        "title": title,
        "format": "3D Lava Obby Adventure",
        "world_theme": "lava_obby",
        "logline": "A brave block-style explorer races across floating platforms, crosses an obstacle bridge above glowing lava, and reaches the finish gate.",
        "premise": "A volcanic obby stretches over a glowing lava basin. The explorer must cross shifting floating platforms, navigate a narrow obstacle bridge, leap over the hottest lava gap, and reach the bright cyan finish gate. The challenge is a clear, action-led platform adventure.",
        "characters": [
            {"name": "Hero", "role": "An original cheerful block-style explorer with an episode-specific face, hair silhouette, outfit and gear"},
            {"name": "Finish Gate", "role": "A bright cyan portal marking the end of the lava obby"},
        ],
        "ending": "The explorer lands safely on the final platform and celebrates at the glowing finish gate.",
        "duration_seconds": duration,
        "scene_beats": [
            {"id": "hook", "purpose": "Reveal the impossible lava obby", "visual": "Colorful floating platforms hang above a glowing lava basin and a distant cyan finish gate.", "action": "The hero steps onto the first platform and studies the route.", "activity": "explore", "motion_state": "inspect"},
            {"id": "challenge", "purpose": "Cross the floating platforms", "visual": "Alternating cyan and purple platforms float over the lava as the camera follows the hero.", "action": "The hero makes controlled jumps across the floating platforms.", "activity": "platform_jumping", "motion_state": "jump"},
            {"id": "obstacle_bridge", "purpose": "Navigate the obstacle bridge", "visual": "A narrow suspended bridge has moving sweep bars and alternating safe panels above the lava.", "action": "The hero times the moving bars, weaves across the bridge, and reaches its far landing.", "activity": "obstacle_bridge", "motion_state": "dodge"},
            {"id": "near_miss", "purpose": "Survive the final lava challenge", "visual": "A broad lava gap separates the obstacle bridge from a stable landing platform.", "action": "The hero makes one carefully timed leap over the lava and lands safely.", "activity": "lava_challenge", "motion_state": "jump"},
            {"id": "finish", "purpose": "Reach the finish gate", "visual": "The cyan finish gate fills the frame as the hero runs across the final safe platform.", "action": "The hero runs through the glowing finish gate.", "activity": "finish_run", "motion_state": "run"},
            {"id": "twist", "purpose": "Celebrate the victory", "visual": "The finish gate shines above the lava basin as the hero celebrates.", "action": "The hero raises both arms and performs a short victory dance.", "activity": "celebrate", "motion_state": "dance"},
        ],
        "activity_variety": {"required_distinct_activities": 4, "jumping_is_required_for_this_lava_obby": True},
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
    narration = (
        [
            "An impossible lava obby! Can our hero reach the finish?",
            "Jump across the floating platforms. Don't fall!",
            "Watch the moving bars! Cross the obstacle bridge!",
            "The lava gap is next! Time your leap!",
            "The finish gate is ahead! Run for the goal!",
            "We made it! Challenge complete!",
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
        "episode_id": manifest.get("episode_id"),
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




def _episode_hero_profile(base_profile: dict[str, Any], episode_id: str, title: str, identity_salt: int = 0) -> dict[str, Any]:
    """Create a deterministic, episode-scoped original hero design (not a recolor)."""
    import hashlib
    seed_text = f"{episode_id}:{title}" if identity_salt == 0 else f"{episode_id}:{title}:identity-retry:{identity_salt}"
    digest = hashlib.sha256(seed_text.encode("utf-8")).digest()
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
                          "face": "distinct_rounded_face_with_confident_open_smile_and_raised_brows",
                          "hair": hair_style, "outfit": outfit}
    result["design"] = {"archetype": name, "hair_style": hair_style, "headwear": headwear,
                        "outfit_silhouette": outfit, "face_shape": [0.68 + (digest[1] % 4) * 0.035, 0.62, 0.56 + (digest[2] % 3) * 0.035],
                        "geometry_variant": int(digest[3] % 5), "success_expression": "confident_open_smile"}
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
                             "preserve_positive_smile_and_channel_branding": True}
    # Fingerprint only the axes that the Godot renderer turns into visible geometry.
    # This makes palette-only changes insufficient to count as a new hero.
    visible_identity = {
        "archetype": result["design"]["archetype"],
        "hair_style": result["design"]["hair_style"],
        "headwear": result["design"]["headwear"],
        "outfit_silhouette": result["design"]["outfit_silhouette"],
        "face_shape": result["design"]["face_shape"],
        "geometry_variant": result["design"]["geometry_variant"],
        "accessory_set": result["design"]["accessory_set"],
        "head_dimensions": result["dimensions"]["head"],
        "torso_dimensions": result["dimensions"]["torso"],
    }
    result["design"]["identity_signature"] = hashlib.sha256(
        json.dumps(visible_identity, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    result["design"]["identity_axes"] = list(visible_identity.keys())
    return result




def _register_hero_identity(folder: Path, episode_id: str, hero_profile: dict[str, Any]) -> Path:
    """Persist visible hero signatures across runs and reject cross-episode collisions."""
    registry_path = folder.parent / ".hero_identity_registry.json"
    registry: dict[str, Any] = {"schema_version": 1, "identities": {}}
    if registry_path.exists():
        try:
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Hero identity registry is unreadable; refusing asset packaging: {exc}") from exc
        if registry.get("schema_version") != 1 or not isinstance(registry.get("identities"), dict):
            raise RuntimeError("Hero identity registry schema is invalid; refusing asset packaging.")
    identities = registry["identities"]
    # Reconcile sibling history on every registry write, not only when empty.
    # A partially populated registry must not hide older packages from collision checks.
    for sibling in folder.parent.iterdir():
        if not sibling.is_dir() or sibling.resolve() == folder.resolve():
            continue
        for candidate in (sibling / "assets/godot_project/hero_instance.json",
                          sibling / "assets/godot_project/episode_hero_profile.json"):
            if not candidate.is_file():
                continue
            try:
                prior = json.loads(candidate.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise RuntimeError(f"Cannot backfill hero identity from {candidate}: {exc}") from exc
            if not isinstance(prior, dict):
                raise RuntimeError(f"Cannot backfill hero identity from {candidate}: expected a JSON object.")
            prior_episode = str(prior.get("episode_id") or sibling.name)
            signature = prior.get("identity_signature")
            if not signature and isinstance(prior.get("design"), dict):
                signature = prior["design"].get("identity_signature")
            if signature:
                signature = str(signature)
                existing = identities.get(signature)
                if existing and existing.get("episode_id") != prior_episode:
                    raise RuntimeError("Historical hero identity collision found during registry initialization.")
                identities.setdefault(signature, {"episode_id": prior_episode, "source": "historical_backfill"})
    signature = str(hero_profile.get("design", {}).get("identity_signature", ""))
    if len(signature) != 64:
        raise RuntimeError("Hero identity signature is malformed; refusing asset packaging.")
    existing = identities.get(signature)
    if existing and existing.get("episode_id") != episode_id:
        raise RuntimeError(f"Hero identity collision with episode {existing.get('episode_id')}; refusing asset packaging.")
    if existing:
        return registry_path
    identities[signature] = {"episode_id": episode_id, "profile_id": hero_profile.get("profile_id"),
                             "identity_axes": hero_profile.get("design", {}).get("identity_axes", []),
                             "source": "generated"}
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    temp = registry_path.with_suffix(registry_path.suffix + ".tmp")
    temp.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(registry_path)
    return registry_path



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
    title = str(manifest.get("title") or "Obby Challenge")
    registry_path = folder.parent / ".hero_identity_registry.json"
    hero_profile = None
    for identity_salt in range(33):
        candidate = _episode_hero_profile(base_hero_profile, episode_id, title, identity_salt)
        if not str(candidate.get("profile_id", "")).startswith("episode_hero_") or int(candidate.get("version", 0)) < 2:
            raise RuntimeError("Approved ROBLOX CHALLENGE PH hero profile is invalid or has an unsupported identity.")
        required_identity = candidate.get("identity", {})
        required_colors = candidate.get("colors", {})
        if not all(key in required_identity for key in ("face", "hair", "outfit")):
            raise RuntimeError("Approved hero profile is missing face, hair, or outfit identity.")
        if not all(key in required_colors for key in ("shirt", "skin", "pants", "hair", "face_details", "cyan_accent")):
            raise RuntimeError("Approved hero profile is missing required identity colors.")
        try:
            # Registration performs historical backfill before accepting this identity.
            _register_hero_identity(folder, episode_id, candidate)
        except RuntimeError as exc:
            if str(exc).startswith("Hero identity collision with episode "):
                continue
            raise
        hero_profile = candidate
        break
    if hero_profile is None:
        raise RuntimeError("Unable to generate a historically unique hero after 33 deterministic attempts.")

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
    world_names = {"underwater_temple": "Temple of the Tidal Pearl", "lava_obby": "Lava Obby", "sky_fortress": "The Last Wind Beacon: Sky Island Rescue"}
    layouts = {
        "underwater_temple": "stepped_ruins_kelp_maze_pearl_chamber",
        "lava_obby": "floating_lava_platforms",
        "sky_fortress": "floating_sky_island_wind_keys_symbol_console_animated_lift_secret_garden_cloud_sprites",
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
        "identity_signature": hero_profile["design"]["identity_signature"],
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
            "identity_signature": hero_profile["design"]["identity_signature"],
            "identity_axes": hero_profile["design"]["identity_axes"],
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
    if not scene_path.is_file():        raise FileNotFoundError("Scene plan is required before cinematography planning.")
    scene_plan = json.loads(scene_path.read_text(encoding="utf-8"))
    scenes = scene_plan.get("scenes", [])
    if not scenes:
        raise ValueError("Scene plan contains no scenes.")

    shot_templates = {
        "hook": ("wide_establishing", "slow_push_in", "Show the full lava sea, hero, first platform, and distant gate."),
        "challenge": ("three_quarter_tracking", "forward_track", "Keep the hero and the next two platforms visible; preserve screen direction."),
        "near_miss": ("side_profile_action", "brief_track_then_hold", "Keep the full jump arc and landing platform inside frame; do not cut during flight."),
        "finish": ("low_angle_hero", "gentle_dolly_in", "Frame the hero and finish gate together; hold long enough to read the victory."),
        "twist": ("wide_reveal", "gentle_pull_back", "Keep the hero clearly visible celebrating on the final platform beneath the glowing finish gate; hold on the completed lava obby."),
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
    """Create an editable SVG thumbnail concept, not a final platform export."""
    import html

    story_path = folder / "story" / "story.json"
    if not story_path.is_file():
        raise FileNotFoundError("Story output is required before thumbnail concept creation.")
    story = json.loads(story_path.read_text(encoding="utf-8"))
    title = str(story.get("title") or manifest.get("title") or "IMPOSSIBLE OBBY")
    sky_fortress = str(story.get("world_theme", "")) == "sky_fortress"
    headline = "SAVE THE SKY ISLAND" if sky_fortress else "THE LAVA OBBY"
    subline = "FIND 3 WIND KEYS" if sky_fortress else "THE FINISH IS A TRAP?"
    safe_title = html.escape(title[:48])
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#101a36"/><stop offset="1" stop-color="#29102c"/></linearGradient>
  <linearGradient id="lava" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{"#6cecff" if sky_fortress else "#ffb21c"}"/><stop offset="1" stop-color="{"#263b91" if sky_fortress else "#e52d18"}"/></linearGradient>
  <linearGradient id="gate" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{"#e5fdff" if sky_fortress else "#fff8a8"}"/><stop offset="1" stop-color="{"#31dfff" if sky_fortress else "#ff8c24"}"/></linearGradient>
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
<g filter="url(#glow)" fill="none" stroke="url(#gate)" stroke-width="22">
  <path d="M1010 230 V100 Q1010 60 1050 60 H1170 Q1210 60 1210 100 V230"/>
</g>
<text x="72" y="115" fill="#ffffff" font-family="DejaVu Sans,Arial,sans-serif" font-size="76" font-weight="900">{headline}</text>
<text x="76" y="175" fill="#ffd65a" font-family="DejaVu Sans,Arial,sans-serif" font-size="42" font-weight="800">{subline}</text>
<text x="76" y="670" fill="#ffffff" opacity=".8" font-family="DejaVu Sans,Arial,sans-serif" font-size="22">{safe_title}</text>
</svg>
"""
    target = folder / "thumbnail" / "thumbnail_concept.svg"
    _write_text(target, svg)
    spec = {
        "episode_id": manifest.get("episode_id"),
        "concept": ("Original sky explorer above a floating island with a glowing wind beacon and three wind keys" if sky_fortress else "Original block hero above a glowing lava sea with a mysterious finish gate"),
        "headline": headline,
        "supporting_text": subline,
        "canvas": {"width": 1280, "height": 720, "aspect_ratio": "16:9"},
        "export_required": "PNG or JPEG conversion and creator review before platform upload",
        "limitation": "SVG concept draft only; not yet a final reviewed platform thumbnail.",
    }
    _write_json(folder / "thumbnail" / "thumbnail_spec.json", spec)
    return ["thumbnail/thumbnail_concept.svg", "thumbnail/thumbnail_spec.json"]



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

    # Original short synthesized chimes, timed to the challenge, near-miss and finish beats.
    scenes = script.get("scenes", [])
    cue_times = []
    for item in scenes:
        beat = item.get("beat_id")
        if beat in {"challenge", "near_miss", "finish", "twist"}:
            cue_times.append(round(float(item["start_seconds"]) + min(2.0, max(0.5, (float(item["end_seconds"]) - float(item["start_seconds"])) * 0.35)), 3))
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
            for cue in cue_times:
                age = sec - cue
                if 0 <= age < cue_length:
                    envelope = math.exp(-age * 8.5)
                    frequency = 980.0 - 520.0 * (age / cue_length)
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
    """Generate captions only when every captioned scene has measured voice timing."""
    if not isinstance(manifest, dict):
        raise ValueError("Episode manifest must be an object.")
    script_path = folder / "script" / "script.json"
    voice_path = folder / "voice" / "voice_manifest.json"
    if not script_path.is_file() or not voice_path.is_file():
        raise FileNotFoundError("Script and voice manifest are required.")
    script = json.loads(script_path.read_text(encoding="utf-8"))
    voice = json.loads(voice_path.read_text(encoding="utf-8"))
    if not isinstance(script, dict) or not isinstance(voice, dict):
        raise ValueError("Script and voice manifest must both be JSON objects.")
    if voice.get("episode_id") != manifest.get("episode_id"):
        raise ValueError("Voice manifest episode ID does not match.")
    scenes = script.get("scenes")
    segments = voice.get("segments")
    if not isinstance(scenes, list) or not isinstance(segments, list):
        raise ValueError("Script scenes and voice segments must both be lists.")

    def scene_id(value: Any, label: str) -> int:
        if isinstance(value, bool) or not (
            isinstance(value, int) or (isinstance(value, str) and value.isdigit())
        ):
            raise ValueError(f"{label} has an invalid scene identity.")
        return int(value)

    voice_by_scene = {}
    for segment in segments:
        if not isinstance(segment, dict):
            raise ValueError("Voice manifest contains an invalid segment.")
        number = scene_id(segment.get("scene"), "Voice segment")
        if number in voice_by_scene:
            raise ValueError(f"Voice manifest contains duplicate scene {number}.")
        voice_by_scene[number] = segment

    def ts(value: float, sep: str) -> str:
        ms = max(0, round(value * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        sec, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d}{sep}{ms:03d}"

    import math
    cues = []
    for scene in scenes:
        if not isinstance(scene, dict):
            raise ValueError("Script contains an invalid scene.")
        line = " ".join(str(scene.get("caption") or scene.get("narration") or "").split())
        if not line:
            continue
        number = scene_id(scene.get("scene"), "Script scene")
        chunks = _caption_chunks(line, max_chars=42)
        raw_start, raw_end = scene.get("start_seconds"), scene.get("end_seconds")
        if (isinstance(raw_start, bool) or not isinstance(raw_start, (int, float))
                or isinstance(raw_end, bool) or not isinstance(raw_end, (int, float))):
            raise ValueError(f"Caption scene {number} has invalid timing values.")
        start, end = float(raw_start), float(raw_end)
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
            raise ValueError(f"Invalid caption scene time range for scene {number}.")
        voice_segment = voice_by_scene.get(number)
        if voice_segment is None:
            raise ValueError(f"Measured voice segment is missing for caption scene {number}.")
        raw_voice_start = voice_segment.get("start_seconds")
        raw_duration = voice_segment.get("audio_duration_seconds")
        if (isinstance(raw_voice_start, bool) or not isinstance(raw_voice_start, (int, float))
                or isinstance(raw_duration, bool) or not isinstance(raw_duration, (int, float))):
            raise ValueError(f"Voice segment {number} has invalid measured timing.")
        voice_start, speech_duration = float(raw_voice_start), float(raw_duration)
        if (not math.isfinite(voice_start) or not math.isfinite(speech_duration)
                or speech_duration <= 0 or abs(voice_start - start) > 0.001):
            raise ValueError(f"Voice segment {number} has invalid or misaligned measured timing.")
        speech_end = min(end, start + speech_duration + 0.25)
        if speech_end <= start:
            raise ValueError(f"Caption speech window is empty for scene {number}.")
        weights = [len(chunk.split()) for chunk in chunks]
        total, cursor = sum(weights), start
        speech_window = speech_end - start
        for i, (chunk, weight) in enumerate(zip(chunks, weights)):
            finish = speech_end if i == len(chunks) - 1 else cursor + speech_window * weight / total
            cues.append({"index": len(cues) + 1, "scene": number,
                         "start_seconds": round(cursor, 3), "end_seconds": round(finish, 3),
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
        "timing_basis": "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
        "timing_note": "Caption cue windows follow measured narration segment duration; verify word-level synchronization before release.",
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
                    + "\n"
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
                "twist": "OBBY COMPLETE!",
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
        filter_graph = (
            "[1:a]volume=1.0[voice];"
            "[2:a]volume=0.16[music];"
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
    """Check caption timing against measured voice segments; malformed data fails closed."""
    import math

    if not isinstance(caption_info, dict) or not isinstance(voice_info, dict):
        return False
    if caption_info.get("timing_basis") != "measured_neural_voice_segment_duration_plus_0.25s_readability_hold":
        return False
    cues = caption_info.get("cues")
    segments = voice_info.get("segments")
    if not isinstance(cues, list) or not cues or not isinstance(segments, list) or not segments:
        return False
    voice_by_scene = {}
    try:
        for item in segments:
            if not isinstance(item, dict):
                return False
            scene_value = item.get("scene")
            if isinstance(scene_value, bool) or not (
                isinstance(scene_value, int)
                or (isinstance(scene_value, str) and scene_value.isdigit())
            ):
                return False
            scene_number = int(scene_value)
            raw_start = item["start_seconds"]
            raw_duration = item["audio_duration_seconds"]
            if (isinstance(raw_start, bool) or not isinstance(raw_start, (int, float))
                    or isinstance(raw_duration, bool) or not isinstance(raw_duration, (int, float))):
                return False
            start = float(raw_start)
            duration = float(raw_duration)
            if not math.isfinite(start) or not math.isfinite(duration) or start < 0 or duration <= 0:
                return False
            if scene_number in voice_by_scene:
                return False
            voice_by_scene[scene_number] = (start, start + duration + 0.251)
        for cue in cues:
            if not isinstance(cue, dict):
                return False
            scene_value = cue.get("scene")
            if isinstance(scene_value, bool) or not (
                isinstance(scene_value, int)
                or (isinstance(scene_value, str) and scene_value.isdigit())
            ):
                return False
            scene_number = int(scene_value)
            raw_start = cue["start_seconds"]
            raw_end = cue["end_seconds"]
            if (isinstance(raw_start, bool) or not isinstance(raw_start, (int, float))
                    or isinstance(raw_end, bool) or not isinstance(raw_end, (int, float))):
                return False
            start = float(raw_start)
            end = float(raw_end)
            if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
                return False
            voice_start, voice_end = voice_by_scene[scene_number]
            if start < voice_start - 0.001 or end > voice_end:
                return False
    except (KeyError, TypeError, ValueError, OverflowError):
        return False
    return True

def _caption_manifest_requires_human_review(caption_info: dict[str, Any]) -> bool:
    """Require generated caption metadata to preserve the mandatory human-review flag."""
    return isinstance(caption_info, dict) and caption_info.get("review_required") is True


def _caption_exports_match_manifest(folder: Path, caption_info: dict[str, Any]) -> tuple[bool, str]:
    """Verify exported SRT/VTT cues match the timed caption manifest."""
    import math
    import re

    if not isinstance(caption_info, dict):
        return False, "Caption manifest must be an object."
    cues = caption_info.get("cues", [])
    if not isinstance(cues, list) or not cues:
        return False, "Caption manifest contains no cues."
    if any(not isinstance(cue, dict) for cue in cues):
        return False, "Caption manifest contains an invalid cue."
    parsed_exports = {}
    patterns = {
        "captions.srt": re.compile(
            r"(?m)^\d+\s*\n(\d{2}:\d{2}:\d{2},\d{3}) --> "
            r"(\d{2}:\d{2}:\d{2},\d{3})\s*\n([^\n]+)"
        ),
        "captions.vtt": re.compile(
            r"(?m)^(\d{2}:\d{2}:\d{2}\.\d{3}) --> "
            r"(\d{2}:\d{2}:\d{2}\.\d{3})\s*\n([^\n]+)"
        ),
    }

    def milliseconds(value: str) -> int:
        hours, minutes, seconds = value.replace(",", ".").split(":")
        whole, fraction = seconds.split(".")
        return ((int(hours) * 60 + int(minutes)) * 60 + int(whole)) * 1000 + int(fraction)

    try:
        expected = []
        for cue in cues:
            start_value = cue.get("start_seconds")
            end_value = cue.get("end_seconds")
            text_value = cue.get("text")
            if (isinstance(start_value, bool) or not isinstance(start_value, (int, float))
                    or isinstance(end_value, bool) or not isinstance(end_value, (int, float))
                    or not isinstance(text_value, str)):
                return False, "Caption manifest contains invalid cue field types."
            start_seconds = float(start_value)
            end_seconds = float(end_value)
            if not math.isfinite(start_seconds) or not math.isfinite(end_seconds):
                return False, "Caption manifest contains non-finite cue timing."
            expected.append((
                round(start_seconds * 1000),
                round(end_seconds * 1000),
                " ".join(text_value.split()),
            ))
        if any(start < 0 or end <= start or not text for start, end, text in expected):
            return False, "Caption manifest contains invalid cue timing or text."
        for filename, pattern in patterns.items():
            path = folder / "captions" / filename
            if not path.is_file():
                return False, f"Missing exported caption file: {filename}."
            exported_text = path.read_text(encoding="utf-8-sig")
            if filename == "captions.vtt" and (
                not exported_text.splitlines() or exported_text.splitlines()[0] != "WEBVTT"
            ):
                return False, "captions.vtt is missing its required WEBVTT header."
            matches = pattern.findall(exported_text)
            timing_lines = [line for line in exported_text.splitlines() if "-->" in line]
            if len(timing_lines) != len(matches):
                return False, f"{filename} contains a malformed caption timing line."
            if filename == "captions.srt":
                exported_lines = exported_text.splitlines()
                cue_numbers = [
                    int(line.strip())
                    for index, line in enumerate(exported_lines[:-1])
                    if re.fullmatch(r"\d+", line.strip())
                    and "-->" in exported_lines[index + 1]
                ]
                if cue_numbers != list(range(1, len(matches) + 1)):
                    return False, "captions.srt cue numbering is missing, duplicated, or out of order."
            actual = [(milliseconds(start), milliseconds(end), " ".join(line.split()))
                      for start, end, line in matches]
            if actual != expected:
                return False, f"{filename} cues do not exactly match caption_manifest.json."
            parsed_exports[filename] = len(actual)
    except (OSError, KeyError, TypeError, ValueError, OverflowError):
        return False, "Caption manifest or exported caption file is malformed."
    return True, f"SRT and VTT both contain {len(expected)} cues matching the caption manifest."

def _voice_manifest_is_complete(folder: Path, voice_info: dict[str, Any],
                                episode_id: str, script_info: dict[str, Any]) -> tuple[bool, str]:
    """Require a measured, non-empty narration segment for every scripted scene."""
    if not isinstance(voice_info, dict) or not isinstance(script_info, dict):
        return False, "Voice manifest and script must both be objects."
    segments = voice_info.get("segments", [])
    scenes = script_info.get("scenes", [])
    if voice_info.get("episode_id") != episode_id or not isinstance(segments, list) or not isinstance(scenes, list):
        return False, "Voice manifest identity or segment list is invalid."
    import struct
    import wave

    narration_name = voice_info.get("narration_file", "narration.wav")
    if not isinstance(narration_name, str) or not narration_name or Path(narration_name).name != narration_name:
        return False, "Combined narration filename is invalid."
    narration_path = folder / "voice" / narration_name
    if not narration_path.is_file():
        return False, "Combined narration WAV is missing."

    def wav_metrics(path: Path) -> tuple[bool, float]:
        try:
            with wave.open(str(path), "rb") as wav_file:
                channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                sample_rate = wav_file.getframerate()
                frame_count = wav_file.getnframes()
                if channels < 1 or sample_width != 2 or sample_rate < 8000 or frame_count <= 0:
                    return False, 0.0
                duration = frame_count / sample_rate
                frames = wav_file.readframes(frame_count)
            audible = bool(frames) and max(
                abs(sample[0]) for sample in struct.iter_unpack("<h", frames)
            ) >= 32
            return audible, duration
        except (OSError, wave.Error, EOFError, struct.error):
            return False, 0.0

    narration_audible, narration_duration = wav_metrics(narration_path)
    if not narration_audible:
        return False, "Combined narration WAV is invalid, empty, or near-silent."
    by_scene = {}
    used_segment_files = set()
    for segment in segments:
        if not isinstance(segment, dict):
            return False, "Voice manifest contains an invalid segment."
        try:
            scene_value = segment["scene"]
            if isinstance(scene_value, bool) or not (
                isinstance(scene_value, int)
                or (isinstance(scene_value, str) and scene_value.isdigit())
            ):
                return False, "Voice segment has an invalid scene identity."
            scene = int(scene_value)
            raw_duration = segment["audio_duration_seconds"]
            raw_start = segment["start_seconds"]
            filename = segment["file"]
            if (isinstance(raw_duration, bool) or not isinstance(raw_duration, (int, float))
                    or isinstance(raw_start, bool) or not isinstance(raw_start, (int, float))
                    or not isinstance(filename, str)):
                return False, "Voice segment has invalid timing or filename types."
            duration = float(raw_duration)
            start = float(raw_start)
        except (KeyError, TypeError, ValueError, OverflowError):
            return False, "Voice segment is missing measured timing or file metadata."
        import math
        if (scene in by_scene or filename in used_segment_files
                or not math.isfinite(duration) or not math.isfinite(start)
                or duration <= 0 or start < 0 or not filename or Path(filename).name != filename):
            return False, f"Voice segment {scene} has duplicate or invalid metadata."
        used_segment_files.add(filename)
        segment_path = folder / "voice" / filename
        if not segment_path.is_file():
            return False, f"Voice segment audio file is missing for scene {scene}."
        audible, measured_duration = wav_metrics(segment_path)
        if not audible:
            return False, f"Voice segment audio for scene {scene} is invalid, empty, or near-silent."
        if abs(measured_duration - duration) > 0.25:
            return False, f"Voice segment duration for scene {scene} does not match its measured WAV duration."
        if start + measured_duration > narration_duration + 0.001:
            return False, f"Voice segment for scene {scene} extends beyond the combined narration WAV."
        by_scene[scene] = segment
    try:
        expected_scenes = set()
        for scene_info in scenes:
            if not isinstance(scene_info, dict):
                return False, "Script contains a scene with invalid identity metadata."
            scene_value = scene_info.get("scene")
            if isinstance(scene_value, bool) or not (
                isinstance(scene_value, int)
                or (isinstance(scene_value, str) and scene_value.isdigit())
            ):
                return False, "Script contains invalid scene identity metadata."
            expected_scenes.add(int(scene_value))
    except (TypeError, ValueError, OverflowError):
        return False, "Script contains invalid scene identity metadata."
    if not expected_scenes or len(expected_scenes) != len(scenes) or set(by_scene) != expected_scenes:
        return False, "Every scripted scene must have exactly one measured voice segment."
    return True, f"Measured narration segments are present for all {len(expected_scenes)} scenes."

def _safe_visual_comparison(compare_fn: Any, **kwargs: Any) -> dict[str, Any]:
    """Convert visual-comparison crashes or malformed output into a blocking result."""
    try:
        result = compare_fn(**kwargs)
    except Exception as exc:
        return {
            "status": "FAILED",
            "summary": f"Visual comparison failed: {type(exc).__name__}: {exc}",
        }
    if not isinstance(result, dict):
        return {"status": "FAILED", "summary": "Visual comparison returned malformed output."}
    return result


def _run_media_command(command: list[str]) -> tuple[Any | None, str]:
    """Run a media inspection command without letting tool failures bypass QA reporting."""
    import subprocess

    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, f"Media inspection command failed: {type(exc).__name__}: {exc}"
    return result, ""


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

    def read_json_object(path: Path) -> dict[str, Any]:
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            return {}
        return value if isinstance(value, dict) else {}

    render_info = read_json_object(render_manifest_path)
    caption_info = read_json_object(caption_manifest_path)
    record("render_manifest_json", bool(render_info),
           "Render manifest must be valid JSON containing an object.")
    record("caption_manifest_json", bool(caption_info),
           "Caption manifest must be valid JSON containing an object.")
    record("episode_identity", render_info.get("episode_id") == manifest.get("episode_id")
           and caption_info.get("episode_id") == manifest.get("episode_id"),
           "Render and caption manifests must match the current episode ID.")

    brief = manifest.get("brief", {})
    duration_value = brief.get("duration_seconds", 0) if isinstance(brief, dict) else 0
    expected_duration = duration_value if isinstance(duration_value, int) and not isinstance(duration_value, bool) else 0
    import math
    try:
        reported_duration = float(render_info.get("duration_seconds", 0))
    except (TypeError, ValueError, OverflowError):
        reported_duration = float("nan")
    if not math.isfinite(reported_duration):
        reported_duration = float("nan")
    record("render_manifest", render_info.get("resolution") == "720x1280"
           and abs(reported_duration - expected_duration) <= 1.0
           and render_info.get("verification") is not None,
           f"Manifest reports {render_info.get('resolution')} and {reported_duration:.2f}s; expected 720x1280 and {expected_duration}s.")

    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    probe_valid = False
    if not ffprobe:
        record("ffprobe_streams", False, "ffprobe is unavailable; install FFmpeg before QA.")
        record("audio_true_peak", False, "ffprobe is unavailable; decoded AAC true-peak verification cannot run.")
    else:
        probe, probe_error = _run_media_command(
            [ffprobe, "-v", "error", "-show_entries",
             "format=duration,size:stream=codec_type,width,height",
             "-of", "json", str(video)]
        )
        if probe is None:
            record("ffprobe_streams", False, probe_error)
            record("audio_true_peak", False, "Audio peak check skipped because ffprobe failed.")
        else:
            try:
                details = json.loads(probe.stdout)
                if not isinstance(details, dict):
                    raise ValueError("ffprobe output must be a JSON object")
                streams = details.get("streams")
                format_info = details.get("format")
                if not isinstance(streams, list) or not isinstance(format_info, dict):
                    raise ValueError("ffprobe output is missing valid streams or format metadata")
                video_stream = next(
                    (item for item in streams if isinstance(item, dict) and item.get("codec_type") == "video"),
                    None,
                )
                audio_stream = next(
                    (item for item in streams if isinstance(item, dict) and item.get("codec_type") == "audio"),
                    None,
                )
                actual_duration = float(format_info.get("duration", "nan"))
                actual_size = int(format_info.get("size", 0))
                if not math.isfinite(actual_duration):
                    raise ValueError("ffprobe duration is not finite")
                probe_valid = bool(
                    video_stream and audio_stream
                    and video_stream.get("width") == 720
                    and video_stream.get("height") == 1280
                    and actual_size > 100_000
                    and abs(actual_duration - expected_duration) <= 1.0
                )
                record(
                    "ffprobe_streams", probe_valid,
                    f"Actual file: {actual_size} bytes, {actual_duration:.2f}s, "
                    f"video={video_stream}, audio={'present' if audio_stream else 'missing'}.",
                )
            except (TypeError, ValueError, OverflowError, json.JSONDecodeError) as exc:
                record("ffprobe_streams", False, f"Malformed ffprobe output: {type(exc).__name__}: {exc}")
                record("audio_true_peak", False, "Audio peak check skipped because ffprobe metadata was invalid.")
            if not probe_valid:
                record("audio_true_peak", False, "Audio peak check skipped because ffprobe stream or file validation failed.")
            else:
                if not ffmpeg:
                    record("audio_true_peak", False, "ffmpeg is unavailable; decoded AAC true-peak verification cannot run.")
                else:
                    peak_check, peak_error = _run_media_command(
                        [ffmpeg, "-hide_banner", "-i", str(video), "-filter_complex",
                         "ebur128=peak=true", "-f", "null", "-"]
                    )
                    if peak_check is None:
                        record("audio_true_peak", False, peak_error)
                    else:
                        import re
                        peak_match = re.search(
                            r"True peak:\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS",
                            peak_check.stderr,
                            flags=re.DOTALL,
                        )
                        try:
                            true_peak_dbfs = float(peak_match.group(1)) if peak_match else None
                        except (TypeError, ValueError, OverflowError):
                            true_peak_dbfs = None
                        peak_valid = true_peak_dbfs is not None and math.isfinite(true_peak_dbfs) and true_peak_dbfs <= -1.0
                        record(
                            "audio_true_peak",
                            peak_valid,
                            f"Decoded AAC true peak: {true_peak_dbfs:.1f} dBFS (required <= -1.0 dBFS)."
                            if true_peak_dbfs is not None else
                            "Could not parse decoded AAC true-peak measurement; audio gate fails closed.",
                        )
    cues = caption_info.get("cues", [])
    cue_valid = isinstance(cues, list) and bool(cues) and all(
        isinstance(cue, dict)
        and isinstance(cue.get("start_seconds"), (int, float))
        and not isinstance(cue.get("start_seconds"), bool)
        and isinstance(cue.get("end_seconds"), (int, float))
        and not isinstance(cue.get("end_seconds"), bool)
        and 0 <= cue["start_seconds"] < cue["end_seconds"] <= expected_duration + 0.05
        for cue in cues
    )
    record("caption_timing", cue_valid,
           f"{len(cues)} caption cues; all cue ranges must fit within 0–{expected_duration}s.")
    record(
        "caption_review_required_flag",
        _caption_manifest_requires_human_review(caption_info),
        "Caption manifest must explicitly preserve review_required=true; automated QA never replaces creator review.",
    )
    voice_manifest_path = folder / "voice" / "voice_manifest.json"
    script_path = folder / "script" / "script.json"
    voice_info = read_json_object(voice_manifest_path) if voice_manifest_path.is_file() else {}
    script_info = read_json_object(script_path) if script_path.is_file() else {}
    voice_complete, voice_detail = _voice_manifest_is_complete(
        folder, voice_info, str(manifest.get("episode_id", "")), script_info
    )
    record("voice_segment_completeness", voice_complete, voice_detail)
    caption_voice_aligned = _caption_cues_align_to_voice_segments(caption_info, voice_info)
    record(
        "caption_narration_alignment",
        caption_voice_aligned,
        "Caption cues must use measured voice-segment durations and remain within each spoken segment plus a 0.25s readability hold.",
    )
    caption_exports_valid, caption_exports_detail = _caption_exports_match_manifest(folder, caption_info)
    record("caption_export_integrity", caption_exports_valid, caption_exports_detail)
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
    comparison = _safe_visual_comparison(
        compare_episode_frames,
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


def _release_platform_copy(
    story: dict[str, Any], platform: str, manifest_title: str | None = None
) -> dict[str, Any]:
    """Build episode-aware platform copy without borrowing another episode's plot."""
    title = str(manifest_title or story.get("title") or "Roblox Challenge").strip()
    logline = str(story.get("logline") or title).strip()
    premise = str(story.get("premise") or logline).strip()
    theme = str(story.get("world_theme") or "").strip().lower()
    theme_tags = {
        "lava_obby": ["#LavaObby", "#ObbyChallenge"],
        "underwater_temple": ["#UnderwaterAdventure", "#TempleObby"],
        "sky_fortress": ["#SkyIsland", "#AdventureChallenge"],
    }.get(theme, ["#GamingChallenge"])
    common = ["#Roblox", "#RobloxChallengePH"]
    if platform == "youtube":
        return {
            "title": f"{title} | Roblox Challenge PH"[:95],
            "description": f"{logline} {premise} Original family-friendly animation from ROBLOX CHALLENGE PH.",
            "hashtags": ["#Shorts", *common, *theme_tags],
            "tags": [
                "Roblox", "Roblox Challenge PH", "Gaming Challenge",
                "Family Friendly Animation",
                *({"lava_obby": ["Lava Obby Challenge"],
                   "underwater_temple": ["Underwater Temple Adventure"],
                   "sky_fortress": ["Sky Island Rescue"]}.get(theme, [])),
                *[tag.lstrip("#") for tag in theme_tags],
            ],
        }
    if platform == "facebook":
        return {
            "title": title[:95],
            "description": f"{premise} Follow ROBLOX CHALLENGE PH for more family-friendly animated challenges.",
            "hashtags": ["#FacebookReels", *common, *theme_tags],
        }
    if platform == "tiktok":
        return {
            "title": f"Can You Beat {title}?"[:95],
            "description": f"{logline} Which part of {title} would you try first? Follow for the next original animated challenge.",
            "hashtags": ["#TikTokGaming", *common, *theme_tags],
        }
    raise ValueError(f"Unsupported release platform: {platform}")


def run_release(folder: Path, manifest: dict[str, Any]) -> list[str]:
    """Prepare episode-aware creator-review metadata; never upload, schedule, or publish."""
    if not isinstance(manifest, dict):
        raise ValueError("Release package blocked: episode manifest must be an object.")
    qa_path = folder / "qa" / "qa_report.json"
    story_path = folder / "story" / "story.json"
    script_path = folder / "script" / "script.json"
    if not all(path.is_file() for path in (qa_path, story_path, script_path)):
        raise FileNotFoundError("QA report, story, and script are required before release packaging.")

    def read_release_object(path: Path, label: str) -> dict[str, Any]:
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError(f"Release package blocked: {label} is not valid readable JSON.") from exc
        if not isinstance(value, dict):
            raise ValueError(f"Release package blocked: {label} must be a JSON object.")
        return value

    qa = read_release_object(qa_path, "QA report")
    if qa.get("status") != "PASSED":
        raise ValueError("Release package blocked: technical QA has not passed.")
    story = read_release_object(story_path, "story")
    script = read_release_object(script_path, "script")
    allowed = {"youtube", "facebook", "tiktok"}
    brief = manifest.get("brief", {})
    requested_platforms = brief.get("platforms", []) if isinstance(brief, dict) else []
    if not isinstance(requested_platforms, list) or not requested_platforms or any(
        not isinstance(item, str) or item.lower() not in allowed for item in requested_platforms
    ):
        raise ValueError("Platforms must be selected from youtube, facebook, and tiktok.")
    platforms = list(dict.fromkeys(item.lower() for item in requested_platforms))
    title = str(manifest.get("title") or story.get("title") or "Untitled episode").strip()
    platforms_data = {}
    for platform in platforms:
        copy = _release_platform_copy(story, platform, title)
        platforms_data[platform] = {
            "title": copy["title"],
            "description": copy["description"],
            "hashtags": copy["hashtags"],
            **({"tags": list(copy["tags"])} if "tags" in copy else {}),
            "video_file": "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
            "caption_files": ["captions/captions.srt", "captions/captions.vtt"],
            "thumbnail_draft": "thumbnail/thumbnail_concept.svg",
            "thumbnail_warning": "SVG concept only; export and review a platform-ready image before posting.",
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
        "- [ ] Export and approve a platform-ready thumbnail (the supplied SVG is a concept draft).",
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