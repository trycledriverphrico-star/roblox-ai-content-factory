extends Node3D

# ROBLOX CHALLENGE PH — reusable original blocky hero prototype.
# Procedural rig + readable jump cycle. Prototype only; validate in Godot 4.8 Android.

const PLATFORM_GAP := 3.35
# Six route jumps now span 45 seconds of a 48-second episode, leaving a short victory beat.
const JUMP_DURATION := 7.5
const JUMP_HEIGHT := 1.55
const CAMERA_OFFSET := Vector3(4.8, 3.5, -6.0)
# Seven Doors' articulated shoes extend ~0.36 m below the rig origin.
# Lift the rig so the shoe soles meet the platform top instead of clipping through it.
const SEVEN_DOORS_HERO_FOOT_CLEARANCE := 0.40

var hero: Node3D
var rig: Node3D
var torso: Node3D
var head: Node3D
var left_shoulder: Node3D
var right_shoulder: Node3D
var left_elbow: Node3D
var right_elbow: Node3D
var left_hip: Node3D
var right_hip: Node3D
var left_knee: Node3D
var right_knee: Node3D
var camera: Camera3D
var elapsed := 0.0
var jump_index := 0
var last_cycle := -1
var landing_hold := 0.0
var hero_origin := Vector3.ZERO
var animation_state := "idle"
var animation_phase := 0.0
var route: Array[Vector3] = []
var episode_scenes: Array = []
var episode_caption_cues: Array = []
var episode_title := "ROBLOX CHALLENGE PH"
var hero_profile: Dictionary = {}
var hero_instance: Dictionary = {}
var world_profile: Dictionary = {}
var animated_wind_lift: Node3D
var animated_wind_key_rings: Array[MeshInstance3D] = []
var animated_wind_lift_rings: Array[MeshInstance3D] = []
var animated_cloud_sprites: Array[Node3D] = []
var rescue_beacon_material: StandardMaterial3D
var opening_fade_overlay: ColorRect
var garden_gate_left: Node3D
var garden_gate_right: Node3D
var hud_title: Label
var hud_title_panel: ColorRect
var hud_caption: Label
var hud_caption_panel: ColorRect
var hud_key_progress: Label
var success_mouth: MeshInstance3D
var success_teeth: MeshInstance3D
var success_brow_left: MeshInstance3D
var success_brow_right: MeshInstance3D

func _ready() -> void:
	_load_hero_profile()
	_load_world_profile()
	if hero_profile.is_empty() or world_profile.is_empty():
		push_error("Final hero render blocked: approved hero profile is missing or invalid.")
		get_tree().quit(1)
		return
	_build_course()
	_build_character()
	_build_lighting_and_camera()
	_build_hud()
	_load_episode_script()
	hero_origin = route[0]
	hero.position = hero_origin + Vector3(0.0, _seven_doors_foot_clearance(), 0.0)
	# Snap the first frame to the opening composition; do not spend the hook
	# panning in from an empty sky while the story's hero is off-screen.
	_update_camera(10.0)

func _process(delta: float) -> void:
	elapsed += delta
	for rotor in get_tree().get_nodes_in_group("wind_gate_rotors"):
		# Blades are built in the vertical XY plane, so rotate around their Z axis.
		rotor.rotation.z += delta * 1.25
	for rune in get_tree().get_nodes_in_group("wind_symbol_runes"):
		rune.rotation.y += delta * 0.55
		rune.rotation.z += delta * 0.22
	if animated_wind_lift != null and route.size() >= 7:
		var lift_scene := _scene_at_time(elapsed)
		var lift_scene_number := int(lift_scene.get("scene", 0))
		var lift_progress := 0.0
		if lift_scene_number == 4:
			var lift_start := float(lift_scene.get("start_seconds", 0.0))
			var lift_end := maxf(float(lift_scene.get("end_seconds", lift_start + 1.0)), lift_start + 0.001)
			lift_progress = clampf((elapsed - lift_start) / (lift_end - lift_start), 0.0, 1.0)
		elif lift_scene_number > 4:
			lift_progress = 1.0
		# The lift travels from the third key station to the beacon platform;
		# it no longer just bobs in place while the narration claims it rises.
		var lift_travel := _ease_in_out(clampf((lift_progress - 0.42) / 0.58, 0.0, 1.0))
		var lift_offset := lerpf(0.9, 0.0, lift_travel)
		animated_wind_lift.position = route[5].lerp(route[6], lift_travel) + Vector3(0.0, lift_offset, 0.0)
	var active_scene := _scene_at_time(elapsed)
	var active_scene_number := int(active_scene.get("scene", 1))

	# Episode 4 environmental choreography: gate panels shift during the
	# misdirection beat, while the solved route pulses toward the finish.
	for panel in get_tree().get_nodes_in_group("gate_shuffle_panels"):
		var base_x := float(panel.get_meta("base_x", 0.0))
		var shuffle_amount := 0.0
		if active_scene_number == 4:
			var shuffle_start := float(active_scene.get("start_seconds", 15.0))
			var shuffle_end := maxf(float(active_scene.get("end_seconds", 20.0)), shuffle_start + 0.001)
			var shuffle_progress := clampf((elapsed - shuffle_start) / (shuffle_end - shuffle_start), 0.0, 1.0)
			shuffle_amount = sin(shuffle_progress * PI * 2.0) * 0.72
		panel.position.x = base_x + shuffle_amount
	for inlay in get_tree().get_nodes_in_group("safe_path_inlays"):
		var lit_progress := 0.0
		if active_scene_number >= 6:
			lit_progress = 1.0
		elif active_scene_number == 5:
			lit_progress = 0.35
		inlay.scale.x = 1.0 + lit_progress * (0.10 + 0.08 * sin(elapsed * 5.0))
	for ring in animated_wind_lift_rings:
		ring.visible = active_scene_number == 4
		ring.rotation.y += delta * 0.7
	var collection_scene := _scene_at_time(elapsed)
	var collection_start := float(collection_scene.get("start_seconds", 0.0))
	var collection_end := maxf(float(collection_scene.get("end_seconds", collection_start + 1.0)), collection_start + 1.0)
	var collection_progress := clampf((elapsed - collection_start) / (collection_end - collection_start), 0.0, 1.0)
	for key_index in range(animated_wind_key_rings.size()):
		var key_ring: MeshInstance3D = animated_wind_key_rings[key_index]
		key_ring.rotation.y += delta * (1.8 + float(key_index) * 0.25)
		key_ring.scale = Vector3.ONE * (1.0 + sin(elapsed * 3.2 + float(key_index)) * 0.08)
		# Show each wind key at its own station, then visibly remove it as the
		# hero reaches that station during the collection beat.
		var collected := active_scene_number > 2 or (active_scene_number == 2 and collection_progress >= (float(key_index + 1) / 3.0 - 0.05))
		key_ring.visible = active_scene_number == 1 or (active_scene_number == 2 and not collected)
	var is_garden_scene := str(active_scene.get("beat_id", "")) == "twist"
	var garden_reveal_start := float(active_scene.get("start_seconds", 38.0)) if is_garden_scene else 38.0
	var garden_reveal_progress := smoothstep(0.0, 1.0, clampf((elapsed - garden_reveal_start) / 2.8, 0.0, 1.0))
	var reveal_garden := garden_reveal_progress > 0.0 and (is_garden_scene or elapsed >= garden_reveal_start + 2.8)
	for sprite in animated_cloud_sprites:
		sprite.visible = reveal_garden
		sprite.position.y = sprite.get_meta("base_y", 4.0) + sin(elapsed * 2.2 + float(sprite.get_meta("phase", 0.0))) * 0.18
	if opening_fade_overlay != null:
		var fade_amount := 1.0 - clampf(elapsed / 8.0, 0.0, 1.0)
		opening_fade_overlay.color = Color(0.015, 0.025, 0.09, 0.24 * fade_amount)
	if rescue_beacon_material != null:
		# The opening beacon visibly flickers weakly to establish the island's
		# failing light; matching the console then restores its glow before the
		# garden reveal, rather than leaving it dark until the final scene.
		var beacon_energy := 0.18
		if active_scene_number == 1:
			beacon_energy = 0.08 + (0.10 * (0.5 + 0.5 * sin(elapsed * 8.0)))
		elif active_scene_number == 3:
			var beacon_start := float(active_scene.get("start_seconds", 18.0))
			var beacon_end := maxf(float(active_scene.get("end_seconds", 27.0)), beacon_start + 0.001)
			var restore_progress := clampf((elapsed - beacon_start) / (beacon_end - beacon_start), 0.0, 1.0)
			beacon_energy = lerpf(0.18, 1.65, restore_progress)
		elif reveal_garden:
			beacon_energy = lerpf(1.65, 2.2, garden_reveal_progress) + sin(elapsed * 4.0) * 0.18
		rescue_beacon_material.emission_energy_multiplier = beacon_energy
	if garden_gate_left != null and garden_gate_right != null:
		garden_gate_left.rotation.y = -garden_reveal_progress * 0.95
		garden_gate_right.rotation.y = garden_reveal_progress * 0.95
	_update_hero(delta)
	_update_camera(delta)
	_update_hud()

func _seven_doors_foot_clearance() -> float:
	return SEVEN_DOORS_HERO_FOOT_CLEARANCE if str(world_profile.get("theme", "")) == "seven_doors" else 0.0


func _update_hero(delta: float) -> void:
	var scene := _scene_at_time(elapsed)
	if scene.is_empty():
		_play_victory(elapsed, delta)
		return
	var scene_number := int(scene.get("scene", 1))
	# Episode 4 has seven distinct timed scenes and seven route stations.
	# Map each scene to its own leg so the hero does not freeze at the finish
	# while scenes 5 and 6 are still narrating the checkpoint/final sequence.
	var is_seven_doors := str(world_profile.get("theme", "")) == "seven_doors"
	var route_starts := [0, 0, 1, 2, 3, 4, 6] if is_seven_doors else [0, 1, 3, 4, 6]
	var route_ends := [0, 1, 2, 3, 4, 6, 6] if is_seven_doors else [1, 3, 4, 5, 6]
	var beat_index := clampi(scene_number - 1, 0, route_starts.size() - 1)
	var waypoint_index: int = route_starts[beat_index]
	var next_index: int = route_ends[beat_index]
	var scene_start := float(scene.get("start_seconds", 0.0))
	var scene_end := maxf(float(scene.get("end_seconds", scene_start + 1.0)), scene_start + 0.001)
	var progress := clampf((elapsed - scene_start) / (scene_end - scene_start), 0.0, 1.0)
	var start: Vector3 = route[waypoint_index]
	var finish: Vector3 = route[next_index]
	var travel_progress := _ease_in_out(progress)
	hero.position = start.lerp(finish, travel_progress)
	# Keep the lowest shoe sole on the platform top throughout every route beat.
	# This is episode-scoped; other worlds retain their established root height.
	hero.position.y += _seven_doors_foot_clearance()
	# Give each route crossing a readable, repeated hop arc instead of one
	# slow elevator-like glide across the entire story beat.
	var riding_lift := beat_index == 3 and animated_wind_lift != null and progress >= 0.42
	if riding_lift:
		hero.position = animated_wind_lift.global_position + Vector3(0.0, 0.24, 0.0)
	elif beat_index == 3 and animated_wind_lift != null:
		var approach := clampf(progress / 0.42, 0.0, 1.0)
		hero.position = start.lerp(animated_wind_lift.global_position, _ease_in_out(approach))
	elif (is_seven_doors and beat_index == 6) or (not is_seven_doors and beat_index == 4):
		# The victory pose remains on the final platform; never overshoot its edge.
		var finish_landing_zone := route[6] + Vector3(0.55, 0.0, 0.0)
		hero.position = start.lerp(finish_landing_zone, travel_progress)
		hero.rotation.y = 0.0
	# Three readable platforming cycles with anticipation, airtime and a soft
	# landing. The pose changes follow the same cycle so feet and torso do not
	# keep a running pose while the body is visibly airborne.
	var hop_phase := fposmod(progress * 3.0, 1.0)
	if not riding_lift and beat_index != 6:
		var takeoff := smoothstep(0.0, 0.34, hop_phase)
		var touchdown := 1.0 - smoothstep(0.68, 1.0, hop_phase)
		var hop_arc := sin(PI * clampf(hop_phase / 0.82, 0.0, 1.0))
		hero.position.y += 0.52 * hop_arc * takeoff * touchdown
	var direction := Vector3(finish.x - start.x, 0.0, finish.z - start.z).normalized()
	if direction.length() > 0.01:
		hero.rotation.y = lerp_angle(hero.rotation.y, atan2(-direction.x, -direction.z), 1.0 - exp(-8.0 * maxf(delta, 0.0)))
	# Locomotion drives the limbs while the hero is travelling. Only switch to
	# the story gesture near the destination, avoiding a frozen pose sliding
	# across the whole platform route.
	var cue_state := str(scene.get("motion_state", "inspect"))
	if not is_seven_doors:
		if beat_index == 1:
			cue_state = "collect"
		elif beat_index == 2:
			cue_state = "interact"
		elif beat_index == 3:
			cue_state = "climb"
		elif beat_index == 4:
			cue_state = "dance"
	else:
		# Episode 4 uses its own story actions; don't inherit the older wind-key
		# collection/climb gestures from other worlds.
		if cue_state == "turn":
			cue_state = "inspect"
		elif cue_state == "recover":
			cue_state = "landing"
		if beat_index == 6:
			cue_state = "victory"
	var action_window := progress >= 0.84 or riding_lift or (is_seven_doors and beat_index == 6)
	if action_window:
		# The Seven Doors ending is a single timed performance: landing settle,
		# alternating celebration, then a held final pose. Other actions loop.
		var action_phase := progress if cue_state == "victory" else fposmod(progress * 2.0, 1.0)
		play_motion(cue_state, action_phase)
		if cue_state == "victory" and is_seven_doors:
			# Keep the finish readable in motion across the full ten-second reveal.
			# A short alternating wave and soft body bounce resolve into the authored
			# open-arm finale; this is additive to the normalized victory pose.
			var celebration_time := maxf(0.0, elapsed - scene_start)
			# Keep a restrained, natural celebration alive through the final hold; do not freeze into a static pose.
			var wave_blend := lerpf(1.0, 0.38, smoothstep(7.5, 9.0, celebration_time))
			var wave_phase := celebration_time * TAU * 0.62
			left_shoulder.rotation.x += sin(wave_phase) * 0.24 * wave_blend
			right_shoulder.rotation.x += sin(wave_phase + PI) * 0.24 * wave_blend
			# The rig's arm pivots hang along local -Y, so Z rotation creates a
			# visible raised-arm wave in the camera-facing silhouette. X alone
			# mostly swings the block arms through depth and reads as near-static.
			left_shoulder.rotation.z += sin(wave_phase) * 0.46 * wave_blend
			right_shoulder.rotation.z -= sin(wave_phase + PI) * 0.46 * wave_blend
			left_elbow.rotation.x -= maxf(sin(wave_phase), 0.0) * 0.18 * wave_blend
			right_elbow.rotation.x -= maxf(sin(wave_phase + PI), 0.0) * 0.18 * wave_blend
			torso.rotation.z += sin(wave_phase * 0.5 + 0.7) * 0.045 * wave_blend
			torso.position.y += absf(sin(wave_phase * 0.5)) * 0.10 * wave_blend
			head.rotation.y += sin(wave_phase * 0.5 + 0.4) * 0.10 * wave_blend
	elif not riding_lift and hop_phase < 0.34:
		play_motion("jump", hop_phase / 0.34)
	elif not riding_lift and hop_phase < 0.68:
		play_motion("airborne", (hop_phase - 0.34) / 0.34)
	elif not riding_lift:
		play_motion("landing", (hop_phase - 0.68) / 0.32)
	else:
		play_motion("run", fposmod(progress * 3.0, 1.0))
	# Add a subtle, bounded counter-sway; assign from phase rather than
	# accumulating rotations every frame (which previously caused pose drift).
	if not action_window and not riding_lift:
		var stride_sway := sin(progress * 3.0 * TAU) * 0.035
		torso.rotation.z += stride_sway
		head.rotation.y = sin(progress * 3.0 * TAU + 0.7) * 0.055
	if cue_state == "climb" and not riding_lift and action_window:
		hero.position.y += sin(progress * PI * 2.0) * 0.08
	elif cue_state == "dance" and action_window:
		hero.position.y += absf(sin(elapsed * 4.2)) * 0.10

func _build_lighting_and_camera() -> void:
	var underwater := str(world_profile.get("theme", "")) == "underwater_temple"
	var sky_fortress := str(world_profile.get("theme", "")) == "sky_fortress"
	var seven_doors := str(world_profile.get("theme", "")) == "seven_doors"
	var environment_node := WorldEnvironment.new()
	var environment := Environment.new()
	# Procedural gradient sky replaces the flat background color with a richer
	# twilight horizon while keeping the project fully offline and asset-free.
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color(0.015, 0.075, 0.19) if underwater else (Color(0.035, 0.045, 0.16) if seven_doors else (Color(0.035, 0.12, 0.34) if sky_fortress else Color(0.10, 0.48, 0.96)))
	sky_material.sky_horizon_color = Color(0.025, 0.34, 0.43) if underwater else (Color(0.22, 0.12, 0.42) if seven_doors else (Color(0.72, 0.84, 1.0) if sky_fortress else Color(0.58, 0.84, 1.0)))
	sky_material.ground_bottom_color = Color(0.01, 0.09, 0.16) if underwater else (Color(0.07, 0.035, 0.18) if seven_doors else (Color(0.18, 0.34, 0.62) if sky_fortress else Color(0.34, 0.66, 0.88)))
	sky_material.ground_horizon_color = Color(0.025, 0.22, 0.30) if underwater else (Color(0.24, 0.16, 0.48) if seven_doors else (Color(0.58, 0.76, 0.96) if sky_fortress else Color(0.52, 0.78, 0.94)))
	sky_material.sun_angle_max = 18.0
	sky_material.sun_curve = 0.18
	sky.sky_material = sky_material
	environment.background_mode = Environment.BG_SKY
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_color = Color(0.22, 0.66, 0.78) if underwater else (Color(0.42, 0.58, 0.86) if sky_fortress else (Color(0.82, 0.87, 0.96) if seven_doors else Color(0.72, 0.82, 0.96)))
	environment.ambient_light_energy = 1.55 if underwater else (0.88 if sky_fortress else (1.55 if seven_doors else 0.88))
	# Filmic tonemapping and restrained bloom give emissive lava, cyan accents,
	# and the finish gate a more cinematic highlight without washing out skin.
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environment.glow_enabled = true
	environment.glow_intensity = 0.20
	environment.glow_bloom = 0.08
	environment.glow_hdr_threshold = 1.15
	environment.adjustment_enabled = true
	environment.adjustment_brightness = 1.18 if underwater else (1.00 if sky_fortress else (1.16 if seven_doors else 1.04))
	environment.adjustment_contrast = 0.98 if seven_doors else 1.08
	environment.adjustment_saturation = 1.16
	environment_node.environment = environment
	add_child(environment_node)

	var key_light := DirectionalLight3D.new()
	key_light.rotation_degrees = Vector3(-48.0, -32.0, 0.0)
	key_light.light_energy = 1.75 if underwater else (1.55 if sky_fortress else (1.65 if seven_doors else 1.35))
	key_light.shadow_enabled = not underwater
	key_light.directional_shadow_max_distance = 48.0
	add_child(key_light)

	# Soft cyan fill and purple rim separate the hero from the dark world.
	var fill_light := OmniLight3D.new()
	fill_light.position = Vector3(0.0, 4.2, 3.0)
	fill_light.light_color = Color(0.04, 0.86, 0.92) if underwater else (Color(0.22, 0.68, 1.0) if sky_fortress else Color(0.12, 0.72, 1.0))
	fill_light.light_energy = 1.9 if underwater else (1.85 if seven_doors else 1.1)
	fill_light.omni_range = 15.0 if underwater else (13.0 if seven_doors else 10.0)
	add_child(fill_light)

	# Camera-side softbox: a dedicated neutral-cyan front fill keeps the RCPH
	# chest mark, face and hands readable against the dark Seven Doors course.
	# It is scoped to Episode 4 so established worlds retain their lighting.
	if seven_doors:
		var hero_front_softbox := OmniLight3D.new()
		hero_front_softbox.name = "SevenDoorsHeroFrontSoftbox"
		hero_front_softbox.position = Vector3(0.0, 3.15, -3.8)
		hero_front_softbox.light_color = Color(0.72, 0.91, 1.0)
		hero_front_softbox.light_energy = 2.6
		hero_front_softbox.omni_range = 18.0
		hero_front_softbox.omni_attenuation = 1.25
		# Parent the key light to the hero so the face, hands and RCPH chest mark
		# stay consistently exposed across every moving course waypoint.
		hero.add_child(hero_front_softbox)

	var rim_light := OmniLight3D.new()
	rim_light.position = Vector3(1.5, 3.6, -2.8)
	rim_light.light_color = Color(0.12, 0.42, 0.82) if underwater else (Color(1.0, 0.62, 0.22) if sky_fortress else Color(0.58, 0.22, 1.0))
	rim_light.light_energy = 1.65 if underwater else 1.35
	rim_light.omni_range = 9.0
	add_child(rim_light)

	camera = Camera3D.new()
	camera.name = "HeroFollowCamera"
	camera.current = true
	# Tighter portrait framing keeps the approved hero large and readable on phones.
	camera.fov = 50.0
	camera.near = 0.05
	camera.far = 120.0
	camera.position = CAMERA_OFFSET
	add_child(camera)
	camera.look_at(hero.global_position + Vector3(0.0, 1.15, 0.0), Vector3.UP)

func _build_hud() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)

	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(root)

	# A brief navy fade overlay makes the failing-light hook visible. It is
	# placed beneath the HUD and fades away during the opening eight seconds.
	opening_fade_overlay = ColorRect.new()
	opening_fade_overlay.name = "OpeningBeaconFadeOverlay"
	opening_fade_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	opening_fade_overlay.color = Color(0.015, 0.025, 0.09, 0.24)
	opening_fade_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(opening_fade_overlay)

	var brand_panel := ColorRect.new()
	brand_panel.position = Vector2(16.0, 16.0)
	brand_panel.size = Vector2(688.0, 52.0)
	brand_panel.color = Color(0.035, 0.055, 0.13, 0.94)
	root.add_child(brand_panel)

	var brand := Label.new()
	brand.text = "ROBLOX CHALLENGE PH"
	brand.position = Vector2(24.0, 16.0)
	brand.size = Vector2(672.0, 52.0)
	brand.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	brand.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	brand.add_theme_color_override("font_color", Color(0.15, 0.88, 1.0))
	brand.add_theme_font_size_override("font_size", 19)
	root.add_child(brand)

	hud_title_panel = ColorRect.new()
	hud_title_panel.position = Vector2(48.0, 88.0)
	hud_title_panel.size = Vector2(624.0, 66.0)
	hud_title_panel.color = Color(0.025, 0.035, 0.09, 0.78)
	root.add_child(hud_title_panel)

	hud_title = Label.new()
	hud_title.position = Vector2(20.0, 86.0)
	hud_title.size = Vector2(680.0, 70.0)
	hud_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hud_title.add_theme_color_override("font_color", Color(0.98, 0.99, 1.0))
	hud_title.add_theme_font_size_override("font_size", 27)
	root.add_child(hud_title)

	hud_caption_panel = ColorRect.new()
	# Compact translucent subtitle treatment preserves more of the action in
	# portrait framing while keeping captions readable above platform UI safe areas.
	hud_caption_panel.position = Vector2(24.0, 1116.0)
	hud_caption_panel.size = Vector2(672.0, 132.0)
	hud_caption_panel.color = Color(0.025, 0.035, 0.09, 0.82)
	root.add_child(hud_caption_panel)

	hud_caption = Label.new()
	hud_caption.position = Vector2(42.0, 1126.0)
	hud_caption.size = Vector2(636.0, 112.0)
	hud_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_caption.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hud_caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hud_caption.add_theme_color_override("font_color", Color(0.98, 0.99, 1.0))
	hud_caption.add_theme_font_size_override("font_size", 22)
	root.add_child(hud_caption)

	hud_key_progress = Label.new()
	hud_key_progress.position = Vector2(28.0, 166.0)
	hud_key_progress.size = Vector2(300.0, 48.0)
	hud_key_progress.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	hud_key_progress.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hud_key_progress.add_theme_color_override("font_color", Color(1.0, 0.82, 0.35))
	hud_key_progress.add_theme_font_size_override("font_size", 25)
	hud_key_progress.add_theme_color_override("font_shadow_color", Color(0.02, 0.03, 0.08, 1.0))
	hud_key_progress.add_theme_constant_override("shadow_offset_x", 2)
	hud_key_progress.add_theme_constant_override("shadow_offset_y", 2)
	hud_key_progress.visible = false
	root.add_child(hud_key_progress)


func _load_episode_script() -> void:
	var script_path := "res://episode_script.json"
	if not FileAccess.file_exists(script_path):
		return
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(script_path))
	if parsed is Dictionary:
		episode_title = str(parsed.get("title", episode_title))
		var raw_scenes = parsed.get("scenes", [])
		if raw_scenes is Array:
			episode_scenes = raw_scenes
		var raw_caption_cues = parsed.get("caption_cues", [])
		if raw_caption_cues is Array:
			episode_caption_cues = raw_caption_cues


func _scene_at_time(time_value: float) -> Dictionary:
	for scene_variant in episode_scenes:
		if scene_variant is Dictionary:
			var scene: Dictionary = scene_variant
			var start_time := float(scene.get("start_seconds", 0.0))
			var end_time := float(scene.get("end_seconds", 0.0))
			if time_value >= start_time and time_value < end_time:
				return scene
	return {}

func _update_hud() -> void:
	if hud_title == null or hud_caption == null:
		return
	if episode_scenes.is_empty():
		hud_title_panel.visible = true
		hud_title.text = episode_title
		_set_hud_caption("Run, jump, and reach the finish gate!")
		return
	# Keep internal production beat IDs out of the viewer-facing HUD.
	# Show the episode title only during the opening hook.
	var show_episode_title := elapsed < 2.5
	var active_scene := _scene_at_time(elapsed)
	var active_scene_number := int(active_scene.get("scene", 0))
	if hud_key_progress != null:
		# The legacy collectible counter belongs only to the Sky Fortress story.
		# Episode 4 is a symbol-pattern puzzle and must never show wind-key UI.
		var is_seven_doors := str(world_profile.get("theme", "")) == "seven_doors"
		if is_seven_doors:
			hud_key_progress.visible = false
			hud_key_progress.text = ""
		else:
			var key_count := 0
			if active_scene_number == 2:
				var key_start := float(active_scene.get("start_seconds", 0.0))
				var key_end := maxf(float(active_scene.get("end_seconds", key_start + 1.0)), key_start + 1.0)
				var key_progress := clampf((elapsed - key_start) / (key_end - key_start), 0.0, 1.0)
				for key_index in range(3):
					if key_progress >= (float(key_index + 1) / 3.0 - 0.05):
						key_count += 1
			elif active_scene_number > 2:
				key_count = 3
			hud_key_progress.visible = active_scene_number >= 2 and active_scene_number <= 4
			hud_key_progress.text = "WIND KEYS: %d / 3" % key_count
	hud_title_panel.visible = show_episode_title
	hud_title.visible = show_episode_title
	hud_title.text = episode_title if show_episode_title else ""
	if not episode_caption_cues.is_empty():
		for cue in episode_caption_cues:
			if not cue is Dictionary:
				continue
			var cue_start := float(cue.get("start_seconds", 0.0))
			var cue_end := float(cue.get("end_seconds", 0.0))
			if elapsed >= cue_start and elapsed < cue_end:
				_set_hud_caption(str(cue.get("caption", "")))
				return
		_set_hud_caption("")
		return
	# Legacy fallback for standalone scenes without a separate caption timeline.
	for scene in episode_scenes:
		if not scene is Dictionary:
			continue
		var start_time := float(scene.get("start_seconds", 0.0))
		var end_time := float(scene.get("end_seconds", 0.0))
		if elapsed >= start_time and elapsed < end_time:
			_set_hud_caption(str(scene.get("caption", scene.get("narration", ""))))
			return
	_set_hud_caption("")

func _set_hud_caption(text_value: String) -> void:
	if hud_caption == null or hud_caption_panel == null:
		return
	hud_caption.text = text_value
	var has_caption := not text_value.strip_edges().is_empty()
	hud_caption.visible = has_caption
	hud_caption_panel.visible = has_caption

func _ease_in_out(value: float) -> float:
	return value * value * (3.0 - 2.0 * value)

func _set_pose(arm_x: float, arm_z: float, leg_x: float, opposite_leg_x: float) -> void:
	left_shoulder.rotation.x = arm_x
	right_shoulder.rotation.x = arm_x
	left_shoulder.rotation.z = arm_z
	right_shoulder.rotation.z = -arm_z
	left_elbow.rotation.x = -0.18
	right_elbow.rotation.x = -0.18
	left_hip.rotation.x = leg_x
	right_hip.rotation.x = opposite_leg_x
	left_knee.rotation.x = maxf(-leg_x, 0.0) * 0.65
	right_knee.rotation.x = maxf(-opposite_leg_x, 0.0) * 0.65

func _set_locomotion_pose(arm_swing: float, arm_z: float, leg_x: float, opposite_leg_x: float) -> void:
	# Natural gait: opposite arms counter-swing against the legs.
	left_shoulder.rotation.x = arm_swing
	right_shoulder.rotation.x = -arm_swing
	left_shoulder.rotation.z = arm_z
	right_shoulder.rotation.z = -arm_z
	left_elbow.rotation.x = -0.28
	right_elbow.rotation.x = -0.28
	left_hip.rotation.x = leg_x
	right_hip.rotation.x = opposite_leg_x
	left_knee.rotation.x = maxf(-leg_x, 0.0) * 0.72
	right_knee.rotation.x = maxf(-opposite_leg_x, 0.0) * 0.72

func _play_idle(time_value: float) -> void:
	hero.position = route[route.size() - 1]
	animation_state = "idle"
	animation_phase = time_value
	_pose_idle(time_value)

# Public animation hook for future episode timelines and reusable scene scripts.
func play_motion(state: String, phase: float = 0.0) -> void:
	animation_state = state
	animation_phase = phase
	# Reset local pose offsets before applying each state so partial gestures never
	# inherit stale rotations from the previous animation state.
	torso.rotation = Vector3.ZERO
	head.rotation = Vector3.ZERO
	match state:
		"idle": _pose_idle(phase)
		"walk": _pose_walk(phase)
		"run": _pose_run(phase)
		"jump", "airborne": _pose_jump(phase)
		"fall": _pose_fall(phase)
		"landing": _pose_landing(phase)
		"stumble": _pose_stumble(phase)
		"victory": _pose_victory(phase)
		"inspect": _pose_inspect(phase)
		"collect": _pose_collect(phase)
		"interact": _pose_interact(phase)
		"climb": _pose_climb(phase)
		"dance": _pose_dance(phase)
		_: _pose_idle(phase)

func _pose_inspect(phase: float) -> void:
	_pose_idle(phase)
	head.rotation.x = -0.12 + sin(phase * TAU) * 0.05
	_set_pose(-0.18, 0.20, 0.0, 0.0)
	right_elbow.rotation.x = -1.05
	right_shoulder.rotation.z = -0.18

func _pose_collect(phase: float) -> void:
	torso.rotation.x = 0.10
	torso.position.y = 1.25 + absf(sin(phase * TAU)) * 0.035
	_set_pose(-0.85, 0.08, 0.0, 0.0)
	left_elbow.rotation.x = -0.72
	right_elbow.rotation.x = -0.72

func _pose_interact(phase: float) -> void:
	torso.rotation.x = -0.08
	torso.position.y = 1.25
	head.rotation.y = sin(phase * TAU * 1.4) * 0.10
	_set_pose(-0.25, 0.05, 0.0, 0.0)
	left_elbow.rotation.x = -0.95
	right_elbow.rotation.x = -0.95

func _pose_climb(phase: float) -> void:
	var swing := sin(phase * TAU) * 0.72
	torso.rotation.x = -0.10
	torso.position.y = 1.25 + absf(swing) * 0.07
	_set_locomotion_pose(-swing, 0.12, swing, -swing)
	left_elbow.rotation.x = -0.55
	right_elbow.rotation.x = -0.55

func _pose_dance(phase: float) -> void:
	var sway := sin(phase * TAU * 2.0) * 0.22
	torso.rotation.z = sway
	torso.position.y = 1.25 + absf(sway) * 0.12
	_set_pose(-1.15 + sway, 0.32, sin(phase * TAU) * 0.28, -sin(phase * TAU) * 0.28)
	left_elbow.rotation.x = -0.45
	right_elbow.rotation.x = -0.45

func _pose_idle(phase: float) -> void:
	torso.rotation = Vector3.ZERO
	torso.position.y = 1.25 + sin(phase * 2.0) * 0.025
	head.rotation.y = sin(phase * 0.7) * 0.06
	_set_pose(0.0, 0.0, 0.0, 0.0)

func _pose_walk(phase: float) -> void:
	# A softer walk cycle layers torso counter-rotation, head stabilization,
	# elbow flex and knee lift over the alternating limb swing.
	var stride := sin(phase * TAU)
	var follow_through := sin(phase * TAU - 0.42)
	var weight_shift := absf(stride)
	torso.rotation = Vector3(-0.025, 0.0, stride * 0.025)
	torso.position.y = 1.25 + weight_shift * 0.035
	head.rotation.x = -0.018
	head.rotation.y = -stride * 0.035
	head.rotation.z = -stride * 0.018
	_set_locomotion_pose(stride * 0.34, 0.055, stride * 0.48, -stride * 0.48)
	left_elbow.rotation.x = -0.18 - maxf(stride, 0.0) * 0.20
	right_elbow.rotation.x = -0.18 - maxf(-stride, 0.0) * 0.20
	left_shoulder.rotation.y = follow_through * 0.025
	right_shoulder.rotation.y = -follow_through * 0.025
	left_knee.rotation.x = maxf(-stride, 0.0) * 0.62
	right_knee.rotation.x = maxf(stride, 0.0) * 0.62

func _pose_run(phase: float) -> void:
	torso.rotation = Vector3(-0.12, 0.0, 0.0)
	var swing := sin(phase * TAU) * 0.82
	torso.position.y = 1.25 + absf(sin(phase * TAU)) * 0.075
	_set_locomotion_pose(-swing, 0.18, swing, -swing)
	# Natural arm follow-through: elbows flex on alternating strides instead of
	# holding a rigid straight-arm pose throughout the route.
	left_elbow.rotation.x = -0.12 - maxf(swing, 0.0) * 0.42
	right_elbow.rotation.x = -0.12 - maxf(-swing, 0.0) * 0.42
	left_shoulder.rotation.y = sin(phase * TAU + 0.35) * 0.045
	right_shoulder.rotation.y = -sin(phase * TAU + 0.35) * 0.045
	left_knee.rotation.x = maxf(-swing, 0.0) * 0.9
	right_knee.rotation.x = maxf(swing, 0.0) * 0.9

func _pose_jump(phase: float) -> void:
	var anticipation := 1.0 - smoothstep(0.0, 0.34, phase)
	var tuck := smoothstep(0.28, 0.82, phase)
	var arm_reach := sin(clampf(phase, 0.0, 1.0) * PI)
	torso.rotation = Vector3(-0.06 - anticipation * 0.10 + tuck * 0.035, 0.0, sin(phase * PI) * 0.025)
	torso.position.y = 1.25 - anticipation * 0.065 + tuck * 0.045
	_set_pose(-0.58 - tuck * 0.22, 0.24 + arm_reach * 0.20, -0.30 - tuck * 0.18, 0.38 + tuck * 0.18)
	left_elbow.rotation.x = -0.22 - arm_reach * 0.28
	right_elbow.rotation.x = -0.22 - arm_reach * 0.28
	left_knee.rotation.x = -tuck * 0.30
	right_knee.rotation.x = -tuck * 0.30

func _pose_fall(phase: float) -> void:
	torso.rotation = Vector3(0.12 + phase * 0.16, 0.0, sin(phase * PI) * 0.045)
	torso.position.y = 1.25 - phase * 0.035
	_set_pose(-0.35 + phase * 0.18, -0.22 + phase * 0.10, -0.42, 0.52)
	left_elbow.rotation.x = -0.18 - phase * 0.18
	right_elbow.rotation.x = -0.18 - phase * 0.18

func _pose_landing(phase: float) -> void:
	torso.rotation = Vector3.ZERO
	var compression := sin(phase * PI)
	var settle := 1.0 - smoothstep(0.35, 1.0, phase)
	torso.position.y = 1.25 - compression * 0.15
	torso.rotation.x = compression * 0.14
	_set_pose(0.22 * compression, 0.08, 0.52 * compression, -0.52 * compression)
	left_elbow.rotation.x = -0.12 * settle
	right_elbow.rotation.x = -0.12 * settle

func _pose_stumble(phase: float) -> void:
	torso.rotation.x = 0.0
	var recover := 1.0 - clampf(phase, 0.0, 1.0)
	torso.position.y = 1.25 - sin(phase * PI) * 0.12
	torso.rotation.z = sin(phase * TAU) * 0.18 * recover
	_set_pose(-0.35 * recover, 0.42 * recover, 0.28 * recover, -0.18 * recover)

func _pose_victory(phase: float) -> void:
	# One authored finish performance, not a repeating idle loop: absorb the
	# landing, celebrate with alternating waves, then resolve into a clear pose.
	var finish_phase := clampf(phase, 0.0, 1.0)
	var anticipation := 1.0 - smoothstep(0.0, 0.18, finish_phase)
	var celebration := smoothstep(0.10, 0.30, finish_phase) * (1.0 - smoothstep(0.78, 0.96, finish_phase))
	var finale := smoothstep(0.76, 0.96, finish_phase)
	var wave_cycle := finish_phase * TAU * 1.35
	var left_wave := sin(wave_cycle) * 0.34
	var right_wave := sin(wave_cycle + PI) * 0.34
	var bounce := sin(finish_phase * PI) * celebration
	var weight_shift := sin(finish_phase * TAU * 0.72) * celebration
	torso.position.y = 1.25 - anticipation * 0.055 + bounce * 0.07
	torso.rotation.x = -0.025 - anticipation * 0.045 + bounce * 0.035
	torso.rotation.z = weight_shift * 0.045 - finale * 0.035
	head.rotation.y = sin(finish_phase * TAU * 0.55) * 0.12 * (1.0 - finale * 0.45)
	head.rotation.z = -weight_shift * 0.035
	_set_pose(-1.05, 0.18, weight_shift * 0.08, -weight_shift * 0.08)
	left_shoulder.rotation.x = lerpf(-0.18, -1.20 + left_wave * 0.42, celebration) - finale * 0.28
	right_shoulder.rotation.x = lerpf(-0.18, -1.20 + right_wave * 0.42, celebration) - finale * 0.28
	left_shoulder.rotation.z = lerpf(0.12, 0.34 + sin(wave_cycle + 0.45) * 0.12, celebration) + finale * 0.10
	right_shoulder.rotation.z = lerpf(-0.12, -0.34 - sin(wave_cycle + PI + 0.45) * 0.12, celebration) - finale * 0.10
	left_elbow.rotation.x = -0.18 - celebration * (0.5 + 0.5 * sin(wave_cycle)) * 0.42
	right_elbow.rotation.x = -0.18 - celebration * (0.5 + 0.5 * sin(wave_cycle + PI)) * 0.42
	left_hip.rotation.x = weight_shift * 0.08
	right_hip.rotation.x = -weight_shift * 0.08
	left_knee.rotation.x = maxf(-left_hip.rotation.x, 0.0) * 0.5
	right_knee.rotation.x = maxf(-right_hip.rotation.x, 0.0) * 0.5
	# A final open-arm silhouette lands cleanly after the wave sequence.
	if finish_phase >= 0.96:
		left_shoulder.rotation.x = -1.42
		right_shoulder.rotation.x = -1.42
		left_elbow.rotation.x = -0.24
		right_elbow.rotation.x = -0.24
	# Success reaction: pulse the smile during the action, then hold a confident grin.
	var smile_pulse := lerpf(0.45 + 0.5 * sin(finish_phase * TAU * 1.4), 1.0, finale)
	if success_mouth != null:
		success_mouth.scale = Vector3(1.18 + smile_pulse * 0.24, 0.72 + smile_pulse * 0.20, 0.22)
	if success_teeth != null:
		success_teeth.scale = Vector3(1.0 + smile_pulse * 0.22, 1.0, 1.0)
	if success_brow_left != null:
		success_brow_left.rotation.z = deg_to_rad(-7.0 - smile_pulse * 5.0)
	if success_brow_right != null:
		success_brow_right.rotation.z = deg_to_rad(7.0 + smile_pulse * 5.0)

func _play_victory(time_value: float, delta: float = 1.0 / 60.0) -> void:
	if route.is_empty():
		return
	hero.position = route[route.size() - 1] + Vector3(0.0, _seven_doors_foot_clearance(), 0.0)
	# Turn the approved hero toward the established camera for a clear,
	# memorable finish pose. This changes animation only, never the skin.
	# Exponential smoothing keeps the turn consistent at different frame rates.
	var active_camera_offset := _camera_offset_for_scene()
	var camera_facing_yaw := atan2(-active_camera_offset.x, -active_camera_offset.z)
	var turn_weight := 1.0 - exp(-3.0 * maxf(delta, 0.0))
	hero.rotation.y = lerp_angle(hero.rotation.y, camera_facing_yaw, turn_weight)
	animation_state = "victory"
	animation_phase = time_value
	_pose_victory(time_value)

func _camera_offset_for_scene() -> Vector3:
	var scene := _scene_at_time(elapsed)
	if str(world_profile.get("theme", "")) == "sky_fortress":
		match str(scene.get("beat_id", "challenge")):
			# Bring the portrait camera closer so the hero, collectibles and puzzle
			# occupy readable screen space instead of shrinking into the skyline.
			"hook": return Vector3(7.0, 4.8, -8.5)
			"challenge": return Vector3(6.4, 4.2, -7.8)
			"near_miss": return Vector3(10.5, 6.0, -12.5)
			"finish": return Vector3(5.2, 3.4, -6.2)
			# Pull back only for the garden reveal, not for the whole episode.
			"twist": return Vector3(8.5, 5.5, -10.5)
		return Vector3(6.4, 4.2, -7.8)
	if str(world_profile.get("theme", "")) == "underwater_temple":
		match str(scene.get("beat_id", "challenge")):
			"hook": return Vector3(8.8, 5.8, -10.5)
			"near_miss": return Vector3(7.2, 3.0, -7.2)
			"finish": return Vector3(5.0, 3.4, -7.0)
			"twist": return Vector3(11.0, 6.4, -13.0)
		return Vector3(7.0, 5.2, -9.2)
	match str(scene.get("beat_id", "challenge")):
		"hook":
			return Vector3(6.2, 4.2, -7.8) # establish the lava field and route
		"challenge":
			return Vector3(4.8, 3.3, -6.0) # readable three-quarter tracking
		"near_miss":
			return Vector3(6.4, 2.6, -4.8) # lower side angle for the jump arc
		"finish":
			return Vector3(3.6, 2.7, -5.0) # closer, lower victory framing
		"twist":
			return Vector3(7.8, 4.8, -9.0) # pull back for the final reveal
	return CAMERA_OFFSET


func _update_camera(delta: float) -> void:
	if camera == null or route.size() < 7:
		return
	var scene := _scene_at_time(elapsed)
	var scene_number := int(scene.get("scene", 1))
	var scene_start := float(scene.get("start_seconds", 0.0))
	var scene_end := maxf(float(scene.get("end_seconds", scene_start + 1.0)), scene_start + 0.001)
	var progress := clampf((elapsed - scene_start) / (scene_end - scene_start), 0.0, 1.0)
	var seven_doors_world := str(world_profile.get("theme", "")) == "seven_doors"
	if seven_doors_world:
		# Phone-first seven-shot coverage: establish the whole gate puzzle, then
		# move into readable face/chest/action coverage without losing the route.
		var seven_doors_focus := hero.global_position + Vector3(0.0, 1.24, 0.0)
		var seven_doors_offset := Vector3(5.8, 3.4, -4.8)
		var shot_fov := 49.0
		match scene_number:
			1:
				# Strong establishing wide: show the complete seven-door puzzle and hero.
				seven_doors_offset = Vector3(6.4, 3.9, -5.4)
				shot_fov = 56.0
			2:
				# Clue insert: compress distance for a clear face/door inspection.
				seven_doors_offset = Vector3(-3.5, 2.25, -2.9)
				shot_fov = 42.0
			3:
				# Low, wider action angle preserves jump height and landing context.
				seven_doors_offset = Vector3(-4.4, 1.65, -3.5)
				shot_fov = 47.0
			4:
				# Reverse-side tracking angle reveals the shifting decoy gates.
				seven_doors_offset = Vector3(4.6, 2.7, -3.7)
				shot_fov = 50.0
			5:
				# Checkpoint over-shoulder composition with a little more environment.
				seven_doors_offset = Vector3(-5.2, 3.0, -4.2)
				seven_doors_focus += Vector3(0.0, 0.12, -0.22)
				shot_fov = 52.0
			6:
				# Wide route reveal: prioritize the lit safe path over a tight portrait.
				seven_doors_offset = Vector3(-6.2, 3.7, -4.6)
				shot_fov = 57.0
			7:
				# Hero-dominant finale; a deliberate push-in resolves the sequence.
				seven_doors_offset = Vector3(-3.7, 2.3, -2.9)
				shot_fov = 46.0
		# A restrained lateral drift makes each scene feel like a moving shot,
		# not a static camera teleport between seven fixed coordinates.
		var shot_arc := sin(progress * PI) * 0.18
		seven_doors_offset.x += shot_arc
		# Add a tiny, eased orbit and vertical parallax to avoid seven static
		# tripod-like compositions. The bounded angle preserves face/chest
		# visibility while the camera tracks the hero instead of circling wildly.
		var orbit_angle := sin(progress * PI) * 0.055 + sin(elapsed * 0.32 + float(scene_number)) * 0.018
		seven_doors_offset = seven_doors_offset.rotated(Vector3.UP, orbit_angle)
		seven_doors_offset.y += sin(elapsed * 0.72 + float(scene_number) * 0.8) * 0.055
		if scene_number == 7:
			var victory_progress := clampf(progress, 0.0, 1.0)
			seven_doors_offset.x -= 0.42 * victory_progress
			seven_doors_offset.y += 0.14 * sin(victory_progress * PI)
			seven_doors_offset.z += 0.20 * victory_progress
			shot_fov = lerpf(48.0, 44.0, victory_progress)
		camera.fov = shot_fov
		var seven_doors_smoothing := 1.0 - exp(-5.2 * maxf(delta, 0.0))
		camera.global_position = camera.global_position.lerp(seven_doors_focus + seven_doors_offset, seven_doors_smoothing)
		camera.look_at(seven_doors_focus, Vector3.UP)
		return
	var sky_world := str(world_profile.get("theme", "")) == "sky_fortress"
	if sky_world:
		# Keep the hero in frame while biasing each shot toward its active story prop.
		# Fixed route-only targets previously let the hero leave frame between stations.
		var hero_focus := hero.global_position + Vector3(0.0, 1.0, 0.0)
		var sky_focus := hero_focus
		# Tighter portrait-safe coverage: make the hero materially larger while
		# retaining enough room for the active prop and full head-to-shoes framing.
		var offset := Vector3(4.1, 3.45, -6.9)
		match scene_number:
			1:
				# Establishing three-quarter shot: map, explorer and distant beacon.
				var map_focus := route[0] + Vector3(2.1, 1.20, -0.5)
				var beacon_focus := route[6] + Vector3(0.5, 3.0, 0.0)
				sky_focus = hero_focus.lerp(map_focus, 0.38).lerp(beacon_focus, 0.06)
				offset = Vector3(4.2, 3.15, -6.6)
			2:
				# Close side-angle pickup shot; reframe each key as the hero reaches it.
				var key_index := 0
				if progress >= 0.30 and progress < 0.64:
					key_index = 1
				elif progress >= 0.64:
					key_index = 2
				var key_route_index := key_index + 1
				var key_side_z := 1.35 if key_index != 1 else -1.35
				var key_focus := route[key_route_index] + Vector3(0.0, 1.0, key_side_z * 0.45)
				sky_focus = hero_focus.lerp(key_focus, 0.34)
				offset = Vector3(5.0, 3.65, -7.2)
			3:
				# Reverse angle on the console makes the hero's interaction distinct
				# from the collection shot and keeps the three rune dials central.
				var console_focus := route[4] + Vector3(0.0, 1.0, -2.0)
				# Keep the puzzle on a front three-quarter axis. The former reverse
				# angle hid the RCPH chest mark and made the hero read as a back view.
				sky_focus = hero_focus.lerp(console_focus, 0.16)
				offset = Vector3(4.9, 3.55, -7.8)
			4:
				if animated_wind_lift != null:
					# Keep a stable vertical anchor so the lift and rider visibly climb
					# through the frame instead of the camera cancelling their movement.
					var lift_focus := animated_wind_lift.global_position + Vector3(0.0, 1.0, 0.0)
					var lift_anchor_y := route[5].y + 1.0
					sky_focus = hero_focus.lerp(lift_focus, 0.12)
					sky_focus.y = lerpf(hero_focus.y, lift_anchor_y, 0.12)
				offset = Vector3(0.0, 4.0, -8.0)
			5:
				# Wider oblique reveal exposes the opening garden gate, sprites and hero.
				var garden_focus := route[6] + Vector3(3.2, 1.2, 0.0)
				# Keep the hero as the reveal anchor; show the gate as background
				# context rather than letting its bright pillars cover the character.
				sky_focus = hero_focus.lerp(garden_focus, 0.28)
				offset = Vector3(4.2, 4.0, -8.8)
		camera.fov = 54.0
		var sky_smoothing := 1.0 - exp(-5.0 * maxf(delta, 0.0))
		camera.global_position = camera.global_position.lerp(sky_focus + offset, sky_smoothing)
		camera.look_at(sky_focus, Vector3.UP)
		return
	var hero_focus := hero.global_position + Vector3(0.0, 1.0, 0.0)
	var target := hero_focus + _camera_offset_for_scene()
	var hero_smoothing := 1.0 - exp(-3.2 * maxf(delta, 0.0))
	camera.global_position = camera.global_position.lerp(target, hero_smoothing)
	camera.look_at(hero_focus, Vector3.UP)

func _mat(color: Color, emission := false) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.78
	if emission:
		material.emission_enabled = true
		material.emission = color
		material.emission_energy_multiplier = 1.25
	return material


func _skin_material(color: Color) -> StandardMaterial3D:
	# Dedicated skin response: retain the approved skin color while adding
	# softer highlights and a more natural, less plastic surface finish.
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.64
	material.metallic = 0.0
	material.metallic_specular = 0.42
	return material

func _box(parent: Node3D, label: String, size: Vector3, position: Vector3, material: Material) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = label
	var mesh := BoxMesh.new()
	mesh.size = size
	instance.mesh = mesh
	instance.position = position
	instance.material_override = material
	parent.add_child(instance)
	return instance

func _pivot(parent: Node3D, label: String, position: Vector3) -> Node3D:
	var pivot := Node3D.new()
	pivot.name = label
	pivot.position = position
	parent.add_child(pivot)
	return pivot


func _joint_sphere(parent: Node3D, label: String, position: Vector3, radius: float, material: Material) -> MeshInstance3D:
	var joint := MeshInstance3D.new()
	joint.name = label
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 8
	mesh.rings = 4
	joint.mesh = mesh
	joint.position = position
	joint.material_override = material
	parent.add_child(joint)
	return joint


func _build_block_hand(parent: Node3D, side: String, skin_material: Material, side_sign: float) -> void:
	# Three compact block fingers and a thumb keep the silhouette readable
	# at phone scale while remaining compatible with the existing elbow pivot.
	_box(parent, side + "Palm", Vector3(0.25, 0.20, 0.29), Vector3(0.0, -0.52, -0.015), skin_material)
	for finger_index in range(3):
		var finger_x := (float(finger_index) - 1.0) * 0.075
		_box(parent, side + "Finger_%d" % finger_index, Vector3(0.065, 0.14, 0.085), Vector3(finger_x, -0.68, -0.045), skin_material)
	_box(parent, side + "Thumb", Vector3(0.085, 0.13, 0.09), Vector3(side_sign * 0.16, -0.55, -0.04), skin_material)

func _make_animated_lava_material() -> ShaderMaterial:
	# A subdivided sea surface gives the flowing lava visible wave relief as well
	# as animated color bands. Keep the shader procedural and lightweight.
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode unshaded, cull_back;

void vertex() {
	vec2 p = UV * vec2(5.0, 2.8);
	float bend = sin(p.y * 2.1 + TIME * 0.55) * 0.34
		+ sin(p.y * 4.3 - TIME * 0.32) * 0.12;
	float channel = sin((p.x + bend) * TAU * 1.65 + TIME * 1.25);
	float ripple = sin(p.y * 8.0 + p.x * 2.0 - TIME * 1.8);
	VERTEX.y += channel * 0.075 + ripple * 0.018;
}

void fragment() {
	vec2 p = UV * vec2(5.0, 2.8);
	float bend = sin(p.y * 2.1 + TIME * 0.55) * 0.34
		+ sin(p.y * 4.3 - TIME * 0.32) * 0.12;
	float stream = sin((p.x + bend) * TAU * 1.65 + TIME * 1.25);
	float cross_flow = sin(p.y * 5.0 - p.x * 1.4 + TIME * 0.7);
	float heat = smoothstep(0.43, 0.88, stream * 0.64 + cross_flow * 0.045);
	float crack_pattern = sin((p.x + bend * 0.7) * TAU * 3.2 - p.y * 2.4 + TIME * 0.45);
	float crust = smoothstep(0.18, 0.68, crack_pattern);
	// Lift the crust out of near-black while preserving clear separation
	// from the molten channels; this is a material-only readability pass.
	// Keep crust visibly warm and textured at portrait scale; avoid near-black
	// terrain while preserving a clear value gap from the molten channels.
	vec3 crust_dark = vec3(0.14, 0.038, 0.024);
	vec3 deep_red = vec3(0.30, 0.018, 0.012);
	vec3 molten_red = vec3(0.72, 0.045, 0.012);
	vec3 orange = vec3(1.0, 0.20, 0.018);
	vec3 hot_core = vec3(1.0, 0.38, 0.045);
	vec3 lava = mix(crust_dark, deep_red, smoothstep(0.04, 0.34, heat));
	lava = mix(lava, molten_red, smoothstep(0.42, 0.76, heat));
	lava = mix(lava, orange, smoothstep(0.92, 0.99, heat));
	lava = mix(lava, hot_core, smoothstep(0.97, 0.999, heat) * 0.20);
	lava = mix(lava, crust_dark, crust * 0.93);
	ALBEDO = lava;
	EMISSION = lava * (0.045 + heat * 0.095);
	ROUGHNESS = 0.78;
}
"""
	var material := ShaderMaterial.new()
	material.shader = shader
	return material

func _build_course() -> void:
	var theme := str(world_profile.get("theme", "lava_obby"))
	if theme == "seven_doors":
		_build_seven_doors_course()
		return
	if theme == "sky_fortress":
		_build_sky_fortress_course()
		return
	if theme == "underwater_temple":
		_build_underwater_temple_course()
		return
	var lava_mat := _make_animated_lava_material()
	var platform_mats: Array[Material] = [
		_mat(Color(0.08, 0.62, 0.95)),
		_mat(Color(0.48, 0.28, 0.92)),		_mat(Color(1.0, 0.32, 0.08)),
		_mat(Color(0.05, 0.78, 0.52)),
		_mat(Color(0.08, 0.62, 0.95))
	]
	var lava_sea := MeshInstance3D.new()
	lava_sea.name = "LavaSea"
	var lava_mesh := PlaneMesh.new()
	lava_mesh.size = Vector2(26.0, 7.0)
	lava_mesh.subdivide_width = 96
	lava_mesh.subdivide_depth = 96
	lava_sea.mesh = lava_mesh
	lava_sea.position = Vector3(10.0, -1.55, 0.0)
	lava_sea.material_override = lava_mat
	add_child(lava_sea)

	route = [
		Vector3(0.0, 0.0, 0.0),
		Vector3(PLATFORM_GAP, 0.12, -0.5),
		Vector3(PLATFORM_GAP * 2.0, 0.28, 0.45),
		Vector3(PLATFORM_GAP * 3.0, 0.12, -0.45),
		Vector3(PLATFORM_GAP * 4.0, 0.12, 0.0),
		Vector3(PLATFORM_GAP * 5.0, 0.28, -0.5),
		Vector3(PLATFORM_GAP * 6.0, 0.12, 0.45)
	]
	var start_mat := _mat(Color(0.12, 0.20, 0.32))
	_box(self, "StartDeck", Vector3(3.2, 0.45, 3.2), Vector3(0.0, -0.23, 0.0), start_mat)
	for index in range(1, route.size()):
		var point: Vector3 = route[index]
		var deck_material: Material = platform_mats[(index - 1) % platform_mats.size()]
		_box(self, "LandingPlatform_%02d" % index, Vector3(2.15, 0.42, 2.15), point + Vector3(0.0, -0.23, 0.0), deck_material)

	_build_obstacle_bridge(platform_mats)

	var finish_point: Vector3 = route[route.size() - 1]
	var gate_mat := _mat(Color(0.05, 0.95, 0.82), true)
	_box(self, "FinishPostL", Vector3(0.18, 2.8, 0.18), finish_point + Vector3(-1.0, 1.35, 0.0), gate_mat)
	_box(self, "FinishPostR", Vector3(0.18, 2.8, 0.18), finish_point + Vector3(1.0, 1.35, 0.0), gate_mat)
	_box(self, "FinishHeader", Vector3(2.15, 0.18, 0.18), finish_point + Vector3(0.0, 2.72, 0.0), gate_mat)
	_build_scenic_environment()


func _build_sky_fortress_course() -> void:
	# Episode 3 is a genuinely separate elevated fortress course: no lava sea,
	# seabed, kelp, coral, or underwater temple geometry is used here.
	var stone := _mat(Color(0.34, 0.43, 0.62))
	var stone_light := _mat(Color(0.66, 0.77, 0.90))
	var navy := _mat(Color(0.035, 0.075, 0.19))
	var cyan := _mat(Color(0.04, 0.88, 1.0), true)
	var gold := _mat(Color(1.0, 0.72, 0.26), true)
	var violet := _mat(Color(0.40, 0.22, 0.78))
	var cloud := _mat(Color(0.78, 0.90, 1.0))
	# Layered volumetric cloud banks replace the flat cloud-floor plane.
	# The open sky remains visible beneath the course, while soft cloud clusters
	# sit at several depths to create altitude and parallax.
	for cloud_index in range(20):
		var cx := -8.0 + float(cloud_index % 10) * 3.2
		var cz := -20.0 if cloud_index < 10 else 20.0
		var cy := -3.8 + float(cloud_index % 4) * 0.32
		var cloud_center := Vector3(cx, cy, cz)
		_scenic_sphere("SkyCloudBank_%02d" % cloud_index, cloud_center, Vector3(2.1, 0.62, 1.45), cloud)
		_scenic_sphere("SkyCloudPuffA_%02d" % cloud_index, cloud_center + Vector3(-0.92, 0.12, 0.15), Vector3(1.18, 0.50, 1.0), cloud)
		_scenic_sphere("SkyCloudPuffB_%02d" % cloud_index, cloud_center + Vector3(0.88, 0.10, -0.12), Vector3(1.10, 0.46, 0.92), cloud)
	# Distant atmospheric layers create visible depth without entering the active camera corridor.
	# Three cloud banks sit at different heights and far z-depths for clear parallax.
	for layer_index in range(3):
		var depth_z := -36.0 if layer_index == 0 else (36.0 if layer_index == 1 else -48.0)
		var depth_y := 1.8 + float(layer_index) * 2.7
		for puff_index in range(5):
			var depth_x := -8.0 + float(puff_index) * 7.2
			var depth_center := Vector3(depth_x, depth_y + float(puff_index % 2) * 0.65, depth_z)
			_scenic_sphere("SkyDepthCloudLayer_%d_%d" % [layer_index, puff_index], depth_center, Vector3(3.5, 0.92, 2.2), cloud)
			_scenic_sphere("SkyDepthCloudPuff_%d_%d" % [layer_index, puff_index], depth_center + Vector3(1.55, 0.35, 0.25), Vector3(2.0, 0.72, 1.7), cloud)
	# Distant floating citadel silhouettes, elevated bridges and spires establish a skyline.
	var skyline_stone := _mat(Color(0.22, 0.34, 0.58))
	var skyline_light := _mat(Color(0.48, 0.63, 0.84))
	var skyline_glow := _mat(Color(0.12, 0.72, 1.0), true)
	for skyline_index in range(4):
		var skyline_x := -7.0 + float(skyline_index) * 10.0
		var skyline_z := 42.0 if skyline_index % 2 == 0 else -42.0
		var skyline_height := 7.0 + float(skyline_index % 3) * 2.0
		_box(self, "SkylineCitadelSpire_%d" % skyline_index, Vector3(1.45, skyline_height, 1.45), Vector3(skyline_x, skyline_height * 0.5 + 1.0, skyline_z), skyline_stone)
		_box(self, "SkylineCitadelCrown_%d" % skyline_index, Vector3(2.3, 0.42, 2.3), Vector3(skyline_x, skyline_height + 1.15, skyline_z), skyline_light)
		_box(self, "SkylineCitadelBeacon_%d" % skyline_index, Vector3(0.16, 1.6, 0.16), Vector3(skyline_x, skyline_height + 2.1, skyline_z), skyline_glow)
	# A few distant cross-spans visually connect the floating structures into a citadel.
	for span_index in range(3):
		var span_x := -2.0 + float(span_index) * 10.0
		var span_z := 46.0 if span_index % 2 == 0 else -46.0
		var skyline_span := _box(self, "SkylineCitadelBridge_%d" % span_index, Vector3(8.0, 0.32, 0.72), Vector3(span_x, 4.2 + float(span_index % 2) * 1.5, span_z), skyline_light)
		skyline_span.rotation.z = deg_to_rad(5.0 if span_index % 2 == 0 else -5.0)
	# The route zig-zags across changing elevations and lateral offsets.
	route = [
		Vector3(0.0, 0.0, 0.0),
		Vector3(3.3, 0.55, -2.0),
		Vector3(6.5, 1.05, 2.1),
		Vector3(9.8, 0.72, -2.3),
		Vector3(13.1, 1.42, 2.4),
		Vector3(16.5, 1.92, -1.8),
		Vector3(20.0, 6.0, 0.0)
	]
	_box(self, "FortressEntryDeck", Vector3(3.8, 0.65, 3.8), Vector3(0.0, -0.32, 0.0), navy)
	for index in range(1, route.size()):
		var point: Vector3 = route[index]
		var platform_size := Vector3(2.65, 0.48, 2.55) if index % 2 == 0 else Vector3(2.35, 0.42, 2.8)
		var platform := _box(self, "SuspendedCitadelPlatform_%02d" % index, platform_size, point + Vector3(0.0, -0.24, 0.0), stone_light if index % 2 == 0 else stone)
		platform.rotation.y = deg_to_rad(8.0 if index % 2 == 0 else -10.0)
		_box(self, "PlatformCyanInlay_%02d" % index, Vector3(1.65, 0.045, 0.12), point + Vector3(0.0, 0.015, 0.0), cyan)
	# Short suspended bridge spans connect selected platforms; gaps remain visible.
	for bridge_index in [1, 3, 5]:
		var a: Vector3 = route[bridge_index]
		var b: Vector3 = route[bridge_index + 1]
		var midpoint := a.lerp(b, 0.5)
		var bridge := _box(self, "SkyBridgeSpan_%02d" % bridge_index, Vector3(3.0, 0.20, 1.05), midpoint + Vector3(0.0, -0.08, 0.0), violet)
		bridge.rotation.y = atan2(-(b.z - a.z), b.x - a.x)
	# Three rotating wind gates: paired pylons and animated cross-blade rotors.
	for gate_index in range(3):
		var gate_point: Vector3 = route[gate_index + 2].lerp(route[gate_index + 3], 0.5)
		# Keep the moving gate compact and cyan. Oversized luminous gold blades
		# can fill the portrait camera when the tracking shot passes close by.
		# The smaller rotor remains a readable timing obstacle without hiding the hero.
		var gate_mat := cyan
		_box(self, "WindGatePylonL_%02d" % gate_index, Vector3(0.18, 2.35, 0.22), gate_point + Vector3(0.0, 1.05, -1.85), stone)
		_box(self, "WindGatePylonR_%02d" % gate_index, Vector3(0.18, 2.35, 0.22), gate_point + Vector3(0.0, 1.05, 1.85), stone)
		var rotor := Node3D.new()
		rotor.name = "AnimatedWindGateRotor_%02d" % gate_index
		rotor.position = gate_point + Vector3(0.0, 1.85, 0.0)
		rotor.add_to_group("wind_gate_rotors")
		add_child(rotor)
		_box(rotor, "RotorHub_%02d" % gate_index, Vector3(0.22, 0.22, 0.22), Vector3.ZERO, stone_light)
		var blade_a := _box(rotor, "RotorBladeA_%02d" % gate_index, Vector3(0.92, 0.075, 0.10), Vector3.ZERO, gate_mat)
		var blade_b := _box(rotor, "RotorBladeB_%02d" % gate_index, Vector3(0.075, 0.92, 0.10), Vector3.ZERO, gate_mat)
		blade_a.position = Vector3.ZERO
		blade_b.position = Vector3.ZERO
	# Floating fortress towers, turbine silhouettes and wind-streaming banners.
	for tower_index in range(6):
		var tx := -2.0 + float(tower_index) * 5.2
		var tz := -24.0 if tower_index % 2 == 0 else 24.0
		var height := 5.2 + float(tower_index % 3) * 1.4
		_box(self, "DistantFloatingFortressTower_%02d" % tower_index, Vector3(2.0, height, 2.0), Vector3(tx, height * 0.5 - 0.6, tz), stone)
		_box(self, "TowerCrown_%02d" % tower_index, Vector3(2.8, 0.42, 2.8), Vector3(tx, height + 0.15, tz), stone_light)
		# Small crenellations and a gold roofline give each distant tower a fortress silhouette.
		for merlon_index in range(4):
			var merlon_angle := float(merlon_index) * PI * 0.5
			var merlon_pos := Vector3(tx + cos(merlon_angle) * 1.05, height + 0.58, tz + sin(merlon_angle) * 1.05)
			_box(self, "TowerMerlon_%02d_%02d" % [tower_index, merlon_index], Vector3(0.42, 0.55, 0.42), merlon_pos, stone_light)
		# Narrow dark window slits and cyan corner trim make the towers read as architecture.
		for window_index in range(2):
			var window_x := tx + (-0.52 if window_index == 0 else 0.52)
			_box(self, "TowerWindow_%02d_%02d" % [tower_index, window_index], Vector3(0.20, 0.88, 0.08), Vector3(window_x, height * 0.56, tz - 1.03), navy)
		_box(self, "TowerTrimL_%02d" % tower_index, Vector3(0.10, height - 0.6, 0.10), Vector3(tx - 0.88, height * 0.5 - 0.25, tz - 1.04), cyan)
		_box(self, "TowerTrimR_%02d" % tower_index, Vector3(0.10, height - 0.6, 0.10), Vector3(tx + 0.88, height * 0.5 - 0.25, tz - 1.04), cyan)
		_box(self, "TowerBeacon_%02d" % tower_index, Vector3(0.18, 1.8, 0.18), Vector3(tx, height + 1.2, tz), cyan)
		var banner := _box(self, "SuspendedWindBanner_%02d" % tower_index, Vector3(0.12, 2.4, 1.1), Vector3(tx + 1.35, height - 0.2, tz), gold if tower_index % 2 == 0 else violet)
		banner.rotation.z = deg_to_rad(-8.0 if tower_index % 2 == 0 else 8.0)
	# Wind turbines sit on the outer towers as recognizable sky-world landmarks.
	for turbine_index in range(3):
		var turbine_pos := Vector3(4.0 + float(turbine_index) * 7.0, 5.5, -27.0)
		_box(self, "WindTurbineMast_%02d" % turbine_index, Vector3(0.22, 4.0, 0.22), turbine_pos, stone_light)
		var turbine_hub := _scenic_sphere("WindTurbineHub_%02d" % turbine_index, turbine_pos + Vector3(0.0, 2.1, 0.0), Vector3(0.42, 0.42, 0.42), gold)
		for blade_index in range(3):
			var blade := _box(self, "WindTurbineBlade_%02d_%02d" % [turbine_index, blade_index], Vector3(0.16, 2.1, 0.20), turbine_pos + Vector3(0.0, 2.1, 0.0), cyan)
			blade.rotation.z = deg_to_rad(float(blade_index) * 120.0)
	# Wide final deck and beacon arch form a new finish landmark.
	var finish: Vector3 = route[route.size() - 1]
	var victory_deck := _box(self, "WindCitadelVictoryDeck", Vector3(5.2, 0.62, 5.0), finish + Vector3(2.0, -0.30, 0.0), navy)
	victory_deck.rotation.y = deg_to_rad(8.0)
	_box(self, "WindBeaconPostL", Vector3(0.22, 3.5, 0.22), finish + Vector3(0.5, 1.55, -1.75), gold)
	_box(self, "WindBeaconPostR", Vector3(0.22, 3.5, 0.22), finish + Vector3(0.5, 1.55, 1.75), gold)
	_box(self, "WindBeaconCrest", Vector3(0.28, 0.24, 3.7), finish + Vector3(0.5, 3.2, 0.0), cyan)
	rescue_beacon_material = _mat(Color(1.0, 0.72, 0.26), true)
	rescue_beacon_material.emission_energy_multiplier = 0.18
	# Oversize the beacon core and raise a slim light column so its failing state
	# reads from the opening island reveal, not only from the finish platform.
	_scenic_sphere("CitadelVictoryBeacon", finish + Vector3(0.5, 2.1, 0.0), Vector3(0.88, 0.88, 0.88), rescue_beacon_material)
	_box(self, "WindBeaconLightColumn", Vector3(0.22, 5.2, 0.22), finish + Vector3(0.5, 4.7, 0.0), rescue_beacon_material)
	_build_sky_rescue_props(route, finish, stone, stone_light, navy, cyan, gold, violet)


func _build_sky_rescue_props(route_points: Array[Vector3], finish: Vector3, stone: Material, stone_light: Material, navy: Material, cyan: Material, gold: Material, violet: Material) -> void:
	# Three collectible wind keys are placed at distinct route stations with visible pedestals.
	# Keep the three collectibles on the centerline of their own route platforms
	# so the hero-camera can frame each pickup instead of hiding it beyond an edge.
	var key_positions: Array[Vector3] = [
		route_points[1] + Vector3(0.0, 1.38, 0.0),
		route_points[2] + Vector3(0.0, 1.38, 0.0),
		route_points[3] + Vector3(0.0, 1.38, 0.0)
	]
	var key_colors: Array[Color] = [
		Color(1.0, 0.78, 0.20),
		Color(0.20, 0.94, 1.0),
		Color(0.82, 0.48, 1.0)
	]
	for key_index in range(key_positions.size()):
		var key_pos: Vector3 = key_positions[key_index]
		var key_material := _mat(key_colors[key_index], true)
		_box(self, "WindKeyPedestal_%02d" % key_index, Vector3(1.12, 0.34, 1.12), key_pos + Vector3(0.0, -1.12, 0.0), stone_light)
		# A real torus ring, long stem and two teeth make the collectible read as
		# a key silhouette at phone scale rather than a small glowing sphere.
		var ring_mesh := TorusMesh.new()
		ring_mesh.inner_radius = 0.16
		ring_mesh.outer_radius = 0.34
		ring_mesh.rings = 24
		ring_mesh.ring_segments = 12
		var key_ring := MeshInstance3D.new()
		key_ring.name = "WindKeyRing_%02d" % key_index
		key_ring.mesh = ring_mesh
		key_ring.position = key_pos
		key_ring.material_override = key_material
		key_ring.rotation.x = deg_to_rad(90.0)
		key_ring.rotation.z = deg_to_rad(35.0 + float(key_index) * 18.0)
		add_child(key_ring)
		animated_wind_key_rings.append(key_ring)
		_box(self, "WindKeyStem_%02d" % key_index, Vector3(0.14, 0.72, 0.14), key_pos + Vector3(0.28, -0.42, 0.0), key_material)
		for tooth_index in range(2):
			_box(self, "WindKeyTooth_%02d_%02d" % [key_index, tooth_index], Vector3(0.28, 0.12, 0.14), key_pos + Vector3(0.42, -0.58 - float(tooth_index) * 0.18, 0.0), key_material)
		var key_glow := OmniLight3D.new()
		key_glow.name = "WindKeyGlow_%02d" % key_index
		key_glow.position = key_pos + Vector3(0.0, 0.25, 0.0)
		key_glow.light_color = key_colors[key_index]
		key_glow.light_energy = 0.9
		key_glow.omni_range = 2.8
		add_child(key_glow)

	# Opening map prop: place a readable, glowing route map beside the explorer
	# so the hook shows an actual inspection action, not an empty establishing shot.
	# Keep the route map clearly beside the hero, not in the chest-logo/camera sightline.
	var map_position := route_points[0] + Vector3(2.35, 1.12, -0.72)
	var map_frame := _box(self, "WindMapFrame", Vector3(1.72, 1.22, 0.16), map_position, navy)
	map_frame.rotation.y = deg_to_rad(-8.0)
	var map_screen := _box(self, "WindMapScreen", Vector3(1.48, 0.98, 0.035), map_position + Vector3(0.0, 0.0, -0.10), cyan)
	map_screen.rotation.y = deg_to_rad(-8.0)
	var map_island := _scenic_sphere("WindMapIslandDiagram", map_position + Vector3(0.0, 0.03, -0.135), Vector3(0.78, 0.13, 0.06), stone_light)
	map_island.rotation.z = deg_to_rad(-12.0)
	for map_marker in range(3):
		var marker_x := -0.43 + float(map_marker) * 0.43
		var marker := _scenic_sphere("WindMapKeyMarker_%02d" % map_marker, map_position + Vector3(marker_x, 0.20 if map_marker == 1 else -0.18, -0.19), Vector3(0.13, 0.13, 0.08), gold if map_marker == 0 else (cyan if map_marker == 1 else violet))
		marker.set_meta("map_marker_index", map_marker)
	var map_route := _box(self, "WindMapRouteLine", Vector3(0.78, 0.045, 0.035), map_position + Vector3(0.0, -0.02, -0.205), gold)
	map_route.rotation.z = deg_to_rad(24.0)

	# The symbol console has three independently visible rotating rune dials.
	var console_pos: Vector3 = route_points[4] + Vector3(0.0, 0.0, -2.0)
	_box(self, "WindSymbolConsoleBase", Vector3(2.6, 1.55, 0.48), console_pos + Vector3(0.0, 0.78, 0.0), navy)
	_box(self, "WindSymbolConsoleScreen", Vector3(2.28, 0.92, 0.08), console_pos + Vector3(0.0, 0.90, -0.28), cyan)
	for symbol_index in range(3):
		var dial := Node3D.new()
		dial.name = "WindSymbolDial_%02d" % symbol_index
		dial.position = console_pos + Vector3(-0.72 + float(symbol_index) * 0.72, 1.02, -0.36)
		add_child(dial)
		var dial_ring := _scenic_sphere("RuneDialRing_%02d" % symbol_index, dial.position, Vector3(0.22, 0.22, 0.07), gold)
		var rune := _box(self, "RuneDialMark_%02d" % symbol_index, Vector3(0.07, 0.32, 0.08), dial.position + Vector3(0.0, 0.0, -0.06), violet)
		rune.rotation.z = deg_to_rad(float(symbol_index) * 45.0)
		rune.add_to_group("wind_symbol_runes")

	# A visible wind-lift platform rises beside the final approach; the hero's final route beat is aligned to its upper stop.
	animated_wind_lift = Node3D.new()
	animated_wind_lift.name = "AnimatedWindLift"
	animated_wind_lift.position = route_points[5] + Vector3(0.0, 0.9, 0.0)
	add_child(animated_wind_lift)
	_box(animated_wind_lift, "WindLiftPlatform", Vector3(2.8, 0.28, 2.4), Vector3.ZERO, violet)
	_box(animated_wind_lift, "WindLiftRailLeft", Vector3(0.12, 1.0, 0.12), Vector3(-1.2, 0.58, 0.0), cyan)
	_box(animated_wind_lift, "WindLiftRailRight", Vector3(0.12, 1.0, 0.12), Vector3(1.2, 0.58, 0.0), cyan)
	for lift_ring in range(3):
		# Use compact torus rings parented to the moving lift. The old flattened
		# spheres were oversized static discs that obscured the puzzle and hero.
		var ring_mesh := TorusMesh.new()
		ring_mesh.inner_radius = 0.025
		# Keep the animated lift airflow as three slim, separated accents.
		# Larger stacked horizontal rings collapsed into a solid cyan orb in
		# the portrait camera and obscured the rider and platform.
		ring_mesh.outer_radius = 0.32 + float(lift_ring) * 0.10
		ring_mesh.rings = 24
		ring_mesh.ring_segments = 8
		var ring := MeshInstance3D.new()
		ring.name = "WindLiftAirRing_%02d" % lift_ring
		ring.mesh = ring_mesh
		ring.position = Vector3(0.0, 0.24 + float(lift_ring) * 0.34, 0.0)
		ring.material_override = cyan
		animated_wind_lift.add_child(ring)
		animated_wind_lift_rings.append(ring)

	# The beacon opens a garden deck with glowing flowers and friendly cloud sprites.
	var garden_center := finish + Vector3(6.0, 0.0, 0.0)
	_box(self, "SecretSkyGardenDeck", Vector3(7.2, 0.48, 6.0), garden_center + Vector3(0.0, -0.34, 0.0), stone_light)
	for flower_index in range(9):
		var fx := -2.4 + float(flower_index % 3) * 2.4
		var fz := -1.7 + float(flower_index / 3) * 1.7
		var flower_pos := garden_center + Vector3(fx, 0.25, fz)
		var stem := _box(self, "SkyGardenFlowerStem_%02d" % flower_index, Vector3(0.08, 0.52, 0.08), flower_pos, cyan)
		_scenic_sphere("SkyGardenFlowerBloom_%02d" % flower_index, flower_pos + Vector3(0.0, 0.32, 0.0), Vector3(0.30, 0.22, 0.30), gold if flower_index % 2 == 0 else violet)
	garden_gate_left = Node3D.new()
	garden_gate_left.name = "SkyGardenGateLeft"
	garden_gate_left.position = garden_center + Vector3(-1.8, 1.0, -2.6)
	add_child(garden_gate_left)
	_box(garden_gate_left, "GardenGatePanelLeft", Vector3(0.18, 2.0, 0.9), Vector3.ZERO, gold)
	garden_gate_right = Node3D.new()
	garden_gate_right.name = "SkyGardenGateRight"
	garden_gate_right.position = garden_center + Vector3(1.8, 1.0, -2.6)
	add_child(garden_gate_right)
	_box(garden_gate_right, "GardenGatePanelRight", Vector3(0.18, 2.0, 0.9), Vector3.ZERO, gold)
	for sprite_index in range(3):
		var sprite := _build_cloud_sprite("FriendlyCloudSprite_%02d" % sprite_index, garden_center + Vector3(-1.8 + float(sprite_index) * 1.8, 1.6 + float(sprite_index % 2) * 0.4, 0.9))
		sprite.visible = false
		sprite.set_meta("base_y", sprite.position.y)
		sprite.set_meta("phase", float(sprite_index) * 1.7)
		animated_cloud_sprites.append(sprite)


func _build_cloud_sprite(sprite_name: String, at: Vector3) -> Node3D:
	var sprite := Node3D.new()
	sprite.name = sprite_name
	sprite.position = at
	add_child(sprite)
	var cloud_material := _mat(Color(0.94, 0.98, 1.0), true)
	var eye_material := _mat(Color(0.035, 0.075, 0.19))
	_scenic_sphere_parent(sprite, "CloudSpriteBody", Vector3.ZERO, Vector3(0.68, 0.48, 0.42), cloud_material)
	_scenic_sphere_parent(sprite, "CloudSpritePuffL", Vector3(-0.43, 0.02, 0.0), Vector3(0.40, 0.32, 0.36), cloud_material)
	_scenic_sphere_parent(sprite, "CloudSpritePuffR", Vector3(0.43, 0.02, 0.0), Vector3(0.40, 0.32, 0.36), cloud_material)
	_scenic_sphere_parent(sprite, "CloudSpriteEyeL", Vector3(-0.18, 0.06, -0.39), Vector3(0.055, 0.07, 0.04), eye_material)
	_scenic_sphere_parent(sprite, "CloudSpriteEyeR", Vector3(0.18, 0.06, -0.39), Vector3(0.055, 0.07, 0.04), eye_material)
	_scenic_sphere_parent(sprite, "CloudSpriteSmile", Vector3(0.0, -0.12, -0.40), Vector3(0.12, 0.045, 0.035), eye_material)
	return sprite


func _scenic_sphere_parent(parent: Node3D, label: String, position: Vector3, scale_value: Vector3, material: Material) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = label
	var mesh := SphereMesh.new()
	mesh.radial_segments = 14
	mesh.rings = 7
	instance.mesh = mesh
	instance.position = position
	instance.scale = scale_value
	instance.material_override = material
	parent.add_child(instance)
	return instance


func _build_seven_doors_course() -> void:
	# Episode 4 is a distinct seven-gate symbol-pattern course. It deliberately
	# uses no lava field, underwater ruins, or floating sky-fortress set pieces.
	var navy := _mat(Color(0.025, 0.045, 0.14))
	var stone := _mat(Color(0.19, 0.22, 0.43))
	var violet := _mat(Color(0.34, 0.16, 0.66))
	var cyan := _mat(Color(0.04, 0.88, 1.0), true)
	var white := _mat(Color(0.88, 0.97, 1.0), true)
	var gold := _mat(Color(1.0, 0.72, 0.25), true)
	var cloud := _mat(Color(0.42, 0.55, 0.82))
	# Deep layered background islands make the gates read as a suspended trial.
	for bank in range(10):
		var x := -4.0 + float(bank) * 3.0
		var z := -13.0 if bank % 2 == 0 else 13.0
		_scenic_sphere("SevenDoorsBackdropCloud_%02d" % bank,
			Vector3(x, -2.9 + float(bank % 3) * 0.3, z),
			Vector3(2.1, 0.58, 1.45), cloud)
	# Seven route stations; alternating offsets create readable turns and six
	# distinct jump/landing opportunities for the hero's existing motion rig.
	route = [
		Vector3(0.0, 0.0, 0.0),
		Vector3(3.3, 0.10, -1.25),
		Vector3(6.6, 0.22, 1.25),
		Vector3(9.9, 0.10, -1.35),
		Vector3(13.2, 0.22, 1.35),
		Vector3(16.5, 0.12, -1.15),
		Vector3(19.8, 0.10, 0.0)
	]
	_box(self, "SevenDoorsEntryDeck", Vector3(3.8, 0.65, 3.8), Vector3(0.0, -0.32, 0.0), navy)
	for index in range(1, route.size()):
		var point: Vector3 = route[index]
		var pad_mat: Material = cyan if index % 2 == 0 else violet
		var pad := _box(self, "SafePathPlatform_%02d" % index,
			Vector3(2.75, 0.48, 2.7), point + Vector3(0.0, -0.24, 0.0), stone)
		pad.rotation.y = deg_to_rad(7.0 if index % 2 == 0 else -7.0)
		var inlay := _box(self, "SafePathInlay_%02d" % index, Vector3(1.65, 0.055, 0.16),
			point + Vector3(0.0, 0.025, 0.0), pad_mat)
		inlay.add_to_group("safe_path_inlays")
	# Each station has a recognizable original door frame and a clear geometric
	# symbol. Circle and star alternate along the intended route; decoy diamonds
	# sit to the side as harmless visual distractors.
	for index in range(7):
		var point: Vector3 = route[index]
		var door_root := Node3D.new()
		door_root.name = "SevenDoorGate_%02d" % (index + 1)
		door_root.position = point + Vector3(0.0, 0.0, 2.8)
		add_child(door_root)
		var frame_mat: Material = cyan if index % 2 == 0 else violet
		_box(door_root, "DoorLeftPost", Vector3(0.18, 2.45, 0.22), Vector3(-0.92, 1.20, 0.0), frame_mat)
		_box(door_root, "DoorRightPost", Vector3(0.18, 2.45, 0.22), Vector3(0.92, 1.20, 0.0), frame_mat)
		_box(door_root, "DoorLintel", Vector3(2.0, 0.18, 0.22), Vector3(0.0, 2.34, 0.0), gold)
		var door_panel := _box(door_root, "DoorPanel", Vector3(1.58, 1.95, 0.12), Vector3(0.0, 1.18, 0.12), navy)
		door_panel.add_to_group("gate_shuffle_panels")
		door_panel.set_meta("base_x", door_panel.position.x)
		if index % 2 == 0:
			_scenic_sphere("DoorCircleSymbol_%02d" % index, door_root.position + Vector3(0.0, 1.20, -0.02), Vector3(0.62, 0.62, 0.16), white)
		else:
			var star := _box(door_root, "DoorStarSymbol_%02d" % index, Vector3(0.72, 0.72, 0.18), Vector3(0.0, 1.20, -0.02), white)
			star.rotation.z = deg_to_rad(45.0)
		# Small side diamonds are decoys, not a second course or borrowed asset.
		var decoy := _box(door_root, "DoorDecoyDiamond_%02d" % index, Vector3(0.28, 0.28, 0.16), Vector3(1.25, 0.58, -0.02), gold)
		decoy.rotation.z = deg_to_rad(45.0)
	# A clearly visible checkpoint spark and a large cyan finish arch.
	_scenic_sphere("HarmlessCheckpointSpark", route[3] + Vector3(0.0, 1.0, 1.45), Vector3(0.26, 0.26, 0.26), gold)
	var finish: Vector3 = route[route.size() - 1]
	_box(self, "SafePathFinishPostL", Vector3(0.22, 3.2, 0.22), finish + Vector3(-4.0, 1.45, 0.0), cyan)
	_box(self, "SafePathFinishPostR", Vector3(0.22, 3.2, 0.22), finish + Vector3(-1.6, 1.45, 0.0), cyan)
	_box(self, "SafePathFinishHeader", Vector3(2.55, 0.22, 0.22), finish + Vector3(-2.8, 3.0, 0.0), white)
	for index in range(4):
		var glow := _scenic_sphere("SafePathFinishGlow_%02d" % index,
			finish + Vector3(0.0, 1.0 + float(index) * 0.48, 0.35),
			Vector3(0.13, 0.13, 0.13), gold)
	# Extra floating rings add depth without obscuring the hero or RCPH mark.
	for index in range(6):
		var ring := _scenic_sphere("SafePathFloatingAccent_%02d" % index,
			Vector3(2.0 + float(index) * 3.2, 3.7 + float(index % 2) * 0.45, 4.8),
			Vector3(0.22, 0.22, 0.22), cyan)
		ring.rotation.z = deg_to_rad(float(index) * 18.0)

	# Layered gate-hall architecture gives the puzzle a recognizable world,
	# instead of leaving the route floating in an empty dark void. All geometry
	# stays outside the playable corridor and close camera foreground.
	var pillar_materials: Array[Material] = [stone, violet, navy]
	for station in range(7):
		var station_x := float(station) * 3.3
		var pillar_height := 3.4 + float(station % 3) * 0.65
		for side in [-1.0, 1.0]:
			var pillar_z: float = side * 8.2
			var pillar_mat: Material = pillar_materials[station % pillar_materials.size()]
			_box(self, "SevenDoorsHallPillar_%02d_%s" % [station, str(side)],
				Vector3(0.62, pillar_height, 0.62),
				Vector3(station_x, pillar_height * 0.5 - 0.05, pillar_z), pillar_mat)
			_box(self, "SevenDoorsPillarCap_%02d_%s" % [station, str(side)],
				Vector3(0.92, 0.22, 0.92),
				Vector3(station_x, pillar_height + 0.05, pillar_z), gold)
			_box(self, "SevenDoorsPillarRune_%02d_%s" % [station, str(side)],
				Vector3(0.10, 1.45, 0.12),
				Vector3(station_x, pillar_height * 0.52, pillar_z - side * 0.34), cyan)
	# Four monumental rear arches create parallax and scale behind the gates.
	for arch_index in range(4):
		var arch_x := 1.6 + float(arch_index) * 6.0
		var arch_z := 12.0
		var arch_mat: Material = violet if arch_index % 2 == 0 else stone
		_box(self, "SevenDoorsHallArchL_%02d" % arch_index,
			Vector3(0.42, 4.8, 0.52), Vector3(arch_x - 2.0, 1.9, arch_z), arch_mat)
		_box(self, "SevenDoorsHallArchR_%02d" % arch_index,
			Vector3(0.42, 4.8, 0.52), Vector3(arch_x + 2.0, 1.9, arch_z), arch_mat)
		_box(self, "SevenDoorsHallArchTop_%02d" % arch_index,
			Vector3(4.4, 0.42, 0.58), Vector3(arch_x, 4.25, arch_z), cyan)
		_box(self, "SevenDoorsHallArchKeystone_%02d" % arch_index,
			Vector3(0.72, 0.72, 0.72), Vector3(arch_x, 4.45, arch_z - 0.12), gold)
	# Distant suspended skyline blocks and lanterns add depth at several scales.
	for tower_index in range(9):
		var tower_x := -3.0 + float(tower_index) * 3.0
		var tower_z := 17.0 if tower_index % 2 == 0 else -15.0
		var tower_height := 5.0 + float(tower_index % 4) * 1.15
		var tower_mat: Material = stone if tower_index % 2 == 0 else navy
		_box(self, "SevenDoorsSkylineTower_%02d" % tower_index,
			Vector3(1.15, tower_height, 1.15),
			Vector3(tower_x, tower_height * 0.5 - 0.6, tower_z), tower_mat)
		_box(self, "SevenDoorsSkylineCrown_%02d" % tower_index,
			Vector3(1.65, 0.28, 1.65),
			Vector3(tower_x, tower_height - 0.45, tower_z), violet)
		_scenic_sphere("SevenDoorsSkylineBeacon_%02d" % tower_index,
			Vector3(tower_x, tower_height + 0.15, tower_z),
			Vector3(0.22, 0.22, 0.22), gold if tower_index % 2 == 0 else cyan)
	# Floating light clusters form a subtle route rhythm without crowding captions.
	for cluster_index in range(14):
		var cluster_x := -1.0 + float(cluster_index) * 1.75
		var cluster_z := 6.0 if cluster_index % 2 == 0 else -6.0
		var cluster_y := 2.6 + float(cluster_index % 3) * 0.72
		_scenic_sphere("SevenDoorsLantern_%02d" % cluster_index,
			Vector3(cluster_x, cluster_y, cluster_z),
			Vector3(0.13, 0.13, 0.13), cyan if cluster_index % 2 == 0 else gold)


func _build_underwater_temple_course() -> void:
	var stone := _mat(Color(0.20, 0.43, 0.54))
	var stone_light := _mat(Color(0.48, 0.76, 0.79))
	var glow := _mat(Color(0.08, 0.88, 0.92), true)
	var kelp := _mat(Color(0.08, 0.68, 0.48))
	var coral := _mat(Color(1.0, 0.42, 0.32))
	var coral_gold := _mat(Color(1.0, 0.70, 0.28), true)
	var coral_violet := _mat(Color(0.70, 0.42, 0.96))
	var reef_sand := _mat(Color(0.22, 0.55, 0.62))
	var pearl := _mat(Color(0.82, 0.98, 1.0), true)
	var seabed := MeshInstance3D.new()
	seabed.name = "AbyssalTempleFloor"
	var seabed_mesh := PlaneMesh.new()
	seabed_mesh.size = Vector2(42.0, 28.0)
	seabed.mesh = seabed_mesh
	seabed.position = Vector3(10.0, -2.1, 0.0)
	seabed.material_override = _mat(Color(0.10, 0.34, 0.42))
	add_child(seabed)
	# Soft reef shelves fill the lower portrait frame without blocking the route.
	for shelf_index in range(7):
		var shelf_x := -2.0 + float(shelf_index) * 4.0
		var shelf_z := 13.2 if shelf_index % 2 == 0 else -13.2
		_scenic_sphere("SeabedReefShelf_%02d" % shelf_index, Vector3(shelf_x, -1.55, shelf_z), Vector3(3.1, 0.62, 2.0), reef_sand)
		_scenic_sphere("SeabedSoftRidge_%02d" % shelf_index, Vector3(shelf_x + 0.4, -1.18, shelf_z - 0.35), Vector3(1.7, 0.30, 1.25), stone_light)
	route = [
		Vector3(0.0, 0.0, 0.0), Vector3(3.0, 0.28, -1.8),
		Vector3(6.0, 0.72, -3.4), Vector3(9.1, 0.35, -0.6),
		Vector3(12.2, 0.82, 2.4), Vector3(15.4, 1.05, 0.4),
		Vector3(18.7, 1.35, -2.0)
	]
	_box(self, "TempleEntryLanding", Vector3(3.3, 0.62, 3.1), Vector3(-0.1, -0.30, 0.0), stone)
	for i in range(1, route.size()):
		var p: Vector3 = route[i]
		_box(self, "AncientSteppedStone_%02d" % i, Vector3(2.35, 0.48, 2.2), p + Vector3(0.0, -0.24, 0.0), stone_light if i % 2 == 0 else stone)
	for i in range(4):
		var x := 3.5 + float(i) * 4.2
		for side in [-1.0, 1.0]:
			_box(self, "TemplePillar_%d_%s" % [i, str(side)], Vector3(0.34, 2.5, 0.34), Vector3(x, 0.25, side * 7.2), stone)
	for i in range(5):
		var x := 7.0 + float(i) * 1.45
		var z := -5.0 if i % 2 == 0 else 3.8
		_box(self, "KelpStem_%02d" % i, Vector3(0.22, 2.8, 0.22), Vector3(x, 0.75, z), kelp)
		for frond in range(2):
			_box(self, "KelpFrond_%02d_%02d" % [i, frond], Vector3(0.16, 1.2, 0.12), Vector3(x + (0.5 if frond == 0 else -0.5), 1.0, z), kelp)
	for i in range(4):
		var cp := Vector3(5.0 + float(i) * 3.4, 0.35, 5.0 if i % 2 == 0 else -5.2)
		_scenic_sphere("CoralBloom_%02d" % i, cp, Vector3(0.9, 0.75, 0.9), coral)
		_scenic_sphere("PearlMarker_%02d" % i, cp + Vector3(0.0, 1.0, 0.0), Vector3(0.3, 0.3, 0.3), pearl)
	var finish: Vector3 = route[route.size() - 1]
	# Keep the finish landmark beyond the final landing so the camera never
	# passes through a large foreground lintel or hides the hero.
	var gate_center := finish + Vector3(4.5, 0.0, 0.0)
	_box(self, "PearlGateLeft", Vector3(0.32, 2.25, 0.38), gate_center + Vector3(-1.25, 1.05, 0.0), stone_light)
	_box(self, "PearlGateRight", Vector3(0.32, 2.25, 0.38), gate_center + Vector3(1.25, 1.05, 0.0), stone_light)
	_box(self, "PearlGateLintel", Vector3(2.8, 0.22, 0.28), gate_center + Vector3(0.0, 2.25, 0.0), glow)
	_scenic_sphere("TidalTemplePearl", gate_center + Vector3(0.0, 1.65, -0.45), Vector3(0.58, 0.58, 0.58), pearl)
	_box(self, "PearlGateThreshold", Vector3(2.8, 0.12, 1.8), gate_center + Vector3(0.0, -0.02, 0.0), glow)
	_build_underwater_temple_scenery(stone, stone_light, kelp, coral, pearl, glow, coral_gold, coral_violet, reef_sand)


func _build_underwater_temple_scenery(stone: Material, stone_light: Material, kelp: Material, coral: Material, pearl: Material, glow: Material, coral_gold: Material, coral_violet: Material, reef_sand: Material) -> void:
	# Dense, readable underwater landmarks surround the traversable route.
	# These are deliberately separate from the Episode 1 floating-island set.
	for arch_index in range(3):
		var x := 2.0 + float(arch_index) * 7.2
		var z := -10.5 if arch_index % 2 == 0 else 10.5
		_box(self, "TempleArchLeft_%02d" % arch_index, Vector3(0.62, 4.4, 0.72), Vector3(x, 1.35, z - 2.0), stone)
		_box(self, "TempleArchRight_%02d" % arch_index, Vector3(0.62, 4.4, 0.72), Vector3(x, 1.35, z + 2.0), stone)
		_box(self, "TempleArchTop_%02d" % arch_index, Vector3(0.62, 0.62, 4.7), Vector3(x, 3.65, z), stone_light)
		_box(self, "TempleArchRune_%02d" % arch_index, Vector3(0.16, 1.25, 0.16), Vector3(x - 0.36, 2.0, z), glow)
	for plant_index in range(16):
		var px := -5.0 + float(plant_index) * 2.0
		var pz := 10.4 if plant_index % 2 == 0 else -10.4
		var base := Vector3(px, -0.25, pz)
		_box(self, "KelpTrunk_%02d" % plant_index, Vector3(0.24, 3.1, 0.24), base + Vector3(0.0, 1.25, 0.0), kelp)
		for leaf_index in range(4):
			var side := -1.0 if leaf_index % 2 == 0 else 1.0
			var frond := _scenic_sphere("KelpLeaf_%02d_%02d" % [plant_index, leaf_index], base + Vector3(side * (0.42 + float(leaf_index) * 0.08), 0.85 + float(leaf_index) * 0.52, 0.0), Vector3(0.24, 0.92, 0.18), kelp)
			frond.rotation.z = side * deg_to_rad(27.0)
	for coral_index in range(20):
		var cx := -5.0 + float(coral_index) * 1.55
		var cz := 11.8 if coral_index % 2 == 0 else -11.8
		var origin := Vector3(cx, -0.18, cz)
		var base_material: Material = reef_sand if coral_index % 3 == 0 else stone
		_scenic_sphere("ReefBase_%02d" % coral_index, origin, Vector3(0.82, 0.42, 0.78), base_material)
		var branch_material: Material = coral if coral_index % 3 == 0 else (coral_gold if coral_index % 3 == 1 else coral_violet)
		for branch in range(5):
			var branch_pos := origin + Vector3((float(branch) - 2.0) * 0.26, 0.48 + float(branch % 3) * 0.19, 0.0)
			var bloom := _scenic_sphere("CoralBranch_%02d_%02d" % [coral_index, branch], branch_pos, Vector3(0.19, 0.48 + float(branch % 2) * 0.18, 0.19), branch_material)
			bloom.rotation.z = deg_to_rad(float(branch - 2) * 15.0)
		for fan in range(2):
			var fan_leaf := _scenic_sphere("CoralFan_%02d_%02d" % [coral_index, fan], origin + Vector3(-0.48 + float(fan) * 0.96, 0.36, 0.22), Vector3(0.32, 0.48, 0.12), branch_material)
			fan_leaf.rotation.z = deg_to_rad(-24.0 if fan == 0 else 24.0)
	for bubble_index in range(18):
		var bx := -2.0 + float(bubble_index) * 1.35
		var bz := -9.0 if bubble_index % 2 == 0 else 9.0
		_scenic_sphere("PearlBubble_%02d" % bubble_index, Vector3(bx, 2.2 + float(bubble_index % 4) * 0.62, bz), Vector3(0.16, 0.16, 0.16), pearl)
	# Layered temple skyline fills the upper distance behind the action plane.
	for tower_index in range(5):
		var tower_x := 8.0 + float(tower_index) * 4.4
		var tower_z := -15.0 if tower_index % 2 == 0 else 15.0
		_box(self, "DistantSanctumTower_%02d" % tower_index, Vector3(2.2, 7.0 + float(tower_index % 2) * 1.4, 2.2), Vector3(tower_x, 1.6, tower_z), stone_light)
		_box(self, "DistantSanctumCrown_%02d" % tower_index, Vector3(3.0, 0.72, 3.0), Vector3(tower_x, 5.5 + float(tower_index % 2) * 0.7, tower_z), stone)
		_box(self, "SanctumRune_%02d" % tower_index, Vector3(0.16, 2.0, 0.16), Vector3(tower_x, 2.0, tower_z - 1.16), glow)
	# Keep the sanctum towers as distant landmarks. A cross-route glowing bridge
	# previously crossed the finish camera and obscured the hero for the final beats.


func _scenic_sphere(label: String, position: Vector3, scale_value: Vector3, material: Material) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = label
	var mesh := SphereMesh.new()
	mesh.radial_segments = 14
	mesh.rings = 7
	instance.mesh = mesh
	instance.position = position
	instance.scale = scale_value
	instance.material_override = material
	add_child(instance)
	return instance


func _build_scenic_environment() -> void:
	# Bright, playful block-world obby scenery: green grass islands, chunky
	# trees, floating clouds and colorful landmark blocks. All geometry is original.
	var island_top := _mat(Color(0.22, 0.78, 0.24))
	var island_rock := _mat(Color(0.34, 0.24, 0.17))
	var island_glow := _mat(Color(0.06, 0.82, 1.0), true)
	var tree_trunk := _mat(Color(0.48, 0.27, 0.12))
	var tree_leaf := _mat(Color(0.12, 0.66, 0.20))
	var accent_mats: Array[Material] = [
		_mat(Color(1.0, 0.25, 0.22)), _mat(Color(1.0, 0.78, 0.12)),
		_mat(Color(0.12, 0.55, 1.0)), _mat(Color(0.66, 0.30, 0.95))
	]
	var cloud_material := StandardMaterial3D.new()
	cloud_material.albedo_color = Color(0.98, 0.99, 1.0, 0.92)
	cloud_material.roughness = 1.0
	cloud_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	cloud_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	# Larger grassy floating platforms frame the route like a colorful obby map.
	var island_positions := [
		Vector3(-5.0, 2.4, -8.0), Vector3(1.5, 3.0, 9.0),
		Vector3(8.0, 2.7, -9.0), Vector3(14.5, 3.2, 9.5),
		Vector3(22.0, 2.5, -8.0), Vector3(26.0, 3.1, 10.0)
	]
	for index in range(island_positions.size()):
		var point: Vector3 = island_positions[index]
		_scenic_sphere("FloatingIslandRock_%02d" % index, point + Vector3(0.0, -0.55, 0.0), Vector3(3.8, 1.25, 3.0), island_rock)
		_scenic_sphere("FloatingIslandGrass_%02d" % index, point, Vector3(3.9, 0.52, 3.1), island_top)
		if index % 2 == 0:
			var trunk_base := point + Vector3(-1.0, 0.95, 0.0)
			_box(self, "BlockTreeTrunk_%02d" % index, Vector3(0.42, 1.25, 0.42), trunk_base, tree_trunk)
			_box(self, "BlockTreeLeaves_%02d" % index, Vector3(1.35, 1.25, 1.25), trunk_base + Vector3(0.0, 1.0, 0.0), tree_leaf)
		# Floating colored blocks act as distant game-map landmarks.
		_box(self, "FloatingColorBlock_%02d" % index, Vector3(0.8, 0.8, 0.8), point + Vector3(1.7, 1.0, 0.7), accent_mats[index % accent_mats.size()])

	# Puffy white cloud clusters against a clear blue daytime sky.
	var cloud_centers := [
		Vector3(-3.0, 7.0, -6.0), Vector3(5.0, 8.0, 8.0),
		Vector3(13.0, 7.5, -7.0), Vector3(21.0, 8.5, 8.0),
		Vector3(28.0, 7.0, -5.0)
	]
	for index in range(cloud_centers.size()):
		var center: Vector3 = cloud_centers[index]
		_scenic_sphere("Cloud_%02d_A" % index, center, Vector3(2.3, 0.72, 1.1), cloud_material)
		_scenic_sphere("Cloud_%02d_B" % index, center + Vector3(1.35, 0.12, 0.0), Vector3(1.55, 0.82, 0.95), cloud_material)
		_scenic_sphere("Cloud_%02d_C" % index, center + Vector3(-1.25, -0.08, 0.1), Vector3(1.35, 0.62, 0.85), cloud_material)

	# Foreground side-islands create the familiar bright obby world around the route.
	# Keep the lava as a narrow hazard channel rather than the dominant landscape.
	var side_grass := _mat(Color(0.24, 0.82, 0.22))
	var side_soil := _mat(Color(0.42, 0.28, 0.17))
	var side_stone := _mat(Color(0.58, 0.60, 0.66))
	for island_index in range(6):
		var island_x := float(island_index) * 4.2
		for side in [-1.0, 1.0]:
			var island_z: float = side * 5.1
			var island_center := Vector3(island_x, -0.78, island_z)
			_box(self, "SideIslandSoil_%02d_%s" % [island_index, str(side)], Vector3(4.5, 0.72, 3.45), island_center + Vector3(0.0, -0.45, 0.0), side_soil)
			_box(self, "SideIslandGrass_%02d_%s" % [island_index, str(side)], Vector3(4.65, 0.24, 3.6), island_center, side_grass)
			_box(self, "SideIslandStone_%02d_%s" % [island_index, str(side)], Vector3(3.9, 0.22, 3.0), island_center + Vector3(0.0, -0.84, 0.0), side_stone)
			if island_index % 2 == 0:
				var tree_x: float = island_x + (0.85 if side > 0.0 else -0.85)
				var tree_z := island_z
				_box(self, "SideBlockTreeTrunk_%02d_%s" % [island_index, str(side)], Vector3(0.38, 1.25, 0.38), Vector3(tree_x, 0.05, tree_z), tree_trunk)
				_box(self, "SideBlockTreeCanopy_%02d_%s" % [island_index, str(side)], Vector3(1.35, 1.2, 1.25), Vector3(tree_x, 0.95, tree_z), tree_leaf)

	# Bright checkpoint pylons and floating studs make the course read as a game.
	for index in range(1, route.size() - 1):
		var point: Vector3 = route[index]
		var accent: Material = accent_mats[index % accent_mats.size()]
		_box(self, "CheckpointPylon_%02d" % index, Vector3(0.16, 0.9, 0.16), point + Vector3(0.0, 0.72, 1.28), accent)
		_box(self, "PlatformStud_%02d" % index, Vector3(0.28, 0.10, 0.28), point + Vector3(0.0, 0.03, 0.0), accent)


func _build_obstacle_bridge(platform_mats: Array[Material]) -> void:
	# A distinct, readable bridge section connects the middle obby platforms.
	# Keep it below the hero route so it enriches the environment without
	# changing the approved character, route timing, or jump trajectory.
	var bridge_start: Vector3 = route[3]
	var bridge_end: Vector3 = route[5]
	var span := bridge_end.x - bridge_start.x
	var plank_count := 14
	var bridge_top := 0.04
	for index in range(plank_count):
		var t := float(index) / float(plank_count - 1)
		var plank_x := lerpf(bridge_start.x + 0.65, bridge_end.x - 0.65, t)
		var plank_z := lerpf(bridge_start.z, bridge_end.z, t)
		var plank_mat: Material = platform_mats[index % platform_mats.size()]
		_box(self, "BridgeDeckPlank_%02d" % index, Vector3(span / float(plank_count) * 0.88, 0.16, 2.25), Vector3(plank_x, bridge_top, plank_z), plank_mat)
	var rail_mat := _mat(Color(0.08, 0.78, 1.0), true)
	var rail_center_x := (bridge_start.x + bridge_end.x) * 0.5
	var rail_center_z := (bridge_start.z + bridge_end.z) * 0.5
	var rail_length := span + 0.25
	for side in [-1.0, 1.0]:
		var rail := _box(self, "BridgeSideRail_%s" % str(side), Vector3(rail_length, 0.13, 0.13), Vector3(rail_center_x, 0.62, rail_center_z + side * 1.12), rail_mat)
		var support_count := 5
		for support_index in range(support_count):
			var support_t := float(support_index) / float(support_count - 1)
			var support_x := lerpf(bridge_start.x, bridge_end.x, support_t)
			_box(self, "BridgeRailSupport_%s_%02d" % [str(side), support_index], Vector3(0.12, 0.60, 0.12), Vector3(support_x, 0.31, rail_center_z + side * 1.12), rail_mat)


func _load_world_profile() -> void:
	var path := "res://episode_world_profile.json"
	if not FileAccess.file_exists(path):
		if not FileAccess.file_exists("res://episode_hero_profile.json"):
			world_profile = {"theme": "lava_obby", "profile_id": "standalone_smoke_test"}
			return
		push_error("Episode world profile missing: " + path)
		return
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (parsed is Dictionary):
		push_error("Episode world profile is invalid.")
		return
	if not str(parsed.get("profile_id", "")).begins_with("episode_world_") or bool(parsed.get("reuse_previous_course", true)):
		push_error("Episode world identity invalid or course reuse forbidden.")
		return
	if str(parsed.get("theme", "")) not in ["underwater_temple", "lava_obby", "sky_fortress", "seven_doors"]:
		push_error("Unsupported world theme.")
		return
	world_profile = parsed


func _load_hero_profile() -> void:
	# Production episodes load their generated profile. The checked-in base profile
	# remains a safe fallback for standalone editor/smoke-test runs only.
	var profile_path := "res://episode_hero_profile.json"
	var production_profile := FileAccess.file_exists(profile_path)
	if not production_profile:
		profile_path = "res://hero_profile.json"
	if not FileAccess.file_exists(profile_path):
		push_error("Required hero profile missing: " + profile_path)
		return
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(profile_path))
	var valid_profile := parsed is Dictionary
	if production_profile:
		valid_profile = valid_profile and str(parsed.get("profile_id", "")).begins_with("episode_hero_")
	else:
		valid_profile = valid_profile and str(parsed.get("profile_id", "")) == "roblox_challenge_ph_hero"
	if valid_profile:
		var identity: Dictionary = parsed.get("identity", {})
		var colors: Dictionary = parsed.get("colors", {})
		var required_identity := ["face", "hair", "outfit"]
		var required_colors := ["shirt", "skin", "pants", "hair", "face_details", "cyan_accent"]
		for key in required_identity:
			if not identity.has(key):
				push_error("Approved hero profile is missing identity field: " + key)
				return
		for key in required_colors:
			if not colors.has(key):
				push_error("Approved hero profile is missing color field: " + key)
				return
		hero_profile = parsed
		var instance_path := "res://hero_instance.json"
		var instance_data: Variant
		if not FileAccess.file_exists(instance_path) and not production_profile:
			instance_data = {"instance_id": "editor_smoke_test", "episode_id": "EDITOR", "profile_id": str(parsed.get("profile_id", "")), "generation": "standalone_smoke_test", "reuse_previous_render": false}
		elif not FileAccess.file_exists(instance_path):
			push_error("Episode-specific hero instance missing: " + instance_path)
			return
		else:
			instance_data = JSON.parse_string(FileAccess.get_file_as_string(instance_path))
		if not (instance_data is Dictionary):
			push_error("Episode-specific hero instance is invalid JSON.")
			return
		if str(instance_data.get("profile_id", "")) != str(parsed.get("profile_id", "")):
			push_error("Episode-specific hero instance/profile mismatch.")
			return
		var expected_generation := "fresh_episode_specific_procedural_3d_design" if production_profile else "standalone_smoke_test"
		if str(instance_data.get("generation", "")) != expected_generation:
			push_error("Hero instance generation policy is invalid.")
			return
		if bool(instance_data.get("reuse_previous_render", true)):
			push_error("Previous rendered hero reuse is forbidden.")
			return
		hero_instance = instance_data
	else:
		push_error("Hero profile is invalid or has an unexpected profile_id.")

func _hero_color(key: String, fallback: Color) -> Color:
	var colors = hero_profile.get("colors", {})
	if colors is Dictionary and colors.has(key):
		var values = colors[key]
		if values is Array and values.size() == 3:
			return Color(float(values[0]), float(values[1]), float(values[2]))
	return fallback

func _hero_size(key: String, fallback: Vector3) -> Vector3:
	var sizes = hero_profile.get("dimensions", {})
	if sizes is Dictionary and sizes.has(key):
		var values = sizes[key]
		if values is Array and values.size() == 3:
			return Vector3(float(values[0]), float(values[1]), float(values[2]))
	return fallback

func _build_character() -> void:
	hero = Node3D.new()
	hero.name = "OriginalBlockyHero_" + str(hero_instance.get("instance_id", "missing_instance"))
	hero.set_meta("episode_id", str(hero_instance.get("episode_id", "")))
	hero.set_meta("hero_instance_id", str(hero_instance.get("instance_id", "")))
	add_child(hero)
	rig = _pivot(hero, "RigRoot", Vector3.ZERO)

	var shirt := _mat(_hero_color("shirt", Color(0.055, 0.30, 0.92)))
	var skin := _skin_material(_hero_color("skin", Color(0.94, 0.66, 0.43)))
	var shorts := _mat(_hero_color("pants", Color(0.075, 0.09, 0.15)))
	var leg_skin := _skin_material(_hero_color("skin", Color(0.94, 0.66, 0.43)))
	var shoe_upper := _mat(Color(0.035, 0.075, 0.19))
	var shoe_sole := _mat(_hero_color("cyan_accent", Color(0.08, 0.92, 1.0)), true)
	var hair := _mat(_hero_color("hair", Color(0.035, 0.045, 0.075)))
	var eye := _mat(_hero_color("face_details", Color(0.025, 0.03, 0.045)))
	var design: Dictionary = hero_profile.get("design", {})

	torso = _pivot(rig, "TorsoPivot", Vector3(0.0, 1.25, 0.0))
	_box(torso, "Torso", _hero_size("torso", Vector3(0.82, 0.88, 0.42)), Vector3.ZERO, shirt)
	# Signature cyan chest panel and shoulder piping make the hero recognizable
	# at phone size while keeping the block-avatar silhouette original.
	var cyan := _mat(_hero_color("cyan_accent", Color(0.08, 0.92, 1.0)), true)
	var trim := _mat(_hero_color("shoulder_trim", Color(0.16, 0.72, 1.0)))
	_box(torso, "ChestBadge", Vector3(0.76, 0.42, 0.035), Vector3(0.0, 0.12, -0.225), cyan)
	var channel_logo := Label3D.new()
	channel_logo.name = "ChannelLogo_RCPH"
	# Clothing carries the compact RCPH mark; the full channel name stays
	# in the opening HUD so it never crowds or wraps across the chest.
	channel_logo.text = "RCPH"
	# Increase the physical text size and contrast so the channel mark
	# survives portrait-video scaling and remains readable on a phone.
	channel_logo.font_size = 72
	channel_logo.pixel_size = 0.0040
	channel_logo.modulate = Color(0.99, 1.0, 1.0)
	channel_logo.outline_size = 7
	channel_logo.outline_modulate = Color(0.015, 0.035, 0.11)
	# Keep the compact channel mark in front of episode-specific vest/harness layers too.
	# The front-facing -Z offset prevents the RCPH mark from disappearing behind a themed outfit.
	channel_logo.position = Vector3(0.0, 0.12, -0.365)
	# Label3D's default text-facing direction is reversed for this chest surface.
	# Rotate the label so the channel name reads correctly from the camera side.
	channel_logo.rotation.y = PI
	channel_logo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	channel_logo.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	torso.add_child(channel_logo)
	_box(torso, "LeftShoulderTrim", Vector3(0.30, 0.10, 0.34), Vector3(-0.48, 0.34, 0.0), trim)
	_box(torso, "RightShoulderTrim", Vector3(0.30, 0.10, 0.34), Vector3(0.48, 0.34, 0.0), trim)

	head = _pivot(torso, "HeadPivot", Vector3(0.0, 0.46, 0.0))
	# Slightly rounded original game-avatar head: keeps the same head scale and
	# silhouette, but softens the hard square corners without copying Roblox assets.
	var rounded_head := MeshInstance3D.new()
	rounded_head.name = "Head"
	var head_mesh := SphereMesh.new()
	head_mesh.radius = 0.5
	head_mesh.height = 1.0
	head_mesh.radial_segments = 24
	head_mesh.rings = 16
	rounded_head.mesh = head_mesh
	rounded_head.scale = _hero_size("head", Vector3(0.64, 0.62, 0.58))
	rounded_head.position = Vector3(0.0, 0.32, 0.0)
	rounded_head.material_override = skin
	head.add_child(rounded_head)

	# Large phone-readable eyes, pupils, brows, a projecting nose and a friendly smile.
	var eye_white := _mat(Color(0.99, 0.99, 1.0))
	var eye_dark := _mat(Color(0.025, 0.035, 0.075))
	var face_warm := _mat(_hero_color("skin", Color(0.94, 0.66, 0.43)))
	for side in [-1.0, 1.0]:
		var eye_x: float = side * 0.17
		_joint_sphere(head, "LargeEyeWhite_%s" % ("L" if side < 0.0 else "R"), Vector3(eye_x, 0.36, -0.285), 0.105, eye_white)
		_joint_sphere(head, "LargeEyePupil_%s" % ("L" if side < 0.0 else "R"), Vector3(eye_x, 0.355, -0.375), 0.060, eye_dark)
		_box(head, "ExpressiveEyebrow_%s" % ("L" if side < 0.0 else "R"), Vector3(0.18, 0.045, 0.045), Vector3(eye_x, 0.505, -0.292), eye_dark)
	_joint_sphere(head, "VisibleNose", Vector3(0.0, 0.205, -0.355), 0.065, face_warm)
	_box(head, "FriendlySmile", Vector3(0.22, 0.055, 0.035), Vector3(0.0, 0.075, -0.33), eye_dark)
	_box(head, "SmileTeeth", Vector3(0.13, 0.025, 0.018), Vector3(0.0, 0.088, -0.353), eye_white)
	_box(head, "HairCap", Vector3(0.67, 0.16, 0.61), Vector3(0.0, 0.64, 0.0), hair)
	_box(head, "HairSideLeft", Vector3(0.12, 0.30, 0.60), Vector3(-0.29, 0.48, 0.0), hair)
	_box(head, "HairSideRight", Vector3(0.12, 0.30, 0.60), Vector3(0.29, 0.48, 0.0), hair)
	# Approved dark backward cap, refined to a softer rounded baseball-cap shape.
	# Keep the crown matte navy and the curved brim behind the head (+Z),	# opposite the face/camera (-Z); preserve the established cap placement.
	var cap_mat := _mat(Color(0.018, 0.025, 0.055))
	var cap_crown := MeshInstance3D.new()
	cap_crown.name = "BackwardCapCrown"
	var cap_crown_mesh := SphereMesh.new()
	cap_crown_mesh.radius = 0.5
	cap_crown_mesh.height = 1.0
	cap_crown_mesh.radial_segments = 24
	cap_crown_mesh.rings = 12
	cap_crown.mesh = cap_crown_mesh
	cap_crown.scale = Vector3(0.70, 0.205, 0.64)
	cap_crown.position = Vector3(0.0, 0.755, 0.015)
	cap_crown.material_override = cap_mat
	head.add_child(cap_crown)
	var cap_brim := MeshInstance3D.new()
	cap_brim.name = "BackwardCapBrim"
	var cap_brim_mesh := SphereMesh.new()
	cap_brim_mesh.radius = 0.5
	cap_brim_mesh.height = 1.0
	cap_brim_mesh.radial_segments = 24
	cap_brim_mesh.rings = 12
	cap_brim.mesh = cap_brim_mesh
	cap_brim.scale = Vector3(0.78, 0.055, 0.34)
	cap_brim.position = Vector3(0.0, 0.685, 0.285)
	cap_brim.material_override = cap_mat
	head.add_child(cap_brim)
	# Episode-scoped headwear and hair silhouettes; never rely on recolor alone.
	var headwear := str(design.get("headwear", "none"))
	if headwear == "none" or headwear == "headband" or headwear == "diving_helmet":
		cap_crown.visible = false
		cap_brim.visible = false
	if headwear == "diving_helmet":
		var glass := StandardMaterial3D.new()
		glass.albedo_color = Color(0.28, 0.88, 0.96, 0.20)
		glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		glass.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var helmet := MeshInstance3D.new()
		helmet.name = "OriginalDivingHelmetGlass"
		var helmet_mesh := SphereMesh.new()
		helmet_mesh.radius = 0.5
		helmet_mesh.height = 1.0
		helmet.mesh = helmet_mesh
		helmet.scale = Vector3(0.88, 0.88, 0.82)
		helmet.position = Vector3(0.0, 0.36, 0.0)
		helmet.material_override = glass
		head.add_child(helmet)
		var gold := _mat(Color(1.0, 0.62, 0.12), true)
		_box(head, "HelmetGoldLowerRim", Vector3(0.86, 0.09, 0.82), Vector3(0.0, 0.02, 0.0), gold)
		_box(head, "HelmetSideFittingLeft", Vector3(0.18, 0.30, 0.22), Vector3(-0.48, 0.28, 0.0), gold)
		_box(head, "HelmetSideFittingRight", Vector3(0.18, 0.30, 0.22), Vector3(0.48, 0.28, 0.0), gold)
	elif headwear == "headband":
		_box(head, "EpisodeHeadband", Vector3(0.72, 0.075, 0.62), Vector3(0.0, 0.57, 0.0), cyan)
	elif headwear == "visor":
		cap_crown.visible = false
		cap_brim.visible = true
		cap_brim.position = Vector3(0.0, 0.59, -0.30)
		cap_brim.scale = Vector3(0.82, 0.065, 0.38)
	elif headwear == "crown_band":
		cap_crown.visible = false
		cap_brim.visible = false
		_box(head, "EpisodeCrownBand", Vector3(0.72, 0.10, 0.62), Vector3(0.0, 0.69, 0.0), cyan)
	elif headwear == "goggles":
		cap_crown.visible = false
		cap_brim.visible = false
		_box(head, "GoggleFrame", Vector3(0.48, 0.13, 0.045), Vector3(0.0, 0.36, -0.32), cyan)
	var hair_style := str(design.get("hair_style", "short_spiky"))
	match hair_style:
		"short_spiky":
			for spike in range(3):
				_box(head, "HairSpike_%d" % spike, Vector3(0.16, 0.28, 0.20), Vector3((float(spike) - 1.0) * 0.19, 0.78, 0.0), hair)
		"side_swept":
			_box(head, "SweptHair", Vector3(0.74, 0.20, 0.42), Vector3(0.10, 0.68, -0.06), hair)
		"curly_top":
			for curl in range(5):
				_joint_sphere(head, "Curl_%d" % curl, Vector3((float(curl) - 2.0) * 0.14, 0.72 + (0.04 if curl % 2 == 0 else 0.0), -0.02), 0.13, hair)
		"tall_quiff":
			_box(head, "TallQuiff", Vector3(0.36, 0.42, 0.34), Vector3(-0.12, 0.82, 0.02), hair)
		"swept_back":
			_box(head, "SweptBackHair", Vector3(0.72, 0.24, 0.50), Vector3(0.0, 0.68, 0.12), hair)
	# Outfit silhouette cues add real geometry while keeping the channel chest mark.
	var outfit_shape := str(design.get("outfit_silhouette", "sport_jacket"))
	if outfit_shape in ["sport_jacket", "hoodie", "padded_vest"]:
		_box(torso, "EpisodeOuterLayerLeft", Vector3(0.13, 0.70, 0.45), Vector3(-0.34, -0.02, 0.0), trim)
		_box(torso, "EpisodeOuterLayerRight", Vector3(0.13, 0.70, 0.45), Vector3(0.34, -0.02, 0.0), trim)
	if outfit_shape == "hoodie":
		_box(torso, "HoodSilhouette", Vector3(0.62, 0.26, 0.22), Vector3(0.0, 0.46, 0.20), hair)
	elif outfit_shape == "padded_vest":
		_box(torso, "VestFrontPanel", Vector3(0.56, 0.56, 0.06), Vector3(0.0, 0.02, -0.25), cyan)
	elif outfit_shape == "utility_vest":
		var expedition_orange := _mat(Color(1.0, 0.38, 0.08))
		_box(torso, "ExplorerVestFront", Vector3(0.60, 0.62, 0.08), Vector3(0.0, 0.0, -0.26), expedition_orange)
		_box(torso, "ExplorerHarnessLeft", Vector3(0.12, 0.72, 0.48), Vector3(-0.30, 0.0, 0.0), expedition_orange)
		_box(torso, "ExplorerHarnessRight", Vector3(0.12, 0.72, 0.48), Vector3(0.30, 0.0, 0.0), expedition_orange)
		_box(torso, "OxygenPack", Vector3(0.58, 0.62, 0.22), Vector3(0.0, 0.0, 0.30), trim)
	if headwear == "diving_helmet":
		# Add a recognizable expedition harness, air tanks, regulator hose and gauge.
		var tank_mat := _mat(Color(0.96, 0.48, 0.12), true)
		var hose_mat := _mat(Color(0.08, 0.90, 0.92), true)
		_box(torso, "DiveTankLeft", Vector3(0.22, 0.72, 0.24), Vector3(-0.22, 0.02, 0.34), tank_mat)
		_box(torso, "DiveTankRight", Vector3(0.22, 0.72, 0.24), Vector3(0.22, 0.02, 0.34), tank_mat)
		_box(torso, "DiveTankTopLeft", Vector3(0.25, 0.10, 0.26), Vector3(-0.22, 0.40, 0.34), cyan)
		_box(torso, "DiveTankTopRight", Vector3(0.25, 0.10, 0.26), Vector3(0.22, 0.40, 0.34), cyan)
		_box(torso, "DiveHarnessLeft", Vector3(0.12, 0.82, 0.48), Vector3(-0.34, 0.02, 0.02), trim)
		_box(torso, "DiveHarnessRight", Vector3(0.12, 0.82, 0.48), Vector3(0.34, 0.02, 0.02), trim)
		_box(torso, "DiveChestBuckle", Vector3(0.22, 0.18, 0.08), Vector3(0.0, -0.24, -0.27), tank_mat)
		_joint_sphere(torso, "DivePressureGauge", Vector3(0.30, 0.22, -0.30), 0.12, cyan)
		_box(torso, "DiveRegulatorHose", Vector3(0.07, 0.58, 0.07), Vector3(-0.42, 0.22, -0.24), hose_mat)
		_box(torso, "DiveWaistUtilityBelt", Vector3(0.86, 0.12, 0.48), Vector3(0.0, -0.42, 0.0), tank_mat)

	# Episode-specific silhouette accessory: this changes the actual 3D outline, not only its palette.
	var accessory_set := str(design.get("accessory_set", "crystal_backpack"))
	if accessory_set == "crystal_backpack":
		var pack_mat := _mat(Color(0.12, 0.20, 0.42), true)
		_box(torso, "EpisodeCrystalPack", Vector3(0.48, 0.56, 0.24), Vector3(0.0, 0.06, 0.34), pack_mat)
		_joint_sphere(torso, "PackCrystal", Vector3(0.0, 0.18, 0.49), 0.15, cyan)
	elif accessory_set == "short_cape":
		var cape_mat := _mat(Color(0.30, 0.12, 0.62))
		_box(torso, "EpisodeShortCape", Vector3(0.72, 0.66, 0.10), Vector3(0.0, -0.04, 0.31), cape_mat)
	elif accessory_set == "shoulder_bot":
		var bot_mat := _mat(Color(0.78, 0.88, 0.96), true)
		_joint_sphere(torso, "EpisodeShoulderBot", Vector3(-0.48, 0.48, 0.05), 0.20, bot_mat)
		_joint_sphere(torso, "EpisodeShoulderBotEye", Vector3(-0.48, 0.49, -0.12), 0.055, cyan)
	elif accessory_set == "tool_belt":
		var belt_mat := _mat(Color(0.95, 0.48, 0.12))
		_box(torso, "EpisodeToolBelt", Vector3(0.92, 0.16, 0.50), Vector3(0.0, -0.42, 0.0), belt_mat)
		_box(torso, "EpisodeToolPouch", Vector3(0.22, 0.26, 0.20), Vector3(0.34, -0.34, -0.29), cyan)


	# Complete articulated head-to-toe body: arms, hands, legs and shoes.
	left_shoulder = _pivot(torso, "LeftShoulderPivot", Vector3(-0.52, 0.27, 0.0))
	_box(left_shoulder, "LeftUpperArm", Vector3(0.25, 0.43, 0.30), Vector3(0.0, -0.22, 0.0), shirt)
	left_elbow = _pivot(left_shoulder, "LeftElbowPivot", Vector3(0.0, -0.43, 0.0))
	_box(left_elbow, "LeftForearm", Vector3(0.23, 0.37, 0.27), Vector3(0.0, -0.19, 0.0), skin)
	_build_block_hand(left_elbow, "LeftHand", skin, -1.0)
	right_shoulder = _pivot(torso, "RightShoulderPivot", Vector3(0.52, 0.27, 0.0))
	_box(right_shoulder, "RightUpperArm", Vector3(0.25, 0.43, 0.30), Vector3(0.0, -0.22, 0.0), shirt)
	right_elbow = _pivot(right_shoulder, "RightElbowPivot", Vector3(0.0, -0.43, 0.0))
	_box(right_elbow, "RightForearm", Vector3(0.23, 0.37, 0.27), Vector3(0.0, -0.19, 0.0), skin)
	_build_block_hand(right_elbow, "RightHand", skin, 1.0)
	left_hip = _pivot(rig, "LeftHipPivot", Vector3(-0.22, 0.82, 0.0))
	_box(left_hip, "LeftShortsLeg", Vector3(0.31, 0.34, 0.34), Vector3(0.0, -0.17, 0.0), shorts)
	left_knee = _pivot(left_hip, "LeftKneePivot", Vector3(0.0, -0.34, 0.0))
	_box(left_knee, "LeftLowerLeg", Vector3(0.27, 0.43, 0.29), Vector3(0.0, -0.215, 0.0), leg_skin)
	_box(left_knee, "LeftShoeUpper", Vector3(0.34, 0.19, 0.48), Vector3(0.0, -0.47, -0.075), shoe_upper)
	_box(left_knee, "LeftShoeSole", Vector3(0.36, 0.075, 0.50), Vector3(0.0, -0.585, -0.075), shoe_sole)
	right_hip = _pivot(rig, "RightHipPivot", Vector3(0.22, 0.82, 0.0))
	_box(right_hip, "RightShortsLeg", Vector3(0.31, 0.34, 0.34), Vector3(0.0, -0.17, 0.0), shorts)
	right_knee = _pivot(right_hip, "RightKneePivot", Vector3(0.0, -0.34, 0.0))
	_box(right_knee, "RightLowerLeg", Vector3(0.27, 0.43, 0.29), Vector3(0.0, -0.215, 0.0), leg_skin)
	_box(right_knee, "RightShoeUpper", Vector3(0.34, 0.19, 0.48), Vector3(0.0, -0.47, -0.075), shoe_upper)
	_box(right_knee, "RightShoeSole", Vector3(0.36, 0.075, 0.50), Vector3(0.0, -0.585, -0.075), shoe_sole)
