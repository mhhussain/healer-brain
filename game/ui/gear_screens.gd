class_name GearScreens
extends RefCounted

# The screens for gear: what is owned and the shop beside it, the teams that wear it, and the
# chest at the end of a run. Like the other screens, each is built here from the save and
# handed the things to call; one that changes the save builds itself again in the same place,
# so every part agrees with it.

const ROLES := ["Tank", "Healer", "Damage", "Damage"]
const NOTHING := "Nothing"

## The shop's dice. A test gives them a seed.
static var dice := RandomNumberGenerator.new()


# Puts a screen built afresh where the old one was.
static func swap(old: Control, fresh: Control) -> void:
	var parent := old.get_parent()
	if parent == null:
		return
	var place := old.get_index()
	parent.remove_child(old)
	old.queue_free()
	parent.add_child(fresh)
	parent.move_child(fresh, place)


## An item's name in its rarity's colour. Hold the mouse over it to read what it does.
static func item_name(item: Dictionary, px := 14) -> Label:
	var l := Kit.label(item.name, px, Items.color(item))
	l.tooltip_text = "%s\n%s" % [Items.kind_words(item), Items.describe(item)]
	l.mouse_filter = Control.MOUSE_FILTER_STOP
	return l


## "Gear level 11.5": what drops are measured against.
static func gear_level_words(save: SaveData) -> String:
	return "Gear level %s" % str(Items.gear_level(save.items)).trim_suffix(".0")


# How an item reads in a list to choose from: "12  Sexton's Hook (uncommon)".
static func _choice(item: Dictionary) -> String:
	var plain: bool = item.rarity == 0 or (item.slot == "trinket" and item.rarity == 2)
	return "%d  %s%s" % [item.ilvl, item.name, "" if plain else " (%s)" % Items.RARITIES[item.rarity].to_lower()]


# ---------- what is owned

## Everything owned, on shelves by slot, best first; beside it whatever is picked, close to, with
## what it does, who wears it and what it sells for; and under it the shop, where coin buys a
## gamble. Anything rare or better, or worn by a team of your own, is asked about before it goes:
## `asking` is the item the question is about. `got` is what the last gamble gave, and `picked` the
## item shown.
static func inventory(save: SaveData, on_change: Callable, on_back: Callable, asking := 0, got := {}, picked := 0) -> Control:
	var room := Kit.fact("chest", "%d of %d    %s" % [save.items.size(), Items.SPACE, gear_level_words(save)], 17, Kit.BONE, "Gear belongs to you, not to a hero: any team may wear it. What a chest holds is a little better than the best weapon and armour you own, up to what its level allows.")
	(room.get_child(1) as Label).name = "Room"
	var coin := Kit.fact("coin", "%d coin" % save.coin, 20, Kit.GOLD, "A finished run pays coin, and so does selling.")
	(coin.get_child(1) as Label).name = "Coin"
	var root := Kit.page("Gear", on_back, 0.5, [room, Kit.gap(false, 8), coin])
	root.name = "Inventory"
	var body := Kit.body_of(root)
	var again := func(ask: int, given: Dictionary, show: int) -> void:
		var at := (root.find_child("Scroll", true, false) as ScrollContainer).scroll_vertical
		var fresh := inventory(save, on_change, on_back, ask, given, show)
		swap(root, fresh)
		var shelf := fresh.find_child("Scroll", true, false) as ScrollContainer
		shelf.set_deferred("scroll_vertical", at)

	var left := Kit.vbox(14)
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_child(left)
	var scroll := ScrollContainer.new()
	scroll.name = "Scroll"
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var shelves := Kit.vbox(8)
	shelves.name = "Items"
	shelves.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(shelves)
	var held := Kit.framed("", scroll)
	held.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(held)

	var going := Teams.in_use(save)
	var shown: Dictionary = {}
	for item in save.items:
		if item.id == (picked if picked > 0 else asking if asking > 0 else got.get("id", 0)):
			shown = item
	var group := ButtonGroup.new()
	var side := PanelContainer.new()
	side.name = "Shown"
	side.custom_minimum_size.x = 400
	var show_item := func(item: Dictionary, ask: int) -> void:
		for old in side.get_children():
			side.remove_child(old)
			old.queue_free()
		side.add_child(_close_to(save, item, going, ask, func(sure: bool) -> void:
			if sure:
				save.sell(item.id)
				on_change.call()
				again.call(0, {}, 0)
			else:
				again.call(item.id, {}, item.id)))
	for slot in Items.SLOTS:
		var have := Items.of_slot(save.items, slot)
		var title := Kit.hbox(8)
		title.add_child(Kit.sign_of(slot, 22, Kit.GOLD))
		title.add_child(Kit.title({"weapon": "Weapons", "armour": "Armour", "trinket": "Trinkets"}[slot], 22))
		title.add_child(Kit.label(["raise damage and healing", "raises health", "do one thing each of their own"][Items.SLOTS.find(slot)], 15, Kit.GREY))
		shelves.add_child(title)
		if have.is_empty():
			shelves.add_child(Kit.label("None yet.", 15, Kit.GREY))
			continue
		var flow := HFlowContainer.new()
		flow.name = "Shelf_" + slot
		flow.add_theme_constant_override("h_separation", 9)
		flow.add_theme_constant_override("v_separation", 9)
		shelves.add_child(flow)
		for item: Dictionary in have:
			if shown.is_empty():
				shown = item
			var tile := Picture.of_item(item, 74)
			tile.name = "Tile%d" % item.id
			tile.toggle_mode = true
			tile.button_group = group
			tile.button_pressed = item == shown
			tile.toggled.connect(func(on: bool) -> void:
				tile.chosen = on
				tile.queue_redraw())
			tile.chosen = item == shown
			tile.pressable(func() -> void: show_item.call(item, 0))
			var on := Teams.wearer(going, item.id)
			if on >= 0:
				tile.badge = Kit.portrait(going.party[on])
				tile.badge_color = Heroes.by_id(going.party[on]).color
			flow.add_child(tile)
	if save.items.is_empty():
		var none := Kit.para("Nothing yet. Finish a run and open its chest.", 19, Kit.BONE, 330.0)
		none.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		side.add_child(none)
	else:
		show_item.call(shown, asking)
	body.add_child(side)

	# the shop: a gamble for each slot
	var cost := Items.gamble_cost(save.timed_level())
	var shop := Kit.hbox(12)
	shop.name = "Shop"
	var words := Kit.label("Gamble %d coin on" % cost, 18, Kit.BONE, true)
	words.tooltip_text = "One random item for the slot you choose, as a chest at the highest level you have finished in time (%d) would make it. Never a legendary. A trinket may be from either dungeon." % maxi(1, save.timed_level())
	words.mouse_filter = Control.MOUSE_FILTER_STOP
	shop.add_child(words)
	for slot in Items.SLOTS:
		var roll := Kit.button(["a weapon", "armour", "a trinket"][Items.SLOTS.find(slot)], func() -> void:
			var given := save.gamble(dice, slot)
			on_change.call()
			again.call(0, given, 0), 17, slot)
		roll.name = "Gamble_" + slot
		roll.custom_minimum_size = Vector2(146, 44)
		roll.disabled = save.coin < cost or not save.has_room()
		shop.add_child(roll)
	shop.add_child(Kit.gap(false, 4))
	if not got.is_empty():
		shop.add_child(Kit.label("It gave", 17, Kit.GREY))
		shop.add_child(Picture.of_item(got, 40))
		var given := item_name(got, 18)
		given.name = "Got"
		shop.add_child(given)
	elif not save.has_room():
		shop.add_child(Kit.label("You can carry no more.", 16, Kit.RED))
	elif save.coin < cost:
		shop.add_child(Kit.label("Finished runs pay coin, and so does selling.", 16, Kit.GREY))
	left.add_child(Kit.framed("Leather", shop))
	return root


# One item, close to: what it is, what it does, who has it on, how it stands against the best you
# have, and the button that sells it. `go` is called with whether the selling is settled.
static func _close_to(save: SaveData, item: Dictionary, going: Dictionary, asking: int, go: Callable) -> Control:
	var col := Kit.vbox(10)
	col.add_child(Kit.gap(false))
	var big := Picture.of_item(item, 168)
	big.corner = ""
	big.tip = Callable()
	big.tooltip_text = ""
	col.add_child(big)
	var named := Kit.title(item.name, 28, Items.color(item))
	named.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	named.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	named.custom_minimum_size.x = 340
	col.add_child(named)
	var kind := Kit.label(Items.kind_words(item), 16, Kit.GREY)
	kind.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(kind)
	col.add_child(Kit.divider(300))
	col.add_child(Kit.para(Items.describe(item), 18, Kit.BONE, 340.0))
	var best: Dictionary = Items.of_slot(save.items, item.slot)[0]
	if item.slot != "trinket" and best.id != item.id:
		col.add_child(Kit.para("Your best is %s, %s." % [best.name, Items.stat_words(best)], 16, Kit.GREY, 340.0))
	col.add_child(Kit.gap(true))
	(col.get_child(-1) as Control).size_flags_vertical = Control.SIZE_EXPAND_FILL
	var on := Teams.wearer(going, item.id)
	if on >= 0:
		var who := Heroes.by_id(going.party[on])
		var row := Kit.hbox(10)
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_child(Picture.of_hero(going.party[on], 44))
		row.add_child(Kit.label("%s has it on" % who.name, 17, who.color.lightened(0.25), true))
		col.add_child(row)
	if item.rarity == Items.LEGENDARY:
		var kept := Kit.label("Cannot be sold", 16, Kit.GREY)
		kept.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(kept)
		return col
	var used := Teams.using(save, item.id)
	var sure: bool = asking == item.id
	var ask: bool = item.rarity >= 2 or not used.is_empty()
	var out := Kit.button("Gone for good. Sure?" if sure else "Sell for %d" % Items.price(item), func() -> void: go.call(sure or not ask), 17, "coin")
	out.name = "Out%d" % item.id
	out.custom_minimum_size = Vector2(250, 46)
	out.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	if sure:
		out.theme_type_variation = "Lit"
		if not used.is_empty():
			out.tooltip_text = "Worn in " + Kit.listed(used)
			out.text = "Worn in %s. Sure?" % Kit.listed(used)
	col.add_child(out)
	return col


# ---------- teams

## The teams: which one the next run goes in with, who is in it, which of them you play and
## what each wears. The default team wears the best of what is owned and looks after itself;
## a team of your own is dressed by hand. `note` is why the last thing asked for was not done.
static func team(save: SaveData, on_change: Callable, on_back: Callable, note := "") -> Control:
	var mine := save.team > 0
	var now := Teams.in_use(save)
	var room := Kit.fact("armour", gear_level_words(save), 17, Kit.BONE)
	var root := Kit.page("The crew", on_back, 0.55, [room])
	root.name = "Team"
	var body := Kit.body_of(root)
	var rebuild := func() -> void:
		on_change.call()
		swap(root, team(save, on_change, on_back))

	# which team
	var list := Kit.vbox(7)
	list.name = "Teams"
	list.add_child(Kit.title("Teams", 24))
	for place in save.teams.size() + 1:
		var pick := Kit.button(Teams.at(save, place).name, func() -> void:
			save.team = place
			rebuild.call(), 17, "team")
		pick.name = "Team%d" % place
		pick.custom_minimum_size = Vector2(200, 42)
		pick.clip_text = true
		pick.add_theme_font_size_override("font_size", 15)
		pick.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if place == save.team:
			pick.theme_type_variation = "Lit"
		list.add_child(pick)
	var copy := Kit.button("Copy this team", func() -> void:
		var made := Teams.copy(save, now)
		if made > 0:
			save.team = made
		rebuild.call(), 16, "plus")
	copy.name = "Copy"
	copy.disabled = save.teams.size() >= Teams.MOST
	copy.tooltip_text = "A team of your own, which you dress by hand"
	copy.theme_type_variation = "Bare"
	list.add_child(copy)
	list.add_child(Kit.divider(200))
	if mine:
		var named := LineEdit.new()
		named.name = "Name"
		named.text = now.name
		named.max_length = 24
		named.custom_minimum_size.x = 200
		named.tooltip_text = "The name of this team"
		named.text_submitted.connect(func(text: String) -> void:
			now.name = text.strip_edges() if text.strip_edges() != "" else now.name
			rebuild.call())
		named.focus_exited.connect(func() -> void:
			if named.text.strip_edges() != "" and named.text.strip_edges() != now.name:
				now.name = named.text.strip_edges()
				on_change.call())
		list.add_child(named)
		var best := Kit.button("Wear the best", func() -> void:
			Teams.wear_best(save, now)
			rebuild.call(), 16, "star")
		best.name = "Best"
		list.add_child(best)
		var forget := Kit.button("Forget this team", func() -> void:
			Teams.remove(save, save.team)
			rebuild.call(), 16, "trash")
		forget.name = "Forget"
		list.add_child(forget)
	list.add_child(Kit.para("It always wears the best you own, yours first. Copy it to dress a team by hand." if not mine
		else "It wears what you give it, and nothing changes unless you change it.", 15, Kit.GREY, 200.0))
	var teams := ScrollContainer.new()
	teams.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	teams.add_child(list)
	body.add_child(Kit.framed("Plate", teams))

	# who is in it, and what they wear
	var middle := Kit.vbox(12)
	middle.name = "Crew"
	middle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var four := Kit.hbox(12)
	four.size_flags_vertical = Control.SIZE_EXPAND_FILL
	middle.add_child(four)
	var choices := [Heroes.TANKS, Heroes.HEALERS, Heroes.DPS, Heroes.DPS]
	var worn := Teams.worn(save, now)
	for i in 4:
		var def := Heroes.by_id(now.party[i])
		var col := Kit.vbox(8)
		var face := Picture.of_hero(now.party[i], 124)
		face.chosen = now.slot == i
		col.add_child(face)
		var role := Kit.hbox(6)
		role.alignment = BoxContainer.ALIGNMENT_CENTER
		role.add_child(Kit.sign_of(["tank", "healer", "dps", "dps"][i], 18, def.color.lightened(0.2)))
		role.add_child(Kit.label(ROLES[i], 16, Kit.GREY))
		col.add_child(role)
		var pick := OptionButton.new()
		pick.name = "Pick%d" % i
		pick.alignment = HORIZONTAL_ALIGNMENT_CENTER
		pick.fit_to_longest_item = false
		pick.clip_text = true
		pick.add_theme_font_size_override("font_size", 15)
		pick.add_theme_color_override("font_color", def.color.lightened(0.25))
		for id: String in choices[i]:
			pick.add_item(Heroes.by_id(id).name)
		pick.select(choices[i].find(now.party[i]))
		pick.item_selected.connect(func(at: int) -> void:
			if mine:
				now.party[i] = choices[i][at]
			else:
				save.party[i] = choices[i][at]
			rebuild.call())
		col.add_child(pick)
		var you := Kit.button("You play" if now.slot == i else "Play as", func() -> void:
			if mine:
				now.slot = i
			else:
				save.slot = i
			rebuild.call(), 16)
		you.name = "You%d" % i
		if now.slot == i:
			you.theme_type_variation = "Lit"
		col.add_child(you)
		col.add_child(Kit.divider(150))
		for slot in Items.SLOTS:
			var have := Items.of_slot(save.items, slot)
			var on: Dictionary = worn[i][slot]
			var line := Kit.hbox(8)
			line.add_child(Picture.of_item(on, 48, slot))
			var box := OptionButton.new()
			box.name = "%s%d" % [Items.SLOT_NAMES[slot], i]
			box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			box.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			box.custom_minimum_size.y = 50
			box.fit_to_longest_item = false
			box.theme_type_variation = "BareOption"
			box.add_theme_font_size_override("font_size", 14)
			box.add_item("No " + Items.SLOT_NAMES[slot].to_lower())
			var chosen := 0
			for k in have.size():
				var other := Teams.wearer(now, have[k].id)
				box.add_item(_choice(have[k]) + ("" if other < 0 or other == i else "  · on " + Heroes.by_id(now.party[other]).name.split(" ")[0]))
				if have[k].id == now.gear[i][slot]:
					chosen = k + 1
			box.select(chosen)
			# its level is on the picture, so here only the name
			if not on.is_empty():
				box.text = on.name
			box.tooltip_text = "%s\n%s\n%s" % [on.name, Items.kind_words(on), Items.describe(on)] if not on.is_empty() else ""
			if not on.is_empty():
				box.add_theme_color_override("font_color", Items.color(on))
			# the default team dresses itself
			box.disabled = not mine
			if not mine:
				box.add_theme_icon_override("arrow", ImageTexture.new())
			box.add_theme_color_override("font_disabled_color", Items.color(on) if not on.is_empty() else Color(Kit.BONE, 0.4))
			box.item_selected.connect(func(at: int) -> void:
				var why := Teams.equip(save, now, i, slot, have[at - 1].id if at > 0 else 0)
				on_change.call()
				swap(root, team(save, on_change, on_back, why)))
			line.add_child(box)
			col.add_child(line)
		var sums := Kit.vbox(3)
		sums.name = "Sum%d" % i
		for part: Array in [["weapon", "%s damage and healing"], ["armour", "%s health"]]:
			if Items.bonus(worn[i][part[0]]) > 0.0:
				sums.add_child(Kit.label("+%s%%" % str(snappedf(Items.bonus(worn[i][part[0]]) * 100.0, 0.1)).trim_suffix(".0") + [" damage, healing", " health"][0 if part[0] == "weapon" else 1], 15, Kit.GREEN if part[0] == "armour" else Kit.GOLD))
		col.add_child(Kit.gap(true))
		(col.get_child(-1) as Control).size_flags_vertical = Control.SIZE_EXPAND_FILL
		col.add_child(sums)
		var card := Kit.framed("CardOn" if now.slot == i else "Card", col)
		card.name = "Hero%d" % i
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		four.add_child(card)
	# what the gear comes to beyond its numbers: a whole set, the party's legendary, your trinket
	var also := Kit.vbox(4)
	also.name = "Also"
	var trinket: Dictionary = worn[now.slot].trinket
	for i in 4:
		var whole := Items.set_of(worn[i])
		if whole != "":
			var bonus := Kit.para("%s wears all of %s: %s" % [Heroes.by_id(now.party[i]).name, Items.SETS[whole].name, Items.SETS[whole].words], 16, Items.RARITY_COLORS[Items.SET], 640.0)
			bonus.name = "Set%d" % i
			also.add_child(bonus)
		for slot in Items.SLOTS:
			if Items.legend(worn[i][slot]) != "":
				also.add_child(Kit.para("%s: %s" % [worn[i][slot].name, Items.describe(worn[i][slot])], 16, Items.RARITY_COLORS[Items.LEGENDARY], 640.0))
	if not trinket.is_empty() and Items.set_of(worn[now.slot]) == "" and Items.legend(trinket) == "":
		also.add_child(Kit.para("%s: %s" % [trinket.name, Items.describe(trinket)], 16, Kit.BONE, 640.0))
	if note != "":
		var said := Kit.para(note, 17, Kit.RED, 640.0)
		said.name = "Note"
		also.add_child(said)
	if also.get_child_count() > 0:
		middle.add_child(Kit.framed("Plate", also))
	body.add_child(middle)

	# the hero you play: how to play it and what it does
	var def := Heroes.by_id(now.party[now.slot])
	var hero := Kit.vbox(8)
	hero.name = "Hero"
	var called := Kit.title(def.name, 24, def.color.lightened(0.2))
	hero.add_child(called)
	hero.add_child(Kit.para("%s. %s" % [def.title, def.sub], 15, Kit.GREY, 278.0))
	hero.add_child(Kit.para(def.how_to, 16, Kit.BONE, 278.0))
	hero.add_child(Kit.divider(278))
	for ab in def.abilities:
		var line := Kit.hbox(10)
		var pic := Picture.of_ability(def, ab, 48)
		pic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		line.add_child(pic)
		var words := Kit.vbox(0)
		words.add_child(Kit.label(ab.name, 16, def.color.lightened(0.25), true))
		words.add_child(Kit.para(ab.desc, 14, Kit.BONE, 214.0))
		line.add_child(words)
		hero.add_child(line)
	var scroll := ScrollContainer.new()
	scroll.name = "HeroScroll"
	scroll.custom_minimum_size.x = 292
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.add_child(hero)
	body.add_child(Kit.framed("Plate", scroll))
	return root


# ---------- the chest

## The chest at the end of a run. `found` is a list of {"item", "state"}: the state is ""
## until the item is taken ("taken") or sold ("sold"). Whatever has been neither when the
## screen is left stays behind. `on_change` is called when the save has changed; `go` holds
## where to go next: "again", "next" (missing if there is no next level to go to), "setup" and
## "gear". `paid` is the coin the run paid. `opening` plays the lid going up first.
static func chest(found: Array, save: SaveData, on_change: Callable, go: Dictionary, level := 1, paid := 0, opening := false) -> Control:
	var root := Control.new()
	root.name = "Chest"
	root.theme = Kit.theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(Kit.shade(0.88))
	var show := ChestShow.make(found.map(func(e: Dictionary) -> Dictionary: return e.item), opening)
	root.add_child(show)
	var col := Kit.vbox(12)
	col.name = "Column"
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_top = 14
	col.offset_bottom = -30
	root.add_child(col)
	var again := func() -> void: swap(root, chest(found, save, on_change, go, level, paid))
	var take := func(entry: Dictionary) -> void:
		if entry.state == "" and save.take(entry.item):
			entry.state = "taken"
	var room := Kit.label("%s    %d of %d carried    %d coin%s" % [gear_level_words(save), save.items.size(), Items.SPACE, save.coin,
		", %d of it paid by this run" % paid if paid > 0 else ""], 17, Kit.BONE)
	room.name = "Room"
	room.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(room)
	var air := Kit.gap(false)
	air.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(air)
	var row := Kit.hbox(26)
	row.name = "Row"
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	for i in found.size():
		var card := _find(found[i], save, i, func() -> void:
			take.call(found[i])
			on_change.call()
			again.call(), func() -> void:
			found[i].state = "sold"
			save.coin += Items.price(found[i].item)
			on_change.call()
			again.call())
		row.add_child(card)
	col.add_child(row)
	var open := found.filter(func(e: Dictionary) -> bool: return e.state == "")
	var word := Kit.label("", 17, Kit.GREY)
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if not save.has_room() and not open.is_empty():
		word.text = "You can carry no more. Sell these, or sell something in Gear to make room."
		word.add_theme_color_override("font_color", Kit.RED)
	elif not open.is_empty():
		word.text = "What you neither take nor sell stays behind."
	col.add_child(word)
	var foot := Kit.hbox(14)
	foot.name = "Foot"
	foot.alignment = BoxContainer.ALIGNMENT_CENTER
	var back := Kit.button("Back to the start", go.setup, 17, "home")
	back.name = "Setup"
	foot.add_child(back)
	var gear := Kit.button("Gear", go.gear, 17, "chest")
	gear.name = "Gear"
	foot.add_child(gear)
	if not open.is_empty():
		var all := Kit.primary("Take all", func() -> void:
			for e: Dictionary in found:
				take.call(e)
			on_change.call()
			again.call(), 24)
		all.name = "TakeAll"
		all.custom_minimum_size = Vector2(230, 58)
		all.disabled = not save.has_room()
		foot.add_child(all)
	var run := Kit.button("Run it again", go.again, 17, "reset")
	run.name = "Again"
	foot.add_child(run)
	if go.has("next"):
		var next := Kit.button("On to level %d" % (level + 1), go.next, 17, "right") if not open.is_empty() else Kit.primary("On to level %d" % (level + 1), go.next, 24)
		next.name = "Next"
		if open.is_empty():
			next.custom_minimum_size = Vector2(230, 58)
		foot.add_child(next)
	for b: Control in foot.get_children():
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	col.add_child(foot)
	if opening:
		# until the lid is up there is only the chest; a press or a key hurries it along
		for part: Control in [room, row, word, foot]:
			part.modulate.a = 0.0
		show.opened.connect(func() -> void: _reveal([room, word, foot], row))
	return root


# The finds rise out of the chest one after another, and the rest of the screen comes with them.
static func _reveal(rest: Array, row: Control) -> void:
	if not row.is_inside_tree():
		return
	var t := row.create_tween().set_parallel()
	row.modulate.a = 1.0
	for i in row.get_child_count():
		var card := row.get_child(i) as Control
		card.pivot_offset = Vector2(card.size.x / 2, 0)
		card.modulate.a = 0.0
		card.scale = Vector2(0.35, 0.35)
		t.tween_property(card, "modulate:a", 1.0, 0.25).set_delay(i * 0.24)
		t.tween_property(card, "scale", Vector2.ONE, 0.5).set_delay(i * 0.24).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for part: Control in rest:
		t.tween_property(part, "modulate:a", 1.0, 0.35).set_delay(row.get_child_count() * 0.24)


# One find on its card.
static func _find(entry: Dictionary, save: SaveData, i: int, on_take: Callable, on_sell: Callable) -> Control:
	var item: Dictionary = entry.item
	var col := Kit.vbox(8)
	var pic := Picture.of_item(item, 112)
	pic.corner = ""
	col.add_child(pic)
	var named := Kit.title(item.name, 23, Items.color(item))
	named.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	named.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	named.custom_minimum_size.x = 270
	col.add_child(named)
	var kind := Kit.label(Items.kind_words(item), 15, Kit.GREY)
	kind.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(kind)
	var does := Kit.para(Items.describe(item), 16, Kit.BONE, 270.0)
	does.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(does)
	var fill := Kit.gap(false)
	fill.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(fill)
	if item.slot != "trinket":
		var mine := Items.of_slot(save.items.filter(func(o: Dictionary) -> bool: return o.id != item.id or entry.state != "taken"), item.slot)
		var better: bool = mine.is_empty() or Items.bonus(item) > Items.bonus(mine[0])
		var stands := Kit.hbox(6)
		stands.alignment = BoxContainer.ALIGNMENT_CENTER
		stands.add_child(Kit.sign_of("up" if better else "down", 16, Kit.GREEN if better else Kit.GREY))
		stands.add_child(Kit.label("Your first" if mine.is_empty() else "Better than your best (%d)" % mine[0].ilvl if better else "Your best is item level %d" % mine[0].ilvl, 15, Kit.GREEN if better else Kit.GREY))
		col.add_child(stands)
	var buttons := Kit.hbox(8)
	buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	if entry.state == "taken":
		buttons.add_child(Kit.sign_of("check", 20, Kit.GREEN))
		buttons.add_child(Kit.label("Taken", 18, Kit.GREEN, true))
	elif entry.state == "sold":
		buttons.add_child(Kit.sign_of("coin", 20, Kit.GOLD))
		buttons.add_child(Kit.label("Sold for %d" % Items.price(item), 18, Kit.GOLD, true))
	else:
		var yes := Kit.button("Take", on_take, 17, "check")
		yes.name = "Take%d" % i
		yes.disabled = not save.has_room()
		buttons.add_child(yes)
		if item.rarity != Items.LEGENDARY:
			var no := Kit.button("Sell for %d" % Items.price(item), on_sell, 17)
			no.name = "Sell%d" % i
			buttons.add_child(no)
	buttons.custom_minimum_size.y = 40
	col.add_child(buttons)
	var card := Kit.framed("Card", col)
	card.name = "Item%d" % i
	card.custom_minimum_size = Vector2(310, 350)
	if entry.state != "":
		card.modulate = Color(0.72, 0.74, 0.76)
	return card
