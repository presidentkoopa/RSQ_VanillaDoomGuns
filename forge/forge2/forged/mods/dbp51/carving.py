"""Painted and cut for DBP 51, Deadly Ritual. Drawn new; docs/mods/dbp51/KIT.md says which picture each came from."""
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


def _wavy(b, m, top, bot, w, waves=3.5, amp=.10, c=0.0):
    """A blade that wriggles, from its shoulders (bot) up to its point (top)."""
    t = L(0, 1, 60)
    z = bot + (top - bot) * t
    q = amp * np.sin(TAU * waves * t) * (1 - t * .5)
    h = w * (1 - t) ** .55
    _poly(b, m, list(zip(c + q + h, z)) + list(zip(c + q - h, z))[::-1])


def sun_dagger(b):
    """DBX_0097: noon, once a year. They set the knife by it."""
    m, l = _new(b), _new(b)
    for k in range(16):
        a = TAU * k / 16
        r = 1.66 if k % 2 == 0 else 1.28
        _poly(b, l, [pol(.80, a - .15), pol(r, a + .05), pol(.80, a + .15)])
    _dot(b, l, (0, 0), .72), _dot(b, l, (0, 0), .60, 0)
    e = _new(b)
    _wavy(b, e, 1.36, -.32, .22), _poly(b, e, [(-.50, -.44), (0, -.24), (.50, -.44), (0, -.58)]), _poly(b, e, C((0, -.50), (.13, -.80), (.10, -1.10), (0, -1.24), (-.10, -1.10), (-.13, -.80)))
    g = _new(b)
    _wavy(b, g, 1.50, -.40, .32), _poly(b, g, [(-.62, -.44), (0, -.14), (.62, -.44), (0, -.68)]), _poly(b, g, C((0, -.44), (.22, -.80), (.20, -1.14), (0, -1.36), (-.20, -1.14), (-.22, -.80)))
    b.put('raised', F(e)), b.put('inlay', F(l) * (1 - F(g)))


def skull_dagger(b):
    """DBX_0098: the other half of the instructions."""
    m, l = _new(b), _new(b)
    _poly(b, l, C((0, 1.14), (.80, .96), (1.20, .34), (1.06, -.20), (.70, -.46), (.62, -.92), (0, -1.02), (-.62, -.92), (-.70, -.46), (-1.06, -.20), (-1.20, .34), (-.80, .96)))
    for s in (1, -1):
        _poly(b, l, C((s * .26, .02), (s * .50, .26), (s * .86, .14), (s * .80, -.22), (s * .44, -.30)), 0)
        _line(b, l, [(s * .16, -.62), (s * .16, -.98)], .05, on=0), _line(b, l, [(s * .40, -.62), (s * .38, -.94)], .05, on=0)
    _poly(b, l, [(0, -.16), (.13, -.44), (-.13, -.44)], 0), _line(b, l, [(-.58, -.76), (.58, -.76)], .04, on=0)
    g = _new(b)
    _poly(b, g, box((-.24, .24), (.34, 1.74))), _poly(b, g, box((-.62, .62), (.82, 1.14)))
    _wavy(b, m, .16, .96, .17, 1.5, .05), _poly(b, m, [(-.50, .98), (0, 1.10), (.50, .98), (0, .86)]), _poly(b, m, C((0, 1.04), (.13, 1.26), (.10, 1.52), (0, 1.66), (-.10, 1.52), (-.13, 1.26)))
    for s in (1, -1):
        for k in range(3):
            P = S((s * (1.36 + .10 * k), .9 - .8 * k), (s * (1.60 - .06 * k), .6 - .8 * k), (s * (1.40 + .06 * k), .25 - .8 * k))
            for i, (a, d) in enumerate(zip(P, P[1:])):
                _line(b, l, [a, d], .14 * (1 - .8 * i / len(P)))
    b.put('inlay', F(l) * (1 - F(g))), b.put('raised', F(m))


def grin_mask(b):
    """DBX_0099: put it on and it is somebody else's turn to be afraid."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for s in (1, -1):
        _dot(b, l, (s * .74, .62), .44), _dot(b, l, (s * .74, .62), .30, 0), _dot(b, l, (s * .70, .58), .17)
        for k in range(4):
            r = .58 + .15 * k
            _line(b, l, [(s * .74 + r * math.cos(a), .62 + r * math.sin(a)) for a in L(.35 * math.pi, .95 * math.pi, 14)] if s < 0 else [(s * .74 + r * math.cos(a), .62 + r * math.sin(a)) for a in L(.65 * math.pi, .05 * math.pi, 14)], .075)
        _poly(b, l, C((s * .08, .04), (s * .36, .10), (s * .42, -.16), (s * .22, -.24), (s * .06, -.14)))
        _line(b, l, S((s * 1.62, .10), (s * 1.28, -.10), (s * 1.34, -.60), (s * 1.62, -.84)), .12)
        for k in range(3):
            _line(b, l, [(s * (1.64), -1.10 - .22 * k), (s * (1.36 + .0 * k), -1.10 - .22 * k)], .10)
    _poly(b, l, C((-1.14, -.42), (0, -.34), (1.14, -.42), (1.10, -1.20), (0, -1.40), (-1.10, -1.20)))
    _poly(b, l, C((-.98, -.54), (0, -.48), (.98, -.54), (.94, -1.10), (0, -1.26), (-.94, -1.10)), 0)
    for k in range(7):
        x = -.78 + .26 * k
        _poly(b, l, [(x - .11, -.50), (x + .11, -.50), (x, -.84)]), _poly(b, l, [(x - .11 + .13, -1.24 + .05 * abs(x)), (x + .11 + .13, -1.24 + .05 * abs(x)), (x + .13, -.92)]) if k < 6 else None
    _poly(b, l, [(0, 1.62), (.16, 1.30), (0, .98), (-.16, 1.30)])
    b.put('inlay', F(l) * inside(b))


def maze_floor(b):
    """DBX_0087: there is a way through. It was filled in."""
    rng = np.random.default_rng(51)
    n, m = 8, _new(b)
    s = 2 * 1.66 / n
    seen, st = {(0, 0)}, [(0, 0)]
    P = lambda i, j: (-1.66 + s * (i + .5), -1.66 + s * (j + .5))
    while st:
        i, j = st[-1]
        o = [(i + a, j + c) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + a < n and 0 <= j + c < n and (i + a, j + c) not in seen]
        if not o:
            st.pop()
            continue
        q = o[rng.integers(len(o))]
        _line(b, m, [P(i, j), P(*q)], .20), seen.add(q), st.append(q)
    b.put('raised', F(m))


def snake_mortar(b):
    """S4: the stones do not touch each other at all."""
    m, l = _new(b), _new(b)
    X, Z = (-1.74, -.72, .30, 1.10, 1.74), (-1.74, -.86, .10, .96, 1.74)
    for i in range(4):
        for j in range(4):
            c = .12 + .04 * ((i * 3 + j) % 3)
            _poly(b, m, cham(X[i] + .13, X[i + 1] - .13, Z[j] + .13, Z[j + 1] - .13, c))
    G = _new(b)
    for P in (S((-1.9, .96), (-.9, 1.04), (-.72, .5), (-.66, .10), (.10, .02), (.30, -.5), (.40, -.86), (1.2, -.80), (1.9, -.92)), S((.30, 1.9), (.24, 1.2), (.60, .92), (1.10, .80), (1.16, .2), (1.9, .10)), S((-1.9, -.80), (-1.0, -.90), (-.72, -1.2), (-.76, -1.9))):
        _line(b, G, P, .36), _line(b, l, P, .25)
        for k in range(3, len(P) - 2, 3):
            _dot(b, l, P[k], .045, 0)
    b.put('raised', F(m) * (1 - F(G))), b.put('inlay', F(l) * inside(b))


def spiral_cut(b):
    """DBX_0103: start in the middle. They did."""
    m = _new(b)
    for k in range(9):
        r = 1.64 - .185 * k
        a0 = .9 * k
        _line(b, m, [pol(r, a) for a in L(a0, a0 + TAU * .84, 70)], .10)
        _line(b, m, [pol(r, a0), pol(max(.02, r - .185), a0 - .05)], .10) if k < 8 else None
    b.put('cut', F(m))


def three_ways(b):
    """DBX_0112: left, up, right. Down is not on the sign."""
    m = _new(b)
    for (x, z), a in (((-1.0, .56), 180), ((0, .72), 90), ((1.0, .56), 0)):
        t = math.radians(a)
        d, n = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t)))
        c = np.array((x, z))
        _poly(b, m, [c + d * .56, c + n * .42, c + n * .17, c - d * .54 + n * .17, c - d * .54 - n * .17, c - n * .17, c - n * .42])
    for k in range(7):
        _poly(b, m, box((-1.55 + .46 * k, -1.21 + .46 * k), (-1.42, -1.20)))
    b.put('cut', F(m)), b.words('NOT DOWN', (0, -.52), .33, 'cut', kind='plain', track=.05)


def red_hands(b):
    """MIDBLOD1: seven people have touched this. The eighth is you."""
    m, rng = _new(b), np.random.default_rng(7)
    for (x, z), a, k in (((-.96, .96), 12, 1.0), ((.36, 1.16), -14, .86), ((1.18, .30), -30, .92), ((-.24, .02), 4, 1.08), ((-1.22, -.52), 24, .84), ((.70, -.74), -10, 1.0), ((-.42, -1.28), 8, .8)):
        t = math.radians(a)
        q = lambda u, w: (x + k * (u * math.cos(t) - w * math.sin(t)), z + k * (u * math.sin(t) + w * math.cos(t)))
        _poly(b, m, C(q(-.18, -.22), q(.16, -.24), q(.22, .02), q(.18, .14), q(-.18, .14), q(-.22, 0)))
        for u, w, e in ((-.15, .42, -.20), (-.05, .52, -.06), (.06, .50, .08), (.16, .40, .22)):
            _line(b, m, [q(u, .12), q(e, w)], .085 * k)
        _line(b, m, [q(-.16, -.10), q(-.40, .12)], .095 * k)
        for u in (-.1, .08):
            l = rng.uniform(.1, .6)
            _line(b, m, [q(u, -.18), (q(u, -.18)[0], q(u, -.18)[1] - l)], .05, .02), _dot(b, m, (q(u, -.18)[0], q(u, -.18)[1] - l), .03)
    b.put('inlay', F(m) * inside(b))


def jade_scroll(b):
    """DBX_0061: bands. Every band is a different year, and they are getting closer together."""
    m, l = _new(b), _new(b)
    z = 1.66
    for k, t in enumerate((.62, .54, .46, .38, .31, .25, .20, .16, .13)):
        _poly(b, l, box((-E, E), (z - .07, z)))
        n = int(3.48 / (t * .9))
        for i in range(n):
            x = -1.74 + 3.48 * (i + .5) / n
            c, r = z - .07 - (t - .07) / 2, (t - .07) * .36
            if k % 3 == 0:
                _poly(b, m, [(x, c + r), (x + r, c), (x, c - r), (x - r, c)])
            elif k % 3 == 1:
                _dot(b, m, (x, c), r)
            else:
                _poly(b, m, [(x - r, c - r), (x + r, c - r), (x, c + r)])
        z -= t
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l))


def frond_print(b):
    """DBX_0092: pressed into the wall while it was wet. The wall has never been wet."""
    m = _new(b)
    for x0, a0, l0 in ((0, 90, 2.9), (-.30, 122, 2.5), (.30, 58, 2.5), (-.42, 152, 1.9), (.42, 28, 1.9)):
        a = math.radians(a0)
        P = S((x0 * .6, -1.62), (x0 * .6 + math.cos(a) * l0 * .5, -1.62 + math.sin(a) * l0 * .62), (x0 * .6 + math.cos(a) * l0 * 1.0, -1.62 + math.sin(a) * l0 * .92 + (0 if abs(a0 - 90) < 9 else -.25)))
        _line(b, m, P, .06, .03)
        for k in range(4, len(P) - 1, 1):
            d = P[k + 1] - P[k]
            d = d / np.linalg.norm(d)
            t = k / len(P)
            for s in (1, -1):
                n = np.array((-d[1], d[0])) * s
                e = P[k] + (d * .75 + n) * .42 * math.sin(math.pi * min(1, .12 + t * .95))
                w = np.array((-(e - P[k])[1], (e - P[k])[0]))
                w = w / max(np.linalg.norm(w), 1e-6) * .045
                h = (P[k] + e) / 2
                _poly(b, m, [P[k], h + w, e, h - w])
    b.put('cut', F(m) * inside(b))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
ORG = (.70, .24, .022)
SHEET = dict(sun_dagger=(sun_dagger, 'jade_deep', 0, dict(proud=(.52, .52, .54), polish=.95, stand=.17, **_p(*ORG))), skull_dagger=(skull_dagger, 'jade_deep', 0, dict(proud=(.52, .52, .54), polish=.95, stand=.17, **_p(*ORG))), grin_mask=(grin_mask, 'jade_wall', 0, _p(*ORG)), maze_floor=(maze_floor, 'river_brown', 0, dict(**OWN)), snake_mortar=(snake_mortar, 'river_grey', 0, dict(**OWN, **_p(.40, .040, .014))), spiral_cut=(spiral_cut, 'jade_wall', 0, {}),
             three_ways=(three_ways, 'temple_teak', 0, {}), red_hands=(red_hands, 'river_grey', 0, _p(.240, .008, .008)), jade_scroll=(jade_scroll, 'jade_wall', 0, dict(**OWN, **_p(*ORG))), frond_print=(frond_print, 'river_brown', 0, {}))
