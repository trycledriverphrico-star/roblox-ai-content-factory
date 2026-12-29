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
	var expected_captions: Array[String] = []
	var raw_scenes = scene.get("episode_scenes")
	if raw_scenes is Array:
		for scene_data in raw_scenes:
			if scene_data is Dictionary:
				var expected_text := str(scene_data.get("caption", "")).strip_edges()
				if not expected_text.is_empty():
					expected_captions.append(expected_text)
	var seen_captions: Dictionary = {}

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
	print("PASS: Godot captured %d changing %dx%d viewport frames at %d FPS; verified %d timed HUD captions into %s" % [
		frame_count, capture_size.x, capture_size.y, capture_fps, expected_captions.size(), output_dir
	])
	quit(0)
