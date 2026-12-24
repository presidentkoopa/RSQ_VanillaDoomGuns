# RSQ Vanilla Doom Guns

**The guns of Doom, rebuilt in 3D for VR.** Two hands, real reloads, [QuestZDoom 17.3](https://github.com/emawind84/QuestZDoom).

![The whole set](pictures/hero.jpg)

![The pistol reloaded, finger by finger](pictures/pistol_reload.gif)

**[Download 0.99.3](pk3/Vanilla_Doom_VR_0.99.3.pk3)** and load it with your `doom2.wad` or `doom.wad`.

## The guns

### Chainsaw

![Chainsaw](pictures/chainsaw.jpg)

### Pistol

![Pistol](pictures/pistol.jpg)

![Pistol: the seven ammo displays](pictures/ammo/pistol.jpg)

### Shotgun

![Shotgun](pictures/shotgun.jpg)

![Shotgun: the seven ammo displays](pictures/ammo/shotgun.jpg)

### Super shotgun

![Super shotgun](pictures/super_shotgun.jpg)

![Super shotgun: the seven ammo displays](pictures/ammo/super_shotgun.jpg)

### Chaingun

![Chaingun](pictures/chaingun.jpg)

![Chaingun: the seven ammo displays](pictures/ammo/chaingun.jpg)

### Rocket launcher

![Rocket launcher](pictures/rocket_launcher.jpg)

![Rocket launcher: the seven ammo displays](pictures/ammo/rocket_launcher.jpg)

### Plasma rifle

![Plasma rifle](pictures/plasma_rifle.jpg)

![Plasma rifle: the seven ammo displays](pictures/ammo/plasma_rifle.jpg)

### BFG 9000

![BFG 9000](pictures/bfg.jpg)

![BFG 9000: the seven ammo displays](pictures/ammo/bfg.jpg)

## The rest

- **Doom's own numbers.** Same damage, same spread.
- **Load by hand**, or let the gun do it.
- **Seven ammo displays.** Any color.
- **Nine attachments.** Sights, suppressors, a laser, a grip, a stock.
- **True Bullets.** Yours, theirs, or neither.
- **Ballistics.** None, Low or Max.

---

## Technical details

The pictures are renders of the newer guns. Their packs are over GitHub's 100 MB file limit, so 0.99.3, with the earlier guns, is the newest download here. The seven ammo displays, the attachments and enemy True Bullets came after it.

RSQ Avatar is inside the pack: do not load `RSQ_Avatar.pk3` or RSQ Tactical Rig beside it. Every setting is under **Options > Vanilla Doom VR**.

<details>
<summary><b>How each gun works</b></summary>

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

**Pumping the shotgun:** hold it by the pump with your grip button, or just put your hand on the pump, and move it back and forward. Or snap the gun down and up with one hand. Or the toss, under Tricks. Or let it pump itself, in the options.

</details>

<details>
<summary><b>Tricks</b></summary>

<img src="pictures/fist.jpg" alt="The fist: four steel thorns" width="300">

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

None of them changes how hard a gun hits. **Weapon Tricks** in the options turns them off.

</details>

<details>
<summary><b>Works with</b></summary>

- **Doom 1:** load `doom.wad`. There is no super shotgun, as in the game.
- **[RSQ Ballistics](https://github.com/presidentkoopa/RSQ_UBQSeries):** its bullet holes, dust and rubble come from these guns too.
- **RSQ Optimization:** it already turns enemy hitscans into rounds, so these guns leave that to it.
- **[RSQ Avatar](https://github.com/presidentkoopa/RSQ_UBQSeries):** with its body on, its own gauntlets hold the guns. **Hands On Guns** in the options keeps the black gloves.

</details>

<details>
<summary><b>Building it</b></summary>

```
cd forge && bash setup.sh ~/forge2 && source ~/forge2/env.sh     # needs your own doom2.wad in ~/forge2
$F2PY -m forge2.gun ../guns/set.py -o ../out                      # builds it, then the robot tries every gun
$F2PY tests/run_doom.py ../out doom2.wad doom.wad --bullets       # and shoots Doom's own guns beside them
```

| Folder | What is in it |
|---|---|
| `guns/` | `<gun>_forged/`: the sculpt, its materials and stamps. `<gun>_new.py`: its hands, its numbers, what goes on it. `attach/`: the nine attachments. `set.py` gathers them |
| `forge/` | [Forge²](https://github.com/presidentkoopa/Forge2) with what this set added to it: the metal finish, wood grain, menu, spinning barrels, break-open guns, melee |

</details>

[What each version changed](HISTORY.md)

## Credits

- **Doom 2** and its guns: id Software. No picture or sound of the game is in this repository.
- **Reference for the fine details:** MarcelusSK's *Enhanced classic weapons sprites* (ModDB). None of its pictures are in here.
- **True Bullets:** the idea and its rules are PresidentKoopa's, from BD22 VR Weapons. Written anew here to run light.
- **Enemy True Bullets:** after [NoMoreHitscans](https://github.com/jekyllgrim/NoMoreHitscans) by Agent_Ash and jekyllgrim (MIT), by way of RSQ Optimization.
- **Ballistics:** the pictures and most of the sounds come from PresidentKoopa's RS_CombatFX and RS_Ballistics libraries, picked, lined up and evened out by
  `guns/fx_make.py`. The echoes, the hits on wood and half of those on metal were made here. The code is new: RS_Ballistics' own needs his UZDXREMA engine.
- **Gloved hands:** RS Avatar's FBX hand, posed and painted by Forge². **Forge²:** MIT, see `LICENSE`.
- **Gauntlets:** the body's own in RSQ Avatar: id Software's Doom Slayer in Praetor armour, a Source player model whose folder names its porter as pechenko_121.
  They are posed in the pk3 and drawn in that pack's own skin. The source here does not hold the model: `forge2/suit.py` reads it from RS_Avatar.
- Directed by PresidentKoopa. Modelled and coded by Claude.
