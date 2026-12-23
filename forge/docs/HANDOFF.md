# Where Forge² stands

**Taking the work over? [HANDOFF_FORGE.md](HANDOFF_FORGE.md) is the page.** This one is how the tool is laid out.

Written 2026-12-21, brought up to date 2026-12-22. Read this, then [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

**The work order now is [TURNED_TO_11.md](TURNED_TO_11.md)**: the owner's list of 2026-12-21, in order, each item with its pass mark.

Sets: [VANILLA_DOOM.md](VANILLA_DOOM.md) is the one being made. [VENTUROUS.md](VENTUROUS.md) is surveyed and not started.

Forge² builds VR weapons with moving parts and closes hands on them. The code folder is `forge2`; the name is written Forge².

## What works

- **Forged weapons** ([how](../forge2/forged/README.md)): engraved, inlaid, worn showpieces at the Castlevania set's level, as whole working guns, in any mod's look.
- **Cube weapons** from a design or a sprite, straight to MD3 (`forge2/make.py`, `grid.py`).
- **Smooth metal weapons** (`forge2/smooth.py`): plates, turned parts, cuts, screws, lettering; bevelled, unwrapped and painted. The UAC
  rifle on the front page is one.
- **Hands** (`hand.py`, `gamehand.py`, `bake.py`): found from the gun's own shape, in a black fingerless glove, bare, or (Castlevania only) with its studded bracer,
  painted with the gun's own shadow on them.
- **Material maps** (`materials.py`, [MATERIALS.md](MATERIALS.md)): normal, roughness, metal, ao, glow beside a painted picture, grain per
  material in centimetres, a lit preview, and a shine shader for gun sets. Off unless asked for. Proven in the rig, not in a headset.
- **Hands on guns you already have** (`fit.py`).
- **One command** (`gun.py`, `kit/`, `check.py`): a design to a tested pk3. See [the recipe](RECIPE.md).
- **The test robot** (`robot.py`): two scripted hands in the real QuestZDoom 17.3 on this machine. They shoot, reload, listen for sounds,
  measure where shots land and take pictures.

Two mods made with it have run in QuestZDoom: the Castlevania VR set and the Brutality rifle. Neither has been in a headset yet.

## What the owner has said (presidentkoopa)

- QuestZDoom comes first. The tool is for UZDXREMA too, later.
- Hands must be uniform across every weapon set. When a set that already has hands is redone, its current hands stay as an option.
- **The studded bracer is Castlevania's and nobody else's** (again 2026-12-22, after it turned up on the Webley: "ditch that wrist thing it was for
  castlevania"). Gloves for everything else, and nothing on the wrist: `hands='glove'` or `'bare'`. `'bracer'` has to be asked for by name.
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

**A fault this showed in `forge2.fit`, fixed the same day (see the end of this page):** the engine draws a held model's +y to the RIGHT unless its MODELDEF Scale starts with
a negative number (models.cpp RenderHUDModel turns it 90 degrees after a mirrored view). The Vanilla+ guns use `Scale 1.35 1.35 1.35`, so
their models are made mirrored, and the hands fitted to them here as right hands will show as left ones. `fit.py` has to read the sign
of the scale and swap the hand.

## 2026-12-21: hands on things that are not guns

Asked for by the VRealms lane; the owner put the Vanilla Doom set and the other Forge² work on hold for it. Everything
about it, the pass marks and what is left: [HOLDS.md](HOLDS.md).

- **Done, part 1:** pinch, bail, wrap, palm and edge holds on stand-in objects, two hands on one object, and a `.vrhold`
  file in VRealms' own hand frame (`forge2/hold.py`).
- **Done, part 3:** a live solver that closes the hand from wherever it grabs, in plain C that VRealms compiles as it
  stands (`forge2/live/vrgrab.c`, `forge2/live.py`), with 1,000 test vectors. 0.7 to 0.8 ms at the middle; 3.3 to 3.7 ms at
  the worst against a target of 2.
- **Done, part 4:** two hands on one object and the hand-over, one way (the hand solved first lets go).
- **Done, part 5:** parts a finger works (`forge2/work.py`): a wick dial, a book's two covers, a matchbox tray.
- **Done, part 2:** holds on finished models, GLB, OBJ, IQM and MD3 (`forge2/model.py`): marks read from the model, or up
  to three holds proposed from its shape. And `fit.py` reads the sign of the MODELDEF scale: the Vanilla+ hands in
  `examples/built/vanillaplus_hands` are rebuilt as the other hand, which is what shows right in the game. Not seen in the
  game yet.
- **Nothing in VRealms reads any of this yet** (checked on its `lane/arrival-1221`, 2026-12-21 19:04): it has no `.vrhold`
  loader and draws held items as the original's pictures, not 3D models. This pays off when it has item models.

Weapon builds do not go through the new code. Checked: the test pistol rebuilds byte for byte, and so did the three
Vanilla+ hands until `fit.py` was fixed to swap them.

**Decided on the way.** A second note the same day said UZDXREMA already closes hands at run time with Quake VR's grasp
solve, and asked whether Forge² should use it. It does not: the live solver here is Forge²'s own, because VRealms asked
for one, it uses the same hand and closing rule as the holds, it keeps GPL code out of an MIT repo, and the Quake VR
library could not be run or checked from where this was written. The rest of that note: a faster `seat_on` and
refusing a grip whose thumb has nowhere to go are **done 2026-12-22** (`forge2/fast`, `forge2/grips.py`). The library is in UZDXREMA
(`libraries/quakevr_hands`) and can be run from here: that reason was wrong. Trying it on this hand is in `TURNED_TO_11.md`.

**Found on the way, not changed:**

- `Hand.seat_on` cannot hold anything more than about 9 cm across: it backs the palm at most 5 cm off the middle.
- The fist frame barely bends the thumb (17 and 18 degrees at its last two joints), and bends it sideways across the
  palm. Anything that needs the thumb to press down onto a face has to move its base instead (`hold.thumb_press`).
- `Root_joint` is 12.2 cm behind the middle knuckle with the hand at 19 cm: it is up the forearm, not at the wrist
  crease. VRealms calls it the wrist; the two agree with each other, so nothing is wrong, but it is not where a wrist is.
