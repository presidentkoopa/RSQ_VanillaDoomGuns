# The rules every weapon set is made to

Drafted 2026-12-22 from the owner's words that morning, for him to change. Until he says yes, the parts marked **proposed** are proposals. The rest is his.

His words: "need some hard rules for weaponset design... highly manipulatable levels of vr weapons, I'm talkin like Pavlov or H3, we want to completely blow people away with
what they can do in QZD and more specifically our series of mods, be it the RSQ UBQSeries or stuff we make on REMA. we will need to use RS ballistics and RS CombatFX for sounds and
effects when the base mod doesn't provide them. weapons need to at least reload, have support for attachments (lets go on a universal attachment concept, or framework), maybe fire
modes, alt fires, maybe synergistic behavior. we want ungodly high detailed 4k... ideally posed in a way that our avatars or our generic hands can comfortably and convincingly hold
them. We want advanced reload mechanics, ammo-display-on-guns as an option."

## 1. Every weapon, no exceptions

1. **It is its own mod's.** Drawn from that mod's sprites, walls and signs. Never shared, never another gun in new clothes. The code under it may be shared; what you see and hear may not.
2. **Showpiece quality.** 4096 maps, real cut geometry, carving that belongs to the place it comes from. `forge2.check` refuses less.
3. **It reloads by hand**, and the gun remembers everything: rounds in the magazine, round in the chamber, open or shut, cocked or not.
4. **What looks like it moves, moves, and a hand can move it.** Magazine, bolt, slide, pump, hammer, selector, cover, cylinder.
5. **The parent mod's own sounds and damage come first.** Missing ones come from the well (section 5). A gun is never silent anywhere: every part a hand moves has its own sound.
6. **Every hand fits it.** The generic hand and the RSQ Avatar's, main grip and support grip, both solved from the gun's own shape. The set ships the Avatar's `RSQAVHND` lines.
7. **Left-handed and one-handed play work.** Nothing needs a second controller that cannot be done some other way.
8. **At least one second thing to do with it**: a fire mode, an alt fire, or a use of its own.
9. **One trick that is only this gun's** (proposed). The thing you show a friend.

## 2. Depth: three levels, the player picks (proposed)

| | Easy | Hands on (default) | Full |
|---|---|---|---|
| Reload | The button does it | Drop, fetch, push in, rack | Also: safety, open bolt, round in the chamber, topping up a magazine |
| A dropped magazine | Keeps its rounds | Keeps its rounds | What you drop is on the floor; pick it up |
| Jams | None | None | Dirty or rushed guns can jam; slap, rack, clear |
| Attachments | Swap in the menu | By hand | By hand |

## 3. Reloads

| Works in the kit now | To build, and what wants it |
|---|---|
| Magazine with a bolt handle or slide | Revolver: gate, swing-out with speedloader, break-top (the Webley breaks open now) |
| Shells one at a time, with a pump | Belt: lift the cover, lay the belt, shut it |
| Break open | Lever action; bolt action with stripper clips |
| Fed with no reload | Drum and pan; powder and ball; energy cell with a heat vent; bow and crossbow; staff and wand (what a spell weapon does instead) |

Each gets: a wrong way to do it that fails sensibly, a quick way that rewards practice (flick shut, toss and catch, slap the bolt), and its own sounds and buzz.

## 4. Attachments: one framework, each mod's own looks (proposed)

**The framework is universal. The attachment you see never is.** A mount on a Star Wars rifle and one on a Blood shotgun run the same code; one takes a scope, the other a candle lantern.

- **Seven places a gun can offer:** muzzle, top, under the barrel, side, stock, magazine, charm. A gun lists the ones it has, where they are, and what fits.
- **What one does, in one short list:** sight, scope, light, laser, quieter, steadier, bigger magazine, second barrel (launcher, shotgun), blade, element, charm.
- **On and off by hand.** Bring it near, the place lights up, let go, it clicks. Pull to take it off.
- **It stays** with that gun through maps, saves and holsters.
- **Every mod gets at least one for each of its weapons** that belongs to its world.
- **It uses what the series already has.** RSQ LaserSight draws the laser, the series' flashlight draws the light, RSQ Tactical Rig holds spares. The attachment turns them on; it does not
  copy them. (`WHO_OWNS_WHAT.md`: one home per mechanic.) Alone, it has a plain version of its own.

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
| **Sights you really aim with** | Iron sights that truly line up, and a check that measures it. Scopes with a picture in them look possible in QuestZDoom (a camera texture works there) and have not been tried on a gun |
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

## 9. When a weapon is finished

Every line of section 1 has a check that passes; its picture stands beside its sprite; every sound was heard by the robot; both hands were looked at on it; and **he has held it in the
headset**. Until that last one it is called "robot-tested", not done.

## His to decide

1. Three depth levels, or always full?
2. Attachments: found in the maps, or all there from the start?
3. Jams: never, or only at Full?
