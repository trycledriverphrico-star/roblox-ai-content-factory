extends Node3D

# ROBLOX CHALLENGE PH — first lightweight 3D hero prototype
# Attach this script to the root Node3D of an empty 3D scene.

var hero: Node3D
var left_arm: MeshInstance3D
var right_arm: MeshInstance3D
var left_leg: MeshInstance3D
var right_leg: MeshInstance3D
var elapsed := 0.0

func _ready() -> void:
	_build_world()
	_build_hero()
	_setup_camera_and_light()

func _process(delta: float) -> void:
	elapsed += delta
	if hero:
		hero.position.y = 1.15 + absf(sin(elapsed * 3.0)) * 0.12
		hero.rotation.y = sin(elapsed * 0.8) * 0.12
		var swing := sin(elapsed * 5.0) * 0.45
		left_arm.rotation.x = swing
		right_arm.rotation.x = -swing
		left_leg.rotation.x = -swing * 0.65
		right_leg.rotation.x = swing * 0.65

func _make_material(color: Color) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.82
	return mat

func _add_box(parent: Node3D, node_name: String, size: Vector3, pos: Vector3, color: Color) -> MeshInstance3D:
	var mesh_node := MeshInstance3D.new()
	mesh_node.name = node_name
	var box := BoxMesh.new()
	box.size = size
	mesh_node.mesh = box
	mesh_node.position = pos
	mesh_node.material_override = _make_material(color)
	parent.add_child(mesh_node)
	return mesh_node

func _build_world() -> void:
	# Broad starting platform
	_add_box(self, "StartPlatform", Vector3(8, 0.5, 8), Vector3(0, -0.3, 0), Color(0.10, 0.16, 0.25))
	# Floating obby platforms
	_add_box(self, "PlatformA", Vector3(2.5, 0.35, 2.5), Vector3(3.1, 0.35, -2.4), Color(0.05, 0.75, 0.95))
	_add_box(self, "PlatformB", Vector3(2.5, 0.35, 2.5), Vector3(5.8, 0.9, -4.4), Color(0.55, 0.25, 0.95))
	_add_box(self, "PlatformC", Vector3(2.5, 0.35, 2.5), Vector3(8.4, 1.45, -2.4), Color(0.05, 0.85, 0.55))
	# Decorative lava strip beside the course
	_add_box(self, "Lava", Vector3(13, 0.12, 1.5), Vector3(4.5, -0.02, 2.8), Color(1.0, 0.18, 0.025))

func _build_hero() -> void:
	hero = Node3D.new()
	hero.name = "BlockyHero"
	hero.position = Vector3(0, 1.15, 0)
	add_child(hero)

	var blue := Color(0.08, 0.42, 0.98)
	var skin := Color(1.0, 0.72, 0.48)
	var dark := Color(0.06, 0.08, 0.14)
	var white := Color(0.96, 0.98, 1.0)

	# Legs pivot from the hips so they can swing
	left_leg = Node3D.new()
	left_leg.position = Vector3(-0.23, -0.45, 0)
	hero.add_child(left_leg)
	_add_box(left_leg, "LeftLeg", Vector3(0.32, 0.78, 0.36), Vector3(0, -0.39, 0), dark)

	right_leg = Node3D.new()
	right_leg.position = Vector3(0.23, -0.45, 0)
	hero.add_child(right_leg)
	_add_box(right_leg, "RightLeg", Vector3(0.32, 0.78, 0.36), Vector3(0, -0.39, 0), dark)

	# Torso and head
	_add_box(hero, "Torso", Vector3(0.9, 0.95, 0.42), Vector3(0, 0.15, 0), blue)
	_add_box(hero, "Head", Vector3(0.68, 0.68, 0.62), Vector3(0, 0.98, 0), skin)
	_add_box(hero, "Hair", Vector3(0.72, 0.2, 0.66), Vector3(0, 1.34, 0), dark)
	# Simple face details on the front (-Z)
	_add_box(hero, "LeftEye", Vector3(0.07, 0.07, 0.025), Vector3(-0.16, 1.02, -0.318), white)
	_add_box(hero, "RightEye", Vector3(0.07, 0.07, 0.025), Vector3(0.16, 1.02, -0.318), white)
	_add_box(hero, "Smile", Vector3(0.18, 0.035, 0.025), Vector3(0, 0.83, -0.322), dark)

	# Arms pivot from shoulders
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
	environment.ambient_light_energy = 0.75
	world_env.environment = environment
	add_child(world_env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -32, 0)
	sun.light_energy = 1.4
	add_child(sun)

	var camera := Camera3D.new()
	camera.name = "HeroCamera"
	camera.position = Vector3(7.5, 6.5, 11.5)
	camera.look_at(Vector3(3.2, 0.7, -1.0), Vector3.UP)
	camera.current = true
	add_child(camera)
