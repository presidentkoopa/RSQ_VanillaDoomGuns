# Forged weapons

**This is how a weapon is made to the bar the owner set** (2026-12-21: "can we recreate the castlevania-level quality now?").
It is the Castlevania forge from `presidentkoopa/RSQ_Castlevania`, `forge/`, which made that set's seven weapons, one maker and one
brief each. `BRIEF_castlevania.md` is the
brief each maker was given: read it. Forge² adds the hands, the holds, the robot, and the material maps.

`smooth.py` and `gun.py` stay for what they do: quick plain guns with moving parts and a reload.

**Read [`SKILL_castlevania.md`](SKILL_castlevania.md) first**: the method, step by step, and what went wrong on the first seven. Where a script there has a copy in `kit/`, use `kit/`.

## Making one

There is **one** forge (`kit/`), and every weapon goes through it. A weapon's folder holds only what is its own. A fix in `kit/` reaches
every weapon; nobody copies these scripts.

| file | whose | what |
|---|---|---|
| `kit/studio.py` | everyone's | materials, lights, the hand, pictures, bakes. Runs here and on the owner's PC |
| `kit/shelf.py` | everyone's | what weapons are made of, ready to name: silver, gold, blued steel, folded steel, enamel, glass, gems, leather, wood, cork, wax... and `inlay()`, engraving filled with metal or light over any of them |
| `kit/solids.py` | everyone's | shapes as 3D distances: rounded edges, cuts, fillets, and how each point bends (wear and dirt are painted from it) |
| `kit/low.py`, `detail.py`, `game.py` | everyone's | the game's mesh, the carving it lost, the pk3 |
| `weapon.json`, `look.py`, `design.py`/`build.py` or `weapon.py` | the weapon's | its parts and what each is made of; a look of its own if it has one; its shape |

```
python -m forge2.forged new work/sword                     # a copy of the Castlevania dagger to change
python work/sword/build.py                                 # the big model
python -m forge2.forged.kit.low work/sword                 # the game's
python forge2/forged/kit/studio.py job=work/sword shot=hero res=900 spp=32 out=hero.png
python forge2/forged/kit/studio.py job=work/sword shot=bake size=1024 spp=6 glow=0 out=calm
```

**Proof that it is the same forge** (2026-12-22): the dagger's hero and hilt pictures and its bake come out of `studio.py` the same as from
the dagger's own old scripts, every pixel; its game mesh is the one that shipped, every number; the Webley too, against the scripts it was
made with. Rebuilding the dagger from its drawing on another machine moves 4 dots in 10,000 along its edges (the drawing library's softening).

## Its look

- In `weapon.json` a part is made of a shelf material (`blued`) or of what it is **for** (`@barrel @frame @small @fittings @grip @strap @stone`), and `"pack"` says whose
  look that is: `kit/packs.py`. See one gun in all of them: `studio.py job=... look=0 pack=ruins shot=stage low=1 hand=0`.
- The whole shelf on a sheet: `python -m forge2.forged.samples work/sheet`, then the line it gives.
- Ornament: `kit/ornament.py` draws a board (scroll, leaf, letters, borders, chequering), `engraved()` in `look.py` cuts it in. `examples/venturous/webley/draw.py`.
- A gun that opens needs `APART` in its `look.py`: what covers what is moved away while it is lit. Without it the insides come out black.

## Making it a gun

`Gun(forged='<the weapon's folder>', wears=dict(body=[...], charge=[...], spin=[...], mag=[...]), ...)` gives it the kit's hands, reload, tricks and check. Copy
`examples/venturous/webley_gun.py` (the wiring; never its Latin, gold or scrollwork). `python -m forge2.gun it.py -o out`. The check measures it against the Castlevania weapons (`forge2/bar.py`): it must pass.

## Work for the owner's PC

`python -m forge2.forged.bridge.order <folder> <name> <out>` writes the request and `PUT.json` (what to copy where, the request last). Bring back what it lists and
`order take <folder> <where they are>`. Ask again until it says there is nothing to ask for.

## Material maps for a forged weapon

The forge bakes what a weapon looks like (`calm`), and what it **is**, from the same materials, so nothing is guessed. `order` asks for all five. By hand they are
`shot=bake size=4096 spp=4` and then:

| also | file | what |
|---|---|---|
| `kind=NORMAL`, `out=n` | `n.npy` | the materials' own small relief, tangent space, green up |
| `kind=ROUGHNESS`, `out=r` | `r.npy` | roughness |
| `kind=EMIT`, `f2=Metallic`, `out=m` | `m.npy` | what feeds each material's Metallic |
| `kind=EMIT`, `f2=Base_Color`, `out=c` | `c.npy` | what feeds each material's Base Color |

`Gun(forged=)` picks them up by itself. `docs/MATERIALS.md` says what the engine does with them.

The engraving is real geometry in the game model, so it catches the light by itself. The normal map carries only what the
materials add on top: the folds in the steel, the leather.
