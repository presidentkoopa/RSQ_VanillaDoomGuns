# Changelog

What this was, and everything done to it since. Newest first.

## Forge², 21 December 2026

Directed by presidentkoopa, coded by Claude.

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
