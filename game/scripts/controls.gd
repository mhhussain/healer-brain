class_name Controls
extends RefCounted

# The keys the game keeps for itself, by where they sit on the keyboard. Ability keys can be
# changed and live in the save: see rules/bindings.gd.
const KEYS := {
	"move_up": [KEY_W],
	"move_down": [KEY_S],
	"move_left": [KEY_Q],
	"move_right": [KEY_E],
	# these turn the hero; with the right mouse button held they step sideways, as Q and E do
	"turn_left": [KEY_A],
	"turn_right": [KEY_D],
	"look_left": [KEY_LEFT],
	"look_right": [KEY_RIGHT],
	"look_up": [KEY_UP],
	"look_down": [KEY_DOWN],
	"jump": [KEY_SPACE],
	"target_next": [KEY_TAB],
	"clear_target": [KEY_ESCAPE],
	"pause": [KEY_P],
}


static func install() -> void:
	for action: String in KEYS:
		if InputMap.has_action(action):
			InputMap.erase_action(action)
		InputMap.add_action(action)
		for code: Key in KEYS[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = code
			InputMap.action_add_event(action, ev)


## What the keys ask for: x to the hero's right, y backwards. `sideways` has A and D step instead of
## turn, and `run` is both mouse buttons held.
static func stick(sideways: bool, run: bool) -> Vector2:
	var x := Input.get_axis("move_left", "move_right")
	if sideways:
		x = clampf(x + Input.get_axis("turn_left", "turn_right"), -1.0, 1.0)
	var y := Input.get_axis("move_up", "move_down")
	if run:
		y = -1.0
	return Vector2(x, y).limit_length(1.0)


## Turns that into a direction on the floor for a hero steered that way (0 is along -Z).
static func along(stick_now: Vector2, heading: float) -> Vector3:
	return (Basis(Vector3.UP, heading) * Vector3(stick_now.x, 0, stick_now.y)).limit_length(1.0)
