"""Hammered and scratched in Project Slipgate. Drawn new; docs/mods/slipgate/KIT.md says which picture each came from."""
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


def _nail(b, m, c, a, l, w=.12):
    d = np.array((math.cos(a), math.sin(a)))
    n = np.array((-d[1], d[0]))
    c = np.array(c, float)
    _poly(b, m, [c + n * w, c - n * w, c + d * (l - .30) - n * w, c + d * l, c + d * (l - .30) + n * w])
    _poly(b, m, [c + n * w * 2.1, c - n * w * 2.1, c - d * .12 - n * w * 1.7, c - d * .12 + n * w * 1.7])


def nail_row(b):
    """QSLIP: count them in, count them out. One of them came out of somewhere else."""
    m, l = _new(b), _new(b)
    for k in range(7):
        x = -1.38 + .46 * k
        if k == 4:
            _nail(b, l, (x, -1.40), math.pi / 2, 2.85)
        else:
            _nail(b, m, (x, 1.40), -math.pi / 2, 2.85)
    b.put('raised', F(m)), b.put('inlay', F(l))


def slip_word(b):
    """COPF12: nine letters of it. The tenth is a mistake to say."""
    m = _new(b)
    G = ([[(0, 0), (0, 1)], [(0, .5), (.5, 1)], [(0, .3), (.6, .3)]], [[(0, 0), (0, 1), (.6, 1)], [(.6, .6), (.6, 0), (.3, 0)]], [[(0, 0), (0, .7), (.6, .7), (.6, 1)], [(.3, .2), (.6, .2)]],
         [[(0, 1), (.6, 1), (.6, .4), (0, .4)], [(.3, .4), (.3, 0)]], [[(0, .75), (.6, .75)], [(0, .35), (.6, .35)], [(.3, 1), (.3, .75)], [(.45, .35), (.45, 0)]], [[(0, 1), (0, .3), (.6, .3)], [(.6, 1), (.6, 0)]],
         [[(0, .5), (.6, .5)], [(0, 1), (.6, 1)], [(.6, .5), (.6, 0)], [(.2, .2), (.2, 0)]], [[(0, 1), (0, 0), (.6, 0), (.6, .4)], [(.3, 1), (.3, .5)]], [[(.3, 1), (.3, .6)], [(0, .6), (.6, .6), (.6, 0)], [(0, .6), (0, .2)]])
    for k, S in enumerate(G):
        x, z = -1.45 + 1.08 * (k % 3), .72 - 1.08 * (k // 3)
        for P in S:
            _line(b, m, [(x + 1.18 * p, z + .78 * q) for p, q in P], .14)
    b.put('inlay', F(m) * inside(b))


def black_door(b):
    """QTELEPT: you will feel a slight. That was it."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(3)
    _poly(b, m, [(-1.5, -E), (-1.5, .9), (-.85, E), (.85, E), (1.5, .9), (1.5, -E)])
    _poly(b, m, [(-1.02, -E), (-1.02, .72), (-.62, 1.22), (.62, 1.22), (1.02, .72), (1.02, -E)], 0)
    for s in (1, -1):
        for z in (-1.4, -.6, .2):
            _dot(b, m, (s * 1.26, z), .09, 0)
    for _ in range(60):
        x, z = rng.uniform(-.95, .95), rng.uniform(-1.6, 1.12)
        if abs(x) + max(0, z - .72) * .8 < .98:
            r = rng.choice((.022, .03, .045, .065))
            _dot(b, l, (x, z), r)
            if r > .06:
                _line(b, l, [(x - .15, z), (x + .15, z)], .022), _line(b, l, [(x, z - .15), (x, z + .15)], .022)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def sun_drain(b):
    """LITEF01: it was a drain at the other end."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.66), _dot(b, m, (0, 0), 1.40, 0), _dot(b, m, (0, 0), .62), _dot(b, l, (0, 0), .42)
    for k in range(8):
        a = TAU * k / 8
        _line(b, m, [pol(.55, a), pol(1.45, a)], .15)
        _poly(b, l, [pol(.76, a + .22), pol(.76, a + TAU / 8 - .22), pol(1.28, a + TAU / 8 - .16), pol(1.28, a + .16)])
        _dot(b, m, pol(1.53, a + TAU / 16), .06, 0)
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def lead_rose(b):
    """QWIZWIN1: a hundred and one panes. A hundred and one is the one that opens."""
    m, l = _new(b), _new(b)
    _dot(b, l, (0, 0), 1.62)
    for r in (.38, 1.0, 1.62):
        _dot(b, m, (0, 0), r, line=.10)
    for k in range(12):
        a = TAU * k / 12
        _line(b, m, [pol(1.0, a), pol(1.62, a)], .07)
        if k % 2 == 0:
            _line(b, m, C(pol(.38, a), pol(.72, a - .30), pol(1.0, a)), .07), _line(b, m, C(pol(.38, a), pol(.72, a + .30), pol(1.0, a)), .07)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def hex_hatch(b):
    """QTECH63: stencilled on every one of them, so that nobody would look for the one that is."""
    m = _new(b)
    P = lambda r: [(x * r, z * r) for x, z in ((-.62, 1.0), (.62, 1.0), (1.0, 0), (.62, -1.0), (-.62, -1.0), (-1.0, 0))]
    _poly(b, m, P(1.66)), _poly(b, m, P(1.36), 0), _poly(b, m, P(1.22), 170)
    for k in range(7):
        z = .84 - .28 * k
        w = 1.22 - .38 * 1.22 * abs(z) / 1.22 - .16
        _line(b, m, [(-w, z), (w, z)], .09, on=0)
    b.put('raised', (m / 255.0).astype(np.float32))


def chain_worm(b):
    """QMTLSW2: it goes round the back and eats the other end."""
    m = _new(b)
    for s in (1, -1):
        P = [(s * .62 * math.sin(2.35 * z), z) for z in L(-1.9, 1.9, 70)]
        _line(b, m, P, .40)
    for s in (1, -1):
        P = [(s * .62 * math.sin(2.35 * z), z) for z in L(-1.9, 1.9, 70)]
        for i in range(2, 68, 3):
            p, q = np.array(P[i]), np.array(P[i + 1])
            d = (q - p) / np.hypot(*(q - p))
            n = np.array((-d[1], d[0]))
            if abs(p[0]) > .20:
                _line(b, m, [p + n * .15, p + d * .09, p - n * .15], .035, on=0)
    for s in (1, -1):
        _line(b, m, [(s * 1.52, -1.9), (s * 1.52, 1.9)], .16)
        for k in range(6):
            _dot(b, m, (s * 1.52, -1.5 + .6 * k), .13)
    b.put('raised', F(m) * inside(b))


def wrong_place(b):
    """Under the plate, facing down."""
    m = _new(b)
    _poly(b, m, box((-E, E), (-1.50, 1.50))), _poly(b, m, box((-1.60, 1.60), (-1.36, 1.36)), 0)
    for t, z, s in (('YOU HAVE', .92, .30), ('ARRIVED', .44, .33), ('SOME OF YOU', -.20, .255), ('IS STILL', -.62, .28), ('COMING', -1.04, .30)):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.03)
    b.put('raised', F(m))


def bars_heat(b):
    """QSLIP7: it is the other side's weather."""
    m, l = _new(b), _new(b)
    _poly(b, m, C((-1.4, 1.7), (1.4, 1.7), (1.7, 1.4), (1.7, -1.4), (1.4, -1.7), (-1.4, -1.7), (-1.7, -1.4), (-1.7, 1.4), (-1.4, 1.7)))
    _poly(b, m, box((-1.22, 1.22), (-1.30, 1.30)), 0)
    for k in range(5):
        x = -.96 + .48 * k
        _line(b, l, [(x, -1.16), (x, 1.16)], .20)
    for z in (.62, -.62):
        _line(b, m, [(-1.3, z), (1.3, z)], .12)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def hand_through(b):
    """It is not a painting. It was not there on Tuesday. It is waving."""
    m = _new(b)
    _poly(b, m, C((-.62, -1.05), (-.66, -.30), (-.58, .22), (.50, .22), (.66, -.30), (.42, -1.0), (0, -1.24), (-.62, -1.05)))
    for x, x1, z1 in ((-.46, -.72, 1.12), (-.14, -.20, 1.42), (.16, .28, 1.38), (.42, .74, 1.04)):
        _line(b, m, [(x, .05), (x1, z1)], .25)
        for t in (.42, .72):
            p = np.array((x, .05)) + t * (np.array((x1, z1)) - np.array((x, .05)))
            _line(b, m, [p + (-.15, -.03), p + (.15, -.03)], .035, on=0)
    _line(b, m, C((.42, -.66), (.92, -.30), (1.20, .22)), .26)
    for r, w in ((1.52, .06), (1.72, .035)):
        for k in range(16):
            _line(b, m, [pol(r, a, (0, 0)) for a in L(TAU * k / 16, TAU * (k + .6) / 16, 6)], w)
    b.put('inlay', F(m) * inside(b))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
RE, YO, ST = (1.0, .050, .012), (1.0, .56, .03), (1.0, .74, .40)
IRON = dict(proud=(.36, .35, .33), polish=.7, stand=.20)
SHEET = dict(nail_row=(nail_row, 'slip_umber', 0, dict(**IRON, **_l(RE))), slip_word=(slip_word, 'slip_grey', 0, _l(RE)), black_door=(black_door, 'slip_umber', 0, dict(**OWN, **_l(ST))), sun_drain=(sun_drain, 'slip_umber', 0, dict(**OWN, **_l(YO))), lead_rose=(lead_rose, 'slip_city', 0, dict(proud=(.12, .12, .12), polish=.4, stand=.14, **_p(.52, .035, .015))), hex_hatch=(hex_hatch, 'slip_tan', 0, dict(**OWN)),
             chain_worm=(chain_worm, 'slip_grey', 0, dict(**IRON)), wrong_place=(wrong_place, 'slip_tan', 0, dict(**OWN, **_p(.050, .026, .012))), bars_heat=(bars_heat, 'slip_grey', 0, dict(**OWN, **_l(RE))), hand_through=(hand_through, 'slip_keep', 0, _p(.300, .020, .012)))
