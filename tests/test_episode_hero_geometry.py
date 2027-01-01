import json
from pathlib import Path

import unittest

from factory.departments import _episode_hero_profile, _register_hero_identity, _story_data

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
    signatures = [profile["design"]["identity_signature"] for profile in profiles]
    assert len(set(signatures)) == len(signatures), "The test batch must not recycle a visible hero design"
    assert all(len(signature) == 64 for signature in signatures)
    assert all(
        len(profile["design"]["identity_axes"]) >= 8
        for profile in profiles
    ), "Hero uniqueness must be based on visible geometry, not palette alone"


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
    assert profile["design"]["identity_signature"]
    assert "accessory_set" in profile["design"]["identity_axes"]
    assert profile["approval"]["channel_identity"] == "positive_confident_smile_success_aura"


def test_generic_episode_three_selects_the_new_sky_fortress_world():
    profile = _episode_hero_profile(BASE_PROFILE, "EPISODE_3", "Sky Fortress: Wind Citadel")
    assert profile["design"]["archetype"] != "deep_sea_explorer"
    story = _story_data({
        "episode_id": "EPISODE_3",
        "episode_number": 3,
        "title": "Can You Beat This Obby?",
        "brief": {"duration_seconds": 35},
    })
    assert story["world_theme"] == "sky_fortress"
    assert story["title"] == "SKY FORTRESS: WIND CITADEL"
    assert "rotating wind gates" in story["premise"]


def test_generated_timestamp_id_is_not_mistaken_for_episode_number():
    story = _story_data({
        "episode_id": "E20261230_123456_abcd",
        "title": "A New Challenge",
        "brief": {"duration_seconds": 35},
    })
    assert story["world_theme"] == "lava_obby"


def test_explicit_episode_number_three_routes_to_sky_fortress():
    story = _story_data({
        "episode_id": "E20261230_123456_abcd",
        "episode_number": 3,
        "title": "A New Challenge",
        "brief": {"duration_seconds": 35},
    })
    assert story["world_theme"] == "sky_fortress"


def test_underwater_world_requires_explicit_theme_or_specific_title():
    story = _story_data({
        "episode_id": "EPISODE_2",
        "title": "The Sunken Temple",
        "world_theme": "underwater_temple",
        "brief": {"duration_seconds": 35},
    })
    assert story["world_theme"] == "underwater_temple"

def test_sky_fortress_world_profile_and_renderer_dispatch_are_present():
    story = _story_data({
        "episode_id": "EPISODE_3",
        "episode_number": 3,
        "title": "Sky Fortress",
        "brief": {"duration_seconds": 35},
    })
    assert story["world_theme"] == "sky_fortress"
    for marker in (
        'if theme == "sky_fortress":',
        "_build_sky_fortress_course()",
        '"SuspendedCitadelPlatform_%02d"',
        '"AnimatedWindGateRotor_%02d"',
        '"DistantFloatingFortressTower_%02d"',
        '"SkyBridgeSpan_%02d"',
        '"WindCitadelVictoryDeck"',
        'var sky_fortress := str(world_profile.get("theme", "")) == "sky_fortress"',
        '"sky_fortress"]',
    ):
        assert marker in GODOT_SOURCE, f"Sky Fortress renderer is missing: {marker}"


def test_episode_one_and_two_world_selection_remains_unchanged():
    lava = _story_data({
        "episode_id": "EPISODE_1",
        "episode_number": 1,
        "title": "Lava Obby",
        "brief": {"duration_seconds": 35},
    })
    underwater = _story_data({
        "episode_id": "EPISODE_2",
        "episode_number": 2,
        "title": "The Sunken Temple",
        "brief": {"duration_seconds": 35},
    })
    assert lava["world_theme"] == "lava_obby"
    assert underwater["world_theme"] == "underwater_temple"


def test_episode_four_remains_blocked_until_another_world_renderer_exists():
    with unittest.TestCase().assertRaisesRegex(ValueError, "Episode 4 and later"):
        _story_data({
            "episode_id": "EPISODE_4",
            "episode_number": 4,
            "title": "A New Challenge",
            "brief": {"duration_seconds": 35},
        })


def test_persistent_hero_registry_records_and_rejects_cross_episode_collisions(tmp_path):
    a, b = tmp_path / "episode_a", tmp_path / "episode_b"
    a.mkdir(); b.mkdir()
    pa = _episode_hero_profile(BASE_PROFILE, "EP_A", "A New Obby")
    pb = _episode_hero_profile(BASE_PROFILE, "EP_B", "Another Obby")
    registry = _register_hero_identity(a, "EP_A", pa)
    signature = pa["design"]["identity_signature"]
    assert json.loads(registry.read_text())["identities"][signature]["episode_id"] == "EP_A"
    _register_hero_identity(a, "EP_A", pa)
    pb["design"]["identity_signature"] = signature
    with unittest.TestCase().assertRaisesRegex(RuntimeError, "collision"):
        _register_hero_identity(b, "EP_B", pb)


def test_persistent_hero_registry_fails_closed_on_corrupt_data(tmp_path):
    episode = tmp_path / "episode_a"; episode.mkdir()
    (tmp_path / ".hero_identity_registry.json").write_text("{broken")
    with unittest.TestCase().assertRaisesRegex(RuntimeError, "unreadable"):
        _register_hero_identity(episode, "EP_A", _episode_hero_profile(BASE_PROFILE, "EP_A", "A New Obby"))


def test_persistent_hero_registry_backfills_prior_episode_packages(tmp_path):
    prior = tmp_path / "episode_prior" / "assets" / "godot_project"
    current = tmp_path / "episode_current"
    prior.mkdir(parents=True); current.mkdir()
    pp = _episode_hero_profile(BASE_PROFILE, "EP_PRIOR", "Prior Obby")
    (prior / "hero_instance.json").write_text(json.dumps({"episode_id":"EP_PRIOR",
        "identity_signature":pp["design"]["identity_signature"]}))
    registry = _register_hero_identity(current, "EP_CURRENT",
        _episode_hero_profile(BASE_PROFILE, "EP_CURRENT", "Current Obby"))
    assert json.loads(registry.read_text())["identities"][pp["design"]["identity_signature"]]["episode_id"] == "EP_PRIOR"


def test_persistent_hero_registry_backfills_history_even_when_registry_is_partially_populated(tmp_path):
    prior = tmp_path / "episode_prior" / "assets" / "godot_project"
    current = tmp_path / "episode_current"
    prior.mkdir(parents=True); current.mkdir()
    prior_profile = _episode_hero_profile(BASE_PROFILE, "EP_PRIOR_PARTIAL", "Prior Obby")
    signature = prior_profile["design"]["identity_signature"]
    (prior / "hero_instance.json").write_text(json.dumps({
        "episode_id": "EP_PRIOR_PARTIAL",
        "identity_signature": signature,
    }), encoding="utf-8")
    existing_signature = "a" * 64
    (tmp_path / ".hero_identity_registry.json").write_text(json.dumps({
        "schema_version": 1,
        "identities": {
            existing_signature: {"episode_id": "EP_ALREADY_REGISTERED", "source": "generated"}
        },
    }), encoding="utf-8")
    registry = _register_hero_identity(
        current,
        "EP_CURRENT_PARTIAL",
        _episode_hero_profile(BASE_PROFILE, "EP_CURRENT_PARTIAL", "Current Obby"),
    )
    identities = json.loads(registry.read_text(encoding="utf-8"))["identities"]
    assert identities[signature]["episode_id"] == "EP_PRIOR_PARTIAL"
    assert identities[existing_signature]["episode_id"] == "EP_ALREADY_REGISTERED"
