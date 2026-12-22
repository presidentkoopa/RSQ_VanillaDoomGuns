# Hands on things that are not guns (forge2/hold.py). About a minute.    python tests/run_holds.py
#   1. a prop passes the contract with holds and no grip, and a weapon's contract is as it was
#   2. HoldHand is Hand at every whole step
#   3. a pinch on the stand-in key passes its own checks
#   4. the seat written to .vrhold is VRealms' own hand frame, both hands, worked out a second way from the joints
#   5. the joint turns written to .vrhold turn each bone exactly as the solver turned it
#   6. one hand on the 12 cm lamp body is refused, and a refused hold is not written as a hold
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "examples"))
from forge2 import contract, hand as handmod, hold  # noqa: E402
from forge2.contract import Hold  # noqa: E402
import standins  # noqa: E402
import test_pistol  # noqa: E402

# ---- 1
key, lamp = standins.key(), standins.lamp()
for w in (key, lamp):
    bad = [what for ok, what in contract.check(w) if not ok]
    assert not bad, bad
bare = standins.orb()
bare.holds = {}
assert any(not ok and what == "a hold" for ok, what in contract.check(bare)), "a prop with no hold must fail"
assert not [what for ok, what in contract.check(test_pistol.build()) if not ok], "the test pistol's contract is as it was"

# ---- 2
H, plain = hold.HoldHand(), handmod.Hand(handmod.SKELETON)
for fn, _ in handmod.FINGERS:
    for j in range(3):
        for v in (0, 1, 17, handmod.STEPS):
            assert np.array_equal(H._turn(fn, j, (v, v, v)), plain._turn(fn, j, (v, v, v)))
        assert np.allclose(H._turn(fn, j, (17.000001,) * 3), plain._turn(fn, j, (17, 17, 17)), atol=1e-6), 'between steps it joins up with the steps'
for c in (0, 20, 55):
    assert np.array_equal(H._turn("thumb", 0, (3, 3, 3, c)), plain._turn("thumb", 0, (3, 3, 3, c)))
print("HOLDS hand: the same hand at every whole step")

# ---- 3
r = hold.solve(H, key.grid, "pinch", key.holds["pinch"])
bad = [what for ok, what in r.report if not ok]
assert r.seat is not None and not bad, bad
assert r.extra["thumb_mm"] <= 2 and r.extra["index_mm"] <= 2
print("HOLDS pinch: thumb %.1f mm, index %.1f mm, %.1f mm apart sideways" % (r.extra["thumb_mm"], r.extra["index_mm"], r.extra["side_mm"]))


# ---- 4: VRealms src/r_data/vr_handpose_math.h HandFrameFromJoints, as written there
def hand_frame_from_joints(P, right):
    f = P[2] - P[0]
    f = f / np.linalg.norm(f)
    kr = P[1] - P[4]
    k = kr - f * (kr @ f)
    k = k / np.linalg.norm(k)
    palm = np.cross(k, f) if right else np.cross(f, k)
    palm = palm / np.linalg.norm(palm)
    X, Y = f, -palm
    Z = np.cross(X, Y)
    socket = (P[1] + P[2] + P[3] + P[4]) / 4 + (X * -0.107 + Y * -0.455 + Z * (0.138 if right else -0.138)) * np.linalg.norm(P[1] - P[4])
    return X, Y, Z, socket


joints = np.array([H.wrist] + [H.joint[(f, 0)] for f in hold.FOUR])
for left in (False, True):
    r.extra["left"] = left
    P = (joints @ r.seat[0].T + r.seat[1]) / 100 * (hold.MIRROR if left else 1)     # where the joints are on the object, metres
    X, Y, Z, socket = hand_frame_from_joints(P, not left)
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = np.array([X, Y, Z]).T, socket
    S = hold.vr_seat(H, r)
    assert np.allclose(S, np.linalg.inv(M), atol=1e-9), "the seat is not VRealms' hand frame (%s hand)" % ("left" if left else "right")
    assert abs(np.linalg.det(S[:3, :3]) - 1) < 1e-9
r.extra["left"] = False
print("HOLDS seat: VRealms' hand frame, both hands; the grip socket is %.1f mm from the middle knuckle" % (np.linalg.norm(H.socket) * 10))

# ---- 5
text = hold.vrhold_text(H, key, {"pinch": r})
rows = {ln.split()[1]: [float(x) for x in ln.split()[2:14]] for ln in text.splitlines() if ln.startswith("finger")}
for fn, _ in handmod.FINGERS:
    for j in range(3):
        q, F = rows[fn][4 * j:4 * j + 4], H.frame[(fn, j)]
        assert np.allclose(F @ handmod._quat_mat(q) @ F.T, H._turn(fn, j, r.closed[fn]), atol=1e-5), (fn, j)
assert "hold     pinch  type pinch  hand R" in text and "seat     " in text
print("HOLDS turns: every joint's turn in the file is the solver's own")

# ---- 6
alone = Hold("wrap", at=(0, 0, 12.5), axis=(0, 0, 1), out=(1, 0, 0), part="body")
no = hold.solve(H, lamp.grid, "body_alone", alone)
assert not all(ok for ok, _ in no.report), "one hand on a 12 cm cylinder must be refused"
text = hold.vrhold_text(H, lamp, {"body_alone": no})
assert "REFUSED" in text and "\nhold " not in text and "\nseat " not in text, "a refused hold must not be written as a hold"
print("HOLDS refusal: %s" % [what for ok, what in no.report if not ok][0])
print("HOLDS ok")
