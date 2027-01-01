class_name Backdrop
extends Node3D

# The harbour behind the menus: Tollhaven by night across black water, the light on its mole turning,
# mist, boats at their moorings, and the timber quay where the party stands. The models come from
# tools/art/ui/harbour.py with their light already painted in, so the lights here fall only on the
# heroes.
#
# The camera glides between a few places as the screens change. The app shows it whenever there is
# no run, and frees it when one starts.

const FOLDER := "res://assets/ui/scene/"
## Where the camera stands for each screen: where it is, what it looks at, how wide it sees.
const VIEWS := {
	"title": {"at": Vector3(-3.0, 6.0, 15.5), "to": Vector3(-1.0, 9.6, -40), "fov": 41.0},
	"party": {"at": Vector3(-0.31, 3.5, 13.6), "to": Vector3(-0.31, 1.95, 0), "fov": 33.0},
	"far": {"at": Vector3(9.0, 8.0, 10.0), "to": Vector3(16, 9.5, -40), "fov": 34.0},
	"town": {"at": Vector3(-8.0, 5.0, -4.0), "to": Vector3(-12, 9.0, -50), "fov": 40.0},
}
## Where each of the party stands on the quay.
const SPOTS: Array[Vector3] = [Vector3(-2.6, 1.26, 0.3), Vector3(-0.87, 1.26, -0.1), Vector3(0.87, 1.26, -0.1), Vector3(2.6, 1.26, 0.3)]

var camera: Camera3D
var view := ""
## Which hero stands in each spot, and which of them is yours; set by `stand`.
var party: Array = []
var yours := -1

var _figures: Array = [null, null, null, null]
var _rings: Array[MeshInstance3D] = []
var _beam: Node3D
var _heroes: Node3D
var _glide: Tween
var _from := {}
var _to := {}
var _t := 1.0
# how tall the view is at 16:9, before a narrower window is allowed for
var _fov := 41.0
var _sway := 0.0


func _ready() -> void:
	name = "Backdrop"
	process_mode = Node.PROCESS_MODE_ALWAYS
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_sky()
	_build()
	_light_heroes()
	camera = Camera3D.new()
	camera.near = 0.3
	camera.far = 400.0
	add_child(camera)
	camera.make_current()
	look("title", true)


func _shader(name: String, fields := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://ui/shaders/%s.gdshader" % name)
	for k: String in fields:
		m.set_shader_parameter(k, fields[k])
	return m


func _sky() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = _shader("night", {"cloud": load(FOLDER + "cloud.png")})
	env.sky.radiance_size = Sky.RADIANCE_SIZE_32
	env.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("5f8c9a")
	env.ambient_light_energy = 0.62
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)


func _build() -> void:
	var scene := (load(FOLDER + "harbour.glb") as PackedScene).instantiate()
	add_child(scene)
	for part: String in ["town", "quay"]:
		var mesh := scene.find_child(part, true, false) as MeshInstance3D
		var paint: Texture2D = load(FOLDER + part + ".png")
		mesh.material_override = _shader("harbour", {"paint": paint, "thick": 0.5 if part == "town" else 0.0})
		if part == "town":
			# its likeness in the water: the same thing upside down beneath it
			var drowned := MeshInstance3D.new()
			drowned.mesh = mesh.mesh
			drowned.material_override = _shader("harbour", {"paint": paint, "thick": 0.7, "mist": Color("0c2a34"), "drowned": true})
			drowned.scale.y = -1.0
			add_child(drowned)
	for spot: Node3D in scene.find_children("lamp_*", "Node3D", true, false):
		_halo(spot.position, 3.2 * spot.scale.x, Color("ffae4d"))
	var light := (scene.find_child("beacon", true, false) as Node3D).position
	_halo(light, 15.0, Color("ffe0a0"))
	_beam = Node3D.new()
	_beam.position = light
	add_child(_beam)
	for way: float in [0.0, PI]:
		var cone := CylinderMesh.new()
		cone.top_radius = 0.35
		cone.bottom_radius = 7.5
		cone.height = 62.0
		cone.radial_segments = 28
		cone.rings = 1
		cone.cap_top = false
		cone.cap_bottom = false
		var ray := MeshInstance3D.new()
		ray.mesh = cone
		ray.material_override = _shader("beam", {"strength": 0.42})
		ray.rotation = Vector3(PI / 2 - 0.05, 0, 0)
		var arm := Node3D.new()
		arm.rotation.y = way
		arm.add_child(ray)
		ray.position = Vector3(0, -1.6, -31.0)
		_beam.add_child(arm)

	var sea := MeshInstance3D.new()
	var flat := PlaneMesh.new()
	flat.size = Vector2(420, 260)
	sea.mesh = flat
	sea.position = Vector3(0, 0, -70)
	sea.material_override = _shader("sea", {"ripple": load(FOLDER + "ripple.png")})
	sea.sorting_offset = -100.0
	add_child(sea)
	for bank: Array in [[Vector3(-8, 3.2, -36), Vector2(130, 9), 0.42, 1.0], [Vector3(10, 7.5, -56), Vector2(150, 13), 0.34, -0.7], [Vector3(0, 17, -84), Vector2(170, 22), 0.4, 0.5], [Vector3(-6, 1.2, -14), Vector2(70, 4.2), 0.3, 1.6]]:
		var quad := QuadMesh.new()
		quad.size = bank[1]
		var veil := MeshInstance3D.new()
		veil.mesh = quad
		veil.position = bank[0]
		veil.material_override = _shader("mist", {"cloud": load(FOLDER + "cloud.png"), "strength": bank[2], "pace": bank[3]})
		add_child(veil)
	_motes()


func _halo(at: Vector3, size: float, tone: Color) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE
	var glow := MeshInstance3D.new()
	glow.mesh = quad
	glow.position = at
	glow.scale = Vector3.ONE * size
	glow.material_override = _shader("halo", {"tone": tone})
	glow.extra_cull_margin = size
	glow.sorting_offset = 5.0
	add_child(glow)


# Specks adrift in the lamplight, moved by the graphics card as Tollhaven's dust is. The engine's own
# particles are not used: in a browser one of them can be drawn so large that the screen turns white.
func _motes() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 46
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = TownKit.quad()
	many.instance_count = 46
	for i in many.instance_count:
		var at := Vector3(dice.randf_range(-9, 9), dice.randf_range(1.0, 6.2), dice.randf_range(-1, 5))
		many.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * dice.randf_range(0.04, 0.09)), at))
		many.set_instance_color(i, Color("ffc67a", 0.5))
		many.set_instance_custom_data(i, Color(TownMotes.DUST, dice.randf(), dice.randf_range(0.5, 1.6), 0.0))
	var dust := MultiMeshInstance3D.new()
	dust.name = "Motes"
	dust.multimesh = many
	dust.material_override = ShaderMaterial.new()
	(dust.material_override as ShaderMaterial).shader = TownMotes.SHADER
	dust.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	dust.custom_aabb = AABB(Vector3(-12, 0, -4), Vector3(24, 9, 12))
	add_child(dust)


# Only the heroes are lit by these; everything else has its light painted in.
func _light_heroes() -> void:
	_heroes = Node3D.new()
	add_child(_heroes)
	for lamp: Array in [[Vector3(-28, -50, 0), Color("ffd49a"), 1.25], [Vector3(-24, 160, 0), Color("7fe6ea"), 1.1], [Vector3(-20, 40, 0), Color("ffb868"), 0.4]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = lamp[0]
		sun.light_color = lamp[1]
		sun.light_energy = lamp[2]
		add_child(sun)
	for i in 4:
		# the shadow at their feet, and the ring that says which of them is yours
		var soft := QuadMesh.new()
		soft.size = Vector2(1.9, 1.5)
		var shade := StandardMaterial3D.new()
		shade.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		shade.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		shade.albedo_texture = Kit.tex("frames/glow.png")
		shade.albedo_color = Color(0, 0, 0, 0.85)
		var foot := MeshInstance3D.new()
		foot.mesh = soft
		foot.material_override = shade
		foot.rotation.x = -PI / 2
		foot.position = SPOTS[i] + Vector3(0, 0.012, 0.05)
		add_child(foot)
		var hoop := TorusMesh.new()
		hoop.inner_radius = 0.66
		hoop.outer_radius = 0.76
		hoop.rings = 40
		hoop.ring_segments = 5
		var lit := StandardMaterial3D.new()
		lit.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		lit.albedo_color = Color("ffc45e")
		var ring := MeshInstance3D.new()
		ring.mesh = hoop
		ring.material_override = lit
		ring.scale.y = 0.25
		ring.position = SPOTS[i] + Vector3(0, 0.03, 0)
		ring.visible = false
		add_child(ring)
		_rings.append(ring)


## Stands those four heroes on the quay, with a ring round the feet of yours.
func stand(ids: Array, mine: int) -> void:
	for i in 4:
		if i >= party.size() or party[i] != ids[i]:
			if _figures[i]:
				_figures[i].queue_free()
			var figure := Figures.make(ids[i])
			_figures[i] = figure
			if figure:
				_heroes.add_child(figure)
				figure.position = SPOTS[i]
				figure.rotation.y = -SPOTS[i].x * 0.07
				_play(figure, "idle", randf() * 1.5)
		_rings[i].visible = i == mine
	if yours != mine and party == ids and _figures[mine]:
		_play(_figures[mine], "attack", 0.0)
	party = ids.duplicate()
	yours = mine


func clear_stage() -> void:
	for f: Variant in _figures:
		if f:
			f.queue_free()
	_figures = [null, null, null, null]
	party = []
	yours = -1
	for r in _rings:
		r.visible = false


func _play(figure: Node3D, clip: String, from: float) -> void:
	var clips := figure.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if clips == null:
		return
	for name: String in [clip, "shared/" + clip]:
		if clips.has_animation(name):
			clips.play(name, 0.15)
			clips.seek(from)
			if clip != "idle":
				clips.queue(name.replace(clip, "idle"))
			return


## Where a hero's feet (or, `up` metres higher, the rest of them) are on the screen.
func on_screen(spot: int, up := 0.0) -> Vector2:
	return camera.unproject_position(SPOTS[spot] + Vector3(0, up, 0))


## Which hero is under a point of the screen, or -1.
func hero_at(point: Vector2) -> int:
	if party.is_empty():
		return -1
	for i in 4:
		var foot := on_screen(i, -0.1)
		var head := on_screen(i, 2.35)
		var half := (foot.y - head.y) * 0.3
		if Rect2(foot.x - half, head.y, half * 2.0, foot.y - head.y).has_point(point):
			return i
	return -1


## Glides to one of the places in VIEWS; at once if told so.
func look(where: String, now := false) -> void:
	if view == where and not now:
		return
	_from = {"at": camera.position, "to": _to.get("aim", VIEWS[where].to), "fov": _fov}
	view = where
	_to = VIEWS[where].duplicate()
	_to["aim"] = _to.to
	_t = 1.0 if now else 0.0
	_place()


func _process(delta: float) -> void:
	_sway += delta
	_t = minf(1.0, _t + delta / 1.5)
	if _beam:
		_beam.rotation.y -= delta * 0.42
	_place()


func _place() -> void:
	if _to.is_empty() or not is_inside_tree():
		return
	var k := ease(_t, -2.6)
	# a slow breath, as if the viewer stood on a deck
	var drift := Vector3(sin(_sway * 0.21) * 0.10, sin(_sway * 0.33) * 0.05, 0)
	camera.position = (_from.at as Vector3).lerp(_to.at, k) + drift
	camera.look_at((_from.to as Vector3).lerp(_to.to, k) + drift * 0.6)
	# in a window taller than it is wide the width is what must be kept
	var size := get_viewport().get_visible_rect().size
	_fov = lerpf(_from.fov, _to.fov, k)
	if size.x / maxf(size.y, 1.0) < 1.77:
		camera.keep_aspect = Camera3D.KEEP_WIDTH
		camera.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(_fov) / 2.0) * 1.7778))
	else:
		camera.keep_aspect = Camera3D.KEEP_HEIGHT
		camera.fov = _fov
