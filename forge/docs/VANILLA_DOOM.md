# Handoff: the Vanilla Doom weapon set

**Done: version 0.99.2**, cleared by the owner 2026-12-22 13:26 ("this set is 0.99 ready to go"). `pk3/Vanilla_Doom_VR_0.99.2.pk3` in RSQ_VanillaDoomGuns, with RSQ Avatar
(2026-12-22 13:42) inside, wearing lillwasa's classic Doomguy as its body and the set's gloves (`avatar/` in that repo). 0.99.1 has the Slayer. The two marines are `c_doom_marine`'s look (the Slayer) and
`lillwasa_doomguy`, both in RS_Avatar `models/avatars`. 0.99 went out with the day before's, and he was rightly angry. Every set that carries the avatar is packed with `examples/vanilla/with_avatar.py`.
What is below is how it was made.

For the agent taking this on. Written 2026-12-21. The owner is presidentkoopa: he makes Doom VR mods and directs; he is not an engineer.

## The job

Every weapon of Doom 2, rebuilt as a real 3D VR gun held in **black fingerless gloves**, for stock QuestZDoom 17.3. One pk3 that takes the
place of Doom's own weapons. This is the first full set made with Forge². His words: "we are going to do vanilla doom, and start the
weaponsets", "nice gloved hands".

## Start

```
git clone https://github.com/presidentkoopa/Forge2 && cd Forge2
bash setup.sh ~/forge2 && source ~/forge2/env.sh        # 15 seconds to a few minutes; $F2PY is the Python to use
```

Put his `doom2.wad` in `~/forge2` (it is `E:\DOOMWork\doom2.wad` on his PC: ask for that folder read-only and copy that one file). Never
commit it or anything out of it. Then read `docs/RECIPE.md` in full, and `examples/uac_rifle.py`, a finished gun.

## How he wants it done

1. **From the sprite. Do not invent.** He was angry about a pistol whose side I made up. Trace the drawing: length, outline, where the wood
   is, where the metal is, the colours. If a gun has no side view, stop and ask him for one.
2. **The hand and the sprite go in together, from the start.** Not a gun first and a hand squeezed on after. Lay the sprite out in cm,
   put the hand where it would hold it, and shape the grip between the two.
   A comfortable hand has the trigger **3.8 cm ahead and 4.1 cm up** from the middle of the grip, measured along the hand's own directions
   (`Grip.ahead` and `Grip.up`). Lean the grip (`up`) to follow the drawing: (.25, 0, .97) is a pistol grip, (.6, 0, .8) a shotgun's wrist.
3. **Show him each gun next to its sprite** before it counts as done.
4. **Doom's own sounds, damage and speed.** The table below is from the engine's own scripts.
5. Hands the same across every set. Smooth motion. Reload by hand.
6. Plain, short answers. When he asks a question, answer it before doing anything else. Don't undo work because he asked about it.
7. **No subagents without asking him first.** Say how many and what they cost, and wait for a yes.
8. Never start the game on his PC. Test with the robot here. Nothing is "proven" until he has worn the headset.
9. Give him a test pk3 with a new name each time. Never replace a released one.

## The guns

Side drawings are the pickups. `python -m forge2.wad $F2_IWAD out SHOTA0` pulls one out. Held frames show the back and the hands.

| Gun | Side drawing | Held frames | Ammo, a shot | Damage | Tics between shots | Sound |
|---|---|---|---|---|---|---|
| Pistol | **none** | PISGA0..E0 | Clip, 1 | 5 x (1 to 3) | 19 | weapons/pistol |
| Shotgun | SHOTA0, 63 x 12 | SHTGA0..D0 | Shell, 1 | 7 pellets of 5 x (1 to 3) | 37 | weapons/shotgf |
| Super shotgun | SGN2A0, 54 x 14 | SHT2A0..H0 | Shell, 2 | 20 pellets of 5 x (1 to 3) | 57 | weapons/sshotf, sshoto, sshotl, sshotc |
| Chaingun | MGUNA0, 54 x 16 | CHGGA0, B0 | Clip, 1 | 5 x (1 to 3) | 4 | weapons/chngun |
| Rocket launcher | LAUNA0, 62 x 16 | MISGA0, B0 | RocketAmmo, 1 | actor `Rocket` | 20 | the rocket makes its own |
| Plasma rifle | PLASA0, 54 x 16 | PLSGA0, B0 | Cell, 1 | actor `PlasmaBall` | 3 | the ball makes its own |
| BFG 9000 | BFUGA0, 61 x 36 | BFGGA0..C0 | Cell, 40 | actor `BFGBall` | 40, fires 30 in | weapons/bfgf |
| Chainsaw | CSAWA0, 62 x 24 | SAWGA0..D0 | none | 2 x (1 to 10) | 4 | weapons/sawup, sawidle, sawfull, sawhit |
| Fist | none needed: the glove | PUNGA0..D0 | none | 2 x (1 to 10), x10 berserk | 17 | *fist |

Shotgun sprite: 1.55 cm a pixel makes it 98 cm long. Work the others out the same way, from how long the real thing would be.

**Reloading.** Doom's guns never reload; his VR sets do. From his earlier decisions on Vanilla+: every gun reloads, the chaingun from an
ammo box under it, and the BFGs do **not** ("the battery looks bad"). So: shotgun shell by shell with a pump, super shotgun breaks open,
chaingun box, rocket launcher and plasma rifle a magazine or cell. Check this list with him once, in one question, with the pistol's.

**The pistol.** Doom draws it only from behind. He dropped it for now. A set needs one, so ask him for a side view or which real pistol to follow.

## What the kit can and cannot do yet

| Works, tested in the game | Not written |
|---|---|
| Magazine guns (rifle, pistol): `loading='magazine'`, `works='handle'` or `'slide'` | Break-open (super shotgun) |
| Shells and a pump (shotgun): `loading='shells'`, `works='pump'` | Melee: fist and chainsaw. Take it from RS_Castlevania `vr/pk3/zscript/rscv/`: its axe chops and stabs with either hand |
| | Holding a gun in each hand |

`loading='belt'` (no reload) and `missile='Rocket'` are written and have never been run.

Working with his RSQ mods (Wheel, Tactical Rig) needs his BD22 names: read `weaponsets/VR_WEAPONSET_LESSONS.md` in RSQ_UBQSeries, section 3,
before the set is finished. The kit already steps aside for `RSQ_Hands`.

## Who is doing what

Two sessions share this repo. `git pull --rebase` before every push, and commit by naming files, never `git add -A`.

| Piece | Who |
|---|---|
| Shotgun, the sprite-match check, taking the place of Doom's own weapons, anything in `forge2/` | the first session, now. Marked done here when it is |
| Chaingun, rocket launcher, plasma rifle, BFG (all in `examples/vanilla/`, one file a gun) | **you, start here** |
| Super shotgun, chainsaw, fist | after that, whoever is free |

Give each gun its own file with a `GUN = Gun(...)`, so two people never edit one file. `examples/vanilla/set.py` gathers them.

A gun takes roughly five minutes to build in full and three to check. Use `--draft` while shaping it. Don't run two checks at once: the
robot's hands lose their timing.
