"""Bent in glass, sprayed and printed in Auger; Zenith. Drawn new, no real sign copied; docs/mods/augur/KIT.md says which picture each came from."""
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


def _tube(b, m, P, w=.075, shut=False):
    P = list(P)
    _line(b, m, P + ([P[0]] if shut else []), w)


def bowl_sign(b):
    """Every third door. It is always the same bowl."""
    m, l = _new(b), _new(b)
    A = L(math.pi * 1.02, math.pi * 1.98, 30)
    _tube(b, m, [(1.16 * math.cos(a), -.10 + 1.12 * math.sin(a)) for a in A], .10), _tube(b, m, [(-1.36, -.10), (1.36, -.10)], .10), _tube(b, m, [(-.50, -1.36), (.50, -1.36)], .10)
    for k in range(4):
        x = -.62 + .34 * k
        _tube(b, l, S((x, .06), (x + .12, .22), (x - .02, .38), (x + .10, .56)), .06)
    for s in (0, .20):
        _tube(b, l, [(.52 + s, -.02), (1.34 + s * .7, 1.36)], .06)
    for k in range(3):
        x = -.86 + .44 * k
        _tube(b, l, S((x, .82), (x + .13, 1.02), (x - .06, 1.24), (x + .08, 1.50)), .05)
    for z in (-.44, -.70):
        _tube(b, l, [(x, z + .06 * math.sin(9 * x)) for x in L(-.72 + (.12 if z < -.5 else 0), .72 - (.12 if z < -.5 else 0), 30)], .05)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def open_ish(b):
    """In the window."""
    m = _new(b)
    P = list(C((-1.60, .42), (-1.60, .92), (-1.20, 1.30), (1.20, 1.30), (1.60, .92), (1.60, .42), (1.20, .04), (-1.20, .04)))
    _tube(b, m, P, .07, True)
    b.put('raised', F(m)), b.words('OPEN', (0, .67), .52, 'inlay', kind='plain', track=.07), b.words('ISH', (0, -.62), .52, 'inlay', kind='plain', track=.10)
    l = _new(b)
    for s in (1, -1):
        _tube(b, l, [(s * 1.52, -.62), (s * .86, -.62)], .06)
    _tube(b, l, S((-1.5, -1.36), (-.75, -1.22), (0, -1.40), (.75, -1.22), (1.5, -1.36)), .06)
    b.put('inlay', F(l))


def tube_lattice(b):
    """DBP_A122: a whole ceiling of it. You can hear it thinking."""
    m, l = _new(b), _new(b)
    s = .64
    R = lambda i, j: (i * s + (s / 2 if j % 2 else 0), j * s * .866)
    for i in range(-4, 5):
        for j in range(-4, 5):
            p = R(i, j)
            for q in (R(i + 1, j), R(i + (1 if j % 2 else 0), j + 1), R(i - (0 if j % 2 else 1), j + 1)):
                _tube(b, m, [p, q], .065)
    for i, j in ((-1, 1), (1, -2), (0, 0), (-2, -1), (2, 1), (0, 2)):
        c = R(i, j)
        _dot(b, m, c, .20), _dot(b, m, c, .15, 0), _dot(b, l, c, .11)
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l))


def chain_tubes(b):
    """DBP_A118: links. They used to go all the way round the block."""
    h = np.zeros((b.h, b.w), np.float32)
    for j, z in enumerate((1.05, 0, -1.05)):
        for k in range(-3, 5):
            for t in (0, 1):
                if (k % 2) != t:
                    continue
                c = (-.02 + .62 * k + (.31 if j % 2 else 0), z)
                e, o = _new(b), _new(b)
                P = [(c[0] + (.24 if a < math.pi / 2 or a > 1.5 * math.pi else -.24) + .30 * math.cos(a), z + .36 * math.sin(a)) for a in L(0, TAU, 40, endpoint=False)]
                _tube(b, e, P, .16, True), _tube(b, o, P, .09, True)
                h = np.where(o > 0, 1, np.where(e > 0, 0, h))
        for k in range(-3, 5):
            if k % 2 == 0:
                c = (-.02 + .62 * k + (.31 if j % 2 else 0), z)
                P = [(c[0] + .24 + .30 * math.cos(a), z + .36 * math.sin(a)) for a in L(-.2, math.pi / 2, 14)]
                e, o = _new(b), _new(b)
                _tube(b, e, P, .16), _tube(b, o, P, .09)
                h = np.where(o > 0, 1, np.where(e > 0, 0, h))
    b.put('inlay', (h * inside(b)).astype(np.float32))


def night_city(b):
    """SKY1: from the 140th floor. The 140th floor is one of the low ones."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(140)
    for z0, lo, hi, q in ((-1.74, .3, 1.5, 0), (-1.74, -.9, .5, 1)):
        x = -1.74
        while x < 1.7:
            w = rng.uniform(.26, .56)
            t = rng.uniform(lo, hi)
            e = _new(b)
            _poly(b, e, box((x - .03, min(1.77, x + w + .03)), (z0, t + .03))), _poly(b, e, [(x + w * .4, t), (x + w * .4, t + .4), (x + w * .48, t + .4), (x + w * .48, t)])
            m[e > 0], l[e > 0] = 0, 0
            _poly(b, m, box((x, min(1.74, x + w - .03)), (z0, t)))
            if rng.random() < .4:
                _line(b, m, [(x + w * .44, t), (x + w * .44, t + .32)], .03)
            z = t - .12
            while z > z0 + .06:
                u = x + .08
                while u < min(1.70, x + w - .10):
                    if rng.random() < (.30 if q == 0 else .46):
                        _poly(b, l, box((u - .026, u + .030), (z - .055, z + .02)))
                    u += .095
                z -= .125
            x += w
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l) * inside(b))


def human_code(b):
    """Back of the neck, everybody. Yours came up as misc."""
    m, rng = _new(b), np.random.default_rng(39)
    x = -1.40
    while x < 1.38:
        w = rng.choice((.03, .05, .08, .11))
        _poly(b, m, box((x, x + w), (-.46, 1.36)))
        x += w + rng.choice((.04, .06, .09))
    for x in (-1.52, 1.52):
        _poly(b, m, box((x - .025, x + .025), (-.66, 1.36)))
    b.put('inlay', F(m)), b.words('HUMAN', (0, -.80), .30, 'inlay', kind='plain', track=.12), b.words('OR SIMILAR', (0, -1.30), .22, 'inlay', kind='plain', track=.06)


def rain_off(b):
    """DBP_C103: the forecast. There is only the one card for it."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(4)
    for _ in range(60):
        x, z, r = rng.uniform(-1.8, 1.8), rng.uniform(-1.5, 1.9), rng.uniform(.16, .42)
        _line(b, l, [(x, z), (x - r * .30, z - r)], .03)
    e = _new(b)
    dome = [(1.18 * math.cos(a), .14 + 1.04 * math.sin(a)) for a in L(0, math.pi, 40)]
    _poly(b, m, dome)
    for k in range(4):
        c = -.885 + .59 * k
        _poly(b, m, [(c + .30 * math.cos(a), .12 + .17 * math.sin(a)) for a in L(0, math.pi, 16)], 0)
    for k in (-.59, 0, .59):
        _line(b, m, S((0, 1.16), (k * .75, .84), (k, .28)), .035, on=0)
    _line(b, m, [(0, .24), (0, -.92)], .10), _line(b, m, S((0, -.92), (.10, -1.24), (.34, -1.24), (.42, -1.02)), .10), _line(b, m, [(0, 1.16), (0, 1.40)], .08)
    _poly(b, e, [(p[0] * 1.10, .14 + (p[1] - .14) * 1.10) for p in dome] + [(-1.0, .10), (-1.0, -1.74), (1.0, -1.74), (1.0, .10)])
    b.put('raised', F(m)), b.put('inlay', F(l) * (e == 0) * inside(b))


def soul_price(b):
    """Behind the counter."""
    m = _new(b)
    _poly(b, m, cham(-1.70, 1.70, -1.70, 1.70, .10)), _poly(b, m, cham(-1.56, 1.56, -1.56, 1.56, .08), 0)
    b.put('raised', F(m))
    for t, q, z in (('RAMEN', '9', 1.08), ('LEGS', '40', .58), ('LUNG', '65', .08), ('SOUL', '2', -.42), ('RAIN', 'FREE', -.92)):
        b.words(t, (-.62, z), .30, 'inlay', kind='plain', track=.03), b.words(q, (.92, z), .30, 'inlay', kind='plain', track=.02)
    b.words('NO REFUNDS', (0, -1.36), .15, 'inlay', kind='plain', track=.10)


def fish_tube(b):
    """Over the canal. There has not been one in it since the canal."""
    m, l = _new(b), _new(b)
    P = C((-1.34, 0), (-.90, .56), (-.20, .74), (.50, .44), (.92, .06), (1.50, .62), (1.36, 0), (1.50, -.62), (.92, -.06), (.50, -.44), (-.20, -.74), (-.90, -.56))
    _tube(b, m, P, .09, True), _dot(b, m, (-.92, .14), .11)
    for k in range(3):
        x = -.44 + .36 * k
        _tube(b, l, S((x - .08, .34), (x + .10, 0), (x - .08, -.34)), .065)
    _tube(b, l, S((-1.18, -.12), (-1.0, -.20), (-.86, -.14)), .05)
    for c, r in (((-1.34, .78), .10), ((-1.10, 1.14), .14), ((-1.40, 1.46), .08)):
        _dot(b, l, c, r, line=.05)
    for z in (-1.16, -1.44):
        _tube(b, l, [(x, z + .07 * math.sin(7 * x)) for x in L(-1.4, 1.4, 50)], .06)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def up_again(b):
    """DBP_R003: the lift. It has buttons for the floors that are not built."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for j in range(4):
        for i in range(3):
            c = (-1.05 + 1.05 * i, 1.24 - .83 * j)
            _dot(b, m, c, .36, 0)
            _dot(b, m, c, .31)
    b.put('raised', F(m))
    T = ('1', '9', '40', '88', '140', '300', '900', 'ROOF', 'SKY', 'MORE', 'DOWN', '1')
    for k, t in enumerate(T):
        c = (-1.05 + 1.05 * (k % 3), 1.24 - .83 * (k // 3))
        b.words(t, c, .24 if len(t) < 3 else .17 if len(t) == 3 else .125, 'inlay', kind='plain')
        if k in (4, 7, 9):
            _dot(b, l, c, .335, line=.04)
    b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
PK, BL, GN, AM = (1.0, .060, .40), (.10, .36, 1.0), (.14, .95, .12), (1.0, .40, .040)
SHEET = dict(bowl_sign=(bowl_sign, 'tower_black', 0, dict(proud=(.42, .022, .020), stand=.15, **_l(AM))), open_ish=(open_ish, 'tower_black', 0, dict(proud=(.30, .32, .34), polish=.9, stand=.12, **_l(PK))), tube_lattice=(tube_lattice, 'slick_black', 0, dict(proud=(.32, .34, .37), polish=.9, stand=.12, **_l(BL))), chain_tubes=(chain_tubes, 'tower_black', 0, _l(PK)), night_city=(night_city, 'tower_black', 0, dict(**OWN, **_l(AM))), human_code=(human_code, 'vend_white', 0, _p(.018, .018, .022)),
             rain_off=(rain_off, 'tower_grey', 0, dict(proud=(.36, .018, .022), stand=.14, **_p(.30, .44, .62))), soul_price=(soul_price, 'slick_black', 0, dict(**OWN, **_l(GN))), fish_tube=(fish_tube, 'tower_black', 0, dict(proud=(.90, .24, .030), stand=.13, **_l(BL))), up_again=(up_again, 'slick_steel', 0, dict(**OWN, **_l(AM))))
