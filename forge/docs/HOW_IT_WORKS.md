# Forge 2: cube weapons that work in the hand

*Picking this up? Read [where it stands](HANDOFF.md) first.*

Forge 1 makes a model. Forge 2 makes a VR weapon: parts that move, places to grab, and hands already closed on it.
![the test pistol, its moving parts, and both hands placed by the tool](pictures/test_pistol.png)

It needs Python with numpy, scipy and Pillow. No Blender.

```
python -m forge2.make <out folder> [--art <mod.ipk3>] <design.py> ...
```

It writes the model (`.md3`, one named surface per part), its texture, cube hands already seated on it (`_hands.md3`), the
same finger poses for an avatar's own hands (`.vrhandpose`), the calls that put each moving part in the player's hand
(`.parts.zs`), and a `_check.png` to look at. `examples/test_pistol.py` is a complete design.

## Hands for guns that already exist

```
python -m forge2.fit <out folder> <guns.py>
```

For stock QuestZDoom (`examples/vanillaplus_guns.py` does three guns). It reads a set's own gun MD3, fills it with cubes, and closes a main hand, a support hand, or a hand
on a slide or pump round it. Each hand is saved in the gun's own model space, so it is drawn with the gun's own MODELDEF
placement and needs no hook or offset numbers. `fit.handle` finds a pistol grip from the trigger alone. A support hand is
also checked for its forearm: within 35 degrees of back, out and down.

![hands on two Vanilla+ guns](pictures/vanillaplus_hands.png)

## The rules it is built on

1. **A moving part is a named surface in an MD3.** UZDXREMA drives a surface straight from the player's hand at display
   rate (`SetModelSurfaceDrive`, `SetModelSurfaceDriveHinge`), and those calls do nothing on a rigged IQM. **Stock QuestZDoom does
   not have those calls:** `.parts.zs` is for UZDXREMA only, and a QuestZDoom set moves its parts its own way.
2. **Contact is occupancy.** The hand is made of cubes on a real hand skeleton. A finger closes until its cubes would enter
   the weapon's. Nothing is posed by hand.
3. **Colour lives in the texture.** Faces join whatever their colours, so detail costs no triangles.
4. **A weapon of each kind has a contract** (`contract.NEEDS`). A pistol without a magazine that comes out is a failed build.

## What is checked on every build

Needed parts and places are there; every moving part goes through its whole travel without hitting anything; no finger is
inside the weapon; the thumb is round the far side of the handle; the index finger's pad is on the trigger; at least four
fingers touch. **Still look at the picture.** The thumb rule exists because a wrong grip once passed every other check.

## From a sprite

`grid.from_sprite` takes one side view and a box round each part, and each part gets a shape: `round` (handles), `blade`
(thin at the edge), `slab`. `narrow` slims a handle that pixel art drew too fat to hold. `Grid.view` cuts the model to a
second drawing from the front or top. Sprites are read out of the mod when the tool runs (`--art`); a mod's art, and models
made from it, stay in that mod's own project:
[RS_Castlevania](https://github.com/presidentkoopa/RS_Castlevania) is the first one, six weapons from sprites.

## Built files

`examples/built/` holds what the tool wrote: the test pistol, and the hands for the three Vanilla+ guns (hands only;
the guns stay in their own set).

## The detailed hand

`examples/detailed_hand/` renders a sculpted skin hand in the poses this tool solves. The depth comes from the hand's
own painted skin; tendons, veins, knuckles and raised nails are added on top. It is a look test: about 430,000 faces and
light that sinks into the skin. To become a game hand it needs a light mesh with that detail baked into its textures.

## Not yet

- Nothing here has been loaded in a game. Left / right and the MODELDEF placement are the first things to check there.
- Rifles, pumps, break-actions and revolvers have contracts but no design has been put through them.
- `Grid.view` has not been used on a real weapon yet.
- Designs are written as Python. The Blender add-on cannot open them.
- A hand is about 21,000 triangles. That is on a par with one cube gun; it has not been slimmed for a standalone Quest.
- The author and licence of the hand in `hand/` were never recorded.

## The detailed hand, as a game model

`forge2/gamehand.py` makes it once (`hand/game_hand.npz`, 7,600 triangles, and a leather bracer of 2,200 as a second surface). A weapon
only poses it, with the same finger steps the cube hand's solver found: `GameHand(hand).pose(closed, bend)`; `bend` turns the forearm
at the wrist so it runs back to the elbow. `forge2/bake.py` paints one 1024 picture for each pose: Blender works out only the light
(384 square, about 12 seconds a hand on two cores) with the weapon there to cast its shadow, and the skin's own detail is multiplied in.
`mesh.write_md3_tris` writes it. RS_Castlevania `vr/build.py` is the worked example: seven weapons, both looks, in the controller's
own frame.
