class_name BossFrame
extends Control

# A boss's own frame, across the top while it is being fought: its likeness, its name, a long bar of
# health, and under it whatever it is casting.

const SIZE := Vector2(560, 92)

var run: Run
var _boss: Combatant
var _was := 1.0


func _ready() -> void:
	size = SIZE
	custom_minimum_size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


func _process(delta: float) -> void:
	_boss = null
	if run and run.combat:
		for p in run.combat.packs:
			if p.boss and p.engaged and not p.cleared:
				for u in p.units:
					if u.enemy and u.enemy.boss and u.alive:
						_boss = u
	visible = _boss != null
	if _boss:
		var now := _boss.hp / _boss.max_hp
		_was = maxf(now, _was - delta * 0.12) if _was >= now else now
		queue_redraw()
	else:
		_was = 1.0


func _draw() -> void:
	if _boss == null:
		return
	var c := run.combat
	Kit.draw_box(self, "plate", Rect2(34, 8, size.x - 34, 58), 14)
	Picture.draw_on(self, Rect2(0, 0, 76, 76), Kit.portrait(_boss.enemy.id), Kit.RED, Color(0, 0, 0, 0), true)
	Kit.text(self, Vector2(86, 32), _boss.name, 23, Color("ffd9c4"), 330, HORIZONTAL_ALIGNMENT_LEFT, Kit.title_font(), 7)
	var prey := c.unit(_boss.target_id)
	if prey and prey.hero:
		var safe := prey == c.tank()
		var words := "you" if prey == c.player else prey.name.split(" ")[-1]
		var wide := Kit.bold_font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		Kit.text(self, Vector2(86, 31), words, 16, Kit.GREY if safe else Kit.RED, size.x - 102, HORIZONTAL_ALIGNMENT_RIGHT)
		Kit.draw_glyph(self, "right", Vector2(size.x - 16 - wide - 10, 26), 11, Kit.GREY if safe else Kit.RED)
	var r := Rect2(88, 40, size.x - 104, 17)
	var part := _boss.hp / _boss.max_hp
	Kit.bar(self, r, part, Kit.HP_ENEMY, false, _was)
	Kit.text(self, Vector2(r.get_center().x, r.end.y - 3), "%d%%" % ceili(part * 100.0), 17, Color.WHITE, r.size.x, HORIZONTAL_ALIGNMENT_CENTER, Kit.heavy_font(), 6)
	if _boss.cast:
		UnitFrame.cast_bar(self, Rect2(120, 70, size.x - 160, 15), _boss.cast, c.player.id, 15)
