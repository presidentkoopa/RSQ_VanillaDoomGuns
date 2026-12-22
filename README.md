# RSQ Vanilla Doom Guns

**The guns of Doom and Doom 2, rebuilt as real 3D VR weapons for stock [QuestZDoom 17.3](https://github.com/emawind84/QuestZDoom).**
Traced from the game's own sprites, held in your own two hands, reloaded by hand, and worn like they have been through hell.
Every picture here is QuestZDoom itself.

| | |
|:---:|:---:|
| ![Plasma rifle](pictures/plasma_rifle.jpg) | ![Chaingun](pictures/chaingun.jpg) |
| ![Rocket launcher](pictures/rocket_launcher.jpg) | ![BFG 9000](pictures/bfg9000.jpg) |
| ![Shotgun](pictures/shotgun.jpg) | ![Super shotgun](pictures/super_shotgun.jpg) |
| ![Chainsaw](pictures/chainsaw.jpg) | ![Pistol](pictures/pistol.jpg) |

![From the player's own eyes](pictures/from_your_eyes.jpg)

## What they do

- **Doom's own numbers, measured.** Every gun was shot beside the game's own on the same range: rate, damage, pellets and spread match, in Doom and in Doom 2.
  The sounds play from your own wad.
- **Guns with a past.** Bluing worn thin where hands go, chips down to primer, dents, old scratches, rust weeping from the screws, soot at the muzzle,
  a little blood, and thirteen notches in the shotgun's stock. The metal shines as you turn it.
- **True Bullets, if you want them.** Your shots fly as real glowing rounds instead of landing at once. Same damage, same spread.
- **Everything moves.** Barrels spin, the slide cycles, the saw's chain runs, the BFG's lamps come on as it builds up.

| Gun | In your hands |
|---|---|
| Fists | Punch for real, either hand. A steel knuckle on the right |
| Chainsaw | Cuts whatever the bar touches |
| Pistol | Magazine in the grip, working slide |
| Shotgun | Shells one at a time, and three ways to pump it |
| Super shotgun | Breaks open, throws the empties, takes two shells, snaps shut |
| Chaingun | Ammo box underneath, and a carrying bar for the other hand (the drawing has none: the drum is too fat to hold) |
| Rocket launcher | Rockets go in the back of the tube |
| Plasma rifle | Swap the cell |
| BFG 9000 | Never reloads. Hold on |

## Something for your hands

Every gun has one. None of them changes how hard it hits. The **Weapon Tricks** switch in the options turns them off.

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

**Options > Vanilla Doom VR**, laid out like BD22 VR Weapons: every row has a tip and shows its default.

![The options page](pictures/options.jpg)

| | |
|---|---|
| **Reloading** | By hand, by the button, or **off** for classic Doom. Reload gesture, what grabs ammo, where it comes from, shells per insert, the pump, one-hand action |
| **Combat** | Bullet spread (steady, or Doom's), **True Bullets**, recoil, instant switch |
| **Weapons** | Tricks, muzzle light, casings |
| **Test and Debug** | Reload assist, point down angle, True Bullet speed, casing size, rings that show where your hand has to go |

## Plays well with

- **Doom 1:** load `doom.wad` instead. There is no super shotgun, as in the game, and the set brings its own reload clicks, because that wad has none.
- **[RSQ Ballistics](https://github.com/presidentkoopa/RSQ_UBQSeries):** its bullet holes, dust and rubble come from these guns too, True Bullets on or off.

## Whose hands

| | |
|---|---|
| **On its own** | Black fingerless gloves |
| **With [RSQ Avatar](https://github.com/presidentkoopa/RSQ_UBQSeries) loaded and its body on** | The suit's own gauntlets, fitted to every gun finger by finger. Its forearms run into them, and they turn blue with blue armour |

![Held in the avatar's own gauntlets, in QuestZDoom](pictures/with_rsq_avatar.jpg)

**Hands On Guns** in the options keeps the gloves with the avatar on. Left-handed play works with both.

## Get it

[`pk3/Vanilla_Doom_VR_Test_2.pk3`](pk3/Vanilla_Doom_VR_Test_2.pk3): load it with your `doom2.wad` or `doom.wad`, and with `RSQ_Avatar.pk3` if you want the body.
A new game starts with every gun in hand; turn **Start With All Guns** off for a real game.

## Where it stands (2026-12-22)

**Second test build. Nobody has worn it in a headset yet.** A robot with two scripted hands plays the whole set in the real QuestZDoom 17.3: 301 checks, all passed.
Every hand is judged too: palm on the grip, thumb round it, nothing sunk in, both for the gloves and for the avatar's gauntlets.
Doom's own nine guns were shot beside these in Doom 2, and eight of them in Freedoom, standing in for Doom 1.

Not known yet: how it feels, whether the grips suit real controllers, the frame rate in a headset, and a real `doom.wad` (Freedoom has the same gaps in its sounds).

## Building it

```
cd forge && bash setup.sh ~/forge2 && source ~/forge2/env.sh     # needs your own doom2.wad in ~/forge2
$F2PY -m forge2.gun ../guns/set.py -o ../out                      # builds it, then the robot tries every gun
$F2PY tests/run_doom.py ../out doom2.wad doom.wad --bullets       # and shoots Doom's own guns beside them
```

| Folder | What is in it |
|---|---|
| `guns/` | one file a gun: its shape, its hands, its numbers. `set.py` gathers them |
| `forge/` | [Forge²](https://github.com/presidentkoopa/Forge2) with what this set added to it: the metal finish, wood grain, menu, spinning barrels, break-open guns, melee |

## Credits

- **Doom 2** and its guns: id Software. No picture or sound of the game is in this repository.
- **Reference for the fine details:** MarcelusSK's *Enhanced classic weapons sprites* (ModDB). None of its pictures are in here.
- **True Bullets:** the idea and its rules are PresidentKoopa's, from BD22 VR Weapons. Written anew here to run light.
- **Gloved hands:** RS Avatar's FBX hand, posed and painted by Forge². **Forge²:** MIT, see `LICENSE`.
- **Gauntlets:** the body's own in RSQ Avatar: id Software's Doom Slayer in Praetor armour, a Source player model whose folder names its porter as pechenko_121.
  They are posed in the pk3 and drawn in that pack's own skin. The source here does not hold the model: `forge2/suit.py` reads it from RS_Avatar.
- Directed by PresidentKoopa. Modelled and coded by Claude.
