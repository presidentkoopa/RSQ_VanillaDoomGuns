# For the forge lane: how a weapon set gets its avatar

Written by the Avatar lane, 2026-12-24, at the owner's word ("a report for the Forge2 lane so that it understands how to process avatars").
Read against RSQ_VanillaDoomGuns main f50da46 and RSQ_UBQSeries main 5c6a4b38c. The code wins over this page.

## 0. NEW, 2026-12-24 13:30: one file, one command. This replaces what section 2 says about packing
His word: "i thought we baked all that into avatar? skins can stay separate".
- **Take `pk3/RSQ_Avatar_For_Sets.pk3`** from RSQ_UBQSeries main: the avatar with RSQ Melee and RSQ ShieldSaw baked in. `RSQ_Avatar.pk3` is for a load order; the script refuses it and says so.
- `python3 guns/with_avatar.py <set> <RSQ_Avatar_For_Sets.pk3> <out> [--doomguy] --forge <RS_Forge2>`. Your `examples/vanilla/pack.py` and `examples/brutality_pack.py` call it so.
- **The set may be new or finished.** One that has an avatar already gets everything of the avatar's put in new, and no gun is built. Doing it twice changes nothing.
- It also puts in how a gun is held with no button (`avatar/hold.py`; the same is in the kit now), and gives the avatar's hands a model slot of their own, for outfits.
- **Never beside such a set:** RSQ_Avatar, RSQ_TacticalRig, RSQ_Melee, RSQ_ShieldSaw. The game stops at the second one. **Beside it, if he wants outfits:** RSQ_Avatar_Skins.pk3.
- Packed and run on the rig, not in a headset: Vanilla 0.99.14 (the full list, 68 of 68) and Brutality DMR 0.1 (loaded, rifle drawn and fired, an outfit put on).
- Mended on the way in your `forge2/freehand.py`: it looked for `held = "..."`, which the kit calls `ownMag` now, so the second pistol's magazine would have dropped out of the free hand at the next build or patch.
- Keep a finished pack under 400 MiB or the bridge to his PC will not carry it. Vanilla is at 391.

## 1. Why this page
He is getting avatars from two lanes: your releases (0.99.x) and my test packs (Body Test 1 to 3). He wants one. What he was told, and what
this page assumes until he says otherwise:
- **The avatar has one source: RSQ_UBQSeries `Avatar/`.** The Avatar lane changes it. The forge lane packs what is on main and does not edit it.
- **The forge lane hands out weapon packs. The Avatar lane does not**, except a test pack for one change he has not worn yet, under a test name.
- **The glue between a set and the avatar (section 3) should be the forge's**, stamped per set like the guns. Today it is in this repo's
  `avatar/`, written for Vanilla only, and both lanes have edited it (the bridge: you at f50da46, me on the branch). Take it over when you forge
  the second set; section 5 lists what is Vanilla-only.
- **A fix to the avatar is a re-PACK, never a re-forge.** He is tired of rebuilding guns. Nothing below needs a gun built again.

## 2. What is in a pack with an avatar
| part | where it comes from | size |
|---|---|---|
| RSQ Avatar itself: scripts, both marines, menu | `RSQ_Avatar.pk3`, built from RSQ_UBQSeries `Avatar/` (from the series' root: `RSQ_OUT=<dir> python3 tools/build_all.py Avatar`). Build it fresh at packing time: the copy in that repo's `pk3/` is only as new as the last lane that built it | 17 MB |
| the bridge: two classes that know both sides | `avatar/bridge/` here | 2 files |
| the dressing: pictures, model blocks, tables, lids, all made OUT OF THE PACK | `avatar/dress.py` and what it calls | about 1 MB |

`guns/with_avatar.py <set> <RSQ_Avatar.pk3> <out> [--doomguy]` does all three: the set's files, the avatar's files (its root `.txt` lumps
renamed `.rsqav` so the engine reads them beside the set's), the bridge, then `dress.dress()`. `--doomguy` makes him the marine the pack starts as.
It refuses a set whose kit has no guest and an avatar older than 2026-12-23.

**To put a changed avatar into a pack that exists** (no forge, about a minute for 400 MB):
- avatar files only: RSQ_UBQSeries `Avatar/tools/into_pack.py <pack> <out> <avatar file>...` (it keeps the pack's starting marine)
- bridge or dressing as well: `avatar/hold_pack.py` here is the pattern (it adds what one change needs to a pack that is dressed already; `dress()` itself refuses a dressed pack)

## 3. What joins a set to the avatar
**From the kit (yours, `forge/forge2/kit`), and it must stay:**
- `@P@_LayerGuest` (extras.zs) and the two places that ask it: gun.zs `ModifyBobLayer3D` / `ModifyBobPivotLayer3D`, and the free hand. The avatar's
  forearm and upper arm are layers 71270 to 71274; the engine asks the weapon in the OTHER hand where they go, every frame; the kit hands that to its guest.
  Layers from 3000 up, except PSP_OFFHANDWEAPON, are the guest's.
- hand.zs `Suit()` (0 gloves, 1/2 first body green/blue, 3/4 Doomguy green/blue; it reads `rsqav_body`) and `SuitFrame()`; the free hand's
  pictures `@S@XG` with 16 frames (extras.zs Names line).
- `RSQAVHND.txt`, which gun.py writes: where the wrist of the hand on each gun is. The avatar's arm ends there.
- The gauntlet models named `models/rsqav/vdvr_<gun>_<pose>.md3`, `_main` among them, wearing `models/rsqav/rsqav.png`.

**The bridge (`avatar/bridge/zscript/vdvr_avatar.zs`):**
- `VDVR_AvatarArms : VDVR_LayerGuest`: gives the arm layers to `RSQAV_ArmNow.Place3D`.
- `VDVR_AvatarHands : RSQAV_WristSource`: answers the avatar about the hands. `Wrist` (where the other hand's wrist is when the set has that hand
  on the gun: mode 2 and a place, or 4 "I have the hand, I do not know the wrist"), `OwnHands` (the set draws this body's own gauntlets), `KeptHand`
  (the free hand's picture for a steadied gun with no place for it), and on the branch `HeldHand` (section 6).
  The contract for each is the comment on `RSQAV_WristSource` in RSQ_UBQSeries `Avatar/zscript/rsqav/handler.zs`, and `Avatar/docs/FOR_WEAPON_SETS.md`.

**The dressing (`avatar/dress.py`), in the order it runs:**
| what | by | reads from the pack | writes |
|---|---|---|---|
| the second pistol's wrist lines | dress.py | RSQAVHND.txt | RSQAVHND.txt |
| Doomguy's own gauntlets on every gun | dg_hands.py `recolour`, `blocks`, `sprites` | rsqav.png, doomguy.png, the set's MODELDEF | two pictures, the gauntlet blocks again at frames +8, sprite frames |
| the hand kept on a steadied gun | dg_hands.py `kept` | the free hand's blocks | MODELDEF.vdvrav |
| the other hand's wrists on each gun | off_wrists.py | the gauntlet models, before any lid | zscript/vdvr_avatar_wrists.zs |
| no looking into a wrist | solid.py | arm pieces and gauntlets | the same models with every open end closed, a wrist in Doomguy's sleeve |

Lids are for what is drawn HELD (arms, gauntlets). On the torso and legs they were tried and were worse; solid.py says why. Do not widen `WHICH`.

## 4. Packing a set: the steps
1. Forge the set as you do. Nothing in the forge changes for the avatar.
2. Build `RSQ_Avatar.pk3` fresh from RSQ_UBQSeries main.
3. `python3 guns/with_avatar.py <set.pk3> <RSQ_Avatar.pk3> <out.pk3> --doomguy`
4. On the rig, with his doom2.wad: it loads, the log has no script error, and looking level the forearm meets the hand. What 0.99.6 measured
   (RSQ_UBQSeries `Avatar/tools/rigtest/pcvr/gap.py`): gun hand 7 to 9 mm, other hand 13 mm in PC order, 7 to 9 in Quest order.
5. Say "ran on the rig, not in a headset". Nothing is done until he has worn it.

**Do not:** dress a pack twice; edit the avatar's files inside a pack by hand; tell him to load the standalone `RSQ_Avatar.pk3` with a pack that
has the avatar inside (the same class names twice: it should not load; not run here).

## 5. What is Vanilla-only today (the work for a second set)
None of it is done. It is small, and it is all names:
- The bridge is written out with `VDVR_` and reads Vanilla's own fields (`offLook` 3 to 6, `rack`, `magOut`, `Swung`, `lend`, `fistAt`,
  `AutoWrist`). It should become a kit template (`@P@_AvatarArms`, `@P@_AvatarHands`), stamped with the set.
- RSQ Avatar looks for the bridge by name: `Avatar/zscript/rsqav/own.zs` `ArmPieces` has the lists `"VDVR_AvatarArms"`, `"VDVR_FreeHand"`,
  `"VDVR_Gun"`. **That one is the Avatar lane's to change** (a question to the wrist source in place of a list of names). Say when you need it.
- dress.py, off_wrists.py, solid.py and dg_hands.py spell `vdvr_`, `VDXG`, `VDXH`, `MODELDEF.vdvrav`, `zscript/vdvr_extras.zs`, `VDVR_Pistol`.
- Doomguy's gauntlets are the first body's, recoloured. A set with hands that are not these gauntlets needs its own answer to `OwnHands`, or it
  answers no and the body's own hands are drawn.
- **A set that is not Doom needs its own body.** B.J., Simon, Little Mac and Jones exist in other packs; none has had what the two marines got
  (arms as layers of the guns, wrists on the guns, lids). Until one has, such a set ships without an avatar or with a marine.

## 6. What is NOT on main yet (he has not worn it)
Both on branch `avatar-armlayer-vanilla-not-tested`, in RSQ_UBQSeries and here. In his hands as `Vanilla_Doom_VR_0.99.10_Body_Test_3.pk3`
(your 0.99.10 + these, made with `into_pack.py` then `hold_pack.py`).
- **The body when he looks down.** In every pack so far the torso faded to a fifth and he saw two thigh tops. Now the torso, hips and legs stand
  12 cm further back as the head goes down and the torso is solid. Avatar files only: CVARINFO, MENUDEF, language.rstips, handler.zs. The cvar
  `rsqav_torso_fade` is gone (`rsqav_torso_lookfade`, `rsqav_torso_lookback`).
- **A hand that stays on what it holds**, for the break room's machines (service `RSQAV_RSQ_HandHold`). On this side: `HeldHand` in the bridge
  (rebased onto your f50da46), `dg_hands.held`, `dress.held`, `hold_pack.py`.

When he says it is good, the Avatar lane puts both on main. After that your next pack has them with no step added, and `with_avatar.py`
should then also refuse an avatar without `HeldHand`.

## 7. Limits to tell him, not to fix in the forge
- PC order: the other arm trails its hand by about 1 cm. The arm does not follow a kick, a spin or a toss (a few tics each).
- Never run on a Quest for speed, never in a netgame. The avatar has an off switch in its menu; keep it reachable.
- The first body's orange wrist ball; the other four bodies and BD22 have no lids.

## 8. When the two lanes need each other
Through the repos, not through him: this page for what stands, `Avatar/HANDOFF.md` on RSQ_UBQSeries main for what is in flight. If a set needs
the avatar to ask it something new, write it there; a new question is one more virtual on `RSQAV_WristSource` with a default, so old packs keep working.

## TWO KIT BUGS, FOUND AND FIXED 2026-12-24 (his report 06:56, on 0.99.10). Take these before the next set is stamped
Source and the reasons: branch `avatar-armlayer-vanilla-not-tested`, `avatar/free/`. `free_hand.py <pack> <out>` patches a finished pack (scripts and two small
models, no gun is forged). Ran on the rig, not in a headset. **All three are in RS_Forge2 since 08:20 the same day (its CHANGELOG).** Its `forge2.patch` would take Enemy True Bullets out of a Vanilla pack: bb1908d is not in its kit. The kit copy in this repo is older: use RS_Forge2's.
1. **`swap.py`: guns that point down with ammunition in the hand.** Reload with the hands together latches one gun to the other hand until it is full (`Helped`, `BringOne`);
   change the main gun first and the off-hand gun keeps the latch, so the NEW main gun hangs (`lend`, `hang`) for good. Also: a gun just raised had `wasOff` false, so a trigger still
   held was a fresh press. Now a gun going down, or finding another gun in the other hand, lets go (`LetAllGo`), and a held trigger must be let go first.
   Rig, every gun, single and dual, his recipe: 0.99.10 stuck with the Super Shotgun and the Chaingun; patched, 28 of 28 clean, and two runs of 300 random moves clean.
2. **`VDVR_FreeHand` must not be `+DECOUPLEDANIMATIONS`, nor any weapon in the off hand.** The engine takes a decoupled class's one BaseFrame model for EVERY layer that weapon
   calls, and only the off-hand weapon can call a layer for the off hand: each piece of Gun Cards' watch card was another whole hand, in that piece's colour. `free_hand.py` makes
   every pose a sprite frame of the same boned model and lets the engine blend from state to state. (`Ready` needs a sprite with a real picture, or the weapon cannot be picked up.)
3. The boned hands (`vdvr_bones_*.iqm`) were open at the wrist with a black lid inside: `iqmlid.py`. `VDVR_FistTwin` had no `VD0U` blocks: its gauntlet was not drawn.
4. **The free hand's wrist moves when it takes something** (his word, 2026-12-24 07:57, the super shotgun: "the wrist of the hand detaches and moves outward, as if the pivot point is in the palm").
   The held pose is turned about the palm, so its wrist goes 2 to 12 cm; each gun's `fistAt` says where. The bridge follows it (`avatar/bridge`, `Holding`, on the not-tested branch): a set's bridge must.
5. **Boned hands only bend on the rig with `nestedmap.c` built AS the rig's `libGLESv3.so`** (`robot.py` does it). `LD_PRELOAD` of it does nothing, says nothing, and every hand stands in its stiff first pose.
