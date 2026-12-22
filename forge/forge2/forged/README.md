# Forged weapons

**This is how a weapon is made to the bar the owner set** (2026-12-21: "can we recreate the castlevania-level quality now?").
It is the Castlevania forge from `presidentkoopa/RSQ_Castlevania`, `forge/`, which made that set's seven weapons, one maker and one
brief each. The scripts in `template/` are the dagger's, copied as they were made (dense, and they work). `BRIEF_castlevania.md` is the
brief each maker was given: read it. Forge² adds the hands, the holds, the robot, and the material maps.

`smooth.py` and `gun.py` stay for what they do: quick plain guns with moving parts and a reload.

## Making one

```
python -m forge2.forged new work/webley      # a copy of the template: the Castlevania dagger until you change it
cd work/webley
python design.py                             # the drawing board, 100 dots a cm: outline, bevels, sunk panels, grooves, letters. 10 s. ITERATE HERE
python build.py                              # solids by marching cubes, turned parts, wire. parts.npz and the mask pictures. 4 s
python render.py shot=low                    # the game model: each part cut to a budget and unwrapped BY RULE. low.npz. 20 s
python render.py shot=bake glow=0 size=1024 spp=6 out=calm && python tex.py calm 1.15      # a proof bake here; the real one is on his PC
python gamelook.py tex=calm.png shot=side out=g.png        # exactly what the game draws
```

Timed here on two cores, the dagger from a fresh copy: 1,365,764 triangles built, a 370,709-triangle game model. Needs
`scikit-image` and `opencv-python-headless` beside Forge²'s own (`pip install` into `$F2PY`'s environment).

`hand.py <seats.pkl> <weapon>` writes the hand closed on it (`hand.npz`, `skin.png`, `leather.png`) for the renders.

## The real bakes, on his 3080 Ti

Through the bridge (`docs/TURNED_TO_11.md` says how it works). `bridge/forge_run.py` is already in its `scripts\`; a weapon's folder
goes to `work\forge\<job>\` with `render.py`, `bakeit.py`, `low.npz` and its mask pictures. `bridge/bridge.py <job> <prefix> shots`
writes the requests for the four looks (calm, wake, and what glows in each) and the beauty shots.

## Material maps for a forged weapon

The forge bakes what a weapon looks like. `bridge/f2_forge_maps.py` bakes what it **is**, from the same materials the maker wrote, so
nothing is guessed. Four requests, each `blender / f2_forge_maps.py / <job> / shot=bake / glow=0 / hand=0 / spp=1 / size=4096` and then:

| also | file | what |
|---|---|---|
| `kind=NORMAL`, `out=n` | `n.npy` | the materials' own small relief, tangent space, green up |
| `kind=ROUGHNESS`, `out=r` | `r.npy` | roughness |
| `kind=EMIT`, `f2=Metallic`, `out=m` | `m.npy` | what feeds each material's Metallic |
| `kind=EMIT`, `f2=Base_Color`, `out=c` | `c.npy` | what feeds each material's Base Color |

They are written to `work\forge\f2_<job>\`; the job's own folder is not changed. A 4K map took 158 s on the dagger (8 parts, about 20 s
each). Then `python -m forge2.forged.maps <folder with the four> <name> <looks> <out>` writes the pictures, the one shine shader and a
GLDEFS that ties them to every look of the weapon and keeps its brightmaps. `docs/MATERIALS.md` says what the engine does with them.

The engraving is real geometry in the game model, so it catches the light by itself. The normal map carries only what the
materials add on top: the folds in the steel, the leather.
