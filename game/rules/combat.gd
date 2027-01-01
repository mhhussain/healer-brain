class_name Combat
extends RefCounted

# The rules of a run: abilities, casts, cooldowns, auras, damage, threat, enemy abilities,
# telegraphed zones and who is in a fight. It knows nothing about the scene. The scene tells each
# Combatant where it stands, calls tick() 60 times a second, walks units to their goals and
# reacts to the events emitted here. Ported from src/sim/world.ts and src/sim/enemyAI.ts of the TypeScript game.

## Something happened: {"k": kind, ...}. Kinds:
## hit, heal, death, ability, interrupt, dispel, engage, clear, wipe, revive, gear (rules);
## text, beam, ring, alert (things to show); spawn, despawn, dash, yank, pillar, pillars_up,
## gate (things the scene must do).
signal event(e: Dictionary)

## How near a hero must come for an enemy to notice, in metres.
const AGGRO := 11.0
## A press this long before an ability is ready still goes off, the moment it can.
const QUEUE_WINDOW := 0.5
const TAB_RANGE := 45.0
## Half the angle that counts as in front of the player, in radians: about what the screen shows.
const TAB_VIEW := 0.75
const DEATH_PENALTY := 5.0
## An AI tank gathering the packs of a pull is given this long before the party stops holding
## its damage for it, in seconds.
const GATHER_LIMIT := 15.0
## How fast a patrol walks, in metres a second.
const PATROL_SPEED := 2.6
## A hit from within this angle of the way an enemy faces is a hit from the front, in radians.
const FRONT := 1.35

var level := 1
## Enemy health and damage are multiplied by this: 8% a level, compounding.
var scale := 1.0
var time := 0.0
## How long the run has to be timed, in seconds: the place's own.
var time_limit := 14 * 60.0
## Seconds since the first pull.
var elapsed := 0.0
var deaths := 0
var started := false
var finished := false
var in_combat := false
## A sandbox never finishes, however many packs are cleared.
var endless := false
## The AI plays the heroes that are not the player's. Tests of the rules alone turn it off.
var ai_plays := true
## The AI plays the player's hero too.
var autoplay := false

var heroes: Array[Combatant] = []
var enemies: Array[Combatant] = []
var packs: Array[Pack] = []
var zones: Array[Zone] = []
## The place the run is in, for questions about its rooms. Without one, as in tests of the rules
## alone, everywhere is one room.
var place: LevelDef
## The count the run must reach; 0 asks for all there is. See count().
var count_needed := 0
## Where a beaten party starts again: {"name": String, "pos": Vector3, "pack": int, "lit": bool,
## "lit_at": float}. "pack" is the boss pack whose fall lights it, or -1.
var lamps: Array[Dictionary] = []
## The plan for the run: which packs are pulled together and in what order. Without one the
## party takes the nearest pack each time. It may be changed between fights.
var route: Route
## The pull being fought, as next_pull() gave it when the fight began, with "began": when.
## Empty out of a fight. A fight that began with a pack the plan did not expect is a pull of
## that pack alone.
var fight := {}
var player: Combatant
## The legendary the party wears ("" for none): one to a party, and what it does is for all.
var legend := ""
## The Undertow: what the whole party's damage and healing is multiplied by in this fight.
var undertow := 1.0
## The ally under the mouse, if any: ally abilities go there.
var hover_ally_id := 0

## Whether one spot can see another: func(a: Vector3, b: Vector3) -> bool. The scene supplies a
## ray cast against the walls; on its own, everything can see everything.
var los := func(_a: Vector3, _b: Vector3) -> bool: return true
## Which pillar stands between two spots, or -1: func(a: Vector3, b: Vector3) -> int.
var blocker := func(_a: Vector3, _b: Vector3) -> int: return -1
## Whether a unit could stand on a spot: func(p: Vector3) -> bool.
var can_stand := func(_p: Vector3) -> bool: return true
## Whether a unit could walk straight from one spot to another: func(a: Vector3, b: Vector3) -> bool.
var clear_walk := func(_a: Vector3, _b: Vector3) -> bool: return true
## Columns the party can hide behind: {"pos": Vector3, "r": float, "alive": bool}. Its place in
## the list is the id that `blocker` answers with.
var pillars: Array[Dictionary] = []

## Why the player's last press did nothing, for the interface to show, and how long ago.
var error := ""
var error_t := 0.0

var _units := {}
var _paths: Paths
var _avoid_t := -9.0
# the nearest pack left once the plan has run out, and what it was found for: the tick, where
# the tank stood and how many packs were cleared
var _nearest: Pack
var _nearest_for := []
var _queued := {}
var _next_id := 1
var _rng := RandomNumberGenerator.new()
# Tidecaller's Mantle: whether it has stood someone up this fight, and who is about to stand
# and when: {"id", "at"}
var _risen := false
var _rising := {}


func _init(run_level := 1, rng_seed := 1) -> void:
	level = run_level
	scale = pow(1.08, level - 1)
	_rng.seed = rng_seed


# ---------- who is in the run

func add_hero(def: HeroDef, is_player := false) -> Combatant:
	var u := _make("hero", def.name)
	u.hero = def
	u.is_player = is_player
	u.slot = heroes.size()
	u.max_hp = def.hp
	u.hp = def.hp
	u.res_max = def.res_max
	u.res = def.res_start
	u.ai = AIState.new()
	u.ai.reaction = 0.3 + rng() * 0.3
	heroes.append(u)
	if is_player:
		player = u
	return u


## Dresses a hero before the run begins: {"weapon": item, "armour": item, "trinket": item},
## any of them empty or missing (see rules/items.gd). A weapon raises damage and healing,
## armour raises health, and a trinket does what it does. An epic's ability, a whole set's
## bonus and a legendary come with them; the first legendary put on is the party's.
func wear(u: Combatant, gear: Dictionary) -> void:
	u.gear = gear
	u.power = 1.0 + Items.bonus(gear.get("weapon", {}))
	u.max_hp = roundf(u.hero.hp * (1.0 + Items.bonus(gear.get("armour", {}))))
	u.hp = u.max_hp
	u.trinket = gear.get("trinket", {})
	u.trinket_cd = 0.0
	u.trinket_n = 0
	u.weapon_does = Items.ability(gear.get("weapon", {}))
	u.armour_does = Items.ability(gear.get("armour", {}))
	u.weapon_cd = 0.0
	u.armour_cd = 0.0
	u.set_on = Items.set_of(gear)
	u.set_n = 0
	for slot in Items.SLOTS:
		if legend == "":
			legend = Items.legend(gear.get(slot, {}))


func add_pack(name := "", boss := false) -> Pack:
	var p := Pack.new()
	p.id = packs.size()
	p.name = name
	p.boss = boss
	packs.append(p)
	return p


## A sanctuary lamp. It burns from the start unless a boss pack must fall to light it.
func add_lamp(name: String, at: Vector3, pack_id := -1) -> void:
	lamps.append({"name": name, "pos": at, "pack": pack_id, "lit": pack_id < 0, "lit_at": -1.0})


## Puts the run in a place: its packs at their posts, its lamps and the count it asks for, to
## be run by that plan or else the place's own. Add the heroes first, so that they have the
## first ids.
func enter(def: LevelDef, plan: Route = null) -> void:
	place = def
	count_needed = def.count_needed
	time_limit = def.time_limit
	route = plan if plan else Route.default_for(def)
	for d in def.packs:
		var pack := add_pack(d.name, d.boss)
		pack.lamp = d.lamp
		pack.room = d.get("room", -1)
		pack.pull_from = d.pull_from
		pack.stand = d.stand
		pack.at = d.center
		pack.path.assign(d.get("path", []))
		var posts := LevelDef.posts(d)
		for i in d.enemies.size():
			spawn_enemy(d.enemies[i], posts[i], pack.id).post = posts[i] - d.center
	for l in def.lamps:
		add_lamp(l.name, l.pos, l.pack)
	if lamps.is_empty():
		add_lamp("", def.start)


func spawn_enemy(def_id: String, at: Vector3, pack_id: int, summoned := false) -> Combatant:
	var def := Enemies.by_id(def_id)
	var pack := packs[pack_id]
	var u := _make("enemy", def.name)
	u.enemy = def
	u.radius = def.radius
	u.max_hp = roundf(def.hp * scale)
	u.hp = u.max_hp
	u.pos = at
	u.home = at
	u.pack_id = pack_id
	u.summoned = summoned
	u.slot_angle = pack.units.size() * 2.4
	pack.units.append(u)
	enemies.append(u)
	if summoned:
		if pack.engaged:
			_wake(u)
		event.emit({"k": "spawn", "id": u.id})
	return u


func _make(team: String, name: String) -> Combatant:
	var u := Combatant.new()
	u.id = _next_id
	_next_id += 1
	u.team = team
	u.name = name
	_units[u.id] = u
	return u


func unit(id: int) -> Combatant:
	return _units.get(id)


func alive_heroes() -> Array[Combatant]:
	return heroes.filter(func(h: Combatant) -> bool: return h.alive)


func engaged_enemies() -> Array[Combatant]:
	return enemies.filter(func(e: Combatant) -> bool: return e.alive and e.engaged)


func enemies_near(p: Vector3, r: float) -> Array[Combatant]:
	return enemies.filter(func(e: Combatant) -> bool:
		return e.alive and flat(e.pos, p) <= r + e.radius * 0.5)


func rng() -> float:
	return _rng.randf()


func random_hero() -> Combatant:
	var a := alive_heroes()
	return a[_rng.randi() % a.size()] if not a.is_empty() else null


func random_heroes(n: int) -> Array[Combatant]:
	var a := alive_heroes()
	for i in range(a.size() - 1, 0, -1):
		var j := _rng.randi() % (i + 1)
		var keep := a[i]
		a[i] = a[j]
		a[j] = keep
	return a.slice(0, n)


## The pull the party makes next: {"index": its place in the route, "packs": those of its packs
## that still stand, in the order they are to be woken, "spots": {place in the party: Vector3},
## "go": whether the tank goes without waiting for the party}. Everything that asks "what
## next" asks here. It is the first pull of the route with a pack still standing, so a pull
## that beat the party is made again and packs already dead are passed over. Once the plan has
## run out it is the nearest pack that still stands, with "index" -1, or the nearest boss once
## the count is met. Empty when nothing is left. A pack behind a gate that is still shut is
## passed over until the gate opens.
func next_pull() -> Dictionary:
	if route:
		for i in route.pulls.size():
			var p: Dictionary = route.pulls[i]
			var left: Array[Pack] = []
			for id: int in p.packs:
				if id < packs.size() and not packs[id].cleared and not locked(packs[id]):
					left.append(packs[id])
			if not left.is_empty():
				return {"index": i, "packs": left, "spots": p.spots, "go": p.go}
	# asked many times a tick, and a long walk to measure in a big place
	var asked := [time, tank().pos if tank() else Vector3.ZERO, packs.filter(func(p: Pack) -> bool: return p.cleared).size()]
	if asked != _nearest_for:
		_nearest_for = asked
		_nearest = _nearest_left()
	var one: Array[Pack] = [_nearest]
	return {"index": -1, "packs": one, "spots": {}, "go": false} if _nearest else {}


func _nearest_left() -> Pack:
	var met := count() >= count_goal()
	var from := tank().pos if tank() else Vector3.ZERO
	var best: Pack = null
	var best_d := INF
	for p in packs:
		if p.cleared or p.units.is_empty() or (met and not p.boss) or locked(p):
			continue
		var d := place.walk_length(from, p.units[0].home) if place else flat(from, p.units[0].home)
		if d < best_d:
			best_d = d
			best = p
	return best


## Whether a pack cannot be reached yet: it is behind a gate that is still shut.
func locked(p: Pack) -> bool:
	return place != null and place.locked(p.room)


## Whether every pack of the pull being fought has been woken.
func gathered() -> bool:
	for p: Pack in fight.get("packs", []):
		if not p.engaged and not p.cleared:
			return false
	return true


## Where that hero is planned to stand for a pull, or null: the pull's spot for its place in
## the party.
static func spot_in(pull: Dictionary, h: Combatant):
	return pull.get("spots", {}).get(h.slot)


## Whether a spot is in the room someone at `of` stands in, clear of its doorways by that many
## metres. See LevelDef.same_room.
func same_room(of: Vector3, p: Vector3, clear := 0.0) -> bool:
	return place == null or place.same_room(of, p, clear)


## The count earned so far: what the dead are worth. Things a boss called up are worth nothing,
## and a pack that drives the party back stands up again and takes its count with it.
func count() -> int:
	var n := 0
	for e in enemies:
		if not e.alive and not e.summoned:
			n += e.enemy.count
	return n


## The count the run must reach: what the place asks for, or all it holds if it does not say.
func count_goal() -> int:
	if count_needed > 0:
		return count_needed
	var n := 0
	for e in enemies:
		if not e.summoned:
			n += e.enemy.count
	return n


## Whether the run is done: every boss is at rest and the count is met.
func complete() -> bool:
	return packs.all(func(p: Pack) -> bool: return p.cleared or not p.boss) and count() >= count_goal()


## The lamp a beaten party starts again from: the one lit last. Empty if the run has none.
func last_lamp() -> Dictionary:
	var best := {}
	for l in lamps:
		if l.lit and (best.is_empty() or l.lit_at > best.lit_at):
			best = l
	return best


func total_time() -> float:
	return elapsed + deaths * DEATH_PENALTY


func timed() -> bool:
	return finished and total_time() <= time_limit


## The tank: the first hero whose role says so, or the first hero.
func tank() -> Combatant:
	for h in heroes:
		if h.hero.role == "tank":
			return h
	return heroes[0] if not heroes.is_empty() else null


## Distance along the floor.
static func flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


static func dist(a: Combatant, b: Combatant) -> float:
	return flat(a.pos, b.pos)


## The way from one unit to another along the floor.
static func toward(a: Combatant, b: Combatant) -> Vector3:
	return Vector3(b.pos.x - a.pos.x, 0, b.pos.z - a.pos.z).normalized()


func sees(a: Combatant, b: Combatant) -> bool:
	return los.call(a.pos, b.pos)


## Whether a spot is in front of an enemy: within a wide angle of the way it faces.
static func in_front(e: Combatant, p: Vector3) -> bool:
	var off := Vector2(p.x - e.pos.x, p.z - e.pos.z)
	return off.length() < 0.01 or absf(Vector2(e.facing.x, e.facing.z).angle_to(off)) < FRONT


## Whether a unit is held fast: it cannot move or act.
func held(u: Combatant) -> bool:
	return u.auras.any(func(a: Aura) -> bool: return a.hold)


## Drags a unit to a spot at once. The scene puts its figure there.
func yank(u: Combatant, to: Vector3) -> void:
	u.pos = Vector3(to.x, 0, to.z)
	u.has_goal = false
	u.cast = null
	event.emit({"k": "yank", "id": u.id})


## The nearest pack of keepers still asleep within that many metres of a spot, or null. Bosses
## do not count, nor a pack behind a shut gate.
func sleeping_near(at: Vector3, within: float) -> Pack:
	var best: Pack = null
	var best_d := within
	for p in packs:
		if p.boss or p.engaged or p.cleared or locked(p) or not p.units.any(func(u: Combatant) -> bool: return u.alive):
			continue
		var d := flat(at, p.at)
		if d <= best_d:
			best_d = d
			best = p
	return best


# ---------- finding the way

## Where an AI hero heads for to walk to a spot: the spot itself, or, if the plain way there
## would wake a pack that is not in the pull or cross a patch that is burning, the next stop on
## a way round. A spot that is itself on such ground is not walked onto: the hero stops short
## of it. Only when a spot is clear and every way to it is not does the hero go through.
func steer(h: Combatant, to: Vector3) -> Vector3:
	if place == null or place.floors.is_empty():
		return to
	var ways := _ways()
	if not ways.threatened(h.pos, to):
		h.ai.way_to = Vector3.INF
		return to
	var ai := h.ai
	# looked for again once a second, or when where it leads has moved: no oftener, even if none was found
	if flat(ai.way_to, to) > 2.0 or time - ai.way_t > 1.0:
		ai.way = ways.way(h.pos, to)
		if ways.covered(to) and not ai.way.is_empty():
			ai.way = ways.short_of(ai.way)
			if ai.way.is_empty():
				ai.way = PackedVector3Array([h.pos])
		ai.way_to = to
		ai.way_t = time
	return ways.ahead(h.pos, ai.way) if not ai.way.is_empty() else to


# The way-finder, told which packs to keep clear of: every pack that sleeps and is not in the
# pull being made or fought.
func _ways() -> Paths:
	if _paths == null:
		_paths = Paths.new(place)
	if time - _avoid_t >= 0.25:
		_avoid_t = time
		var wanted: Array = fight.get("packs", []) if in_combat else next_pull().get("packs", [])
		var list := []
		for p in packs:
			var standing := p.units.filter(func(u: Combatant) -> bool: return u.alive).size()
			if p.cleared or p.engaged or wanted.has(p) or standing == 0:
				continue
			list.append({"id": p.id, "at": p.at, "r": Paths.watch(standing), "room": p.room})
		# a patch that burns on is ground to keep off too
		for z in zones:
			if z.went and not z.safe and z.kind == "circle" and z.follow_id == 0:
				list.append({"id": -1 - int(z.get_instance_id() % 1000000000), "at": z.pos, "r": z.r + 0.6, "room": -1})
		_paths.avoid(list)
	return _paths


# ---------- things to show

func text(at: Vector3, s: String, color: Color) -> void:
	event.emit({"k": "text", "at": at, "s": s, "color": color})


func beam(a: Combatant, b: Combatant, color: Color) -> void:
	event.emit({"k": "beam", "src": a.id, "id": b.id, "color": color})


func ring(at: Vector3, r: float, color: Color) -> void:
	event.emit({"k": "ring", "at": at, "r": r, "color": color})


func alert(s: String) -> void:
	event.emit({"k": "alert", "s": s})


func add_zone(fields: Dictionary) -> Zone:
	var z := Zone.make(fields)
	zones.append(z)
	return z


# ---------- auras and resources

func has_aura(u: Combatant, id: String) -> bool:
	return u.auras.any(func(a: Aura) -> bool: return a.id == id)


## Puts an aura on a unit. One of each id: a new one replaces the old.
func add_aura(u: Combatant, fields: Dictionary) -> void:
	if not u.alive:
		return
	var a := Aura.make(fields)
	a.t = a.dur
	a.tick_timer = a.tick_every
	u.auras = u.auras.filter(func(o: Aura) -> bool: return o.id != a.id)
	u.auras.append(a)


func gain(u: Combatant, n: float) -> void:
	u.res = clampf(u.res + n, 0.0, u.res_max)


# ---------- damage, healing, threat

## Returns the damage dealt. `type` is "phys" or "magic". Options: "raw" skips every multiplier,
## "no_beam" draws no streak, "scaled" applies the level to damage with no source.
func damage(src: Combatant, tgt: Combatant, amount: float, type := "phys", o := {}) -> float:
	if not tgt.alive:
		return 0.0
	var a := amount
	if not o.get("raw", false):
		if src:
			for au in src.auras:
				a *= au.done
			if src.team == "enemy":
				a *= scale * _enemy_bonus(src)
			else:
				a *= src.power * _lens(src, o) * undertow * _reave(src, tgt)
		elif o.get("scaled", false):
			a *= scale
		for au in tgt.auras:
			a *= au.taken
			if type == "phys":
				a *= au.taken_phys
		if tgt.set_on == "breakwater":
			a *= _breakwater(tgt)
	# a shield turns aside most of what comes at it from the front; the hero is hated no less
	var kept := 1.0
	if tgt.enemy and tgt.enemy.front_guard > 0.0 and src and src.hero and not o.get("raw", false) and in_front(tgt, src.pos):
		kept = 1.0 - tgt.enemy.front_guard
		a *= kept
		if time - tgt.flags.get("guard_t", -9.0) > 1.5:
			tgt.flags["guard_t"] = time
			text(tgt.pos, "Shielded", Color("9fb0b1"))
	# the blow as it came, before any shield soaked it
	var blow := a
	for au in tgt.auras:
		if au.absorb <= 0.0 or a <= 0.0:
			continue
		var soaked := minf(au.absorb, a)
		au.absorb -= soaked
		a -= soaked
		var shielder := unit(au.src_id)
		if shielder:
			shielder.stats.heal += soaked
		if au.absorb <= 0.0:
			au.t = 0.0
	a = roundf(a)
	if a >= tgt.hp and tgt.armour_does == "lifelined" and tgt.armour_cd <= 0.0:
		a = maxf(tgt.hp - 1.0, 0.0)
		_lifeline(tgt)
	tgt.hp -= a
	event.emit({"k": "hit", "id": tgt.id, "src": src.id if src else 0, "amt": a, "s": type})
	if src and not o.get("no_beam", false) and dist(src, tgt) > 4.0:
		beam(src, tgt, src.hero.color if src.hero else Color("b58cf0"))
	if tgt.team == "enemy":
		if src and src.hero:
			src.stats.dmg += a
			engage_from(src, tgt)
			add_threat(tgt, src.id, a / kept * src.hero.threat_mult)
			if src.set_on == "wrecker":
				tgt.flags["wrecked%d" % src.id] = true
	elif tgt.hero.id == "warden" and src and a > 0.0 and time - tgt.rage_gate >= 1.0:
		# the Warden earns grit by being hit
		tgt.rage_gate = time
		gain(tgt, 1.0)
	if tgt.hp <= 0.0:
		_kill(tgt)
	elif src and src.hero and tgt.team == "enemy" and a > 0.0:
		_knife(src, tgt, false, o)
	if a > 0.0 and src and src.hero and tgt.team == "enemy" and src.weapon_does == "forked" and not _aside(o):
		var other := _beside(tgt)
		if other:
			damage(src, other, roundf(a * FORKED), type, {"raw": true, "gear": true, "no_beam": true})
	if blow > 0.0 and tgt.armour_does == "barnacled" and src and src.team == "enemy" and src.alive and not _aside(o) and not o.get("zone", false):
		damage(tgt, src, roundf(blow * BARNACLED), "phys", {"raw": true, "gear": true, "no_beam": true})
	return a


func _enemy_bonus(e: Combatant) -> float:
	var m := 1.0
	if e.enemy.boss:
		return m
	if level >= 3:
		for o in enemies:
			if o != e and o.alive and o.engaged and o.enemy.id == "overseer" and dist(o, e) <= 15.0:
				m *= 1.15
				break
	if level >= 9 and e.hp / e.max_hp < 0.25:
		m *= 1.25
	return m


## Returns the health restored. Options: "raw" heals for exactly that much, whatever the healer
## wears; "tick" marks the tick of a lasting effect.
func heal(src: Combatant, tgt: Combatant, amount: float, o := {}) -> float:
	if not tgt.alive:
		return 0.0
	var given := amount if o.get("raw", false) else mended(src, amount) * _lens(src, o) * _reave(src, tgt)
	var eff := roundf(minf(tgt.max_hp - tgt.hp, given))
	tgt.hp += eff
	if eff > 0.0:
		src.stats.heal += eff
		event.emit({"k": "heal", "id": tgt.id, "src": src.id, "amt": eff})
		var es := engaged_enemies()
		for e in es:
			add_threat(e, src.id, eff * 0.5 / es.size())
		_knife(src, tgt, true, o)
		if src.weapon_does == "forked" and not _aside(o):
			var other := _most_hurt(tgt)
			if other:
				heal(src, other, roundf(eff * FORKED), {"raw": true, "gear": true})
	if src.set_on == "vigil" and tgt != src and not o.get("gear", false):
		add_aura(tgt, {"id": "vigil", "name": Items.SETS.vigil.name, "dur": VIGIL_LASTS, "src_id": src.id, "done": 1.0 + VIGIL})
	return eff


## What a heal or a shield of that size comes to from this hero now: more with a better weapon.
func mended(u: Combatant, amount: float) -> float:
	var a := amount * u.power * undertow
	for au in u.auras:
		a *= au.heals
	return a


func _kill(u: Combatant) -> void:
	u.alive = false
	u.hp = 0.0
	u.cast = null
	u.has_goal = false
	event.emit({"k": "death", "id": u.id})
	u.auras.clear()
	if u.team == "hero":
		u.stats.deaths += 1
		deaths += 1
		text(u.pos, u.name + " falls", Color("ef5d4a"))
		if legend == "tidecaller" and in_combat and not _risen:
			_risen = true
			_rising = {"id": u.id, "at": time + MANTLE_WAIT}
		return
	for h in heroes:
		if h.alive and h.set_on == "wrecker" and u.flags.has("wrecked%d" % h.id):
			h.set_n = mini(h.set_n + 1, WRECKER_MOST) if has_aura(h, "wrecker") else 1
			add_aura(h, {"id": "wrecker", "name": Items.SETS.wrecker.name, "dur": WRECKER_LASTS, "src_id": h.id, "done": 1.0 + WRECKER * h.set_n})
	if u.enemy.on_death.is_valid():
		u.enemy.on_death.call(self, u)


func add_threat(e: Combatant, hero_id: int, amt: float) -> void:
	e.threat[hero_id] = e.threat.get(hero_id, 0.0) + amt


func _wake(u: Combatant) -> void:
	u.engaged = true
	for ab in u.enemy.abilities:
		u.cds[ab.id] = ab.first if ab.first >= 0.0 else ab.cd * (0.3 + 0.7 * rng())


## The whole pack joins the fight against that hero.
func engage(pack: Pack, hero: Combatant) -> void:
	if pack.engaged or pack.cleared:
		return
	if not in_combat:
		var plan := next_pull()
		var alone: Array[Pack] = [pack]
		fight = plan if plan.get("packs", []).has(pack) else {"index": -1, "packs": alone, "spots": {}, "go": false}
		fight["began"] = time
	pack.engaged = true
	pack.engaged_at = time
	pack.tank_hit_at = -1.0
	started = true
	in_combat = true
	event.emit({"k": "engage", "id": pack.id})
	if legend == "undertow":
		_pull_undertow(hero)
	for u in pack.units:
		if not u.alive:
			continue
		_wake(u)
		add_threat(u, hero.id, 1.0)


## A hero did something hostile to an enemy.
func engage_from(hero: Combatant, e: Combatant) -> void:
	var pack := packs[e.pack_id]
	engage(pack, hero)
	if hero.hero.role == "tank" and pack.tank_hit_at < 0.0:
		pack.tank_hit_at = time
	if not e.threat.has(hero.id):
		add_threat(e, hero.id, 1.0)


func taunt(u: Combatant, e: Combatant, name: String) -> void:
	engage_from(u, e)
	var top := 0.0
	for v: float in e.threat.values():
		top = maxf(top, v)
	e.threat[u.id] = top * 1.1 + 100.0
	e.forced_id = u.id
	e.forced_t = time + 4.0
	add_aura(e, {"id": "taunt", "name": name, "dur": 4.0, "src_id": u.id, "debuff": true})
	beam(u, e, u.hero.color)


func interrupt(u: Combatant, e: Combatant) -> void:
	engage_from(u, e)
	var c := e.cast
	if c == null or not c.interruptible:
		text(e.pos, "Nothing to silence", Color("9fb0b1"))
		return
	e.cast = null
	e.busy = 0.6
	e.cds[c.ab.id] = maxf(c.ab.cd, 3.0)
	u.stats.interrupts += 1
	event.emit({"k": "interrupt", "id": e.id, "src": u.id})
	u.last_interrupt = time
	text(e.pos, "Silenced", Color("f0b54a"))
	if dist(u, e) > 4.0:
		beam(u, e, u.hero.color)
	if u.trinket.get("kind") == "tuning_fork":
		var more := 1.0 + Items.amount("tuning_fork", u.trinket.ilvl)
		add_aura(u, {"id": "tuning_fork", "name": u.trinket.name, "dur": 8.0, "src_id": u.id, "done": more, "heals": more})


func dispel(u: Combatant, t: Combatant) -> void:
	var before := t.auras.size()
	t.auras = t.auras.filter(func(a: Aura) -> bool: return not a.dispellable)
	if t.auras.size() < before:
		u.stats.dispels += 1
		event.emit({"k": "dispel", "id": t.id, "src": u.id})
		text(t.pos, "Cleansed", Color("c9a2ff"))


## Who the enemy attacks: whoever taunted it, else the top of its threat list. It only swaps to
## a new hero once that hero is clearly ahead, so it does not flicker between two.
func pick_threat_target(e: Combatant) -> Combatant:
	if e.forced_t > time:
		var f := unit(e.forced_id)
		if f and f.alive:
			return f
	var best: Combatant = null
	var best_v := -1.0
	for id: int in e.threat:
		var h := unit(id)
		if h and h.alive and e.threat[id] > best_v:
			best = h
			best_v = e.threat[id]
	if best == null:
		for h in heroes:
			if h.alive and (best == null or dist(h, e) < dist(best, e)):
				best = h
		if best:
			add_threat(e, best.id, 1.0)
		return best
	var cur := unit(e.target_id)
	if cur == null or not cur.alive or cur.team != "hero" or not e.threat.has(cur.id) or cur == best:
		return best
	var mult := 1.1 if dist(best, e) <= 4.0 else 1.3
	return best if best_v > e.threat[cur.id] * mult else cur


func start_enemy_cast(e: Combatant, ab: EnemyAbility, t: Combatant) -> void:
	e.cds[ab.id] = ab.cd + ab.cast
	e.pending = {}
	if ab.cast <= 0.0:
		e.busy = 0.3
		if ab.finish.is_valid():
			ab.finish.call(self, e, t)
		return
	var c := Cast.new()
	c.name = ab.name
	c.total = ab.cast
	c.target_id = t.id if t else 0
	c.ab = ab
	c.interruptible = ab.interruptible
	c.importance = ab.importance
	e.cast = c
	if ab.start.is_valid():
		ab.start.call(self, e, t, c)


## The enemy casting something the party must hide from, if any.
func hide_caster() -> Combatant:
	for e in enemies:
		if e.alive and e.cast and e.cast.ab.hide:
			return e
	return null


## Damage dealers and healers hold their damage until the tank has had a moment to take threat
## on the pack woken last, and while an AI tank is still gathering the packs of its pull.
func can_attack() -> bool:
	var pack: Pack = null
	for p in packs:
		if p.engaged and not p.cleared and (pack == null or p.engaged_at > pack.engaged_at):
			pack = p
	if pack == null:
		return false
	var t := tank()
	if not t.alive:
		return true
	if (not t.is_player or autoplay) and not gathered() and time - fight.began < GATHER_LIMIT:
		return false
	if pack.tank_hit_at < 0.0:
		return time - pack.engaged_at > 4.0
	return time - pack.tank_hit_at > 1.5


# ---------- hero abilities

func cast_time(u: Combatant, ab: AbilityDef) -> float:
	return ab.cast / 2.0 if ab.id == "firebolt" and has_aura(u, "kindled") else ab.cast


func _check_target(u: Combatant, ab: AbilityDef, t: Combatant, leeway := 0.0) -> String:
	if ab.target == "self":
		return ""
	if t == null or not t.alive:
		return "No target" if ab.target == "enemy" else "Target is dead"
	if t == u:
		return ""
	if dist(u, t) > ab.reach + t.radius * 0.5 + leeway:
		return "Out of range"
	if ab.reach > 5.0 and not sees(u, t):
		return "No line of sight"
	return ""


## Uses the ability now. Returns "" if it went off or began casting, "cd" or "gcd" if it is not
## ready, or the reason to show the player.
func use_ability(u: Combatant, idx: int, target: Combatant) -> String:
	var ab := u.hero.abilities[idx]
	if not u.alive:
		return "You are dead"
	if held(u):
		return "You are held fast"
	if u.cds.get(ab.id, 0.0) > 0.0:
		return "cd"
	if not ab.off_gcd and (u.gcd > 0.0 or u.cast):
		return "gcd"
	var t := u
	if ab.target == "enemy":
		t = target if target and target.team == "enemy" else null
	elif ab.target == "ally":
		t = target if target and target.team == "hero" else u
	var bad := _check_target(u, ab, t)
	if bad != "":
		return bad
	if ab.cost > 0.0 and u.res < ab.cost:
		return "Not enough " + u.hero.res_name.to_lower()
	if ab.usable.is_valid():
		var no: String = ab.usable.call(self, u)
		if no != "":
			return no
	var ct := cast_time(u, ab)
	if ct > 0.0:
		if u.moved:
			return "Cannot cast while moving"
		var c := Cast.new()
		c.name = ab.name
		c.total = ct
		c.target_id = t.id
		c.ab_idx = idx
		u.cast = c
		u.gcd = minf(u.hero.gcd, maxf(1.0, ct))
		return ""
	_fire(u, ab, t)
	return ""


func _fire(u: Combatant, ab: AbilityDef, t: Combatant) -> void:
	u.res -= ab.cost
	if ab.cd > 0.0:
		u.cds[ab.id] = ab.cd
	if not ab.off_gcd and ab.cast <= 0.0:
		u.gcd = u.hero.gcd
	event.emit({"k": "ability", "id": u.id, "s": ab.id, "tgt": t.id})
	ab.fire.call(self, u, t)


## What an action button shows: {"cd": seconds left, "cd_max": out of how many, "usable": bool}.
func ability_state(u: Combatant, idx: int) -> Dictionary:
	var ab := u.hero.abilities[idx]
	var own: float = u.cds.get(ab.id, 0.0)
	var cd := maxf(own, 0.0 if ab.off_gcd else u.gcd)
	var cd_max := maxf(ab.cd, 1.0) if own > u.gcd or ab.off_gcd else u.hero.gcd
	var usable := u.alive and not (ab.cost > 0.0 and u.res < ab.cost)
	if usable and ab.usable.is_valid():
		usable = ab.usable.call(self, u) == ""
	if usable and ab.target == "enemy":
		var t := unit(u.target_id)
		if t and t.alive:
			usable = _check_target(u, ab, t) == ""
	return {"cd": maxf(cd, 0.0), "cd_max": cd_max, "usable": usable}


# ---------- gear

const TRINKET_REACH := 30.0
const TRINKET_COLOR := Color("5aa2f0")
## Stormcalling: how much harder, and for how long. Bulwarked: the share of health its shield
## soaks, and for how long.
const STORMCALLING := 0.25
const STORMCALLING_LASTS := 10.0
const BULWARKED := 0.3
const BULWARKED_LASTS := 10.0
## Reaving: how much harder, and below what share of the target's health.
const REAVING := 0.25
const REAVING_BELOW := 0.3
## Forked: the share that goes to another, and how near an enemy must stand to be struck.
const FORKED := 0.2
const FORKED_REACH := 6.0
## Barnacled: the share of a blow its attacker takes.
const BARNACLED := 0.2
## Lifelined: the share of health its shield soaks, and for how long.
const LIFELINED := 0.2
const LIFELINED_LASTS := 5.0
## Breakwater: less damage for each attacker beyond this many, and the most it comes to.
const BREAKWATER := 0.05
const BREAKWATER_FREE := 2
const BREAKWATER_MOST := 0.25
## Lamplighter's Vigil: how much harder an ally hits once healed, and for how long.
const VIGIL := 0.08
const VIGIL_LASTS := 6.0
## Wrecker's Due: how much harder for each kill, for how long, and how many kills count.
const WRECKER := 0.06
const WRECKER_LASTS := 15.0
const WRECKER_MOST := 5
## The Last Vesper Bell: how much more its enemies take, and for how long.
const VESPER := 0.25
const VESPER_LASTS := 10.0
## Tidecaller's Mantle: how long the fallen lies, and the share of health it stands up with.
const MANTLE_WAIT := 3.0
const MANTLE_HEALTH := 0.5
## The Undertow: how much harder for each pack beyond the first, and the most it comes to.
const UNDERTOW := 0.06
const UNDERTOW_MOST := 0.18

## Uses what the hero wears in a slot (0 the weapon, 1 the armour, 2 the trinket), on that
## enemy if it needs a target. Returns "" if it went off, "cd" if it is not ready, or the
## reason to show the player.
func use_gear(u: Combatant, slot: int, target: Combatant = null) -> String:
	if slot == 2:
		return use_trinket(u, target)
	var item: Dictionary = u.gear.get(Items.SLOTS[slot], {})
	if not Items.pressed(item):
		return "Nothing to use"
	if not u.alive:
		return "You are dead"
	if held(u):
		return "You are held fast"
	if (u.weapon_cd if slot == 0 else u.armour_cd) > 0.0:
		return "cd"
	match item.kind:
		"stormcalling":
			u.weapon_cd = Items.cooldown(item)
			add_aura(u, {"id": "stormcalling", "name": item.name, "dur": STORMCALLING_LASTS, "src_id": u.id, "done": 1.0 + STORMCALLING, "heals": 1.0 + STORMCALLING})
		"bulwarked":
			u.armour_cd = Items.cooldown(item)
			add_aura(u, {"id": "bulwarked", "name": item.name, "dur": BULWARKED_LASTS, "src_id": u.id, "absorb": roundf(u.max_hp * BULWARKED)})
	event.emit({"k": "gear", "id": u.id, "s": item.kind})
	text(u.pos, item.name, Items.color(item))
	return ""


## Uses the hero's trinket now, on that enemy if it is one that needs a target. Returns "" if
## it went off, "cd" if it is not ready, or the reason to show the player.
func use_trinket(u: Combatant, target: Combatant = null) -> String:
	if not Items.pressed(u.trinket):
		return "Nothing to use"
	if not u.alive:
		return "You are dead"
	if held(u):
		return "You are held fast"
	if u.trinket_cd > 0.0:
		return "cd"
	var kind: String = u.trinket.kind
	var n := Items.amount(kind, u.trinket.ilvl) if Items.legend(u.trinket) == "" else 0.0
	var t := target if target and target.alive and target.team == "enemy" else null
	if kind in ["seal", "pitch_pot"]:
		if t == null:
			return "No target"
		if dist(u, t) > TRINKET_REACH + t.radius * 0.5:
			return "Out of range"
		if not sees(u, t):
			return "No line of sight"
	match kind:
		"great_key":
			add_aura(u, {"id": "great_key", "name": u.trinket.name, "dur": 8.0, "src_id": u.id, "taken": 1.0 - n})
		"bell_rope":
			for h in alive_heroes():
				add_aura(h, {"id": "bell_rope", "name": u.trinket.name, "dur": 10.0, "src_id": u.id, "done": 1.0 + n, "heals": 1.0 + n})
		"seal":
			if t.cast == null or not t.cast.interruptible:
				return "Nothing to silence"
			interrupt(u, t)
		"pitch_pot":
			for e in enemies:
				if e.alive and (e == t or (e.engaged and dist(e, t) <= 5.0)):
					add_aura(e, {"id": "pitch%d" % u.id, "name": "Burning Pitch", "dur": 8.0, "src_id": u.id, "debuff": true, "tick_every": 1.0, "tick_dmg": n})
			engage_from(u, t)
			ring(t.pos, 5.0, Color("f08a3c"))
		"lens":
			u.trinket_n = 3
		"tide_glass":
			gain(u, u.res_max * n)
		"vesper_bell":
			var fighting := engaged_enemies()
			if fighting.is_empty():
				return "Not in a fight"
			for e in fighting:
				if e.cast and e.cast.interruptible:
					interrupt(u, e)
				add_aura(e, {"id": "vesper", "name": u.trinket.name, "dur": VESPER_LASTS, "src_id": u.id, "debuff": true, "taken": 1.0 + VESPER})
			ring(u.pos, 14.0, Items.color(u.trinket))
	u.trinket_cd = Items.cooldown(u.trinket)
	event.emit({"k": "gear", "id": u.id, "s": kind})
	text(u.pos, u.trinket.name, Items.color(u.trinket))
	return ""


## What a gear button shows for a slot (0 the weapon, 1 the armour, 2 the trinket): {"item",
## "cd", "cd_max", "usable"}, or empty if the hero wears nothing there that is pressed.
func gear_state(u: Combatant, slot: int) -> Dictionary:
	if slot < 0 or slot > 2:
		return {}
	var item: Dictionary = u.gear.get(Items.SLOTS[slot], {})
	if not Items.pressed(item):
		return {}
	var cd: float = [u.weapon_cd, u.armour_cd, u.trinket_cd][slot]
	return {"item": item, "cd": maxf(cd, 0.0), "cd_max": Items.cooldown(item), "usable": u.alive and not held(u)}


## The player pressed a gear key. Gear does not wait for other abilities, so it goes off now
## or not at all.
func press_gear(slot: int) -> void:
	var p := player
	if p == null or gear_state(p, slot).is_empty():
		return
	var t := unit(p.target_id)
	if t == null or not t.alive or t.team != "enemy":
		t = unit(tank().target_id)
	var r := use_gear(p, slot, t)
	if r == "cd":
		_fail(p.gear[Items.SLOTS[slot]].name + " is not ready")
	elif r != "":
		_fail(r)


# Whether a hit or a heal is beside the point for gear that works on hits: the tick of a
# lasting effect, or what a piece of gear did itself.
static func _aside(o: Dictionary) -> bool:
	return o.get("tick", false) or o.get("gear", false)


# Reaving: harder on whoever is nearly done for.
func _reave(u: Combatant, t: Combatant) -> float:
	return 1.0 + REAVING if u.weapon_does == "reaving" and t.hp < t.max_hp * REAVING_BELOW else 1.0


# Forked: the nearest other enemy in the fight beside the one that was hit, or null.
func _beside(t: Combatant) -> Combatant:
	var best: Combatant = null
	for e in enemies:
		if e != t and e.alive and e.engaged and dist(e, t) <= FORKED_REACH and (best == null or dist(e, t) < dist(best, t)):
			best = e
	return best


# Forked: the most hurt hero other than the one that was healed, or null if none is hurt.
func _most_hurt(t: Combatant) -> Combatant:
	var best: Combatant = null
	for h in heroes:
		if h != t and h.alive and h.hp < h.max_hp and (best == null or h.hp / h.max_hp < best.hp / best.max_hp):
			best = h
	return best


# Lifelined: the blow that would have killed leaves a shield behind instead.
func _lifeline(u: Combatant) -> void:
	var item: Dictionary = u.gear.armour
	u.armour_cd = Items.cooldown(item)
	add_aura(u, {"id": "lifelined", "name": item.name, "dur": LIFELINED_LASTS, "src_id": u.id, "absorb": roundf(u.max_hp * LIFELINED)})
	event.emit({"k": "gear", "id": u.id, "s": "lifelined"})
	text(u.pos, item.name, Items.color(item))


# Breakwater: what is left of a blow, the more enemies are on its wearer.
func _breakwater(u: Combatant) -> float:
	var on := 0
	for e in enemies:
		if e.alive and e.engaged and e.target_id == u.id:
			on += 1
	return 1.0 - minf(BREAKWATER_MOST, BREAKWATER * maxi(0, on - BREAKWATER_FREE))


# The Undertow: the more packs in the fight, the harder the whole party hits and heals. A pack
# counts from when it is woken until the fight is over, cleared or not.
func _pull_undertow(at: Combatant) -> void:
	var n := packs.filter(func(p: Pack) -> bool: return p.engaged and p.engaged_at >= fight.get("began", 0.0)).size()
	var now := 1.0 + minf(UNDERTOW_MOST, UNDERTOW * maxi(0, n - 1))
	if now > undertow:
		text(at.pos, "%s +%d%%" % [Items.LEGENDARIES.undertow.name, roundi((now - 1.0) * 100.0)], Items.RARITY_COLORS[Items.LEGENDARY])
	undertow = now


# Tidecaller's Mantle: the first to fall in a fight stands up again.
func _rise() -> void:
	if _rising.is_empty() or time < _rising.at:
		return
	var h := unit(_rising.id)
	_rising = {}
	if h == null or h.alive:
		return
	h.alive = true
	h.hp = roundf(h.max_hp * MANTLE_HEALTH)
	event.emit({"k": "revive", "id": h.id})
	event.emit({"k": "gear", "id": h.id, "s": "tidecaller"})
	text(h.pos, Items.LEGENDARIES.tidecaller.name, Items.RARITY_COLORS[Items.LEGENDARY])


# A fight is over, won or lost: what gear counted in it starts again.
func _end_fight() -> void:
	fight = {}
	undertow = 1.0
	_risen = false
	_rising = {}


# What a trinket does by itself, and the cooldowns of everything worn running down.
func _trinket_tick(u: Combatant, dt: float) -> void:
	u.weapon_cd = maxf(u.weapon_cd - dt, 0.0)
	u.armour_cd = maxf(u.armour_cd - dt, 0.0)
	if u.trinket.is_empty():
		return
	if u.trinket_cd > 0.0:
		u.trinket_cd -= dt
		return
	match u.trinket.kind:
		"thimble":
			if u.hp < u.max_hp * 0.35:
				u.trinket_cd = Items.cooldown(u.trinket)
				heal(u, u, u.max_hp * Items.amount("thimble", u.trinket.ilvl), {"raw": true, "gear": true})
				text(u.pos, u.trinket.name, TRINKET_COLOR)
		"shell":
			if in_combat:
				u.trinket_cd = Items.cooldown(u.trinket)
				add_aura(u, {"id": "shell", "name": u.trinket.name, "dur": 20.0, "src_id": u.id, "absorb": Items.amount("shell", u.trinket.ilvl)})


# The Keeper's Lens: the next three hits or heals are stronger. The ticks of a lasting effect,
# and what a trinket does itself, are not hits.
func _lens(u: Combatant, o: Dictionary) -> float:
	if u.trinket_n <= 0 or u.trinket.get("kind") != "lens" or o.get("tick", false) or o.get("gear", false):
		return 1.0
	u.trinket_n -= 1
	return 1.0 + Items.amount("lens", u.trinket.ilvl)


# Hask's Gutting Knife: every sixth hit or heal lands again.
func _knife(u: Combatant, t: Combatant, healing: bool, o: Dictionary) -> void:
	if u.trinket.get("kind") != "gutting_knife" or o.get("tick", false) or o.get("gear", false):
		return
	u.trinket_n += 1
	if u.trinket_n < 6:
		return
	u.trinket_n = 0
	var n := Items.amount("gutting_knife", u.trinket.ilvl)
	if healing:
		heal(u, t, n, {"raw": true, "gear": true})
	else:
		damage(u, t, n, "phys", {"raw": true, "gear": true, "no_beam": true})


# ---------- the player

## The player pressed an ability. It goes off on the next tick, or as soon as it is ready if that
## is within the queue window. `ally_id` is the party member a click-cast landed on.
func press(idx: int, ally_id := 0) -> void:
	var p := player
	if p == null or idx >= p.hero.abilities.size():
		return
	var ab := p.hero.abilities[idx]
	var target_id := 0
	if ab.target == "enemy":
		var t := unit(p.target_id)
		if t == null or not t.alive or t.team != "enemy":
			# with no target of your own, take the tank's
			var tt := unit(tank().target_id)
			if tt and tt.alive and tt.team == "enemy":
				t = tt
				p.target_id = tt.id
		target_id = t.id if t else 0
	elif ab.target == "ally":
		target_id = ally_id if ally_id > 0 else hover_ally_id if hover_ally_id > 0 else p.id
	_queued = {"idx": idx, "target_id": target_id, "until": time + QUEUE_WINDOW}


## Targets the next enemy in sight: those already fighting first, then the nearest. Told where the
## player looks from and which way, it keeps to those in front as long as there are any.
func tab_target(eye := Vector3.ZERO, ahead := Vector3.ZERO) -> void:
	var p := player
	var list := enemies.filter(func(e: Combatant) -> bool:
		return e.alive and dist(e, p) <= TAB_RANGE and sees(p, e))
	if list.is_empty():
		return
	if ahead != Vector3.ZERO:
		var way := Vector2(ahead.x, ahead.z)
		var front := list.filter(func(e: Combatant) -> bool:
			return absf(way.angle_to(Vector2(e.pos.x - eye.x, e.pos.z - eye.z))) < TAB_VIEW)
		if not front.is_empty():
			list = front
	list.sort_custom(func(a: Combatant, b: Combatant) -> bool:
		if a.engaged != b.engaged:
			return a.engaged
		return dist(a, p) < dist(b, p))
	var i := -1
	for k in list.size():
		if list[k].id == p.target_id:
			i = k
	p.target_id = list[(i + 1) % list.size()].id


func _fail(s: String) -> void:
	error = s
	error_t = 0.0


func _update_player() -> void:
	var p := player
	if p == null:
		return
	if not p.alive:
		_queued = {}
		return
	if _queued.is_empty():
		return
	var idx: int = _queued.idx
	var r := use_ability(p, idx, unit(_queued.target_id))
	if r == "":
		_queued = {}
		return
	var ab := p.hero.abilities[idx]
	var waiting: bool = r == "gcd" or (r == "cd" and p.cds.get(ab.id, 0.0) < QUEUE_WINDOW)
	if waiting and time < _queued.until:
		return
	_queued = {}
	if r == "cd":
		_fail(ab.name + " is not ready")
	elif r != "gcd":
		_fail(r)


# ---------- the tick

func tick(dt: float) -> void:
	if finished:
		return
	time += dt
	if started:
		elapsed += dt
	_update_player()
	for h in heroes:
		if ai_plays and h.alive and (not h.is_player or autoplay):
			HeroAI.think(self, h)
	for p in packs:
		if not p.path.is_empty() and not p.engaged and not p.cleared:
			_patrol(p, dt)
	for e in enemies:
		if e.alive:
			_enemy_tick(e, dt)
	for u in heroes:
		_update_unit(u, dt)
	for u in enemies:
		_update_unit(u, dt)
	_update_zones(dt)
	_assign_interrupts()
	_rise()
	_update_combat()
	if error != "":
		error_t += dt
		if error_t > 1.5:
			error = ""


# A patrol walks on towards the next spot of its path, and its enemies' posts go with it.
func _patrol(p: Pack, dt: float) -> void:
	var to := p.path[p.path_i]
	var d := flat(p.at, to)
	var step := PATROL_SPEED * dt
	if d <= step:
		p.at = to
		p.path_i = (p.path_i + 1) % p.path.size()
	else:
		p.at += (to - p.at) / d * step
	p.pull_from = p.at
	for u in p.units:
		if not u.summoned:
			u.home = p.at + u.post


func _enemy_tick(e: Combatant, dt: float) -> void:
	var def := e.enemy
	if not e.engaged:
		# walk back to its post, and notice any hero who comes near; a patrol's post walks,
		# and it keeps step with it
		e.has_goal = flat(e.pos, e.home) > (0.05 if not packs[e.pack_id].path.is_empty() else 0.3)
		e.goal = e.home
		e.aggro_t -= dt
		if e.aggro_t > 0.0:
			return
		e.aggro_t = 0.2
		for h in heroes:
			if h.alive and dist(h, e) <= AGGRO and sees(e, h):
				engage(packs[e.pack_id], h)
				break
		return
	e.has_goal = false
	if def.still:
		return
	if def.passive.is_valid():
		def.passive.call(self, e)
	var tgt := pick_threat_target(e)
	if tgt == null:
		return
	e.target_id = tgt.id
	if e.busy > 0.0:
		e.busy -= dt

	var c := e.cast
	if c:
		var ab := c.ab
		var ct := unit(c.target_id)
		c.t += dt
		if ab.tick.is_valid():
			c.tick_timer -= dt
			if c.tick_timer <= 0.0:
				c.tick_timer += 1.0
				ab.tick.call(self, e, c)
		if c.t >= c.total:
			e.cast = null
			e.busy = 0.4
			var ok: bool = not ab.needs_los or (ct != null and ct.alive and sees(e, ct))
			if ok and ab.finish.is_valid():
				ab.finish.call(self, e, ct if ct and ct.alive else null)
		return

	var chase: Combatant = null
	if e.busy <= 0.0:
		for ab in def.abilities:
			if level < ab.min_level:
				continue
			if e.cds.get(ab.id, 0.0) > 0.0:
				continue
			if ab.ready.is_valid() and not ab.ready.call(self, e):
				continue
			if ab.melee and dist(e, tgt) > 3.2:
				continue
			var t: Combatant = null
			if ab.targeting == "threat":
				t = tgt
			elif ab.targeting == "random":
				var p: Combatant = unit(e.pending.target_id) if e.pending.get("ab") == ab.id else null
				t = p if p and p.alive else random_hero()
			elif ab.targeting == "farthest":
				# whoever stands furthest off, if anyone stands off at all
				for h in heroes:
					if h.alive and dist(h, e) > 8.0 and sees(e, h) and (t == null or dist(h, e) > dist(t, e)):
						t = h
				if t == null:
					continue
			if ab.needs_los and t and not sees(e, t):
				# walk until it can see whoever it picked
				e.pending = {"ab": ab.id, "target_id": t.id}
				chase = t
				break
			start_enemy_cast(e, ab, t)
			return

	var mt := chase if chase else tgt
	if chase:
		e.has_goal = true
		e.goal = mt.pos
		return
	var d := dist(e, mt)
	var melee := def.reach < 5.0
	# once walking, close a little further than needed, so a small shuffle by the target is not
	# followed step for step
	var stop_at := maxf(def.radius + 1.0, def.reach - 0.5) if melee else def.reach - 0.5
	if d > (stop_at if e.chasing else def.reach) or (not melee and not sees(e, mt)):
		e.chasing = true
		e.has_goal = true
		e.goal = mt.pos
		if melee:
			# its own place round the target, so a pack spreads out
			var spot := mt.pos + Vector3(cos(e.slot_angle), 0, sin(e.slot_angle)) * (def.radius + 0.9)
			if can_stand.call(spot):
				e.goal = spot
		return
	e.chasing = false
	if def.auto_dmg <= 0.0:
		return
	var haste := 1.0
	for a in e.auras:
		haste *= a.haste
	e.auto_timer -= dt * haste
	if e.auto_timer <= 0.0:
		e.auto_timer = def.auto_interval
		damage(e, mt, def.auto_dmg, def.auto_type)


func _update_unit(u: Combatant, dt: float) -> void:
	if not u.alive:
		return
	if u.gcd > 0.0:
		u.gcd -= dt
	for k: String in u.cds:
		if u.cds[k] > 0.0:
			u.cds[k] -= dt

	for a in u.auras:
		a.t -= dt
		if a.tick_every <= 0.0:
			continue
		var src := unit(a.src_id)
		# Green Tide makes the Kelpwife's kelp work twice as fast
		var rate := 2.0 if a.id == "vine" and src and has_aura(src, "tide") else 1.0
		a.tick_timer -= dt * rate
		# a hair of slack, so rounding in the clock cannot cost an aura its last tick
		if a.tick_timer > 1e-6:
			continue
		a.tick_timer += a.tick_every
		if a.tick_dmg > 0.0:
			damage(src, u, a.tick_dmg, "magic", {"no_beam": true, "scaled": true, "tick": true})
		if a.tick_heal > 0.0 and src:
			heal(src, u, a.tick_heal, {"tick": true})
		if not u.alive:
			return
	u.auras = u.auras.filter(func(a: Aura) -> bool: return a.t > 0.0)

	if u.hero == null:
		return
	_trinket_tick(u, dt)
	var def := u.hero
	var c := u.cast
	var fast := held(u)
	if c:
		if u.moved or fast:
			u.cast = null
		else:
			c.t += dt
			if c.t >= c.total:
				u.cast = null
				var ab := def.abilities[c.ab_idx]
				var ct := unit(c.target_id)
				if _check_target(u, ab, ct, 5.0) == "" and not (ab.cost > 0.0 and u.res < ab.cost):
					_fire(u, ab, ct)

	if in_combat:
		gain(u, def.regen * dt * (2.0 if has_aura(u, "bloodrush") else 1.0))
	else:
		u.hp = minf(u.max_hp, u.hp + u.max_hp * 0.1 * dt)
		gain(u, u.res_max * 0.1 * dt if def.regen > 0.0 else -8.0 * dt)

	# auto-attacks go to the enemy target once it is in the fight
	var t := unit(u.target_id)
	if u.auto_timer > 0.0:
		var haste := 1.0
		for a in u.auras:
			haste *= a.haste
		u.auto_timer -= dt * haste
	var free := not fast and (def.role == "tank" or (u.is_player and not autoplay) or can_attack())
	if t and t.alive and t.team == "enemy" and t.engaged and u.cast == null and u.auto_timer <= 0.0 and free:
		if dist(u, t) <= def.auto_reach + t.radius * 0.5 and (def.auto_reach < 5.0 or sees(u, t)):
			u.auto_timer = def.auto_interval
			damage(u, t, def.auto_dmg, "phys")
			if def.id == "warden":
				gain(u, 2.0)


func _update_zones(dt: float) -> void:
	var before := zones.duplicate()
	var keep: Array[Zone] = []
	for z: Zone in before:
		z.t += dt
		var owner := unit(z.owner_id)
		if z.follow_id > 0:
			var with := unit(z.follow_id)
			if with == null or not with.alive:
				continue
			z.pos = with.pos
		if z.turn != 0.0:
			z.dir = z.dir.rotated(Vector3.UP, -z.turn * dt)
		if z.safe:
			if z.t < z.delay:
				keep.append(z)
			continue
		if z.t >= z.delay:
			if not z.went:
				z.went = true
				z.tick_t = z.every
				if z.dmg > 0.0:
					event.emit({"k": "boom", "at": z.pos, "r": z.r, "id": z.owner_id, "kind": z.kind})
					_burn(z, owner, z.dmg)
			if z.linger <= 0.0 or z.t >= z.delay + z.linger or (z.owner_id > 0 and (owner == null or not owner.alive)):
				continue
			z.tick_t -= dt
			if z.tick_t <= 1e-6:
				z.tick_t += z.every
				_burn(z, owner, z.linger_dmg)
			keep.append(z)
			continue
		if z.tied and (owner == null or not owner.alive or owner.cast == null):
			continue
		keep.append(z)
	# anything laid down while these went off
	for z in zones:
		if not before.has(z):
			keep.append(z)
	zones = keep


# Hurts every hero standing in a zone.
func _burn(z: Zone, owner: Combatant, amount: float) -> void:
	for h in heroes:
		if h.alive and z.holds(h.pos) and (not z.sight or owner == null or sees(owner, h)):
			damage(owner, h, amount, z.type, {"no_beam": true, "scaled": true, "zone": true})


## Hands each enemy cast that can be stopped to one party member, so two do not spend their
## interrupts on the same cast. The AI reads `cast.assignee`.
func _assign_interrupts() -> void:
	var casting := enemies.filter(func(e: Combatant) -> bool:
		return e.alive and e.cast and e.cast.interruptible)
	if casting.is_empty():
		return
	var busy := {}
	for e: Combatant in casting:
		if e.cast.assignee > 0:
			busy[e.cast.assignee] = true
	var kickers: Array[Combatant] = []
	for h in heroes:
		var ab := _interrupt_of(h)
		if h.alive and ab and h.cds.get(ab.id, 0.0) <= 0.0:
			kickers.append(h)
	var must_exists := false
	for e in enemies:
		if e.alive and e.engaged:
			for a in e.enemy.abilities:
				if a.importance == 2 and level >= a.min_level:
					must_exists = true
	casting.sort_custom(func(a: Combatant, b: Combatant) -> bool:
		return a.cast.importance > b.cast.importance)
	for e: Combatant in casting:
		var c := e.cast
		if c.assignee > 0 or c.total - c.t < 0.4:
			continue
		var free := kickers.filter(func(h: Combatant) -> bool: return not busy.has(h.id))
		# keep one interrupt back for a cast that must be stopped
		if c.importance == 1 and must_exists and free.size() < 2:
			continue
		var best: Combatant = null
		for h: Combatant in free:
			var ab := _interrupt_of(h)
			if dist(h, e) > ab.reach + e.radius * 0.5:
				continue
			if ab.reach > 5.0 and not sees(h, e):
				continue
			if best == null or h.last_interrupt < best.last_interrupt:
				best = h
		if best:
			c.assignee = best.id
			c.assigned_at = time
			busy[best.id] = true


func _interrupt_of(h: Combatant) -> AbilityDef:
	for ab in h.hero.abilities:
		if ab.interrupt:
			return ab
	return null


func _update_combat() -> void:
	for p in packs:
		if not p.engaged or p.cleared or p.units.any(func(u: Combatant) -> bool: return u.alive):
			continue
		p.cleared = true
		p.cleared_at = time
		event.emit({"k": "clear", "id": p.id})
		if p.boss:
			alert(p.lamp if p.lamp != "" else p.name + " is at rest")
			for l in lamps:
				if l.pack == p.id:
					l.lit = true
					l.lit_at = time
			_open_gates()
	in_combat = packs.any(func(p: Pack) -> bool: return p.engaged and not p.cleared)
	if not in_combat:
		_end_fight()
	if not endless and not packs.is_empty() and complete():
		finished = true
		return
	if not in_combat:
		# the fallen get up once the fight is over
		for h in heroes:
			if not h.alive:
				h.alive = true
				h.hp = h.max_hp * 0.4
				event.emit({"k": "revive", "id": h.id})
	elif heroes.all(func(h: Combatant) -> bool: return not h.alive) and _rising.is_empty():
		_wipe()


# A gate opens once every boss it waits for is at rest.
func _open_gates() -> void:
	if place == null:
		return
	for i in place.gates.size():
		var g: Dictionary = place.gates[i]
		if not place.shut.has(g.door) or not g.packs.all(func(id: int) -> bool: return packs[id].cleared):
			continue
		place.open_gate(i)
		if _paths:
			_paths.open_door(g.door)
		event.emit({"k": "gate", "id": i})
		alert("%s stands open." % g.name)


# Everyone is down: every pack in the fight goes back to its posts, healed, and the party
# starts again from the lamp it lit last.
func _wipe() -> void:
	var lamp := last_lamp()
	var back_to: String = lamp.get("name", "")
	alert("Driven back%s. The keepers return to their posts." % ("" if back_to == "" else " to " + back_to))
	zones.clear()
	for p in pillars:
		p.alive = true
	event.emit({"k": "pillars_up"})
	var from: Vector3 = lamp.get("pos", Vector3.ZERO)
	for p in packs:
		if p.engaged and not p.cleared:
			_reset_pack(p)
	in_combat = false
	_end_fight()
	for i in heroes.size():
		var h := heroes[i]
		h.alive = true
		h.hp = h.max_hp
		h.auras.clear()
		h.cast = null
		h.res = h.hero.res_start
		h.combo = 0
		h.target_id = 0
		h.has_goal = false
		h.pos = from + Vector3(-0.75 + (i % 2) * 1.5, 0, -0.75 + floorf(i / 2.0) * 1.5)
	event.emit({"k": "wipe"})


func _reset_pack(p: Pack) -> void:
	for u in p.units:
		if u.summoned:
			u.alive = false
			_units.erase(u.id)
			event.emit({"k": "despawn", "id": u.id})
	enemies = enemies.filter(func(e: Combatant) -> bool: return not (e.summoned and e.pack_id == p.id))
	p.units = p.units.filter(func(u: Combatant) -> bool: return not u.summoned)
	for u in p.units:
		u.alive = true
		u.hp = u.max_hp
		u.pos = u.home
		u.engaged = false
		u.chasing = false
		u.has_goal = false
		u.cast = null
		u.auras.clear()
		u.threat.clear()
		u.cds.clear()
		u.forced_t = 0.0
		u.pending = {}
		u.flags = {}
		u.target_id = 0
		u.busy = 0.0
	p.engaged = false


## Sandbox only: stands a pack back up at its posts, as it was before anyone touched it.
func reset_pack(p: Pack) -> void:
	_reset_pack(p)
	p.cleared = false
	event.emit({"k": "reset", "id": p.id})


func destroy_pillar(id: int) -> void:
	if id >= 0 and id < pillars.size():
		pillars[id].alive = false
	event.emit({"k": "pillar", "id": id})
