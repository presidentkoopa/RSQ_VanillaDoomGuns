"""Cut, cast and leaded in DBP 49, Maosoleum Nefarium. Drawn new; docs/mods/dbp49/KIT.md says which picture each came from."""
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


def rose_window(b):
    """DB_0218: twelve petals. The thirteenth is behind you."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.72), _dot(b, l, (0, 0), 1.54)
    t = _new(b)
    for k in range(12):
        a = TAU * k / 12
        P = C(pol(.42, a - .10), pol(.78, a - .17), pol(1.16, a - .19), pol(1.40, a), pol(1.16, a + .19), pol(.78, a + .17), pol(.42, a + .10))
        _poly(b, t, P)
        _dot(b, t, pol(1.41, a + TAU / 24), .085)
    _dot(b, t, (0, 0), .30)
    for k in range(6):
        a = TAU * k / 6
        _line(b, t, [(0, 0), pol(.34, a)], .05, on=0)
    b.put('raised', F(m) * (1 - F(t))), b.put('inlay', F(t))


def twin_lancets(b):
    """DB_0213: a pair. One is bricked up on the other side."""
    m, l = _new(b), _new(b)
    A = lambda c, w, z, t, n=24: [(c - w, -1.6)] + [(c - w + 2 * w * k / n, z + (t - z) * (1 - abs(2 * k / n - 1) ** 1.8)) for k in range(n + 1)] + [(c + w, -1.6)]
    _poly(b, m, A(0, 1.64, .30, 1.72))
    for s in (1, -1):
        c = s * .76
        g = _new(b)
        _poly(b, g, A(c, .58, .10, 1.06))
        t = _new(b)
        for z, r in ((-1.18, .30), (-.46, .30), (.28, .24)):
            _poly(b, t, C((c, z + r * 1.25), (c + r * .9, z), (c, z - r * 1.25), (c - r * .9, z)))
        for q in (-.40, .40):
            for z in (-1.50, -.82, -.10):
                _dot(b, t, (c + q, z), .12)
        _poly(b, t, C((c, .98), (c + .15, .72), (c, .60), (c - .15, .72)))
        l = np.maximum(l, np.minimum(g, t))
    _dot(b, l, (0, 1.30), .22)
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def hooded_one(b):
    """DB_0092: she has been looking down since they put her up. Yesterday she was not."""
    m, l, d = _new(b), _new(b), _new(b)
    _poly(b, m, [(-1.5, -1.7), (-1.5, .5)] + [(-1.5 + 3.0 * t, .5 + 1.2 * (1 - abs(2 * t - 1) ** 1.9)) for t in L(0, 1, 30)] + [(1.5, .5), (1.5, -1.7)])
    _poly(b, m, [(-1.3, -1.7), (-1.3, .46)] + [(-1.3 + 2.6 * t, .46 + 1.04 * (1 - abs(2 * t - 1) ** 1.9)) for t in L(0, 1, 30)] + [(1.3, .46), (1.3, -1.7)], 0)
    _poly(b, m, C((0, 1.34), (.34, 1.14), (.42, .74), (.70, .40), (.84, -.30), (.98, -1.70), (.4, -1.76), (0, -1.74), (-.4, -1.76), (-.98, -1.70), (-.84, -.30), (-.70, .40), (-.42, .74), (-.34, 1.14)))
    _poly(b, m, C((0, 1.12), (.22, .94), (.20, .60), (0, .42), (-.20, .60), (-.22, .94)), 0)
    for s in (1, -1):
        _dot(b, l, (s * .085, .80), .045), _line(b, m, S((s * .66, .36), (s * .52, -.14), (s * .06, -.18)), .05, on=0), _line(b, m, S((s * .30, .34), (s * .22, -.02)), .04, on=0)
        for x in (.18, .44, .70):
            _line(b, m, S((s * x * .7, -.36), (s * x * .95, -1.0), (s * x * 1.15, -1.66)), .045, on=0)
    _poly(b, m, C((0, .10), (.12, -.10), (.09, -.36), (0, -.42), (-.09, -.36), (-.12, -.10)))
    b.put('raised', F(m)), b.put('inlay', F(l))


def corner_web(b):
    """DB_0260: every corner. The size of the corners is what worries us."""
    m = _new(b)
    for c, a0 in (((-1.74, 1.74), -90), ((1.74, -1.74), 90)):
        A = [math.radians(a0 + 90 * k / 6) for k in range(7)]
        R = [2.5, 2.2, 2.6, 2.3, 2.55, 2.1, 2.5]
        for a, r in zip(A, R):
            _line(b, m, [c, (c[0] + r * math.cos(a), c[1] + r * math.sin(a))], .040)
        for q in (.45, .80, 1.15, 1.50, 1.84):
            for a, d in zip(A, A[1:]):
                p, e, h = pol(q, a, c), pol(q, d, c), pol(q * .88, (a + d) / 2, c)
                _line(b, m, S(p, h, e), .032)
    x, z = .44, .52
    _poly(b, m, C((x, z + .06), (x + .13, z - .10), (x, z - .32), (x - .13, z - .10))), _dot(b, m, (x, z + .12), .09)
    for s in (1, -1):
        for k, a in enumerate((60, 25, -15, -50)):
            p = pol(.24, math.radians(a), (x, z))
            q = pol(.46, math.radians(a - 18 if a < 0 else a + 16), (x, z))
            _line(b, m, [(x, z), (x + s * (p[0] - x), p[1] + .05), (x + s * (q[0] - x), q[1] - .06)], .034)
    b.put('raised', F(m) * inside(b))


def yard_fence(b):
    """DB_0023: spikes on both sides. We have wondered about that."""
    m = _new(b)
    for z in (.72, -1.10):
        _poly(b, m, box((-E, E), (z - .09, z + .09)))
    for k in range(7):
        x = -1.56 + .52 * k
        t = 1.40 if k % 2 == 0 else 1.10
        _line(b, m, [(x, -1.74), (x, t)], .12), _poly(b, m, [(x - .15, t - .12), (x, t + .34), (x + .15, t - .12), (x, t - .26)])
        if k % 2:
            _dot(b, m, (x, -.18), .20), _dot(b, m, (x, -.18), .09, 0)
    b.put('raised', F(m) * inside(b))


def here_lies(b):
    """There is always one ready."""
    m = _new(b)
    P = lambda q, t: [(-q, -1.70), (-q, .62)] + [(q * math.cos(a), .62 + t * math.sin(a)) for a in L(math.pi, 0, 30)] + [(q, .62), (q, -1.70)]
    _poly(b, m, P(1.50, 1.06)), _poly(b, m, P(1.32, .88), 0), _poly(b, m, P(1.24, .80))
    b.put('raised', F(m))
    for t, z, s in (('HERE LIES', .60, .25), ('YOU', .10, .46), ('SHORTLY', -.40, .27), ('MIND THE EDGE', -1.24, .155)):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.02)


def bone_floor(b):
    """0011: filled in, floor by floor."""
    h, rng = np.zeros((b.h, b.w), np.float32), np.random.default_rng(49)
    for k in range(60):
        c, a, r = rng.uniform(-1.7, 1.7, 2), rng.uniform(0, math.pi), rng.uniform(.30, .52)
        d, n = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        e, o = _new(b), _new(b)
        for q, z, w in ((e, 1.0, .06), (o, 1.0, 0)):
            _line(b, q, [c - d * r, c + d * r], .11 + 2 * w)
            for s in (1, -1):
                for t in (1, -1):
                    _dot(b, q, c + d * r * s + n * .055 * t, .075 + w)
        h = np.where(o > 0, .55 + .45 * k / 60, np.where(e > 0, 0, h))
    b.put('raised', h * inside(b))


def skull_drum(b):
    """COL3A0: round every pillar. They have all got the same face, and it is somebody's."""
    m = _new(b)
    for z in (1.60, .56, -.56, -1.60):
        _poly(b, m, box((-E, E), (z - .09, z + .09)))
    for z in (1.08, 0, -1.08):
        for k in range(5):
            x = -1.44 + .72 * k + (.36 if z == 0 else 0)
            s = _new(b)
            _poly(b, s, C((x, z + .36), (x + .25, z + .27), (x + .28, z + .02), (x + .17, z - .12), (x + .14, z - .34), (x - .14, z - .34), (x - .17, z - .12), (x - .28, z + .02), (x - .25, z + .27)))
            for q in (1, -1):
                _dot(b, s, (x + q * .12, z + .03), .080, 0), _line(b, s, [(x + q * .05, z - .20), (x + q * .05, z - .33)], .025, on=0)
            _poly(b, s, [(x, z - .02), (x + .035, z - .12), (x - .035, z - .12)], 0)
            m = np.maximum(m, s)
    b.put('raised', F(m) * inside(b))


def knot_rope(b):
    """DB_0053: no ends. We have been along it."""
    h = np.zeros((b.h, b.w), np.float32)
    x = np.linspace(-2.0, 2.0, 160)
    for z0 in (1.12, 0, -1.12):
        T = [np.c_[x, z0 + .34 * np.sin(TAU * x / 1.6 + p)] for p in (0, TAU / 3, 2 * TAU / 3)]
        for i in range(0, 159, 3):
            for k in range(3):
                over = math.cos(1.5 * TAU * x[i] / 1.6 * 2 + k * TAU / 3) > 0
                if not over:
                    o = _new(b)
                    _line(b, o, T[k][i:i + 5], .15)
                    h = np.maximum(h, F(o) * .6)
        for i in range(0, 159, 3):
            for k in range(3):
                if math.cos(1.5 * TAU * x[i] / 1.6 * 2 + k * TAU / 3) > 0:
                    e, o = _new(b), _new(b)
                    _line(b, e, T[k][i:i + 5], .22), _line(b, o, T[k][max(0, i - 3):i + 7], .15)
                    h = np.where(o > 0, 1, np.where(e > 0, 0, h))
    m = _new(b)
    for z in (1.68, .56, -.56, -1.68):
        _poly(b, m, box((-E, E), (z - .045, z + .045)))
    b.put('raised', np.maximum(h, F(m)).astype(np.float32) * inside(b))


def lost_ghost(b):
    """CRED1: they signed the wall like this. All nine of them."""
    m = _new(b)
    _poly(b, m, C((0, 1.60), (.52, 1.40), (.72, .90), (.80, .20), (1.10, -.60), (1.24, -1.40), (.90, -1.10), (.62, -1.58), (.32, -1.14), (0, -1.66), (-.32, -1.14), (-.62, -1.58), (-.90, -1.10), (-1.24, -1.40), (-1.10, -.60), (-.80, .20), (-.72, .90), (-.52, 1.40)))
    for s in (1, -1):
        _poly(b, m, C((s * .12, .92), (s * .30, 1.12), (s * .46, .92), (s * .34, .62), (s * .18, .64)), 0)
        _line(b, m, S((s * .78, .30), (s * 1.20, .56), (s * 1.44, .30), (s * 1.50, -.10)), .26, .06)
    _poly(b, m, C((0, .46), (.16, .30), (.13, -.06), (0, -.18), (-.13, -.06), (-.16, .30)), 0)
    b.put('inlay', F(m))


def night_candles(b):
    """DB_0258: one for everybody. Count them, then count us."""
    m, l = _new(b), _new(b)
    H = (.50, -.10, .30, -.36, .12, .44, -.20)
    for k, t in enumerate(H):
        x = -1.41 + .47 * k
        _poly(b, m, [(x - .16, -1.36), (x - .15, t), (x - .08, t + .05), (x + .10, t - .02), (x + .15, t), (x + .17, -1.36)]), _line(b, m, [(x - .10, t - .02), (x - .11, t - .40)], .07, .10), _line(b, m, [(x, t), (x, t + .14)], .03)
        _poly(b, l, C((x, t + .74), (x + .10, t + .40), (x + .09, t + .20), (x, t + .13), (x - .09, t + .20), (x - .10, t + .40)))
    _poly(b, m, box((-E, E), (-1.60, -1.36)))
    b.put('raised', F(m)), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
BL, EM = (.20, .46, 1.0), (1.0, .42, .060)
SHEET = dict(rose_window=(rose_window, 'marble_ash', 0, dict(proud=(.050, .044, .038), stand=.17, **_l(BL))), twin_lancets=(twin_lancets, 'marble_moss', 0, dict(proud=(.070, .052, .036), stand=.17, **_l(EM))), hooded_one=(hooded_one, 'marble_moss', 0, dict(**OWN, **_l(BL))), corner_web=(corner_web, 'marble_night', 0, dict(proud=(.42, .43, .46), stand=.06)), yard_fence=(yard_fence, 'marble_ash', 0, dict(proud=(.036, .030, .026), polish=.7, stand=.17)), here_lies=(here_lies, 'marble_ash', 0, dict(**OWN, **_p(.018, .018, .020))),
             bone_floor=(bone_floor, 'coffin_oak', 0, dict(proud=(.30, .26, .20), stand=.17)), skull_drum=(skull_drum, 'marble_ash', 0, dict(**OWN)), knot_rope=(knot_rope, 'marble_moss', 0, dict(**OWN)), lost_ghost=(lost_ghost, 'marble_night', 0, _l(BL)), night_candles=(night_candles, 'coffin_oak', 0, dict(proud=(.52, .51, .46), stand=.15, **_l(BL))))
