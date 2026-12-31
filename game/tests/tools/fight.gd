extends SceneTree

# A developer tool, not a test: puts the party in front of one pack of Tollhaven, everything
# before it already laid to rest, and lets the AI fight it, for --write-movie. From the repo root:
#   godot --path game -s tests/tools/fight.gd --write-movie "$PWD/build/shots/f.png" --fixed-fps 10 --quit-after 300 -- 8 3
# The last words are the pack (Mother Hask is 8, Corrow 16, Garrow 20, the Keeper 25) and the level.

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var n := int(args[0]) if args.size() > 0 else 0
	Run.choose("pyromancer")
	Run.chosen_level = int(args[1]) if args.size() > 1 else 3
	Run.place = args[2] if args.size() > 2 else "tollhaven"
	Run.autoplay = true
	Run.rng_seed = 4
	var main: Run = load("res://scenes/run.tscn").instantiate()
	main.endless = false
	root.add_child(main)
	_begin(main, n)


func _begin(main: Run, n: int) -> void:
	await physics_frame
	for i in main.combat.packs.size():
		if i != n:
			for e: Combatant in main.combat.packs[i].units:
				main.combat.damage(main.player.c, e, 999999.0)
	var pack: Dictionary = main.level.def.packs[n]
	var to: Vector3 = pack.center - pack.pull_from
	var at: Vector3 = pack.center - to.limit_length(13.0)
	for i in main.combat.heroes.size():
		var c: Combatant = main.combat.heroes[i]
		main.unit_of(c.id).place(at + Vector3((i % 2) * 1.6 - 0.8, 0, (i / 2) * 1.6 - 0.8))
		c.pos = at
