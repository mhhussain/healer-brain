class_name Run
extends Node3D

# The run controller: it builds the level, puts the party and the packs in it, owns the rules,
# tells them where every unit stands, ticks them 60 times a second, and turns what happens into
# things you can see.
# What to run (the party, your place in it, the level, the place) is set on the class before
# the scene is made; the app's screens do that, and so do the tests and the tools.

## The run is over: every boss is at rest and the count is met.
signal finished
## The player asked for the menu.
signal pause_requested

## The party (tank, healer, two damage dealers), which of them you play, and the level.
static var party: Array[String] = ["warden", "mender", "duelist", "ranger"]
static var player_slot := 3
static var chosen_level := 1
## Where the run is: a dungeon's id, or "sandbox".
static var place := "abbey"
## The AI plays your hero too: for the balance runner and for watching.
static var autoplay := false
## The seed for the run's dice; 0 picks one at random.
static var rng_seed := 0
## Where the key and mouse bindings are read from: the player's save, or the usual keys.
static var keys: SaveData = SaveData.new()
## What each of the four wears: {"weapon": item, "armour": item, "trinket": item} for each
## (see rules/items.gd), or empty for nothing. It cannot be changed once the run has begun.
static var gear: Array = []
## The plan for the run, or null for the place's own safe one. It is copied: the run's plan
## can be changed from the map without touching this.
static var route: Route

## In the sandbox hall, start over when it is cleared instead of finishing the run.
@export var endless := true
## Sandbox: seconds after the last pack is cleared before the hall starts over.
@export var respawn_after := 6.0
## Sandbox: the share of damage you take. 1 is the real game.
@export_range(0.05, 1.0) var sandbox_damage_taken := 1.0
@export var hud: Hud
@export var overlay: WorldOverlay
@export var camera: ChaseCamera

## How far off a click finds a figure, in metres.
const REACH_OF_CLICK := 60.0

var combat: Combat
var player: Unit
## What the party says, and the voice that says it.
var story: Story
var voice: Voice
## The sound effects of the run.
var sound: Sound
var sandbox := false
## The party frame under the mouse: that hero's id, or 0.
var hover_frame_id := 0

var _told := false
# rings on the floor for the next pull: where the tank holds it, and where you stand
var _tank_mark: MeshInstance3D
var _own_mark: MeshInstance3D

var _units := {}  # combatant id -> Unit
var _warm_mats: Array[StandardMaterial3D] = []

# loaded when first needed: the scene's own script refers back to this one
const UNIT := "res://scenes/unit.tscn"

@onready var level: LevelBuilder = $Level
@onready var ring: MeshInstance3D = $TargetRing


## Puts that hero in the party in the place of its role, and makes it yours.
static func choose(hero_id: String) -> void:
	var role := Heroes.by_id(hero_id).role
	if role == "tank":
		player_slot = 0
	elif role == "healer":
		player_slot = 1
	else:
		player_slot = 2
		if party[3] == hero_id:
			party[3] = party[2]
	party[player_slot] = hero_id


func _ready() -> void:
	# after the units have moved, so the rules see where they are now
	process_physics_priority = 1
	ring.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	sandbox = place == "sandbox"
	var def := Levels.by_name(place)
	level.build(def)

	combat = Combat.new(chosen_level, rng_seed if rng_seed != 0 else randi())
	combat.endless = sandbox and endless
	combat.autoplay = autoplay
	combat.los = level.sees
	combat.can_stand = level.can_stand
	combat.clear_walk = level.clear_walk
	combat.blocker = level.pillar_between
	for p in def.pillars:
		combat.pillars.append({"pos": p.pos, "r": p.r, "alive": true})
	combat.event.connect(_on_event)
	story = Story.new(combat)
	voice = Voice.new()
	voice.name = "Voice"
	add_child(voice)
	story.said.connect(voice.say)
	voice.started.connect(_on_line_started)
	sound = Sound.new()
	sound.name = "Sound"
	add_child(sound)
	sound.follow(self)

	for i in party.size():
		var c := combat.add_hero(Heroes.by_id(party[i]), i == player_slot)
		c.pos = def.start + Vector3(-i * 1.6, 0, 1.2 if i % 2 else -1.2)
		if i < gear.size():
			combat.wear(c, gear[i])
		var u := _spawn(c, PI / -2.0)
		if c.is_player:
			player = u
	combat.enter(def, route.copy() if route and route.level == def.id else null)
	for e in combat.enemies:
		_spawn(e, PI / 2.0)
	_tank_mark = _spot_mark(combat.tank().hero.color)
	_own_mark = _spot_mark(Kit.GOLD)
	if camera and player:
		camera.blocks = level.sight
		camera.steered = not autoplay
		camera.follow(player, _way_on())
	if hud:
		hud.alert("%s, level %d" % [def.name, chosen_level])
		hud.ability_clicked.connect(func(idx: int) -> void: combat.press(idx))
		hud.gear_clicked.connect(func(slot: int) -> void: combat.press_gear(slot))
		hud.frame_clicked.connect(_on_frame_clicked)


# A line is being said: its words go in a bubble over whoever says it.
func _on_line_started(line: Dictionary, seconds: float) -> void:
	var speaker := unit_of(line.get("unit_id", 0))
	if overlay and speaker:
		overlay.say(speaker, line.text, seconds)


func _on_frame_clicked(hero_id: int, event: InputEventMouseButton) -> void:
	var input := player.get_node_or_null("PlayerInput") as PlayerInput
	if input:
		input.click_frame(hero_id, event)


# Makes the figure for a combatant, with the player's keys or the AI's legs to drive it.
func _spawn(c: Combatant, facing: float) -> Unit:
	var u: Unit = load(UNIT).instantiate()
	u.team = c.team
	u.is_player = c.is_player
	u.facing = facing
	u.name = c.name.replace(" ", "")
	add_child(u, true)
	u.c = c
	u.run = self
	_units[c.id] = u
	u.setup()
	var driver: Node = PlayerInput.new() if c.is_player and not autoplay else Walker.new()
	driver.name = "PlayerInput" if driver is PlayerInput else "Walker"
	u.add_child(driver)
	u.place(c.pos)
	return u


## Stands one of every figure and room piece that can appear in this run in front of the
## camera, moving, and returns them to be freed a few frames later. The first time a kind of
## thing is drawn the engine builds its shader, which stalls the game for a moment: the app
## does this behind its loading card so that the stall is not in the first fight.
func warm_up(cast: Array[String]) -> Array[Node]:
	var made: Array[Node] = []
	var at := player.global_position if player else Vector3.ZERO
	for id in cast:
		var figure := Figures.make(id)
		if figure == null:
			# one with no figure, such as a net, is drawn as the plain capsule: that is a kind
			# of thing too, and nothing else in a run is drawn with it
			var plain: Node = load(UNIT).instantiate()
			for part in plain.find_children("*", "MeshInstance3D", true, false):
				var copy: MeshInstance3D = part.duplicate()
				add_child(copy)
				copy.global_position = at
				made.append(copy)
			plain.free()
			continue
		# kept until the run ends: a material freed in the same breath as the figure wearing it
		# makes the engine complain
		_warm_mats.append_array(Figures.own_materials(figure))
		# its clip plays although the run is held still
		figure.process_mode = Node.PROCESS_MODE_ALWAYS
		add_child(figure)
		figure.global_position = at
		var clips := figure.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if clips and clips.has_animation("idle"):
			clips.play("idle")
		made.append(figure)
	made.append_array(level.warm_up(at))
	return made


func unit_of(id: int) -> Unit:
	return _units.get(id)


func all_units() -> Array:
	return _units.values()


func _physics_process(delta: float) -> void:
	for u: Unit in _units.values():
		var c := u.c
		c.pos = u.global_position
		c.facing = u.forward()
		c.moved = u.velocity.length_squared() > 0.01
		if c.moved:
			c.move_dir = u.velocity.normalized()
			c.last_move_t = combat.time
	if sandbox and player and player.c.alive and sandbox_damage_taken < 1.0 and not combat.has_aura(player.c, "sandbox"):
		combat.add_aura(player.c, {"id": "sandbox", "name": "Sandbox", "dur": 99999.0, "src_id": player.c.id, "taken": sandbox_damage_taken})
	combat.tick(delta)
	story.frame(delta)
	if combat.finished and not _told:
		_told = true
		finished.emit()
	if combat.endless and combat.packs.all(func(p: Pack) -> bool: return p.cleared and combat.time - p.cleared_at >= respawn_after):
		_start_over()


# Sandbox: with every pack cleared, the packs stand back up and the party is put back at the start.
func _start_over() -> void:
	for p in combat.packs:
		combat.reset_pack(p)
	for h in combat.heroes:
		h.pos = level.def.start + Vector3(-h.slot * 1.6, 0, 1.2 if h.slot % 2 else -1.2)
		h.has_goal = false
		h.target_id = 0
		unit_of(h.id).place(h.pos)
	if camera and player:
		camera.follow(player, _way_on())


# The way your hero looks when put down somewhere: towards the first corner on the way to the
# next pull, or failing that the way the party faces.
func _way_on() -> float:
	var next := combat.next_pull()
	if next.is_empty() or next.packs.is_empty():
		return PI / -2.0
	var here := player.c.pos
	var to: Vector3 = next.packs[0].units[0].pos
	for corner in level.path(here, to):
		if Combat.flat(here, corner) > 4.0:
			to = corner
			break
	return atan2(here.x - to.x, here.z - to.z)


func _process(_delta: float) -> void:
	if player == null:
		return
	var t := unit_of(player.c.target_id)
	ring.visible = t != null and t.c.alive
	if ring.visible:
		ring.global_position = t.get_global_transform_interpolated().origin + Vector3(0, 0.05, 0)
		ring.scale = Vector3.ONE * (t.c.radius / 0.6)
	# ally abilities go to the ally under the mouse: a party frame, or the figure itself
	var cam := get_viewport().get_camera_3d()
	if cam:
		# with the mouse away turning the camera, it is over nobody
		var figure := unit_under(cam, get_viewport().get_mouse_position(), "hero") if camera == null or not camera.holds_mouse() else null
		combat.hover_ally_id = hover_frame_id if hover_frame_id > 0 else figure.c.id if figure else 0
	level.hero_stands(player.get_global_transform_interpolated().origin + Vector3(0, 1.0, 0))
	_show_spots()


## The pull whose plan is shown during the run: the one being fought, or the one that comes
## next. Empty if the markers are turned off.
func marked_pull() -> Dictionary:
	if not keys.markers:
		return {}
	return combat.fight if combat.in_combat else combat.next_pull()


## Where the plan has the tank hold that pull, or null; and where it has you stand, unless you
## are the tank.
func tank_spot():
	return Combat.spot_in(marked_pull(), combat.tank())


func own_spot():
	return Combat.spot_in(marked_pull(), player.c) if player.c != combat.tank() else null


func _show_spots() -> void:
	for pair: Array in [[_tank_mark, tank_spot()], [_own_mark, own_spot()]]:
		var mark: MeshInstance3D = pair[0]
		mark.visible = pair[1] != null
		if mark.visible:
			mark.global_position = Vector3(pair[1].x, 0.05, pair[1].z)


# A ring on the floor, hidden until there is a spot to mark. It is made of the same stuff as
# the rings under the heroes, so the engine has its shader from the start.
func _spot_mark(color: Color) -> MeshInstance3D:
	var torus := TorusMesh.new()
	torus.inner_radius = 0.85
	torus.outer_radius = 1.0
	torus.rings = 40
	torus.ring_segments = 4
	var mark := _effect(torus, Color(color, 0.9))
	mark.visible = false
	return mark


## The living unit of that team whose figure is under that point of the screen, or null.
func unit_under(cam: Camera3D, screen: Vector2, team: String) -> Unit:
	var from := cam.project_ray_origin(screen)
	var to := from + cam.project_ray_normal(screen) * 500.0
	var best: Unit = null
	var best_d := INF
	var eye := cam.global_position
	for u: Unit in _units.values():
		if u.c.team != team or not u.c.alive:
			continue
		var foot := u.global_position
		var away := eye.distance_to(foot)
		if away > REACH_OF_CLICK:
			continue
		var pts := Geometry3D.get_closest_points_between_segments(from, to, foot, foot + Vector3(0, u.height, 0))
		var d := pts[0].distance_to(pts[1])
		# a little generous, so a near miss still counts, and more so far off, where all is small.
		# Of two under the pointer the one in front is meant.
		if d <= u.c.radius * 1.4 + 0.25 + away * 0.012:
			d = maxf(d - u.c.radius, 0.0) + away * 0.05
		else:
			continue
		if d < best_d:
			best_d = d
			best = u
	return best


func _on_event(e: Dictionary) -> void:
	match e.k:
		"hit":
			var tgt := unit_of(e.id)
			var src := unit_of(e.src)
			tgt.flash()
			if src and src != tgt:
				src.swing()
			# a heavy hit on a hero jolts the screen, more so when it is on you
			if camera and tgt.c.hero and e.amt >= tgt.c.max_hp * 0.12:
				camera.shake(0.16 if tgt.is_player else 0.05)
			if overlay:
				if tgt.c.team == "enemy":
					if e.amt > 0.0:
						overlay.float_text(tgt, str(int(e.amt)), Kit.GOLD if src and src.is_player else Kit.BONE)
				else:
					overlay.float_text(tgt, "-%d" % e.amt if e.amt > 0.0 else "absorbed", Kit.RED)
		"ability":
			unit_of(e.id).swing()
		"heal":
			if overlay:
				overlay.float_text(unit_of(e.id), "+%d" % e.amt, Kit.GREEN)
		"text":
			if overlay:
				overlay.float_at(e.at + Vector3(0, 2.6, 0), e.s, e.color)
		"alert":
			if hud:
				hud.alert(e.s)
		"beam":
			_beam(unit_of(e.src), unit_of(e.id), e.color)
		"ring":
			_ring(e.at, e.r, e.color)
		"boom":
			# a lane is no ring: its patch on the floor says where it struck
			if e.get("kind", "circle") != "lane":
				_ring(e.at, e.r, Color("ef5d4a"))
		"yank":
			# dragged: the figure is put where the rules have put it
			unit_of(e.id).place(combat.unit(e.id).pos)
		"gate":
			level.open_gate(e.id)
		"dash":
			unit_of(e.id).dash(e.dir, e.dist)
		"spawn":
			_spawn(combat.unit(e.id), PI / 2.0)
		"despawn":
			var u := unit_of(e.id)
			if u:
				_units.erase(e.id)
				u.queue_free()
		"wipe":
			# driven back: everyone is where the rules have put them
			for u: Unit in _units.values():
				u.place(u.c.pos)
			if camera and player:
				camera.follow(player, _way_on())
		"reset":
			for c in combat.packs[e.id].units:
				unit_of(c.id).place(c.pos)
		"clear":
			# a boss is down: the party hops for joy, one after another
			if combat.packs[e.id].boss:
				for h in combat.heroes:
					if h.alive and (not h.is_player or autoplay):
						get_tree().create_timer(0.3 + h.slot * 0.15).timeout.connect(unit_of(h.id).jump)
		"pillar":
			level.destroy_pillar(e.id)
		"pillars_up":
			level.restore_pillars()


# A streak from one unit to another: a thrown harpoon, a bolt, a heal.
func _beam(src: Unit, tgt: Unit, color: Color) -> void:
	if src == null or tgt == null:
		return
	var a := src.global_position + Vector3(0, src.height * 0.7, 0)
	var b := tgt.global_position + Vector3(0, tgt.height * 0.6, 0)
	if Combat.flat(a, b) < 0.1:
		return
	var box := BoxMesh.new()
	box.size = Vector3(0.07, 0.07, 1.0)
	var streak := _effect(box, color)
	streak.global_position = (a + b) / 2.0
	streak.look_at(b)
	streak.scale.z = a.distance_to(b)
	var tween := create_tween()
	tween.tween_property(streak.material_override, "albedo_color:a", 0.0, 0.2)
	tween.tween_callback(streak.queue_free)


# A ring that spreads across the floor: an attack that hits everything round a spot.
func _ring(at: Vector3, r: float, color: Color) -> void:
	var torus := TorusMesh.new()
	torus.inner_radius = 0.93
	torus.outer_radius = 1.0
	torus.rings = 48
	torus.ring_segments = 4
	var hoop := _effect(torus, color)
	hoop.global_position = Vector3(at.x, 0.06, at.z)
	hoop.scale = Vector3(r * 0.35, 1, r * 0.35)
	var tween := create_tween().set_parallel()
	tween.tween_property(hoop, "scale", Vector3(r, 1, r), 0.3).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(hoop.material_override, "albedo_color:a", 0.0, 0.3)
	tween.chain().tween_callback(hoop.queue_free)


# Every effect uses these same material settings, so the engine builds their shader once. See
# zone_view.gd for what happens otherwise.
func _effect(mesh: Mesh, color: Color) -> MeshInstance3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = color
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = mat
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(node)
	return node
