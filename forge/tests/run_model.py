# Hands on finished models (forge2/model.py) and the fit.py scale sign. About a minute.     python tests/run_model.py
#   1. a mark's name says which hold, what kind and which hand
#   2. the four readers: an OBJ and a GLB written here from stand-ins, the hand's own IQM, a built MD3
#   3. a model comes out as cubes true to size: the stand-in book, out to OBJ and back, is the same cubes
#   4. a key with no marks (OBJ, centimetres): a pinch is proposed and it holds
#   5. a candle marked hold_main_wrap in a y-up GLB in metres: that hold is used, and its seat is in the file's own axes
#   6. fit.py reads the sign of a MODELDEF Scale and turns a grip into the other hand for a model shown in a mirror
import json
import os
import struct
import sys
import tempfile

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "examples"))
from forge2 import contract, fit, hand as handmod, hold, make, mesh, model  # noqa: E402
import standins  # noqa: E402

tmp = tempfile.mkdtemp()
YUP = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]])              # a modeller's y up


def tris(w):
    parts, _ = mesh.build(w.grid)
    p = os.path.join(tmp, "_t.md3")
    mesh.write_md3(p, make.flat(parts), "t.png")
    return [(n, V, T) for n, V, T, _ in mesh.read_md3(p)]


def write_obj(path, surf, marks=()):
    L, base = [], 1
    for n, V, T in surf:
        L += ["o %s" % n] + ["v %.5f %.5f %.5f" % tuple(v) for v in V] + ["f %d %d %d" % tuple(t + base) for t in T]
        base += len(V)
    for n, pts in marks:
        L += ["o %s" % n] + ["v %.5f %.5f %.5f" % tuple(v) for v in pts] + ["f %d %d %d" % (base, base + 1, base + 2)]
        base += 3
    open(path, "w").write("\n".join(L) + "\n")


def write_glb(path, surf, empties=(), M=np.eye(3), scale=0.01):
    blob, views, accs, meshes, nodes = b"", [], [], [], []
    for n, V, T in surf:
        P, I = (V * scale @ M.T).astype("<f4"), T.astype("<u4")
        for arr in (P, I):
            views.append(dict(buffer=0, byteOffset=len(blob), byteLength=arr.nbytes))
            blob += arr.tobytes() + b"\0" * ((4 - arr.nbytes % 4) % 4)
        accs += [dict(bufferView=len(views) - 2, componentType=5126, count=len(P), type="VEC3"),
                 dict(bufferView=len(views) - 1, componentType=5125, count=I.size, type="SCALAR")]
        meshes.append(dict(primitives=[dict(attributes=dict(POSITION=len(accs) - 2), indices=len(accs) - 1)]))
        nodes.append(dict(name=n, mesh=len(meshes) - 1))
    for n, at, z, x in empties:
        z, x = M @ np.asarray(z, float), M @ np.asarray(x, float)
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = np.array([x, np.cross(z, x), z]).T, M @ np.asarray(at, float) * scale
        nodes.append(dict(name=n, matrix=m.T.ravel().tolist()))
    js = json.dumps(dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes,
                         accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    open(path, "wb").write(b"glTF" + struct.pack("<II", 2, 28 + len(js) + len(blob)) + struct.pack("<II", len(js), 0x4E4F534A) + js
                           + struct.pack("<II", len(blob), 0x004E4942) + blob)


# ---- 1
assert model.mark_of("hold_main_bail") == ("main", "bail", "R")
assert model.mark_of("hold_support.edge.L") == ("support", "edge", "L")
assert model.mark_of("Hold_Lid_Pinch_left") == ("lid", "pinch", "L")
assert model.mark_of("hold_main") is None and model.mark_of("handle") is None
print("MODEL marks: named hold_<name>_<type>[.L]")

# ---- 2 and 3
book, key, candle = standins.book(), standins.key(), standins.candle()
write_obj(os.path.join(tmp, "book.obj"), tris(book))
w, marks, unit = model.load(os.path.join(tmp, "book.obj"), unit=0.01)
assert not marks and unit == 0.01
a, b = np.argwhere(w.grid.part > 0) + w.grid.lo, np.argwhere(book.grid.part > 0) + book.grid.lo
assert len(a) == len(b) and np.array_equal(a.min(0), b.min(0)) and np.array_equal(a.max(0), b.max(0)), "the book did not come back the same cubes"
q, m2 = model.read_iqm(handmod.SKELETON)
assert len(q[0][1]) > 1000 and len(q[0][2]) > 1000 and m2 == []
s, _ = model.read_md3(os.path.join(ROOT, "examples", "built", "test_pistol", "test_pistol.md3"))
assert [n for n, _, _ in s] == ["frame", "slide", "magazine", "trigger", "hammer"]
try:
    model.load(os.path.join(tmp, "book.obj"))
    raise SystemExit("a model with no size given was accepted")
except ValueError:
    pass
print("MODEL readers: OBJ, GLB, IQM, MD3; the book comes back as the same %d cubes" % len(a))

# ---- 4
H = hold.HoldHand()
hm = make.HandMesh(H)
write_obj(os.path.join(tmp, "key.obj"), tris(key))
res, rep = model.build(os.path.join(tmp, "key.obj"), tmp, H, hm, unit=0.01, say=lambda *x: None)
assert list(res) == ["pinch"] and all(ok for ok, _ in rep), rep
print("MODEL no marks: a key is pinched (thumb %.1f mm, index %.1f mm)" % (res["pinch"].extra["thumb_mm"], res["pinch"].extra["index_mm"]))

# ---- 5: the mark in the model's own space (cm, z up) is at (0, 0, 6), along z, knuckles toward x
write_glb(os.path.join(tmp, "candle.glb"), tris(candle), [("hold_main_wrap", (0, 0, 6), (0, 0, 1), (1, 0, 0))], M=YUP)
res, rep = model.build(os.path.join(tmp, "candle.glb"), tmp, H, hm, unit=1.0, say=lambda *x: None)
assert list(res) == ["main"] and res["main"].hold.type == "wrap" and all(ok for ok, _ in rep), rep
text = open(os.path.join(tmp, "candle.vrhold")).read()
assert "\nscale    1.000000000" in text
S = np.array([float(x) for x in text.split("\nseat ")[1].split("\n")[0].split()]).reshape(4, 4).T
socket = np.linalg.inv(S)[:3, 3]                                  # where the hand's grip socket is, in the FILE's axes, metres
want = YUP @ np.array([0, 0, 0.06])
assert np.linalg.norm(socket - want) < 0.03, "the hand is %.0f mm from the mark: the seat is not in the file's own axes" % (np.linalg.norm(socket - want) * 1000)
print("MODEL marked: a y-up GLB in metres is held at its mark, %.0f mm from socket to mark" % (np.linalg.norm(socket - want) * 1000))

# ---- 6
assert fit.drawn_mirrored("Scale 1.3500 1.3500 1.3500") and fit.drawn_mirrored("Offset 0 0 0\nROTATION 0 0 0")
assert not fit.drawn_mirrored("Scale -1.35 1.35 1.35")
g = contract.Grip(at=(1, 2, 3), up=(0.2, 0, 1), ahead=(1, 0.5, 0), trigger=(4, 0, 0), hand="R", arm=(-0.7, 0.5, -0.4))
m = fit.as_modelled(g)
assert m.hand == "L" and m.at == (1, 2, 3) and m.trigger == (4, 0, 0) and m.ahead == (1, -0.5, 0) and m.arm == (-0.7, -0.5, -0.4)
assert fit.as_modelled(m).hand == "R" and fit.as_modelled(m).ahead == g.ahead
print("MODEL fit: a positive Scale is a mirror, and a grip there is the other hand with its directions turned round")
print("MODEL ok")
