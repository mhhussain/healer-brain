class_name DungeonCard
extends Button

# One of the dungeons to choose from: a painting of it with its name, and what a run of it asks for.

const HIGH := 116.0

var id := ""
var on := false
var timed := 0
var _grow := 0.0


static func make(dungeon: String, chosen: bool, highest: int, on_pressed: Callable) -> DungeonCard:
	var c := DungeonCard.new()
	c.id = dungeon
	c.name = "Dungeon_" + dungeon
	c.on = chosen
	c.timed = highest
	c.theme_type_variation = "Bare"
	c.custom_minimum_size.y = HIGH
	c.clip_contents = false
	c.pressed.connect(on_pressed)
	for state: String in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		c.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	var place := Levels.by_name(dungeon)
	var bosses := place.packs.filter(func(p: Dictionary) -> bool: return p.boss).size()
	c.tooltip_text = "%d packs and %d bosses, to be done in %s. %s" % [place.packs.size() - bosses, bosses, Kit.clock(place.time_limit),
		"It holds more than its count asks for: some packs can be left." if place.count_needed > 0 else "Every pack must fall."]
	return c


func _process(delta: float) -> void:
	var to := 1.0 if is_hovered() or has_focus(true) else 0.0
	if not is_equal_approx(_grow, to):
		_grow = move_toward(_grow, to, delta * 5.0)
		queue_redraw()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	var picture := Kit.tex("art/%s.png" % id)
	var inside := r.grow(-5.0)
	if picture:
		# the painting drifts a little closer when it is pointed at
		var k := inside.size.x / picture.get_width() * (1.0 + 0.05 * _grow)
		var part := inside.size / k
		var from := Vector2((picture.get_width() - part.x) / 2, (picture.get_height() - part.y) * 0.5)
		draw_texture_rect_region(picture, inside, Rect2(from, part), Color.WHITE if on else Color(0.62, 0.68, 0.72).lerp(Color.WHITE, _grow * 0.7))
	draw_texture_rect(_foot(), Rect2(inside.position + Vector2(0, inside.size.y * 0.35), Vector2(inside.size.x, inside.size.y * 0.65)), false)
	Kit.draw_box(self, "card_on_rim" if on else "card_rim", r, 14)
	if has_focus(true):
		Kit.draw_box(self, "focus", r.grow(1), 14)
	var place := Levels.by_name(id)
	Kit.text(self, Vector2(17, size.y - 35), place.name, 25, Color("ffe2a4") if on else Kit.BONE, size.x - 30, HORIZONTAL_ALIGNMENT_LEFT, Kit.title_font(), 7)
	var bosses := place.packs.filter(func(p: Dictionary) -> bool: return p.boss).size()
	var x := 26.0
	for fact: Array in [["swords", str(place.packs.size() - bosses)], ["boss", str(bosses)], ["time", Kit.clock(place.time_limit)]]:
		Kit.draw_glyph(self, fact[0], Vector2(x, size.y - 20), 17, Kit.GOLD if on else Kit.GREY)
		Kit.text(self, Vector2(x + 13, size.y - 14.5), fact[1], 16, Kit.BONE, 70, HORIZONTAL_ALIGNMENT_LEFT)
		x += 32.0 + Kit.bold_font().get_string_size(fact[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	if timed > 0:
		Kit.draw_glyph(self, "star", Vector2(size.x - 24, 23), 17, Kit.GOLD)
		Kit.text(self, Vector2(size.x - 110, 29), str(timed), 18, Kit.BONE, 72, HORIZONTAL_ALIGNMENT_RIGHT, Kit.heavy_font())


static var _dark: GradientTexture2D

static func _foot() -> GradientTexture2D:
	if _dark == null:
		var g := Gradient.new()
		g.colors = PackedColorArray([Color(0.01, 0.04, 0.05, 0.0), Color(0.01, 0.04, 0.05, 0.94)])
		_dark = GradientTexture2D.new()
		_dark.gradient = g
		_dark.width = 4
		_dark.height = 48
		_dark.fill_to = Vector2(0, 1)
	return _dark
