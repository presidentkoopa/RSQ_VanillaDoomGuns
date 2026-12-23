"""Stencilled, nailed up and grown over in DBP 53, Plutonian Sunrise. Drawn new; docs/mods/dbp53/KIT.md says which picture each came from."""
import math

import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
F = lambda m: m.astype(np.float32) / 255
TAU = 2 * math.pi
L = np.linspace
E = 1.74
pol = lambda r, a, c=(0, 0): (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
inside = lambda b: np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1)
cham = lambda x0, x1, z0, z1, c: [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]


def week_sun(b):
    """SKY1: it is still coming up. It has been still coming up since Tuesday."""
    m, l = _new(b), _new(b)
    _poly(b, l, [(1.02 * math.cos(a), -.42 + 1.02 * math.sin(a)) for a in L(0, math.pi, 50)])
    for k in range(3):
        z = -.22 + .24 * k
        _poly(b, l, box((-1.2, 1.2), (z - .05 + .012 * k, z + .05 - .012 * k)), 0)
    for k in range(9):
        a = math.pi * (k + .5) / 9
        n = np.array((-math.sin(a), math.cos(a)))
        d = np.array((math.cos(a), math.sin(a)))
        c = np.array((0, -.42))
        _poly(b, l, [c + d * 1.18 + n * .05, c + d * (1.62 if k % 2 else 1.92) + n * .02, c + d * (1.62 if k % 2 else 1.92) - n * .02, c + d * 1.18 - n * .05])
    _poly(b, m, [(-1.74, -1.74), (-1.74, -.62), (-1.2, -.36), (-.8, -.58), (-.2, -.44), (.4, -.70), (1.0, -.40), (1.4, -.60), (1.74, -.46), (1.74, -1.74)])
    for x, h in ((-1.34, .50), (-1.14, .34), (.82, .44), (1.10, .62), (1.36, .38)):
        z = -.56
        _poly(b, m, [(x - .13, z), (x, z + h), (x + .13, z)])
    b.put('inlay', F(l) * (1 - F(m)) * inside(b)), b.put('raised', F(m))


def _leaf(b, m, c, r, a, on=255):
    """Our own leaf: five blunt points and a stalk."""
    P = []
    for t, q in ((-90, .16), (-62, .50), (-38, .40), (-14, .92), (12, .48), (34, .82), (58, .50), (90, 1.0), (122, .50), (146, .82), (168, .48), (194, .92), (218, .40), (242, .50)):
        P.append((c[0] + r * q * math.cos(math.radians(t) + a), c[1] + r * q * math.sin(math.radians(t) + a)))
    _poly(b, m, P, on), _line(b, m, [c, (c[0] + r * 1.05 * math.cos(-math.pi / 2 + a), c[1] + r * 1.05 * math.sin(-math.pi / 2 + a))], r * .09, on=on)


def loose_leaves(b):
    """DBX_0144: they do not blow about. They wait until you look round."""
    m, rng = _new(b), np.random.default_rng(10)
    for c, r in (((-.95, .92), .62), ((.62, 1.06), .52), ((1.26, .10), .44), ((-.10, -.10), .66), ((-1.24, -.52), .44), ((.72, -.98), .60), ((-.55, -1.28), .40), ((1.46, 1.42), .26), ((-.12, 1.52), .22), ((-1.52, .20), .20), ((1.44, -.52), .22)):
        a = rng.uniform(-1.4, 1.4)
        _leaf(b, m, c, r, a)
        for t in (90, 34, 146):
            _line(b, m, [(c[0], c[1]), (c[0] + r * .55 * math.cos(math.radians(t) + a), c[1] + r * .55 * math.sin(math.radians(t) + a))], .03, on=0)
    b.put('inlay', F(m) * inside(b))


def crate_words(b):
    """0040: standard."""
    m = _new(b)
    _poly(b, m, cham(-1.66, 1.66, -1.66, 1.66, .06)), _poly(b, m, cham(-1.50, 1.50, -1.50, 1.50, .04), 0)
    for s in (1, -1):
        x = s * 1.08
        _poly(b, m, [(x, 1.32), (x + .26, 1.00), (x + .09, 1.00), (x + .09, .66), (x - .09, .66), (x - .09, 1.00), (x - .26, 1.00)])
    b.put('inlay', F(m))
    for t, x, z, s in (('UP', 0, .98, .42), ('USE NO HOOKS', 0, .28, .24), ('USE NO TEETH', 0, -.12, .24), ('QTY 1', 0, -.68, .30), ('STILL WARM', 0, -1.10, .24)):
        b.words(t, (x, z), s, 'inlay', kind='plain', track=.02)


def truck_face(b):
    """DBX_0127: parked with its nose to the wall. In the morning, always facing the other way."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-1.62, 1.62, -1.10, 1.50, .24)), _poly(b, m, cham(-1.40, -.08, .30, 1.26, .12), 0), _poly(b, m, cham(.08, 1.40, .30, 1.26, .12), 0)
    for s in (1, -1):
        _dot(b, m, (s * 1.16, -.34), .36, 0), _dot(b, l, (s * 1.16, -.34), .26)
        _poly(b, m, box(sorted((s * .84, s * 1.40)), (-1.62, -1.10)))
        _line(b, m, [(s * .40, .36), (s * .92, 1.02)], .05)
    for k in range(5):
        _poly(b, m, box((-.62, .62), (-.02 - .17 * k, .06 - .17 * k)), 0)
    _poly(b, m, box((-1.72, 1.72), (-1.22, -.98)))
    b.put('raised', F(m)), b.put('inlay', F(l))


def hot_board(b):
    """DBX_0116: the whole wall is one circuit. It switches one lamp."""
    m = _new(b)
    P = ([(-1.66, 1.42), (-.62, 1.42), (-.62, .94), (.30, .94), (.30, 1.44), (1.66, 1.44)], [(-1.66, .96), (-1.02, .96), (-1.02, .44), (.72, .44), (.72, .98), (1.66, .98)], [(-1.66, .10), (-.36, .10), (-.36, -.40), (1.66, -.40)], [(1.66, .10), (.14, .10), (.14, -.10)], [(-1.66, -.36), (-.80, -.36), (-.80, -.86), (.52, -.86), (.52, -1.34), (1.66, -1.34)], [(-1.66, -1.36), (-.10, -1.36), (-.10, -1.10)], [(1.66, -.86), (.96, -.86), (.96, -.66)])
    for q in P:
        _line(b, m, q, .10)
        for e in (q[0], q[-1]):
            _dot(b, m, e, .10)
    _poly(b, m, box((-1.60, -1.18), (-1.06, -.64)))
    b.put('inlay', F(m) * inside(b))


def barb_lines(b):
    """Round the camp twice. The second time, facing in."""
    m = _new(b)
    for j, z in enumerate((1.24, .50, -.24, -.98)):
        for p in (0, math.pi):
            _line(b, m, [(x, z + .05 * math.sin(9 * x + p)) for x in L(-1.8, 1.8, 90)], .045)
        for k in range(5):
            x = -1.42 + .70 * k + (.35 if j % 2 else 0)
            for a in (52, 128, 232, 308):
                _poly(b, m, [(x - .06, z), (x + .06, z), (x + .26 * math.cos(math.radians(a)), z + .26 * math.sin(math.radians(a)))])
            _dot(b, m, (x, z), .085)
    for x in (-1.62, 1.62):
        _poly(b, m, box((x - .12, x + .12), (-1.74, 1.70)))
    b.put('raised', F(m) * inside(b))


def nailed_skull(b):
    """KEENA0: door furniture."""
    m = _new(b)
    _poly(b, m, box((-E, E), (-E, E))), _poly(b, m, cham(-1.36, 1.36, -1.36, 1.36, .30), 0)
    _poly(b, m, C((0, 1.18), (.66, 1.02), (.92, .44), (.78, -.08), (.54, -.30), (.50, -.98), (0, -1.08), (-.50, -.98), (-.54, -.30), (-.78, -.08), (-.92, .44), (-.66, 1.02)))
    for s in (1, -1):
        _poly(b, m, C((s * .14, .14), (s * .40, .28), (s * .66, .12), (s * .58, -.16), (s * .26, -.18)), 0)
        for x in (1.54,):
            for z in (1.54, -1.54, 0):
                _dot(b, m, (s * x, z), .12, 0, line=.04)
    _poly(b, m, [(0, -.12), (.12, -.38), (-.12, -.38)], 0)
    for k in range(5):
        _line(b, m, [(-.32 + .16 * k, -.62), (-.32 + .16 * k, -.96)], .035, on=0)
    _line(b, m, [(-.46, -.78), (.46, -.78)], .035, on=0)
    b.put('raised', F(m))


def high_ground(b):
    """The map in the hut. All the lines close, and one of them has moved."""
    m, l = _new(b), _new(b)
    X, Z = np.meshgrid(b.x0 + np.arange(b.w) / b.k, b.z0 + np.arange(b.h) / b.k)
    g = 1.0 * np.exp(-((X + .6) ** 2 + (Z - .5) ** 2 * 1.4) / .7) + .8 * np.exp(-((X - .8) ** 2 * 1.5 + (Z + .6) ** 2) / .6) + .22 * np.sin(1.7 * X + .8) * np.cos(1.5 * Z)
    gx, gz = np.gradient(g, 1 / b.k)
    s = np.abs(((g * 7.5) % 1) - .5) / np.maximum(np.hypot(gx, gz) * 7.5, .35)
    b.put('cut', np.clip((.022 - s) * b.k + .5, 0, 1).astype(np.float32) * inside(b))
    c = (-.60, .50)
    for a in (45, 135):
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)))) * .20
        _line(b, l, [np.array(c) - d, np.array(c) + d], .09)
    _line(b, l, [(1.5, -1.5), (1.1, -1.0), (.86, -.62), (.3, -.32), (0, .1), (-.30, .36)][::1], .05)
    b.put('inlay', F(l))


def sump_warn(b):
    """At the pool."""
    m = _new(b)
    for k in range(9):
        x = -1.9 + .46 * k
        for z in (1.50, -1.50):
            _poly(b, m, [(x, z - .20), (x + .22, z - .20), (x + .56, z + .20), (x + .34, z + .20)])
    b.put('inlay', F(m) * inside(b))
    for t, z, s in (('NO SWIMMING', .74, .27), ('NO FISHING', .24, .27), ('DO NOT ANSWER', -.28, .235), ('IF IT ASKS', -.76, .27)):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.02)


def bare_tree(b):
    """DBX_0135: three leaves left. Take one and it will want it back."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(53)
    tips = []

    def grow(p, a, n, w, s):
        for _ in range(3):
            q = (p[0] + s * math.cos(a), p[1] + s * math.sin(a))
            _line(b, m, [p, q], w, w * .84)
            p, a, w = q, a + rng.normal(0, .16), w * .84
        if n:
            for t in (1, -1):
                grow(p, a + t * rng.uniform(.30, .62), n - 1, w * .82, s * .80)
        else:
            tips.append(p)
    grow((0, -1.72), math.pi / 2, 4, .34, .30)
    for i in (2, 7, 12):
        _leaf(b, l, tips[i % len(tips)], .24, rng.uniform(-1, 1))
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
ORG = (.76, .25, .018)
SHEET = dict(week_sun=(week_sun, 'tar_plank', 0, dict(**OWN, **_l((1.0, .32, .022)))), loose_leaves=(loose_leaves, 'camp_grey', 0, _p(*ORG)), crate_words=(crate_words, 'crate_pine', 0, _p(.030, .026, .024)), truck_face=(truck_face, 'truck_grey', 0, dict(**OWN, **_l((1.0, .72, .30)))), hot_board=(hot_board, 'camp_grey', 0, _l((1.0, .30, .020))), barb_lines=(barb_lines, 'field_drab', 0, dict(proud=(.30, .27, .25), polish=.9, stand=.12)),
             nailed_skull=(nailed_skull, 'skull_brass', 0, dict(**OWN)), high_ground=(high_ground, 'camp_canvas', 0, _p(.560, .050, .020)), sump_warn=(sump_warn, 'camp_orange', 0, _p(.020, .018, .018)), bare_tree=(bare_tree, 'camp_canvas', 0, dict(proud=(.040, .028, .020), stand=.12, **_p(*ORG))))
