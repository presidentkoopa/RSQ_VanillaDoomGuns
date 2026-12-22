# Material maps

Built 2026-12-21. The owner: "this thing needs to learn material maps", and the VRealms lane's handoff of the same day, "Forge² writes
material maps". He plays on PCVR: nothing here is held back for a Quest.

A thing made with `forge2/smooth.py` had one picture, with its light painted in once. Material maps say what the surface **is**, so the
game's own lights can shine on it: a torch beside a revolver glints on the steel and not on the grip.

## How to ask for them

```
shop.finish('lamp.png', maps=True)       # VRealms: lamp.png is the base colour alone, and the maps are written beside it
shop.finish('gun.png', maps='keep')      # gun.png as it has always been painted, and the maps beside it
shop.finish('gun.png')                   # nothing new: one picture, as before
python -m forge2.gun design.py -o out --materials shine      # a gun set with maps in its pk3; or Set(materials='shine') in the design
```

**Off unless asked for.** With it off, every file comes out as it does on main.

| File | What it says | Where it comes from |
|---|---|---|
| `<name>.png` | with `maps=True`: base colour only. Albedo, mottle, wear down to the bare material, dirt as a stain. No light, shadow or reflection | the painter, before it lights anything |
| `<name>_n.png` | normal: each material's grain, and the lip where a coat has worn off | `smooth.GRAIN`, in centimetres |
| `<name>_r.png` | roughness, grey, linear | the material's sharpness; worn places polished, dirty ones dull |
| `<name>_m.png` | metal, grey, linear | `smooth.METAL`; a coat in `smooth.ON_METAL` turns to metal where it is worn through |
| `<name>_ao.png` | contact shadow only, grey, linear | the same bake that used to shade the picture |
| `<name>_s.png` | specular, for GZDoom's specular program | how much each place reflects, tinted for metals |
| `<name>_g.png` | what gives its own light. Only written when something does | the `glow` material |

**The normal map is green up**: red leans toward the picture's right, green toward its top. It is worked out in the picture's own
coordinates, so an engine that builds its frame from the UVs is right on mirrored islands too. The bevels are **not** in it: they are
real geometry in the mesh.

## What a material is

`smooth.MATS` is as it was (six numbers). Three things beside it say the rest; a material missing from them is not metal and has no grain:

```python
smooth.METAL.add('burner')                          # bare metal
smooth.ON_METAL.add('redpaint')                     # a coat over metal: metal shows where it is worn through
smooth.GRAIN['leather'] = ('pebble', .09, .009)     # kind, how big one grain is (cm), how deep (cm)
```

Grains: `pebble` (leather, polymer, rubber), `hammered` (beaten metal), `brushed` (metal; runs along x), `wood` (runs along x),
`weave` (cloth). A grain is the same size on every object. One finer than two texels cannot be drawn and fades out, so it never turns
into noise: a 70 cm rifle on a 2048 picture has texels of about half a millimetre, and its steel's brushing is finer than that.

New materials in `MATS`: `leather`, `paper`, `cloth`.

## The lit preview

`view.draw(meshes, eye, look, lamp=(x, y, z))` lights the picture with one lamp through the maps, by the same sums the engine uses.
A mesh is `(verts, tris, uv, picture, tint, materials.read(picture))`. `flat=True` shows the picture's own colours with no light.
`tests/run_materials.py out.png` writes a sheet of four balls, each plain and lit from four sides.

## In a gun's pk3 (QuestZDoom 17.3)

Read from the engine's own shaders in the test rig (`res/qzdoom.pk3`, `shaders/glsl/`) and then run in it.

| `materials=` | What goes in the pk3 | What it does |
|---|---|---|
| `worn` | the finish (`_fx`), the relief (`_n`), a grain tile every gun shares, `GLDEFS.txt`, and `shaders/<set>_finish.fp` | A gun with a life behind it: worn, dented, scratched, rusted, oiled and bled on from what it is and where it is held (`forge2/patina.py`). It reflects a room that is not there, so it needs no lamp and no light setting. The Vanilla Doom set uses it. Below |
| `shine` | normal, specular, roughness, metal, glow, `GLDEFS.txt`, and one shader `shaders/f2/shine.fp` | The engine's specular program, with roughness read texel by texel: bright steel a small hard glint, rubber a wide faint one. And with no lamp at all, metal shows a made-up room that slides over it as it turns (`F2_ROOM` in the shader; 0 turns it off). **The one to use** |
| `specular` | normal, specular, glow, `GLDEFS.txt` | The engine's specular program as it comes: one sharpness for the whole gun |
| `pbr` | normal, metal, roughness, ao, glow, `GLDEFS.txt` | The engine's PBR program. Measured and not used: see below |

The shader is one file for every gun, so the engine builds it once (the lesson of FX Lab Guns, which needs a picture copy for each look
because a shader cannot be told anything).

**What the player must have on:** `gl_lights 1` **and** `gl_light_weapons 1`. Both are off in the rig's clean settings. With
`gl_light_weapons` off a held weapon gets no dynamic light at all, maps or no maps. `gl_customshader` off drops the shader and leaves
plain `specular`. With Glow In The Dark's Fake Lights on there are no lights, so there is no shine.

**FX Lab Guns** swaps a gun's skin for a copy under another name while a look is on. The maps are tied to the skin's name, so they
fall off the gun for as long as the look lasts. Not solved here.

## Pass marks, written before the runs, and what happened

Marks 0 to 5 were written at 22:25 before any run in the engine. The VRealms handoff's four marks came at 22:35.

| # | Mark | Result |
|---|---|---|
| 0 | Nothing lost: a gun's colour picture is the same file with the maps as without | **Met.** `maps='keep'` and off give the same file (`tests/run_materials.py`). The test pistol's 9 files and Vanilla+'s 12 are byte for byte what main builds here |
| 1 | The maps say what the thing is made of | **Met**, on a bar of twelve materials. Paint worn through to metal: **not measured**, no paint on the bar wears through |
| 2 | The pk3 carries them | **Met**, all three modes |
| 3 | In the engine, no lamp: the gun within 2 of 255 of the gun without maps | **Met** for `specular`: 0.00. `shine` met it at 0.00 until 23:50, when the room reflection went into the shader **on purpose**: now what is not metal is 0.0 off and the metal, which shows the room, is -2.7 on average (the whole rifle 3.4). `pbr`: 5.1 off, metal 10.7 darker |
| 4 | In the engine, a lamp beside the gun: the brightest hundredth gains at least 25 of 255, and the shine moves with the lamp | **Met** for `shine`: 96 (99 at full size), and it moves 117 pixels. `specular` 75. `pbr` 3 |
| 5 | Under the lamp, the maps add at least twice as much on metal as on the rest, on average | **Not met with the lamp beside the gun**: 14.6 on metal, 15.1 on the rest. The stock is a big polymer face toward the lamp and takes a wide soft sheen. Met with the lamp on the other side (8.3 against 2.2). The brightest hundredth is 132 on metal against 47 on the rest both times |
| V1 | Maps off: the test pistol and Vanilla+ unchanged, byte for byte | **Met** against main built on the same machine (21 files). Against the committed files the models and scripts match and the three pictures have the same pixels in a differently packed PNG: this machine's PNG writer, on main too |
| V2 | A plain ball in brass, red paint, leather and paper, lit from four sides: the highlight moves with the light, and the base colour's top and bottom halves are within 2% | **Met.** Highlight left -33, right +32, above +30, below -29 pixels. Halves 0.4%, 0.0%, 0.2%, 0.0% apart |
| V3 | A raised stud lit from above is bright on its upper side, plain and mirrored | **Met in the preview and in the engine.** In the rig, the map adds +7 toward the lamp and -12 away from it, on both; from the side +2/+3 against -10 |
| V4 | The Lamp's burner and red paint and the Book's leather look like the same thing as the single picture | **Made, for VRealms and the owner to judge:** `pictures/materials_book_lamp.jpg`. Left two of each row are the single picture, the other four are base colour and maps under a lamp from two sides. They read as the same things. Two differences: under the lamp the leather is a brighter orange, and the lamp's wire bail is much darker and nearly lost |

Run them: `$F2PY tests/run_materials.py` (2 minutes) and
`$F2PY -m forge2.gun examples/uac_rifle.py -o out --draft --materials shine && $F2PY tests/run_materials_rig.py out sheet.png`.

## Pictures

- `pictures/materials_rifle.jpg`: the draft rifle in the engine. Top row no maps, bottom row `shine`. No lamp, a lamp beside the gun, a lamp on the other side.
- `pictures/materials_stud.jpg`: the stud in the engine, without the map and with it, lamp above, left and right.
- `pictures/materials_balls.jpg`: brass, red paint, leather and paper in the preview. Base colour, then lit from left, right, above and below.
- `pictures/materials_book_lamp.jpg`: VRealms' Book and Lamp both ways (mark V4). Made with its materials and three lines added: `METAL |= {gold, tin, wire, bailwire, burner, plate}`, `ON_METAL |= {redpaint}`, `GRAIN[leather] = ('pebble', .09, .009)`.

## What is not done, and what is not known

- **Nothing has been seen in a headset.**
- Hands, gloves and the bracer have no maps. Under a lamp they are lit plainly.
- Cube weapons (`make.py`) have no maps: only `smooth.py` paints with them.
- The engine's PBR program was not made to work. It dims metal with no lamp near (it takes the surface's own reflection off the room's
  light) and a lamp adds little, because it treats a Doom light as a real one. Not a cost: a look.
- A gun build is not byte-stable from run to run on main either: two builds of main differ in a few texels of the hand pictures and in
  one model file. So "the same as before" for a whole gun pk3 was checked file by file where files are stable, not as one hash.
- Grain direction: brushed and wood run along x on every part. A part that should be brushed another way cannot say so yet.
- The wheel of an FX Lab look, and any skin swapped by name, loses its maps while swapped.

## `materials='worn'`: a finish with a life behind it

Built for the Vanilla Doom set (the owner: "rust, blood, nicks, dents. life, mileage", then "subtle"). `forge2/patina.py` does it in two steps:

1. **Measured** in Blender, once for a shape: what each spot is made of, where it is, which way it faces, its edges and hollows, its light.
2. **Painted** in numpy, about two minutes at 2048: steel, bluing gone thin where hands and holsters rub, paint with a thickness and primer
   round its chips, walnut, dents with a rim pushed up, scratches old and new, rust that weeps from screws, soot, oil, dust, blood.

Where all that goes is read off the gun itself (`patina.plan_for`): its grips, its trigger, its port and muzzle, its screws, and the rust and
soot its design stains. A design adds to it with `Gun(life=dict(...))`: a list is added to the one worked out, `no_<name>` replaces it.

```python
life=dict(blood=[((X(50), 1.5, Z(1)), (12, 6, 5), .34, .7)],      # where, how far each way (cm), how much, how fresh (0 dry .. 1 wet)
          tallies=[((X(9.6), 1.4, Z(6.6)), 13, 1)],               # notches in the stock: where, how many, which side
          chips=.07, dents=34, cuts=70, gouges=6, fine=750)       # how much paint is gone; how many of each, for a gun the size of a shotgun
```

It does not write the maps in the table at the top, and `shop.stain()` is only heard by this finish.
