# RSQ Vanilla Doom Guns

**The guns of Doom 2, rebuilt as real 3D VR weapons for stock [QuestZDoom 17.3](https://github.com/emawind84/QuestZDoom).**
Traced from the game's own sprites, held in black fingerless gloves, reloaded by hand, and worn like they have been through hell.

| | |
|:---:|:---:|
| ![Plasma rifle](pictures/plasma_rifle.jpg) | ![Chaingun](pictures/chaingun.jpg) |
| ![Rocket launcher](pictures/rocket_launcher.jpg) | ![BFG 9000](pictures/bfg9000.jpg) |
| ![Shotgun](pictures/shotgun.jpg) | ![Super shotgun](pictures/super_shotgun.jpg) |
| ![Chainsaw](pictures/chainsaw.jpg) | ![Pistol](pictures/pistol.jpg) |

## What they do

- **Doom's own numbers.** Damage, speed, spread and ammo are the game's, and so are the sounds: they play from your `doom2.wad`.
- **Metal that shines as you turn it.** Chipped edges, scratches, rust and grime, with lights that glow in the dark.
- **Everything moves.** Barrels spin, the slide cycles, the saw's chain runs, the BFG's lamps come on as it builds up.

| Gun | In your hands |
|---|---|
| Fists | Punch for real, either hand. A steel knuckle on the right |
| Chainsaw | Cuts whatever the bar touches |
| Pistol | Magazine in the grip, working slide |
| Shotgun | Shells one at a time, and three ways to pump it |
| Super shotgun | Breaks open, throws the empties, takes two shells, snaps shut |
| Chaingun | Ammo box underneath |
| Rocket launcher | Rockets go in the back of the tube |
| Plasma rifle | Swap the cell |
| BFG 9000 | Never reloads. Hold on |

## Something for your hands

Every gun has one. None of them changes how hard it hits. The **Tricks** switch in the options turns them off.

| Gun | Try this |
|---|---|
| Fists | Knock your knuckles together |
| Chainsaw | It comes up cold. Yank the cord on the back to start it, or just pull the trigger |
| Pistol | Flick your wrist up or down: it goes round your trigger finger |
| Shotgun | Snap it *up*: it hops, you catch it by the pump, one hard jerk works it, and it drops back into your grip |
| Super shotgun | Snap it down to open it, snap it up to shut it |
| Chaingun | Swipe your palm across the barrels |
| Rocket launcher | Ram a rocket in hard and the rest go in behind it |
| Plasma rifle | When it runs dry, snap it sideways to throw the empty cell out (the pistol and chaingun do it too) |
| BFG 9000 | Thump its side |
| Pistol, shotguns, chaingun | Bring the smoking barrel to your mouth |

**Pumping the shotgun:** put your free hand on the pump and move it back and forward, no button needed. Or snap the gun down and up with one hand. Or the toss, above. Or let it pump itself, in the options.

## Options

Reload by hand, let the button do it, or turn reloading **off** for classic Doom. Also: reload gesture, what grabs ammo, where ammo comes from,
shells per push, pumping (by hand or by itself), one-hand action, tricks, reload assist, bullet spread (steady, or Doom's), recoil, muzzle light, casings, instant switch.

## Where it stands (2026-12-21)

**Work in progress. There is no finished pk3 here yet, and nothing has been in a headset yet.** "Tested" means a robot with two scripted hands
played it in the real QuestZDoom.

| Gun | State |
|---|---|
| Plasma rifle, rocket launcher, BFG 9000, chaingun, super shotgun | Built, passed every test |
| Shotgun | Built. Passed every test with its new pump, as a draft |
| Pistol, chainsaw, fists | Built. They shoot, cut and punch; full test to come |
| Tricks | All written. Shotgun, pistol, chainsaw and fists tested; the others to come |
| Support hands | New hold on every two-handed gun: palm under, forearm back to the elbow |

Next: the whole set as one pk3, tested together.

## Building it

```
cd forge && bash setup.sh ~/forge2 && source ~/forge2/env.sh     # needs your own doom2.wad in ~/forge2
$F2PY -m forge2.gun ../guns/set.py -o ../out
```

| Folder | What is in it |
|---|---|
| `guns/` | one file a gun: its shape, its hands, its numbers. `set.py` gathers them |
| `forge/` | [Forge²](https://github.com/presidentkoopa/Forge2) with what this set added to it: the metal finish, wood grain, menu, spinning barrels, break-open guns, melee |

## Credits

- **Doom 2** and its guns: id Software. No picture or sound of the game is in this repository.
- **Reference for the fine details:** MarcelusSK's *Enhanced classic weapons sprites* (ModDB). None of its pictures are in here.
- **Hands:** RS Avatar's, posed and painted by Forge². **Forge²:** MIT, see `LICENSE`.
- Directed by PresidentKoopa. Modelled and coded by Claude.
