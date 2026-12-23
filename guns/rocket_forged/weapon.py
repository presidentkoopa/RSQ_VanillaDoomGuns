"""Doom's rocket launcher, forged. A length of drainpipe with a bulb on the end, and five rockets behind you that you can count.

Traced from LAUNA0 (62 x 16, its right side) and held to MISGA0 and MISGB0 (from behind: two crescent vents, five rings, a loop to aim through, a block standing out
each side). The same drawing board as ../rocket.py: 1.45 cm a pixel, x = 0 at the trigger, z = 0 on the bore, y to its left.

    python weapon.py [coarse]        parts.npz, weapon.json.   coarse=2: twice as rough, for a look

What is new and why it is there:
  drum       five chambers right through, a slot in the wall of each: the rockets are counted from behind and from the side.
  window     the drum's front rim is numbered and goes past under a little gate on top: it says how many are left.
  ramp       the drum's top chamber is not in line with the bore. A chute takes a rocket down into it. Empty, you can look down it.
  arbor      the drum turns on a hollow pin: daylight from the muzzle to the man behind.
  sleeve     a rocket hung in one chamber and burnt it out. Somebody bored it and let in a brass one.
  patch      the jacket split. There is a plate over it, eight rivets, and the end of the crack still shows."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from forge2.forged.kit import bin as B  # noqa: E402
from forge2.forged.kit.solids import Vol, join, save, spline, turned  # noqa: E402

S = 1.45
X = lambda p: (p - 19.0) * S
Z = lambda q: (6.5 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
ROUGH = 1.0
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
D0 = X(0)                                       # the back of the drum
RD, RC, RB = 6.5, 3.85, 2.12                    # the drum, how far out its chambers are, and their bore
DF = D0 + 11.08                                 # its front
R = 5.02                                        # the jacket
HW, TOP, LOW = 4.88, Z(1.85), Z(11.1)           # the receiver: half its width, top, bottom
BORE, LINER = 2.06, 2.46                        # what a rocket goes down, inside and out
MUZZLE = 60.9
RAMP = ((D0 + 9, 0, RC + 1.9 * .206), (2.0, 0, 0))           # the chute, from the top chamber to the bore
LOADED = D0 + .35                               # where a loaded rocket's tail is
SLEEVE = 3                                      # which chamber was burnt out
SLOTS = [(X(17.6 + 3.1 * i), X(19.9 + 3.1 * i)) for i in range(3)]
SLOT_Z = Z(6.95)
SPOKE = lambda i: (-math.sin(2 * math.pi * i / 5), math.cos(2 * math.pi * i / 5))       # chamber i, as the kit goes round (forge2/gun.py rounds)

GRIP = P((13.9, 10.4), (19.4, 10.4), (18.2, 13), (16.9, 16.75), (16.5, 16.95), (13.5, 16.95), (13.25, 16.6), (13.35, 14.2), (13.75, 12.2))
PAD = P((14.45, 11.75), (17.75, 11.75), (17.1, 13.7), (16.25, 16.1), (14.1, 16.1), (14.15, 14.0))
GUARD = P((16.9, 14.5), (18.6, 14.52), (20.4, 14.5), (21.5, 14.15), (22.6, 12.9), (23.8, 10.9))
TRIG = P((18.55, 10.6), (18.25, 11.6), (18.22, 12.5), (18.75, 13.7))


def vol(x, y, z, vox):
    return Vol(x, y, z, vox * ROUGH)


def full(v, a):
    return np.broadcast_to(a.astype(np.float32), v.F.shape)


def octagon(v, h, lo, hi, x0, x1, c=1.5, r=.10):
    """The receiver's section: a box with its corners off, from x0 to x1."""
    a = np.abs(v.Y)
    d = np.minimum(np.minimum(h - a, np.minimum(v.Z - lo, hi - v.Z)), np.minimum(h + hi - c - a - v.Z, h - lo - c - a + v.Z) * .7071)
    return v.meet(full(v, d), full(v, np.minimum(v.X - x0, x1 - v.X)), r)


def oval(v, d, half, soft, flat=0.0):
    """Half the thickness at each point of a side view, from how far in it is."""
    t = 1 - np.clip(d / soft, 0, 1)
    return (half * (flat + (1 - flat) * np.sqrt(np.clip(1 - t ** 2.3, 0, 1)))).astype(np.float32)


def ramp(v, r):
    return v.meet(v.capsule(*RAMP, r), full(v, np.minimum(v.X - (DF + .15), 4.0 - v.X)))


def chamber_slot(v, i, grow=0.0):
    """The slot in a chamber's outer wall."""
    y, z = SPOKE(i)
    u, w = v.Y * y + v.Z * z, v.Y * z - v.Z * y
    c = np.clip(v.X, D0 + 6.35, D0 + 8.85)
    return full(v, np.minimum(.44 + grow - np.hypot(v.X - c, w), u - 4.6))


# ================================================================ the drum, and what holds it
def drum():
    v = vol((D0 - .15, D0 + 10.1), (-RD - .15, RD + .15), (-RD - .15, RD + .15), .038)
    v.add(v.rodx(0, 0, RD, D0, D0 + 9.95, .26))
    for i in range(5):
        y, z = SPOKE(i)
        v.cut(v.rodx(RC * y, RC * z, RB, D0 - 1, D0 + 11), r=.09)
        v.cut(chamber_slot(v, i), r=.09)
        a = 2 * math.pi * (i + .5) / 5
        y, z = -(RD + .75) * math.sin(a), (RD + .75) * math.cos(a)
        v.cut(v.capsule((D0 + 3.1, y, z), (D0 + 8.3, y, z), 1.3), r=.07)
        y, z = y * .755, z * .755                    # a dimple in the web between two chambers, where the drill was turned back: lighter
        v.cut(v.capsule((D0 - .25, y, z), (D0 - .05, y, z), .42), r=.05)
    for x in (.62, 1.5):                             # two lines turned round its back end
        v.cut(v.meet(v.rodx(0, 0, 9, D0 + x - .045, D0 + x + .045), full(v, np.hypot(v.Y, v.Z) - (RD - .05))), r=.02)
    v.cut(v.meet(v.rodx(0, 0, 1.68, D0 - 1, D0 + .06), full(v, np.hypot(v.Y, v.Z) - 1.56)))
    v.cut(v.rodx(0, 0, .96, D0 - 1, D0 + 11))
    return v.mesh()


def rim():
    """The drum's front ring: it carries the numbers, and a notch between each for the spring."""
    a, b = D0 + 9.93, DF
    v = vol((a - .1, b + .1), (-6.8, 6.8), (-6.8, 6.8), .038)
    v.add(v.rodx(0, 0, RD + .14, a, b, .07))
    for i in range(5):
        y, z = SPOKE(i)
        v.cut(v.rodx(RC * y, RC * z, RB, a - 1, b + 1), r=.03)
        t = 2 * math.pi * (i + .5) / 5
        for k in (-.10, .10):
            q = t + k
            v.cut(v.capsule((a + .28, -6.78 * math.sin(q), 6.78 * math.cos(q)), (b + .3, -6.78 * math.sin(q), 6.78 * math.cos(q)), .25), r=.03)
    v.cut(v.rodx(0, 0, .96, a - 1, b + 1))
    return v.mesh()


def sleeve():
    """Brass, let into the chamber that was burnt out, and a hair proud of the steel."""
    y, z = SPOKE(SLEEVE)
    v = vol((D0 - .15, D0 + 10.1), (RC * y - 2.5, RC * y + 2.5), (RC * z - 2.5, RC * z + 2.5), .032)
    v.add(v.rodx(RC * y, RC * z, 2.25, D0 + .1, D0 + 9.9)).add(v.rodx(RC * y, RC * z, 2.36, D0 - .06, D0 + .14, .04))
    v.cut(v.rodx(RC * y, RC * z, RB - .02, D0 - 1, D0 + 11), r=.05)
    v.cut(chamber_slot(v, SLEEVE, -.03))
    for k in range(3):                               # staked in three places with a punch
        a = 2 * math.pi * k / 3 + .5
        v.cut(v.capsule((D0 - .2, RC * y + 2.27 * math.sin(a), RC * z + 2.27 * math.cos(a)), (D0 - .02, RC * y + 2.27 * math.sin(a), RC * z + 2.27 * math.cos(a)), .10), r=.02)
    return v.mesh()


def arbor():
    """The pin the drum turns on, hollow, and its nut."""
    v = vol((D0 - .7, DF + 1.0), (-1.7, 1.7), (-1.7, 1.7), .026)
    v.add(v.rodx(0, 0, .95, D0 - .55, DF + .9, .05))
    d = np.full(v.F.shape[1:], 9, np.float32)
    for k in range(6):
        a = math.pi * k / 3 + .2
        d = np.minimum(d, 1.24 - (v.Y[0] * math.sin(a) + v.Z[0] * math.cos(a)))
    v.add(v.meet(v.meet(full(v, d[None]), v.rodx(0, 0, 1.38, D0 - .9, D0 + .3, .12)), full(v, np.minimum(v.X - (D0 - .50), D0 - .03 - v.X)), .04))
    v.cut(v.rodx(0, 0, .42, D0 - 2, DF + 2), r=.05)
    v.cut(v.rodx(0, 0, lambda x: .66 - .5 * (x - (D0 - .55)), D0 - 1, D0 - .1), r=.02)
    v.cut(v.box((D0 - 1, D0 - .40), (-3, 3), (-.10, .10)))                                               # slotted for a spanner
    return v.mesh()


def shield():
    """The plate the drum runs against, the chute's mouth in it, and the little gate the numbers go past under."""
    v = vol((-18.4, -14.2), (-6.85, 6.85), (-6.85, 7.45), .040)
    rr = np.hypot(v.Y, v.Z)
    v.add(v.rodx(0, 0, RD + .12, DF + .06, -15.0, .10))
    v.cut(v.meet(v.rodx(0, 0, 9, -15.92, -15.55), full(v, rr - 6.38)), r=.04)                              # a groove round it
    gate = v.meet(full(v, np.minimum(7.12 - rr, np.minimum(rr - 6.72, v.Z))), full(v, np.minimum(1.35 - np.abs(v.Y), np.minimum(v.X + 18.1, -15.0 - v.X))), .10)
    v.add(gate)
    v.add(v.meet(full(v, np.minimum(7.12 - rr, rr - 6.2)), full(v, np.minimum(np.minimum(1.35 - np.abs(v.Y), v.Z), np.minimum(v.X - (DF + .1), -15.0 - v.X))), .10))
    c = (D0 + 9.93 + DF) / 2
    v.cut(v.box((c - .50, c + .50), (-.62, .62), (5, 9), r=.14), r=.06)
    v.cut(v.capsule((c - 1.30, 0, 7.17), (c - .66, 0, 7.17), .07))                                         # a mark to read it by
    v.cut(ramp(v, 2.10), r=.08)
    v.cut(v.rodx(0, 0, .43, -19, -10))
    return v.mesh()


# ================================================================ the receiver
def scoop(v, x):
    """MISGA0's crescents: a half round cowl that looks back at you, black inside, and open."""
    q = lambda rx, ry, rz: 1 - np.sqrt(((v.X - x) / rx) ** 2 + (v.Y / ry) ** 2 + ((v.Z - 6.45) / rz) ** 2)
    v.add(v.meet(full(v, q(2.5, 2.05, 1.0) * .95), full(v, np.minimum(v.X - x, v.Z - 6.3)), .05), r=.12)
    lip = v.meet(full(v, q(9.0, 2.13, 1.10) * 1.0), full(v, np.minimum(np.minimum(x + .28 - v.X, v.X - (x - .10)), v.Z - 6.3)), .05)
    v.add(lip)


def scoop_hole(v, x):
    q = lambda rx, ry, rz: 1 - np.sqrt(((v.X - x) / rx) ** 2 + (v.Y / ry) ** 2 + ((v.Z - 6.45) / rz) ** 2)
    v.cut(v.meet(full(v, q(2.15, 1.72, .74) * .74), full(v, v.X - (x - .3))), r=.03)
    v.cut(v.meet(full(v, np.minimum(1.70 - np.hypot(v.Y, (v.X - x - .1) * .95), v.Z - 5.0)), full(v, 6.95 - .30 * (x + 1.6 - v.X) - v.Z)), r=.06)        # down through the roof
    slope = v.meet(full(v, 1.72 - np.hypot(v.Y, np.maximum(0, x - .7 - v.X) * 1.1)), full(v, np.minimum(v.Z - (TOP - .42 * ss(x - 2.2, x - .3, v.X)), x + .2 - v.X)))
    v.cut(slope, r=.05)                               # and a dish leading into it


def receiver():
    v = vol((-15.15, 14.75), (-5.2, 5.2), (LOW - .3, 7.75), .040)
    v.add(octagon(v, HW, LOW, TOP, -15.05, X(29) + .05, 1.5, .12))
    v.add(octagon(v, HW + .13, LOW - .13, TOP + .13, X(9.15), X(11.05), 1.5, .09))                          # the darker band at its back
    v.add(octagon(v, HW + .10, LOW - .10, TOP + .10, X(28.35), X(29.0), 1.5, .08))
    for a, b in ((X(9.55), X(9.68)), (X(10.55), X(10.68))):
        v.cut(v.meet(full(v, np.minimum(v.X - a, b - v.X)), -octagon(v, HW + .07, LOW - .07, TOP + .07, -99, 99, 1.5, 0)))
    panel = v.side(np.array(P((12.9, 3.75), (27.5, 3.75), (27.5, 5.62), (12.9, 5.62))))
    v.cut(np.minimum(full(v, np.abs(v.Y) - (HW - .12)), panel[:, None, :]), r=.04)                          # a sunk panel, the rusty one
    for i in range(4):                                # stiffened: three low ribs pressed in it
        x = X(14.6 + 3.5 * i)
        v.add(v.meet(full(v, np.minimum(HW - .035 - np.abs(v.Y), np.abs(v.Y) - 4.4)), full(v, np.minimum(.20 - np.abs(v.X - x), np.minimum(v.Z - Z(5.35), Z(4.0) - v.Z))), .06), r=.05)
    for x in (X(22), X(26)):
        scoop(v, x)
    v.cut(octagon(v, HW - .55, LOW + .55, TOP - .60, -13.3, 13.3, 1.5, .2))                                 # hollow
    for x in (X(22), X(26)):
        scoop_hole(v, x)
    for a, b in SLOTS:                                # what the slab's slots look into
        c = np.clip(v.X, a + .5, b - .5)
        v.cut(full(v, np.minimum(.58 - np.hypot(v.X - c, v.Z - SLOT_Z), np.abs(v.Y) - 3)))
    v.cut(ramp(v, 2.12)), v.cut(v.rodx(0, 0, 2.12, 1, 20)), v.cut(v.rodx(0, 0, .43, -20, 3))
    v.cut(v.box((X(17.75), X(19.35)), (-.32, .32), (LOW - 1, LOW + 1), r=.06), r=.04)                       # the trigger's
    return v.mesh()


def liner():
    """The chute and the tube the rocket goes down."""
    v = vol((DF + .1, 45.3), (-2.6, 2.6), (-2.6, 6.5), .044)
    v.add(ramp(v, LINER)).add(v.rodx(0, 0, LINER, .5, 45.2))
    for x in (4.6, 9.2):                              # two bands, seen through the slots
        v.add(v.rodx(0, 0, LINER + .12, x, x + .6, .05))
    v.cut(v.meet(v.capsule(*RAMP, 2.08), full(v, 4.0 - v.X))), v.cut(v.rodx(0, 0, BORE, 1.0, 46)), v.cut(v.rodx(0, 0, .43, -20, 3))
    return v.mesh()


def frame():
    """The bright edge along the top that turns down in front, one a side."""
    v = vol((X(11), X(29.3)), (-5.32, -4.6), (Z(5.7), Z(2.6)), .026)
    d = v.side(np.array(P((11.25, 2.9), (29.02, 2.9), (29.02, 5.5), (27.78, 5.5), (27.62, 3.78), (27.3, 3.55), (11.25, 3.55))))
    v.add(v.meet(full(v, np.minimum(v.Y + HW + .30, -4.65 - v.Y)), d[:, None, :], .09))
    for i in range(5):                                # rivets, one of them a screw since somebody was in there
        if i != 3:
            q = np.sqrt((v.X - np.float32(X(12.2 + 3.55 * i))) ** 2 + ((v.Y + HW + .16) * 1.0) ** 2 + (v.Z - np.float32(Z(3.22))) ** 2)
            v.add(full(v, .27 - q), r=.03)
    return B.both(v.mesh(), (0, 0, 0))


def slab():
    """The long steel slab with its step, three slots right through it."""
    v = vol((X(16.1), X(30.6)), (-5.75, -4.5), (Z(8.35), Z(4.6)), .028)
    d = v.side(np.array(P((16.3, 5.95), (16.55, 5.7), (27.55, 5.7), (27.85, 4.75), (30.15, 4.75), (30.4, 5.0), (30.4, 7.95), (30.15, 8.2), (16.55, 8.2), (16.3, 7.95))))
    v.add(v.meet(full(v, np.minimum(v.Y + HW + .75, -4.55 - v.Y)), d[:, None, :], .20))
    for a, b in SLOTS:
        c = np.clip(v.X, a + .44, b - .44)
        v.cut(full(v, .44 - np.hypot(v.X - c, v.Z - SLOT_Z)), r=.10)
    for p in (28.15, 28.6, 29.05):                    # where a glove pushes it
        v.cut(v.capsule((X(p), -5.68, Z(5.1)), (X(p), -5.68, Z(7.0)), .10), r=.03)
    return B.both(v.mesh(), (0, 0, 0))


def sight():
    """The block with a notch, on its long foot. The foot takes other things: two filler screws in it."""
    v = vol((X(11.9), X(19.2)), (-1.7, 1.7), (6.5, Z(-.25)), .026)
    v.add(v.box((X(12), X(19)), (-1.5, 1.5), (6.6, Z(1.0)), r=.10))
    v.cut(v.box((X(15.35), X(20)), (-.62, .62), (Z(1.0) - .07, 9)), r=.03)
    v.add(v.plate(P((13.05, 1.2), (13.1, .05), (13.3, -.1), (13.9, -.1), (15.0, .85), (15.05, 1.2)), 1.25, r=.09), r=.12)
    v.cut(v.box((X(12), X(16)), (-.42, .42), (Z(.62), 11)), r=.05)
    for i in range(6):                                # lines across it, so that it does not shine in the eye
        x = X(13.98 + .16 * i)
        z = Z(-.1 + .95 * (13.98 + .16 * i - 13.9) / 1.1)
        v.cut(v.capsule((x, -2, z), (x, 2, z), .05))
    v.cut(v.rody(X(13.6), Z(.35), .16, -3, 3), r=.03)
    return v.mesh()


def dots():
    """White beads: two behind, one in front."""
    out = [turned([(-.05, 0), (-.05, .13), (.0, .17), (.05, .17), (.05, 0)], (X(13.07), y, Z(.42)), n=24) for y in (-.80, .80)]
    out.append(turned([(-.05, 0), (-.05, .10), (.0, .12), (.05, .12), (.05, 0)], (49.36, 0, 8.93), n=24))
    return join(out)


def loop():
    """MISGB0: the loop on the bulb's shoulder that the sky shows through, and a post in it."""
    v = vol((48.7, 50.7), (-1.5, 1.5), (7.2, 9.75), .022)
    c = 8.75
    ring = np.maximum(.82 - np.hypot(v.Y, v.Z - c), np.minimum(np.minimum(.82 + .10 * np.maximum(0, 8.4 - v.Z) - np.abs(v.Y), c - v.Z), v.Z - 7.3))
    v.add(v.meet(full(v, ring), full(v, np.minimum(v.X - 49.3, 50.1 - v.X)), .07)).add(v.box((48.95, 50.45), (-1.25, 1.25), (7.3, 7.92), r=.08), r=.10)
    hole = np.maximum(.60 - np.hypot(v.Y, v.Z - c), np.minimum(np.minimum(.60 - np.abs(v.Y), c - v.Z), v.Z - 8.05))
    v.cut(full(v, hole), r=.05)
    v.add(v.meet(full(v, np.minimum(9.135 - v.Z, v.Z - 7.9)), full(v, np.minimum(.12 + .05 * (9.135 - v.Z) - np.abs(v.Y), np.minimum(v.X - 49.38, 49.98 - v.X))), .03), r=.05)
    return v.mesh()


# ================================================================ in front
PATCH_A = math.radians(47)                       # the patch looks up and to the left, where he sees it


def jacket():
    v = vol((X(28.55), 46.4), (-5.55, 5.55), (-5.55, 5.55), .042)
    v.add(v.rodx(0, 0, R, X(28.6), 46.3, .05))
    v.add(v.rodx(0, 0, R + .30, X(31.5), X(32.0), .10), r=.06).add(v.rodx(0, 0, R + .22, X(29.5), X(30.3), .08))
    for i in range(5):                                # five rings
        x = X(45.1) + i * .95
        v.add(v.rodx(0, 0, lambda q, x=x: R - .02 + .36 * np.clip(np.minimum(q - x, x + .8 - q) / .20, 0, 1), x, x + .8, .05))
    for a, b in zip(CRACK, CRACK[1:]):                # what is left of the split, running out from under the plate
        q = [(x, (R + .02) * math.sin(t), (R + .02) * math.cos(t)) for x, t in (a, b)]
        v.cut(v.capsule(*q, .045), r=.02)
    for x in (20.6, 36.4):                            # a line of dents: it has been dropped on stairs
        v.cut(v.capsule((x, -7.0, 3.2), (x + .5, -7.1, 3.6), 2.72 if x < 30 else 2.63), r=.06)
    v.cut(v.rodx(0, 0, 2.30, 0, 60))
    return v.mesh()


CRACK = [(29.4, .86), (30.5, .82), (31.0, .92), (32.0, .87), (32.7, .97), (33.7, .95)]


def on_jacket(x, a, r=R):
    return x, r * math.sin(a), r * math.cos(a)


def patch():
    """A plate over the split, bent round the tube by eye, eight rivets."""
    x0, x1, wide = 21.4, 30.2, 2.0
    v = vol((x0 - .3, x1 + .3), (.6, 5.6), (.6, 5.6), .028)
    r, w = np.hypot(v.Y, v.Z), R * (np.arctan2(v.Y, v.Z) - PATCH_A)
    e = np.minimum(np.minimum(v.X - x0 - .10 * np.sin(w * 1.3), x1 - v.X + .12 * np.sin(w * 1.1 + 1)), np.minimum(wide - w, wide + w) + .06 * np.sin(v.X * .9))
    k = np.minimum(np.minimum(v.X - x0, x1 - v.X) + (wide - np.abs(w)) - .75, 9) * .7071                    # its corners snipped off
    v.add(v.meet(full(v, np.minimum(R + .17 - r, r - (R - .12))), full(v, np.minimum(e, k)), .05))
    for x in np.linspace(x0 + .75, x1 - .75, 4):
        for s in (1, -1):
            a = PATCH_A + s * (wide - .52) / R
            c = on_jacket(x + .05 * math.sin(x * 7 + s), a, R + .10)
            v.add(full(v, .25 - np.sqrt((v.X - np.float32(c[0])) ** 2 + (v.Y - np.float32(c[1])) ** 2 + (v.Z - np.float32(c[2])) ** 2)), r=.03)
    return v.mesh()


def lugs():
    """The blocks at its sides (MISGA0). Things bolt on to them: the left one has a filler screw waiting."""
    v = vol((X(33), X(39.6)), (-5.95, -4.0), (Z(7.9), Z(5.0)), .028)
    d = v.side(np.array(P((33.2, 5.4), (33.45, 5.2), (38.6, 5.2), (39.4, 6.4), (38.6, 7.7), (33.45, 7.7), (33.2, 7.5))))
    v.add(v.meet(full(v, np.minimum(v.Y + 5.78, -4.4 - v.Y)), d[:, None, :], .16))
    for p in (35.2, 37.0):
        v.cut(v.capsule((X(p), -5.85, Z(5.55)), (X(p), -5.85, Z(7.35)), .14), r=.05)
    return B.both(v.mesh(), (0, 0, 0))


def bottom(v, x0, x1, h, lo, hi, c=1.0, r=.14):
    """A block under the tube, its lower corners off."""
    a = np.abs(v.Y)
    d = np.minimum(np.minimum(h - a, np.minimum(v.Z - lo, hi - v.Z)), (h - lo - c - a + v.Z) * .7071)
    return v.meet(full(v, d), full(v, np.minimum(v.X - x0, x1 - v.X)), r)


def fore():
    """What the other hand holds: hard rubber between steel ribs."""
    v = vol((X(35), X(46.2)), (-2.8, 2.8), (Z(11.1), -3.6), .034)
    v.add(bottom(v, X(35.2), X(43.6), 2.55, Z(11.0), -3.8, .85, .12))
    for k in range(3):                                # finger marks worn between the ribs
        x = X(36.75 + 2.05 * k)
        for s in (1, -1):
            v.cut(v.capsule((x, s * 2.75, -3.9), (x, s * 2.75, -6.1), .24), r=.08)
        v.cut(v.capsule((x, -1.6, Z(11.0) - .14), (x, 1.6, Z(11.0) - .14), .24), r=.08)
    return v.mesh()


def ribs():
    v = vol((X(35), X(50.4)), (-3.1, 3.1), (Z(11.3), -2.6), .034)
    for i in range(4):
        v.add(bottom(v, X(35.15 + 2.05 * i), X(36.3 + 2.05 * i), 2.95, Z(11.15), -2.9, .95, .14))
    v.add(bottom(v, X(43.3), X(46.0), 2.95, Z(11.15), -2.9, .95, .14)).add(bottom(v, X(47.3), X(50.15), 2.95, Z(11.15), -2.9, .95, .14))
    v.add(v.rodx(0, -5.2, .62, X(45.5), X(47.8)))      # a bar through both blocks, seen in the gap
    for p in (44.2, 45.1, 48.2, 49.2):
        for s in (1, -1):
            v.cut(v.capsule((X(p), s * 3.03, -4.0), (X(p), s * 3.03, -5.4), .13), r=.04)
    v.cut(v.rodx(0, 0, R - .15, 0, 60))
    return v.mesh()


CONE = [(45.10, 4.80), (45.12, 5.17), (48.0, 7.76), (51.63, 7.76), (60.35, 3.02), (60.66, 2.86), (MUZZLE, 2.72)]      # a shade blunter than the old one at the very end, as the drawing is: a rocket goes out of it


def head():
    v = vol((45.0, 61.0), (-7.9, 7.9), (-7.9, 7.9), .046)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, *np.array(CONE).T), 45.05, MUZZLE, .08))
    rr = np.hypot(v.Y, v.Z)
    for x, d in ((48.18, .07), (51.42, .07), (54.6, .06), (55.0, .06)):
        rad = float(np.interp(x, *np.array(CONE).T))
        v.cut(v.meet(v.rodx(0, 0, 9, x - .07, x + .07), full(v, rr - (rad - d))), r=.02)
    for k in range(4):
        a = math.radians(90 * k)
        u, w = v.Y * math.sin(a) + v.Z * math.cos(a), v.Y * math.cos(a) - v.Z * math.sin(a)
        c = np.clip(v.X, X(57.9) + .95, X(60.0) - .75)
        v.cut(full(v, np.minimum(.98 - np.hypot(v.X - c, w), u)), r=.12)          # four ports, right through into the bore
        b = a + math.pi / 4
        u, w = v.Y * math.sin(b) + v.Z * math.cos(b), v.Y * math.cos(b) - v.Z * math.sin(b)
        v.add(v.meet(full(v, np.minimum(6.72 - u, u - 4.5)), full(v, np.minimum(.86 - np.abs(w), np.minimum(v.X - X(50.4), X(51.7) - v.X))), .10), r=.06)       # four blocks behind it
        for s in (-1, 1):                             # flats for the spanner that takes it off
            t = b + s * math.radians(22.5)
            v.cut(v.capsule((52.6, 7.85 * math.sin(t), 7.85 * math.cos(t)), (54.0, 7.15 * math.sin(t), 7.15 * math.cos(t)), .30), r=.05)
    v.cut(v.rodx(0, 0, BORE, 44, 62), r=.10)
    v.cut(v.rodx(0, 0, lambda x: BORE + .22 * ss(60.2, MUZZLE, x), 60.2, 62), r=.03)
    return v.mesh()


def bands():
    out = []
    for p in (52.25, 54.25):
        x = X(p)
        out.append(turned([(0, 7.70), (0, 7.84), (.05, 7.89), (.23, 7.89), (.28, 7.84), (.28, 7.70), (0, 7.70)], (x, 0, 0), n=128))
    return join(out)


# ================================================================ held
def grip():
    v = vol((X(12.9), X(19.8)), (-1.75, 1.75), (Z(17.15), Z(10.2)), .028)
    d = v.side(spline(GRIP, 5, closed=True))
    v.add(v.plate(d, oval(v, d, v.map(lambda x, z: 1.46 + 0 * x), 1.65, .22), r=.08))
    for i in range(9):                                # lines down the front, where fingers go
        z = Z(12.4 + .42 * i)
        k = int(np.argmin(abs(v.z - z)))
        x = float(v.x[np.nonzero(d[:, k] > 0)[0][-1]])
        v.cut(v.capsule((x, -.9, z), (x, .9, z), .06))
    v.cut(v.rody((X(13.4) + X(16.6)) / 2, Z(16.45), .22, -3, 3), r=.05)                                     # for a cord
    return v.mesh()


def pads():
    """Rubber panels, cut in diamonds. They stand where ../rocket.py's did."""
    v = vol((X(13.8), X(18.1)), (-1.80, -.9), (Z(16.4), Z(11.5)), .024)
    s = v.side(spline(GRIP, 5, closed=True))
    h = oval(v, s, v.map(lambda x, z: 1.46 + 0 * x), 1.65, .22) + .13
    d = v.side(np.array(PAD))
    v.add(v.meet(np.minimum(h[:, None, :] - np.abs(v.Y), np.abs(v.Y) - .95).astype(np.float32), full(v, d[:, None, :]), .06))
    inner = d - .22
    p = .47
    a, b = (v.X * .82 + v.Z * .57) / p, (v.X * .82 - v.Z * .57) / p
    g = np.maximum(.055 - np.abs(a - np.round(a)) * p, .055 - np.abs(b - np.round(b)) * p)                 # grooves both ways: what is left between them is the diamonds
    v.cut(np.minimum(np.minimum(full(v, g), np.abs(v.Y) - (h[:, None, :] - .075)), inner[:, None, :]).astype(np.float32), r=.02)
    return B.both(v.mesh(), (0, 0, 0))


def guard():
    g = spline(GUARD, 12)
    v = vol((X(16.5), X(24.4)), (-.6, .6), (Z(15.0), Z(10.6)), .020)
    v.add(v.plate(g, .34, r=.13, width=.46))
    v.add(v.box((X(22.6), X(24.3)), (-.5, .5), (LOW - .13, LOW + .2), r=.06), r=.12)
    return v.mesh()


def trigger():
    v = vol((X(17.6), X(19.6)), (-.5, .5), (Z(14.1), Z(10.35)), .017)
    p = spline(TRIG, 14)
    v.add(v.plate(p, .27, r=.10, width=np.interp(np.linspace(0, 1, len(p)), [0, .35, 1], [.66, .44, .28])))
    for y in (-.11, 0, .11):
        for a, b in zip(p[16:-4:3], p[19:-1:3]):
            v.cut(v.capsule((a[0] + .22, y, a[1]), (b[0] + .20, y, b[1]), .022))
    return v.mesh()


def screws():
    out = [B.both(B.screw(.29, k, a), (X(p), y, Z(q))) for p, q, y, k, a in (
        (17.0, 7.72, -5.62, 'slot', 25), (29.75, 5.3, -5.62, 'slot', -40), (29.75, 7.65, -5.62, 'slot', 80),
        (22.85, 3.22, -5.18, 'slot', 10), (34.15, 6.45, -5.78, 'hex', 0), (38.25, 6.45, -5.78, 'hex', 14), (16.3, 12.05, -1.52, 'slot', 60), (15.15, 15.75, -1.52, 'slot', -20))]
    out += [B.both(B.screw(.36, 'hex', 9), (X(10.1), -(HW + .13), Z(q))) for q in (4.0, 8.9)]
    out += [B.at(B.screw(.17, 'slot', 55), (X(36.1), -5.78, Z(6.45)), mirror=True)]                       # filled holes: the left lug,
    out += [B.at(B.screw(.17, 'slot', a), (x, 0, Z(1.0) - .07), (-90, 0, 0)) for x, a in ((X(16.0), 15), (X(18.3), 70))]      # the sight's foot,
    out += [B.at(B.screw(.17, 'slot', a), (x, 0, Z(11.15)), (90, 0, 0)) for x, a in ((X(44.0), 30), (X(45.3), -50))]          # the block under it
    out += [B.at(B.screw(.21, 'slot', a), (-15.65, y, 7.07), (-90 - math.copysign(7.7, y), 0, 0)) for y, a in ((-.95, 20), (.95, -65))]        # the gate's
    return join(out)


def leaf():
    """The spring that drops into the rim's notches: a strip of steel on the shield's left cheek."""
    a = math.radians(108)
    v = vol((-18.2, -15.0), (5.3, 7.2), (-3.6, -.6), .024)
    rr = np.hypot(v.Y, v.Z)
    t = np.arctan2(v.Y, v.Z) - a
    v.add(v.meet(full(v, np.minimum(6.92 + .02 * np.sin(v.X * 3) - rr, rr - 6.72)), full(v, np.minimum(np.minimum(v.X + 17.55, -15.05 - v.X), .52 - np.abs(t * 6.8))), .05))
    v.add(full(v, .30 - np.sqrt((v.X + 15.5) ** 2 + (v.Y - 6.72 * math.sin(a)) ** 2 + (v.Z - 6.72 * math.cos(a)) ** 2)), r=.03)
    return v.mesh()


# ================================================================ a rocket. x = 0 is its tail; 17 cm of it. The one that is loaded is the same one, as far as the drum's front goes
FIN = 45


def tail(x0=0.0, z0=0.0):
    v = vol((-.05, 4.3), (-2.2, 2.2), (-2.2, 2.2), .022)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [.5, .62, 2.3, 3.5, 3.9, 4.3], [1.22, 1.30, 1.36, 1.86, 1.92, 1.92]), .5, 4.2, .04))
    for k in range(4):
        a = math.radians(FIN + 90 * k)
        u, w = v.Y * math.sin(a) + v.Z * math.cos(a), v.Y * math.cos(a) - v.Z * math.sin(a)
        d = np.minimum(np.minimum(2.07 - u, u - .9), np.minimum(v.X - .06 - .35 * np.maximum(0, 1.5 - u), (3.55 - v.X) * .75 - (u - 1.45)))
        v.add(v.meet(full(v, d), full(v, .105 - np.abs(w)), .035), r=.05)
        v.add(v.meet(full(v, np.minimum(1.50 - u, u - .9)), full(v, np.minimum(.27 - np.abs(w), np.minimum(v.X - .62, 2.5 - v.X))), .05), r=.05)      # its root, riveted on
        for x in (.95, 2.1):
            for s in (1, -1):
                y, z = 1.40 * math.sin(a) + s * .19 * math.cos(a), 1.40 * math.cos(a) - s * .19 * math.sin(a)
                v.add(v.capsule((x, y, z), (x + .01, y, z), .065))
    v.cut(v.meet(v.rodx(0, 0, 9, 3.96, 4.06), full(v, np.hypot(v.Y, v.Z) - 1.86)))
    v.cut(v.rodx(0, 0, 1.06, -1, .60), r=.03)
    m, f, c = v.mesh()
    return B.at((m, f, c), (x0, 0, z0))


def nozzle(x0=0.0, z0=0.0):
    """Turned, and black inside; a paper disc the fire goes through sits down in the throat."""
    p = [(.75, 1.04), (.10, 1.10), (.02, 1.08), (-.02, 1.02), (-.02, .95), (.10, .88), (.45, .70), (.85, .50), (1.15, .42), (1.30, .42), (1.32, 0)]
    return turned(p, (x0, 0, z0), n=64)


def motor(x0=0.0, z0=0.0):
    r = 1.92
    p = [(4.15, 0), (4.15, r), (4.75, r), (4.80, r - .06), (4.92, r - .06), (4.97, r)] + [(x, r) for x in np.arange(5.4, 10.0, .45)] + [(10.05, r), (10.10, r - .07), (10.24, r - .07), (10.29, r), (10.72, r), (10.72, 0)]
    return turned(p, (x0, 0, z0), n=72)


OGIVE = [(10.70, 1.70), (11.02, 1.70), (11.08, 1.86), (11.16, 1.92), (11.9, 1.92), (12.7, 1.84), (13.5, 1.66), (14.3, 1.38), (15.0, 1.06), (15.5, .84), (15.62, .82)]


def ogive(x0=0.0):
    p = spline(OGIVE[4:], 6)
    return turned([(10.70, 0)] + OGIVE[:4] + [tuple(q) for q in p] + [(15.62, 0)], (x0, 0, 0), n=96)


def fuze(x0=0.0):
    v = vol((15.5, 17.05), (-1.0, 1.0), (-1.0, 1.0), .014)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [15.55, 15.62, 15.95, 16.0, 16.3, 16.75, 16.93, 17.0], [.80, .84, .84, .66, .62, .44, .30, .16]), 15.55, 17.0, .02))
    for k in range(20):
        a = 2 * math.pi * k / 20
        v.cut(v.capsule((15.68, .87 * math.sin(a), .87 * math.cos(a)), (15.90, .87 * math.sin(a), .87 * math.cos(a)), .055))
    v.cut(v.box((16.80, 18), (-.05, .05), (-2, 2)))
    v.cut(v.rody(16.13, 0, .085, -2, 2), r=.02)       # what the wire goes through
    return B.at(v.mesh(), (x0, 0, 0))


def wire(x0=0.0):
    """Two strands twisted, from the fuze to an eye on the warhead: whoever arms it has to break them."""
    rad = lambda x: float(np.interp(x, *np.array(OGIVE + [(15.95, .84), (16.0, .66), (16.13, .64)]).T))
    a0 = math.radians(62)
    out, ends = [], []
    t = np.linspace(0, 1, 70)
    for s in (0, math.pi):
        pts = []
        for q in t:
            x = 16.13 - 2.63 * q
            r = max(rad(x), rad(min(16.13, x + .15)), rad(max(12, x - .15))) + .075
            a = a0 + .55 * math.sin(q * math.pi) * .35
            tw = s + q * 34
            r += .036 * math.cos(tw)
            a += .036 * math.sin(tw) / max(r, .5)
            pts.append((x, r * math.sin(a), r * math.cos(a)))
        out.append(B.tube(np.array(pts), .030, 6))
        ends.append(pts)
    th = np.linspace(a0, a0 + 2 * math.pi, 40)            # once round the fuze's neck
    out.append(B.tube(np.c_[np.full(40, 16.13), .70 * np.sin(th), .70 * np.cos(th)], .030, 6))
    x, r, u = 13.48, rad(13.48) + .03, np.linspace(0, 2 * math.pi, 24, endpoint=False)       # the eye it is made fast to
    out.append(B.tube(np.c_[x + .13 * np.cos(u), (r + .11 * np.sin(u)) * math.sin(a0), (r + .11 * np.sin(u)) * math.cos(a0)], .035, 8, close=True))
    return B.at(join(out), (x0, 0, 0))


def seal(x0=0.0):
    """Lead, crimped over the two ends and pressed with a number."""
    v = vol((-.42, .42), (-.35, .35), (-.42, .42), .014)
    v.add(v.rody(0, 0, .31, -.11, .11, .05))
    v.add(v.capsule((-.36, 0, 0), (.36, 0, 0), .085), r=.05)
    v.cut(v.meet(v.rody(0, 0, .22, -.5, -.085), full(v, .5 - np.abs(v.X))), r=.02)
    for k in (-.08, .08):
        v.add(v.box((k - .025, k + .025), (-.105, -.05), (-.12, .12)))
    a, x = math.radians(68), 14.55
    r = float(np.interp(x, *np.array(OGIVE).T)) + .20
    m = B.at(v.mesh(), (0, 0, 0), (0, 0, 0))
    q, f, c = m                                         # its face (-y) turned outward, its length along the slope
    out = np.array([0, math.sin(a), math.cos(a)])
    side = np.cross(out, (1.0, 0, 0))
    lean = math.atan2(-.42, 1)
    al = np.array([math.cos(lean), 0, 0]) + out * math.sin(lean)
    no = out * math.cos(lean) - np.array([math.sin(lean), 0, 0])
    M = np.array([al, -no, np.cross(al, -no)])
    return ((q @ M + (x + x0, *(out * r)[1:])).astype(np.float32), f, c)


def build():
    out = dict(drum=drum(), rim=rim(), sleeve=sleeve(), arbor=arbor(), shield=shield(), leaf=leaf(), receiver=receiver(), liner=liner(), frame=frame(), slab=slab(), sight=sight(), dots=dots(), loop=loop(),
               jacket=jacket(), patch=patch(), lugs=lugs(), fore=fore(), ribs=ribs(), head=head(), bands=bands(), grip=grip(), pads=pads(), guard=guard(), trigger=trigger(), screws=screws())
    out.update(htail=tail(D0), hnozzle=nozzle(D0), hmotor=motor(D0), hogive=ogive(D0), hfuze=fuze(D0), hwire=wire(D0), hseal=seal(D0))
    out.update(mtail=tail(LOADED, RC), mnozzle=nozzle(LOADED, RC), mmotor=motor(LOADED, RC))
    return out


MADE = dict(drum=('ground', 34000), rim=('blued', 7000), sleeve=('brass', 5000), arbor=('steel', 3000), shield=('blued', 11000), leaf=('steel', 900), receiver=('blued', 44000), liner=('steel', 6000), frame=('steel', 7000), slab=('steel', 9000),
            sight=('blued', 6500), dots=('white_paint', 400), loop=('blued', 3500), jacket=('blued', 26000), patch=('steel', 5000), lugs=('blued', 5000), fore=('ebonite', 6500), ribs=('steel', 12000), head=('blued', 30000),
            bands=('steel', 2600), grip=('blued', 8000), pads=('ebonite', 15000), guard=('blued', 3000), trigger=('steel', 2200), screws=('steel', 15000),
            htail=('olive_paint', 7000), hnozzle=('steel', 1300), hmotor=('olive_paint', 1900), hogive=('orange_paint', 4500), hfuze=('brass', 4500), hwire=('steel', 4500), hseal=('lead', 1500),
            mtail=('olive_paint', 7000), mnozzle=('steel', 1300), mmotor=('olive_paint', 1900))

# ---- in the game
MOUNTS = dict(muzzle=(MUZZLE + .02, 0, 0), top=(X(17.15), 0, Z(1.0) - .07), side=(X(36.1), 5.78, Z(6.45)), under=(X(44.65), 0, Z(11.15)), stock=(D0 - .12, 0, 0), charm=(X(10.1), HW + .13, Z(7.4)))
_I = [1, 0, 0, 0, 1, 0, 0, 0, 1]
SAME = {m: [h, _I, [LOADED - D0, 0, RC]] for m, h in (('mtail', 'htail'), ('mnozzle', 'hnozzle'), ('mmotor', 'hmotor'))}


def dim(part, p):
    """How much of the picture a place is worth. (p is one piece of the picture at a time)"""
    r = np.hypot(p[:, 1], p[:, 2])
    span = np.ptp(p, 0)
    if part not in ('htail', 'ribs', 'slab', 'frame') and max(span[1:]) > 4.5 and np.ptp(r) < .75 and (span[0] < .5 or np.ptp(r) / max(span[0], 1e-3) > .55) and np.median(r) > 2.6:
        return np.full(len(p), .20)                  # a hoop seen end on, the wall of a groove: a hair of metal in a big empty square
    if part in ('receiver', 'shield') and span[0] < .25 and max(span) > 9:
        return np.full(len(p), .22)                  # their flat ends, and the walls of the lines round them
    if part in ('hmotor', 'htail', 'sleeve', 'hogive') and span[0] < .30 and max(span) > 2.6:
        return np.full(len(p), .25)                  # the same on a rocket: joints nobody sees into
    if part[1:] in ('motor', 'ogive') and span[0] < .02:
        return np.full(len(p), .10)
    if part in ('receiver', 'jacket', 'head') and (p[:, 2] < -3.4).all() and (part != 'receiver' or (p[:, 2] < -5.2).all() and np.median(p[:, 2]) < -6.4) and np.median(r) > 4:
        return np.full(len(p), .62)                  # its belly
    if part == 'sleeve' and np.median(np.hypot(p[:, 1] + RC * math.sin(2 * math.pi * SLEEVE / 5), p[:, 2] - RC * math.cos(2 * math.pi * SLEEVE / 5))) > RB + .06 and span[0] > 3:
        return np.full(len(p), .06)                  # let into the steel
    if part in ('drum', 'rim', 'sleeve'):
        a = np.arctan2(-p[:, 1], p[:, 2])
        k = np.round(a / (2 * math.pi / 5)) * (2 * math.pi / 5)
        c = np.hypot(p[:, 1] + RC * np.sin(k), p[:, 2] - RC * np.cos(k))
        deep = (c < RB + .04) & (p[:, 0] > D0 + .4)
        front = p[:, 0] > (DF - .06 if part == 'rim' else D0 + 9.85)
        return np.where((front | ((part == 'rim') & (p[:, 0] < D0 + 9.98))) | (r < 1.0), .10, np.where(deep, .28, 1.0))
    if part == 'liner':
        return np.where((r < 2.2) & (p[:, 0] > 5), .14, np.where(p[:, 0] > 13, .05, .20))
    if part == 'receiver':
        inside = (np.abs(p[:, 1]) < HW - .30) & (p[:, 2] < TOP - .40) & (p[:, 2] > LOW + .30)
        return np.where(inside | (p[:, 0] < -14.95), .14, 1.0)
    if part == 'shield':
        return np.where((p[:, 0] > -15.05) | ((r < 6.3) & (p[:, 0] < DF + .2)), .22, 1.0)
    if part == 'jacket':
        return np.where((r < 3) | (p[:, 0] < 14.0) | (p[:, 0] > 46.2), .05, .95)
    if part == 'head':
        return np.where(p[:, 0] < 45.2, .1, np.where(r < 2.2, .30, .92))
    if part == 'ribs' and span[0] < .15 and max(span) > 3:
        return np.full(len(p), .55)                  # between the ribs
    if part == 'patch':
        return np.where(r < R + .01, .1, 1.0)
    if part in ('frame', 'slab', 'lugs'):
        return np.where(np.abs(p[:, 1]) < (HW + .02 if part != 'lugs' else 4.6), .12, 1.0)
    if part in ('fore', 'ribs'):
        return np.where(p[:, 2] > -3.8, .3, 1.0)
    if part == 'grip':
        return np.where(p[:, 2] > LOW + .1, .1, 1.0)
    if part == 'pads':
        return np.where(np.abs(p[:, 1]) < 1.0, .1, 1.0)
    if part == 'sight':
        return np.where(p[:, 2] < TOP + .02, .1, 1.0)
    if part == 'arbor':
        return np.where((p[:, 0] > D0) | (r < .45), .15, 1.0)
    return np.ones(len(p))


if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t = time.time()
    json.dump(dict(parts=MADE, pack='plain', sky='gun', same=SAME), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build())
    print('%.0f s' % (time.time() - t))
