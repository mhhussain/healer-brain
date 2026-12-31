extends SceneTree

# A developer tool, not a test: stands the camera over spots in a dungeon and saves a picture of
# each, with nobody fighting. From the repo root:
#   godot --path game -s tests/tools/tour.gd -- OUT_FOLDER tollhaven H N1 100,78 100,78,14
# Each word is a room (its key in Levels.TOLL_ROOMS, or its number), or x,z, or x,z,metres shown
# from top to bottom. "show=lamp_wall,crates_a" first stands those pieces in a row on the Mole, which is
# otherwise empty, and pictures them. "hide" leaves out the figures and "ui" keeps the frames on. "wide" is for
# maps: each word x,z,metres is drawn from further off.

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
	var def := main.level.def
	for word in args.slice(2):
		if word.begins_with("show="):
			var names := word.trim_prefix("show=").split(",")
			for i in names.size():
				var one := main.level.town.single(names[i])
				main.add_child(one)
				one.position = Vector3(124 + (i % 6) * 5.2, 0, 137.5 + (i / 6) * 6)
				one.rotation.y = deg_to_rad(-20)
			word = "137,137,20"
		if word in ["hide", "ui"]:
			continue
		var at := Vector2.ZERO
		var tall := 21.0
		var bits := word.split(",")
		if bits.size() > 1:
			at = Vector2(float(bits[0]), float(bits[1]))
			tall = float(bits[2]) if bits.size() > 2 else 21.0
		else:
			for i in def.rooms.size():
				if str(i) == word or (def.id == "tollhaven" and Levels.TOLL_ROOMS[i][0] == word):
					at = (def.rooms[i].rect as Rect2).get_center()
					tall = 34.0
		var spot := Node3D.new()
		root.add_child(spot)
		spot.position = Vector3(at.x, 0, at.y)
		main.player.place(spot.position)
		main.player.visible = false
		main.camera.distance = 30.0 if tall < 40.0 else 120.0
		main.camera.raise = 0.0
		main.camera.zoom = tall
		main.camera.size = tall
		main.camera.follow(spot)
		for i in 40:
			if main.level.get("town") and i == 1:
				main.level.town.weather._now = main.level.town.weather.blend(spot.position)
			await process_frame
		root.get_texture().get_image().save_png("%s/%s.png" % [out, "show" if word == "137,137,20" else word.replace(",", "_")])
	quit()
