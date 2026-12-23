# RSQ Vanilla Doom Guns

**The guns of Doom and Doom 2, rebuilt as real 3D VR weapons for stock [QuestZDoom 17.3](https://github.com/emawind84/QuestZDoom).**
Traced from the game's own sprites, held in your own two hands, reloaded by hand, and worn like they have been through hell.
Every picture here is QuestZDoom itself, but for the film right below.

![The pistol reloaded, finger by finger](pictures/pistol_reload.gif)

**Fingers that move.** A thumb on the release, a hand that wraps the magazine, a palm that slaps it home, a pinch on the slide, and both hands back on the gun.
(A render of the real models. It is being built into every gun now, for the version after 0.99.8.)

| | |
|:---:|:---:|
| ![Plasma rifle](pictures/plasma_rifle.jpg) | ![Chaingun](pictures/chaingun.jpg) |
| ![Rocket launcher](pictures/rocket_launcher.jpg) | ![BFG 9000](pictures/bfg9000.jpg) |
| ![Shotgun](pictures/shotgun.jpg) | ![Super shotgun](pictures/super_shotgun.jpg) |
| ![Chainsaw](pictures/chainsaw.jpg) | ![Pistol](pictures/pistol.jpg) |

![From the player's own eyes](pictures/from_your_eyes.jpg)

![Ballistics at Max](pictures/ballistics_max.jpg)

## What they do

- **Doom's own numbers, measured.** Every gun was shot beside the game's own on the same range: rate, damage, pellets and spread match, in Doom and in Doom 2.
  The sounds play from your own wad.
- **Guns with a past.** Bluing worn thin where hands go, chips down to primer, dents, old scratches, rust weeping from the screws, soot at the muzzle,
  a little blood. The metal shines as you turn it.
- **Ballistics: None, Low or Max.** At Max every shot is a ball of fire, sparks, smoke and an echo that knows whether you are indoors, no two alike.
  Metal showers sparks, brick and stone burst into dust and chips, wood splinters, computers short out, bodies bleed, rockets leave a real explosion
  behind them, and the BFG drags lightning into its mouth before it lets go. None is Doom as it was in 1993.
- **Shots light the room.** Rockets, plasma and the BFG ball throw their light on the floor as they fly, and the ball lights the walls and licks them with lightning.

  ![The BFG ball, plasma, a rocket and its blast, each lighting the room](pictures/light_on_the_walls.jpg)

- **True Bullets, if you want them.** Your shots fly as real glowing rounds instead of landing at once. Same damage, same spread.
- **Everything moves.** Barrels spin, the slide cycles, the saw's chain runs, the BFG's lamps come on as it builds up.

| Gun | In your hands |
|---|---|
| Fists | Punch for real, either hand. Four steel thorns on the right |
| Chainsaw | Cuts whatever the bar touches |
| Pistol | Magazine in the grip. Your hand clamps on the slide and rides it back. The **Dual** button takes out a second one for the other hand |
| Shotgun | Shells one at a time, and three ways to pump it |
| Super shotgun | Breaks open, throws the empties, two shells slide into the barrels, snaps shut |
| Chaingun | Ammo box underneath, and a carrying bar for the other hand (the drawing has none: the drum is too fat to hold) |
| Rocket launcher | A drum of five you can see from behind, one step round a shot. Loading it by hand is off until you turn it on |
| Plasma rifle | Swap the cell |
| BFG 9000 | It drinks straight from your cells: 40 a shot. Or turn its reload on and feed it a plasma cell, two shots each |

![The rocket launcher's drum, full and with two fired, and two shells in the super shotgun](pictures/loading_ends.jpg)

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

**Pumping the shotgun:** hold it by the pump with your grip button, or just put your hand on the pump, and move it back and forward. Or snap the gun down and up with one hand. Or the toss, above. Or let it pump itself, in the options.

## Options

**Options > Vanilla Doom VR**: every row says what it does and what it starts on.

![The options page](pictures/options.jpg)

BD22 VR's own names and order: VR Hands, Reloading, Combat, Casings, then **Guns That Reload** (a switch for each gun) and **Test and Debug** (Reload Assist and
the other sliders).

Every word on it is in [`guns/menu.json`](guns/menu.json).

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

[`pk3/Vanilla_Doom_VR_0.99.3.pk3`](pk3/Vanilla_Doom_VR_0.99.3.pk3) is the newest pack that can be downloaded here: load it with your `doom2.wad` or `doom.wad`. **RSQ Avatar is inside it**, so do not load `RSQ_Avatar.pk3` or RSQ Tactical Rig beside it. (0.99.7, below, is 397 MB. GitHub takes no file over 100 MB, so its pack is not here yet; its whole source is.)
A new game starts as Doom's does: a pistol, 50 bullets and your fists.

## Where it stands (2026-12-23)

**Version 0.99.7: every gun forged again from nothing**, the way the Castlevania set was: sculpted, then baked on a real graphics card. It loads and starts; presidentkoopa is playing it now, and it is not cleared yet.

| | | |
|:---:|:---:|:---:|
| ![Pistol](pictures/forged/hero_Pistol.jpg) | ![Shotgun](pictures/forged/hero_Shotgun.jpg) | ![Super shotgun](pictures/forged/hero_Super_Shotgun.jpg) |
| ![Chaingun](pictures/forged/hero_Chaingun.jpg) | ![Rocket launcher](pictures/forged/hero_Rocket_Launcher.jpg) | ![Plasma rifle](pictures/forged/hero_Plasma_Rifle.jpg) |
| ![BFG 9000](pictures/forged/hero_BFG_9000.jpg) | ![Chainsaw](pictures/forged/hero_Chainsaw.jpg) | ![Fist](pictures/forged/hero_Fists.jpg) |

(These are renders of the models. The pictures higher up are the game, with the guns of 0.99.)

- **Ammo on the gun.** Green, breathing slowly, down through yellow and orange to red. Seven looks, or a mix that suits each gun; any color; three fonts. All in the menu.

  ![Every look on every gun](pictures/forged/ammo_looks.jpg)

- **Nine attachments.** Three sights, two suppressors, a flash hider, a laser box, a foregrip, a folding stock. Free hand at the place, squeeze the trigger.

  ![The nine](pictures/forged/attachments.jpg)

- **The avatar's arms run into the guns**, in his own gauntlets.

### Before that: 0.99.3 (2026-12-22)

Two marines: you start as **Doomguy**, lillwasa's classic marine, in the set's black gloves, and **Marine** in RSQ Avatar's menu turns you into the **Doom Slayer** with his own fitted gauntlets,
while you play. RSQ Avatar inside is the newest. The guns are 0.99's, cleared by presidentkoopa.

![Every gun in Doomguy's hands, then four in the Slayer's](pictures/both_marines.jpg)

![Doomguy](pictures/doomguy.jpg)

What the last test build changed: the rocket's explosion is cut right down: a white crack, a ball of fire about the size of what it kills, a little smoke. Rockets, plasma and the BFG ball
light the room. One rocket takes a quarter of the drawing it did; the numbers and what comes next are in [`EFFECTS_COST.md`](forge/docs/EFFECTS_COST.md), and what ten builds taught us is in
[`LEARNED_IN_HIS_HANDS.md`](forge/docs/LEARNED_IN_HIS_HANDS.md).

Test 9 added: a magazine goes in when it comes near the gun, 8 cm before it gets there and at almost any angle: no pushing it home. Dropped magazines keep their
ammo and glow by how much is left from the start, with nothing to switch on. The menu's title says which test it is.

![Full, half, one round, empty](pictures/magazine_glow.jpg)

Test 8: the options page is BD22 VR's, 13 lines in place of 31, and *Start With* is gone: you start with the pistol.

Test 7 brought:

- **Magazines and empty shells lie on the floor**, not half in it.
- **Magazines Keep Ammo** (options, on). A dropped magazine glows by what is left in it, green for full down to red for the
  last round, and nothing when it is empty. Pick it up by hand, or walk back over it.

Test 6 was for this:

| What was wrong in Test 5 | Test 6 |
|---|---|
| Controllers hit each other putting a magazine in | BD22 VR's own forgiveness: caught from further off, and home at half of the way in |
| The hand slid about on the pistol's slide | It clamps on from above and rides it |
| Ammo could not be grabbed with Use alone | Trigger, Grip or Use, that one alone |
| The spiked fist came apart | One solid fist, the steel built on its fingers. They had been made longer after the knuckles were fitted |
| The menu read like a manual | Plain words, all in one file |

New: **two pistols**, each with its own trigger, rounds and reload (point one down and pull its trigger).

![A pistol in each hand](pictures/two_pistols.jpg)

Test 5 was for this:

| What was wrong in Test 4 | What it was | Test 5 |
|---|---|---|
| The empty click | The super shotgun's opening sound, a stand-in on every gun | AKEMPT, from RS_CombatFX |
| Every gun came up with the same sound | Doom's pickup sound on all of them | A different one each; the pistol has the 9mm slide |
| The chainsaw stuttered in a body | Doom's short bite, looped | One engine sound that bogs down as it bites |
| The super shotgun's barrels and the rocket launcher were solid behind | The tool that makes tubes closes their ends | Holes cut right in, whole shells and rockets in them |
| Shells were hard to get in, and just vanished | Only the tip of the shell counted | Any part of it counts, and it slides in |
| Alt fire opened the super shotgun | It was made to | It does nothing now |
| The pistol and shotgun could not keep up with a finger | Doom's own fire rate | Unlocked, with a switch back |

Test 4 added:

- **Fingers that move.** Your free hand opens, closes and points as one hand, instead of swapping between fixed poses. If it looks wrong in the headset, Test 3 is
  still in `pk3/`.
- **Changing guns looks right.** A gun goes down with your hand still on it. It used to sink on its own.
- **Start With** has three choices: Pistol, Pistol and Shotgun, Every Gun.

Before that: the second build was the first to be worn in a headset (PC, Virtual Desktop), and that found what the robot had not:

| What was wrong in Test 2 | What it was | Test 3 |
|---|---|---|
| The super shotgun came apart when it opened | QuestZDoom 17.3 always tells a gun "part 0" when it asks where a part turns, so the hinge was never used | Swings on its hinge |
| The chaingun's barrels ran round the outside of the gun | The same | Turn on their own axle |
| The shotgun could not be pumped | On a PC a gun held in both hands is *drawn* from hand to hand, but the angles a mod is given are the bare controller's. The pump was looked for in the wrong place | Asked for the way it is drawn. With the grip held, the hand has the pump |
| The pistol and shotgun would not reload, the BFG would not fire | Nine guns started with one pistol's worth of ammo between them | Full ammo, and a magazine's rounds always go back to you |
| The other hand's wrist was bent | It was posed like a fist on a sabre, and bent 45 degrees under the guns | Held as the gun hand is, and coming up into the gun from the elbow |
| *(found on the way)* Walking could throw a punch or a magazine | A still hand jumped 40 cm a tic when you ran | Zero |

The robot now also plays a new game with nothing given to it, and measures every moving part from the side. Test 2 fails both.

Not measured yet: the frame rate at Max.

## Building it

```
cd forge && bash setup.sh ~/forge2 && source ~/forge2/env.sh     # needs your own doom2.wad in ~/forge2
$F2PY -m forge2.gun ../guns/set.py -o ../out                      # builds it, then the robot tries every gun
$F2PY tests/run_doom.py ../out doom2.wad doom.wad --bullets       # and shoots Doom's own guns beside them
```

| Folder | What is in it |
|---|---|
| `guns/` | `<gun>_forged/`: the sculpt, its materials and stamps. `<gun>_new.py`: its hands, its numbers, what goes on it. `attach/`: the nine attachments. `set.py` gathers them |
| `forge/` | [Forge²](https://github.com/presidentkoopa/Forge2) with what this set added to it: the metal finish, wood grain, menu, spinning barrels, break-open guns, melee |

## Credits

- **Doom 2** and its guns: id Software. No picture or sound of the game is in this repository.
- **Reference for the fine details:** MarcelusSK's *Enhanced classic weapons sprites* (ModDB). None of its pictures are in here.
- **True Bullets:** the idea and its rules are PresidentKoopa's, from BD22 VR Weapons. Written anew here to run light.
- **Ballistics:** the pictures and most of the sounds come from PresidentKoopa's RS_CombatFX and RS_Ballistics libraries, picked, lined up and evened out by
  `guns/fx_make.py`. The echoes, the hits on wood and half of those on metal were made here. The code is new: RS_Ballistics' own needs his UZDXREMA engine.
- **Gloved hands:** RS Avatar's FBX hand, posed and painted by Forge². **Forge²:** MIT, see `LICENSE`.
- **Gauntlets:** the body's own in RSQ Avatar: id Software's Doom Slayer in Praetor armour, a Source player model whose folder names its porter as pechenko_121.
  They are posed in the pk3 and drawn in that pack's own skin. The source here does not hold the model: `forge2/suit.py` reads it from RS_Avatar.
- Directed by PresidentKoopa. Modelled and coded by Claude.
