class_name AbilityButton
extends Control

# One button of the action bar: the ability's picture in a brass rim, with its key on a cap, what it
# costs, and its cooldown sweeping round it. It is dark when it cannot be used, blue-dark when there
# is not enough to spend, and its key is red when the target is out of reach; it glints as it comes ready.
# Click it to use it; hold the mouse over it to read what it does.

signal used(idx: int)
signal hovered(idx: int, on: bool)

const SIZE := 66.0

var idx := 0
var run: Run

var _hot := false
var _glint := 0.0
var _press := 0.0
var _cooling := false


func _ready() -> void:
	custom_minimum_size = Vector2(SIZE, SIZE)
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_entered.connect(func() -> void:
		_hot = true
		hovered.emit(idx, true))
	mouse_exited.connect(func() -> void:
		_hot = false
		hovered.emit(idx, false))


func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb and mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
		_press = 1.0
		used.emit(idx)
		accept_event()


func _process(delta: float) -> void:
	_glint = maxf(0.0, _glint - delta * 2.2)
	_press = maxf(0.0, _press - delta * 6.0)
	queue_redraw()


func _draw() -> void:
	if run == null or run.combat == null or run.combat.player == null:
		return
	var p := run.combat.player
	if idx >= p.hero.abilities.size():
		return
	var ab := p.hero.abilities[idx]
	var st := run.combat.ability_state(p, idx)
	var casting := p.cast != null and p.cast.ab_idx == idx
	# used just now, by whatever key: it dips
	var long: bool = st.cd_max > p.hero.gcd + 0.01
	if st.cd > 0.0 and long:
		_cooling = true
	elif _cooling:
		_cooling = false
		_glint = 1.0
	if p.gcd > p.hero.gcd - 0.08 and st.cd > 0.0 and p.cds.get(ab.id, 0.0) > ab.cd - 0.08 and ab.cd > 0.0:
		_press = 1.0
	var r := Rect2(Vector2.ZERO, size).grow(-3.0 * _press)

	var poor := ab.cost > 0.0 and p.res < ab.cost
	var wash := Color.WHITE
	var why := ""
	if not st.usable:
		wash = Color(0.36, 0.42, 0.62) if poor else Color(0.42, 0.42, 0.44)
		if not poor and p.alive and ab.target == "enemy":
			why = "range"
	Picture.draw_on(self, r, Kit.ability(ab.id), Color(0, 0, 0, 0), Color(0, 0, 0, 0), false, wash)
	if st.cd > 0.0:
		sweep(self, r.grow(-4.0), clampf(st.cd / st.cd_max, 0.0, 1.0), 0.68 if long else 0.5)
	if casting:
		var beat := 0.6 + 0.4 * sin(Time.get_ticks_msec() * 0.012)
		Kit.draw_box(self, "focus", r.grow(3), 14, Color(Kit.GOLD, beat))
	elif _hot:
		Kit.draw_box(self, "focus", r.grow(2), 14, Color(1, 1, 1, 0.85))
	if _glint > 0.0:
		draw_texture_rect(Kit.tex("frames/glow.png"), r.grow(10.0 * (1.0 - _glint)), false, Color(1, 0.92, 0.7, _glint * 0.8))
		Kit.draw_box(self, "focus", r.grow(3), 14, Color(1, 0.95, 0.8, _glint))
	if st.cd > 0.0 and long:
		Kit.text(self, r.get_center() + Vector2(0, 9), "%d" % ceili(st.cd) if st.cd >= 3.0 else "%.1f" % st.cd, 26, Color.WHITE, size.x, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 7)
	cap(self, Vector2(-3, -5), Bindings.label(Run.keys, p.hero.id, ab.id), Color.WHITE if st.usable else Color("ff8d78") if why != "" else Color(0.66, 0.68, 0.7))
	if ab.cost > 0.0:
		Kit.text(self, Vector2(0, size.y - 7), str(int(ab.cost)), 15, p.hero.res_color.lightened(0.35) if not poor else Kit.RED, size.x - 7, HORIZONTAL_ALIGNMENT_RIGHT, Kit.heavy_font(), 5)


## The dark part of a cooldown: a wedge that closes clockwise from the top.
static func sweep(on: CanvasItem, r: Rect2, left: float, dark := 0.66) -> void:
	if left <= 0.0:
		return
	var c := r.get_center()
	var pts := PackedVector2Array([c])
	var from := -PI / 2 + TAU * (1.0 - left)
	var steps := maxi(2, int(40 * left))
	# where the edge of the square is, along each way out from the middle
	var angles: Array[float] = []
	for k in steps + 1:
		angles.append(from + (TAU * left) * k / steps)
	for corner: float in [-PI / 4, PI / 4, 3 * PI / 4, 5 * PI / 4]:
		if corner > from and corner < from + TAU * left:
			angles.append(corner)
	angles.sort()
	for a in angles:
		var way := Vector2.from_angle(a)
		var k := minf(r.size.x / 2 / maxf(absf(way.x), 0.001), r.size.y / 2 / maxf(absf(way.y), 0.001))
		pts.append(c + way * k)
	if left >= 0.999:
		on.draw_rect(r, Color(0.01, 0.03, 0.04, dark))
	else:
		on.draw_colored_polygon(pts, Color(0.01, 0.03, 0.04, dark))
		on.draw_line(c, pts[1], Color(1, 0.95, 0.8, 0.55), 1.5, true)


## A key's cap with its letter, small, at a corner; reddened when the target is out of reach. A second key or a mouse button is left to the
## tooltip.
static func cap(on: CanvasItem, at: Vector2, words: String, wash := Color.WHITE) -> void:
	var key := words.split(" · ")[0]
	if key == "":
		return
	var w := maxf(23.0, Kit.heavy_font().get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 13.0)
	Kit.draw_box(on, "keycap", Rect2(at, Vector2(w, 23)), 9, wash)
	on.draw_string(Kit.heavy_font(), at + Vector2(0, 15.5), key, HORIZONTAL_ALIGNMENT_CENTER, w, 15, Color("241c10"))


## What the tooltip says: the description, then cost, cast time, cooldown and reach.
static func details(hero: HeroDef, ab: AbilityDef) -> String:
	var facts: Array[String] = []
	if ab.cost > 0.0:
		facts.append("%d %s" % [ab.cost, hero.res_name.to_lower()])
	facts.append("%s s cast" % str(ab.cast).trim_suffix(".0") if ab.cast > 0.0 else "instant")
	if ab.cd > 0.0:
		facts.append("%s s cooldown" % str(ab.cd).trim_suffix(".0"))
	if ab.target != "self":
		facts.append("%d m" % ab.reach if ab.reach > 5.0 else "melee")
	if ab.off_gcd:
		facts.append("does not wait for other abilities")
	return ab.desc + "\n" + ", ".join(facts)
