# Art and sound

Everything here is a starter set: stand-ins from free packs and from a synthesiser, there to be replaced one file at a time. Figures and props are meant to give way to art made with the art guide's route (picture, Tripo, Blender, Mixamo, Godot). `voice/` is covered in [`../README.md`](../README.md).

## Credits

- Figures (`characters/`): KayKit Adventurers and KayKit Skeletons character packs by Kay Lousberg, [kaylousberg.com](https://www.kaylousberg.com). Licence CC0.
- Fourfold's own sculpted figures: every file in the table under Figures marked **sculpted** is made from scratch for the game by the scripts in `tools/art/sculpt/`, on the KayKit skeleton and with KayKit's CC0 clips (some of them adjusted). No other third-party art is in them.
- `props/lamp.glb` is made from scratch for the game by `tools/art/shapes/lamp.py`.
- Tollhaven's harbour town (`town/`): Fourfold's own, models and painted surfaces both, made from scratch by the scripts in `tools/art/town/`. Eight of the sixteen surfaces (cobble, flags, cut stone, deck, floorboards, planks, plaster and shingle) began as pictures made for the game with FLUX.2 klein. No other third-party art is in it.
- Room pieces (`kit/`): KayKit Dungeon Remastered by Kay Lousberg. Licence CC0.

- Sound effects (`sound/`), all CC0, from OpenGameArt:
  - [RPG Sound Pack](https://opengameart.org/content/rpg-sound-pack) by artisticdude: `swing_*`, `guard_2`.
  - [80 CC0 RPG SFX](https://opengameart.org/content/80-cc0-rpg-sfx) by rubberduck: `fire_*`, `spell_*`, `strike_1`, `strike_2`, `guard_1`, `death_*`, `stones_*`.
  - [100 CC0 SFX](https://opengameart.org/content/100-cc0-sfx) by rubberduck: `blow_*`, `boom_*`.
  - [50 RPG sound effects](https://opengameart.org/content/50-rpg-sound-effects) and [51 UI sound effects](https://opengameart.org/content/51-ui-sound-effects-buttons-switches-and-clicks) by Kenney: `strike_3`, `ui_click`.
- Fonts (`ui/fonts/`), both under the SIL Open Font License 1.1, whose text is beside them: [Almendra](https://fonts.google.com/specimen/Almendra) by Ana Sanfelippo and [Alegreya Sans](https://fonts.google.com/specimen/Alegreya+Sans) by Juan Pablo del Peral, Huerta Tipográfica.
- The interface (`ui/`), apart from the fonts, is Fourfold's own.
- Every other sound, and all the music (`music/`), is made by `tools/audio/make_audio.py`, to the recipe the first, TypeScript version of the game used.

CC0 asks for nothing; the credit is a courtesy. The KayKit figures still in use (Brother Krogg, Sister Velisse, Abbot Sulmar and the Brineling) are recoloured, re-geared and cut down to six clips by `tools/art/make_figures.py`.

## Figures: `characters/`

One `.glb` per hero and enemy. Which file belongs to whom is the table in `scripts/figures.gd`:

| Who | File | Look |
|---|---|---|
| The Gatewarden (`warden`) | `warden.glb` | **sculpted**: kettle helm, blue tabard with a tower on it, mace and round shield |
| The Lamplighter (`mender`) | `lamplighter.glb` | **sculpted**: teal hood and mantle over a bone robe, a street lamp for a staff |
| The Kelpwife (`bloomweaver`) | `kelpwife.glb` | **sculpted**: crown of kelp and coral, kelp shawl, a crook with the tide's light in it |
| The Wrecker (`duelist`) | `wrecker.glb` | **sculpted**: plum coat, spotted bandana, eye patch, cutlass and boarding axe |
| The Harpooner (`ranger`) | `harpooner.glb` | **sculpted**: yellow oilskins and sou'wester, a harpoon to throw and three on her back |
| The Chandler (`pyromancer`) | `chandler.glb` | **sculpted**: candles alight on his hat, umber coat, a caged candle on a staff |
| Drowned Porter (`brute`) | `porter.glb` | **sculpted**: a sea-chest roped to his back, brown habit, the abbey's great iron key |
| Penitent (`berserker`) | `penitent.glb` | **sculpted**: a wooden yoke with snapped chains, red bandages, two sickles |
| Brine Cantor (`hexer`) | `cantor.glb` | **sculpted**: violet habit and tall hood, a tuning fork for a staff, a hymnal |
| Tide Almoner (`shaman`) | `almoner.glb` | **sculpted**: broad green hat, green scapular, a bowl of glowing alms |
| Net-Brother (`archer`) | `net_brother.glb` | **sculpted**: blue hood, a net worn as a cloak, a bow that shoots barbed hooks |
| The Prior (`overseer`) | `prior.glb` | **sculpted**: mitre and dark cope edged in gold, the abbey's banner |
| Brineling (`hatchling`) | `brineling.glb` | Small bare skeleton |
| Brother Krogg | `krogg.glb` | Giant skeleton warrior, two axes |
| Sister Velisse | `velisse.glb` | Giant hooded skeleton in pale teal |
| Abbot Sulmar | `sulmar.glb` | Giant skeleton mage in dark gold, staff |

Tollhaven's cast, all **sculpted**:

| Who | File | Look |
|---|---|---|
| Drowned Deckhand (`deckhand`) | `deckhand.glb` | striped jersey, blue knitted cap, a belaying pin for a club |
| Tide Crier (`crier`) | `crier.glb` | mustard coat, tall hat with a red plume, great brass bell, the hours on a scroll |
| Shipwright's Mate (`mate`) | `mate.glb` | orange kerchief, pitch to the elbows, a shield of tarred boards, a caulking maul |
| Dredger (`dredger`) | `dredger.glb` | copper diving helmet, green oilskins, a four-fluked grapple and its chain |
| Mother Hask (`hask`) | `hask.glb` | bell of a skirt in netting, red headscarf, a lave net on two poles at her back, hauling hook |
| Exciseman Corrow (`corrow`) | `corrow.glb` | three-cornered hat, caped coat, brass scales on a beam behind him, ledger, a stamp for a hammer |
| Old Garrow (`garrow`) | `garrow.glb` | half a red boat on his back, leather apron, adze, a pot of burning pitch |
| The Keeper of the Light (`keeper`) | `keeper.glb` | a lighthouse in cloth, the lantern room for a head, a great snuffer |
| A net (`net`) | `net.glb` | a cone of open netting that the hero inside can be seen through; its clips are made by hand |

An enemy can still wear another's file: name that file for it in `scripts/figures.gd` and give it a colour to be washed with (`tint` in `rules/enemies.gd`).

### To replace one

Save your `.glb` over the file of the same name and let Godot import it. Nothing else changes. A figure must be:

- facing +Z, standing on the floor at the centre, and sized in metres (the art guide's scripts do all three);
- carrying clips named `idle`, `run`, `attack`, `cast`, `hit` and `fall`. Any that are missing are skipped. `idle` and `run` should loop (the `-loop` ending in Blender); `cast` is looped by the game whatever the file says.

A figure that borrows another's clips as an animation library called `shared` works too: the game looks for `run`, then `shared/run`. A hero or enemy with no file is drawn as the old grey capsule.

Each `.glb` has a `_colour.png` (`_colour.jpg` for the sculpted ones) beside it, which Godot writes when it imports the file; figures with glowing parts (eyes, a gem) have a `_glow.png` too. Commit them all, with their `.import` files. Godot names these pictures after the file and the image inside it, so the images in a `.glb` should be called `colour` and `glow` (the scripts in `tools/art/` do this). The sculpted figures' pictures are imported as lossy (`compress/mode=1` and `lossy_quality=0.7` in their `.import` files), and the figures without tangents, to keep the download small.

## Props: `props/`

Things that stand in a room. The lamp marks each of Tollhaven's sanctuaries, dark until its boss is at rest.

| Prop | What |
|---|---|
| `lamp.glb` | Sanctuary lamp: carved stone pedestal, brass lantern, teal glass and a candle, 1.2 m tall, two materials (the glass is see-through), no clips |

## Tollhaven: `town/`

The harbour town has its own look, laid by `scripts/town/`. `Town` dresses the level that `LevelBuilder` makes solid, and nothing it adds blocks the way: what looks solid stands against a wall, on a pillar or off the floor. `town_layout.gd` says, as plain tables, what each room's floor, walls, fronts and furniture are and what is out in the water, so moving a barrel is one line.

| File | What |
|---|---|
| `common.glb`, `market.glb`, `nets.glb`, `custom.glb`, `yards.glb`, `light.glb` | about 155 models, one mesh each, known by name: quays, walls, house fronts, stalls, boats, wrecks, the lighthouse |
| `surfaces.png` | sixteen painted surfaces in one sheet, imported as a texture array: planks, cobbles, plaster, shingle and so on |
| `cutouts.png` | nets, weed and painted signs, with holes |
| `noise.png` | soft noise for puddles, mist, waves and wear |

The light is worked out in the shaders (`shaders/town/light.gdshaderinc`) rather than by the engine's lights. `TownGround` paints one picture of the town from above, with lamplight, moon shade and nearness to land in it, and every surface reads that, so a hundred lamps cost what one does. `TownWeather` blends each quarter's colours into the next as the party walks, turns the lighthouse's beam (and lays it where the rules say the Keeper's Beam is), and puts the lights out when the Keeper does. `TownMotes` has the embers, smoke, drips, dust and gulls.

Surfaces are kept a middle grey, because the game gives each its colour, and a floor's dark parts are taken for its gaps. `tools/art/town/studio.py` brings a seamless picture to that from any colours and puts it in `tools/art/town/painted/`; `textures.py` uses what is there and works out the rest itself. Floors laid in rows (`slide_a` in `town_layout.gd`) slide each row of tiles past the last, so that no pattern shows across a room.

To change a model, edit its function in `tools/art/town/` (one file a quarter) and build its set again, then look at it:

```sh
pip install bpy==5.2.5 numpy pillow
python tools/art/town/build.py game/assets/town market   # a few seconds a set; no name builds everything
python tools/art/town/textures.py game/assets/town       # the painted surfaces, about a minute
godot --headless --path game --import
xvfb-run -a godot --path game --rendering-driver opengl3 --resolution 1440x810 -s tests/tools/tour.gd -- /tmp/look tollhaven H 100,112,14 show=stall_fish
```

## Room pieces: `kit/`


`scripts/level_builder.gd` lays each rectangle of floor and wall in a level's description with these pieces, stretched a little so they fit exactly:

| Piece | Used for |
|---|---|
| `floor_tile_large` | floors, and the tops of thick walls |
| `wall` | walls 1.5 m and taller |
| `barrier` | lower walls: the kerb along the front |
| `pillar` | pillars |
| `box_large` | small square blocks: the sandbox's crate |
| `torch_mounted`, `banner_*` | hung along back walls, for show |

All of them are painted from one image, `dungeon_texture.png`. To swap a piece, save a `.glb` of the same name with one mesh in it that uses the same image; to change the whole look, replace the image. Without the folder the level is drawn as grey boxes on a metre grid (also the `dressed` switch on the `Level` node).

## The interface: `ui/`

Everything the menus and the display during a run are drawn with. The look is "the Harbourmaster's
table": tarnished brass, slate, leather and chart paper by lamplight. Apart from the fonts it is all
Fourfold's own, made by the scripts in `tools/art/ui/`, which run on Python with `bpy`, `numpy`,
`pillow`, `scipy` and `opencv-python-headless`:

| Folder | What | Made by |
|---|---|---|
| `ui/icons/` | a painted picture of every ability, effect, trinket, set piece, legendary and kind of weapon and armour | `icons.py <work folder> game/assets/ui/icons [names]` (shapes and light in `icon_kit.py`) |
| `ui/frames/` | the frames, buttons, bars and rims, drawn at twice the size they are shown | `frames.py game/assets/ui/frames` |
| `ui/glyphs/` | the small white signs | `glyphs.py game/assets/ui/glyphs` |
| `ui/portraits/` | a likeness of each hero and enemy, taken from its figure in the game | `game/tests/tools/portraits.gd`, then `portraits.py` (both say how). Take them again when a figure changes |
| `ui/scene/` | the harbour behind the menus, its light painted into its textures | `harbour.py game <work folder>`; the cloud and the ripples are `noise.py` |
| `ui/scene/chest.glb` | the chest that opens after a run | `chest.py game/assets/ui/scene` |
| `ui/art/` | the two dungeons' pictures, the title and the sheet of paper | `harbour.py cards <work folder>`, `logo.py`, `sheet.py game/assets/ui/art` |
| `ui/fonts/` | Almendra Bold for headings, Alegreya Sans for everything else | see Credits |

New pictures come in with the engine's usual import settings, which are too heavy for the web: run
`tools/art/ui/import_settings.sh` once and import again. `ui/kit.gd` is the one place that knows
where each picture is; `tests/test_look.gd` fails if an ability, an item or an enemy has none.

## Sound effects: `sound/`

A sound is a file named after what happens. Where there are several takes (`swing_1`, `swing_2`, `swing_3`) one is picked at random. The table at the top of `scripts/sound.gd` lists every sound, how many takes it has and how loud it is played; the table under it says which hero ability makes which sound.

| Sound | When |
|---|---|
| `swing`, `shot`, `fire`, `spell` | a hero's attack, by kind (yours louder than the party's) |
| `guard`, `surge` | a defensive ability; a great cooldown |
| `heal` | a heal of yours lands; bigger heals ring higher |
| `dispel`, `interrupt`, `revive` | as named |
| `strike` | your hit lands on an enemy in reach |
| `blow` | a hero takes a heavy hit; quietly, any hit on you |
| `death`, `fallen` | an enemy dies (deeper for big ones); a hero falls |
| `chant` | a drowned monk casting something you can stop, pitched by who sings |
| `toll` | a boss's warning |
| `boom`, `stones` | a marked area lands; a pillar comes down |
| `clear`, `lamp`, `wipe` | a room cleared; a boss down and its lamp lit; the party driven back |
| `ui_click` | any button on a screen |

### To replace one

Save a `.wav` or `.ogg` over the file of the same name (if you change the ending, delete the old file). To add a take, add the file and raise `takes` in `scripts/sound.gd`.

## Music: `music/`

One loop plays at a time and fades into the next: `calm_N` while wandering, `fight_N` in a fight and `boss_N` for a boss, where N is the part of the abbey (0 the Sea Gate, 1 the Infirmary, 2 the Nave). The menus play `calm_0` quietly. `tide_bell` is struck every 3.2 seconds in the last two minutes of the clock. The music drops while anyone is speaking.

To replace a loop, save a `.wav` or `.ogg` of the same name; the game loops it whatever its length. `scripts/music.gd` has the loudness and the fade time.

## To build the starter set again

The packs are not in the repo. Clone them once (about 70 MB together):

```sh
mkdir -p ~/fourfold-art/kits && cd ~/fourfold-art/kits
git clone --depth 1 https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 kaykit-adventurers
git clone --depth 1 https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Skeletons-1.0 kaykit-skeletons
git clone --depth 1 https://github.com/KayKit-Game-Assets/KayKit-Dungeon-Remastered-1.0 kaykit-dungeon
```

Then, from the repo root (Blender 5.2):

```sh
blender -b -P tools/art/make_figures.py -- ~/fourfold-art/kits game/assets/characters
blender -b -P tools/art/make_kit.py -- ~/fourfold-art/kits game/assets/kit
godot --headless --path game --import
```

Who wears what, in which colours and at what height, is the `CAST` table at the top of `make_figures.py`; add names after the folders to build only those figures. Only `krogg`, `velisse`, `sulmar` and `brineling` still come from it: name them, or the old stand-ins go back over Fourfold's own.

The lamp is built from shapes by `tools/art/shapes/lamp.py`, with Blender run as a Python module (`pip install bpy==5.2.5 numpy pillow`, Python 3.13).

### The sculpted figures

`tools/art/sculpt/` makes a figure the way a sculptor would, but in numbers. `sdf.py` adds, cuts, wraps and melts together solid shapes described by distance; `body.py` has the parts most figures share (heads, hands, sleeves, boots, barnacles, rope); `cast_*.py` holds the figures themselves; `build.py` turns one into triangles, binds it to the KayKit skeleton with its proportions changed to suit, makes the hanging parts swing, and has `paint.py` paint its texture from the sculpture (light from above, dark creases, worn edges, rust, weed).

```sh
pip install bpy==5.2.5 numpy scipy scikit-image xatlas pillow          # Python 3.13
python tools/art/sculpt/build.py ~/fourfold-art/kits /tmp/figures hask corrow   # about a minute each; TEX=512 for a quicker look
xvfb-run -a godot --path game --rendering-driver opengl3 --resolution 1600x1000 -s tests/tools/figure_sheet.gd -- /tmp/figures/hask.glb /tmp/hask.png
cp /tmp/figures/hask.glb game/assets/characters/ && godot --headless --path game --import
```

`tests/tools/figure_sheet.gd` draws one sheet of a figure from its file, near and at the game's angle, in each clip. `tests/tools/fight.gd` puts the party in front of one of Tollhaven's packs, to see figures in a real fight.

For the sounds, download and unzip each pack named under Credits into a folder of its own in `~/fourfold-art/kits/audio/` (`artisticdude-rpg`, `oga-80-rpg-sfx`, `oga-100-sfx`, `kenney-rpg`, `kenney-ui`), then:

```sh
python3 tools/audio/make_audio.py            # everything; about ten seconds
python3 tools/audio/make_audio.py heal calm_1  # or only the sounds named
godot --headless --path game --import
```

It needs only Python 3. Which recording becomes which sound is the `PICKS` table at the top of the script; the made sounds and the music are functions further down. Without the packs it makes only what it synthesises.
