class_name Screens
extends RefCounted

# The screens outside a run and over it: the title, the story's opening, the card shown while a run
# is made ready, the settings, the pause menu and the summary. Each is built here and handed the
# things to call when its buttons are pressed. The start screen is ui/setup_screen.gd, and the
# screens for gear are in ui/gear_screens.gd.

## What each key does, for the settings and the pause menu: [the keys as printed on them, what].
const CONTROLS := [
	["Move", [["W", "S"], "Run forward and back away."]],
	["Move", [["A", "D"], "Turn. With the right button held, step sideways."]],
	["Move", [["Q", "E"], "Step sideways."]],
	["Move", [["Space"], "Jump."]],
	["Look", [["Right drag"], "Turn your hero, and the camera with you."]],
	["Look", [["Left drag"], "Look round without turning. The arrow keys do it too."]],
	["Look", [["Both"], "Both buttons held: run where you look."]],
	["Look", [["Wheel"], "Nearer and further."]],
	["Fight", [["Tab"], "Target the next enemy in front of you. A click targets the one under the mouse."]],
	["Fight", [["1", "6"], "Your six abilities. An ally ability goes to the ally under the mouse, a party frame or the figure; with nobody under it, to you."]],
	["Fight", [["Z", "X", "C"], "What you press of your gear: weapon, armour, trinket."]],
	["See", [["M"], "The chart, between fights."]],
	["See", [["Esc"], "Clear your target; again for this menu."]],
	["See", [["P"], "Pause."]],
]


static func title(on_begin: Callable, on_gear := Callable(), on_settings := Callable()) -> Control:
	var root := Control.new()
	root.name = "Title"
	root.theme = Kit.theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(Fade.make(Fade.LEFT, 760, 0.78))
	root.add_child(Fade.make(Fade.BOTTOM, 170, 0.5))
	var col := Kit.vbox(12)
	col.name = "Column"
	col.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	col.offset_left = 70
	col.offset_right = 700
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_child(col)
	var logo := TextureRect.new()
	logo.name = "Logo"
	logo.texture = Kit.tex("art/logo.png")
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	logo.custom_minimum_size = Vector2(630, 213)
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(logo)
	var line := Kit.title("The tide is out. It will not stay out.", 27, Kit.BONE)
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(line)
	var room := Control.new()
	room.custom_minimum_size.y = 26
	col.add_child(room)
	var begin := Kit.primary("Play", on_begin, 32)
	begin.name = "Begin"
	begin.custom_minimum_size = Vector2(300, 74)
	begin.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	col.add_child(begin)
	for more: Array in [["Gear", on_gear, "chest"], ["Settings", on_settings, "settings"]]:
		if (more[1] as Callable).is_valid():
			var b := Kit.button(more[0], more[1], 20, more[2])
			b.name = more[0]
			b.custom_minimum_size = Vector2(240, 50)
			b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			col.add_child(b)
	return root


## The story so far, on a letter: each line inks in as the narrator reaches it. Call
## `light(root, id)` when a line begins.
static func opening(on_done: Callable) -> Control:
	var root := Kit.screen(0.35, "Paper")
	root.name = "Opening"
	var col := Kit.vbox(20)
	var pad := MarginContainer.new()
	for side: String in ["left", "right"]:
		pad.add_theme_constant_override("margin_" + side, 34)
	for side: String in ["top", "bottom"]:
		pad.add_theme_constant_override("margin_" + side, 22)
	pad.add_child(col)
	var head := Kit.title("The Last Vespers", 40, Color("7a2a1c"))
	head.add_theme_constant_override("outline_size", 0)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(head)
	col.add_child(Kit.divider(420))
	for i in Story.OPENING.size():
		var line := Kit.para(Story.OPENING[i], 25, Kit.PAPER_INK, 660.0)
		line.name = "opening_%d" % (i + 1)
		line.modulate.a = 0.28
		col.add_child(line)
	var go := Kit.primary("Go down", on_done, 24)
	go.name = "Continue"
	go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	col.add_child(go)
	Kit.panel_of(root).add_child(pad)
	return root


## What is said while a run is made ready, one at random.
const HINTS := [
	"A grey cast bar cannot be stopped. A gold one can, and KICK means it is yours to stop.",
	"Sleeping packs wake when you come within a stone's throw. Go round, or plan a pull of two.",
	"An ally's spell goes to whoever is under the pointer: a frame or the figure itself.",
	"Resting between fights gives back health and everything you spend.",
	"Finish a fifth inside the time and two levels open. Two fifths, and three do.",
	"Rest the pointer on an enemy on the chart to read what it does.",
	"A purple frame is a curse that can be lifted.",
	"If the whole party falls, it wakes at the last lamp it lit.",
	"The default team always wears the best you own.",
]


## The card shown while a run is made ready. Its bar is "Bar" and the line under it "Step".
static func loading(place: String, id := "abbey", level := 1) -> Control:
	var root := Control.new()
	root.name = "Loading"
	root.theme = Kit.theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	var back := ColorRect.new()
	back.color = Color("081418")
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(back)
	var picture := TextureRect.new()
	picture.texture = Kit.tex("art/%s.png" % id)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	picture.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(picture)
	root.add_child(Fade.make(Fade.BOTTOM, 420, 0.95))
	var col := Kit.vbox(10)
	col.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	col.grow_horizontal = Control.GROW_DIRECTION_BOTH
	col.grow_vertical = Control.GROW_DIRECTION_BEGIN
	col.offset_bottom = -54
	root.add_child(col)
	var name := Kit.title(place, 54, Color("ffe2a4"))
	name.add_theme_constant_override("outline_size", 12)
	name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(name)
	var under := Kit.title("Level %d" % level, 26, Kit.BONE)
	under.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(under)
	var bar := ProgressBar.new()
	bar.name = "Bar"
	bar.custom_minimum_size = Vector2(560, 20)
	bar.max_value = 1.0
	bar.show_percentage = false
	bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	col.add_child(bar)
	var step := Kit.label("", 17, Kit.GOLD, true)
	step.name = "Step"
	step.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(step)
	var hint := Kit.label(HINTS[randi() % HINTS.size()], 18, Kit.BONE)
	hint.name = "Hint"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(hint)
	return root


## Lights the line with that id on the opening card.
static func light(card: Control, id: String) -> void:
	var line := card.find_child(id, true, false) as Label
	if line:
		line.create_tween().tween_property(line, "modulate:a", 1.0, 0.7)


## How loud, and whether sound is on at all. `on_change` is called when either changes.
static func sound_row(save: SaveData, on_change: Callable) -> Control:
	var row := Kit.hbox(14)
	row.name = "Sound"
	row.add_child(Kit.sign_of("sound", 24, Kit.GOLD))
	row.add_child(Kit.label("Loudness", 17))
	var slider := HSlider.new()
	slider.name = "Volume"
	slider.min_value = 0.0
	slider.max_value = 1.0
	slider.step = 0.05
	slider.value = save.volume
	slider.custom_minimum_size = Vector2(250, 28)
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(slider)
	var share := Kit.label("%d%%" % roundi(save.volume * 100.0), 17, Kit.BONE, true)
	share.custom_minimum_size.x = 48
	slider.value_changed.connect(func(v: float) -> void:
		save.volume = v
		share.text = "%d%%" % roundi(v * 100.0)
		on_change.call())
	row.add_child(share)
	var mute := CheckBox.new()
	mute.name = "Mute"
	mute.text = "Silent"
	mute.button_pressed = save.muted
	mute.toggled.connect(func(off: bool) -> void:
		save.muted = off
		on_change.call())
	row.add_child(mute)
	return row


## Whether the next pull's spots are marked on the ground during a run.
static func markers_row(save: SaveData, on_change: Callable) -> Control:
	var box := CheckBox.new()
	box.name = "Markers"
	box.text = "Mark the next pull and its spots on the ground"
	box.button_pressed = save.markers
	box.toggled.connect(func(on: bool) -> void:
		save.markers = on
		on_change.call())
	return box


## How the camera and the steering answer: how fast a drag turns, which way up and down go, and
## whether A and D turn or step.
static func camera_rows(save: SaveData, on_change: Callable) -> Control:
	var col := Kit.vbox(10)
	col.name = "Camera"
	var row := Kit.hbox(14)
	row.add_child(Kit.label("How fast the mouse turns the camera", 17))
	var slider := HSlider.new()
	slider.name = "LookSpeed"
	slider.min_value = 0.3
	slider.max_value = 3.0
	slider.step = 0.1
	slider.value = save.look_speed
	slider.custom_minimum_size = Vector2(250, 28)
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(slider)
	var share := Kit.label("%d%%" % roundi(save.look_speed * 100.0), 17, Kit.BONE, true)
	share.custom_minimum_size.x = 52
	slider.value_changed.connect(func(v: float) -> void:
		save.look_speed = v
		share.text = "%d%%" % roundi(v * 100.0)
		on_change.call())
	row.add_child(share)
	col.add_child(row)
	var step := CheckBox.new()
	step.name = "StepKeys"
	step.text = "A and D step sideways instead of turning"
	step.button_pressed = save.step_keys
	step.toggled.connect(func(on: bool) -> void:
		save.step_keys = on
		on_change.call())
	col.add_child(step)
	var flip := CheckBox.new()
	flip.name = "LookFlipped"
	flip.text = "Dragging down looks up"
	flip.button_pressed = save.look_flipped
	flip.toggled.connect(func(on: bool) -> void:
		save.look_flipped = on
		on_change.call())
	col.add_child(flip)
	return col


## The start screen: see ui/setup_screen.gd. `on_change` is called whenever the save has changed
## and `on_start` when the run should begin; `go` holds what opens the other screens: "route",
## "team", "gear", "settings" and "title", any of which may be missing.
static func setup(save: SaveData, on_change: Callable, on_start: Callable, go := {}) -> Control:
	return SetupScreen.make(save, on_change, on_start, go)


## A key as it looks on the keyboard.
static func key_cap(word: String) -> Control:
	var cap := PanelContainer.new()
	cap.add_theme_stylebox_override("panel", Kit.box("keycap", 9, [8.0, 1.0, 8.0, 5.0]))
	cap.custom_minimum_size = Vector2(30, 28)
	cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var l := Kit.label(word, 16, Color("2b2418"), true)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.add_child(l)
	return cap


static func _how_to_play() -> Control:
	var grid := GridContainer.new()
	grid.name = "How to play"
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 20)
	grid.add_theme_constant_override("v_separation", 10)
	for line: Array in CONTROLS:
		var keys := Kit.hbox(4)
		keys.alignment = BoxContainer.ALIGNMENT_END
		keys.custom_minimum_size.x = 150
		var caps: Array = line[1][0]
		for i in caps.size():
			if caps == ["1", "6"] and i == 1:
				keys.add_child(Kit.label("to", 15, Kit.GREY))
			keys.add_child(key_cap(caps[i]))
		grid.add_child(keys)
		var words := Kit.para(line[1][1], 17, Kit.BONE, 560.0)
		words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		grid.add_child(words)
	return grid


# A page of the settings, with room round it.
static func _leaf(name: String, inside: Array) -> Control:
	var col := Kit.vbox(16)
	col.name = name
	for c: Control in inside:
		col.add_child(c)
	return col


## How to play, the sound, the keys of the hero you play and of the gear, and keeping the
## save as a file, each on a page of its own. `on_save_file` and `on_load_file` do that; `note`
## says how the last went. Loading asks first, since it replaces everything: `asking` is whether
## it is asking now. `leaf` is the page to open on.
static func settings(save: SaveData, hero_id: String, on_change: Callable, on_back: Callable, on_save_file := Callable(), on_load_file := Callable(), note := "", asking := false, leaf := 0) -> Control:
	var root := Kit.page("Settings", on_back, 0.45, [], 190)
	root.name = "Settings"
	var tabs := TabContainer.new()
	tabs.name = "Tabs"
	tabs.add_theme_stylebox_override("panel", Kit.box("panel", 36, [36.0, 30.0, 36.0, 28.0], true))
	tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tabs.add_child(_leaf("How to play", [_how_to_play()]))

	var editor := KeysEditor.new()
	editor.name = "Keys"
	editor.show_hero(save, hero_id)
	editor.changed.connect(on_change)
	var keys := ScrollContainer.new()
	keys.name = "Keys and clicks"
	keys.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var keys_col := Kit.vbox(10)
	keys_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var who := Kit.hbox(10)
	who.add_child(Picture.of_hero(hero_id, 46))
	who.add_child(Kit.title("Keys for %s" % Heroes.by_id(hero_id).name, 24))
	keys_col.add_child(who)
	keys_col.add_child(editor)
	keys.add_child(keys_col)
	tabs.add_child(keys)

	tabs.add_child(_leaf("Camera and sound", [camera_rows(save, on_change), sound_row(save, on_change), markers_row(save, on_change)]))

	if on_save_file.is_valid():
		var files := Kit.hbox(12)
		var out := Kit.button("Save to a file", on_save_file, 17, "save")
		out.name = "SaveFile"
		files.add_child(out)
		var back_in := Kit.button("It replaces everything here. Load it?" if asking else "Load from a file", func() -> void:
			if asking:
				on_load_file.call()
			else:
				GearScreens.swap(root, settings(save, hero_id, on_change, on_back, on_save_file, on_load_file, "", true, 3)), 17, "load")
		back_in.name = "LoadFile"
		if asking:
			back_in.add_theme_color_override("font_color", Kit.RED)
		files.add_child(back_in)
		var said := Kit.para(note, 17, Kit.GOLD, 700.0)
		said.name = "FileNote"
		tabs.add_child(_leaf("Your save", [
			Kit.para("Everything you have earned lives in this browser, or on this machine. Keep a copy as a file, and load it back here or anywhere else.", 17, Kit.BONE, 700.0), files, said]))
	tabs.current_tab = mini(3 if note != "" else leaf, tabs.get_child_count() - 1)
	Kit.body_of(root).add_child(tabs)
	return root


static func pause(save: SaveData, hero_id: String, on_change: Callable, on_resume: Callable, on_abandon: Callable) -> Control:
	var root := Kit.screen(0.62)
	root.name = "Pause"
	var all := Kit.hbox(28)
	var col := Kit.vbox(12)
	col.custom_minimum_size.x = 250
	col.add_child(Kit.title("Paused", 38))
	col.add_child(Kit.para("The tide waits too.", 17, Kit.GREY, 240.0))
	var resume := Kit.primary("Back to the run", on_resume, 23)
	resume.name = "Resume"
	col.add_child(resume)
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(gap)
	var abandon := Kit.button("Abandon the run", on_abandon, 16, "flag")
	abandon.name = "Abandon"
	abandon.tooltip_text = "Leave this run for the start screen. It is not recorded, and costs nothing."
	col.add_child(abandon)
	all.add_child(col)

	var tabs := TabContainer.new()
	tabs.name = "Tabs"
	tabs.custom_minimum_size = Vector2(900, 560)
	tabs.add_child(_leaf("How to play", [_how_to_play()]))
	var keys := ScrollContainer.new()
	keys.name = "Keys and clicks"
	keys.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var editor := KeysEditor.new()
	editor.name = "Keys"
	editor.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	editor.show_hero(save, hero_id)
	editor.changed.connect(on_change)
	keys.add_child(editor)
	tabs.add_child(keys)
	tabs.add_child(_leaf("Camera and sound", [camera_rows(save, on_change), sound_row(save, on_change), markers_row(save, on_change)]))
	all.add_child(tabs)
	Kit.panel_of(root).add_child(all)
	return root


## The end of a run: the result, what each hero did, and where to go next.
## `opened` is how many levels the run unlocked, and `unlocked` the highest that may be started
## now. With a chest to open, `on_chest` is given and is the one way on: where to go next is
## asked there.
static func summary(c: Combat, opened: int, unlocked: int, on_again: Callable, on_next: Callable, on_setup: Callable, on_chest := Callable()) -> Control:
	var root := Kit.screen(0.6)
	root.name = "Summary"
	var col := Kit.vbox(12)
	col.custom_minimum_size.x = 860
	var timed := c.timed()
	var place: String = c.place.name if c.place else ""
	var over := Kit.title("%s, level %d" % [place, c.level], 22, Kit.GREY)
	over.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(over)
	var head := Kit.title("Timed" if timed else "Completed, over the time", 52, Color("ffd98a") if timed else Kit.BONE)
	head.name = "Result"
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	head.add_theme_constant_override("outline_size", 12)
	col.add_child(head)
	var tide := TideBar.make(c.total_time(), c.time_limit)
	tide.name = "Tide"
	col.add_child(tide)
	var note := "Level %d unlocked." % unlocked if opened == 1 else "A fast clear: levels up to %d unlocked." % unlocked if opened > 1 \
		else "" if timed or c.autoplay else "The next level unlocks when you finish inside %s." % Kit.clock(c.time_limit)
	if note != "":
		var news := Kit.label(note, 20, Kit.GOLD if opened > 0 else Kit.GREY, true)
		news.name = "Unlocked"
		news.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(news)
	if c.autoplay:
		var watched := Kit.label("The AI played all four: this run is not recorded, and gives no chest and no coin.", 17, Kit.GREY)
		watched.name = "Watched"
		watched.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(watched)

	# what each of them did, the most of each thing marked
	var secs := maxf(1.0, c.elapsed)
	var grid := GridContainer.new()
	grid.name = "Table"
	grid.columns = 7
	grid.add_theme_constant_override("h_separation", 20)
	grid.add_theme_constant_override("v_separation", 7)
	grid.add_child(Control.new())
	grid.add_child(Control.new())
	for h: Array in [["dps", "Damage a second"], ["healer", "Healing a second"], ["mute", "Casts silenced"], ["star", "Curses cleansed"], ["skull", "Deaths"]]:
		var s := Kit.sign_of(h[0], 22, Kit.GOLD)
		s.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		s.tooltip_text = h[1]
		s.mouse_filter = Control.MOUSE_FILTER_STOP
		grid.add_child(s)
	var top := {"dmg": 1.0, "heal": 1.0}
	for h in c.heroes:
		top.dmg = maxf(top.dmg, h.stats.dmg)
		top.heal = maxf(top.heal, h.stats.heal)
	for h in c.heroes:
		var face := Picture.of_hero(h.hero.id, 44)
		face.chosen = h.is_player
		grid.add_child(face)
		var who := Kit.label(h.name + (" (you)" if h.is_player else ""), 19, h.hero.color.lightened(0.2), true)
		who.custom_minimum_size.x = 210
		grid.add_child(who)
		grid.add_child(Tally.make(h.stats.dmg / secs, h.stats.dmg / top.dmg, Kit.HP_ENEMY))
		grid.add_child(Tally.make(h.stats.heal / secs, h.stats.heal / top.heal, Kit.HP_HERO))
		for n: int in [h.stats.interrupts, h.stats.dispels, h.stats.deaths]:
			var l := Kit.label(str(n), 19, Kit.BONE if n > 0 else Color(Kit.GREY, 0.45), true)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			l.custom_minimum_size.x = 44
			grid.add_child(l)
	col.add_child(Kit.framed("Inset", grid))
	var ending := Kit.para(Story.ending(timed, c.place.id if c.place else "abbey").text, 19, Kit.BONE, 840.0)
	ending.name = "Ending"
	ending.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(ending)
	var row := Kit.hbox(14)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	if on_chest.is_valid():
		var chest := Kit.primary("Open the chest", on_chest, 28)
		chest.name = "Chest"
		row.add_child(chest)
	else:
		var back := Kit.button("Back to the start", on_setup, 17, "home")
		back.name = "Setup"
		row.add_child(back)
		var again := Kit.button("Run it again", on_again, 17, "reset")
		again.name = "Again"
		if unlocked > c.level:
			row.add_child(again)
			var next := Kit.primary("On to level %d" % (c.level + 1), on_next, 24)
			next.name = "Next"
			row.add_child(next)
		else:
			again.theme_type_variation = "Primary"
			again.icon = null
			again.remove_theme_font_size_override("font_size")
			row.add_child(again)
	col.add_child(row)
	Kit.panel_of(root).add_child(col)
	return root
