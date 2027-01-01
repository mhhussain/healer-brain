class_name Steady
extends Node

# Keeps a run smooth on a slow machine: when the picture has been slow for a few seconds together,
# the 3D view is drawn with fewer dots and stretched. The interface stays sharp. It only ever goes
# down during a run, so that the picture does not waver between the two.

## The shares of full size it goes through.
const SIZES: Array[float] = [1.0, 0.85, 0.7, 0.58]
## Frames a second it is content with, and how many seconds it looks at before it decides.
const ENOUGH := 42.0
const OVER := 3.0
## The first seconds of a run are never smooth, and a frame this long is a stall or a hidden window.
const SETTLE := 4.0
const STALL := 0.4

## Kept from one run to the next.
static var at := 0

var _wait := SETTLE
var _time := 0.0
var _frames := 0


func _ready() -> void:
	# a picture drawn to a file, or nowhere, has no speed to keep
	set_process(DisplayServer.get_name() != "headless" and not OS.has_feature("movie"))
	_apply()


func _exit_tree() -> void:
	get_viewport().scaling_3d_scale = 1.0


func _process(delta: float) -> void:
	if _wait > 0.0:
		_wait -= delta
		return
	if delta > STALL:
		_time = 0.0
		_frames = 0
		return
	note(delta)


## Takes one frame into account.
func note(delta: float) -> void:
	_time += delta
	_frames += 1
	if _time < OVER:
		return
	if _frames / _time < ENOUGH and at < SIZES.size() - 1:
		at += 1
		_apply()
		_wait = 1.0
	_time = 0.0
	_frames = 0


func _apply() -> void:
	get_viewport().scaling_3d_scale = SIZES[at]
