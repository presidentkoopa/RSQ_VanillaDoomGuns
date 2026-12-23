"""Doom 2's chaingun, forged. Traced from MGUNA0 (54 x 16, its right side) and held to CHGGA0 and CHGGB0: six barrels round an axle between broad bright discs, a fat dark drum,
two steel boxes with brown painted sides, a black wedge at the back, a grip under it, an ammo box. The same drawing board as ../chaingun.py: 1.5 cm a pixel, x = 0 at the trigger,
z = 0 on the axle, y to its left.

    python weapon.py [coarse]        parts.npz, weapon.json.   coarse=2: twice as rough, for a look

What is new and why it is there. He stands behind it, so the work is at the back and on top:
  tray       the box is open on top. The belt comes up out of the ammo box on the left and lies across under a steel bar: the last eight rounds, there to be counted.
  motor      the black wedge is what turns it. Its copper goes round behind the slots, right under his eye, and the end of its shaft turns in the back plate.
  breeches   six windows in the back of the drum: the six bolts go by behind them.
  odd one    one barrel burst once. The new one never got the others' colour, so you see it come round.
  patch      a plate riveted over a hole in the lid, not quite straight. One of the two motor cables is bound with tape."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from forge2.forged.kit import bin as B  # noqa: E402
from forge2.forged.kit.solids import Vol, join, save, spline, turned  # noqa: E402

S = 1.5
X = lambda p: (p - 9.3) * S
Z = lambda q: (6 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
ROUGH = 1.0
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
DISC, RING, BAR = 5.95 * S, 3.62 * S, 1.36 * S          # radius of the discs, of the circle of barrels, of a barrel
WW, HH, BH, FH = 3.15, 3.5, 3.85, 2.75                  # half widths: wedge, housing, box, frame
BARZ, BX = -DISC - 4.0, X(26.5)                         # the bar the other hand holds
D0 = X(28)                                              # the back of the drum
BREECH, MUZZLE = 30.7, X(54)
BORE = .74
TURN = lambda deg: [1, 0, 0, 0, math.cos(math.radians(deg)), -math.sin(math.radians(deg)), 0, math.sin(math.radians(deg)), math.cos(math.radians(deg))]

WEDGE = P((.2, 5.3), (8.7, 2.55), (10.5, 9.4), (.2, 9.4))
HOUSING = P((9.1, 1.2), (10, .3), (15.8, .3), (15.8, 9.4), (11.1, 9.4), (9.1, 3))
BOX = P((16.4, .75), (26.4, .75), (26.4, 10.2), (16.4, 10.2))
FRAME = P((9.4, 9.0), (15, 2), (28.4, 1.2), (28.4, 11.9), (26.3, 11.9), (25.6, 13), (16.7, 13), (15.9, 12), (13.8, 11.9), (12.2, 10.8), (11.4, 9.9))
GRIP = P((3.7, 8.9), (8.45, 8.9), (8.2, 11.5), (8.35, 16.2), (7.9, 16.45), (5.6, 16.45), (4.9, 15.6), (4.35, 13.6), (4.25, 12.0), (3.95, 10.6))
SCALE = P((4.85, 10.7), (7.55, 10.7), (7.62, 15.65), (5.75, 15.7), (4.95, 13.9))
GUARD = P((7.9, 12.15), (9.4, 12.3), (12.2, 12.25), (13.3, 11.7), (13.7, 10.9), (13.8, 10.0))
TRIG = P((8.75, 8.7), (8.60, 9.5), (8.52, 10.35), (8.70, 11.0), (9.08, 11.5))
LOUVRES = [(px, q) for px in (17.95, 21.2) for q in (2.85, 4.75)]          # 2.1 x .98 of the drawing's dots each

# ---- the belt: the first one in the row is the last to go, next to the feed on the right
ROUND_X, ROUND_R, CASE = 13.3, .455, 5.0
TRAY = (12.45, 21.75)
BELT = [(-2.52, 6.85), (-1.54, 6.85), (-.56, 6.85), (.42, 6.85), (1.40, 6.83), (2.24, 6.33), (2.64, 5.44), (2.66, 4.46)]


def screw(r, kind='slot', turn=20.0):
    return B.screw(r, kind, turn, max(.013, r / 18))


def vol(x, y, z, vox):
    return Vol(x, y, z, vox * ROUGH)


def poly(v, pts):
    """How far inside a closed outline."""
    q = np.array(pts, float)
    d = v.side(np.vstack([q, q[:1]]))
    return d


def rounded(pts, r, n=6):
    """The same outline with its corners cut round."""
    q, out = [np.array(p, float) for p in pts], []
    for i, b in enumerate(q):
        a, c = q[i - 1], q[(i + 1) % len(q)]
        u, w = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        k = min(r, np.linalg.norm(a - b) * .45, np.linalg.norm(c - b) * .45)
        for t in np.linspace(0, 1, n):
            out.append(tuple((1 - t) ** 2 * (b + u * k) + 2 * t * (1 - t) * b + t ** 2 * (b + w * k)))
    return out


def inset(v, pts, by, r):
    return np.minimum(poly(v, rounded(pts, r)) - by, 9)


def on(v, d):
    return np.broadcast_to(d, v.F.shape)


def radial(part, a, r, x):
    """A small flat piece (it looks along -y) stood on a wheel: a degrees round from y, at r from the axle."""
    return B.at(B.at(part, (0, -r, 0)), (x, 0, 0), (a + 180, 0, 0))


# ================================================================ the back: the motor in its black wedge
def wedge():
    v = vol((X(-.1), X(10.7)), (-3.4, 3.4), (-5.4, 5.5), .036)
    d = poly(v, rounded(WEDGE, .8))
    v.add(v.plate(d, WW, r=.55))
    v.cut(on(v, v.meet(np.abs(v.Y) - (WW - .16), (inset(v, WEDGE, 0, .8) - .95)[:, None, :], 0)), r=.05)                   # its sides let in, in a raised rim
    v.cut(v.rodx(0, 0, 2.06, -9.35, -5, .2)).cut(v.rodx(0, 0, 2.62, -7.35, -1.1, .2))                                                                              # hollow: the motor lives here
    for y in (-1.71, -.57, .57, 1.71):                                                                                     # and is seen through these, down the slope
        t = np.clip(v.X, -8.75, -2.0)
        v.cut(on(v, np.minimum(.385 - np.hypot(v.X - t, v.Y - y), v.Z - .4)), r=.09)
    v.cut(v.rodx(0, 0, .80, -15, -9), r=.05)
    v.cut(v.box((-1.7, -.05), (-.34, .34), (-9, -3.4), r=.05), r=.03)                                                      # the trigger's
    return v.mesh()


def backplate():
    """Screwed over the end of the motor. Its shaft comes through; two plugged holes below are where a stock goes one day."""
    v = vol((X(-.35), X(.6)), (-2.6, 2.6), (-5.2, 1.4), .024)
    q = np.minimum(2.35 - np.abs(v.Y), np.minimum(v.Z + 4.85, .92 - v.Z))
    q = np.where(np.minimum(2.35 - np.abs(v.Y), np.minimum(v.Z + 4.85, .92 - v.Z)) < .5, .5 - np.hypot(np.minimum(2.35 - np.abs(v.Y) - .5, 0), np.minimum(np.minimum(v.Z + 4.85, .92 - v.Z) - .5, 0)), q)
    v.add(v.meet(on(v, q), on(v, np.minimum(v.X - X(.0), X(.45) - v.X)), .07))
    v.add(v.rodx(0, 0, 1.02, X(-.13), X(.3), .08), r=.08)                                                                  # the bearing's lip
    v.cut(v.rodx(0, 0, .80, X(-1), X(1)), r=.04)
    v.cut(on(v, np.minimum(.035 - np.abs(np.hypot(v.Y, v.Z + 2.9) - 1.15), X(.05) - v.X)), r=.01)                          # where something was bolted against it for years
    return v.mesh()


def armature():
    """What turns: copper bars behind, copper wire ahead, wound on iron."""
    v = vol((-9.3, -1.2), (-2.6, 2.6), (-2.6, 2.6), .030)
    v.add(v.rodx(0, 0, 1.92, -9.0, -6.9, .08))
    v.add(v.rodx(0, 0, lambda x: 2.38 - .22 * np.abs((x + 3.9) / 2.5) ** 4, -6.4, -1.45, .25))
    v.add(v.rodx(0, 0, 1.45, -7.2, -6.0, .1))
    a = np.arctan2(v.Y, v.Z)
    r = np.hypot(v.Y, v.Z)
    bars = np.abs(((a / (2 * math.pi) * 24) % 1) - .5) * 2 * math.pi / 24 * 1.9
    v.cut(on(v, np.minimum(np.minimum(.045 - bars, r - 1.72), -6.85 - v.X)), r=.015)                                       # 24 bars
    wire = np.abs((((a + (v.X + 3.9) * .16) / (2 * math.pi) * 12) % 1) - .5) * 2 * math.pi / 12 * 2.3
    v.cut(on(v, np.minimum(np.minimum(.13 - wire, r - 2.02), v.X + 6.42)), r=.05)                                          # twelve coils
    turns = np.abs((((a + (v.X + 3.9) * .16) / (2 * math.pi) * 96) % 1) - .5) * 2 * math.pi / 96 * 2.3
    v.cut(on(v, np.minimum(np.minimum(.028 - turns, r - 2.30), v.X + 6.42)))                                               # the wires in them
    return v.mesh()


# ================================================================ the two boxes
def framed(v, pts, half, lip, deep, r=.35, corner=.8):
    v.add(v.plate(poly(v, rounded(pts, corner)), half, r=r))
    v.cut(on(v, np.minimum(np.abs(v.Y) - (half - deep), (inset(v, pts, lip, corner))[:, None, :])), r=.05)


def housing():
    """The rear housing: the lid of it is what he looks at. A spine to look along with four plugged holes in it, a name plate on the left of it, a patch on the right."""
    v = vol((X(8.8), X(16.1)), (-3.75, 3.75), (-5.4, 9.6), .040)
    framed(v, HOUSING, HH, 1.05, .30)
    for sg in (1, -1):                                                                                                     # the lid is let in on both sides of the spine
        c = np.minimum(np.minimum(v.X - 1.75, 9.0 - v.X), np.minimum(sg * v.Y - .82, 2.95 - sg * v.Y))
        v.cut(on(v, np.minimum(c, v.Z - 8.42)), r=.05)
    v.add(v.box((1.55, 9.5), (-.70, .70), (8.0, 8.80), r=.10), r=.08)                                                      # the spine
    v.cut(v.box((1.0, 9.9), (-.13, .13), (8.66, 9.5), r=.02), r=.03)
    for sg in (1, -1):                                                                                                     # two ears to look between
        v.add(v.plate([(1.35, 8.3), (1.62, 9.18), (1.80, 9.36), (2.20, 9.36), (2.75, 8.75), (2.9, 8.3)], .16, r=.06, y=sg * .42), r=.08)
    for i in range(7):                                                                                                     # breathing slots in the face behind, over the wedge
        y = (i - 3) * .80
        v.cut(on(v, np.minimum(.19 - np.hypot(v.Y - y, v.Z - np.clip(v.Z, 5.75, 6.75)), 1.7 - v.X)), r=.06)
    v.cut(v.box((.9, 2.4), (-2.9, 2.9), (5.3, 7.2), r=.3))
    v.cut(v.rodx(0, 0, 1.0, -.9, 1.2))
    return v.mesh()


def plates_of(pts, half, lip, holes=()):
    """The brown painted sheets in the boxes' sides."""
    out = []
    for sg in (1, -1):
        lo, hi = np.min(pts, 0), np.max(pts, 0)
        v = vol((lo[0] - .3, hi[0] + .3), tuple(sorted((sg * (half - .75), sg * (half + .1)))), (lo[1] - .3, hi[1] + .3), .034)      # (room round it, or it has no edge)
        d = inset(v, pts, lip + .06, .8)
        v.add(v.meet(on(v, d[:, None, :]), on(v, np.minimum(sg * v.Y - (half - .42), half - .12 - sg * v.Y)), .05))
        for q in holes:
            v.cut(on(v, slot_at(v, *q, -.02)[:, None, :]), r=.03)
        rng = np.random.default_rng(7 if sg > 0 else 11)
        for _ in range(5):                                                                                                 # knocks
            x, z, r = rng.uniform(lo[0] + 1.8, hi[0] - 1.8), rng.uniform(lo[1] + 1.8, hi[1] - 1.8), rng.uniform(1.2, 2.6)
            v.cut(on(v, r - np.sqrt((v.X - x) ** 2 + (v.Y - sg * (half - .12 + r - rng.uniform(.03, .07))) ** 2 + (v.Z - z) ** 2)), r=.03)
        out.append(v.mesh())
    return join(out)


def slot_at(v, px, q, grow=0.0):
    """One louvre's outline over the side view: + inside."""
    x0, x1, z0, z1 = X(px), X(px + 2.1), Z(q + .98), Z(q)
    r = (z1 - z0) / 2
    return v.map(lambda x, z: r + grow - np.hypot(x - np.clip(x, x0 + r, x1 - r), z - (z0 + z1) / 2))


def box():
    """The box the belt runs through. It is hollow: open on top over the belt, below for the ammo box, and through its louvres."""
    v = vol((X(16.2), X(26.6)), (-4.05, 4.05), (-6.6, 8.2), .040)
    framed(v, BOX, BH, 1.15, .30, corner=.7)
    v.cut(v.box((11.5, 24.75), (-3.25, 3.25), (-5.7, 5.5), r=.3), r=.03)
    v.cut(v.box(TRAY, (-3.22, 3.22), (4.0, 9), r=.30), r=.12)
    v.cut(v.box((13.8, 22.2), (-2.12, 2.12), (-9, -5), r=.15), r=.05)
    v.cut(v.rodx(0, 0, 1.05, 10, 27), r=.05)
    for q in LOUVRES:
        v.cut(on(v, np.minimum(slot_at(v, *q, -.02)[:, None, :], np.abs(v.Y) - 2)))
    for x in (22.75, 23.35, 23.95, 24.55):                                                                                 # ridges ahead of the tray, where a glove pushes
        v.add(v.box((x - .15, x + .15), (-2.5, 2.5), (7.6, 8.02), r=.08), r=.06)
    v.cut(v.box((TRAY[0] - .55, TRAY[1] + .30), (-3.32, 3.32), (7.80, 9), r=.25), r=.03)                                   # a rebate round the mouth of it, polished by belts
    return v.mesh()


def louvres():
    """Hoods over the holes in the sides: open below."""
    out = []
    for sg in (1, -1):
        v = vol((X(17.7), X(23.6)), tuple(sorted((sg * 3.2, sg * 4.45))), (Z(6), Z(2.6)), .028)
        for q in LOUVRES:
            zm = Z(q[1] + .49)
            t = np.clip((Z(q[1]) - v.Z) / (S * .98), 0, 1)
            skin = 3.60 + .62 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
            d = slot_at(v, *q, .10)[:, None, :]
            hood = v.meet(on(v, d), on(v, np.minimum(skin - sg * v.Y, sg * v.Y - 3.35)), .10)
            inner = np.minimum(slot_at(v, *q, -.04)[:, None, :], np.minimum(skin - .13 - sg * v.Y, 9))
            under = np.minimum(np.minimum(v.X - X(q[0]) - .30, X(q[0] + 2.1) - .30 - v.X), np.minimum(zm - .18 - v.Z, sg * v.Y - 3.78))
            one = np.minimum(hood, -np.maximum(on(v, inner), on(v, np.minimum(under, 9))))
            v.add(one)
        out.append(v.mesh())
    return join(out)


def tray():
    """What the belt lies on, and the steel bar that holds it down."""
    v = vol((TRAY[0] - .3, TRAY[1] + .3), (-3.4, 3.4), (5.2, 7.95), .032)
    v.add(v.box((TRAY[0] - .15, TRAY[1] + .15), (-3.27, 1.30), (5.48, 6.33), r=.06))
    v.add(v.rodx(1.15, 5.82, .50, TRAY[0] - .15, TRAY[1] + .15, .06), r=.05)                                               # rolled over where the belt comes up
    for y, _ in BELT[:5]:                                                                                                  # a bed for each
        v.cut(v.rodx(y, 6.87, ROUND_R + .10, TRAY[0] + .5, TRAY[1] - .55), r=.03)
    v.cut(v.box((14.9, 16.3), (-9, .85), (5.9, 9)), r=.05)
    v.cut(v.box((18.3, 18.9), (-9, .85), (5.9, 9)), r=.05)
    return v.mesh()


def bridge():
    v = vol((15.2, 17.1), (-3.75, 3.75), (6.5, 8.3), .024)
    top = 7.98 + .14 * (1 - (v.Y / 3.3) ** 2)
    d = np.minimum(np.minimum(top - v.Z, v.Z - np.where(np.abs(v.Y) < 3.0, 7.46, 7.72)), np.minimum(3.62 - np.abs(v.Y), np.minimum(v.X - 15.4, 16.9 - v.X)))
    v.add(on(v, d))
    v.F = v.meet(v.F, on(v, np.minimum(v.X - 15.4, 16.9 - v.X)), .10).astype(np.float32)
    for y in (-1.95, -.65, .65, 1.95):                                                                                     # lightened
        v.cut(on(v, .30 - np.hypot(v.X - 16.15, v.Y - y)), r=.05)
    return v.mesh()


def frame():
    """The black sled under it all, and the neck between box and drum, with the port in its right side."""
    v = vol((X(9.2), X(28.6)), (-3.0, 3.0), (Z(13.2), Z(1.0)), .042)
    v.add(v.plate(poly(v, rounded(FRAME, .35)), FH, r=.18))
    v.cut(v.box((-3, X(15.8) - .35), (-9, 9), (-4.75, 99)))                                                                # inside the boxes there is no need of it
    v.cut(v.box((X(16.4) + .30, X(26.4) - .35), (-9, 9), (-5.95, 99)))
    v.cut(v.box((13.8, 22.2), (-2.12, 2.12), (-99, -5), r=.15), r=.10)                                                     # the well
    v.cut(v.rodx(0, 0, 1.05, 8, 29), r=.04)
    v.cut(v.box((25.80, 27.85), (-9, .9), (-2.35, 2.25), r=.30), r=.08)                                                    # where the empties go
    for sg in (1, -1):                                                                                                     # pockets along the sled
        for a, b in ((4.8, 9.2),):
            v.cut(on(v, np.minimum(np.abs(v.Y) - (FH - .16), .55 - np.hypot(v.X - np.clip(v.X, a + .5, b - .5), v.Z + 6.95))), r=.05)
    return v.mesh()


def port():
    """A lip round the port that throws them clear of his sleeve."""
    v = vol((25.4, 28.2), (-3.5, -2.3), (-2.9, 2.8), .024)
    q = v.meet(on(v, np.minimum(v.X - 25.62, 28.03 - v.X)), on(v, np.minimum(v.Z + 2.6, 2.5 - v.Z)), .3)
    v.add(v.meet(q, on(v, np.minimum(v.Y * -1 - 2.6, 3.05 + .25 * ss(26, 28, v.X) + v.Y)), .06))
    v.cut(v.box((25.86, 27.79), (-9, 9), (-2.29, 2.19), r=.25), r=.05)
    return v.mesh()


# ================================================================ the drum
WINDOWS = [30 + 60 * k for k in range(6)]


def drum():
    v = vol((D0 - .5, D0 + 9.0), (-9.35, 9.35), (-9.35, 9.35), .052)
    px, pr = np.array([(0, .84), (.35, .945), (1.1, 1.011), (1.6, 1.011), (1.72, .969), (6.88, .969), (7.0, 1.013), (7.9, 1.013), (8.6, .95), (8.8, .935)]).T
    v.add(v.rodx(0, 0, lambda x: np.interp(x - D0, px, pr) * DISC, D0, D0 + 8.8, .12))
    v.cut(v.rodx(0, 0, 8.12, D0 + 1.05, D0 + 20, .3), r=.10)
    r, a = np.hypot(v.Y, v.Z), np.degrees(np.arctan2(v.Y, v.Z)) % 360
    v.cut(on(v, np.minimum(np.minimum(r - 3.0, 7.35 - r), D0 + .22 - v.X)), r=.10)                                         # the back let in between hub and rim
    for w in WINDOWS:                                                                                                      # and open, six times
        t = np.radians(np.clip((a - w + 180) % 360 - 180, -17.5, 17.5) + w)
        q = np.clip(r, 4.75, 6.15)
        v.cut(on(v, np.minimum(.72 - np.hypot(v.Y - q * np.sin(t), v.Z - q * np.cos(t)), D0 + 2 - v.X)), r=.10)
    v.cut(v.rodx(0, 0, 1.05, 0, 99), r=.05)
    v.add(v.box((D0 + 1.9, D0 + 6.7), (-1.15, 1.15), (7.6, DISC + .02), r=.12), r=.15)                                      # a flat on top
    v.add(v.box((D0 + 2.2, D0 + 6.4), (7.6, 9.0), (-1.15, 1.15), r=.12), r=.15)                                             # and one on the left, both plugged
    v.cut(v.rodx(0, 0, 8.12, D0 + 1.05, D0 + 20, .3))
    return v.mesh()


def bead():
    return turned([(0, 0), (0, .25), (.12, .25), (.16, .13), (.24, .13), (.27, .17), (.36, .19), (.45, .16), (.50, .08), (.51, 0)], (D0 + 1.35, 0, DISC + .02), 'z', 32)


def drumbolts():
    out = []
    for k in range(12):
        out.append(radial(screw(.36, 'hex', 13 * k), 15 + 30 * k, DISC * .969, D0 + 5.6))
    for k in range(6):                                                                                                     # into the back of it
        a = math.radians(60 * k)
        out.append(B.at(screw(.40, 'hex', 31 * k), (D0 + .02, 7.72 * math.sin(a), 7.72 * math.cos(a)), (0, 0, -90)))
    for k in range(6):
        a = math.radians(60 * k + 30)
        out.append(B.at(screw(.26, 'slot', 47 * k), (D0 + .02, 2.35 * math.sin(a), 2.35 * math.cos(a)), (0, 0, -90)))
    return join(out)


# ================================================================ what turns
def barrel(vox=.030):
    L = MUZZLE - BREECH
    R = BAR + .12
    v = vol((BREECH - .1, MUZZLE + .1), (-R, R), (-R, R), vox)
    sh = X(33.7) + 13.4 * S
    v.add(v.rodx(0, 0, lambda x: BAR * (.92 + .08 * ss(sh, sh + .5, x) - .07 * ss(MUZZLE - .75, MUZZLE - .1, x)), BREECH, MUZZLE, .12))
    for x in (BREECH + 1.0, BREECH + 1.5, sh - 1.2, sh - .7, MUZZLE - 1.25):
        v.cut(on(v, np.minimum(.075 - np.abs(v.X - x), np.hypot(v.Y, v.Z) - (BAR * .92 - .10))), r=.03)
    v.cut(v.rodx(0, 0, BORE, 0, 99))
    v.cut(v.rodx(0, 0, lambda x: BORE + .46 * ss(MUZZLE - .62, MUZZLE - .02, x), MUZZLE - .8, 99), r=.05)
    n = 7.0
    for k in range(6):                                                                                                     # rifled
        a = 2 * math.pi * k / 6
        q = [(MUZZLE - .25 - n * t, BORE * math.cos(a + 1.5 * t), BORE * math.sin(a + 1.5 * t)) for t in np.linspace(0, 1, 9)]
        for a_, b_ in zip(q, q[1:]):
            v.cut(v.capsule(a_, b_, .13))
    m = v.mesh()
    return B.at(m, (0, 0, RING))


def bolts():
    """The six bolts behind the barrels, a roller on each: what goes by the windows."""
    out = []
    for k in range(6):
        a = 60 * k
        b = turned([(D0 + 1.45, 0), (D0 + 1.45, .34), (D0 + 1.55, .40), (D0 + 1.62, .78), (D0 + 1.75, 1.10), (D0 + 1.95, 1.18), (D0 + 2.35, 1.18), (D0 + 2.40, 1.02), (D0 + 2.52, 1.02), (D0 + 2.57, 1.36), (D0 + 2.95, 1.36), (D0 + 2.95, 0)], (0, 0, RING), 'x', 40)
        c = B.at(turned([(0, 0), (0, .42), (.06, .48), (.50, .48), (.56, .42), (.56, .20), (.62, .16), (.62, 0)], n=28), (D0 + 2.0, 0, RING + 1.05), (0, -90, 0))
        out += [B.at(q, (0, 0, 0), (a, 0, 0)) for q in (b, c)]
    return join(out)


def disc(vox=.046):
    """The first of three alike: a bright rim, let in between hub and rim, a collar round each barrel."""
    x0, w = X(37), 2 * S
    v = vol((x0 - .1, x0 + w + .1), (-DISC - .15, DISC + .15), (-DISC - .15, DISC + .15), vox)
    v.add(v.rodx(0, 0, DISC, x0, x0 + w, .32))
    r = np.hypot(v.Y, v.Z)
    b = np.full(v.F.shape[1:], -9, np.float32)
    for y, z in B.RING(6, RING):
        b = np.maximum(b, 2.42 - np.hypot(v.Y[0] - y, v.Z[0] - z))
    let = np.minimum(np.minimum(r - 2.35, 8.05 - r), np.minimum(-b[None], np.maximum(x0 + .42 - v.X, v.X - (x0 + w - .42))))
    v.cut(on(v, let), r=.12)
    for x in (x0 + w * .30, x0 + w * .70):                                                                                 # two fine lines round the rim
        v.cut(on(v, np.minimum(.045 - np.abs(v.X - x), r - (DISC - .06))), r=.02)
    for y, z in B.RING(6, RING):
        v.cut(v.rodx(y, z, BAR * .92 - .03, 0, 99), r=.06)
    for y, z in B.RING(6, 7.02, 30):
        v.cut(v.rodx(y, z, .60, 0, 99), r=.09)
    v.cut(v.rodx(0, 0, 1.66, 0, 99))
    return v.mesh()


def studs():
    out = []
    for x in (38, 42, 51):
        for i in range(6):
            out.append(radial(screw(.40, 'rivet'), 60 * i + 60, DISC - .03, X(x)))
    return join(out)


def rods():
    """Three rods that draw the pair of discs together, a nut at each end."""
    out = []
    for i in range(3):
        a = math.radians(120 * i + 30)
        y, z = 7.02 * math.sin(a), 7.02 * math.cos(a)
        r = turned([(X(37) - .28, 0), (X(37) - .28, .30), (X(37) - .2, .36), (X(43) + .2, .36), (X(43) + .28, .30), (X(43) + .28, 0)], (0, y, z), n=24)
        out.append(r)
        for x in (X(37) + .10, X(39) - .42, X(41) + .10 - .3, X(43) - .42):
            out.append(turned([(x, .3), (x, .62), (x + .07, .72), (x + .42, .72), (x + .50, .62), (x + .50, .3)], (0, y, z), n=6))
    return join(out)


def axle():
    """The one shaft all of it hangs on: out through the back plate, through the box where its star wheel draws the belt, to the hub in front."""
    v = vol((X(-.45), X(.6)), (-.85, .85), (-.85, .85), .016)                                                              # its end, with a slot in it and a dab of paint
    v.add(v.rodx(0, 0, .72, X(-.32), X(.55), .10))
    v.cut(v.box((X(-1), X(-.32) + .22), (-.09, .09), (-9, 9)), r=.03)
    for k in range(18):
        a = 2 * math.pi * k / 18
        v.cut(v.capsule((X(-.24), .74 * math.sin(a), .74 * math.cos(a)), (X(-.02), .74 * math.sin(a), .74 * math.cos(a)), .055))
    out = [v.mesh(), turned([(X(.5), 0), (X(.5), .70), (-9.2, .70), (-9.2, 0)], n=32), turned([(-1.7, 0), (-1.7, .9), (.9, .9), (.9, 0)], n=32)]
    out.append(turned([(9.4, 0), (9.4, .86), (BREECH + 1.2, .86), (BREECH + 1.2, 0)], n=40))
    v = vol((15.2, 19.6), (-2.2, 2.2), (-2.2, 2.2), .034)
    for a, b in ((15.4, 16.4), (18.3, 19.3)):
        v.add(v.rodx(0, 0, 2.05, a, b, .08))
    v.add(v.rodx(0, 0, 1.25, 16, 18.6))
    for y, z in B.RING(8, 2.18):
        v.cut(v.rodx(y, z, .50, 0, 99), r=.06)
    v.cut(v.rodx(0, 0, .84, 0, 99))
    out.append(v.mesh())
    x = BREECH + 1.2                                                                                                       # the rotor the barrels are seated in, deep in the drum
    v = vol((x - .1, x + 1.4), (-8.1, 8.1), (-8.1, 8.1), .055)
    v.add(v.rodx(0, 0, 7.85, x, x + 1.2, .12))
    for y, z in B.RING(6, RING):
        v.cut(v.rodx(y, z, BAR * .92 - .03, 0, 99))
    for y, z in B.RING(6, 6.9, 30):
        v.cut(v.rodx(y, z, .55, 0, 99), r=.08)
    out.append(v.mesh())
    e = X(52)
    out.append(turned([(x + 1.0, 0), (x + 1.0, 1.70), (e - 3.3, 1.70), (e - 3.2, 1.82), (e + .2, 1.82), (e + .35, 1.95), (e + .75, 1.95), (e + .95, 1.75), (e + 1.0, 1.35), (e + 1.45, 1.2), (e + 1.55, 1.05), (e + 1.55, .52), (e + 1.30, .45), (e + .3, .45), (e + .3, 0)], n=56))
    return join(out)


# ================================================================ where hands go
def ovalled(v, d, half, soft):
    t = 1 - np.clip(d / soft, 0, 1)
    return (half * np.sqrt(np.clip(1 - .86 * t ** 1.8, 0, 1))).astype(np.float32)


def grip():
    v = vol((X(3.4), X(8.8)), (-1.8, 1.8), (Z(16.7), Z(8.7)), .026)
    d = v.side(rounded(GRIP, 1.6, 9))
    v.add(v.plate(d, ovalled(v, d, 1.4, 1.08), r=.12))
    s = v.side(spline(SCALE, 8, closed=True))
    v.cut(on(v, np.minimum(np.abs(v.Y) - 1.02, s[:, None, :])), r=.02)                                                     # bedded for the wood
    for i in range(9):                                                                                                     # lines across the back of it, where the palm is
        q = Z(11.4) - i * .42
        k = int(np.argmin(abs(v.z - q)))
        i0 = int(np.argmax(d[:, k] > 0))
        x = float(v.x[i0])
        v.cut(v.capsule((x - .015, -.62, q), (x - .015, .62, q), .050), r=.02)
    v.cut(v.rody(X(5.95), Z(16.05), .24, -9, 9), r=.06)                                                                    # an eye for a strap
    return v.mesh()


def scales():
    out = []
    for sg in (1, -1):
        v = vol((X(4.6), X(7.9)), tuple(sorted((sg * .95, sg * 1.75))), (Z(15.95), Z(10.1)), .024)
        g = v.side(rounded(GRIP, 1.6, 9))
        s = v.side(spline(SCALE, 8, closed=True)) - .03
        h = ovalled(v, g, 1.4, 1.08) + .05 + .14 * np.sqrt(np.clip(s / .6, 0, 1))
        v.add(v.meet(on(v, h[:, None, :] - sg * v.Y), on(v, np.minimum(s[:, None, :], sg * v.Y - 1.0)), .05))
        v.cut(v.rody(X(6.3), Z(13.1), .33, *sorted((sg * 1.44, sg * 3))), r=.03)
        out.append(v.mesh())
    return join(out)


def guard():
    v = vol((X(7.6), X(14.3)), (-.85, .85), (Z(12.9), Z(9.4)), .024)
    v.add(v.plate(spline(GUARD, 10), .60, r=.14, width=.46))
    return v.mesh()


def trigger():
    v = vol((X(8.0), X(9.6)), (-.5, .5), (Z(11.9), Z(8.4)), .016)
    p = spline(TRIG, 12)
    v.add(v.plate(p, .27, r=.10, width=np.interp(np.linspace(0, 1, len(p)), [0, .35, 1], [.60, .44, .28])))
    for i in range(3):
        y = (i - 1) * .13
        for a, b in zip(p[16:-4:3], p[19:-1:3]):
            v.cut(v.capsule((a[0] + .22, y, a[1]), (b[0] + .21, y, b[1]), .024))
    return v.mesh()


def handle():
    """The bar under the drum: two steel hangers, a tube between them open at both ends."""
    out = []
    v = vol((BX - .1, BX + 11.0), (-1.6, 1.6), (BARZ - 1.6, BARZ + 1.6), .034)
    v.add(v.rodx(0, BARZ, 1.40, BX, BX + 10.9, .10)).cut(v.rodx(0, BARZ, 1.02, 0, 99), r=.08)
    out.append(v.mesh())
    for x0, x1, top in ((-.5, 1.1, Z(12.1)), (9.9, 11.4, -DISC + .55)):
        a, b = BX + x0, BX + x1
        v = vol((a - .1, b + .1), (-2.0, 2.0), (BARZ - 1.95, top + .1), .032)
        w = 1.0 + .75 * ss(BARZ + 2.4, BARZ + .6, v.Z)
        w = np.minimum(w, np.sqrt(np.clip(1.85 ** 2 - np.minimum(v.Z - BARZ, 0) ** 2, 0, 9)))
        w = np.where(v.Z < BARZ - 1.75, -.1, w)
        v.add(v.meet(on(v, w - np.abs(v.Y)), on(v, np.minimum(np.minimum(v.X - a, b - v.X), np.minimum(top - v.Z, v.Z - BARZ + 1.75))), .12))
        v.cut(v.rodx(0, BARZ, 1.02, 0, 99), r=.08)
        out.append(v.mesh())
    return join(out)


def sleeve():
    """Rubber on the bar, a ring for each finger's edge, worn low where a hand has been."""
    x0, L = BX + 1.25, 8.5
    p, n = [(x0, 1.36), (x0, 1.58), (x0 + .1, 1.66)], 10
    for i in range(n):
        a = x0 + .2 + (L - .4) * i / n
        s = (L - .4) / n
        w = .05 * math.exp(-((i - 4.5) / 2.2) ** 2)
        p += [(a, 1.66 - w), (a + s * .50, 1.66 - w), (a + s * .58, 1.60), (a + s * .64, 1.46), (a + s * .86, 1.46), (a + s * .93, 1.60)]
    return turned(p + [(x0 + L - .1, 1.66), (x0 + L, 1.58), (x0 + L, 1.36)], (0, 0, BARZ), n=64)


def cables():
    """Two fat cables from the motor to the box, one a side."""
    out, tape = [], []
    for sg in (1, -1):
        q = spline([(-4.6, sg * 2.7, -3.9), (-4.58, sg * 3.35, -3.9), (-4.0, sg * 3.72, -3.86), (-2.6, sg * 3.66, -3.62), (-.6, sg * 3.72, -3.42), (1.1, sg * 3.95, -3.5), (2.6, sg * 4.12, -3.95), (3.5, sg * 4.05, -4.28), (3.75, sg * 3.75, -4.35), (3.75, sg * 3.2, -4.35)], 8)
        out.append(B.tube(q, .30, 16))
        if sg < 0:
            k = q[25:46]                                                                                                   # bound with tape, wound by hand
            t = np.linspace(0, 1, len(k))
            tape.append(B.tube(k, .36 + .035 * ((t * 7) % 1), 18))
    return join(out), tape[0]


def glands():
    out = []
    for sg in (1, -1):
        for x, z, y in ((-4.6, -3.9, WW - .16), (3.75, -4.35, HH - .02)):
            out.append(B.at(turned([(-.3, 0), (-.3, .52), (.12, .52), (.20, .46), (.34, .46), (.42, .38), (.42, .28)], n=6), (x, sg * (y - .02), z), (0, 0, sg * 90)))
    return join(out)


# ================================================================ small things
def nameplate():
    v = vol((2.6, 8.6), (.9, 2.95), (8.25, 8.65), .018)
    q = v.meet(on(v, np.minimum(v.X - 2.85, 8.35 - v.X)), on(v, np.minimum(v.Y - 1.05, 2.75 - v.Y)), .16)
    v.add(v.meet(q, on(v, np.minimum(v.Z - 8.36, 8.52 - v.Z)), .02))
    v.cut(v.meet(on(v, np.minimum(np.minimum(v.X - 3.02, 8.18 - v.X), np.minimum(v.Y - 1.22, 2.58 - v.Y))), on(v, v.Z - 8.485)), r=.01)
    return v.mesh()


PLATE_PINS = [(3.0, 1.2), (3.0, 2.6), (8.2, 1.2), (8.2, 2.6)]


def patch():
    """Something came down through the lid once. A piece of plate over it, cut with a torch, riveted by somebody in a hurry."""
    v = vol((2.2, 8.9), (-3.2, -.5), (8.2, 8.9), .022)
    a = math.radians(5)
    u, w = (v.X - 5.4) * math.cos(a) + (v.Y + 1.9) * math.sin(a), -(v.X - 5.4) * math.sin(a) + (v.Y + 1.9) * math.cos(a)
    edge = .035 * np.sin(v.X * 5.1 + 1.3 * np.sin(v.X * 2.3)) + .03 * np.sin(v.Y * 6.7)
    q = v.meet(on(v, 2.15 - np.abs(u) + edge), on(v, .80 - np.abs(w) + edge), .22)
    v.add(v.meet(q, on(v, np.minimum(v.Z - 8.30, 8.58 + .03 * np.sin(v.X * 1.7) - v.Z)), .05))
    v.cut(on(v, 2.2 - np.sqrt((v.X - 6.1) ** 2 + (v.Y + 1.7) ** 2 + (v.Z - 10.70) ** 2)), r=.05)                          # it took a knock itself
    return v.mesh()


def rivets():
    out, a = [], math.radians(5)
    for u, w in ((-1.85, -.5), (-1.85, .5), (-.1, -.53), (.2, .52), (1.82, -.48), (1.86, .5)):
        out.append(B.at(screw(.21, 'rivet'), (5.4 + u * math.cos(a) - w * math.sin(a), -1.9 + u * math.sin(a) + w * math.cos(a), 8.585), (-90, 0, 0)))
    return join(out)


def screws():
    up = (-90, 0, 0)
    out = [B.at(screw(.24, 'slot', a), (x, 0, 8.80), up) for x, a in ((3.55, 10), (4.95, 65), (6.6, -20), (8.0, 35))]    # the spine's plugged holes
    out += [B.at(screw(.27, 'slot', a), (x, 0, DISC + .02), up) for x, a in ((D0 + 3.0, 20), (D0 + 5.8, -50))]
    out += [B.at(screw(.27, 'slot', a), (x, 9.0, 0), (180, 0, 0)) for x, a in ((D0 + 3.1, 70), (D0 + 5.6, 5))]
    for y in (1, -1):
        out += [B.at(screw(.27, 'cross', 20 * y + z * 7), (X(.0), y * 1.85, z), (0, 0, -90)) for z in (-4.35, -.35)]
        out.append(B.at(screw(.32, 'slot', 60 * y), (X(.0), y * .85, -2.9), (0, 0, -90)))
        out += [B.at(screw(.30, 'slot', 33 * y + x), (x, y * 3.25, 7.98), up) for x in (15.78, 16.52)]                    # the bar's
        out += [B.at(screw(.30, 'slot', 50 * y + x), (x, y * 3.15, 7.875), up) for x in (23.2, 25.0)]
        out.append(B.at(screw(.28, 'slot', 25 * y), (.38, y * 2.6, 7.88), (-45, 0, -90)))
    face = lambda k, x, yy, z, r, a: B.both(screw(r, k, a), (x, -yy, z))
    for px, pz, a in ((16.95, 1.35, 10), (25.85, 1.35, 55), (16.95, 9.6, -35), (25.85, 9.6, 80)):                           # the box's corners
        out.append(face('slot', X(px), BH, Z(pz), .27, a))
    for px, pz, a in ((10.25, .95, 15), (15.2, .95, 60), (15.2, 8.85, -20)):
        out.append(face('slot', X(px), HH, Z(pz), .25, a))
    for px, pz, a in ((24.9, 12.1, 75), (17.35, 12.2, -10), (27.2, 10.9, 45)):
        out.append(face('hex', X(px), FH, Z(pz), .33, a))
    for px, pz, a in ((1.0, 8.75, 20), (8.9, 8.75, 70), (8.4, 3.35, -30)):
        out.append(face('slot', X(px), WW, Z(pz), .25, a))
    for x in (BX + .3, BX + 10.65):
        out.append(B.at(screw(.36, 'hex', x), (x, 0, BARZ - 1.75), (90, 0, 0)))
    return join(out)


def brasses():
    return join([B.at(screw(.09, 'rivet'), (x, y, 8.52), (-90, 0, 0)) for x, y in PLATE_PINS] + [B.both(screw(.29, 'slot', 28), (X(6.3), -1.50, Z(13.1)))])


# ================================================================ the ammo box, and what it eats
MX = (X(18.6), X(24))


def ammobox():
    v = vol((MX[0] - .2, MX[1] + .2), (-2.3, 2.3), (Z(16.2), Z(7.4)), .034)
    a, b = MX
    v.add(v.box((a, b), (-1.95, 1.95), (Z(16), Z(7.6)), r=.35))
    for sg in (1, -1):                                                                                                     # its lighter side, and two ribs pressed out of it
        q = v.side(np.array(rounded(P((19.0, 10.9), (23.75, 10.9), (23.75, 15.3), (19.0, 15.3)), .6) + [P((19.0, 10.9))[0]])[:-1])
        v.cut(on(v, np.minimum(np.minimum(q, 9)[:, None, :], sg * v.Y - 1.83)), r=.05)
        for x0 in (19.75, 21.95):
            r = .5 * 1.15 * S
            c = X(x0) + r
            d = r - np.hypot(v.X - c, v.Z - np.clip(v.Z, Z(14.8) + r, Z(11.25) - r))
            v.add(on(v, v.meet(on(v, d), on(v, np.minimum(2.12 - sg * v.Y, sg * v.Y - 1.5)), .22)), r=.10)
    v.add(v.box((a - .10, b + .10), (-2.05, 2.05), (Z(16), Z(15.55)), r=.16), r=.08)                                       # a stout floor
    v.cut(v.box((a + .30, b - .30), (-1.65, 1.65), (Z(13.5), 9), r=.2), r=.07)                                             # open on top, and the belt lies in it
    return v.mesh()


def link():
    """One steel link: two rings round its own round and one hand out to the next."""
    v = vol((1.2, 4.2), (-.75, 1.35), (-.75, .75), .026)
    r = np.hypot(v.Y, v.Z)
    for a, b in ((1.5, 2.15), (3.05, 3.7)):
        v.add(on(v, np.minimum(np.minimum(ROUND_R + .10 - r, r - ROUND_R - .01), np.minimum(v.X - a, b - v.X))))
    v.add(v.box((2.05, 3.15), (-.22, .85), (-ROUND_R - .10, -ROUND_R - .02)))
    v.add(v.box((1.55, 3.65), (-.22, .20), (ROUND_R + .005, ROUND_R + .085)))
    return v.mesh()


def one(at, li):
    b, l_ = B.cartridge(ROUND_R, .33, .305, CASE, 1.75, .55, .47, 'sharp')
    return [B.at(q, at) for q in (b, l_, li)]


IN_BOX = [(MX[0] + .62, y, z) for y, z in ((-1.02, -3.35), (.0, -3.18), (1.02, -3.35), (-1.02, -4.4), (0, -4.5), (1.02, -4.4))]


def build():
    c, tape = cables()
    out = dict(wedge=wedge(), backplate=backplate(), armature=armature(), housing=housing(), sheets=join([plates_of(HOUSING, HH, 1.05), plates_of(BOX, BH, 1.15, LOUVRES)]), box=box(), louvres=louvres(), tray=tray(), bridge=bridge(),
               frame=frame(), port=port(), drum=drum(), bead=bead(), drumbolts=drumbolts(), bolts=bolts(), disc1=disc(), studs=studs(), rods=rods(), axle=axle(), grip=grip(), scales=scales(), guard=guard(), trigger=trigger(),
               handle=handle(), sleeve=sleeve(), cables=c, tape=tape, glands=glands(), nameplate=nameplate(), patch=patch(), rivets=rivets(), screws=screws(), brasses=brasses(), ammobox=ammobox())
    # five barrels are one barrel and three discs one disc (SAME): the copies are rough, only pictures of the big model see them
    d, b = disc(.11), barrel(.07)
    for i, p in ((2, 41), (3, 50)):
        out['disc%d' % i] = B.at(d, (X(p) - X(37), 0, 0))
    out['barrel1'] = barrel()
    for k in range(2, 6):
        out['barrel%d' % k] = B.at(b, (0, 0, 0), (60 * (k - 1), 0, 0))
    out['oddbarrel'] = B.at(out['barrel1'], (0, 0, 0), (300, 0, 0))
    li = link()
    for k, (y, z) in enumerate(BELT):
        out['case%d' % (k + 1)], out['ball%d' % (k + 1)], out['link%d' % (k + 1)] = one((ROUND_X, y, z), li)
    for k, q in enumerate(IN_BOX):
        out['mcase%d' % (k + 1)], out['mball%d' % (k + 1)], out['mlink%d' % (k + 1)] = one(q, li)
    return out


N = range(8, 0, -1)                                       # the ones the others are copies of come last: what is painted last stays
M = range(1, len(IN_BOX) + 1)
MADE = dict(wedge=('blued', 17000), backplate=('blued', 6000), armature=('copper', 13000), housing=('steel', 19000), sheets=('brown', 8000), box=('steel', 18000), louvres=('steel', 8000), tray=('steel', 5000), bridge=('steel', 3500), frame=('blued', 11000), port=('steel', 2200),
            drum=('blued', 23000), bead=('brass', 500), drumbolts=('steel', 5500), bolts=('steel', 7000), axle=('steel', 14000), studs=('steel', 2400), rods=('brass', 1500), grip=('blued', 5500), scales=('walnut', 4000),
            guard=('blued', 2200), trigger=('steel', 2000), handle=('blued', 6500), sleeve=('rubber', 6500), cables=('rubber', 2800), tape=('rag', 900), glands=('brass', 500), nameplate=('brass', 900), patch=('steel', 1600), rivets=('steel', 1200),
            screws=('steel', 9000), brasses=('brass', 1600), ammobox=('blued', 8000), **{'disc%d' % k: ('steel', 8500) for k in (3, 2, 1)}, **{'barrel%d' % k: ('blued', 5000) for k in (5, 4, 3, 2, 1)}, oddbarrel=('steel', 5000),
            **{'mcase%d' % k: ('brass', 800) for k in M}, **{'mball%d' % k: ('copper', 260) for k in M}, **{'mlink%d' % k: ('steel', 420) for k in M},
            **{'case%d' % k: ('brass', 800) for k in N}, **{'ball%d' % k: ('copper', 260) for k in N}, **{'link%d' % k: ('steel', 420) for k in N})

# ---- in the game
MOUNTS = dict(top=(5.3, 0, 8.80), side=(D0 + 4.3, 9.0, 0), under=(BX + 10.65, 0, BARZ - 1.75), stock=(X(.0), 0, -2.9), magazine=((MX[0] + MX[1]) / 2, 0, Z(16)), charm=(X(5.95), 1.3, Z(16.05)), muzzle=(X(52) + 3.0, 0, 0))
_I = [1, 0, 0, 0, 1, 0, 0, 0, 1]
SAME = {'disc%d' % i: ['disc1', _I, [X(p) - X(37), 0, 0]] for i, p in ((2, 41), (3, 50))}
SAME.update({'barrel%d' % k: ['barrel1', TURN(60 * (k - 1)), [0, 0, 0]] for k in range(2, 6)})
for _k in ('case', 'ball', 'link'):
    SAME.update({'%s%d' % (_k, n): [_k + '1', _I, [0, BELT[n - 1][0] - BELT[0][0], BELT[n - 1][1] - BELT[0][1]]] for n in range(2, 9)})
    SAME.update({'m%s%d' % (_k, n): [_k + '1', _I, [IN_BOX[n - 1][0] - ROUND_X, IN_BOX[n - 1][1] - BELT[0][0], IN_BOX[n - 1][2] - BELT[0][1]]] for n in M})
ROUNDS = [('case%d' % k, 'ball%d' % k, 'link%d' % k) for k in range(1, 9)]
IN_MAG = [q % k for k in M for q in ('mcase%d', 'mball%d', 'mlink%d')]


def dim(part, p):
    """How much of the picture a place is worth: all of it for the back and the lid, which he looks at all day, less along the sides, next to nothing where no eye gets."""
    x, y, z = p.T
    ay, r = np.abs(y), np.hypot(y, z)
    if part in ('barrel1', 'oddbarrel'):
        q = np.hypot(y, z - RING) if part == 'barrel1' else np.hypot(y - RING * math.sin(math.radians(60)), z - RING * .5)
        return np.where(q < BORE + .1, np.where(x < MUZZLE - 7, .06, .5), np.where(x < X(33.7), .35, .78))
    if part == 'drum':
        return np.where((r < 8.3) & (x > D0 + .9), .12, .72)
    if part == 'disc1':
        return np.full(len(p), .72)
    if part == 'axle':
        return np.where((x < X(1)) | (x > X(50)), 1.0, np.where(x < 33.4, .25, .4))
    if part == 'box':
        inside = (ay < 3.3) & (z < 5.6) & (x > 11.4) & (x < 24.9)
        under = (ay > 3.4) & (ay < 3.62) & (x > X(16.4) + 1) & (x < X(26.4) - 1) & (z > Z(10.2) + 1) & (z < Z(.75) - 1)      # behind the brown sheet
        return np.where(under, .06, np.where(inside, .16, .9))
    if part == 'housing':
        inside = (ay < 2.95) & (x > .1) & (z < 7.3) & (x < 9)
        under = (ay > 3.1) & (ay < 3.25) & (z < 7.4) & (z > -4)
        return np.where(under, .06, np.where(inside, .16, 1.0))
    if part == 'sheets':
        return np.where(ay > np.where(x < 10.2, 3.28, 3.63), .82, .08)
    if part == 'wedge':
        return np.where((r < 2.75) & (x > -9.8) & (x < -.9), .30, np.where(z < -4.9, .5, 1.0))
    if part == 'frame':
        return np.where((ay < 2.3) | (z > -4.9) & (x < 11), .22, .68)
    if part == 'ammobox':
        return np.where((ay < 1.72) & (x > MX[0] + .2) & (x < MX[1] - .2), .22, .72)
    if part in ('handle', 'cables', 'port', 'sleeve', 'bolts', 'rods'):
        return np.full(len(p), .62)
    if part == 'armature':
        return np.full(len(p), .8)
    return np.ones(len(p))


if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t = time.time()
    json.dump(dict(parts=MADE, pack='plain', sky='gun', same=SAME), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build())
    print('%.0f s, %d triangles in the game' % (time.time() - t, sum(q[1] for q in MADE.values())))
