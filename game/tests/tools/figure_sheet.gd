extends SceneTree

# A developer tool, not a test: one sheet of one figure, straight from its .glb (no import needed),
# under the game's light and camera angle. Near views on top, then its clips. From the repo root:
#   xvfb-run -a godot --path game --rendering-driver opengl3 --resolution 1600x1000 -s tests/tools/figure_sheet.gd -- /tmp/shapes/hask.glb /tmp/hask.png
# A last word names one clip, to see it at ten moments instead.

const CELLS := [
	# clip, how far through it, turn from the camera, tilt towards it (0 is the game's own view)
	["idle", 0.0, 25.0, 32.0], ["idle", 0.3, -35.0, 32.0], ["idle", 0.6, 180.0, 25.0], ["idle", 0.5, 90.0, 32.0], ["idle", 0.0, 0.0, 0.0],
	["run", 0.2, 30.0, 0.0], ["attack", 0.35, 30.0, 0.0], ["attack", 0.55, 30.0, 0.0], ["cast", 0.4, 30.0, 0.0], ["fall", 1.0, 30.0, 0.0],
]

var _wait := 0
var _out := ""


func _stand() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[1]
	var stage: Node3D = load("res://scenes/run.tscn").instantiate()
	stage.set_script(null)
	for child in stage.get_children():
		if not (child is WorldEnvironment or child is DirectionalLight3D):
			child.free()
	root.add_child(stage)
	var one: String = args[2] if args.size() > 2 else ""
	var tall := 0.0
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.rotation_degrees = Vector3(-45, -45, 0)
	stage.add_child(cam)
	var doc := GLTFDocument.new()
	for i in CELLS.size():
		var state := GLTFState.new()
		doc.append_from_file(args[0], state)
		var figure := doc.generate_scene(state) as Node3D
		stage.add_child(figure)
		if tall == 0.0:
			for m in figure.find_children("*", "MeshInstance3D", true, false):
				tall = maxf(tall, (m as MeshInstance3D).get_aabb().end.y)
		var cell: Array = CELLS[i] if one == "" else [one, i / 10.0, 30.0, 0.0]
		figure.position = cam.basis.x * ((i % 5) - 2) * tall * 1.08 + cam.basis.y * (0.12 if i < 5 else -0.82) * tall
		figure.transform.basis = Basis(cam.basis.x, -deg_to_rad(cell[3])) * Basis(Vector3.UP, deg_to_rad(-45 + cell[2])) * figure.transform.basis
		var player := figure.find_child("AnimationPlayer") as AnimationPlayer
		var clip: String = cell[0]
		if player and not player.has_animation(clip):
			clip += "-loop"
		if player and player.has_animation(clip):
			player.play(clip)
			player.seek(player.get_animation(clip).length * float(cell[1]), true)
			player.pause()
	cam.size = tall * 1.08 * 5.0 * 1000.0 / 1600.0
	cam.position = cam.basis.z * 60.0
	cam.current = true
	(stage.find_child("World") as WorldEnvironment).environment.background_color = Color(0.2, 0.235, 0.25)


func _process(_delta: float) -> bool:
	_wait += 1
	if _wait == 1:
		_stand()
	if _wait < 5:
		return false
	root.get_texture().get_image().save_png(_out)
	return true
