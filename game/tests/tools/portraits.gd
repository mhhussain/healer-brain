extends SceneTree

# A developer tool, not a test: takes the likeness of every hero and enemy from its figure, for the
# frames, the map and the menus. Run it again whenever a figure changes. From the repo root:
#   godot --path game -s tests/tools/portraits.gd -- "$PWD/build/portraits"
#   python tools/art/ui/portraits.py build/portraits game/assets/ui/portraits
#   godot --headless --path game --import
# The second line paints them over, as the icons are painted. Add ids after the folder to take only
# those. Beside each picture it writes the colour of the ground it is to stand on.

const SIZE := 320
const ENEMIES := ["brute", "hexer", "archer", "shaman", "berserker", "overseer", "hatchling", "krogg", "velisse", "sulmar",
	"deckhand", "crier", "mate", "dredger", "hask", "corrow", "garrow", "keeper", "net"]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var folder: String = args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	var ids: Array = args.slice(1) if args.size() > 1 else Heroes.ALL + ENEMIES
	for id: String in ids:
		await _take(id, folder)
	quit()


func _take(id: String, folder: String) -> void:
	var hero := Heroes.by_id(id)
	var enemy := Enemies.by_id(id) if hero == null else null
	var figure := Figures.make(id)
	if figure == null:
		return
	var view := SubViewport.new()
	view.size = Vector2i(SIZE, SIZE)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	view.add_child(MenuLight.new())
	view.add_child(figure)
	for mat in Figures.own_materials(figure):
		if enemy:
			mat.albedo_color *= enemy.tint
	var clips := figure.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if clips:
		for name: String in ["idle", "shared/idle"]:
			if clips.has_animation(name):
				clips.play(name)
				clips.seek(0.4, true)
				clips.pause()
				break
	await process_frame
	await process_frame
	# the head: from its bone (or most of the way up, without one) to the top of what is drawn over it
	var neck := Vector3(0, 1.3, 0)
	for bones: Skeleton3D in figure.find_children("*", "Skeleton3D", true, false):
		var at := bones.find_bone("head")
		if at >= 0:
			neck = bones.global_transform * bones.get_bone_global_pose(at).origin
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	view.add_child(cam)
	cam.current = true
	var way := Vector3(sin(deg_to_rad(28)), 0.16, cos(deg_to_rad(28))).normalized()
	cam.size = neck.y * 3.0
	cam.look_at_from_position(neck + way * 20.0, neck)
	for i in 3:
		await process_frame
	var wide := view.get_texture().get_image()
	var top := SIZE / 2
	for y in SIZE / 2:
		if wide.get_pixel(SIZE / 2, y).a > 0.5 or wide.get_pixel(SIZE / 2 - 6, y).a > 0.5:
			top = y
			break
	# one that hangs its head has little over the bone
	var tall := maxf((SIZE / 2.0 - top) / SIZE * cam.size, neck.y * 0.62)
	cam.size = tall * 1.62
	var eye := neck + Vector3(0, tall * 0.42, 0)
	cam.look_at_from_position(eye + way * 20.0, eye)
	for i in 3:
		await process_frame
	view.get_texture().get_image().save_png(folder.path_join(id + ".png"))
	var ground: Color = hero.color if hero else (MapView.enemy_mark(id)[0] as Color)
	var note := FileAccess.open(folder.path_join(id + ".txt"), FileAccess.WRITE)
	note.store_string(ground.to_html(false))
	view.queue_free()

