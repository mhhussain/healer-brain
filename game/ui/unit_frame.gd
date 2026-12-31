class_name UnitFrame
extends Control

# One frame at the bottom of the screen: yours, your target's, or a party member's: a likeness in a
# hoop, and beside it a name, health with any shield over it, what they spend, and what is on them as
# small pictures. Health that has just been lost stays pale for a moment before it drains away.
# A party frame can be clicked: that is how a healer casts.

signal clicked(hero_id: int, event: InputEventMouseButton)

const PARTY := Vector2(190, 56)
const UNIT := Vector2(276, 68)

## "player", "target" or "party".
var kind := "party"
## Party frames: which hero, by place in the party.
var slot := 0
var run: Run

# the share of health shown a moment ago, whose it was, and how long since it last fell
var _was := 1.0
var _of := 0
var _held := 0.0
var _hurt := 0.0
var _last := 1.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP if kind == "party" else Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = PARTY if kind == "party" else UNIT
	if kind == "party":
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		mouse_entered.connect(func() -> void: run.hover_frame_id = who().id)
		mouse_exited.connect(func() -> void:
			if run.hover_frame_id == who().id:
				run.hover_frame_id = 0)


## The combatant this frame shows, or null.
func who() -> Combatant:
	var c := run.combat
	match kind:
		"player": return c.player
		"target": return c.unit(c.player.target_id)
	return c.heroes[slot]


func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb and mb.pressed and kind == "party":
		clicked.emit(who().id, mb)
		accept_event()


func _process(delta: float) -> void:
	if run and run.combat and run.combat.player:
		var u := who()
		if u:
			var now := u.hp / u.max_hp if u.alive else 0.0
			if u.id != _of:
				_of = u.id
				_was = now
				_last = now
			if now < _last - 0.002:
				_held = 0.35
				_hurt = minf(1.0, _hurt + (_last - now) * 5.0)
			_last = now
			_held -= delta
			_hurt = maxf(0.0, _hurt - delta * 3.0)
			if _held <= 0.0:
				_was = maxf(now, _was - delta * 0.9)
			_was = maxf(_was, now)
	queue_redraw()


func _draw() -> void:
	if run == null or run.combat == null or run.combat.player == null:
		return
	var u := who()
	if u == null:
		return
	match kind:
		"player": _draw_player(u)
		"target": _draw_target(u)
		_: _draw_party(u)


func _draw_player(p: Combatant) -> void:
	var h := size.y
	Kit.draw_box(self, "plate", Rect2(h * 0.5, 3, size.x - h * 0.5, h - 6), 14)
	_face(Rect2(0, 0, h, h), p.hero.id, p.hero.color, p.alive)
	var x := h + 6.0
	var w := size.x - x - 11.0
	Kit.text(self, Vector2(x, 21), p.name, 17, p.hero.color.lightened(0.3), w, HORIZONTAL_ALIGNMENT_LEFT)
	_health(Rect2(x, 27, w, 15), p)
	Kit.text(self, Vector2(x + w / 2, 40.5), "%s / %s" % [Kit.number(p.hp), Kit.number(p.max_hp)], 15, Color.WHITE, w, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 5)
	Kit.bar(self, Rect2(x, 48, w, 9), p.res / p.res_max, p.hero.res_color)
	Kit.text(self, Vector2(x + w / 2, 57.5), "%d %s" % [p.res, p.hero.res_name.to_lower()], 13, Color.WHITE, w, HORIZONTAL_ALIGNMENT_CENTER, Kit.bold_font(), 5)
	var up := -34.0
	if p.hero.id == "duelist":
		# combo points, as lit lamps along the top
		for i in 5:
			var at := Vector2(x + 14 + i * 25, -9)
			draw_circle(at, 9.0, Color(0.02, 0.05, 0.06, 0.9))
			if i < p.combo:
				draw_texture_rect(Kit.tex("frames/glow.png"), Rect2(at - Vector2(17, 17), Vector2(34, 34)), false, Color(Kit.GOLD, 0.8))
			draw_circle(at, 6.0, Color("ffd070") if i < p.combo else Color(0.25, 0.3, 0.3, 0.8))
			draw_arc(at, 8.5, 0, TAU, 24, Kit.BRASS, 2.0, true)
		up = -56.0
	auras(self, Vector2(2, up), p, 0, 30.0, 8)


func _draw_target(t: Combatant) -> void:
	var c := run.combat
	var p := c.player
	var h := size.y
	var hostile := t.team == "enemy"
	var edge := Kit.HP_ENEMY if hostile else t.hero.color
	Kit.draw_box(self, "plate", Rect2(0, 3, size.x - h * 0.5, h - 6), 14)
	_face(Rect2(size.x - h, 0, h, h), t.enemy.id if hostile else t.hero.id, edge, t.alive)
	var w := size.x - h - 17.0
	# who it is after, at the right: red when that is not the tank. The name makes room for it
	var room := w
	if hostile and t.alive and t.engaged:
		var prey := c.unit(t.target_id)
		if prey and prey.hero:
			var on_tank := prey == c.tank()
			var words := "you" if prey == p else prey.name.split(" ")[-1]
			var wide := Kit.bold_font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
			room -= wide + 20.0
			Kit.text(self, Vector2(11, 20), words, 15, Kit.GREY if on_tank else Kit.RED, w, HORIZONTAL_ALIGNMENT_RIGHT)
			Kit.draw_glyph(self, "right", Vector2(11 + w - wide - 9, 15), 10, Kit.GREY if on_tank else Kit.RED)
	var px := 17
	while px > 13 and Kit.bold_font().get_string_size(t.name, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
		px -= 1
	Kit.text(self, Vector2(11, 21), t.name, px, Kit.BONE if t.alive else Kit.GREY, room, HORIZONTAL_ALIGNMENT_LEFT)
	if not t.alive:
		Kit.text(self, Vector2(11, 20), "at rest", 15, Kit.GREY, w, HORIZONTAL_ALIGNMENT_RIGHT)
	var r := Rect2(11, 27, w, 15)
	if hostile:
		Kit.bar(self, r, t.hp / t.max_hp, Kit.HP_ENEMY, false, _was)
	else:
		_health(r, t)
	Kit.text(self, Vector2(11 + w / 2, 40.5), "%s   %d%%" % [Kit.number(t.hp), ceili(t.hp / t.max_hp * 100.0)], 15, Color.WHITE, w, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 5)
	if t.cast:
		cast_bar(self, Rect2(11, 48, w, 11), t.cast, p.id, 13)
	else:
		var seen := c.sees(p, t)
		var far := Combat.dist(p, t)
		Kit.draw_glyph(self, "range", Vector2(19, 54), 14, Kit.GREY if seen else Kit.RED)
		Kit.text(self, Vector2(31, 59), "%.0f m%s" % [far, "" if seen or not t.alive else ", out of sight"], 14, Kit.GREY if seen else Kit.RED, w - 20, HORIZONTAL_ALIGNMENT_LEFT)
	auras(self, Vector2(2, -34), t, p.id, 30.0, 8)


func _draw_party(h: Combatant) -> void:
	var c := run.combat
	var high := size.y
	var curse: Aura = null
	for a in h.auras:
		if a.dispellable:
			curse = a
	var hovered := c.hover_ally_id == h.id
	var low := h.alive and h.hp / h.max_hp < 0.35
	Kit.draw_box(self, "plate", Rect2(high * 0.5, 2, size.x - high * 0.5, high - 4), 14)
	if _hurt > 0.0:
		draw_rect(Rect2(high * 0.5 + 5, 7, size.x - high * 0.5 - 10, high - 14), Color(Kit.HP_ENEMY, _hurt * 0.45))
	# a curse that can be lifted lights the whole frame
	if curse:
		var beat := 0.75 + 0.25 * sin(Time.get_ticks_msec() * 0.008)
		Kit.draw_box(self, "focus", Rect2(high * 0.42, -2, size.x - high * 0.42 + 2, high + 4), 14, Color(Kit.CURSE, beat))
	if hovered:
		Kit.draw_box(self, "focus", Rect2(high * 0.42, -2, size.x - high * 0.42 + 2, high + 4), 14, Kit.GOLD)
	_face(Rect2(0, 0, high, high), h.hero.id, Kit.CURSE if curse else Kit.GOLD if h.is_player else h.hero.color, h.alive)
	var x := high + 4.0
	var w := size.x - x - 10.0
	Kit.text(self, Vector2(x, 18), h.name.split(" ")[-1], 15, h.hero.color.lightened(0.3) if h.alive else Kit.GREY, w, HORIZONTAL_ALIGNMENT_LEFT)
	var r := Rect2(x, 24, w, 14)
	if h.alive:
		_health(r, h)
		if low:
			Kit.draw_box(self, "focus", r.grow(5), 14, Color(Kit.RED, 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.01)))
		Kit.text(self, Vector2(x + w / 2, 36.5), "%d%%" % ceili(h.hp / h.max_hp * 100.0), 14, Color.WHITE, w, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 5)
	else:
		Kit.bar(self, r, 0.0, Kit.HP_HERO)
		Kit.text(self, Vector2(x + w / 2, 36.5), "fallen", 14, Kit.RED, w, HORIZONTAL_ALIGNMENT_CENTER, Kit.bold_font(), 5)
	Kit.bar(self, Rect2(x, 45, w, 4), h.res / h.res_max, h.hero.res_color)
	# what is on them, as small pictures over the name: a curse first
	var on: Array[Aura] = []
	if curse:
		on.append(curse)
	for a in h.auras:
		if a != curse and a.id != "sandbox":
			on.append(a)
	var at := size.x - 9.0 - 20.0
	for i in mini(on.size(), 3):
		_small(self, Rect2(at - i * 22.0, 2, 20, 20), on[i])


# A likeness in its hoop. One who has fallen, or been put to rest, is grey under a skull.
func _face(r: Rect2, id: String, edge: Color, alive: bool) -> void:
	Picture.draw_on(self, r, Kit.portrait(id), edge, Color(0, 0, 0, 0), true, Color.WHITE if alive else Color(0.35, 0.38, 0.4))
	if not alive:
		Kit.draw_glyph(self, "skull", r.get_center(), r.size.x * 0.5, Color(Kit.BONE, 0.9))


# A health bar with any shield shown as a paler stretch beyond the health.
func _health(r: Rect2, u: Combatant) -> void:
	var part := u.hp / u.max_hp
	Kit.bar(self, r, part, Kit.HP_HERO if part > 0.35 else Kit.HP_HERO.lerp(Kit.RED, 0.75), false, _was)
	var shield := 0.0
	for a in u.auras:
		shield += a.absorb
	if shield > 0.0:
		var from := r.size.x * clampf(part, 0.0, 1.0)
		var width := minf(r.size.x * shield / u.max_hp, r.size.x - from)
		if width < 8.0:
			# nowhere left to show it: along the end of the bar
			from = r.size.x - 8.0
			width = 8.0
		draw_texture_rect(Kit.art("fill"), Rect2(r.position + Vector2(from, 0), Vector2(width, r.size.y)), false, Color(Kit.SHIELD, 0.95))
		for k in int(width / 6.0):
			draw_line(r.position + Vector2(from + k * 6.0 + 5.0, 1), r.position + Vector2(from + k * 6.0, r.size.y - 1), Color(1, 1, 1, 0.4), 1.5, true)


## A cast as it goes: gold if it can be stopped, grey under a lock if not. One that is yours to stop
## says so.
static func cast_bar(on: CanvasItem, r: Rect2, cast: Cast, my_id: int, px: int) -> void:
	var mine := cast.interruptible and cast.assignee == my_id
	Kit.bar(on, r, cast.t / cast.total, Kit.GOLD if cast.interruptible else Color("8d9a9c"), mine)
	if not cast.interruptible:
		Kit.draw_glyph(on, "lock", Vector2(r.position.x + 9, r.get_center().y), minf(13.0, r.size.y + 2.0), Kit.BONE)
	Kit.text(on, Vector2(r.get_center().x, r.get_center().y + px * 0.35), cast.name, px, Color.WHITE, r.size.x, HORIZONTAL_ALIGNMENT_CENTER, Kit.bold_font(), 5)


# One effect as a small picture: red-edged if it does harm, with the time it has left closing round it.
static func _small(on: CanvasItem, r: Rect2, a: Aura) -> void:
	var rim := Kit.CURSE if a.dispellable else Kit.RED if a.debuff else Kit.HP_HERO
	on.draw_texture_rect(Kit.effect(a.id), r, false)
	if a.dur < 600.0 and a.dur > 0.0:
		AbilityButton.sweep(on, r, 1.0 - clampf(a.t / a.dur, 0.0, 1.0), 0.6)
	on.draw_rect(r, Color(0, 0, 0, 0.9), false, 3.0)
	on.draw_rect(r, rim, false, 1.5)


## The effects on a unit in a row: a picture with the seconds left under it. Harmful ones are edged
## red; on an enemy, yours come first and are edged gold.
static func auras(on: CanvasItem, at: Vector2, u: Combatant, mine_id: int, px: float, most: int) -> void:
	var list := u.auras.filter(func(a: Aura) -> bool: return a.id != "sandbox")
	list.sort_custom(func(a: Aura, b: Aura) -> bool: return a.src_id == mine_id and b.src_id != mine_id)
	for i in mini(list.size(), most):
		var a: Aura = list[i]
		var r := Rect2(at + Vector2(i * (px + 5.0), 0), Vector2(px, px))
		var rim := Kit.HP_HERO
		if a.debuff:
			rim = Kit.CURSE if a.dispellable else Kit.GOLD if a.src_id == mine_id else Kit.RED if u.team == "hero" else Color("8b9698")
		on.draw_texture_rect(Kit.effect(a.id), r, false)
		if a.dur < 600.0 and a.dur > 0.0:
			AbilityButton.sweep(on, r, 1.0 - clampf(a.t / a.dur, 0.0, 1.0), 0.55)
		Kit.draw_box(on, "slot_tint", r.grow(1.5), 9, rim)
		var words := str(int(a.absorb)) if a.absorb > 0.0 else "" if a.t > 600.0 else "%.0f" % a.t if a.t >= 3.0 else "%.1f" % a.t
		if words != "":
			Kit.text(on, Vector2(r.get_center().x, r.end.y - 3.0), words, 14, Kit.SHIELD if a.absorb > 0.0 else Color.WHITE, px + 14.0, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 5)
