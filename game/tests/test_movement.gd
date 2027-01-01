extends GutTest

# Milestone 1: how the hero moves and how the keys map onto the floor.

const HERO := preload("res://scenes/unit.tscn")

var hero: Unit


func before_each():
	hero = HERO.instantiate()
	add_child_autofree(hero)
	await wait_physics_frames(2)


func test_reaches_top_speed_and_holds_it():
	hero.wish = Vector3.RIGHT
	await wait_physics_frames(30)
	assert_almost_eq(hero.velocity.length(), hero.speed, 0.01)
	assert_gt(hero.global_position.x, 3.0, "it has covered ground")
	assert_almost_eq(hero.global_position.y, 0.0, 0.001, "it stays on the floor")


func test_gets_up_to_speed_quickly():
	hero.wish = Vector3.RIGHT
	await wait_physics_frames(8)
	assert_almost_eq(hero.velocity.length(), hero.speed, 0.01, "full speed inside an eighth of a second")


func test_stops_soon_after_the_keys_are_let_go():
	hero.wish = Vector3.RIGHT
	await wait_physics_frames(30)
	hero.wish = Vector3.ZERO
	var from := hero.global_position
	await wait_physics_frames(12)
	assert_eq(hero.velocity, Vector3.ZERO)
	assert_lt(hero.global_position.distance_to(from), 0.6, "it does not slide far")


func test_a_diagonal_is_no_faster():
	hero.wish = Vector3(1, 0, 1)
	await wait_physics_frames(30)
	assert_almost_eq(hero.velocity.length(), hero.speed, 0.01)


func test_turns_to_face_the_way_it_goes():
	hero.wish = Vector3.RIGHT
	await wait_physics_frames(30)
	var looking := -hero.visual.global_basis.z
	assert_almost_eq(looking.x, 1.0, 0.01)


func test_keys_follow_the_way_the_hero_is_steered():
	assert_almost_eq(Controls.along(Vector2.UP, 0.0), Vector3.FORWARD, Vector3.ONE * 0.001, "W goes ahead")
	assert_almost_eq(Controls.along(Vector2.RIGHT, 0.0), Vector3.RIGHT, Vector3.ONE * 0.001, "E goes to the right of that")
	assert_almost_eq(Controls.along(Vector2.UP, PI / 2), Vector3.LEFT, Vector3.ONE * 0.001, "turned a quarter to the left, W goes that way")
	assert_almost_eq(Controls.along(Vector2.DOWN, PI / 2), Vector3.RIGHT, Vector3.ONE * 0.001, "and S backs away from it")
	assert_almost_eq(Controls.along(Vector2(1, -1), 0.3).length(), 1.0, 0.001, "two keys are no faster than one")


func test_a_steered_hero_keeps_its_face_to_what_it_backs_away_from():
	hero.aim = 0.0
	hero.wish = Vector3.BACK
	await wait_physics_frames(20)
	assert_almost_eq(hero.forward(), Vector3.FORWARD, Vector3.ONE * 0.05)
	assert_almost_eq(hero.velocity.length(), hero.speed, 0.01, "backwards is as fast as forwards")


func test_a_sidestep_leans_but_does_not_turn_away():
	hero.aim = 0.0
	hero.wish = Vector3.RIGHT
	await wait_physics_frames(20)
	var f := hero.forward()
	assert_gt(f.x, 0.5, "it leans the way it goes")
	assert_lt(f.z, -0.3, "and still looks ahead")


func test_q_and_e_move_too():
	Controls.install()
	var q := InputEventKey.new()
	q.physical_keycode = KEY_Q
	var e := InputEventKey.new()
	e.physical_keycode = KEY_E
	assert_true(InputMap.action_has_event("move_left", q))
	assert_true(InputMap.action_has_event("move_right", e))
