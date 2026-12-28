extends SceneTree

const CAPTURE_SIZE := Vector2i(720, 1280)

func _initialize() -> void:
	call_deferred("_capture_probe")

func _capture_probe() -> void:
	var window := get_root()
	window.size = CAPTURE_SIZE
	var packed := load("res://main.tscn") as PackedScene
	if packed == null:
		push_error("Could not load main.tscn")
		quit(1)
		return
	var scene := packed.instantiate()
	window.add_child(scene)
	for _frame in range(4):
		await process_frame
	await RenderingServer.frame_post_draw
	var captured := window.get_texture().get_image()
	if captured == null or captured.is_empty():
		push_error("Viewport returned an empty image")
		quit(1)
		return
	if captured.get_width() != CAPTURE_SIZE.x or captured.get_height() != CAPTURE_SIZE.y:
		push_error("Unexpected viewport dimensions: %s" % [captured.get_size()])
		quit(1)
		return
	var distinct_samples := {}
	for y_step in range(1, 8):
		for x_step in range(1, 8):
			var sample := captured.get_pixel(
				int(float(CAPTURE_SIZE.x) * x_step / 8.0),
				int(float(CAPTURE_SIZE.y) * y_step / 8.0)
			)
			distinct_samples[sample.to_rgba32()] = true
	if distinct_samples.size() < 4:
		push_error("Viewport capture appears blank or visually uniform")
		quit(1)
		return
	var output_path := OS.get_environment("GODOT_CAPTURE_OUTPUT")
	if output_path.is_empty():
		output_path = "/tmp/godot-viewport-probe.png"
	var error := captured.save_png(output_path)
	if error != OK:
		push_error("Could not save viewport capture: %s" % error)
		quit(1)
		return
	print("PASS: Godot rendered and saved a non-uniform %dx%d viewport image to %s" % [
		CAPTURE_SIZE.x, CAPTURE_SIZE.y, output_path
	])
	quit(0)
