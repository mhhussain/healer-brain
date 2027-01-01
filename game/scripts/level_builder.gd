class_name LevelBuilder
extends Node3D

# Builds a level from its description: floor, walls and pillars with collision, and the
# navigation mesh the AI walks on. It also answers the rules' questions about the place.
#
# What stands and where comes from the description alone. How it looks comes from the room
# pieces in assets/kit: each rectangle of floor or wall is laid with as many pieces as fit,
# stretched a little so they fill it exactly. Without the pieces it is drawn as grey boxes.

const GRID := preload("res://shaders/grid.gdshader")
const PILLAR := preload("res://shaders/kit_pillar.gdshader")
const SEA := preload("res://shaders/abbey_sea.gdshader")
const GLOW := preload("res://shaders/glow.gdshader")
const HALO := preload("res://shaders/town/halo.gdshader")
const TORCHLIGHT := Color("ff9c3f")
## What lies drowned off the Abbey's open side: borrowed from Tollhaven, and drawn as dark shapes.
const WRECKAGE := "res://assets/town/common.glb"
const KIT := "res://assets/kit/"
# a unit's half-width, kept clear of walls by the navigation mesh
const AGENT_RADIUS := 0.5
# line of sight is judged at about chest height, so low kerbs and crates do not block it
const EYE := Vector3(0, 1.3, 0)
const KNEE := Vector3(0, 0.5, 0)
const WALLS := 1

# every room piece the builder may ask for
const PIECES := ["floor_tile_large", "wall", "barrier", "pillar", "box_large", "torch_mounted",
	"banner_patternA_blue", "banner_shield_white", "banner_patternB_green"]

## Draw the place with the room pieces. Off, it is the grey boxes with a metre grid.
@export var dressed := true
## How long a floor tile or a piece of wall is made, in metres, before it is fitted.
@export var piece_length := 2.4
## Walls lower than this are drawn as kerbs.
@export var kerb_below := 1.5
## Walls that are no kerb are drawn this tall, whatever the rules make of them: the camera stands
## among them, and a real wall goes over your head.
@export var wall_looks := 6.4
## Metres between the torches along a back wall.
@export var torch_every := 7.0
## The floor is painted a little darker and cooler than the walls, so that figures, rings and
## warnings stand out against it.
@export var floor_tint := Color(0.66, 0.74, 0.8)

var def: LevelDef
## The harbour town's own dressing, for Tollhaven; null anywhere else.
var town: Town
## What the camera may not go through: the place as it looks, not as it plays.
var sight := SightBlocks.new()

var _region: NavigationRegion3D
var _pillars: Array[StaticBody3D] = []
var _gates := {}  # gate -> the barrier across its doorway
var _wall_mat: StandardMaterial3D
var _pillar_mat: StandardMaterial3D
var _kit_mat: StandardMaterial3D
var _floor_mat: StandardMaterial3D
var _open_mat: ShaderMaterial  # for pillars, which open where they are in the way
var _torches: Array[Vector3] = []
var _glow_mat: ShaderMaterial
var _halo_mat: ShaderMaterial
var _pieces := {}  # piece name -> {"mesh": Mesh, "size": Vector3, "low": Vector3}, or null


func build(level: LevelDef) -> void:
	def = level
	_wall_mat = StandardMaterial3D.new()
	_wall_mat.albedo_color = Color(0.5, 0.52, 0.56)
	_pillar_mat = StandardMaterial3D.new()
	_pillar_mat.albedo_color = Color(0.44, 0.4, 0.36)
	var floor_mat := ShaderMaterial.new()
	floor_mat.shader = GRID
	# every piece is painted from the kit's one colour image
	if dressed and ResourceLoader.exists(KIT + "dungeon_texture.png"):
		_kit_mat = StandardMaterial3D.new()
		_kit_mat.albedo_texture = load(KIT + "dungeon_texture.png")
		_kit_mat.roughness = 1.0
		_floor_mat = _kit_mat.duplicate()
		_floor_mat.albedo_color = floor_tint
		_open_mat = ShaderMaterial.new()
		_open_mat.shader = PILLAR
		_open_mat.set_shader_parameter("paint", _kit_mat.albedo_texture)
	# Tollhaven has a look of its own: here its walls and pillars are only made solid
	if dressed and def.id == "tollhaven" and TownKit.at_hand():
		town = Town.new()
		town.name = "Town"
		add_child(town)
		town.sight = sight
		town.build(def)
	else:
		_pour_sea()

	for f in def.floors:
		if town or _lay_floor(f, 0.0):
			continue
		var slab := BoxMesh.new()
		slab.size = Vector3(f.size.x, 0.5, f.size.y)
		var floor_part := MeshInstance3D.new()
		floor_part.mesh = slab
		floor_part.material_override = floor_mat
		floor_part.position = Vector3(f.get_center().x, -0.25, f.get_center().y)
		add_child(floor_part)

	for w in def.walls:
		var r: Rect2 = w.rect
		var box := BoxShape3D.new()
		box.size = Vector3(r.size.x, w.height, r.size.y)
		var block: BoxMesh = null
		if not town and w.height >= kerb_below:
			sight.add(AABB(Vector3(r.position.x, 0, r.position.y), Vector3(r.size.x, wall_looks if _kit_mat else w.height, r.size.y)))
		if not town and not _raise_wall(r, w.height):
			block = BoxMesh.new()
			block.size = box.size
		_solid(box, block, _wall_mat, Vector3(r.get_center().x, w.height / 2.0, r.get_center().y))

	for p in def.pillars:
		var round := CylinderShape3D.new()
		round.radius = p.r
		round.height = p.height
		var column: Mesh = null
		var stone := _piece("pillar") if town == null else {}
		if stone.is_empty() and town == null:
			var drum := CylinderMesh.new()
			drum.top_radius = p.r
			drum.bottom_radius = p.r
			drum.height = p.height
			drum.radial_segments = 20
			column = drum
		var body := _solid(round, column, _pillar_mat, p.pos + Vector3(0, p.height / 2.0, 0))
		if not stone.is_empty():
			# square, and a little inside the round shape that blocks the way
			var look := MeshInstance3D.new()
			look.mesh = stone.mesh
			look.material_override = _open_mat
			look.scale = Vector3(p.r * 1.85 / stone.size.x, p.height / stone.size.y, p.r * 1.85 / stone.size.z)
			look.position.y = -p.height / 2.0
			body.add_child(look)
		if town:
			var shape: Array = town.pillar_look(_pillars.size())
			var look := town.single(shape[0], true)
			if look:
				look.position.y = -p.height / 2.0
				look.rotation.y = deg_to_rad(shape[1])
				body.add_child(look)
		body.set_meta("pillar", _pillars.size())
		_pillars.append(body)

	for i in def.gates.size():
		_bar(i)
	if not town:
		_light_torches()
		_drown()

	_region = NavigationRegion3D.new()
	add_child(_region)
	_bake()


# Open water on every side, as far as the mist lets you see.
func _pour_sea() -> void:
	var land := def.floors[0]
	for f in def.floors:
		land = land.merge(f)
	var mat := ShaderMaterial.new()
	mat.shader = SEA
	mat.set_shader_parameter("noise", load("res://assets/town/noise.png"))
	mat.set_shader_parameter("land", Vector4(land.position.x - 0.6, land.position.y - 0.6, land.end.x + 0.6, land.end.y + 0.6))
	var plane := PlaneMesh.new()
	plane.size = land.size + Vector2.ONE * 280.0
	var water := MeshInstance3D.new()
	water.name = "Sea"
	water.mesh = plane
	water.material_override = mat
	water.position = Vector3(land.get_center().x, -1.0, land.get_center().y)
	add_child(water)


## Where the hero's chest is, so that a pillar in the way of the camera can open.
func hero_stands(at: Vector3) -> void:
	if town:
		town.hero_stands(at)
	elif _open_mat:
		_open_mat.set_shader_parameter("hero_at", at)


# A shut gate: a barrier across the middle of its doorway, which blocks the way and the view.
# The floor under it is in the navigation mesh all the same, so that opening it needs no new
# mesh; nobody is sent through a gate that is shut.
func _bar(gate: int) -> void:
	var door: Rect2 = def.doors[def.gates[gate].door].rect
	var room: Rect2 = def.rooms[def.doors[def.gates[gate].door].a].rect
	var upright := is_equal_approx(room.end.y, door.position.y) or is_equal_approx(room.position.y, door.end.y)
	var r := Rect2(door.position.x, door.get_center().y - 0.3, door.size.x, 0.6) if upright \
		else Rect2(door.get_center().x - 0.3, door.position.y, 0.6, door.size.y)
	var tall := 2.6
	var box := BoxShape3D.new()
	box.size = Vector3(r.size.x, tall, r.size.y)
	var piece := _piece("wall")
	var block: BoxMesh = null
	if piece.is_empty():
		block = BoxMesh.new()
		block.size = box.size
	var body := _solid(box, block, _wall_mat, Vector3(r.get_center().x, tall / 2.0, r.get_center().y))
	var leaves := town.single("mole_gate") if town else null
	if leaves:
		leaves.position.y = -tall / 2.0
		body.add_child(leaves)
	elif not piece.is_empty():
		# drawn by the same means as every wall, so no new shader, and hung on the barrier so
		# that it goes when the barrier does
		var before := get_child_count()
		_row(piece, r, tall)
		var look := get_child(before)
		remove_child(look)
		body.add_child(look)
		look.position = -body.position
	_gates[gate] = body


## A gate has opened: its barrier goes.
func open_gate(gate: int) -> void:
	var body: Node = _gates.get(gate)
	if body:
		_gates.erase(gate)
		body.queue_free()
		if town:
			town.open_gate(gate)


func gate_shut(gate: int) -> bool:
	return _gates.has(gate)


# ---------- dressing the place with the room pieces

## The files the room pieces are in, for whoever wants them read before the level is built.
static func piece_files() -> Array[String]:
	var files: Array[String] = [KIT + "dungeon_texture.png"]
	for piece: String in PIECES:
		files.append(KIT + piece + ".glb")
	files = files.filter(func(path: String) -> bool: return ResourceLoader.exists(path))
	if Run.place == "tollhaven":
		files.append_array(TownKit.files())
	else:
		files.append(WRECKAGE)
	return files


## One of each room piece, drawn singly at that spot, to be freed a few frames later. See
## Run.warm_up: a piece drawn alone and the same piece drawn in hundreds are two shaders.
func warm_up(at: Vector3) -> Array[Node]:
	var made: Array[Node] = []
	for name: String in PIECES:
		var piece := _piece(name)
		if piece.is_empty():
			continue
		var one := MeshInstance3D.new()
		one.mesh = piece.mesh
		one.material_override = _kit_mat
		one.scale = Vector3.ONE * 0.01
		add_child(one)
		one.global_position = at
		made.append(one)
		_copies(piece, [Transform3D(Basis.from_scale(Vector3.ONE * 0.01), at)])
		made.append(get_child(get_child_count() - 1))
	for mat: Material in [_glow_mat, _halo_mat]:
		if mat:
			var spot := MeshInstance3D.new()
			spot.mesh = TownKit.quad()
			spot.material_override = mat
			spot.scale = Vector3.ONE * 0.01
			add_child(spot)
			spot.global_position = at
			made.append(spot)
	if _open_mat and not _piece("pillar").is_empty():
		var one := MeshInstance3D.new()
		one.mesh = _piece("pillar").mesh
		one.material_override = _open_mat
		one.scale = Vector3.ONE * 0.01
		add_child(one)
		one.global_position = at
		made.append(one)
	if town:
		made.append_array(town.warm_up(at))
	return made


# A room piece by name: its mesh, how big it is, and its lowest corner. Empty if there is none.
func _piece(piece: String) -> Dictionary:
	if _kit_mat == null:
		return {}
	if not _pieces.has(piece):
		_pieces[piece] = {}
		var path := KIT + piece + ".glb"
		if ResourceLoader.exists(path):
			var scene: Node = (load(path) as PackedScene).instantiate()
			var parts := scene.find_children("*", "MeshInstance3D", true, false)
			var part := (scene if scene is MeshInstance3D else parts[0] if not parts.is_empty() else null) as MeshInstance3D
			if part:
				var box := part.mesh.get_aabb()
				_pieces[piece] = {"mesh": part.mesh, "size": box.size, "low": box.position}
			scene.free()
	return _pieces[piece]


# Many copies of one piece, drawn as one thing.
func _copies(piece: Dictionary, places: Array[Transform3D], mat: Material = null) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = piece.mesh
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform(i, places[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = mat if mat else _kit_mat
	add_child(node)


# Lays tiles over a rectangle of floor, with their tops at that height.
func _lay_floor(f: Rect2, top: float) -> bool:
	var tile := _piece("floor_tile_large")
	if tile.is_empty() or f.size.x <= 0.0 or f.size.y <= 0.0:
		return false
	var nx := maxi(1, roundi(f.size.x / piece_length))
	var nz := maxi(1, roundi(f.size.y / piece_length))
	var step := Vector2(f.size.x / nx, f.size.y / nz)
	var grow := Vector3(step.x / tile.size.x, piece_length / tile.size.x, step.y / tile.size.z)
	var places: Array[Transform3D] = []
	for ix in nx:
		for iz in nz:
			var at := Vector3(f.position.x + (ix + 0.5) * step.x, top - (tile.low.y + tile.size.y) * grow.y, f.position.y + (iz + 0.5) * step.y)
			# every other tile is turned half round, so the pattern repeats less
			var turned := (ix * 7 + iz * 13) % 3 == 0
			places.append(Transform3D(Basis.from_scale(grow).rotated(Vector3.UP, PI if turned else 0.0), at))
	_copies(tile, places, _floor_mat)
	return true


# Draws a wall's box with pieces. A thin wall is one row of pieces, or of kerb if it is low; a
# small square one is a crate; a thick one is a ring of wall with a tiled top.
func _raise_wall(r: Rect2, tall: float) -> bool:
	var thin := minf(r.size.x, r.size.y)
	if maxf(r.size.x, r.size.y) <= 1.6:
		var crate := _piece("box_large")
		if crate.is_empty():
			return false
		var grow := Vector3(r.size.x / crate.size.x, tall / crate.size.y, r.size.y / crate.size.z)
		_copies(crate, [Transform3D(Basis.from_scale(grow), Vector3(r.get_center().x, 0, r.get_center().y))])
		return true
	var piece := _piece("barrier" if tall < kerb_below else "wall")
	if piece.is_empty():
		return false
	if tall >= kerb_below:
		tall = wall_looks
	if thin <= 1.0:
		_row(piece, r, tall)
		if tall >= kerb_below and r.size.x > r.size.y:
			_hang(r, 3.0)
		return true
	var t := minf(0.6, thin / 2.0)
	_row(piece, Rect2(r.position.x, r.position.y, r.size.x, t), tall)
	_row(piece, Rect2(r.position.x, r.end.y - t, r.size.x, t), tall)
	_row(piece, Rect2(r.position.x, r.position.y + t, t, r.size.y - 2 * t), tall)
	_row(piece, Rect2(r.end.x - t, r.position.y + t, t, r.size.y - 2 * t), tall)
	_lay_floor(r.grow(-t * 0.5), tall - 0.06)
	return true


# One row of pieces filling a thin rectangle, along whichever way it is longer.
func _row(piece: Dictionary, r: Rect2, tall: float) -> void:
	var along_x := r.size.x >= r.size.y
	var length := r.size.x if along_x else r.size.y
	var thick := r.size.y if along_x else r.size.x
	if length <= 0.0 or thick <= 0.0:
		return
	var n := maxi(1, roundi(length / piece_length))
	# a tall wall is laid in courses, so that its stones keep their shape
	var courses := maxi(1, roundi(tall / 3.2))
	var grow := Vector3(length / n / piece.size.x, tall / courses / piece.size.y, thick / piece.size.z)
	var places: Array[Transform3D] = []
	for i in n * courses:
		var along := (i % n + 0.5) * length / n
		var up := floorf(float(i) / n) * tall / courses
		var at := Vector3(r.position.x + along, up, r.get_center().y) if along_x else Vector3(r.get_center().x, up, r.position.y + along)
		places.append(Transform3D(Basis.from_scale(grow).rotated(Vector3.UP, 0.0 if along_x else PI / 2), at))
	_copies(piece, places)


# Torches and banners along the near face of a back wall. They are for show: nothing stands
# on the floor, so nothing is in the way.
func _hang(r: Rect2, tall: float) -> void:
	var torch := _piece("torch_mounted")
	var banners: Array[Dictionary] = []
	for b: String in PIECES.filter(func(piece: String) -> bool: return piece.begins_with("banner")):
		if not _piece(b).is_empty():
			banners.append(_piece(b))
	var n := int(r.size.x / torch_every)
	if n < 1:
		return
	var gap := r.size.x / n
	var torches: Array[Transform3D] = []
	var size := Basis.from_scale(Vector3.ONE * 1.3)
	for i in n:
		var x := r.position.x + (i + 0.5) * gap
		torches.append(Transform3D(size, Vector3(x, tall * 0.5, r.end.y)))
		if not banners.is_empty() and i + 1 < n:
			# a banner hangs half way to the next torch
			var banner := banners[i % banners.size()]
			var drop: float = tall * 0.92 - (banner.low.y + banner.size.y) * 0.7
			_copies(banner, [Transform3D(Basis.from_scale(Vector3.ONE * 0.7), Vector3(x + gap / 2, drop, r.end.y - banner.low.z * 0.7 + 0.02))])
	if not torch.is_empty():
		_copies(torch, torches)
		for t in torches:
			_torches.append(t.origin + Vector3(0, 0.75, 0.42))


# A flame at each torch, and its light on the wall behind and the floor below. It is painted light:
# the engine allows few real ones.
func _light_torches() -> void:
	if _torches.is_empty():
		return
	_glow_mat = ShaderMaterial.new()
	_glow_mat.shader = GLOW
	_halo_mat = ShaderMaterial.new()
	_halo_mat.shader = HALO
	var flames: Array[Transform3D] = []
	var patches: Array[Transform3D] = []
	for t in _torches:
		flames.append(Transform3D(Basis.from_scale(Vector3.ONE * 1.5), t))
		patches.append(Transform3D(Basis.from_scale(Vector3(7.0, 6.4, 1.0)), t + Vector3(0, 0.3, -0.30)))
		patches.append(Transform3D(Basis(Vector3.RIGHT, -PI / 2) * Basis.from_scale(Vector3(9.0, 8.0, 1.0)), Vector3(t.x, 0.025, t.z + 1.6)))
	_glows(flames, _halo_mat, TORCHLIGHT)
	_glows(patches, _glow_mat, TORCHLIGHT * 0.36)


func _glows(places: Array[Transform3D], mat: Material, color: Color) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = TownKit.quad()
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform(i, places[i])
		many.set_instance_color(i, color)
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


# Dark shapes in the water off the open side, for the eye to rest on.
func _drown() -> void:
	if _kit_mat == null or not ResourceLoader.exists(WRECKAGE):
		return
	var land := def.floors[0]
	for f in def.floors:
		land = land.merge(f)
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color("2c4a50")
	dark.vertex_color_use_as_albedo = true
	dark.roughness = 1.0
	var dice := RandomNumberGenerator.new()
	dice.seed = 1889
	var scene: Node = (load(WRECKAGE) as PackedScene).instantiate()
	var places := {}
	var kinds := ["sunk_church", "wreck", "masts", "smack", "sunk_house_a", "sunk_house_b", "rocks", "piles", "masts", "sunk_house_b"]
	var x := land.position.x - 20.0
	while x < land.end.x + 20.0:
		var kind: String = kinds[dice.randi() % kinds.size()]
		if not places.has(kind):
			places[kind] = []
		var at := Vector3(x, 0.1, land.end.y + dice.randf_range(10.0, 46.0))
		places[kind].append(Transform3D(Basis(Vector3.UP, dice.randf_range(0, TAU)) * Basis.from_scale(Vector3.ONE * dice.randf_range(0.9, 1.4)), at))
		x += dice.randf_range(5.0, 11.0)
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		if places.has(String(part.name)):
			var list: Array[Transform3D] = []
			list.assign(places[String(part.name)])
			_copies({"mesh": part.mesh}, list, dark)
	scene.free()


func _solid(shape: Shape3D, mesh: Mesh, mat: Material, at: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = WALLS
	body.collision_mask = 0
	var hull := CollisionShape3D.new()
	hull.shape = shape
	body.add_child(hull)
	if mesh:
		var look := MeshInstance3D.new()
		look.mesh = mesh
		look.material_override = mat
		body.add_child(look)
	body.position = at
	add_child(body)
	return body


# The navigation mesh is made from the description, not from the meshes: the floor rectangles
# are walkable, and each wall and standing pillar is cut out with a unit's half-width to spare.
func _bake() -> void:
	var nav := NavigationMesh.new()
	nav.agent_radius = AGENT_RADIUS
	nav.agent_height = 2.0
	nav.agent_max_climb = 0.25
	nav.cell_size = 0.25
	nav.cell_height = 0.25
	var src := NavigationMeshSourceGeometryData3D.new()
	for f in def.floors:
		var a := Vector3(f.position.x, 0, f.position.y)
		var b := Vector3(f.end.x, 0, f.position.y)
		var c := Vector3(f.end.x, 0, f.end.y)
		var d := Vector3(f.position.x, 0, f.end.y)
		src.add_faces(PackedVector3Array([a, b, c, a, c, d]), Transform3D.IDENTITY)
	for w in def.walls:
		var r: Rect2 = w.rect
		src.add_projected_obstruction(PackedVector3Array([
			Vector3(r.position.x, 0, r.position.y), Vector3(r.end.x, 0, r.position.y),
			Vector3(r.end.x, 0, r.end.y), Vector3(r.position.x, 0, r.end.y)]), 0.0, w.height, false)
	for i in def.pillars.size():
		if not is_standing(i):
			continue
		var p: Dictionary = def.pillars[i]
		var ring := PackedVector3Array()
		for k in 12:
			var turn := k / 12.0 * TAU
			ring.append(p.pos + Vector3(cos(turn), 0, sin(turn)) * p.r)
		src.add_projected_obstruction(ring, 0.0, p.height, false)
	NavigationServer3D.bake_from_source_geometry_data(nav, src)
	_region.navigation_mesh = nav
	NavigationServer3D.map_force_update(get_world_3d().navigation_map)


## How many walkable polygons the navigation mesh has; none means it failed to build.
func nav_polygons() -> int:
	return _region.navigation_mesh.get_polygon_count()


# ---------- what the rules ask about the place

## The way to walk from one spot to another, as corners to pass. Empty if there is none.
func path(from: Vector3, to: Vector3) -> PackedVector3Array:
	if not _nav_ready():
		return PackedVector3Array()
	return NavigationServer3D.map_get_path(get_world_3d().navigation_map, from, to, true)


func can_stand(p: Vector3) -> bool:
	if not _nav_ready():
		return def.can_stand(p, AGENT_RADIUS)
	var on := NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, p)
	return Combat.flat(on, p) < 0.3


# The engine takes a frame to take in a new navigation mesh; until then it cannot be asked.
func _nav_ready() -> bool:
	return NavigationServer3D.map_get_iteration_id(get_world_3d().navigation_map) > 0


func sees(a: Vector3, b: Vector3) -> bool:
	return _ray(a + EYE, b + EYE).is_empty()


func clear_walk(a: Vector3, b: Vector3) -> bool:
	return _ray(a + KNEE, b + KNEE).is_empty()


## Which pillar stands between two spots, or -1.
func pillar_between(a: Vector3, b: Vector3) -> int:
	var hit := _ray(a + EYE, b + EYE)
	if hit.is_empty() or not hit.collider.has_meta("pillar"):
		return -1
	return hit.collider.get_meta("pillar")


func _ray(from: Vector3, to: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, WALLS))


# ---------- pillars that fall

func is_standing(i: int) -> bool:
	return i >= _pillars.size() or _pillars[i].visible


func destroy_pillar(i: int) -> void:
	if i < 0 or i >= _pillars.size() or not _pillars[i].visible:
		return
	_stand(i, false)
	_bake()


func restore_pillars() -> void:
	var changed := false
	for i in _pillars.size():
		if not _pillars[i].visible:
			_stand(i, true)
			changed = true
	if changed:
		_bake()


func _stand(i: int, up: bool) -> void:
	_pillars[i].visible = up
	_pillars[i].collision_layer = WALLS if up else 0
