extends GutTest

# Tollhaven's look: the harbour town that town_layout.gd describes. It must have every piece it
# names, and it must change nothing about where anyone can walk, stand or see.

var def: LevelDef
var level: LevelBuilder


func before_all():
	def = Levels.tollhaven()


func _build(dressed: bool) -> LevelBuilder:
	var stage := Node3D.new()
	add_child_autofree(stage)
	var l := LevelBuilder.new()
	l.dressed = dressed
	stage.add_child(l)
	l.build(def)
	return l


func _solids(l: LevelBuilder) -> Array:
	var out := []
	for body: StaticBody3D in l.find_children("*", "StaticBody3D", true, false):
		for shape: CollisionShape3D in body.find_children("*", "CollisionShape3D", true, false):
			var size: Vector3 = shape.shape.size if shape.shape is BoxShape3D else Vector3(shape.shape.radius, shape.shape.height, 0) if shape.shape is CylinderShape3D else Vector3.ZERO
			out.append([body.position.snappedf(0.001), size.snappedf(0.001)])
	return out


func test_every_piece_the_layout_names_exists():
	var wanted := {}
	for key: String in TownLayout.STYLES:
		var s: Dictionary = TownLayout.STYLES[key]
		for part: String in ["wall", "low", "quay"]:
			for name: String in s.get(part, []):
				wanted[name] = key
		if s.has("pier"):
			wanted[s.pier] = key
		for run: Array in s.get("fronts", {}).values():
			for name: String in run:
				if name != "-":
					wanted[name] = key
		if s.has("floor"):
			assert_has(TownLayout.FLOORS, s.floor, key + " has a floor")
	for key: String in TownLayout.FURNITURE:
		for item: Array in TownLayout.FURNITURE[key]:
			wanted[item[0]] = key
	for item: Array in TownLayout.SEA:
		wanted[item[1]] = item[0]
	for item: Array in TownLayout.DROWNED:
		wanted[item[0]] = "the sea"
	for p: Array in TownLayout.PILLARS:
		wanted[p[0]] = "a pillar"
	for name: String in ["lamp_wall", "mole_gate", "mole_gate_open"]:
		wanted[name] = "doors"
	for table: Dictionary in [TownLayout.LIGHTS, TownLayout.HEIGHTS, TownMotes.FROM]:
		for name: String in table:
			wanted[name] = "a table"
	for name: String in wanted:
		assert_not_null(TownKit.piece(name), "%s, for %s" % [name, wanted[name]])
	for f: Dictionary in TownLayout.FLOORS.values():
		assert_true(TownKit.layer(f.a) >= 0 and TownKit.layer(f.b) >= 0, "its surfaces are painted")


func test_every_room_and_pillar_has_a_look():
	for r: Array in Levels.TOLL_ROOMS:
		assert_has(TownLayout.STYLES, r[0])
		assert_has(TownLayout.FURNITURE, r[0])
	assert_eq(TownLayout.PILLARS.size(), def.pillars.size())


func test_the_town_blocks_nothing():
	var town := _build(true)
	var plain := _build(false)
	assert_not_null(town.town)
	assert_null(plain.town)
	var a := _solids(town)
	var b := _solids(plain)
	assert_gt(a.size(), 50)
	assert_eq(a, b, "the same things are solid, dressed or not")


# Units keep half a metre from the walls, so nothing against a wall may come further out than it
# can be brushed past, and what lies on the open floor must be flat.
func test_what_stands_on_the_floor_is_flat_or_against_a_wall():
	for key: String in TownLayout.FURNITURE:
		for item: Array in TownLayout.FURNITURE[key]:
			var box := TownKit.piece(item[0]).get_aabb()
			if item[1] == "F":
				assert_lt(box.end.y, 0.2, "%s in %s lies flat" % [item[0], key])
			elif item.size() < 5 or not item[4].has("turn"):
				var off: float = (item[4] if item.size() > 4 else {}).get("off", TownLayout.REACH.get(item[0], 0.32))
				assert_lt(off + minf(box.end.z, 3.0), 1.25, "%s in %s keeps to its wall" % [item[0], key])


func test_a_sanctuary_lamp_is_lit_when_it_is_told():
	var town := _build(true).town
	assert_eq(town._boss_lamps.size(), def.lamps.size())
	var before := town.lamps().size()
	assert_false(town._boss_lamps[0].glow.visible)
	town.set_lamp(0, true)
	assert_true(town._boss_lamps[0].glow.visible)
	assert_eq(town.lamps().size(), before + 1)
	town.set_lamp(0, true)
	assert_eq(town.lamps().size(), before + 1, "once is enough")


func test_the_light_changes_from_quarter_to_quarter():
	var town := _build(true).town
	for i in def.rooms.size():
		var mood := town.weather.blend(Vector3(def.rooms[i].rect.get_center().x, 0, def.rooms[i].rect.get_center().y))
		var own: Color = TownWeather.MOODS[def.rooms[i].zone].moon
		assert_almost_eq((mood.moon as Color).r, own.r, 0.06, str(i))
