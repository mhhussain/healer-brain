class_name ChaseCamera
extends Camera3D

# The camera behind your hero. It has a heading, the way the hero is steered, and a swing, how far
# round from behind the hero it has been pulled to look at something. Hold the left button and drag
# to swing it; hold the right button and drag to turn the hero with it; hold both to run. Once the
# hero runs, it swings back behind. The wheel moves it nearer and further.
#
# Walls and houses push it in towards the hero (see SightBlocks); pillars turn to a mesh of dots
# instead (shaders/see_through.gdshaderinc).

## A mouse button was pressed and let go in the world without dragging.
signal clicked(button: MouseButton, at: Vector2)

@export var target: Node3D

@export_group("View")
## How much it sees from top to bottom, in degrees.
@export_range(30, 90) var view_deg := 56.0
## How steeply it looks down, in degrees, and the limits of that. Below nought it looks up.
@export var pitch_deg := 21.0
@export var pitch_min := -14.0
@export var pitch_max := 78.0

@export_group("Distance")
## Metres from the hero.
@export var distance := 9.5
@export var distance_min := 2.2
@export var distance_max := 19.0
## How much of the distance one notch of the wheel adds or takes.
@export var zoom_step := 0.13
@export var zoom_lag := 0.09
## Seconds to come back out after a wall has pushed it in.
@export var out_lag := 0.3

@export_group("Turning")
## Degrees for each pixel the mouse is dragged.
@export var drag_speed := 0.23
## Degrees a second that the keys turn the hero, and that the arrow keys look round.
@export var turn_speed := 190.0
@export var look_speed := 120.0
## Seconds to swing back behind a running hero.
@export var settle := 0.38

## Pixels the mouse may slip during a click before it is a drag.
const SLIP := 5.0
## A trackpad sends dozens of wheel notches a second: more than one in this many seconds is dropped.
const NOTCH := 0.045
## The browser sometimes reports one wild leap of a captured mouse; those are dropped too.
const WILD := 320.0
## A hero who is this much further off than a moment ago was put there, not walking.
const LEAP := 5.0

## The way the hero is steered, as a turn about the vertical: 0 looks along -Z.
var heading := 0.0
## How far round from behind the hero it looks, in radians.
var swing := 0.0
## The keys and the right button steer. Off, as when the AI plays, it keeps behind the hero.
var steered := true
## The left and right buttons, held down in the world.
var looking := false
var steering := false
## What it must not go through, or null.
var blocks: SightBlocks

var _dist := 9.5
var _reach := 9.5
var _focus := Vector3.ZERO
var _shake := 0.0
var _slipped := 0.0
var _press_at := Vector2.ZERO
var _both := false
var _notch := 0.0
var _turned := 1.0


func _ready() -> void:
	projection = PROJECTION_PERSPECTIVE
	fov = view_deg
	# it does its own following every drawn frame, from the target's in-between position
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_dist = distance
	_reach = distance
	if target:
		_focus = target.global_position
	_place()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_PAUSED, NOTIFICATION_EXIT_TREE, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		let_go()


## Follows that unit from now on, starting right behind it, looking the way it is told to.
func follow(unit: Node3D, facing := NAN) -> void:
	target = unit
	_focus = unit.global_position
	if not is_nan(facing):
		heading = facing
	swing = 0.0
	_dist = distance
	_reach = distance
	_place()


## A jolt of that many metres that dies away in a quarter of a second, for a heavy hit.
func shake(metres: float) -> void:
	_shake = maxf(_shake, metres)


## Which way it looks, as a turn about the vertical.
func yaw() -> float:
	return heading + swing


## Which way it looks, along the floor.
func ahead() -> Vector3:
	return Vector3(-sin(yaw()), 0, -cos(yaw()))


## Whether the hero is being turned, or was a moment ago.
func turning() -> bool:
	return _turned < 0.3


## Both buttons are down, which runs the hero forward.
func running() -> bool:
	return looking and steering


## Whether the pointer is away because the mouse is moving the camera.
func holds_mouse() -> bool:
	return (looking or steering) and _slipped > SLIP


## Drops both buttons and gives the pointer back.
func let_go() -> void:
	looking = false
	steering = false
	_both = false
	_slipped = 0.0
	if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


# ---------- the mouse

func _unhandled_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb:
		match mb.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				if mb.pressed:
					_wheel(-1.0)
			MOUSE_BUTTON_WHEEL_DOWN:
				if mb.pressed:
					_wheel(1.0)
			MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT:
				if mb.pressed:
					_press(mb.button_index, mb.position)
				else:
					_release(mb.button_index)
	var motion := event as InputEventMouseMotion
	if motion and (looking or steering):
		_drag(motion.screen_relative)
	var pan := event as InputEventPanGesture
	if pan:
		zoom_by(pan.delta.y * 0.5)
	var pinch := event as InputEventMagnifyGesture
	if pinch:
		distance = clampf(distance / pinch.factor, distance_min, distance_max)


func _press(button: MouseButton, at: Vector2) -> void:
	if not (looking or steering):
		_slipped = 0.0
		_press_at = at
		_both = false
	if button == MOUSE_BUTTON_LEFT:
		looking = true
	else:
		steering = true
		if steered:
			# the hero turns to the way you are looking
			heading += swing
			swing = 0.0
			_turned = 0.0
	_both = _both or (looking and steering)


func _release(button: MouseButton) -> void:
	var was := looking if button == MOUSE_BUTTON_LEFT else steering
	if button == MOUSE_BUTTON_LEFT:
		looking = false
	else:
		steering = false
	if was and _slipped <= SLIP and not _both:
		clicked.emit(button, _press_at)
	if not looking and not steering:
		let_go()


func _drag(by: Vector2) -> void:
	if by.length() > WILD:
		return
	var before := _slipped
	_slipped += by.length()
	if _slipped <= SLIP:
		return
	if before <= SLIP:
		# the pointer goes only once it is plainly a drag, so that a click never makes it blink
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var speed: float = deg_to_rad(drag_speed) * Run.keys.look_speed
	var round_by := -by.x * speed
	if steering and steered:
		heading = wrapf(heading + round_by, -PI, PI)
		_turned = 0.0
	else:
		swing = wrapf(swing + round_by, -PI, PI)
	tilt(rad_to_deg(by.y * speed) * (-1.0 if Run.keys.look_flipped else 1.0))


func _wheel(way: float) -> void:
	if _notch > 0.0:
		return
	_notch = NOTCH
	zoom_by(way)


## Moves it out by that many notches of the wheel, or in if less than nought.
func zoom_by(notches: float) -> void:
	distance = clampf(distance * pow(1.0 + zoom_step, notches), distance_min, distance_max)


## Looks that many degrees further down.
func tilt(degrees: float) -> void:
	pitch_deg = clampf(pitch_deg + degrees, pitch_min, pitch_max)


# ---------- every frame

func _process(delta: float) -> void:
	_notch -= delta
	_turned += delta
	# a button let go over a menu, or outside the window, is never reported
	if looking and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or steering and not Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		looking = looking and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
		steering = steering and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
		if not looking and not steering:
			let_go()
	var body := target as Unit
	var moving := body != null and Vector2(body.velocity.x, body.velocity.z).length() > 0.6
	var arrows := Vector2.ZERO
	if steered:
		if not steering and not Run.keys.step_keys:
			var keys := Input.get_axis("turn_left", "turn_right")
			if keys != 0.0:
				heading = wrapf(heading - keys * deg_to_rad(turn_speed) * delta, -PI, PI)
				_turned = 0.0
		arrows = Input.get_vector("look_left", "look_right", "look_up", "look_down")
		swing = wrapf(swing - arrows.x * deg_to_rad(look_speed) * delta, -PI, PI)
		tilt(-arrows.y * look_speed * 0.6 * delta)
	elif body:
		heading = lerp_angle(heading, body.facing, _ease(delta, 0.9))
	if moving and not looking and arrows == Vector2.ZERO:
		swing = lerp_angle(swing, 0.0, _ease(delta, settle))

	if target:
		var at := target.get_global_transform_interpolated().origin
		if at.distance_to(_focus) > LEAP:
			_reach = distance
		_focus = at
	_dist = lerpf(_dist, distance, _ease(delta, zoom_lag))
	_shake = move_toward(_shake, 0.0, delta * maxf(_shake, 0.05) * 6.0)
	h_offset = randf_range(-1.0, 1.0) * _shake
	v_offset = randf_range(-1.0, 1.0) * _shake
	_place(delta)


# How much of a gap to close this frame so that it closes the same way at any frame rate.
func _ease(delta: float, seconds: float) -> float:
	return 1.0 if seconds <= 0.0 else 1.0 - exp(-delta / seconds)


## The spot it looks at: the hero's head when near, lower down when far, so that the hero stands
## clear of the frames at the bottom of the screen.
func pivot() -> Vector3:
	return _focus + Vector3(0, lerpf(1.7, 1.0, clampf((_reach - 2.0) / 7.0, 0.0, 1.0)), 0)


func _place(delta := 0.0) -> void:
	rotation = Vector3(-deg_to_rad(pitch_deg), yaw(), 0)
	var from := pivot()
	var back := global_basis.z
	var free := _dist
	if blocks:
		free = blocks.reach(from, back, _dist)
	# in at once, out gently
	_reach = free if free < _reach or delta <= 0.0 else lerpf(_reach, free, _ease(delta, out_lag))
	var at := from + back * _reach
	# looking up from the floor
	at.y = maxf(at.y, _focus.y + 0.35)
	global_position = at
