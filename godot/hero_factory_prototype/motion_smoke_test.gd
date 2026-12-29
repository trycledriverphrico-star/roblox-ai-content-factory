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
	scene.elapsed = 4.45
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

	# The finish pose should turn the hero toward the existing camera so the
	# approved face is visible at the story payoff, without changing the skin.
	scene.hero.rotation.y = 0.0
	scene._play_victory(1.0)
	var expected_camera_yaw := atan2(-scene.CAMERA_OFFSET.x, -scene.CAMERA_OFFSET.z)
	var initial_camera_angle := absf(wrapf(expected_camera_yaw, -PI, PI))
	var remaining_camera_angle := absf(wrapf(expected_camera_yaw - scene.hero.rotation.y, -PI, PI))
	assert(remaining_camera_angle < initial_camera_angle,
		"Victory pose must smoothly turn toward the established camera.")

	print("PASS: all reusable hero motion states, timeline cues, and camera-facing victory pose executed")
	scene.queue_free()
	quit(0)
