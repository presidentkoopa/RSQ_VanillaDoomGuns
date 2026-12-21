# Forge 2 without a hand skeleton: the test pistol's file is whole, its parts are named and every moving part runs free.
#   python tests/run_forge2.py
import os
import sys
import tempfile

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "examples"))
from forge2 import contract, mesh  # noqa: E402
from forge2.grid import CELL  # noqa: E402
import test_pistol  # noqa: E402

w = test_pistol.build()
bad = [what for ok, what in contract.check(w) if not ok]
assert not bad, bad

parts, tex = mesh.build(w.grid)                 # no rigid groups: every part is a closed shape of its own
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "t.md3")
    tris = mesh.write_md3(p, [(n, V[None], N[None], UV) for n, (V, N, UV) in parts.items()], "t.png")
    back = mesh.read_md3(p)
assert [n for n, *_ in back] == list(parts), "surfaces keep their part names, in order"
for name, V, T, UV in back:
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    volume = -np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6      # minus: MD3 winds its triangles the other way
    cubes = (w.grid.part == w.grid.names.index(name)).sum() * CELL ** 3
    assert abs(volume - cubes) < 1e-6 * cubes, "%s: %.4f cc in the file, %.4f in cubes: a face is missing or inside out" % (name, volume, cubes)
    assert UV.min() >= 0 and UV.max() <= 1
print("FORGE2 %d triangles, %d parts, texture %dx%d" % (tris, len(back), tex.shape[1], tex.shape[0]))

# a part that is in the way is caught
w.moves["slide"] = contract.Slide((0, 0, -1), 2.0)
assert any(not ok and "slide" in what for ok, what in contract.check(w)), "a slide pushed down through the frame must fail"
# and so is one that was never made
del w.moves["magazine"]
assert any(not ok and "magazine" in what for ok, what in contract.check(w))
print("FORGE2 ok")
