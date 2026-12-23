"""Doom 2's super shotgun, forged. The sister of ../shotgun_forged: the same walnut, the same black steel, and none of the manners.

Held to SGN2A0 (54 x 14, its right side), SHT2A0 (the two round shoulders behind the barrels, three lines between them), SHT2B0..H0 (two long barrels, a rib, open mouths).
The same drawing board as ../ssg.py: 1.6 cm a pixel, x = 0 at the trigger, z = 0 between the bores, y to its left.

    python weapon.py [coarse]        parts.npz, weapon.json.   coarse=2: twice as rough, for a look

What is new and why it is there:
  bores      open from the breech to the mouth, chambers with a seat for the rim, and a steel face behind them with two firing pins.
  slits      one over each chamber, on the round shoulders of SHT2A0: red when it is loaded, black when it is not.
  thumb      there is no top lever. The rib runs back through the breech and ends in a ridged thumb piece: it is part of the barrels and goes up with them.
  mouth      cut off with a hacksaw, not quite square, and the saw jumped once.
  strap      the stock was broken across on something's head. Two iron straps and eight screws hold it."""
import json
import math
import os
import sys

import numpy as np
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from forge2.forged.kit import bin as B  # noqa: E402
from forge2.forged.kit.solids import Vol, join, save, spline, turned  # noqa: E402

S = 1.6
X = lambda p: (p - 24.0) * S
Z = lambda q: (1.35 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
ROUGH = 1.0
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
BORE, R = 1.98, 1.9                              # how far each barrel is from the middle, and its radius
FACE, BREECH = 3.22, 3.28                        # the standing face, and the barrels' end
MOUTH = X(54.1)
HX, HZ, KNUCKLE = X(31.1), Z(4.6), 1.25          # what it turns on
SHELL_R, SHELL_L = 1.10, 7.0
CHAMBER = 1.135
tube_r = lambda x: R - .06 * ss(X(30), X(53), x) + .22 * (1 - ss(5.0, 13.5, x))        # the barrels swell over the chambers

STOCK = P((.25, 2.25), (14.0, 2.1), (15.0, 3.2), (18.2, 4.35), (20.6, 3.0), (22.2, 1.3), (24.05, 1.05), (24.05, 4.3), (22.2, 5.0), (20.9, 5.6), (19.5, 7.2), (18.3, 10.7), (15.9, 9.85), (14.6, 9.0), (11.5, 9.0), (8.2, 10.6), (1.6, 13.55), (2.0, 9.5), (1.9, 6.0))
CORNER = (.4, 1.0, 1.2, 1.5, 1.5, .8, .1, .1, .8, 1.5, 2, .8, .8, 1.5, 2.0, 3, .5, 3, 3)
BUTT = P((.1, 2.15), (.95, 2.15), (2.0, 5.6), (2.45, 9.4), (2.1, 13.4), (1.4, 13.7), (1.8, 9.5), (1.5, 6.0))
GUARD = P((21.5, 5.0), (21.75, 6.5), (22.55, 7.65), (24.4, 7.95), (26.2, 7.05), (27.8, 6.0), (28.7, 5.0))
TRIG = P((22.80, 4.7), (22.45, 5.6), (22.42, 6.2), (22.62, 6.75), (22.95, 7.15))
CRACK = [(12.1, 1.5), (11.75, 2.9), (12.5, 3.9), (12.15, 5.0), (13.1, 6.1), (12.8, 7.2), (13.7, 8.1), (13.5, 9.8)]      # where it broke
STRAPS = [((9.7, 4.05), (15.3, 4.75)), ((9.9, 7.25), (15.5, 7.65))]


def rounded(pts, r):
    from forge2.smooth import fillet
    return np.array(fillet(pts, r))


def vol(x, y, z, vox):
    return Vol(x, y, z, vox * ROUGH)


def meet(v, a, b, r=0.0):
    return v.meet(np.broadcast_to(a, v.F.shape), np.broadcast_to(b, v.F.shape), r)


def egg(d, half, drop, reach, vox=0.0):
    """Half the thickness, from how far in from the outline: ../ssg.py's section."""
    t = 1 - np.clip(d / reach, 0, 1)
    h = (half - drop * (1 - np.sqrt(np.clip(1 - t * t, 0, 1)))).astype(np.float32)
    return nd.gaussian_filter(h, .20 / vox) if vox else h                                                    # no ridge down the middle of a narrow place


def skin(v, x, z, side):
    i, k = int(np.argmin(abs(v.x - x))), int(np.argmin(abs(v.z - z)))
    on = np.nonzero(v.F[i, :, k] > 0)[0]
    return float(v.y[on[-1] if side > 0 else on[0]]) if len(on) else side * 1.4


# ================================================================ wood
def stock_half(v):
    long = [p for p in STOCK]
    long = P((-4, 2.35)) + long[1:6] + P((28, 1.05), (28, 4.3)) + long[8:16] + P((-4, 16.0))                 # its ends run on: they are not rounded, they butt on steel
    d = v.side(np.vstack([rounded(long, (0, 1.0, 1.2, 1.5, 1.5, .8, 0, 0, .8, 1.5, 2, .8, .8, 1.5, 2.0, 0, 0)), long[:1]]))
    h = v.map(lambda x, z: 1.4 + .30 * ss(X(13.0), X(3), x))
    return egg(d, h, 1.25, 2.4, v.vox)


def outline_stock():
    q = rounded(STOCK, CORNER)
    return np.vstack([q, q[:1]])


def stock():
    v = vol((X(.0), X(24.2)), (-1.85, 1.85), (Z(13.8), Z(.85)), .036)
    v.add(v.plate(v.side(outline_stock()), stock_half(v), r=.10))
    h = stock_half(v)
    # the break, right round: closed and glued, and never again quite even
    e = v.side(P(*CRACK), width=.055)
    v.cut(np.broadcast_to(np.minimum(e[:, None, :], np.abs(v.Y) - h[:, None, :] + .10), v.F.shape), r=.02)
    for a, b in ((CRACK[2], (11.1, 4.5)), ((11.1, 4.5), (10.6, 4.35)), (CRACK[4], (13.9, 5.95)), ((13.9, 5.95), (14.5, 6.3))):      # splinters that ran off it
        for sg in (1, -1):
            v.cut(v.capsule((X(a[0]), skin(v, X(a[0]), Z(a[1]), sg), Z(a[1])), (X(b[0]), skin(v, X(b[0]), Z(b[1]), sg), Z(b[1])), .026))
    # the straps are let in
    for s in STRAPS:
        e = v.side(P(*s), width=1.36)
        v.cut(np.broadcast_to(np.minimum(e[:, None, :], np.abs(v.Y) - h[:, None, :] + .07), v.F.shape), r=.015)
    # the grip: cut diamonds, worn flat where the palm lies
    G = rounded(P((16.6, 6.1), (19.0, 6.2), (18.1, 9.4), (16.2, 8.6)), .5)
    G = v.side(np.vstack([G, G[:1]]))
    a, b = (v.X * .87 + v.Z * .5), (v.X * .5 - v.Z * .87)
    k = .46
    groove = np.minimum(np.abs((a % k) - k / 2), np.abs((b % k) - k / 2))
    v.cut(np.broadcast_to(np.minimum(np.minimum(.075 - groove, np.abs(v.Y) - h[:, None, :] + .065), G[:, None, :]), v.F.shape))
    e = v.side(np.vstack([rounded(P((16.6, 6.1), (19.0, 6.2), (18.1, 9.4), (16.2, 8.6)), .5)] * 2), width=.07)
    v.cut(np.broadcast_to(np.minimum(e[:, None, :], np.abs(v.Y) - h[:, None, :] + .055), v.F.shape))
    # dents along the comb and the belly: it is put down where it falls
    for x, z, r in ((X(5.2), Z(2.17), .5), (X(9.3), Z(2.12), .34), (X(6.6), Z(11.4), .45), (X(3.5), Z(12.75), .3)):
        v.cut(v.capsule((x, -2, z + (r - .05) * (1 if z > -5 else -1)), (x + .4, 2, z + (r - .05) * (1 if z > -5 else -1)), r), r=.05)
    return v.mesh()


def straps():
    """Two flat irons each side, bent by hammer to the wood."""
    out = []
    for s in STRAPS:
        q = np.array(P(*s))
        v = vol((q[:, 0].min() - .8, q[:, 0].max() + .8), (-1.9, 1.9), (q[:, 1].min() - .8, q[:, 1].max() + .8), .026)
        h, d = stock_half(v), v.side(q, width=np.linspace(1.24, 1.30, 2))
        a = np.minimum(h[:, None, :] + .045 - np.abs(v.Y), np.abs(v.Y) - h[:, None, :] + .16)
        v.add(meet(v, a, d[:, None, :], .04))
        out.append(v.mesh())
    return join(out)


def butt():
    """An iron plate, not a pad. It is the other thing this gun is for."""
    v = vol((X(-.4), X(3.0)), (-1.95, 1.95), (Z(14.1), Z(1.7)), .030)
    q = rounded(BUTT, (.2, .1, 2, 2, .2, .3, 2, 2))
    d = v.side(np.vstack([q, q[:1]]))
    long = P((-6, 2.0), (6, 2.0), (6, 13.75), (-6, 13.75))
    v.add(v.plate(d, egg(v.side(np.vstack([long, long[:1]])), v.map(lambda x, z: 1.78 + 0 * x), 1.0, 1.6), r=.10))
    mid = v.map(lambda x, z: np.interp(-z, [-Z(2.1), -Z(5.8), -Z(9.45), -Z(13.5)], [X(.5), X(1.75), X(2.1), X(1.75)]) - x)      # its back, crossed with file cuts
    face = np.minimum(.055 - d, mid)
    g = np.minimum(np.abs(((v.Z + v.Y) % .42) - .21), np.abs(((v.Z - v.Y) % .42) - .21))
    v.cut(np.broadcast_to(np.minimum(np.minimum(.045 - g, face[:, None, :]), 1.25 - np.abs(v.Y)), v.F.shape))
    for y, qz, r in ((1.55, 12.4, .42), (-.5, 13.55, .5), (-1.7, 4.0, .36), (1.1, 2.0, .3)):                   # beaten in at the corners
        x = float(np.interp(qz, [2, 6, 9.5, 13.6], [X(.05), X(1.45), X(1.75), X(1.35)]))
        v.cut(r - np.sqrt((v.X - np.float32(x - r * .75)) ** 2 + (v.Y - np.float32(y)) ** 2 + (v.Z - np.float32(Z(qz))) ** 2), r=.06)
    return v.mesh()


def forend():
    v = vol((X(31.9), X(51.2)), (-3.2, 3.2), (Z(5.15), Z(1.85)), .034)
    side = rounded(P((32.35, 2.15), (50.9, 2.15), (50.9, 3.95), (49.0, 5.0), (32.35, 5.0)), (.1, .4, .9, .9, .1))
    long = P((20, -4), (50.9, -4), (50.9, 3.95), (49.0, 5.0), (20, 5.0))
    lq = rounded(long, (0, 0, .9, .9, 0))
    h = egg(v.side(np.vstack([lq, lq[:1]])), v.map(lambda x, z: 3.05 + 0 * x), 1.9, 2.4)
    v.add(v.plate(v.side(np.vstack([side, side[:1]])), h, r=.10))
    # the long dark hollow the drawing has along its side: where the fingertips go
    c = np.clip(v.X, X(35.4), X(47.6))
    d = 1 - np.sqrt(((v.X - c) / 1.3) ** 2 + ((v.Z - np.float32(Z(3.45))) / .62) ** 2)
    v.cut(np.broadcast_to(np.minimum(d * .5, np.abs(v.Y) - h[:, None, :] + .17 * np.clip(d * 1.6, 0, 1) ** .6), v.F.shape), r=.06)
    for sg in (1, -1):
        v.cut(v.rodx(sg * BORE, 0, lambda x: tube_r(x) + .02, X(30), X(53)))
        for i in range(9):                          # ridges under the fingers, three rows worn nearly through
            x = X(36.6) + i * 2.0
            v.cut(v.capsule((x, sg * 1.2, Z(5.0) - .02), (x + .5, sg * 2.55, Z(4.35)), .060 + .02 * math.sin(i * 2.1)), r=.02)
    v.cut(meet(v, .54 - np.hypot(v.X - np.float32(X(41.5)), v.Y), Z(4.88) - v.Z))
    # a split at the tip, from being dropped on it
    for a, b in zip([(50.6, 3.3), (49.6, 3.05), (48.7, 3.12), (47.9, 2.86)], [(49.6, 3.05), (48.7, 3.12), (47.9, 2.86), (47.2, 2.9)]):
        v.cut(v.capsule((X(a[0]), skin(v, X(a[0]), Z(a[1]), 1), Z(a[1])), (X(b[0]), skin(v, X(b[0]), Z(b[1]), 1), Z(b[1])), .030))
    return v.mesh()


# ================================================================ what stays: the action
def frame(v, grow=0.0):
    """The block behind the barrels: two round shoulders, a spine between them, narrowing back into the wood."""
    half = v.map(lambda x, z: 1.72 + 1.13 * ss(X(23.55), X(25.0), x)) + grow
    q = rounded(P((23.7, 1.1), (24.1, .85), (26.6, .75), (26.6, 5.1), (23.7, 5.1)), (.3, .3, 0, 0, .5))
    v.add(v.plate(np.vstack([q, q[:1]]), half, r=.30))
    for sg in (1, -1):                              # the shoulders
        e = 1 - np.sqrt(((v.X - np.float32(3.3)) / 2.75) ** 2 + ((v.Y - np.float32(sg * BORE)) / 2.12) ** 2 + (v.Z / 2.12) ** 2)
        v.add(np.broadcast_to(e * 2.0 + grow, v.F.shape).astype(np.float32), r=.22)
    v.add(v.plate(P((23.8, 1.4), (24.15, .32), (24.6, .10), (26.6, .10), (26.6, 1.4)), 1.12 + grow, r=.18), r=.20)      # the spine


def action():
    v = vol((X(21.2), HX + 1.45), (-4.25, 4.25), (HZ - 1.45, 2.35), .034)
    frame(v)
    v.cut(v.box((FACE - .11, 99), (-9, 9), (Z(4.25), 9)))
    # the floor under the barrels, and the round it turns on
    q = rounded(P((21.6, 5.15), (23.2, 4.3), (24.2, 4.0), (24.2, 4.25), (31.1, 4.25), (31.1, 5.18)), (.1, .8, 0, 0, 0, 0))
    bar = v.plate(np.vstack([q, q[:1]]), v.map(lambda x, z: 1.35 + 1.15 * ss(X(22.2), X(24.4), x)), r=.14)
    v.add(np.where(np.broadcast_to(v.X < FACE - .3, v.F.shape), bar, np.minimum(bar, 9)), r=.12)
    v.cut(v.box((FACE - .11, 99), (-9, 9), (Z(4.25), 9)), r=.03)
    v.add(v.rody(HX, HZ, KNUCKLE, -2.5, 2.5, .10), r=.02)
    v.cut(v.box((4.10, 6.36), (-.86, .86), (HZ - 3, Z(4.0)), r=.05), r=.03)                               # the slot the lump drops into, right through
    v.cut(v.box((-9, 9), (-.47, .47), (1.06, 9)), r=.03)                                                  # and the one the thumb piece runs in
    v.cut(v.box((X(22.05), X(23.35)), (-.27, .27), (HZ - 3, Z(4.9)), r=.05), r=.03)                       # the trigger's
    # seats: the discs behind the pins, where SHT2A0 has its two bright points
    for sg in (1, -1):
        a = np.array((1.60, sg * 2.30, 1.10))
        n = np.array((-.62, sg * .22, .75))
        n /= np.linalg.norm(n)
        t = (v.X - np.float32(a[0])) * n[0] + (v.Y - np.float32(a[1])) * n[1] + (v.Z - np.float32(a[2])) * n[2]
        rr = np.sqrt(np.maximum((v.X - np.float32(a[0])) ** 2 + (v.Y - np.float32(a[1])) ** 2 + (v.Z - np.float32(a[2])) ** 2 - t * t, 0))
        DISC.setdefault(sg, None)
        w = v.F > 0                                 # how far out along n the shoulder is
        line = [s for s in np.arange(-.8, 1.2, .01) if _in(v, w, a + n * s)]
        s = max(line) if line else 0.0
        DISC[sg] = (a + n * s, n)
        v.cut(np.minimum(.50 - rr, t - np.float32(s - .10)).astype(np.float32), r=.03)
    return v.mesh()


DISC = {}


def _in(v, w, p):
    i, j, k = (int(round((q - g[0]) / v.vox)) for q, g in zip(p, (v.x, v.y, v.z)))
    return 0 <= i < w.shape[0] and 0 <= j < w.shape[1] and 0 <= k < w.shape[2] and bool(w[i, j, k])


def face():
    """What the shells rest against: bright, with the marks of a thousand of them on it."""
    v = vol((2.9, 3.35), (-4.2, 4.2), (Z(4.3), 2.35), .026)
    frame(v, -.035)
    v.cut(v.box((-9, 3.02), (-9, 9), (-9, 9))), v.cut(v.box((FACE, 9), (-9, 9), (-9, 9)), r=.03)
    v.cut(v.box((-9, 9), (-.49, .49), (1.04, 9)))
    for sg in (1, -1):
        v.cut(meet(v, .56 - np.hypot(v.Y - np.float32(sg * BORE), v.Z), v.X - (FACE - .05)), r=.015)
        for r in (1.18,):                           # the ring the rims have beaten into it
            v.cut(meet(v, .035 - np.abs(np.hypot(v.Y - np.float32(sg * BORE), v.Z) - r), v.X - (FACE - .022)))
    return v.mesh()


def firing():
    """The two pins, each in its bush."""
    out = []
    for sg in (1, -1):
        f = FACE
        out.append(turned([(f - .12, 0), (f - .12, .53), (f - .02, .53), (f, .50), (f, .20), (f - .035, .17), (f - .035, .10), (f + .055, .095), (f + .085, .055), (f + .09, 0)], (0, sg * BORE, 0), n=48))
        for a in (40, 220):                         # two holes for the key that turns the bush out
            y, z = sg * BORE + .35 * math.sin(math.radians(a)), .35 * math.cos(math.radians(a))
            out.append(turned([(f - .04, 0), (f + .004, 0), (f + .004, .045), (f + .006, .06), (f - .04, .06)], (0, y, z), n=14))
    return join(out)


def discs():
    """The screws the pins go in by, from behind: the two bright eyes of SHT2A0."""
    out = []
    for sg, turn in ((1, 25), (-1, -48)):
        p, n = DISC[sg]
        v, f, c = B.screw(.46, 'slot', turn)
        y = -np.array(n)                            # the screw looks to -y
        x = np.cross(y, (0, 0, 1.0))
        x /= np.linalg.norm(x)
        M = np.stack([x, y, np.cross(x, y)], 1)
        out.append(((v @ M.T + p - n * .02).astype(np.float32), f, c))
    return join(out)


def guard():
    v = vol((X(20.9), X(29.3)), (-.9, .9), (Z(8.4), Z(4.9)), .024)
    p = spline(GUARD, 10)
    v.add(v.plate(p, v.map(lambda x, z: .52 + .10 * ss(X(22), X(24.5), x) * (1 - ss(X(25.5), X(28), x))), r=.14, width=.46), r=.05)
    v.add(v.box((X(20.95), X(22.0)), (-.62, .62), (Z(5.42), Z(5.0)), r=.10), r=.12)
    v.add(v.box((X(28.0), X(29.1)), (-.80, .80), (Z(5.40), Z(5.1)), r=.10), r=.12)
    v.cut(v.box((X(22.05), X(23.35)), (-.27, .27), (Z(5.9), Z(4)), r=.05), r=.03)
    return v.mesh()


def trigger():
    v = vol((X(21.7), X(23.7)), (-.5, .5), (Z(7.6), Z(4.4)), .016)
    p = spline(TRIG, 12)
    v.add(v.plate(p, .235, r=.09, width=np.interp(np.linspace(0, 1, len(p)), [0, .35, 1], [.62, .46, .28])))
    for i in range(3):
        y = (i - 1) * .11
        for a, b in zip(p[14:-4:3], p[17:-1:3]):
            v.cut(v.capsule((a[0] + .235, y, a[1]), (b[0] + .205, y, b[1]), .024))
    return v.mesh()


def tang():
    """The strap down the back of the grip from the block, and its screw's seat."""
    v = vol((X(20.6), X(24.4)), (-.8, .8), (Z(3.4), Z(.6)), .024)
    line = spline(P((21.05, 2.52), (21.6, 1.87), (22.3, 1.34), (23.2, 1.09), (24.3, .98)), 12)
    v.add(v.plate(line, .58, r=.06, width=np.interp(np.linspace(0, 1, len(line)), [0, .1, 1], [.05, .16, .20])))
    return v.mesh()


# ================================================================ what swings
def barrel(sg):
    v = vol((BREECH - .1, MOUTH + .25), (sg * BORE - 2.25, sg * BORE + 2.25), (-2.25, 2.25), .036)
    v.add(v.rodx(sg * BORE, 0, tube_r, BREECH, 99, .05))
    y, z = v.Y - np.float32(sg * BORE), v.Z
    end = MOUTH + (.055 if sg > 0 else -.03) + .030 * z - .018 * y * sg                                      # by eye, with a hacksaw
    v.F = meet(v, v.F, (end - v.X).astype(np.float32), .055).astype(np.float32)
    v.cut(np.broadcast_to(.008 - sg * v.Y, v.F.shape))                                                       # over the chambers the two meet
    v.cut(v.rodx(sg * BORE, 0, lambda x: 1.115 + .33 * ss(X(36), X(53.4), x), 0, 99))                       # the bore, opened out toward the mouth
    v.cut(v.rodx(sg * BORE, 0, lambda x: CHAMBER - .02 * ss(9.6, 10.6, x), 0, 10.6))
    v.cut(v.rodx(sg * BORE, 0, 1.27, 0, BREECH + .19), r=.025)                                               # the seat for the rim
    bell = np.hypot(y, z) - (1.445 + .10 * np.clip((v.X - end + .12) / .12, 0, 1))
    v.cut(meet(v, -bell, v.X - (end - .13)))
    # the slit over the chamber, leaning out a little, long enough to see brass and red
    a = math.radians(24) * sg
    u, w = y * math.sin(a) + z * math.cos(a), y * math.cos(a) - z * math.sin(a)
    c = np.clip(v.X, 4.45, 7.35)
    v.cut(np.broadcast_to(np.minimum(.36 + .42 * np.clip(u - 1.30, 0, 1) - np.hypot((v.X - c) * (1 - .55 * np.clip(u - 1.2, 0, 1)), w), u - .5), v.F.shape), r=.05)
    if sg > 0:                                      # and here the saw jumped
        n = np.minimum(.035 - np.abs(v.X - (MOUTH - .55) - .10 * (z - 1.2)), np.hypot(y, z) - 1.72)
        v.cut(np.broadcast_to(np.minimum(n, y + .3), v.F.shape))
    return v.mesh()


def lump():
    """The block under the chambers. The drawing has it green: there was paint on it once."""
    v = vol((BREECH - .1, X(32.1)), (-3.05, 3.05), (HZ - 1.1, .75), .034)
    q = rounded(P((26.05, 1.0), (31.0, 1.0), (31.85, 1.7), (31.85, 4.12), (26.05, 4.12)), (.1, .5, .5, .1, .1))
    v.add(meet(v, v.plate(np.vstack([q, q[:1]]), 2.88, r=.26), v.X - BREECH, .04))
    flat = rounded(P((26.55, 1.5), (31.0, 1.5), (31.4, 2.1), (31.4, 3.72), (26.55, 3.72)), .35)
    flat = v.side(np.vstack([flat, flat[:1]]))
    v.cut(np.broadcast_to(np.minimum(np.abs(v.Y) - 2.82, flat[:, None, :]), v.F.shape), r=.025)
    v.add(meet(v, v.plate(P((26.67, 3.6), (27.9, 3.6), (27.9, 4.95), (27.6, 5.2), (27.0, 5.25), (26.67, 5.0)), .80, r=.08), 9 - v.X))       # the tooth that goes through the floor
    v.cut(v.box((0, 4.72), (-2, 2), (Z(4.98), Z(4.62)), r=.03), r=.03)                                      # its bite
    for sg in (1, -1):
        v.cut(v.rodx(sg * BORE, 0, lambda x: tube_r(x) - .10, 0, 99))
    v.cut(v.rody(HX, HZ, KNUCKLE + .06, -9, 9))
    return v.mesh()


def iron():
    """The steel between block and wood: hollow behind, it rides on the round."""
    v = vol((X(31.0), X(32.6)), (-3.2, 3.2), (Z(5.2), Z(1.7)), .032)
    long = P((20, -4), (60, -4), (60, 5.0), (20, 5.0))
    h = egg(v.side(np.vstack([long, long[:1]])), v.map(lambda x, z: 3.09 + 0 * x), 1.9, 2.4)
    d = np.minimum(np.minimum(v.X - X(31.3), X(32.38) - v.X), np.minimum(v.Z - Z(5.03), Z(2.0) - v.Z))
    v.add(meet(v, h[:, None, :] - np.abs(v.Y), d, .07))
    v.cut(v.rody(HX, HZ, KNUCKLE + .06, -9, 9), r=.03)
    v.cut(v.box((0, X(31.88)), (-9, 9), (Z(4.18), 9)))
    # nothing of it behind the pin: that is the floor's
    v.cut(v.box((0, HX + .25), (-9, 9), (-99, 9)))
    for sg in (1, -1):
        v.cut(v.rodx(sg * BORE, 0, lambda x: tube_r(x) + .01, 0, 99))
    return v.mesh()


def rib():
    """Between the barrels and along the top, with fine lines across so that it does not shine; behind, the thumb piece."""
    v = vol((X(22.7), MOUTH - .1), (-.95, .95), (.55, 2.75), .030)
    v.add(v.box((BREECH + .02, X(53.55)), (-.60, .60), (1.0, 2.06), r=.05))
    v.add(v.box((BREECH + .02, X(53.45)), (-.45, .45), (.6, 1.5)))
    v.cut(v.capsule((X(25.8), 0, 2.06 + 1.62), (X(54), 0, 2.06 + 1.62), 1.68))                               # a hair hollow: the eye runs down it
    v.add(v.box((.9, 4.4), (-.42, .42), (1.12, 1.99), r=.04))                                                # through the breech
    tail = rounded(P((25.95, .10), (24.75, .10), (23.75, -.02), (23.05, -.32), (22.95, .0), (23.5, .36), (24.6, .62), (25.95, .7)), (0, .8, .6, .12, .15, .8, .5, 0))
    v.add(v.plate(np.vstack([tail, tail[:1]]), v.map(lambda x, z: .42 + .34 * (1 - ss(X(23.6), X(24.25), x))), r=.07), r=.03)
    for i in range(6):                              # three lines in the drawing; six under a thumb
        x = X(23.2) + i * .21
        z = float(np.interp(x, [X(23.05), X(23.75), X(24.75)], [Z(-.32), Z(-.05), Z(.10)]))
        v.cut(v.capsule((x, -2, z + .035), (x, 2, z + .035), .062))
    a = np.abs(((v.X - X(27)) % .34) - .17)
    v.cut(np.broadcast_to(np.minimum(np.minimum(np.minimum(.055 - a, v.Z - 1.950), .44 - np.abs(v.Y)), np.minimum(v.X - X(27), X(52.7) - v.X)), v.F.shape))
    for x in TAPS:
        v.cut(meet(v, .235 - np.hypot(v.X - x, v.Y), v.Z - 1.955))
    return v.mesh()


TAPS = (X(28.6), X(29.8), X(31.6), X(32.8))


def bead():
    x = X(53.05)
    return turned([(1.9, 0), (1.9, .26), (2.12, .25), (2.20, .17), (2.26, .17), (2.36, .22), (2.46, .22), (2.55, .16), (2.60, .07), (2.605, 0)], (x, 0, 0), 'z', 40)


def under_rib():
    v = vol((X(50.4), X(53.8)), (-.9, .9), (-1.6, -.6), .030)
    v.add(v.box((X(50.5), X(53.5)), (-.62, .62), (-1.42, -.7), r=.08))
    return v.mesh()


def bands():
    out = []
    for px, w in ((40.0, 1.15), (51.85, 1.25)):
        x0, x1 = X(px), X(px) + w
        v = vol((x0 - .1, x1 + .1), (-4.2, 4.2), (-2.2, 2.35), .028)
        o = np.maximum(R + .14 - np.hypot(np.abs(v.Y) - BORE, v.Z), np.minimum(BORE - np.abs(v.Y), np.minimum(1.80 - v.Z, v.Z + 1.80)))
        v.add(meet(v, o, np.minimum(v.X - x0, x1 - v.X), .06))
        for sg in (1, -1):
            v.cut(v.rodx(sg * BORE, 0, lambda x: tube_r(x) - .02, 0, 99))
        v.cut(v.box((0, 99), (-.64, .64), (1.2, 9)))
        if px > 50:                                 # an ear below, drawn tight with a screw. It takes a light, one day
            v.add(v.box((x0 + .12, x1 - .12), (-.52, .52), (-2.12, -1.3), r=.08), r=.08)
            v.cut(v.box((0, 99), (-.035, .035), (-9, -.9)))
        out.append(v.mesh())
    return join(out)


# ================================================================ small things
def screws():
    """Those that stay."""
    v = vol((X(9.0), X(16.2)), (-1.85, 1.85), (Z(8.6), Z(3.2)), .05)                                        # the wood under the straps, to seat them
    h = stock_half(v)
    out = []
    kinds = [('slot', 15), ('cross', 50), ('slot', -60), ('slot', 80), ('slot', 35), ('slot', -20), ('hex', 10), ('slot', 5)]      # what was in the tin
    n = 0
    for s in STRAPS:
        a, b = np.array(P(*s))
        for t in (.07, .93):
            q = a + (b - a) * t
            y = float(h[int(np.argmin(abs(v.x - q[0]))), int(np.argmin(abs(v.z - q[1])))])
            for sg in (-1, 1):
                k, w = kinds[n % 8]
                n += 1
                out.append(B.at(B.screw(.33, k, w), (q[0], -(y + .055), q[1]), mirror=False) if sg < 0 else B.at(B.at(B.screw(.33, k, w), (q[0], -(y + .055), q[1])), mirror=True))
    out += [B.both(B.screw(.27, 'slot', a), (X(p), -2.86, Z(q)), (0, 0, 0)) for p, q, a in ((25.35, 2.9, 30), (25.35, 4.0, -35))]
    out += [B.both(B.screw(.21, 'pin'), (X(22.75), -1.42, Z(4.72)))]                                        # what the trigger turns on
    out += [B.at(B.screw(.26, 'slot', 0), (X(22.35), 0, Z(1.33) + .16), (-90, 0, 0))]
    for q, x, lean in ((4.3, X(.88), -20), (11.3, X(1.63), 5.4)):                                           # through the butt plate, and as square to it as he could hold the drill
        a = B.at(B.at(B.screw(.42, 'slot', 30 if q < 5 else -12), (0, 0, 0), (0, 0, -90)), (0, 0, 0), (0, lean, 0))
        out.append(B.at(a, (x + .015, 0, Z(q))))
    return join(out)


def pivot():
    """The pin it all turns on, its heads either side."""
    a = turned([(2.3, 0), (2.3, 1.02), (2.62, 1.02), (2.70, .94), (2.70, .60), (2.66, .56), (2.66, 0)], (HX, 0, HZ), 'y', 72)
    v, f, c = a
    s = B.at(B.screw(.50, 'slot', 62), (HX, -2.69, HZ))
    return join([a, B.at(a, (2 * HX, 0, 0), (0, 0, 180)), s, B.at(s, mirror=True)])


def screws_up():
    """Those that go with the barrels."""
    out = [B.at(B.screw(.20, 'slot', a), (x, 0, 1.985), (-90, 0, 0)) for x, a in zip(TAPS, (10, 75, -30, 40))]
    out += [B.both(B.screw(.27, 'slot', a), (X(p), -2.83, Z(q))) for p, q, a in ((27.0, 3.32, 20), (30.95, 3.32, -50))]
    x = X(51.85) + .625
    out += [B.both(B.screw(.30, 'slot', 12), (x, -.55, -1.72))]
    out += [B.both(B.screw(.24, 'slot', 70), (x, -(BORE + R + .15), 0))]
    out += [B.at(B.screw(.48, 'slot', 24), (X(41.5), 0, Z(4.93)), (90, 0, 0))]
    return join(out)


def eye():
    """A ring under the butt for a strap, screwed in and never taken out."""
    x, z = X(6.0), Z(11.55)
    v = vol((x - .8, x + .8), (-.7, .7), (z - 1.35, z + .7), .020)
    v.add(meet(v, .46 - np.hypot(v.X - x, v.Y), np.minimum(v.Z - (z - .22), z + .5 - v.Z), .05))
    v.add(v.capsule((x, 0, z - .1), (x, 0, z - .45), .20), r=.10)
    t = np.hypot(np.hypot(v.X - x, v.Z - (z - .78)) - .38, v.Y)
    v.add(np.broadcast_to(.135 - t, v.F.shape), r=.08)
    return v.mesh()


# ================================================================ what it eats
def round_at(x, y):
    return B.shell(SHELL_R, SHELL_L, 1.6, (x, y, 0))


HELD = (X(26) - 2.0, 1.25)                       # the pair in his fingers, where ../ssg.py has them
SPIN = [[1, 0, 0], [0, math.cos(2.2), -math.sin(2.2)], [0, math.sin(2.2), math.cos(2.2)]]      # the second of a pair is turned, so that they are not twins


def build():
    out = dict(stock=stock(), straps=straps(), butt=butt(), forend=forend(), action=action(), face=face(), firing=firing(), discs=discs(), guard=guard(), trigger=trigger(), tang=tang(), barrell=barrel(1), barrelr=barrel(-1), lump=lump(), iron=iron(),
               rib=rib(), bead=bead(), underrib=under_rib(), bands=bands(), screws=screws(), pivot=pivot(), screwsup=screws_up(), eye=eye())
    out['hbrass1'], out['hred1'] = round_at(HELD[0], HELD[1])
    T = np.array(SPIN)
    for n in ('brass', 'red'):
        v, f, c = out['h%s1' % n]
        o = v - np.array((0, HELD[1], 0))
        out['h%s2' % n] = ((o @ T.T + (0, -HELD[1], 0)).astype(np.float32), f, c)
        for k, y in ((1, BORE), (2, -BORE)):
            out['m%s%d' % (n, k)] = (((o if k == 1 else o @ T.T) + (BREECH + .03 - HELD[0], y, 0)).astype(np.float32), f, c)
    return out


MADE = dict(stock=('walnut', 44000), straps=('steel', 9000), butt=('blued', 14000), forend=('walnut', 26000), action=('blued', 34000), face=('ground', 7000), firing=('steel', 1400), discs=('steel', 3000), guard=('blued', 7000), trigger=('steel', 3000),
            tang=('blued', 2500), barrell=('blued', 32000), barrelr=('blued', 32000), lump=('blued', 13000), iron=('blued', 6000), rib=('blued', 22000), bead=('brass', 900), underrib=('blued', 500), bands=('blued', 14000), screws=('steel', 14000), pivot=('steel', 3400),
            screwsup=('steel', 11000), eye=('steel', 3000), hbrass1=('brass', 1600), hred1=('red_hull', 3400), hbrass2=('brass', 1600), hred2=('red_hull', 3400), mbrass1=('brass', 1600), mred1=('red_hull', 3400), mbrass2=('brass', 1600), mred2=('red_hull', 3400))

# ---- in the game
_x = X(51.85) + .625
MOUNTS = dict(muzzle=((MOUTH + .02, 0, 0), 'charge'), top=((X(30.7), 0, 2.0), 'charge'), side=((_x, BORE + R + .16, 0), 'charge'), under=((_x, 0, -2.13), 'charge'), stock=((X(1.62), 0, Z(8.0)), 'body'), charm=((X(6.0), 0, Z(11.55) - 1.1), 'body'))
_I = np.eye(3)


def _same(to_x, y, turn):
    """hbrass1 or hred1, somewhere else: turned about its own axis, then moved."""
    M = np.array(SPIN) if turn else _I
    return M.ravel().tolist(), (np.array((to_x, y, 0.0)) - M @ np.array((0, HELD[1], 0.0))).tolist()


SAME = {}
for _n in ('brass', 'red'):
    SAME['h%s2' % _n] = ['h%s1' % _n, *_same(0, -HELD[1], True)]
    SAME['m%s1' % _n] = ['h%s1' % _n, *_same(BREECH + .03 - HELD[0], BORE, False)]
    SAME['m%s2' % _n] = ['h%s1' % _n, *_same(BREECH + .03 - HELD[0], -BORE, True)]


def dim(part, p):
    """How much of the picture a place is worth."""
    if part in ('barrell', 'barrelr'):
        r = np.hypot(np.abs(p[:, 1]) - BORE, p[:, 2])
        x = p[:, 0]
        deep = np.where((x > 11) & (x < MOUTH - 7), .14, .55)
        hid = np.where((np.abs(p[:, 1]) < .62) & (np.abs(p[:, 2]) < 1.5) & (x > BREECH + .4) & (x < MOUTH - 1), .15, 1.0)
        wood = np.where((p[:, 2] < -1.3) & (x > X(32.5)) & (x < X(50.7)), .15, 1.0)
        return np.where((r < 1.5) & (x < MOUTH - .3) & (x > BREECH + .3), deep, np.minimum(hid, wood))
    if part == 'forend':
        r = np.hypot(np.abs(p[:, 1]) - BORE, p[:, 2])
        return np.where((r < 1.97) | ((np.abs(p[:, 1]) < 1.9) & (p[:, 2] > -1.6)), .15, 1.0)
    if part == 'lump':
        r = np.hypot(np.abs(p[:, 1]) - BORE, p[:, 2])
        return np.where((r < 2.1) & (p[:, 0] > BREECH + .2) & (np.abs(p[:, 1]) < 2.75), .15, 1.0)
    if part == 'iron':
        return np.where(np.abs(np.hypot(p[:, 0] - HX, p[:, 2] - HZ) - KNUCKLE - .06) < .05, .6, 1.0)
    if part == 'action':
        return np.where((p[:, 0] < X(23.9)) & (np.abs(p[:, 1]) < 1.3) & (p[:, 2] > Z(4.2)) & (p[:, 2] < Z(1.2)), .25, 1.0)
    if part == 'stock':
        return np.where(p[:, 0] > X(23.95), .2, 1.0)
    if part == 'rib':
        return np.where((p[:, 2] < 1.85) & (p[:, 0] > BREECH + .3), .2, 1.0)
    if part == 'bands':
        r = np.hypot(np.abs(p[:, 1]) - BORE, p[:, 2])
        return np.where((r < 1.93) | ((p[:, 0] < X(45)) & (p[:, 2] < -1.3)), .15, 1.0)
    return np.ones(len(p))


def opened(v, deg=44.0):
    """A place on the barrels when it is broken open (kit/gun.zs Swung)."""
    d = np.asarray(v, float) - (HX, 0, HZ)
    s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
    return np.stack([HX + d[..., 0] * c + d[..., 2] * s, d[..., 1], HZ + d[..., 2] * c - d[..., 0] * s], -1)


UP = ('barrell', 'barrelr', 'lump', 'iron', 'rib', 'bead', 'underrib', 'bands', 'screwsup', 'forend')
LOADED = ('mbrass1', 'mred1', 'mbrass2', 'mred2')

if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t = time.time()
    json.dump(dict(parts=MADE, pack='plain', sky='gun', same=SAME), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build())
    print('%.0f s' % (time.time() - t))
