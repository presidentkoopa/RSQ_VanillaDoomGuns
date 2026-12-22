# Forge one Castlevania weapon, turned to 11

The owner (presidentkoopa) is making a VR version of *Castlevania: Simon's Destiny* for QuestZDoom 17.3 on a gaming PC (3080 Ti).
His words: "consider this an art project... an opportunity to have fun" and "badass weaponset in form and function". Triangle count is
no concern: the weapons are the only 3D things drawn. Make something you would be proud to hold up.

You make ONE weapon. The axe is finished and is your worked example and your bar: look at `/home/claude/cv/_example/axe_result.png` FIRST.

## The look of the set (keep all seven weapons one family)
- Gothic, holy, forged by a real smith for a Belmont. Purple-black folded steel, bright silver ground edges, worn silver and iron fittings,
  dark leather, purpleheart wood, black rosary beads, stained glass that glows violet at the top to hot magenta-red at the bottom.
- Engraving is cut INTO the metal (real geometry): thorned vine scrolls, small crosses, and Latin where there is room
  (the axe says VADE ✠ RETRO ✠ DRACVLA).
- Things that are holy WAKE: an asleep look and an awake look where the engraving and glass light up. The game fades between them.
- Each weapon keeps the OUTLINE, PROPORTIONS and main COLOURS of its original sprite. One sprite pixel = the scale in FACTS.md.
  Inside that outline, go wild. The owner will judge the invented detail; do not be timid, do not make it generic.

## How the axe was made (copy `/home/claude/cv/_example/` into your own folder and adapt it)
Run everything from your folder `/home/claude/cv/<weapon>/`. Change nothing outside it. Never touch `/home/claude/axe`, the repos under
`/home/claude/presidentkoopa`, `/home/claude/sets`, or another weapon's folder.

1. `design.py`: a drawing board at 100 dots a cm (x across, z up). Splines give the outline; distance fields give bevels, grinds, sunk
   panels, raised rims; lines and letters become grooves. It ends with height maps (half thickness at each point) for each face, and masks
   (which pixels are silver grind, engraving, panel, glass). `python3 design.py` writes `design.png`, a 5-second shaded preview.
   ITERATE HERE: it is nearly free.
2. `build.py`: turns height maps into closed solids with marching cubes (`solid(front, back)`), and makes turned parts (`turned(profile)`
   with an optional surface function for wraps, stitches, flutes), rings (`torus`), `ball`, bent plates. Every part is a named mesh in
   `parts.npz`; masks are saved as `m1.png`.. for the materials. It fixes any part that is inside out. Runs in seconds.
3. `render.py` (Blender's Python, `import bpy` works in plain `python3`): materials as node graphs in the small `M` helper class
   (folded-steel pattern, temper line, worn edges, AO dirt, leather, wood, beads, emission driven by `glow=0..1`), the hand and bracer,
   lights, cameras. `shoot.py <shot> <height px> <samples> <glow> <out.png>` renders with real bloom.
   - `shot=low` runs `lowmesh.py`: the game model. Decimate each part to a budget, then UNWRAP BY RULE, not by guess: flat things are
     projected straight on (front face and back face side by side), turned things are unrolled as cylinders, small bits use smart project.
     All parts share ONE picture. Writes `low.npz`.
   - `shot=bake glow=0|1 size=2048 spp=6 out=calm|wake` runs `bakeit.py`: bakes the full look (colour, light, reflections, glow) of every
     part into the shared picture, lit by a studio that is the same from both faces, as `calm.npy` / `wake.npy` (linear).
     `python3 tex.py calm 1.15` writes `calm.png`.
4. `gamelook.py tex=<png> shot=side|other|eye|close out=g.png`: draws `low.npz` with the baked picture at full flat light, exactly as the
   game will. THIS is the truth of what the player gets. Beauty renders are for mood.
5. `hand.py <weapon>` writes `hand.npz` (Simon's hand and studded bracer, closed on your weapon as already solved) and `skin.png`,
   `leather.png`. `render.py` and `gamelook.py` load them.

Lessons that cost time on the axe:
- Model in RIGHT-HAND space: FACTS.md's design coordinates with y negated. `hand.npz` is in that space. x "ahead", y left, z up the handle, cm.
- THE HAND STAYS WHERE IT IS. Keep the handle where FACTS.md has it and about as thick where the fist closes, or fingers float or sink.
  Check the hand in every beauty render. Keep overall size and the places in `spots` (tip, centre) so the game's hit points stay true.
- Lettering must be mirrored on the back face so it reads correctly from both sides (see `word2` in design.py).
- Glow: keep emission modest and let bloom do the work; strong emission bakes to flat white. Engraving inlay is pale silver asleep and
  dark with coloured light awake.
- In the bake, worn-edge highlights from the Bevel node alias badly: switch them off for `shot=bake` (see `worn=` in render.py).
- `uv` v is flipped once only. If the game look shows scrambled paint, you flipped twice or a part is inside out.
- Carved detail must be geometry in `low.npz` (the axe head has 260,000 triangles). Budget: up to about 500,000 triangles in the hand.

## Moving parts and stages
The game shows one frame of a model at a time. If your weapon has moving parts (FACTS.md says MOVES, and you may add more), keep each
moving part a separate named mesh and write in NOTES.md exactly how it moves (axis, pivot, distance or degrees, in your space), so the
integrator can write the frames. If it would look better with more motion than today, say so.

## This machine
Two CPU cores shared by eight jobs. Prefix every heavy command with `nice -n 15`. Do most of your looking in `design.py` previews. Beauty
renders: height 600 or less and 12 samples or less while iterating (about a minute when the machine is quiet, several when it is busy);
one final at height 1000, 24 samples. Bakes: size 2048, spp 6, once or twice, not more; the integrator re-bakes at 4096 later.
Do not run the game or the robot (`play.py`): the integrator does. No web. Do not start agents. Aim to finish in about 60 tool calls.

## Hand in (in your folder)
- your scripts, `parts.npz`, `low.npz`, `calm.npy` (+ `wake.npy` if it wakes), `calm.png`/`wake.png`
- `hero.png`: your best beauty render with the hand. `game.png`: gamelook sheet (side, other side, eye, close).
- `NOTES.md`: what you made and why; parts list with triangle counts; how anything moves; what the awake look means for this weapon and
  when it should wake; anything the integrator must know (frame of reference, hooks in code you would like); what you are not happy with.

Your final message: three sentences on what you made, the triangle count, what moves, what wakes, and the one thing you would still fix.
LOOK at your own pictures before you say it is done. If it does not make you grin, it is not done.
