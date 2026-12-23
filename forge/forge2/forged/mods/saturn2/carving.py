"""What was cut, woven, cast and leaded under the town. Drawn new; docs/mods/saturn2/KIT.md says which picture each came from."""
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


def cane_weave(b):
    """BAMBB15: split cane on the slant, over one, under one."""
    X, Z = np.meshgrid(b.x0 + np.arange(b.w) / b.k, b.z0 + np.arange(b.h) / b.k)
    p, w = .46, .165
    u, v = (X + Z) / math.sqrt(2) / p, (X - Z) / math.sqrt(2) / p
    du, dv = np.abs(u - np.round(u)) * p, np.abs(v - np.round(v)) * p
    A, B_ = np.clip((w - du) * b.k, 0, 1), np.clip((w - dv) * b.k, 0, 1)
    A2, B2 = np.clip((w + .045 - du) * b.k, 0, 1), np.clip((w + .045 - dv) * b.k, 0, 1)
    top = (np.round(u) + np.round(v)) % 2 == 0
    b.put('raised', (np.where(top, np.maximum(A, B_ * (1 - A2)), np.maximum(B_, A * (1 - B2))) * inside(b)).astype(np.float32))


def stone_face(b):
    """SLABADOR: the door. It opened when we stopped knocking."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70), _dot(b, m, (0, 0), 1.42, 0, line=.08)
    for k in range(20):
        a = TAU * k / 20
        _line(b, m, [pol(1.47, a), pol(1.66, a)], .06, on=0)
    _poly(b, m, C((0, 1.22), (.70, 1.02), (.90, .30), (.78, -.50), (.42, -1.10), (0, -1.24), (-.42, -1.10), (-.78, -.50), (-.90, .30), (-.70, 1.02)), 0)
    f = _new(b)
    _poly(b, f, C((0, 1.12), (.62, .94), (.80, .28), (.70, -.46), (.38, -1.01), (0, -1.14), (-.38, -1.01), (-.70, -.46), (-.80, .28), (-.62, .94)))
    for s in (1, -1):
        _poly(b, f, C((s * .14, .18), (s * .36, .34), (s * .62, .26), (s * .60, .10), (s * .36, .04)), 0), _poly(b, l, C((s * .22, .18), (s * .38, .26), (s * .54, .20), (s * .38, .12)))
        _line(b, f, S((s * .10, .44), (s * .38, .58), (s * .70, .42)), .06, on=0), _line(b, f, S((s * .30, -.32), (s * .52, -.10), (s * .66, -.22)), .045, on=0)
        _line(b, f, [(s * .12, .10), (s * .20, -.24), (s * .05, -.30)], .05, on=0)
    _poly(b, f, box((-.40, .40), (-.76, -.54)), 0), [_poly(b, f, box((-.35 + .145 * k, -.25 + .145 * k), (-.71, -.59))) for k in range(5)]
    for x in (-.24, 0, .24):
        _line(b, f, [(x, .74), (x, .98)], .05, on=0)
    b.put('raised', np.maximum(F(m), F(f))), b.put('inlay', F(l))


def sunk_ways(b):
    """SLABA06: let into the wall so that a hand can follow it in the dark."""
    m = _new(b)
    B = ([(-.52, .52), (.52, .52), (.52, -.06), (-.10, -.06), (-.10, .22)], [(-.52, -.52), (-.52, .10), (.02, .10), (.02, -.30), (.52, -.30)], [(-.52, .30), (-.52, -.52), (.52, -.52), (.52, .10), (0, .10), (0, -.20)], [(.52, .52), (.52, -.52), (-.52, -.52), (-.52, .0), (.10, .0), (.10, .52), (-.52, .52)])
    for i in range(2):
        for j in range(2):
            c = (-.86 + 1.72 * i, .86 - 1.72 * j)
            _line(b, m, [(c[0] + x * 1.18, c[1] + z * 1.18) for x, z in B[i + 2 * j]], .20)
    b.put('cut', F(m))


def brushes(b):
    """METGOTHO: strokes, not letters. Each wall in one colour, as if that were the meaning."""
    m, rng = _new(b), np.random.default_rng(23)
    Q = ([(-.7, .5), (.1, .8), (.6, .2), (.1, -.7)], [(-.6, .8), (-.2, .1), (-.7, -.7)], [(-.8, .1), (0, -.1), (.8, .6)], [(.6, .8), (-.1, .3), (-.5, -.3), (.2, -.8)], [(-.7, -.6), (0, -.7), (.6, -.1), (.4, .7)], [(-.2, .8), (.4, .3), (-.3, -.2), (.5, -.8)])
    for i in range(4):
        for j in range(4):
            c = (-1.29 + .86 * i, 1.29 - .86 * j)
            for k in range(rng.integers(1, 3)):
                P = np.array(Q[rng.integers(0, 6)]) * .36 * (1 if k == 0 else .62) + (0 if k == 0 else rng.uniform(-.1, .1, 2))
                P = S(*[(c[0] + x, c[1] + z) for x, z in P])
                for q, (a, d) in enumerate(zip(P, P[1:])):
                    _line(b, m, [a, d], .13 * (1.05 - .9 * q / len(P)))
    b.put('inlay', F(m))


def rib_window(b):
    """MARBDK52: a window, and what is on the other side of it is breathing."""
    m, l = _new(b), _new(b)
    A = lambda q, n=30: [(-q, -E)] + [(-q + 2 * q * t, .15 + 1.42 * (q / 1.1) * (1 - abs(2 * t - 1) ** 1.9)) for t in L(0, 1, n)] + [(q, -E)]
    _poly(b, m, box((-E, E), (-E, E))), _poly(b, m, A(1.36), 0), _poly(b, m, A(1.24)), _poly(b, m, A(1.04), 0)
    w = _new(b)
    _poly(b, w, A(1.0))
    r = _new(b)
    for k in range(9):
        z = 1.02 - .32 * k
        for s in (1, -1):
            P = S((s * .06, z), (s * .44, z + .16), (s * .84, z + .02), (s * 1.02, z - .26))
            for i, (a, d) in enumerate(zip(P, P[1:])):
                _line(b, r, [a, d], .17 * (1 - .55 * i / len(P)))
        _poly(b, r, cham(-.10, .10, z - .10, z + .08, .04))
    b.put('raised', F(m)), b.put('inlay', F(w) * (1 - F(r)) * (1 - F(m))), b.put('raised', F(r) * F(w) * .72)


def shard_glass(b):
    """GLASSB: broken once, and leaded back the way it fell."""
    from scipy.spatial import Voronoi
    rng = np.random.default_rng(16)
    P = np.array([(-1.6 + .80 * i + rng.uniform(-.26, .26), -1.6 + .80 * j + rng.uniform(-.26, .26)) for i in range(5) for j in range(5)])
    V = Voronoi(np.r_[P, P * (-1, 1) + (-7, 0), P * (-1, 1) + (7, 0), P * (1, -1) + (0, -7), P * (1, -1) + (0, 7)])
    m, l = _new(b), _new(b)
    for k in range(len(P)):
        R = V.vertices[V.regions[V.point_region[k]]]
        if len(R) > 2:
            c = R.mean(0)
            d = R - c
            q = d * (1 - np.minimum(.075 / np.maximum(np.hypot(*d.T), .2), .5))[:, None]
            _poly(b, l, [tuple(np.clip(c + p, -1.62, 1.62)) for p in q])
    _poly(b, m, box((-E, E), (-E, E)))
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def spark_tree(b):
    """The fountain. It goes up the inside of the tower."""
    m, rng = _new(b), np.random.default_rng(3)

    def grow(p, a, n, w):
        if n == 0 or w < .012:
            return
        for _ in range(rng.integers(3, 6)):
            q = (p[0] + .17 * math.cos(a), p[1] + .17 * math.sin(a))
            _line(b, m, [p, q], w)
            p, a, w = q, a + rng.normal(0, .34), w * .90
            if abs(p[0]) > 1.7 or p[1] > 1.72:
                return
        for s in (1, -1):
            grow(p, a + s * rng.uniform(.3, .75), n - 1, w * .74)
    for x, a in ((0, math.pi / 2), (-.30, 1.85), (.30, 1.28)):
        grow((x, -1.74), a, 5, .22)
    for _ in range(40):
        p = (rng.uniform(-1.6, 1.6), rng.uniform(-.3, 1.65))
        _dot(b, m, p, rng.choice([.02, .03, .045]))
    b.put('inlay', F(m) * inside(b))


def copper_bands(b):
    """COPRA16: rolled off one wheel, a mile of it."""
    m = _new(b)
    for z in (1.62, .60, -.60, -1.62):
        _poly(b, m, box((-E, E), (z - .08, z + .08)))
    for k in range(5):
        x = -1.40 + .70 * k
        for s in (1, -1):
            _poly(b, m, [(x, s * 1.11 + .40), (x + .30, s * 1.11), (x, s * 1.11 - .40), (x - .30, s * 1.11)]), _poly(b, m, [(x, s * 1.11 + .20), (x + .15, s * 1.11), (x, s * 1.11 - .20), (x - .15, s * 1.11)], 0)
    for k in range(9):
        x = -1.60 + .40 * k
        _line(b, m, [(x - .18, -.40), (x, 0), (x - .18, .40)], .10)
    b.put('raised', F(m) * inside(b))


def thorn_chain(b):
    """GTHORNA: backbones, hung up by the dozen, in four colours."""
    m = _new(b)
    for i in range(3):
        x = -1.14 + 1.14 * i
        s = _new(b)
        _poly(b, s, C((x, 1.70), (x + .28, 1.60), (x + .34, 1.32), (x + .20, 1.12), (x + .16, .94), (x - .16, .94), (x - .20, 1.12), (x - .34, 1.32), (x - .28, 1.60)))
        for q in (1, -1):
            _dot(b, s, (x + q * .13, 1.33), .085, 0)
        for q in (-.07, .07):
            _line(b, s, [(x + q, .92), (x + q, 1.03)], .03, on=0)
        m = np.maximum(m, s)
        for k in range(9):
            z = .74 - .285 * k
            _poly(b, m, [(x, z + .13), (x + .11, z), (x, z - .13), (x - .11, z)])
            for q in (1, -1):
                P = S((x + q * .10, z), (x + q * .28, z + .10), (x + q * .46, z - .08))
                for i2, (a, d) in enumerate(zip(P, P[1:])):
                    _line(b, m, [a, d], .085 * (1.1 - i2 / len(P)))
    b.put('inlay', F(m) * inside(b))


def four_bosses(b):
    """COPRB47: four lamps, or four eyes. They follow the light, whichever they are."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for i in (-.86, .86):
        for j in (-.86, .86):
            _dot(b, m, (i, j), .74, 0, line=.07), _dot(b, m, (i, j), .52, 0), _dot(b, l, (i, j), .40)
            for k in range(8):
                _dot(b, m, pol(.64, TAU * (k + .5) / 8, (i, j)), .045, 0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def tower_in(b):
    """The tower. There is another one, upside down, underneath."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        for k, (w, z) in enumerate(((1.10, .10), (.88, .50), (.66, .88), (.46, 1.22), (.28, 1.50))):
            _poly(b, m, [(-w, s * z), (w, s * z), (w * .78, s * (z + .32)), (-w * .78, s * (z + .32))]), _poly(b, m, box((-w * 1.12, w * 1.12), sorted((s * z, s * (z + .07)))))
            for q in range(5 - k):
                x = (q - (4 - k) / 2) * .36
                _poly(b, l, box((x - .06, x + .06), sorted((s * (z + .12), s * (z + .25)))))
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
BLU = (.12, .60, .92)
SHEET = dict(cane_weave=(cane_weave, 'cane_tan', 0, dict(**OWN)), stone_face=(stone_face, 'slab_olive', 0, dict(**OWN, **_l((1.0, .42, .040)))), sunk_ways=(sunk_ways, 'slab_pale', 0, {}), brushes=(brushes, 'thorn_iron', 0, _l(BLU)), rib_window=(rib_window, 'slab_black', 0, dict(proud=(.30, .24, .17), stand=.17, **_p(.24, .012, .014))), shard_glass=(shard_glass, 'thorn_iron', 0, dict(proud=(.050, .050, .054), polish=.9, stand=.12, **_l((1.0, .60, .060)))),
             spark_tree=(spark_tree, 'slab_black', 0, _l((1.0, .26, .020))), copper_bands=(copper_bands, 'copper_green', 0, dict(**OWN)), thorn_chain=(thorn_chain, 'thorn_iron', 0, _l((1.0, .62, .090))), four_bosses=(four_bosses, 'copper_brown', 0, dict(**OWN, **_l((.86, .92, .80)))), tower_in=(tower_in, 'board_red', 0, dict(proud=(.14, .105, .070), polish=.8, stand=.16, **_l((1.0, .56, .070)))))
