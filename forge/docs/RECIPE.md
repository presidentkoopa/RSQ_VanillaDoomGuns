# From a picture to a VR weapon

For an agent handed an image of a gun. Follow it in order. `examples/uac_rifle.py` is a whole one to copy from.

## Setting up (once)

`bash setup.sh ~/forge2 && source ~/forge2/env.sh`. That gets Blender's Python (`$F2PY`), the test rig (QuestZDoom 17.3) and Freedoom to play
in. Put a `doom2.wad` in the same folder to use that instead; never commit it.

Tests run on this machine only. Never start the game on the owner's PC without asking.

## The steps

1. **Look at the picture.** It has to show the gun from the side. If it does not, ask for one: never make up how a gun looks. Work out how long the real gun would be and so how many cm a pixel is. Write
   `X(pixel)` and `Z(pixel)` so every number comes off the drawing. x runs along the barrel, y left, z up; the bore is z = 0.
2. **Model it** in `build(s)` with `forge2/smooth.py`: `plate` (an outline with thickness), `box`, `lathe` (turned parts), `rod`, `ring`,
   `pipe`, `text`, `screw`, `cut`. Name the parts: `body`, and whichever move: `mag` or `shell`, `bolt`, `charge` (handle, slide or pump),
   `trigger`, `selector`. Stay under 40,000 triangles.
3. **Put the hand in from the start:** `grips` main, support, mag. The trigger belongs 3.8 cm ahead and 4.1 cm up from the middle of the grip,
   along the grip's own `ahead` and `up`. Shape the grip between the hand and the drawing.
4. **Fill in `Gun(...)`** in `forge2/gun.py`'s words: how it loads, how it cycles, damage, sounds. Then `SET = Set(...)` with a new four-letter
   prefix nobody uses.
5. **Quick look:** `python -m forge2.gun design.py -o out --draft`, open `out/look_<gun>.png`. Fix what is wrong. Do this until it is right.
6. **Build and test:** `python -m forge2.gun design.py -o out`. It ends with PASS or FAIL.
7. **Look at `out/check/pictures_<gun>.png` yourself.** The robot cannot tell a wrong hold from a right one. Finger on the trigger, thumb round
   the far side, nothing floating, flash on the muzzle.
8. **Hand over** the pk3 from `out/`. Say what was tested and what was not. It has not been in a headset until the owner says so.

Never hand over a FAIL. Never put another mod's pictures or sounds in this repo: point at them on disk, and credit them in `credits`.

## Things that cost time once

- The engine draws a held model's +y to the RIGHT unless MODELDEF's first Scale number is negative. The kit handles it.
- ZScript words that cannot be names: `auto`, `out`, `case`, `do`. Names ignore capitals, so a constant `SHELLS` and a function `Shells` clash.
- `.z` cannot be taken straight off a function's result: put it in a variable first.
- Doom makes the first shot of a burst perfectly straight. A bullet count of -1 stops that.
- Bullets leave the hand, not the sight above it. The kit zeroes the sight at 20 metres.
- Settings a test changes are saved. The robot uses a fresh settings file each run for that reason.
- Every sprite a model uses must exist as a file and be named in a state, even if it is one clear pixel.
