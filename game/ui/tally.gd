class_name Tally
extends Control

# A number with a bar behind it, so that four of them can be compared by eye.

var number := 0.0
var part := 0.0
var color := Kit.GOLD


static func make(n: float, share: float, wash: Color) -> Tally:
	var t := Tally.new()
	t.number = n
	t.part = share
	t.color = wash
	t.custom_minimum_size = Vector2(120, 26)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


func _draw() -> void:
	Kit.bar(self, Rect2(3, 5, size.x - 6, size.y - 10), part, color)
	Kit.text(self, Vector2(size.x / 2, size.y / 2 + 6), Kit.number(number), 17, Color.WHITE, size.x, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font())
