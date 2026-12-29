from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "render_episode2.py"


def test_episode2_is_a_distinct_underwater_temple_world():
    source = SCRIPT.read_text(encoding="utf-8")
    required = (
        "THE SUNKEN TEMPLE!",
        "DIVE THROUGH THE RUINS!",
        "WEAVE THE KELP MAZE!",
        "THE PEARL GATE TRIAL!",
        "Ancient stepped stone ruins",
        "TWISTING KELP GARDEN",
        "PEARL RING ASCENT",
        "TEMPLE OF THE TIDAL PEARL",
        "Deep-ocean gradient",
    )
    for marker in required:
        assert marker in source, f"Episode 2 world marker missing: {marker}"


def test_episode2_has_a_new_explorer_character_design():
    source = SCRIPT.read_text(encoding="utf-8")
    required = (
        "original deep-sea explorer",
        "Large golden diving helmet",
        "Visible friendly face behind glass",
        "Orange flippers",
        "teal wetsuit",
        "Helmet side fittings and oxygen pack",
    )
    for marker in required:
        assert marker in source, f"Episode 2 hero feature missing: {marker}"


def test_episode2_does_not_reuse_episode1_lava_course():
    source = SCRIPT.read_text(encoding="utf-8").lower()
    forbidden = (
        "the impossible lava run",
        "the lava is rising",
        "lava jump challenge",
        "floating platform run",
        "lava basin",
        "floating platforms",
    )
    for marker in forbidden:
        assert marker not in source, f"Reused Episode 1 course marker found: {marker}"
