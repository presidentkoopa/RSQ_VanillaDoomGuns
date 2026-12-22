# Changelog

What this was, and everything done to it since. Newest first.

## 2026-12-22, from the Vanilla Doom set's first time in a headset (branch vanilla-doom)

- **Hinges and axles really turn where they should.** QuestZDoom 17.3 passes `ModifyBobPivotLayer3D` three numbers too many (hw_weapon.cpp 973): it is
  always told layer 0. The gun now remembers the layer from `ModifyBobLayer3D`, which is asked just before and told right.
- **PCVR: a hand is asked for by `AttackDir` / `OffhandDir`.** `AttackAngle` and `AttackPitch` are the bare controller's there (gl_openvr.cpp 2531), not
  the drawn gun's once two hands hold it: a pump could not be found. With the grip held on a pump gun, the hand has the pump.
- **A hand is measured from the body in the frame that drew it** (as RSVR_HandSync in BD22 VR). Walking read as 40 cm of hand a tic.
- Start With All Guns loads them all and fills the ammo; the button always lets a magazine go; a round out of a gun is never lost to the ammo limit.
- The free hand is held as the gun hand is; a support hand comes up from the elbow, and a wrist at its limit costs the solver.
- `Set(effects=)`: flashes, smoke, sparks, hits by surface, explosions, bigger sounds, and a Ballistics setting (None, Low, Max). `kit/fx.zs`.
- The check: `fresh` (a new game, nothing given), `moving` (from the side: nothing leaves the gun, barrels turn on their axle), `loud`. The robot's slow
  motion never worked (set before the game ran, it was put back to 1): there are now several pictures a tic. It holds a trigger as long as a finger does.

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
