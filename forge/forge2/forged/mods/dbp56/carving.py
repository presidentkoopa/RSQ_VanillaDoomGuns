"""Chalked, burnt and carved in DBP 56, Augustland Barrens. Drawn new; docs/mods/dbp56/KIT.md says which picture each came from."""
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


def keg_rack(b):
    """BLUD0056: ten. There were eleven, and nobody drank it."""
    m = _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for j, (z, n) in enumerate(((1.02, 3), (-.02, 3), (-1.08, 3))):
        for i in range(n):
            c = (-1.10 + 1.10 * i, z)
            _dot(b, m, c, .50, 0)
            if (i, j) == (2, 1):
                continue
            _dot(b, m, c, .44), _dot(b, m, c, .37, 0, line=.035)
            a = .3 * i + .7 * j
            for q in (-.20, 0, .20):
                w = math.sqrt(.33 ** 2 - q * q)
                n2, d = np.array((-math.sin(a), math.cos(a))), np.array((math.cos(a), math.sin(a)))
                _line(b, m, [np.array(c) + n2 * q - d * w, np.array(c) + n2 * q + d * w], .026, on=0)
            _dot(b, m, (c[0], c[1] - .22), .055, 0)
    b.put('raised', F(m))


def slate_menu(b):
    """Over the bar."""
    m = _new(b)
    _poly(b, m, cham(-1.70, 1.70, -1.70, 1.70, .05)), _poly(b, m, cham(-1.52, 1.52, -1.52, 1.52, .03), 0)
    b.put('raised', F(m))
    for t, z, s in (('TODAY', 1.12, .30), ('ALE', .56, .36), ('OTHER ALE', .06, .30), ('SOUP - ASK', -.46, .27), ('WHAT SOUP', -.86, .24), ('- DO NOT ASK', -1.22, .24)):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.03)
    l = _new(b)
    _line(b, l, S((-.8, .86), (0, .82), (.8, .87)), .035)
    b.put('inlay', F(l))


def rounds_owed(b):
    """On the cellar wall. The same knife, all of it."""
    m, rng = _new(b), np.random.default_rng(8)
    for j, z in enumerate((1.18, .40, -.38, -1.16)):
        for i in range(3 if j < 3 else 2):
            x = -1.46 + 1.08 * i
            for k in range(4):
                a, c = rng.uniform(-.03, .03, 2)
                _line(b, m, [(x + .17 * k + a, z + .28 + a), (x + .17 * k + c, z - .28 + c)], .055, .035)
            _line(b, m, [(x - .12, z - .18), (x + .64, z + .20)], .055, .035)
    _line(b, m, [(.70, -.88), (.72, -1.42)], .055, .035)
    b.put('cut', F(m))


def wheat_band(b):
    """What the barrens were."""
    m = _new(b)
    for k in range(5):
        x = -1.36 + .68 * k
        P = S((x + .10, -1.70), (x, -.6), (x + .06, .6), (x + .02, 1.1))
        _line(b, m, P, .055)
        for q in range(7):
            z = 1.44 - .21 * q
            for s in (1, -1):
                _poly(b, m, C((x + .04, z - .16), (x + .04 + s * .17, z - .02), (x + .04 + s * .15, z + .16), (x + .04 + s * .03, z + .04)))
        _poly(b, m, C((x + .04, 1.42), (x + .10, 1.54), (x + .04, 1.72), (x - .02, 1.54)))
        for s, z in ((1, -.7), (-1, -1.1)):
            _poly(b, m, [(x + .03, z), (x + s * .26, z + .40), (x + s * .34, z + .16)])
    b.put('raised', F(m) * inside(b))


def mug_sign(b):
    """It hangs outside. It is the only thing out there that moves."""
    m, l = _new(b), _new(b)
    _poly(b, m, [(-.92, .70), (.60, .70), (.66, -1.40), (-.98, -1.40)])
    _line(b, m, S((.58, .38), (1.24, .36), (1.34, -.50), (.62, -.86)), .20)
    for x in (-.60, -.20, .20):
        _line(b, m, [(x - .02, .40), (x - .03, -1.16)], .12, on=0)
    _poly(b, m, [(-1.06, -1.40), (.74, -1.40), (.74, -1.58), (-1.06, -1.58)])
    _poly(b, l, C((-1.02, .72), (-1.16, 1.02), (-.84, 1.24), (-.52, 1.14), (-.30, 1.42), (.06, 1.36), (.26, 1.12), (.62, 1.22), (.78, .92), (.64, .70), (.40, .76), (.30, .40), (.16, .74), (-.4, .76), (-.52, .52), (-.66, .74)))
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def lit_ground(b):
    """DBX_0053: from the upstairs window. It was not lit on Monday."""
    from scipy.spatial import Voronoi
    rng = np.random.default_rng(56)
    P = np.array([(-2.0 + .72 * i + rng.uniform(-.27, .27), -2.0 + .72 * j + rng.uniform(-.27, .27)) for i in range(7) for j in range(7)])
    V = Voronoi(P)
    m = _new(b)
    for a, c in V.ridge_vertices:
        if a >= 0 and c >= 0:
            p, q = V.vertices[a], V.vertices[c]
            if max(np.abs(p).max(), np.abs(q).max()) < 3:
                n = (p + q) / 2 + rng.uniform(-.06, .06, 2)
                _line(b, m, [p, n], .13, .07), _line(b, m, [n, q], .07, .12)
    b.put('inlay', F(m) * inside(b))


def strap_door(b):
    """DBX_0115: iron on the inside. We looked."""
    m, l = _new(b), _new(b)
    for k in range(5):
        x = -1.40 + .70 * k
        _poly(b, m, box((x - .32, x + .32), (-E, E)))
    s = _new(b)
    for z in (1.10, -1.10):
        _poly(b, s, [(-1.74, z + .17), (.70, z + .11), (1.10, z + .30), (1.50, z), (1.10, z - .30), (.70, z - .11), (-1.74, z - .17)])
        for x in (-1.50, -.75, 0, .6):
            _dot(b, s, (x, z), .07, 0)
    _dot(b, s, (1.12, 0), .34), _dot(b, s, (1.12, 0), .20, 0)
    b.put('raised', F(m) * .55), b.put('raised', F(s)), b.put('cut', F(l))


def bottle_shelf(b):
    """SSHELF01: the third shelf is not for guests. The third shelf is guests."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(3)
    for z in (.62, -.52, -1.64):
        _poly(b, m, box((-E, E), (z - .10, z)))
    for j, z in enumerate((.62, -.52, -1.64)):
        x = -1.62
        while x < 1.40:
            w, h = rng.uniform(.13, .24), rng.uniform(.62, .94)
            c, q = x + w, (l if rng.random() < .35 else m)
            if j == 1 and .1 < x < 1.0 and rng.random() < .5:
                _poly(b, m, C((c, z + .66), (c + .24, z + .56), (c + .24, z + .28), (c + .12, z + .04), (c - .12, z + .04), (c - .24, z + .28), (c - .24, z + .56)))
                for s in (1, -1):
                    _dot(b, m, (c + s * .10, z + .34), .065, 0)
                x += .56
                continue
            _poly(b, q, [(c - w, z), (c - w, z + h * .52), (c - w * .36, z + h * .72), (c - w * .36, z + h), (c + w * .36, z + h), (c + w * .36, z + h * .72), (c + w, z + h * .52), (c + w, z)])
            x += 2 * w + .06
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l) * inside(b) * (1 - F(m)))


def burnt_mark(b):
    """On the head of every keg, with a hot iron. And on the inside of the landlord's wrist."""
    m = _new(b)
    _dot(b, m, (0, 0), 1.60, line=.11), _dot(b, m, (0, 0), 1.06, line=.06)
    for k in range(16):
        a = TAU * k / 16
        _line(b, m, [pol(1.14, a), pol(1.26, a)], .05)
    b.words('AUGUST', (0, .20), .30, 'cut', kind='plain', track=.02), b.words('ONLY', (0, -.30), .28, 'cut', kind='plain', track=.06)
    b.put('cut', F(m))


def low_sun(b):
    """SKY1: six o'clock."""
    m, l = _new(b), _new(b)
    _dot(b, l, (.34, -.06), .72)
    for k, (z, x0, x1, t) in enumerate(((.52, -1.0, 1.5, .10), (.24, -1.6, .9, .13), (-.04, -.3, 1.7, .09), (-.34, -1.7, 1.2, .12), (.96, -1.3, .2, .08), (1.30, -.2, 1.6, .07))):
        _poly(b, m, C((x0, z), (x0 + .3, z + t * .8), ((x0 + x1) / 2, z + t), (x1 - .4, z + t * .6), (x1, z), ((x0 + x1) / 2, z - t * .4)))
    _poly(b, m, [(-1.74, -1.74), (-1.74, -.72), (-.9, -.66), (0, -.76), (.9, -.66), (1.74, -.74), (1.74, -1.74)])
    rng = np.random.default_rng(5)
    for k in range(46):
        x = -1.72 + .076 * k
        _line(b, m, [(x, -.74), (x + rng.uniform(-.06, .06), -.74 + rng.uniform(.08, .30))], .035, .010)
    _poly(b, m, [(-1.24, -.70), (-1.24, -.20), (-.98, .06), (-.72, -.20), (-.72, -.70)]), _poly(b, l, box((-1.06, -.90), (-.46, -.28)))
    b.put('raised', F(m)), b.put('inlay', np.maximum(F(l) * (1 - F(m)), F(l) * (np.arange(b.w) / b.k + b.x0 < -.6)) * inside(b))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
GO = (1.0, .56, .050)
SHEET = dict(keg_rack=(keg_rack, 'keg_oak', 0, dict(**OWN)), slate_menu=(slate_menu, 'barren_slate', 0, dict(proud=(.180, .098, .044), stand=.15, **_p(.70, .68, .62))), rounds_owed=(rounds_owed, 'barren_brown', 0, {}), wheat_band=(wheat_band, 'barren_gold', 0, dict(**OWN)), mug_sign=(mug_sign, 'pantry_board', 0, dict(proud=(.62, .34, .050), stand=.16, **_p(.76, .72, .60))), lit_ground=(lit_ground, 'barren_brown', 0, _l(GO)),
             strap_door=(strap_door, 'barn_grey', 0, dict(**OWN)), bottle_shelf=(bottle_shelf, 'pantry_board', 0, dict(**OWN, **_l((.95, .40, .030)))), burnt_mark=(burnt_mark, 'keg_oak', 0, {}), low_sun=(low_sun, 'barren_brown', 0, dict(**OWN, **_l(GO))))
