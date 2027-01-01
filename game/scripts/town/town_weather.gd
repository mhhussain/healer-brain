class_name TownWeather
extends Node3D

# The light of the hour in Tollhaven. Each quarter has its own, and one gives way to the next as
# the party walks. It also moves the few real lights, which fall only on the figures, to the lamps
# nearest the party, and puts everything out when the Keeper does.

const SHAFT := preload("res://shaders/town/shaft.gdshader")

## moon, sky, deep, lamp and fog are colours; power is how strong the moon, the sky, the lamps and
## the fog are; figure is the light on heroes and enemies (its colour and strength), and
## shade the light on their dark side.
const MOODS := [
	# the Fish Market: teal night, plenty of lamps
	{"moon": Color("a9d2dc"), "sky": Color("3f7f86"), "deep": Color("173a42"), "lamp": Color("ffa845"), "fog": Color("2c5560"), "power": Vector4(0.50, 0.46, 1.5, 1.0),
		"figure": Color("dcecec"), "figure_power": 1.15, "shade": Color("4fb0a8"), "shade_power": 0.42},
	# the net quarter: green, smoky, embers
	{"moon": Color("b8d2c0"), "sky": Color("50786a"), "deep": Color("203832"), "lamp": Color("ff9a48"), "fog": Color("3a5648"), "power": Vector4(0.48, 0.48, 1.5, 1.1),
		"figure": Color("eceee0"), "figure_power": 1.15, "shade": Color("7aac98"), "shade_power": 0.42},
	# the custom quarter: cold, clear and blue
	{"moon": Color("bcd2ea"), "sky": Color("466886"), "deep": Color("1a2c42"), "lamp": Color("ffb85a"), "fog": Color("2e465f"), "power": Vector4(0.52, 0.46, 1.5, 0.85),
		"figure": Color("dfe8fa"), "figure_power": 1.2, "shade": Color("6d92c8"), "shade_power": 0.44},
	# the yards: tar and sawdust, a brown dusk
	{"moon": Color("e2cfae"), "sky": Color("7a6a55"), "deep": Color("33291f"), "lamp": Color("ffa646"), "fog": Color("57503f"), "power": Vector4(0.50, 0.46, 1.5, 0.95),
		"figure": Color("f4e6cc"), "figure_power": 1.15, "shade": Color("9c8a68"), "shade_power": 0.42},
	# the Harbour Light: open sea, near black, and hard white light
	{"moon": Color("d8ecff"), "sky": Color("34586e"), "deep": Color("0e2230"), "lamp": Color("ffe2a0"), "fog": Color("1c3a4c"), "power": Vector4(0.56, 0.42, 1.5, 0.8),
		"figure": Color("eaf4ff"), "figure_power": 1.25, "shade": Color("4a86a4"), "shade_power": 0.40},
]
## How many real lights follow the party.
const LIGHTS := 3
## Metres over which one quarter's light gives way to the next.
const BLEND := 5.0
## The Harbour Light's lamp, how far its beam reaches over the water, and how fast it goes round.
const LANTERN := Vector3(222.8, 14.3, 127.0)
const REACH := 75.0
const ROUND := 0.42

var town: Town

var _now := {}
var _env: Environment
var _sky: NightSky
var _sun: DirectionalLight3D
var _omnis: Array[OmniLight3D] = []
var _dark := 0.0
var _run: Run
var _picked := 0.0
var _shaft: MeshInstance3D
var _air: ShaderMaterial
var _bearing := 0.0
var _sweep: Zone
var _bright := 0.0


func start(t: Town) -> void:
	town = t
	_run = _find_run()
	var stage := town.get_parent().get_parent()
	var world := stage.get_node_or_null("World") as WorldEnvironment if stage else null
	if world and world.environment:
		# its own copy, so that the next run elsewhere starts with the scene's
		world.environment = world.environment.duplicate()
		_env = world.environment
		_sky = stage.get_node_or_null("Sky") as NightSky
	_sun = stage.get_node_or_null("Sun") as DirectionalLight3D if stage else null
	for i in LIGHTS:
		var o := OmniLight3D.new()
		o.shadow_enabled = false
		o.omni_attenuation = 1.2
		o.light_energy = 0.0
		add_child(o)
		_omnis.append(o)
	_make_shaft()
	_now = blend(town.def.start)
	_apply()
	town.darken(0.0)


func _find_run() -> Run:
	var n: Node = town
	while n:
		if n is Run:
			return n
		n = n.get_parent()
	return null


func materials() -> Array:
	return [_air]


## The light at a spot: each quarter's, by how near it is.
func blend(at: Vector3) -> Dictionary:
	var near: Array[float] = []
	near.resize(MOODS.size())
	near.fill(INF)
	var p := Vector2(at.x, at.z)
	for r in town.def.rooms:
		var f: Rect2 = r.rect
		var d := p.distance_to(p.clamp(f.position, f.end))
		near[r.zone] = minf(near[r.zone], d)
	var weights: Array[float] = []
	var sum := 0.0
	var least: float = near.min()
	for d in near:
		var w := exp(-(d - least) * (d - least) / (BLEND * BLEND))
		weights.append(w)
		sum += w
	var out := {}
	for k: String in MOODS[0]:
		var v: Variant = MOODS[0][k] * 0.0
		for i in MOODS.size():
			v += MOODS[i][k] * (weights[i] / maxf(sum, 0.0001))
		out[k] = v
	return out


func _process(delta: float) -> void:
	if town == null:
		return
	var focus := _focus()
	var want := blend(focus)
	var k := 1.0 - exp(-delta * 1.6)
	for key: String in want:
		_now[key] = lerp(_now[key], want[key], k)
	_apply()
	town.shine("hero", Vector4(focus.x, 0, focus.z, 6.0))
	_picked -= delta
	if _picked <= 0.0:
		_picked = 0.2
		_pick_lights(focus)
	_watch_the_run(delta)
	_turn_the_light(delta, focus)


func _focus() -> Vector3:
	if _run and _run.player and is_instance_valid(_run.player):
		return _run.player.get_global_transform_interpolated().origin
	return town.def.start


func _apply() -> void:
	for k: String in ["moon", "sky", "deep", "lamp", "fog", "power"]:
		town.shine(k, _now[k])
	if _env:
		_env.background_color = _now.deep
		_env.ambient_light_color = _now.shade
		_env.ambient_light_energy = _now.shade_power * (1.0 - _dark * 0.6)
	if _sky:
		_sky.paint((_now.fog as Color).lerp(_now.sky, 0.12), (_now.deep as Color).darkened(0.35), _now.moon, _dark)
	if _sun:
		_sun.light_color = _now.figure
		_sun.light_energy = _now.figure_power * (1.0 - _dark * 0.75)


# The real lights go to the lamps nearest the party.
func _pick_lights(focus: Vector3) -> void:
	var lamps := town.lamps()
	var best: Array[Dictionary] = []
	for l in lamps:
		var d := focus.distance_squared_to(l.at)
		if d > 400.0 or l.s < 0.4:
			continue
		best.append({"d": d, "l": l})
	best.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.d < b.d)
	for i in _omnis.size():
		var o := _omnis[i]
		if i >= best.size():
			o.light_energy = 0.0
			continue
		var l: Dictionary = best[i].l
		o.global_position = l.at + Vector3(0, 0.3, 0)
		o.light_color = l.color
		o.omni_range = l.r * 1.25
		o.light_energy = 1.7 * l.s * (1.0 - _dark)


# What the rules are doing that the town shows: lamps lit, and the lights going out.
func _watch_the_run(delta: float) -> void:
	if _run == null or _run.combat == null:
		return
	for i in _run.combat.lamps.size():
		town.set_lamp(i, _run.combat.lamps[i].lit)
	var out := false
	for z in _run.combat.zones:
		if z.safe:
			out = true
			break
	var was := _dark
	_dark = move_toward(_dark, 1.0 if out else 0.0, delta * (1.4 if out else 0.8))
	if not is_equal_approx(was, _dark):
		town.darken(_dark)


# ---------- the Harbour Light

# The beam in the air: a thin fan one metre long, pointing along +x, stretched to where it falls.
func _make_shaft() -> void:
	_air = ShaderMaterial.new()
	_air.shader = SHAFT
	_air.set_shader_parameter("noise", load(TownKit.NOISE))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var near := 0.10
	for i in 10:
		var a := i / 10.0
		var b := (i + 1) / 10.0
		var wa := lerpf(near, 1.0, a)
		var wb := lerpf(near, 1.0, b)
		for v: Array in [[a, wa, 1], [a, wa, 0], [b, wb, 1], [b, wb, 1], [a, wa, 0], [b, wb, 0]]:
			st.set_uv(Vector2(v[0], v[2]))
			st.add_vertex(Vector3(v[0], 0, v[1] * (v[2] - 0.5) * 2.0))
	_shaft = MeshInstance3D.new()
	_shaft.mesh = st.commit()
	_shaft.material_override = _air
	_shaft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_shaft)


# The light goes round and round over the harbour. When the Keeper calls it down it leaves off,
# falls where the rules say the beam is, and turns with it.
func _turn_the_light(delta: float, focus: Vector3) -> void:
	_bearing = fposmod(_bearing + ROUND * delta, TAU)
	var called: Zone = null
	if _run and _run.combat:
		for z in _run.combat.zones:
			if z.kind == "cone" and z.turn != 0.0:
				called = z
	if called != _sweep:
		# it goes out for a moment between the one and the other
		_bright = move_toward(_bright, 0.0, delta * 4.0)
		if _bright <= 0.0:
			_sweep = called
	else:
		var want := 0.55 if _sweep == null else 0.5 + 0.8 * clampf(_sweep.t / _sweep.delay, 0.0, 1.0) if not _sweep.went else 1.5
		_bright = move_toward(_bright, want, delta * 1.6)
	var lit := _bright * (1.0 - _dark)
	var near := Vector2(focus.x - LANTERN.x, focus.z - LANTERN.z).length() < 110.0
	_shaft.visible = near and lit > 0.01
	if not near:
		town.shine("beam_shape", Vector4(0.1, 1.0, 0.0, 0.0))
		return
	var to: Vector3
	var wide: float
	if _sweep:
		var dir := Vector2(_sweep.dir.x, _sweep.dir.z).normalized()
		town.shine("beam", Vector4(_sweep.pos.x, _sweep.pos.z, dir.x, dir.y))
		town.shine("beam_shape", Vector4(tan(_sweep.half), _sweep.r, lit, 0.0))
		to = Vector3(_sweep.pos.x + dir.x * _sweep.r * 0.5, 0.2, _sweep.pos.z + dir.y * _sweep.r * 0.5)
		wide = 4.0
	else:
		var dir := Vector2.from_angle(_bearing)
		town.shine("beam", Vector4(LANTERN.x, LANTERN.z, dir.x, dir.y))
		town.shine("beam_shape", Vector4(0.10, REACH, lit * 0.7, 1.0))
		to = Vector3(LANTERN.x + dir.x * REACH, 1.0, LANTERN.z + dir.y * REACH)
		wide = 8.0
	var along := to - LANTERN
	var side := along.cross(Vector3.UP).normalized()
	_shaft.global_transform = Transform3D(Basis(along, side.cross(along).normalized(), side * wide), LANTERN)
	_air.set_shader_parameter("strength", lit * 0.34)
