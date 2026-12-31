class_name TownKit
extends RefCounted

# Tollhaven's models and painted surfaces, read once and shared. Every model in assets/town/*.glb
# is one piece, known by its name; tools/art/town makes them. A piece wears at most two
# materials, `town` for what is solid and `cut` for what has holes, and every piece wears the
# same two, so a whole room is a handful of draws.

const FOLDER := "res://assets/town/"
const SETS: Array[String] = ["common", "market", "nets", "custom", "yards", "light"]
const SURFACES := FOLDER + "surfaces.png"
const CUTOUTS := FOLDER + "cutouts.png"
const NOISE := FOLDER + "noise.png"
## The painted surfaces, by the layer they are in the sheet.
const LAYERS: Array[String] = ["paint", "planks", "wood", "cobble", "flags", "ashlar", "plaster", "shingle",
	"boards", "deck", "metal", "cloth", "crust", "silt", "brick", "rope"]

static var _pieces := {}  # name -> Mesh
static var _quad: ArrayMesh


## The files it needs, for whoever wants them read before the level is built.
static func files() -> Array[String]:
	var out: Array[String] = [SURFACES, CUTOUTS, NOISE]
	for s in SETS:
		out.append(FOLDER + s + ".glb")
	return out.filter(func(path: String) -> bool: return ResourceLoader.exists(path))


static func at_hand() -> bool:
	return ResourceLoader.exists(SURFACES) and ResourceLoader.exists(FOLDER + "common.glb")


## A piece's mesh by name, or null if there is no such piece.
static func piece(name: String) -> ArrayMesh:
	if _pieces.is_empty():
		for s in SETS:
			var path := FOLDER + s + ".glb"
			if not ResourceLoader.exists(path):
				continue
			var scene: Node = (load(path) as PackedScene).instantiate()
			for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
				_pieces[String(part.name)] = part.mesh
			scene.free()
	return _pieces.get(name)


static func names() -> Array:
	piece("")
	return _pieces.keys()


## A square a metre across, white at its corners: without that the web's renderer would give copies
## of it no colour of their own.
static func quad() -> ArrayMesh:
	if _quad == null:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for uv: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			st.set_color(Color.WHITE)
			st.set_uv(uv)
			st.add_vertex(Vector3(uv.x - 0.5, 0.5 - uv.y, 0))
		_quad = st.commit()
	return _quad


static func layer(surface: String) -> int:
	return LAYERS.find(surface)
