extends GutTest

# The look of the interface: that everything there is to show has a picture, that the harbour stands
# behind the menus and nowhere else, that the chart folds and unfolds, and that every screen can be
# worked and left with the keyboard.

const PATH := "user://test-look-save.json"
var _was_path := ""


func before_each() -> void:
	_was_path = SaveStore.path
	SaveStore.path = PATH
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	Run.autoplay = false


func after_each() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	SaveStore.path = _was_path
	get_tree().paused = false


func app() -> App:
	var a: App = load("res://scenes/app.tscn").instantiate()
	add_child_autofree(a)
	return a


func press(key: Key) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.keycode = key
		e.physical_keycode = key
		e.pressed = down
		get_viewport().push_input(e)


# ---------- pictures

func test_every_ability_has_a_picture_of_its_own():
	var seen := {}
	for id: String in Heroes.ALL:
		for ab in Heroes.by_id(id).abilities:
			var pic := Kit.ability(ab.id)
			assert_ne(pic, Kit.ability("no such ability"), ab.name)
			assert_false(seen.has(pic), ab.name + " shares a picture")
			seen[pic] = true


func test_every_hero_and_enemy_has_a_likeness():
	for id: String in Heroes.ALL:
		assert_not_null(Kit.portrait(id), id)
	for place: String in Levels.DUNGEONS:
		for pack in Levels.by_name(place).packs:
			for id: String in pack.enemies:
				assert_not_null(Kit.portrait(id), id)
	for id: String in ["hatchling", "net"]:
		assert_not_null(Kit.portrait(id), id + ", which is called up in a fight")


func test_every_piece_of_gear_has_a_picture():
	var none := Kit.gear({})
	for item: Dictionary in FullSave.build().items:
		assert_ne(Kit.gear(item), none, item.name)


# ---------- the harbour behind the menus

func test_the_harbour_is_there_for_the_menus_and_gone_for_a_run():
	var a := app()
	assert_not_null(a.harbour)
	assert_true(a.harbour.is_inside_tree())
	a.show_setup()
	assert_eq(a.harbour.party, a.save.party, "the four who go in stand on the quay")
	await a.start_run()
	assert_eq(a.state, "run")
	assert_true(a.harbour == null or not a.harbour.is_inside_tree(), "nothing is drawn behind a run")
	a.show_setup()
	assert_true(a.harbour.is_inside_tree())


func test_gliding_from_screen_to_screen_never_widens_the_view():
	var harbour := Backdrop.new()
	add_child_autofree(harbour)
	for i in 30:
		harbour.look("party" if i % 2 else "title")
		harbour._process(2.0)
	harbour.look("title")
	harbour._process(2.0)
	var once := harbour.camera.fov
	harbour.look("title", true)
	assert_almost_eq(harbour.camera.fov, once, 0.01)


# ---------- the chart

func test_a_long_dungeon_is_folded_and_every_spot_comes_back_from_the_paper():
	for id: String in Levels.DUNGEONS:
		var def := Levels.by_name(id)
		var view := MapView.new()
		view.size = Vector2(1000, 760)
		add_child_autofree(view)
		view.show_level(def, Route.default_for(def))
		for pack in def.packs:
			var at: Vector3 = pack.center
			var back := view.to_level(view.to_screen(at))
			assert_almost_eq(back.x, at.x, 0.05, id)
			assert_almost_eq(back.z, at.z, 0.05, id)
			assert_true(Rect2(Vector2.ZERO, view.size).has_point(view.to_screen(at)), "all of it is on the paper")


# ---------- the keyboard

func test_each_menu_can_be_worked_and_left_from_the_keyboard():
	var a := app()
	await wait_frames(2)
	assert_not_null(get_viewport().gui_get_focus_owner(), "something is chosen on the title")
	a.show_setup()
	await wait_frames(2)
	assert_eq(get_viewport().gui_get_focus_owner(), a.screen.find_child("Start", true, false))
	press(KEY_ESCAPE)
	assert_eq(a.state, "title")
	a.show_setup()
	for open: Callable in [a.show_settings, a.show_team, a.show_route, a.show_gear.bind(a.show_setup)]:
		open.call()
		await wait_frames(2)
		assert_not_null(get_viewport().gui_get_focus_owner(), a.state)
		press(KEY_ESCAPE)
		assert_eq(a.state, "setup")


# ---------- the chest

func test_the_chest_opens_once_and_any_key_hurries_it():
	var save := SaveData.new()
	var found := [{"item": Items.epic("forked", 10, "Hook"), "state": ""}, {"item": Items.plain("armour", 9), "state": ""}]
	var holder := Control.new()
	add_child_autofree(holder)
	var go := {"again": func() -> void: pass, "setup": func() -> void: pass, "gear": func() -> void: pass}
	var screen := GearScreens.chest(found, save, func() -> void: pass, go, 7, 0, true)
	holder.add_child(screen)
	var show := screen.find_child("Show", true, false) as ChestShow
	assert_eq(show.best, Items.EPIC, "the light in it is the colour of its best find")
	watch_signals(show)
	var row := screen.find_child("Row", true, false) as Control
	await wait_physics_frames(3)
	assert_eq(row.modulate.a, 0.0, "nothing is given away before the lid is up")
	press(KEY_SPACE)
	assert_signal_emit_count(show, "opened", 1)
	assert_eq(row.modulate.a, 1.0)
	press(KEY_SPACE)
	assert_signal_emit_count(show, "opened", 1)
	# what is built again after a find is taken stands open already
	(screen.find_child("Take0", true, false) as Button).pressed.emit()
	var after := holder.get_child(holder.get_child_count() - 1)
	assert_eq((after.find_child("Row", true, false) as Control).modulate.a, 1.0)
	assert_eq(save.items.size(), 1)
