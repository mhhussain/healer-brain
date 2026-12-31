class_name Hud
extends Control

# The interface during a run. From the bottom up: the action bar, with the gear buttons beside
# it for anything worn that is pressed; the party in one row; then
# your frame on the left and your target's on the right, with your cast bar between them.
# In the top right corner is the run: the clock as a dial, the count, the lamps lit, the deaths and
# the next pull. A boss has a frame of its own at the top, and what must be known now is said on a
# banner under it. The middle of the screen is left to the fight.

signal ability_clicked(idx: int)
signal gear_clicked(slot: int)
signal frame_clicked(hero_id: int, event: InputEventMouseButton)

@export var run: Run

var _tip_for := -1
var _tip_gear := -1
var _gear: HBoxContainer
var _alerts: Array[Dictionary] = []

const ALERT_LIFE := 3.6

var _tip: PanelContainer
var _tip_title: Label
var _tip_body: Label
var _bottom: VBoxContainer
var _clock: RunClock
var _boss: BossFrame
var _danger := 0.0
# the fight the last banner was for
var _announced := -1


func _ready() -> void:
	theme = Kit.theme()
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	# the ground is darkened under the frames, so that they sit on something
	add_child(Fade.make(Fade.BOTTOM, 250, 0.55))
	_bottom = Kit.vbox(8)
	_bottom.name = "Bottom"
	_bottom.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bottom.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_bottom.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_bottom.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_bottom.offset_bottom = -12
	add_child(_bottom)

	# you on the left, your target on the right, your cast bar between
	var units := Kit.hbox(0)
	units.mouse_filter = Control.MOUSE_FILTER_IGNORE
	units.add_child(_frame("player", 0))
	units.add_child(Kit.gap())
	units.add_child(_frame("target", 0))
	_bottom.add_child(units)

	var party := Kit.hbox(10)
	party.name = "Party"
	party.mouse_filter = Control.MOUSE_FILTER_IGNORE
	party.alignment = BoxContainer.ALIGNMENT_CENTER
	for i in 4:
		party.add_child(_frame("party", i))
	_bottom.add_child(party)

	var actions := Kit.hbox(8)
	actions.name = "Actions"
	actions.mouse_filter = Control.MOUSE_FILTER_IGNORE
	actions.alignment = BoxContainer.ALIGNMENT_CENTER
	for i in 6:
		var b := AbilityButton.new()
		b.idx = i
		b.run = run
		b.used.connect(func(idx: int) -> void: ability_clicked.emit(idx))
		b.hovered.connect(_on_hover)
		actions.add_child(b)
	_bottom.add_child(actions)

	# beside the bar, not in it: the bar stays in the middle whatever is worn
	_gear = Kit.hbox(8)
	_gear.name = "Gear"
	_gear.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for slot in 3:
		var g := GearButton.new()
		g.slot = slot
		g.run = run
		g.visible = false
		g.used.connect(func(at: int) -> void: gear_clicked.emit(at))
		g.hovered.connect(func(at: int, on: bool) -> void:
			if on:
				_tip_gear = at
			elif _tip_gear == at:
				_tip_gear = -1)
		_gear.add_child(g)
	add_child(_gear)

	_clock = RunClock.new()
	_clock.name = "Clock"
	_clock.run = run
	_clock.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_clock.position += Vector2(-RunClock.SIZE.x - 14, 12)
	add_child(_clock)
	_boss = BossFrame.new()
	_boss.name = "Boss"
	_boss.run = run
	_boss.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_boss.position += Vector2(-BossFrame.SIZE.x / 2, 12)
	add_child(_boss)

	_tip = PanelContainer.new()
	_tip.name = "Tip"
	_tip.add_theme_stylebox_override("panel", Kit.box("tooltip", 15, [16.0, 12.0, 16.0, 13.0]))
	_tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tip.visible = false
	var words := Kit.vbox(3)
	_tip_title = Kit.title("", 21)
	_tip_body = Kit.para("", 16, Kit.BONE, 340.0)
	words.add_child(_tip_title)
	words.add_child(_tip_body)
	_tip.add_child(words)
	add_child(_tip)


func _frame(kind: String, slot: int) -> UnitFrame:
	var f := UnitFrame.new()
	f.kind = kind
	f.slot = slot
	f.run = run
	f.name = kind.capitalize() + (str(slot) if kind == "party" else "")
	f.clicked.connect(func(id: int, event: InputEventMouseButton) -> void: frame_clicked.emit(id, event))
	return f


## The frame of the party member in that place, for tests and for pointing at.
func party_frame(slot: int) -> UnitFrame:
	return _bottom.get_node("Party").get_child(slot)


func action_button(idx: int) -> AbilityButton:
	return _bottom.get_node("Actions").get_child(idx)


func gear_button(slot: int) -> GearButton:
	return _gear.get_child(slot)


func _on_hover(idx: int, on: bool) -> void:
	if on:
		_tip_for = idx
	elif _tip_for == idx:
		_tip_for = -1


## Something that must be known now, on a banner across the top for a few seconds. `sign` is the
## small picture before it; one is picked from the words if none is given.
func alert(text: String, sign := "", under := "") -> void:
	if sign == "":
		var low := text.to_lower()
		sign = "lamp" if low.contains("lamp") or low.contains("burn") else "map" if low.contains("map") else ""
	_alerts.append({"text": text, "sign": sign, "under": under, "t": 0.0})
	if _alerts.size() > 3:
		_alerts.pop_front()


func _process(delta: float) -> void:
	for a in _alerts:
		a.t += delta
	_alerts = _alerts.filter(func(a: Dictionary) -> bool: return a.t < ALERT_LIFE)
	var p := run.combat.player if run and run.combat else null
	if p:
		_announce(run.combat)
		var low := clampf((0.4 - p.hp / p.max_hp) / 0.3, 0.0, 1.0) if p.alive else 0.75
		_danger = move_toward(_danger, low, delta * 2.0)
	var actions := _bottom.get_node("Actions") as Control
	var last := actions.get_child(actions.get_child_count() - 1) as Control
	_gear.position = last.global_position - global_position + Vector2(last.size.x + 18, last.size.y - _gear.size.y)
	var worn: Dictionary = run.combat.gear_state(p, _tip_gear) if p and _tip_gear >= 0 else {}
	_tip.visible = p != null and ((_tip_for >= 0 and _tip_for < p.hero.abilities.size()) or not worn.is_empty())
	if _tip.visible:
		var over: Control = null
		if not worn.is_empty():
			_tip_title.text = worn.item.name
			_tip_title.add_theme_color_override("font_color", Items.color(worn.item))
			_tip_body.text = Items.describe(worn.item) + "\n" + Items.kind_words(worn.item)
			over = gear_button(_tip_gear)
		else:
			var ab := p.hero.abilities[_tip_for]
			_tip_title.text = ab.name
			_tip_title.add_theme_color_override("font_color", p.hero.color.lightened(0.25))
			_tip_body.text = AbilityButton.details(p.hero, ab)
			var keys := Bindings.label(Run.keys, p.hero.id, ab.id)
			if keys.contains("·"):
				_tip_body.text += "\nKeys: " + keys
			over = action_button(_tip_for)
		_tip.reset_size()
		var middle := over.global_position.x - global_position.x + over.size.x / 2
		_tip.position = Vector2(clampf(middle - _tip.size.x / 2, 8.0, size.x - _tip.size.x - 8.0), over.global_position.y - global_position.y - _tip.size.y - 12)
	queue_redraw()


# Says which pull a fight is as it begins, and names a boss.
func _announce(c: Combat) -> void:
	if not c.in_combat:
		_announced = -1
		return
	var pack: Pack = null
	for one in c.packs:
		if one.engaged and not one.cleared and (pack == null or one.boss):
			pack = one
	if pack == null or _announced >= 0:
		if pack == null or not pack.boss or _announced == pack.id:
			return
	_announced = pack.id
	if pack.name == "":
		return
	alert(pack.name, "boss" if pack.boss else "swords", "" if c.fight.get("index", -1) < 0 else "Pull %d" % (c.fight.index + 1))


func _draw() -> void:
	if run == null or run.combat == null or run.combat.player == null:
		return
	var c := run.combat
	var p := c.player
	var mid := size.x / 2

	# the edges of the screen redden as your health runs out
	if _danger > 0.0:
		var beat := 0.78 + 0.22 * sin(Time.get_ticks_msec() * 0.006)
		draw_texture_rect(Kit.tex("frames/edge.png"), Rect2(Vector2.ZERO, size), false, Color(0.62, 0.05, 0.04, _danger * 0.8 * beat))

	_draw_alerts(mid)

	# between your frame and your target's: your cast, and why a press did nothing
	var top := _bottom.position.y
	if p.cast:
		var r := Rect2(mid - 102, top + 34, 204, 17)
		var icon: Texture2D = Kit.ability(p.hero.abilities[p.cast.ab_idx].id) if p.cast.ab_idx >= 0 else null
		if icon:
			Picture.draw_on(self, Rect2(r.position + Vector2(-2, -34), Vector2(30, 30)), icon)
		Kit.bar(self, r, p.cast.t / p.cast.total, Kit.GOLD)
		Kit.text(self, Vector2(r.position.x + (34 if icon else 0), r.position.y - 10), p.cast.name, 17, Kit.BONE, 170, HORIZONTAL_ALIGNMENT_LEFT)
		Kit.text(self, Vector2(r.position.x, r.end.y - 3.5), "%.1f" % maxf(0.0, p.cast.total - p.cast.t), 15, Color.WHITE, r.size.x - 7, HORIZONTAL_ALIGNMENT_RIGHT, Kit.heavy_font())
	if c.error != "":
		var fade := clampf(3.0 - c.error_t * 2.0, 0.0, 1.0)
		var words := c.error
		var wide := Kit.bold_font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 60.0
		draw_texture_rect(Kit.art("banner"), Rect2(mid - wide * 0.75, top - 38, wide * 1.5, 30), false, Color(1, 1, 1, fade * 0.8))
		Kit.text(self, Vector2(mid, top - 17), words, 17, Color(Kit.RED.lightened(0.2), fade), 600.0)


# The newest is the largest; what it pushed down fades under it.
func _draw_alerts(mid: float) -> void:
	var y := 112.0 if _boss.visible else 34.0
	for i in range(_alerts.size() - 1, -1, -1):
		var a := _alerts[i]
		var newest := i == _alerts.size() - 1
		var come := clampf(a.t * 6.0, 0.0, 1.0)
		var fade: float = clampf((ALERT_LIFE - a.t) * 2.0, 0.0, 1.0) * come * (1.0 if newest else 0.6)
		var px := 32 if newest else 20
		var font := Kit.title_font()
		var wide := font.get_string_size(a.text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		# a long one is made to fit between the corners
		while wide > size.x - 640.0 and px > 18:
			px -= 2
			wide = font.get_string_size(a.text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		var high := px * 1.75 + (18.0 if a.under != "" else 0.0)
		var band := (wide + 170.0) * (1.25 - 0.25 * come)
		draw_texture_rect(Kit.art("banner"), Rect2(mid - band * 0.72, y, band * 1.44, high), false, Color(1, 1, 1, fade))
		var line := y + px * 1.18
		if a.under != "":
			Kit.text(self, Vector2(mid, y + 20), a.under, 16, Color(Kit.GREY, fade), 300.0)
			line += 16.0
		if a.sign != "":
			Kit.draw_glyph(self, a.sign, Vector2(mid - wide / 2 - px * 0.75, line - px * 0.34), px * 0.9, Color(Kit.GOLD, fade))
		Kit.text(self, Vector2(mid, line), a.text, px, Color(Color("ffe2a4") if newest else Kit.BONE, fade), wide + 60.0, HORIZONTAL_ALIGNMENT_CENTER, font, 8)
		y += high + 4.0


## Which pull of the plan is being fought or comes next: "    Next: pull 3". Nothing once the
## plan has run out.
static func pull_words(c: Combat) -> String:
	if c.in_combat:
		return "    Pull %d" % (c.fight.index + 1) if c.fight.get("index", -1) >= 0 else ""
	var next := c.next_pull()
	return "    Next: pull %d" % (next.index + 1) if next.get("index", -1) >= 0 else ""


## "Count 31%    Lamps 0/3    Deaths 1 (+5 s)"
static func progress(c: Combat) -> String:
	var bosses := c.packs.filter(func(p: Pack) -> bool: return p.boss)
	var goal := c.count_goal()
	var line := "Count %d%%" % (c.count() * 100 / goal if goal > 0 else 100)
	if not bosses.is_empty():
		line += "    Lamps %d/%d" % [bosses.filter(func(p: Pack) -> bool: return p.cleared).size(), bosses.size()]
	if c.deaths > 0:
		line += "    Deaths %d (+%d s)" % [c.deaths, c.deaths * Combat.DEATH_PENALTY]
	return line
