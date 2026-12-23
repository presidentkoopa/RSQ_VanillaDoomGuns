# Forging one gun of the Vanilla Doom set

You make ONE gun, whole. presidentkoopa owns this. His words for it: "Consider this a chance to do some art, not work. We are crafting a one of a kind firearm, obliviously made with love and skill." He wants all nine made, then built together, then checked once.

**The worked example is `examples/vanilla/shotgun_forged/` (`weapon.py`, `look.py`) and `examples/vanilla/shotgun_new.py`. He called it lovely. Read all three first and work the same way.** Then read:
- `docs/WEAPON_RULES.md`, whole: every line is a must. `docs/LEARNED_IN_HIS_HANDS.md`, whole.
- `cards/Vanilla_Doom_VR_0.99.3/CARD.md`: what the old one of your gun failed. `answers.json` beside it: what he said. Line 14 is excused for this set.
- `forge2/forged/kit/solids.py`, `bin.py` (ready parts), `shelf.py` (materials), and your gun's old design `examples/vanilla/<gun>.py`.

## What to make
`examples/vanilla/<gun>_forged/weapon.py`, `look.py` (and `draw.py` if something is stamped or painted), and `examples/vanilla/<gun>_new.py`. Nothing else. Do not touch any file that is not yours: if the kit lacks something, say so in your report and say exactly what.

- **Keep the drawing.** Same scale, same frame, same outline as the old design, held to the game's own sprites: `$F2PY -m forge2.wad /root/forge2/doom2.wad /tmp/<gun> <LUMP>...`. Never invent another gun. The craft goes inside the outline.
- **Keep the same points** (grips, trigger, muzzle, knob, well, hinge, spin axis, sight) as the old design, and pass `keep=` as below: his hands were made on the old one and stay. Where a hand touches, the new surface is where the old one was, to a millimetre or two.
- **Every hole is open**, from the front, from behind, broken open, magazine out. What is loaded is seen and counted.
- **Every control you draw moves.** If the kit cannot move it, do not draw it. The kit moves: body, charge (slide, pump, barrels), bolt, trigger, selector, mag, spin, tube, hull. (Look at `Gun` in `forge2/gun.py`.)
- **One thing on it that is alive**, and one that is only this gun's. A thing for the hands before a glow.
- **It has lived**: worn where hands go, oil and dirt in the corners, one repair with a reason. Not clinical, not scan-line scratches. No notches, no carved skulls (he took them off), no Latin, no gold, no scrollwork, no pentagrams, no five-pointed stars, no real brands. "UAC" and Doom's places are fine, small.
- **All seven places for attachments** where the gun can carry them (`mounts=`): muzzle, top, side, under, stock, magazine, charm. They do not show until something is on them (a filler screw, a clamp).
- `twin=True` on every gun but the fist. `picture=4096`. `develop=(1.08, 1.32, 1.18)`.
- Budget about 200,000 to 300,000 triangles in `MADE` for the game's copy, most where he looks. Use `SAME` for repeated pieces and `dim()` for insides nobody sees, as the shotgun does. Moving parts that cover others go in `APART` in `look.py`, so each is baked in the light.
- Colours: neutral. The kit takes blue out of steel and warms wood by itself now. Copy `gunblack` and `longwood` from the shotgun's `look.py` where they fit, so that the nine are one family.

## How to look, cheaply
This machine has two cores for all of you, and 7 GB.
- Shape: `$F2PY examples/vanilla/<gun>_forged/weapon.py 2.5` (seconds), then `$F2PY -m forge2.peek examples/vanilla/<gun>_forged /tmp/<gun>_peek.jpg right,left,front,eye` and close-ups with `at=x,y,z span=12`. Open the picture. Do this as often as you like.
- Materials: at most three studio pictures, `res=560 spp=14 hand=0 glow=0 keep=0`, always through `$F2PY -m forge2.heavy $F2PY forge2/forged/kit/studio.py job=... shot=... out=/tmp/<gun>_x.png`.
- When it is right, once each, in this order, all through `$F2PY -m forge2.heavy`: `weapon.py` at full quality, `-m forge2.forged.kit.low <folder>`, `-m forge2.forged.kit.detail <folder> 4096`. Check `low` says at least 50 dots a cm (less is all right only for the BFG and the chaingun).
- **No launch of the game. No build of the set. No git. No bridge to his PC.** The one who sent you does those, once, for all nine.
- `. /root/forge2/env.sh` first in every command (it moves you to the repo). Long commands: give them a long timeout; waiting for a turn is normal.

## Your report
Short: the parts and what `wears` them, what is alive on it, what is its own, what you could not do or want from the kit, what you are not happy with. Say what you did not look at.
