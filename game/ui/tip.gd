class_name Tip
extends RefCounted

# What pops up beside a thing the pointer rests on: a heading in its own colour, a line saying what
# kind of thing it is, and what it does.

const WIDTH := 320.0


## `lines` are what follows the heading: words, or [words, colour].
static func build(heading: String, color := Kit.GOLD, lines: Array = [], width := WIDTH) -> Control:
	var col := Kit.vbox(3)
	col.theme = Kit.theme()
	if heading != "":
		var head := Kit.title(heading, 20, color)
		head.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		head.custom_minimum_size.x = _fit(heading, 20, Kit.title_font(), width)
		col.add_child(head)
	for line: Variant in lines:
		var words: String = line[0] if line is Array else line
		if words == "":
			continue
		var l := Kit.para(words, 15, line[1] if line is Array else Kit.BONE, _fit(words, 15, Kit.body_font(), width))
		col.add_child(l)
	return col


# As wide as the words need, and no wider than the most allowed.
static func _fit(words: String, px: int, font: Font, most: float) -> float:
	var widest := 0.0
	for line in words.split("\n"):
		widest = maxf(widest, font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x)
	return minf(ceilf(widest) + 4.0, most)


static func of_item(item: Dictionary, more: Array = []) -> Control:
	return build(item.name, Items.color(item), [[Items.kind_words(item), Kit.GREY], Items.describe(item)] + more)


static func of_ability(hero: HeroDef, ab: AbilityDef, key := "") -> Control:
	var words := AbilityButton.details(hero, ab).split("\n")
	return build(ab.name + ("   " + key if key != "" else ""), hero.color.lightened(0.25), [words[0], [words[1], Kit.GREY]])


static func of_enemy(id: String, level: int, count := 0) -> Control:
	var e := Enemies.by_id(id)
	var lines: Array = [["%s%s health%s" % ["%d of them, " % count if count > 1 else "", Kit.number(e.hp * pow(1.08, level - 1)), ", worth %d count" % e.count if e.count > 0 else ""], Kit.GREY]]
	for t: Array in e.traits:
		var from: int = t[2]
		lines.append(["%s%s: %s" % [t[0], " (from level %d)" % from if from > 1 else "", t[1]], Kit.BONE if level >= from else Color(Kit.GREY, 0.55)])
	return build(e.name, Kit.RED if e.boss else Kit.GOLD, lines, 380.0)
