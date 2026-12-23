# What every weapon must be

Brought together 2026-12-22 from the owner's words, his answers that day, and what the Vanilla Doom lane learned with the guns in his hands
([the 38 points](LEARNED_IN_HIS_HANDS.md)). A lane making a weapon fills in the sheet below for it, one line each, and shows him the sheet with the gun.
**must** = no gun is handed over without it. **pick** = at least the number asked for. "proposed" = he has not said yes.

**This is his "massive list of standards" (he asked for it 2026-12-22 21:27).** Show him all of it, never a short version. It is read together with:

- [LEARNED_IN_HIS_HANDS.md](LEARNED_IN_HIS_HANDS.md): the 38 points.
- RSQ_UBQSeries `weaponsets/VR_WEAPONSET_LESSONS.md`: what Brutal Wolf VR taught. Engine traps, the names the RSQ series finds a weapon pack by (`RSQ_Hands`, `RSQ_BD22OffhandService`), dual wield, True Bullets as actors.
- RSQ_UBQSeries `design/MENU_STANDARD.md`: short rows, On / Off, under 15 on the front page, the rest under Test and Debug.
- RS_Avatar `reference/GUN_POSE_STANDARD.md`: where a hand sits on a gun and on each part it works.

## The sheet

"robot" below means the **one** godmode rig check at the end of the set, all guns together, and not a launch for each line. The testing rule is in `CLAUDE.md`.

| | What | | How it is judged |
|---|---|---|---|
| **LOOK** | 1. Its own mod's gun, from that mod's pictures and that mod's kit (`forge2/forged/mods/<mod>/`). Nothing shared | must | beside its sprite, by eye |
| | 2. **Forged, every time** (`forge2/forged/README.md`): 4096 picture, real cut geometry, carving that belongs there. Lighter versions are made from the finished gun (`forge2.lighter`), never instead of it | must | `python -m forge2.bar` measures it without starting the game |
| | 2a. **Not clinical.** Worn where hands go, grime in the corners, edges a little uneven, one repair or scar with a reason. Nothing straight out of the box | must | by eye, beside a photo or the sprite |
| | 3. **Every tube is open.** `lathe` closes both its ends, so a tube drawn as a tube is a solid bar: a bore is a `cut`. Barrels, launchers, magazine wells, sights, from behind and with the gun broken open | must | pictures from behind and open |
| | 4. **Loaded rounds are seen and counted** (a gun that holds five shows five), and what goes in is seen going in: **shells slide into the shotgun**, they do not vanish near it | must | picture at full, one gone, empty |
| | 5. One thing on it that is alive: glow, glass, a counter, a chain, blood that stays | must (proposed) | by eye, moving |
| | 5a. **The right size for VR**: life size looks like a toy. Sized to the avatar's hand, 1.25 to 1.55 times for what is held in one hand | must | by eye, in the hand |
| **MOVES** | 6. **Every control that is drawn works**: trigger, selector, bolt, slide, hammer, cover, magazine catch. The UAC rifle's selector turning with its fire mode is the example | must | `moving` in the check, by eye |
| | 7. Springs back, locks open on empty, closes on a fresh magazine | must | robot |
| | 8. Hand on it to the last tic, going away too. A hand on a slide or pump **locks on**, over the top, and rides it | must | robot |
| **LOADS** | 9. By hand, **with a switch for each gun**. On from the start: pistol, shotgun, super shotgun, chaingun, plasma. Off: everything else | must | robot, then him |
| | 9a. **Magazines are not strict**: home 8 to 9 cm short of the well, at any tilt; caught within 11 cm; one just pulled out leaves first. Controllers meet there and knock | must | robot |
| | 9b. **Shells are not strict**: any part of the shell touching the port counts, not its tip. The kit's `Reload Assist` scales it all | must | robot |
| | 9c. One button takes hold of ammo, the one he set, and no other | must | robot |
| | 9e. **Two easy ways beside the hands, always on**: **point it down and shoot** reloads it; a **flick down** pumps a pump gun and opens a gun that breaks (up shuts it). With a gun in each hand these are how both are loaded | must | robot |
| | 9d. What is dropped lies **on** the floor. Magazines keep their rounds, glow by how many (green, yellow, red, nothing), and can be picked up. On from the start | must | robot |
| | 10. The gun remembers: chamber, magazine, cocked, open | must | robot |
| | 11. One fast or showy way: flick shut, toss, ram, slap | must | robot |
| **SHOOTS** | 12. As fast as he pulls (5 or 6 a second); a pump the moment it is fed | must | robot |
| | 13. Shot lands where the sight says | must | robot |
| | 14. A second thing to do: fire mode, alt fire, second barrel, melee | must | robot |
| | 15. **One fun thing only this gun has.** "one fun thing per gun, i like that idea" (2026-12-22 14:12). Something for the hands: the pistol twirls, the saw is yanked to start, barrels are spun, smoke is blown off. Different on every gun, and said in the hand-over. The mod's KIT.md has ideas for each | must | by eye |
| **SOUNDS** | 16. The mod's own first, then RS CombatFX (`draw` `cycle` `magin` `magout`), **never a stand-in**. Every part that moves is heard: shell in, magazine in, magazine out, slide, bolt, pump | must | the check listens |
| | 16a. No two guns drawn, fired or shut with the same sound. Empty click on every gun: `sounds/shared/dry/AKEMPT.wav` | must | the check listens |
| | 17. Nothing made to play once is looped | must | by ear |
| **EFFECTS** | 17a. A blast is the size of what it kills. What flies lights the floor and walls. There is a ceiling on it all ([what it costs](EFFECTS_COST.md)) | must | by eye, a few tenths of a second apart |
| **MENU** | 17b. **The options page is BD22 VR's**: its sections, names, order and length. `examples/vanilla/menu.json` is the one he passed: copy it, change the gun names. A new row only for a new thing, in its voice. No menu of ours | must | him |
| | 17c. **Every row has a tooltip**, in the RSQ series' panel beside the list: what it does, its default, and "Changed" when it is. The set's own colour and icon. One short tip a row, American spelling, no parentheses. No page without the panel (`kit/menu.zs` draws it; `tip` in `menu.json`) | must | look at every row |
| | 17d. **What he asked for is on** when the game starts. A changed default needs a new setting name, or his saved one wins | must | new game |
| | 17e. The build number is in the page's title, and it goes up with every build | must | |
| **HANDS** | 18. Glove and RSQ Avatar, main and support, looked at both ways. The set ships with the **newest** `pk3/RSQ_Avatar.pk3` from RSQ_UBQSeries `main` inside it, fetched when it is packed | must | the check, and pictures with the Avatar on and off |
| | 18a. **It plays well with the avatar that goes with it**: "RSQ Avatar from the UBQS repo needs to play well with this, as does the Jones avatar from Venturos and the BJ avatar from BWolf" (2026-12-22 21:34) | must | by eye, with that avatar on, and him |
| | 18b. **It plays well with the whole UBQSeries**: "all weaponsets have to play well with the UBQSeries, across the board, but specifically for melee, this means we need standardized melee and fist naming and conventions" ... "our weapon wheel, our laser sights, our melee, our Avatars" (2026-12-22 22:13) | must | its names are read against the series, one launch with the series loaded, and him |
| | 19. **Left-handed players**: everything works mirrored, hands, sights, ports, pouch, attachments (`vr_control_scheme` 10 and up) | must | one launch left-handed, by eye |
| | 19a. **Two at once, every gun**: `Gun(twin=True)` on all of them, not only pistols. Its own rounds, trigger and reload in each hand. Alt fire takes the second one out | must | one launch, two of each |
| **TAKES** | 20. Places for attachments (`Gun(mounts=...)`): long guns at least 4 of the 7, pistols 2, odd weapons 1 | must | `mounts.judge` |
| | 21. At least 3 attachments of its own mod's that fit it, one of them only a joy | must (proposed) | by eye |
| | 22. If it has a sight: a mark that floats (`glass`), or a scope that is looked through (`scope`) | must | `tests/try_dot.py`, `try_scope.py`, by eye |
| **TELLS** | 23. What is new and which button does it, written with the hand-over | must | |
| | 24. What was not tried, written with the hand-over | must | |
| | 24a. One launch for the whole set, at the end: godmode, every gun and all ammo given, avatar on, his settings (`python -m forge2.once`). The long check only if he asks | must | one launch |
| **LAST** | 25. **He has held it.** Until then it is "robot-tested", never "done" | must | him |

## Left hands, two guns, easy reloads: what the kit does today

He asked for all of these again 2026-12-22 14:12: "left hand support, dual weild support for all guns, immersive vr reloading, but flick down and point down and shoot".

| | Today | Still to do |
|---|---|---|
| Reloading by hand | works, he passed it on Vanilla Doom | - |
| Point down, shoot | works, on from the start (`gesture`) | - |
| Flick down | works on pump guns and guns that break open (`flick`) | magazine guns: a flick down should drop the magazine |
| Left-handed | the kit reads the setting and has the hands mirrored | **never tried**: no test plays left-handed. Try one gun of each kind, fix what is on the wrong side |
| Two at once | the pistol only (`examples/vanilla/pistol.py`) | every other gun. Three things to settle in the kit first: alt fire is also the selector and the launcher on some guns; a pump, bolt or break gun has no free hand, so it must be flicked; a two-handed hold must let go when the second gun is out |

## His answers, 2026-12-22

- No Latin, no gold lettering, no scrollwork, on anything, unless that mod has it. He has said it four times. Do not show him the engraved revolver again.
- "we want the hard way being taken all the time, with later choices for lower quality verssions."
- On Vanilla Doom, cleared at Test 9: "lovely guns, could use some work to make them less clinical ubt for a vanilla set i think we got it". That is line 2a.

- How deep: "we let them choose, sure, we default to simple but we can opt into H3 or whatever". Handling: Simple or Full, in the options. Reloading keeps its own rows and switches.
- Attachments: "im more interested in the framework... either we can have them dropped by high level enemies or we can do a loadout". Both are there: Attachments Come From: The Start, or Big Monsters.
- "the Forge2 needs to output attachment-and-expansion capable models within our framework". It does: [how](ATTACHMENTS.md).
- Jams: not asked for again; none.

## What the Vanilla Doom guns taught, that a lane would not guess

Beside [the 38 points](LEARNED_IN_HIS_HANDS.md), from Tests 6, 7 and 8:

- A hand laid on a slide **locks on** and rides it; nobody can aim at a slide in the air.
- Reloads forgive as BD22 VR's do: caught within 8 cm and 60 degrees, home at 60% of the way. One button takes hold of ammo, not a choice of two at once.
- Small guns come in pairs (`Gun(twin=True)`), and everything works in either hand.
- What drops stays on the floor. Magazines can keep what was in them, and glow by it.
- A fist is one solid model and not a posed hand.
- What he asks for is **on** from the start, not behind a switch.
- A new game starts as the mod starts it. Only a build for trying guns gives them all (`Set(start='every')`).
- **Look at a magazine in the hand, not only in the gun.** The clean finish baked its shadow in the well, and it came out black half way down (found in the UAC rifle's pictures 2026-12-22, by
  looking; every number had passed).

---

The thinking behind it, as first drafted that morning. Where it differs from the sheet, the sheet is right.

His words: "need some hard rules for weaponset design... highly manipulatable levels of vr weapons, I'm talkin like Pavlov or H3, we want to completely blow people away with
what they can do in QZD and more specifically our series of mods, be it the RSQ UBQSeries or stuff we make on REMA. we will need to use RS ballistics and RS CombatFX for sounds and
effects when the base mod doesn't provide them. weapons need to at least reload, have support for attachments (lets go on a universal attachment concept, or framework), maybe fire
modes, alt fires, maybe synergistic behavior. we want ungodly high detailed 4k... ideally posed in a way that our avatars or our generic hands can comfortably and convincingly hold
them. We want advanced reload mechanics, ammo-display-on-guns as an option."

## 3. Reloads

| Works in the kit now | To build, and what wants it |
|---|---|
| Magazine with a bolt handle or slide | Revolver: gate, swing-out with speedloader, break-top (the Webley breaks open now) |
| Shells one at a time, with a pump | Belt: lift the cover, lay the belt, shut it |
| Break open | Lever action; bolt action with stripper clips |
| Fed with no reload | Drum and pan; powder and ball; energy cell with a heat vent; bow and crossbow; staff and wand (what a spell weapon does instead) |

Each gets: a wrong way to do it that fails sensibly, a quick way that rewards practice (flick shut, toss and catch, slap the bolt), and its own sounds and buzz.

## 4. Attachments

Built: [ATTACHMENTS.md](ATTACHMENTS.md). The framework is the same everywhere; what an attachment looks like never is.

## 5. Sounds and effects

What RS Ballistics and RS CombatFX are decides this, so it is written down (read 2026-12-22):

| | What it is | How a gun uses it |
|---|---|---|
| **RS CombatFX** | A library: 142 effects, 835 weapon sounds filed by kind of gun and by action. Never loaded in a game | Either engine: copy in the one file a gun needs |
| **RS Ballistics** | Flash, brass, recoil, rounds, smoke, wall damage by name. **REMA only**: it needs engine features QuestZDoom does not have | REMA: the gun names its profiles |
| **RSQ Ballistics** | The QuestZDoom one: what a shot does to the room | QuestZDoom: the gun fires, it answers. Muzzle, brass, tracer and recoil are the gun's own, in our kit |

So a gun says **once** what it is (cartridge, weight, barrel, brass), and Forge² writes both: RS Ballistics names for REMA, our own effects with CombatFX files for QuestZDoom.
Order for every sound and effect: the parent mod's, then CombatFX, then made here.

## 6. Ammo you can see

Off, on the gun, or on the wrist: the player picks. On the gun it is **the kind of display that mod would have**: a counter on a pulse rifle, a window in a magazine, brass showing through
slots, notches lit on a staff. The wrist one is RSQ Gun Cards'; health on the wrist goes to the RSQ Avatar lane. Magazines show how full they are when you look at them.

## 7. Weapons that work together (proposed)

Two kinds, small and few: **pairs** (one gun leaves something the other sets off: oil and flare, frost and hammer) and **hands** (a torch in the other hand lights what the first gun
throws). At least two pairs a set, taken from that mod's own weapons.

## 8. What we were missing (proposed)

| | Why it matters |
|---|---|
| **Weight** | A big gun should lag, swing and settle; two hands should tame it. Most of why H3 feels real. Ours all follow the hand like air |
| **Sights you really aim with** | **Built 2026-12-22:** a red dot that floats out at the target, and scopes with a live picture (the way of RSQ_BrutalDoom_Reloaded's railgun) |
| **Recoil in the hands** | One hand, two hands and shouldered must feel like three different guns |
| **Hitting with it** | Butt, barrel, bayonet. RSQ Melee owns the swing; the gun says how heavy and how sharp |
| **Buzz** | A different one for the magazine seating, the bolt closing, an empty click |
| **Kinds of ammo** | Slugs, buck, fire, silver. More play for less work than a new gun |
| **How the player learns it** | A faint hint at the part to grab the first few times, then never again |
| **How attachments are found** | On the map, from a secret, dropped by a boss, or all from the start |
| **Balance** | Hand reloads are slower than Doom expects: monsters or damage have to give |
| **Frame rate** | A budget for a whole set at 4096, and a lower size in the menu. Never measured with a full set in a headset |
| **Netplay** | On REMA every hand action must come out the same on every machine. Built in from the start or never |
| **The gun when you are not holding it** | Holstered, on the floor, on the wheel, in the other hand: light copies of each |
