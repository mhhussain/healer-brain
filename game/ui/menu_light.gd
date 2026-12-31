class_name MenuLight
extends Node3D

# The light the figures stand in when they are shown in the menus and in their portraits: a lamp
# before them on the left, the cold sea behind on the right, and a little back from below.

func _init() -> void:
	name = "Light"
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0, 0, 0, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("6f93a0")
	env.ambient_light_energy = 0.75
	world.environment = env
	add_child(world)
	_sun(Vector3(-38, -42, 0), Color("ffdba6"), 1.5)
	_sun(Vector3(-14, 152, 0), Color("6fe4e2"), 1.3)
	_sun(Vector3(35, 20, 0), Color("6a7fb0"), 0.25)


func _sun(turn: Vector3, color: Color, energy: float) -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = turn
	sun.light_color = color
	sun.light_energy = energy
	add_child(sun)
