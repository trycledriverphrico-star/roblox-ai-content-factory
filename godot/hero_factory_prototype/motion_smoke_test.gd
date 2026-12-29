extends SceneTree

func _initialize() -> void:
	call_deferred("_run_motion_checks")

func _run_motion_checks() -> void:
	var packed := load("res://main.tscn") as PackedScene
	assert(packed != null, "Hero prototype scene failed to load.")
	var scene := packed.instantiate()
	root.add_child(scene)

	var states := [
		"idle",
		"walk",
		"run",
		"jump",
		"airborne",
		"fall",
		"landing",
		"stumble",
		"victory"
	]
	for state in states:
		scene.play_motion(state, 0.5)
		assert(scene.animation_state == state, "Motion state did not activate: " + state)

	# Exercise the actual episode-timeline path, not only direct pose calls.
	scene.elapsed = 7.0
	var timeline_states := ["idle", "walk", "stumble", "run", "victory"]
	for state in timeline_states:
		scene.episode_scenes = [{
			"start_seconds": 0.0,
			"end_seconds": 10.0,
			"motion_state": state
		}]
		scene._update_hero(0.0)
		assert(scene.animation_state == state, "Episode timeline cue did not activate: " + state)
		if state == "walk":
			assert(is_equal_approx(scene.animation_phase, fposmod(scene.elapsed * 1.8, 1.0)), "Walk gait phase must advance continuously.")
		elif state == "run":
			assert(is_equal_approx(scene.animation_phase, fposmod(scene.elapsed * 2.8, 1.0)), "Run gait phase must advance continuously.")

	# Timeline accents are applied during the final descent/landing window of the longer jump cycle.
	scene.elapsed = 7.0
	scene.episode_scenes = [{
		"start_seconds": 0.0,
		"end_seconds": 10.0,
		"beat_id": "challenge",
		"motion_state": "walk"
	}]
	scene._update_hero(0.0)
	assert(scene.animation_state == "walk",
		"Scene motion accent should activate during the late landing window.")

	# Cinematography should change framing across story beats without changing skin.
	var hook_offset: Vector3 = scene._camera_offset_for_scene()
	scene.elapsed = 15.0
	scene.episode_scenes = [{
		"start_seconds": 0.0,
		"end_seconds": 20.0,
		"beat_id": "near_miss",
		"motion_state": "stumble"
	}]
	var action_offset: Vector3 = scene._camera_offset_for_scene()
	assert(not hook_offset.is_equal_approx(action_offset),
		"Hook and near-miss beats must use distinct camera framing.")

	# The finish pose should turn the hero toward the existing camera so the
	# approved face is visible at the story payoff, without changing the skin.
	var expected_camera_yaw := atan2(-scene.CAMERA_OFFSET.x, -scene.CAMERA_OFFSET.z)
	scene.hero.rotation.y = 0.0
	var initial_camera_angle := absf(wrapf(expected_camera_yaw, -PI, PI))
	scene._play_victory(1.0, 1.0 / 60.0)
	var remaining_camera_angle := absf(wrapf(expected_camera_yaw - scene.hero.rotation.y, -PI, PI))
	assert(remaining_camera_angle < initial_camera_angle,
		"Victory pose must smoothly turn toward the established camera.")

	# The same elapsed time should produce the same turn at 30 and 60 FPS.
	scene.hero.rotation.y = 0.0
	for frame in range(30):
		scene._play_victory(float(frame) / 30.0, 1.0 / 30.0)
	var yaw_at_30_fps: float = scene.hero.rotation.y
	scene.hero.rotation.y = 0.0
	for frame in range(60):
		scene._play_victory(float(frame) / 60.0, 1.0 / 60.0)
	var yaw_at_60_fps: float = scene.hero.rotation.y
	assert(absf(wrapf(yaw_at_30_fps - yaw_at_60_fps, -PI, PI)) < 0.001,
		"Victory camera turn must be frame-rate independent.")

	print("PASS: all reusable hero motion states, timeline cues, and camera-facing victory pose executed")
	scene.queue_free()
	quit(0)
