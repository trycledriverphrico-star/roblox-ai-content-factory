"""Keep the Godot hero moving through nearly the full episode runtime."""
from pathlib import Path
import re


SOURCE = Path(__file__).resolve().parents[1] / "godot" / "hero_factory_prototype" / "hero_factory.gd"


def test_six_route_jumps_fill_the_48_second_episode():
    source = SOURCE.read_text(encoding="utf-8")
    match = re.search(r"const JUMP_DURATION := ([0-9.]+)", source)
    assert match, "Godot jump duration constant is missing"
    jump_duration = float(match.group(1))
    route_jumps = 6  # Seven route points create six platform-to-platform jumps.
    episode_duration = 48.0
    travel_duration = route_jumps * jump_duration
    assert travel_duration == 45.0
    assert 0.0 < episode_duration - travel_duration <= 3.0
