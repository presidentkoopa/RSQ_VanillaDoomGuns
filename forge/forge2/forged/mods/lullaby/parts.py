"""Lullaby's own fittings: what turns, floats, hangs and sleeps in one long dream. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)


# ================================================================ what turns
def star_wheel():
    """RotStar: ten sides, a hand thick, a star cut right through (wheel_lamps, wheel_glow)."""
    def draw(b, m):
        K._poly(b, m, [K.pol((0, 0), 2.05, TAU * (k + .5) / 10) for k in range(10)]), K._poly(b, m, K.star5((0, 0), 1.42), 0)

    def more(v):
        for k in range(5):
            a = math.pi / 2 + TAU * (k + .5) / 5
            for s in (-1, 1):
                v.add(v.hull([(1.45 * math.cos(a) + n * math.sin(a) + r * math.cos(a), y, 1.45 * math.sin(a) - n * math.cos(a) + r * math.sin(a)) for n in (.30, -.30) for r in (.24, -.24) for y in (s * .30, s * .52)]), .02)
                v.cut(v.hull([(1.45 * math.cos(a) + n * math.sin(a) + r * math.cos(a), y, 1.45 * math.sin(a) - n * math.cos(a) + r * math.sin(a)) for n in (.21, -.21) for r in (.15, -.15) for y in (s * .44, s * .9)]), .01)
    return at(fret(draw, 2.2, .36, edge=.06, vox=.032, more=more), (0, 0, 0), (0, 0, 24))


def wheel_lamps():
    out = []
    for k in range(5):
        a = math.pi / 2 + TAU * (k + .5) / 5
        out.append(tube([(1.45 * math.cos(a) - .15 * math.sin(a), -.46, 1.45 * math.sin(a) + .15 * math.cos(a)), (1.45 * math.cos(a) + .15 * math.sin(a), -.46, 1.45 * math.sin(a) - .15 * math.cos(a))], .10, 12))
    return at(join(out), (0, 0, 0), (0, 0, 24))


def wheel_glow():
    P = K.star5((0, 0), 1.33)
    return at(tube([(x, 0, z) for x, z in P], .055, 10, close=True), (0, 0, 0), (0, 0, 24))


def dream_ring(vox=.036):
    """Ring: you go through it and the room is a different room. Sixteen sides, a lit slot in each (ring_slots)."""
    v = Mud((-2.3, 2.3), (-2.3, 2.3), (-1.05, 1.05), vox)
    P = lambda r: [(r * math.cos(TAU * (k + .5) / 16), r * math.sin(TAU * (k + .5) / 16)) for k in range(16)]
    v.add(v.hull([(x, y, z) for x, y in P(2.12) for z in (-.88, .88)])).cut(v.hull([(x, y, z) for x, y in P(1.40) for z in (-2, 2)]), .05)
    for z in (-.80, .80):
        v.add(v.meet(v.hoop((0, 0, z), 2.08, .13, 'z'), v.F * 0 + 9), .03)
    for k in range(16):
        a = TAU * k / 16
        for r, w in ((2.10, .13), (1.40, .10)):
            c, s = r * math.cos(a), r * math.sin(a)
            v.cut(v.hull([(c + d * math.cos(a) - n * math.sin(a), s + d * math.sin(a) + n * math.cos(a), z) for d in (-.12, .4 if r > 2 else -.4) for n in (-w, w) for z in (-.46, .46)]), .02)
        if k % 2 == 0:
            v.cut(v.worm([(1.76 * math.cos(t), 1.76 * math.sin(t), .90) for t in (a - .15, a, a + .15)], .075), .02)
    return at(v.mesh(), (0, 0, 0), (52, 0, 0))


def ring_slots():
    out = []
    for k in range(16):
        a = TAU * k / 16
        for r in (1.99, 1.52):
            out.append(tube([(r * math.cos(a), r * math.sin(a), -.42), (r * math.cos(a), r * math.sin(a), .42)], .085, 10))
        if k % 2 == 0:
            out.append(tube([(1.76 * math.cos(t), 1.76 * math.sin(t), .84) for t in (a - .14, a, a + .14)], .05, 8))
    return at(join(out), (0, 0, 0), (52, 0, 0))


def turn_pillar(vox=.034):
    """RotPillar: holds nothing up. The two halves turn against each other (pillar_waist)."""
    v = Mud((-1.1, 1.1), (-1.1, 1.1), (-2.35, 2.35), vox)
    for s, t in ((1, 12), (-1, -20)):
        R = lambda r, z: [(r * math.cos(math.radians(t) + TAU * (k + .5) / 4), r * math.sin(math.radians(t) + TAU * (k + .5) / 4), z) for k in range(4)]
        v.add(v.hull(R(.98, s * 2.2) + R(.98, s * .78)), .0).add(v.hull(R(.98, s * .80) + R(.58, s * .48)), .0).add(v.hull(R(1.12, s * 2.30) + R(1.12, s * 2.08)), .02)
        for k in range(4):
            a = math.radians(t) + TAU * k / 4
            c, q = .70 * math.cos(a), .70 * math.sin(a)
            v.cut(v.hull([(c + d * math.cos(a) - n * math.sin(a), q + d * math.sin(a) + n * math.cos(a), z) for d in (-.07, .3) for n in (-.32, .32) for z in (s * 1.0, s * 1.9)]), .02)
    v.add(v.box((-.34, .34), (-.34, .34), (-.6, .6), .04))
    return v.mesh()


def pillar_waist():
    return join([bush([(z - .07, .30), (z - .07, .56), (z + .07, .56), (z + .07, .30)], 'z') for z in (-.24, .0, .24)])


# ================================================================ the room with the books
def _arc_case():
    """OBOOK2TW: a bookcase bent like a fan, because why not. c: its middle, below."""
    return np.array((0, -2.9)), 1.55, 4.55, math.radians(38)


def fan_case(vox=.036):
    c, r0, r1, h = _arc_case()
    v = Mud((-2.95, 2.95), (-.7, .55), (-1.95, 1.95), vox)
    r, a = np.hypot(v.X, v.Z - c[1]), np.arctan2(v.X, v.Z - c[1])
    bar = lambda lo, hi: np.minimum(r - lo, hi - r)
    side = np.broadcast_to((h - np.abs(a)) * r, v.F.shape)
    y = np.broadcast_to(np.minimum(v.Y + .52, .46 - v.Y), v.F.shape)
    v.add(v.meet(v.meet(np.broadcast_to(bar(r0, r1), v.F.shape), side), y, .05))
    n = 4
    for k in range(n):
        lo, hi = r0 + .18 + (r1 - r0 - .20) * k / n, r0 + (r1 - r0 - .20) * (k + 1) / n + .04
        v.cut(v.meet(np.broadcast_to(np.minimum(bar(lo, hi), (h - np.abs(a)) * r - .17), v.F.shape), np.broadcast_to(.22 - v.Y, v.F.shape)), .02)
    for s in (1, -1):
        d = np.array((math.sin(s * (h - .022)), math.cos(h - .022)))
        t = L(0, 1, 60)
        q = np.c_[c[0] + d[0] * (r0 + (r1 - r0) * t), 0 * t - .53, c[1] + d[1] * (r0 + (r1 - r0) * t)]
        v.add(v.worm(q, .085 + .030 * np.sin(t * 95)), .02)
    for rr in (r1 - .04, r0 + .06):
        t = L(-h, h, 40)
        v.add(v.worm(np.c_[rr * np.sin(t), 0 * t - .50, c[1] + rr * np.cos(t)], .10), .03)
    return v.mesh()


def _fan_books(which):
    c, r0, r1, h = _arc_case()
    rng, out, n, i = np.random.default_rng(14), [], 4, 0
    for k in range(n):
        lo, hi = r0 + .18 + (r1 - r0 - .20) * k / n, r0 + (r1 - r0 - .20) * (k + 1) / n + .04
        a = -h + .20 / lo
        while True:
            w, tall, y = rng.uniform(.10, .19), rng.uniform(.70, .93) * (hi - lo), rng.uniform(-.44, -.34)
            da = w / lo
            if a + da > h - .16 / lo:
                break
            if i % 3 == which:
                P = [(q, yy, zz) for q, yy, zz in ((a, y, lo), (a + da * .93, y, lo), (a, y, lo + tall), (a + da * .93, y, lo + tall), (a, .18, lo), (a + da * .93, .18, lo), (a, .18, lo + tall), (a + da * .93, .18, lo + tall))]
                V = np.array([(zz * math.sin(q), yy, c[1] + zz * math.cos(q)) for q, yy, zz in P], np.float32)
                f = np.array([(0, 1, 3), (0, 3, 2), (5, 4, 6), (5, 6, 7), (4, 0, 2), (4, 2, 6), (1, 5, 7), (1, 7, 3), (2, 3, 7), (2, 7, 6), (4, 5, 1), (4, 1, 0)], np.int32)
                out.append((V[f.ravel()], np.arange(36, dtype=np.int32).reshape(-1, 3), np.zeros(36, np.float32)))
                for q in (.16, .82):
                    z = lo + tall * q
                    out.append(tube([(z * math.sin(a + .0), y - .008, c[1] + z * math.cos(a)), (z * math.sin(a + da * .93), y - .008, c[1] + z * math.cos(a + da * .93))], .018, 6))
            i += 1
            a += da
    return join(out)


def fan_red():
    return _fan_books(0)


def fan_green():
    return _fan_books(1)


def fan_tan():
    return _fan_books(2)


def flying_book(vox=.030):
    """BBUCH01: open, in the air, turning its own pages (book_leaves)."""
    v = Mud((-2.3, 2.3), (-.9, .75), (-1.5, 1.5), vox)
    y = .10 + .42 - .62 * (1 - np.exp(-np.abs(v.X) * 1.1)) + .10 * v.X ** 2 * .30
    v.add(v.meet(np.broadcast_to(.055 - np.abs(v.Y - y - .13), v.F.shape), np.broadcast_to(np.minimum(2.12 - np.abs(v.X), 1.36 - np.abs(v.Z)), v.F.shape), .03))
    v.add(v.box((-.16, .16), (.42, .66), (-1.36, 1.36), .05), .06)
    return at(v.mesh(), (0, 0, 0), (28, 0, -12))


def book_leaves():
    v = Mud((-2.2, 2.2), (-1.35, .75), (-1.4, 1.4), .030)
    y = .10 + .42 - .62 * (1 - np.exp(-np.abs(v.X) * 1.1)) + .10 * v.X ** 2 * .30
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y + .24 * np.minimum(1, np.abs(v.X) * 3), y + .07 - v.Y), v.F.shape), np.broadcast_to(np.minimum(1.98 - np.abs(v.X), 1.24 - np.abs(v.Z)), v.F.shape), .02))
    for k in range(5):
        v.cut(v.meet(np.broadcast_to(.010 - np.abs(v.Y - y + .20 - .05 * k), v.F.shape), np.broadcast_to(np.maximum(np.abs(v.X) - 1.93, np.abs(v.Z) - 1.19), v.F.shape)))
    for s, t in ((.35, 1.0), (-.5, .92), (.12, 1.12)):                                       # the ones that are turning
        P = C3((0, .42, 0), (s * .5, -.15, 0), (s * 1.4, -.62 * t, 0), (s * 2.2, -1.18 * t, 0))
        for a, b in zip(P, P[1:]):
            v.add(v.box(sorted((a[0] - .012, b[0] + .012)), sorted((a[1] - .014, b[1] + .014)), (-1.22, 1.22)), .01)
    return at(v.mesh(), (0, 0, 0), (28, 0, -12))


def bed_clock():
    """BCLOCK30: a plain round clock off a kitchen wall (clock_case, clock_marks)."""
    return turned([(-.18, 0), (-.18, 1.72), (.10, 1.72), (.10, 0)], (0, 0, 0), 'y', 72)


def clock_case():
    return bush([(-.42, 1.72), (-.46, 1.86), (-.40, 2.02), (-.12, 2.10), (.30, 2.06), (.42, 1.90), (.42, 1.50), (.08, 1.50), (.08, 1.70)], 'y', n=80)


def clock_marks():
    def draw(b, m):
        for k in range(60):
            a = TAU * k / 60
            K._line(b, m, [K.pol((0, 0), 1.55 - (.26 if k % 5 == 0 else .08), a), K.pol((0, 0), 1.56, a)], .10 if k % 5 == 0 else .035)
        a = math.pi / 2 + .105
        K._line(b, m, [K.pol((0, 0), -.30, a), K.pol((0, 0), 1.32, a)], .085, .05), K._line(b, m, [K.pol((0, 0), -.22, math.pi / 2 + .009), K.pol((0, 0), .84, math.pi / 2 + .009)], .15, .08), K._dot(b, m, (0, 0), .15)
    return fret(draw, 1.8, .035, y=-.215, vox=.024, edge=.01)


# ================================================================ what sleeps, and who watches
def rabbit(vox=.034):
    """BUNYA1: sat down, arms out, ears not quite the same. It has come a long way to sit there (rabbit_face, rabbit_belly)."""
    v = Mud((-1.75, 1.75), (-1.6, 1.0), (-2.1, 2.35), vox)
    v.add(v.egg((0, .05, -1.02), (.92, .78, .98))).add(v.egg((0, -.08, .30), (.82, .74, .72)), .14).add(v.egg((0, -.62, .14), (.36, .30, .27)), .16)
    v.add(v.worm(C3((.34, .05, .82), (.42, .10, 1.45), (.56, .0, 2.12)), L(.23, .20, 15) * (1 - .55 * L(0, 1, 15) ** 5)), .08)
    v.add(v.worm(C3((-.34, .05, .82), (-.50, .12, 1.40), (-.82, -.18, 1.72), (-1.02, -.42, 1.45)), L(.23, .19, 22) * (1 - .5 * L(0, 1, 22) ** 5)), .08)
    v.add(v.worms(C3((.66, -.05, -.52), (1.05, -.40, -.92), (1.12, -.80, -1.22)), L(.25, .23, 15)), .10)
    v.add(v.eggs((.62, -.72, -1.72), (.36, .72, .34)), .10)
    for s in (1, -1):
        v.cut(v.worm(C3((s * .70, -.62, .05), (s * .82, -.1, .20), (s * .72, .5, .30)), .018), .02)                  # seams
    v.cut(v.worm(C3((0, -.95, -.35), (0, -1.0, -1.05), (0, -.75, -1.75)), .020), .02)
    v.cut(v.eggs((.36, -.20, 1.42), (.10, .14, .34)), .04)
    return v.mesh()


def rabbit_face():
    out = balls([(s * .36, -.70, .46) for s in (1, -1)], .115, 14)
    return join([out, ball((0, -.92, .22), .085, 12), tube(C3((-.17, -.86, .0), (-.08, -.91, -.05), (0, -.92, .02), (.08, -.91, -.05), (.17, -.86, .0)), .022, 8), tube([(0, -.93, .16), (0, -.92, .02)], .020, 8)])


def rabbit_belly():
    v = Mud((-.75, .75), (-1.0, -.3), (-1.75, -.3), .030)
    v.add(v.meet(v.egg((0, .02, -1.04), (.60, .80, .70)), v.box((-9, 9), (-9, -.45), (-9, 9))))
    return v.mesh()


def pillow(vox=.036):
    """Where he is lying: the pillow he left a head in (pillow_piping, pillow_zzz)."""
    v = Mud((-2.3, 2.3), (-1.6, 1.6), (-.95, .85), vox)
    X, Y = v.X, v.Y
    u, w = X / 2.0, Y / 1.32
    q = (1 - np.clip(np.abs(u), 0, 1) ** 2.6) * (1 - np.clip(np.abs(w), 0, 1) ** 2.6)
    top = .66 * q ** .42 - .52 * np.exp(-((X - .1) ** 2 + (Y / .85) ** 2) / .55)
    e = np.minimum(1.0 - np.abs(u) * (1 - .10 * np.cos(w * 1.57)), 1.0 - np.abs(w) * (1 - .10 * np.cos(u * 1.57)))
    v.add(np.broadcast_to(np.minimum(np.minimum(top - v.Z, v.Z + .52 * q ** .42 + .03), e * 1.4), v.F.shape).astype(np.float32) * .75)
    for a, b in (((-1.8, -1.1), (-.9, -.5)), ((1.8, -1.1), (1.0, -.5)), ((-1.8, 1.1), (-1.0, .5)), ((1.8, 1.1), (1.0, .55))):
        v.cut(v.worm([(*a, .16), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .50), (*b, .62)], [.03, .055, .02]), .08)
    return at(v.mesh(), (0, 0, -.4), (30, 0, 0))


def pillow_zzz():
    out = []
    for x, z, s in ((-1.05, .95, .40), (.05, 1.42, .30), (.95, 1.88, .22)):
        out.append(tube([(x - s, -.3, z + s * .9), (x + s, -.3, z + s * .9), (x - s, -.3, z - s * .9), (x + s, -.3, z - s * .9)], .30 * s, 10))
    return join(out)


def moon_tree(vox=.040):
    """BSHTRA0: one tree, on nothing, in the dark (tree_leaf)."""
    v = Mud((-1.9, 1.9), (-1.4, 1.4), (-2.35, 1.2), vox)
    v.add(v.worm(C3((.05, 0, -1.75), (-.12, .05, -1.0), (.10, .0, -.35), (.0, 0, .3)), L(.30, .16, 22)), .05)
    for a, b, c in (((.0, 0, -.55), (.65, -.1, .0), (1.35, -.1, .35)), ((-.05, 0, -.75), (-.65, .1, -.15), (-1.30, .1, .15)), ((.05, 0, -.2), (.25, .5, .35), (.4, .85, .7)), ((0, 0, -.2), (-.3, -.5, .3), (-.45, -.8, .7)), ((0, 0, .1), (.1, 0, .6), (.05, 0, 1.0))):
        v.add(v.worm(C3(a, b, c), L(.15, .05, 15)), .06)
    for k in range(5):
        t = TAU * k / 5 + .3
        v.add(v.worm(C3((.05, 0, -1.5), (.35 * math.cos(t), .35 * math.sin(t), -1.82), (.85 * math.cos(t), .85 * math.sin(t), -1.98)), L(.16, .04, 15)), .06)
    return v.mesh()


def tree_leaf():
    rng = np.random.default_rng(6)
    v = Mud((-2.35, 2.35), (-1.75, 1.75), (-.55, 2.1), .040)
    for x, y, z, r in ((1.30, -.1, .50, .72), (-1.25, .1, .32, .72), (.45, .75, .85, .70), (-.45, -.75, .85, .72), (.05, 0, 1.25, .78), (.75, -.65, .95, .55), (-.85, .55, .95, .58)):
        v.add(v.egg((x, y, z), (r, r * .85, r * .62)), .05)
    P = v.F.copy()
    n = np.zeros(v.F.shape, np.float32)
    from scipy import ndimage as nd
    g = rng.normal(0, 1, v.F.shape).astype(np.float32)
    for s, a in ((2.4, .60), (5.5, .55)):
        q = nd.gaussian_filter(g, s)
        n += a * q / q.std() * .16
    v.F = P + n - .03
    return v.mesh()


def tree_rock():
    v = Mud((-1.5, 1.5), (-1.4, 1.4), (-2.5, -1.7), .036)
    rng = np.random.default_rng(2)
    v.add(v.hull([(r * math.cos(a), r * math.sin(a) * .9, z + rng.uniform(-.06, .06)) for r, z, n in ((1.32, -1.86, 9), (1.12, -2.08, 8), (.35, -2.42, 5)) for a in L(0, TAU, n, endpoint=False) + rng.uniform(0, .5)]))
    return v.mesh()


# ================================================================ lights
def _flame(c, r=.24, tall=1.0, n=24):
    P = np.array([(0, 0), (.08, .55), (.24, .95), (.42, .88), (.62, .52), (.82, .20), (1.0, .02)])
    v, f, b = turned([(z * tall, q * r) for z, q in spline(P, 5)], (0, 0, 0), 'z', n)
    v = v.copy()
    v[:, 0] += .25 * r * np.sin(v[:, 2] / tall * 3.1) * (v[:, 2] / tall)
    return v + np.array(c, np.float32), f, b


_CAN = ((0, 0, 1.0), (-1.02, 0, .25), (1.02, 0, .42))


def black_candles():
    """CACYA0: black wax, teal fire, a black dish (candle_dish, candle_fire)."""
    out = []
    g = np.random.default_rng(4)
    for x, y, z in _CAN:
        out.append(turned([(-1.62, 0), (-1.62, .33), (z - .10, .29), (z, .24), (z - .06, .10), (z - .06, 0)], (x, y, 0), 'z', 28))
        for k in range(4):
            a, d = g.uniform(0, TAU), g.uniform(.3, .9)
            p = np.array((x + .29 * math.cos(a), y + .29 * math.sin(a), z - .05))
            out += [tube([p, p - (0, 0, d * .6), p - (0, 0, d)], [.045, .06, .08], 8), ball(p - (0, 0, d), .085, 10)]
    return join(out)


def candle_dish():
    v = Mud((-2.05, 2.05), (-1.15, 1.15), (-2.05, -1.2), .034)
    P = lambda e: spline([(-1.72 + e, 0), (-1.2, -.78 + e), (0, -.88 + e), (1.2, -.78 + e), (1.72 - e, 0), (1.2, .78 - e), (0, .88 - e), (-1.2, .78 - e)], 6, closed=True)
    w = Mud((-2.05, 2.05), (-.5, .5), (-1.15, 1.15), .034)
    w.add(w.plate(P(0), .13, .05)).cut(w.plate(P(.16), .12, .03, y=-.10), .02)
    for x in (-1.75, 1.75):
        w.add(w.hoop((x, 0, 0), .20, .055, 'y'), .03)
    return join([at(w.mesh(), (0, 0, -1.70), (-90, 0, 0))] + [turned([(-.28, 0), (-.28, .16), (-.16, .24), (0, .16), (0, 0)], (x, y, -1.80), 'z', 16) for x, y in ((-1.1, -.42), (1.1, -.42), (-1.1, .42), (1.1, .42))])


def candle_fire():
    return join([_flame((x, y, z - .02), .19, .85) for x, y, z in _CAN])


def hang_light(vox=.030):
    """TCCYA0: on a chain that goes up out of sight: three iron claws and a fire that hangs down (hang_fire, hang_chain)."""
    v = Mud((-1.1, 1.1), (-1.1, 1.1), (-1.0, 1.35), vox)
    v.add(v.lathe([(.55, .62), (.68, .74), (.82, .66), (.95, .36), (1.15, .20), (1.28, .16)])).add(v.hoop((0, 0, .62), .70, .10, 'z'), .03)
    for k in range(5):
        a = TAU * k / 5 + .3
        f = lambda r, z: (r * math.cos(a), r * math.sin(a), z)
        v.add(v.worm(C3(f(.62, .70), f(.98, .35), f(.92, -.25), f(.52, -.72)), L(.115, .03, 22)), .04)
        v.add(v.worm([f(.74, .66), f(.98, .98)], [.09, .015]), .03)
    return v.mesh()


def hang_fire():
    v, f, b = _flame((0, 0, 0), .52, 2.55, 32)
    return join([(v * (1, 1, -1) + np.array((0, 0, .55), np.float32), f[:, ::-1], b), ball((0, 0, .30), .40, 20)])


def hang_chain():
    return chain([(0, 0, 1.15), (0, 0, 2.7)], .42, .060)


def bubble():
    """BUBBA0: a bubble with a star asleep in it (bubble_star, bubble_foot). Its skin is open at the front, so you can see in."""
    v = Mud((-1.85, 1.85), (-1.85, 1.85), (-1.45, 2.25), .036)
    v.add(v.egg((0, 0, .4), (1.70, 1.70, 1.70))).cut(v.egg((0, 0, .4), (1.62, 1.62, 1.62))).cut(v.rody(0, .4, 1.34, -9, -.2), .02)
    return v.mesh()


def bubble_star():
    P = np.array(K.star5((0, 0), .98, .12))
    Q = []
    for i in range(10):
        a, p, c = P[i - 1], P[i], P[(i + 1) % 10]
        Q += [p + (a - p) * .16, p + (a + c - 2 * p) * .045, p + (c - p) * .16]
    return tube([(x, -.25, z + .4) for x, z in Q], .11, 14, close=True)


def bubble_foot():
    return join([turned([(-2.0, 0), (-2.0, 1.05), (-1.88, 1.12), (-1.70, .95), (-1.52, .52), (-1.32, .60), (-1.12, .86), (-1.02, .92), (-1.12, .55), (-1.22, 0)], (0, 0, 0), 'z', 48), at(ring(1.36, .055), (0, -1.06, .4), (0, 0, 0))])


def goth_post(vox=.032):
    """MIDGOTH4: a rail out of the garden, spiked at both ends (post_lamp)."""
    v = Mud((-1.35, 1.35), (-.55, .55), (-2.35, 2.35), vox)
    for s in (1, -1):
        x = s * .72
        v.add(v.box((x - .16, x + .16), (-.16, .16), (-1.45, 1.45), .04))
        for t in (1, -1):
            v.add(v.hull([(x, 0, t * 2.28)] + [(x + a * .36, b * .36, t * 1.62) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [(x + a * .14, b * .14, t * 1.40) for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1))]), .02)
            v.add(v.box((x - .26, x + .26), (-.26, .26), sorted((t * 1.22, t * 1.42)), .05), .02)
            v.add(v.box((x - .24, x + .24), (-.24, .24), sorted((t * .62, t * .74)), .04), .02)
        for t in (1, -1):
            v.add(v.worm([(x, 0, t * .95), (x + s * .42, 0, t * 1.10)], [.12, .015]), .03)
    for z in (.42, -.42):
        v.add(v.box((-1.18, 1.18), (-.11, .11), (z - .11, z + .11), .03), .03)
    v.add(v.rody(0, 0, .46, -.20, .20, .05), .03).cut(v.rody(0, 0, .30, -9, 9), .02)
    return v.mesh()


def post_lamp():
    return ball((0, 0, 0), .285, 22)


def skull_niche(vox=.034):
    """ZKMBGSW1: a stone door for something the size of your fist (niche_skull, niche_eyes)."""
    v = Mud((-1.75, 1.75), (-.65, .75), (-2.1, 1.95), vox)
    A = lambda e: [(-1.10 + e, -1.60), *[(-(1.10 - e) * math.cos(t), .28 + (1.10 - e) * math.sin(t)) for t in L(0, math.pi, 30)], (1.10 - e, -1.60)]
    v.add(v.plate([(-1.62, -2.0), (1.62, -2.0), (1.62, 1.85), (-1.62, 1.85)], .42, .06, y=.25)).add(v.plate(A(-.12), .30, .08, y=-.15), .03).cut(v.plate(A(.16), .62, .03, y=-.35), .03)
    for k in range(11):
        t = math.pi * k / 10
        v.cut(v.worm([(-1.08 * math.cos(t), -.46, .28 + 1.08 * math.sin(t)), (-1.32 * math.cos(t), -.46, .28 + 1.32 * math.sin(t))], .035), .02)
    v.add(v.box((-1.45, 1.45), (-.60, .3), (-2.02, -1.62), .07), .03)
    return v.mesh()


def niche_skull():
    v = Mud((-.95, .95), (-.95, .5), (-1.5, .95), .028)
    v.add(v.egg((0, -.05, .20), (.72, .62, .64))).add(v.box((-.42, .42), (-.62, .15), (-1.05, -.2), .16), .14)
    v.add(v.worms(C3((.06, -.62, .22), (.32, -.66, .30), (.60, -.38, .20)), .09), .06).add(v.worms(C3((.30, -.58, -.28), (.55, -.40, -.22), (.68, -.05, -.05)), .10), .06)
    v.cut(v.eggs((.29, -.62, .04), (.20, .30, .16), turn=-8), .04).cut(v.eggs((.06, -.72, -.28), (.055, .2, .11), turn=14), .02)
    for x in L(-.27, .27, 5):
        v.cut(v.box((x - .018, x + .018), (-9, -.50), (-.98, -.60)), .015)
    v.cut(v.box((-.34, .34), (-9, -.50), (-.80, -.77)), .015)
    return v.mesh()


def niche_eyes():
    return balls([(s * .285, -.44, .05) for s in (1, -1)], .125, 14)


# ================================================================ on a gun
def ring_muzzle():
    """Muzzle: the dream ring, small, and bored. What goes through it comes out somewhere else."""
    v = Mud((-.05, 3.5), (-1.7, 1.7), (-1.7, 1.7), .032)
    P = lambda r, n=16: [(r * math.cos(TAU * (k + .5) / n), r * math.sin(TAU * (k + .5) / n)) for k in range(n)]
    v.add(v.rodx(0, 0, .92, 0, 1.4, .06)).add(v.hull([(x, y, z) for y, z in P(1.02) for x in (.9, 1.1)] + [(1.45, y, z) for y, z in P(1.50)]), .0).add(v.hull([(x, y, z) for y, z in P(1.52) for x in (1.42, 3.20)]))
    v.cut(v.hull([(x, y, z) for y, z in P(1.02) for x in (1.75, 5)]), .05).cut(v.rodx(0, 0, .50, -9, 9), .05)
    for k in range(16):
        a = TAU * k / 16
        c, s = 1.50 * math.cos(a), 1.50 * math.sin(a)
        v.cut(v.hull([(x, c + d * math.cos(a) - n * math.sin(a), s + d * math.sin(a) + n * math.cos(a)) for d in (-.13, .4) for n in (-.10, .10) for x in (1.85, 2.80)]), .02)
    for x in (.18, .50):
        v.cut(v.hoop((x, 0, 0), .93, .05, 'x'), .02)
    return v.mesh()


def ring_light():
    out = [tube([(1.90, 1.38 * math.cos(TAU * k / 16), 1.38 * math.sin(TAU * k / 16)), (2.75, 1.38 * math.cos(TAU * k / 16), 1.38 * math.sin(TAU * k / 16))], .075, 10) for k in range(16)]
    return join(out)


def star_sight():
    """Top: the wheel with the star cut out of it. Put him in the star."""
    def draw(b, m):
        K._poly(b, m, [K.pol((0, 0), 1.52, TAU * (k + .5) / 10) for k in range(10)]), K._poly(b, m, K.star5((0, 0), 1.28, k=.50), 0)
        K._poly(b, m, K.box((-.42, .42), (-1.95, -1.32)))
    return at(fret(draw, 1.7, .15, tall=2.0, vox=.026, edge=.04), (0, 0, 2.05), FWD)


def star_line():
    return at(tube([(x, 0, z) for x, z in K.star5((0, 0), 1.20, k=.50)], .042, 8, close=True), (0, 0, 2.05), FWD)


def star_foot():
    v = Mud((-1.3, 1.3), (-.75, .75), (-.05, .70), .030)
    v.add(v.box((-1.15, 1.15), (-.58, .58), (0, .36), .06)).add(v.box((-.42, .42), (-.54, .54), (.22, .60), .07), .06)
    for x in (-.80, .80):
        v.add(v.rody(x, .18, .14, -.70, .70, .03), .02)
    return v.mesh()


def star_bead():
    return join([ball((0, 0, 2.05), .075, 16), tube([(0, 0, .9), (0, 0, 2.02)], [.05, .025], 10)])


def bubble_lamp():
    """Side: a bubble in a claw. It does not burst. You will try."""
    return ball((.30, 1.42, .10), .82, 36)


def bubble_claw():
    v = Mud((-.85, 1.45), (-.05, 2.35), (-1.05, 1.25), .030)
    v.add(v.box((-.72, 1.32), (0, .24), (-.60, .80), .05)).add(v.lathe([(.15, .40), (.42, .30), (.62, .42)], c=(.30, .10), axis='y'), .06)
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        q = lambda r, y: (.30 + r * math.cos(a), y, .10 + r * math.sin(a))
        v.add(v.worm(C3(q(.30, .52), q(.78, .85), q(.95, 1.42), q(.74, 1.98)), L(.12, .035, 22)), .04)
    for x in (-.50, 1.10):
        v.add(v.egg((x, .24, .10), (.10, .07, .10)), .02)
    return v.mesh()


def crack_blade(long=6.2):
    """Under: a splinter of the ground, with the dream still showing in it."""
    v = Mud((-.1, long + .2), (-.45, .45), (-2.0, .1), .034)
    P = [(.3, -.55), (1.5, -.42), (2.6, -.60), (4.2, -.52), (long, -.98), (4.9, -1.32), (3.9, -1.38), (3.2, -1.70), (2.0, -1.55), (1.1, -1.72), (.3, -1.45)]
    d = v.side(P)
    v.add(v.plate(d, np.clip(d * .62, .004, .30), .0))
    return v.mesh()


def crack_clamp():
    v = Mud((-.05, 3.2), (-.62, .62), (-1.95, .05), .032)
    v.add(v.box((0, 2.9), (-.36, .36), (-.42, 0), .06))
    for x in (.62, 2.25):
        v.add(v.hull([(x + a, y, z) for a in (-.24, .24) for y, z in ((.48, -.1), (-.48, -.1), (.48, -1.45), (-.48, -1.45), (.26, -1.85), (-.26, -1.85))]), .04)
        for y in (-.48, .48):
            v.add(v.egg((x, y, -.85), (.11, .07, .11)), .02)
    return v.mesh()


def book_mag():
    """Magazine: a thick one, shut, spine to the front. It gets thinner."""
    v = Mud((-1.45, 1.45), (-.85, .85), (-4.35, -.5), .034)
    for y in (-.58, .58):
        v.add(v.box((-1.15, 1.25), (y - .09, y + .09), (-4.2, -.62), .05))
    v.add(v.meet(v.lathe([(-4.2, .66), (-.62, .66)], c=(1.12, 0)), v.box((1.0, 9), (-9, 9), (-9, 9))), .05)
    for z in (-3.7, -2.9, -1.9, -1.1):
        v.add(v.meet(v.hoop((1.12, 0, z), .67, .085, 'z'), v.box((1.05, 9), (-9, 9), (-9, 9))), .04)
    return v.mesh()


def mag_leaves():
    v = Mud((-1.1, 1.3), (-.55, .55), (-4.15, -.6), .034)
    v.add(v.box((-1.02, 1.15), (-.50, .50), (-4.05, -.70), .02))
    for k in range(8):
        v.cut(v.box((-9, -.97), (-.44 + .12 * k, -.425 + .12 * k), (-9, 9)))
    return v.mesh()


def mag_top():
    v = Mud((-1.3, 1.5), (-.95, .95), (-1.0, .1), .032)
    v.add(v.box((-1.12, 1.35), (-.76, .76), (-.72, 0), .06)).cut(v.box((-.90, 1.10), (-.48, .48), (-.45, 9), .03), .02)
    for x in (-.9, 1.12):
        for y in (-.76, .76):
            v.add(v.egg((x, y, -.40), (.09, .06, .09)), .02)
    return v.mesh()


def mag_star():
    return join([at(tube([(x, 0, z) for x, z in K.star5((0, 0), .52, k=.45)], .045, 8, close=True), (.05, y, -2.45)) for y in (.685, -.685)])


def _tiny(p):
    return at(p, (.05, 0, -2.42), (0, 0, 180), scale=.52)


def tiny_rabbit():
    """It was not there when you picked the gun up."""
    return _tiny(rabbit(.050))


def tiny_face():
    return _tiny(rabbit_face())


def tiny_belly():
    return _tiny(rabbit_belly())


def tiny_string():
    return join([at(ring(.24, .05), (0, 0, -.25)), tube(C3((0, 0, -.46), (.03, .02, -1.0), (.06, .0, -1.62), (.05, 0, -2.0)), .035, 10)])


SHEET = dict(star_wheel=(star_wheel, 'teal_marble', 0), dream_ring=(dream_ring, 'teal_course', 0), turn_pillar=(turn_pillar, 'ash_marble', 0), fan_case=(fan_case, 'library_oak', 0), flying_book=(flying_book, 'calf_red', 0), bed_clock=(bed_clock, 'pale_marble', 0), rabbit=(rabbit, 'rabbit_plush', 0),
             pillow=(pillow, 'white_chess', 0), moon_tree=(moon_tree, 'library_oak', 0), black_candles=(black_candles, 'night_marble', 0), hang_light=(hang_light, 'stud_iron', 0), bubble=(bubble, 'bubble_film', 0), goth_post=(goth_post, 'stud_iron', 0), skull_niche=(skull_niche, 'ash_marble', 0))
WITH = dict(star_wheel=[('wheel_lamps', wheel_lamps, 'star_light'), ('wheel_glow', wheel_glow, 'star_light')], dream_ring=[('ring_slots', ring_slots, 'star_light')], turn_pillar=[('pillar_waist', pillar_waist, 'star_light')], fan_case=[('fan_red', fan_red, 'calf_red'), ('fan_green', fan_green, 'calf_green'), ('fan_tan', fan_tan, 'calf_tan')],
            flying_book=[('book_leaves', book_leaves, 'quiet_page')], bed_clock=[('clock_case', clock_case, 'teal_marble'), ('clock_marks', clock_marks, 'stud_iron')], rabbit=[('rabbit_face', rabbit_face, 'night_marble'), ('rabbit_belly', rabbit_belly, 'quiet_page')], pillow=[('pillow_zzz', pillow_zzz, 'star_light')],
            moon_tree=[('tree_leaf', tree_leaf, 'night_leaf'), ('tree_rock', tree_rock, 'crack_glow')], black_candles=[('candle_dish', candle_dish, 'stud_iron'), ('candle_fire', candle_fire, 'candle_teal')], hang_light=[('hang_fire', hang_fire, 'candle_teal'), ('hang_chain', hang_chain, 'stud_iron')],
            bubble=[('bubble_star', bubble_star, 'star_light'), ('bubble_foot', bubble_foot, 'stud_iron')], goth_post=[('post_lamp', post_lamp, 'candle_teal')], skull_niche=[('niche_skull', niche_skull, 'night_marble'), ('niche_eyes', niche_eyes, 'star_light')])

# what this level puts on a gun. It has no guns and no shots of its own, so nothing here fires
ATTACH = dict(
    RingMuzzle=dict(tag='Dream Ring', place='muzzle', size=3, does=dict(hurt=1.2, kick=.9, long=3.2), parts=[('ring', ring_muzzle, 'teal_course', 0.0), ('light', ring_light, 'star_light', 0.0)]),
    StarSight=dict(tag='Star Sight', place='top', size=2, does=dict(sight=(0, 0, 2.05)), parts=[('wheel', star_sight, 'night_marble', 0.0), ('line', star_line, 'star_light', 0.0), ('foot', star_foot, 'stud_iron', 0.0), ('bead', star_bead, 'candle_teal', 0.0)]),
    BubbleLamp=dict(tag='Bubble', place='side', size=2, does=dict(light=1), parts=[('bubble', bubble_lamp, 'bubble_film', 0.0), ('claw', bubble_claw, 'stud_iron', 0.0)]),
    CrackBlade=dict(tag='Splinter of the Ground', place='under', size=2, does=dict(blade=85), parts=[('blade', crack_blade, 'crack_glow', 0.0), ('clamp', crack_clamp, 'stud_iron', 0.0)]),
    BookMag=dict(tag='Bedtime Story', place='magazine', size=2, does=dict(more=30), parts=[('cover', book_mag, 'calf_red', 0.0), ('leaves', mag_leaves, 'quiet_page', 0.0), ('top', mag_top, 'stud_iron', 0.0), ('star', mag_star, 'star_light', 0.0)]),
    TinyRabbit=dict(tag='The Rabbit', place='charm', size=1, does={}, parts=[('rabbit', tiny_rabbit, 'rabbit_plush', 0.0), ('face', tiny_face, 'night_marble', 0.0), ('belly', tiny_belly, 'quiet_page', 0.0), ('string', tiny_string, 'stud_iron', 0.0)]))
