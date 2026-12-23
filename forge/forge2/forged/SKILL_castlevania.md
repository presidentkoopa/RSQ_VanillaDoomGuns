---
name: "vr-weapon-forging"
description: "Forge a VR weapon set's held models from its sprites: sculpt real geometry, bake 4K looks on the owner's GPU through the bridge, put them in the set, rig-check. Use for \"turn it to 11\" weapon work."
---

# VR weapon forging

This is the method that made the seven Castlevania weapons (2026-12-20..22, repo `presidentkoopa/RSQ_Castlevania`, folder `forge/`).
The owner wore that set on 2026-12-22 and called it amazing. A copy of this skill is in that repo at `forge/SKILL.md`.
Use it when the owner wants a weapon set's held models made beautiful, not just fitted. For putting hands on existing models, use `vr-hand-fitting` instead.

The idea in one line: **sculpt the weapon as a real object, far too heavy for a game, then photograph it onto a light game mesh.** The game model is cheap; it wears a 4K picture of the expensive one, in several looks from asleep to awake.

## Budget rules (non-negotiable)
- NO agents without asking the owner first: say how many, what each does, rough usage. One maker per weapon used about 500,000 tokens. A yes covers only the agents named.
- Never launch the game on the owner's PC without asking. Rig-proven is enough to continue; nothing is "proven" until worn in a headset, and say so every time.
- Commit and push after every finished piece. Finished and rig-run work to main; the rest to a branch marked not tested.
- Batch rig checks: one batch per merge, not one run per question.
- Every pack sent to the owner gets a new name. Never overwrite one.

## Where things are
- The worked example and template: `forge/dagger/` (one rigid thing, complete, no machine paths). Read `forge/LESSONS.md` before anything else, then `forge/BRIEF.md` (what each maker was told) and `forge/FACTS.md` (scale, frame, hold points).
- Check Forge2 first: its lane is taking this pipeline in (design, build, lowmesh, bakeit, the bridge) and adding material maps. If Forge2 has it, use Forge2's, not the copies in a weapon folder.
- The bridge: `forge/bridge/forge_run.py` on the owner's PC runs a weapon's own `render.py` with Blender on his GPU. Requests are small text files; outputs land in `work\forge\<job>\`.
- Rig: headless QuestZDoom with the Forge2 robot. `PICS=<folder> DARK=1 python3 tests/<test>.py` saves pictures from any test in a dark room.

## Method, per weapon
0. **Size and hold first, on the hand the player will wear.** Real-life sizes look like toys in VR: the owner's words were "super tiny" for a true-size watch, flask and book. Measure the avatar's hand and make the weapon for THAT hand (see "Sizing and gripping" below).
1. **Solve the hold.** Where the palm is, the axis, what the other hand does, what moves. Write it beside the design and keep the handle there. (On the first set this was done last and cost a whole extra pass.)
2. **Draw** (`design.py`): a drawing board at 100 dots a cm from the sprite's outline, proportions and main colours. Splines for the outline; distance fields for bevels, grinds, sunk panels; lines and letters become grooves. Outputs height maps and masks. Iterate here: a preview takes seconds.
3. **Build** (`build.py`): height maps to closed solids by marching cubes; turned parts, rings, balls. Every part a named mesh in `parts.npz`. Engraving and lettering are real geometry, mirrored on the back face so they read from both sides.
4. **Game mesh** (`render.py shot=low`, `lowmesh.py`): decimate each part to a budget and unwrap by rule (flat things projected front and back, turned things unrolled, small bits smart-projected). All parts share one picture. Writes `low.npz`. Budget triangles by what is seen in the hand.
5. **Bake** (`shot=bake`, `bakeit.py`): the full look of every part into the shared picture, in a studio lit the same from both faces. Calm and awake, plus emission maps. Iterate at 2K on the cloud machine; final 4K on the owner's GPU through the bridge.
6. **Look as the game will** (`gamelook.py`): draws `low.npz` with the baked picture at flat light. This is the truth; beauty renders are for mood.
7. **Into the set** (`forge/integrate.py <kind> <low.npz> <bakes>`): the model in the controller's frame, frames for moving parts, five looks asleep to awake, glow maps, the looks table. Then the packer.
8. **Paint the hands last** (`forge/hands.py paint`), for the pose they ship with. Shading from an older pose reads as dirt.
9. **Rig**: load with no errors, each move's log line, and pictures.
10. **Real levels** (`vr/tests/real_maps.sh`): the pack the player gets, on the mod's own maps, not the robot's room. Fire every special move, save and load in the middle of one, change level in the middle of another.
11. **Ship 1K first.** One file, everything in it: that is THE pack, and the one the owner plays. 4K goes beside it in parts, and all parts must be loaded together.

## Sizing and gripping (forge/simon_grip.py: what fixed the first wear)
The first set was gripped on a 19 cm hand, then the avatar's bigger hand was stretched onto those poses. Every thumb floated and the bible hung from two fingertips, and no test said so, because every test read numbers. The fix, in order:
1. **Look first.** `forge/heldview.py` draws any weapon in the hand from four sides in about a second (player's eye, into the palm, fingertips, back of the hand). Look at all of them before believing any fit.
2. **Pose the real hand.** Load the avatar's own skinned bones (`Hand` reuses `av_bake.py`), not a stand-in.
3. **Size it.** `SIZE` is times the forged size. The whip stayed at 1.0, because the owner had worn it and called it amazing. The rest were chosen by eye for test12 and had not been worn when this was written (see `vr/WORN.md` for what he said since): cross 1.25, bible 1.3, dagger 1.35, axe 1.4, flask 1.45, watch 1.55. Small things need the most. The hand is drawn at 0.94 of the modelled one (it was shrunk to 0.82 to suit small weapons, which made everything small together).
4. **Seat it.** Turn the weapon's mesh into a filled grid of depths (0.14 cm cells). Put its grip at the root of the fingers and move it out of the palm until the flesh is only just pressed (0.12 cm).
5. **Close the fingers** from the root outward, 2 degrees at a time; each joint stops at first touch, and the rest may go on.
6. **Find the thumb by trying:** about 1,500 random poses, then refine the best 12. Score the pad's distance to the thing, cuts into the weapon or the fingers, and how unnatural the angles are. Give it a target where it matters (by the watch's crown, over the book's fore-edge).
7. **Keep out of what moves:** feel against every frame of a lid, cover or stopper, not just the shut one. The bible gets a second pose for when it is open.
8. **Say it once.** Each old model point p becomes `s @ p + d` (`vr/size.json`). The script moves the models, `fit.json`, the two-hand spots in `hand.zs`, the chains, the wrist for the arm (`RSQAVHND.txt`) and the holstered copies (`Avatar/tools/hang.py simon --repo .` afterwards) from the same numbers, always from the pristine old files, so it can be run again.
9. **Tests read the spots from the game's own files** (`rig.py spot()`, `book()`), so the robot still reaches the right place after a resize.
Never resize what the owner already loves: keep its place on the controller to the millimetre and move the hand instead.

## The look
One family across the set. Keep the sprite's outline and colours; inside it, invent boldly. Things that are holy wake: an asleep look and an awake look, and the game fades between them while the trigger is held. Keep emission modest and let bloom do the work; strong emission bakes to flat white. The engine also multiplies bright skins up to about 1.4 times, so near-white violet turns white and red turns salmon: leave room at the top, and judge glow colours only in a picture from the game (`GRADE` in `forge/whip_in.py` is the fix).

## Mandatory checks before handing a weapon in
- Three pictures FROM THE GAME: in the hand, awake in a dark room, and doing its own thing (thrown, opened, stopped). "It loaded" is not "it was seen".
- The hand in every picture is the hold it will ship with. No finger through a lid, cover or handle through its whole travel.
- A thing with a front and a back is not a mirror image of itself: the first bible had its spine on the right and nobody saw it until it was worn. Check it against a real one.
- Look at the end that faces the player's eyes. The foot of the book had baked solid black.
- Lettering reads the right way from both sides. No scrambled paint (a second flipped v, or a part inside out).
- `integrate.py` on the committed `low.npz` gives back the shipped model.
- Pack size counted. A weapon with five 4K looks is about 75 MB.
- Run once with the eye at seated height as well as standing (`QZ_HMD`). The first person to wear the set was sitting down.
- What was felt in a headset goes in a log (`vr/WORN.md`) in the wearer's own words, with what he did not say listed as still unknown.
- NOTES.md: parts and triangle counts, how anything moves (axis, pivot, distance), when it wakes, what was checked, what was not, what you would still fix.

## Facts that bit us
- The bridge fails about half its requests (`EXIT=99`, a 338-byte `.out`). Queue it again under a new name. A missing input file fails without saying why: list inputs before queuing.
- The cloud machine has two cores and little memory. Bakes and 4K texture mixing get killed: bake one part a run, mix pictures in bands of rows, `nice` everything.
- Heavy models change the rig's timing. Tests that read speed need the small models (`LIGHT=1`).
- When a finishing test fails, read the log line by line and prove it is the weapon before changing the weapon. Twice on the last day it was the robot: it was stuck on the tally screen between levels (its presses do not reach it), and it let go of a button after 12 to 16 tics where 17 were needed.
- Run move tests with the light models (`LIGHT=1`, now the default of `tests/all.sh`): with the forged ones the test machine draws so slowly that a throw reads 0 m/s and looks like a broken weapon.
- `vr_weaponScale` (engine setting, slider "Size of What You Hold") grows hand and weapon together, live. Good for finding out how much bigger the owner wants things.
- The rig's `wait` counts real tics, not game tics. Hold buttons well past what a move needs.
- The rig's room is bright and its dynamic lights are off by default. Judge anything made of light with `DARK=1` and `gl_lights 1`.
- The packer deletes sprites it does not know; `vr/build.py` in the Castlevania repo overwrites forged models with old ones. Do not run it.
- One file may be at most 400 MB to reach the owner, so a 4K pack goes in parts, with a 1K edition beside it. The texture parts rarely change between builds: do not re-send them.
- ZScript: a lump cannot name a class from a later lump (spawn by name); a menu lump that adds to a menu must sort after the one that makes it; `cross` and `out` are reserved words.
- Keep the small truths in the repo as you go (`low.npz`, masks, hand files). Copies on the owner's PC go stale.
- Other people's game files and disc data are never copied into a repo unless the owner says so.
