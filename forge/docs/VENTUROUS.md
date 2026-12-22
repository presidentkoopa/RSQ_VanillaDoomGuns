# Handoff: the Venturous weapon set

## How this set must look (the owner, 2026-12-22)

> "when we do the set for real we need to back off the latin thing (we may have leaned too far into castlevania. venturos is an adventure,
> indiana jones thing, every weapon has some kind of realation to the locations tjhere in). badas revoilver tho"

- **No Latin, no Castlevania.** It is an adventure, Indiana Jones.
- **Every weapon belongs to a place in the mod**, and what is cut into it, wrapped round it or hung from it comes from that place. Read the
  levels before drawing: which weapon turns up where, and what that place is built of.
- The engraved Webley (scroll, AD INCOGNITA) is the proof that the forge can do it, not the set's look. He likes the gun. Not to be changed now.
- `kit/ornament.py` has Victorian scroll, letters, roses, crosses and chequering. The set needs more words than those: temple carving, glyphs,
  serpents, maps, whatever its places give.

## His answers (2026-12-22, 07:10)

- **Not started yet, on purpose**: "Forge first, no set yet". The parts bin and the carving come before any set.
- **The six with no side view** (MG42, Thompson, Macuahuitl, dynamite, spade, flare pistol): work from **the real thing**, matched to the mod's own angled pictures.
- **Torch, machete, sword in the other hand: separate things you grab.** Draw it from the body, swing or throw it, use it with any gun. Not fixed pairs.
- **The Yeti claw: over the glove.** The same hand underneath, fur and claws strapped on top.

For the agent taking this on. Written 2026-12-21. The owner is presidentkoopa: he makes Doom VR mods and directs; he is not an engineer.

His words, 2026-12-21: "get me a handoff for Veturos and the Forge so i can get weapons for it please".

`CLAUDE.md` still names Vanilla Doom as the set being made and says not to start another until he says so. Him handing you this page is
him saying so. If he has not handed it to you, do not start.

## The job

Every weapon of **Venturous 1.7.2** rebuilt as a real 3D VR weapon in the same hands as every other set, made with Forge². One pk3 loaded
after Venturous. Venturous has 40 weapons in the game and 7 cut ones. Nothing has been built yet: this page is the survey.

## Where Venturous is

On his PC: `D:\SteamLibrary\steamapps\Common\DooM VR\Venturous_1.7.2.pk3`, 712,709,150 bytes. The same folder holds it as
`Venturous_1.7.2.7z.001`, `.002`, `.003`. Ask for that folder **read-only** and stage the three 7z parts (the pk3 is over the size of one
staged file). `pip install py7zr`, extract, and you have the pk3. It is a zip: read it with Python's `zipfile`.

In the same folder: `___Sourceport` (IWADs, `qzdoom-15-6-Windows-64bit`, `qzdoom-16-RC1-Windows-64bit`, `xr`), `__Games` (other mods).
A subfolder is named "not relevant for claude project": leave it alone.

## What Venturous is

"Venturous - In The Footsteps Of The Fallen" by Pixelfox. A GZDoom mod on the Doom 2 IWAD, MAP01 to MAP28 and a tutorial map, all UDMF.
Its own words: "A Indiana Jones/The Mummy/old Tomb Raider style adventure". The pk3 also carries Gearbox (a weapon wheel), DamNums and
"Venturous Frozen Enemies".

- Weapons are DECORATE, in the pk3's root: `weapons.txt`, `weapons2.txt`, `weapons3.txt`, and `cutweapons.txt`, which is switched off by
  a commented line in `decorate.txt`.
- The player is `Explorer : Doomplayer` (`decorate.txt`), view height 45, starts with `Webley` and 36 `WebleyBullets`.
- The pk3's `Models/` folder is scenery only. **There is no 3D model of any weapon.** Everything is built from pictures.
- Its ZScript asks for version "4.5", and the weapons use `A_Overlay`, `A_OverlayRotate` and `A_OverlayPivotAlign`.
  **Whether Venturous loads in QuestZDoom 17.3 has not been checked.** Prove that before building a single gun.

## How its weapons behave, for VR

1. **No reloading.** No weapon in the three files reads the reload key (`WRF_ALLOWRELOAD` appears 0 times). Guns fire from the ammo pool;
   bolts, levers and break-opens are animation between shots. His VR sets reload by hand, so reloading is added, as in Vanilla Doom.
2. **The second trigger does a different thing on each weapon:**
   - `Webley`: a machete lunge that throws the player forward (`A_ChangeVelocity(12,0,0)`).
   - The torch weapons: swing the torch; with 2 or more `TorchAmmo`, throw it (`ThrowingTorch`). The torch is also the light.
   - `MP40`: switches to `MP40torch`.
   - `K98`, `Arisaka`, `Lewis`, `EnchantedJezail`, the launchers: zoom. `ArisakaSniper` zooms 3x behind a scope picture (`SCOP`).
   - `Type100`, `NambuMG`, `TrenchgunCamo`: a bayonet stab. `C96Gunto`: a sword cut.
   In VR most of these stop being a button: the other hand holds the torch, machete or sword and swings it; the scope is looked through.
3. **Nine weapons are a gun with something in the other hand** (torch, machete, sword), and one is a pistol in each hand.
4. **Maps and scripts name the weapon classes.** Weapons are placed in maps by editor number, and four "weapons" are not weapons at all:
   `Bashed`, `TiedHands` (cutscenes), `Journal`, `Trikey` (slot 9). `ArtifactB` and `ArtifactC` are mission objects. Class names, editor
   numbers and ammo names have to stay as they are, and those six have to keep working.
5. Four more classes are a weapon in the table with different numbers, not a different look: `Type100super`, `ArisakaSniperIncendiary`,
   `KrisGodmachine`, `HandcannonGodmachine`.

## The pictures

Each weapon has up to three kinds. To find one, match the name at the start of the file name, any folder under `SPRITES/`.

- **Flat side view**: the pickup, `SPRITES/_Pickups`, mostly 150 x 50. This is the drawing to trace.
- **Wheel picture**: 300 x 120, most in `SPRITES/_Weapons/HUDGUNS`. A three-quarter view with more detail. Not flat.
- **Held frames**: `SPRITES/_Weapons/<weapon>`, the view from behind with the hands. Shows the back, the top and how each part moves.

**Six weapons have no flat side view**, only the three-quarter wheel picture and the held frames: `MG42`, `Thompson`, `Macuahuitl`,
`Dynamite`, `Spade`, `Flarepistol`. He was asked: from the real thing (above).

## The weapons

"First map" is the first map that places the weapon or names it in a script. "Defined at" is file:line, `w` for `weapons.txt`, `w2`,
`w3`, `cutw`. Damage, timing and sounds are in each weapon's states at that line: take them from there, never from this page.

### In the game

| Slot | Class | Name in the game | What it is | First map | Flat side view | Wheel picture | Held frames, count | Ammo | Fires | Defined at |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `WebleyTorch` | Webley/ Torch | revolver, torch in the other hand | 01 | `WEBI` | `HWEBB0` | `WEBT`, 22 | WebleyBullets | bullets; torch swing and throw | w:1722 |
| 1 | `Spade` | Entrenching Tool | entrenching tool | 01 | **none** | `SPADX0` | `SPAD`, 17 | WebleyBullets named, check | melee | w3:738 |
| 1 | `Webley` | Webley/ Machette | revolver, machete in the other hand. **Start weapon** | 04 | `WEBI`, 150 x 50 | `HWEBC0` | `WEB_`, 5 and `MACH` | WebleyBullets | bullets; machete | w:1957 |
| 1 | `C96` | Red 9/ Torch | C96 pistol, torch in the other hand | 07 | `C98I`, 150 x 50 | `HREDB0` | `C96M`, 23 | Bullets | bullets; torch swing and throw | w:3058 |
| 1 | `C96Gunto` | C96 / Shin Gunto | C96, sword in the other hand | 14 | `C96J`, 150 x 50 | `C96JH0` | `C96J`, 7 | Bullets | bullets; sword | w2:717 |
| 1 | `C96Torch` | C96/ Torch | C96, torch in the other hand | 15 | `C98I` | `HREDB0` | `C96M`, 23 | Bullets | bullets; torch swing and throw | w2:833 |
| 1 | `C96Akimbo` | C96 Akimbo | a C96 in each hand | 19 | `C9AK`, 150 x 50 | `C9AKU0` | `C9AK`, 22 | Bullets | bullets | w2:1035 |
| 2 | `MP40torch` | MP40 SMG w Torch | MP40, torch in the other hand | 01 | `MP40` | `HMPIC0` | `MPAC`, 16 | Bullets | bullets; torch swing and throw | w:1257 |
| 2 | `MP40` | MP40 SMG | magazine SMG | 01 | `MP40`, 150 x 50 | `HMPIB0` | `MP40`, 5 | Bullets | bullets | w:1529 |
| 2 | `Thompson` | Thompson | drum SMG | 09 | **none** | `HMPID0` | `TOMY`, 23 | WebleyBullets | bullets | w:3459 |
| 2 | `Type100` | Type100 | SMG with a bayonet | 14 | `TYPC`, 150 x 50 | `TYPCX0` | `TYPC`, 23 | Bullets | bullets; bayonet | w2:85 |
| 2 | `Owen` | Owen SMG | SMG, magazine on top | 23 | `OWEN`, 150 x 66 | `OWNNZ0` | `OWEN`, 25 | Bullets | bullets | w3:606 |
| 3 | `Levergun` | Levergun | lever-action shotgun | 01 | `LEVR`, 150 x 50 | `HLEVA0` | `LNEW`, 22 | Shells4 | 7 pellets | w:1038 |
| 3 | `DoubleBarrelShotgun` | Double-Barrel Shotgun | sawn-off double barrel | 05 | `SUPR`, 150 x 50 | `HSSIA0` | `SUPE`, 22 | Shells4 | 20 pellets, 2 shells | w:2506 |
| 3 | `LevergunTorch` | Levergun/ Torch | lever gun, torch in the other hand | 15 | `LEVR` | `HLEVB0` | `LVTO`, 18 | Shells4 | 7 pellets; torch swing and throw | w2:348 |
| 3 | `TrenchgunCamo` | Trenchgun | pump shotgun with a bayonet | 23 | `THHH`, 150 x 50 | `THHHE0` | `TRGG`, 18 | Shells4 | 6 pellets; bayonet | w3:159 |
| 3 | `LevergunCarryMan` | Levergun | the lever gun, one-handed, a man over the shoulder | not found | `LEVR`, 150 x 50 | `HLEVA0` | `LBDY`, 13 | Shells4 | 7 pellets | w:1152 |
| 4 | `MG42` | MG42 Machinegun | belt-fed machine gun | 01 | **none** | `HMGIA0` | `MG42`, 14 | RifleAmmo | bullets | w:700 |
| 4 | `K98` | K98 Rifle | bolt-action rifle | 05 | `KARI`, 150 x 50 | `HKARA0` | `KAR_`, 11 | Rifleammo | bullets | w:2072 |
| 4 | `Lewis` | Lewis Machinegun | pan-fed machine gun | 07 | `LEWS`, 150 x 50 | `HLEWA0` | `LWIS`, 11 | RifleAmmo | bullets | w:857 |
| 4 | `FG_Para` | FG42 Para | rifle, magazine on its side | 12 | `FGII`, 150 x 50 | `FGGIA0` | `FGPA`, 17 | RifleAmmo | bullets | w:3326 |
| 4 | `Arisaka` | Arisaka | bolt-action rifle | 14 | `ARIT`, 150 x 50 | `ARITK0` | `ARIS`, 26 | Rifleammo | bullets | w2:209 |
| 4 | `NambuMG` | Nambu Machinegun | machine gun, magazine on top, bayonet | 16 | `NMBU`, 150 x 61 | `NMBUU0` | `NMBU`, 22 | RifleAmmo | bullets; bayonet | w2:1185 |
| 4 | `ArisakaSniper` | Scoped Arisaka | scoped bolt-action rifle | 23 | `ASNP`, 150 x 50 | `ASNPZ0` | `ASNP`, 25 | Rifleammo | bullets | w3:284 |
| 5 | `PSchreck` | PanzerSchrek Launcher | rocket launcher | 01 | `LAUN`, 150 x 50 | `HMPIP0` | `PANZ`, 18 | RocketAmmo | `RocketNEW` | w:1626 |
| 5 | `Flamethrower2` | Flamethrower | flamethrower: lance, hose, tanks | 06 | `FLGU`, 150 x 100 | `FLGUK0` | `FLGU`, 8 | FlamerFuel | flame, as short-range hits | w:3576 |
| 5 | `Flarepistol` | Flarepistol | flare pistol | 14 | **none**: `FLARA0` is the held view | `FLARY0` | `FLAR`, 14 | Flares4 | `Flarewhite` | w2:1 |
| 5 | `Type4Launcher` | Type4 Launcher | rocket launcher on a bipod | 18 | `TYP4`, 180 x 73 | `TYP4T0` | `TYP4`, 20 | RocketAmmo | `RocketType` | w2:1305 |
| 6 | `Macuahuitl` | Macuahuitl | obsidian club | 02 | **none** | `AZCMZ0` | `AXTC`, 19 | CellB | `MacuaShard`; melee | w:2906 |
| 6 | `Khopesh` | Enchanted Khopesh | magic sword | 05 | `KHPP`, 150 x 50 | none | `KHOP`, 20 | CellB | `KhopeshAttack`; melee | w:2410 |
| 6 | `EnchantedJezail` | Enchanted Jezail | magic flintlock rifle | 06 | `JEZS`, 150 x 50 | `HJEZA0` | `JEZZ`, `JZZM`, 31 | CellB | a rail shot, 10 ammo | w:2659 |
| 6 | `Gastraphete` | Gastraphete | magic crossbow | 11 | `GASP`, 150 x 125 | `HTRIB0` | `GAST`, 26 | CellB | `Spike` | w:3664 |
| 6 | `BlazeSpear` | Incandescent Ranseur | magic polearm | 12 | `TRID`, 150 x 50 | `HTRIA0` | `TRX_`, 26 | CellB | `Plasmaballnew` | w:2215 |
| 6 | `YetiClaw` | YetiHand | a clawed hand, worn | 15 | `CLAW`, 120 x 70 | `CLAWT0` | `CLAW`, 19 | CellB | `iceattack` | w2:652 |
| 6 | `Chukonu` | Chu ko nu | repeating crossbow | 20 | `HCRS`, 160 x 61 | `CRSSZ0` | `CRSS`, 26 | BoltsFire | `Crossbowbolt` | w2:1401 |
| 6 | `Handcannon` | Huochong Hand Cannon | hand cannon on a pole | 21 | `HUOC`, 180 x 73 | `HUOCT0` | `HUOC`, 20 | CellB | `flaremagic` | w2:1527 |
| 6 | `Kris` | Corrupted Keris | magic wavy dagger | 24 | `KERI`, 150 x 50 | `KERIA0` | `KRIS`, 26 | CellB | `ElectricRippleattack` | w3:452 |
| 7 | `Dynamite` | Dynamite | thrown | 01 | **none** | `HTNTB0` | `DYN_`, 25 | DynamiteAmmo | `TossedDynamite`; second trigger `TossedDynamiteB` | w:2797 |
| 7 | `StickGrenade` | Stickgrenade | thrown | 09 | `GRTO`, 64 x 64 | `HTNTA0` | `GREN`, 9 | DynamiteAmmo | `Tossedgrenade` | w:3248 |
| 7 | `Type97Grenade` | Type97Grenade | thrown | 14 | `GJTS`, 64 x 64 | `GJTSH0` | `GRJA`, 15 | DynamiteAmmo | `Tossedgrenadetyp` | w2:565 |

### Cut

Off in the game as shipped. Leave them out unless he asks for them. `Delisle` is placed in MAP28 all the same.

| Slot | Class | Name in the game | What it is | Flat side view | Wheel picture | Held frames, count | Ammo | Defined at |
|---|---|---|---|---|---|---|---|---|
| 1 | `PistolTorch` | Type94 pistol/ Torch | Type 94 pistol, torch in the other hand | `PIST` | `PISTH0` | `PITO`, 22 | Bullets | cutw:216 |
| 1 | `PistolGunto` | Type94 pistol/ Shin Gunto | Type 94 pistol, sword in the other hand | `PIST`, 150 x 50 | `PISTF0` | `PIST`, 8 | Bullets | cutw:314 |
| 2 | `MP40_Vampir` | MP40 Vampir | MP40 with a night sight | `VAMP`, 150 x 75 | `HVAMA0` | `VAMP`, 12 | Bullets | cutw:1 |
| 2 | `Luger` | Luger/ Torch | Luger, torch in the other hand | `LUGG`, 74 x 50 | none | `LUGT`, 22 | Bullets | cutw:120 |
| 3 | `Trenchgun` | Trenchgun | the older trench gun | `THHH`, 150 x 50 | `THHHB0` | `TRNG`, 19 | Shells4 | cutw:401 |
| 4 | `Delisle` | Delisle Suppressed Carbine | suppressed carbine | `DELI`, 400 x 300 | `DELIU0` | `DELI`, 22 | WebleyBullets | cutw:476 |
| 7 | `CursedHeart` | Corrupted Heart | thrown | `GRTO`, 64 x 64 | `HTNTA0` | `HART`, 19 | DynamiteAmmo | cutw:595 |

### Ammo

| Ammo | A pickup gives | Most carried | With a backpack |
|---|---|---|---|
| WebleyBullets | 12 | 150 | 250 |
| Bullets | 10 | 300 | 400 |
| Shells4 | 4 | 50 | 70 |
| RifleAmmo | 50 | 300 | 400 |
| RocketAmmo | Doom's own; `RocketBoxNew` is the mod's box | | |
| FlamerFuel | 50 | 50 | 60 |
| Flares4 | 4 | 30 | 42 |
| CellB (the magic weapons) | 20 | 300 | 400 |
| BoltsFire | 1 | 100 | 140 |
| DynamiteAmmo | 1 | 15 | 20 |
| TorchAmmo | 1 | 10 | 10 |

## What Forge² has to grow for this set

From `docs/VANILLA_DOOM.md`, tested in the game today: magazine guns, and shells with a pump. Everything below is new work in `forge2/`.

| Venturous needs | Weapons | In Forge² today |
|---|---|---|
| Revolver | Webley, WebleyTorch. **The start weapon, so first** | **Works** (2026-12-22): `examples/venturous/webley_gun.py` |
| Something in the other hand: torch, machete, sword | 9 weapons | Not written as a weapon. `forge2/hold.py` already closes a hand round a handle (the `wrap` hold) |
| A gun in each hand | C96Akimbo | Not written |
| Lever action | Levergun, LevergunTorch, LevergunCarryMan | Not written |
| Break-open | DoubleBarrelShotgun, Flarepistol | **Works**: `works='break'`, the Vanilla Doom super shotgun and the Webley |
| Bolt action | K98, Arisaka, ArisakaSniper | `rifle` has a bolt; a bolt worked by hand each shot is not written |
| Drum, pan, top and side magazines | Thompson, Lewis, Owen, NambuMG, FG_Para | Magazine works; these shapes and wells are new |
| Belt | MG42 | `loading='belt'` is written and has never been run |
| Launcher | PSchreck, Type4Launcher | `missile=` is written and has never been run |
| Hose and tanks | Flamethrower2 | Not written |
| Crossbow | Gastraphete, Chukonu | Not written |
| Flintlock, hand cannon | EnchantedJezail, Handcannon | Not written |
| Melee | Spade, Khopesh, Macuahuitl, Kris, BlazeSpear, the bayonets | In the contract; not written. `docs/VANILLA_DOOM.md` says where to take it from |
| Thrown | Dynamite, StickGrenade, Type97Grenade, the torch | In the contract; not written |
| A worn hand | YetiClaw | Not written. A claw over the glove (above) |
| A scope to look through | ArisakaSniper | Not written |

## Order

By the map the player first meets each weapon. MAP01 already hands out a lot.

1. **Webley and WebleyTorch.** The revolver, the torch and the machete. This proves the revolver and the second-hand item, which nine
   weapons need. Show him this one before anything else.
2. The rest of MAP01: MP40 and MP40torch, Levergun, MG42, PSchreck, Spade, Dynamite.
3. MAP02 to MAP07: Macuahuitl, DoubleBarrelShotgun, K98, Khopesh, EnchantedJezail, Flamethrower2, C96, Lewis.
4. MAP09 to MAP12: Thompson, StickGrenade, Gastraphete, BlazeSpear, FG_Para.
5. MAP14 on: the rest, in table order.

Put each weapon in its own file, `examples/venturous/<class>.py`, with `examples/venturous/set.py` gathering them.

## How he wants it done

The rules in `docs/VANILLA_DOOM.md`, "How he wants it done", hold here word for word. The ones that bite on this set:

1. **From the picture. Do not invent.** Trace the flat side view. Use the wheel picture and held frames for what the side view hides.
2. **Hand and picture go in together from the start.** Here that is often two hands and two objects.
3. **Show him each weapon next to its pictures** before it counts as done.
4. **Venturous's own damage, timing, sounds and ammo.** Read from the weapon's states.
5. Hands the same as every set. Reload by hand.
6. QuestZDoom 17.3 first. No sprite weapons.
7. No subagents without asking him first. Plain, short answers; answer his question before doing anything else.
8. Never start the game on his PC. Nothing is proven until he has worn the headset.

## For him to settle

1. The six weapons with no flat side view: are the three-quarter wheel pictures enough to build from, or does he want to give side views?
2. The YetiClaw: a claw worn over the hand, or the hand itself changed?

Everything else has a default in this page: all 40 in-game weapons, the cut ones left out, every gun reloads by hand, the torch, machete
and sword are real things in the other hand.

## What was checked, and what was not

Checked, by reading the pk3 on 2026-12-21: the weapon list, slots, ammo, picture names and sizes, frame counts, file and line, the first
map of each weapon (all 29 maps read), the ammo limits, that no reload key is read, that no weapon model exists, and by eye that the
pickups are flat side views and the wheel pictures are three-quarter views.

Not checked: that Venturous runs in QuestZDoom 17.3. How a set pk3 takes the place of the mod's own weapon classes. Where
`LevergunCarryMan` is given (no map places or names it). Damage and timing, which are not in this page. Nothing was run in a game.
