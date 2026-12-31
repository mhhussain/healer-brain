class_name ChestShow
extends Control

# The chest from the end of a run, in three dimensions. Shown opening, it lands, shakes while light
# in the colour of its best find leaks round the lid, and then the lid goes up. Any key or press
# hurries it along. Shown again afterwards, it simply stands open behind the finds.

## The lid is up: time to show what was in it.
signal opened
## It has struck the ground, or knocked against its own lid.
signal knocked(hard: bool)

const LANDS := 0.32
const LIFTS := 1.75

var best := 0
var _t := 0.0
var _open := false
var _tone := Color.WHITE
var _chest: Node3D
var _lid: MeshInstance3D
var _skin: ShaderMaterial
var _lamp: OmniLight3D
var _camera: Camera3D
var _view: SubViewport
var _rays: Control
var _flash := 0.0
var _since := 0.0
var _knocks := 0


static func make(items: Array, opening: bool) -> ChestShow:
	var s := ChestShow.new()
	s.name = "Show"
	for item: Dictionary in items:
		s.best = maxi(s.best, item.rarity)
	s._tone = Items.RARITY_COLORS[s.best] if s.best > 0 else Color("ffd48a")
	s._open = not opening
	return s


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	_rays = Control.new()
	_rays.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_rays.mouse_filter = MOUSE_FILTER_IGNORE
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_rays.material = add
	_rays.draw.connect(_draw_rays)
	add_child(_rays)
	_rays.set_anchors_and_offsets_preset(PRESET_FULL_RECT)

	var box := SubViewportContainer.new()
	box.stretch = true
	box.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(box)
	box.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_view = SubViewport.new()
	_view.transparent_bg = true
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_2X
	box.add_child(_view)
	_camera = Camera3D.new()
	_camera.fov = 30.0
	_view.add_child(_camera)
	_camera.position = Vector3(0, 3.1, 8.2)
	_camera.look_at_from_position(_camera.position, Vector3(0, 0.75, 0))
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0, 0, 0, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("7fa3ad")
	env.ambient_light_energy = 0.55
	var world := WorldEnvironment.new()
	world.environment = env
	_view.add_child(world)
	for lamp: Array in [[Vector3(-35, -40, 0), Color("ffe8cc"), 1.4], [Vector3(-25, 150, 0), Color("6fd6e0"), 1.2]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = lamp[0]
		sun.light_color = lamp[1]
		sun.light_energy = lamp[2]
		_view.add_child(sun)
	_chest = (load("res://assets/ui/scene/chest.glb") as PackedScene).instantiate()
	_view.add_child(_chest)
	_skin = ShaderMaterial.new()
	_skin.shader = load("res://ui/shaders/chest.gdshader")
	_skin.set_shader_parameter("glow", _tone.lerp(Color("ffc860"), 0.45))
	for part: String in ["body", "lid"]:
		(_chest.find_child(part, true, false) as MeshInstance3D).material_override = _skin
	_lid = _chest.find_child("lid", true, false)
	_lamp = OmniLight3D.new()
	_lamp.position = Vector3(0, 1.1, 0.1)
	_lamp.light_color = _tone
	_lamp.omni_range = 3.4
	_lamp.light_energy = 0.0
	_chest.add_child(_lamp)
	if _open:
		_since = 9.0
	_pose()


## Skips to the lid going up.
func hurry() -> void:
	if not _open:
		_lift()


func _input(event: InputEvent) -> void:
	var press := (event is InputEventKey or event is InputEventMouseButton) and event.is_pressed() and not event.is_echo()
	if press and not _open:
		get_viewport().set_input_as_handled()
		hurry()


func _process(delta: float) -> void:
	_t += delta
	if not _open:
		if _knocks == 0 and _t >= LANDS:
			_knocks = 1
			knocked.emit(true)
		elif _knocks in [1, 2, 3] and _t >= [0.0, 0.8, 1.15, 1.42][_knocks]:
			_knocks += 1
			knocked.emit(false)
		if _t >= LIFTS:
			_lift()
	else:
		_since += delta
		_flash = maxf(0.0, _flash - delta * 1.5)
	_pose()
	_rays.queue_redraw()


func _lift() -> void:
	_open = true
	_flash = 1.0
	opened.emit()


func _pose() -> void:
	var lift := 0.0
	var lean := Vector3.ZERO
	var up := 0.0
	var light := 0.0
	if _open:
		# the lid flies up and settles; the chest glides up the screen to make room for the finds
		var k := clampf(_since / 0.55, 0.0, 1.0)
		lift = 1.0 + 1.9 * pow(k - 1.0, 3.0) + 0.9 * pow(k - 1.0, 2.0)
		up = smoothstep(0.0, 0.6, _since)
		light = 1.0 + _flash * 1.5
	else:
		var fall := clampf(_t / LANDS, 0.0, 1.0)
		_chest.position.y = 4.2 * (1.0 - fall * fall)
		var squash := maxf(0.0, 1.0 - absf(_t - LANDS - 0.05) / 0.12) if _t > LANDS else 0.0
		_chest.scale = Vector3(1.0 + 0.07 * squash, 1.0 - 0.12 * squash, 1.0 + 0.07 * squash)
		# each knock against the lid is harder than the last
		for i in 3:
			var since: float = _t - [0.8, 1.15, 1.42][i]
			if since > 0.0:
				var force := exp(-since * 9.0) * (0.6 + i * 0.4)
				lean += Vector3(sin(since * 50.0) * 0.035, sin(since * 37.0) * 0.05, sin(since * 43.0) * 0.045) * force
				lift = maxf(lift, 0.09 * force * absf(sin(since * 22.0)) + 0.012)
		light = clampf((_t - 0.6) / 1.1, 0.0, 1.0) * 0.55
	_chest.rotation = lean + Vector3(0, -0.28 + 0.05 * sin(_t * 0.6), 0)
	_lid.rotation.x = -1.95 * lift
	_lamp.light_energy = light * 3.2
	_skin.set_shader_parameter("lit", light)
	_camera.fov = lerpf(30.0, 46.0, up)
	_camera.v_offset = lerpf(0.0, -1.5, up)


# Where the mouth of the chest is on the screen.
func _mouth() -> Vector2:
	if _view.size.y < 8:
		return size / 2
	var s := _camera.unproject_position(_chest.position + Vector3(0, 0.95, 0))
	return s * size / Vector2(_view.size)


func _draw_rays() -> void:
	var at := _mouth()
	var warm := _tone.lerp(Color("ffcf80"), 0.35)
	var glow := Kit.tex("frames/glow.png")
	if not _open:
		var leak := clampf((_t - 0.6) / 1.1, 0.0, 1.0)
		var r := Vector2(460, 170) * (0.6 + 0.5 * leak)
		_rays.draw_texture_rect(glow, Rect2(at - r / 2, r), false, Color(warm, leak * 0.6))
		return
	# shafts of light turning slowly, more of them for a better find
	var come := smoothstep(0.0, 0.5, _since)
	var many: int = [6, 8, 10, 13, 13, 16][best]
	var far := size.y * (0.55 + 0.05 * best) * come
	for i in many:
		var a := i * TAU / many + _since * (0.05 if i % 2 else 0.08) + i * 1.3
		var wide := 0.05 + 0.035 * sin(i * 2.7) * sin(i * 2.7)
		var bright := (0.30 + 0.04 * best) * (0.7 + 0.3 * sin(_since * 1.3 + i * 2.1))
		var pts := PackedVector2Array([at, at + Vector2.from_angle(a - wide) * far, at + Vector2.from_angle(a + wide) * far])
		_rays.draw_polygon(pts, PackedColorArray([Color(warm, bright * come), Color(warm, 0), Color(warm, 0)]))
	var round := Vector2(760, 520) * (0.8 + 0.6 * _flash)
	_rays.draw_texture_rect(glow, Rect2(at - round / 2, round), false, Color(warm, 0.6 * come + _flash * 0.6))
	# sparks thrown up as the lid goes, and drifting after
	for i in 26:
		var seed := i * 7.31
		var life := 1.1 + fmod(seed, 1.4)
		var t := _since if _since < life else fmod(_since + seed, life * 3.0)
		if t > life:
			continue
		var way := Vector2(sin(seed * 3.1) * 230.0, -240.0 - fmod(seed * 53.0, 260.0))
		var p := at + way * t + Vector2(0, 190.0 * t * t)
		var s := 4.0 + fmod(seed * 11.0, 6.0)
		_rays.draw_texture_rect(glow, Rect2(p - Vector2(s, s), Vector2(s, s) * 2.0), false, Color(warm.lightened(0.4), (1.0 - t / life)))
