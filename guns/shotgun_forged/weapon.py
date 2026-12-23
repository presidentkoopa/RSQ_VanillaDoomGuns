"""Doom's shotgun, forged. "THE takeaway Doom weapon. The workhorse. The walking tattoo of doom." (his words, 2026-12-22 23:35)

Traced from SHOTA0 (63 x 12, its right side) and held to SHTGA0 and SHTGB0..D0: a flat black slab of a receiver, a round barrel that gleams, a collar at the muzzle,
the tube tucked under it, brown wood. The same drawing board as ../shotgun.py: 1.55 cm a pixel, x = 0 at the trigger, z = 0 on the bore, y to its left.

    python weapon.py [coarse]        parts.npz, weapon.json.   coarse=2: twice as rough, for a look

What is new and why it is there:
  windows    one for each of the seven shells, down both sides of the tube (either hand), and through the wood of the pump. An orange follower comes down behind the last.
  chamber    is a real one: the bolt draws a spent hull out of it, back across the port, and it goes from there.
  patch      the butt was split once. Somebody let a piece of beech into it and pinned it. The recoil pad is newer than the gun."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from forge2.forged.kit import bin as B  # noqa: E402
from forge2.forged.kit.solids import Vol, join, save, spline, turned  # noqa: E402

S = 1.55
X = lambda p: (p - 19.6) * S
Z = lambda q: (2 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
ROUGH = 1.0
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
HW = 1.95                                       # half the receiver
TZ, TR, TI = Z(4), 1.52, 1.20                   # the tube: its axis, outside, inside
MUZZLE, TUBE_END = X(63), 56.4
PITCH, FIRST = 5.5, 17.95                       # a shell in the tube, and where the first one's rim is
LEAN = math.radians(24)                         # the windows look this far up from level
RACK, BOLT_FACE = 5.2 * S, 11.0                 # how far the pump goes; the bolt goes with it
SHELL_R = 1.06
PATCH = [(X(4.0), Z(7.6)), (X(5.9), Z(6.35)), (X(7.8), Z(7.15)), (X(5.9), Z(8.45))]       # on the right of the butt

STOCK = P((.9, 4.75), (4.5, 4.2), (9.6, 3.35), (12.4, 3.62), (14.4, 3.75), (16.2, 2.95), (17.9, 2.35), (17.9, 6.0), (16.9, 6.5), (15.7, 7.9), (14.8, 8.95), (13.7, 9.1), (12.5, 8.45), (11.4, 8.15), (7.0, 9.85), (3.0, 11.5))
PAD = P((-.15, 4.62), (1.02, 4.70), (1.55, 6.3), (2.2, 8.4), (3.1, 11.48), (2.2, 11.95), (1.25, 8.9), (.45, 6.5))
RECEIVER = P((16.9, 2.15), (17.9, 1.62), (20.0, .95), (31.05, .95), (31.05, 6.1), (17.2, 6.1), (16.9, 5.6))
GUARD = P((17.0, 5.95), (17.25, 7.3), (18.2, 8.28), (19.6, 8.55), (21.0, 8.25), (22.0, 7.2), (22.35, 5.95))
TRIG = P((18.55, 5.6), (18.2, 6.35), (18.1, 7.0), (18.3, 7.55), (18.65, 7.85))


def vol(x, y, z, vox):
    return Vol(x, y, z, vox * ROUGH)


def oval(v, d, half, soft, flat=0.0):
    """Half the thickness at each point of a side view, from how far in it is: an oval section, not a slab."""
    t = 1 - np.clip(d / soft, 0, 1)
    return (half * (flat + (1 - flat) * np.sqrt(np.clip(1 - t ** 2.3, 0, 1)))).astype(np.float32)


def skin(v, x, z, side):
    """Where the surface is at a place seen from the side: its y."""
    i, k = int(np.argmin(abs(v.x - x))), int(np.argmin(abs(v.z - z)))
    on = np.nonzero(v.F[i, :, k] > 0)[0]
    return float(v.y[on[-1] if side > 0 else on[0]]) if len(on) else side * 1.4


def lines(v, x0, x1, step, deep, wide, top, half):
    """Fine lines across the top of something, so that it does not shine in the eye."""
    a = np.abs(((v.X - x0) % step) - step / 2)
    g = np.minimum(np.minimum(wide / 2 - a, v.Z - (top - deep)), np.minimum(half - np.abs(v.Y), np.minimum(v.X - x0, x1 - v.X)))
    v.cut(np.broadcast_to(g, v.F.shape))


# ================================================================ wood
def stock():
    v = vol((X(.2), X(18.2)), (-2.0, 2.0), (Z(11.9), Z(1.9)), .034)
    d = v.side(spline(STOCK, 8, closed=True))
    h = v.map(lambda x, z: 1.36 + .34 * ss(X(12.5), X(3), x) + .14 * ss(X(15.5), X(17.5), x))
    v.add(v.plate(d, oval(v, d, h, 2.1), r=.10))
    cheek = v.side(spline(P((2.6, 5.4), (6.4, 4.7), (9.8, 4.6), (10.4, 5.3), (8.8, 6.3), (5.0, 7.0), (2.8, 6.8)), 8, closed=True))                 # hollowed a hair where a cheek has been, left and right
    v.cut(np.broadcast_to(np.minimum(np.abs(v.Y) - (1.62 - .10 * np.clip(cheek / .9, 0, 1))[:, None, :], cheek[:, None, :]), v.F.shape), r=.05)
    # the seam where the patch was let in: a hair's gap, never quite true
    q = np.array(PATCH)
    e = v.side(np.vstack([q, q[:1]]), width=.030)
    v.cut(np.broadcast_to(np.minimum(e[:, None, :], np.minimum(-v.Y, .9)), v.F.shape))
    # an old split, running from the patch to the heel, closed and glued
    for a, b in zip(SPLIT, SPLIT[1:]):
        v.cut(v.capsule((a[0], skin(v, *a, -1), a[1]), (b[0], skin(v, *b, -1), b[1]), .034))
    for y in (1, -1):                               # the screws' seats
        v.cut(v.rody(X(13.15), Z(6.0), .33, min(y * 1.18, y * 3), max(y * 1.18, y * 3)), r=.03)
    for x, q_ in ((2.6, 6.0), (3.5, 9.6)):
        v.cut(v.rody(X(x) + .4, Z(q_), .01, -3, 3))
    return v.mesh()


SPLIT = [(X(7.7), Z(7.2)), (X(8.8), Z(6.7)), (X(9.7), Z(6.75)), (X(10.8), Z(6.2)), (X(11.7), Z(6.05))]


def patch():
    v = vol((X(3.6), X(8.2)), (-1.95, -1.0), (Z(8.8), Z(6.0)), .026)
    q = np.array(PATCH)
    d = v.side(np.vstack([q, q[:1]])) - .02
    s = v.side(spline(STOCK, 8, closed=True))
    h = v.map(lambda x, z: 1.36 + .34 * ss(X(12.5), X(3), x))
    h = oval(v, s, h, 2.1) + .018                    # a hair proud: it has shrunk less than the walnut
    v.add(np.broadcast_to(np.minimum(np.minimum(h[:, None, :] - np.abs(v.Y), d[:, None, :]), v.Y * -1 - 1.05), v.F.shape))
    return v.mesh()


def pins():
    """Two brass pins through the patch."""
    out = []
    for p, q in ((5.0, 7.30), (6.85, 7.10)):
        out.append(B.at(B.screw(.17, 'rivet'), (X(p), -1.665, Z(q))))
    return join(out)


def pad():
    v = vol((X(-.6), X(3.6)), (-2.0, 2.0), (Z(12.2), Z(4.3)), .030)
    d = v.side(spline(PAD, 8, closed=True))
    h = v.map(lambda x, z: 1.74 + 0 * z)
    v.add(v.plate(d, oval(v, d, h, .75, .72), r=.16))
    a, b = np.array(P((.75, 5.7))[0]), np.array(P((2.35, 10.9))[0])
    for i in range(6):                              # the vents, right through
        c = a + (b - a) * (i + .5) / 6
        u = np.array([.55, .10])
        v.cut(v.plate([tuple(c - u), tuple(c + u)], 9, r=0, width=.36), r=.05)
    line = P((.98, 4.5), (1.52, 6.3), (2.17, 8.4), (3.05, 11.6))
    e = v.side(line, width=.05)
    v.cut(np.broadcast_to(np.minimum(e[:, None, :], np.abs(v.Y) - 1.2), v.F.shape))
    return v.mesh()


def pump():
    x0, L = X(37.5), 12.5 * S
    v = vol((x0 - .3, x0 + L + .3), (-3.0, 3.0), (TZ - 3.0, TZ + 3.0), .032)
    n, a0, a1 = 7, 1.45, 1.45
    step = (L - a0 - a1) / n

    def r(x):
        t = x - x0
        k = (t - a0) / step
        f = k - np.floor(k)
        ring = 2.66 - .46 * np.exp(-((np.minimum(f, 1 - f) * step) / .30) ** 4) + .05 * np.sin(np.clip(f, 0, 1) * math.pi)
        ring = np.where((t < a0 - .25) | (t > L - a1 + .25), 2.76, ring)
        return ring - .10 * np.abs((t - L / 2) / (L / 2)) ** 3
    v.add(v.rodx(0, TZ, r, x0, x0 + L, .22))
    side = np.broadcast_to(2.42 - np.abs(v.Y), v.F.shape)                                                  # its sides are a little flat, as his drawing's are
    v.F = v.meet(v.F, side, .55).astype(np.float32)
    v.cut(v.rodx(0, 0, 1.72, x0 - 1, x0 + L + 1), r=.08)
    v.cut(v.rodx(0, TZ, TR + .05, x0 - 1, x0 + L + 1))
    for sg in (1, -1):                              # the window through the wood
        u = sg * v.Y * math.cos(LEAN) + (v.Z - TZ) * math.sin(LEAN)
        w = -sg * v.Y * math.sin(LEAN) + (v.Z - TZ) * math.cos(LEAN)
        c = np.clip(v.X, x0 + 1.9, x0 + L - 1.9)
        hole = np.minimum(.60 + .25 * np.clip(u - 1.6, 0, 1) - np.hypot(v.X - c, w), u - .8)
        v.cut(np.broadcast_to(hole, v.F.shape), r=.09)
    return v.mesh()


# ================================================================ steel
def receiver():
    v = vol((X(16.6), X(31.4)), (-2.25, 2.25), (Z(6.6), Z(-.3)), .026)
    v.add(v.plate(RECEIVER, HW, r=.32))
    # the flat on each side is let in a hair, inside a border; the eye finds it before the hand does
    flat = v.side(spline(P((18.3, 2.35), (20.3, 1.75), (30.2, 1.75), (30.2, 5.35), (18.2, 5.35)), 1, closed=True))
    v.cut(np.broadcast_to(np.minimum(np.abs(v.Y) - (HW - .055), flat[:, None, :]), v.F.shape), r=.025)
    # the ramp behind, its notch, 
    v.add(v.plate(P((20.9, 1.3), (21.0, .05), (22.7, .0), (23.9, .72), (24.5, 1.1)), .86, r=.10), r=.10)
    v.cut(v.box((X(20), X(23.3)), (-.23, .23), (Z(.62), 3)), r=.03)
    for x in (8.4, 10.2, 13.6, 15.4):                # flats round the filler screws
        v.add(v.rodz(x, 0, .27, 1.2, Z(.95) - .012)) if hasattr(v, 'rodz') else v.add(v.meet(np.broadcast_to(.27 - np.hypot(v.X - x, v.Y), v.F.shape), np.broadcast_to(np.minimum(v.Z - 1.2, Z(.95) - .012 - v.Z), v.F.shape)))
    # hollow: the bolt runs in it, and the chamber is ahead
    v.cut(v.rodx(0, 0, 1.33, -.45, BOLT_FACE + .15), r=.02)
    v.cut(v.box((-3.95, 3.0), (-1.30, -.45), (-1.0, -.18)))                                               # the bolt's tail runs back in here
    v.cut(v.rodx(0, 0, 1.13, BOLT_FACE, X(32)), r=.03)
    v.cut(v.box((3.55, 10.95), (-9, -.2), (-1.08, 1.02), r=.18), r=.06)                                    # the port, long enough for the hull to come out of whole
    v.cut(v.box((X(24.0), X(30.0)), (-1.24, 1.24), (Z(8), TZ + .2), r=.30), r=.07)                        # where shells go in
    v.cut(v.rodx(0, TZ, 1.27, 9.5, X(32)), r=.02)
    v.cut(v.box((X(17.95), X(19.05)), (-.27, .27), (Z(8), Z(4.9)), r=.05), r=.03)                         # the trigger's
    for sg in (1, -1):                              # the bars from the pump go in here
        v.cut(v.box((X(26), X(32)), (min(sg * 1.40, sg * 1.78), max(sg * 1.40, sg * 1.78)), (Z(4.55), Z(3.65))))
    v.cut(v.box((X(16), X(18.4)), (-1.44, 1.44), (Z(5.95), Z(2.55)), r=.4), r=.02)                         # the wood goes in behind
    return v.mesh()


def guard():
    v = vol((X(16.3), X(23.0)), (-.8, .8), (Z(9.1), Z(5.5)), .022)
    v.add(v.plate(spline(GUARD, 10), .56, r=.13, width=.40), r=.05)
    v.add(v.box((X(16.95), X(23.6)), (-1.25, 1.25), (Z(6.32), Z(5.98)), r=.08), r=.10)
    v.cut(v.box((X(17.95), X(19.05)), (-.27, .27), (Z(7), Z(5)), r=.05), r=.03)
    return v.mesh()


def trigger():
    v = vol((X(17.4), X(19.4)), (-.5, .5), (Z(8.2), Z(5.2)), .016)
    p = spline(TRIG, 12)
    v.add(v.plate(p, .235, r=.09, width=np.interp(np.linspace(0, 1, len(p)), [0, .35, 1], [.62, .40, .24])))
    for i in range(3):                              # three lines down its face, worn half away
        y = (i - 1) * .11
        for a, b in zip(p[14:-4:3], p[17:-1:3]):
            v.cut(v.capsule((a[0] + .20, y, a[1]), (b[0] + .18, y, b[1]), .022))
    return v.mesh()


def barrel():
    v = vol((X(30.7), MUZZLE + .2), (-2.05, 2.05), (-2.05, 2.15), .032)
    v.add(v.rodx(0, 0, lambda x: 1.60 - .11 * ss(X(33), X(58), x), X(30.9), MUZZLE - .02, .10))
    v.add(v.rodx(0, 0, 1.88, X(31.0), X(31.75), .10))                                                      # the ring it is drawn up tight with
    for k in range(6):
        a = math.radians(60 * k + 12)
        v.cut(v.capsule((X(31.1), 1.95 * math.sin(a), 1.95 * math.cos(a)), (X(31.7), 1.95 * math.sin(a), 1.95 * math.cos(a)), .17), r=.02)
    v.add(v.rodx(0, 0, 1.76, MUZZLE - 2.7, MUZZLE - .55, .16), r=.10)                                      # the collar at the muzzle: SHTGB0's
    for x in (MUZZLE - 2.35, MUZZLE - .92):
        v.cut(v.meet(v.rodx(0, 0, 9, x - .05, x + .05), np.broadcast_to(np.hypot(v.Y, v.Z) - 1.70, v.F.shape)))
    v.add(v.box((X(31.9), MUZZLE - 2.75), (-.36, .36), (1.2, 1.80), r=.06), r=.10)                          # a low rib to look along
    v.cut(v.rodx(0, 0, 1.06, X(30), MUZZLE + 1), r=.07)                                                    # open from end to end
    v.cut(v.rodx(0, 0, lambda x: 1.02 + .16 * ss(MUZZLE - .35, MUZZLE, x), MUZZLE - .6, MUZZLE + 1), r=.03)
    return v.mesh()


def bead():
    return turned([(1.60, 0), (1.60, .24), (1.86, .23), (1.95, .17), (2.02, .19), (2.12, .20), (2.21, .16), (2.26, .08), (2.27, 0)], (MUZZLE - 1.62, 0, 0), 'z', 40)


def window(k):
    a = FIRST + PITCH * k
    return a + .55, a + PITCH - .62


def tube():
    v = vol((X(30.8), TUBE_END + 2.7), (-1.95, 1.95), (TZ - 1.95, TZ + 1.95), .030)
    v.add(v.rodx(0, TZ, TR, X(30.9), TUBE_END + .4, .03))
    v.add(v.rodx(0, TZ, lambda x: 1.70 - .16 * ss(TUBE_END + 1.5, TUBE_END + 2.4, x) - .05 * ss(TUBE_END + .3, TUBE_END, x), TUBE_END, TUBE_END + 2.35, .18))      # the cap
    for k in range(22):
        a = 2 * math.pi * k / 22
        v.cut(v.capsule((TUBE_END + .55, 1.76 * math.sin(a), TZ + 1.76 * math.cos(a)), (TUBE_END + 1.45, 1.76 * math.sin(a), TZ + 1.76 * math.cos(a)), .10))
    v.cut(v.rodx(0, TZ, TI, X(30), TUBE_END + 1.9))
    v.cut(v.rodx(0, TZ, .36, TUBE_END + 1.8, TUBE_END + 3), r=.04)
    for k in range(7):
        a, b = window(k)
        for sg in (1, -1):
            u = sg * v.Y * math.cos(LEAN) + (v.Z - TZ) * math.sin(LEAN)
            w = -sg * v.Y * math.sin(LEAN) + (v.Z - TZ) * math.cos(LEAN)
            v.cut(np.broadcast_to(np.minimum(.50 - np.hypot(v.X - np.clip(v.X, a + .5, b - .5), w), u), v.F.shape), r=.05)
    return v.mesh()


def clamp():
    """The band round barrel and tube, and the screw that draws it tight."""
    x0, x1 = X(52.9), X(54.1)
    v = vol((x0 - .2, x1 + .2), (-2.1, 2.1), (TZ - 2.0, 2.0), .024)
    out = np.maximum(1.78 - np.hypot(v.Y, v.Z), 1.76 - np.hypot(v.Y, v.Z - TZ))
    out = np.maximum(out, np.minimum(1.05 - np.abs(v.Y), np.minimum(v.Z - TZ, -v.Z)))
    v.add(v.meet(np.broadcast_to(out, v.F.shape), np.broadcast_to(np.minimum(v.X - x0, x1 - v.X), v.F.shape), .10))
    v.add(v.rody((x0 + x1) / 2, TZ / 2, .46, -1.42, 1.42, .06), r=.08)
    v.cut(v.rodx(0, 0, 1.525, x0 - 1, x1 + 1)), v.cut(v.rodx(0, TZ, TR + .01, x0 - 1, x1 + 1))
    v.cut(v.box((x0 - 1, x1 + 1), (-.06, .06), (TZ + 1.5, -1.5)))
    v.cut(v.box((x0 - 1, x1 + 1), (-.42, .42), (1.35, 3)))                                                 # the rib runs through it
    return v.mesh()


def bolt():
    """Bright, and it rides the whole length of the port. Its hook holds the hull's rim."""
    f = BOLT_FACE
    v = vol((2.9, f + .25), (-1.5, 1.5), (-1.5, 1.5), .022)
    v.add(v.rodx(0, 0, 1.27, 7.7, f, .06))
    v.add(v.box((4.2, 8.2), (-1.22, -.55), (-.92, -.25), r=.08))                                            # its tail, along the port
    v.cut(v.box((8.1, 8.9), (-3, -1.12), (-.44, .44), r=.10), r=.05)                                       # lightened
    for i in range(6):
        v.cut(v.capsule((6.0 + i * .0, -3, .70 + i * .085), (f - 1.0, -3, .70 + i * .085), .001))
    v.cut(v.rodx(0, 0, 1.10, f - .10, f + 1))                                                             # the face is let in for the rim
    hook = v.box((f - 1.9, f + .16), (-1.36, -1.02), (-.26, .26), r=.05)
    v.cut(v.box((f - 2.0, f + .5), (-3, -1.0), (-.33, .33)))
    v.add(hook)
    return v.mesh()


def lifter():
    v = vol((X(23.7), X(30.2)), (-1.25, 1.25), (TZ - 2.7, TZ + .2), .026)
    t = v.X - X(24.0)
    top = TZ - 1.42 - .055 * t
    d = np.minimum(np.minimum(top - v.Z, v.Z - (top - .26)), np.minimum(np.minimum(v.X - X(24.0), X(29.6) - v.X), 1.08 - np.abs(v.Y)))
    v.add(np.broadcast_to(d, v.F.shape))
    v.cut(v.capsule((X(24.8), 0, TZ - 3.0), (X(29.8), 0, TZ - 3.3), 1.36), r=.05)                          # dished for a shell
    v.cut(v.capsule((X(28.8), 0, TZ - 3.2), (X(30.4), 0, TZ - .8), .34), r=.04)
    return v.mesh()


def bars():
    """The two bars that join pump and bolt, and the steel ends of the pump."""
    x0, L = X(37.5), 12.5 * S
    out = []
    v = vol((X(30.0), x0 + 1.0), (-1.9, 1.9), (Z(4.6), Z(3.6)), .028)
    for sg in (1, -1):
        v.add(v.box((X(30.2), x0 + .8), (min(sg * 1.50, sg * 1.70), max(sg * 1.50, sg * 1.70)), (Z(4.42), Z(3.78)), r=.05))
    out.append(v.mesh())
    for x, w in ((x0 - .42, .58), (x0 + L - .16, .58)):
        v = vol((x - .1, x + w + .1), (-2.4, 2.4), (TZ - 2.4, TZ + 2.4), .028)
        v.add(v.rodx(0, TZ, 2.22, x, x + w, .12))
        v.cut(v.rodx(0, TZ, TR + .04, x - 1, x + w + 1)), v.cut(v.rodx(0, 0, 1.70, x - 1, x + w + 1))
        out.append(v.mesh())
    return join(out)


def screws():
    out = [B.both(B.screw(.30, 'slot', a), (X(p), -(HW + .0 if q > 5.4 else HW - .05), Z(q))) for p, q, a in ((18.9, 2.95, 25), (28.6, 4.75, -40))]
    out += [B.both(B.screw(.21, 'pin'), (X(p), -(HW - .05), Z(q))) for p, q in ((19.5, 4.75), (21.3, 4.45))]
    out += [B.both(B.screw(.29, 'slot', 70), (X(13.15), -1.24, Z(6.0)))]
    out += [B.both(B.screw(.34, 'slot', 12), ((X(52.9) + X(54.1)) / 2, -1.46, TZ / 2))]
    # drilled and tapped along the top, and filled with four small screws: where a sight goes one day
    out += [B.at(B.screw(.17, 'slot', a), (x, 0, Z(.95) - .01), (-90, 0, 0)) for x, a in ((8.4, 10), (10.2, 75), (13.6, -30), (15.4, 40))]
    return join(out)


# ================================================================ what it eats
def shell_at(x, z, long, spent=False, r=SHELL_R):
    brass, hull = B.shell(r, long, 1.55, (x, 0, z))
    if spent:                                       # the mouth has opened: a thin wall, frayed into six, black inside
        p = [(x + 1.5, r * .965)] + [(x + a, r * (.965 - .02 * (i % 2))) for i, a in enumerate(np.arange(1.7, long - 1.0, .2))]
        p = [(a - x, b) for a, b in p]
        hull = turned(p + [(long - .8, r * .97), (long - .1, r * 1.03), (long, r * 1.0), (long - .1, r * .90), (long - 1.0, r * .84), (2.2, r * .82), (2.2, 0)], (x, 0, z), n=72)
        v, f, c = hull
        a = np.arctan2(v[:, 1], v[:, 2] - z)
        t = np.clip((v[:, 0] - (x + long - 1.1)) / 1.1, 0, 1)
        k = 1 + .10 * t * np.abs(np.sin(3 * a))
        v = v.copy()
        v[:, 1] *= k
        v[:, 2] = z + (v[:, 2] - z) * k
        v[:, 0] -= t * .32 * (1 - np.abs(np.sin(3 * a))) ** 3
        hull = (v.astype(np.float32), f, c)
    return brass, hull


def follower():
    x = FIRST + PITCH * 7 + .06
    return turned([(x, 0), (x, .95), (x + .10, 1.08), (x + 1.35, 1.08), (x + 1.45, .98), (x + 1.45, .80), (x + .4, .78), (x + .4, 0)], (0, 0, TZ), n=56)


def build():
    out = dict(stock=stock(), patch=patch(), pad=pad(), pump=pump(), receiver=receiver(), guard=guard(), trigger=trigger(), barrel=barrel(), bead=bead(), tube=tube(), clamp=clamp(), bolt=bolt(), lifter=lifter(),
               bars=bars(), screws=screws(), pins=pins(), follower=follower())
    out['spring'] = B.at(B.spring(.98, .085, 26, 1.0, 18, 8), (0, 0, TZ))                                   # 1 cm long: the kit draws it out to the cap
    b, h = zip(*[shell_at(FIRST + PITCH * k, TZ, PITCH - .06) for k in range(7)])
    for k in range(7):
        out['brass%d' % (k + 1)], out['red%d' % (k + 1)] = b[k], h[k]
    out['sbrass'], out['shull'] = shell_at(BOLT_FACE - .06, 0, 6.9, True)
    out['mbrass'], out['mred'] = shell_at(8.6, TZ, 7.0)                                                    # seen for a moment, on its way in
    # the one in his fingers, where ../shotgun.py has it
    top, d = np.array([X(28.6), 0, Z(5.5)]), np.array([.88, 0, .475])
    R = np.array([[d[0], 0, -d[2]], [0, 1, 0], [d[2], 0, d[0]]])
    for n, (v, f, c) in zip(('hbrass', 'hred'), shell_at(0, 0, 7.0)):
        out[n] = ((v @ R.T + top - d * 7).astype(np.float32), f, c)
    return out


MADE = dict(stock=('walnut', 26000), patch=('beech', 2500), pad=('ebonite', 9000), pump=('walnut', 34000), receiver=('blued', 60000), guard=('blued', 7000), trigger=('steel', 3000), barrel=('blued', 52000), bead=('brass', 700),
            tube=('blued', 34000), clamp=('blued', 9000), bolt=('steel', 12000), lifter=('steel', 4000), bars=('steel', 6000), screws=('steel', 9000), pins=('brass', 900), follower=('orange_polymer', 700), spring=('steel', 5000),
            sbrass=('brass', 1400), shull=('red_hull', 4200), hbrass=('brass', 1400), hred=('red_hull', 2600), mbrass=('brass', 500), mred=('red_hull', 700), **{'brass%d' % k: ('brass', 900) for k in range(1, 8)}, **{'red%d' % k: ('red_hull', 1100) for k in range(1, 8)})

# ---- in the game
MOUNTS = dict(muzzle=(MUZZLE + .02, 0, 0), top=(11.9, 0, Z(.95)), side=((X(52.9) + X(54.1)) / 2, 1.50, TZ / 2), under=((X(52.9) + X(54.1)) / 2, 0, TZ - 1.76), stock=(X(1.0), 0, Z(8.0)), magazine=(TUBE_END + 2.35, 0, TZ), charm=(X(18.2), HW, Z(2.6)))
_d = np.array([.88, 0, .475])
_R = [[.88, 0, -.475], [0, 1, 0], [.475, 0, .88]]
_top = np.array([X(28.6), 0, Z(5.5)])
_I = [1, 0, 0, 0, 1, 0, 0, 0, 1]
# one picture for shells that are the same shell: the seven in the tube, and the one at the port is the one in his fingers turned level
SAME = {'%s%d' % (k, n): ['%s1' % k, _I, [PITCH * (n - 1), 0, 0]] for k in ('brass', 'red') for n in range(2, 8)}
_back = np.array(_R).T
SAME.update({m: [h, _back.ravel().tolist(), (np.array([8.6, 0, TZ]) - _back @ (_top - _d * 7)).tolist()] for m, h in (('mbrass', 'hbrass'), ('mred', 'hred'))})


def dim(part, p):
    """How much of the picture a place is worth."""
    r = np.hypot(p[:, 1], p[:, 2])
    t = np.hypot(p[:, 1], p[:, 2] - TZ)
    if part == 'barrel':
        return np.where((r < 1.2) & (p[:, 0] < MUZZLE - 3), .16, np.where(r < 1.2, .6, 1.0))
    if part == 'tube':
        return np.where(t < 1.30, .30, 1.0)
    if part == 'receiver':
        inside = (np.abs(p[:, 1]) < 1.5) & (p[:, 2] < 1.45) & (p[:, 2] > -6.0) & (p[:, 0] > -3.6) & (p[:, 0] < 17.5)
        return np.where(inside, .35, 1.0)
    if part in ('stock', 'lifter', 'spring', 'bars'):
        return np.where(p[:, 0] > X(17.05), .25, 1.0) if part == 'stock' else np.full(len(p), .5)
    if part == 'pump':
        return np.where((t < 1.62) | (r < 1.75), .30, 1.0)
    if part in ('shull', 'follower'):
        return np.full(len(p), .7)
    return np.ones(len(p))


SHELLS = [('brass%d' % k, 'red%d' % k) for k in range(1, 8)]      # from the receiver out: the last one in is the first

if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t = time.time()
    json.dump(dict(parts=MADE, pack='plain', sky='gun', same=SAME), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build())
    print('%.0f s' % (time.time() - t))
