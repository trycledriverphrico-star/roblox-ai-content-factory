extends SceneTree

const CAPTURE_SIZE := Vector2i(720, 1280)
const CAPTURE_FPS := 18
const CAPTURE_FRAME_COUNT := 12

func _initialize() -> void:
	call_deferred("_capture_probe")

func _capture_probe() -> void:
	var window := get_root()
	window.size = CAPTURE_SIZE
	Engine.max_fps = CAPTURE_FPS
	var packed := load("res://main.tscn") as PackedScene
	if packed == null:
		push_error("Could not load main.tscn")
		quit(1)
		return
	var scene := packed.instantiate()
	window.add_child(scene)
	for _frame in range(4):
		await process_frame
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
	for frame_index in range(CAPTURE_FRAME_COUNT):
		await process_frame
		await RenderingServer.frame_post_draw
		var captured := window.get_texture().get_image()
		if captured == null or captured.is_empty():
			push_error("Viewport returned an empty image at frame %d" % frame_index)
			quit(1)
			return
		if captured.get_width() != CAPTURE_SIZE.x or captured.get_height() != CAPTURE_SIZE.y:
			push_error("Unexpected viewport dimensions: %s" % [captured.get_size()])
			quit(1)
			return
		var current_data := captured.get_data()
		if not previous_data.is_empty() and current_data != previous_data:
			changed_frames += 1
		previous_data = current_data
		var output_path := "%s/frame_%04d.png" % [output_dir, frame_index]
		var save_error := captured.save_png(output_path)
		if save_error != OK:
			push_error("Could not save viewport frame %d: %s" % [frame_index, save_error])
			quit(1)
			return
	if changed_frames == 0:
		push_error("All captured frames were identical; expected animated scene output")
		quit(1)
		return
	print("PASS: Godot captured %d changing %dx%d viewport frames at %d FPS into %s" % [
		CAPTURE_FRAME_COUNT, CAPTURE_SIZE.x, CAPTURE_SIZE.y, CAPTURE_FPS, output_dir
	])
	quit(0)
