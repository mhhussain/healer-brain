class_name MiniChart
extends BaseButton

# The route as a small sea chart: the rooms in ink on paper and the pulls strung along the way.
# Pressing it opens the planner.

var view: MapView


static func make(def: LevelDef, route: Route, party: Array) -> MiniChart:
	var m := MiniChart.new()
	m.name = "Chart"
	m.clip_contents = true
	m.tooltip_text = "Open the chart and plan the route"
	m.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	m.view = MapView.new()
	m.view.small = true
	m.view.party.assign(party)
	m.view.mouse_filter = MOUSE_FILTER_IGNORE
	m.add_child(m.view)
	m.view.set_anchors_preset(PRESET_FULL_RECT)
	for side: Side in [SIDE_LEFT, SIDE_TOP]:
		m.view.set_offset(side, 10)
	for side: Side in [SIDE_RIGHT, SIDE_BOTTOM]:
		m.view.set_offset(side, -10)
	m.view.show_level(def, route)
	return m


func _ready() -> void:
	for s: Signal in [mouse_entered, mouse_exited, focus_entered, focus_exited]:
		s.connect(queue_redraw)


func _draw() -> void:
	var lit := is_hovered() or has_focus(true)
	Kit.draw_box(self, "paper", Rect2(Vector2.ZERO, size).grow(3), 36, Color(1.08, 1.06, 1.0) if lit else Color(0.94, 0.94, 0.94))
