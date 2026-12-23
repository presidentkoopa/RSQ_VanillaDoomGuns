"""Laid, sawn and lit in DBP 54, Steamy Bathhouse. Drawn new; docs/mods/dbp54/KIT.md says which picture each came from."""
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


def _eight(r, q=.765, a0=0.0, c=(0, 0)):
    """Two squares, one turned: eight points."""
    return [pol(r if k % 2 == 0 else r * q, a0 + TAU * k / 16, c) for k in range(16)]


def eight_wall(b):
    """ARABB064: eight points, a cross, eight points. One of them, somewhere, has nine."""
    m, l = _new(b), _new(b)
    s = 1.16
    for i in range(-1, 2):
        for j in range(-1, 2):
            c = (i * s, j * s)
            _poly(b, m, _eight(.62, c=c)), _poly(b, m, _eight(.50, c=c), 0), _poly(b, m, _eight(.42, c=c)), _poly(b, m, _eight(.24, c=c), 0), _poly(b, l, _eight(.18, c=c))
    for i in range(-2, 2):
        for j in range(-2, 2):
            c = ((i + .5) * s, (j + .5) * s)
            _poly(b, l, [(c[0] + .19 * math.cos(TAU * k / 4), c[1] + .19 * math.sin(TAU * k / 4)) for k in range(4)])
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l) * (1 - F(m)) * inside(b))


def steam_screen(b):
    """ARCHWE3: you can see out. That is what it says."""
    m = _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    s = .58
    for i in range(-3, 4):
        for j in range(-3, 4):
            c = (i * s, j * s)
            if abs(c[0]) < 1.4 and abs(c[1]) < 1.4:
                _poly(b, m, [pol(.22, TAU * (k + .5) / 6, c) for k in range(6)], 0)
    for i in range(-3, 3):
        for j in range(-3, 3):
            c = ((i + .5) * s, (j + .5) * s)
            if abs(c[0]) < 1.3 and abs(c[1]) < 1.3:
                _dot(b, m, c, .105, 0)
    b.put('raised', F(m))


def key_arch(b):
    """MATDOR10: the door is behind the door in the picture of a door."""
    m, l = _new(b), _new(b)
    H = lambda w, t, z=.30: [(-w * .86, -1.72), (-w * .86, z - .26)] + [(w * 1.12 * math.cos(a), z + t * math.sin(a)) for a in L(math.pi * 1.16, -math.pi * .16, 40)] + [(w * .86, z - .26), (w * .86, -1.72)]
    _poly(b, m, box((-E, E), (-1.72, E))), _poly(b, m, H(1.34, 1.20), 0), _poly(b, m, H(1.18, 1.04)), _poly(b, m, H(1.00, .86), 0)
    _poly(b, l, H(.90, .76)), _line(b, l, [(0, -1.8), (0, 1.2)], .05, on=0)
    for s in (1, -1):
        for z in (-1.30, -.70, -.10):
            _poly(b, l, _eight(.17, c=(s * .40, z)), 0)
        _dot(b, l, (s * .12, -.42), .055, 0), _poly(b, m, _eight(.20, c=(s * 1.42, 1.42)), 0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def water_lines(b):
    """0042: the level. It used to be the bottom one."""
    m, l = _new(b), _new(b)
    for k in range(8):
        z = 1.40 - .42 * k
        P = [(x, z + .09 * math.sin(4.2 * x + .8 * k)) for x in L(-1.8, 1.8, 80)]
        _line(b, m if k % 3 else l, P, .13 if k % 3 else .17)
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l) * inside(b))


def house_rules(b):
    """By the lockers."""
    m = _new(b)
    _poly(b, m, cham(-1.68, 1.68, -1.68, 1.68, .20)), _poly(b, m, cham(-1.54, 1.54, -1.54, 1.54, .16), 0)
    b.put('raised', F(m))
    for t, z, s in (('NO RUNNING', 1.10, .28), ('NO DIVING', .64, .28), ('NO BREATHING', .18, .245), ('TOWELS ARE', -.42, .24), ('COUNTED', -.80, .28), ('SO ARE YOU', -1.22, .27)):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.02)


def bar_neon(b):
    """DBCSTSG5: open. There is one stool, and it is wet."""
    m = _new(b)
    _line(b, m, S((-1.50, 1.34), (-.6, 1.54), (.6, 1.54), (1.50, 1.34)), .07), _line(b, m, S((-1.50, -1.34), (-.6, -1.54), (.6, -1.54), (1.50, -1.34)), .07)
    _poly(b, m, [(.86, .92), (1.50, .92), (1.18, .34)]), _poly(b, m, [(.98, .85), (1.38, .85), (1.18, .48)], 0), _line(b, m, [(1.18, .36), (1.18, -.14)], .06), _line(b, m, [(.98, -.16), (1.38, -.16)], .07), _line(b, m, [(1.02, 1.18), (1.22, .74)], .045), _dot(b, m, (1.04, 1.12), .08)
    b.put('inlay', F(m)), b.words('BAR', (-.42, .30), .82, 'inlay', kind='plain', track=.03), b.words('STILL OPEN', (0, -.92), .34, 'inlay', kind='plain', track=.02)


def pot_bands(b):
    """POL1A0: round the shoulder of the big ones."""
    m = _new(b)
    for z in (1.62, .80, -.12, -.92, -1.64):
        _poly(b, m, box((-E, E), (z - .06, z + .06)))
    for k in range(5):
        x = -1.74 + .70 * k
        _line(b, m, [(x, .94), (x, 1.46), (x + .50, 1.46), (x + .50, 1.10), (x + .24, 1.10), (x + .24, 1.28)], .10)
    for i in range(-4, 5):
        for j in range(3):
            c = (.46 * i + (.23 if j % 2 else 0), .56 - .22 * j)
            _poly(b, m, [(c[0] + .20, c[1]), (c[0], c[1] + .15), (c[0] - .20, c[1]), (c[0], c[1] - .15)]), _poly(b, m, [(c[0] + .10, c[1]), (c[0], c[1] + .075), (c[0] - .10, c[1]), (c[0], c[1] - .075)], 0)
    for k in range(9):
        x = -1.62 + .405 * k
        _line(b, m, S((x - .15, -.30), (x, -.70), (x + .15, -.30)), .07)
        _poly(b, m, [(x - .16, -1.06), (x + .16, -1.06), (x, -1.48)])
    b.put('cut', F(m) * inside(b))


def tile_knot(b):
    """BLUESQUA: a square that eats its own corners."""
    m, l = _new(b), _new(b)
    for i in (-.88, .88):
        for j in (-.88, .88):
            for q in range(4):
                a = TAU * q / 4
                R = lambda x, z: (i + x * math.cos(a) - z * math.sin(a), j + x * math.sin(a) + z * math.cos(a))
                _line(b, m, [R(-.70, .70), R(.70, .70)], .12), _line(b, m, [R(-.42, .44), R(.42, .44)], .11), _line(b, m, [R(0, .70), R(0, .44)], .11)
            _poly(b, l, [(i + .24, j), (i, j + .24), (i - .24, j), (i, j - .24)])
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l))


def rising_steam(b):
    """BLODRIP1: it goes up the walls, and it takes its time over the faces."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(54)
    for x0, z1, w, p in ((-1.05, 1.30, .24, 0), (0, 1.62, .30, 1.4), (1.05, 1.10, .24, 2.7)):
        t = L(0, 1, 50)
        P = np.c_[x0 + .24 * np.sin(5.4 * t + p) * (.4 + t), -1.30 + (z1 + 1.30) * t]
        m = np.maximum(m, b.stroke(P, w * (1 - t) ** .5 * (.5 + 1.2 * np.minimum(t * 3, 1)) * .8 + .02))
    for _ in range(16):
        c, r = (rng.uniform(-1.55, 1.55), rng.uniform(-1.0, 1.6)), rng.uniform(.05, .13)
        _dot(b, l, c, r, line=.035)
    _poly(b, m, [(-1.5, -1.66), (1.5, -1.66), (1.34, -1.38), (-1.34, -1.38)])
    b.put('inlay', np.maximum(F(m), F(l) * (F(m) < .1)))


def drain_ring(b):
    """SNDR_M18: sixteen holes. Things go down. Count what goes down."""
    m = _new(b)
    _dot(b, m, (0, 0), 1.70), _dot(b, m, (0, 0), 1.46, 0, line=.07), _dot(b, m, (0, 0), 1.22, 0, line=.04)
    for n, r, q in ((6, .48, .15), (9, .90, .15)):
        for k in range(n):
            _dot(b, m, pol(r, TAU * (k + .5 * (n == 9)) / n), q, 0)
    _dot(b, m, (0, 0), .14, 0)
    for k in range(8):
        _dot(b, m, pol(1.58, TAU * k / 8), .055, 0)
    b.put('raised', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
SHEET = dict(eight_wall=(eight_wall, 'pool_blue', 0, dict(proud=(.60, .58, .54), polish=0, stand=.12, **_p(.62, .22, .045))), steam_screen=(steam_screen, 'cedar_warm', 0, dict(**OWN)), key_arch=(key_arch, 'wet_marble', 0, dict(**OWN, **_p(.030, .110, .360))), water_lines=(water_lines, 'wet_marble', 0, dict(**OWN, **_l((.080, .46, .78)))), house_rules=(house_rules, 'wet_marble', 0, dict(**OWN, **_p(.040, .090, .240))), bar_neon=(bar_neon, 'door_blue', 0, _l((1.0, .040, .060))),
             pot_bands=(pot_bands, 'pot_clay', 0, {}), tile_knot=(tile_knot, 'pool_blue', 0, dict(proud=(.64, .30, .080), stand=.12, **_p(.62, .58, .50))), rising_steam=(rising_steam, 'pool_blue', 0, _p(.62, .64, .66)), drain_ring=(drain_ring, 'pan_copper', 0, dict(**OWN)))
