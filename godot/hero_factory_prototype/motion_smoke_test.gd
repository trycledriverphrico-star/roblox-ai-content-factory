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

	print("PASS: all reusable hero motion states and episode timeline cues executed")
	scene.queue_free()
	quit(0)
