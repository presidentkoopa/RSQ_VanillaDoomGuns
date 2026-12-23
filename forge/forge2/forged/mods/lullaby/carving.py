"""What Lullaby has on its walls, its ceilings and the inside of its eyelids. Drawn new; docs/mods/lullaby/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
F = lambda m: m.astype(np.float32) / 255
TAU = 2 * math.pi
L = np.linspace
pol = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def star5(c, r, turn=0.0, k=.42):
    return [pol(c, r if i % 2 == 0 else r * k, math.pi / 2 + turn + TAU * i / 10) for i in range(10)]


def neon_star(b):
    """PSTAR01: it turns, slowly, one way, for as long as you sleep."""
    m = _new(b)
    P = np.array(star5((0, -.10), 1.62, .10))
    Q = []
    for i in range(10):                                                                 # soft corners
        a, p, c = P[i - 1], P[i], P[(i + 1) % 10]
        Q += [tuple(p + (a - p) * .16), tuple(p + (a + c - 2 * p) * .045), tuple(p + (c - p) * .16)]
    _line(b, m, Q + [Q[0], Q[1]], .20)
    b.put('inlay', F(m))


def star_wheel(b):
    """RotStar: ten sides, a star sawn out of it, five little lamps."""
    m, l = _new(b), _new(b)
    _poly(b, m, [pol((0, 0), 1.72, TAU * (k + .5) / 10) for k in range(10)]), _poly(b, m, star5((0, 0), 1.15), 0)
    for k in range(5):
        a = math.pi / 2 + TAU * (k + .5) / 5
        d, n = np.array(pol((0, 0), 1, a)), np.array(pol((0, 0), 1, a + math.pi / 2))
        _poly(b, m, [d * 1.02 + n * .20, d * 1.02 - n * .20, d * 1.32 - n * .20, d * 1.32 + n * .20], 0), _poly(b, l, [d * 1.07 + n * .15, d * 1.07 - n * .15, d * 1.27 - n * .15, d * 1.27 + n * .15])
    b.put('raised', F(m)), b.put('inlay', F(l))


def midnight(b):
    """BCLOCK30: one minute to. It has been one minute to since you got here."""
    m = _new(b)
    _dot(b, m, (0, 0), 1.62, line=.13), _dot(b, m, (0, 0), 1.40, line=.04)
    for k in range(60):
        a = TAU * k / 60
        _line(b, m, [pol((0, 0), 1.30 - (.20 if k % 5 == 0 else .05), a), pol((0, 0), 1.33, a)], .075 if k % 5 == 0 else .03)
    a = math.pi / 2 + .105
    _line(b, m, [pol((0, 0), -.22, a), pol((0, 0), 1.10, a)], .07, .035), _line(b, m, [pol((0, 0), -.16, math.pi / 2 + .009), pol((0, 0), .70, math.pi / 2 + .009)], .12, .06), _dot(b, m, (0, 0), .12)
    b.put('inlay', F(m))


def zzz(b):
    """ZZZZA0. Do not wake him."""
    m = _new(b)
    for x, z, s, t in ((-.82, -.92, .62, .06), (.18, .22, .48, -.05), (1.02, 1.16, .33, .08)):
        c, q = math.cos(t), math.sin(t)
        R = lambda u, v: (x + s * (u * c - v * q), z + s * (u * q + v * c))
        w = .30
        _poly(b, m, [R(-.95, 1), R(1, 1), R(1, 1 - w * 1.05), R(-.95, 1 - w * 1.05)]), _poly(b, m, [R(-1, -1), R(.95, -1), R(.95, -1 + w * 1.05), R(-1, -1 + w * 1.05)])
        _poly(b, m, [R(1, 1), R(.35, 1), R(-1, -1), R(-.35, -1)])
    b.put('inlay', F(m))


def bent_floor(b):
    """BWPATT1: a chessboard that stopped being flat."""
    m, n = _new(b), 9
    X, Z = np.meshgrid((np.arange(b.w) + .5) / b.k + b.x0, (np.arange(b.h) + .5) / b.k + b.z0)
    c = np.array((1.9, 1.9))
    r, a = np.hypot(X - c[0], Z - c[1]), np.arctan2(c[1] - Z, c[0] - X)
    i, j = np.floor(np.log(np.maximum(r, .05)) * 5.2).astype(int), np.floor(a / (math.pi / 2) * 12).astype(int)
    q = (((i + j) % 2) == 0) & (np.abs(X) < 1.76) & (np.abs(Z) < 1.76) & (r > .75)
    b.put('inlay', cv2.GaussianBlur(q.astype(np.float32), (0, 0), .8))


def ripped(b):
    """CRACKCSH: the ground, when you look down."""
    rng = np.random.default_rng(21)
    P = np.array([(x + rng.uniform(-.30, .30), z + rng.uniform(-.30, .30)) for x in L(-2.4, 2.4, 6) for z in L(-2.4, 2.4, 6)])
    X, Z = np.meshgrid((np.arange(b.w) + .5) / b.k + b.x0, (np.arange(b.h) + .5) / b.k + b.z0)
    N = cv2.resize(rng.random((14, 14, 2)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) - .5
    X, Z = X + N[..., 0] * .30, Z + N[..., 1] * .30
    D = np.sort(np.stack([np.hypot(X - p[0], Z - p[1]) for p in P]), 0)
    e = D[1] - D[0]
    w = .050 + .07 * cv2.resize(rng.random((6, 6)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    a = np.clip((w - e) * 40, 0, 1) * np.clip(b.inside(box((-1.78, 1.78), (-1.78, 1.78))) * 40, 0, 1)
    b.put('inlay', a.astype(np.float32))


def star_fall(b):
    """STARA0, TFALL1: they come down all night and never land."""
    rng, m = np.random.default_rng(5), _new(b)
    for k in range(17):
        x, z, s = -1.6 + 3.2 * ((k * .618) % 1), rng.uniform(-1.5, .9), rng.uniform(.55, 1.15)
        t = min(1.70, z + 1.15 * s)
        _poly(b, m, [(x - .008, t), (x + .008, t), (x + .040 * s, z), (x - .040 * s, z)])
        for a in range(4):
            _poly(b, m, [pol((x, z), .20 * s if a % 2 == 0 else .13 * s, TAU * a / 4), pol((x, z), .045, TAU * a / 4 + .8), pol((x, z), .045, TAU * a / 4 - .8)])
    b.put('inlay', F(m))


def shelves(b):
    """OBOOKA02: every one of them is about you."""
    rng, m, l = np.random.default_rng(9), _new(b), _new(b)
    for x in (-1.66, 1.66):
        _poly(b, m, box((x - .11, x + .11), (-1.75, 1.75)))
    for z in (-1.68, -.83, .02, .87, 1.70):
        _poly(b, m, box((-1.76, 1.76), (z - .07, z + .07)))
    for z in (-1.61, -.76, .09, .94):
        x = -1.52
        while x < 1.40:
            w, h, t = rng.uniform(.09, .19), rng.uniform(.44, .66), 0
            if rng.random() < .13:
                t = .16
            if x + w > 1.52:
                break
            _poly(b, l, [(x, z), (x + w, z), (x + w + t, z + h), (x + t, z + h)])
            for q in (.14, .80):
                _line(b, l, [(x + t * q, z + h * q), (x + w + t * q, z + h * q)], .025, on=0)
            x += w + .022 + t * .9
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def rabbit(b):
    """BUNYA1. It is in every room, a little behind you."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        _poly(b, m, C((s * .16, .66), (s * .20, 1.20), (s * .42, 1.72), (s * .66, 1.55), (s * .62, 1.02), (s * .46, .60)))
        _poly(b, l, C((s * .30, .78), (s * .34, 1.18), (s * .46, 1.50), (s * .54, 1.38), (s * .50, 1.02), (s * .42, .74)))
    _poly(b, m, C((0, .82), (.62, .66), (.84, .18), (.60, -.30), (0, -.44), (-.60, -.30), (-.84, .18), (-.62, .66)))
    _poly(b, m, C((0, -.20), (.52, -.32), (1.02, -.92), (1.14, -1.52), (.60, -1.62), (0, -1.56), (-.60, -1.62), (-1.14, -1.52), (-1.02, -.92), (-.52, -.32)))
    for s in (1, -1):
        _dot(b, l, (s * .32, .22), .115)
    _poly(b, l, [(-.10, .02), (.10, .02), (0, -.10)]), _line(b, l, [(0, -.10), (0, -.22)], .035), _line(b, l, S((-.18, -.20), (-.08, -.27), (0, -.21), (.08, -.27), (.18, -.20)), .035)
    _poly(b, l, C((0, -.62), (.44, -.78), (.52, -1.22), (0, -1.40), (-.52, -1.22), (-.44, -.78)))
    b.put('inlay', F(m) * (1 - F(l)))


def niche(b):
    """ZKMBGSW1: push the skull. Its eyes light, and something in another room stops being shut."""
    m, l = _new(b), _new(b)
    A = lambda e: [(-1.05 + e, -1.45 + e), *[(-(1.05 - e) * math.cos(t), .25 + (1.05 - e) * math.sin(t)) for t in L(0, math.pi, 30)], (1.05 - e, -1.45 + e)]
    _poly(b, m, A(0)), _poly(b, m, A(.20), 0)
    for k in range(11):
        t = math.pi * k / 10
        _line(b, m, [(-1.03 * math.cos(t), .25 + 1.03 * math.sin(t)), (-1.22 * math.cos(t), .25 + 1.22 * math.sin(t))], .14)
    _poly(b, m, box((-1.35, 1.35), (-1.70, -1.42)))
    _poly(b, m, C((0, .82), (.50, .66), (.64, .16), (.50, -.22), (.38, -.38), (.32, -.86), (0, -.94), (-.32, -.86), (-.38, -.38), (-.50, -.22), (-.64, .16), (-.50, .66)))
    for s in (1, -1):
        e = C((s * .12, .06), (s * .28, .20), (s * .46, .10), (s * .42, -.12), (s * .20, -.14))
        _poly(b, m, e, 0), _poly(b, l, e)
    _poly(b, m, [(0, -.16), (.09, -.36), (-.09, -.36)], 0)
    for x in (-.18, -.06, .06, .18):
        _line(b, m, [(x, -.58), (x, -.86)], .028, on=0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def strip_lights(b):
    """LITGTHCF: a wall of them, two and two, in black frames."""
    m, l = _new(b), _new(b)
    for i in range(3):
        for j in range(4):
            x, z = -1.17 + 1.17 * i, -1.29 + .86 * j
            _poly(b, m, box((x - .52, x + .52), (z - .36, z + .36))), _poly(b, m, box((x - .42, x + .42), (z - .26, z + .26)), 0)
            for s in (1, -1):
                _poly(b, l, box((x - .34, x + .34), (z + s * .125 - .062, z + s * .125 + .062)))
    b.put('raised', F(m)), b.put('inlay', F(l))


def night_scale(b):
    """SCALE_CB: something very large, asleep underneath all of it."""
    m = _new(b)
    for j in range(-9, 11):
        for i in range(-7, 8):
            x, z = i * .52 + (.26 if j % 2 else 0), j * .21
            if abs(x) < 1.70 and abs(z) < 1.66:
                _line(b, m, [(x + .26 * math.cos(t), z + .22 * math.sin(t)) for t in L(math.pi, TAU, 14)], .030 + .030 * (z + 1.8) / 3.6)
    b.put('inlay', F(m) * np.clip(b.inside(box((-1.78, 1.78), (-1.78, 1.78))) * 40, 0, 1))


_p = lambda *c: dict(paint=True, gold=c)
TEAL, HOT = (.020, .56, .72), dict(paint=True, gold=(.030, .66, .84), wake=(.02, .62, .82))
SHEET = dict(neon_star=(neon_star, 'night_marble', 0, HOT), star_wheel=(star_wheel, 'night_marble', 0, dict(proud=(.012, .17, .23), polish=1.1, stand=.15, **HOT)), midnight=(midnight, 'pale_marble', 0, _p(.010, .010, .012)), zzz=(zzz, 'night_marble', 0, _p(.62, .62, .63)), bent_floor=(bent_floor, 'pale_marble', 0, _p(.012, .012, .014)),
             ripped=(ripped, 'night_marble', 0, HOT), star_fall=(star_fall, 'teal_course', 0, _p(.16, .80, .92)), shelves=(shelves, 'library_oak', 0, dict(proud='own', stand=.13, **_p(.22, .040, .020))), rabbit=(rabbit, 'teal_marble', 0, _p(.44, .44, .45)), niche=(niche, 'ash_marble', 0, dict(proud='own', stand=.17, **HOT)),
             strip_lights=(strip_lights, 'stud_iron', 0, dict(proud='own', stand=.13, **HOT)), night_scale=(night_scale, 'night_marble', 0, _p(*TEAL)))
