class_name TideBar
extends Control

# How a run stood against the tide: the time it took along the time it had, with a mark where each
# further level would have opened. It fills as it is shown.

var time := 0.0
var limit := 1.0
var _shown := 0.0


static func make(took: float, had: float) -> TideBar:
	var t := TideBar.new()
	t.time = took
	t.limit = had
	t.custom_minimum_size = Vector2(760, 74)
	t.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


func _process(delta: float) -> void:
	if _shown < 1.0:
		_shown = minf(1.0, _shown + delta / 0.9)
		queue_redraw()


func _draw() -> void:
	var r := Rect2(8, 32, size.x - 16, 16)
	var whole := maxf(limit * 1.12, time * 1.02)
	var part := time / whole * ease(_shown, 0.4)
	var late := time > limit
	Kit.bar(self, r, part, Kit.RED if late else Kit.GOLD)
	for step: Array in Items.FAST:
		var x: float = r.position.x + r.size.x * limit * step[0] / whole
		var made: bool = time <= limit * step[0] and _shown >= 1.0
		draw_line(Vector2(x, r.position.y - 6), Vector2(x, r.end.y + 6), Kit.BONE if made else Color(Kit.BONE, 0.5), 2.0)
		for k: int in step[1]:
			Kit.draw_glyph(self, "star", Vector2(x + (k - (step[1] - 1) / 2.0) * 17.0, r.position.y - 17), 16, Kit.GOLD if made else Color(Kit.GREY, 0.4))
		Kit.text(self, Vector2(x, r.end.y + 24), Kit.clock(limit * step[0]), 16, Kit.BONE if made else Kit.GREY, 90)
	var at := Vector2(r.position.x + r.size.x * part, r.get_center().y)
	draw_texture_rect(Kit.art("knob_on"), Rect2(at - Vector2(13, 13), Vector2(26, 26)), false)
	Kit.text(self, Vector2(clampf(at.x, 60, size.x - 60), r.position.y - 11), Kit.clock(time * ease(_shown, 0.4)), 30, Kit.RED if late else Color("fff0c8"), 160, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 7)
