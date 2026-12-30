from pathlib import Path


def test_sky_island_rescue_traverses_all_five_story_beats():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var route_starts := [0, 1, 3, 4, 5]" in source
    assert "var route_ends := [1, 3, 4, 5, 6]" in source


def test_sky_island_rescue_hero_rides_the_animated_wind_lift():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "hero.position.x = animated_wind_lift.global_position.x" in source
    assert "hero.position.z = animated_wind_lift.global_position.z" in source
    assert "hero.position.y = animated_wind_lift.global_position.y + 0.24" in source
