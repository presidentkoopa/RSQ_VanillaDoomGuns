# Changelog

What this was, and everything done to it since. Newest first.

## Forge², 21 December 2026

Directed by presidentkoopa, coded by Claude.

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
