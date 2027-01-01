class_name SightBlocks
extends RefCounted

# The boxes the camera may not go through: the walls and houses as they look, which is not how the
# rules have them. A wall that stops an arrow at three metres may have a house nine metres tall on
# it. Nothing in the rules reads this, and the camera reads nothing else.

const CELL := 8.0
## How near the camera comes to the side of a box.
const SKIN := 0.28

var boxes: Array[AABB] = []
var _cells := {}  # Vector2i -> [index into boxes, ...]


func add(box: AABB) -> void:
	var i := boxes.size()
	var b := box.abs()
	# the sides are kept at arm's length, the top is not: it looks over a low wall from close by
	b.position -= Vector3(SKIN, 0, SKIN)
	b.size += Vector3(SKIN * 2.0, 0, SKIN * 2.0)
	boxes.append(b)
	for x in range(floori(b.position.x / CELL), floori(b.end.x / CELL) + 1):
		for z in range(floori(b.position.z / CELL), floori(b.end.z / CELL) + 1):
			var key := Vector2i(x, z)
			if not _cells.has(key):
				_cells[key] = PackedInt32Array()
			_cells[key].append(i)


## How far it is clear from a spot along a direction, up to `most` metres. A box that the spot is
## already inside is passed over.
func reach(from: Vector3, dir: Vector3, most: float) -> float:
	var to := from + dir * most
	var least := most
	var seen := {}
	for x in range(floori(minf(from.x, to.x) / CELL), floori(maxf(from.x, to.x) / CELL) + 1):
		for z in range(floori(minf(from.z, to.z) / CELL), floori(maxf(from.z, to.z) / CELL) + 1):
			for i: int in _cells.get(Vector2i(x, z), PackedInt32Array()):
				if seen.has(i):
					continue
				seen[i] = true
				var b := boxes[i]
				if b.has_point(from):
					continue
				var hit: Variant = b.intersects_segment(from, to)
				if hit != null:
					least = minf(least, from.distance_to(hit))
	return maxf(least - 0.05, 0.05)


## Whether a spot is inside a box.
func covers(at: Vector3) -> bool:
	for i: int in _cells.get(Vector2i(floori(at.x / CELL), floori(at.z / CELL)), PackedInt32Array()):
		if boxes[i].has_point(at):
			return true
	return false
