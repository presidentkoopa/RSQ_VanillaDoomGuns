# Changelog

What this was, and everything done to it since. Newest first.

## 2026-12-22, 14:45: no bridge, no doom2.wad or no parent mod: no work

**For every lane: this will stop you when you pull.** `forge2/ready.py` stands before `forge2.gun`, `once`, `check` and the kits' sheets. The bridge to his PC must have answered in the last 12 hours, the real `doom2.wad`
must be there (Freedoom does not count, and `setup.sh` no longer fetches it), and a set must say what mod it stands on: `Set(needs=[<pk3>])`, or `needs=[]`. `python -m forge2.ready` says what is missing. The rig check loads the parent mod under the set.

## 2026-12-22, midday: attachments, scopes, and a kit for every mod

**For every lane: pull and rebuild.** Nothing in a design has to change.

- **Attachments**: seven places on a gun, attachments as things of their own, packs that fit any set. [How](docs/ATTACHMENTS.md).
- **Scopes** with a live picture, and **sights whose mark floats** at the target. A lit sight's glass used to hide what stood behind it: gone in a rebuild.
- **Glow that moves**: `Gun(alive='pulse' | 'flow' | 'crawl')`.
- **The clean finish shades what leaves the gun by itself**: magazines came out of the well black at the top. Guns with `materials='worn'` never had it.
- **A kit for each mod** (`forged/mods/<mod>/`): its own parts, surfaces, carving and attachments, from its own pictures. [The brief](docs/MOD_KIT_BRIEF.md).
- **Every gun is forged now.** The check fails one that is not, or whose picture is under 4096 (`Set(plain='why')` where the owner allowed it: Vanilla Doom).
- **Builds do not start the game any more.** `python -m forge2.once <out>` is one launch for a whole set; the long check is `--full`.
- **Lighter versions**: `python -m forge2.lighter set.pk3` writes a Medium and a Low beside a finished set. The metal, roughness and shine maps of a 4096 gun are 2048.
- `Set(start='every')` for a build to try guns with. `start=True` does nothing now.
- Every render is kept (`renders/<day>/`), and `python -m forge2.keep zip out.zip` makes one zip with a page to look through.

## 2026-12-22, 12:30: blasts, light, and what effects cost

- **The rocket's blast is a quarter of what it was**, to look at and to draw, and the BFG's under half. (`Blast()` in `kit/fx.zs`)
- **Rockets, plasma and the BFG ball light the floor under them; the ball lights the walls it passes and throws lightning at them.** It is a picture lying on
  the surface (`@P@_Glow`), so it shows with the engine's lights off, and a real light too for those who have them on. Any set with `Set(effects=...)` gets it.
- **A ceiling on the whole air:** `Puff()` prices each particle by how much of the view it covers.
- **`tests/fx_cost.py`** measures it for any set. Numbers, and what to cut next: [docs/EFFECTS_COST.md](docs/EFFECTS_COST.md).
- **[What the Vanilla Doom set taught us](docs/LEARNED_IN_HIS_HANDS.md)**: 38 points. Read it before handing him a gun.

## 2026-12-22, 09:00: the Vanilla Doom set's fixes, on main

**For every lane: pull and rebuild.** Nothing in a design has to change. A set that asked for `<prefix>_start` in a script now asks for `<prefix>_begin` (0, 1 or 2).

- **The avatar's gauntlets are back on the guns.** `kit/one.zs` had lost its states `PartHand` and `PartOff`: with RSQ Avatar's body on, every gun hung in the
  air. The check now looks for every state a gun is asked to show (`whole`).
- **One hand, smoother:** a hand's picture changes half way through its move, so closing fingers do not flash black; the shadows between them are never pure black.
- **A gun is put away whole**, its hand and magazine on it to the last tic; it used to sink bare. The check looks half way down.
- **What a new game gives is not a setting.** Doom's start; `_begin` is now the robot's own `_begin_test`. A `menu.json` may have a page of its own for the list of guns (`page: guns`).
- **What falls out of a gun lies on the floor** (`@P@_Dropped`): a dead missile is put back into it by the engine unless `bNoInteraction` is set.
- **A magazine is home at the mouth of the well** (6 cm short of it, times the assist; caught within 11 cm): BD22's 60% of the way still had controllers hitting.
- **Magazines that keep their rounds** (`_keepammo`, on by default): they glow by how many, and are picked up by hand or by walking back over them.
- **Two guns:** `Gun(twin=True)`. The kit works in either hand; alt fire takes the second one out. (`kit/twin.zs`)
- **A hand on the slide:** `grips=dict(slide=Grip(..., **OVER))`. It clamps on and rides. UNDER turned over: his idea.
- **Reload forgiveness is BD22 VR's** (`rsr_assist.zs`): caught within 8 cm and 60 degrees, home at 60% of the way, all scaled by the assist.
- **What grabs ammo is one button**, not that one or the trigger.
- **A fist is one solid model** (`FIST`): build on its measured fingers. No pose in the game.
- **`Set(menu='menu.json')`**: the options page's words, order and defaults in one file. `examples/vanilla/with_avatar.py` puts RSQ Avatar in the pk3.
- **Tubes have holes.** `lathe` closes both its ends: a profile that starts at a radius is a solid disc there. A bore is a `cut`. (Super shotgun, rocket launcher.)
- **Loaded rounds are seen one by one** in a double barrel and in a drum (`Gun(chambers=5, spin=...)` on a gun that does not break open): draw one round, the kit fills the rest.
- **Shells slide in**, and any part of what the hand holds counts as touching the port, not only its tip.
- **Fire Rate** (`_rate`, unlocked by default): a one-shot-a-pull gun is ready when the trigger is let go; a pump gun fires as soon as it has fed.
- **A reload switch for each gun** (`_rl_<gun>`; `Gun(reloads=False)` starts it off).
- **No stand-in for the empty click**: silent unless the set brings one. `<gun>/up` and `<gun>/dry` in a set's effects are its own. Alt fire opens revolvers only.
- **The saw** is one engine sound whose pitch drops as it bites.
- Two robots can build the test rig at the same time.
- **Start With** (`_begin`: Pistol, Pistol and Shotgun, Every Gun) instead of Start With All Guns. `Set(start=False)` starts with the pistol.

## 2026-12-22, from the Vanilla Doom set's first time in a headset

- **Hinges and axles really turn where they should.** QuestZDoom 17.3 passes `ModifyBobPivotLayer3D` three numbers too many (hw_weapon.cpp 973): it is
  always told layer 0. The gun now remembers the layer from `ModifyBobLayer3D`, which is asked just before and told right.
- **PCVR: a hand is asked for by `AttackDir` / `OffhandDir`.** `AttackAngle` and `AttackPitch` are the bare controller's there (gl_openvr.cpp 2531), not
  the drawn gun's once two hands hold it: a pump could not be found. With the grip held on a pump gun, the hand has the pump.
- **A hand is measured from the body in the frame that drew it** (as RSVR_HandSync in BD22 VR). Walking read as 40 cm of hand a tic.
- Start With All Guns loads them all and fills the ammo; the button always lets a magazine go; a round out of a gun is never lost to the ammo limit.
- The free hand is held as the gun hand is; a support hand comes up from the elbow, and a wrist at its limit costs the solver.
- `Set(effects=)`: flashes, smoke, sparks, hits by surface, explosions, bigger sounds, and a Ballistics setting (None, Low, Max). `kit/fx.zs`.
- The check: `fresh` (a new game, nothing given), `moving` (from the side: nothing leaves the gun, barrels turn on their axle), `loud`.

## 2026-12-22: a window, and Windows (branch `gui`, not seen on the owner's PC yet)

- **The Bench, first piece**: drop a mod in, its weapons go on a shelf; draw round the parts of a sprite and they turn solid as you draw, with a view from above for the widths.
  It writes a `weapon.py` a lane can carry on from. `tests/run_gui.py`.
- `solids.outline()`: a closed line, smooth, with real corners where you say.
- **`gui/`**: an installer, and a window with one button that makes the Webley start to finish with no internet. [How](gui/README.md).
- The forge runs in Windows Python. The grip solver's library comes ready made for it (`forge2/fast`), and the letters the engraver uses travel with the forge
  (`forged/kit/fonts`), so they are the same on every machine. On Linux nothing it makes has changed.

## 2026-12-22, morning: parts, carving and a scout

- **The parts bin** (`forged/kit/bin.py`): 49 parts by name and size. Barrels, pierced jackets, muzzle pieces, revolver cylinders, seven sights, seven screws, triggers, hammers,
  springs, chain, straps, buckles, magazines, drum, pan, rounds, rail, bolt, grip. And cutters for a part of your own: fins, vents, knurling, flutes, slots.
- **Carving for places** (`forged/kit/carving.py`): temple frets, sun stone, glyphs of two kinds, serpents, maps, compass, runes that spell, plaits, knots, waves, clouds, skull,
  web, church arches, stencil, maker's plate, circuits, hazard stripes. No Latin.
- `engraved(..., paint=True)`: what is let in is paint and not metal. `proud='own'`: what stands up is the material's own colour (stone, gold, wood).
- **The scout** (`forge2/scout.py`): give it a mod and it lays out every weapon with its frames, the first level that has it and what that place is built of, the walls used most,
  and the colours. `tests/run_scout.py`.

## 2026-12-22: showpieces that work, and a look for every mod

**For every lane: pull and rebuild.** Nothing in a design has to change.

- **A QuestZDoom 17.3 fault worked round.** It asks a gun which point a part turns about and hands over the wrong values, so hinges and turning parts swung about
  the wrong place. Every set built before today with a gun that breaks open, or a part that spins, has it. A rebuild cures it. (`kit/gun.zs`, `ModifyBobLayer3D`.)
- **`Gun(forged='folder', wears=...)`**: a whole working gun on a forged body, with the kit's hand, reload, tricks and options. `examples/venturous/webley_gun.py`.
- **Revolvers**: `Gun(chambers=6, works='break')`. The cylinder goes round one chamber a shot, breaking it open throws out what was fired and nothing else, a speedloader
  fills it, only an empty one drops open on a snap, it twirls, and a palm sends the open cylinder round.
- **Look packs** (`forged/kit/packs.py`): a part says what it is for (`@frame`, `@grip`), the pack says what that is made of. War, marines, uac, grave, ruins, royal.
- **25 more materials**: phosphate grey, chipped paint in eight colours, polymer, bakelite, beech, ebony, dug-up bronze, black iron, sandstone, basalt, jade, turquoise, marble,
  bone, copper. `python -m forge2.forged.samples` puts the whole shelf on one sheet.
- **An engraver** (`forged/kit/ornament.py`): scrolls, leaves, letters, borders, chequering, cut into any material and filled with gold.
- **The bar** (`forge2/bar.py`): a forged weapon is measured against the Castlevania weapons in `forge2.check`, and a plain one fails. Quick guns are only told.
- **The robot has its own clock** (`robot/clock.c`). Slowing the game down never worked: this engine ignores the setting. Now drawing takes no game time, so no pull of the
  trigger is lost on a slow machine, every run is the same, and checks are quicker.
- **From the Vanilla Doom lane:** guns with a past (`materials='worn'`), wrist tricks, punching, True Bullets, an options menu, a longer check, avatar hands (those not tested here).
- **The glove** has no skin shining through its seams.
- **Parts lit apart** (`APART` in a look): what is hidden while a gun is shut is no longer black when it opens.
- **Orders for the PC** (`forged/bridge/order.py`): asks only for what is missing or out of date, twice is harmless, and takes back only what matches.

Tested: the nine Vanilla Doom guns rebuilt on it, 301 checks and none failed; the forged Webley; the UAC rifle; the repo's tests.
One mark is still not met, as before: under a lamp close by, shine lands on the rifle's polymer stock nearly as much as on its metal (`docs/MATERIALS.md`, mark 5).
Not tested: a headset, avatar hands.

## 2026-12-22: one hand, one forge

- **The one hand** (`forge2/onehand.py`, `kit/extras.zs`). A set carries one boned hand (two small files, right and left) and every grip is a
  named clip in it. Fingers move from grip to grip, to the trigger and shut on squeeze, at the headset's own rate, in stock QuestZDoom 17.3.
  Rebuild a set to get it: nothing in a design changes. `main` must be a right hand grip and `support` and `mag` left ones, as they always were.
  Tested with the UAC rifle: 6 checks of 6 pass, the hand lands where the frozen one did (0.17 of 255 apart).
- **The studded bracer is Castlevania's only.** `hands='glove'` (as before) and `'bare'` have nothing on the wrist. `'bracer'` has to be asked for.
- **One forge** for forged weapons, not a copy a weapon: `forge2/forged/README.md`.
- **Wear is felt along a surface**, not through it: thin walls no longer come out worn all over.
- **The robot's** rig bends boned models
  (`forge2/robot/nestedmap.c`: the headless build dropped them; the real builds do not).
- Known: a magazine in the hand is dark at its top, because it is painted while it sits in the gun. It was before, too.

## Forge², 21 December 2026

Directed by presidentkoopa, coded by Claude.

- **Gun grips: faster, and a bad one says so** (22 December). For every lane making guns:
  - Seating a hand takes 1 to 5 s where it took 17 to 66 (`forge2/fast`, C, built by itself; without a compiler it runs as before).
    The answers are the same to the last digit, so no gun changes.
  - Each hand is judged (`forge2/grips.py`): palm on it, thumb round it and with room, fingers round it, trigger reached, nothing sunk,
    forearm. "5 of 5 fingers" passed a fist beside the grip. A bad one prints `BAD GRIP` and why, and fails `forge2.check`. The build
    goes on; `Gun(strict=True)` stops it.
  - `Set(letters='BG')`: two sets loaded together whose prefixes start with the same two letters drew each other's guns. Give one of
    them its own. A set that says nothing keeps the letters it had. `gun.other_letters('RSVP')` offers a pair.
  - `tests/run_grips.py`: five good grips, four bad ones, and the C against the Python.

- **A worn finish, True Bullets, and guns measured against Doom's own** (the Vanilla Doom set).
  - `Set(materials='worn')`: `forge2/patina.py` gives a gun a life, worked out from where it is held, where it burns and where its screws
    are. `docs/MATERIALS.md`.
  - True Bullets, from BD22 VR: a shot can fly instead of landing at once. One loop flies every round, with no actor for each, and the
    engine draws its glow (`kit/bullets.zs`).
  - The options page is laid out as BD22 VR Weapons', with a Test and Debug page, a default on every row and an icon.
  - Doom 1: a set brings its own reload sounds there, and no super shotgun.
  - `tests/run_doom.py` shoots Doom's own guns and a set's on the same range and compares rate, damage, pellets and spread.
- **Material maps.** `Shop.finish(maps=True | 'keep')` writes normal, roughness, metal, ao, specular and glow beside the picture;
  `maps=True` makes the picture base colour alone. Grain per material in centimetres (`smooth.GRAIN`), what is metal (`smooth.METAL`,
  `ON_METAL`), a lamp in `view.draw`, and `--materials shine` for a gun set with its own small shader. Off unless asked for.
  New materials: leather, paper, cloth. `docs/MATERIALS.md`.

### Hands on things that are not guns
- `python -m forge2.hold out props.py`: five kinds of hold (pinch, bail, wrap, palm, edge) on any object, each with a check written
  as code, and two hands on one object. Proved on stand-ins: a lamp, a book, a key, a matchbox, an orb, a candle.
- A new kind in the contract, `prop`: no muzzle, no trigger, holds in place of grips.
- `<name>.vrhold` for VRealms: metres, its own hand frame and joint turns. [How it all works](docs/HOLDS.md).
- **A live solver** (`forge2/live/vrgrab.c`, plain C): closes the hand from wherever it grabs, under 1 ms at the middle, and says no when
  nothing would be held. `python -m forge2.live` writes the hand, each object's distance grid and 1,000 test vectors.
- **Parts a finger works** (`forge2/work.py`): a dial with clicks, a book's two covers, a matchbox tray. A hand rides the part, or a
  thumb follows it, and the finger is measured on the part at 13 stages of its travel.
- **Hands on a finished model** (`python -m forge2.model out lamp.glb --size 0.33`): GLB, OBJ, IQM, MD3. Holds marked in the model
  are used; with none, up to three are proposed from its shape and checked.
- `forge2.fit` reads the sign of the MODELDEF scale. A gun shown in a mirror (a positive scale, as Vanilla+) gets each hand made as the
  other hand, so it shows as the right one. The Vanilla+ example hands are rebuilt.
- The test pistol still rebuilds byte for byte.

### The repo
- Renamed from `blender-cubekit` to **Forge²**.
- The older cube tool moved, whole and unchanged, into `cubekit/`. The top of the repo is only Forge² now.
- New readme with renders, a page on [how it works](docs/HOW_IT_WORKS.md), a page on [where it stands](docs/HANDOFF.md), and this list.

### One command
- `python -m forge2.gun design.py -o out` goes from a design to a tested pk3: model, hands, scripts, sounds, menu, pack, checks.
- **A gun kit** (`forge2/kit/`): hands on the controllers, parts that slide smoothly, recoil, casings, reload by hand, by button or automatic.
  The rifle was rebuilt with it. Pump shotguns and pistols are written and not tested.
- **Checks** (`forge2/check.py`): the robot shoots, empties and reloads the gun, and any failure stops it being handed over.
- [The recipe](docs/RECIPE.md): from a picture to a finished weapon, step by step, for an agent.

### A robot that plays the guns
- Two scripted hands in the real QuestZDoom 17.3, with nobody in the headset. They shoot, change magazines and rack the handle.
- It reads the gun's own state, hears which sounds play, measures where shots land, and takes pictures.
- On its first day it caught a trigger that would not let go, a muzzle flash nobody could see, and a sight that did not match the shot.

### Smooth metal
- Before this every model was cubes. `forge2/smooth.py` builds real metal and plastic: plates, turned parts, cut-outs, screws, rails,
  lettering. It bevels, unwraps and paints them, with wear on the edges and shadow in the corners.
- A gun's darks and lights are matched to the drawing it came from.
- First gun: the UAC rifle, from a pickup sprite 113 pixels long. About 32,700 triangles; bolt, charging handle, magazine, trigger and
  selector all move.

### Hands
- **They find their own grip.** Give the tool a gun and it closes each finger until it touches, puts the index finger on the trigger and the
  thumb round the far side. Nobody poses them.
- **Cube hands** first, then a **detailed hand** with knuckles, tendons, veins and nails, then that hand as a light game model of 7,600
  triangles with its detail in one picture.
- Two looks: a studded leather bracer, and a black fingerless glove.
- The gun's own shadow is painted on the hand that holds it.
- Hands for guns that already exist, from their own model files. First tried on three Vanilla+ guns.

### Weapons with moving parts
- A weapon is made from a sprite or a design, with every moving part separate and run through its whole travel to see that it hits nothing.
- Six Castlevania weapons, from drawings as small as 31 pixels.

### Mods made with it so far
- The [Castlevania](https://github.com/presidentkoopa/RS_Castlevania) VR set: axe, dagger, cross, holy water, bible, stopwatch and whip.
- The Brutality Rifle: one gun, reloaded by hand.

Both run in QuestZDoom on a test machine. Neither has been in a headset yet.

## Sprites to cubes, 16 December 2026

By presidentkoopa.

- `forge_sprite.py`: a cube model from one side-view sprite, proven on the Golden Souls cannon.

## Where it started: Voxel CubeKit, 3 October to 6 December 2026

By [Tefa](https://github.com/TefMeister/blender-cubekit). This repo is a fork of it.

- A Blender add-on (up to 0.20.0) for building and painting models out of cubes by hand.
- The first Forge: cube models in three cube sizes, built by a script.
- Carved scratches and wear, and an exporter for GZDoom.

It made cube models. It had no hands, no moving gun parts, no smooth shapes, and nothing that ran in a game to test them.
