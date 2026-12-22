# Handoff: Forge² with a face, on his own PC, offline

For a new lane. Written 2026-12-22. The owner is presidentkoopa: he makes Doom VR mods and directs. He is not an engineer. Plain, short answers.

His words, 2026-12-22: "give me a handoff to have a new lane being desiging a GUI for this so i can start running it locally, is that poissible? i mean long term doing this
locally offline would be super good".

## Is it possible? Yes

Everything the forge does is ordinary Python and Blender. Nothing in it calls an AI or a website while it works. Three things stand between it and his PC:

| What | How it stands | What it takes |
|---|---|---|
| **Running it on Windows** | It has only ever run whole on Linux. Forged bakes and pictures already run on his PC, in Blender, on the graphics card (`forge2/forged/bridge/f2_studio.py`). Linux ties found by searching the code: `forge2/robot.py` (the whole robot) and `forge2/live.py` (builds a small C library with `cc`, only for `.vrhold` files). There may be more that only a run will show | An installer, then fixing whatever else breaks. **Not tried yet** |
| **The robot that plays the gun** | It is a Linux build of QuestZDoom 17.3, with two small C files built by `gcc` (`forge2/robot/`) | WSL2 on his PC should run it as it is. **Not tried.** Until then: a "Play it" button that starts his own QuestZDoom with the new pk3 |
| **Designing a new weapon** | Today an AI writes `weapon.py`: outlines traced over a sprite, then solids, cuts and parts. That is the one step that is not a button | The trace tool below. This is what makes it his offline, for good |

## Read first

1. `README.md`, then `forge2/forged/README.md`. The pictures in `docs/pictures/` are the quality to keep.
2. `examples/venturous/webley/` (`weapon.py`, `draw.py`, `look.py`) and `examples/venturous/webley_gun.py`: one showpiece from outline to playable gun.
3. `docs/TURNED_TO_11.md` from "02:16" on, and `docs/MODS.md`: what he wants it for. **Variety is the point: every mod gets its own weapons, never one gun shared or re-dressed.**

## The steps a face goes on

| Step | Command | Makes | Time, on this 2-core cloud machine |
|---|---|---|---|
| Look a mod over | `python -m forge2.scout mod.pk3 doom2.wad -o out` | sheets of its weapons, walls, colours | 5 to 30 s |
| Solids | `python <weapon>/weapon.py` | `parts.npz` | 1 to 2 min |
| Carving | `python <weapon>/draw.py` | board pictures | seconds |
| Game mesh, unwrapped | `python -m forge2.forged.kit.low <weapon>` then `...kit.detail <weapon> 4096` | `low.npz`, `detail_n.png` | a few min |
| Look at it | `python forge2/forged/kit/studio.py job=<weapon> shot=hero low=1` | a picture | 20 s to 5 min; seconds on his RTX 3080 Ti |
| Bake | the same, `shot=bake`, five times | `calm n r m c .npy` | about 90 s for all five at 4096 on his card |
| The gun | `python -m forge2.gun <design>.py -o out` | a playable pk3 | 1 to 5 min |
| Check | `python -m forge2.check out` | PASS or FAIL, and pictures | a few min |

Choosing: 60-odd materials (`kit/shelf.py`, sheet: `docs/pictures/shelf.jpg`), look packs (`kit/packs.py`), 49 parts (`kit/bin.py`, sheet: `parts_bin.jpg`), carving
(`kit/ornament.py`, `kit/carving.py`, sheet: `carving.jpg`). One mod's own kit goes in `forge2/forged/mods/<mod>/`; Blood's is being made now, on branch `one-forge`.

## What to build (a proposal; he decides)

**A window he opens with a double click, that works with the network cable out.** A small Python program that runs the commands above one after another and shows a page in its own
window: the page and its 3D viewer come with it, nothing is fetched. It serves only his own machine (127.0.0.1).

1. **It runs.** One installer file: Python 3.11 with the packages in `setup.sh`, in its own folder, touching nothing else of his. One button makes the Webley from the repo, start
   to finish, on his card, offline. *Nothing else starts until this works on his PC.*
2. **Mods.** Drop a mod on it, see its sheets. Keep them in a library.
3. **The bench.** The weapon in 3D: turn it, open it, pull the trigger. Click a part and pick its material from pictures, not names. Try a pack with one click. Bake. Play it.
4. **The carver.** Pick a carving, put it on a part, size and turn it, letters of his own. It writes the `Board` calls.
5. **The trace.** A sprite on the screen, enlarged. He draws over it: this outline is the barrel, this thick, this round; this is a hole; this hinges here. Parts from the bin drop in and
   snap on. It writes a `weapon.py` a person can read. An AI lane can pick up what he drew and finish it, and he can finish what an AI lane started.
6. **Hands and play.** Where the hand holds it, the reload, the check through WSL2.

Build order is that order. Each one is useful alone. Files stay plain: whatever the window makes is the same `weapon.py`, `look.py` and `weapon.json` the lanes use, so work passes
both ways.

## Rules

- Work on branch `gui`, in a folder `gui/`. The window calls the forge; it does not copy it. If the forge has to change to run on Windows, change it in `forge2/` in small commits, so that
  Linux still works: run every `tests/run_*.py` first.
- Everything heavy runs as a job in its own process, one at a time, with its progress on the screen and a Stop button. A crash in Blender must not take the window down.
- Never use screen control on his PC. His bridge is `E:\DOOMWork\_tools\claude_bridge_UZDXREMA`; it works only while its window is open.
- Never write to his `doomxr.ini`, never change anything in `D:\SteamLibrary\steamapps\Common\DooM VR`. Ask him where to install.
- Commit and push everything, always. Finished and tested goes to `main`; the rest to `gui`, marked as not tested. Do not make up rules about what may go in his repo.
- Say what was seen working on his PC and what was only written. Those are different things.

## Unknown, to find out first

- Whether `bpy` 5.0.1 (what the cloud uses) or his installed Blender 5.1 is the better engine on his PC. His Blender's own Python lacks scipy, OpenCV, scikit-image and shapely.
- Whether the same weapon baked on Windows is the same picture. Forged bakes on his card matched the cloud's closely; the rest has not been compared.
- Whether the robot runs in WSL2.

## First message for the new lane

> Read docs/GUI_HANDOFF.md in presidentkoopa/Forge2 and do step 1: get Forge² running on my PC, offline, with one button that makes the Webley start to finish. Show me it working
> before you design anything else.
