class_name Kit
extends RefCounted

# The interface's look: its colours, letters, frames and pictures, the theme made from them, and
# helpers for building screens and drawing on them. The look is the Harbourmaster's table by
# lamplight: tarnished brass, slate, tarred leather and chart paper.
#
# The pictures are in assets/ui: `frames` (made by tools/art/ui/frames.py), `icons` (painted things,
# by tools/art/ui/icons.py), `portraits` (taken from the figures by tests/tools/portraits.gd),
# `glyphs` (small white signs, washed with a colour here) and `art`.

const BONE := Color("ded5bf")
const INK := Color("0b1a20")
const DEEP := Color("12303a")
const DARK := Color(0.03, 0.075, 0.095, 0.86)
const SOLID := Color(0.045, 0.1, 0.125, 0.97)
const EDGE := Color(0, 0, 0, 0.9)
const GOLD := Color("f2b24c")
const BRASS := Color("c49a58")
const RED := Color("f0654e")
const GREY := Color("a3b5b5")
const GREEN := Color("8fe6b4")
const CURSE := Color("c9a2ff")
const TEAL := Color("5fe3d0")
const HP_HERO := Color("56c07a")
const HP_ENEMY := Color("cf4a3c")
const SHIELD := Color("a6e4f4")
const PAPER := Color("e4d6ae")
const PAPER_INK := Color("33261a")
const ROPE := Color("c2a36b")

const FOLDER := "res://assets/ui/"

static var _theme: Theme
static var _kept := {}


# ---------- pictures

## A picture from assets/ui by its path there, such as "icons/mend.png". Null if there is none.
static func tex(path: String) -> Texture2D:
	if not _kept.has(path):
		_kept[path] = load(FOLDER + path) as Texture2D if ResourceLoader.exists(FOLDER + path) else null
	return _kept[path]


## A frame. They are drawn at twice their size on the screen, to stay sharp on a fine display, so
## the engine is told how large they are to be.
static func art(name: String) -> Texture2D:
	var path := "frames/%s.png" % name
	var known := _kept.has(path)
	var t := tex(path)
	if t and not known:
		RenderingServer.texture_set_size_override(t.get_rid(), t.get_width() / 2, t.get_height() / 2)
	return t


## How large a frame is on the screen.
static func art_size(name: String) -> Vector2:
	return art(name).get_size() / 2.0


static func glyph(name: String) -> Texture2D:
	return tex("glyphs/%s.svg" % name)


static func portrait(id: String) -> Texture2D:
	return tex("portraits/%s.png" % id)


## The picture of an ability, by its id.
static func ability(id: String) -> Texture2D:
	var t := tex("icons/%s.png" % id)
	return t if t else tex("icons/effect.png")


## Effects whose picture is not an ability's or a trinket's of the same name.
const EFFECTS := {"taunt": "challenge", "frenzy": "enrage", "vesper": "vesper_bell", "pitch": "pitch_pot",
	"stormcalling": "effect", "bulwarked": "ward", "lifelined": "sanctuary"}

## The picture of an effect on someone. One that carries its caster's number ("ignite3") is
## the same picture for everyone's.
static func effect(id: String) -> Texture2D:
	var plain := id.rstrip("0123456789")
	return ability(EFFECTS.get(plain, plain))


## Which picture each kind of weapon and armour has, by the last words of its name.
const GEAR_SHAPES := {
	"Hook": "hook", "Censer": "censer", "Crook": "crook", "Mace": "mace", "Candlestick": "candlestick", "Flail": "flail", "Bell Hammer": "hammer", "Staff": "staff",
	"Maul": "maul", "Gaff": "gaff", "Boathook": "gaff", "Adze": "adze", "Marlinspike": "spike", "Cutlass": "cutlass", "Caulking Iron": "iron", "Harpoon": "harpoon",
	"Cassock": "robe", "Habit": "robe", "Cowl": "cowl", "Hauberk": "mail", "Scapular": "robe", "Mantle": "cloak", "Surplice": "robe", "Sandals": "sandals",
	"Coat": "coat", "Oilskin": "coat", "Jerkin": "vest", "Sea Cloak": "cloak", "Apron": "vest", "Brigandine": "vest", "Sou'wester": "hat", "Sea Boots": "boots",
}

## The picture of an item. Null for an empty slot.
static func gear(item: Dictionary) -> Texture2D:
	if item.is_empty():
		return null
	var kind: String = item.kind
	match item.rarity:
		Items.SET:
			return tex("icons/%s.png" % (kind if item.slot == "trinket" else "%s_%s" % [kind, item.slot]))
		Items.LEGENDARY:
			return tex("icons/%s.png" % kind)
	if item.slot == "trinket":
		return tex("icons/%s.png" % kind)
	for noun: String in GEAR_SHAPES:
		if item.name.ends_with(noun):
			return tex("icons/%s.png" % GEAR_SHAPES[noun])
	return tex("icons/%s.png" % ("maul" if item.slot == "weapon" else "coat"))


# ---------- letters

## For titles and names: blackletter's sturdy cousin.
static func title_font() -> Font:
	return _font("title", "Almendra-Bold.ttf")


## For anything to be read; the numbers are all of one width and stand on the line.
static func body_font() -> Font:
	return _font("body", "AlegreyaSans-Medium.ttf")


static func bold_font() -> Font:
	return _font("bold", "AlegreyaSans-Bold.ttf")


static func heavy_font() -> Font:
	return _font("heavy", "AlegreyaSans-ExtraBold.ttf")


static func _font(key: String, file: String) -> Font:
	if not _kept.has(key):
		var f := FontVariation.new()
		f.base_font = load(FOLDER + "fonts/" + file)
		f.opentype_features = {_tag("lnum"): 1, _tag("tnum"): 1}
		var back: Array[Font] = [ThemeDB.fallback_font]
		f.fallbacks = back
		_kept[key] = f
	return _kept[key]


static func _tag(name: String) -> int:
	return TextServerManager.get_primary_interface().name_to_tag(name)


# ---------- the theme

## A frame as a box to put things in. `edge` is how much of the frame's border must not stretch,
## `pad` how far what is inside keeps from the border: one number, or left, top, right, bottom.
static func box(name: String, edge: float, pad: Variant = 0.0, tiled := false) -> StyleBoxTexture:
	var b := StyleBoxTexture.new()
	b.texture = art(name)
	b.set_texture_margin_all(edge)
	if tiled:
		b.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
		b.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	var p: Array = pad if pad is Array else [pad, pad, pad, pad]
	b.content_margin_left = p[0]
	b.content_margin_top = p[1]
	b.content_margin_right = p[2]
	b.content_margin_bottom = p[3]
	return b


static func _button_boxes(t: Theme, kind: String, frame: String, edge: float, pad: Array) -> void:
	for pair: Array in [["normal", ""], ["hover", "_hover"], ["pressed", "_down"], ["hover_pressed", "_down"], ["disabled", "_off"]]:
		t.set_stylebox(pair[0], kind, box(frame + pair[1], edge, pad))
	t.set_stylebox("focus", kind, box("focus", 14, pad))


static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font = body_font()
	t.default_font_size = 16
	t.set_color("font_color", "Label", BONE)
	t.set_constant("line_spacing", "Label", 1)

	# buttons: a slate plate in a brass rim. "Primary" is the one lit plate on a screen
	_button_boxes(t, "Button", "button", 16, [18.0, 9.0, 18.0, 10.0])
	_button_boxes(t, "OptionButton", "button", 16, [14.0, 8.0, 30.0, 9.0])
	for kind: String in ["Button", "OptionButton"]:
		t.set_font("font", kind, bold_font())
		t.set_font_size("font_size", kind, 16)
		t.set_color("font_color", kind, BONE)
		t.set_color("font_hover_color", kind, Color("fff0cc"))
		t.set_color("font_pressed_color", kind, GOLD)
		t.set_color("font_hover_pressed_color", kind, GOLD)
		t.set_color("font_focus_color", kind, Color("fff0cc"))
		t.set_color("font_disabled_color", kind, Color(BONE, 0.38))
		t.set_color("font_outline_color", kind, Color(0, 0, 0, 0.55))
		t.set_constant("outline_size", kind, 3)
		t.set_constant("h_separation", kind, 8)
		for state: String in ["icon_normal_color", "icon_focus_color"]:
			t.set_color(state, kind, BONE)
		t.set_color("icon_hover_color", kind, Color("fff0cc"))
		t.set_color("icon_pressed_color", kind, GOLD)
		t.set_color("icon_hover_pressed_color", kind, GOLD)
		t.set_color("icon_disabled_color", kind, Color(BONE, 0.35))
	t.set_icon("arrow", "OptionButton", _shrunk("arrow"))
	t.set_constant("arrow_margin", "OptionButton", 12)
	t.set_constant("modulate_arrow", "OptionButton", 0)
	t.set_constant("icon_max_width", "OptionButton", 22)
	t.set_type_variation("Primary", "Button")
	_button_boxes(t, "Primary", "primary", 23, [30.0, 11.0, 30.0, 13.0])
	t.set_font("font", "Primary", title_font())
	t.set_font_size("font_size", "Primary", 26)
	for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
		t.set_color(state, "Primary", Color("fff4d8"))
		t.set_color(state.replace("font", "icon").replace("icon_color", "icon_normal_color"), "Primary", Color("fff4d8"))
	t.set_color("font_outline_color", "Primary", Color("4a2208"))
	t.set_constant("outline_size", "Primary", 7)
	t.set_type_variation("Lit", "Button")
	for state: String in ["normal", "hover", "pressed", "hover_pressed"]:
		t.set_stylebox(state, "Lit", box("button_on", 16, [18.0, 9.0, 18.0, 10.0]))
	t.set_color("font_color", "Lit", Color("ffe2a4"))
	t.set_color("icon_normal_color", "Lit", Color("ffe2a4"))
	# a button that is only its picture or its words, with no plate until it is pointed at
	t.set_type_variation("Bare", "Button")
	t.set_stylebox("normal", "Bare", _empty([10.0, 6.0, 10.0, 6.0]))
	t.set_stylebox("disabled", "Bare", _empty([10.0, 6.0, 10.0, 6.0]))
	t.set_stylebox("hover", "Bare", box("plate", 14, [10.0, 6.0, 10.0, 6.0]))
	t.set_stylebox("pressed", "Bare", box("plate", 14, [10.0, 6.0, 10.0, 6.0]))
	# a card that is chosen whole
	t.set_type_variation("Card", "Button")
	for pair: Array in [["normal", "card"], ["hover", "card_hover"], ["pressed", "card_on"], ["hover_pressed", "card_on"], ["disabled", "card"]]:
		t.set_stylebox(pair[0], "Card", box(pair[1], 14, 10.0))
	t.set_type_variation("CardOn", "Card")
	for state: String in ["normal", "hover", "pressed", "hover_pressed"]:
		t.set_stylebox(state, "CardOn", box("card_on", 14, 10.0))
	t.set_stylebox("panel", "Card", box("plate", 14, [14.0, 14.0, 14.0, 12.0]))
	t.set_stylebox("panel", "CardOn", box("card_on", 14, [14.0, 14.0, 14.0, 12.0]))
	# a choice in a tight place: no plate until it is pointed at
	t.set_type_variation("BareOption", "OptionButton")
	t.set_stylebox("normal", "BareOption", _empty([4.0, 6.0, 24.0, 6.0]))
	t.set_stylebox("disabled", "BareOption", _empty([4.0, 6.0, 4.0, 6.0]))
	for state: String in ["hover", "pressed", "hover_pressed"]:
		t.set_stylebox(state, "BareOption", box("field", 14, [4.0, 6.0, 24.0, 6.0]))
	# the round counters levels are chosen with
	for pair: Array in [["Counter", "counter"], ["CounterOn", "counter_on"]]:
		t.set_type_variation(pair[0], "Button")
		t.set_stylebox("normal", pair[0], _picture(pair[1]))
		t.set_stylebox("hover", pair[0], _picture("counter_hover" if pair[0] == "Counter" else "counter_on"))
		t.set_stylebox("pressed", pair[0], _picture("counter_on"))
		t.set_stylebox("hover_pressed", pair[0], _picture("counter_on"))
		t.set_stylebox("disabled", pair[0], _picture("counter_off"))
		t.set_font("font", pair[0], heavy_font())
		t.set_font_size("font_size", pair[0], 19)
		t.set_constant("outline_size", pair[0], 6)
		t.set_color("font_outline_color", pair[0], Color(0.08, 0.05, 0.02, 0.9))
	t.set_color("font_color", "CounterOn", Color("fff2cc"))

	# a box to tick
	for state: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		t.set_stylebox(state, "CheckBox", _empty([4.0, 4.0, 4.0, 4.0]))
	t.set_stylebox("focus", "CheckBox", box("focus", 14, 4.0))
	for pair: Array in [["checked", "check_on"], ["unchecked", "check_off"], ["checked_disabled", "check_on"], ["unchecked_disabled", "check_off"]]:
		t.set_icon(pair[0], "CheckBox", _shrunk(pair[1]))
	t.set_color("font_color", "CheckBox", BONE)
	t.set_color("font_hover_color", "CheckBox", GOLD)
	t.set_color("font_pressed_color", "CheckBox", BONE)
	t.set_color("font_hover_pressed_color", "CheckBox", GOLD)
	t.set_color("font_focus_color", "CheckBox", GOLD)
	t.set_color("font_disabled_color", "CheckBox", Color(BONE, 0.35))
	t.set_constant("h_separation", "CheckBox", 8)

	# frames to hold things
	t.set_stylebox("panel", "PanelContainer", box("panel", 36, 28.0, true))
	t.set_type_variation("Leather", "PanelContainer")
	t.set_stylebox("panel", "Leather", box("panel_leather", 36, 28.0, true))
	t.set_type_variation("Paper", "PanelContainer")
	var sheet := StyleBoxTexture.new()
	sheet.texture = tex("art/sheet.png")
	for pair: Array in [[SIDE_LEFT, 40.0], [SIDE_TOP, 34.0], [SIDE_RIGHT, 40.0], [SIDE_BOTTOM, 36.0]]:
		sheet.set_content_margin(pair[0], pair[1])
	t.set_stylebox("panel", "Paper", sheet)
	t.set_type_variation("Plate", "PanelContainer")
	t.set_stylebox("panel", "Plate", box("plate", 14, [14.0, 10.0, 14.0, 10.0]))
	t.set_type_variation("Inset", "PanelContainer")
	t.set_stylebox("panel", "Inset", box("inset", 14, [12.0, 10.0, 12.0, 10.0]))
	t.set_stylebox("panel", "PopupMenu", box("tooltip", 15, 10.0))
	t.set_stylebox("hover", "PopupMenu", _flat(Color(GOLD, 0.2), 4.0))
	t.set_color("font_color", "PopupMenu", BONE)
	t.set_color("font_hover_color", "PopupMenu", Color("ffe2a4"))
	t.set_font_size("font_size", "PopupMenu", 16)
	t.set_constant("v_separation", "PopupMenu", 7)
	t.set_constant("icon_max_width", "PopupMenu", 26)
	for pair: Array in [["radio_checked", "check_on"], ["radio_unchecked", "check_off"], ["checked", "check_on"], ["unchecked", "check_off"]]:
		t.set_icon(pair[0], "PopupMenu", _shrunk(pair[1], 0.8))
	t.set_stylebox("panel", "TooltipPanel", box("tooltip", 15, [14.0, 10.0, 14.0, 11.0]))
	t.set_color("font_color", "TooltipLabel", BONE)
	t.set_font_size("font_size", "TooltipLabel", 15)

	# a line to write on
	for pair: Array in [["normal", "field"], ["read_only", "field"]]:
		t.set_stylebox(pair[0], "LineEdit", box(pair[1], 14, [12.0, 7.0, 12.0, 8.0]))
	t.set_stylebox("focus", "LineEdit", box("focus", 14, 8.0))
	t.set_color("font_color", "LineEdit", BONE)
	t.set_color("font_placeholder_color", "LineEdit", Color(GREY, 0.6))
	t.set_color("caret_color", "LineEdit", GOLD)
	t.set_color("selection_color", "LineEdit", Color(GOLD, 0.35))

	# sliders and bars
	t.set_stylebox("slider", "HSlider", _bar("groove"))
	t.set_stylebox("grabber_area", "HSlider", _bar("groove_on"))
	t.set_stylebox("grabber_area_highlight", "HSlider", _bar("groove_on"))
	t.set_icon("grabber", "HSlider", _shrunk("knob"))
	t.set_icon("grabber_highlight", "HSlider", _shrunk("knob_on"))
	t.set_icon("grabber_disabled", "HSlider", _shrunk("knob"))
	for kind: String in ["VScrollBar", "HScrollBar"]:
		t.set_stylebox("scroll", kind, box("scroll_track", 5, 6.0))
		t.set_stylebox("grabber", kind, box("scroll", 5, 6.0))
		t.set_stylebox("grabber_highlight", kind, box("scroll_on", 5, 6.0))
		t.set_stylebox("grabber_pressed", kind, box("scroll_on", 5, 6.0))
	t.set_stylebox("background", "ProgressBar", box("trough", 8, 3.0))
	var lamp_fill := box("fill", 3)
	lamp_fill.modulate_color = GOLD
	lamp_fill.expand_margin_left = -3
	lamp_fill.expand_margin_right = -3
	lamp_fill.expand_margin_top = -3
	lamp_fill.expand_margin_bottom = -3
	t.set_stylebox("fill", "ProgressBar", lamp_fill)

	# tabs
	t.set_stylebox("panel", "TabContainer", box("inset", 14, [22.0, 18.0, 22.0, 18.0]))
	t.set_stylebox("tabbar_background", "TabContainer", _empty([0, 0, 0, 0]))
	for pair: Array in [["tab_unselected", "button"], ["tab_hovered", "button_hover"], ["tab_selected", "button_on"], ["tab_disabled", "button_off"]]:
		t.set_stylebox(pair[0], "TabContainer", box(pair[1], 16, [20.0, 9.0, 20.0, 10.0]))
	t.set_stylebox("tab_focus", "TabContainer", box("focus", 14, 4.0))
	t.set_font("font", "TabContainer", bold_font())
	t.set_font_size("font_size", "TabContainer", 17)
	t.set_color("font_unselected_color", "TabContainer", BONE)
	t.set_color("font_hovered_color", "TabContainer", Color("fff0cc"))
	t.set_color("font_selected_color", "TabContainer", Color("ffe2a4"))
	t.set_constant("side_margin", "TabContainer", 0)
	t.set_constant("icon_max_width", "TabContainer", 20)
	_theme = t
	return t


static func _empty(pad: Array) -> StyleBoxEmpty:
	var b := StyleBoxEmpty.new()
	b.content_margin_left = pad[0]
	b.content_margin_top = pad[1]
	b.content_margin_right = pad[2]
	b.content_margin_bottom = pad[3]
	return b


static func _flat(fill: Color, round := 0.0) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = fill
	b.set_corner_radius_all(int(round))
	return b


# a frame used whole, stretched to its button
static func _picture(name: String) -> StyleBoxTexture:
	return box(name, 0, 0.0)


static func _bar(name: String) -> StyleBoxTexture:
	return box(name, 5, 6.0)


# The theme draws its small pictures at the size they say they are, so they are cut to size here.
static func _shrunk(name: String, by := 1.0) -> Texture2D:
	var key := "small/%s/%s" % [name, by]
	if not _kept.has(key):
		_kept[key] = Shrunk.of(art(name), art_size(name) * by)
	return _kept[key]


# ---------- building screens

static func label(text: String, px := 16, color := BONE, bold := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_color_override("font_color", color)
	if bold:
		l.add_theme_font_override("font", bold_font())
	return l


## A heading, in the title letters.
static func title(text: String, px := 26, color := GOLD) -> Label:
	var l := label(text, px, color)
	l.add_theme_font_override("font", title_font())
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	l.add_theme_constant_override("outline_size", 6)
	return l


## A label that wraps onto as many lines as it needs within its width.
static func para(text: String, px := 15, color := BONE, width := 0.0) -> Label:
	var l := label(text, px, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if width > 0.0:
		l.custom_minimum_size.x = width
	return l


static func button(text: String, on_pressed: Callable, px := 16, sign := "") -> Button:
	var b := Button.new()
	b.text = text
	if px != 16:
		b.add_theme_font_size_override("font_size", px)
	if sign != "":
		b.icon = glyph(sign)
		b.add_theme_constant_override("icon_max_width", int(px * 1.2))
	if on_pressed.is_valid():
		b.pressed.connect(on_pressed)
	return b


## The one lit button of a screen.
static func primary(text: String, on_pressed: Callable, px := 26) -> Button:
	var b := button(text, on_pressed)
	b.theme_type_variation = "Primary"
	if px != 26:
		b.add_theme_font_size_override("font_size", px)
	return b


static func vbox(gap := 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", gap)
	return v


static func hbox(gap := 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", gap)
	return h


static func gap(stretch := true, width := 0.0) -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.custom_minimum_size.x = width
	if stretch:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return c


## A frame round something: "" for the great panel, or "Leather", "Paper", "Plate" or "Inset".
static func framed(kind: String, inside: Control) -> PanelContainer:
	var p := PanelContainer.new()
	if kind != "":
		p.theme_type_variation = kind
	p.add_child(inside)
	return p


## A small white sign, washed with a colour.
static func sign_of(name: String, px := 18.0, color := GREY) -> TextureRect:
	var r := TextureRect.new()
	r.texture = glyph(name)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = Vector2(px, px)
	r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	r.modulate = color
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


## A sign with words after it.
static func fact(sign: String, words: String, px := 15, color := BONE, tip := "") -> HBoxContainer:
	var row := hbox(6)
	row.add_child(sign_of(sign, px + 3.0, Color(GOLD, 0.9)))
	var l := label(words, px, color)
	l.name = "Words"
	row.add_child(l)
	if tip != "":
		row.tooltip_text = tip
		row.mouse_filter = Control.MOUSE_FILTER_STOP
	return row


## A brass line across, to part one thing from the next.
static func divider(width := 0.0) -> TextureRect:
	var r := TextureRect.new()
	r.texture = art("divider")
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.custom_minimum_size = Vector2(width, 14)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


## A screen: a dim backdrop over everything, with one panel in the middle to fill.
static func screen(dim := 0.5, frame := "") -> Control:
	var root := Control.new()
	root.theme = theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(shade(dim))
	var centre := CenterContainer.new()
	centre.name = "Centre"
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(centre)
	var panel := PanelContainer.new()
	panel.name = "Panel"
	if frame != "":
		panel.theme_type_variation = frame
	centre.add_child(panel)
	return root


static func shade(dim: float) -> ColorRect:
	var s := ColorRect.new()
	s.name = "Shade"
	s.color = Color(0.015, 0.045, 0.06, dim)
	s.set_anchors_preset(Control.PRESET_FULL_RECT)
	return s


static func panel_of(screen_root: Control) -> PanelContainer:
	return screen_root.get_node("Centre/Panel")


## A screen that fills the window: its name across the top with the way back on the left, `tools` on
## the right, and under them whatever is put in the box called "Body". `inset` draws its sides in.
static func page(words: String, on_back: Callable, dim := 0.45, tools: Array = [], inset := 0) -> Control:
	var root := Control.new()
	root.theme = theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(shade(dim))
	var edge := MarginContainer.new()
	edge.name = "Edge"
	edge.set_anchors_preset(Control.PRESET_FULL_RECT)
	for side: String in ["left", "right"]:
		edge.add_theme_constant_override("margin_" + side, 30 + inset)
	edge.add_theme_constant_override("margin_top", 18)
	edge.add_theme_constant_override("margin_bottom", 20)
	root.add_child(edge)
	var col := vbox(12)
	col.name = "Column"
	edge.add_child(col)
	var head := hbox(16)
	head.name = "Head"
	if on_back.is_valid():
		var back := button("Back", on_back, 16, "back")
		back.name = "Back"
		back.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		head.add_child(back)
	var name_label := title(words, 34)
	name_label.name = "PageName"
	head.add_child(name_label)
	head.add_child(gap())
	for t: Control in tools:
		t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		head.add_child(t)
	col.add_child(head)
	var body := hbox(20)
	body.name = "Body"
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(body)
	return root


static func body_of(page_root: Control) -> HBoxContainer:
	return page_root.get_node("Edge/Column/Body")


static func clock(seconds: float) -> String:
	return "%d:%02d" % [int(seconds) / 60, int(seconds) % 60]


## 1234567 as "1,234,567".
static func number(n: float) -> String:
	var s := str(roundi(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(-3)
	return s + out


# ---------- drawing

## Text centred on a point, with a dark outline so it reads over anything.
static func text(on: CanvasItem, at: Vector2, s: String, px: int, color: Color, width := 240.0, align := HORIZONTAL_ALIGNMENT_CENTER, font: Font = null, outline := 5) -> void:
	var f := font if font else bold_font()
	var from := Vector2(at.x - width / 2, at.y) if align == HORIZONTAL_ALIGNMENT_CENTER else at
	if outline > 0:
		on.draw_string_outline(f, from, s, align, width, px, outline, Color(0.01, 0.03, 0.04, color.a))
	on.draw_string(f, from, s, align, width, px, color)


## A frame drawn straight onto something, stretched between its borders.
static func draw_box(on: CanvasItem, name: String, r: Rect2, edge: float, wash := Color.WHITE) -> void:
	var key := "box/%s/%s/%s" % [name, edge, wash.to_html()]
	if not _kept.has(key):
		var b := box(name, edge)
		b.modulate_color = wash
		_kept[key] = b
	on.draw_style_box(_kept[key], r)


static func draw_glyph(on: CanvasItem, name: String, at: Vector2, px: float, color := BONE) -> void:
	on.draw_texture_rect(glyph(name), Rect2(at - Vector2(px, px) / 2, Vector2(px, px)), false, color)


## A bar in its trough: how full it is, the colour in it, and, paler behind it, how full it was a
## moment ago.
static func bar(on: CanvasItem, r: Rect2, part: float, fill: Color, marked := false, was := 0.0) -> void:
	var slim := r.size.y < 9.0
	if slim:
		draw_box(on, "trough_slim", r.grow(1.5), 4)
	else:
		draw_box(on, "trough", r.grow(3), 8)
	if was > part:
		on.draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(was, 0.0, 1.0), r.size.y)), Color("f7e2b0", 0.85))
	part = clampf(part, 0.0, 1.0)
	if part > 0.0:
		on.draw_texture_rect(art("fill"), Rect2(r.position, Vector2(maxf(r.size.x * part, 1.0), r.size.y)), false, fill)
		if part < 0.995 and not slim:
			# the bright edge where the colour stops
			on.draw_rect(Rect2(r.position + Vector2(r.size.x * part - 1.5, 0), Vector2(1.5, r.size.y)), Color(fill.lightened(0.6), 0.9))
	if marked:
		on.draw_rect(r.grow(3), GOLD, false, 2.0)


## "a", "a and b", "a, b and c".
static func listed(words: Array) -> String:
	if words.size() <= 1:
		return "".join(words)
	return ", ".join(words.slice(0, -1)) + " and " + str(words[-1])
