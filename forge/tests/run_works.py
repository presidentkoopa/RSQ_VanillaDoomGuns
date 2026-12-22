# Parts a finger works (forge2/work.py). About a minute and a half.     python tests/run_works.py
#   1. a part moved in the grid keeps its cubes, slid or turned, and a part that would leave the grid is caught
#   2. the matchbox: the thumb follows the tray for its 12 mm, the other hand rides it the rest of the way, and at every
#      stage the working finger is within 3 mm of the tray and no hand is in anything
#   3. the .vrhold says so: a `work` for each, with a stage line for every stage of the thumb
import os
import sys
import tempfile

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "examples"))
from forge2 import contract, hold, make, work  # noqa: E402
import standins  # noqa: E402

# ---- 1
for w, part in ((standins.matchbox_tray(), "tray"), (standins.book_open(), "left"), (standins.lamp_wick(), "wheel")):
    assert not [what for ok, what in contract.check(w) if not ok]
    n0 = int((w.grid.part == w.grid.names.index(part)).sum())
    for v in (0.25, 0.5, 1.0):
        n = int((work.at_travel(w, {part: v}).part == w.grid.names.index(part)).sum())
        assert abs(n - n0) < 0.06 * n0, "%s %s at %.2f: %d cubes became %d" % (w.name, part, v, n0, n)
    still = [p for p in w.grid.parts() if p != part]
    g = work.at_travel(w, {part: 1.0})
    for p in still:
        assert np.array_equal(g.part == w.grid.names.index(p), w.grid.part == w.grid.names.index(p)), "a part that does not move was changed"
bad = standins.book_open()
bad.moves["left"] = contract.Hinge((0, 0, -1), 70.0, (0, -2, 0))           # the wrong way: out of the grid
try:
    work.at_travel(bad, {"left": 1.0})
    raise SystemExit("a part swung out of its grid was not caught")
except ValueError:
    pass
print("WORKS parts move whole, and one that leaves its grid is caught")

# ---- 2 and 3
H = hold.HoldHand()
w = standins.matchbox_tray()
with tempfile.TemporaryDirectory() as d:
    results, report = hold.build(w, d, H, make.HandMesh(H), say=lambda *a: None)
    text = open(os.path.join(d, w.name + ".vrhold")).read()
bad = [what for ok, what in report if not ok]
assert not bad, bad
assert sum("work push" in what or "work pull" in what for ok, what in report) >= 4
assert text.count("\nwork ") == 2 and text.count("\nstage ") == work.STAGES and "rides" in text and "follows" in text
for ln in text.splitlines():
    if ln.startswith("stage"):
        assert float(ln.split()[-1]) <= 0.003, "the thumb is %s m from the tray at stage %s" % (ln.split()[-1], ln.split()[1])
print("WORKS matchbox: " + "; ".join(what.split(": ", 1)[1] for ok, what in report if what.startswith("work") and "follows" in what or "rides" in what))
print("WORKS ok")
