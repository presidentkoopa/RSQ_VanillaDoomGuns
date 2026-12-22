# Forge: lessons from seven weapons (2026-12-21)

Written for the Forge2 lane, which is taking this pipeline (design, build, lowmesh, bakeit, the bridge) into Forge2.
It answers three things: which folder to copy, what the scripts read that was not in the repo, and what cost the makers
time that the per-weapon `NOTES.md` do not already say. The last part is what I would change for an eighth weapon.

## 1. The folder to copy: `forge/dagger/`

The dagger is the cleanest. It is one rigid thing: no frames, no moving part, nothing that hangs free, one entry of one
word in `integrate.py`'s `KIND` table. Its scripts find everything beside themselves (`W_`/`HERE` are the script's own
folder); none of them names a path on a machine. As of today the folder is complete: it was missing `hand.py`,
`shoot.py` and `tex.py` (they were only in the maker's working folder) and every file the scripts read.

| step | command | reads | writes |
|---|---|---|---|
| draw | `design.py` (imported by build) | nothing outside itself | the drawing board: height maps and masks, 100 dots a cm |
| build | `python3 build.py` | `design.py` | `parts.npz` (the solids), the eight mask pictures `bm1-4 gm1-2 pm1-2.png` |
| game mesh | `python3 render.py shot=low` | `parts.npz`, `lowmesh.py` | `low.npz` |
| hand for the pictures | `python3 hand.py dagger` | Forge2, `vr/seats.pkl` | `hand.npz`, `skin.png`, `leather.png` |
| bake | `render.py shot=bake glow=0|1 size=4096 out=calm|wake` (runs `bakeit.py`); on the bridge through `forge_run.py` | `low.npz`, the mask pictures | `calm.npy`, `wake.npy`, `emit0.npy`, `emit1.npy` |
| beauty shots | `shoot.py <shot> <res> <spp> <glow> <out>` | `parts.npz`, masks, the hand files | pictures |
| what the game draws | `gamelook.py tex=calm.png shot=side out=g.png` | `low.npz`, a texture, `hand.npz` | a picture |
| into the set | `python3 forge/integrate.py dagger forge/dagger/low.npz <folder of the four .npy>` | below | `vr/pk3/models/rscv/dagger*.md3`, its looks and glow maps, `vr/looks.json` |

Checked today: `integrate.py <kind> forge/<kind>/low.npz` (models only) gives back the shipped `.md3` byte for byte for
the dagger, cross, holy water, bible and stopwatch, with the old Forge2 (940c4ba) and with the new one (9726a5e).
`hand.py` gives the maker's `hand.npz` byte for byte, with both.

Do not copy from: the **axe** (the first one: its folder holds the experiments, `play2-4.py`, and its scripts name
`/home/claude/axe`), the **cross** (its `design.py` reads the mod's sprite from a path on my machine), the **bible** and
**stopwatch** (frames and several models), the **whip** (its own exporter, `export.py`, and `forge/whip_in.py`).

## 2. What the scripts read that was not in the repo

Now in the repo:
- **`forge/_example/`**: what every maker was told to copy (`forge/BRIEF.md` names it). It is not `forge/axe`: it is a
  trimmed copy with the finished picture (`axe_result.png`) and the hand files. Only its `hand.py` was changed, to find
  Forge2 and the seats from the repo.
- **`forge/<kind>/low.npz`** for all seven, and `forge/whip/game/*.npz`: the game meshes `integrate.py` and
  `whip_in.py` take as their first argument. They were only on the cloud machine. The copies on the owner's PC
  (`work\forge\<kind>\`) are older: the dagger's there is 5.5 MB, the final one is 27.6.
- **`forge/dagger/parts.npz`**, its mask pictures and hand files: the template, whole.
- `hand.py` (every weapon) and `forge/hands.py` no longer name `/home/claude`: Forge2 is `F2` or a checkout beside the
  repo; the seats and the game meshes are found from the script's own place.

Still outside, and why:
- **Forge2 itself** (`forge2.hand`, `gamehand`, `bake`, `grid`, `mesh`). `F2=<checkout>`, default `../forge2`.
- **The mod's game file**, `Castlevania.ipk3` (`ART`, default `/mnt/user-data/uploads/DooM VR/Castlevania.ipk3`).
  `integrate.py` imports `designs/whip.py` and `designs/subweapons.py`, which read the sprites out of it for the hold
  point. It is the mod author's file, on the owner's PC in `DooM VR`; it is not copied into this repo.
- **The 4K bakes**, `calm.npy wake.npy emit0.npy emit1.npy` (100 MB each; the whip also `red`, `emitr`). They are on
  the owner's PC, `E:\DOOMWork\_tools\claude_bridge_UZDXREMA\work\forge\<kind>\`. `integrate.py --tex` needs them.
- **`parts.npz` of the other six** (18 to 41 MB each): on the cloud machine and, in an older state, on the owner's PC.
  `build.py` makes each again in minutes.
- Machine paths remain in `forge/axe/*`, `forge/cross/design.py` (the sprite), every `play*.py` and `forge/look.py`
  (the rig at `/home/claude/f2`), and the default hand-texture folder in four `gamelook.py`.

## 3. What cost time, that the notes do not say

**The hand came last, and it should come first.** Each weapon was shaped, baked and shipped on a seat (`vr/seats.pkl`)
solved on the old cube-built designs. Only afterwards were the hands closed again on the real forged shapes
(`forge/hands.py`, `vr/HANDS.md`). That cost a whole extra pass over seven weapons, moved the bible 129 degrees in the
hand after its pictures were made, and left the hand's painted shading for a pose it no longer has. `hand.py` still
reads the old seats, so `hand.npz` in every folder is the old pose.

**Forge2 could not put a hand on a finished model by itself.** `forge2.model` on our `.md3` proposed wrong holds and
rightly refused them: an MD3 carries no hold marks. Holds had to be written per weapon. The maker of a weapon knows
where it is held; that knowledge was thrown away at `integrate.py` and rebuilt by hand later.

**Seven copies of the same scripts.** Every folder has its own `render.py`, `bakeit.py`, `lowmesh.py`, `gamelook.py`,
each a little different. A fix in one (the bake that resumes, the bake that loads only `low.npz` to stay in memory)
never reached the others. Two makers found the same memory fix separately.

**One table everyone edits.** `integrate.py`'s `KIND` table and `vr/pack.py` were changed by every maker and every
later agent. Each merge of two agents' work conflicted in those two files.

**The bridge.** About half of all requests failed with `EXIT=99` and a 338-byte `.out` (two workers seem to take the
same request, or it is read half written). The cure was to queue it again under a new name. A job also failed without
saying why when one input file had not been uploaded (the stopwatch's `crystal_hi.npz`). And the bridge's copy of a
weapon's files went stale: nothing says which `low.npz` a bake was made from.

**Memory on the cloud machine.** Notes say bakes were killed. Not in the notes: mixing five 4K looks in `integrate.py`
was killed too, until it was done in bands of rows; and a heavy model changes the rig's timing, so a test that reads
speed (the dagger's fan of three) read 0 m/s until the rig was given the small models (`LIGHT=1`).

**The packer deletes what it does not know.** `vr/pack.py` empties `pk3/sprites` and writes blank ones, and
`tests/rig.py` removes the staged folder. The first real sprites in the set (the crashes' light) vanished from every
test pack until both were taught to keep them. `vr/build.py` is worse: it writes the old small models over the forged
ones. It must not be run, and nothing stops it.

**Size.** Five 4K looks a weapon is 540 MB a pack. That is over the 400 MB one file may be to reach the owner, so the
pack is in three parts, with a 1K edition beside it; nine test builds filled his C: drive.

**"Loaded" is not "seen".** Several things shipped with a log line and no picture (thrown bible's leaves, flight
lights, the red strike). The rig's default room is bright and its dynamic lights are off, so anything made of light
cannot be judged there. `PICS=<folder> DARK=1 python3 tests/<test>.py` now saves pictures from any test in a dark room.

**ZScript, three times.** A script lump cannot name a class from a later lump (spawn it by name); a menu lump that adds
to a menu must sort after the lump that makes it; `cross` and `out` are reserved words.

## 4. What I would change for an eighth weapon

1. **Solve the hold first, on the drawing, and carry it with the weapon.** The maker writes the hold (kind, axis, where
   the palm is, what moves) next to `design.py`; build keeps it in `low.npz`; the hand in every picture and bake is
   that hold. No second pass, and the hand's shading is baked for the pose it ships with.
2. **One pipeline, one small file a weapon.** `render.py`, `bakeit.py`, `lowmesh.py`, `gamelook.py` live once (in
   Forge2). A weapon is `design.py` plus a short description: parts, triangle budget each, what is free, what turns
   and round which axis, its looks. `integrate.py` reads that file; nobody edits a shared table.
3. **Every output says what it was made from.** `low.npz` and each bake carry a stamp (the hash of `parts.npz` and of
   the scripts). The bridge refuses a bake whose `low.npz` is not the one named, and lists what is missing before it
   starts Blender.
4. **Keep the small truths in the repo as you go**: `low.npz`, the mask pictures, the hand files. Bakes stay on the
   owner's PC, but with a list in the repo of which file is where and its stamp.
5. **A weapon is not handed in without three pictures from the game**: in the hand, awake in a dark room, and doing its
   own thing (thrown, opened, stopped). One command makes all three.
6. **Decide the texture budget before baking.** Bake at 4K, ship looks at the size the part needs (a grip inside the
   fist does not need what a blade does), and count the pack's megabytes in the hand-in.
7. **Budget triangles by what is seen.** The dagger spends 100,000 on a grip that is inside the fist except in flight.
   A flight model and a held model can differ.
8. **Material maps** (the Forge2 lane's next step) fit here: `build.py`'s mask pictures already mark, part by part,
   what the paint needs to tell apart (on the dagger: the ground edge, the engraving, the fuller, the hamon, the glass
   and its leading), and each part is one material family (steel, leather, wire). So roughness and metal can be written
   from the same masks in the same bake pass. I have not started them.
