class_name Town
extends Node3D

# Dresses Tollhaven as a drowned harbour town. The level's description says where the floor, the
# walls, the pillars and the doorways are, and LevelBuilder makes them solid; this only decides
# what they look like, from town_layout.gd, and adds the harbour round them. Nothing here blocks
# the way or the view: whatever looks solid stands on a wall, on a pillar or off the floor.

const TOWN := preload("res://shaders/town/town.gdshader")
const CUT := preload("res://shaders/town/town_cut.gdshader")
const FLOOR := preload("res://shaders/town/floor.gdshader")
const WATER := preload("res://shaders/town/water.gdshader")
const HALO := preload("res://shaders/town/halo.gdshader")

const SEA := -1.1
const PIECE := 4.0  # how long a length of wall is made
## Towards the moon: the same way the scene's light falls on the figures.
const MOON_DIR := Vector3(0.3214, 0.766, 0.5567)
## How far a tall thing may reach above the line of sight to the floor behind it.
const SLACK := 1.0

var def: LevelDef
var ground: TownGround
var weather: TownWeather
var motes: TownMotes
var look: TownLayout

## Spots in the harbour already used, with the room each needs as their y.
var taken: Array[Vector3] = []

var _mats: Array[ShaderMaterial] = []
var _town: ShaderMaterial
var _cut: ShaderMaterial
var _halo: ShaderMaterial
var _batches := {}  # [room, piece] -> [[Transform3D, Color], ...]
var _halos := {}  # room -> [[Vector3, size, Color], ...]
var _keys := {}  # a room's key in Levels.TOLL_ROOMS -> its place in def.rooms
var _lamps: Array[Dictionary] = []  # every lamp: {"at", "color", "r"}, for the lights on the figures
var _boss_lamps: Array[Dictionary] = []
var _gates := {}
var _dice := RandomNumberGenerator.new()
var _room := -1  # whose things are being put down


func build(level: LevelDef) -> void:
	def = level
	_dice.seed = 1926
	for i in Levels.TOLL_ROOMS.size():
		_keys[Levels.TOLL_ROOMS[i][0]] = i
	var bounds := def.floors[0]
	for f in def.floors:
		bounds = bounds.merge(f)
	ground = TownGround.new()
	ground.name = "Ground"
	add_child(ground)
	ground.start(bounds.grow(16.0), MOON_DIR.normalized())
	_make_materials()
	motes = TownMotes.new()
	motes.wing = material(TownMotes.GULL)
	look = TownLayout.new()
	_lay_floors()
	_raise_walls()
	_hang_doors()
	look.furnish(self)
	_shade_pillars()
	_turn_corners()
	_light_sanctuaries()
	for i in def.rooms.size():
		motes.fill(i, Levels.TOLL_ROOMS[i][0], def.rooms[i].rect)
	motes.flush(self)
	motes.fly(self, look.gulls(self))
	_flush()
	for f in def.floors:
		ground.land(f.grow(0.6))
	for w in def.walls:
		ground.beside(w.rect, 0.62, 1.1)
	for p in def.pillars:
		ground.beside(Rect2(p.pos.x - p.r * 0.6, p.pos.z - p.r * 0.6, p.r * 1.2, p.r * 1.2), 0.7, 1.1)
	ground.paint()
	_pour_water(bounds)
	weather = TownWeather.new()
	weather.name = "Weather"
	add_child(weather)
	weather.start(self)


func room(key: String) -> Rect2:
	return def.rooms[_keys[key]].rect


func room_index(key: String) -> int:
	return _keys[key]


# ---------- materials

func _make_materials() -> void:
	_town = material(TOWN)
	_cut = material(CUT)
	_cut.set_shader_parameter("cutouts", load(TownKit.CUTOUTS))
	_halo = ShaderMaterial.new()
	_halo.shader = HALO


## A material lit the town's way. Its light follows the weather from then on.
func material(shader: Shader) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("surfaces", load(TownKit.SURFACES))
	mat.set_shader_parameter("noise", load(TownKit.NOISE))
	mat.set_shader_parameter("ground", ground.get_texture())
	mat.set_shader_parameter("ground_rect", Vector4(ground.rect.position.x, ground.rect.position.y, ground.rect.size.x, ground.rect.size.y))
	mat.set_shader_parameter("moon_dir", MOON_DIR.normalized())
	_mats.append(mat)
	return mat


## Sets something about the light for every material at once.
func shine(what: String, value: Variant) -> void:
	for mat in _mats:
		mat.set_shader_parameter(what, value)


func darken(amount: float) -> void:
	shine("dark", amount)
	for mat: ShaderMaterial in [_halo, motes.air]:
		mat.set_shader_parameter("dark", amount)


# ---------- putting things down

## Puts a piece down. Pieces of a kind in the same room are drawn together.
func put(piece: String, at: Vector3, turn_deg := 0.0, tint := Color.WHITE, grow := Vector3.ONE) -> void:
	var where := Transform3D(Basis(Vector3.UP, deg_to_rad(turn_deg)) * Basis.from_scale(grow), at)
	put_at(piece, where, tint)


func put_at(piece: String, where: Transform3D, tint := Color.WHITE) -> void:
	var key := [_room, piece]
	if not _batches.has(key):
		_batches[key] = []
	_batches[key].append([where, tint])
	motes.from_piece(_room, piece, where)
	for l: Array in TownLayout.LIGHTS.get(piece, []):
		lamp(where * (l[0] as Vector3), l[1], l[2], l[3] if l.size() > 3 else Color("f2b24c"), l[4] if l.size() > 4 else 1.0)


## A lamp: its pool on the ground, its halo, and its light on whoever walks by.
func lamp(at: Vector3, reach: float, strength := 1.0, color := Color("f2b24c"), halo := 1.0) -> void:
	if reach > 0.0:
		ground.pool(at, reach, strength)
		_lamps.append({"at": at, "color": color, "r": reach, "s": strength})
	if halo > 0.0:
		if not _halos.has(_room):
			_halos[_room] = []
		_halos[_room].append([at, halo * 2.1, color])


## Whose things are put down next, so that each room's are drawn, or left out, together.
func in_room(key: String) -> void:
	_room = _keys[key]


func _flush() -> void:
	var kinds := {}
	for key: Array in _batches:
		var mesh := TownKit.piece(key[1])
		if mesh == null:
			push_warning("Tollhaven has no piece called " + key[1])
			continue
		if not kinds.has(key[1]):
			kinds[key[1]] = true
			for i in mesh.get_surface_count():
				var own := mesh.surface_get_material(i)
				mesh.surface_set_material(i, _cut if own and own.resource_name == "cut" or own == _cut else _town)
		var list: Array = _batches[key]
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true
		many.mesh = mesh
		many.instance_count = list.size()
		for i in list.size():
			many.set_instance_transform(i, list[i][0])
			many.set_instance_color(i, list[i][1])
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		node.name = "%s_%d" % [key[1], key[0]]
		add_child(node)
		if not TownLayout.NO_SHADE.has(key[1]):
			ground.shade_of(many)
	for r: int in _halos:
		var list: Array = _halos[r]
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true
		many.mesh = TownKit.quad()
		many.instance_count = list.size()
		for i in list.size():
			many.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * list[i][1]), list[i][0]))
			many.set_instance_color(i, list[i][2])
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		node.material_override = _halo
		add_child(node)
	_batches.clear()
	_halos.clear()


# ---------- floors

func _lay_floors() -> void:
	var mats := {}
	for i in def.rooms.size():
		_floor(def.rooms[i].rect, _floor_mat(look.style(def, i).floor, mats))
	for d in def.doors:
		var style: Dictionary = look.style(def, d.a)
		_floor(d.rect, _floor_mat(style.floor, mats))


func _floor_mat(kind: String, mats: Dictionary) -> ShaderMaterial:
	if not mats.has(kind):
		var mat := material(FLOOR)
		var f: Dictionary = TownLayout.FLOORS[kind]
		mat.set_shader_parameter("layer_a", TownKit.layer(f.a))
		mat.set_shader_parameter("layer_b", TownKit.layer(f.b))
		for k: String in f:
			if k not in ["a", "b"]:
				mat.set_shader_parameter(k, f[k])
		# drawn after what stands on it, so that what is hidden is never worked out; the sea is last
		mat.render_priority = 1
		mats[kind] = mat
	return mats[kind]


func _floor(r: Rect2, mat: ShaderMaterial) -> void:
	var plane := PlaneMesh.new()
	plane.size = r.size
	var node := MeshInstance3D.new()
	node.mesh = plane
	node.material_override = mat
	node.position = Vector3(r.get_center().x, 0, r.get_center().y)
	add_child(node)


func _pour_water(bounds: Rect2) -> void:
	var plane := PlaneMesh.new()
	plane.size = bounds.size + Vector2.ONE * 160.0
	var sea := MeshInstance3D.new()
	sea.name = "Sea"
	sea.mesh = plane
	var mat := material(WATER)
	mat.render_priority = 2
	sea.material_override = mat
	sea.position = Vector3(bounds.get_center().x, SEA, bounds.get_center().y)
	add_child(sea)


# ---------- walls

# Which side of what a wall is: {"room": int, "side": "N" | "E" | "S" | "W", "door": int}.
func _whose(r: Rect2) -> Dictionary:
	for i in def.rooms.size():
		var f: Rect2 = def.rooms[i].rect
		var spans_x := r.position.x < f.end.x and r.end.x > f.position.x
		var spans_z := r.position.y < f.end.y and r.end.y > f.position.y
		if spans_x and is_equal_approx(r.end.y, f.position.y) and r.size.x > 0.7:
			return {"room": i, "side": "N", "door": -1}
		if spans_x and is_equal_approx(r.position.y, f.end.y) and r.size.x > 0.7:
			return {"room": i, "side": "S", "door": -1}
		if spans_z and is_equal_approx(r.end.x, f.position.x) and r.size.x < 0.7:
			return {"room": i, "side": "W", "door": -1}
		if spans_z and is_equal_approx(r.position.x, f.end.x) and r.size.x < 0.7:
			return {"room": i, "side": "E", "door": -1}
	return {}


func _of_door(r: Rect2) -> Dictionary:
	for i in def.doors.size():
		var f: Rect2 = def.doors[i].rect
		if is_equal_approx(r.position.y, f.position.y) and is_equal_approx(r.size.y, f.size.y) and r.size.x < 0.7:
			if is_equal_approx(r.end.x, f.position.x):
				return {"room": def.doors[i].a, "side": "W", "door": i}
			if is_equal_approx(r.position.x, f.end.x):
				return {"room": def.doors[i].a, "side": "E", "door": i}
		if is_equal_approx(r.position.x, f.position.x) and is_equal_approx(r.size.x, f.size.x) and r.size.y < 0.7:
			if is_equal_approx(r.end.y, f.position.y):
				return {"room": def.doors[i].a, "side": "N", "door": i}
			if is_equal_approx(r.position.y, f.end.y):
				return {"room": def.doors[i].a, "side": "S", "door": i}
	return {}


const TURN := {"N": 0.0, "E": -90.0, "S": 180.0, "W": 90.0}


func _raise_walls() -> void:
	for w in def.walls:
		var r: Rect2 = w.rect
		var who := _of_door(r)
		if who.is_empty():
			who = _whose(r)
		if who.is_empty():
			continue
		_room = who.room
		var style := look.style(def, who.room)
		var along_x: bool = who.side in ["N", "S"]
		# the room's own length of it, without the corners
		var f: Rect2 = def.doors[who.door].rect if who.door >= 0 else def.rooms[who.room].rect
		var from := maxf(r.position.x, f.position.x) if along_x else maxf(r.position.y, f.position.y)
		var to := minf(r.end.x, f.end.x) if along_x else minf(r.end.y, f.end.y)
		var n := maxi(1, roundi((to - from) / PIECE))
		var step := (to - from) / n
		var face: float = {"N": f.position.y, "S": f.end.y, "W": f.position.x, "E": f.end.x}[who.side]
		var list: Array = []
		if who.door < 0:
			list = style.get("fronts", {}).get("%s%d" % [who.side, 0 if from <= (f.position.x if along_x else f.position.y) + 0.01 else 1], [])
		for i in n:
			var mid := from + (i + 0.5) * step
			var at := Vector3(mid, 0, face) if along_x else Vector3(face, 0, mid)
			var fit := Vector3(step / PIECE, 1, 1)
			if who.door >= 0:
				# a hair proud of the houses either side, whose own sides are in the same plane
				at += Vector3(sin(deg_to_rad(TURN[who.side])), 0, cos(deg_to_rad(TURN[who.side]))) * 0.03
			if w.height >= 2.0:
				var name: String = "-" if who.door >= 0 or i >= list.size() else list[i]
				if name == "-" or not fits(name, at, who.side):
					name = _any(style.wall)
				var shade := 1.0 + _dice.randf_range(-0.10, 0.06)
				put(name, at, TURN[who.side], Color(shade, shade, shade), fit)
			else:
				put(_any(style.low), at, TURN[who.side], Color.WHITE, fit)
				put(_any(style.quay), at, TURN[who.side], Color.WHITE, fit)


func _any(of: Array) -> String:
	return of[_dice.randi() % of.size()]


## Whether a front of that kind can stand there without hiding any floor behind it.
func fits(piece: String, at: Vector3, side: String) -> bool:
	var back := Vector3(0, 0, -1) if side == "N" else Vector3(1, 0, 0)
	for reach: Array in TownLayout.HEIGHTS.get(piece, [[0.3, 3.0]]):
		if reach[1] > clear_height(at + back * reach[0]) + SLACK:
			return false
	return true


## How tall a thing at that spot may be before the camera, looking over it, loses sight of floor.
func clear_height(at: Vector3) -> float:
	var step := 0.25
	var d := 0.7
	while d < 16.0:
		var p := Vector2(at.x, at.z) + Vector2(0.7071, -0.7071) * d
		for f in def.floors:
			if f.has_point(p):
				return d
		d += step
	return 16.0


# The corners of the quays, where the camera sees round them: a pier down into the water.
func _turn_corners() -> void:
	for i in def.rooms.size():
		var r: Rect2 = def.rooms[i].rect
		_room = i
		for at: Vector2 in [Vector2(r.position.x - 0.3, r.end.y + 0.3), Vector2(r.position.x - 0.3, r.position.y - 0.3), Vector2(r.end.x + 0.3, r.end.y + 0.3)]:
			put(look.style(def, i).pier, Vector3(at.x, 0, at.y))


# ---------- doorways

# A lantern on the tall side of each doorway, where it hides nothing, and piers at its corners.
func _hang_doors() -> void:
	for i in def.doors.size():
		var d: Dictionary = def.doors[i]
		var r: Rect2 = d.rect
		_room = d.a
		var style := look.style(def, d.a)
		var a: Rect2 = def.rooms[d.a].rect
		var b: Rect2 = def.rooms[d.b].rect
		var upright := false
		for f: Rect2 in [a, b]:
			if is_equal_approx(f.end.y, r.position.y) or is_equal_approx(f.position.y, r.end.y):
				upright = true
		if upright:
			put("lamp_wall", Vector3(r.end.x, 0, r.get_center().y), -90)
			for at: Vector2 in [Vector2(r.end.x + 0.3, r.end.y - 0.3), Vector2(r.position.x - 0.3, r.position.y + 0.3), Vector2(r.position.x - 0.3, r.end.y - 0.3)]:
				put(style.pier, Vector3(at.x, 0, at.y))
		else:
			put("lamp_wall", Vector3(r.get_center().x, 0, r.position.y), 0)
			for at: Vector2 in [Vector2(r.position.x + 0.3, r.position.y - 0.3), Vector2(r.position.x + 0.3, r.end.y + 0.3), Vector2(r.end.x - 0.3, r.end.y + 0.3)]:
				put(style.pier, Vector3(at.x, 0, at.y))


## What a pillar looks like: the name of its piece and how far it is turned.
func pillar_look(i: int) -> Array:
	return TownLayout.PILLARS[i] if i < TownLayout.PILLARS.size() else ["", 0.0]


# The pillars themselves are drawn by whoever makes them solid, since they can fall; their lamps
# and their shade are painted here.
func _shade_pillars() -> void:
	for i in def.pillars.size():
		var kind := pillar_look(i)
		var where := Transform3D(Basis(Vector3.UP, deg_to_rad(kind[1])), def.pillars[i].pos)
		_room = maxi(def.room_at(def.pillars[i].pos), 0)
		for l: Array in TownLayout.LIGHTS.get(kind[0], []):
			lamp(where * (l[0] as Vector3), l[1], l[2], l[3] if l.size() > 3 else Color("f2b24c"), l[4] if l.size() > 4 else 1.0)
		var mesh := TownKit.piece(kind[0])
		if mesh:
			var many := MultiMesh.new()
			many.transform_format = MultiMesh.TRANSFORM_3D
			many.mesh = mesh
			many.instance_count = 1
			many.set_instance_transform(0, where)
			ground.shade_of(many)


## Draws one piece by itself, for things that come and go: a pillar, a gate, a lamp.
func single(piece: String) -> MeshInstance3D:
	if piece == "":
		piece = "post_corner"
	var mesh := TownKit.piece(piece)
	if mesh == null:
		return null
	var node := MeshInstance3D.new()
	node.mesh = mesh
	for i in mesh.get_surface_count():
		var own := mesh.surface_get_material(i)
		mesh.surface_set_material(i, _cut if own and own.resource_name == "cut" or own == _cut else _town)
	return node


func open_gate(_gate: int) -> void:
	look.gate_opens(self)


# ---------- the drowned town

## Fills the open water with roofs, wrecks and piles, wherever they would hide no floor.
func drown() -> void:
	var bounds := def.floors[0]
	for f in def.floors:
		bounds = bounds.merge(f)
	bounds = bounds.grow(13.0)
	var bag: Array = []
	for d: Array in TownLayout.DROWNED:
		for i in d[3]:
			bag.append(d)
	for i in 1500:
		var d: Array = bag[_dice.randi() % bag.size()]
		var at := Vector3(_dice.randf_range(bounds.position.x, bounds.end.x), 0, _dice.randf_range(bounds.position.y, bounds.end.y))
		var land := INF
		var nearest := 0
		for r in def.floors.size():
			var gap := Vector2(at.x, at.z).distance_to(Vector2(at.x, at.z).clamp(def.floors[r].position, def.floors[r].end))
			if gap < land:
				land = gap
				nearest = r
		if land < d[1] * 0.75 + 0.9 or land > 24.0 or d[2] > clear_height(at) - d[1] * 0.8:
			continue
		if taken.any(func(t: Vector3) -> bool: return Vector2(t.x - at.x, t.z - at.z).length() < t.y + d[1] + 0.8):
			continue
		taken.append(Vector3(at.x, d[1], at.z))
		_room = nearest if nearest < def.rooms.size() else def.doors[nearest - def.rooms.size()].a
		put(d[0], at, _dice.randf_range(0, 360), Color.WHITE, Vector3.ONE * _dice.randf_range(0.85, 1.1))


# ---------- the sanctuary lamps

const LAMP := "res://assets/props/lamp.glb"

# One stands in the wall's shadow by each spot a beaten party starts again from. It is lit when
# its boss is at rest.
func _light_sanctuaries() -> void:
	if not ResourceLoader.exists(LAMP):
		return
	for l in def.lamps:
		var stand: Node3D = (load(LAMP) as PackedScene).instantiate()
		stand.position = look.lamp_spot(self, l)
		stand.rotation.y = deg_to_rad(-45)
		add_child(stand)
		var glow := MeshInstance3D.new()
		glow.mesh = TownKit.quad()
		glow.material_override = _halo
		glow.position = stand.position + Vector3(0, 1.0, 0)
		add_child(glow)
		_boss_lamps.append({"pos": stand.position, "stand": stand, "glow": glow, "lit": true, "pack": l.pack})
		set_lamp(_boss_lamps.size() - 1, false)


## Shows a sanctuary lamp lit or not.
func set_lamp(i: int, lit: bool) -> void:
	if i >= _boss_lamps.size() or _boss_lamps[i].lit == lit:
		return
	var l := _boss_lamps[i]
	l.lit = lit
	(l.glow as Node3D).visible = lit
	for part: MeshInstance3D in (l.stand as Node3D).find_children("*", "MeshInstance3D", true, false):
		for s in part.mesh.get_surface_count():
			var mat := part.mesh.surface_get_material(s).duplicate() as StandardMaterial3D
			mat.emission_energy_multiplier = 2.2 if lit else 0.0
			part.set_surface_override_material(s, mat)
	if lit:
		var at: Vector3 = l.pos + Vector3(0, 1.0, 0)
		ground.pool(at, 13.0, 1.0)
		_lamps.append({"at": at, "color": Color("ffc870"), "r": 13.0, "s": 1.2})
		ground._paint_pools()


## Every lamp, for the weather to choose the nearest from.
func lamps() -> Array[Dictionary]:
	return _lamps


## One thing in each of the town's materials, drawn small at that spot, to be freed a few frames later.
func warm_up(at: Vector3) -> Array[Node]:
	var made: Array[Node] = []
	for mat: ShaderMaterial in _mats + [_halo, motes.air] + weather.materials():
		var one := MeshInstance3D.new()
		var quad := QuadMesh.new()
		quad.size = Vector2.ONE * 0.02
		one.mesh = quad
		one.material_override = mat
		add_child(one)
		one.global_position = at
		made.append(one)
	return made
