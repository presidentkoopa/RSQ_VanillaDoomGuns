# The live solver (forge2/live/vrgrab.c, forge2/live.py). Needs a C compiler (cc). About half a minute.
#       python tests/run_live.py
#   1. it compiles as C and reads the hand and grid files Forge 2 writes
#   2. started from every hold forge2.hold made (examples/built/standins/*.vrhold) it holds at the first seat, and one hand on
#      the 12 cm lamp body is refused: the two solvers agree
#   3. 60 hand places round the key and the orb: no answer puts more than 3.5% of a bone's skin inside, none moves the hand
#      over 2 cm or 15 degrees, and every hold has two things touching (judged on the cube hand, not by the solver)
#   4. a left hand on a mirrored place gives the right hand's answer mirrored
#   5. the kept test vectors (examples/built/standins/*.grabs.txt) are what the solver answers today, to 0.5 degrees
import glob
import os
import re
import sys
import tempfile

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "examples"))
from forge2 import hold, live  # noqa: E402
import standins  # noqa: E402

BUILT = os.path.join(ROOT, "examples", "built", "standins")
hand = hold.HoldHand()
lib = live.library()
tmp = tempfile.mkdtemp()
text, n = live.hand_text(hand)
open(os.path.join(tmp, "hand.vrhand"), "w").write(text)
vh = lib.vrgrab_hand_load(os.path.join(tmp, "hand.vrhand").encode())
assert vh, "hand.vrhand did not load"
assert text == open(os.path.join(BUILT, "hand.vrhand")).read(), "examples/built/standins/hand.vrhand is not what forge2.live writes today"
props = {w.name: w for w in standins.build()}
grids = {}
for name, w in props.items():
    p = os.path.join(tmp, name + ".vrgrid")
    open(p, "wb").write(live.grid_bytes(w.grid))
    grids[name] = lib.vrgrab_grid_load(p.encode())
    assert grids[name], name
print("LIVE files: hand.vrhand with %d spheres, %d grids" % (n, len(grids)))

# ---- 2
seen = 0
for f in sorted(glob.glob(os.path.join(BUILT, "*.vrhold"))):
    name = os.path.basename(f)[:-7]
    for m in re.finditer(r"hold\s+(\S+)\s+type (\S+)\s+hand (\S).*?\nseat\s+([^\n]+)", open(f).read(), re.S):
        S = np.array([float(x) for x in m.group(4).split()]).reshape(4, 4).T
        if name == "matchbox_tray" and m.group(1) == "pull":
            continue                                            # a hold on the tray once it is part way out: not this grid
        out, _ = live.solve(lib, grids[name], vh, S, m.group(3) == "L", 1)
        alone = name == "lamp" and m.group(1).startswith("body")
        assert bool(out.hold) != alone, "%s %s: the live solver says %s" % (name, m.group(1), "hold" if out.hold else live.WHY[out.why])
        seen += 1
assert seen >= 13
print("LIVE agrees with forge2.hold on %d holds (and refuses one hand on the lamp's body)" % seen)

# ---- 3
for name in ("key", "orb"):
    shapes = {False: hold.Shape(props[name].grid), True: hold.Shape(props[name].grid, True)}
    held = 0
    for R, t, left in live.places(hand, props[name].grid, 60, 1):
        S = live.seat_vr(hand, R, t, left)
        out, _ = live.solve(lib, grids[name], vh, S, left)
        cubes, share, bad = live.judge(hand, shapes[left], S, out, left)
        assert not bad, (name, bad)
        held += out.hold
    assert held >= 15, "%s: only %d of 60 held" % (name, held)
    print("LIVE %s: 60 places, %d held, none wrong" % (name, held))

# ---- 4: the orb is the same in a mirror, so a mirrored place must give a mirrored answer
M = np.diag([1.0, -1.0, 1.0, 1.0])
Z = np.diag([1.0, 1.0, -1.0, 1.0])
for R, t, left in live.places(hand, props["orb"].grid, 20, 5)[::2]:
    S = live.seat_vr(hand, R, t, False)
    a, _ = live.solve(lib, grids["orb"], vh, S, False)
    b, _ = live.solve(lib, grids["orb"], vh, Z @ S @ M, True)
    assert a.hold == b.hold
    qa, qb = np.array(a.q).reshape(15, 4), np.array(b.q).reshape(15, 4)
    assert np.allclose(qa * (-1, -1, 1, 1), qb, atol=1e-9), "a left hand is not the right hand in a mirror"
print("LIVE mirror: a left hand answers as the right hand in a mirror")

# ---- 5
worst, count = 0.0, 0
for f in sorted(glob.glob(os.path.join(BUILT, "*.grabs.txt"))):
    name = os.path.basename(f)[:-10]
    for m in re.finditer(r"grab \d+ hand (\S)\nseat ([^\n]+)\nhold (\d)[^\n]*\nout  [^\n]+\n((?:q [^\n]+\n){5})", open(f).read()):
        S = np.array([float(x) for x in m.group(2).split()]).reshape(4, 4).T
        out, _ = live.solve(lib, grids[name], vh, S, m.group(1) == "L")
        assert out.hold == int(m.group(3)), (name, "hold differs")
        want = np.array([float(x) for ln in m.group(4).strip().split("\n") for x in ln.split()[2:]]).reshape(15, 4)
        got = np.array(out.q).reshape(15, 4)
        worst = max(worst, float(np.degrees(2 * np.arccos(np.clip(np.abs((want * got).sum(1)), 0, 1))).max()))
        count += 1
assert count == 1000 and worst < 0.5, (count, worst)
print("LIVE vectors: %d grabs answer as kept, the furthest joint %.4f degrees off" % (count, worst))
print("LIVE ok")
