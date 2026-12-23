"""Stencilled, scraped and cracked in DBP 57, Shatter Realm. Drawn new; docs/mods/dbp57/KIT.md says which picture each came from."""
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


def _shards(n, seed, half=1.9, jit=.27):
    from scipy.spatial import Voronoi
    rng = np.random.default_rng(seed)
    s = 2 * half / n
    P = np.array([(-half + s * (i + .5) + rng.uniform(-jit, jit) * s, -half + s * (j + .5) + rng.uniform(-jit, jit) * s) for i in range(n) for j in range(n)])
    V = Voronoi(np.r_[P, P * (-1, 1) + (-9, 0), P * (-1, 1) + (9, 0), P * (1, -1) + (0, -9), P * (1, -1) + (0, 9)])
    return [(P[k], V.vertices[V.regions[V.point_region[k]]]) for k in range(len(P))]


def came_apart(b):
    """The plan. This one is right."""
    m, l = _new(b), _new(b)
    _poly(b, l, box((-E, E), (-E, E)))
    for c, R in _shards(4, 57, 1.74):
        d = c * .06
        _poly(b, m, [tuple(np.clip(c + (p - c) * (.93 - .16 * np.hypot(*c) / 2.4) + d, -E, E)) for p in R])
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def floor_minus(b):
    """By the lift."""
    m = _new(b)
    _poly(b, m, [(-1.30, .10), (-1.30, .86), (-1.62, .86), (-1.02, 1.56), (-.42, .86), (-.74, .86), (-.74, .10)]), _poly(b, m, [(-1.30, -.10), (-1.30, -.86), (-1.62, -.86), (-1.02, -1.56), (-.42, -.86), (-.74, -.86), (-.74, -.10)])
    b.put('inlay', F(m))
    for t, x, z, s in (('LEVEL 3', .70, 1.18, .28), ('ABOVE US', .70, .72, .24), ('LEVEL 3', .70, -.62, .28), ('BELOW US', .70, -1.08, .24)):
        b.words(t, (x, z), s, 'inlay', kind='plain', track=.01)


def split_seam(b):
    """DBX_0090: the door shut. The wall did not."""
    m, l = _new(b), _new(b)
    P = S((.10, 1.9), (-.14, 1.2), (.24, .62), (-.20, .10), (.18, -.44), (-.10, -1.1), (.16, -1.9))
    A = [(x - .13 - .05 * abs(z), z + .10) for x, z in P]
    B = [(x + .13 + .05 * abs(z), z - .10) for x, z in P]
    _poly(b, l, A + B[::-1])
    _poly(b, m, [(-E, E), *[(max(-E, min(E, x)), max(-E, min(E, z))) for x, z in A], (-E, -E)]), _poly(b, m, [(E, E), *[(max(-E, min(E, x)), max(-E, min(E, z))) for x, z in B], (E, -E)])
    for s, d in ((-1, .10), (1, -.10)):
        for z in (1.10, .30, -.50, -1.30):
            _poly(b, m, box(sorted((s * .66, s * 1.40)), (z - .10 + d, z + .10 + d)), 0)
        for z in (1.5, -1.5):
            _dot(b, m, (s * 1.54, z), .08, 0)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)) * inside(b))


def lamp_bank(b):
    """0020: count the ones that are off. There was one fewer when we came in."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    off = {(1, 5), (3, 2), (3, 3), (2, 0)}
    for i in range(4):
        for j in range(7):
            x, z = -1.23 + .82 * i, 1.41 - .47 * j
            _poly(b, m, cham(x - .35, x + .35, z - .17, z + .17, .07), 0)
            if (i, j) not in off:
                _poly(b, l, cham(x - .28, x + .28, z - .11, z + .11, .05))
    b.put('raised', F(m)), b.put('inlay', F(l))


def rain_marks(b):
    """DBX_0002: it falls from the left here. Two floors up it falls from the right."""
    m, rng = _new(b), np.random.default_rng(4)
    for _ in range(74):
        x, z, l = rng.uniform(-2.2, 1.8), rng.uniform(-1.6, 1.9), rng.uniform(.18, .62)
        _line(b, m, [(x, z), (x + l * .36, z - l)], .018, rng.uniform(.03, .055))
    for _ in range(11):
        c = (rng.uniform(-1.5, 1.5), rng.uniform(-1.6, -1.1))
        _line(b, m, [(c[0] + .22 * math.cos(a), c[1] + .06 * math.sin(a)) for a in L(0, TAU, 22)], .028)
    b.put('inlay', F(m) * inside(b))


def deck_dash(b):
    """0005: grip. You will want it."""
    m = _new(b)
    s = .38
    for i in range(-5, 6):
        for j in range(-5, 6):
            c = (i * s, j * s)
            a = math.radians(45 if (i + j) % 2 else 135)
            d, n = np.array((math.cos(a), math.sin(a))) * .17, np.array((-math.sin(a), math.cos(a))) * .055
            _poly(b, m, [np.array(c) - d, np.array(c) + n, np.array(c) + d, np.array(c) - n])
    b.put('raised', F(m) * inside(b))


def cut_glass(b):
    """Where the stone hit it. There is no stone, and the hole is round."""
    m, rng = _new(b), np.random.default_rng(12)
    c = (-.24, .30)
    A = np.sort(np.concatenate([L(0, TAU, 13, endpoint=False) + rng.uniform(-.14, .14, 13)]))
    Q = []
    for a in A:
        P, r, t = [pol(.24, a, c)], .24, a
        while r < 2.9:
            r += rng.uniform(.28, .5)
            t += rng.uniform(-.06, .06)
            P.append(pol(r, t, c))
        _line(b, m, P, .055, .018), Q.append((a, P))
    for k, (r, w) in enumerate(((.52, .035), (.98, .030), (1.62, .024))):
        for (a, _), (d, _) in zip(Q, Q[1:] + [(Q[0][0] + TAU, 0)]):
            if rng.random() < .82:
                _line(b, m, [pol(r + rng.uniform(-.07, .07), a, c), pol(r * .95, (a + d) / 2, c), pol(r + rng.uniform(-.07, .07), d, c)], w)
    _dot(b, m, c, .25), _dot(b, m, c, .19, 0)
    b.put('cut', F(m) * inside(b)), b.put('inlay', np.where(_dot2(b, c, .19), 1.0, 0).astype(np.float32))


def _dot2(b, c, r):
    q = _new(b)
    _dot(b, q, c, r)
    return q > 0


def last_scan(b):
    """DBX_0027: the station, from the station. The white one is where you are, and it has just moved."""
    m, l = _new(b), _new(b)
    for r in (.52, 1.02, 1.52):
        _dot(b, m, (0, 0), r, line=.035)
    _line(b, m, [(-1.64, 0), (1.64, 0)], .03), _line(b, m, [(0, -1.64), (0, 1.64)], .03)
    rng = np.random.default_rng(9)
    for c, r in (((-.62, .74), .34), ((.80, .52), .26), ((.34, -.86), .36), ((-.98, -.44), .22), ((.16, .34), .15), ((1.12, -.52), .14), ((-.30, -.32), .12)):
        k = rng.integers(5, 8)
        A = np.sort(rng.uniform(0, TAU, k) * .3 + L(0, TAU, k, endpoint=False) * 1.0)
        _poly(b, m, [pol(r * rng.uniform(.75, 1.1), a, c) for a in A])
    _dot(b, m, (.80, .52), .11, 0), _dot(b, l, (.80, .52), .075)
    b.put('inlay', np.maximum(F(m), F(l)))


def bolt_frame(b):
    """DBX_0052: a frame for something. It was there yesterday."""
    m = _new(b)
    _poly(b, m, cham(-1.70, 1.70, -1.70, 1.70, .34)), _poly(b, m, cham(-1.04, 1.04, -1.04, 1.04, .30), 0)
    for k in range(4):
        a = TAU * k / 4
        R = lambda x, z: (x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a))
        for x in (-.78, -.26, .26, .78):
            _dot(b, m, R(x, 1.38), .11, 0, line=.04)
        _poly(b, m, [R(1.10, 1.32), R(1.32, 1.10), R(1.42, 1.20), R(1.20, 1.42)], 0)
    for x in (-.62, 0, .62):
        for z in (-.62, 0, .62):
            if (x, z) != (0, 0):
                _dot(b, m, (x, z), .055)
    b.put('raised', F(m))


def do_not_jump(b):
    """Everywhere there is an edge."""
    m = _new(b)
    for k in range(9):
        x = -1.9 + .46 * k
        _poly(b, m, [(x, -1.72), (x + .22, -1.72), (x + .60, -1.28), (x + .38, -1.28)])
    _line(b, m, [(-1.66, -.24), (-.40, -.24), (-.40, -1.10)], .10), _dot(b, m, (.28, 1.36), .17)
    _line(b, m, [(.20, 1.06), (.06, .50)], .24), _line(b, m, [(.24, 1.04), (.64, .84), (.92, 1.06)], .10), _line(b, m, [(.14, 1.00), (-.16, .80), (-.40, .96)], .10), _line(b, m, [(.06, .48), (.46, .22), (.42, -.18)], .13), _line(b, m, [(.02, .48), (-.10, .10), (-.42, .02)], .13)
    b.put('inlay', F(m) * inside(b)), b.words('IT IS NOT', (.72, -.50), .23, 'inlay', kind='plain', track=.01), b.words('CLOSER', (.72, -.86), .27, 'inlay', kind='plain', track=.02)


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
GN, YE = (.050, .92, .44), (1.0, .72, .090)
SHEET = dict(came_apart=(came_apart, 'rain_steel', 0, dict(**OWN, **_l(GN))), floor_minus=(floor_minus, 'rain_dark', 0, _p(.60, .56, .44)), split_seam=(split_seam, 'rain_verd', 0, dict(**OWN, **_l(GN))), lamp_bank=(lamp_bank, 'rain_rust', 0, dict(**OWN, **_l(YE))), rain_marks=(rain_marks, 'rain_steel', 0, _p(.56, .66, .68)), deck_dash=(deck_dash, 'rain_dark', 0, dict(**OWN)),
             cut_glass=(cut_glass, 'shatter_glass', 0, _l(GN)), last_scan=(last_scan, 'rain_dark', 0, _l(GN)), bolt_frame=(bolt_frame, 'far_peach', 0, dict(**OWN)), do_not_jump=(do_not_jump, 'rain_rust', 0, _p(.72, .50, .070)))
