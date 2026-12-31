extends SceneTree

# A developer tool, not a test: takes a picture of each screen, to look at. It uses a save file of
# its own. From the repo root, naming the folder to fill, then the hero you play, the dungeon and
# the screens wanted (all of them if none is named):
#   godot --path game -s tests/tools/shots.gd -- build/shots mender tollhaven title start run

const ALL := ["title", "opening", "start", "start_rich", "loading", "run", "fight", "boss", "low", "pause", "map", "gear", "team",
	"route", "settings", "keys", "chest", "summary", "lost"]

var _to := ""


func _initialize() -> void:
	SaveStore.path = "user://tool-shots-save.json"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SaveStore.path))
	var args := OS.get_cmdline_user_args()
	_to = args[0]
	DirAccess.make_dir_recursive_absolute(_to)
	var hero: String = args[1] if args.size() > 1 else "mender"
	var dungeon: String = args[2] if args.size() > 2 else "abbey"
	var want := args.slice(3) if args.size() > 3 else PackedStringArray(ALL)
	var app: App = load("res://scenes/app.tscn").instantiate()
	root.add_child(app)
	_walk(app, hero, dungeon, want)


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _take(name: String, wait := 40) -> void:
	await _frames(wait)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(_to.path_join(name + ".png"))
	print("took ", name)


func _walk(app: App, hero: String, dungeon: String, want: PackedStringArray) -> void:
	await _frames(10)
	if want.has("title"):
		await _take("title", 60)
	if want.has("opening"):
		app.show_opening()
		await _take("opening")
	var save := app.save
	save.place = dungeon
	Run.choose(hero)
	save.party.assign(Run.party)
	save.slot = Run.player_slot
	if want.has("start"):
		app.show_setup()
		await _take("start", 60)
	if want.has("start_rich") or want.has("gear") or want.has("team") or want.has("chest"):
		app._take_save(FullSave.build())
		save = app.save
		save.place = dungeon
		save.level = 12
		app.show_setup()
		await _take("start_rich", 60)
	if want.has("gear"):
		app.show_gear(app.show_setup)
		await _take("gear")
	if want.has("team"):
		app.show_team()
		await _take("team")
	if want.has("route"):
		app.show_route()
		await _take("route")
	if want.has("settings"):
		app.show_settings()
		await _take("settings")
	if want.has("keys"):
		app.show_settings()
		await _frames(5)
		var tabs := app.screen.find_children("*", "TabContainer", true, false)
		for i in (tabs[0] as TabContainer).get_tab_count() if not tabs.is_empty() else 0:
			(tabs[0] as TabContainer).current_tab = i
			await _take("settings_%d" % i, 12)
	var ran := ["run", "fight", "boss", "low", "pause", "map", "summary", "lost", "loading", "chest"].any(func(s: String) -> bool: return want.has(s))
	if ran:
		save.level = 4
		app.start_run()
		if want.has("loading"):
			await _take("loading", 3)
		while app.run == null or app.run.player == null or app.state != "run":
			await process_frame
		if want.has("run"):
			await _take("run", 30)
		if want.has("map"):
			app.open_map()
			await _take("map", 20)
			app.close_map()
		app.run.combat.autoplay = true
		if want.has("fight"):
			for i in 900:
				await process_frame
				if app.run.combat.in_combat:
					break
			await _take("fight", 60)
			await _take("fight2", 100)
		if want.has("pause"):
			app.pause()
			await _take("pause", 20)
			app.resume()
		if want.has("boss"):
			var c := app.run.combat
			for pack in c.packs:
				if pack.boss:
					var at: Vector3 = pack.units[0].pos
					for h in c.heroes:
						h.pos = at + Vector3(5 + h.id, 0, 3)
						h.hp = h.max_hp
					for u: Unit in app.run.all_units():
						if u.c.team == "hero":
							u.global_position = u.c.pos
					break
			await _take("boss", 90)
			await _take("boss2", 120)
		if want.has("low"):
			for i in 40:
				app.run.combat.player.hp = app.run.combat.player.max_hp * 0.15
				await process_frame
			await _take("low", 1)
		if want.has("lost"):
			for h in app.run.combat.heroes:
				app.run.combat.damage(app.run.combat.enemies[0], h, 9999999.0, "phys", {"raw": true})
			await _take("lost", 60)
		if want.has("summary") or want.has("chest"):
			for e in app.run.combat.enemies.duplicate():
				app.run.combat.damage(app.run.player.c, e, 9999999.0, "phys", {"raw": true})
			await _take("summary", 90)
		if want.has("chest"):
			app.show_chest()
			var t := Time.get_ticks_msec()
			for step: Array in [["chest0", 1100], ["chest1", 2000], ["chest", 4200]]:
				while Time.get_ticks_msec() - t < step[1]:
					await process_frame
				await _take(step[0], 1)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SaveStore.path))
	quit()
