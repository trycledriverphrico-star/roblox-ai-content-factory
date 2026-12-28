extends Node3D

# ROBLOX CHALLENGE PH — automatic 3D obby preview.
# Scripted cinematic movement; this is a visual prototype, not a physics game.
var hero: Node3D
var left_arm: Node3D
var right_arm: Node3D
var left_leg: Node3D
var right_leg: Node3D
var follow_camera: Camera3D
var elapsed := 0.0
var segment_duration := 1.65
var jump_height := 1.65
var route_points: Array[Vector3] = [
	Vector3(0.0, 1.20, 0.0),
	Vector3(3.0, 1.55, -2.0),
	Vector3(6.0, 1.90, -4.0),
	Vector3(9.0, 2.25, -2.0),
	Vector3(12.0, 1.90, 0.0),
	Vector3(15.0, 1.55, -2.0),
	Vector3(18.0, 1.55, -4.0)
]

func _ready() -> void:
	_build_world()
	_build_hero()
	_setup_camera_and_light()

func _process(delta: float) -> void:
	if not hero:
		return
	elapsed += delta
	var total_duration := segment_duration * float(route_points.size() - 1)
	var moving := elapsed < total_duration
	var direction := Vector3.ZERO
	var jump_progress := 0.0

	if moving:
		var segment := mini(int(elapsed / segment_duration), route_points.size() - 2)
		var progress := clampf(fposmod(elapsed, segment_duration) / segment_duration, 0.0, 1.0)
		var from_point: Vector3 = route_points[segment]
		var to_point: Vector3 = route_points[segment + 1]
		direction = to_point - from_point
		jump_progress = progress
		hero.position = from_point.lerp(to_point, progress)
		# A high, visible arc on every gap makes each jump easy to see.
		hero.position.y += sin(progress * PI) * jump_height
	else:
		hero.position = route_points[route_points.size() - 1]

	if moving and Vector2(direction.x, direction.z).length() > 0.01:
		hero.rotation.y = atan2(-direction.x, -direction.z)

	var swing := sin(elapsed * 11.0) * 0.72 if moving else 0.0
	left_arm.rotation.x = swing
	right_arm.rotation.x = -swing
	left_leg.rotation.x = -swing
	right_leg.rotation.x = swing
	hero.rotation.z = sin(elapsed * 11.0) * 0.035 if moving else 0.0

	if follow_camera:
		var camera_offset := Vector3(-8.0, 5.8, 9.0)
		var target_camera_position := hero.position + camera_offset
		follow_camera.position = follow_camera.position.lerp(target_camera_position, minf(delta * 3.2, 1.0))
		follow_camera.look_at(hero.position + Vector3(0.0, 0.7, 0.0), Vector3.UP)

func _make_material(color: Color, glow: bool = false) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.72
	if glow:
		mat.emission_enabled = true
		mat.emission = color
		mat.emission_energy_multiplier = 1.1
	return mat

func _add_box(parent: Node3D, node_name: String, size: Vector3, pos: Vector3, color: Color, glow: bool = false) -> MeshInstance3D:
	var mesh_node := MeshInstance3D.new()
	mesh_node.name = node_name
	var box := BoxMesh.new()
	box.size = size
	mesh_node.mesh = box
	mesh_node.position = pos
	mesh_node.material_override = _make_material(color, glow)
	parent.add_child(mesh_node)
	return mesh_node

func _build_world() -> void:
	# Deep lava floor beneath the full course.
	_add_box(self, "LavaPit", Vector3(30.0, 0.25, 16.0), Vector3(9.0, -1.35, -2.0), Color(1.0, 0.10, 0.015), true)
	_add_box(self, "StartPlatform", Vector3(5.0, 0.35, 5.0), Vector3(0.0, -0.175, 0.0), Color(0.10, 0.16, 0.25))

	var platform_colors: Array[Color] = [
		Color(0.05, 0.72, 0.98),
		Color(0.48, 0.24, 0.96),
		Color(1.0, 0.12, 0.08),
		Color(0.05, 0.72, 0.98),
		Color(0.48, 0.24, 0.96),
		Color(0.08, 0.88, 0.48)
	]
	for i in range(1, route_points.size()):
		var p: Vector3 = route_points[i]
		var platform_top := p.y - 1.23
		var platform_center := Vector3(p.x, platform_top - 0.175, p.z)
		_add_box(self, "JumpPlatform" + str(i), Vector3(2.5, 0.35, 2.5), platform_center, platform_colors[i - 1], i == 3)

	# Bright finish platform and simple finish gate.
	var finish := route_points[route_points.size() - 1]
	_add_box(self, "FinishDeck", Vector3(4.0, 0.4, 4.0), Vector3(finish.x, finish.y - 1.43, finish.z), Color(0.95, 0.72, 0.08), true)
	_add_box(self, "FinishPostLeft", Vector3(0.25, 3.0, 0.25), Vector3(finish.x - 1.35, finish.y + 0.25, finish.z), Color(0.05, 0.85, 0.95), true)
	_add_box(self, "FinishPostRight", Vector3(0.25, 3.0, 0.25), Vector3(finish.x + 1.35, finish.y + 0.25, finish.z), Color(0.05, 0.85, 0.95), true)
	_add_box(self, "FinishTop", Vector3(2.95, 0.25, 0.25), Vector3(finish.x, finish.y + 1.75, finish.z), Color(0.05, 0.85, 0.95), true)

func _build_hero() -> void:
	hero = Node3D.new()
	hero.name = "BlockyHero"
	hero.position = route_points[0]
	add_child(hero)

	var blue := Color(0.08, 0.42, 0.98)
	var skin := Color(1.0, 0.72, 0.48)
	var dark := Color(0.06, 0.08, 0.14)
	var white := Color(0.96, 0.98, 1.0)

	left_leg = Node3D.new()
	left_leg.position = Vector3(-0.23, -0.45, 0)
	hero.add_child(left_leg)
	_add_box(left_leg, "LeftLeg", Vector3(0.32, 0.78, 0.36), Vector3(0, -0.39, 0), dark)

	right_leg = Node3D.new()
	right_leg.position = Vector3(0.23, -0.45, 0)
	hero.add_child(right_leg)
	_add_box(right_leg, "RightLeg", Vector3(0.32, 0.78, 0.36), Vector3(0, -0.39, 0), dark)

	_add_box(hero, "Torso", Vector3(0.9, 0.95, 0.42), Vector3(0, 0.15, 0), blue)
	_add_box(hero, "Head", Vector3(0.68, 0.68, 0.62), Vector3(0, 0.98, 0), skin)
	_add_box(hero, "Hair", Vector3(0.72, 0.2, 0.66), Vector3(0, 1.34, 0), dark)
	_add_box(hero, "LeftEye", Vector3(0.07, 0.07, 0.025), Vector3(-0.16, 1.02, -0.318), white)
	_add_box(hero, "RightEye", Vector3(0.07, 0.07, 0.025), Vector3(0.16, 1.02, -0.318), white)
	_add_box(hero, "Smile", Vector3(0.18, 0.035, 0.025), Vector3(0, 0.83, -0.322), dark)

	left_arm = Node3D.new()
	left_arm.position = Vector3(-0.58, 0.48, 0)
	hero.add_child(left_arm)
	_add_box(left_arm, "LeftArm", Vector3(0.3, 0.82, 0.34), Vector3(0, -0.39, 0), skin)

	right_arm = Node3D.new()
	right_arm.position = Vector3(0.58, 0.48, 0)
	hero.add_child(right_arm)
	_add_box(right_arm, "RightArm", Vector3(0.3, 0.82, 0.34), Vector3(0, -0.39, 0), skin)

func _setup_camera_and_light() -> void:
	var world_env := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.42, 0.52, 0.72)
	environment.ambient_light_energy = 0.85
	world_env.environment = environment
	add_child(world_env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -32, 0)
	sun.light_energy = 1.5
	add_child(sun)

	follow_camera = Camera3D.new()
	follow_camera.name = "HeroCamera"
	follow_camera.position = hero.position + Vector3(-8.0, 5.8, 9.0)
	add_child(follow_camera)
	follow_camera.look_at(hero.position + Vector3(0.0, 0.7, 0.0), Vector3.UP)
	follow_camera.current = true
