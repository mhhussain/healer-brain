class_name RunClock
extends Control

# The run at a glance, in the top right corner: a tide dial that closes as the time runs out, the
# time used and the time there is, the count towards what the dungeon asks for, a lamp for each
# boss, the deaths, and the pull that is being fought or comes next.

const SIZE := Vector2(304, 104)

var run: Run
var _count := 0.0
var _lift := 0.0


func _ready() -> void:
	size = SIZE
	custom_minimum_size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	if run and run.combat:
		var goal := maxf(run.combat.count_goal(), 1.0)
		var now := run.combat.count() / goal
		if now > _count + 0.001:
			_lift = 1.0
		_count = move_toward(_count, now, delta * 0.4)
	_lift = maxf(0.0, _lift - delta * 1.5)
	queue_redraw()


func _draw() -> void:
	if run == null or run.combat == null:
		return
	var c := run.combat
	var t := c.total_time()
	var over := t > c.time_limit
	var late := not over and t > c.time_limit - 120.0
	Kit.draw_box(self, "plate", Rect2(0, 4, size.x - 48, size.y - 10), 14)
	# the dial: the water that is left, going down
	var d := 100.0
	var mid := Vector2(size.x - d / 2, d / 2)
	draw_texture_rect(Kit.art("dial"), Rect2(mid - Vector2(d, d) / 2, Vector2(d, d)), false)
	var part := clampf(t / c.time_limit, 0.0, 1.0)
	var glow := Kit.RED if over or late else Kit.GOLD
	if part > 0.0:
		var pts := PackedVector2Array()
		var steps := maxi(2, int(48 * part))
		for k in steps + 1:
			pts.append(mid + Vector2.from_angle(-PI / 2 + TAU * part * k / steps) * 34.0)
		for k in steps:
			draw_line(pts[k], pts[k + 1], Color(glow, 0.9), 6.0, true)
	var hand := Vector2.from_angle(-PI / 2 + TAU * part)
	draw_line(mid + hand * 24.0, mid + hand * 38.0, Color("fff2cc"), 3.0, true)
	# in it the time that is left; past it, how far over
	var left := c.time_limit - t
	var beat := 1.0 if not late else 0.75 + 0.25 * sin(Time.get_ticks_msec() * 0.008)
	Kit.text(self, mid + Vector2(0, 7), ("+" if over else "") + Kit.clock(absf(left)), 21 if absf(left) < 600.0 else 19, Color(Kit.RED.lightened(0.15) if over or late else Kit.BONE, beat), 70, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 5)

	var w := size.x - d - 22.0
	Kit.text(self, Vector2(14, 27), "Level %d" % c.level, 19, Color("ffe2a4"), w, HORIZONTAL_ALIGNMENT_LEFT, Kit.title_font(), 6)
	var next := Hud.pull_words(c).strip_edges()
	if next != "":
		Kit.text(self, Vector2(14, 26), next.replace("Next: pull", "Next pull"), 15, Kit.BONE if c.in_combat else Kit.GREY, w, HORIZONTAL_ALIGNMENT_RIGHT)
	var full := _count >= 1.0
	var r := Rect2(16, 37, w - 4, 15)
	Kit.bar(self, r, _count, Kit.GREEN.darkened(0.12) if full else Kit.TEAL.darkened(0.18))
	if _lift > 0.0:
		draw_rect(r, Color(1, 1, 1, _lift * 0.45))
	Kit.text(self, Vector2(r.get_center().x, 49.5), "Count met" if full else "%d%%" % int(_count * 100.0 + 0.001), 15, Color.WHITE, w - 4, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 5)
	var x := 26.0
	for p in c.packs:
		if p.boss:
			if p.cleared:
				draw_texture_rect(Kit.tex("frames/glow.png"), Rect2(x - 19, 57, 38, 38), false, Color(Kit.GOLD, 0.9))
			Kit.draw_glyph(self, "lamp", Vector2(x, 76), 24, Color("ffe6a8") if p.cleared else Color(Kit.GREY, 0.4))
			x += 29.0
	if c.deaths > 0:
		Kit.draw_glyph(self, "skull", Vector2(x + 4, 76), 18, Kit.RED)
		Kit.text(self, Vector2(x + 17, 82), "%d  +%d s" % [c.deaths, c.deaths * Combat.DEATH_PENALTY], 15, Kit.BONE, 80, HORIZONTAL_ALIGNMENT_LEFT)
