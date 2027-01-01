extends SceneTree

func _initialize() -> void:
	call_deferred("_run_sky_fortress_checks")

func _run_sky_fortress_checks() -> void:
	# Supply a deterministic Episode 3 profile to exercise the actual scene builder.
	var profile := {
		"profile_id": "episode_world_ci_sky_fortress",
		"episode_id": "EPISODE_3",
		"theme": "sky_fortress",
		"world_name": "Sky Fortress: Wind Citadel",
		"layout": "elevated_zigzag_sky_bridge_rotating_wind_gates",
		"reuse_previous_course": false
	}
	var profile_file := FileAccess.open("res://episode_world_profile.json", FileAccess.WRITE)
	if profile_file == null:
		push_error("Could not write Sky Fortress smoke-test world profile.")
		quit(1)
		return
	profile_file.store_string(JSON.stringify(profile))
	profile_file.close()

	var packed := load("res://main.tscn") as PackedScene
	if packed == null:
		push_error("Could not load the hero factory scene.")
		quit(1)
		return
	var scene := packed.instantiate()
	root.add_child(scene)
	await process_frame

	var title_panel = scene.get("hud_title_panel") as ColorRect
	if title_panel == null or title_panel.color.a < 0.7 or not title_panel.visible:
		push_error("Episode title must have a visible high-contrast backing panel.")
		quit(1)
		return

	var loaded_profile: Dictionary = scene.get("world_profile")
	if str(loaded_profile.get("theme", "")) != "sky_fortress":
		push_error("Godot did not load the Sky Fortress world profile.")
		quit(1)
		return

	var route: Array = scene.get("route")
	if route.size() != 7:
		push_error("Sky Fortress route must contain seven distinct landing points.")
		quit(1)
		return
	var lateral_changes := 0
	var elevation_changes := 0
	for index in range(1, route.size()):
		var previous: Vector3 = route[index - 1]
		var current: Vector3 = route[index]
		if absf(current.z - previous.z) > 1.0:
			lateral_changes += 1
		if absf(current.y - previous.y) > 0.2:
			elevation_changes += 1
	if lateral_changes < 4 or elevation_changes < 4:
		push_error("Sky Fortress route does not have the required zig-zag and elevation changes.")
		quit(1)
		return

	for node_name in [
		"SkyCloudBank_00",
		"SkyCloudPuffA_00",
		"SkyCloudPuffB_00",
		"SuspendedCitadelPlatform_01",
		"SkyBridgeSpan_01",
		"WindGatePylonL_00",
		"DistantFloatingFortressTower_00",
		"SuspendedWindBanner_00",
		"WindTurbineMast_00",
		"WindCitadelVictoryDeck",
		"CitadelVictoryBeacon"
	]:
		if scene.get_node_or_null(node_name) == null:
			push_error("Sky Fortress scene is missing required landmark: " + node_name)
			quit(1)
			return

	if scene.get_node_or_null("SkyFortressCloudLayer") != null:
		push_error("Sky Fortress must use volumetric cloud clusters, not a flat cloud-floor plane.")
		quit(1)
		return
	if scene.get_node_or_null("LavaSea") != null or scene.get_node_or_null("UnderwaterSeabed") != null:
		push_error("Sky Fortress must not contain Episode 1 lava or Episode 2 underwater world geometry.")
		quit(1)
		return

	# Keep console and garden reveal cameras on a chest-mark-safe front axis.
	scene.set("episode_scenes", [{ "start_seconds": 0.0, "end_seconds": 48.0, "scene": 3, "beat_id": "challenge" }])
	var console_camera := scene.call("_camera_offset_for_scene") as Vector3
	if console_camera.x <= 0.0:
		push_error("Console camera must retain a front three-quarter view of the RCPH chest mark.")
		quit(1)
		return
	scene.set("episode_scenes", [{ "start_seconds": 0.0, "end_seconds": 48.0, "scene": 5, "beat_id": "twist" }])
	var garden_camera := scene.call("_camera_offset_for_scene") as Vector3
	if garden_camera.x > 5.0 or garden_camera.z > -7.0:
		push_error("Garden reveal camera must preserve hero scale and avoid foreground gate occlusion.")
		quit(1)
		return

	# Require three distinct atmospheric depth layers and a distant citadel skyline.
	for layer_index in range(3):
		var layer_node := scene.get_node_or_null("SkyDepthCloudLayer_%d_0" % layer_index)
		if layer_node == null:
			push_error("Sky Fortress is missing atmospheric cloud depth layer %d." % layer_index)
			quit(1)
			return
	for skyline_index in range(4):
		if scene.get_node_or_null("SkylineCitadelSpire_%d" % skyline_index) == null:
			push_error("Sky Fortress is missing a distant citadel skyline spire.")
			quit(1)
			return
	for span_index in range(3):
		if scene.get_node_or_null("SkylineCitadelBridge_%d" % span_index) == null:
			push_error("Sky Fortress is missing a distant skyline bridge.")
			quit(1)
			return

	# Scenic towers, gold banners and turbines must stay outside the active portrait-camera corridor.
	# This prevents nearby decorative planes from filling the frame during tracking shots.
	for tower_index in range(6):
		var tower := scene.get_node_or_null("DistantFloatingFortressTower_%02d" % tower_index) as MeshInstance3D
		var banner := scene.get_node_or_null("SuspendedWindBanner_%02d" % tower_index) as MeshInstance3D
		if tower == null or banner == null or absf(tower.position.z) < 22.0 or absf(banner.position.z) < 22.0:
			push_error("Fortress towers and banners must remain outside the camera corridor.")
			quit(1)
			return
	for turbine_index in range(3):
		var turbine := scene.get_node_or_null("WindTurbineMast_%02d" % turbine_index) as MeshInstance3D
		if turbine == null or turbine.position.z > -25.0:
			push_error("Wind turbines must remain outside the near-side portrait-camera corridor.")
			quit(1)
			return

	# Episode 3 gets a wider, higher near-miss camera so the pylons do not hide the hero.
	scene.set("episode_scenes", [
		{"start_seconds": 0.0, "end_seconds": 48.0, "beat_id": "near_miss", "caption": "TIME THE WIND GATES!"}
	])
	scene.set("elapsed", 12.0)
	var near_miss_offset: Vector3 = scene.call("_camera_offset_for_scene")
	if near_miss_offset.x < 10.0 or near_miss_offset.y < 5.5 or near_miss_offset.z > -10.0:
		push_error("Sky Fortress near-miss camera must pull back and rise above the wind-gate pylons.")
		quit(1)
		return

	var rotors := get_nodes_in_group("wind_gate_rotors")
	if rotors.size() != 3:
		push_error("Expected exactly three animated wind-gate rotors; found %d." % rotors.size())
		quit(1)
		return
	# Regression guard: portrait-scale wind-gate blades must stay compact so
	# a close tracking shot cannot turn a blade into a screen-filling yellow panel.
	for rotor in rotors:
		var checked_blades := 0
		for child in rotor.get_children():
			if not str(child.name).begins_with("RotorBlade"):
				continue
			var blade := child as MeshInstance3D
			var blade_mesh := blade.mesh as BoxMesh if blade != null else null
			if blade_mesh == null or blade_mesh.size.x > 1.0 or blade_mesh.size.y > 1.0 or blade_mesh.size.z > 0.12:
				push_error("Wind-gate rotor blade exceeds portrait-safe dimensions.")
				quit(1)
				return
			checked_blades += 1
		if checked_blades != 2:
			push_error("Each wind gate must expose exactly two compact rotor blades.")
			quit(1)
			return

	var rotor_before: float = rotors[0].rotation.z
	await create_timer(0.15).timeout
	if rotors[0].rotation.z <= rotor_before:
		push_error("Wind-gate rotor animation did not advance.")
		quit(1)
		return

	print("PASS: Sky Fortress world profile, 7-point zig-zag route, 3 animated wind gates, unique scenery and victory deck verified in Godot.")
	scene.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("res://episode_world_profile.json"))
	quit(0)
