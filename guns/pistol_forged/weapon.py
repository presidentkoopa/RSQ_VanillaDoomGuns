"""Doom 2's pistol, forged. It is a 92FS (his word, 2026-12-23: "it's kind of iconic so im a stickler for it"), and PISGA0..E0 are that gun from behind.

Its proportions are the real one's, 1.06 times life: 217 mm long, a 125 mm barrel, 9 mm bore, 30 wide in the slide. What a hand touches is where ../pistol.py had it, so the back of the grip is a
centimetre nearer the trigger than life. cm; x = 0 at the trigger, z = 0 on the bore, y to its left.

    python weapon.py [coarse]        parts.npz, weapon.json.   coarse=2.5: rough, for a look

    open top     the slide is two rails and a bridge at the front; the round barrel lies between them and stands a little proud
    window       cut through the chamber's wall: the brass of the round in it shows
    magazine     a slot for each round, even ones on its right and odd on its left, numbered: brass at 9 means nine
    levers       hammer (modelled cocked), slide stop (down), magazine button (out), safety (off: its red dot shows). Each is a part of its own and the kit moves it
    mended       dropped on its butt with the magazine out: a corner of the right grip broke off and was glued back, a hair proud, and one screw on the left was lost. The new one has a cross in it.
                 The frame has the dent. What is written on it is UAC's, and a number"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from forge2.forged.kit import bin as B  # noqa: E402
from forge2.forged.kit.solids import Vol, join, save, spline  # noqa: E402

ROUGH = 1.0
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
HW = 1.50                                       # half the slide
FRONT, MUZZLE = 12.05, 12.95                    # the slide's front end, the barrel's
BREECH, BRIDGE, RACK = -.60, 10.35, 4.4         # the slide is open on top from the breech to the bridge
RAIL, BLOCK, TOP = .60, 1.18, .80               # how high: the open part's sides, the breech block, the barrel
LOOK = math.radians(35)                         # the chamber's window looks this far to the right of straight up
ROD_Z = -1.80
CASE, CASE_L, NOSE = .455, 1.72, .78            # a round
LEAN = .1075                                    # the magazine goes back this much for each cm down
MX = lambda z: -5.0 + LEAN * (z + 1.5)          # the middle of the magazine at a height
ROUNDS = [(0.0, -1.50)] + [((-1) ** k * .34, -1.50 - .855 - .62 * (k - 1)) for k in range(1, 14)]        # (y, z), the top one first; the second lies to the right
# what the kit turns
HAMMER, FALL = (-7.45, 0, -1.62), 48.0          # its pin, and how far it falls
STOP, LIFT = (.10, 0, -1.86), 8.0
BUTTON, PUSH = (-3.15, 0, -4.88), (0, -.14, 0)
SAFE, TURN = (-5.62, 0, .50), 56.0
# the frame seen from the side, and its grips
FRAME = [(-7.68, -1.03), (12.0, -1.03), (12.05, -1.5), (12.0, -2.30), (11.75, -2.52), (10.5, -2.58), (10.1, -2.66), (6.6, -2.70), (5.2, -2.78), (4.2, -2.90), (3.2, -2.86), (-1.6, -2.72), (-6.6, -2.95), (-7.55, -2.80),
         (-8.05, -2.42), (-8.75, -2.28), (-9.08, -2.12), (-9.12, -1.86), (-8.85, -1.70), (-8.2, -1.56)]
GRIP = [(-7.2, -2.0), (-2.3, -2.0), (-2.38, -3.5), (-2.62, -4.9), (-3.02, -6.2), (-3.46, -7.7), (-3.72, -9.4), (-3.80, -11.55), (-8.55, -11.90), (-8.72, -11.2), (-8.55, -10.2), (-8.0, -8.3), (-7.50, -6.2), (-7.24, -4.6), (-7.30, -3.4)]
GUARD = [(6.2, -2.4), (6.2, -2.70), (5.2, -2.84), (4.35, -3.20), (3.72, -3.80), (3.38, -4.45), (3.30, -5.05), (3.50, -5.52), (3.36, -5.74), (2.3, -5.74), (.6, -5.74), (-.8, -5.62), (-1.9, -5.40), (-2.70, -5.35), (-2.9, -4.5), (-2.4, -2.4)]
BOW = [(-1.5, -2.86), (.5, -2.78), (1.9, -2.88), (2.62, -3.45), (2.82, -4.2), (2.62, -4.95), (1.8, -5.30), (.4, -5.33), (-1.0, -5.10), (-1.95, -4.55), (-2.16, -3.7), (-2.02, -3.1)]
_low = [(-3.42, -5.62), (-3.72, -7.2), (-4.22, -9.4), (-4.72, -11.50), (-8.22, -11.56), (-8.36, -10.7), (-7.78, -8.6), (-7.26, -6.3), (-7.02, -4.6), (-7.06, -3.5), (-7.36, -2.5)]
PANEL = {-1: [(-7.42, -1.10), (-2.15, -1.10), (-2.38, -2.1), (-2.78, -3.2), (-3.42, -4.10), (-3.80, -4.60), (-3.82, -5.16)] + _low,
         1: [(-7.42, -1.10), (-4.15, -1.10), (-3.78, -1.78), (-2.36, -1.98), (-2.50, -2.6), (-2.78, -3.2), (-3.42, -4.10), (-3.80, -4.60), (-3.82, -5.16)] + _low}
CHEQ = [(-3.55, -2.75), (-3.62, -3.75), (-4.25, -4.55), (-4.32, -5.35), (-3.98, -6.1), (-4.18, -7.5), (-4.62, -9.4), (-5.05, -10.98), (-7.80, -11.02), (-7.86, -10.5), (-7.28, -8.5), (-6.76, -6.3), (-6.52, -4.6), (-6.50, -3.6), (-5.95, -2.75)]
SCREWS = [(-5.02, -3.62), (-6.45, -10.05)]
ROUNDEL = (-5.62, -6.95)
SPLIT = [(-4.12, -9.05), (-4.55, -9.42), (-4.75, -9.95), (-5.22, -10.20), (-5.42, -10.75), (-5.95, -11.10), (-6.1, -11.62)]


def vol(x, y, z, vox):
    return Vol(x, y, z, vox * ROUGH)


def fil(P, r, n=7):
    """A closed outline with each corner rounded; r: one number, or one a corner."""
    P = [np.array(p, float) for p in P]
    rr = np.broadcast_to(np.asarray(r, float), len(P))
    out = []
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        k = min(rr[i], la * .48, lb * .48)
        q, s = p + a / la * k, p + b / lb * k
        for t in np.linspace(0, 1, n):
            out.append((1 - t) ** 2 * q + 2 * t * (1 - t) * p + t * t * s)
    return np.array(out)


def oval(d, half, soft, flat=0.0, pw=2.3):
    t = 1 - np.clip(d / soft, 0, 1)
    return (half * (flat + (1 - flat) * np.sqrt(np.clip(1 - t ** pw, 0, 1)))).astype(np.float32)


def full(v, a):
    return np.broadcast_to(np.asarray(a, np.float32), v.F.shape)


# ================================================================ the slide
def section(v, top):
    """How far inside the slide's outline seen from behind: straight sides, a bevel, a top."""
    y, z = np.abs(v.Y), v.Z
    a = v.meet(np.broadcast_to(HW - y, (1, len(v.y), len(v.z))), 1.362 - (.825 * y + .565 * z), .07)
    return v.meet(v.meet(a, top - z, .20), z + 1.0, .05).astype(np.float32)


def slide():
    v = vol((-7.95, 12.25), (-1.65, 1.65), (-2.35, 1.35), .026)
    # the breech block, its back leaning; the rails; the bridge
    rear = np.minimum(v.X + 7.02 + .30 * np.clip(.95 - v.Z, 0, 3), v.X + 7.60)
    s = section(v, BLOCK)
    v.add(v.meet(full(v, s), full(v, np.minimum(rear, BREECH - v.X)), .06))
    rails = section(v, RAIL)
    v.add(v.meet(full(v, rails), full(v, np.minimum(v.X - BREECH + .3, BRIDGE + .4 - v.X)), 0))
    r = np.hypot(v.Y, v.Z)
    ring = np.maximum(np.where(v.Z > 0, 1.16 - r, -9), np.minimum(HW - np.abs(v.Y), np.minimum(.42 - v.Z, v.Z + 1.0)))
    ring = v.meet(full(v, ring), full(v, np.minimum(v.X - BRIDGE + .25, FRONT - v.X)), .10)
    v.add(ring, r=.08)
    v.cut(v.rody(BRIDGE - .28, 1.42, .62, -3, 3), r=.05)                                     # its back is scooped away
    v.cut(v.box((-9, BRIDGE - .22), (-3, 3), (BLOCK - .02 + 9, 20)))
    # the flat along each side stands lower than the bridge, and stops at it in a step
    for sg in (1, -1):
        f = np.minimum(np.minimum(sg * v.Y - (HW - .055), v.X + .55), np.minimum(BRIDGE - .1 - v.X, .16 - v.Z))
        v.cut(full(v, f), r=.02)
        v.cut(v.capsule((BREECH + .2, sg * (HW + .005), .215), (BRIDGE - .15, sg * (HW + .005), .215), .042))      # and a line under the bevel
    # fine grooves behind the opening, leaning, and nowhere else
    for i in range(14):
        x = -1.02 - i * .168
        g = np.minimum(np.minimum(.043 - np.abs(v.X - x - .10 * v.Z), v.Z + .97), np.minimum(.20 - v.Z, .075 - s))
        v.cut(full(v, g), r=.016)
    # open above, hollow below
    v.cut(v.box((BREECH, 2.9), (-1.02, 1.02), (-3, 9)))
    v.cut(v.box((2.6, BRIDGE - .1), (-.92, .92), (-3, 9), r=.12), r=.03)
    v.cut(v.box((2.6, 10.2), (-.98, .98), (-3, -.35)))
    v.cut(v.box((10.0, 14), (-.70, .70), (-3, -.96)))
    v.cut(v.rodx(0, 0, .83, 2, 14), r=.05)
    # under the block: the way the hammer lies when the slide is back; behind it, where the hammer strikes
    v.cut(v.box((-9, -1.75), (-.40, .40), (-3, .06), r=.08), r=.03)
    v.cut(v.box((-9, -7.02), (-.62, .62), (-.55, .62), r=.12), r=.05)
    v.cut(v.rodx(0, .24, .13, -9, -6.5), r=.02)
    v.cut(v.rodx(0, 0, .09, -2.2, 0), r=.02)
    v.cut(v.meet(v.rodx(0, 0, .52, BREECH - .07, 2), full(v, 2 - v.X)))                      # the face is let in for the rim
    # the extractor's bed, on the right; the safety's
    v.cut(full(v, np.minimum(np.minimum(v.X + 3.62, BREECH + .1 - v.X), np.minimum(np.minimum(v.Z - .27, .57 - v.Z), np.minimum(.17 - s, -v.Y)))), r=.015)
    for sg in (1, -1):
        v.cut(v.rody(SAFE[0], SAFE[2], .53, *sorted((sg * 1.20, sg * 3))), r=.03)
        v.cut(v.rody(SAFE[0] + .40, SAFE[2] - .92, .155, *sorted((sg * (HW - .035), sg * 3))), r=.012)
    # the lug that pushes the spring
    v.add(v.box((10.62, 11.45), (-.56, .56), (-2.2, -.4), r=.08))
    v.cut(v.rodx(0, 0, .83, 9, 14))
    v.cut(v.rodx(0, ROD_Z, .30, 10, 12), r=.03)
    # doors and holsters
    for a, b, q in (((11.7, -1.60, -.55), (12.1, -1.50, -.75), .07), ((5.1, 1.22, .72), (5.4, 1.18, .74), .05), ((-7.2, 1.54, -.92), (-7.0, 1.58, -.85), .06)):
        v.cut(v.capsule(a, b, q), r=.03)
    return v.mesh()


def reddots():
    """What shows when it will fire."""
    a = B.turned([(1.40, 0), (1.40, .15), (1.475, .148), (1.505, .11), (1.515, 0)], (SAFE[0] + .40, 0, SAFE[2] - .92), 'y', 26)
    return B.both(B.at(a, mirror=True), (0, 0, 0))


def extractor():
    v = vol((-3.75, -.3), (-1.60, -.9), (.18, .68), .013)
    s = section(v, BLOCK)
    v.add(v.meet(full(v, np.minimum(s + .012, .16 - s)), v.box((-3.58, BREECH + .14), (-3, 0), (.295, .545), r=.05), .02))
    v.cut(v.rody(-2.75, .42, .06, -3, 0), r=.012)
    return v.mesh()


def loaded():
    """The mark on the extractor."""
    v = vol((-1.6, -.7), (-1.5, -.9), (.3, .55), .012)
    s = section(v, BLOCK)
    v.add(v.meet(full(v, np.minimum(s + .020, .10 - s)), v.box((-1.35, -.92), (-3, 0), (.36, .48), r=.03), .008))
    return v.mesh()


def sights():
    a = vol((-6.9, -4.9), (-.9, .9), (.9, 1.95), .016)
    a.add(a.plate(fil([(-6.62, 1.0), (-6.42, 1.40), (-6.22, 1.84), (-5.72, 1.84), (-5.55, 1.45), (-5.12, 1.12), (-5.05, 1.0)], .09), a.map(lambda x, z: .86 - .20 * ss(1.35, 1.80, z)), r=.05))
    a.cut(a.box((-9, -4), (-.17, .17), (1.52, 3), r=.03), r=.015)
    for y in (.38, -.38):
        a.cut(a.capsule((-6.6, y, 1.66), (-6.10, y, 1.66), .10))
    b = vol((10.1, 12.1), (-.4, .4), (.95, 1.75), .014)
    b.add(b.plate(fil([(10.72, .95), (10.74, 1.30), (10.98, 1.60), (11.30, 1.60), (11.66, 1.30), (11.86, .95)], .10), .155, r=.035))
    b.cut(b.capsule((10.4, 0, 1.44), (10.86, 0, 1.44), .078))
    return join([a.mesh(), b.mesh()])


def dots():
    """Three white dots."""
    out = [B.turned([(0, 0), (.0, .080), (.05, .092), (.16, .092)], (-6.325, y, 1.66), 'x', 24) for y in (.38, -.38)]
    return join(out + [B.turned([(0, 0), (.0, .062), (.05, .070), (.16, .070)], (10.83, 0, 1.44), 'x', 24)])


# ================================================================ the barrel
def barrel():
    v = vol((BREECH - .1, MUZZLE + .15), (-1.05, 1.05), (-1.75, 1.05), .024)
    v.add(v.rodx(0, 0, lambda x: TOP + .10 * ss(3.0, 2.4, x), BREECH + .02, MUZZLE, .06))
    v.add(v.box((-.45, 3.05), (-.78, .78), (-1.66, -.3), r=.10), r=.06)                      # the lug it locks by
    v.cut(v.rodx(0, 0, .45, -3, 15))
    v.cut(v.rodx(0, 0, lambda x: .45 + .032 * ss(1.28, 1.12, x), -3, 1.8), r=.02)
    v.cut(v.rodx(0, 0, lambda x: .45 + .15 * ss(MUZZLE - .16, MUZZLE, x), MUZZLE - .3, 15), r=.03)
    for k in range(6):
        a = 2 * math.pi * k / 6
        q = [(MUZZLE - 3.15 + 3.1 * t, .45 * math.cos(a + .9 * t), .45 * math.sin(a + .9 * t)) for t in np.linspace(0, 1, 5)]
        for p, r in zip(q, q[1:]):
            v.cut(v.capsule(p, r, .045))
    v.cut(v.capsule((-2.3, 0, -1.02), (-.38, 0, -.08), .46), r=.05)                          # the ramp a round climbs
    u, w = -v.Y * math.sin(LOOK) + v.Z * math.cos(LOOK), v.Y * math.cos(LOOK) + v.Z * math.sin(LOOK)
    c = np.clip(v.X, -.10, 1.00)                                                            # the window
    v.cut(full(v, np.minimum(.19 + .22 * np.clip(u - .68, 0, 1) - np.hypot(v.X - c, w), u - .2)), r=.04)
    return v.mesh()


def rod():
    v = vol((3.0, 12.2), (-.5, .5), (ROD_Z - .5, ROD_Z + .5), .018)
    v.add(v.rodx(0, ROD_Z, .24, 3.05, 11.7, .04)).add(v.rodx(0, ROD_Z, .38, 11.50, 11.98, .08), r=.03)
    v.cut(v.rodx(0, ROD_Z, .17, 11.78, 13), r=.03)
    return v.mesh()


def spring():
    return B.at(B.spring(.36, .058, 11, 2.85, 22, 9), (3.24, 0, ROD_Z))


# ================================================================ the frame
def frame():
    v = vol((-9.3, 12.25), (-1.62, 1.62), (-12.2, .12), .032)
    rr = [.05, .06, .1, .2, .3, .3, .3, 1.0, .8, .8, .5, .5, .6, .5, .5, .3, .16, .16, .2, .4]
    d1 = v.side(fil(FRAME, rr))
    half = v.map(lambda x, z: 1.44 - .55 * ss(-7.4, -8.9, x) - .10 * ss(-2.3, -2.75, z) * ss(3.0, 4.5, x))
    v.add(v.plate(d1, half, r=.24))
    d = v.side(fil(GRIP, (.05, .05, 1.0, 1.0, 1.0, 1.2, 1.2, .35, .6, .7, 1.2, 1.5, 1.5, 1.2, .8)))
    v.add(v.plate(d, oval(np.maximum(d, 0) + .09, 1.36, 1.09, .42, 2.4), r=.14), r=.30)
    # the guard: hollowed in front for a finger of the other hand, a hook at its foot
    g = np.minimum(v.side(fil(GUARD, (.1, .5, .9, 1.0, .9, .8, .5, .07, .08, .8, 1, 1, .8, .6, .3, .1))), -v.side(spline(BOW, 8, closed=True)))
    v.add(v.plate(g, v.map(lambda x, z: .60 - .10 * ss(2.4, .8, x) * ss(-3.0, -4.6, z) + .30 * ss(-3.5, -2.8, z)), r=.10), r=.16)
    for i in range(16):                          # fine lines across the hollow
        z = -4.02 - i * .095
        x = np.interp(-z, [3.80, 4.45, 5.05, 5.45], [3.74, 3.43, 3.34, 3.43])
        v.cut(v.capsule((x + .012, -.48, z), (x + .012, .48, z), .033))
    # the dust cover: a nose at the front, a step, and flats let in behind it
    f = np.minimum(np.minimum(np.abs(v.Y) - 1.375 - .08 * ss(7.5, 4.2, v.X), 10.35 - v.X), np.minimum(np.minimum(v.X - 3.9, -1.30 - v.Z), v.Z + 2.9))
    v.cut(full(v, f), r=.03)
    for sg in (1, -1):
        v.cut(v.capsule((3.6, sg * 1.45, -1.26), (11.95, sg * 1.45, -1.26), .040))
    # lines down the front of the grip and down its back
    G = d[:, None, :]
    a = np.abs(((v.Y + .085) % .17) - .085)
    v.cut(full(v, np.minimum(np.minimum(.040 - a, .045 - G), np.minimum(np.minimum(v.X - (-5.2 + (v.Z + 7.7) * .1), -6.6 - v.Z), np.minimum(v.Z + 11.2, .62 - np.abs(v.Y))))))
    v.cut(full(v, np.minimum(np.minimum(.040 - a, .045 - G), np.minimum(np.minimum(-6.4 + (v.Z + 5.8) * .2 - v.X, -6.4 - v.Z), np.minimum(v.Z + 11.1, .72 - np.abs(v.Y))))))
    # the grips are let in
    for sg in (1, -1):
        w = v.side(fil(PANEL[sg], .22)) + .025
        v.cut(full(v, np.minimum(sg * v.Y - 1.14, w[:, None, :])), r=.02)
    # the well, open from end to end
    z = np.array([-.5, -12.6])
    e = v.side([(MX(z[0]) - 1.51, z[0]), (MX(z[0]) + 1.51, z[0]), (MX(z[1]) + 1.51, z[1]), (MX(z[1]) - 1.51, z[1])])
    v.cut(v.plate(e, .98, r=.10))
    k = np.clip((-11.35 - v.Z) / .5, 0, 1)
    v.cut(full(v, np.minimum(np.minimum(.98 + .26 * k - np.abs(v.Y), -11.2 - v.Z), e[:, None, :] + .12 * k)), r=.06)
    # what lies in it: the barrel's lug, the spring and its rod, the hammer, the trigger
    v.cut(v.box((-.52, 3.12), (-.82, .82), (-1.72, 0), r=.08))
    v.cut(v.box((3.0, 11.52), (-.62, .62), (-2.24, 0), r=.10), r=.03)
    v.cut(v.rodx(0, ROD_Z, .45, 11, 13), r=.04)
    v.cut(v.capsule((-4.0, 0, -1.60), (-.3, 0, -.45), .52), r=.04)
    v.cut(v.box((-9.5, -6.75), (-.37, .37), (-2.05, 0), r=.10), r=.04)
    v.cut(v.box((-1.02, .22), (-.31, .31), (-3.4, -1.9), r=.08), r=.03)
    v.add(v.box((-6.78, -6.52), (-.385, .385), (-2.4, .0), r=.07))                              # what the lock work is pinned in, between the hammer and the magazine
    v.cut(v.rody(BUTTON[0], BUTTON[2], .43, .95, 3), r=.03)                                  # the magazine button's
    v.cut(v.rody(BUTTON[0], BUTTON[2], .34, -3, -1.18), r=.03)
    # it fell on this corner
    v.cut(v.capsule((-3.75, -1.30, -11.85), (-3.62, -1.0, -11.45), .18), r=.08)
    v.cut(v.capsule((-4.6, -1.40, -11.95), (-4.3, -1.36, -11.9), .10), r=.05)
    return v.mesh()


def trigger():
    """Slim, and hooked well forward: a long pull."""
    P = spline([(-.36, -2.0), (-.60, -2.6), (-.66, -3.2), (-.50, -3.85), (-.08, -4.48), (.52, -4.95)], 12)
    v = vol((-1.25, .85), (-.42, .42), (-5.2, -1.6), .015)
    v.add(v.plate(P, v.map(lambda x, z: .22 + .06 * ss(-2.9, -3.5, z)), r=.09, width=np.interp(np.linspace(0, 1, len(P)), [0, .3, .75, 1], [.66, .50, .36, .22])))
    v.add(v.plate([(-.95, -2.62), (-.72, -2.62), (-.70, -3.02), (-.86, -3.02)], .15, r=.05), r=.10)
    v.cut(v.rody(-.35, -2.3, .10, -2, 2), r=.02)
    return v.mesh()


def bar():
    """The trigger bar, along the right side, and the takedown's button there."""
    v = vol((-3.0, 3.1), (-1.72, -1.30), (-2.6, -1.1), .017)
    v.add(v.plate(fil([(.42, -1.36), (.50, -1.75), (.18, -2.02), (-.62, -2.02), (-1.0, -2.30), (-2.9, -2.34), (-2.9, -2.02), (-1.45, -1.90), (-1.05, -1.42)], (.2, .3, .25, .3, .3, .05, .05, .3, .2)), .085, r=.035, y=-1.505))
    v.cut(v.capsule((-.65, -1.60, -1.70), (.05, -1.60, -1.70), .045), r=.02)
    v.add(v.rody(2.32, -1.86, .40, -1.56, -1.38, .06))
    return v.mesh()


def takedown():
    """The takedown lever, on the left. It is not worked in play."""
    v = vol((1.6, 3.1), (1.32, 1.86), (-2.65, -1.2), .016)
    v.add(v.rody(2.32, -1.80, .42, 1.40, 1.64, .06))
    v.add(v.plate(fil([(2.02, -1.7), (2.62, -1.7), (2.60, -2.36), (2.38, -2.54), (2.12, -2.40)], .14), .13, r=.05, y=1.62), r=.04)
    v.cut(v.capsule((2.32, 1.80, -2.32), (2.32, 1.95, -2.32), .10), r=.03)
    return v.mesh()


# ================================================================ what the kit turns
def about(part, c, deg):
    """Turned about y as the kit turns it."""
    v, f, b = part
    a = math.radians(deg)
    x, z = v[:, 0] - c[0], v[:, 2] - c[2]
    return np.c_[c[0] + x * math.cos(a) + z * math.sin(a), v[:, 1], c[2] - x * math.sin(a) + z * math.cos(a)].astype(np.float32), f, b


def hammer():
    """A round one with a hole in it. Drawn as it lies when it has fallen, then cocked."""
    px, pz = HAMMER[0], HAMMER[2]
    v = vol((px - 1.0, px + .9), (-.45, .45), (pz - .6, pz + 2.85), .015)
    v.add(v.plate(fil([(px - .42, pz - .1), (px - .40, pz + .8), (px - .46, pz + 1.75), (px + .16, pz + 1.85), (px + .24, pz + .9), (px + .42, pz - .1)], .2), .285, r=.05))
    v.add(v.rody(px, pz, .46, -.285, .285, .05), r=.05)
    cx, cz = px - .20, pz + 2.16
    v.add(v.rody(cx, cz, .46, -.285, .285, .05), r=.12)
    v.cut(v.rody(cx, cz, .215, -9, 9), r=.05)
    for a in np.linspace(60, 235, 14):           # lines a thumb holds by
        x, z = cx + .475 * math.cos(math.radians(a)), cz + .475 * math.sin(math.radians(a))
        v.cut(v.capsule((x, -1, z), (x, 1, z), .024))
    return about(v.mesh(), HAMMER, -FALL)


def stop():
    """The slide stop: long, flat, a ribbed pad for the thumb."""
    v = vol((-3.75, .75), (1.30, 1.98), (-2.35, -1.0), .017)
    v.add(v.plate(fil([(.50, -1.62), (.46, -2.10), (.0, -2.22), (-.6, -2.02), (-1.45, -1.86), (-3.42, -1.72), (-3.56, -1.38), (-3.40, -1.14), (-1.9, -1.14), (-.9, -1.34)], (.2, .2, .2, .3, .4, .16, .14, .12, .3, .4)), .085, r=.035, y=1.535))
    v.add(v.plate(fil([(-3.48, -1.68), (-3.50, -1.18), (-1.80, -1.18), (-1.62, -1.66)], .13), .13, r=.06, y=1.72), r=.05)
    for i in range(9):
        x = -3.32 + i * .19
        v.cut(v.capsule((x, 1.875, -2), (x, 1.875, -.9), .042))
    v.add(v.rody(STOP[0], STOP[2], .20, 1.4, 1.68, .04), r=.02)
    return v.mesh()


def button():
    v = vol((BUTTON[0] - .5, BUTTON[0] + .5), (.9, 1.82), (BUTTON[2] - .5, BUTTON[2] + .5), .013)
    v.add(v.rody(BUTTON[0], BUTTON[2], .395, 1.0, 1.70, .06))
    r = np.hypot(v.X - np.float32(BUTTON[0]), v.Z - np.float32(BUTTON[2]))
    for q in (.10, .20, .30):
        v.cut(full(v, np.minimum(.028 - np.abs(r - q), v.Y - 1.655)))
    return v.mesh()


def safety():
    """Both levers and the axle between them. Forward: it fires."""
    out = []
    v = vol((SAFE[0] - .62, SAFE[0] + 1.85), (1.05, 2.06), (SAFE[2] - .62, SAFE[2] + .75), .016)
    x, z = SAFE[0], SAFE[2]
    v.add(v.rody(x, z, .49, 1.08, 1.66, .06))
    v.add(v.plate(fil([(x - .46, z - .18), (x - .30, z + .36), (x + .5, z + .37), (x + 1.45, z + .30), (x + 1.62, z + .02), (x + 1.42, z - .24), (x + .5, z - .34), (x - .2, z - .40)], (.2, .3, .3, .22, .2, .22, .3, .25)), .155, r=.07, y=1.72), r=.05)
    v.add(v.capsule((x + .72, 1.86, z + .04), (x + 1.30, 1.86, z + .03), .13), r=.10)
    for i in range(4):
        v.cut(v.capsule((x + .72 + i * .19, 2.02, z - .3), (x + .72 + i * .19, 2.02, z + .4), .040), r=.01)
    a = v.mesh()
    ax = vol((x - .3, x + .3), (-1.2, 1.2), (z - .3, z + .3), .03)
    ax.add(ax.rody(x, z, .22, -1.15, 1.15))
    return join([a, B.at(a, mirror=True), ax.mesh()])


# ================================================================ the grips
def grip(sg):
    """Black plastic, fine chequering inside a border, UAC's roundel, two screws."""
    v = vol((-8.6, -1.95), (1.05, 1.80) if sg > 0 else (-1.80, -1.05), (-11.75, -.95), .021)
    d, c = v.side(fil(PANEL[sg], .22)), v.side(fil(CHEQ, .25))
    x, z = np.meshgrid(v.x, v.z, indexing='ij')
    h = 1.24 + .37 * np.sqrt(np.clip(1 - (1 - np.clip(d / 1.05, 0, 1)) ** 2.2, 0, 1))
    h = h - .10 * ss(-2.55, -1.5, z)                                                        # the smooth shelf at the top, where a thumb lies
    ro = np.hypot(x - ROUNDEL[0], z - ROUNDEL[1])
    keep = np.minimum(np.minimum(c - .05, ro - .74), np.min([np.hypot(x - a, z - b) - .40 for a, b in SCREWS], 0))
    p, u, w = .158, x * .86 + z * .51, x * .86 - z * .51
    tri = lambda q: np.abs(((q / p) % 1) - .5) * 2
    cut = np.maximum(1 - tri(u) / .66, 1 - tri(w) / .66).clip(0, 1)
    palm = (-6.55, -7.9) if sg < 0 else (-6.3, -5.3)
    rub = np.exp(-(((x - palm[0]) / 1.0) ** 2 + ((z - palm[1]) / 1.8) ** 2) ** 1.4)
    h = h + .018 * ss(-.02, .03, c) - .055 * cut * (1 - .72 * rub) * ss(0, .03, keep) - .008 * rub
    h = h - .035 * np.exp(-(c / .030) ** 2)                                                  # the line round it
    h = h - .040 * np.exp(-((ro - .69) / .030) ** 2) - .024 * ss(.62, .58, ro)              # the roundel: UAC's (draw.py)
    if sg < 0:
        L = np.vstack([np.linspace(a, b, 12) for a, b in zip(SPLIT, SPLIT[1:])])
        near = np.min([np.hypot(x - q[0], z - q[1]) for q in L], 0)
        side = v.side(np.vstack([SPLIT, [(-6.1, -12.5), (-3.0, -12.5), (-3.0, -9.05)]])) > 0                      # the piece that broke off
        h = h + .024 * side - .050 * np.exp(-(near / .040) ** 2) - .030 * np.exp(-(near / .11) ** 2)
        global SEAM
        SEAM = [(q[0], -float(h[np.argmin(abs(v.x - q[0])), np.argmin(abs(v.z - q[1]))]), q[1]) for q in L[2:-6]]
    v.add(v.meet(full(v, np.minimum(h[:, None, :].astype(np.float32) - sg * v.Y, sg * v.Y - 1.15)), full(v, d[:, None, :]), .05))
    for a, b in SCREWS:
        v.cut(v.rody(a, b, .35, *sorted((sg * 1.515, sg * 3))), r=.03)
    for a, b, r in ((-7.45, -10.2, .08), (-5.0, -8.6, .05)) if sg < 0 else ((-4.6, -9.1, .06), (-6.9, -3.2, .05)):
        y = float(h[np.argmin(abs(v.x - a)), np.argmin(abs(v.z - b))]) + r * .55
        v.cut(v.capsule((a, sg * y, b), (a + .12, sg * y, b + .05), r), r=.03)
    return v.mesh()


SEAM = None


def glue():
    """What squeezed out of the seam and was never wiped."""
    P = np.array(SEAM)
    k = np.arange(len(P))
    r = .026 + .014 * np.abs(np.sin(k * 1.7) * np.sin(k * .43))
    return B.tube(P + (0, -.002, 0), r, 9)


def screws():
    out = []
    for (x, z), t in zip(SCREWS, (28, -52)):
        out.append(B.at(B.screw(.31, 'slot', t), (x, -1.565, z)))
    x, z = SCREWS[1]
    out.append(B.at(B.screw(.31, 'slot', 71), (x, 1.565, z), (0, 0, 180)))
    out += [B.both(B.screw(.17, 'pin'), (x, -1.45, z)) for x, z in ((-.35, -2.36),)]
    return join(out)


def oddscrew():
    """The one that was lost: what the armourer had in a drawer. Not black, and not the same slot."""
    x, z = SCREWS[0]
    return B.at(B.screw(.30, 'cross', 17), (x, 1.585, z), (0, 0, 180))


def loop():
    """For a lanyard, under the heel."""
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    return B.tube(np.c_[-8.22 + .30 * np.cos(t), 0 * t, -12.14 + .33 * np.sin(t)], .075, 14, close=True)


# ================================================================ the magazine, and what is in it
def magazine():
    v = vol((-7.9, -3.2), (-1.05, 1.05), (-12.15, -1.0), .025)
    ln = lambda x0, x1, a, b: [(MX(a) + x0, a), (MX(a) + x1, a), (MX(b) + x1, b), (MX(b) + x0, b)]
    v.add(v.plate(fil(ln(-1.44, 1.44, -1.14, -12.1), (.10, .40, .1, .1)), .90, r=.17))
    v.cut(v.plate(ln(-1.32, 1.32, -1.36, -11.6), .81, r=.32))
    v.cut(v.box((-9, 9), (-.385, .385), (-1.9, 0)), r=.03)                                   # the lips
    v.cut(v.box((-3.72, 0), (-3, 3), (-1.82, 0)), r=.05)                                     # its front is cut down: that is the way out
    for y, z in ROUNDS[1:]:
        c = MX(z)
        q = np.clip(v.X, c - .78, c + .62)
        v.cut(full(v, np.minimum(.175 - np.hypot(v.X - q, v.Z - z), np.sign(y) * v.Y - .5)), r=.03)
    for sg in (1, -1):                           # pressed grooves, front and back of the slots
        v.cut(v.capsule((MX(-10.9) - .75, sg * .97, -10.75), (MX(-10.9) + .75, sg * .97, -10.75), .12), r=.04)
    return v.mesh()


def base():
    v = vol((-8.0, -3.4), (-1.35, 1.35), (-12.85, -11.5), .025)
    P = fil([(-7.80, -11.84), (-3.74, -11.56), (-3.68, -12.52), (-7.74, -12.58)], (.10, .10, .12, .14))
    v.add(v.plate(P, v.map(lambda x, z: 1.24 - .06 * ss(-4.4, -3.6, x)), r=.10))
    for sg in (1, -1):                           # the line where the plate slides on
        v.cut(v.capsule((-7.9, sg * 1.25, -12.20), (-3.6, sg * 1.25, -12.12), .030))
    v.cut(full(v, np.minimum(.20 - np.hypot(v.X + 5.7, v.Y), -12.44 - v.Z)), r=.03)
    return v.mesh()


def round_at(x, y, z):
    return B.cartridge(CASE, CASE, .405, CASE_L, NOSE, 0.0, CASE, 'round', (x, y, z))


def build():
    out = dict(slide=slide(), reddots=reddots(), extractor=extractor(), loaded=loaded(), sights=sights(), dots=dots(), barrel=barrel(), rod=rod(), spring=spring(), frame=frame(), trigger=trigger(), bar=bar(), takedown=takedown(),
               hammer=hammer(), stop=stop(), button=button(), safety=safety(), gripl=grip(1), gripr=grip(-1))
    out.update(glue=glue(), screws=screws(), oddscrew=oddscrew(), loop=loop(), magazine=magazine(), base=base())
    out['cbrass'], out['clead'] = round_at(BREECH + .02, 0, 0)
    for k, (y, z) in enumerate(ROUNDS, 1):
        out['brass%d' % k], out['lead%d' % k] = round_at(MX(z) - 1.26, y, z)
    return out


N = len(ROUNDS)
MADE = dict(slide=('blued', 58000), reddots=('red_paint', 700), extractor=('blued', 1500), loaded=('red_paint', 260), sights=('blued', 4500), dots=('white_paint', 420), barrel=('blued', 24000), rod=('steel', 1600), spring=('steel', 3600),
            frame=('blued', 58000), trigger=('blued', 4500), bar=('blued', 4000), takedown=('blued', 2600), hammer=('blued', 7000), stop=('blued', 7000), button=('blued', 4000), safety=('blued', 9000),
            gripl=('ebonite', 36000), gripr=('ebonite', 36000), glue=('beech', 1100), screws=('steel', 5000), oddscrew=('steel', 1800), loop=('steel', 900), magazine=('blued', 20000), base=('ebonite', 3500),
            cbrass=('brass', 1100), clead=('copper', 700), **{'brass%d' % k: ('brass', 700) for k in range(1, N + 1)}, **{'lead%d' % k: ('copper', 420) for k in range(1, N + 1)})

# ---- in the game
MOUNTS = dict(muzzle=((MUZZLE + .02, 0, 0), 'body'), top=((-3.4, 0, BLOCK), 'charge'), side=((7.1, 1.38, -1.95), 'body'), under=((7.6, 0, -2.70), 'body'), stock=((-8.62, 0, -11.0), 'body'), magazine=((-5.7, 0, -12.5), 'mag'), charm=((-8.22, 0, -12.45), 'body'))
_I = [1, 0, 0, 0, 1, 0, 0, 0, 1]
_at = lambda k: np.array([MX(ROUNDS[k][1]) - 1.26, *ROUNDS[k]])
SAME = {'%s%d' % (n, k + 1): ['%s1' % n, _I, (_at(k) - _at(0)).tolist()] for n in ('brass', 'lead') for k in range(1, N)}         # one round, one picture


def dim(part, p):
    """How much of the picture a place is worth."""
    r = np.hypot(p[:, 1], p[:, 2])
    if part == 'barrel':
        return np.where((r < .53) & (p[:, 0] < MUZZLE - 1.5) & (p[:, 0] > 1.2), .15, np.where(p[:, 2] < -.72, .4, 1.0))
    if part == 'slide':
        deep = (np.abs(p[:, 1]) < 1.04) & (p[:, 2] < .3) & (p[:, 0] > -7.0) & (p[:, 0] < 11.9)
        return np.where(deep, .5, np.where(p[:, 2] < -.985, .4, 1.0))
    if part == 'frame':
        x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
        well = (y < 1.0) & (np.abs(x - MX(z)) < 1.55) & (z > -11.3)
        let = (y < 1.16) & (y > 1.10) & (z < -1.1) & (z > -11.65) & (x > -8.5) & (x < -2.1)
        top = (y < .84) & (z > -2.32) & (z < -1.04) & (x > -2.2) & (x < 11.5)
        return np.where(let, .08, np.where(well, .22, np.where(top, .4, 1.0)))
    if part in ('gripl', 'gripr'):
        return np.where(np.abs(p[:, 1]) < 1.17, .08, 1.0)
    if part == 'magazine':
        q = (np.abs(p[:, 1]) < .84) & (np.abs(p[:, 0] - MX(p[:, 2])) < 1.35) & (p[:, 2] < -1.4)
        return np.where(q, .15, 1.0)
    if part in ('spring', 'rod'):
        return np.full(len(p), .5)
    return np.ones(len(p))


if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t = time.time()
    json.dump(dict(parts=MADE, pack='plain', sky='gun', same=SAME), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build())
    print('%.0f s' % (time.time() - t))
