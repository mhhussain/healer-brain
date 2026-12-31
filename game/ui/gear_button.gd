class_name GearButton
extends Control

# One of the three small gear buttons beside the action bar: what is worn in the slot, in its
# rarity's rim, with the slot's key and its cooldown sweeping round it. A slot with nothing to
# press shows no button at all. Click it to use it; hold the mouse over it to read what it does.

signal used(slot: int)
signal hovered(slot: int, on: bool)

## 0 the weapon, 1 the armour, 2 the trinket.
var slot := 2
var run: Run

var _hot := false
var _glint := 0.0
var _cooling := false


func _ready() -> void:
	custom_minimum_size = Vector2(54, 54)
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_entered.connect(func() -> void:
		_hot = true
		hovered.emit(slot, true))
	mouse_exited.connect(func() -> void:
		_hot = false
		hovered.emit(slot, false))


func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb and mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
		used.emit(slot)
		accept_event()


## What the button has to show, or empty.
func state() -> Dictionary:
	if run == null or run.combat == null or run.combat.player == null:
		return {}
	return run.combat.gear_state(run.combat.player, slot)


func _process(delta: float) -> void:
	visible = not state().is_empty()
	_glint = maxf(0.0, _glint - delta * 2.0)
	queue_redraw()


func _draw() -> void:
	var st := state()
	if st.is_empty():
		return
	var r := Rect2(Vector2.ZERO, size)
	var ready: bool = st.usable and st.cd <= 0.0
	if st.cd > 0.0:
		_cooling = true
	elif _cooling:
		_cooling = false
		_glint = 1.0
	Picture.draw_on(self, r, Kit.gear(st.item), Items.color(st.item), Items.color(st.item), false, Color.WHITE if ready else Color(0.55, 0.55, 0.58))
	if st.cd > 0.0:
		AbilityButton.sweep(self, r.grow(-4), clampf(st.cd / st.cd_max, 0.0, 1.0))
		Kit.text(self, r.get_center() + Vector2(0, 7), "%d" % ceili(st.cd), 21, Color.WHITE, size.x, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 6)
	if _hot or _glint > 0.0:
		Kit.draw_box(self, "focus", r.grow(2), 14, Color(1, 1, 1, maxf(_glint, 0.85 if _hot else 0.0)))
	AbilityButton.cap(self, Vector2(-3, -5), Bindings.key_name(Run.keys.gear_keys[slot]), Color.WHITE if ready else Color(0.66, 0.68, 0.7))
