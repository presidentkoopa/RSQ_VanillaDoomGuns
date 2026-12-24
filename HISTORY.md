# History

What each version of the Vanilla Doom guns changed.

## Where it stands (2026-12-23)

**Version 0.99.7: every gun forged again from nothing**, the way the Castlevania set was: sculpted, then baked on a real graphics card. It loads and starts.

- **Ammo on the gun.** Green, breathing slowly, down through yellow and orange to red. Seven looks, or a mix that suits each gun; any color; three fonts. All in the menu.

- **Nine attachments.** Three sights, two suppressors, a flash hider, a laser box, a foregrip, a folding stock. Free hand at the place, squeeze the trigger.

- **The avatar's arms run into the guns**, in his own gauntlets.

### Before that: 0.99.3 (2026-12-22)

Two marines: you start as **Doomguy**, lillwasa's classic marine, in the set's black gloves, and **Marine** in RSQ Avatar's menu turns you into the **Doom Slayer** with his own fitted gauntlets,
while you play. RSQ Avatar inside is the newest. The guns are 0.99's, cleared by presidentkoopa.

What the last test build changed: the rocket's explosion is cut right down: a white crack, a ball of fire about the size of what it kills, a little smoke. Rockets, plasma and the BFG ball
light the room. One rocket takes a quarter of the drawing it did; the numbers and what comes next are in [`EFFECTS_COST.md`](forge/docs/EFFECTS_COST.md), and what ten builds taught us is in
[`LEARNED_IN_HIS_HANDS.md`](forge/docs/LEARNED_IN_HIS_HANDS.md).

Test 9 added: a magazine goes in when it comes near the gun, 8 cm before it gets there and at almost any angle: no pushing it home. Dropped magazines keep their
ammo and glow by how much is left from the start, with nothing to switch on. The menu's title says which test it is.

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
