extends GutTest

# Milestone 0: the project is set up the way the web export needs it.

func test_renderer_is_compatibility():
	assert_eq(ProjectSettings.get_setting("rendering/renderer/rendering_method"), "gl_compatibility")


func test_tick_is_60_hz():
	assert_eq(Engine.physics_ticks_per_second, 60)


func test_the_game_starts_at_the_app():
	assert_eq(ProjectSettings.get_setting("application/run/main_scene"), "res://scenes/app.tscn")


func test_the_run_is_seen_from_behind_the_hero():
	var run: Run = load("res://scenes/run.tscn").instantiate()
	add_child_autofree(run)
	var cam := run.get_node_or_null("Camera") as ChaseCamera
	assert_not_null(cam, "the run has a camera")
	assert_eq(cam.projection, Camera3D.PROJECTION_PERSPECTIVE)
	assert_eq(run.camera, cam)
