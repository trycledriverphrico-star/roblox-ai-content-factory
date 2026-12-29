import json
from pathlib import Path

import unittest

from factory.departments import _episode_hero_profile, _story_data

ROOT = Path(__file__).resolve().parents[1]
BASE_PROFILE = json.loads(
    (ROOT / "godot/hero_factory_prototype/hero_profile.json").read_text(encoding="utf-8")
)
GODOT_SOURCE = (
    ROOT / "godot/hero_factory_prototype/hero_factory.gd"
).read_text(encoding="utf-8")


def test_episode_profiles_generate_distinct_actual_hero_designs():
    profiles = [
        _episode_hero_profile(BASE_PROFILE, f"E_GEOMETRY_{index}", "A New Obby")
        for index in range(40)
    ]
    distinct = {}
    for profile in profiles:
        design = profile["design"]
        key = (
            design["archetype"],
            design["hair_style"],
            design["headwear"],
            design["outfit_silhouette"],
            tuple(profile["dimensions"]["head"]),
            tuple(profile["dimensions"]["torso"]),
        )
        distinct[key] = profile
    assert len(distinct) >= 2, "Episode generation must create more than a recolored hero"


def test_godot_renderer_consumes_design_fields_as_visible_geometry():
    for marker in (
        'design.get("headwear"',
        'design.get("hair_style"',
        'design.get("outfit_silhouette"',
        '"OriginalDivingHelmetGlass"',
        '"EpisodeHeadband"',
        '"EpisodeCrownBand"',
        '"GoggleFrame"',
        '"HairSpike_%d"',
        '"SweptHair"',
        '"Curl_%d"',
        '"TallQuiff"',
        '"SweptBackHair"',
        '"EpisodeOuterLayerLeft"',
        '"HoodSilhouette"',
        '"ExplorerVestFront"',
    ):
        assert marker in GODOT_SOURCE, f"Renderer is missing visible hero geometry: {marker}"


def test_episode_hero_identity_is_not_the_reusable_episode_one_skin():
    profile = _episode_hero_profile(BASE_PROFILE, "E_UNIQUE_TEST", "A New Obby")
    assert profile["profile_id"] == "episode_hero_E_UNIQUE_TEST"
    assert profile["approval"]["reuse_across_all_episodes"] is False
    assert profile["constraints"]["episode_specific_design"] is True
    assert profile["constraints"]["palette_only_variation_forbidden"] is True
    assert profile["approval"]["channel_identity"] == "positive_confident_smile_success_aura"


def test_generic_obby_title_does_not_force_episode_two_hero_or_world():
    profile = _episode_hero_profile(BASE_PROFILE, "EPISODE_3", "Can You Beat This Obby?")
    assert profile["design"]["archetype"] != "deep_sea_explorer"
    with unittest.TestCase().assertRaisesRegex(ValueError, "genuinely new third world/course renderer"):
        _story_data({
            "episode_id": "EPISODE_3",
            "title": "Can You Beat This Obby?",
            "brief": {"duration_seconds": 35},
        })


def test_generated_timestamp_id_is_not_mistaken_for_episode_number():
    story = _story_data({
        "episode_id": "E20261230_123456_abcd",
        "title": "A New Challenge",
        "brief": {"duration_seconds": 35},
    })
    assert story["world_theme"] == "lava_obby"


def test_explicit_episode_number_three_remains_blocked():
    with unittest.TestCase().assertRaisesRegex(ValueError, "genuinely new third world/course renderer"):
        _story_data({
            "episode_id": "E20261230_123456_abcd",
            "episode_number": 3,
            "title": "A New Challenge",
            "brief": {"duration_seconds": 35},
        })


def test_underwater_world_requires_explicit_theme_or_specific_title():
    story = _story_data({
        "episode_id": "EPISODE_2",
        "title": "The Sunken Temple",
        "world_theme": "underwater_temple",
        "brief": {"duration_seconds": 35},
    })
    assert story["world_theme"] == "underwater_temple"
