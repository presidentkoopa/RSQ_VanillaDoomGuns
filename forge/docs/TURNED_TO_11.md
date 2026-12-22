# Forge² turned to 11: the work order

Written 2026-12-21 23:25. **This page is the plan and the record.** A session that wakes with no memory reads this first.

## What the owner asked

- 22:06 "this thing needs to learn material maps. what else can we do to make it crazier?" Then, of eight ideas: "all of it".
- 22:45 "fuck quest we play pcvr did you see those rsq castlevania repo weapons?"
- 23:17 "physics? i mean like, if we generate a mesh with a strap, or that dangling axe chain in castlevania? the mit stuff from our RSQ whip?"
- 23:19, of eight more ideas: "can we recreate the castlevania-level quality now? provided we bridge to my pc? i want all of this,
  please, can you get this done on your own using some reminders?"

The bar is the Castlevania set (`presidentkoopa/RSQ_Castlevania`, `forge/`): 370,000 to 490,000 triangles a weapon, 4K pictures baked on
his RTX 3080 Ti, detail cut as real geometry from a drawing, asleep and awake looks. Nothing is held back for a Quest.

**12-21 23:53: the owner is switching this session from Fable to Opus.** Whoever wakes: this page and the repo are all there is to go on.

## How this runs

A reminder wakes the session. Each wake:

1. Read this page. Take the **first item below that is not done**. Do not pick a smaller one.
2. Its pass mark is already written here. Build to it. Met means stop and move on; not met is written down as not met.
3. Commit and push to Forge2 `main` when its tests pass, to a branch marked not tested when they do not. Work in another repo
   (Castlevania) goes on a branch there, never its main.
4. Tick the item here with what was measured, and the commit.
5. Tell the owner in one short message: what was built, how it was checked, what is not done.
6. Set the next reminder. Stop setting them when every item is done, or when everything left waits on him: then say so.

**Six lanes are making weapon sets with this repo's `main`** (the owner, 12-22 00:17). So on `main`: nothing that changes what an existing
design builds, renames its files or stops its build, unless it is asked for by a new option. New rules warn first. Say in CHANGELOG what a
lane has to know. Test with the draft rifle, the test pistol and Vanilla+ before every push.

Rules that do not bend: no subagents without asking him. Never screen control on his PC: the bridge only. Never ask him for reports
or homework. Never comment on his hours. Plain, short answers; his question before anything else. "Done" needs a test count, a picture
or a log line; anything else is "reasoning only". Nothing is proven until he has worn the headset, and no item claims that.

## The bridge to his PC

`E:\DOOMWork\_tools\claude_bridge_UZDXREMA` (this session was given the folder at 23:20). It runs only while its window is open on his PC.

- Write `requests\<id>.req`: line 1 the action, then one argument a line, CRLF. It answers in `responses\<id>.out`, last line `EXIT=<code>`.
- `blender` runs `scripts\<script>` headless with the arguments after it. Blender 5.1, OptiX, **numpy only** (no scipy, no Pillow).
- `scripts\forge_run.py` (the Castlevania forge's) runs `work\forge\<job>\render.py` on the GPU. A 4K 64-sample bake took it 10 to 20 s.
- It exits 0 even when the script failed: look for the script's own last line. A request can be read half-written and fail with
  `EXIT=99`: send it again under a new name.
- From the cloud session: files go there with `device_commit_files` (from `/mnt/user-data/outputs/`), come back with `device_stage_files`.
- **Probed 12-21 23:22** (`f2probe_a1`, answered in 12 s): Blender 5.1.0, Python 3.13.9, numpy 2.3.4, no scipy, no Pillow, no cv2.
  Cycles sees the RTX 3080 Ti under OptiX and CUDA, and an i9-9900KF with 16 threads.
- Another lane is using the same queue tonight (requests named `rb0..`). Jobs wait their turn; name ours `f2...`.
- In a fresh cloud workspace: `git clone` Forge2, `bash setup.sh ~/forge2 && source ~/forge2/env.sh`, then `$F2PY` is the Python
  with Blender in it and `~/forge2/rig` is QuestZDoom 17.3 for the robot.

## The items, in order

Each has its pass mark. `[ ]` not started, `[~]` started, `[x]` done.

### Getting to the bar

- [x] **0. Material maps.** Done 2026-12-21, `d638154`. `docs/MATERIALS.md`.
**Changed 12-21 23:27.** The owner: "i am baffled that this is such a big task given the castlevania set exists". He is right. The
Castlevania forge already is the pipeline, so items 1 to 3 became: take it in as it stands, add maps to its bake, prove it on its dagger.

- [x] **1. The Castlevania forge inside Forge².** `forge2/forged/`: its dagger's scripts as the template (the Castlevania lane named
  the dagger and made its folder whole, `77d2f5a`), its brief and its lessons, `python -m forge2.forged new <folder>`.
  *Checked:* from a fresh copy here the dagger's drawing ran in 10 s, its solids in 4 s (1,365,764 triangles), its game model in 19 s
  (370,709). Not re-run from Forge²'s own copy after the last template refresh: **do that first next wake**.
- [x] **2. Bakes on his 3080 Ti, and material maps for a forged weapon.** `forge2/forged/bridge/f2_forge_maps.py` is in the bridge's
  `scripts\`. It bakes normal, roughness, and what feeds Metallic and Base Color from the maker's own materials, into
  `work\forge\f2_<job>\`. `python -m forge2.forged.maps` makes the pictures, the shader and the GLDEFS.
  *Measured:* the dagger's four 4K maps, 158 s, 160 s, 108 s and about 110 s, two running at once; 100 MB each back in seconds.
- [~] **3. The Castlevania dagger with material maps.** On branch `forge2-materials` of `RSQ_Castlevania` (`ae95437`), `vr/MATERIALS.md`.
  *The written pass mark is NOT met:* under its own awake light the blade's brightest hundredth gained 12 of 255, not 25, and a lamp
  beside it raised only a few dozen pixels. The blade's picture is already near white and a surface that polished gives a pinpoint
  glint. With no light the picture was unchanged (0.00), as asked.
  *What worked instead is item 5, built for it:* with the room in the shader the blade darkens and brightens as it turns, with no
  lamp: 721 to 995 pixels at least 25 brighter, faces away from the lights darker. `renders/dagger_materials_turned.jpg` there.
  **Waits on him:** whether the blade looks better that way. It is a different look, not only an added one.
  **The owner, 12-21 23:53: "just forge, nto castelvania. this is forget stuff."** The Castlevania branch stays unmerged and nothing
  more goes into that repo. This work lives in Forge2: the picture is `docs/pictures/forged_dagger_turned.jpg`, the maps are rebuilt
  from `work\forge\f2_dagger\` on his PC with `python -m forge2.forged.maps`.
- [x] **2a. Gun grips, faster and judged.** The owner, 12-22 00:02 and 00:07: "i thought we had improved the hand solving?", "quakevr was
  specially meant to solve hands shit how the fuck did we fucking miss that". Only props had been improved; guns were left on the old
  solver though his QuakeVR note of 12-21 17:41 said what to do. *Measured:* the UAC rifle's three hands, 120 to 140 s before, about 8 s
  now, the same seats to the last digit; four bad grips that passed "5 of 5 fingers" now fail with the reason. `tests/run_grips.py`.
- [x] **2b. Quake VR's own solver on this hand: tried, mark NOT met, not used.** `forge2/qvr.py`, `tests/try_quakevr.py` (12-22 00:55).
  *Met:* it takes Forge²'s hand, 0 hinges turned, and answers in about 1 ms a try (30 tries, 20 to 40 ms).
  *Not met:* its seats fail `forge2/grips.py` on all three of the UAC rifle's hands when Forge²'s fingers close there. It puts a handle about
  2 cm deeper in the palm: its hand's thumb starts at the wrist, ours 4.3 cm behind the knuckles, so ours is inside the gun. With our own search along the
  palm added, support and magazine pass, the main hand still fails, and there is little time saved. The test pistol was not run.
  *So:* guns with a baked hand (stock QuestZDoom) keep Forge²'s solver, now 1 to 5 s a hand. For UZDXREMA the hand to give it is the RS Avatar
  body it closes in the game, writing a PoseBench seat, not this one. Not started; it needs a word from him first.
- [ ] **2c. Engraving baked from a big model into a normal map**, so a game model can be lighter. The half of item 2 that was left out when
  the list was cut. *Pass mark:* as first written: a test plate with FORGE cut in, the game model under a tenth of the big one's triangles,
  lit from four sides within 8 of 255 of the big one.
- [ ] **3a. The first Venturous weapon, forged: the Webley, with its machete and its torch** (`docs/VENTUROUS.md`; class `Webley`,
  the start weapon). Made in `examples/venturous/webley/` from `python -m forge2.forged new`, from the pickup `WEBI` (flat side view),
  the wheel picture `HWEBC0` and the held frames `WEB_`, `MACH`. The hand first (Castlevania's first lesson): seat it with
  `forge2.hold` before detailing. The pk3 is in his folder `D:\SteamLibrary\steamapps\Common\DooM VR` (read-only), as three 7z parts.
  *Pass mark:* its side view laid over the pickup sprite at the same scale covers it within 2 pixels of outline all round; a 4K
  bake from the bridge; held in the rig over Venturous MAP01 with no script error; a picture of it beside its three source pictures
  for him. Nothing invented that the pictures contradict.
- [ ] **4. Budgets for PCVR.** `gun.BIG` (40,000 triangles) and the 2048 picture go; a set says its own. *Pass mark:* the rifle builds
  at 4096 through the bridge and loads in the rig with no error.

### His eight of 23:18

- [~] **5. Reflections with no lamp.** In `shaders/f2/shine.fp` since 12-21 23:50: where the metal map says metal, the picture is
  multiplied by a made-up room seen in the surface (`F2_ROOM`, 0.85). Seen on the dagger and the rifle in the rig. **Not yet measured
  against the mark below** (two poses 20 degrees apart, `gl_lights 0`). On the rifle with no lamp: metal -2.7 of 255 on average,
  what is not metal 0.0.
  *Pass mark, in the rig with `gl_lights 0`:* turning the gun 20 degrees changes its metal by at least 12 of 255 on average and the
  rest by under 3; the gun's average brightness stays within 5 of the gun without it.
- [ ] **6. Asleep and awake for any weapon.** A design names what wakes; Forge² bakes both looks and the glow map, gives it a light,
  and writes FX Lab's list of which frames show the gun's own body. *Pass mark:* a test weapon wakes on the trigger in the rig, lit
  in a dark room (glow map), and the written frame list matches the frames the pk3 has, name for name.
- [ ] **7. A set's style sheet.** One file of palette, materials, motifs and wear that every weapon of a set is painted through.
  *Pass mark:* three Venturous weapons built from one sheet share its materials texel for texel (same `MATS` numbers), and changing
  one colour on the sheet changes all three.
- [ ] **8. Sights that line up.** The robot looks down the sights. *Pass mark:* for the rifle, the point the sights point at and the
  mean of five shots at 10 m are within 3 cm; a gun whose sights are off fails the check.
- [ ] **9. True left-hand models.** *Pass mark:* a gun with lettering, held in the left hand in the rig, reads the right way round, and
  its hand is a left hand on the right side of the gun.
- [ ] **10. Dropped magazines and brass.** They fall, bounce, ring by what they are made of, and stay. *Pass mark:* in the rig a
  dropped magazine comes to rest on the floor within 2 seconds, plays a sound on its first two bounces, and is still there 10 seconds on.

### Physics that hangs (his question of 23:17)

- [ ] **11. Hangs, slings and belts.** A design says "a chain off this ring", "a sling from here to here", "a belt out of this port".
  Forge² makes the pieces, writes the script (the Castlevania dangle for strings; the MIT Newman Lab whip numbers, as RSQ Whip uses
  them, for stiff ones) and keeps it out of the gun and the hand with the distance maps `forge2/live` already makes.
  *Pass mark, in the rig:* a chain of 12 pieces hangs within 5 degrees of straight down at rest, swings and settles within 3 seconds
  of a sharp turn, and no piece is ever more than 2 mm inside the gun or the hand over a 10-second shake. A sling tied at both ends
  never stretches past its length by more than 3%.

### The first eight (22:06), less what is covered above

- [ ] **12. Wear that knows the hand.** Polish and worn finish exactly where the fingers and palm sit. *Pass mark:* on the rifle, texels
  under the main hand's cubes are at least .1 less rough than the same material elsewhere, and nothing else changes.
- [ ] **13. Ammo you can see.** Rounds in the cylinder, magazine and belt that count down. *Pass mark:* in the rig the revolver shows 6,
  then one fewer after each shot, by counting cartridge pixels.
- [ ] **14. Every part worked by hand.** Bolt, lever, hammer, break-open, with the fingers following (`work.py`). *Pass mark:* each of
  the four cycles in the rig with the hand within 3 mm of the part through its travel.
- [ ] **15. A whole set in one command**, every weapon on a sheet beside its sprite with a match score. *Pass mark:* the sheet for
  three weapons, each score reproducible to the same number twice.
- [ ] **16. Scopes you look through.** *Pass mark:* in the rig the scope's glass shows the far wall larger by its stated power, within 10%.
- [ ] **17. Material drives sound and haptics.** *Pass mark:* knocking the steel barrel and the wooden stock on a wall plays two
  different sounds, chosen from the metal map, logged by name.
- [ ] **18. Grab it anywhere.** The live solver in the engine. This is UZDXREMA engine work and needs its own page there.
  *Not started and not scoped here.*

### Left over from material maps

- [ ] **19. Maps for hands, gloves, the bracer and cube weapons.**
- [ ] **20. FX Lab looks keep the maps** while a look is on.

Dropped: the barrel that glows hot. He removed heat from FX Lab on 12-15 because orange is a legendary colour.

## Record

| When | Item | What | Checked how | Commit |
|---|---|---|---|---|
| 12-21 23:19 | 0 | Material maps | `tests/run_materials.py`, `tests/run_materials_rig.py` in the QuestZDoom 17.3 rig | `d638154` |
| 12-21 23:55 | 1, 2 | The Castlevania forge taken in; map bakes on the 3080 Ti | the dagger rebuilt here from a fresh copy; four 4K maps baked on the bridge and brought back | Forge2 branch `forged` |
| 12-21 23:55 | 3, 5 | Maps and the room reflection on the Castlevania dagger | `python -m forge2.forged.rigproof` and a five-angle turn in the rig; mark 3 not met, see the item | RSQ_Castlevania `forge2-materials` `ae95437` |


## 2026-12-22, 02:16: the owner's go on a changed order

He wants whole sets, fast, at Castlevania quality. In this order, on branch `one-forge`:

1. **One shared forge: done.**
2. **The one boned hand: done**, in all nine Vanilla Doom guns and the Webley. Left: seating the hand on the solids before anything is baked; a headset.
3. **The shelf: done** for materials (about 65), an engraver and a sample sheet. Left: chains and other danglers; ornament for places (temple carving, glyphs, serpents, maps).
4. **The quality check: done** (`forge2/bar.py`).
5. **The queue: done here** (`forged/bridge/order.py`), tested on this machine. Left: one real round trip; his PC went offline before it.
6. **The Webley: done.** It plays, it passes, and it stands beside the dagger (`docs/pictures/dagger_and_webley.jpg`). Left: its light baked at 4096 on his PC (now 2048).

## 2026-12-22, 03:42: who it is for

> "im using it for Blade of Agony, Venturos, Project Brutality, Brutal Doom, Brutal Wolf, Blood, Bloom, Aliens, GoldenSouls, Wardusted, and more"

So no one style. **Look packs**: a mod's metals, wear, ornament and hands in one named file that a design picks; the forge, the one hand, the reloads and
the parts are shared by all. **Done:** `kit/packs.py`, six to start with. The mods named beside them are a guess at whose look is whose: nobody has read those mods for it yet.

**Next:** the parts bin (screws, grips, barrels, cylinders, sights, ready to reuse); ornament for places; then the Venturous set, its levels read first.

## 2026-12-22, 07:10: "Forge first, no set yet"

Asked which mod gets the first showpiece set, he chose the forge. So, in order: **the parts bin** (`forge2/forged/kit/bin.py`), then **carving for places and for each look pack**
(`kit/ornament.py`), then things held in the other hand (torch, blade), which nine Venturous weapons and most of the mods need.

## 2026-12-22, 07:27: the mods

> "Blade of Agony. Blood. Bloom. Doom. Heretic. Hexen. Wardusted / IceSpiders / ShadowWarrior / Pirate Doom / Hocus Doom (great fun to be had here w/ gestures), HacX
> GoldenSouls, Doom64, BWolf, BDoom, Aliens. i recommend i send you each file and you go crazy lookin around and designing parts and decals and textures and shit"

With Venturous and Project Brutality from before. Each file, when it comes: `forge2/scout.py` lays it out, then its own look pack, parts, carving, decals and textures.
Hocus Doom: gestures.

## 2026-12-22, 08:04: "why are we making weapons?"

He had chosen "Forge first, no set yet", and the session began on an MP40 and four other guns, shared between mods. Both were wrong, and stopped. **Do not start a weapon until he
says so**, and never share one between mods (`docs/MODS.md`). What the mods were sent for, in his words: "lookin around and designing parts and decals and textures".
