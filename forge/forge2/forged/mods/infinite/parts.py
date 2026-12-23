"""DOOM Infinite's own fittings, sculpted: the snake, the faces in its walls, the powers you carry and what the shop has on its shelves.
In cm, facing -y, up +z, middle at 0. ATTACH: what it would put on a gun, standing as forge2/mounts.py says (x ahead, y left, z up)."""
import math

import numpy as np

from ...kit import bin as B
from ...kit.bin import at, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
TAU = 2 * math.pi


def ball(c, r, n=24):
    return turned([(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=c, n=n * 2)


def ring(r, n=56, y=0.0):
    return np.array([(r * math.cos(t), y, r * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)])


# ---------------------------------------------------------------- the snake
def _coil(w=2.3, h=1.5, lift=.34, n=300):
    """Its line in space: a lying eight that goes over itself once."""
    t = np.linspace(.60 * math.pi, 2.45 * math.pi, n)
    p = np.c_[w * np.sin(t), 0 * t, h * np.sin(t) * np.cos(t) * 1.35]
    p[:, 1] = -lift * np.where(t < 1.5 * math.pi, -1, 1) * np.exp(-(np.sin(t) / .34) ** 2)
    return p, np.interp(np.linspace(0, 1, n), [0, .10, .5, .9, 1], [.05, .22, .33, .36, .31])


def snake(vox=.032, w=2.3, h=1.5, lift=.40):
    """The snake that is this place's sign, whole. It has its tail in its mouth and no plans to stop."""
    P, R = _coil(w, h, lift)
    v = Clay((-w - .75, w + .85), (-1.05, 1.0), (-h - .55, h + .55), vox)
    v.add(v.worm(P[::3], R[::3]))
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([0, -1.0, 0])
    for k in range(20, 284, 8):                                                                             # a ridge down its back
        q = P[k] + up * R[k] * .92
        v.add(v.worm([q, q + T[k] * R[k] * .42 + up * R[k] * .10], [R[k] * .20, R[k] * .06]), .03)
    p, t = P[-1], T[-1]
    n = np.cross(t, up)
    f = lambda a, b, c: p + t * a + n * b + up * c
    v.add(v.worm([f(-.05, 0, .02), f(.30, 0, .10), f(.62, 0, .06), f(.88, 0, .0)], [.34, .42, .32, .20]), .10)      # its head
    for s in (1, -1):
        v.add(v.worm([f(.16, s * .30, .22), f(.42, s * .30, .30), f(.66, s * .19, .22)], [.10, .12, .07]), .06)     # brows
        v.cut(v.worm([f(.50, s * .40, .17), f(.52, s * .44, .17)], .085), .02)
        v.cut(v.worm([f(.98, s * .08, .13), f(1.05, s * .09, .13)], .03), .01)
        v.cut(v.worm([f(.30, s * .46, -.02), f(.62, s * .36, -.05), f(.92, s * .20, -.05), f(1.1, s * .06, -.05)], .035), .02)      # the mouth
    return v.mesh()


def snake_eyes(w=2.3, h=1.5, lift=.40):
    P, R = _coil(w, h, lift)
    t = P[-1] - P[-2]
    t /= np.linalg.norm(t)
    n = np.cross(t, (0, -1.0, 0))
    return join([ball(P[-1] + t * .50 + n * s * .365 + (0, -.17, 0), .08, 12) for s in (1, -1)])


# ---------------------------------------------------------------- faces
def spout(vox=.030, hole=.36):
    """The goat-horned man in the wall, smiling, with whatever is behind the wall running out of him. His mouth goes right through."""
    v = Clay((-2.0, 2.0), (-1.45, 1.15), (-1.85, 1.65), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .25), (1.02, .92, 1.10)))
    v.add(v.egg((0, -.18, -.75), (.66, .66, .78)), .25)
    v.add(w(C3((.10, -.86, .42), (.40, -.92, .72), (.86, -.55, .62)), np.linspace(.15, .10, 15)), .08)            # brows, pleased
    v.cut(e((.38, -.88, .28), (.25, .24, .10), turn=22), .04)
    v.add(e((.38, -.66, .26), (.19, .16, .09), turn=22), .02)
    v.add(v.worm([(0, -.88, .42), (0, -1.12, -.04)], [.11, .20]), .10)
    v.add(e((.17, -.96, -.08), (.13, .13, .11)), .05)
    v.add(w(C3((.16, -.92, .02), (.55, -.80, -.18), (.72, -.62, -.50)), np.linspace(.17, .13, 15)), .10)           # cheeks pushed up by the grin
    v.add(w(C3((.02, -.90, -.32), (.42, -.84, -.38), (.66, -.62, -.24)), .10), .07)
    v.add(w(C3((.02, -.86, -.98), (.36, -.78, -.86), (.64, -.58, -.38)), .10), .07)
    v.cut(v.rody(0, -.56, hole * 1.15, -9, 9), .03)
    v.cut(e((.28, -.92, -.50), (.30, .42, .17), turn=24), .04)
    v.add(v.worm(C3((0, -.72, -1.35), (0, -.80, -1.60), (.06, -.70, -1.78)), np.linspace(.24, .05, 15)), .10)       # a small beard
    for q in (.98, 1.14):
        v.cut(v.worm(C3((-.42, -.72, q - .1), (0, -.62 + (q - 1) * .5, q + .02), (.42, -.72, q - .1)), .03), .02)
    H = C3((.55, .05, 1.05), (1.15, .10, 1.32), (1.62, .10, .95), (1.70, -.05, .30), (1.40, -.30, -.10), (1.12, -.42, .15))
    v.add(w(H, np.linspace(.42, .10, len(H))), .10)
    for i in range(3, len(H) - 3, 2):                                                                         # rings on the horns
        t = H[i + 1] - H[i - 1]
        t /= np.linalg.norm(t)
        a = np.cross(t, (0, 1, 0))
        a /= np.linalg.norm(a)
        c = np.cross(t, a)
        r = np.interp(i / (len(H) - 1), [0, 1], [.42, .10]) + .015
        v.cut(w(np.array([H[i] + r * (math.cos(q) * a + math.sin(q) * c) for q in np.linspace(0, TAU, 12)]), .035), .02)
    return v.mesh()


def spout_flow(vox=.030):
    v = Clay((-.75, .75), (-1.75, .3), (-2.95, -.15), vox)
    v.add(v.worm(C3((0, .2, -.56), (0, -.62, -.56), (0, -1.10, -.80), (0, -1.28, -1.55), (0, -1.32, -2.70)), np.interp(np.linspace(0, 1, 29), [0, .3, 1], [.30, .33, .24])))
    for a, z in ((-.13, 0), (.02, 1), (.15, 2)):
        v.cut(v.worm(C3((a, -.95, -.55), (a * 1.1, -1.46, -.95), (a, -1.56, -1.7), (a * .8, -1.54, -2.8)), .04), .03)
    v.add(v.egg((0, -1.30, -2.80), (.52, .34, .14)), .10)
    for x, y in ((-.42, -1.45), (.40, -1.18), (.16, -1.58)):
        v.add(v.egg((x, y, -2.62), (.09, .09, .13)), .03)
    return v.mesh()


def mask():
    """The laughing one, lifted off the wall."""
    b = Board((-1.75, 1.75), (-2.1, 2.1), 80)
    K.laugh(b, (0, 0), 2.0)
    m = (b.raised > .02).astype(np.uint8)
    import cv2
    out = cv2.morphologyEx(np.pad(m, 6), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))[6:-6, 6:-6]
    c = max(cv2.findContours(out, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
    P = np.c_[c[:, 0] / b.k + b.x0, c[:, 1] / b.k + b.z0]
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    x, y = x + b.x0, y + b.z0
    dome = .95 * np.sqrt(np.clip(1 - (x / 1.62) ** 2 - ((y - .1) / 2.15) ** 2, 0, 1))
    dome += .30 * np.exp(-((x / .20) ** 2) - ((y - .30) / .45) ** 2) + .16 * np.exp(-(((np.abs(x) - .78) / .30) ** 2) - ((y + .02) / .30) ** 2)
    return relief(b, P, .16, .16, full=.10, extra=dome - .10, vox=.028, round_=.05)


def black_skull(vox=.028):
    """The amulet of death: polished, crowned, and heavier than its size."""
    v = Clay((-1.3, 1.3), (-1.45, 1.35), (-1.6, 1.45), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .08, .32), (1.0, 1.16, .98)))
    v.add(v.box((-.56, .56), (-.98, .2), (-1.42, -.05), .22), .28)
    v.add(w(C3((.10, -.98, .30), (.46, -1.00, .36), (.86, -.60, .20)), .13), .10)
    v.add(w(C3((.42, -.90, -.36), (.74, -.70, -.34), (.92, -.20, -.18)), .13), .10)
    v.cut(v.box((-.80, -.16), (-9, -.62), (-.22, .20), .10), .06)                                              # its eyes are square: somebody cut this
    v.cut(v.box((.16, .80), (-9, -.62), (-.22, .20), .10), .06)
    v.cut(v.meet(np.broadcast_to(v.side([(0, -.18), (.17, -.56), (-.17, -.56)])[:, None, :], v.F.shape), np.broadcast_to(-.70 - v.Y, v.F.shape)), .04)
    v.cut(v.box((-.60, .60), (-9, -.90), (-1.02, -.98), .02), .02)
    for a in np.linspace(-1.1, 1.1, 5):
        v.cut(v.worm(C3((.95 * math.sin(a), -.95 * math.cos(a) * .9, .62), (.80 * math.sin(a), -.70 * math.cos(a), 1.10), (.2 * math.sin(a), .0, 1.36)), .025), .02)
    return v.mesh()


def black_skull_gold(vox=.026):
    """Its teeth, its cap and its chain."""
    v = Clay((-1.0, 1.0), (-1.25, .6), (-1.5, 1.95), vox)
    for z, up in ((-.84, 1), (-1.18, -1)):
        for i in range(8):
            x = -.42 + i * .12
            v.add(v.box((x - .052, x + .052), (-1.10 + .35 * abs(x) ** 2, -.80), (z - .13, z + .13), .035), .01)
    v.add(v.capsule((0, .05, 1.22), (0, .05, 1.42), .42), .05)
    v.add(v.worm(ring(.20, 26) + (0, .05, 1.68), .075), .04)
    for k in range(6):
        a = TAU * k / 6
        v.add(v.worm([(.44 * math.cos(a), .05 + .44 * math.sin(a), 1.30), (.60 * math.cos(a), .05 + .60 * math.sin(a), 1.10)], [.09, .03]), .03)
    return join([v.mesh(), B.chain([(0, .05, 1.75), (.5, .2, 2.3), (1.15, .3, 1.9), (1.45, .2, 1.0)], .42, .062)])


# ---------------------------------------------------------------- the powers you carry
def gem(cut=True):
    """The heart of the amulet: a long red stone, cut."""
    P = [(0, 1.62), (.78, .86), (.78, -.86), (0, -1.62), (-.78, -.86), (-.78, .86)]
    Q = [(x * .50, z * .60) for x, z in P]
    V, F = [], []
    ringv = lambda pts, y: [V.append((x, y, z)) for x, z in pts]
    ringv(P, 0), ringv(Q, -.46), ringv(P, .10)
    V += [(0, -.46, 0)]
    for k in range(6):
        j = (k + 1) % 6
        F += [(k, j, 6 + j), (k, 6 + j, 6 + k), (6 + k, 6 + j, 18), (k, 12 + k, 12 + j), (k, 12 + j, j)]
    V += [(0, .10, 0)]
    F += [(12 + (k + 1) % 6, 12 + k, 19) for k in range(6)]
    v, f = np.array(V, np.float32), np.array(F, np.int32)
    a = np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum()
    f = f if a > 0 else f[:, ::-1]
    v2 = v[f].reshape(-1, 3)                                                                                  # each face its own corners, so its edges stay hard
    return v2, np.arange(len(v2), dtype=np.int32).reshape(-1, 3), np.zeros(len(v2), np.float32)


def amulet(vox=.026):
    v = Clay((-1.75, 1.75), (-.42, .32), (-2.15, 2.15), vox)
    P = np.array([(0, 1.72), (.90, .90), (.90, -.90), (0, -1.72), (-.90, -.90), (-.90, .90)])
    for a, b in zip(P, np.roll(P, -1, 0)):
        v.add(v.worm([(a[0], 0, a[1]), (b[0], 0, b[1])], .135), .04)
    for a in P:
        c = a * 1.14
        v.add(v.worm([(a[0], -.05, a[1]), (c[0], -.12, c[1])], [.20, .03]), .05)
        v.add(v.worm([(a[0] * 1.02, -.08, a[1] * 1.02), (a[0] * .70, -.34, a[1] * .74)], [.12, .05]), .04)      # claws on the stone
    v.add(v.worms(C3((.92, 0, .55), (1.38, .0, .50), (1.62, -.06, .82), (1.48, -.12, 1.32)), np.linspace(.21, .025, 22)), .08)
    for s in (1, -1):
        v.add(v.worm(C3((s * .92, 0, -.4), (s * 1.10, -.04, .0), (s * .92, 0, .35)), .08), .04)
    v.add(v.worm(ring(.15, 20) + (0, 0, 1.98), .055), .03)
    return v.mesh()


def catalyst(vox=.030):
    """The catalyst of hate: a gold mace with a red point at each end and small heads all round it."""
    v = Clay((-1.15, 1.15), (-1.15, 1.15), (-2.75, 2.45), vox)
    v.add(v.capsule((0, 0, -1.9), (0, 0, 1.4), .19))
    for z in (-1.35, -.95, -.55, -.15):
        v.add(v.worm([(.21 * math.cos(t), .21 * math.sin(t), z) for t in np.linspace(0, TAU, 24)], .075), .03)
    for zc, r, s in ((1.38, .66, 1), (-2.02, .50, -1)):
        v.add(v.meet(np.broadcast_to(r - np.hypot(v.X, v.Y) - .35 * np.abs(v.Z - zc), v.F.shape), np.broadcast_to(.34 - np.abs(v.Z - zc), v.F.shape), .06), .06)
        n = 6 if s > 0 else 5
        for k in range(n):
            a = TAU * (k + .5) / n
            c = np.array([math.cos(a), math.sin(a), 0]) * r * .96 + (0, 0, zc)
            out, side = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            q = r * .42
            v.add(v.egg(c, (q, q, q)), .04)
            v.add(v.egg(c + (0, 0, -q * .75), (q * .58, q * .58, q * .55)), .06)
            for h in (1, -1):
                v.cut(v.worm([c + out * q * .9 + side * h * q * .40 + (0, 0, q * .05), c + out * q * 1.4 + side * h * q * .40 + (0, 0, q * .05)], q * .26), .02)
    return v.mesh()


def catalyst_points():
    out = []
    for z, h, r in ((1.70, .78, .46), (-2.30, -.50, .32)):
        P = [(z, 0), (z, r), (z + h, 0)]
        a = turned(P, axis='z', n=4)
        v = a[0][a[1]].reshape(-1, 3)
        out.append((v.astype(np.float32), np.arange(len(v), dtype=np.int32).reshape(-1, 3), np.zeros(len(v), np.float32)))
    return join(out)


def bracer(vox=.032):
    """The plasma ring: a cuff in five hoops with ports round its front. An arm goes through it, or a barrel."""
    v = Vol((-1.75, 1.75), (-1.95, 1.95), (-1.95, 1.95), vox)
    v.add(v.rodx(0, 0, 1.52, -1.5, 1.5, .10))
    for x in (-1.32, -.66, 0, .66, 1.32):
        v.add(v.rodx(0, 0, 1.70, x - .20, x + .20, .10), .03)
    for k in range(9):
        a = TAU * k / 9
        y, z = 1.50 * math.cos(a), 1.50 * math.sin(a)
        v.add(v.rodx(y, z, .22, 1.2, 1.68, .05), .04)
        v.cut(v.rodx(y, z, .12, 1.35, 9), .02)
    v.add(v.box((-1.05, 1.05), (-1.90, -1.2), (-.34, .34), .08), .04)
    v.cut(v.box((-.85, -.20), (-9, -1.80), (-.18, .18), .04), .02)
    v.cut(v.box((.15, .80), (-9, -1.80), (-.18, .18), .04), .02)
    v.cut(v.rodx(0, 0, 1.25, -9, 9), .06)
    return v.mesh()


def bracer_lamps(which=0):
    x0, x1 = ((-.80, -.25), (.20, .75))[which]
    v = Vol((x0 - .05, x1 + .05), (-1.9, -1.68), (-.2, .2), .022)
    return v.add(v.box((x0, x1), (-1.85, -1.72), (-.14, .14), .03)).mesh()


def prize(vox=.026):
    """A power in its bubble. What is in this one is a breastplate."""
    v = Clay((-1.75, 1.75), (-.75, .75), (-1.75, 1.75), vox)
    v.add(v.egg((0, 0, 0), (1.62, .52, 1.62)))
    v.cut(v.meet(np.broadcast_to(1.24 - np.hypot(v.X, v.Z), v.F.shape), np.broadcast_to(-.30 - v.Y, v.F.shape)), .10)
    return v.mesh()


def prize_thing(vox=.024):
    v = Clay((-1.1, 1.1), (-.75, .0), (-1.0, 1.05), vox)
    P = spline([(-.42, .62), (-.88, .60), (-1.0, .22), (-.62, .08), (-.58, -.62), (0, -.82), (.58, -.62), (.62, .08), (1.0, .22), (.88, .60), (.42, .62), (0, .30)], 6, closed=True)
    d = v.side(P)
    y = (-.46 + .16 * v.x ** 2).astype(np.float32)[:, None, None]
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y, -.12 - v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .10))
    v.add(v.eggs((.30, -.44, .08), (.30, .13, .24)), .06)
    for k in range(3):
        v.add(v.worms([(.10, -.47, -.24 - k * .17), (.34, -.43, -.22 - k * .17)], .085), .04)
    v.add(v.worms(C3((.66, -.36, .58), (.80, -.36, .80), (.72, -.40, 1.0)), np.linspace(.09, .015, 15)), .03)
    return v.mesh()


# ---------------------------------------------------------------- what is on the shelves
def chest(vox=.036):
    """Where a new gun comes from: a long gold box on splayed feet, with the sign on its front."""
    v = Clay((-3.0, 3.0), (-1.45, 1.25), (-1.95, 1.65), vox)
    v.add(v.box((-2.35, 2.35), (-.95, .95), (-1.05, .72), .08))
    v.add(v.box((-2.62, 2.62), (-1.12, 1.12), (.62, .98), .08), .03)
    v.add(v.box((-2.42, 2.42), (-1.0, 1.0), (.95, 1.42), .12), .03)
    v.add(v.box((-2.50, 2.50), (-1.05, 1.05), (-1.18, -.92), .05), .03)
    for s in (1, -1):
        v.add(v.plate([(s * 1.78, .75), (s * 2.42, .75), (s * 2.86, -1.75), (s * 2.10, -1.75), (s * 1.92, -1.0)], 1.18, .07), .03)
        v.cut(v.plate([(s * 2.0, .45), (s * 2.24, .45), (s * 2.46, -1.45), (s * 2.24, -1.45)], .10, .02, y=-1.18), .03)
        for z in (.10, -.60):
            v.add(v.rody(s * (2.16 - z * .10), z, .10, -1.27, -1.1, .03), .01)
    v.cut(v.box((-1.65, 1.65), (-9, -.88), (-.78, .48), .06), .04)
    for k in range(9):
        v.cut(v.box((-2.1 + k * .5, -1.85 + k * .5), (-9, -.92), (1.08, 1.28), .03), .02)
    P = K.eight(90, 1.05, .62)
    v.add(v.worm(np.c_[P[:, 0], 0 * P[:, 0] - .90, P[:, 1] - .14], .13), .03)
    return v.mesh()


def charge(vox=.028):
    """A supercharged cell: ribs over its top, a slot with the wave of it going past."""
    v = Vol((-1.75, 1.75), (-.95, .85), (-1.15, 1.25), vox)
    v.add(v.plate([(-1.35, -1.0), (1.35, -1.0), (1.55, -.75), (1.55, .60), (1.35, .80), (-1.35, .80), (-1.55, .60), (-1.55, -.75)], .70, .08))
    for i in range(5):
        v.add(v.box((-1.42 + i * .60, -1.02 + i * .60), (-.82, .78), (.62, 1.15), .07), .03)
    v.cut(v.box((-1.18, 1.18), (-9, -.50), (-.30, .38), .06), .04)
    for i in range(6):
        v.cut(v.box((-1.20 + i * .43, -.98 + i * .43), (-9, -.60), (-.86, -.52), .03), .02)
    return v.mesh()


def charge_wave():
    x = np.linspace(-1.08, 1.08, 120)
    z = .04 + .21 * np.sign(np.sin(x * 9.5)) * np.abs(np.sin(x * 9.5)) ** .35 * np.where(np.abs(x) < .8, 1, .35)
    return tube(np.c_[x, 0 * x - .50, z], .045, 8)


def blood_mine(vox=.030):
    """A saucer with a crown of points and a red eye underneath. Whoever steps near gives it what it is named for."""
    v = Clay((-2.0, 2.0), (-2.0, 2.0), (-.75, 1.25), vox)
    q = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(v.Z + .55 - .42 * (q / 1.75) ** 2, v.F.shape), np.broadcast_to(.32 - .30 * (q / 1.75) ** 2 - v.Z, v.F.shape), .05))
    v.add(v.worm([(1.62 * math.cos(t), 1.62 * math.sin(t), .02) for t in np.linspace(0, TAU, 60)], .11), .04)
    for k in range(11):
        a = TAU * k / 11
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.28 * c, 1.28 * s, .10), (1.36 * c, 1.36 * s, .55), (1.32 * c, 1.32 * s, .98)], [.13, .11, .012]), .04)
    for k in range(5):
        a = TAU * (k + .5) / 5
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(.62 * c, .62 * s, .2), (.66 * c, .66 * s, 1.18)], [.13, .012]), .04)
    v.add(v.capsule((0, 0, .1), (0, 0, .42), .30), .06)
    return v.mesh()


def blood_mine_glow():
    P = [(.045, 1.70), (.045, 1.76), (.075, 1.78), (.10, 1.76), (.10, 1.70)]
    return join([turned(P, axis='z', n=72), ball((0, 0, .52), .22, 16)])


def turtle(vox=.026):
    """A turtle. It is in the secret places. It is not in a hurry. Its green."""
    v = Clay((-2.05, 1.75), (-1.1, 1.1), (-1.0, 1.35), vox)
    v.add(v.egg((.25, 0, -.30), (1.22, .92, .36)))
    v.add(v.worm(C3((-.85, 0, -.32), (-1.32, 0, .05), (-1.42, 0, .62), (-1.52, 0, .90)), [.27] * 7 + [.25] * 7 + [.25] * 8), .10)
    v.add(v.egg((-1.62, 0, .96), (.36, .27, .27)), .08)
    for s in (1, -1):
        v.cut(v.egg((-1.80, s * .23, 1.04), (.07, .07, .09)), .02)
        for x in (-.45, .95):
            v.add(v.worm([(x, s * .58, -.38), (x - .10, s * .82, -.72)], [.25, .21]), .06)
            for k in (-1, 0, 1):
                v.add(v.egg((x - .30, s * .84 + k * .10, -.82), (.08, .055, .05)), .03)
    v.cut(v.worm(C3((-2.0, -.12, .90), (-1.82, -.25, .86), (-1.62, -.29, .88)), .02))
    v.cut(v.worm(C3((-2.0, .12, .90), (-1.82, .25, .86), (-1.62, .29, .88)), .02))
    v.add(v.worm([(1.35, 0, -.35), (1.68, 0, -.48)], [.14, .02]), .05)
    return v.mesh()


def turtle_shell(vox=.026):
    v = Clay((-1.15, 1.75), (-1.2, 1.2), (-.45, 1.05), vox)
    v.add(v.meet(v.egg((.28, 0, -.22), (1.30, 1.04, 1.12)), np.broadcast_to(v.Z + .30, v.F.shape), .06))
    v.add(v.worm([(.28 + 1.27 * math.cos(t), 1.01 * math.sin(t), -.24) for t in np.linspace(0, TAU, 50)], .12), .05)
    f = lambda x, y: (x, y, -.22 + 1.12 * math.sqrt(max(0, 1 - ((x - .28) / 1.30) ** 2 - (y / 1.04) ** 2)))
    for c, r in (((.28, 0), .36), ((-.42, 0), .33), ((.98, 0), .33)):
        v.cut(v.worm([f(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(math.pi / 6, math.pi / 6 + TAU, 7)], .040), .03)
        for t in (math.pi / 2, -math.pi / 2):
            v.cut(v.worm([f(c[0], c[1] + math.copysign(r, t) * (s0)) for s0 in (1.0, 1.7, 2.5)], .035), .03)
    return v.mesh()


def totem(vox=.030):
    """Meat, standing up on its own, with its ribs grown into hoops outside it."""
    v = Clay((-1.75, 1.75), (-1.1, 1.1), (-2.4, 2.45), vox)
    v.add(v.worm(C3((0, 0, -2.2), (.08, 0, -1.1), (-.05, 0, .1), (.04, 0, 1.0), (0, 0, 1.55)), np.interp(np.linspace(0, 1, 29), [0, .4, .72, 1], [.62, .42, .52, .26])))
    v.add(v.egg((.02, -.05, 1.35), (.34, .32, .40)), .10)
    v.cut(v.eggs((.13, -.36, 1.42), (.08, .14, .10), turn=-20), .02)
    v.cut(v.egg((0, -.36, 1.14), (.09, .16, .13)), .03)
    for s, z in ((-.18, 2.15), (.02, 2.35), (.22, 2.10)):
        v.add(v.worm(C3((s * .6, 0, 1.6), (s * .9, 0, 1.9), (s, 0, z)), np.linspace(.12, .03, 15)), .05)
    for k in range(7):
        a = TAU * k / 7
        v.add(v.worm(C3((.40 * math.cos(a), .40 * math.sin(a), .5), (.44 * math.cos(a + .3), .44 * math.sin(a + .3), -.6), (.66 * math.cos(a + .5), .66 * math.sin(a + .5), -2.1)), np.linspace(.10, .16, 15)), .08)
    return v.mesh()


def totem_ribs():
    out = []
    for s in (1, -1):
        for k in range(4):
            w, z0, z1 = .78 + .20 * k, .95 - .07 * k, -.90 - .24 * k
            P = C3((s * .30, 0, z0), (s * w, -.10, z0 + .10), (s * (w + .22), -.05, (z0 + z1) / 2), (s * w * .82, 0, z1), (s * .34, .02, z1 - .10))
            out.append(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [.075, .065, .035]), 10))
    return join(out)


def mug(vox=.026):
    """The shopkeeper's own mug. There is coffee in it. There is always coffee in it."""
    v = Clay((-1.15, 2.0), (-1.2, 1.2), (-1.25, 1.25), vox)
    q = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(1.0 - q, v.F.shape), np.broadcast_to(1.10 - np.abs(v.Z), v.F.shape), .07))
    v.cut(v.meet(np.broadcast_to(.86 - q, v.F.shape), np.broadcast_to(v.Z + .92, v.F.shape), .10), .05)
    v.add(v.worm(C3((.92, 0, .66), (1.45, 0, .72), (1.72, 0, .10), (1.45, 0, -.52), (.92, 0, -.58)), .15), .08)
    q2 = np.hypot(v.X, v.Y)
    v.cut(v.meet(np.broadcast_to(.86 - q2, v.F.shape), np.broadcast_to(v.Z + .92, v.F.shape), .10))
    return v.mesh()


def mug_skull(vox=.022):
    v = Clay((-.62, .62), (-1.30, -.70), (-.72, .72), vox)
    y = -np.sqrt(np.maximum(1.0 - v.X ** 2, .05))
    d = v.side(spline([(0, .62), (-.44, .46), (-.52, .10), (-.36, -.16), (-.28, -.22), (-.26, -.60), (.26, -.60), (.28, -.22), (.36, -.16), (.52, .10), (.44, .46)], 6, closed=True))
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y + .085, y + .06 - v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .035))
    for s in (1, -1):
        v.cut(v.rody(s * .20, .10, .135, -9, 9), .02)
    v.cut(v.plate([(0, -.04), (.07, -.18), (-.07, -.18)], 9, 0), .01)
    for x in (-.13, 0, .13):
        v.cut(v.box((x - .02, x + .02), (-9, 9), (-.52, -.28)), .01)
    return v.mesh()


def mug_coffee():
    return turned([(.72, 0), (.72, .87), (.60, .87), (.60, 0)], axis='z', n=48)


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(snake=(snake, 'snake_scale', 0), spout=(spout, 'moss_marble', 0), mask=(mask, 'holy_stone', 0), black_skull=(black_skull, 'black_soul', 0), amulet=(amulet, 'relic_gold', 0), catalyst=(catalyst, 'relic_gold', 0), bracer=(bracer, 'girder', 0),
             prize=(prize, 'prize_green', 0), chest=(chest, 'relic_gold', 0), charge=(charge, 'girder', 0), blood_mine=(blood_mine, 'girder', 0), totem=(totem, 'cursed_marble', 0), turtle=(turtle, 'snake_scale', 0), mug=(mug, 'shop_white', 0))
WITH = dict(snake=[('snake_eyes', snake_eyes, 'neon')], spout=[('spout_flow', spout_flow, 'prize_red')], black_skull=[('skull_gold', black_skull_gold, 'relic_gold')], amulet=[('gem', gem, 'prize_red')], catalyst=[('hate', catalyst_points, 'prize_red')],
            bracer=[('br_lamp', lambda: bracer_lamps(0), 'wave_green'), ('br_lamp2', lambda: bracer_lamps(1), 'neon')], prize=[('prize_thing', prize_thing, 'cursed_steel')], charge=[('charge_wave', charge_wave, 'wave_green')], blood_mine=[('mine_glow', blood_mine_glow, 'neon')],
            totem=[('totem_ribs', totem_ribs, 'shop_white')], turtle=[('turtle_shell', turtle_shell, 'girder')], mug=[('mug_skull', mug_skull, 'girder'), ('coffee', mug_coffee, 'girder')])


# ================================================================ what goes on a gun: the shop's stock, one of each kind of word it puts before a gun's name
def _ahead(p, to=(0, 0, 0), scale=1.0):
    """What faces -y, turned to face the way the gun points."""
    return at(p, to, (0, 0, 90), scale=scale)


def mouth(vox=.034):
    """BRUTAL: the laughing spout on the end of the barrel. The shot comes out of his mouth."""
    s = 1.35
    a = _ahead(spout(.032, .40), (2.6, 0, .56 * s), s)
    v = Clay((-1.4, 2.2), (-1.7, 1.7), (-1.7, 1.7), vox)
    v.add(v.rodx(0, 0, 1.15, -1.3, 1.7, .08))
    for x in (-.95, -.45):
        v.add(v.rodx(0, 0, 1.28, x - .13, x + .13, .05), .02)
    v.cut(v.rodx(0, 0, .80, -9, 9), .05)
    return join([a, v.mesh()])


def endless_sight(which):
    """SCOPED, the way this place does it: the snake stood up on a rail. Look through the loop his head is not in."""
    f = lambda p: at(p, (0, 0, 2.02), (0, 0, 90), scale=.80)
    if which == 'snake':
        return f(snake(.036, 2.3, 1.62, .42))
    if which == 'eyes':
        return f(snake_eyes(2.3, 1.62, .42))
    if which == 'dot':
        return join([ball((0, -.98, 2.02), .06, 12)] + [tube([(0, -.98, 2.02 + s * .10), (0, -.98, 2.02 + s * .62)], .018, 6) for s in (1, -1)])
    v = Clay((-1.7, 1.7), (-1.5, 1.5), (-.02, 1.35), .034)
    v.add(v.box((-1.5, 1.5), (-.60, .60), (0, .36), .08))
    v.add(v.box((-.42, .42), (-1.35, 1.35), (.28, .70), .10), .08)
    for s in (1, -1):
        v.add(v.worm([(0, s * 1.05, .6), (0, s * 1.12, .98)], .22), .08)
    for x in (-1.0, 1.0):
        v.cut(v.box((x - .14, x + .14), (-9, 9), (-9, .12)), .02)
    return v.mesh()


def saint(which):
    """FLASHLIGHT: a niche off the holy wall with a light where the saint was, and the rays round it."""
    if which == 'light':
        return join([at(ball((0, 0, 0), .52, 26), (.95, 1.55, .10)), turned([(1.95, 0), (1.95, .60), (2.05, .60), (2.12, .3), (2.14, 0)], at=(0, 1.55, .10), n=40)])
    v = Clay((-2.4, 2.4), (-.05, 2.75), (-1.75, 1.95), .034)
    v.add(v.box((-2.0, 1.2), (0, .42), (-1.1, 1.1), .08))
    v.add(v.rodx(1.55, .10, .92, -1.7, 1.9, .10), .12)
    v.cut(v.rodx(1.55, .10, .66, .3, 9), .05)
    v.cut(v.box((.45, 1.45), (1.9, 9), (-.28, .48), .12), .05)                                                 # it shines out of the side as well
    v.add(B._tube(v, .80, 1.06, 1.55, 1.85, .04, 1.55, .10), .03)
    for k in range(12):
        a = TAU * k / 12
        c, s = math.cos(a), math.sin(a)
        L = 1.62 if k % 2 == 0 else 1.34
        if 1.55 + L * c > .2:
            v.add(v.worm([(1.66, 1.55 + 1.0 * c, .10 + 1.0 * s), (1.62, 1.55 + L * c, .10 + L * s)], [.13, .015]), .03)
    for x in (-1.35, -.85, -.35):
        v.cut(B._tube(v, .78, 9, x - .10, x + .10, .0, 1.55, .10), .03)
    return v.mesh()


def minirockets(which):
    """MINIROCKETS: five short tubes in a box somebody welded shut."""
    T = [(-.62, -1.05), (0, -1.05), (.62, -1.05), (-.32, -1.62), (.32, -1.62)]
    if which == 'rockets':
        return join([turned([(1.0, 0), (1.0, .20), (3.2, .20), (3.35, .235), (3.6, .235), (3.95, .14), (4.15, .03), (4.16, 0)], at=(0, y, z), n=28) for y, z in T])
    v = Clay((-3.6, 4.2), (-1.3, 1.3), (-2.4, .06), .036)
    v.add(v.box((-2.6, 2.6), (-.55, .55), (-.5, 0), .07))
    v.add(v.plate([(-3.3, -.55), (3.1, -.45), (3.1, -1.70), (2.7, -2.08), (-2.7, -2.08), (-3.3, -1.7)], 1.08, .14), .06)
    for y, z in T:
        v.add(v.rodx(y, z, .30, 2.6, 3.75, .04), .03)
        v.cut(v.rodx(y, z, .235, -.4, 9), .02)
    for x in (-2.2, -.6, 1.0):
        v.add(v.box((x - .16, x + .16), (-1.18, 1.18), (-2.16, -.42), .05), .02)
        for s in (1, -1):
            v.add(v.rody(x, -.80, .09, *sorted((s * 1.1, s * 1.26)), .03), .01)
    v.cut(v.box((-9, -3.05), (-.7, .7), (-1.7, -.9), .06), .04)
    return v.mesh()


def supercharger(which):
    """SUPERCHARGED: the cell clamped round the foot of the magazine."""
    f = lambda p: at(p, (0, .27, -.98), (0, 0, 180), scale=1.18)
    if which == 'wave':
        return join([f(charge_wave()), at(charge_wave(), (0, -.27, -.98), scale=1.18)])
    v = Vol((-2.2, 2.2), (-1.3, 1.3), (-.4, 1.35), .036)
    v.add(v.box((-2.0, 2.0), (-1.18, 1.18), (-.3, 1.15), .10))
    v.cut(v.box((-1.65, 1.65), (-.92, .92), (-.02, 9), .05), .04)
    c = charge(.032)
    return join([f(c), at(c, (0, -.27, -.98), scale=1.18), v.mesh()])


def hate(which):
    """INFERNAL: the end of the catalyst for a butt. It is not comfortable. It was not meant to be."""
    f = lambda p: at(p, (-2.05, 0, 0), (0, 90, 0), scale=1.02)
    if which == 'points':
        a = catalyst_points()
        keep = a[0][a[1]].mean(1)[:, 2] < 0
        return f((a[0], a[1][keep], a[2]))
    v = Clay((-5.2, .1), (-1.1, 1.1), (-1.35, 1.35), .034)
    v.add(v.plate(spline([(0, .85), (-1.2, .72), (-3.4, .62), (-4.7, 1.1), (-5.0, .2), (-4.7, -1.1), (-3.4, -.62), (-1.2, -.72), (0, -.85)], 7), .42, .12))
    v.cut(v.plate(spline([(-1.3, .30), (-3.2, .26), (-3.2, -.26), (-1.3, -.30)], 6, closed=True), 9, .04), .06)
    for z in (.88, .30, -.30, -.88):
        v.add(v.egg((-4.75, 0, z), (.36, .44, .30)), .06)
        for s in (1, -1):
            v.cut(v.egg((-5.05, s * .16, z + .04), (.14, .08, .08)), .02)
    for x in (-.35, -.80):
        v.add(v.box((x - .11, x + .11), (-.52, .52), (-.95, .95), .05), .03)
    return v.mesh()


def coffee(which):
    if which == 'chain':
        return B.chain([(0, 0, .05), (0, 0, -1.5)], .42, .055)
    k = lambda p: at(at(p, (-1.72, 0, -.1)), (0, 0, -1.55), (0, -82, 0), scale=.72)                              # hung by its handle: it has not spilled
    return k(dict(mug=mug, skull=mug_skull, coffee=mug_coffee)[which]())


P = lambda f, *a: (lambda: f(*a))
ATTACH = dict(
    mouth=dict(tag='Brutal Mouth', place='muzzle', size=3, does=dict(hurt=1.25, kick=1.15, long=3.4), parts=[('face', mouth, 'moss_marble', 0)]),
    endless=dict(tag='Endless Sight', place='top', size=2, does=dict(sight=(0, -.98, 2.02), spread=.6), parts=[('rail', P(endless_sight, 'rail'), 'girder', 0), ('snake', P(endless_sight, 'snake'), 'snake_scale', 0), ('eyes', P(endless_sight, 'eyes'), 'neon', 0), ('dot', P(endless_sight, 'dot'), 'wave_green', 0)]),
    saint=dict(tag='Flashlight, Blessed', place='side', size=2, does=dict(light=1), parts=[('niche', P(saint, 'niche'), 'relic_gold', 0), ('light', P(saint, 'light'), 'holy_light', 0)]),
    minirockets=dict(tag='Minirockets', place='under', size=2, does=dict(fires='Rocket_Mini', ammo='AmmoRocket', use=1, wait=20), parts=[('box', P(minirockets, 'box'), 'girder', 0), ('rockets', P(minirockets, 'rockets'), 'cursed_steel', 0)]),
    supercharger=dict(tag='Supercharger', place='magazine', size=2, does=dict(more=25, hurt=1.1), parts=[('cell', P(supercharger, 'cell'), 'girder', 0), ('wave', P(supercharger, 'wave'), 'wave_green', 0)]),
    hate=dict(tag='Butt of Hate', place='stock', size=2, does=dict(kick=.8, hurt=1.1), parts=[('butt', P(hate, 'butt'), 'relic_gold', 0)]),
    coffee=dict(tag='Coffee', place='charm', size=1, does=dict(), parts=[('chain', P(coffee, 'chain'), 'girder', 0), ('mug', P(coffee, 'mug'), 'shop_white', 0), ('skull', P(coffee, 'skull'), 'girder', 0), ('coffee', P(coffee, 'coffee'), 'girder', 0)]))
