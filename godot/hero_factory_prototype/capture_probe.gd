extends SceneTree

const DEFAULT_SIZE := Vector2i(720, 1280)
const DEFAULT_FPS := 18
const DEFAULT_FRAME_COUNT := 12

func _env_int(name: String, fallback: int) -> int:
	var raw := OS.get_environment(name)
	if raw.is_empty():
		return fallback
	return maxi(1, int(raw))

func _initialize() -> void:
	call_deferred("_capture_sequence")

func _capture_sequence() -> void:
	var capture_size := Vector2i(
		_env_int("GODOT_CAPTURE_WIDTH", DEFAULT_SIZE.x),
		_env_int("GODOT_CAPTURE_HEIGHT", DEFAULT_SIZE.y)
	)
	var capture_fps := _env_int("GODOT_CAPTURE_FPS", DEFAULT_FPS)
	var frame_count := _env_int("GODOT_CAPTURE_FRAME_COUNT", DEFAULT_FRAME_COUNT)
	var window := get_root()
	window.size = capture_size
	Engine.max_fps = capture_fps

	var packed := load("res://main.tscn") as PackedScene
	if packed == null:
		push_error("Could not load main.tscn")
		quit(1)
		return
	var scene := packed.instantiate()
	window.add_child(scene)

	for _frame in range(4):
		await process_frame

	# Verify that the episode's timed captions reached the actual HUD label,
	# not merely the separate caption manifest.
	var hud_caption := scene.get("hud_caption") as Label
	var hud_title := scene.get("hud_title") as Label
	if hud_caption == null or not hud_caption.visible:
		push_error("Episode HUD caption label is missing or hidden")
		quit(1)
		return
	if hud_title == null or not hud_title.visible:
		push_error("Episode HUD title label is missing or hidden")
		quit(1)
		return
	var raw_scenes = scene.get("episode_caption_cues")
	# Prefer the exact caption timeline supplied by the caption department.
	# Keep a legacy scene-caption fallback for standalone prototype smoke tests.
	if not (raw_scenes is Array) or raw_scenes.is_empty():
		raw_scenes = scene.get("episode_scenes")
	var has_timed_caption := false
	if raw_scenes is Array:
		for scene_data in raw_scenes:
			if scene_data is Dictionary and not str(scene_data.get("caption", "")).strip_edges().is_empty():
				has_timed_caption = true
				break
	if not has_timed_caption:
		raw_scenes = [
			{"start_seconds": 0.0, "end_seconds": 1.0, "caption": "CAPTURE PROBE: JUMP"},
			{"start_seconds": 1.0, "end_seconds": 2.0, "caption": "CAPTURE PROBE: DODGE"},
			{"start_seconds": 2.0, "end_seconds": 3.0, "caption": "CAPTURE PROBE: FINISH"}
		]
		scene.set("episode_title", "CAPTURE PROBE")
		scene.set("episode_scenes", raw_scenes)
		scene.set("episode_caption_cues", raw_scenes)
	var expected_captions: Array[String] = []
	var caption_midpoints: Array[float] = []
	for scene_data in raw_scenes:
		if scene_data is Dictionary:
			var expected_text := str(scene_data.get("caption", "")).strip_edges()
			if not expected_text.is_empty():
				expected_captions.append(expected_text)
				caption_midpoints.append((float(scene_data.get("start_seconds", 0.0)) + float(scene_data.get("end_seconds", 0.0))) * 0.5)
	if expected_captions.is_empty():
		push_error("Capture probe requires at least one non-empty timed HUD caption")
		quit(1)
		return
	var seen_captions: Dictionary = {}
	# Production rendering supplies one frame for every timestamp in the full
	# episode. In that mode, drive the scene clock from the encoded frame time.
	# Short smoke probes cannot wait through a full episode, so they sample one
	# midpoint per caption cue instead. Never spread production cues evenly over
	# the video: that shifts short final cues several seconds late.
	var timeline_end := 0.0
	for scene_data in raw_scenes:
		if scene_data is Dictionary:
			timeline_end = maxf(timeline_end, float(scene_data.get("end_seconds", 0.0)))
	var production_timeline_capture := frame_count >= int(ceil(timeline_end * float(capture_fps))) - 1

	var output_dir := OS.get_environment("GODOT_CAPTURE_OUTPUT")
	if output_dir.is_empty():
		output_dir = "/tmp/godot-capture-frames"
	var dir_error := DirAccess.make_dir_recursive_absolute(output_dir)
	if dir_error != OK and dir_error != ERR_ALREADY_EXISTS:
		push_error("Could not create capture directory: %s" % dir_error)
		quit(1)
		return

	var previous_data := PackedByteArray()
	var changed_frames := 0
	for frame_index in range(frame_count):
		if production_timeline_capture:
			scene.set("elapsed", float(frame_index) / float(capture_fps))
		else:
			# Visit every caption beat during the short smoke capture; real-time
			# waiting through a full-length episode is unnecessary for HUD QA.
			var caption_index := mini(int(floor(float(frame_index) * float(expected_captions.size()) / float(frame_count))), expected_captions.size() - 1)
			scene.set("elapsed", caption_midpoints[caption_index])
		scene.call("_update_hero", 1.0 / float(capture_fps))
		scene.call("_update_camera", 1.0 / float(capture_fps))
		scene.call("_update_hud")
		await process_frame
		await RenderingServer.frame_post_draw
		var captured := window.get_texture().get_image()
		if captured == null or captured.is_empty():
			push_error("Viewport returned an empty image at frame %d" % frame_index)
			quit(1)
			return
		if captured.get_width() != capture_size.x or captured.get_height() != capture_size.y:
			push_error("Unexpected viewport dimensions: %s" % [captured.get_size()])
			quit(1)
			return
		var current_data := captured.get_data()
		if not previous_data.is_empty() and current_data != previous_data:
			changed_frames += 1
		previous_data = current_data
		var visible_title := hud_title.text.strip_edges()
		var episode_title_text := str(scene.get("episode_title")).strip_edges()
		if not visible_title.is_empty() and visible_title != episode_title_text:
			push_error("Internal scene beat ID leaked into the viewer-facing HUD title: %s" % visible_title)
			quit(1)
			return
		if not hud_caption.text.strip_edges().is_empty():
			seen_captions[hud_caption.text.strip_edges()] = true
		var output_path := "%s/frame_%04d.jpg" % [output_dir, frame_index]
		var save_error := captured.save_jpg(output_path, 0.88)
		if save_error != OK:
			push_error("Could not save viewport frame %d: %s" % [frame_index, save_error])
			quit(1)
			return

	if changed_frames == 0:
		push_error("All captured frames were identical; expected animated scene output")
		quit(1)
		return
	for expected_caption in expected_captions:
		if not seen_captions.has(expected_caption):
			push_error("Timed episode caption never reached the HUD: %s" % expected_caption)
			quit(1)
			return
	# The caption panel must disappear in a real timeline gap, if one exists.
	# Never assume a fixed timestamp (for example 6s) is a gap: caption tracks
	# may legitimately be continuous and should not fail a valid render.
	var caption_panel := scene.get("hud_caption_panel") as ColorRect
	if caption_panel == null:
		push_error("Timed caption background panel is missing")
		quit(1)
		return
	var gap_time := -1.0
	for cue_index in range(raw_scenes.size() - 1):
		var previous_cue = raw_scenes[cue_index]
		var next_cue = raw_scenes[cue_index + 1]
		if previous_cue is Dictionary and next_cue is Dictionary:
			var previous_end := float(previous_cue.get("end_seconds", 0.0))
			var next_start := float(next_cue.get("start_seconds", 0.0))
			if next_start - previous_end > 0.05:
				gap_time = (previous_end + next_start) * 0.5
				break
	if gap_time >= 0.0:
		scene.set("elapsed", gap_time)
		scene.call("_update_hud")
		if caption_panel.visible or hud_caption.visible:
			push_error("Empty caption panel/label remained visible inside a real gap between timed cues")
			quit(1)
			return
	scene.set("elapsed", caption_midpoints[0])
	scene.call("_update_hud")
	if not caption_panel.visible or not hud_caption.visible:
		push_error("Caption panel did not appear with an active timed cue")
		quit(1)
		return

	print("PASS: Godot captured %d changing %dx%d viewport frames at %d FPS; verified %d timed HUD captions into %s" % [
		frame_count, capture_size.x, capture_size.y, capture_fps, expected_captions.size(), output_dir
	])
	quit(0)
