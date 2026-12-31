class_name MapView
extends Control

# The dungeon seen from straight above, drawn as a sea chart from the level's own description:
# rooms, doorways, walls, pillars, lamps and packs in ink on paper, with the route laid over it. It
# reports clicks on packs and the dragging of the spot markers; the planner round it decides what
# they mean. The paper itself is whatever lies behind.
#
# A dungeon whose parts lie in one long line, as the Abbey's do, is folded: each part is a row of
# its own, one under the other, so that it fills the paper.
#
# The wheel zooms about the pointer. Dragging empty floor, or dragging with the right or
# middle button, moves the map.

## A pack was clicked. `fresh` is true with Shift held: start a new pull with it.
signal pack_clicked(pack: int, fresh: bool)
## A spot marker was dropped: on the floor at `at`, or off it (`placed` false) to clear it.
signal spot_dropped(place: int, at: Vector3, placed: bool)
## The pointer came onto a pack's ground, or left it (-1).
signal pack_hovered(pack: int)

## One colour a pull, by its place in the route; they come round again after the last.
const PULL_COLORS: Array[Color] = [
	Color("3f9bd1"), Color("e08a1e"), Color("c25a97"), Color("2f9e78"), Color("c9a51c"), Color("d5582a"),
	Color("8672e0"), Color("3fa9a0"), Color("db6d78"), Color("7fa63a"), Color("a9743f"), Color("6483c4"),
]
## What stands for each kind of enemy where there is no room for its likeness: a colour and a letter.
const ENEMY_MARKS := {
	"brute": [Color("b5651d"), "P"], "berserker": [Color("d9534f"), "F"], "hexer": [Color("9b6fd6"), "C"],
	"archer": [Color("4aa3a3"), "N"], "shaman": [Color("6fbf73"), "A"], "overseer": [Color("d4a72c"), "Pr"],
	"deckhand": [Color("7fa8cf"), "D"], "crier": [Color("e0b84f"), "T"], "mate": [Color("8d7f76"), "M"],
	"dredger": [Color("4f9f6e"), "G"],
}
const BOSS_MARK := [Color("e0503a"), "B"]
## How far out from its enemies a pull's outline runs, in metres.
const OUTLINE := 2.3
# the chart's inks
const LAND := Color("efe3bf")
const DOORWAY := Color("dccb9c")
const WALL := Color("4a3626")
const KERB := Color("8f7650")
const COAST := Color("7f9a94")
const WORDS := Color("4f3a26")
## How far round a pack's middle counts as the pack, in metres.
const PACK_REACH := 5.4
const MAX_ZOOM := 26.0
const MARKER := 14.0
## How wide the key is, down the left of the full chart.
const KEY := 262.0
## Metres between the rows of a folded dungeon.
const FOLD_GAP := 9.0

var def: LevelDef
var route: Route
## The pull being edited: its spots are the ones shown.
var current := 0
## The party, for the colours of the spot markers.
var party: Array[String] = []
## During a run: what is already dead is shown as done, and where everyone is.
var combat: Combat

## Only a picture of the route, as on the start screen: no key, no names, no spots.
var small := false

## Pixels to a metre, and the spot of the level at the middle of the view.
var zoom := 3.0
var centre := Vector2.ZERO
## The pack under the pointer, or -1.
var hover := -1

var _fit := 3.0
var _moved := false
var _panning := false
var _pan_moved := 0.0
var _pressed_pack := -1
# the spot marker being dragged: its place in the party, or -1
var _dragging := -1
var _drag_at := Vector2.ZERO
# the rows of a folded dungeon: where along x each begins and ends. One row if it is not folded
var _rows: Array[Vector2] = []
var _depth := 0.0


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP


func show_level(level: LevelDef, plan: Route) -> void:
	def = level
	route = plan
	_fold()
	_moved = false
	fit()


# Finds the rows: one for each part of a dungeon whose parts follow one another along x and which
# is far longer than it is deep.
func _fold() -> void:
	var all := bounds()
	_rows = [Vector2(all.position.x, all.end.x)]
	_depth = all.size.y + FOLD_GAP
	if all.size.x < all.size.y * 6.0 or def.zones.size() < 2:
		return
	var ends: Array[Vector2] = []
	for z in def.zones.size():
		var span := Vector2(INF, -INF)
		for room in def.rooms:
			if room.zone == z:
				span = Vector2(minf(span.x, room.rect.position.x), maxf(span.y, room.rect.end.x))
		if span.x == INF or (not ends.is_empty() and span.x < ends[-1].y - 0.5):
			return
		ends.append(span)
	# the wall between two parts goes with the part before it
	for z in ends.size():
		ends[z].x = all.position.x if z == 0 else ends[z - 1].y
		if z < ends.size() - 1:
			ends[z].y = ends[z + 1].x
		else:
			ends[z].y = all.end.x
	_rows = ends


# Which row a spot along x is in.
func _row(x: float) -> int:
	for i in _rows.size() - 1:
		if x < _rows[i].y:
			return i
	return _rows.size() - 1


# A spot of the level, laid out on the folded paper, and back.
func _lay(p: Vector2) -> Vector2:
	var row := _row(p.x)
	return Vector2(p.x - _rows[row].x + _rows[0].x, p.y + row * _depth)


func _unlay(p: Vector2) -> Vector2:
	var row := clampi(floori((p.y - bounds().position.y + FOLD_GAP / 2.0) / _depth), 0, _rows.size() - 1)
	return Vector2(p.x - _rows[0].x + _rows[row].x, p.y - row * _depth)


## The rectangle the laid-out level takes up.
func laid() -> Rect2:
	var all := bounds()
	if _rows.size() < 2:
		return all
	var widest := 0.0
	for r in _rows:
		widest = maxf(widest, r.y - r.x)
	return Rect2(all.position, Vector2(widest, _rows.size() * _depth - FOLD_GAP))


## Zooms and moves so that the whole level is in view.
func fit() -> void:
	if def == null or size.x <= 0.0 or size.y <= 0.0:
		return
	var all := laid()
	var beside := 0.0 if small else KEY + 26.0
	var spare := Vector2(6, 6) if small else Vector2(beside + 26.0, 130)
	_fit = minf((size.x - spare.x) / all.size.x, (size.y - spare.y) / all.size.y)
	zoom = clampf(_fit, 0.5, MAX_ZOOM)
	centre = all.get_center()
	if not small:
		# the map keeps clear of the key down the left
		centre.x -= beside / 2.0 / zoom
	queue_redraw()


## The rectangle that holds all the level's floor.
func bounds() -> Rect2:
	var all: Rect2 = def.floors[0]
	for f in def.floors:
		all = all.merge(f)
	return all


func to_screen(p: Vector3) -> Vector2:
	return (_lay(Vector2(p.x, p.z)) - centre) * zoom + size / 2.0


func to_level(s: Vector2) -> Vector3:
	var at := _unlay((s - size / 2.0) / zoom + centre)
	return Vector3(at.x, 0, at.y)


func _rect(r: Rect2) -> Rect2:
	var mid := r.get_center()
	return Rect2((r.position + _lay(mid) - mid - centre) * zoom + size / 2.0, r.size * zoom)


static func pull_color(i: int) -> Color:
	return PULL_COLORS[i % PULL_COLORS.size()]


static func enemy_mark(id: String) -> Array:
	return BOSS_MARK if Enemies.by_id(id).boss else ENEMY_MARKS.get(id, [Kit.GREY, "?"])


## Where a pack's middle is: where the level puts it, or, for a patrol in a run, wherever it
## has walked to.
func middle(pack: int) -> Vector3:
	if combat != null and pack < combat.packs.size() and not combat.packs[pack].path.is_empty():
		return combat.packs[pack].at
	return def.packs[pack].center


## Where each enemy of a pack stands.
func posts(pack: int) -> Array[Vector3]:
	var out := LevelDef.posts(def.packs[pack])
	var moved: Vector3 = middle(pack) - def.packs[pack].center
	for i in out.size():
		out[i] += moved
	return out


## The pack whose ground that point of the view is on, or -1.
func pack_at(s: Vector2) -> int:
	var at := to_level(s)
	var best := -1
	var best_d := PACK_REACH
	for i in def.packs.size():
		var d := Combat.flat(at, middle(i))
		if d < best_d:
			best_d = d
			best = i
	return best


## Whether that pack is already dead in the run this map is open over.
func done(pack: int) -> bool:
	return combat != null and pack < combat.packs.size() and combat.packs[pack].cleared


# Where a spot marker is drawn: on its spot, or waiting in the tray along the bottom.
func _marker_at(place: int) -> Vector2:
	if _dragging == place:
		return _drag_at
	var spots: Dictionary = route.pulls[current].spots if current < route.pulls.size() else {}
	if spots.has(place):
		return to_screen(spots[place])
	return Vector2(44.0 + place * 42.0, size.y - 40.0)


func _marker_under(s: Vector2) -> int:
	if route == null or current >= route.pulls.size():
		return -1
	for place in Route.PLACES:
		if s.distance_to(_marker_at(place)) <= MARKER + 3.0:
			return place
	return -1


# ---------- the mouse

func _gui_input(event: InputEvent) -> void:
	if def == null or route == null:
		return
	var mb := event as InputEventMouseButton
	var mm := event as InputEventMouseMotion
	if mb and mb.pressed and mb.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		zoom_about(mb.position, 1.15 if mb.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 1.15)
		accept_event()
	elif event is InputEventMagnifyGesture:
		zoom_about(event.position, event.factor)
		accept_event()
	elif event is InputEventPanGesture:
		zoom_about(event.position, 1.0 - event.delta.y * 0.03)
		accept_event()
	elif mb and mb.button_index == MOUSE_BUTTON_LEFT:
		if mb.pressed:
			_dragging = _marker_under(mb.position)
			_drag_at = mb.position
			_pressed_pack = pack_at(mb.position) if _dragging < 0 else -1
			_panning = _dragging < 0
			_pan_moved = 0.0
		else:
			if _dragging >= 0:
				var at := to_level(mb.position)
				spot_dropped.emit(_dragging, at, def.can_stand(at))
			elif _pressed_pack >= 0 and _pan_moved < 6.0 and pack_at(mb.position) == _pressed_pack:
				pack_clicked.emit(_pressed_pack, mb.shift_pressed)
			_dragging = -1
			_pressed_pack = -1
			_panning = false
		accept_event()
		queue_redraw()
	elif mb and mb.button_index in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
		# a right click on a marker sends it back to the tray
		var marker := _marker_under(mb.position) if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT else -1
		if marker >= 0:
			spot_dropped.emit(marker, Vector3.ZERO, false)
		else:
			_panning = mb.pressed
			_pan_moved = 0.0
		accept_event()
	elif mm:
		if _dragging >= 0:
			_drag_at = mm.position
		elif _panning:
			_pan_moved += mm.relative.length()
			if _pan_moved >= 6.0 or _pressed_pack < 0:
				centre -= mm.relative / zoom
				_moved = true
				_keep_in_view()
		_set_hover(pack_at(mm.position) if _dragging < 0 else -1)
		queue_redraw()


func zoom_about(at: Vector2, by: float) -> void:
	var under := to_level(at)
	_moved = true
	zoom = clampf(zoom * by, minf(_fit, MAX_ZOOM), MAX_ZOOM)
	# the spot under the pointer stays under it
	centre = _lay(Vector2(under.x, under.z)) - (at - size / 2.0) / zoom
	_keep_in_view()
	queue_redraw()


func _keep_in_view() -> void:
	var all := laid()
	centre = centre.clamp(all.position, all.end)


func _notification(what: int) -> void:
	# until it is moved, it keeps the whole level in view whatever size it is given
	if what == NOTIFICATION_RESIZED and not _moved:
		fit()
	elif what == NOTIFICATION_MOUSE_EXIT:
		_set_hover(-1)
		queue_redraw()


func _set_hover(pack: int) -> void:
	if pack != hover:
		hover = pack
		pack_hovered.emit(pack)


# ---------- drawing

func _draw() -> void:
	if def == null or route == null:
		return
	if not small:
		_draw_sea()
	# the shoals: paler and paler water round the walls
	for k: int in [3, 2, 1]:
		for f in def.floors:
			draw_rect(_rect(f).grow(k * clampf(zoom * 0.8, 1.6, 6.0)), Color(COAST, 0.16))
	for room in def.rooms:
		draw_rect(_rect(room.rect), LAND)
	if def.rooms.is_empty():
		for f in def.floors:
			draw_rect(_rect(f), LAND)
	for d in def.doors:
		draw_rect(_rect(d.rect), DOORWAY)
	for w in def.walls:
		draw_rect(_rect(w.rect), WALL if w.height >= 1.3 else KERB)
	for room in def.rooms:
		draw_rect(_rect(room.rect), Color(WALL, 0.55), false, 1.0)
	for i in def.pillars.size():
		var p: Dictionary = def.pillars[i]
		var fallen: bool = combat != null and i < combat.pillars.size() and not combat.pillars[i].alive
		draw_circle(to_screen(p.pos), maxf(1.5, p.r * zoom), Color(WALL, 0.3) if fallen else WALL)
	_draw_folds()
	# a room's name, wherever there is room for it
	if not small:
		for room in def.rooms:
			var r := _rect(room.rect)
			var px := clampi(int(zoom * 2.1), 14, 24)
			if Kit.title_font().get_string_size(room.name, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x <= r.size.x - 8.0:
				Kit.text(self, Vector2(r.get_center().x, r.position.y + px * 1.2), room.name, px, Color(WORDS, 0.85), r.size.x, HORIZONTAL_ALIGNMENT_CENTER, Kit.title_font(), 0)
	for i in def.lamps.size():
		_draw_lamp(i)
	for gate in def.gates:
		_draw_gate(gate)
	_draw_path()
	for i in route.pulls.size():
		_draw_pull(i)
	for i in def.packs.size():
		_draw_pack(i)
	for i in route.pulls.size():
		_draw_number(i)
	_draw_party()
	if not small:
		_draw_spots()
		_draw_key()


# What a chart has round its edges: the lines of the winds, running out from the rose they start at.
func _draw_sea() -> void:
	var rose := Vector2(size.x - 92.0, size.y - 98.0)
	for k in 16:
		var way := Vector2.from_angle(k * TAU / 16.0)
		draw_line(rose + way * 58.0, rose + way * 2400.0, Color(WORDS, 0.13 if k % 4 else 0.2), 1.0, true)
	draw_arc(rose, 52.0, 0, TAU, 64, Color(WORDS, 0.5), 1.5, true)
	draw_arc(rose, 47.0, 0, TAU, 64, Color(WORDS, 0.35), 1.0, true)
	for k in 32:
		var way := Vector2.from_angle(k * TAU / 32.0)
		draw_line(rose + way * 47.0, rose + way * 52.0, Color(WORDS, 0.5), 1.0, true)
	for k: int in [1, 3, 5, 7, 0, 2, 4, 6]:
		var way := Vector2.from_angle(k * TAU / 8.0 - PI / 2.0)
		var long := 44.0 if k % 2 == 0 else 27.0
		var side := way.rotated(PI / 4.0) * 10.0
		var other := way.rotated(-PI / 4.0) * 10.0
		draw_colored_polygon(PackedVector2Array([rose, rose + side, rose + way * long]), Color("b08a4a") if k % 2 else Color("8c2f22"))
		draw_colored_polygon(PackedVector2Array([rose, rose + other, rose + way * long]), Color("5a4128"))
	Kit.text(self, rose + Vector2(0, -56), "N", 16, WORDS, 40, HORIZONTAL_ALIGNMENT_CENTER, Kit.title_font(), 0)


# Where a folded dungeon goes on: from the end of one row round to the start of the next.
func _draw_folds() -> void:
	for i in _rows.size() - 1:
		var line := _turn(i)
		for k in range(0, line.size() - 1, 2):
			draw_line(line[k], line[k + 1], Color(WORDS, 0.6), 1.5 if small else 2.0, true)


# That way round, as points of the view.
func _turn(row: int) -> PackedVector2Array:
	var door := Vector2.ZERO
	for d in def.doors:
		var at: Vector2 = d.rect.get_center()
		if absf(at.x - _rows[row].y) < 4.0:
			door = at
	var z := door.y
	var a := (Vector2(_rows[row].y - 0.5 - _rows[row].x + _rows[0].x, z + row * _depth) - centre) * zoom + size / 2.0
	var b := (Vector2(_rows[0].x + 0.5, z + (row + 1) * _depth) - centre) * zoom + size / 2.0
	var mid := (Vector2(0, bounds().end.y + FOLD_GAP / 2.0 + row * _depth) - centre).y * zoom + size.y / 2.0
	var out := minf(2.6 * zoom, 22.0)
	var curve := Curve2D.new()
	curve.add_point(a, Vector2.ZERO, Vector2(out, 0))
	curve.add_point(Vector2(a.x + out * 0.4, mid), Vector2(out * 0.6, 0), Vector2(-out, 0))
	curve.add_point(Vector2(b.x - out * 0.4, mid), Vector2(out, 0), Vector2(-out * 0.6, 0))
	curve.add_point(b, Vector2(-out, 0), Vector2.ZERO)
	curve.bake_interval = 4.0 if small else 6.0
	return curve.get_baked_points()


func _draw_lamp(i: int) -> void:
	var lamp: Dictionary = def.lamps[i]
	var at := to_screen(lamp.pos)
	var lit: bool = combat.lamps[i].lit if combat != null and i < combat.lamps.size() else lamp.pack < 0
	var r := 3.0 if small else clampf(zoom * 1.1, 8.0, 14.0)
	if small:
		draw_circle(at, r, Color("d98a1e"))
		return
	if lit:
		draw_circle(at, r * 1.25, Color("f0a52e", 0.45))
	draw_circle(at, r, Color("fff0c0") if lit else LAND)
	draw_arc(at, r, 0, TAU, 28, Color("b06a14") if lit else Color(WORDS, 0.6), 1.5, true)
	Kit.draw_glyph(self, "lamp", at, r * 1.5, Color("b8620c") if lit else Color(WORDS, 0.55))


# The middle of a pull: of its packs' middles.
func _pull_middle(i: int) -> Vector3:
	var mid := Vector3.ZERO
	var packs: Array = route.pulls[i].packs
	for pack: int in packs:
		mid += middle(pack) / packs.size()
	return mid


# A line from each pull to the next, so the order can be followed by eye.
func _draw_path() -> void:
	var last = null
	for i in route.pulls.size():
		if route.pulls[i].packs.is_empty():
			continue
		var mid := _pull_middle(i)
		if last != null:
			var from := _row(last.x)
			var to := _row(mid.x)
			if from == to:
				_course(to_screen(last), to_screen(mid))
			elif to == from + 1:
				var turn := _turn(from)
				_course(to_screen(last), turn[0])
				_course(turn[turn.size() - 1], to_screen(mid))
			else:
				_course(to_screen(last), to_screen(mid))
		last = mid


# A stretch of the course, pricked out in red ink.
func _course(a: Vector2, b: Vector2) -> void:
	draw_dashed_line(a, b, Color("9a2d1e", 0.75), 1.6 if small else 2.5, 4.0 if small else 9.0, true, true)


## The outline of a pull, in the view: one shape round every enemy of every pack in it, so
## that packs taken together read as one thing. Empty for a pull with no packs.
func pull_outline(i: int) -> PackedVector2Array:
	return _hull(route.pulls[i].packs)


# A pull: its outline in its colour, bolder for the pull being edited.
func _draw_pull(i: int) -> void:
	var packs: Array = route.pulls[i].packs
	if packs.is_empty():
		return
	var is_done: bool = packs.all(func(pack: int) -> bool: return done(pack))
	var color := Color(pull_color(i), 0.35 if is_done else 1.0)
	# one that runs over a fold is drawn as a shape on each row
	for row in _rows.size():
		var shape := _hull(packs.filter(func(pack: int) -> bool: return _row(middle(pack).x) == row))
		if shape.is_empty():
			continue
		draw_colored_polygon(shape.slice(0, shape.size() - 1), Color(color, 0.08 if is_done else 0.32 if i == current and not small else 0.22))
		draw_polyline(shape, color.darkened(0.15), 1.5 if small else 4.0 if i == current else 2.0, true)


# A pull's number, on a flag over its top. The pull that meets the count says so.
func _draw_number(i: int) -> void:
	var shape := _hull(route.pulls[i].packs.filter(func(pack: int) -> bool: return _row(middle(pack).x) == _row(_pull_middle(i).x)))
	if shape.is_empty() or (small and size.x / maxf(1.0, route.pulls.size()) < 9.0):
		return
	var top := INF
	var mid := 0.0
	for p in shape:
		mid += p.x / shape.size()
		top = minf(top, p.y)
	var r := 7.5 if small else 13.0
	var at := Vector2(mid, top - (1.0 if small else 4.0))
	var is_done: bool = route.pulls[i].packs.all(func(pack: int) -> bool: return done(pack))
	var color := pull_color(i)
	draw_circle(at, r + 1.5, Color(WORDS, 0.9))
	draw_circle(at, r, color.lerp(Color("9a948a"), 0.7) if is_done else color)
	if is_done:
		Kit.draw_glyph(self, "check", at, r * 1.2, Color(1, 1, 1, 0.9))
	else:
		Kit.text(self, at + Vector2(0, r * 0.42), str(i + 1), 13 if small else 18, Color.WHITE, 40.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 3)
	if not small:
		if i == current:
			draw_arc(at, r + 3.0, 0, TAU, 32, Color("b8620c"), 2.0, true)
		if i == route.completes_at(def):
			Kit.text(self, at + Vector2(0, -r - 7.0), "Count met", 15, Color("1f6e4e"), 120.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.bold_font(), 0)


# One shape round every enemy of those packs.
func _hull(packs: Array) -> PackedVector2Array:
	var round := PackedVector2Array()
	var out := maxf(OUTLINE * zoom, 5.0 if small else 9.0)
	for pack: int in packs:
		for post in posts(pack):
			var at := to_screen(post)
			for k in 12:
				round.append(at + Vector2.from_angle(k / 12.0 * TAU) * out)
	return Geometry2D.convex_hull(round) if not round.is_empty() else round


# A pack's enemies, each where it stands: its likeness if there is room for one, or a disc in its
# colour; greyed if the pack is in no pull.
func _draw_pack(i: int) -> void:
	var pack: Dictionary = def.packs[i]
	var at := to_screen(middle(i))
	var planned := route.pull_of(i) >= 0
	var is_done := done(i)
	if pack.has("path") and not is_done and not small:
		_draw_patrol(pack.path, hover == i)
	if hover == i:
		draw_arc(at, (PACK_REACH - 0.6) * zoom, 0.0, TAU, 40, Color("b8620c", 0.8), 2.0, true)
	var stood := posts(i)
	for k in stood.size():
		var id: String = pack.enemies[k]
		var mark := enemy_mark(id)
		var def_of := Enemies.by_id(id)
		var spot := to_screen(stood[k])
		if small:
			draw_circle(spot, 3.4 if def_of.boss else 1.7, Color("7a1f16") if def_of.boss else Color(WORDS, 0.9))
			continue
		var r := maxf(4.0, def_of.radius * zoom * (1.35 if def_of.boss else 1.75))
		var fade := 0.3 if is_done else 1.0
		if r >= 9.0:
			var wash := Color(1, 1, 1, fade) if planned else Color(0.62, 0.6, 0.56, 0.75 * fade)
			Picture.draw_on(self, Rect2(spot - Vector2(r, r), Vector2(r, r) * 2.0), Kit.portrait(id), Kit.RED if def_of.boss else (mark[0] as Color).lightened(0.1), Color(0, 0, 0, 0), true, wash)
		else:
			var fill: Color = mark[0] if planned else (mark[0] as Color).lerp(Color("a59a80"), 0.7)
			draw_circle(spot, r, Color(fill, fade))
			draw_arc(spot, r, 0.0, TAU, 20, Color(WORDS, 0.9 * fade), 1.5, true)
	if is_done and not small:
		Kit.text(self, at + Vector2(0, 5.0), "At rest", 15, Color(WORDS, 0.8), 90.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.title_font(), 0)


# The way a patrol walks: a dotted line from each of its spots to the next and round again,
# brighter while the pointer is on the pack.
func _draw_patrol(path: Array, bright: bool) -> void:
	var color := Color("2f5f74", 1.0 if bright else 0.7)
	for k in path.size():
		if path.size() == 2 and k == 1:
			break
		var a := to_screen(path[k])
		var b := to_screen(path[(k + 1) % path.size()])
		draw_dashed_line(a, b, color, 2.0 if bright else 1.5, 6.0)
	for spot: Vector3 in path:
		draw_circle(to_screen(spot), 2.5, color)


# A gate that is still shut: bars across its doorway, and what it waits for.
func _draw_gate(gate: Dictionary) -> void:
	if not def.shut.has(gate.door):
		return
	var r := _rect(def.doors[gate.door].rect)
	var red := Color("8c2318")
	draw_rect(r, Color(red, 0.3))
	for k in 4:
		var x := r.position.x + (k + 0.5) * r.size.x / 4.0
		draw_line(Vector2(x, r.position.y), Vector2(x, r.end.y), red, 1.0 if small else 2.0)
	draw_rect(r, red, false, 1.5)
	if not small and r.size.x >= 14.0:
		Kit.text(self, Vector2(r.get_center().x, r.end.y + 15.0), "Shut", 14, red, 60.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.bold_font(), 0)


func _draw_party() -> void:
	if combat == null:
		return
	for h in combat.heroes:
		var at := to_screen(h.pos)
		Picture.draw_on(self, Rect2(at - Vector2(11, 11), Vector2(22, 22)), Kit.portrait(h.hero.id), Kit.GOLD if h.is_player else h.hero.color, Color(0, 0, 0, 0), true)


# The markers of the pull being edited: one for each place in the party, on its spot or in
# the tray along the bottom if it has none.
func _draw_spots() -> void:
	if current >= route.pulls.size():
		return
	var spots: Dictionary = route.pulls[current].spots
	Kit.draw_box(self, "tooltip", Rect2(16, size.y - 66.0, 520, 52), 15)
	Kit.text(self, Vector2(206.0, size.y - 34.0), "Drag onto the chart to say who stands where in pull %d" % (current + 1), 15, Kit.BONE, 330.0, HORIZONTAL_ALIGNMENT_LEFT, Kit.body_font(), 0)
	for place in Route.PLACES:
		var at := _marker_at(place)
		var color: Color = Heroes.by_id(party[place]).color if place < party.size() else Kit.BONE
		var placed := spots.has(place) or _dragging == place
		if placed:
			draw_colored_polygon(PackedVector2Array([at + Vector2(-6, MARKER - 2), at + Vector2(6, MARKER - 2), at + Vector2(0, MARKER + 9)]), Color(0.05, 0.06, 0.08, 0.95))
		draw_circle(at, MARKER, Color(0.05, 0.08, 0.1, 0.97))
		draw_arc(at, MARKER, 0.0, TAU, 32, color if placed else Color(color, 0.75), 3.0 if placed else 2.0, true)
		draw_role(self, place, at, MARKER * 0.6, color.lightened(0.15))


# What the likenesses stand for, down the top left: each kind of enemy the level has.
func _draw_key() -> void:
	var lines: Array = []
	var seen := {}
	for pack in def.packs:
		for id: String in pack.enemies:
			if not seen.has(id):
				seen[id] = true
				lines.append([id, Enemies.by_id(id).name])
	lines.sort_custom(func(a: Array, b: Array) -> bool: return Enemies.by_id(a[0]).boss and not Enemies.by_id(b[0]).boss)
	lines.append(["*lamp", "Where a beaten party starts again"])
	if def.packs.any(func(p: Dictionary) -> bool: return p.has("path")):
		lines.append(["*patrol", "A patrol's round"])
	for gate in def.gates:
		lines.append(["*gate", "Shut until %d bosses rest" % gate.packs.size()])
	var r := Rect2(16, 16, KEY, lines.size() * 26.0 + 22.0)
	Kit.draw_box(self, "tooltip", r, 15)
	var y := r.position.y + 24.0
	for line: Array in lines:
		var at := Vector2(r.position.x + 28, y)
		var id: String = line[0]
		if id.begins_with("*"):
			Kit.draw_glyph(self, id.substr(1), at, 18, Kit.GOLD if id == "*lamp" else Kit.RED if id == "*gate" else Kit.BONE)
		else:
			var boss := Enemies.by_id(id).boss
			Picture.draw_on(self, Rect2(at - Vector2(12, 12), Vector2(24, 24)), Kit.portrait(id), Kit.RED if boss else (enemy_mark(id)[0] as Color).lightened(0.1), Color(0, 0, 0, 0), true)
		Kit.text(self, at + Vector2(20, 5.5), line[1], 15, Kit.BONE, 212.0, HORIZONTAL_ALIGNMENT_LEFT, Kit.body_font(), 0)
		y += 26.0


## The sign for a place in the party, drawn on anything: a shield for the tank, a cross for
## the healer, a sword for each damage dealer. `r` is half its height.
static func draw_role(on: CanvasItem, place: int, at: Vector2, r: float, color: Color) -> void:
	match place:
		0:
			on.draw_colored_polygon(_shape([[-0.85, -1.0], [0.85, -1.0], [0.85, 0.15], [0.0, 1.1], [-0.85, 0.15]], at, r), color)
		1:
			on.draw_rect(Rect2(at + Vector2(-1.0, -0.36) * r, Vector2(2.0, 0.72) * r), color)
			on.draw_rect(Rect2(at + Vector2(-0.36, -1.0) * r, Vector2(0.72, 2.0) * r), color)
		_:
			# point up and to the right: blade, guard, grip
			on.draw_colored_polygon(_shape([[0.0, -1.25], [0.2, -0.95], [0.2, 0.35], [-0.2, 0.35], [-0.2, -0.95]], at, r, PI / 4), color)
			on.draw_colored_polygon(_shape([[-0.6, 0.35], [0.6, 0.35], [0.6, 0.58], [-0.6, 0.58]], at, r, PI / 4), color)
			on.draw_colored_polygon(_shape([[-0.13, 0.58], [0.13, 0.58], [0.13, 1.15], [-0.13, 1.15]], at, r, PI / 4), color)


static func _shape(points: Array, at: Vector2, r: float, turn := 0.0) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p: Array in points:
		out.append(at + Vector2(p[0], p[1]).rotated(turn) * r)
	return out
