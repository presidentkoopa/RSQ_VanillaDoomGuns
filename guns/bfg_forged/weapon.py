"""Doom's BFG 9000, forged. The biggest thing he owns: it should feel dangerous asleep.

Traced from BFUGA0 (61 x 36, its side) and held to BFGGA0, BFGGB0 and BFGGC0 (from behind and above). The same drawing board as ../bfg.py: 1.55 cm a pixel, x = 0 at the
trigger, z = 0 on the bore, y to its left.

    python weapon.py [coarse]        parts.npz, weapon.json.   coarse=2: twice as rough, for a look

What is new and why it is there:
  throat     open for 34 cm. The black slats are a cage round one long winding; six teeth stand round the hole at the back of it, and through the hole is the rotor, and through the rotor the eye.
  rotor      turns when he pulls, and when he drags a palm along the gun. Seen from the front, and from the side between the four bright bands: those gaps go right in.
  patch      it burst once, low on the right. The hole is under a piece of a hazard door, riveted on (the brown striped thing on the right of BFGGA0); the crack that ran on from it was stopped
             with a drilled hole, as cracks are.
  arms       the two shoulder arms of the pickup stand up on the floor. In the hand they lie folded in the channels down the sides of the tail."""
import json
import math
import os
import sys
from types import SimpleNamespace as NS

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from forge2.forged.kit import bin as B  # noqa: E402
from forge2.forged.kit.solids import Vol, join, save, spline, turned  # noqa: E402

S = 1.55
X = lambda p: (p - 29.9) * S
Z = lambda q: (25 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
ROUGH = 1.0
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
HW = 5.4                                        # half the body
HEAD, LO, HI = 7.6, Z(33), Z(17.7)              # the head: half its width, its bottom, its top
MUZZLE = X(61)
BORE, WALL = 4.45, 4.95                         # the round part of the throat, behind the teeth
FLOOR = 13.8                                    # where the throat ends
SLATS = [(X(51.75 + i * 1.95), X(52.75 + i * 1.95)) for i in range(5)]
BANDS = [(X(39.85 + i * 2.05), X(41.0 + i * 2.05)) for i in range(4)]
GAPS = [(a[1], b[0]) for a, b in zip(BANDS, BANDS[1:] + [(X(47.9), 0)])]
WING = 7.9                                      # how far out the shoulders stand
LAMP = (X(15.6), 3.35, 7.72)                    # the oval lamps of BFGGB0: the middle of the glass's top
BARS = [(px + d, y) for px in (25.4, 32.6) for d in (0, .9) for y in (1, -1)]       # the red bars, in pixels
BAR_TOP = Z(15.9) + .12
BALL = (X(26.6), HW + .34, Z(20.55))            # the round red one on each side
PATCH = P((27.35, 22.75), (32.35, 22.45), (32.6, 26.25), (30.2, 26.75), (27.15, 26.5))
CRACK = P((31.2, 22.6), (31.55, 21.9), (31.3, 21.3), (31.75, 20.7), (31.6, 20.15))


def vol(x, y, z, vox):
    return Vol(x, y, z, vox * ROUGH * 1.2)      # (a metre of gun: finer than this is finer than its picture)


def of(v, d):
    return np.broadcast_to(d, v.F.shape)


def seen(v, pts):
    """How far inside an outline in (y, z) each place is: what is seen from the front."""
    return Vol.side(NS(x=v.y, z=v.z, vox=v.vox), np.array(list(pts) + [pts[0]]))[None]


def above(v, pts):
    """The same for an outline in (x, y), seen from above."""
    return Vol.side(NS(x=v.x, z=v.y, vox=v.vox), np.array(list(pts) + [pts[0]]))[:, :, None]


def along(v, d, x0, x1, e=.0):
    return v.meet(of(v, d), of(v, np.minimum(v.X - x0, x1 - v.X)), e)


def rodz(v, x, y, r, z0, z1, e=.0):
    rr = np.asarray(r(v.z), np.float32)[None, None, :] if callable(r) else np.float32(r)
    return v.meet(of(v, rr - np.hypot(v.X - np.float32(x), v.Y - np.float32(y))), of(v, np.minimum(v.Z - z0, z1 - v.Z)), e)


def boxy(h, lo, hi, top, low):
    return [(-h + low, lo), (h - low, lo), (h, lo + low), (h, hi - top), (h - top, hi), (-h + top, hi), (-h, hi - top), (-h, lo + low)]


def dome(h=HEAD, lo=LO, hi=HI, low=.9, rise=5.6, square=2.35, n=40):
    top = [(h * np.sign(np.cos(a)) * abs(np.cos(a)) ** (2 / square), hi - rise + rise * abs(np.sin(a)) ** (2 / square)) for a in np.linspace(0, np.pi, n)]
    return [(-h + low, lo), (h - low, lo), (h, lo + low)] + [tuple(p) for p in top] + [(-h, lo + low)]


def oval(v, d, half, soft, flat=0.0, power=2.3):
    t = 1 - np.clip(d / soft, 0, 1)
    return (half * (flat + (1 - flat) * np.sqrt(np.clip(1 - t ** power, 0, 1)))).astype(np.float32)


def slot(x0, x1, q0, q1):
    """A slot with round ends, in pixels."""
    a, b = np.array(P((x0, q0), (x1, q1)))
    r = min(abs(b - a)) / 2 * .98
    c, h = (a + b) / 2, abs(b - a) / 2 - r
    t = np.linspace(0, 2 * np.pi, 41)[:-1]
    return [(c[0] + np.sign(np.cos(k)) * h[0] + r * np.cos(k), c[1] + np.sign(np.sin(k)) * h[1] + r * np.sin(k)) for k in t]


def out(v, sg):
    """How far out to one side."""
    return sg * v.Y


# ================================================================ pale: what the makers painted
def tail():
    """The deck behind, and a shoulder at each side with a channel in it for the folded arm."""
    v = vol((X(.9), X(19.9)), (-WING - .2, WING + .2), (Z(24.8), Z(18.9)), .046)
    v.add(v.plate(np.array(P((1.1, 21.5), (3.7, 20.65), (18.6, 20.1), (19.6, 24.6), (1.1, 24.6), (1.1, 21.5))), HW - .5, r=.38))
    wing = v.side(spline(P((2.4, 21.3), (3.3, 20.55), (13.0, 20.02), (14.9, 20.75), (16.2, 21.7), (16.2, 23.3), (15.4, 23.62), (3.2, 23.7), (2.4, 23.1)), 3, closed=True))[:, None, :]
    shoulder = above(v, [(X(2.3), 4.6), (X(2.3), WING - .9), (X(3.4), WING), (X(12.6), WING), (X(15.6), WING - 1.5), (X(16.3), 4.6)])
    for sg in (1, -1):
        s = shoulder if sg > 0 else shoulder[:, ::-1]
        v.add(v.meet(v.meet(of(v, wing), of(v, s), .34), of(v, out(v, sg) - 4.5)), r=.10)
        # the channel, and the slit along the inside of the shoulder
        v.cut(v.box((X(1), X(19)), tuple(sorted((sg * 5.75, sg * 12))), (Z(22.98), Z(21.08)), r=.10), r=.06)
        v.cut(v.box((X(3.3), X(14.0)), tuple(sorted((sg * 4.62, sg * 4.94))), (Z(21.2), 12)), r=.05)
        # a low pad in front of the slats, slats, and the seat of the lamp
        v.add(v.box((X(10.9), X(13.3)), tuple(sorted((sg * 2.1, sg * 4.3))), (Z(21), Z(19.88)), r=.12), r=.12)
        for i in range(4):
            v.cut(v.box((X(4.5 + i * 1.5), X(5.3 + i * 1.5)), tuple(sorted((sg * 1.75, sg * 4.2))), (Z(21.6), 12), r=.12), r=.06)
        v.cut(rodz(v, LAMP[0], sg * LAMP[1], 1.5, Z(21.2), 12))
    # the three cornered plate, and the socket in it: a real one, with its pins at the bottom
    pl = above(v, [(X(14.2), 0), (X(15.2), 1.35), (X(18.7), 1.75), (X(18.7), -1.75), (X(15.2), -1.35)])
    v.add(v.meet(of(v, pl), of(v, np.minimum(v.Z - Z(21), Z(19.55) - v.Z)), .12), r=.12)
    v.cut(rodz(v, X(16.6), 0, 1.30, Z(21.9), 12), r=.04)
    # behind: vents that go in, with a baffle across them
    for i in range(5):
        y = -3.2 + i * 1.6
        v.cut(v.box((X(0), X(3.6)), (y - .42, y + .42), (Z(23.95), Z(21.95)), r=.16), r=.07)
    v.add(v.box((X(2.0), X(2.25)), (-4.2, 4.2), (Z(23.1), Z(22.85))))
    # a groove round the deck, where the casting was made in two
    v.cut(v.meet(of(v, .035 - np.abs(v.Z - Z(23.95))), of(v, np.minimum(X(17.8) - v.X, 5.2 - np.abs(v.Y)))))
    return v.mesh()


def main_box():
    v = vol((X(17.8), X(39.4)), (-HW - .45, HW + .45), (Z(27.2), Z(17.8)), .050)
    v.add(v.plate(np.array(P((18, 18), (37.3, 18), (37.3, 20.8), (39.2, 20.8), (39.2, 27), (19.3, 27), (19.3, 24.6), (18, 24.2), (18, 18))), HW, r=.42))
    let = v.side(np.array(P((19.8, 19.2), (32.8, 19.2), (32.8, 26.3), (19.8, 26.3), (19.8, 19.2))))[:, None, :]
    v.cut(v.meet(of(v, let), of(v, np.abs(v.Y) - (HW - .20)), .0), r=.06)
    bead = v.side(np.array(slot(33.35, 33.95, 18.9, 26.7) + slot(33.35, 33.95, 18.9, 26.7)[:1]))[:, None, :]
    v.add(v.meet(of(v, bead), of(v, HW + .14 - np.abs(v.Y)), .10), r=.08)
    v.cut(v.meet(of(v, .035 - np.abs(v.X - X(35.0))), of(v, np.minimum(np.abs(v.Y) - (HW - .08), Z(20.9) - v.Z))))              # where the front half is joined on
    for x0, x1, q0, q1 in ((36.6, 37.5, 22.9, 25.6), (20.35, 21.25, 21.2, 23.6)):
        s = v.side(np.array(slot(x0, x1, q0, q1) + slot(x0, x1, q0, q1)[:1]))[:, None, :]
        v.cut(v.meet(of(v, s), of(v, np.abs(v.Y) - (HW - (.55 if x0 > 30 else .75)))), r=.07)                                     # sunk slots, with something dark in them
    rib = v.side(np.array(slot(28.6, 32.0, 23.5, 25.0) + slot(28.6, 32.0, 23.5, 25.0)[:1]))[:, None, :]
    v.add(v.meet(of(v, rib), of(v, np.minimum(v.Y, HW + .02 - v.Y)), .15), r=.10)                                                # a pressed rib on the left; the patch has the right
    for sg in (1, -1):
        v.cut(v.rody(BALL[0], BALL[2], 1.80, *sorted((sg * (HW - 1.1), sg * 9))))
        v.add(v.meet(v.rody(BALL[0], BALL[2], 2.5, *sorted((sg * 4.0, sg * (HW - .06))), .10), of(v, np.hypot(v.X - BALL[0], v.Z - BALL[2]) - 1.80)), r=.08)
        for px, q in SCREWS:
            v.cut(v.rody(X(px), Z(q), .36, *sorted((sg * (HW - (.26 if px < 33 else .07)), sg * 9))), r=.03)
    # it burst: the crack that ran on from under the patch, and the hole drilled to stop it
    for a, b in zip(CRACK, CRACK[1:]):
        v.cut(v.capsule((a[0], -(HW - .20), a[1]), (b[0], -(HW - .20), b[1]), .065))
    v.cut(v.rody(*CRACK[-1], .17, -9, -(HW - .8)), r=.03)
    v.cut(v.rodx(0, 0, WALL + .02, FLOOR - 1.0, 40), r=.04)
    v.cut(v.box((X(20), X(33)), (-3.6, 3.6), (Z(26), Z(19.5)), r=.3))                                                            # hollow: nobody sees it, and it is not drawn
    return v.mesh()


SCREWS = ((20.6, 19.95), (35.9, 19.2), (38.35, 21.75), (35.9, 26.1), (20.6, 25.4), (32.2, 19.95))


def top():
    """The two long plates on top, the tongues beside them, and the blocks in front."""
    v = vol((X(21.8), X(51.3)), (-3.4, 3.4), (Z(20.8), Z(15.7)), .042)
    v.add(v.box((X(22), X(30.4)), (-2.6, 2.6), (Z(18.1), Z(17.05)), r=.14))
    v.add(v.plate(np.array(P((22.2, 17.4), (24.1, 15.9), (35.1, 15.9), (35.1, 18.0), (22.2, 18.0), (22.2, 17.4))), 2.05, r=.24), r=.06)
    v.add(v.plate(np.array(P((36.1, 15.9), (46.2, 15.9), (46.2, 17.4), (36.1, 17.4), (36.1, 15.9))), 2.05, r=.24))
    v.add(v.box((X(34.8), X(47.6)), (-1.75, 1.75), (Z(18), Z(16.35)), r=.08))
    for sg in (1, -1):
        yy = lambda a, b: tuple(sorted((sg * a, sg * b)))
        v.add(v.box((X(38), X(45)), yy(1.9, 3.15), (Z(19.8), Z(17.95)), r=.14))
        v.add(v.box((X(40.4), X(43.2)), yy(1.7, 2.7), (Z(18.2), Z(16.9)), r=.11), r=.08)
        v.add(v.box((X(47.4), X(51.1)), yy(.24, 2.25), (Z(19.2), Z(15.95)), r=.26))
        for px in (48.55, 50.35):
            v.add(v.rody(X(px), Z(18.4), .74, *yy(1.6, 2.36), .08), r=.05)
        for i in range(3):                      # slits that go in
            v.cut(v.box((X(37.2 + i * 1.6), X(38.1 + i * 1.6)), yy(.42, 1.58), (Z(16.9), 20), r=.15), r=.05)
    v.add(v.box((X(47.4), X(51.1)), (-.4, .4), (Z(19.2), Z(17.6))))
    for px, sg in BARS:                         # beds for the red bars
        v.cut(v.box((X(px) - .07, X(px + .55) + .07), (sg * 1.25 - .62, sg * 1.25 + .62), (Z(16.5), 20), r=.10), r=.04)
    e = lambda y: 1.0 - np.hypot((v.X - X(29.5)) / 1.62, (v.Y - y) / .98)
    v.cut(v.meet(of(v, np.maximum(e(.92), e(-.92)) * 1.1), of(v, v.Z - Z(16.6))), r=.05)
    for x in FILL:
        v.cut(rodz(v, x, 0, .27, Z(15.9) - .02, 20))
    return v.mesh()


FILL = (X(31.9), X(34.4))                       # the filler screws, where a sight goes one day


def column():
    """The bright post in front of the bands, all the way round."""
    x0, x1 = X(47.9), X(50.35)
    v = vol((x0 - .1, x1 + .1), (-HW - .1, HW + .1), (Z(27.3), Z(20.4)), .044)
    v.add(along(v, seen(v, boxy(HW - .05, Z(27.1), Z(20.6), 1.1, 1.1)), x0, x1, .24))
    v.cut(v.meet(of(v, .05 - np.abs(v.X - (x0 + 1.2))), of(v, np.abs(v.Y) - HW + .16)))
    v.cut(v.rodx(0, 0, WALL + .03, x0 - 1, x1 + 1))
    return v.mesh()


# ================================================================ black
def frame():
    v = vol((X(1.0), X(51.6)), (-3.2, 3.2), (Z(31.3), Z(24.1)), .050)
    line = P((1.2, 24.3), (51.0, 24.3), (51.0, 31), (30.4, 31), (30.4, 28.9), (18.2, 28.9), (17, 30), (12.2, 30), (7.8, 26.1), (1.2, 26.1), (1.2, 24.3))
    v.add(v.plate(np.array(line), 3.0, r=.30))
    for px, w, q0, q1 in ((14.0, 2.3, 26.2, 29.6), (11.2, 1.9, 26.2, 28.4)):                                                     # the two boxes under the tail
        v.add(v.box((X(px), X(px + w)), (-3.3, 3.3), (Z(q1), Z(q0)), r=.16), r=.06)
    for sg in (1, -1):                          # a long hollow down each side, and lightening holes with their edges turned
        v.cut(v.box((X(31.0), X(37.0)), tuple(sorted((sg * 2.62, sg * 9))), (Z(30.2), Z(27.9)), r=.5), r=.08)
        for px in (32.3, 34.0, 35.7):
            v.cut(v.rody(X(px), Z(29.05), .78, *sorted((sg * 1.7, sg * 9))), r=.08)
        v.cut(v.box((X(3), X(7.2)), tuple(sorted((sg * 2.75, sg * 9))), (Z(25.8), Z(25.0)), r=.3), r=.06)
    for i in range(4):
        v.cut(v.box((X(18.9 + i * 1.5), X(19.7 + i * 1.5)), (-1.9, 1.9), (Z(31), Z(28.3)), r=.2), r=.06)
    v.cut(v.rodx(0, 0, WALL + .02, FLOOR - 1.0, 40))
    v.cut(v.box((X(29.2), X(30.3)), (-.42, .42), (Z(31), Z(27.4)), r=.08), r=.04)                                              # the trigger's
    v.cut(rodz(v, X(48.6), 0, .33, Z(31.4), Z(30.96)))
    return v.mesh()


def chamber():
    """What the four bands are wrapped round: the throat's round part, with windows in it."""
    x1 = X(50.7)
    v = vol((FLOOR - 1.0, x1 + .1), (-5.1, 5.1), (-5.1, Z(20.6)), .044)
    v.add(v.rodx(0, 0, WALL, FLOOR - .9, x1, .08))
    v.add(along(v, seen(v, boxy(HW - .75, Z(27.0), Z(20.8), .9, .9)), X(39.3), X(48.5)))
    v.cut(v.rodx(0, 0, BORE, FLOOR, x1 + 1), r=.05)
    for a, b in GAPS[:3] + [(GAPS[3][0], GAPS[3][1] + .1)]:
        for sg in (1, -1):
            v.cut(v.box((a + .06, b - .06), tuple(sorted((sg * 2, sg * 9))), (-2.75, 3.2), r=.25), r=.05)
            v.cut(v.box((a + .06, b - .06), tuple(sorted((sg * 4.2, sg * 9))), (3.7, 5.6), r=.25), r=.05)
    # its floor: a dished plate, ribbed, with the seat of the eye
    v.add(v.meet(v.rodx(0, 0, 2.5, FLOOR - .5, FLOOR + .55, .12), of(v, np.hypot(v.Y, v.Z) - 1.55)), r=.10)
    for k in range(12):
        a = math.radians(30 * k)
        v.add(v.capsule((FLOOR, 2.6 * math.sin(a), 2.6 * math.cos(a)), (FLOOR + .05, 4.4 * math.sin(a), 4.4 * math.cos(a)), .16), r=.08)
    for x in np.arange(BANDS[0][0] + .3, x1 - 1.0, 1.0):                                                                          # turned, not smooth
        v.cut(v.meet(of(v, .07 - np.abs(v.X - x)), of(v, np.minimum(np.hypot(v.Y, v.Z) - BORE + .5, BORE + .09 - np.hypot(v.Y, v.Z)))))
    return v.mesh()


def head():
    """A cage of slats round the winding."""
    x0, x1 = X(50.75), X(60.2)
    v = vol((x0 - .1, x1 + .1), (-HEAD - .3, HEAD + .3), (LO - .1, HI + .3), .056)
    d = seen(v, dome())
    skin = np.minimum(d, .62 - d)
    v.add(along(v, skin, x0, x1, .10))
    ends = [x0 + .62] + [k for s in SLATS for k in s] + [x1]
    for a, b in [(ends[i], ends[i + 1]) for i in range(0, len(ends) - 1, 2)]:
        if b - a < .3:
            continue
        g = np.minimum(np.minimum(v.X - a, b - v.X), np.maximum(np.minimum(v.Z - Z(22.1), np.abs(v.Y) - 1.15), np.minimum(v.Z - Z(30.0), Z(26.2) - v.Z)))
        v.cut(of(v, np.minimum(g, .9 - d)), r=.09)
    # bars across the slats, and the dark run between the two racks
    for q0, q1 in ((22.15, 23.05), (25.25, 26.15), (30.05, 31.1)):
        v.add(along(v, np.minimum(np.minimum(d + .17, .5 - d), np.minimum(v.Z - Z(q1), Z(q0) - v.Z)), x0 + .1, x1 - .05, .09), r=.05)
    v.cut(of(v, np.minimum(np.minimum(np.minimum(v.X - x0 - .8, x1 - .9 - v.X), .30 - d), np.minimum(v.Z - Z(25.2) - .06, Z(23.1) - .06 - v.Z))), r=.05)
    v.add(along(v, np.minimum(np.minimum(d + .16, .5 - d), np.minimum(1.12 - np.abs(v.Y), v.Z)), x0 + .1, x1, .10), r=.05)
    v.add(along(v, np.minimum(np.minimum(d, 1.55 - d), Z(31.75) - v.Z), x0, x1, .10), r=.10)                                     # the block along the bottom
    for z0, z1 in ((3.5, 4.5), (-7.7, -6.7)):   # keepers: rails that hold the winding off the slats
        v.add(along(v, np.minimum(np.minimum(d - .5, 1.58 - d), np.minimum(np.minimum(v.Z - z0, z1 - v.Z), np.abs(v.Y) - 4)), x0, x1, .06))
    v.add(along(v, np.minimum(np.minimum(d - .5, 1.58 - d), np.minimum(.8 - np.abs(v.Y), v.Z)), x0, x1, .06))
    # where it has been: put down hard, dragged, and something with claws. Four marks, no two alike
    for a, b, r in (((36.6, -HEAD - .12, -9.6), (41.6, -HEAD - .14, -10.3), .10), ((42.3, HEAD + .20, Z(25.7) + .3), (45.9, HEAD + .16, Z(25.7) - .5), .13), ((44.9, HEAD + .10, Z(30.6) + .4), (46.4, HEAD + .20, Z(30.6) - .3), .09), ((38.5, 2.6, HI + .1), (39.6, 4.0, HI - .5), .14)):
        v.cut(v.capsule(a, b, r))
    return v.mesh()


def rim():
    """The lips: thick, burnt brown, bitten."""
    x0, x1 = X(59.95), MUZZLE
    v = vol((x0 - .1, x1 + .1), (-HEAD - .35, HEAD + .35), (LO - .25, HI + .35), .046)
    d = seen(v, dome(HEAD + .16, LO - .02, HI + .16, 1.1))
    v.add(along(v, d, x0, x1, .20))
    inner = d - 1.50 + .55 * ss(x1 - .9, x1, v.X)
    v.cut(of(v, inner), r=.05)
    v.cut(of(v, np.minimum(.055 - np.abs(v.X - x0 - .62), .10 - d)))
    r = np.random.default_rng(9)
    P_ = dome(HEAD + .12, LO, HI + .12, 1.1)
    for k, s in ((6, .30), (13, .20), (19, .42), (20, .24), (33, .26), (41, .36), (2, .30)):                                      # what has come back at it
        y, z = P_[k % len(P_)]
        n = np.array([y, z]) / np.hypot(y, z)
        v.cut(v.capsule((x1 + .05, y - n[0] * .1, z - n[1] * .1), (x1 - s * 1.5, y + n[0] * .22, z + n[1] * .22), s * .55), r=.06)
    return v.mesh()


def grip():
    line = P((25.1, 28.4), (29.4, 28.4), (28.9, 31), (29.4, 36.3), (27.3, 36.3), (26.2, 34.0), (25.6, 31.6))
    v = vol((X(24.8), X(29.8)), (-1.8, 1.8), (Z(36.6), Z(28.5)), .030)
    d = v.side(spline(line, 6, closed=True))
    h = oval(v, d, v.map(lambda x, z: 1.45 + 0 * z), 1.25, .10)
    v.add(v.plate(d, h, r=.12))
    for i in range(7):                          # ribs across the palm, worn lower where the heel of the hand is
        k = i * .82
        q = v.side(np.array(P((26.1 + k * .22, 29.9 + k), (27.9, 29.9 + k), (27.9, 30.35 + k), (26.2 + k * .22, 30.35 + k), (26.1 + k * .22, 29.9 + k))))
        v.add(of(v, v.meet(of(v, q[:, None, :]), of(v, (h + (.11 if i not in (2, 3) else .06))[:, None, :] - np.abs(v.Y)), .08)), r=.05)
    return v.mesh()


def studs():
    """The row of small bright studs down the front of the grip."""
    line = P((25.1, 28.4), (29.4, 28.4), (28.9, 31), (29.4, 36.3), (27.3, 36.3), (26.2, 34.0), (25.6, 31.6))
    v = vol((X(27.9), X(29.1)), (-1.8, 1.8), (Z(35.6), Z(29.6)), .026)
    d = v.side(spline(line, 6, closed=True))
    h = oval(v, d, v.map(lambda x, z: 1.45 + 0 * z), 1.25, .10)
    for i in range(7):
        c = P((28.45, 30.12 + i * .82))[0]
        r = .36 - np.hypot(v.X - c[0], v.Z - c[1])
        v.add(v.meet(of(v, r), of(v, np.minimum((h + .10)[:, None, :] - np.abs(v.Y), np.abs(v.Y) - .5)), .07))
    return v.mesh()


def guard():
    v = vol((X(28.4), X(34.9)), (-.8, .8), (Z(33.1), Z(28.3)), .026)
    v.add(v.plate(spline(P((28.6, 32.5), (30.0, 32.6), (32.4, 32.55), (33.7, 32.1), (34.3, 31.0), (34.35, 28.7)), 10), .60, r=.13, width=.50))
    return v.mesh()


def trigger():
    v = vol((X(28.7), X(30.4)), (-.5, .5), (Z(32.0), Z(28.0)), .018)
    p = spline(P((29.5, 28.3), (29.2, 30.0), (29.3, 30.9), (29.75, 31.65)), 10)
    v.add(v.plate(p, .34, r=.12, width=np.interp(np.linspace(0, 1, len(p)), [0, .4, 1], [.66, .46, .32])))
    return v.mesh()


def fore():
    """The black foregrip under the bands, its ribs, and the brown wedge in front of it."""
    v = vol((X(36.9), X(53.2)), (-2.8, 2.8), (Z(34.4), Z(30.5)), .036)
    v.add(v.plate(np.array(P((37.2, 30.7), (43, 30.7), (43, 34.2), (39.9, 34.2), (37.2, 30.8), (37.2, 30.7))), 1.7, r=.34))
    for x0, q1 in ((37.9, 31.9), (39.4, 33.2), (41.2, 33.7)):
        s = slot(x0, x0 + 1.2, 30.2, q1)
        v.add(v.meet(of(v, v.side(np.array(s + s[:1]))[:, None, :]), of(v, np.minimum(1.86 - np.abs(v.Y), Z(30.75) - v.Z)), .09), r=.05)
    v.add(v.plate(np.array(P((43.2, 30.7), (53, 30.7), (53, 33.9), (45.8, 33.9), (43.2, 30.9), (43.2, 30.7))), 2.6, r=.32))
    v.cut(v.box((X(50.75), 60), (-9, 9), (LO + .06, 0)))                                                                          # the head stands on it
    for i in range(5):                          # the wedge is finned below
        x = X(46.4 + i * 1.3)
        v.cut(v.box((x, x + .75), (-2.0, 2.0), (Z(35), Z(33.2)), r=.16), r=.05)
    return v.mesh()


# ================================================================ bright, and what holds things
def pipe():
    """One of the two long bright pipes on top (the right one; the other is this one turned round)."""
    a, b = X(19.6), X(19.6) + 27.8
    return turned([(a, 0), (a + .03, .55), (a + .12, .85), (a + .42, 1.12), (a + .75, 1.22), (a + 1.0, 1.25), (b - 1.0, 1.25), (b - .75, 1.22), (b - .42, 1.12), (b - .12, .85), (b - .03, .55), (b, 0)], (0, -4.35, Z(17.85)), n=72)


PIPE_MID = X(19.6) + 13.9


def collars():
    o = []
    for x in (-12.1, -4.85, 4.85, 12.1):
        v = vol((-.62, .62), (-1.75, 1.75), (-1.75, 2.0), .032)
        v.add(v.rodx(0, 0, 1.52, -.48, .48, .09))
        v.add(v.box((-.34, .34), (-.42, .42), (1.3, 1.78), r=.08), r=.06)                                                         # the ear that draws it tight
        v.cut(v.rodx(0, 0, 1.25, -2, 2))
        v.cut(v.box((-2, 2), (-.05, .05), (1.2, 3)))
        o.append(B.at(v.mesh(), (PIPE_MID + x, -4.35, Z(17.85))))
    return join(o)


def bands():
    v = vol((BANDS[0][0] - .1, BANDS[3][1] + .1), (-HW - .1, HW + .1), (Z(27.4), Z(20.3)), .040)
    d = seen(v, boxy(HW - .1, Z(27.2), Z(20.55), 1.0, 1.0))
    for a, b in BANDS:
        v.add(along(v, np.minimum(d, 1.0 - d), a, b, .20))
    v.cut(v.rodx(0, 0, WALL + .03, 10, 40))
    # the second has been hit and has a flat on it
    v.cut(v.capsule((BANDS[1][0] - .3, HW + .42, 3.2), (BANDS[1][1] + .4, HW + .50, 1.9), .62), r=.12)
    return v.mesh()


def loops():
    """The bright upright straps at the front of the top plate, one a side."""
    v = vol((X(45.5), X(47.6)), (-3.4, 3.4), (Z(20.2), Z(15.5)), .032)
    s = slot(45.8, 47.3, 15.75, 20.0)
    d = v.side(np.array(s + s[:1]))[:, None, :]
    v.add(v.meet(of(v, np.minimum(d, .55 - d)), of(v, np.minimum(3.2 - np.abs(v.Y), np.abs(v.Y) - 2.1)), .16))
    v.add(v.meet(of(v, d - .3), of(v, np.minimum(2.75 - np.abs(v.Y), np.abs(v.Y) - 2.1))))
    return v.mesh()


def brackets():
    o = []
    for sg in (1, -1):
        p = spline([(x, sg * 3.35, z) for x, z in P((40.2, 26.6), (40.2, 28.2), (40.9, 28.75), (46.3, 28.75), (47.0, 28.2), (47.0, 26.6))], 8)
        o.append(B.tube(p, .52, 18))
        for px in (47.6, 49.5):                 # two big bolts through the frame
            o.append(B.at(B.screw(.92, 'hex', 17 * px), (X(px), -3.02, Z(29.6)), mirror=False) if sg < 0 else B.at(B.at(B.screw(.92, 'hex', 9 * px), (X(px), -3.02, Z(29.6))), mirror=True))
    return join(o)


def hatch():
    """The dark cover on each side: four screws, a pressed middle, a finger hole to pull it by."""
    v = vol((X(21.8), X(26.3)), (HW - 1.2, HW + .5), (Z(29.0), Z(22.9)), .030)
    d = v.side(np.array(P((22, 23.1), (26.1, 23.1), (26.1, 28.8), (22, 28.8), (22, 23.1))))[:, None, :]
    v.add(v.meet(of(v, d), of(v, np.minimum(HW + .24 - v.Y, v.Y - (HW - 1.0))), .20))
    v.cut(v.meet(of(v, d - .75), of(v, v.Y - (HW + .10))), r=.06)
    for i in range(4):
        v.cut(v.box((X(23.2), X(24.9)), (HW - .3, 9), (Z(27.6 - i * .62), Z(27.3 - i * .62)), r=.1), r=.04)
    a = v.mesh()
    return join([a, B.at(a, mirror=True)])


def patch():
    """A piece of a hazard door, cut by hand, riveted over the hole."""
    v = vol((X(26.8), X(33.0)), (-HW - .3, -HW + .5), (Z(27.1), Z(22.1)), .026)
    q = np.array(PATCH + PATCH[:1])
    d = v.side(q) + v.map(lambda x, z: .035 * np.sin(3.1 * x + 2 * np.sin(1.7 * z)) + .025 * np.sin(5.3 * z + x))
    buckle = .05 * np.sin(.55 * (v.X - X(27))) * np.cos(.5 * (v.Z - Z(25)))
    v.add(v.meet(of(v, d[:, None, :]), of(v, np.minimum(-v.Y - (HW - .30), HW + .06 + buckle + v.Y)), .05))
    v.cut(v.capsule((X(28.1), -HW - .16, Z(25.6)), (X(29.9), -HW - .20, Z(24.4)), .10))
    return v.mesh()


def rivets():
    c = np.mean(PATCH, 0)
    pts = [np.array(a) + (np.array(b) - a) * t for a, b in zip(PATCH, PATCH[1:] + PATCH[:1]) for t in ((.5, .02) if np.hypot(*(np.array(b) - a)) > 4 else (.02,))]
    r = np.random.default_rng(4)
    return join([B.at(B.screw(.25 + .03 * r.random(), 'rivet'), (*(p + (c - p) / np.hypot(*(c - p)) * .52)[:1], -HW - .02, (p + (c - p) / np.hypot(*(c - p)) * .52)[1])) for p in pts])


def screws():
    r = np.random.default_rng(2)
    o = [B.both(B.screw(.31, 'slot', 180 * r.random()), (X(p), -(HW - (.24 if p < 33 else .05)), Z(q))) for p, q in SCREWS]
    o += [B.both(B.screw(.22, 'slot', 180 * r.random()), (X(p), -(HW + .22), Z(q))) for p, q in ((22.5, 23.55), (25.6, 23.55), (22.5, 28.35), (25.6, 28.35))]
    o += [B.at(B.screw(.24, 'slot', a), (x, 0, Z(15.9)), (-90, 0, 0)) for x, a in zip(FILL, (12, -50))]                          # on top, for a sight one day
    o += [B.at(B.screw(.30, 'slot', 35), (X(48.6), 0, Z(31.0) + .02), (90, 0, 0))]                                                # and underneath
    o += [B.at(B.screw(.30, 'slot', a), (X(1.1) + .02, y, Z(21.62) - .02), (0, 0, -90)) for y, a in ((-4.05, 20), (4.05, 75))]   # and behind
    o += [B.both(B.screw(.26, 'hex', 10), (X(px), -2.33, Z(18.4))) for px in (48.55, 50.35)]
    return join(o)


def socket():
    o = [turned([(-1.6, .0), (-1.6, 1.28), (.12, 1.30), (.34, 1.28), (.42, 1.14), (.36, .92), (.10, .84), (-1.35, .82), (-1.40, 0)], (X(16.6), 0, Z(19.55)), 'z', 64)]
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        o.append(turned([(-1.45, .0), (-1.45, .15), (-.75, .15), (-.62, .10), (-.58, 0)], (X(16.6) + .42 * math.cos(a), .42 * math.sin(a), Z(19.55)), 'z', 20))
    return join(o)


# ================================================================ lamps: they are lamps, and look it
def bezels():
    o = []
    for sg in (1, -1):
        o.append(turned([(-.95, 1.30), (-.95, 1.50), (.10, 1.74), (.30, 1.72), (.36, 1.58), (.28, 1.40), (-.05, 1.30), (-.95, 1.30)], (LAMP[0], sg * LAMP[1], LAMP[2] - .12), 'z', 64))
        p = [(-1.0, 1.52), (-1.0, 1.78), (.20, 2.02), (.36, 1.96), (.42, 1.80), (.30, 1.62), (.02, 1.52), (-1.0, 1.52)]
        o.append(turned([(sg * a, r) for a, r in p], (BALL[0], sg * (HW + .02), BALL[2]), 'y', 72))
        for k in range(4):                      # a wire guard over the round one
            a = math.radians(45 + 90 * k)
        t = np.linspace(-1, 1, 15)
        for ang in (0, 90):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            o.append(B.tube(np.c_[BALL[0] + 1.85 * t * c, sg * (HW + .20 + .50 * (1 - np.abs(t) ** 3.5)), BALL[2] + 1.85 * t * s], .085, 10))
    v = vol((X(28.1), X(30.9)), (-2.05, 2.05), (Z(16.7), Z(15.55)), .024)
    e = np.maximum(1 - np.hypot((v.X - X(29.5)) / 1.60, (v.Y - .92) / .96), 1 - np.hypot((v.X - X(29.5)) / 1.60, (v.Y + .92) / .96)) * 1.1
    v.add(v.meet(of(v, e), of(v, np.minimum(v.Z - Z(16.55), Z(15.9) + .16 - v.Z)), .07))
    i = np.maximum(1 - np.hypot((v.X - X(29.5)) / 1.32, (v.Y - .92) / .68), 1 - np.hypot((v.X - X(29.5)) / 1.32, (v.Y + .92) / .68)) * .9
    v.cut(of(v, i), r=.03)
    return join(o + [v.mesh()])


def lens(r, h, at, axis, sg=1):
    """Glass, nearly flat on top, round at its edge."""
    p = [(-.8, 0), (-.8, r), (h - .30, r), (h - .16, r * .955), (h - .06, r * .84), (h - .015, r * .62), (h, r * .3), (h, 0)]
    return turned([(sg * a, q) for a, q in p], at, axis, 56)


def red():
    o = [lens(1.29, 0, (LAMP[0], sg * LAMP[1], LAMP[2]), 'z') for sg in (1, -1)]
    o += [lens(1.51, 0, (BALL[0], sg * BALL[1], BALL[2]), 'y', sg) for sg in (1, -1)]
    for px, sg in BARS:
        v = vol((X(px) - .1, X(px + .55) + .1), (-.7, .7), (Z(16.45), BAR_TOP + .05), .022)
        v.add(v.box((X(px), X(px + .55)), (-.54, .54), (Z(16.4), BAR_TOP), r=.12))
        o.append(B.at(v.mesh(), (0, sg * 1.25, 0)))
    return join(o)


def amber():
    v = vol((X(28.2), X(30.8)), (-1.8, 1.8), (Z(16.6), Z(15.6)), .024)
    for y in (.92, -.92):
        k = 1 - np.hypot((v.X - X(29.5)) / 1.34, (v.Y - y) / .70)
        v.add(v.meet(of(v, k * .9), of(v, np.minimum(v.Z - Z(16.5), Z(15.9) + .02 + .10 * np.clip(k, 0, 1) - v.Z)), .10))
    return v.mesh()


# ================================================================ in the throat
def coil():
    """One long winding, the whole length of the head: the wall of the throat."""
    x0, x1 = X(50.9), X(60.05)
    v = vol((x0 - .05, x1 + .05), (-HEAD, HEAD), (LO, HI), .050)
    d = seen(v, dome())
    f = np.abs(np.sin(math.pi * (v.X - x0) / .46)) ** .8
    v.add(along(v, np.minimum(d - .82 + .14 * f, 1.22 + .15 * f - d), x0, x1))
    v.cut(of(v, np.minimum(-10.0 - v.Z, 9.0)))
    return v.mesh()


def bulkhead():
    """What the head is bolted to: the back wall of the first room, and the hole in it."""
    x0, x1 = X(50.7), X(50.7) + 1.35
    v = vol((x0 - .1, x1 + 1.5), (-HEAD, HEAD), (LO, HI), .046)
    d = seen(v, dome())
    v.add(along(v, d - .64, x0, x1, .05))
    v.add(v.meet(v.rodx(0, 0, 5.05, x0, x1 + .75, .12), of(v, np.hypot(v.Y, v.Z) - BORE)), r=.22)
    v.cut(v.rodx(0, 0, BORE, x0 - 1, x1 + 3), r=.08)
    for z in (7.75, -7.95):                     # a burner above and one below
        v.add(v.meet(v.rodx(0, z, 1.72, x0, x1 + .55, .12), of(v, 9 - 0 * v.Z)), r=.14)
        v.cut(v.rodx(0, z, lambda x: 1.18 + .25 * ss(x1 - .1, x1 + .55, x), x0 + .30, 60), r=.04)
        for sg in (1, -1):                      # ribs either side of them
            for i in range(2):
                v.add(v.box((x0, x1 + .32), (sg * (2.7 + i * 1.35) - .22, sg * (2.7 + i * 1.35) + .22), (z - 1.4, z + 1.4), r=.10), r=.10)
    v.cut(of(v, .64 - d))
    return v.mesh()


def burners():
    """The two brass jets in the bulkhead."""
    x = X(50.7) + .25
    return join([turned([(0, 0), (0, 1.17), (.9, 1.17), (1.15, .92), (1.55, .80), (1.62, .66), (1.50, .50), (.7, .34), (.3, .30), (.3, 0)], (x, 0, z), n=48) for z in (7.75, -7.95)])


TEETH = [30 + 60 * k for k in range(6)]


def tooth():
    """One of the six, the one that points down from 30 degrees off the top."""
    p = spline([(33.5, 0, 5.05), (35.2, 0, 5.42), (37.4, 0, 5.30), (39.4, 0, 4.42), (40.9, 0, 3.05), (41.45, 0, 2.2)], 10)
    r = np.interp(np.linspace(0, 1, len(p)), [0, .25, .6, .85, 1], [.60, .60, .47, .25, .045])
    v, f, c = B.tube(p, r, 20)
    return round_bore((v, f, c), TEETH[0])


def pot():
    """The white insulator a tooth stands in."""
    g = turned([(33.2, 0), (33.2, .98), (33.7, .98), (33.85, .80), (34.05, .98), (34.3, .98), (34.45, .78), (34.65, .92), (34.85, .92), (35.0, .74), (35.1, .58), (34.9, 0)], (0, 0, 5.22), n=40)
    return round_bore(g, TEETH[0])


def turn_x(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


def round_bore(part, deg):
    v, f, c = part
    return (v @ turn_x(deg).T).astype(np.float32), f, c


R0, R1 = FLOOR + 2.9, X(50.4)                   # the rotor, from end to end


def rotor():
    """Six blades between two rings, open down the middle, so that the eye looks out through it."""
    v = vol((R0 - .1, R1 + .1), (-4.35, 4.35), (-4.35, 4.35), .036)
    rr, th = np.hypot(v.Y, v.Z), np.arctan2(v.Y, v.Z)
    k = math.radians(118) / (R1 - R0)
    w = (th - k * (v.X - R0) + math.pi / 6) % (math.pi / 3) - math.pi / 6
    blade = (.20 - .05 * (rr - 2) / 2.2) - rr * np.abs(w) / np.sqrt(1 + (rr * k) ** 2)
    inner = 1.95 + .55 * ss(R1 - 3.0, R1, v.X)
    v.add(v.meet(of(v, blade), of(v, np.minimum(np.minimum(4.18 - rr, rr - inner), np.minimum(v.X - R0, R1 - v.X))), .07))
    for a, b, i in ((R0, R0 + .9, 2.55), (R1 - .85, R1, 3.55), ((R0 + R1) / 2 - .2, (R0 + R1) / 2 + .2, 3.72)):
        v.add(v.meet(of(v, np.minimum(4.22 - rr, rr - i)), of(v, np.minimum(v.X - a, b - v.X)), .10), r=.12)
    for j in range(24):                         # balanced by hand: drilled round the front ring, here and there
        if j in (1, 2, 5, 9, 10, 11, 17, 22):
            a = 2 * math.pi * j / 24
            v.cut(v.rodx(3.88 * math.sin(a), 3.88 * math.cos(a), .13, R1 - .35, R1 + 1), r=.02)
    return v.mesh()


def windings():
    """Copper bound round the back of the rotor, behind each blade's root."""
    o = []
    for x in np.arange(R0 + .28, R0 + .8, .25):
        t = np.linspace(0, 2 * np.pi, 73)[:-1]
        o.append(B.tube(np.c_[np.full(72, x), 4.23 * np.sin(t), 4.23 * np.cos(t)], .10, 8, close=True))
    return join(o)


EYE = (FLOOR + 1.35, 1.72)


def eye():
    """It never goes out."""
    t = np.linspace(0, np.pi, 40)
    return turned([(-EYE[1] * math.cos(a), EYE[1] * math.sin(a)) for a in t], (EYE[0], 0, 0), n=64)


def cage():
    o = []
    for k in range(3):
        a = math.pi * k / 3 + .26
        t = np.linspace(-1.35, 1.35, 30)
        o.append(B.tube(np.c_[EYE[0] + 1.92 * np.cos(t), 1.92 * np.sin(t) * math.sin(a), 1.92 * np.sin(t) * math.cos(a)], .10, 12))
    t = np.linspace(0, 2 * np.pi, 61)[:-1]
    for x, r in ((EYE[0] + .55, 1.86), (EYE[0] + 1.70, .82)):
        o.append(B.tube(np.c_[np.full(60, x), r * np.sin(t), r * np.cos(t)], .11, 12, close=True))
    return join(o)


# ================================================================ the shoulder arms
L1, L2 = 15.0 * S, 11.9 * S                     # pin to pin


def link(L, w=1.55):
    """A flat arm along +x from its first pin, its face to -y, a slot down it."""
    v = vol((-1.2, L + 1.2), (-.45, .45), (-1.05, 1.05), .030)
    t = np.clip(v.X, 0, L)
    v.add(v.meet(of(v, w / 2 + .10 * ss(L * .30, 0, v.X) + .10 * ss(L * .7, L, v.X) - np.hypot(v.X - t, v.Z)), of(v, .36 - np.abs(v.Y)), .10))
    c = np.clip(v.X, 2.0, L - 2.0)
    v.cut(v.meet(of(v, .30 - np.hypot(v.X - c, v.Z)), of(v, np.abs(v.Y) - .14)), r=.05)
    for x in (L * .30, L * .5, L * .70):
        v.cut(v.rody(x, 0, .22, -2, 2), r=.03)
    for x in (0, L):
        v.add(v.rody(x, 0, .62, -.44, .44, .08), r=.04)
        v.cut(v.rody(x, 0, .27, -.60, -.36), r=.03), v.cut(v.rody(x, 0, .27, .36, .60), r=.03)
    return v.mesh()


def shoe():
    """The black pad at the end of an arm, with its teeth; along +x from its pin."""
    p = [(0, 0), (6.1 * S, 0), (6.1 * S + 5.3 * S * math.cos(.55), 5.3 * S * math.sin(.55))]
    q = spline([p[0], (4.6 * S, 0), (6.6 * S, .35), p[2]], 10)
    v = vol((-1.0, p[2][0] + 1.0), (-.5, .5), (-1.1, p[2][1] + 1.5), .032)
    v.add(v.plate(q, .40, r=.14, width=1.35))
    d = np.array(p[2]) - p[1]
    d /= np.hypot(*d)
    n = np.array([-d[1], d[0]])
    for i in range(6):
        c = np.array(p[1]) + (np.array(p[2]) - p[1]) * (.18 + .16 * i) + n * .62
        v.add(v.plate([tuple(c - d * .34 - n * .3), tuple(c - d * .16 + n * .34), tuple(c + d * .16 + n * .34), tuple(c + d * .34 - n * .3), tuple(c - d * .34 - n * .3)], .38, r=.06))
    v.cut(v.rody(0, 0, .25, -2, 2), r=.04)
    return v.mesh()


def lay(at, ang, y):
    """Something made along +x, laid from a place on the drawing at an angle: (turn, move) for SAME."""
    a = math.radians(ang)
    R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
    return [R.ravel().tolist(), [X(at[0]), y, Z(at[1])]]


def swing(a, ang, L):
    return a[0] + L / S * math.cos(math.radians(ang)), a[1] - L / S * math.sin(math.radians(ang))


HINGE = (2.75, 22.02)
POSE = {}
for _n, _sg, _a1, _a2, _a3 in (('l', 1, 29.8, 125.0, 1.5), ('r', -1, 19.8, 161.0, 31.0)):                          # on the floor, as BFUGA0 has them
    _k = swing(HINGE, _a1, L1)
    _e = swing(_k, _a2, L2)
    POSE['s1' + _n], POSE['s2' + _n], POSE['s3' + _n] = lay(HINGE, _a1, _sg * 8.35), lay(_k, _a2, _sg * 9.15), lay(_e, _a3, _sg * 8.35)
    _k = swing(HINGE, .1, L1)
    _e = swing(_k, 179.9, L2)
    POSE['h1' + _n], POSE['h2' + _n], POSE['h3' + _n] = lay(HINGE, .1, _sg * 6.22), lay(_k, 179.9, _sg * 7.02), lay(_e, -14.6, _sg * 7.86)
LINKS = {k: ['link1', 'link2', 'shoe'][int(k[1]) - 1] for k in POSE}
FIRST = {'link1': 'h1r', 'link2': 'h2r', 'shoe': 'h3r'}


def pins(kind):
    """The hinge a folded arm lies on (h), or drawn out and standing (s)."""
    o = []
    for sg in (1, -1):
        y1 = 6.75 if kind == 'h' else 8.85
        p = [(5.6, 0), (5.6, .42), (y1 - .16, .42), (y1 - .02, .30), (y1, 0)]
        o.append(turned([(sg * a, r) for a, r in p], (X(HINGE[0]), 0, Z(HINGE[1])), 'y', 28))
    return join(o)


def ring():
    """A split ring through an eye on the left shoulder."""
    x, z = X(3.4), Z(23.75)
    eye_ = B.at(B.ring(.34, .10), (x, 6.9, z - .10))
    return join([eye_, B.at(B.ring(.62, .085), (x, 6.9, z - .78), (0, 0, 90))])


def build():
    o = dict(tail=tail(), box=main_box(), top=top(), column=column(), frame=frame(), chamber=chamber(), head=head(), rim=rim(), grip=grip(), studs=studs(), guard=guard(), trigger=trigger(), fore=fore(),
             pipe=pipe(), collars=collars(), bands=bands(), loops=loops(), brackets=brackets(), hatch=hatch(), patch=patch(), rivets=rivets(), screws=screws(), socket=socket(), bezels=bezels(), red=red(), amber=amber(),
             coil=coil(), bulkhead=bulkhead(), burners=burners(), tooth1=tooth(), pot1=pot(), rotor=rotor(), windings=windings(), eye=eye(), cage=cage(), pins_h=pins('h'), pins_s=pins('s'), ring=ring())
    shapes = dict(link1=link(L1), link2=link(L2, 1.42), shoe=shoe())
    for k, (R, t) in POSE.items():
        v, f, c = shapes[LINKS[k]]
        o[k] = ((v @ np.array(R).reshape(3, 3).T + t).astype(np.float32), f, c)
    for n, (a, R, t) in SAME.items():
        if n not in o:
            v, f, c = o[a]
            o[n] = ((v @ np.array(R, float).reshape(3, 3).T + t).astype(np.float32), f, c)
    return o


# ---- pieces that wear another's picture
SAME = dict(pipe2=['pipe', [-1, 0, 0, 0, -1, 0, 0, 0, 1], [2 * PIPE_MID, 0, 0]], collars2=['collars', [-1, 0, 0, 0, -1, 0, 0, 0, 1], [2 * PIPE_MID, 0, 0]])
for _k in range(1, 6):
    for _n in ('tooth', 'pot'):
        SAME['%s%d' % (_n, _k + 1)] = [_n + '1', turn_x(60 * _k).ravel().tolist(), [0, 0, 0]]
for _k in POSE:
    _f = FIRST[LINKS[_k]]
    if _k != _f:
        _A, _B = np.array(POSE[_f][0]).reshape(3, 3), np.array(POSE[_k][0]).reshape(3, 3)
        _R = _B @ _A.T
        SAME[_k] = [_f, _R.ravel().tolist(), (np.array(POSE[_k][1]) - _R @ np.array(POSE[_f][1])).tolist()]

MADE = dict(tail=('white_paint', 26000), box=('white_paint', 26000), top=('white_paint', 17000), column=('white_paint', 3500), frame=('blued', 14000), chamber=('blued', 13000), head=('blued', 36000), rim=('blued', 9000),
            grip=('ebonite', 6000), studs=('steel', 2600), guard=('blued', 1500), trigger=('steel', 1200), fore=('ebonite', 7000), pipe=('steel', 1800), pipe2=('steel', 1800), collars=('blued', 2600), collars2=('blued', 2600),
            bands=('steel', 7000), loops=('steel', 2600), brackets=('blued', 4200), hatch=('blued', 5000), patch=('orange_paint', 1800), rivets=('steel', 1500), screws=('steel', 7000), socket=('steel', 1800), bezels=('blued', 7000),
            red=('ruby', 4200), amber=('ruby', 1000), coil=('copper', 14000), bulkhead=('blued', 9000), burners=('brass', 2200), rotor=('steel', 17000), windings=('copper', 2400), eye=('emerald', 1600), cage=('steel', 3600),
            pins_h=('steel', 200), pins_s=('steel', 200), ring=('steel', 900),
            **{'tooth%d' % k: ('steel', 900) for k in range(1, 7)}, **{'pot%d' % k: ('marble', 900) for k in range(1, 7)},
            **{k: (('ebonite', 1500) if k[1] == '3' else ('white_paint', 1500)) for k in POSE})
WEARS = dict(body=['tail', 'box', 'top', 'column', 'frame', 'chamber', 'head', 'rim', 'grip', 'studs', 'guard', 'fore', 'pipe', 'pipe2', 'collars', 'collars2', 'bands', 'loops', 'brackets', 'hatch', 'patch', 'rivets', 'screws', 'socket',
                   'bezels', 'red', 'amber', 'coil', 'bulkhead', 'burners', 'eye', 'cage', 'ring'] + ['%s%d' % (n, k) for n in ('tooth', 'pot') for k in range(1, 7)],
             trigger=['trigger'], spin=['rotor', 'windings'], held=['pins_h'] + [k for k in POSE if k[0] == 'h'], stand=['pins_s'] + [k for k in POSE if k[0] == 's'])

MOUNTS = dict(muzzle=(MUZZLE + .02, 0, 0), top=((FILL[0] + FILL[1]) / 2, 0, Z(15.9) - .54), side=((X(47.9) + X(50.35)) / 2, HW + .95, 3.0), under=(X(48.6), 0, Z(33.9)), stock=(X(1.1), 0, Z(21.62)),
              magazine=(X(15.15), 0, Z(30.0)), charm=(X(3.4), 6.9, Z(23.75) - .7))


def dim(part, p):
    """How much of the picture a place is worth."""
    one = np.ones(len(p))
    r = np.hypot(p[:, 1], p[:, 2])
    if part == 'box':
        return np.where((p[:, 0] > FLOOR - 1.1) & (r < WALL + .1), .15, np.where((np.abs(p[:, 1]) < 3.7) & (p[:, 0] < X(33.1)) & (p[:, 0] > X(19.9)) & (p[:, 2] < Z(19.4)) & (p[:, 2] > Z(26.1)), .05, np.where(p[:, 2] < Z(26.9), .35, one)))
    if part == 'frame':
        return np.where((r < WALL + .1) & (p[:, 0] > 12), .12, np.where(p[:, 2] > Z(24.5), .12, .62))
    if part == 'chamber':
        return np.where(r < BORE + .1, .55, .40)
    if part in ('coil', 'bulkhead'):
        return .55 * one
    if part == 'head':
        return np.where(p[:, 2] < LO + .3, .5, .85)
    if part == 'column' or part == 'bands':
        return np.where(r < WALL + .1, .2, one if part == 'bands' else .9)
    if part == 'fore':
        return np.where(p[:, 2] > Z(30.8), .1, .75)
    if part in ('brackets', 'hatch', 'burners', 'windings', 'socket'):
        return .8 * one
    if part in FIRST.values():
        return .7 * one
    if part == 'tail':
        return np.where(p[:, 2] < Z(24.4), .25, .9)
    if part == 'pipe':
        return np.where(p[:, 2] < Z(18.2), .35, one)
    return one


if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t = time.time()
    json.dump(dict(parts=MADE, pack='plain', sky='gun', same=SAME), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build())
    print('%.0f s' % (time.time() - t))
