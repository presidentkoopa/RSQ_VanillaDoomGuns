"""Doom's chainsaw, forged. Somebody sent a crate of these to Mars by mistake, and it is the best mistake anybody up there ever made.

Traced from CSAWA0 (62 x 24, its right side) and held to SAWGA0..D0: a fat orange casing with a yellow edge, a black finned engine, a square grey muffler, the black hoop, a long
dark bar with a bright toothed chain, a red trigger, a bright strap across the top. The same drawing board as ../chainsaw.py: 1.3 cm a pixel, x = 0 at the trigger,
z = 0 along the middle of the bar, y to its left.

    python weapon.py [coarse] [all]     parts.npz, weapon.json.   coarse=2.5: rough, for a look.   all: the whole chain stands in weapon.json's parts, for pictures

What is new and why it is there:
  the bar    goes on into the engine now, through a slot, with the chain round it: nothing to see through between the two.
  the chain  sixty-one links, left cutter, right cutter: a hooked edge, a gauge before it, two straps, a driver, rivets.
  the cord   a T handle with the knot in its back, and a laid rope behind it, as long as the yank.
  the fins   stand off a core: there is air between them. One took a knock.
  the splint the hoop broke in its front leg. A length of split pipe and two hose clamps hold it, and have for years."""
import json
import math
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from forge2.forged.kit import bin as B  # noqa: E402
from forge2.forged.kit.solids import Vol, join, save, spline, turned  # noqa: E402

S = 1.3
X = lambda p: (p - 9.6) * S
Z = lambda q: (16.4 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
ROUGH = 1.0
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
HW = 4.0                                            # half the casing
R, X1, X2 = 4.15 * S, X(25), X(57.4)                # the way the chain runs: ../chainsaw.py's, to the hair
_nose = [(X2 + R * math.cos(a), R * math.sin(a)) for a in np.radians(np.linspace(90, -90, 25))]
_back = [(X1 + R * math.cos(a), R * math.sin(a)) for a in np.radians(np.linspace(-90, -270, 17))]
LOOP = [(X1, R)] + _nose + _back[:-1]
PITCH = 1.95
CORD = (X(.3) - 1.15, Z(16.6))                      # the middle of the T
NUTS = [(X(18.95), Z(17.9), 1.2), (X(18.95), Z(15.4), .8)]


def rounded(P_, r, n=6):
    """An outline with its corners rounded: r a number, or one a corner."""
    P_ = [np.array(p, float) for p in P_]
    r = [r] * len(P_) if np.isscalar(r) else list(r)
    out = []
    for i, p in enumerate(P_):
        a, b = P_[i - 1] - p, P_[(i + 1) % len(P_)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        k = min(r[i], la * .48, lb * .48)
        s, e = p + a / la * k, p + b / lb * k
        for t in np.linspace(0, 1, n):
            out.append(tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e))
    return out


CASING = rounded(P((.4, 13.0), (2.6, 12.1), (12.9, 12.6), (12.9, 19.6), (14.9, 21.4), (14.0, 22.6), (5.6, 22.6), (2.6, 21.6), (.3, 18.8)), (1.0, 1.2, .3, .6, .6, .6, 1.4, 1.4, 1.4))
GRILLE = rounded(P((5.2, 14.3), (10.7, 14.3), (10.7, 18.9), (5.2, 18.9)), .7)
CRANK = rounded(P((11.9, 11.2), (21.4, 11.2), (22.3, 12), (22.3, 22.4), (19.6, 23.7), (15.9, 23.7), (13, 20.8), (12.8, 12)), (.3, .3, .5, .6, .6, .5, .5, .3))
ENGINE = rounded(P((11.2, 11.5), (11.3, 10.6), (13.2, 4.4), (20.2, 4.2), (21.2, 10.8), (21.4, 11.5)), (.2, .4, .7, .7, .3, .2))
CLUTCH = rounded(P((18.9, 12.2), (22.2, 12.2), (22.2, 22.0), (19.0, 22.0), (17.2, 19.4), (17.2, 16.2), (18.4, 14.6)), (.5, .3, .3, .6, .6, .6, .5))
MUFFLER = rounded(P((20.2, 6.6), (23.4, 7.2), (26.8, 8.1), (26.8, 11.4), (21, 11.9), (20.2, 11.4)), (.5, .8, .6, .5, .4, .3))
HANDLE = rounded(P((1.0, 13.2), (1.3, 9.9), (3.2, 7.2), (6.2, 5.3), (13.6, 3.6), (13.8, 6.9), (10.4, 7.6), (7.2, 8.6), (5.2, 10.4), (5.0, 13.2)), (.2, 1.6, 2.2, 2.4, .5, .4, 1.5, 1.6, 1.2, .2), 8)
HOOP = rounded(P((13.4, 4.6), (19.6, 2.2), (24, .8), (29.6, .8), (32.6, 3.2), (32.6, 11.2)), (0, 4, 4, 4, 4, 0), 9)
TRIG = rounded(P((9.4, 7.2), (9.0, 8.5), (9.7, 9.9)), 1.0, 14)


def vol(x, y, z, vox):
    return Vol(x, y, z, vox * ROUGH)


full = lambda v, a: np.broadcast_to(a, v.F.shape)


def within(v, d2, *more):
    """A side view's map (and more limits) as a solid."""
    a = d2[:, None, :]
    for m in more:
        a = np.minimum(a, m)
    return full(v, a)


def bent(v, path, r, half=.12):
    """A round bar along a line in the middle plane. r: a number, or a function of how far along it is."""
    d = half - v.side(path, width=2 * half)
    rr = np.float32(r) if np.isscalar(r) else r[:, None, :]
    return full(v, rr - np.hypot(np.maximum(d, 0)[:, None, :], v.Y))


def far_along(v, path):
    """How far along a line the nearest of its points is, for each place of the side view."""
    p = np.array(path, float)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.linspace(0, l[-1], 3000)
    q = np.c_[np.interp(s, l, p[:, 0]), np.interp(s, l, p[:, 1])]
    g = np.stack(np.meshgrid(v.x, v.z, indexing='ij'), -1).reshape(-1, 2)
    return s[cKDTree(q).query(g)[1]].reshape(len(v.x), len(v.z)).astype(np.float32)


def ball(v, c, r):
    return full(v, np.float32(r) - np.sqrt((v.X - np.float32(c[0])) ** 2 + (v.Y - np.float32(c[1])) ** 2 + (v.Z - np.float32(c[2])) ** 2))


def upright(v, x, y, r, z0, z1, e=0.0):
    """A round bar along z."""
    return v.meet(full(v, np.float32(r) - np.hypot(v.X - np.float32(x), v.Y - np.float32(y))), np.minimum(v.Z - z0, z1 - v.Z), e)


def tunnel(v, top=1.35):
    """Where the bar and its chain go: cut out of whatever is round them."""
    d = v.map(lambda x, z: np.where(x < X1, R + top - np.hypot(X1 - x, z), R + top - np.abs(z)))
    v.cut(within(v, d, .74 - np.abs(v.Y)), r=.06)


# ================================================================ the orange casing
def shell(v, more=0.0):
    return v.plate(CASING, HW, r=1.3) + np.float32(more)


def casing():
    v = vol((X(.3) - .35, X(14.9) + .25), (-HW - .3, HW + .3), (Z(22.6) - .3, Z(12.1) + .55), .046)
    v.add(shell(v))
    for y in (1.9, -1.9):                           # the necks the two caps screw on to
        v.add(upright(v, X(9.0), y, 1.32 if y > 0 else 1.08, Z(13.4), Z(12.5) + .22, .08), r=.12)
    g = v.side(GRILLE)
    lip = np.minimum(g + .20, .16 - g)              # a raised lip round the grille
    v.add(within(v, lip, HW + .13 - np.abs(v.Y), np.abs(v.Y) - (HW - .5)), r=.10)
    v.cut(within(v, g - .16, np.abs(v.Y) - (HW - .20)), r=.05)
    for i in range(6):                              # six slots, right through to the filter
        x = X(6.35 + i * .72)
        d = v.side([(x + .10, Z(17.95)), (x - .10, Z(15.25))], width=.50)
        v.cut(within(v, d, np.abs(v.Y) - (HW - 1.25)), r=.05)
    v.cut(within(v, g - .34, np.abs(v.Y) - (HW - 1.25), (HW - .52) - np.abs(v.Y)))                          # and room behind them
    out = v.side(CASING)                            # two halves, screwed together: the joint runs all the way round
    v.cut(within(v, .11 - np.abs(out), .055 - np.abs(v.Y - .02)), r=.03)
    for p, q in SCREWS:
        for y in (1, -1):
            v.cut(v.rody(X(p), Z(q), .50, min(y * (HW - .30), y * 9), max(y * (HW - .30), y * 9)), r=.05)
    # what the fuel stands in: a pressed line above it, and two feet it is put down on
    ln = v.side([(X(3.2), Z(20.15)), (X(11.7), Z(20.15))], width=.20)
    v.cut(within(v, ln, np.abs(v.Y) - (HW - .09)), r=.05)
    for x in (X(6.4), X(12.8)):
        for y in (1, -1):
            v.add(v.box((x - .8, x + .8), (y * 2.2 - .5, y * 2.2 + .5), (Z(22.6) - .20, Z(22.2)), r=.16), r=.10)
    # behind: the hole the starter's cover sits in
    v.cut(v.rodx(0, CORD[1], 2.76, -30, X(.3) + .42), r=.05)
    v.cut(v.rodx(0, CORD[1], .55, -30, X(.3) + 3))
    # it has been dropped, twice
    for c, r in (((X(1.0), -HW - 2.65, Z(20.9)), 3.45), ((X(13.4), HW + 3.3, Z(22.0)), 3.75), ((X(3.6), HW + 5.6, Z(17.1)), 5.72), ((X(10.6), -HW - 4.5, Z(20.0)), 4.58)):
        v.cut(ball(v, c, r), r=.10)
    return v.mesh()


SCREWS = [(2.6, 14.4), (2.4, 19.2), (11.3, 20.9), (7.6, 21.5)]


def trim():
    """The yellow edge of his drawing: a band let into the orange, a hair proud of it."""
    v = vol((X(4.2), X(13.3)), (-HW - .2, HW + .2), (Z(20.4), Z(12.1)), .042)
    d = v.side(rounded(P((4.6, 12.75), (12.95, 12.75), (12.95, 19.9), (12.05, 19.4), (12.05, 13.75), (4.6, 13.75)), (.3, .3, .2, .3, .3, .3)))
    v.add(v.meet(v.meet(shell(v, .055), full(v, d[:, None, :]), .05), full(v, np.abs(v.Y) - (HW - .95))))
    v.cut(within(v, v.side(P((13.4, 12.25), (11.6, 14.25)), width=.09)))                                        # two strips, mitred at the corner
    return v.mesh()


def filter_():
    """The felt behind the grille: green once."""
    v = vol((X(5.0), X(10.9)), (-HW + .4, HW - .4), (Z(19.1), Z(14.1)), .05)
    g = v.side(GRILLE)
    w = .07 * np.sin(v.X * 5.2) * np.sin(v.Z * 4.3 + 1)
    v.add(within(v, g - .30, (HW - .92) + w - np.abs(v.Y), np.abs(v.Y) - (HW - 1.22)))
    return v.mesh()


def starter():
    """The round cover behind, ten slots in it, and the eye the cord runs through."""
    x = X(.3)
    v = vol((x - .85, x + .75), (-3.0, 3.0), (CORD[1] - 3.0, CORD[1] + 3.0), .036)
    r = np.hypot(v.Y, v.Z - np.float32(CORD[1]))
    t = np.arctan2(v.Y, v.Z - np.float32(CORD[1]))
    v.add(v.rodx(0, CORD[1], 2.70, x - .32, x + .6, .10))
    v.add(v.rodx(0, CORD[1], 2.25, x - .56, x + .5, .14), r=.12)
    k = 2 * math.pi / 10
    a = np.abs((t + k / 2) % k - k / 2) * r
    v.cut(full(v, np.minimum(np.minimum(.17 - a, np.minimum(r - 1.28, 2.05 - r)), x + .25 - v.X)), r=.05)
    v.cut(v.rodx(0, CORD[1], 1.02, x - 3, x - .36), r=.06)
    v.cut(v.rodx(0, CORD[1], .36, x - 3, x + 3), r=.04)
    for i in range(3):                              # held by three screws' lugs
        q = math.radians(120 * i + 18)
        v.cut(v.rodx(2.47 * math.sin(q), CORD[1] + 2.47 * math.cos(q), .17, x - 3, x - .22))
    return v.mesh()


def eye():
    """A brass eye, worn oval by the cord."""
    x = X(.3)
    p = [(x - .30, .27), (x - .40, .30), (x - .47, .40), (x - .44, .52), (x - .34, .56), (x - .30, .50), (x + .6, .42), (x + .6, .27), (x - .30, .27)]
    return turned(p, (0, 0, CORD[1]), n=48)


def pull():
    """The T: fat in the middle of each arm, a boss on its front, its back hollowed where the knot sits."""
    x, z = CORD
    v = vol((x - .85, x + 1.25), (-2.45, 2.45), (z - .85, z + .85), .022)
    y = v.y[None, :, None]
    r = .52 + .11 * np.sin(np.clip((np.abs(y) - .25) / 1.9, 0, 1) * math.pi) - .10 * ss(1.75, 2.35, np.abs(y))
    bow = .16 * (y / 2.3) ** 2                        # its arms come back to the fingers
    d = r - np.hypot((v.X - x + bow - .04) * .98, (v.Z - z) * 1.0)
    v.add(v.meet(full(v, d), full(v, 2.3 - np.abs(v.Y)), .30))
    v.add(v.rodx(0, z, lambda q: .56 - .20 * ss(x + .3, x + 1.0, q), x, x + 1.0, .06), r=.22)
    for sg in (1, -1):
        for i in range(6):                          # finger ribs on the front of each arm
            yy = sg * (.72 + i * .22)
            v.cut(full(v, np.minimum(.05 - np.abs(v.Y - yy), np.minimum(v.X - (x + .06), .055 + np.hypot(v.X - x + bow - .04, v.Z - z) - r))), r=.03)
    v.cut(v.rodx(0, z, .36, x - 3, x - .16), r=.07)   # the hollow for the knot
    v.cut(v.rodx(0, z, .20, x - 3, x + 3), r=.03)
    return v.mesh()


def cord():
    """Three strands laid together, oil in them; a knot in the back of the T; and enough of it to pull out."""
    x, z = CORD
    x0, x1, r, turns = x - .28, X(18.35), .092, 26
    t = np.linspace(0, 1, 26 * (12 if ROUGH < 1.5 else 8))
    out = []
    for k in range(3):
        a = 2 * math.pi * (turns * t + k / 3)
        out.append(B.tube(np.c_[x0 + (x1 - x0) * t, .098 * np.sin(a), z + .098 * np.cos(a)], r, 8))
    s = np.linspace(0, 2 * math.pi, 70, endpoint=False)      # an overhand knot, pulled tight
    kn = np.c_[-.09 * np.sin(3 * s), .115 * (np.sin(s) + 1.35 * np.sin(2 * s)) * .72, .115 * (np.cos(s) - 1.35 * np.cos(2 * s)) * .72]
    out.append(B.tube(kn + (x - .33, 0, z), .098, 10, close=True))
    u = np.linspace(0, 1, 10)
    out.append(B.tube(np.c_[x - .42 - .14 * u, .05 + .13 * u, z - .06 - .12 * u ** 2], np.linspace(.10, .125, 10), 10))      # its end, melted so that it does not fray
    return join(out)


# ================================================================ the engine
def crank():
    v = vol((X(11.9) - .2, X(22.3) + .25), (-HW - .05, HW + .05), (Z(23.7) - .35, Z(11.2) + .25), .044)
    h = HW - .55
    v.add(v.plate(CRANK, h, r=.45))
    out = v.side(CRANK)
    v.add(within(v, np.minimum(out + .07, 9), .16 - np.abs(v.Y)), r=.12)                                    # the flange where its halves meet
    v.cut(within(v, .10 - np.abs(out + .06), .028 - np.abs(v.Y)))
    pan = v.side(rounded(P((13.5, 12.4), (17.0, 12.4), (17.0, 20.6), (13.5, 20.6)), .5))
    v.add(within(v, pan, h + .16 - np.abs(v.Y)), r=.10)                                                     # the flat the plate is riveted to
    for p, q in ((17.75, 22.55), (21.4, 22.3), (14.75, 21.75)):                                             # bolt bosses along the bottom
        for y in (1, -1):
            v.add(v.rody(X(p), Z(q), .62, min(0, y * (h + .14)), max(0, y * (h + .14)), .08), r=.14)
    for i in range(5):                              # cast ribs under it
        x = X(16.2 + i * .82)
        v.add(v.box((x - .11, x + .11), (-2.7, 2.7), (Z(23.7) - .17, Z(22.6)), r=.07), r=.08)
    v.cut(upright(v, X(17.85), 0, .56, -30, Z(23.7) + .1), r=.05)                                            # the tapped hole underneath, and its flat
    tunnel(v)
    # sawdust and worse goes out here
    for y in (1, -1):
        v.cut(v.box((X(20.8), X(23)), (min(y * .5, y * 2.3), max(y * .5, y * 2.3)), (Z(22.1), Z(20.6)), r=.3), r=.10)
    v.cut(ball(v, (X(16.4), -h - 1.55, Z(24.2)), 2.0), r=.08)                                                # set down on a stone
    return v.mesh()


FINS, F0, F1 = 7, Z(11.35), Z(5.45)


def engine():
    """A cylinder in its fins. The core is a hand's width narrower than they are: you look between them."""
    v = vol((X(11.2) - .2, X(21.4) + .2), (-HW - .05, HW + .05), (Z(11.5) - .1, Z(4.2) + .35), .040)
    h = HW - .15
    v.add(v.plate(ENGINE, h, r=.28))
    d = v.side(ENGINE)
    core = v.meet(full(v, 2.35 - np.abs(v.Y)), full(v, (d - .95)[:, None, :]), .8)
    step = (F1 - F0) / FINS
    for i in range(FINS):
        z = F0 + step * (i + .5)
        gap = np.minimum(v.Z - (z - step * .335), (z + step * .335) - v.Z)
        gap = gap - .045 * ss(h - .2, 2.4, np.abs(v.Y))                  # each fin is thicker at its root
        v.cut(v.meet(full(v, gap), -core, 0), r=.05)
    # four long studs hold the head down
    for x in (X(13.9), X(19.3)):
        for y in (1, -1):
            v.add(upright(v, x, y * 2.95, .26, F0 - .3, F1 + .3))
    # louvres in its lid
    for i in range(4):
        x = X(15.6 + i * 1.05)
        v.cut(v.box((x - .16, x + .16), (.35, 1.75), (Z(4.75), 30), r=.10), r=.05)
    v.cut(ball(v, (X(21.0), -HW - .55, F0 + step * 4.0), 1.25), r=.05)                                       # one took a knock, and lost its corner
    v.cut(ball(v, (X(12.2), HW + .75, F0 + step * 2.0), 1.15), r=.05)
    return v.mesh()


def clutch_solid(v, more=0.0):
    out = v.side(CLUTCH)
    return np.maximum(v.plate(out, .7, r=.35, y=HW - .6), v.plate(out, .7, r=.35, y=-HW + .6)) + np.float32(more)


def clutch():
    v = vol((X(17.2) - .15, X(22.2) + .15), (-HW - .45, HW + .45), (Z(22.0) - .15, Z(12.2) + .15), .040)
    v.add(clutch_solid(v))
    for x, z, r in NUTS:
        for y in (1, -1):
            v.add(v.rody(x, z, r + .28, min(y * 3, y * (HW + .17)), max(y * 3, y * (HW + .17)), .06), r=.14)
    for i in range(4):                              # pressed ribs, low down
        d = v.side([(X(18.2 + i * .42), Z(19.6 + i * .55)), (X(19.55), Z(19.6 + i * .55))], width=.16)
        v.cut(within(v, d, np.abs(v.Y) - (HW + .035)), r=.03)
    v.cut(within(v, v.side([(X(23), Z(20.1)), (X(21.6), Z(20.1))], width=1.5), np.abs(v.Y) - 2, 3.7 - np.abs(v.Y)), r=.08)      # chips leave here
    v.cut(ball(v, (X(22.6), -HW - .85, Z(12.0)), 1.25), r=.06)
    v.cut(v.box((X(16), X(23)), (-2.76, 2.76), (-30, 30)))
    return v.mesh()


def stripe():
    v = vol((X(19.7), X(21.3)), (-HW - .3, HW + .3), (Z(22.0), Z(12.2)), .040)
    d = v.side(rounded(P((19.9, 12.35), (21.1, 12.35), (21.1, 21.85), (19.9, 21.85)), .2))
    v.add(v.meet(v.meet(clutch_solid(v, .05), full(v, d[:, None, :]), .05), full(v, np.abs(v.Y) - 3.55)))
    return v.mesh()


def nut(r, y0=0.0, stud=.42, tall=.62):
    """A hex nut on its washer with the stud coming through: it looks to -y from y=0."""
    v = vol((-r * 1.12, r * 1.12), (-1.25, .15), (-r * 1.12, r * 1.12), .020)
    v.add(v.rody(0, 0, r, -.17, .1, .05))
    a = np.full(np.broadcast_shapes(v.X.shape, v.Z.shape), -9, np.float32)
    for k in range(3):
        t = math.pi * k / 3 + .2
        a = np.maximum(a, np.abs(v.X * math.cos(t) + v.Z * math.sin(t)))
    hexa = v.meet(full(v, r * .70 - a), full(v, np.minimum(v.Y + .17 + tall, -.1 - v.Y)), .02)
    cone = r * .80 - np.hypot(v.X, v.Z) + (v.Y + .17 + tall) * .9                                            # its corners are turned off
    v.add(np.minimum(hexa, full(v, cone)))
    ph = np.arctan2(v.Z, v.X) / (2 * math.pi)
    th = np.abs(((v.Y / .11 + ph) % 1) - .5) * .11
    v.add(v.meet(full(v, r * stud - .05 + th * .9 - np.hypot(v.X, v.Z)), full(v, np.minimum(v.Y + 1.12, -v.Y)), .06))
    return v.mesh()


def nuts():
    out = []
    for x, z, r in NUTS:
        a = B.at(nut(r), (x, -(HW + .16), z))
        out += [a, B.at(nut(r), (x, HW + .16, z), (0, 0, 180))]
    return join(out)


def muffler():
    v = vol((X(20.2) - .2, X(26.8) + .3), (-3.5, 3.5), (Z(11.9) - .15, Z(6.6) + .25), .038)
    v.add(v.plate(MUFFLER, 3.0, r=.50))
    out = v.side(MUFFLER)
    for i in range(4):                              # pressed ribs round it
        x = X(21.45 + i * 1.30)
        rib = np.minimum(out + .13, (.27 - np.abs(v.map(lambda a, z: a - x))))
        v.add(v.meet(within(v, rib), full(v, 3.17 - np.abs(v.Y)), .20), r=.16)
    v.add(within(v, np.minimum(out + .15, 9), .13 - np.abs(v.Z - Z(9.75)), 3.18 - np.abs(v.Y)), r=.05)      # the seam its two halves are rolled together at
    v.cut(v.box((X(22.0), X(26.45)), (-2.45, 2.45), (Z(11.0) - .15, Z(8.55)), r=.3))                         # it is hollow
    for i in range(4):                              # and breathes out of its face
        y = -1.85 + i * 1.233
        v.cut(v.box((X(26), X(28)), (y - .36, y + .36), (Z(11.0), Z(8.95)), r=.16), r=.05)
    tunnel(v, 1.18)
    v.cut(ball(v, (X(24.3), -3.0 - 2.55, Z(8.2)), 2.86), r=.12)                                              # dented
    return v.mesh()


def gauze():
    """The spark screen behind the slots, half burnt through."""
    x, out = X(26.36), []
    z0, z1 = Z(11.05), Z(8.85)
    for i in range(20):
        y = -2.3 + 4.6 * i / 19
        t = np.linspace(z0, z1, 24)
        out.append(B.tube(np.c_[x + .025 * np.sin(np.arange(24) * math.pi / 1.0 + i * math.pi + 1.57), y + 0 * t, t], .032, 5))
    for i in range(12):
        z = z0 + (z1 - z0) * i / 11
        t = np.linspace(-2.35, 2.35, 40)
        out.append(B.tube(np.c_[x - .025 * np.sin(np.arange(40) * math.pi + i * math.pi + 1.57), t, z + 0 * t], .032, 5))
    return join(out)


def dogs():
    """Steel teeth that hold the work while the chain eats it."""
    v = vol((X(22.3) - .15, X(24.05) + .15), (-3.0, 3.0), (Z(21.0), Z(13.5)), .032)
    line = []
    for q in (14.9, 17.1, 19.4):
        line += [(22.95, q - 1.12), (23.45, q - .62), (24.05, q - .28), (23.55, q + .22), (22.95, q + .72)]
    d = v.side(P((22.2, 13.75), *line, (22.2, 20.3)))
    for y in (1.42, -1.42):
        v.add(v.plate(d, .17, r=.05, y=y))
        a, b = sorted((y - math.copysign(.17, y), math.copysign(2.85, y)))
        v.add(v.box((X(22.3) - .02, X(22.3) + .27), (a, b), (Z(20.3), Z(13.75)), r=.07), r=.12)
    return v.mesh()


# ================================================================ bar and chain
def bar():
    v = vol((X(20.9), X2 + R), (-.36, .36), (-R, R), .031)
    r = R - .415
    d = v.map(lambda x, z: np.where(x > X2, r - np.hypot(x - X2, z), r - np.abs(z)) + .025 * np.sin(x * .9) * np.sin(x * .37 + 1) * (np.abs(z) > 2))      # its rails are worn, not quite straight
    d = np.minimum(d, v.map(lambda x, z: x - X(21.0)))
    v.add(v.plate(np.asarray(d, np.float32), .26, r=.05))
    v.cut(within(v, .95 - d, .095 - np.abs(v.Y)))                                                          # the groove the drivers run in
    slot = v.side(rounded(P((26, 15.3), (44, 15.3), (44, 17.5), (26, 17.5)), 1.1))
    v.cut(within(v, slot, np.abs(v.Y) - .195), r=.03)
    n = v.map(lambda x, z: np.abs(np.hypot(x - (X2 + 3.6), z) - 7.1))                                       # the nose is a piece of its own, let in
    v.cut(within(v, np.asarray(.032 - n, np.float32), np.abs(v.Y) - .21))
    hub = np.hypot(v.X - NOSE, v.Z)
    v.cut(full(v, np.minimum(np.abs(v.Y) - .20, np.minimum(1.72 - hub, hub - 1.50))), r=.03)
    v.cut(full(v, .17 - np.hypot(v.X - (NOSE - 2.45), v.Z)), r=.03)                                         # where grease goes in
    for x, z in ((36.3, 1), (44.9, 1), (52.1, -1), (57.7, 1), (40.2, -1), (31.0, -1)):                        # nicks: nails, mostly
        v.cut(v.capsule((x, -.5, z * (r + .02)), (x + .25, .5, z * (r + .03)), .085), r=.03)
    for q in (46.5, 50, 53.5):
        v.cut(v.rody(X(q), 0, .42, -1, 1), r=.04)                                                             # three holes to make it lighter, right through
    return v.mesh()


NOSE = X2 + 1.6


def rivets():
    out = []
    for i in range(6):
        a = math.radians(60 * i + 8)
        out.append(B.both(B.screw(.24, 'rivet'), (NOSE + 1.0 * math.cos(a), -.25, 1.0 * math.sin(a))))
    out.append(B.both(B.screw(.40, 'pin'), (NOSE, -.24, 0)))
    for x, z in ((X2 - 2.6, 1.5), (X2 - 2.6, -1.5), (X2 - 1.6, 3.5), (X2 - 1.6, -3.5)):
        out.append(B.both(B.screw(.21, 'rivet'), (x, -.25, z)))
    return join(out)


def along(s_):
    """A place on the loop, and the way it runs there."""
    p = np.array(LOOP)
    d = np.roll(p, -1, 0) - p
    l = np.linalg.norm(d, axis=1)
    c = np.r_[0, np.cumsum(l)]
    s_ = s_ % c[-1]
    j = min(len(p) - 1, np.searchsorted(c, s_, 'right') - 1)
    at = p[j] + d[j] * ((s_ - c[j]) / l[j])
    if at[0] > X2 + 1e-6 or at[0] < X1 - 1e-6:
        o = at - ((X2 if at[0] > X2 else X1), 0)
        w = np.array([o[1], -o[0]]) / np.hypot(*o)
    else:
        w = np.array([1.0 if at[1] > 0 else -1.0, 0])
    return at, w, c[-1]


TOTAL = along(0)[2]
LINKS = round(TOTAL / PITCH)


def link(hand):
    """One link, standing at 0: ahead is +x, away from the bar is +z. Nothing of it reaches past half a pitch, not even round the nose, because each goes round as one solid piece.
    hand: which side the cutter is on."""
    v = Vol((-.99, .99), (-.60, .60), (-.62, 1.06), .0145 * max(1, ROUGH * .7))
    s = v.Y * hand
    st = lambda c, h, r: np.asarray(v.map(lambda a, z: r - np.hypot(a - np.clip(a, -c, c), z - h)), np.float32)
    # the drivers' two halves: the middle layer, up to the joint
    half = v.map(lambda a, z: np.minimum(.34 - np.hypot((np.abs(a) - .975) * .62, z + .05), .955 - np.abs(a)))
    lim = v.map(lambda a, z: .170 * (R + z) - np.abs(a))
    v.add(within(v, np.minimum(np.asarray(half, np.float32), np.asarray(lim, np.float32)), .14 - np.abs(v.Y)))
    # the strap on the plain side
    waist = st(.4875, -.05, .325) - np.asarray(v.map(lambda a, z: .10 * np.exp(-(a / .20) ** 2) * (z < -.05)), np.float32)
    v.add(v.meet(within(v, waist), full(v, np.minimum(-.155 - s, s + .305)), .03))
    # the cutter's side: strap, the wall that stands up, the gauge before it
    side = v.side(rounded([(-.80, -.34), (-.815, .10), (-.70, .74), (.20, .95), (.30, .62), (.26, .36), (.44, .24), (.52, .40), (.545, .80), (.66, .82), (.80, .55), (.80, -.34), (.30, -.37), (0, -.28), (-.30, -.37)],
                          (.2, .2, .08, .03, .2, .2, .16, .1, .05, .1, .15, .2, .15, .3, .15), 5))
    lean = s - .06 * np.clip(v.Z - .3, 0, 1)
    v.add(v.meet(within(v, side), full(v, np.minimum(lean - .155, .315 - lean)), .025))
    # the plate on top that does the cutting: it leans back, and its edge is ground at a slant
    top = .945 + .235 * (v.X - .20)
    front = .27 - .42 * (.47 - s)
    plate = np.minimum(np.minimum(top - v.Z, v.Z - (top - .125)), np.minimum(np.minimum(front - v.X, v.X + .72 - .12 * (s - .3)), np.minimum(s + .10, .475 - s)))
    v.add(full(v, plate), r=.05)
    v.cut(full(v, np.minimum((v.X - front) + (top - v.Z) * 1.05 - .035, np.minimum(top - .02 - v.Z, v.Z - .52))))
    for a in (-.4875, .4875):
        for y in (1, -1):
            v.add(v.rody(a, -.05, .150, min(0, y * .395), max(0, y * .395), .05), r=.02)
    return v.mesh()


def placed(i):
    at, w, _ = along(i * TOTAL / LINKS)
    c, s = w
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]), np.array([at[0], 0, at[1]])


# ================================================================ the handles
def handle():
    v = vol((X(1.0) - .3, X(13.8) + .2), (-1.75, 1.75), (Z(13.2) - .1, Z(3.6) + .3), .036)
    d = v.side(HANDLE)
    t = 1 - np.clip(d / 1.9, 0, 1)
    h = (1.5 * np.sqrt(np.clip(1 - t ** 2.3, 0, 1))).astype(np.float32)
    v.add(v.plate(d, h, r=.10))
    v.cut(within(v, .075 - np.abs(d), .035 - np.abs(v.Y)))                                                  # moulded in two halves
    palm = v.side(rounded(P((3.4, 9.7), (6.9, 6.35), (10.6, 5.1), (11.2, 6.2), (7.3, 7.7), (4.6, 10.1)), .7, 8))      # a panel on each flank for the fingers: fine ribs, worn away in the middle
    s = far_along(v, P((3.6, 10.6), (4.6, 8.8), (6.9, 7.1), (11.2, 5.6)))
    rib = .055 - np.abs((s % .36) - .18) * .6
    worn = .058 - .034 * np.exp(-((v.map(lambda x, z: np.hypot(x - X(7), z - Z(6.9)))) / 1.9) ** 2)
    g = np.minimum(rib[:, None, :], palm[:, None, :])
    v.cut(full(v, np.minimum(g, np.abs(v.Y) - np.maximum(h - worn, .3)[:, None, :])), r=.02)
    v.cut(v.box((X(8.55), X(10.45)), (-.62, .62), (Z(8.8), Z(6.6)), r=.2), r=.06)                          # the trigger's
    v.add(v.plate(rounded(P((.75, 13.3), (.75, 12.55), (5.35, 12.55), (5.35, 13.3)), .3), 1.68, r=.22), r=.25)      # its foot
    v.add(v.plate(rounded(P((12.55, 3.75), (13.95, 3.45), (14.05, 6.6), (12.65, 7.0)), .3), 1.62, r=.2), r=.2)
    return v.mesh()


def trigger():
    v = vol((X(8.6), X(10.3)), (-.75, .75), (Z(10.6), Z(6.6)), .020)
    n = len(TRIG)
    w = np.interp(np.linspace(0, 1, n), [0, .3, .8, 1], [.80, .74, .92, .70])
    d = v.side(TRIG, width=w)
    v.add(v.plate(d, .56, r=.26))
    for i in range(5):                              # ribbed for a finger in a glove
        q = np.array(TRIG[int(n * (.38 + .11 * i))])
        v.cut(v.capsule((q[0] + .47, -1, q[1]), (q[0] + .47, 1, q[1]), .055), r=.02)
    return v.mesh()


GRIP = (X(20.7), X(28.9))                            # the rubber on the hoop
SPLINT = (Z(10.1), Z(6.3))


def hoop_length(v):
    return far_along(v, HOOP)


def hoop():
    v = vol((X(13.4) - 1.3, X(32.6) + 1.75), (-1.95, 1.95), (Z(13.5) - .1, Z(.8) + 1.7), .044)
    v.add(bent(v, HOOP, 1.44))
    foot = rounded(P((22.2, 11.4), (24.5, 11.9), (28.4, 11.5), (31.2, 10.2), (33.6, 10.6), (33.5, 12.4), (32.0, 13.1), (24, 13.45), (22.2, 13.45)), (.2, .8, 1.5, .8, .6, .8, .8, .5, .2))
    v.add(v.plate(foot, 1.72, r=.45), r=.5)
    # the way through it for bar and chain, open below and ahead
    v.cut(v.box((X(21), X(35)), (-.74, .74), (-30, R + 1.30), r=.12), r=.07)
    web = v.side(rounded(P((23.6, 12.35), (28.6, 12.2), (28.6, 12.95), (23.6, 13.0)), .3))
    v.cut(within(v, web, np.abs(v.Y) - 1.58), r=.05)
    # the break, right through: it is under the splint, and seen down its split
    v.cut(full(v, np.minimum(.045 - np.abs(v.Z - Z(8.3) - .22 * v.Y - .05 * np.sin(5 * v.Y)), np.minimum(v.X - X(30), v.Z - Z(9.6)))))
    # and no tube where the rubber hides it: that is picture for something that is looked at
    s = hoop_length(v)
    a, b = (float(s[int(np.argmin(abs(v.x - x))), int(np.argmin(abs(v.z - z)))]) for x, z in ((GRIP[0], Z(1.72)), (GRIP[1], Z(.80))))
    v.cut(within(v, np.minimum(s - a - .5, b - .5 - s)))
    return v.mesh()


def sleeve():
    """Rubber pushed on to the hoop where a hand carries it, ringed, split along the bottom with age."""
    v = vol((GRIP[0] - .4, GRIP[1] + .4), (-1.85, 1.85), (Z(1.75) - 1.9, Z(.8) + 1.85), .034)
    s = hoop_length(v)
    a, b = (float(s[int(np.argmin(abs(v.x - x))), int(np.argmin(abs(v.z - z)))]) for x, z in ((GRIP[0], Z(1.72)), (GRIP[1], Z(.80))))
    t = s - a
    n = 9
    step = (b - a - .8) / n
    f = ((t - .4) % step) / step
    r = 1.53 + .125 * np.exp(-((f - .5) / .24) ** 4)
    r = np.where((t < .4) | (t > b - a - .4), 1.63, r) - .10 * ss(.14, 0, t) - .10 * ss(b - a - .14, b - a, t)
    v.add(v.meet(bent(v, HOOP, np.asarray(r, np.float32)), full(v, np.minimum(t, (b - a) - t)[:, None, :]), .05))
    return v.mesh()


def splint():
    """A piece of split pipe over the break."""
    x, (z0, z1) = X(32.6), SPLINT
    v = vol((x - 1.85, x + 1.85), (-1.85, 1.85), (z0 - .15, z1 + .15), .032)
    rr = np.hypot(v.X - np.float32(x), v.Y)
    v.add(v.meet(full(v, np.minimum(1.665 - rr, rr - 1.43)), full(v, np.minimum(v.Z - z0, z1 - v.Z) + .06 * np.sin(4 * np.arctan2(v.Y, v.X - x))), .04))
    v.cut(full(v, np.minimum(.11 - np.abs(v.X - x + .22 + .05 * np.sin(v.Z * 1.7)), -v.Y)), r=.04)
    return v.mesh()


def clamps():
    """Two hose clamps with their worm screws, not quite square to it."""
    out = []
    for z, turn, tilt in ((Z(7.05), 205, 3.0), (Z(9.3), 160, -2.0)):
        v = vol((-2.45, 1.95), (-1.0 - .95, 1.95), (-.62, .62), .030)
        rr = np.hypot(v.X, v.Y)
        v.add(v.meet(full(v, np.minimum(1.755 - rr, rr - 1.672)), full(v, .40 - np.abs(v.Z)), .02))
        th = np.arctan2(v.Y, v.X)
        v.cut(full(v, np.minimum(np.minimum(np.abs((th % .13) - .065) * 1.75 - .035, .25 - np.abs(v.Z)), rr - 1.715)))
        v.add(v.box((-2.30, -1.55), (-.62, .55), (-.46, .46), r=.10), r=.05)                                # the housing
        v.add(v.rody(-2.0, 0, .30, -1.05, -.55, .04))                                                         # its screw's head
        v.cut(v.box((-2.6, -1.4), (-2, -.98), (-.045, .045)))
        v.cut(full(v, 1.668 - rr))
        out.append(B.at(v.mesh(), (X(32.6), 0, z), (tilt, tilt * .7, turn)))
    return join(out)


# ================================================================ small things
def strap():
    """The bright strap across the top (SAWGC0): it ties the engine to the handle."""
    v = vol((X(11.7), X(20.3)), (-3.3, -1.5), (Z(6.4), Z(3.4)), .028)
    line = [(X(12.82), Z(5.3)), (X(12.98), Z(4.62)), (X(13.2), Z(4.26)), (X(13.6), Z(4.12)), (X(16), Z(4.10)), (X(20.0), Z(3.98))]
    d = v.side(line, width=.26)
    v.add(v.plate(d, .52, r=.05, y=-2.4))
    for x in (X(14.3), X(18.9)):
        v.cut(full(v, .17 - np.hypot(v.X - x, v.Y + 2.4)))
    return v.mesh()


def cap(r, y, n):
    """A cap to be turned by a glove: scalloped, a bar across it."""
    z = Z(12.5) + .10
    v = vol((X(9) - r - .15, X(9) + r + .15), (y - r - .15, y + r + .15), (z - .1, z + .95), .026)
    q = np.hypot(v.X - np.float32(X(9)), v.Y - np.float32(y))
    th = np.arctan2(v.Y - np.float32(y), v.X - np.float32(X(9)))
    rim = r - .055 * (1 - np.abs(np.cos(th * n / 2)) ** .7)
    v.add(v.meet(full(v, rim - q), full(v, np.minimum(v.Z - z, z + .58 - v.Z)), .09))
    v.cut(v.meet(full(v, r * .74 - q), full(v, v.Z - (z + .34)), .04), r=.05)
    c, s = math.cos(.5 + y), math.sin(.5 + y)
    a, b = (v.X - X(9)) * c + (v.Y - y) * s, -(v.X - X(9)) * s + (v.Y - y) * c
    v.add(v.meet(full(v, np.minimum(.17 - np.abs(b), r * .86 - np.abs(a))), full(v, np.minimum(z + .66 - v.Z, v.Z - z - .2)), .05), r=.05)
    return v.mesh()


def tether():
    """The fuel cap's little chain: somebody lost one once."""
    z = Z(12.5) + .1
    t = np.linspace(0, 1, 40)
    a, b = np.array([X(9) - .95, 2.55, z + .50]), np.array([X(5.2), 2.9, Z(12.28) + .10])
    p = a + (b - a) * t[:, None]
    p[:, 2] += .10 * np.sin(math.pi * t) - .12 * np.sin(math.pi * np.clip(t * 1.4 - .4, 0, 1))
    p[:, 1] += .35 * np.sin(math.pi * t)
    return B.chain(p, .26, .036)


def plug():
    """The plug's rubber boot."""
    x, y, z = X(19.1), 2.2, Z(4.25)
    v = vol((x - .95, x + .95), (y - .95, y + .95), (z - .3, z + 1.45), .026)
    v.add(upright(v, x, y, .74, z - .3, z + .28, .08))
    v.add(upright(v, x, y, .52, z, z + 1.15, .22), r=.14)
    for i in range(3):
        v.add(upright(v, x, y, .60, z + .40 + i * .20, z + .48 + i * .20, .03))
    v.add(v.capsule((x, y, z + .92), (x - .55, y + .55, z + .92), .36), r=.12)
    return v.mesh()


def lead():
    p = spline([(X(19.1) - .45, 2.65, Z(4.25) + .92), (X(18.4), 3.55, Z(4.25) + .75), (X(17.2), 4.12, Z(5.4)), (X(16.2), 4.22, Z(7.8)), (X(15.6), 4.12, Z(10.2)), (X(15.45), 3.85, Z(11.8)), (X(15.4), 3.25, Z(12.6))], 14)
    return B.tube(p, .235, 14)


def plate():
    """An aluminium plate, four rivets, one corner lifted."""
    v = vol((X(13.7), X(16.8)), (-3.95, -3.35), (Z(20.2), Z(12.8)), .026)
    d = v.side(rounded(P((13.85, 13.0), (16.65, 13.0), (16.65, 17.6), (13.85, 17.6)), .25))
    up = .16 * np.clip(v.map(lambda x, z: ((x - X(16.65)) - (z - Z(17.6)) + 1.3) / 1.3), 0, 1) ** 2
    y = -(HW - .55 + .16) - up
    v.add(within(v, d, (.035 - np.abs(v.Y - (y[:, None, :] - .030)))))
    return v.mesh()


def hexbolt(r=.42, tall=.34):
    v = vol((-r * 1.6, r * 1.6), (-tall - .2, .2), (-r * 1.6, r * 1.6), .018)
    v.add(v.rody(0, 0, r * 1.38, -.08, .1, .03))
    a = np.full(np.broadcast_shapes(v.X.shape, v.Z.shape), -9, np.float32)
    for k in range(3):
        t = math.pi * k / 3 + .4
        a = np.maximum(a, np.abs(v.X * math.cos(t) + v.Z * math.sin(t)))
    v.add(np.minimum(v.meet(full(v, r - a), full(v, np.minimum(v.Y + tall, -v.Y)), .02), full(v, r * 1.12 - np.hypot(v.X, v.Z) + (v.Y + tall))))
    return v.mesh()


def screws():
    kinds = {0: ('cross', 20), 1: ('cross', 65), 2: ('cross', -10), 3: ('cross', 40)}
    out = []
    for i, (p, q) in enumerate(SCREWS):
        for y in (1, -1):
            k, a = kinds[i]
            if (i, y) == (1, -1):
                continue                            # that one is brass, and not the same as the others: below
            s = B.screw(.37, k, a + 23 * y)
            out.append(B.at(s, (X(p), y * (HW - .27), Z(q)), (0, 0, 0 if y < 0 else 180)))
    h = HW - .55
    for p, q in ((17.75, 22.55), (21.4, 22.3), (14.75, 21.75)):
        out.append(B.both(hexbolt(.36, .30), (X(p), -(h + .13), Z(q))))
    for y in (2.35, -2.35):                         # the dogs' bolts, looking ahead
        for q in (14.8, 19.3):
            out.append(B.at(B.screw(.30, 'hex', 15 + 20 * y), (X(22.3) + .26, y, Z(q)), (0, 0, 90)))
    for y in (2.35, -2.35):                         # and the muffler's
        out.append(B.at(hexbolt(.32, .30), (X(26.8) - .02, y, Z(8.5)), (0, 0, 90)))
    for i in range(3):
        q = math.radians(120 * i + 18)
        out.append(B.at(B.screw(.17, 'cross', 33 * i), (X(.3) - .24, 2.47 * math.sin(q), CORD[1] + 2.47 * math.cos(q)), (0, 0, -90)))
    for x in (X(14.3), X(18.9)):
        out.append(B.at(hexbolt(.30, .22), (x, -2.4, Z(4.06) + .10), (-90, 0, 0)))
    out.append(B.at(B.screw(.46, 'slot', 35), (X(17.85), 0, Z(23.7) + .02), (90, 0, 0)))                    # fills the hole underneath
    out.append(B.at(B.screw(.40, 'slot', -25), (X(15.25), h + .16, Z(16.6)), (0, 0, 180)))                  # and the one in the left side
    out.append(B.at(B.screw(.16, 'pin'), (X(5.2), 2.9, Z(12.28) + .03), (-90, 0, 0)))                          # where the little chain is held
    return join(out)


def odd():
    """The wrong screw. It fits."""
    p, q = SCREWS[1]
    return B.at(B.screw(.42, 'slot', 58), (X(p), -(HW - .25), Z(q)))


def pins():
    y = -(HW - .55 + .16) - .05
    return join([B.at(B.screw(.10, 'rivet'), (X(p), y, Z(q))) for p, q in ((14.15, 13.3), (16.35, 13.3), (14.15, 17.3))])


def build(whole=True):
    out = dict(casing=casing(), trim=trim(), filter=filter_(), starter=starter(), eye=eye(), pull=pull(), cord=cord(), crank=crank(), engine=engine(), clutch=clutch(), stripe=stripe(), nuts=nuts(),
               muffler=muffler(), gauze=gauze(), dogs=dogs(), bar=bar(), rivets=rivets(), handle=handle(), trigger=trigger(), hoop=hoop(), sleeve=sleeve(), splint=splint(), clamps=clamps(), strap=strap(),
               fuelcap=cap(1.25, 1.9, 14), oilcap=cap(1.0, -1.9, 12), tether=tether(), plug=plug(), lead=lead(), plate=plate(), screws=screws(), odd=odd(), pins=pins())
    two = [link(1), link(-1)]
    for i in range(LINKS if whole else 2):
        M, t = placed(i)
        v, f, c = two[i % 2]
        out['link%d' % i] = ((v @ M.T + t).astype(np.float32), f, c)
    return out


MADE = dict(casing=('orange_paint', 28000), trim=('yellow_paint', 5000), filter=('rag', 1200), starter=('black_paint', 9000), eye=('brass', 600), pull=('ebonite', 7000), cord=('cord', 6500), crank=('black_paint', 23000),
            engine=('black_paint', 28000), clutch=('orange_paint', 14000), stripe=('yellow_paint', 1800), nuts=('steel', 6000), muffler=('steel', 18000), gauze=('steel', 2500), dogs=('steel', 4000), bar=('steel', 12000),
            rivets=('steel', 4000), handle=('ebonite', 17000), trigger=('red_paint', 3000), hoop=('black_paint', 18000), sleeve=('ebonite', 12000), splint=('steel', 3500), clamps=('steel', 6000), strap=('steel', 1600),
            fuelcap=('polymer', 3500), oilcap=('polymer', 3000), tether=('steel', 2200), plug=('ebonite', 2600), lead=('ebonite', 1600), plate=('steel', 1500), screws=('steel', 10000), odd=('brass', 700), pins=('steel', 500),
            link0=('steel', 820), link1=('steel', 820))
ALL = ['link%d' % i for i in range(LINKS)]


def same():
    """Every link is one of two: a left cutter or a right one."""
    out = {}
    for i in range(2, LINKS):
        A, a = placed(i % 2)
        M, t = placed(i)
        Q = M @ A.T
        out['link%d' % i] = ['link%d' % (i % 2), Q.ravel().tolist(), (t - Q @ a).tolist()]
    return out


# ---- in the game
KNOB = (X(.3) - 1.2, 0, Z(16.6))
MOUNTS = dict(top=(X(30.2), 0, Z(.95) + 1.40), side=(X(15.25), HW - .36, Z(16.6)), under=(X(17.85), 0, Z(23.7) - .02), charm=(X(1.75), 1.2, Z(12.35)))


def dim(part, p):
    """How much of the picture a place is worth. (The walls of a joint a hair wide go all the way round a part: told to be small, or they take a sixth of the picture.)"""
    x, y, z = p.T
    ay = np.abs(y)
    if part == 'casing':
        inside = (x > X(5.2)) & (x < X(10.7)) & (z < Z(14.3)) & (z > Z(18.9)) & (ay < HW - .24)
        hid = ((x > X(12.95)) & (ay < 3.4)) | (np.hypot(y, z - CORD[1]) < 2.6) & (x < X(.3) + 3.2) & (x > X(.3) + .3)
        return np.where(ay < .12, .06, np.where(inside | hid, .25, np.where(z < Z(22.5), .6, .94)))
    if part == 'handle':
        return np.where(ay < .07, .06, np.where((z < Z(12.95)) | (x > X(13.5)), .4, .90))
    if part == 'crank':
        return np.where(ay < .20, .10, np.where((ay < .80) | (x < X(12.7)) | (z > Z(11.4)), .25, np.where(z < Z(23.4), .55, .86)))
    if part == 'engine':
        return np.where(z < Z(11.4), .20, np.where(z > Z(4.9), .85, np.where(ay < 3.62, .55, .88)))
    if part == 'clutch':
        return np.where(ay < 3.0, .25, .95)
    if part == 'muffler':
        return np.where((x < X(21)) | (z < Z(11.7)) | ((ay < 2.5) & (x < X(26.5)) & (x > X(21.9)) & (z < Z(8.5)) & (z > Z(11.2))), .25, .92)
    if part == 'bar':
        return np.where((ay < .15), .08, np.where(x < X(22.2), .30, .80))
    if part == 'hoop':
        return np.where(((ay < .8) & (z < R + 1.32)) | (x < X(14.5)), .22, .88)
    if part == 'splint':
        return np.where(np.hypot(x - X(32.6), y) < 1.5, .2, 1.0)
    if part in ('trim', 'stripe'):
        return np.where(ay < HW - .85, .2, .97)
    n = dict(filter=.40, gauze=.40, sleeve=.80, starter=.85, lead=.55, dogs=.8, cord=.9, plate=1.0).get(part, 1.0)
    return np.full(len(p), n)


if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != 'all' else 1.0
    t = time.time()
    # the copies of the two links are not told to the oven: they wear those two's piece of the picture, and would only be painted over it
    more = {k: ('steel', 1100) for k in ALL[2:]} if 'all' in sys.argv else {}
    json.dump(dict(parts={**MADE, **more}, pack='plain', sky='gun', same=same()), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build('all' in sys.argv))
    print('%d links, %.0f s' % (LINKS, time.time() - t))
