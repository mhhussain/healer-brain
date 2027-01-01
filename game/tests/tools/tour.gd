extends SceneTree

# A developer tool, not a test: stands your hero in spots of a dungeon, looks each way asked for and
# saves a picture of each, with nobody fighting. From the repo root:
#   godot --path game -s tests/tools/tour.gd -- OUT_FOLDER tollhaven H@0 N1@90 100,78@180,30,14
# Each word is a room (its key in Levels.TOLL_ROOMS, or its number) or x,z; then, after an @, the way
# to look in degrees (0 is north, 90 west, 180 south, 270 east), how far down, and from how many metres.
# "hide" leaves out the figures and "ui" keeps the frames on.

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	Run.choose("pyromancer")
	Run.chosen_level = 3
	Run.place = args[1]
	Run.autoplay = false
	Run.rng_seed = 4
	var main: Run = load("res://scenes/run.tscn").instantiate()
	root.add_child(main)
	await process_frame
	main.combat.ai_plays = false
	if "ui" not in args:
		main.get_node("Screen").visible = false
	if "hide" in args:
		for u: Unit in main.all_units():
			u.visible = false
	for i in 4:
		await process_frame
	var def := main.level.def
	for word in args.slice(2):
		if word in ["hide", "ui"]:
			continue
		var halves := word.split("@")
		var at := Vector2.ZERO
		var bits := halves[0].split(",")
		if bits.size() > 1:
			at = Vector2(float(bits[0]), float(bits[1]))
		else:
			for i in def.rooms.size():
				if str(i) == halves[0] or (def.id == "tollhaven" and Levels.TOLL_ROOMS[i][0] == halves[0]):
					at = (def.rooms[i].rect as Rect2).get_center()
		var look := halves[1].split(",") if halves.size() > 1 else PackedStringArray(["0"])
		main.player.place(Vector3(at.x, 0, at.y))
		main.player.facing = deg_to_rad(float(look[0]))
		main.camera.pitch_deg = float(look[1]) if look.size() > 1 else 21.0
		main.camera.distance = float(look[2]) if look.size() > 2 else 9.5
		main.camera.follow(main.player, deg_to_rad(float(look[0])))
		for i in 6:
			if main.level.get("town") and i == 1:
				main.level.town.weather._now = main.level.town.weather.blend(main.player.global_position)
			await process_frame
		root.get_texture().get_image().save_png("%s/%s.png" % [out, word.replace(",", "_").replace("@", "-")])
	quit()
