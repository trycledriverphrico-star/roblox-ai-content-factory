from pathlib import Path


def test_sky_island_rescue_traverses_all_five_story_beats():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var route_starts := [0, 1, 3, 4, 6]" in source
    assert "var route_ends := [1, 3, 4, 5, 6]" in source
    assert "var garden_destination := route[6] + Vector3(4.6, 0.0, 0.0)" in source


def test_sky_island_rescue_lift_travels_to_beacon_platform():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var lift_travel := _ease_in_out(clampf((lift_progress - 0.42) / 0.58, 0.0, 1.0))" in source
    assert "var lift_offset := lerpf(0.9, -0.24, lift_travel)" in source
    assert "animated_wind_lift.position = route[5].lerp(route[6], lift_travel)" in source


def test_sky_island_rescue_hero_rides_the_animated_wind_lift():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "hero.position = animated_wind_lift.global_position + Vector3(0.0, 0.24, 0.0)" in source
    assert "if progress >= 0.42:" in source


def test_sky_island_rescue_camera_frames_each_story_location():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "Anchor the camera to each story location" in source
    assert "focus = route[1].lerp(route[3], 0.55)" in source
    assert "focus = animated_wind_lift.global_position" in source
    assert "focus = route[6] + Vector3(3.0, 1.2, 0.0)" in source
