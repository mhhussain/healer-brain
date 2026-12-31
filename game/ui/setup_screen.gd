class_name SetupScreen
extends Control

# The start screen. The four who go in stand on the quay, and round them are the three choices a run
# is made of: where to and how hard on the left, who they are in the middle, the way they take on
# the right. A run can always be started with what is there; the rules are in what pops up when the
# pointer rests on a thing.
#
# It is built from the save and built again whenever the save changes, so every part agrees with it.

const LEFT := 396.0
const RIGHT := 336.0

var save: SaveData
var on_change: Callable
var on_start: Callable
var go := {}

var _plates: Array[Control] = []
var _harbour: Backdrop
var _hover := -1


static func make(from: SaveData, changed: Callable, start: Callable, ways: Dictionary) -> SetupScreen:
	var s := SetupScreen.new()
	s.name = "Setup"
	s.save = from
	s.on_change = changed
	s.on_start = start
	s.go = ways
	s._build()
	return s


func _rebuild() -> void:
	on_change.call()
	GearScreens.swap(self, make(save, on_change, on_start, go))


func _enter_tree() -> void:
	_harbour = get_tree().get_first_node_in_group("harbour") as Backdrop
	if _harbour:
		var team := Teams.in_use(save)
		_harbour.stand(team.party, team.slot)
		_place()


func _build() -> void:
	theme = Kit.theme()
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_PASS
	# the scene behind is darkened only where there is something to read
	add_child(Fade.make(Fade.LEFT, 520, 0.72))
	add_child(Fade.make(Fade.RIGHT, 460, 0.72))
	add_child(Fade.make(Fade.TOP, 130, 0.6))
	add_child(Fade.make(Fade.BOTTOM, 190, 0.7))
	_head()
	_where()
	_who()
	_way()
	_start()


# ---------- across the top

func _head() -> void:
	var head := Kit.hbox(12)
	head.name = "Head"
	head.set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	head.offset_left = 30
	head.offset_right = -30
	head.offset_top = 16
	head.offset_bottom = 62
	add_child(head)
	if go.has("title"):
		var back := Kit.button("", go.title, 16, "back")
		back.name = "Back"
		back.tooltip_text = "Back to the title"
		head.add_child(back)
	head.add_child(Kit.title("Tonight's tide", 34))
	head.add_child(Kit.gap())
	var coin := Kit.fact("coin", Kit.number(save.coin), 18, Kit.GOLD, "Your coin. A finished run pays it, and so does selling gear. It buys a gamble in Gear.")
	head.add_child(coin)
	head.add_child(Kit.gap(false, 6))
	head.add_child(Kit.fact("armour", GearScreens.gear_level_words(save), 18, Kit.BONE, "The average of your best weapon and your best armour. What a chest holds is a little better."))
	head.add_child(Kit.gap(false, 6))
	if go.has("gear"):
		var gear := Kit.button("Gear", go.gear, 17, "chest")
		gear.name = "Gear"
		head.add_child(gear)
	if go.has("settings"):
		var opts := Kit.button("Settings", go.settings, 17, "settings")
		opts.name = "Settings"
		head.add_child(opts)


# ---------- the dungeon and its level

func _where() -> void:
	var place := Levels.by_name(save.place)
	var panel := PanelContainer.new()
	panel.name = "Levels"
	panel.set_anchors_and_offsets_preset(PRESET_LEFT_WIDE)
	panel.offset_left = 24
	panel.offset_right = 24 + LEFT
	panel.offset_top = 76
	panel.offset_bottom = -22
	panel.add_theme_stylebox_override("panel", Kit.box("panel", 36, [24.0, 22.0, 24.0, 20.0], true))
	add_child(panel)
	var col := Kit.vbox(9)
	panel.add_child(col)
	for id in Levels.DUNGEONS:
		col.add_child(DungeonCard.make(id, id == save.place, save.progress_in(id).timed, func() -> void:
			save.place = id
			_rebuild()))

	save.level = clampi(save.level, 1, save.unlocked)
	var head := Kit.hbox(8)
	head.add_child(Kit.title("Level %d" % save.level, 24))
	head.add_child(Kit.gap())
	var harder := pow(1.08, save.level - 1) - 1.0
	var tricks := [3, 6, 9].filter(func(n: int) -> bool: return save.level >= n).size()
	head.add_child(Kit.fact("skull", "+%d%%" % roundi(harder * 100.0), 16, Kit.BONE, "Enemies have 8% more health and hit 8% harder each level, and learn new tricks at levels 3, 6 and 9. Each dungeon keeps its own levels."))
	head.add_child(Kit.fact("star", "%d of 3 tricks" % tricks, 16, Kit.BONE, "Enemies learn new tricks at levels 3, 6 and 9. Rest the pointer on an enemy on the right to read them."))
	col.add_child(head)

	# a counter for each level unlocked
	var scroll := ScrollContainer.new()
	scroll.name = "Counters"
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = SIZE_EXPAND_FILL
	var flow := HFlowContainer.new()
	flow.size_flags_horizontal = SIZE_EXPAND_FILL
	flow.add_theme_constant_override("h_separation", 0)
	flow.add_theme_constant_override("v_separation", 0)
	scroll.add_child(flow)
	for n in range(1, save.unlocked + 1):
		var b := Kit.button(str(n), func() -> void:
			save.level = n
			_rebuild())
		b.name = "Level%d" % n
		b.theme_type_variation = "CounterOn" if n == save.level else "Counter"
		b.custom_minimum_size = Vector2(49, 49)
		var record := save.record_at(n)
		b.tooltip_text = "Level %d%s" % [n, ": your best is %s" % Kit.clock(record.time) if not record.is_empty() else ": not yet finished in time"]
		flow.add_child(b)
	# and, dimmed, those still to be opened
	for n in range(save.unlocked + 1, maxi(21, save.unlocked + 7 - (save.unlocked - 1) % 7) + 1):
		var shut := Kit.button(str(n), Callable())
		shut.name = "Locked%d" % n
		shut.theme_type_variation = "Counter"
		shut.custom_minimum_size = Vector2(49, 49)
		shut.disabled = true
		shut.focus_mode = Control.FOCUS_NONE
		shut.tooltip_text = "Level %d is opened by finishing the levels before it in time" % n
		flow.add_child(shut)
	col.add_child(scroll)

	# how fast, and what for
	var goals := Kit.hbox(4)
	goals.name = "Goals"
	for step: Array in [[1.0, 1], [0.8, 2], [0.6, 3]]:
		var goal := Kit.hbox(3)
		goal.size_flags_horizontal = SIZE_EXPAND_FILL
		goal.alignment = BoxContainer.ALIGNMENT_CENTER
		for k: int in step[1]:
			goal.add_child(Kit.sign_of("star", 14, Kit.GOLD))
		goal.add_child(Kit.label(Kit.clock(place.time_limit * step[0]), 17, Kit.BONE, true))
		goal.tooltip_text = "Finish inside %s and %s open." % [Kit.clock(place.time_limit * step[0]), "the next level will be" if step[1] == 1 else "%d levels more will be" % step[1]]
		goal.mouse_filter = MOUSE_FILTER_STOP
		goals.add_child(goal)
	col.add_child(Kit.framed("Inset", goals))

	var spoils := Kit.hbox(10)
	spoils.add_child(Picture.make(Kit.tex("icons/chest.png"), 46))
	var rarest := ", nothing rarer than uncommon but trinkets" if save.level < Items.RARE_FROM \
		else ", nothing rarer than rare" if save.level < Items.EPIC_FROM \
		else ", with epics and set pieces" if save.level < Items.LEGENDARY_FROM else ", and may hold a legendary"
	var chest := Kit.para("A chest of gear up to %d%s. The run pays %d coin, %d if it is in time." % [Items.ceiling(save.level), rarest,
		Items.pay(save.place, save.level, false), Items.pay(save.place, save.level, true)], 15, Kit.BONE, LEFT - 116)
	chest.name = "ChestWords"
	spoils.add_child(chest)
	col.add_child(spoils)

	var record := save.record_at(save.level)
	var best := Kit.hbox(7)
	best.add_child(Kit.sign_of("time", 18, Color(Kit.GOLD, 0.9)))
	var time := Kit.label("Best %s" % Kit.clock(record.time) if not record.is_empty() else "No time set at level %d" % save.level, 16, Kit.BONE if not record.is_empty() else Kit.GREY)
	time.name = "Record"
	time.mouse_filter = MOUSE_FILTER_STOP
	best.add_child(time)
	best.add_child(Kit.gap())
	if not record.is_empty():
		time.tooltip_text = "%s, by %s (you as %s)" % [Kit.clock(record.time), Kit.listed(record.party.map(func(id: String) -> String: return Heroes.by_id(id).name)), Heroes.by_id(record.party[record.slot]).name]
		for i in 4:
			var who := Picture.of_hero(record.party[i], 30)
			who.chosen = i == record.slot
			best.add_child(who)
	col.add_child(best)


# ---------- the four on the quay

func _who() -> void:
	var team := Teams.in_use(save)
	var top := Kit.hbox(10)
	top.name = "Crew"
	top.set_anchors_and_offsets_preset(PRESET_CENTER_TOP)
	top.grow_horizontal = GROW_DIRECTION_BOTH
	top.offset_top = 84
	top.position.x += (LEFT - RIGHT) / 2
	add_child(top)
	var teams := OptionButton.new()
	teams.name = "TeamPick"
	teams.custom_minimum_size.x = 230
	teams.tooltip_text = "Which of your teams goes in"
	for at in save.teams.size() + 1:
		teams.add_icon_item(Kit.glyph("team"), Teams.at(save, at).name)
	teams.select(save.team)
	teams.item_selected.connect(func(at: int) -> void:
		save.team = at
		_rebuild())
	top.add_child(teams)
	if go.has("team"):
		var edit := Kit.button("Change the team", go.team, 16, "gear")
		edit.name = "Team"
		edit.tooltip_text = "Who goes in, what each of them wears, and teams of your own"
		top.add_child(edit)

	var worn := Teams.worn(save, team)
	for i in 4:
		var def := Heroes.by_id(team.party[i])
		var mine: bool = i == team.slot
		var plate := PanelContainer.new()
		plate.name = "Plate%d" % i
		plate.custom_minimum_size.x = 158
		plate.add_theme_stylebox_override("panel", Kit.box("card_on" if mine else "plate", 14, [10.0, 7.0, 10.0, 8.0]))
		var col := Kit.vbox(4)
		plate.add_child(col)
		var named := Kit.hbox(5)
		named.alignment = BoxContainer.ALIGNMENT_CENTER
		named.add_child(Kit.sign_of(ROLE_SIGNS[i], 17, def.color.lightened(0.2)))
		var name_label := Kit.label(def.name, 17, def.color.lightened(0.25), true)
		name_label.name = "Hero%d" % i
		named.add_child(name_label)
		named.tooltip_text = " "
		col.add_child(named)
		var gear := Kit.hbox(5)
		gear.alignment = BoxContainer.ALIGNMENT_CENTER
		for slot in Items.SLOTS:
			gear.add_child(Picture.of_item(worn[i][slot], 40, slot))
		col.add_child(gear)
		if mine:
			var you := Kit.label("You play", 15, Kit.GOLD, true)
			you.name = "You"
			you.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			you.custom_minimum_size.y = 27
			you.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			col.add_child(you)
		else:
			var play := Kit.button("Play as", _choose.bind(i), 15)
			play.name = "Play%d" % i
			play.theme_type_variation = "Bare"
			play.tooltip_text = "Play %s, %s. The AI plays the other three." % [def.name, def.title]
			play.custom_minimum_size.y = 27
			play.add_theme_constant_override("outline_size", 0)
			col.add_child(play)
		add_child(plate)
		_plates.append(plate)


const ROLE_SIGNS := ["tank", "healer", "dps", "dps"]


func _choose(slot: int) -> void:
	var team := Teams.in_use(save)
	if save.team > 0:
		team.slot = slot
	else:
		save.slot = slot
	_rebuild()


# ---------- the route

func _way() -> void:
	var place := Levels.by_name(save.place)
	var panel := PanelContainer.new()
	panel.name = "Route"
	panel.set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	panel.offset_left = -24 - RIGHT
	panel.offset_right = -24
	panel.offset_top = 76
	panel.offset_bottom = 76
	panel.add_theme_stylebox_override("panel", Kit.box("panel", 36, [24.0, 22.0, 24.0, 20.0], true))
	add_child(panel)
	var col := Kit.vbox(8)
	panel.add_child(col)
	var plan := save.route_for(place)
	var pulls := plan.pulls.filter(func(p: Dictionary) -> bool: return not p.packs.is_empty()).size()
	col.add_child(Kit.title("The way through", 24))
	var chart := MiniChart.make(place, plan, Teams.in_use(save).party)
	chart.custom_minimum_size = Vector2(RIGHT - 48, 218)
	if go.has("route"):
		chart.pressed.connect(func() -> void: go.route.call())
	col.add_child(chart)
	var route_name := Kit.label("%s: %d pulls" % [plan.name if plan.name != "" else "Unnamed", pulls], 17, Kit.BONE, true)
	route_name.name = "RouteName"
	route_name.clip_text = true
	route_name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	route_name.mouse_filter = MOUSE_FILTER_STOP
	route_name.tooltip_text = "Which packs the tank pulls together, in what order, and where everyone stands. Leave it and the party goes the safe way."
	col.add_child(route_name)
	if go.has("route"):
		var route := Kit.button("Plan the route", go.route, 16, "map")
		route.name = "Plan"
		col.add_child(route)
	col.add_child(Kit.divider())
	# who waits there
	var bosses := place.packs.filter(func(p: Dictionary) -> bool: return p.boss)
	var head := Kit.hbox(6)
	head.add_child(Kit.title("Who waits there", 20))
	col.add_child(head)
	var flow := HFlowContainer.new()
	flow.name = "Foes"
	flow.add_theme_constant_override("h_separation", 6)
	flow.add_theme_constant_override("v_separation", 6)
	var kinds := {}
	for p in place.packs:
		if not p.boss:
			for id: String in p.enemies:
				kinds[id] = kinds.get(id, 0) + 1
	for p: Dictionary in bosses:
		flow.add_child(Picture.of_enemy(p.enemies[0], 62, save.level))
	for id: String in kinds:
		flow.add_child(Picture.of_enemy(id, 44, save.level, kinds[id]))
	col.add_child(flow)


# ---------- and off

func _start() -> void:
	var place := Levels.by_name(save.place)
	var foot := Kit.vbox(4)
	foot.name = "Foot"
	foot.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	foot.grow_horizontal = GROW_DIRECTION_BOTH
	foot.grow_vertical = GROW_DIRECTION_BEGIN
	foot.offset_bottom = -20
	foot.position.x += (LEFT - RIGHT) / 2
	add_child(foot)
	var start := Kit.primary("Enter " + ("the Abbey" if place.id == "abbey" else place.name), func() -> void: on_start.call(), 28)
	start.name = "Start"
	start.custom_minimum_size = Vector2(330, 66)
	start.size_flags_horizontal = SIZE_SHRINK_CENTER
	foot.add_child(start)
	# a run to watch: the AI plays your hero as well
	var auto := CheckBox.new()
	auto.name = "Auto"
	auto.text = "Let the AI play all four"
	auto.tooltip_text = "A run to watch: the AI plays your hero as well as the other three. It is not recorded, and gives no chest and no coin. F9 during a run does the same."
	auto.size_flags_horizontal = SIZE_SHRINK_CENTER
	auto.button_pressed = Run.autoplay
	auto.toggled.connect(func(on: bool) -> void: Run.autoplay = on)
	foot.add_child(auto)


func first_focus() -> Control:
	return find_child("Start", true, false)


# The plates follow the heroes' feet as the camera comes to rest.
func _process(_delta: float) -> void:
	_place()


func _place() -> void:
	var middle := size.x / 2 + (LEFT - RIGHT) / 2
	for i in _plates.size():
		var plate := _plates[i]
		var at := Vector2(middle + (i - 1.5) * 166.0, size.y * 0.7)
		if _harbour and is_instance_valid(_harbour) and _harbour.is_inside_tree():
			at = _harbour.on_screen(i)
			at = Vector2(middle + (i - 1.5) * 166.0, maxf(at.y, _harbour.on_screen(1).y) + 16.0)
		plate.position = Vector2(at.x - plate.size.x / 2, minf(at.y, size.y - 128.0 - plate.size.y))


# The heroes themselves can be pressed too.
func _gui_input(event: InputEvent) -> void:
	if _harbour == null:
		return
	var mm := event as InputEventMouseMotion
	if mm:
		var over := _harbour.hero_at(mm.position)
		if over != _hover:
			_hover = over
			mouse_default_cursor_shape = CURSOR_POINTING_HAND if over >= 0 and over != Teams.in_use(save).slot else CURSOR_ARROW
	var mb := event as InputEventMouseButton
	if mb and mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
		var hit := _harbour.hero_at(mb.position)
		if hit >= 0 and hit != Teams.in_use(save).slot:
			accept_event()
			_choose(hit)
