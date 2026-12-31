class_name Fade
extends TextureRect

# Darkness that comes in from one side of the screen, for words to stand on.

const LEFT := 0
const RIGHT := 1
const TOP := 2
const BOTTOM := 3


static func make(side: int, depth: float, strength: float, color := Color(0.012, 0.04, 0.055)) -> Fade:
	var f := Fade.new()
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	g.colors = PackedColorArray([Color(color, strength), Color(color, strength * 0.72), Color(color, 0.0)])
	var t := GradientTexture2D.new()
	t.gradient = g
	t.width = 64 if side < 2 else 4
	t.height = 4 if side < 2 else 64
	t.fill_from = [Vector2(0, 0), Vector2(1, 0), Vector2(0, 0), Vector2(0, 1)][side]
	t.fill_to = [Vector2(1, 0), Vector2(0, 0), Vector2(0, 1), Vector2(0, 0)][side]
	f.texture = t
	f.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	f.stretch_mode = TextureRect.STRETCH_SCALE
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.set_anchors_and_offsets_preset([PRESET_LEFT_WIDE, PRESET_RIGHT_WIDE, PRESET_TOP_WIDE, PRESET_BOTTOM_WIDE][side])
	match side:
		LEFT: f.offset_right = depth
		RIGHT: f.offset_left = -depth
		TOP: f.offset_bottom = depth
		BOTTOM: f.offset_top = -depth
	return f
