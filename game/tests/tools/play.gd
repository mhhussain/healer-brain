extends SceneTree

# A developer tool, not a test: plays one pull as a person would, with key presses and mouse drags
# sent to the game, and says how it went. From the repo root:
#   godot --path game -s tests/tools/play.gd [--write-movie "$PWD/build/shots/p.png" --fixed-fps 30] -- warden 0 3 [tollhaven]
# The words are the hero, the pack (Mother Hask is 8, Corrow 16, Garrow 20, the Keeper 25), the level
# and the place.
#
# It turns with the right button held, keeps its enemy ahead, steps out of danger sideways or backwards,
# heals by clicking party frames, and presses its abilities. It is no better at it than a beginner.

var main: Run
var _n := 0
var _t := 0.0
var _held := {}
var _right := false
var _hits := 0
var _taken := 0.0
var _in_danger := 0.0
var _hero := ""
var _next_press := 0.0
var _off_screen := 0.0
var _begun := false
var _pressed := {}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_hero = args[0] if args.size() > 0 else "warden"
	_n = int(args[1]) if args.size() > 1 else 0
	Run.choose(_hero)
	Run.chosen_level = int(args[2]) if args.size() > 2 else 3
	Run.place = args[3] if args.size() > 3 else "tollhaven"
	Run.autoplay = false
	Run.rng_seed = 4
	Run.keys = SaveData.new()
	main = load("res://scenes/run.tscn").instantiate()
	main.endless = false
	root.add_child(main)
	_begin()


func _begin() -> void:
	await physics_frame
	for i in _n:
		for e: Combatant in main.combat.packs[i].units:
			main.combat.damage(main.player.c, e, 999999.0)
	var pack: Dictionary = main.level.def.packs[_n]
	var to: Vector3 = pack.center - pack.pull_from
	var at: Vector3 = pack.center - to.limit_length(18.0)
	for i in main.combat.heroes.size():
		var c: Combatant = main.combat.heroes[i]
		main.unit_of(c.id).place(at + Vector3((i % 2) * 1.6 - 0.8, 0, (i / 2) * 1.6 - 0.8))
		c.pos = at
	main.camera.follow(main.player, atan2(-to.x, -to.z))
	main.combat.event.connect(func(e: Dictionary) -> void:
		if e.k == "hit" and e.id == main.player.c.id:
			_hits += 1
			_taken += e.amt)
	_begun = true


func _key(code: Key, down: bool) -> void:
	if _held.get(code, false) == down:
		return
	_held[code] = down
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.pressed = down
	Input.parse_input_event(e)


func _tap(code: Key) -> void:
	_held.erase(code)
	_key(code, true)
	_key(code, false)
	_pressed[code] = _pressed.get(code, 0) + 1


func _button(button: MouseButton, down: bool, at: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = button
	e.pressed = down
	e.position = root.get_final_transform() * at
	e.global_position = e.position
	Input.parse_input_event(e)


func _process(delta: float) -> bool:
	if not _begun:
		return false
	_t += delta
	var c := main.combat
	var me := main.player
	var cam := main.camera
	var pack: Pack = c.packs[_n]
	if pack.cleared or _t > 150.0 or (pack.engaged and c.heroes.all(func(h: Combatant) -> bool: return not h.alive)):
		print("play: %s against %s, level %d: %s in %.0f s. Took %d hits for %.0f (%.0f%% of health), stood in danger %.1f s, target off screen %.1f s, deaths %d. Pressed %s" % [_hero, pack.name,
			c.level, "won" if pack.cleared else "not won", _t, _hits, _taken, _taken / me.c.max_hp * 100.0, _in_danger, _off_screen, c.deaths, _pressed])
		return true
	if not me.c.alive:
		return false
	if not _right:
		_right = true
		_button(MOUSE_BUTTON_RIGHT, true, Vector2(720, 300))
	# what it fights, or walks to
	var foe := c.unit(me.c.target_id)
	if foe == null or not foe.alive:
		foe = null
		for e: Combatant in pack.units:
			if e.alive and (foe == null or Combat.flat(e.pos, me.c.pos) < Combat.flat(foe.pos, me.c.pos)):
				foe = e
		if foe and _t > _next_press:
			_tap(KEY_TAB)
			_next_press = _t + 0.25
	if foe == null:
		return false
	# the mouse brings it round to the middle of the screen, no faster than a wrist does
	var to := foe.pos - me.c.pos
	var off := angle_difference(cam.heading, atan2(-to.x, -to.z))
	var px := clampf(-rad_to_deg(off) / cam.drag_speed, -1400.0 * delta, 1400.0 * delta)
	if absf(off) > 0.05:
		var e := InputEventMouseMotion.new()
		e.position = Vector2(720, 300)
		e.screen_relative = Vector2(px, 0)
		e.relative = e.screen_relative
		Input.parse_input_event(e)
	var u := main.unit_of(foe.id)
	var chest := u.global_position + Vector3(0, 1, 0)
	if cam.is_position_behind(chest) or not root.get_visible_rect().has_point(cam.unproject_position(chest)):
		_off_screen += delta
	# out of the red
	var flee := Vector3.ZERO
	for z: Zone in c.zones:
		if not z.safe and z.holds(me.c.pos):
			var away := me.c.pos - z.pos
			if z.kind == "lane":
				away = Vector3(-z.dir.z, 0, z.dir.x) * (1.0 if Vector3(-z.dir.z, 0, z.dir.x).dot(away) >= 0.0 else -1.0)
			flee += (away if away.length() > 0.1 else Vector3.RIGHT).normalized()
			_in_danger += delta
	var want := Vector3.ZERO
	var reach := 2.4 if me.c.hero.role == "tank" or _hero in ["duelist"] else 22.0
	if flee != Vector3.ZERO:
		want = flee.normalized()
	elif to.length() > reach or not c.sees(me.c, foe):
		want = to.normalized()
	var fwd := Vector3(-sin(cam.heading), 0, -cos(cam.heading))
	var side := Vector3(cos(cam.heading), 0, -sin(cam.heading))
	_key(KEY_W, want.dot(fwd) > 0.38)
	_key(KEY_S, want.dot(fwd) < -0.38)
	_key(KEY_E, want.dot(side) > 0.38)
	_key(KEY_Q, want.dot(side) < -0.38)
	if _t > _next_press and (pack.engaged or to.length() < 26.0):
		_next_press = _t + 0.3
		if me.c.hero.role == "healer":
			var worst := 0
			for i in 4:
				var h: Combatant = c.heroes[i]
				if h.alive and h.hp / h.max_hp < c.heroes[worst].hp / c.heroes[worst].max_hp:
					worst = i
			if c.heroes[worst].hp / c.heroes[worst].max_hp < 0.85:
				var frame := main.hud.party_frame(worst)
				if frame.who() != c.heroes[worst]:
					for k in 4:
						if main.hud.party_frame(k).who() == c.heroes[worst]:
							frame = main.hud.party_frame(k)
				var hurt := c.heroes[worst].hp / c.heroes[worst].max_hp
				var spot := frame.get_global_rect().get_center()
				var click := InputEventMouseButton.new()
				click.button_index = MOUSE_BUTTON_RIGHT if hurt < 0.5 else MOUSE_BUTTON_LEFT
				click.pressed = true
				click.position = spot
				frame._gui_input(click)
				_pressed["heal"] = _pressed.get("heal", 0) + 1
			elif want == Vector3.ZERO:
				_tap(KEY_1)
		else:
			var i := me.c.hero.abilities.size() - 1
			while i > 0:
				var ab := me.c.hero.abilities[i]
				if me.c.cds.get(ab.id, 0.0) <= 0.0 and randi() % 3 == 0:
					break
				i -= 1
			_tap((KEY_1 + i) as Key)
	return false
