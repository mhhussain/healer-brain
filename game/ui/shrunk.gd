class_name Shrunk
extends Texture2D

# A picture that gives its size as smaller than it is, for the places in a theme that draw a picture
# at the size it says it has. The detail is kept for a fine display.

var _of: Texture2D
var _size := Vector2.ONE


static func of(picture: Texture2D, size: Vector2) -> Shrunk:
	var s := Shrunk.new()
	s._of = picture
	s._size = size
	return s


func _get_width() -> int:
	return int(_size.x)


func _get_height() -> int:
	return int(_size.y)


func _has_alpha() -> bool:
	return true


func _draw(to: RID, at: Vector2, wash: Color, turned: bool) -> void:
	_of.draw_rect(to, Rect2(at, _size), false, wash, turned)


func _draw_rect(to: RID, r: Rect2, tiled: bool, wash: Color, turned: bool) -> void:
	_of.draw_rect(to, r, tiled, wash, turned)


func _draw_rect_region(to: RID, r: Rect2, part: Rect2, wash: Color, turned: bool, clip: bool) -> void:
	_of.draw_rect_region(to, r, Rect2(part.position * 2.0, part.size * 2.0), wash, turned, clip)
