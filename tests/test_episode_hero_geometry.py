import json
from pathlib import Path

from factory.departments import _episode_hero_profile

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
