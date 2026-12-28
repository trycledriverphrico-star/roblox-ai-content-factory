extends SceneTree

func _initialize() -> void:
	call_deferred("_run_motion_checks")

func _run_motion_checks() -> void:
	var packed := load("res://main.tscn") as PackedScene
	assert(packed != null, "Hero prototype scene failed to load.")
	var scene := packed.instantiate()
	root.add_child(scene)
	await process_frame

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
		await process_frame
		assert(scene.animation_state == state, "Motion state did not activate: " + state)

	print("PASS: all reusable hero motion states executed: ", ", ".join(states))
	scene.queue_free()
	quit(0)
