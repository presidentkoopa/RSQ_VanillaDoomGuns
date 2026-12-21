# Where Forge² stands

Written 2026-12-21. Read this, then [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

Forge² builds VR weapons with moving parts and closes hands on them. The code folder is `forge2`; the name is written Forge².

## What works

- **Cube weapons** from a design or a sprite, straight to MD3 (`forge2/make.py`, `grid.py`).
- **Smooth metal weapons** (`forge2/smooth.py`): plates, turned parts, cuts, screws, lettering; bevelled, unwrapped and painted. The UAC
  rifle on the front page is one.
- **Hands** (`hand.py`, `gamehand.py`, `bake.py`): found from the gun's own shape, bare with a studded bracer or in a black fingerless glove,
  painted with the gun's own shadow on them.
- **Hands on guns you already have** (`fit.py`).
- **One command** (`gun.py`, `kit/`, `check.py`): a design to a tested pk3. See [the recipe](RECIPE.md).
- **The test robot** (`robot.py`): two scripted hands in the real QuestZDoom 17.3 on this machine. They shoot, reload, listen for sounds,
  measure where shots land and take pictures.

Two mods made with it have run in QuestZDoom: the Castlevania VR set and the Brutality rifle. Neither has been in a headset yet.

## What the owner has said (presidentkoopa)

- QuestZDoom comes first. The tool is for UZDXREMA too, later.
- Hands must be uniform across every weapon set. When a set that already has hands is redone, its current hands stay as an option.
- The studded bracer is right for Castlevania and out of place elsewhere; the gloves are for everything else.
- The goal: point an agent at an image and get a finished VR weapon back.

## Next

1. **The Vanilla Doom weapon set, now.** Everything about it is in [VANILLA_DOOM.md](VANILLA_DOOM.md).
2. After it, the other sets one at a time, each when he says so. He likes the idea of rebuilding them all with hands and moving parts.
   Brutal Doom 22 and Project Brutality also need revolvers, a belt-fed gun with a lid, an under-barrel launcher and a gun in each hand.
3. A hand style option in each set: current, cube, detailed.

## Things that cost time once

- **Parts are MD3 surfaces, not bones.** UZDXREMA's hand-driven part calls do nothing on a rigged IQM.
- **`.parts.zs` and `.vrhandpose` are for UZDXREMA only.** Stock QuestZDoom has neither. Its sets move parts by swapping
  models and layers, and already have a full hand reload; use theirs.
- **The left hand** is solved as a right hand on a mirrored gun. For finger poses, left is right with x and y negated.
- **Passing the checks is not the same as looking right.** Twice a wrong hold passed every check of its day: a thumb along
  the near side, and support arms coming from above. Both are checks now. Look at every picture.
- The thumb needs two movements at its base (across the palm, and open away from it), and the trigger finger needs to angle
  up a little. Without them a rifle can have the trigger or the thumb, not both.
- One gun model unit is one hand centimetre for the RSQ sets at Scale 1.35. Work this out again for any set drawn at another
  size.
- **QuestZDoom reads finger touch and passes on almost none of it.** Its input code sees fingers resting on the trigger,
  stick and buttons, but only the thumb rest reaches the game, as a spare key. Hands on stock QuestZDoom can follow grip and
  trigger presses, not resting fingers.

## Known faults

- Each cube hand is about 21,000 triangles. Not slimmed, and probably too heavy for a standalone Quest.
- `Grid.view`, the cut from a second drawing, has never been run on a real weapon.
- The size in the hand is unproven until it is in a headset.
- The detailed thumbnail has a pale V left over from the paint.
- The detailed hand's skin is a little stretched along the sides of the fingers.

## The whip (Castlevania), when its turn comes

Not started. The present one, elsewhere, simulates a thong that hits nothing and plays a scripted hit when it recognises a
gesture. The plan is to turn that round:

- the end of the thong itself strikes, swept from where it was to where it is, and counts when it is fast enough;
- the crack comes from the tip's speed;
- gestures only help the aim;
- swinging only from placed hooks.

Keep the simulation in the game's own 35 steps a second, so netplay stays in step.

## Where things are

| What | Where |
| --- | --- |
| The tool, its examples and pictures | this repo, `forge2/`, `examples/`, `docs/pictures/` |
| The Castlevania weapons and their designs | [RS_Castlevania](https://github.com/presidentkoopa/RS_Castlevania) |
| The first set to get hands | [RSQ_VanillaVRPlus_Reloaded](https://github.com/presidentkoopa/RSQ_VanillaVRPlus_Reloaded): nothing in it has been changed |

## 2026-12-21: first time in a game

RS_Castlevania's VR set runs in QuestZDoom 17.3 with these models and the detailed hand (its `vr/HANDOFF.md`).

**A fault this showed in `forge2.fit`, not fixed yet:** the engine draws a held model's +y to the RIGHT unless its MODELDEF Scale starts with
a negative number (models.cpp RenderHUDModel turns it 90 degrees after a mirrored view). The Vanilla+ guns use `Scale 1.35 1.35 1.35`, so
their models are made mirrored, and the hands fitted to them here as right hands will show as left ones. `fit.py` has to read the sign
of the scale and swap the hand.
