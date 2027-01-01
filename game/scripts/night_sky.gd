class_name NightSky
extends MeshInstance3D

# The sky over a run, and the mist that far things fade into. The sky is a ball that goes with the
# camera; the mist is the engine's own fog, kept to the same colour so that nothing shows where one
# ends. Tollhaven's weather changes both as the party walks.

const SKY := preload("res://shaders/sky.gdshader")
const FAR := 390.0
## Metres from the camera at which the mist begins, and at which it is as thick as it gets.
const FOG_FROM := 26.0
const FOG_TO := 118.0
const FOG_MOST := 0.93

@export var world: WorldEnvironment

var _mat := ShaderMaterial.new()


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var ball := SphereMesh.new()
	ball.radius = FAR
	ball.height = FAR * 2.0
	ball.radial_segments = 24
	ball.rings = 12
	mesh = ball
	extra_cull_margin = 1000.0
	_mat.shader = SKY
	_mat.set_shader_parameter("noise", load("res://assets/town/noise.png"))
	material_override = _mat
	var env := world.environment
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = FOG_FROM
	env.fog_depth_end = FOG_TO
	env.fog_depth_curve = 1.0
	env.fog_density = FOG_MOST
	env.fog_sky_affect = 0.0
	paint(Color("22464f"), Color("081520"), Color("a9d2dc"))


## The mist, the height of the sky and the moon.
func paint(mist: Color, high: Color, moon: Color, dark := 0.0) -> void:
	_mat.set_shader_parameter("mist", mist)
	_mat.set_shader_parameter("high", high)
	_mat.set_shader_parameter("moon", moon)
	_mat.set_shader_parameter("dark", dark)
	var shade := mist.srgb_to_linear() * lerpf(1.0, 0.24, dark)
	world.environment.fog_light_color = Color(shade.r, shade.g, shade.b).linear_to_srgb()


func _process(_delta: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam:
		global_position = cam.global_position
