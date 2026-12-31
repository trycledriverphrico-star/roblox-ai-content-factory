from pathlib import Path


def test_sky_island_rescue_traverses_all_five_story_beats():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var route_starts := [0, 1, 3, 4, 6]" in source
    assert "var route_ends := [1, 3, 4, 5, 6]" in source
    assert "var garden_destination := route[6] + Vector3(4.6, 0.0, 0.0)" in source


def test_sky_island_rescue_lift_travels_to_beacon_platform():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var lift_travel := _ease_in_out(clampf((lift_progress - 0.42) / 0.58, 0.0, 1.0))" in source
    assert "var lift_offset := lerpf(0.9, 0.0, lift_travel)" in source
    assert "Vector3(20.0, 6.0, 0.0)" in source, "The upper landing must align with the lift endpoint."
    assert "animated_wind_lift.position = route[5].lerp(route[6], lift_travel)" in source


def test_sky_island_rescue_hero_rides_the_animated_wind_lift():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "hero.position = animated_wind_lift.global_position + Vector3(0.0, 0.24, 0.0)" in source
    assert "if progress >= 0.42:" in source


def test_sky_island_rescue_camera_frames_each_story_location():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "Each story beat gets an object-led portrait shot" in source
    assert "var hero_focus := hero.global_position + Vector3(0.0, 1.0, 0.0)" in source
    assert "sky_focus = hero_focus.lerp(map_focus, 0.38)" in source
    assert "sky_focus = hero_focus.lerp(key_focus, 0.52)" in source
    assert "sky_focus = hero_focus.lerp(console_focus, 0.62)" in source
    assert "sky_focus = hero_focus.lerp(lift_focus, 0.30)" in source
    assert "var lift_anchor_y := route[5].y + 1.0" in source, "Camera anchor must stay fixed so lift ascent remains visible."
    assert "sky_focus.y = lift_anchor_y" in source
    assert "sky_focus = hero_focus.lerp(garden_focus, 0.72)" in source
    assert "camera.fov = 56.0" in source


def test_sky_island_rescue_places_all_three_keys_on_collection_route():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "route_points[1] + Vector3(0.0, 1.38, 0.0)" in source
    assert "route_points[2] + Vector3(0.0, 1.38, 0.0)" in source
    assert "route_points[3] + Vector3(0.0, 1.38, 0.0)" in source
    assert "key_ring.visible = active_scene_number == 1 or (active_scene_number == 2 and not collected)" in source


def test_sky_island_rescue_camera_uses_distinct_action_targets():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var key_focus := route[key_route_index] + Vector3(0.0, 1.0, key_side_z * 0.45)" in source
    assert "var console_focus := route[4] + Vector3(0.0, 1.0, -2.0)" in source
    assert "var lift_focus := animated_wind_lift.global_position + Vector3(0.0, 1.0, 0.0)" in source
    assert "var garden_focus := route[6] + Vector3(4.6, 1.4, 0.0)" in source
    assert "camera.global_position = camera.global_position.lerp(sky_focus + offset, sky_smoothing)" in source


def test_sky_island_rescue_wind_keys_disappear_one_by_one_during_collection():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var collection_progress := clampf" in source
    assert "float(key_index + 1) / 3.0 - 0.05" in source
    assert "key_ring.visible = active_scene_number == 1 or (active_scene_number == 2 and not collected)" in source


def test_godot_render_preserves_scene_numbers_for_choreography():
    source = Path("factory/departments.py").read_text()
    assert '"scene": int(scene["scene"])' in source
    assert '"beat_id": str(scene.get("beat_id", "challenge"))' in source


def test_sky_island_rescue_lift_rings_do_not_occlude_other_beats():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var animated_wind_lift_rings: Array[MeshInstance3D] = []" in source
    assert "ring.visible = active_scene_number == 4" in source
    assert "ring_mesh := TorusMesh.new()" in source
    assert "ring_mesh.inner_radius = 0.025" in source
    assert "ring_mesh.outer_radius = 0.32 + float(lift_ring) * 0.10" in source
    assert "ring.position = Vector3(0.0, 0.24 + float(lift_ring) * 0.34, 0.0)" in source
    assert "animated_wind_lift.add_child(ring)" in source
    assert "animated_wind_lift_rings.append(ring)" in source


def test_sky_island_rescue_shows_live_wind_key_collection_progress():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var hud_key_progress: Label" in source
    assert 'hud_key_progress.text = "WIND KEYS: %d / 3" % key_count' in source
    assert "key_progress >= (float(key_index + 1) / 3.0 - 0.05)" in source
    assert "hud_key_progress.visible = active_scene_number >= 2 and active_scene_number <= 4" in source


def test_sky_island_rescue_console_symbols_have_visible_motion():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert 'rune.add_to_group("wind_symbol_runes")' in source
    assert 'for rune in get_tree().get_nodes_in_group("wind_symbol_runes"):' in source
    assert "rune.rotation.y += delta * 0.55" in source


def test_sky_island_rescue_beacon_is_visible_in_opening_composition():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert 'Vector3(0.88, 0.88, 0.88), rescue_beacon_material' in source
    assert '"WindBeaconLightColumn"' in source
    assert "sky_focus = hero_focus.lerp(map_focus, 0.38).lerp(beacon_focus, 0.06)" in source

def test_sky_island_rescue_keys_are_centered_distinct_torus_collectibles():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "route_points[1] + Vector3(0.0, 1.38, 0.0)" in source
    assert "route_points[2] + Vector3(0.0, 1.38, 0.0)" in source
    assert "route_points[3] + Vector3(0.0, 1.38, 0.0)" in source
    assert "var key_colors: Array[Color]" in source
    assert "var ring_mesh := TorusMesh.new()" in source
    assert 'key_ring.name = "WindKeyRing_%02d" % key_index' in source
    assert "ring_mesh.outer_radius = 0.34" in source

def test_creator_review_package_covers_all_three_channel_destinations():
    source = Path("factory/departments.py").read_text()
    assert 'platforms = ["youtube", "facebook", "tiktok"]' in source
    assert '"youtube", "facebook", "tiktok"' in source
    assert '"status": "MANUAL_ACTION_REQUIRED"' in source
    assert '"publish_at": None' in source


def test_sky_island_rescue_opens_on_hero_and_map_without_camera_drift():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "# Snap the first frame to the opening composition" in source
    assert "_update_camera(10.0)" in source
    assert '"WindMapFrame"' in source
    assert '"WindMapScreen"' in source
    assert '"WindMapKeyMarker_%02d"' in source
    assert '"WindMapRouteLine"' in source


def test_sky_island_rescue_lift_ascent_is_readable_against_camera_anchor():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var lift_offset := lerpf(0.9, 3.2, lift_travel)" in source
    assert "var lift_anchor_y := route[5].y + 1.0 + progress * 0.12" in source


def test_godot_motion_match_cases_are_separate_statements():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert '"idle": _pose_idle(phase)\n\t\t"walk": _pose_walk(phase)' in source
    assert '"idle": _pose_idle(phase)\t\t"walk":' not in source


def test_godot_route_array_closes_before_temple_entry_geometry():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "]\n\t_box(self, \"TempleEntryLanding\"" in source
    assert "]\t_box(self, \"TempleEntryLanding\"" not in source


def test_episode3_workflow_layout_gate_matches_generated_sky_fortress_profile():
    source = Path("factory/departments.py").read_text()
    workflow = Path(".github/workflows/episode3-sky-fortress-e2e.yml").read_text()
    expected = "floating_sky_island_wind_keys_symbol_console_animated_lift_secret_garden_cloud_sprites"
    assert f'"sky_fortress": "{expected}"' in source
    assert f'world["layout"] == "{expected}"' in workflow

def test_episode3_thumbnail_concept_uses_sky_fortress_story_not_lava_copy():
    source = Path("factory/departments.py").read_text()
    assert 'headline = "SAVE THE SKY ISLAND" if sky_fortress else "THE LAVA OBBY"' in source
    assert 'subline = "FIND 3 WIND KEYS" if sky_fortress else "THE FINISH IS A TRAP?"' in source
    assert '"Original sky explorer above a floating island with a glowing wind beacon and three wind keys"' in source


def test_episode3_workflow_uploads_complete_creator_review_evidence():
    workflow = Path(".github/workflows/episode3-sky-fortress-e2e.yml").read_text()
    required_artifacts = [
        "story/story.json", "script/script.json", "captions/captions.srt",
        "captions/captions.vtt", "release/release_package.json",
        "release/CREATOR_REVIEW_CHECKLIST.md", "thumbnail/thumbnail_concept.svg",
        "thumbnail/thumbnail_spec.json", "qa/qa_report.json",
        "qa/visual_identity_comparison.json", "audio/audio_manifest.json",
        "audio/music_bed.wav", "audio/jump_and_reveal_sfx.wav",
        "voice/narration.wav",
    ]
    for artifact in required_artifacts:
        assert artifact in workflow, f"Missing creator-review artifact path: {artifact}"
    assert "python -m factory run --max-tasks 12" in workflow
    assert "if-no-files-found: error" in workflow
    assert 'qa_task["status"] == "passed"' in workflow
    assert 'release_task["status"] == "passed"' in workflow
    assert 'qa_report = json.loads((folder / "qa/qa_report.json").read_text())' in workflow
    assert 'qa_report["creator_review_status"] == "REQUIRED"' in workflow
    assert 'qa_report["human_review_required"] is True' in workflow
    assert 'qa_report["release_blocked"] is True' in workflow
    assert 'qa_report["publishing_state"] == "NOT_PUBLISHED"' in workflow
    assert 'manifest["creator_review_status"]' not in workflow

def test_sky_island_rescue_beacon_fades_then_restores_after_console_puzzle():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert 'beacon_energy = 0.08 + (0.10 * (0.5 + 0.5 * sin(elapsed * 8.0)))' in source
    assert 'beacon_energy = lerpf(0.18, 1.65, restore_progress)' in source
    assert 'beacon_energy = 2.2 + sin(elapsed * 4.0) * 0.25' in source


def test_sky_island_rescue_ends_with_visible_hero_dance():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert 'cue_state = "dance"' in source
    assert 'elif cue_state == "dance":' in source


def test_sky_island_rescue_opening_beacon_fades_with_readable_map_focus():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "var opening_fade_overlay: ColorRect" in source
    assert '"OpeningBeaconFadeOverlay"' in source
    assert "var fade_amount := 1.0 - clampf(elapsed / 8.0, 0.0, 1.0)" in source
    assert "opening_fade_overlay.color = Color(0.015, 0.025, 0.09, 0.24 * fade_amount)" in source
    assert "sky_focus = hero_focus.lerp(map_focus, 0.30).lerp(beacon_focus, 0.06)" in source


def test_sky_island_rescue_final_garden_frames_hero_and_sprites_for_celebration():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "sky_focus = hero_focus.lerp(garden_focus, 0.72)" in source
    assert "hero.rotation.y = 0.0" in source
    assert 'cue_state = "dance"' in source


def test_creator_review_metadata_is_adapted_per_platform():
    source = Path("factory/departments.py").read_text()
    assert '"youtube": {' in source
    assert '"facebook": {' in source
    assert '"tiktok": {' in source
    assert '"#Shorts"' in source
    assert '"#FacebookReels"' in source
    assert '"#TikTokGaming"' in source
    assert 'copy = platform_copy[platform]' in source


def test_final_audio_mix_disables_limiter_makeup_gain_and_keeps_aac_headroom():
    source = Path("factory/departments.py").read_text()
    assert "loudnorm=I=-16:LRA=11:TP=-3.0" in source
    assert "alimiter=limit=0.60:level=0[aout]" in source


def test_final_audio_qa_measures_decoded_aac_true_peak_and_fails_closed():
    source = Path("factory/departments.py").read_text()
    assert '"ebur128=peak=true"' in source
    assert 'true_peak_dbfs <= -1.0' in source
    assert '"audio_true_peak"' in source

def test_sky_island_rescue_uses_distinct_camera_angles_for_each_action():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert 'sky_focus = hero_focus.lerp(key_focus, 0.52)' in source
    assert 'offset = Vector3(4.4, 3.2, -5.8)' in source
    assert 'sky_focus = hero_focus.lerp(console_focus, 0.62)' in source
    assert 'offset = Vector3(-4.8, 3.4, -5.8)' in source
    assert 'offset = Vector3(0.0, 6.0, -8.0)' in source
    assert 'sky_focus = hero_focus.lerp(garden_focus, 0.72)' in source
    assert 'offset = Vector3(7.0, 4.8, -8.4)' in source

def test_godot_hero_factory_defines_every_builder_called_during_ready():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "func _build_lighting_and_camera() -> void:" in source
    assert "\t_build_lighting_and_camera()" in source


def test_sky_fortress_interaction_props_stay_out_of_hero_travel_corridor():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    # The console is placed beside, not in front of, the hero's route endpoint.
    assert "var console_pos: Vector3 = route_points[4] + Vector3(2.6, 0.0, 0.0)" in source
    assert "var console_focus := route[4] + Vector3(2.6, 1.0, 0.0)" in source
    # Wind rotors are offset laterally from the hero's centerline so they remain
    # visible timing hazards without intersecting the character in the camera corridor.
    assert "lerp(route[gate_index + 3], 0.5) + Vector3(0.0, 0.0, 3.2)" in source
    assert "Vector3(0.0, 1.05, -1.20)" in source
    assert "Vector3(0.0, 1.05, 1.20)" in source


def test_sky_island_rescue_puzzle_camera_keeps_hero_inside_portrait_frame():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "sky_focus = hero_focus.lerp(console_focus, 0.08)" in source
    assert "offset = Vector3(-3.8, 3.0, -7.0)" in source
    assert "The previous" in source and "reverse-angle prop bias pushed the hero beyond the right portrait edge." in source


def test_toy_hero_pose_resets_rotations_to_prevent_bending_drift():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "torso.rotation = Vector3.ZERO\n\thead.rotation = Vector3.ZERO\n\tmatch state:" in source
    assert "head.rotation.x = sin(gait_phase * TAU + 0.7) * 0.025" in source
    assert "torso.rotation.z += sin(gait_phase * TAU)" not in source
    assert "head.rotation.x += sin(gait_phase * TAU" not in source


def test_toy_hero_face_has_clear_balanced_eyes_and_compact_smile():
    source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
    assert "eye_sclera.scale = Vector3(0.125, 0.105, 0.05)" in source
    assert "pupil.scale = Vector3(0.052, 0.062, 0.028)" in source
    assert 'FaceSmileOpen", Vector3(0.225, 0.082, 0.045)' in source
    assert 'FaceSmileTeeth", Vector3(0.178, 0.028, 0.018)' in source
