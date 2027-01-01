extends GutTest

# The camera behind the hero: what the mouse and the keys do to it and to the way the hero is
# steered, and what it does about walls.

var main: Run
var cam: ChaseCamera
var hero: Unit


func before_each():
	Run.party.assign(["warden", "mender", "duelist", "ranger"])
	Run.player_slot = 3
	Run.place = "sandbox"
	Run.rng_seed = 7
	Run.keys = SaveData.new()
	Run.autoplay = false
	main = load("res://scenes/run.tscn").instantiate()
	add_child_autofree(main)
	main.combat.ai_plays = false
	cam = main.camera
	hero = main.player
	await wait_physics_frames(3)


func after_each():
	for button: MouseButton in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		_mouse(button, false)
	for key: Key in [KEY_W, KEY_A, KEY_S, KEY_D, KEY_E]:
		_key(key, false)
	Input.flush_buffered_events()
	Run.keys = SaveData.new()


func after_all():
	Run.place = "abbey"
	Run.rng_seed = 0


func _mouse(button: MouseButton, down: bool, at := Vector2(700, 300)) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = button
	e.pressed = down
	e.position = get_viewport().get_final_transform() * at
	e.global_position = e.position
	Input.parse_input_event(e)


func _move(by: Vector2, at := Vector2(700, 300)) -> void:
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	e.relative = by
	e.screen_relative = by
	Input.parse_input_event(e)


func _key(code: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.pressed = down
	Input.parse_input_event(e)


func test_it_starts_behind_the_hero_looking_the_way_on():
	var back := cam.global_position - hero.global_position
	assert_gt(Vector2(back.x, back.z).dot(Vector2(-cam.ahead().x, -cam.ahead().z)), 3.0)
	assert_gt(cam.global_position.y, 1.5)
	var pack := main.combat.packs[0].units[0].pos
	var to := (pack - hero.global_position).normalized()
	assert_gt(to.dot(cam.ahead()), 0.9, "the first pack is ahead")


func test_the_right_button_turns_the_hero_and_the_left_only_looks():
	var heading := cam.heading
	_mouse(MOUSE_BUTTON_LEFT, true)
	_move(Vector2(60, 0))
	await wait_frames(2)
	assert_almost_eq(cam.heading, heading, 0.001, "the left leaves the hero be")
	assert_lt(cam.swing, -0.1, "and swings the camera to the right")
	_mouse(MOUSE_BUTTON_LEFT, false)
	await wait_frames(2)
	var looked := cam.yaw()
	_mouse(MOUSE_BUTTON_RIGHT, true)
	await wait_frames(2)
	assert_almost_eq(cam.swing, 0.0, 0.001)
	assert_almost_eq(cam.heading, looked, 0.02, "the right turns the hero to where you look")
	_move(Vector2(60, 0))
	await wait_frames(2)
	assert_lt(cam.heading, looked - 0.1, "and on with the mouse")
	assert_almost_eq(cam.swing, 0.0, 0.001, "the camera stays behind")


func test_dragging_down_looks_down_within_limits():
	var was := cam.pitch_deg
	_mouse(MOUSE_BUTTON_RIGHT, true)
	_move(Vector2(0, 40))
	await wait_frames(2)
	assert_gt(cam.pitch_deg, was)
	for i in 4:
		_move(Vector2(0, 200))
		await wait_frames(2)
	assert_almost_eq(cam.pitch_deg, cam.pitch_max, 0.01)


func test_both_buttons_run_the_hero_forward():
	_mouse(MOUSE_BUTTON_LEFT, true)
	_mouse(MOUSE_BUTTON_RIGHT, true)
	await wait_physics_frames(15)
	assert_almost_eq(hero.velocity.normalized(), cam.ahead(), Vector3.ONE * 0.02)
	_mouse(MOUSE_BUTTON_LEFT, false)
	_mouse(MOUSE_BUTTON_RIGHT, false)
	await wait_physics_frames(15)
	assert_eq(hero.velocity, Vector3.ZERO)


func test_a_and_d_turn_until_the_right_button_or_the_setting_makes_them_step():
	var heading := cam.heading
	_key(KEY_A, true)
	await wait_physics_frames(10)
	assert_gt(angle_difference(heading, cam.heading), 0.2, "A turns to the left")
	assert_eq(hero.velocity, Vector3.ZERO, "on the spot")
	_mouse(MOUSE_BUTTON_RIGHT, true)
	await wait_physics_frames(3)
	heading = cam.heading
	await wait_physics_frames(12)
	assert_almost_eq(cam.heading, heading, 0.05)
	assert_almost_eq(hero.velocity.normalized().dot(cam.ahead()), 0.0, 0.05, "now it steps")
	_mouse(MOUSE_BUTTON_RIGHT, false)
	await wait_physics_frames(2)
	Run.keys.step_keys = true
	heading = cam.heading
	await wait_physics_frames(12)
	assert_almost_eq(cam.heading, heading, 0.001, "and with the setting it steps without the mouse")
	assert_gt(hero.velocity.length(), 5.0)


func test_it_comes_back_behind_a_hero_who_runs():
	cam.swing = 1.2
	await wait_physics_frames(20)
	assert_almost_eq(cam.swing, 1.2, 0.001, "not while standing")
	_key(KEY_W, true)
	await wait_physics_frames(90)
	assert_almost_eq(cam.swing, 0.0, 0.1)


func test_the_wheel_moves_it_within_limits():
	var was := cam.distance
	_mouse(MOUSE_BUTTON_WHEEL_UP, true)
	await wait_frames(2)
	assert_lt(cam.distance, was)
	cam.zoom_by(100.0)
	assert_eq(cam.distance, cam.distance_max)
	cam.zoom_by(-100.0)
	assert_eq(cam.distance, cam.distance_min)


func test_a_click_targets_and_a_drag_does_not():
	var enemy := main.unit_of(main.combat.packs[0].units[0].id)
	await wait_frames(2)
	var on_it := cam.unproject_position(enemy.global_position + Vector3(0, 1.0, 0))
	hero.c.target_id = 0
	_mouse(MOUSE_BUTTON_LEFT, true, on_it)
	await wait_physics_frames(2)
	_move(Vector2(40, 0), on_it)
	await wait_physics_frames(2)
	_mouse(MOUSE_BUTTON_LEFT, false, on_it)
	await wait_physics_frames(3)
	assert_eq(hero.c.target_id, 0, "that was looking round")
	cam.swing = 0.0
	await wait_physics_frames(2)
	on_it = cam.unproject_position(enemy.global_position + Vector3(0, 1.0, 0))
	_mouse(MOUSE_BUTTON_LEFT, true, on_it)
	await wait_physics_frames(2)
	_mouse(MOUSE_BUTTON_LEFT, false, on_it)
	await wait_physics_frames(3)
	assert_eq(hero.c.target_id, enemy.c.id)


func test_a_pause_lets_go_of_the_mouse():
	_mouse(MOUSE_BUTTON_RIGHT, true)
	await wait_frames(2)
	assert_true(cam.steering)
	cam.notification(Node.NOTIFICATION_PAUSED)
	assert_false(cam.steering)


func test_tab_keeps_to_what_is_in_front():
	var c := main.combat
	var ahead := c.spawn_enemy("brute", hero.global_position + Vector3(0, 0, -6), 0)
	var behind := c.spawn_enemy("brute", hero.global_position + Vector3(0, 0, 3), 0)
	c.los = func(_a: Vector3, _b: Vector3) -> bool: return true
	hero.c.target_id = 0
	c.tab_target(hero.global_position + Vector3(0, 3, 9), Vector3.FORWARD)
	# both are in front of a camera that stands behind them
	assert_eq(hero.c.target_id, behind.id)
	hero.c.target_id = 0
	c.tab_target(hero.global_position, Vector3.FORWARD)
	assert_eq(hero.c.target_id, ahead.id)
	c.tab_target(hero.global_position, Vector3.FORWARD)
	assert_ne(hero.c.target_id, behind.id)


func test_walls_push_it_in_and_low_ones_do_not():
	var blocks := SightBlocks.new()
	blocks.add(AABB(Vector3(-5, 0, 3), Vector3(10, 6, 1)))
	assert_almost_eq(blocks.reach(Vector3(0, 1.5, 0), Vector3(0, 0, 1), 9.0), 3.0 - SightBlocks.SKIN, 0.1)
	assert_almost_eq(blocks.reach(Vector3(0, 1.5, 0), Vector3(0, 0, -1), 9.0), 8.95, 0.01, "nothing that way")
	assert_almost_eq(blocks.reach(Vector3(0, 7, 0), Vector3(0, 0, 1), 9.0), 8.95, 0.01, "over the top")
	assert_true(blocks.covers(Vector3(0, 1, 3.5)))
	assert_false(blocks.covers(Vector3(0, 1, 1)))


func test_it_is_never_inside_a_wall_or_under_the_floor():
	var dice := RandomNumberGenerator.new()
	dice.seed = 3
	for i in 60:
		var at := Vector3(dice.randf_range(1, 22), 0, dice.randf_range(-6, 6))
		if not main.level.can_stand(at):
			continue
		hero.place(at)
		cam.pitch_deg = dice.randf_range(cam.pitch_min, cam.pitch_max)
		cam.follow(hero, dice.randf_range(-PI, PI))
		assert_false(main.level.sight.covers(cam.global_position), "at %s" % at)
		assert_gt(cam.global_position.y, 0.3)


func test_a_slow_picture_is_drawn_smaller_and_a_quick_one_left_alone():
	var steady := main.get_node("Steady") as Steady
	Steady.at = 0
	for i in 400:
		steady.note(1.0 / 60.0)
	assert_eq(Steady.at, 0)
	for i in 100:
		steady.note(1.0 / 25.0)
	assert_eq(Steady.at, 1)
	for i in 2000:
		steady.note(1.0 / 20.0)
	assert_eq(Steady.at, Steady.SIZES.size() - 1, "and no smaller than the smallest")
	Steady.at = 0
	steady._apply()


func test_the_camera_settings_are_kept_in_the_save():
	var s := SaveData.new()
	s.look_speed = 1.7
	s.look_flipped = true
	s.step_keys = true
	var back := SaveData.from_text(s.to_text())
	assert_almost_eq(back.look_speed, 1.7, 0.001)
	assert_true(back.look_flipped)
	assert_true(back.step_keys)
	var odd := SaveData.from_dict({"v": 5, "look_speed": "fast", "step_keys": 3})
	assert_eq(odd.look_speed, 1.0)
	assert_false(odd.step_keys)


func test_a_key_the_camera_now_needs_is_taken_from_an_old_save():
	var s := SaveData.new()
	var ab: String = s.keys.ranger.keys()[0]
	s.keys.ranger[ab][1] = KEY_LEFT
	var back := SaveData.from_text(s.to_text())
	assert_eq(back.keys.ranger[ab][1], 0)
	assert_eq(back.keys.ranger[ab][0], s.keys.ranger[ab][0])
