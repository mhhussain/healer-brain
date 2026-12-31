class_name Picture
extends BaseButton

# A painted thing in a metal rim: an ability, an item, a likeness. The rim can take a colour (an
# item's rarity, a hero's own), a number can sit in its corner, and resting the pointer on it says
# what it is. It can be pressed if it is told to be.

var texture: Texture2D
## The rim's colour; clear for plain brass.
var rim := Color(0, 0, 0, 0)
## The ground behind a thing that has none of its own; clear for none.
var ground := Color(0, 0, 0, 0)
var round_ := false
## Small letters in the lower right corner.
var corner := ""
## A sign shown faintly when there is no picture.
var blank := ""
var chosen := false
## A small likeness in the upper right corner: who has it on.
var badge: Texture2D
var badge_color := Color.WHITE
## Makes what is shown when the pointer rests here: func() -> Control.
var tip := Callable()


static func make(picture: Texture2D, px: float, tip_maker := Callable()) -> Picture:
	var p := Picture.new()
	p.texture = picture
	p.custom_minimum_size = Vector2(px, px)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.focus_mode = Control.FOCUS_NONE
	p.tip = tip_maker
	if tip_maker.is_valid():
		p.tooltip_text = " "
	else:
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


## An item in its rarity's rim, with its item level; or an empty slot.
static func of_item(item: Dictionary, px: float, slot := "", more: Array = []) -> Picture:
	if item.is_empty():
		var none := make(null, px, func() -> Control: return Tip.build(Items.SLOT_NAMES.get(slot, ""), Kit.GREY, ["Nothing here yet. Finished runs give gear."]) if slot != "" else null)
		none.blank = slot
		none.rim = Color(0.42, 0.46, 0.46)
		return none
	var p := make(Kit.gear(item), px, func() -> Control: return Tip.of_item(item, more))
	p.rim = Items.color(item)
	p.ground = p.rim
	p.corner = str(item.ilvl)
	return p


static func of_hero(id: String, px: float) -> Picture:
	var def := Heroes.by_id(id)
	var p := make(Kit.portrait(id), px, func() -> Control: return Tip.build(def.name, def.color.lightened(0.2), [["%s. %s" % [def.title, def.sub], Kit.GREY], def.how_to]))
	p.rim = def.color
	p.round_ = true
	return p


static func of_enemy(id: String, px: float, level := 1, count := 0) -> Picture:
	var p := make(Kit.portrait(id), px, func() -> Control: return Tip.of_enemy(id, level, count))
	p.round_ = true
	if Enemies.by_id(id).boss:
		p.rim = Kit.RED
	return p


static func of_ability(hero: HeroDef, ab: AbilityDef, px: float) -> Picture:
	return make(Kit.ability(ab.id), px, func() -> Control: return Tip.of_ability(hero, ab))


## Lets it be pressed, by the mouse and from the keyboard.
func pressable(on_pressed: Callable) -> Picture:
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_ALL
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	pressed.connect(on_pressed)
	return self


func _ready() -> void:
	for s: Signal in [mouse_entered, mouse_exited, focus_entered, focus_exited, button_down, button_up]:
		s.connect(queue_redraw)


func _make_custom_tooltip(_text: String) -> Object:
	return tip.call() if tip.is_valid() else null


func _draw() -> void:
	draw_on(self, Rect2(Vector2.ZERO, size), texture, rim, ground, round_)
	if texture == null and blank != "":
		Kit.draw_glyph(self, blank, size / 2, size.x * 0.46, Color(Kit.GREY, 0.35))
	if corner != "":
		var px := clampi(int(size.x * 0.27), 13, 20)
		Kit.text(self, Vector2(0, size.y - px * 0.38), corner, px, Color.WHITE, size.x - px * 0.42, HORIZONTAL_ALIGNMENT_RIGHT, Kit.heavy_font(), 5)
	if badge:
		var w := size.x * 0.4
		draw_on(self, Rect2(size.x - w * 0.86, -w * 0.14, w, w), badge, badge_color, Color(0, 0, 0, 0), true)
	var lit := focus_mode != FOCUS_NONE and (is_hovered() or has_focus(true))
	if chosen or lit:
		var r := Rect2(Vector2.ZERO, size).grow(1.0)
		if round_:
			draw_arc(size / 2, size.x / 2 - 1.5, 0, TAU, 48, Kit.GOLD if chosen else Color("fff0cc"), 3.0, true)
		else:
			Kit.draw_box(self, "focus", r.grow(2), 14, Color.WHITE if lit else Kit.GOLD)


## Draws a thing in its rim onto anything.
static func draw_on(on: CanvasItem, r: Rect2, picture: Texture2D, rim_color := Color(0, 0, 0, 0), ground_color := Color(0, 0, 0, 0), as_round := false, wash := Color.WHITE) -> void:
	var inside := r.grow(-r.size.x * (0.055 if as_round else 0.045))
	if as_round:
		if picture:
			# the picture cut to a circle
			var pts := PackedVector2Array()
			var uvs := PackedVector2Array()
			var k := 40
			for i in k:
				var way := Vector2.from_angle(i * TAU / k)
				pts.append(inside.get_center() + way * inside.size.x / 2)
				uvs.append(Vector2(0.5, 0.5) + way * 0.5)
			on.draw_colored_polygon(pts, wash, uvs, picture)
		else:
			on.draw_circle(inside.get_center(), inside.size.x / 2, Color(0.02, 0.05, 0.07, 0.9))
		var hoop := "hoop" if rim_color.a <= 0.0 else "hoop_tint"
		on.draw_texture_rect(Kit.art(hoop), r.grow(r.size.x * 0.04), false, Color(wash, wash.a) if rim_color.a <= 0.0 else Color(rim_color.lightened(0.12), wash.a))
		return
	if picture == null or ground_color.a > 0.0:
		on.draw_rect(inside, Color(0.03, 0.07, 0.09, 0.94))
	if ground_color.a > 0.0:
		on.draw_texture_rect(Kit.tex("frames/glow.png"), inside, false, Color(ground_color.darkened(0.25), 0.62 * wash.a))
	if picture:
		on.draw_texture_rect(picture, inside.grow(-1.0 if ground_color.a > 0.0 else 0.0), false, wash)
	var edge := minf(14.0, r.size.x * 0.3)
	if rim_color.a > 0.0:
		Kit.draw_box(on, "slot_tint", r, edge, Color(rim_color.lightened(0.08), wash.a))
	else:
		Kit.draw_box(on, "slot", r, edge, Color(1, 1, 1, wash.a))
