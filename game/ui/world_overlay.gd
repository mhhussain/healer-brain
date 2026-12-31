class_name WorldOverlay
extends Control

# What is drawn over the figures in the world: health and cast bars over heads, the party's
# debuffs on each enemy, and the numbers and words that rise from a hit.
#
# Plates are kept off one another: where enemies stand close, those further back are lifted until
# each can be read. An ordinary enemy in a fight shows only its bar and its likeness; its name is
# given when it is your target, sleeping, or something more.

@export var run: Run

const TEXT_LIFE := 1.0
const CHIP := Vector2(26, 15)
const BUBBLE_WIDTH := 250.0

var _texts: Array[Dictionary] = []
var _bubbles: Array[Dictionary] = []
# enemy id -> how far its plate is lifted, eased so that plates slide and do not jump
var _lifts := {}
var _was := {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## A number that rises from a unit and fades.
func float_text(u: Unit, text: String, color: Color) -> void:
	float_at(u.global_position + Vector3(0, u.height + 0.5, 0), text, color)


## Words that rise from a spot and fade. Several from one spot at once fan out beside each other.
func float_at(at: Vector3, text: String, color: Color) -> void:
	var beside := 0
	for t in _texts:
		if t.t < 0.45 and (t.at as Vector3).distance_squared_to(at) < 2.6:
			beside += 1
	var amount := absf(text.to_float()) if text.lstrip("+-").is_valid_float() else -1.0
	# yours and heavy ones large, the party's small
	var px := 21
	if amount >= 0.0:
		px = 17 if color == Kit.BONE else clampi(20 + int(amount / 45.0), 20, 34)
	var side := 0.0 if beside == 0 else ceilf(beside / 2.0) * (1.0 if beside % 2 else -1.0)
	_texts.append({"at": at, "text": text, "color": color, "t": 0.0, "px": px, "x": side * 38.0, "y": -6.0 * absf(side)})
	if _texts.size() > 40:
		_texts.pop_front()


## A speech bubble over a unit for that many seconds. One bubble a unit: a new line replaces the old.
func say(u: Unit, text: String, seconds: float) -> void:
	_bubbles = _bubbles.filter(func(b: Dictionary) -> bool: return b.unit != u)
	_bubbles.append({"unit": u, "text": text, "t": 0.0, "life": seconds + 0.6})


func _process(delta: float) -> void:
	for t in _texts:
		t.t += delta
	_texts = _texts.filter(func(t: Dictionary) -> bool: return t.t < TEXT_LIFE)
	for b in _bubbles:
		b.t += delta
	_bubbles = _bubbles.filter(func(b: Dictionary) -> bool: return b.t < b.life and is_instance_valid(b.unit))
	queue_redraw()


func _draw() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or run == null or run.player == null:
		return
	var c := run.combat
	var screen := Rect2(Vector2.ZERO, size).grow(80)
	var plates: Array[Dictionary] = []
	for u: Unit in run.all_units():
		if not u.c.alive:
			continue
		var head := u.get_global_transform_interpolated().origin + Vector3(0, u.height + 0.45 + u.lift, 0)
		var s := cam.unproject_position(head)
		if not screen.has_point(s):
			continue
		if u.c.team == "hero":
			var part := u.c.hp / u.c.max_hp
			Kit.bar(self, Rect2(s.x - 30, s.y - 4, 60, 7), part, Kit.HP_HERO if part > 0.35 else Kit.RED)
			continue
		plates.append({"u": u, "at": s, "lift": 0.0})

	# those nearest the viewer keep their place; the rest make way
	plates.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.at.y > b.at.y)
	var taken: Array[Rect2] = []
	var step := get_process_delta_time() * 9.0
	for plate in plates:
		var e: Combatant = plate.u.c
		var tall := _height(e)
		var wide := _width(e)
		var r := Rect2(plate.at.x - wide / 2 - 4, plate.at.y - tall.x, wide + 8, tall.x + tall.y)
		var up := 0.0
		for pass_ in 6:
			var moved := false
			for other in taken:
				var lifted := Rect2(r.position - Vector2(0, up), r.size)
				if lifted.intersects(other):
					up = r.end.y - other.position.y + 1.0
					moved = true
			if not moved:
				break
		up = minf(up, 96.0)
		taken.append(Rect2(r.position - Vector2(0, up), r.size))
		_lifts[e.id] = lerpf(_lifts.get(e.id, up), up, minf(1.0, step))
	# drawn from the back, so the nearest lie on top
	for i in range(plates.size() - 1, -1, -1):
		var e: Combatant = plates[i].u.c
		_plate(e, plates[i].at - Vector2(0, _lifts[e.id]))

	_plan(cam, screen)

	for t in _texts:
		var k: float = t.t / TEXT_LIFE
		var out := 1.0 - pow(1.0 - minf(k * 1.6, 1.0), 3.0)
		var s := cam.unproject_position(t.at) + Vector2(t.x * out, t.y - 46.0 * out)
		var pop := 1.0 + 0.45 * maxf(0.0, 1.0 - k * 7.0)
		Kit.text(self, s, t.text, int(t.px * pop), Color(t.color, clampf((1.0 - k) * 3.0, 0.0, 1.0) * (0.8 if t.px < 18 else 1.0)), 260.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 6)

	for b in _bubbles:
		var speaker: Unit = b.unit
		var head := speaker.get_global_transform_interpolated().origin + Vector3(0, speaker.height + 1.0 + speaker.lift, 0)
		_bubble(cam.unproject_position(head), speaker, b.text, clampf((b.life - b.t) * 3.0, 0.0, 1.0) * clampf(b.t * 8.0, 0.0, 1.0))


func _named(e: Combatant) -> bool:
	return e.id == run.combat.player.target_id or not e.engaged or e.enemy.boss or e.enemy.elite


func _width(e: Combatant) -> float:
	return 116.0 if e.enemy.boss else 100.0 if e.enemy.elite else 82.0


# How much room a plate needs over its bar and under it.
func _height(e: Combatant) -> Vector2:
	var over := 24.0 if _named(e) else 7.0
	var under := 8.0
	if e.cast:
		under += 15.0
	if e.auras.any(func(a: Aura) -> bool: return a.debuff and a.dur < 600.0):
		under += 18.0
	return Vector2(over, under)


func _plate(e: Combatant, s: Vector2) -> void:
	var c := run.combat
	var p := c.player
	var mine := p.target_id == e.id
	var w := _width(e)
	var plate := Rect2(s.x - w / 2, s.y - 5, w, 10)
	var part := e.hp / e.max_hp
	_was[e.id] = maxf(part, _was.get(e.id, part) - get_process_delta_time() * 0.7)
	# a red edge: it is after someone who is not the tank
	var prey := c.unit(e.target_id)
	if e.engaged and prey and prey.hero and prey != c.tank():
		draw_rect(plate.grow(4), Color(Kit.RED, 0.95), false, 2.0)
	if mine:
		Kit.draw_box(self, "focus", plate.grow(6), 14, Kit.GOLD)
	Kit.bar(self, plate, part, Kit.HP_ENEMY if e.engaged else Color("a8705f"), false, _was[e.id])
	Picture.draw_on(self, Rect2(plate.position + Vector2(-17, -6), Vector2(22, 22)), Kit.portrait(e.enemy.id), Kit.RED if e.enemy.boss else MapView.enemy_mark(e.enemy.id)[0], Color(0, 0, 0, 0), true)
	if _named(e):
		Kit.text(self, Vector2(s.x, s.y - 12), e.name, 16 if mine or e.enemy.boss else 14, Color("ffe9bd") if mine else Kit.BONE, 240.0)
	var y := s.y + 10
	if e.cast:
		# gold can be silenced, grey cannot; KICK means this one is yours to stop
		var yours := e.cast.interruptible and e.cast.assignee == p.id
		UnitFrame.cast_bar(self, Rect2(s.x - w / 2, y, w, 11), e.cast, p.id, 13)
		if yours:
			var beat := 1.0 + 0.12 * sin(Time.get_ticks_msec() * 0.014)
			Kit.text(self, Vector2(s.x + w / 2 + 34, y + 10), "KICK", int(20 * beat), Color("ffd65c"), 80.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 7)
		y += 16
	_chips(e, Vector2(s.x, y + 1), p.id)


# The plan for the pull being fought or coming next: its number over each of its packs that
# still sleeps, and a word at the spots it sets for the tank and for you.
func _plan(cam: Camera3D, screen: Rect2) -> void:
	var pull := run.marked_pull()
	if pull.is_empty():
		return
	if pull.get("index", -1) >= 0:
		for pack: Pack in pull.packs:
			var standing := pack.units.filter(func(e: Combatant) -> bool: return e.alive)
			if pack.engaged or pack.cleared or standing.is_empty():
				continue
			var mid := Vector3.ZERO
			for e: Combatant in standing:
				mid += e.pos / standing.size()
			var s := cam.unproject_position(mid + Vector3(0, 5.4, 0))
			if screen.has_point(s):
				var color := MapView.pull_color(pull.index)
				draw_circle(s, 17.0, Color(0.02, 0.05, 0.06, 0.9))
				draw_circle(s, 15.0, color)
				draw_arc(s, 16.0, 0, TAU, 32, Color("ffe2a4"), 2.0, true)
				Kit.text(self, s + Vector2(0, 8), str(pull.index + 1), 22, Color.WHITE, 60.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 5)
	for pair: Array in [[run.tank_spot(), "Tank holds here", "tank"], [run.own_spot(), "Your spot", "flag"]]:
		if pair[0] != null:
			var s := cam.unproject_position(pair[0])
			if screen.has_point(s):
				Kit.draw_glyph(self, pair[2], s, 22, Color(Kit.BONE, 0.9))
				Kit.text(self, s + Vector2(0, 30), pair[1], 15, Kit.BONE)


# A scrap of paper with dark lettering, the speaker's likeness beside it and a tail down to them.
func _bubble(at: Vector2, u: Unit, text: String, alpha: float) -> void:
	var font := Kit.bold_font()
	var px := 17
	var words := font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, BUBBLE_WIDTH, px)
	var face := 40.0
	var inner := Vector2(words.x + face + 12, maxf(words.y, face - 4))
	var box := Rect2(at.x - inner.x / 2 - 14, at.y - inner.y - 36, inner.x + 28, inner.y + 22)
	# someone off the screen is still heard: their bubble is held at the edge nearest them,
	# clear of what is at the top and the frames at the bottom
	var held := box
	held.position.x = clampf(box.position.x, 8.0, size.x - box.size.x - 8.0)
	held.position.y = clampf(box.position.y, 122.0, size.y - 262.0 - box.size.y)
	var on_screen := held.position.is_equal_approx(box.position)
	box = held
	if on_screen:
		draw_colored_polygon(PackedVector2Array([Vector2(at.x - 9, box.end.y - 6), Vector2(at.x + 9, box.end.y - 6), Vector2(at.x, box.end.y + 11)]), Color(Color("cdb887"), alpha))
	Kit.draw_box(self, "scrap", box, 14, Color(1, 1, 1, snappedf(alpha, 0.1)))
	var id: String = u.c.hero.id if u.c.hero else u.c.enemy.id
	Picture.draw_on(self, Rect2(box.position + Vector2(9, (box.size.y - face) / 2), Vector2(face, face)), Kit.portrait(id), u.c.hero.color if u.c.hero else Kit.RED, Color(0, 0, 0, 0), true, Color(1, 1, 1, alpha))
	draw_multiline_string(font, Vector2(box.position.x + face + 17, box.position.y + (box.size.y - words.y) / 2 + font.get_ascent(px)), text, HORIZONTAL_ALIGNMENT_LEFT, BUBBLE_WIDTH, px, -1, Color(Kit.PAPER_INK, alpha))


# A small picture for each debuff the party has put on an enemy, edged in its caster's colour and
# closing as it runs out, with the seconds left. Yours come first, edged in gold.
func _chips(e: Combatant, at: Vector2, mine_id: int) -> void:
	var list := e.auras.filter(func(a: Aura) -> bool: return a.debuff and a.dur < 600.0)
	if list.is_empty():
		return
	list.sort_custom(func(a: Aura, b: Aura) -> bool: return a.src_id == mine_id and b.src_id != mine_id)
	var px := 19.0
	var x := at.x - (list.size() * (px + 4) - 4) / 2
	for a: Aura in list:
		var src := run.combat.unit(a.src_id)
		var color: Color = src.hero.color if src and src.hero else Kit.GREY
		var r := Rect2(Vector2(x, at.y), Vector2(px, px))
		draw_texture_rect(Kit.effect(a.id), r, false)
		AbilityButton.sweep(self, r, 1.0 - clampf(a.t / a.dur, 0.0, 1.0), 0.6)
		draw_rect(r, Color(0, 0, 0, 0.9), false, 3.0)
		draw_rect(r, Kit.GOLD if a.src_id == mine_id else color, false, 2.0 if a.src_id == mine_id else 1.0)
		Kit.text(self, Vector2(x + px / 2, r.end.y + 3), "%.0f" % a.t if a.t >= 3.0 else "%.1f" % a.t, 13, Color.WHITE, 40.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 4)
		x += px + 4
