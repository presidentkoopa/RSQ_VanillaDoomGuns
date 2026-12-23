"""Doom 2's plasma rifle, forged.

Traced from PLASA0 (54 x 16, its right side) and held to PLSGB0 (the coil is a box with cut corners, a silver strip along them) and PLSGA0 (slats over the head, the fittings behind the
coil). The same drawing board as ../plasma.py: 1.5 cm a pixel, x = 0 at the trigger, y to its left; the beam runs at z = 3.

    python weapon.py [coarse]        parts.npz, weapon.json.   coarse=2.5: rough, for a look

What is new and why it is there:
  emitter    the front is hollow. Behind the two prongs a cage of three rings and five bent bars goes round while it fires and runs down after; inside it a copper coil, and the lit end of the tube.
  fins       eight of them, each a ring by itself. Between them: the long winding, the tube it is wound on, a transformer under it, four tie rods, four hoses.
  hoses      three are as old as the gun, crimped on. The fourth burst; a red one off something else is on in its place, with two screw clamps.
  panel      a cell burnt through the back once. The hole is shut with a piece sawn out of a wall sign, its slots cut by hand, and four screws from four places. The steel round it is still burnt.
  lamps      seven in the slot on either side: the last seven shots, and they go out one by one.
  cell       a black frame with three windows. The charge is behind them."""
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
X = lambda p: (p - 8.9) * S
Z = lambda q: (6.5 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
ROUGH = 1.0
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
HW, ARM = 2.9, 3.24                             # half the shell, half the casting over it
COIL, HEAD = 3.7, 4.1
BORE, MUZZLE = Z(4.5), X(54)                    # the beam's height, the end of the nose
PITCH = 3.0                                     # from fin to fin
FIN = [(X(25.95 + i * 2) + X(27.05 + i * 2) + .32) / 2 for i in range(8)]
FW = (1.1 * S + .32) / 2                        # half a fin's thickness
HOSE = [(y, z) for z in (Z(5.6), Z(9.35)) for y in (-2.95, 2.95)]          # right high, left high, right low, left low
CAGE = (X(43.85), X(51.3))                      # the cage: its back, its front
LAMP0, LAMP_STEP = X(16.025) - 3 * .82, .82
WELL = (X(14.95), X(21.05), 2.0)


def fillet(pts, r, n=None):
    """Round a polygon's corners (forge2/smooth.py's, so that the two drawings are one)."""
    pts = [np.array(p, float) for p in pts]
    rs = [r] * len(pts) if np.isscalar(r) else list(r)
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1] - p, pts[(i + 1) % len(pts)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a, b = a / la, b / lb
        half = math.acos(np.clip(a @ b, -1, 1)) / 2
        if rs[i] <= 0 or half > math.radians(88) or half < math.radians(3):
            out.append(p)
            continue
        d = min(rs[i] / math.tan(half), la * .48, lb * .48)
        p0, p1 = p + a * d, p + b * d
        for t in np.linspace(0, 1, (n or 8) + 1):
            out.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p + t * t * p1)
    return [tuple(q) for q in out]


def boxy(h, lo, hi, top, low, r=.35):
    """A box seen from behind, its top corners cut by `top` cm and its lower ones by `low`."""
    return fillet([(-h + low, lo), (h - low, lo), (h, lo + low), (h, hi - top), (h - top, hi), (-h + top, hi), (-h, hi - top), (-h, lo + low)], r)


def dome(h, lo, hi, low=.9, square=2.35, n=60):
    """The head seen from behind: straight sides, a broad round top."""
    top = [(h * np.sign(np.cos(a)) * abs(np.cos(a)) ** (2 / square), hi - 4.4 + 4.4 * abs(np.sin(a)) ** (2 / square)) for a in np.linspace(0, np.pi, n)]
    return [(-h + low, lo), (h - low, lo), (h, lo + low)] + [tuple(p) for p in top] + [(-h, lo + low)]


def pill(x0, x1, q0, q1):
    """A slot with round ends, in pixels of the drawing."""
    return fillet(P((x0, q0), (x1, q0), (x1, q1), (x0, q1)), min(x1 - x0, q1 - q0) * S * .49, 8)


def vol(x, y, z, vox):
    return Vol(x, y, z, vox * ROUGH)


def sect(v, pts, x0, x1, r=0.0):
    """An outline in (y, z), seen from behind, from x0 to x1."""
    t = Vol.__new__(Vol)
    t.x, t.z, t.vox = v.y, v.z, v.vox
    d = t.side(np.asarray(pts, float))
    return v.meet(np.broadcast_to(d[None], v.F.shape), np.minimum(v.X - np.float32(x0), np.float32(x1) - v.X), r)


def sides(v, d2, y0, y1):
    """What lies inside a side view's map and between y0 and y1 on both sides at once."""
    a = np.abs(v.Y)
    return np.broadcast_to(np.minimum(np.minimum(a - y0, y1 - a), d2[:, None, :]), v.F.shape)


def block(xr, yr, zr, r=.06, vox=.03):
    """A small box, its edges broken."""
    xr, yr, zr = sorted(xr), sorted(yr), sorted(zr)
    v = vol((xr[0] - .1, xr[1] + .1), (yr[0] - .1, yr[1] + .1), (zr[0] - .1, zr[1] + .1), vox)
    return v.add(v.box(xr, yr, zr, r)).mesh()


def mirrored(p):
    return join([p, B.at(p, mirror=True)])


# ================================================================ the receiver
SHELL = fillet(P((0, 3.9), (1.9, 2), (26, 2), (26, 10.6), (14.6, 10.6), (14.6, 9), (1.1, 9), (0, 8.4)), [1.0, 1.1, 0, 0, .1, .1, .8, .7])
GAUGE = pill(13.85, 18.2, 3.15, 4.1)


def shell():
    v = vol((X(-.1) - .1, X(23.9) + .1), (-3.15, 3.15), (Z(10.7), Z(1.9)), .036)
    v.add(v.plate(SHELL, HW, r=.90))
    v.cut(v.box((X(23.9), 99), (-9, 9), (-99, 99)))
    # the long shoulder that catches the light, and the seam under it
    v.add(v.plate(fillet(P((1.4, 3.1), (23.6, 3.1), (23.6, 4.5), (2.2, 4.5)), .3), HW + .14, r=.10), r=.05)
    v.cut(np.broadcast_to(np.minimum(np.minimum(v.Z - Z(6.11), Z(5.98) - v.Z), np.minimum(.18 - v.F, X(4.4) - v.X)), v.F.shape), r=.015)
    v.cut(np.broadcast_to(np.minimum(np.minimum(v.X - X(4.2), X(4.4) - v.X), np.minimum(.25 - v.F, Z(5.98) - v.Z)), v.F.shape))                      # the seam round the back,
    v.cut(sides(v, v.side(P((6.8, 5.98), (23.2, 5.98), (23.2, 6.11), (6.8, 6.11))), HW - .06, 9), r=.015)      # and what shows of it further on
    v.cut(v.box((X(3.9), 99), (-9, 9), (-99, Z(6.62))))                                                     # under the casting there is nothing to see, so there is nothing
    # high on each side: a raised rim, and in it the slot the seven lamps stand in
    v.add(v.plate(pill(13.2, 18.8, 2.72, 4.5), HW + .30, r=.09), r=.04)
    v.cut(sides(v, v.side(GAUGE), 1.62, 9), r=.06)
    # the red light's seat
    v.cut(sides(v, v.side(pill(4.1, 6.9, 4.65, 6.05)), HW - .55, 9), r=.03)
    # the cell comes up in here, and the back is open behind its panel
    v.cut(v.box((WELL[0], WELL[1]), (-WELL[2], WELL[2]), (-99, Z(6.3)), r=.10))
    v.cut(v.box((X(-1), X(2.2)), (-1.42, 1.42), (Z(7.55), Z(4.75)), r=.12), r=.08)
    # a low place a palm has made on the top behind the handle, and three knocks
    v.cut(v.capsule((X(2.6), .2, Z(2) + 7.94), (X(5.0), -.1, Z(2) + 7.95), 8.0), r=.10)
    for a, b, r in (((X(.55), -2.2, Z(3.0) + .12), (X(.95), -2.6, Z(2.75) + .15), .10), ((X(21.3), 2.95, Z(2.2)), (X(21.6), 2.85, Z(2.02)), .12), ((X(9.2), -2.98, Z(2.15)), (X(9.7), -2.9, Z(2.05)), .09)):
        v.cut(v.capsule(a, b, r), r=.05)
    return v.mesh()


def heatsink():
    """What is seen through the panel's slots: thin brass, standing close."""
    return join([block((X(.35), X(2.0)), (y - .05, y + .05), (Z(7.5), Z(4.8)), .02, .03) for y in np.linspace(-1.2, 1.2, 8)])


def lamps_in():
    """Seven in each slot. (verts, tris, bend) by lamp, and what they stand in."""
    z0, z1, y = Z(4.02), Z(3.23), 2.18
    lamp = [mirrored(turned([(z0 + .16, 0), (z0 + .16, .15), (z0 + .22, .235), (z1 - .22, .235), (z1 - .16, .15), (z1 - .16, 0)], (LAMP0 + LAMP_STEP * i, -y, 0), 'z', 16)) for i in range(7)]
    seat = []
    for i in range(7):
        x = LAMP0 + LAMP_STEP * i
        seat += [turned([(z0 - .1, 0), (z0 - .1, .29), (z0 + .20, .29), (z0 + .24, .25), (z0 + .24, 0)], (x, -y, 0), 'z', 16), turned([(z1 - .24, 0), (z1 - .24, .25), (z1 - .20, .29), (z1 + .1, .29), (z1 + .1, 0)], (x, -y, 0), 'z', 16)]
        seat += [turned([(z0, 0), (z0, .055), (z1, .055), (z1, 0)], (x, -y, 0), 'z', 8)]                   # the wire that is left when it is out
    return lamp, mirrored(join(seat))


FRAME = fillet(P((3.1, 6.2), (26, 6.2), (26, 11), (21.9, 11), (21.4, 8.85), (8.6, 8.85), (7.9, 9.7), (7.9, 10.2), (3.6, 10.2), (3.1, 9)), [3.0, 0, 0, .15, .9, .9, .3, .1, .4, .4])
BLOCK = fillet(P((14.3, 8.6), (21.9, 8.6), (21.9, 11), (14.9, 11), (14.3, 10.5)), .15)
GRIP = P((3.4, 8.4), (8.0, 8.4), (7.7, 11), (7.95, 15.95), (5.0, 16), (4.0, 14.2), (3.95, 12), (3.65, 10.4))
TURN = [(3.3, 6.35)]


def frame():
    """One bent casting, proud of the shell: the lower arm, the root of the grip, a leg down its front, and the block the cell goes up through."""
    v = vol((X(3.0) - .1, X(23.9) + .1), (-3.5, 3.5), (Z(11.4), Z(6.0)), .036)
    v.add(v.plate(FRAME, ARM, r=.52))
    v.cut(v.box((X(23.9), 99), (-9, 9), (-99, 99)))
    v.add(v.plate(BLOCK, HW + .05, r=.22), r=.06)
    edge = fillet(P((6.2, 6.35), (23.6, 6.35), (23.6, 6.75), (6.2, 6.75)), .15)                             # its bright upper edge
    v.add(v.plate(edge, ARM + .05, r=.04), r=.03)
    # a panel line let into each side of the arm, as a mould leaves it
    ln = fillet(P((9.4, 7.15), (21.9, 7.15), (21.9, 8.35), (9.4, 8.35)), .4)
    e = v.side(np.vstack([ln, ln[:1]]), width=.055)
    v.cut(sides(v, e, ARM - .05, 9), r=.015)
    for px, pz in ((6.2, 7.7), (22.9, 7.6), (22.9, 10.1)):                                                  # washers let in for its screws
        for sg in (1, -1):
            v.cut(v.rody(X(px), Z(pz), .46, *sorted((sg * (ARM - .07), sg * 9))), r=.03)
    lip = v.box((X(14.5), X(21.5)), (-2.4, 2.4), (Z(11.3), Z(10.85)), r=.08)                                # the well's mouth
    v.add(lip, r=.03)
    v.cut(v.box((WELL[0], WELL[1]), (-WELL[2], WELL[2]), (-99, 99), r=.10), r=.13)
    v.cut(v.box((X(7.9), X(9.9)), (-.32, .32), (Z(9.6), Z(8.0)), r=.05), r=.04)                             # the trigger comes out here
    v.cut(v.box((X(4.4), X(14.2)), (-HW + .35, HW - .35), (Z(7.6), 9)))                                       # under the shell nobody sees it: hollow
    for a, b, r in (((X(11.2), -3.30, Z(8.7)), (X(12.0), -3.28, Z(8.6)), .10), ((X(17.8), 3.30, Z(6.9)), (X(18.1), 3.32, Z(7.5)), .07)):
        v.cut(v.capsule(a, b, r), r=.05)
    return v.mesh()


def grip():
    """The old one's section to a millimetre: his hands were made on it."""
    v = vol((X(3.2) - .1, X(8.2) + .1), (-1.7, 1.7), (Z(16.3), Z(8.1)), .026)
    q = fillet(GRIP, [.2, .3, 1.5, .9, .9, .8, 1.5, 1.2])
    d = v.side(q)
    t = 1 - np.clip(d / 1.70, 0, 1)
    h = (1.42 - 1.12 + 1.12 * np.sqrt(np.clip(1 - t ** 2, 0, 1))).astype(np.float32)
    v.add(v.plate(d, h, r=.10))
    v.cut(v.box((-99, 99), (-9, 9), (Z(8.45), 99)))
    for sg in (1, -1):                                                                                      # the rubber is let into it
        v.cut(np.broadcast_to(np.minimum(np.minimum(sg * v.Y - (h - .05)[:, None, :], v.side(CHEEK)[:, None, :]), 9), v.F.shape))
    return v.mesh()


CHEEK = fillet(P((4.45, 10.75), (7.35, 10.75), (7.55, 15.4), (5.35, 15.4), (4.5, 14.0)), .5)


def rubber():
    """A cheek of black rubber on each side, three flutes down it, the middles rubbed flat; and the heel."""
    v = vol((X(4.2), X(8.2) + .1), (-1.75, 1.75), (Z(16.25), Z(10.5)), .026)
    d = v.side(fillet(GRIP, [.2, .3, 1.5, .9, .9, .8, 1.5, 1.2]))
    t = 1 - np.clip(d / 1.70, 0, 1)
    h = (1.42 - 1.12 + 1.12 * np.sqrt(np.clip(1 - t ** 2, 0, 1))).astype(np.float32)
    inn = v.side(CHEEK) - .025
    a = np.abs(v.Y)
    v.add(np.broadcast_to(np.minimum(np.minimum(h[:, None, :] + .02 - a, a - (h[:, None, :] - .16)), inn[:, None, :]), v.F.shape))
    for i, (q0, q1) in enumerate(((11.1, 14.5), (11.2, 15.0), (11.3, 15.1))):
        f = v.side(pill(4.78 + i * .95, 5.27 + i * .95, q0, q1))
        up = .085 * np.clip(f / .16, 0, 1) ** .6
        v.add(np.broadcast_to(np.minimum(np.minimum((h + up)[:, None, :] - a, a - (h[:, None, :] - .1)), f[:, None, :] + .001), v.F.shape))
    v.add(v.plate(fillet(P((4.9, 15.75), (8.05, 15.75), (8.05, 16.15), (5.15, 16.15)), .25), 1.18, r=.22))
    return v.mesh()


def guard():
    v = vol((X(7.3), X(15.2)), (-.45, .45), (Z(12.2), Z(9.9)), .022)
    line = fillet(P((7.5, 11.55), (8.3, 11.55), (13.2, 11.55), (14.7, 10.4)), [0, .8, 1.6, 0], 12)
    return v.add(v.plate(np.array(line), .29, r=.09, width=.44)).mesh()


def trigger():
    p = np.array(fillet(P((8.35, 8.3), (8.15, 10.0), (8.7, 11.05)), 1.2, 14))
    v = vol((X(7.6), X(9.4)), (-.42, .42), (Z(11.5), Z(7.9)), .016)
    v.add(v.plate(p, .22, r=.08, width=np.interp(np.linspace(0, 1, len(p)), [0, .4, 1], [.62, .44, .30])))
    for i in range(3):
        for a, b in zip(p[5:-3:2], p[7:-1:2]):
            v.cut(v.capsule((a[0] + .20, (i - 1) * .11, a[1]), (b[0] + .19, (i - 1) * .11, b[1]), .020))
    return v.mesh()


def panel():
    """Sawn out of a wall sign with a hacksaw: no edge of it quite straight, one corner taken off twice, five slots of which the last ran wide."""
    v = vol((X(-.16) - .12, X(.22)), (-2.35, 2.35), (Z(8.35), Z(4.05)), .022)
    out = [(-2.08, Z(8.02)), (-1.66, Z(8.36) + .34), (1.70, Z(8.13)), (2.13, Z(7.72)), (2.09, Z(4.66)), (1.72, Z(4.27)), (.3, Z(4.33)), (-1.55, Z(4.29)), (-1.98, Z(4.52)), (-2.12, Z(4.95))]
    v.add(sect(v, fillet(out, .10, 4), X(-.16), X(.2), .05))
    slots = ((-1.22, 1.20, 7.18, .175, .03), (-1.27, 1.17, 6.46, .165, -.02), (-1.18, 1.25, 5.76, .18, .04), (-1.25, 1.12, 5.07, .21, -.09))
    for y0, y1, q, w, lean in slots:
        v.cut(v.capsule((-20, y0, Z(q) - lean), (-20, y1, Z(q) + lean), w) * 0 + np.broadcast_to(_stroke(v, (y0, Z(q) - lean), (y1, Z(q) + lean), w), v.F.shape), r=.03)
    v.cut(np.broadcast_to(np.minimum(_stroke(v, (1.17, Z(6.46) - .02), (1.52, Z(6.46) - .10), .035), X(-.16) + .09 - v.X), v.F.shape))          # where the saw jumped
    for y, q in ((1.66, 4.85), (-1.66, 4.85), (1.66, 7.6), (-1.66, 7.6)):
        v.cut(np.broadcast_to(np.minimum(.33 - np.hypot(v.Y - y, v.Z - Z(q)), X(-.16) + .05 - v.X), v.F.shape), r=.02)
    return v.mesh()


def _stroke(v, a, b, r):
    """A round-ended stroke seen from behind, right through."""
    a, b = np.float32(a), np.float32(b)
    d = b - a
    t = np.clip(((v.Y - a[0]) * d[0] + (v.Z - a[1]) * d[1]) / float(d @ d), 0, 1)
    return np.float32(r) - np.hypot(v.Y - a[0] - t * d[0], v.Z - a[1] - t * d[1])


def handle():
    """The low handle on top, daylight under it."""
    v = vol((X(5.7), X(21.1)), (-1.15, 1.15), (Z(2.35), Z(-.1)), .026)
    d = v.side(fillet(P((5.9, 2.6), (5.9, .1), (20.9, .1), (20.9, 2.6)), [0, 2.3, .15, 0]))
    t = 1 - np.clip(d / .70, 0, 1)
    v.add(v.plate(d, (.42 + .58 * np.sqrt(np.clip(1 - t ** 2, 0, 1))).astype(np.float32), r=.06))
    v.cut(v.box((-99, 99), (-9, 9), (-99, Z(2.28))))
    win = fillet(P((10.9, .95), (18.05, .95), (18.05, 1.95), (10.9, 1.95)), .18)
    v.add(v.meet(v.plate(np.vstack([win, win[:1]]), 1.05, r=.05, width=.34), np.broadcast_to(np.abs(v.Y) - .5, v.F.shape)), r=.05)     # a rolled lip round it
    v.cut(v.plate(win, 9, r=0), r=.07)
    for px in (7.2, 20.35):                                                                                 # drilled and tapped for a sight, and filled
        v.cut(np.broadcast_to(np.minimum(.24 - np.hypot(v.X - X(px), v.Y), v.Z - (Z(.1) - .05)), v.F.shape))
    v.cut(v.capsule((X(12.1), -1.0, Z(.2)), (X(12.9), -1.02, Z(.18)), .09), r=.05)
    return v.mesh()


def treads():
    """Ten steel steps along the handle, and a groove down the middle of them to look along."""
    v = vol((X(8.4), X(20.0)), (-.75, .75), (Z(.35), Z(-.12)), .020)
    for i in range(10):
        v.add(v.box((X(8.6 + i * 1.18), X(9.1 + i * 1.18)), (-.62, .62), (Z(.28), Z(-.03)), r=.05))
    v.cut(v.capsule((X(8), 0, Z(-.03) + .10), (X(20.5), 0, Z(-.03) + .10), .22), r=.02)
    return v.mesh()


def bezels():
    out = []
    v = vol((X(3.8), X(7.2)), (-3.25, -2.2), (Z(6.35), Z(4.35)), .020)
    v.add(v.meet(v.plate(pill(4.0, 7.0, 4.55, 6.15), .24, r=.08, y=-2.96), v.plate(pill(4.0, 7.0, 4.55, 6.15), 9, r=0)))
    v.cut(v.plate(pill(4.34, 6.66, 4.89, 5.81), 9, r=0), r=.06)
    out.append(mirrored(v.mesh()))
    return join(out)


def lens():
    """Red glass, ribbed on its inside as a lamp's is."""
    v = vol((X(4.1), X(6.9)), (-3.12, -2.3), (Z(6.05), Z(4.65)), .020)
    d = v.side(pill(4.28, 6.72, 4.83, 5.87))
    top = 3.02 - .30 * (1 - np.clip(d / .55, 0, 1)) ** 2
    v.add(np.broadcast_to(np.minimum(np.minimum(top[:, None, :] + v.Y, d[:, None, :]), -v.Y - 2.4), v.F.shape))
    for x in np.arange(X(4.5), X(6.6), .26):
        v.cut(v.capsule((x, -3.05, Z(5.9)), (x, -3.05, Z(4.8)), .035), r=.02)
    return mirrored(v.mesh())


def ring():
    """The light ring that ends the shell, and the wall behind it the hoses and rods come out of."""
    v = vol((X(23.3) - .1, X(24.1) + .1), (-3.5, 3.5), (Z(11.05) - .1, Z(1.95) + .1), .032)
    v.add(sect(v, boxy(HW + .42, Z(11.05), Z(1.95), .95, .4), X(23.3), X(24.1), .10))
    v.cut(sect(v, boxy(HW - .02, Z(10.3), Z(2.72), .6, .4), X(23.85), 99), r=.05)
    v.cut(sect(v, boxy(HW - .3, Z(10.2), Z(2.6), .6, .4), -99, X(23.45)))
    return v.mesh()


def terminals():
    """Behind the coil, seen from above (PLSGA0): an olive spine, brown clips, black boxes outside; and the silver that lies on them."""
    moss, tan, black, silver = [], [], [], []
    v = vol((X(21.0), X(26.2)), (-1.2, 1.2), (Z(2.4), Z(.95)), .024)
    v.add(v.plate(fillet(P((21.1, 2.4), (25.9, 2.4), (25.9, 1.7), (24.6, 1.25), (21.1, 1.25)), .1), 1.05, r=.13))
    v.add(v.box((X(23.6), X(26.1)), (-.28, .28), (Z(1.6), Z(1.02)), r=.05), r=.04)
    for x in (22.0, 22.85, 23.7):
        v.cut(v.box((X(x), X(x) + .10), (-9, 9), (Z(1.36), 9)))
    moss.append(v.mesh())
    silver.append(block((X(21.2), X(23.6)), (-.17, .17), (Z(1.4), Z(1.08)), .05))
    for i in range(3):
        silver += [block((X(21.35 + i * .85), X(21.75 + i * .85)), (.19 * s if s > 0 else -.82, .82 if s > 0 else -.19), (Z(1.4), Z(1.14)), .05) for s in (1, -1)]
    for y in (1, -1):
        tan.append(block((X(21.2), X(23.2)), (y * 1.62 - .36, y * 1.62 + .36), (Z(2.3), Z(1.62)), .09))
        silver += [block((X(21.45 + i * .95), X(21.95 + i * .95)), (y * 1.62 - .27, y * 1.62 + .27), (Z(1.7), Z(1.52)), .05) for i in range(2)]
        black.append(block((X(20.8), X(23.2)), (y * 2.42 - .36, y * 2.42 + .36), (Z(2.75), Z(1.72)), .09))
        silver.append(block((X(21.1), X(22.6)), (y * 2.42 - .27, y * 2.42 + .27), (Z(1.8), Z(1.62)), .05))
    return dict(spine=join(moss), clips=join(tan), boxes=join(black), silver=join(silver))


# ================================================================ the coil
def neck(a, c):
    """A black box, open between its ribs: the winding's ends, the rods and the hoses are in it."""
    v = vol((X(a) - .2, X(c) + .2), (-3.05, 3.05), (Z(10.1), Z(2.9)), .032)
    v.add(sect(v, boxy(COIL - .75, Z(10), Z(3), .25, .8), X(a) - .1, X(c) + .1, .05))
    v.cut(sect(v, boxy(COIL - 1.25, Z(9.7), Z(3.3), .25, .6), -99, 99), r=.04)
    for q0, q1 in ((4.85, 5.95), (6.85, 7.95), (8.85, 9.75)):
        v.cut(v.box((X(a) + .28, X(c) - .28), (-9, 9), (Z(q1), Z(q0)), r=.05), r=.05)
    v.cut(v.box((X(a) + .5, X(c) - .5), (-1.9, 1.9), (Z(3.6), 9), r=.1), r=.05)                              # and on top, where he looks
    return v.mesh()


def neck_ribs(a, c):
    out = []
    for q in (4.05, 6.05, 8.05):
        out.append(mirrored(block((X(a), X(c)), (-(COIL - .52), -2.72), (Z(q + .72), Z(q)), .10)))
    out.append(mirrored(block((X(a), X(c)), (-(COIL - .71), -(COIL - .93)), (Z(3.2), Z(2.93)), .05)))
    return join(out)


def fin(i, seed):
    """One of eight, a ring by itself. A step round its rim, bolt bosses inside, holes for two hoses and two rods a side; each knocked about in its own way."""
    x = FIN[i]
    lo, hi, cut = Z(10.95), Z(2), .95
    v = vol((x - FW - .06, x + FW + .06), (-3.8, 3.8), (lo - .08, hi + .08), .031)
    v.add(sect(v, boxy(COIL, lo, hi, cut, .8, .85), x - FW, x + FW, .13))
    g = np.maximum(np.abs(v.X - x) - .10, 0)                                                               # a shallow line round the middle of its rim, as a mould leaves
    t = Vol.__new__(Vol)
    t.x, t.z, t.vox = v.y, v.z, v.vox
    rim = t.side(np.asarray(boxy(COIL, lo, hi, cut, .8, .85), float))[None]
    v.cut(np.broadcast_to(.045 - np.hypot(g, np.maximum(rim, 0)), v.F.shape), r=.02)
    v.cut(sect(v, boxy(COIL - 1.0, lo + .95, hi - .95, .8, .7, .5), -99, 99), r=.10)
    for y, z in HOSE:
        v.cut(v.rodx(y, z, .39, -99, 99), r=.04)
    for y, z in RODS:
        v.add(v.rodx(y, z, .42, x - FW + .10, x + FW - .10, .06), r=.10)
        v.cut(v.rodx(y, z, .19, -99, 99))
    r = np.random.default_rng(seed)
    for _ in range(3):                                                                                      # chipped, low on the sides and along the bottom, where it is set down
        s, z0 = r.choice((-1, 1)), r.uniform(lo + .2, 1.5)
        e = x + r.choice((-1, 1)) * FW
        y0 = COIL + .02 if z0 > lo + .9 else COIL - .8 + (z0 - lo)
        v.cut(v.capsule((e, s * y0, z0), (e + r.uniform(-.1, .1), s * (y0 + .04), z0 + r.uniform(.05, .35)), r.uniform(.07, .14)), r=.03)
    return v.mesh()


RODS = [(y, z) for y in (-2.32, 2.32) for z in (Z(2) - 1.28, Z(10.95) + 1.24)]


def coil_ends():
    """The thin lips at either end of the eight."""
    out = []
    for x0, x1 in ((X(25.55), X(25.8)), (X(40.72), X(41.1))):
        v = vol((x0 - .05, x1 + .05), (-3.9, 3.9), (Z(10.95) - .15, Z(2) + .15), .036)
        v.add(sect(v, boxy(COIL + (.1 if x1 > 30 else -.25), Z(10.95) - .05, Z(2) + (.06 if x1 > 30 else -.2), .95, .8, .85), x0, x1, .06))
        v.cut(sect(v, boxy(COIL - 1.0, Z(10.95) + .95, Z(2) - .95, .8, .7, .5), -99, 99), r=.05)
        for y, z in HOSE:
            v.cut(v.rodx(y, z, .39, -99, 99), r=.03)
        out.append(v.mesh())
    return join(out)


def tabs():
    """The silver strip along the top corners: a clip on every fin."""
    v = vol((-FW + .1, FW - .1), (-.6, .6), (-.38, .18), .020)
    v.add(v.box((-FW + .16, FW - .16), (-.50, .50), (-.3, .10), r=.07))
    v.cut(v.box((-FW + .42, FW - .42), (-.24, .24), (.055, 9), r=.03), r=.03)
    one, out = v.mesh(), []
    for x in FIN:
        for y in (1, -1):
            out.append(B.at(one, (x, y * (COIL - .475), Z(2) - .475), (-45 * y, 0, 0)))
    return join(out)


def rods():
    """Four long bolts that hold the eight together, a nut at each end."""
    a, c = X(23.8), X(43.2)
    out = [turned([(a, 0), (a, .17), (c, .17), (c, 0)], (0, y, z), n=14) for y, z in RODS]
    for y, z in RODS:
        for x in (X(25.55) - .42, X(41.1)):
            out.append(turned([(x, 0), (x, .30), (x + .06, .36), (x + .36, .36), (x + .42, .30), (x + .42, 0)], (0, y, z), n=6))
    return join(out)


def winding():
    """Two layers of copper round the tube, from end to end."""
    a, c = X(25.7), X(41.0)
    return join([B.at(B.spring(1.98, .20, 46, c - a, 22, 8), (a, 0, BORE)), B.at(B.spring(1.64, .16, 34, c - a, 14, 6), (a, 0, BORE))])


def tube():
    """What it all happens in: white porcelain, open at the front, its mouth in the head. Inside it is turned in steps."""
    a, c = X(24.0), X(43.95)
    steps = []
    for x in np.arange(a + 2.0, c - .5, .62)[::-1]:
        steps += [(x + .40, .92), (x + .34, 1.04), (x + .06, 1.04), (x, .92)]
    return turned([(a, 0), (a, 1.36), (X(41.6), 1.36), (X(42.1), 1.62), (X(42.4), 1.62), (X(42.6), 1.40), (c - .1, 1.40), (c, 1.30), (c, 1.0), (c - .1, .92)] + steps + [(a + 1.4, .92), (a + 1.4, 0)], (0, 0, BORE), n=60)


def pilot():
    """The lit end: a point that never quite goes out."""
    x = X(41.4)
    return turned([(x - 4, 0), (x - 4, .34), (x, .34), (x + .5, .30), (x + 1.1, .16), (x + 1.35, .05), (x + 1.37, 0)], (0, 0, BORE), n=28), \
        turned([(x - 1.6, .30), (x - 1.6, .95), (x - 1.2, .95), (x - 1.2, .52), (x - .5, .52), (x - .5, .30)], (0, 0, BORE), n=36)


def transformer():
    """Under the winding: an iron can in two steps with porcelain between."""
    z, a, c = Z(8.45), X(24.3), X(43.0)
    n = 5
    w = (c - a) / n
    iron, white = [], []
    for i in range(n):
        x = a + w * i
        p = [(x + .30, 0), (x + .30, 1.95), (x + .42, 2.10)]
        for k in np.arange(x + .9, x + w - .8, .55):
            p += [(k, 2.10), (k + .06, 1.98), (k + .20, 1.98), (k + .26, 2.10)]
        iron.append(turned(p + [(x + w - .42, 2.10), (x + w - .30, 1.95), (x + w - .30, 0)], (0, 0, z), n=44))
        white.append(turned([(x - .30, 0), (x - .30, 1.70), (x - .18, 1.82), (x + .18, 1.82), (x + .30, 1.70), (x + .30, 0)], (0, 0, z), n=40))
    return join(iron), join(white[1:])


def hoses():
    """Three olive ones, and a red one that is not off this gun."""
    def run(y, z, r, wave, seed, a=X(24.2), c=X(42.9)):
        t = np.linspace(0, 1, 90)
        g = np.random.default_rng(seed).uniform(0, 6, 3)
        w = np.clip(np.minimum(t, 1 - t) * 8, 0, 1)
        p = np.c_[a + (c - a) * t, y + wave * w * np.sin(t * 9 + g[0]), z + wave * w * np.sin(t * 13 + g[1])]
        rr = r * (1 + .018 * np.sin(t * 60 + g[2]))
        return B.tube(p, rr, 16)
    old = [run(y, z, .325, .03, k) for k, (y, z) in enumerate(HOSE) if k != 1]
    red = run(*HOSE[1], .355, .02, 7)
    barbs, crimp = [], []
    for k, (y, z) in enumerate(HOSE):
        for x, s in ((X(23.85), 1), (X(43.2), -1)):
            barbs.append(turned([(x + s * u, r) for u, r in ((0, 0), (0, .40), (.18, .40), (.22, .24), (.55, .24), (.6, 0))], (0, y, z), n=6 if k != 1 else 20))
            if k != 1:
                crimp.append(turned([(x + s * u, r) for u, r in ((.48, .33), (.48, .39), (.62, .39), (.68, .36), (.86, .36), (.92, .39), (1.1, .39), (1.1, .33))], (0, y, z), n=22))
    return join(old), red, join(barbs + crimp)


def clamp():
    """A screw clamp: a slotted band, the housing, its screw, and the tail of the band that nobody cut off."""
    v = vol((-.42, .42), (-.62, .62), (-.55, .82), .014)
    r = np.hypot(v.Y, v.Z)
    v.add(v.meet(np.broadcast_to(np.minimum(.425 - r, r - .35), v.F.shape), np.broadcast_to(.30 - np.abs(v.X), v.F.shape), .015))
    for k in range(26):
        t = 2 * math.pi * k / 26
        if math.cos(t) < .72:
            v.cut(v.capsule((-.16, .44 * math.sin(t), .44 * math.cos(t)), (.16, .44 * math.sin(t + .10), .44 * math.cos(t + .10)), .022))
    v.add(v.box((-.33, .33), (-.26, .26), (.36, .52), r=.03), r=.02)
    v.add(v.capsule((0, -.30, .56), (0, .24, .56), .135), r=.02)
    v.add(v.meet(np.broadcast_to(.17 - np.hypot(v.X, v.Z - .56), v.F.shape), np.broadcast_to(np.minimum(-.24 - v.Y, v.Y + .44), v.F.shape), .02))
    v.cut(v.box((-.03, .03), (-9, -.36), (0, 9)))
    v.add(v.box((-.24, .24), (.10, .58), (.425, .475), r=.02))
    return v.mesh()


def clamps():
    y, z = HOSE[1]
    one = clamp()
    return join([B.at(one, (X(23.85) + 1.05, y, z), (-22, 0, 0)), B.at(one, (X(43.2) - 1.10, y, z), (24, 0, 0))])


# ================================================================ the head
def head():
    lo, hi = Z(11), Z(2)
    v = vol((X(43) - .1, X(52.6) + .1), (-4.4, 4.4), (lo - .1, Z(1.8) + .1), .038)
    v.add(sect(v, dome(HEAD, lo, hi, 1.05), X(43), X(52.6), .10))
    v.add(v.box((X(43.6), X(52.5)), (-.6, .6), (0, Z(1.8)), r=.10), r=.08)                                   # the spine down the middle
    # the black gap between hood and jaw, and a step where the collar ends
    v.cut(v.meet(sides(v, v.side(P((44.1, 7.15), (54, 7.15), (54, 8.0), (44.1, 8.0))), HEAD - .75, 9), v.F * 0 + 9), r=.05)
    v.cut(np.broadcast_to(np.minimum(.05 - np.abs(v.X - X(44.1)), np.maximum(np.abs(v.Y) - (HEAD - .10), v.Z - (hi - .12))), v.F.shape), r=.02)
    # hollow: the cage goes round in here
    v.cut(sect(v, dome(HEAD - .55, Z(7.2), hi - .6, .3), X(43.55), 99), r=.08)
    v.cut(v.rodx(0, BORE, 1.68, -99, X(44)), r=.05)
    v.cut(sect(v, boxy(HEAD - .75, lo + .75, Z(8.3), .3, .8), X(43.55), 99), r=.05)
    v.cut(sect(v, boxy(2.35, Z(9.9), Z(6.4), .3, .4), -99, X(43.7)), r=.05)                                 # the transformer's end comes in low
    for y, z in HOSE + RODS:
        v.cut(v.rodx(y, z, .43, -99, X(43.7)))
    for i in range(4):                                                                                      # four slots over the rounded top, either side of the spine
        x0, x1 = X(45.1 + i * 1.95), X(45.1 + i * 1.95) + .92 * S
        xm, r = (x0 + x1) / 2, .46 * S
        d = np.where(v.Z > Z(5.75), r - np.abs(v.X - xm), r - np.hypot(v.X - xm, v.Z - Z(5.75)))
        v.cut(np.broadcast_to(np.minimum(np.minimum(d, np.abs(v.Y) - 1.05), v.Z - Z(7)), v.F.shape), r=.07)
    for a, b, r in (((X(49.2), -4.12, Z(10.1)), (X(50.0), -4.10, Z(9.7)), .10), ((X(44.7), 3.3, Z(2.9) + .35), (X(45.0), 3.6, Z(3.3) + .1), .13)):
        v.cut(v.capsule(a, b, r), r=.06)
    return v.mesh()


def face():
    """The steel front: a plate the shape of the head, a square nose on it, and the hole."""
    lo, hi = Z(11), Z(2)
    v = vol((X(52.1) - .1, MUZZLE + .1), (-4.35, 4.35), (lo - .12, hi + .2), .032)
    v.add(sect(v, dome(HEAD + .12, lo - .02, hi + .08, 1.05), X(52.1), X(53), .12))
    v.add(sect(v, boxy(2.9, Z(6), Z(3), .8, .8, .8), X(52.6), MUZZLE, .12), r=.10)
    v.cut(sect(v, dome(HEAD - .5, Z(7.1), hi - .55, .3), -99, X(52.45)), r=.03)
    v.cut(sect(v, boxy(2.25, Z(5.6), Z(3.4), .55, .55, .3), -99, 99), r=.10)
    for y, z in ((2.55, Z(3.2)), (-2.55, Z(3.2)), (2.7, Z(9.6)), (-2.7, Z(9.6))):
        v.cut(np.broadcast_to(np.minimum(.36 - np.hypot(v.Y - y, v.Z - z), v.X - (X(53) - .06)), v.F.shape), r=.02)
    for y, z, a in ((-1.2, Z(7.4), .5), (1.9, Z(8.3), -.3)):                                                # it has been put down on its nose
        v.cut(v.capsule((X(53) + .03, y, z), (X(53) + .03, y + .8 * math.cos(a), z + .8 * math.sin(a)), .06), r=.03)
    return v.mesh()


def prongs():
    steel, blue = [], []
    for y in (1.15, -1.15):
        s = 1 if y > 0 else -1
        steel.append(turned([(X(51.6), 0), (X(51.6), .22), (X(51.75), .28), (X(53.05), .28), (X(53.25), .20), (X(53.35), .07), (X(53.36), 0)], (0, y, BORE), n=24))
        steel.append(B.tube(spline([(X(51.8), y, BORE), (X(51.85), y + s * .8, BORE), (X(52.15), y + s * 1.55, BORE), (X(52.35), y + s * 1.9, BORE)], 6), .15, 12))
        blue.append(turned([(X(52.0), .26), (X(52.0), .36), (X(52.06), .42), (X(52.2), .42), (X(52.24), .35), (X(52.28), .42), (X(52.44), .42), (X(52.5), .36), (X(52.5), .26)], (0, y, BORE), n=30))
    return join(steel), join(blue)


def cage():
    """Three rings, each narrower than the last, and five bars bent round them. It turns on the beam."""
    x0, x1 = CAGE
    v = vol((x0 - .1, x1 + .1), (-2.85, 2.85), (BORE - 2.85, BORE + 2.85), .030)
    q = np.hypot(v.Y, v.Z - np.float32(BORE))
    for x, w, r0, r1 in ((x0, .75, 2.22, 2.72), (x0 + 5.0, .55, 2.05, 2.46), (x1 - .80, .80, 1.72, 2.26)):
        v.add(v.meet(np.broadcast_to(np.minimum(r1 - q, q - r0), v.F.shape), np.minimum(v.X - x, x + w - v.X), .06))
    for k in range(5):
        pts = [(x, r * math.sin(a), BORE + r * math.cos(a)) for x, r, a in ((x0 + .4 + (x1 - x0 - .8) * t, 2.47 - .48 * t ** 1.6, 2 * math.pi * k / 5 + 1.05 * t) for t in np.linspace(0, 1, 9))]
        for a, b in zip(pts, pts[1:]):
            v.add(v.capsule(a, b, .165), r=.05)
        a = 2 * math.pi * (k + .5) / 5                                                                      # holes that lighten the back ring; one has a weight in it, for balance
        if k != 2:
            v.cut(v.capsule((x0 + .375, 1.9 * math.sin(a), BORE + 1.9 * math.cos(a)), (x0 + .375, 3.2 * math.sin(a), BORE + 3.2 * math.cos(a)), .20), r=.03)
        else:
            v.add(v.capsule((x0 + .375, 2.60 * math.sin(a), BORE + 2.60 * math.cos(a)), (x0 + .375, 2.74 * math.sin(a), BORE + 2.74 * math.cos(a)), .17), r=.02)
    return v.mesh()


def tips():
    """Copper shoes on the front ring, one to a bar, looking at the prongs."""
    out = []
    for k in range(5):
        a = 2 * math.pi * k / 5 + 1.05
        c, s = math.cos(a), math.sin(a)
        out.append(B.tube([(CAGE[1] - .75, 1.70 * s, BORE + 1.70 * c), (CAGE[1] - .3, 1.62 * s, BORE + 1.62 * c), (CAGE[1] + .05, 1.50 * s, BORE + 1.50 * c)], [.15, .17, .08], 10))
    return join(out)


def inner_coil():
    a = X(44.2)
    c = B.spring(1.36, .17, 7, 4.4, 40, 12)
    c[0][:, 1:] *= (1 - .16 * np.clip(c[0][:, 0] / 4.4, 0, 1))[:, None]                                      # it draws in toward the front
    legs = [B.tube([(a - .9, 0, BORE + 1.36), (a - .2, 0, BORE + 1.36), (a + .05, .05, BORE + 1.36)], .17, 10)]
    return join([B.at(c, (a, 0, BORE))] + legs)


def head_fittings():
    out = [mirrored(block((X(44.6), X(51.6)), (-(HEAD + .10), -(HEAD - .35)), (Z(8.65), Z(8.15)), .06))]
    for y in (1, -1):
        out += [B.at(B.screw(.14, 'rivet'), (X(44.6 + i * 1.95), y * .82, hi_at(.82) - .02), (-90, 0, 0)) for i in range(4)]
    return join(out)


def hi_at(y):
    d = np.array(dome(HEAD, Z(11), Z(2)))
    k = d[:, 1] > 3
    o = np.argsort(d[k][:, 0])
    return float(np.interp(y, d[k][o][:, 0], d[k][o][:, 1]))


# ================================================================ the cell
MAG = fillet(P((15.2, 6.7), (20.8, 6.7), (20.8, 14.05), (17.9, 14.05), (15.2, 11.35)), [.25, .25, .55, .2, .2])
PANES = ((15.6, 11.7), (17.2, 13.1), (19.1, 13.6))


def cell():
    v = vol((X(15.2) - .15, X(20.8) + .15), (-2.1, 2.1), (Z(14.1), Z(6.6)), .028)
    v.add(v.plate(MAG, 1.78, r=.27))
    for x0, q1 in PANES:
        v.add(v.plate(pill(x0, x0 + 1.25, 7.5, q1), 1.95, r=.10), r=.03)
        v.cut(sides(v, v.side(pill(x0 + .22, x0 + 1.03, 7.72, q1 - .22)), 1.05, 9), r=.09)
        n = int((q1 - 7.9) / 1.5)
        for q in np.linspace(7.72, q1 - .22, n + 2)[1:-1]:                                                  # a bar across every so often: it gets dropped
            for y in (1, -1):
                v.add(v.capsule((X(x0 + .1), y * 1.76, Z(q)), (X(x0 + 1.15), y * 1.76, Z(q)), .085), r=.05)
    v.cut(v.box((X(15.62), X(20.42)), (-1.3, 1.3), (Z(6.95), 9), r=.08), r=.05)                              # its top is let in for the contacts
    v.cut(v.capsule((X(20.85), -1.2, Z(11.9)), (X(20.85), -.6, Z(12.1)), .09), r=.05)
    return v.mesh()


STEPS = 10                                      # of the charge: four shots each, and they go from the top down, as anything runs out of a bottle


def charge():
    """What it holds, behind three windows a side: ten layers of it, the lowest first."""
    z0, z1, out = Z(13.6), Z(7.5), []
    for i in range(STEPS):
        a, b = z0 + (z1 - z0) * i / STEPS + .02, z0 + (z1 - z0) * (i + 1) / STEPS - .02
        v = vol((X(15.6), X(20.4)), (-1.6, 1.6), (a - .1, b + .1), .034)
        for x0, q1 in PANES:
            v.add(v.plate(pill(x0 + .06, x0 + 1.19, 7.56, q1 - .06), 1.50, r=.45))
        v.cut(v.box((-99, 99), (-1.0, 1.0), (-99, 99)))
        v.F = v.meet(v.F, np.broadcast_to(np.minimum(v.Z - np.float32(a), np.float32(b) - v.Z), v.F.shape), .06).astype(np.float32)
        out.append(v.mesh())
    return out


def contacts():
    out = [block((X(15.7), X(20.35)), (-1.22, 1.22), (Z(7.1), Z(6.86)), .04)]
    return out[0], join([block((X(x), X(x + 1.4)), (-.95, .95), (Z(6.9), Z(6.42)), .08) for x in (16.1, 18.6)] +
                          # and a bare wire down each window: what is left to see when the charge is gone
                          [turned([(Z(q1 - .1), 0), (Z(q1 - .1), .075), (Z(7.6), .075), (Z(7.6), 0)], (X(x0 + .625), y, 0), 'z', 10) for x0, q1 in PANES for y in (1.22, -1.22)])


def fingers():
    """What the contacts meet, up in the well: four springs of bronze."""
    out = []
    for x in (16.45, 17.15, 18.95, 19.65):
        out.append(join([B.at(B.tube(spline([(0, -.9, 0), (0, -.3, -.14), (0, .3, -.16), (0, .9, 0)], 6), .10, 8), (X(x), 0, Z(6.3) + .10))]))
    return join(out)


def heel():
    v = vol((X(17.5), X(21.1)), (-2.05, 2.05), (Z(14.4), Z(13.7)), .028)
    v.add(v.plate(fillet(P((17.7, 13.85), (20.95, 13.85), (20.95, 14.25), (18.1, 14.25)), .15), 1.9, r=.14))
    for x in np.linspace(X(18.4), X(20.6), 6):
        v.cut(v.capsule((x, -1.4, Z(14.25)), (x, 1.4, Z(14.25)), .07), r=.03)
    return v.mesh()


def screws():
    f = ARM - .04
    out = [B.both(B.screw(.31, 'slot', a), (X(p), -f, Z(q))) for p, q, a in ((6.2, 7.7, 20), (22.9, 7.6, -35), (22.9, 10.1, 80))]
    out += [B.both(B.screw(.25, 'hex'), (X(p), -HW - (.12 if q < 4.5 else -.01), Z(q))) for p, q in ((2.45, 5.35), (9.4, 5.25), (20.6, 5.25))]
    out += [B.both(B.screw(.30, 'slot', 60), (X(50.9), -HEAD + .02, Z(9.9)))]
    out += [B.at(B.screw(.26, 'hex'), (X(53) - .04, y, Z(q)), (0, 0, 90)) for y, q in ((2.55, 3.2), (-2.55, 3.2), (2.7, 9.6), (-2.7, 9.6))]
    out += [B.at(B.screw(.19, 'slot', a), (X(p), 0, Z(.1) - .02), (-90, 0, 0)) for p, a in ((7.2, 15), (20.35, 70))]
    # the panel's: a slot, a cross, an old hex, and one too big for its hole with half its slot gone
    out += [B.at(B.screw(r, k, a), (X(-.16) + .02, y, Z(q)), (0, 0, -90)) for y, q, r, k, a in ((1.66, 4.85, .24, 'slot', 35), (-1.66, 4.85, .25, 'cross', 10), (1.66, 7.6, .25, 'hex', 0), (-1.66, 7.6, .30, 'slot', -70))]
    return join(out)


# ================================================================ all of it
def like(part, k):
    """SAME's rule carried out: part k is that one turned and moved."""
    R, t = np.array(SAME[k][1], float).reshape(3, 3), np.array(SAME[k][2], float)
    v, f, c = part
    return (v @ R.T + t).astype(np.float32), f, c


def build():
    lamp, seats = lamps_in()
    pt, pc = pilot()
    iron, white = transformer()
    old, red, fit = hoses()
    pr, blue = prongs()
    pad, silver = contacts()
    T = terminals()
    out = dict(shell=shell(), frame=frame(), grip=grip(), rubber=rubber(), guard=guard(), trigger=trigger(), panel=panel(), heatsink=heatsink(), handle=handle(), treads=treads(), bezels=bezels(), lens=lens(), seats=seats,
               ring=ring(), neck=neck(23.9, 26), ribs=neck_ribs(23.9, 26), ends=coil_ends(), tabs=tabs(), rods=rods(), winding=winding(), tube=tube(), pilot=pt, collar=pc, iron=iron, white=white, hoses=old, redhose=red, fittings=fit,
               clamps=clamps(), head=head(), face=face(), prongs=pr, blue=blue, cage=cage(), tips=tips(), coil=inner_coil(), strips=head_fittings(), screws=screws(), fingers=fingers(), cell=cell(), pad=pad,
               contacts=silver, heel=heel(), **T)
    for i in range(4):
        out['fin%d' % (i + 1)] = fin(i, 40 + i)
    for i, c in enumerate(charge()):
        out['charge%d' % (i + 1)] = c
    for i in range(7):
        out['lamp%d' % (i + 1)] = lamp[i]
    for k, (of, _, _) in SAME.items():
        out[k] = like(out[of], k)
    return out


MADE = dict(shell=('blued', 26000), frame=('blued', 28000), grip=('blued', 7000), rubber=('ebonite', 9000), guard=('blued', 2200), trigger=('steel', 2600), panel=('olive_paint', 5500), heatsink=('brass', 700), handle=('blued', 9000),
            treads=('steel', 5000), bezels=('steel', 3000), lens=('ruby', 3000), seats=('steel', 2600), ring=('steel', 6000), neck=('blued', 3500), ribs=('steel', 2600), ends=('tan_polymer', 5000), tabs=('steel', 4800),
            rods=('steel', 700), winding=('copper', 9000), tube=('marble', 6000), pilot=('sapphire', 500), collar=('brass', 700), iron=('black_iron', 3600), white=('marble', 1600), hoses=('ebonite', 3600), redhose=('ebonite', 1800),
            fittings=('steel', 3000), clamps=('steel', 6000), head=('blued', 30000), face=('steel', 9000), prongs=('steel', 1300), blue=('fire_blue', 900), cage=('steel', 11000), tips=('copper', 800), coil=('copper', 5000),
            strips=('steel', 2200), screws=('steel', 8500), fingers=('brass', 800), cell=('blued', 13000), pad=('ebonite', 300), contacts=('steel', 900), heel=('ebonite', 2200),
            spine=('olive_paint', 2200), clips=('bakelite', 900), boxes=('black_paint', 900), silver=('steel', 2600), neck2=('blued', 3500), ribs2=('steel', 2600),
            **{'fin%d' % i: ('tan_paint', 4300) for i in range(1, 9)}, **{'charge%d' % i: ('sapphire', 700) for i in range(1, STEPS + 1)}, **{'lamp%d' % i: ('sapphire', 300) for i in range(1, 8)})

_I = [1, 0, 0, 0, 1, 0, 0, 0, 1]
_TURNED = [-1, 0, 0, 0, -1, 0, 0, 0, 1]
# four fins are sculpted and the other four are those turned about: what was on the right of one is on the left of the other. The two necks are one, and so are the seven lamps
SAME = {'fin%d' % (5 + k): ['fin%d' % (1 + j), _TURNED, [FIN[j] + FIN[4 + k], 0, 0]] for k, j in enumerate((2, 0, 3, 1))}
SAME.update({'lamp%d' % (i + 1): ['lamp1', _I, [LAMP_STEP * i, 0, 0]] for i in range(1, 7)})
SAME.update(neck2=['neck', _TURNED, [X(23.9) + X(43.1), 0, 0]], ribs2=['ribs', _TURNED, [X(23.9) + X(43.1), 0, 0]])

# ---- in the game
BODY = ['shell', 'frame', 'grip', 'rubber', 'guard', 'panel', 'heatsink', 'handle', 'treads', 'bezels', 'lens', 'seats', 'ring', 'neck', 'neck2', 'ribs', 'ribs2', 'ends', 'tabs', 'rods', 'winding', 'tube', 'pilot', 'collar', 'iron', 'white',
        'hoses', 'redhose', 'fittings', 'clamps', 'head', 'face', 'prongs', 'blue', 'coil', 'strips', 'screws', 'fingers', 'spine', 'clips', 'boxes', 'silver'] + ['fin%d' % i for i in range(1, 9)]
CHARGE = ['charge%d' % i for i in range(1, STEPS + 1)]                                    # the lowest first
MOUNTS = dict(muzzle=(MUZZLE, 0, BORE), top=(X(13.75), 0, Z(-.03)), side=(X(48.1), HEAD + .10, Z(8.4)), under=(X(48), 0, Z(11)), stock=(X(-.16), 0, Z(6.1)), charm=(X(6.2), ARM, Z(7.7)))
MAG_MOUNT = (X(19.5), 0, Z(14.25))


def dim(part, p):
    """How much of the picture a place is worth: all of it where his eyes and hands are, less at the far end, little where a thing is seen through a gap, next to nothing where it is covered."""
    x, y, z = p.T
    a, one = np.abs(y), np.ones(len(p))
    r = np.hypot(y, z - BORE)
    if part[:3] == 'fin' and part[3:].isdigit():
        inner = (a < COIL - .85) & (z > Z(10.95) + .8) & (z < Z(2) - .8)
        side = np.abs(x - FIN[int(part[3:]) - 1]) > FW - .05
        return np.where(inner, .32, np.where(side, .46, .87))
    if part == 'shell':
        well = (a < 2.05) & (x > WELL[0] - .1) & (x < WELL[1] + .1) & (z < Z(6.2))
        return np.where((x > X(23.85)) | (z < Z(6.58)) & (x > X(3.88)) & ~well, .12, np.where(well, .4, np.where((z < Z(8.9)) & (a < 2.2) | (x < X(2.3)) & (a < 1.45) & (x > X(.1)), .5, one)))
    if part == 'frame':
        well = (a < 2.1) & (x > WELL[0] - .1) & (x < WELL[1] + .1)
        hid = (x > X(23.85)) | (z > 0) & (a < 3.05) | (z > Z(6.24)) | (a < 2.7) & (z > Z(8.7)) & ~well
        under = (a < ARM - .25) & (z < Z(8.8))
        return np.where(hid, .12, np.where(well, .42, np.where(under, .55, one)))
    if part == 'head':
        inside = (a < HEAD - .50) & (z < Z(2) - .5) & (z > Z(11) + .7) & (x > X(43.5))
        under = z < Z(11) + .05
        return np.where(inside & (z > Z(7.4)), .42, np.where(inside | (x > X(52.55)), .12, np.where((x < X(43.03)) | under, .42, .83)))
    if part == 'face':
        return np.where(x < X(52.5), .22, .82)
    if part == 'tube':
        return np.where(x > X(42.8), .7, .2)
    if part == 'ring':
        return np.where((a > 3.25) | (z > Z(1.95) - .06) | (z < Z(11.05) + .06), 1.0, np.where(x < X(23.5), .12, .4))
    if part.startswith('charge'):
        return np.where(a < 1.15, .25, one)
    if part == 'cell':
        return np.where((a < 1.72) & (z < Z(7.4)) & (x > X(15.3)) & (x < X(20.7)) & (z > Z(13.6)), .3, np.where((a < 1.6) & (z > Z(6.95)), .5, one))
    if part == 'panel':
        return np.where(x > X(-.1), .3, one)
    if part == 'grip':
        return np.where((a > .9) & (z < Z(10.9)), .4, one)
    return one * dict(winding=.21, iron=.20, white=.30, rods=.4, heatsink=.4, fingers=.4, collar=.5, cage=.50, tips=.7, coil=.7, hoses=.55, redhose=.7, neck=.45, neck2=.45, ends=.42, seats=.6, pad=.5, ribs=.8, strips=.85, prongs=.85, blue=.85,
                      heel=.8, boxes=.9, clips=.9).get(part, 1.0)


if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t = time.time()
    json.dump(dict(parts=MADE, pack='plain', sky='gun', same=SAME), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build())
    print('%.0f s' % (time.time() - t))
