# What the effects cost, and what to cut next

2026-12-22, Vanilla Doom set, Test 9 against Test 10. Measured with `python tests/fx_cost.py <pk3> [1|2] [Gun]`: every particle a shot makes is written down in the real
game, 300 units from a wall, and its size in a 90 degree view is worked out. **"Painted over" is how many times the whole view is painted by see-through pictures
at the worst moment; "in all" is that added up over every tic.** That is what a headset pays for, twice, once per eye. It is an estimate of work, not a frame time: there is no graphics card
on the machine it ran on. Shots differ from each other by design, so read differences under a tenth as none.

## At Max

| | Painted over, before | now | In all, before | now |
|---|---|---|---|---|
| Rocket | 4.6x | **1.2x** | 146 | **34** |
| Rockets, trigger held | 6.3x | **2.0x** | 295 | **67** |
| BFG | 7.6x | **3.5x** | 246 | **107** |
| Super shotgun | 2.1x | 1.7x | 24 | 19 |
| Shotgun | 1.0x | 0.9x | 10 | 9 |
| Plasma, held two seconds | 1.0x | 0.9x | 51 | 48 |
| Chaingun, held two seconds | 0.9x | 0.9x | 44 | 45 |
| Pistol | 0.9x | 1.0x | 7 | 9 |

At Low a rocket went from 51 to 11 in all, the BFG from 114 to 37. The rest did not change.

The glow on floors and walls and the ball's own halo are new in Test 10. The halo is in these numbers. The floor and wall glow are not: one flat picture for a bolt or rocket, three for a BFG ball.

## Done

1. **The rocket's blast rebuilt.** 15 black clouds 95 wide became 5 at 40, the fire mushroom is gone, floor dust halved and smaller. Those three were more than half of its cost.
2. **The BFG's in proportion.** Still the biggest thing in the game. Its light no longer covers the eyes as it leaves the gun.
3. **A ceiling on the whole air** (`Puff()` in `forge2/kit/fx.zs`): each particle is priced by how much of the view it covers. Over 2.5 views at Max, 0.7 at Low, big slow ones
   are left out until the air clears. Flashes always show.
4. **Too small to see is not made**: anything under about two dots wide.
5. **Fewer, longer steps** in the plasma's and the ball's trail.

## Next, in this order

1. **One reading from his headset.** Everything below is a guess at what matters until then. In QuestZDoom's console: `vid_fps 1`, then hold the plasma, the chaingun and the rocket
   launcher in a big open map at Ballistics None, Low and Max. Three numbers a gun. If None and Max are the same, stop here: the effects are not the problem.
2. **The guns' pictures.** 67 of them take about **760 MB** of the graphics card if all are loaded, against 26 MB for every effect together. Nothing for a 3080 Ti, too much for a Quest on its own. Halving
   the relief and wear maps (`_n`, `_fx`) of the seven big guns gets most of it back and is hard to see. A separate small pack, not a change to this one.
3. **Smoke from the muzzle** (`Later`, `Smoke`) is now the largest share for pistol, shotguns and rocket: it is nearest the eye. Fewer and thicker, or shorter.
4. **The chaingun's flash**: one glow a round, three rounds alive at once. Share one that stays lit while it fires.
5. **Trim the flipbooks' empty edges.** Clear dots cost as much as painted ones.
6. **Real lights** are only paid for by someone who turns them on. Off in his settings. Not measured.
