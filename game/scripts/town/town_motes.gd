class_name TownMotes
extends RefCounted

# What moves in the air over Tollhaven: embers and smoke from whatever burns, drips from the
# walls, dust and sawdust in the light, and gulls. The graphics card moves all of it; this only
# says where each begins.

enum {EMBER, SMOKE, DRIP, DUST}

const SHADER := preload("res://shaders/town/mote.gdshader")
const GULL := preload("res://shaders/town/gull.gdshader")

const FIRE := Color(1.0, 0.48, 0.14, 1.0)
const WITCH := Color(0.30, 1.0, 0.86, 0.8)
const SOOT := Color(0.34, 0.37, 0.37, 0.62)
const STEAM := Color(0.50, 0.60, 0.57, 0.45)
## What pieces give off: what it is, from where, how many, and its colour.
const FROM := {
	"smoke_oven": [[EMBER, Vector3(-0.82, 0.6, 0.2), 3, FIRE], [EMBER, Vector3(0.82, 0.6, 0.2), 3, FIRE], [SMOKE, Vector3(0, 5.7, -0.6), 5, SOOT]],
	"shed_forge": [[EMBER, Vector3(-0.6, 1.0, -1.0), 6, FIRE], [SMOKE, Vector3(-0.6, 5.6, -1.3), 5, SOOT]],
	"tar_pot": [[EMBER, Vector3(0, 0.3, 0.2), 2, FIRE], [SMOKE, Vector3(0, 0.9, 0), 3, SOOT]],
	"ash_grate": [[EMBER, Vector3(0, 0.05, 0), 3, FIRE]],
	"wall_vats": [[SMOKE, Vector3(-0.9, 1.4, -0.9), 2, STEAM], [SMOKE, Vector3(0.9, 1.4, -0.9), 2, STEAM]],
	"house_tall": [[SMOKE, Vector3(1.15, 7.3, -1.9), 5, SOOT]],
	"tenement": [[SMOKE, Vector3(-1.2, 9.3, -1.8), 4, SOOT]],
	"hask_bower": [[EMBER, Vector3(-2.2, 2.2, 0.35), 4, WITCH], [EMBER, Vector3(2.2, 2.2, 0.35), 4, WITCH]],
}
## The dust in each room's air: its colour, and how much. The rest have a little sea-mist.
const AIR := {
	"W2": [Color(0.75, 0.80, 0.72, 0.30), 46], "W3": [Color(1.0, 0.50, 0.20, 0.34), 60], "WB": [Color(0.42, 0.85, 0.72, 0.30), 46],
	"N2": [Color(1.0, 0.82, 0.50, 0.24), 40], "N3": [Color(0.75, 0.70, 0.62, 0.22), 36], "NB": [Color(0.80, 0.86, 1.0, 0.24), 46],
	"E1": [Color(1.0, 0.55, 0.24, 0.26), 36], "E2": [Color(0.95, 0.78, 0.48, 0.24), 36], "E3": [Color(1.0, 0.82, 0.45, 0.42), 80], "EB": [Color(1.0, 0.80, 0.52, 0.24), 50],
}

var air := ShaderMaterial.new()
var wing := ShaderMaterial.new()

var _dice := RandomNumberGenerator.new()
var _rooms := {}  # room -> [[at, size, tint, kind, seed, far, speed], ...]


func _init() -> void:
	_dice.seed = 404
	air.shader = SHADER


## What a piece that stands there gives off.
func from_piece(room: int, piece: String, where: Transform3D) -> void:
	for f: Array in FROM.get(piece, []):
		for i in f[2]:
			var seed: float = (i + _dice.randf() * 0.7) / float(f[2])
			var at: Vector3 = where * (f[1] as Vector3)
			if f[0] == EMBER:
				at += Vector3(_dice.randf_range(-0.2, 0.2), 0, _dice.randf_range(-0.2, 0.2))
				_add(room, at, _dice.randf_range(0.10, 0.17), f[3], EMBER, seed, _dice.randf_range(1.4, 2.8), _dice.randf_range(0.28, 0.5))
			else:
				_add(room, at, 1.5 if at.y > 3.0 else 0.9, f[3], SMOKE, seed, 3.6 if at.y > 3.0 else 1.7, 0.13)


## The air of a room: dust, and drips along the tall walls.
func fill(room: int, key: String, r: Rect2) -> void:
	var of: Array = AIR.get(key, [Color(0.62, 0.86, 0.86, 0.20), 28])
	for i in of[1]:
		var at := Vector3(_dice.randf_range(r.position.x, r.end.x), _dice.randf_range(0.4, 3.2), _dice.randf_range(r.position.y, r.end.y))
		_add(room, at, _dice.randf_range(0.05, 0.10), of[0], DUST, _dice.randf(), _dice.randf_range(0.4, 1.4), 0.0)
	for i in roundi((r.size.x + r.size.y) / 6.0):
		var along := _dice.randf()
		var at := Vector3(r.position.x + r.size.x * along, 2.7, r.position.y + 0.25) if i % 2 else Vector3(r.end.x - 0.25, 2.7, r.position.y + r.size.y * along)
		_add(room, at, 0.045, Color(0.55, 0.80, 0.86, 0.55), DRIP, _dice.randf(), 2.7, _dice.randf_range(0.32, 0.6))


func _add(room: int, at: Vector3, size: float, tint: Color, kind: int, seed: float, far: float, speed: float) -> void:
	if not _rooms.has(room):
		_rooms[room] = []
	_rooms[room].append([at, size, tint, kind, seed, far, speed])


## Draws them, each room's together.
func flush(into: Node3D) -> void:
	for room: int in _rooms:
		var list: Array = _rooms[room]
		var box := AABB(list[0][0], Vector3.ZERO)
		var many := _many(TownKit.quad())
		many.use_colors = true
		many.instance_count = list.size()
		for i in list.size():
			var m: Array = list[i]
			box = box.expand(m[0])
			many.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * m[1]), m[0]))
			many.set_instance_color(i, m[2])
			many.set_instance_custom_data(i, Color(m[3], m[4], m[5], m[6]))
		_show(into, many, air, box.grow(4.0), "Motes%d" % room)


## Gulls over the harbour, each on a circle round one of those spots.
func fly(into: Node3D, over: Array[Vector3]) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s: float in [-1.0, 1.0]:
		var wing_of := [Vector3(0, 0, 0.20), Vector3(0, 0, -0.16), Vector3(s * 0.42, 0, 0.16), Vector3(s * 0.42, 0, -0.06), Vector3(s * 0.92, 0, -0.10)]
		for k: int in [0, 1, 2, 2, 1, 3, 2, 3, 4]:
			st.set_color(Color(1.0 if k != 4 else 0.15, 0, 0))
			st.add_vertex(wing_of[k])
	for p: Vector3 in [Vector3(-0.07, 0.02, 0.05), Vector3(0.07, 0.02, 0.05), Vector3(0, 0.02, 0.40), Vector3(-0.07, 0.02, 0.05), Vector3(0.07, 0.02, 0.05), Vector3(0, 0.02, -0.42)]:
		st.set_color(Color(1, 0, 0))
		st.add_vertex(p)
	var many := _many(st.commit())
	many.instance_count = over.size()
	var box := AABB(over[0], Vector3.ZERO)
	for i in over.size():
		box = box.expand(over[i])
		many.set_instance_transform(i, Transform3D(Basis.IDENTITY, over[i]))
		many.set_instance_custom_data(i, Color(_dice.randf(), _dice.randf_range(5.0, 13.0), _dice.randf_range(0.16, 0.3) * (1 if i % 2 else -1), 0))
	_show(into, many, wing, box.grow(16.0), "Gulls")


func _many(mesh: Mesh) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = mesh
	return many


func _show(into: Node3D, many: MultiMesh, mat: Material, box: AABB, title: String) -> void:
	var node := MultiMeshInstance3D.new()
	node.name = title
	node.multimesh = many
	node.material_override = mat
	node.custom_aabb = box
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	into.add_child(node)
