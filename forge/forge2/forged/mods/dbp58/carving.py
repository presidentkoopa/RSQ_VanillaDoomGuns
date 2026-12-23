"""Stencilled, nailed up and shot at in DBP 58, Immortal Warfare. Drawn new; docs/mods/dbp58/KIT.md says which picture each came from."""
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


def eleven_times(b):
    """Whose town it is. Read down."""
    m = _new(b)
    for i in range(11):
        z = 1.44 - .285 * i
        b.words('OURS' if i % 2 == 0 else 'THEIRS', (0, z), .20, 'inlay', kind='plain', track=.06)
        if i < 10:
            _line(b, m, [(-.95, z - .02 + .03 * math.sin(i)), (.95, z + .02 - .03 * math.cos(i))], .055)
    b.put('inlay', F(m))


def bag_courses(b):
    """DBX_0095: nine high. It was eight, and then there was more town."""
    h = np.zeros((b.h, b.w), np.float32)
    for j in range(6):
        z = -1.46 + .58 * j
        for i in range(-2, 4):
            x = -1.0 + 1.06 * i + (.53 if j % 2 else 0)
            e, o, s = _new(b), _new(b), _new(b)
            Q = lambda k: C((x - .50 * k, z), (x - .44 * k, z + .24 * k), (x, z + .29 * k), (x + .44 * k, z + .24 * k), (x + .50 * k, z), (x + .44 * k, z - .24 * k), (x, z - .29 * k), (x - .44 * k, z - .24 * k))
            _poly(b, e, Q(1.08)), _poly(b, o, Q(1.0)), _line(b, s, [(x + .34, z + .20), (x + .36, z - .20)], .035)
            h = np.where(o > 0, 1 - .5 * F(s), np.where(e > 0, 0, h))
    b.put('raised', (h * inside(b)).astype(np.float32))


def jet_over(b):
    """CREDIT12: it goes over at noon. It has gone over at noon since before there were any."""
    m = _new(b)
    _poly(b, m, [(0, 1.70), (.12, 1.30), (.20, .62), (.34, .46), (1.52, -.46), (1.52, -.76), (.36, -.46), (.30, -.92), (.74, -1.34), (.74, -1.56), (.14, -1.38), (0, -1.56), (-.14, -1.38), (-.74, -1.56), (-.74, -1.34), (-.30, -.92), (-.36, -.46), (-1.52, -.76), (-1.52, -.46), (-.34, .46), (-.20, .62), (-.12, 1.30)])
    _poly(b, m, C((0, 1.12), (.075, .84), (.06, .52), (0, .42), (-.06, .52), (-.075, .84)), 0)
    for s in (1, -1):
        _line(b, m, [(s * .20, .30), (s * .20, -.90)], .03, on=0), _line(b, m, [(s * .52, .04), (s * 1.36, -.60)], .025, on=0)
    b.put('inlay', F(m))


def blast_wall(b):
    """DBX_0179: from the inside. There is no outside mark to match it."""
    m, rng = _new(b), np.random.default_rng(58)
    for j in range(8):
        for i in range(-1, 5):
            x, z = -1.74 + .87 * i + (.43 if j % 2 else 0), -1.74 + .435 * j
            c = np.array((x + .43, z + .215))
            d = np.hypot(*(c - (.10, .05)))
            if d < .78 + rng.uniform(-.14, .14):
                continue
            o = (c - (.10, .05)) / max(d, .1) * max(0, 1.5 - d) * .10
            a = rng.uniform(-.09, .09) * max(0, 1.7 - d)
            P = [(-.39, -.17), (.39, -.17), (.39, .17), (-.39, .17)]
            _poly(b, m, [(c[0] + o[0] + p * math.cos(a) - q * math.sin(a), c[1] + o[1] + p * math.sin(a) + q * math.cos(a)) for p, q in P])
    b.put('raised', F(m) * inside(b))


def kit_label(b):
    """DBX_0032: on every box. All the boxes are open."""
    m = _new(b)
    _poly(b, m, box((-1.62, 1.62), (1.18, 1.60))), _poly(b, m, box((-1.62, 1.62), (-1.60, -1.50)))
    b.words('RATION', (0, 1.39), .28, 'cut', kind='plain', track=.08)
    for t, z, s in (('MEAL, SOLDIER', .72, .23), ('SOLDIER, MEAL', .32, .23), ('BEST BEFORE', -.36, .24), ('DAWN', -.86, .42)):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.02)
    b.put('inlay', F(m) * (1 - np.clip(b.cut, 0, 1)))


def no_hands(b):
    """DBX_0067: it is always the same time in there, and it is not that one."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70), _dot(b, m, (0, 0), 1.50, 0, line=.045)
    for k in range(60):
        a = TAU * k / 60
        _line(b, l, [pol(1.30 if k % 5 else 1.20, a), pol(1.40, a)], .03 if k % 5 else .075)
    for k in range(12):
        a = TAU * (3 - (k + 1)) / 12
        b.words(str(k + 1), pol(.98, a), .24, 'inlay', kind='plain')
    _dot(b, m, (0, 0), .13, 0), _dot(b, m, (0, 0), .07)
    b.words('SOON', (0, .40), .16, 'inlay', kind='plain', track=.08)
    b.put('raised', F(m)), b.put('inlay', F(l))


def stop_or(b):
    """DBX_0094: the other half of the sign is on the other side of the road."""
    m = _new(b)
    R = lambda q: [pol(q, TAU * (k + .5) / 8) for k in range(8)]
    _poly(b, m, R(1.80)), _poly(b, m, R(1.66), 0), _poly(b, m, R(1.56))
    c = _new(b)
    for p, r in (((.92, .84), .13), ((-1.02, -.70), .11), ((.30, -1.18), .10)):
        _dot(b, c, p, r), _dot(b, m, p, r + .06, 0)
    b.put('inlay', F(m)), b.put('cut', F(c))
    q = b.inlay.copy()
    b.inlay[:] = 0
    b.words('STOP', (0, .16), .68, 'inlay', kind='plain', track=.02), b.words('OR DO NOT', (0, -.62), .25, 'inlay', kind='plain', track=.03)
    w = b.inlay.copy()
    b.inlay[:] = q * (1 - w)


def rug_square(b):
    """DBX_0050: the only thing in the house nobody has shot."""
    m, l = _new(b), _new(b)
    for q, w in ((1.66, .07), (1.24, .05)):
        for s in (1, -1):
            _line(b, l, [(-q, s * q), (q, s * q)], w), _line(b, l, [(s * q, -q), (s * q, q)], w)
    for k in range(11):
        x = -1.45 + .29 * k
        for p in ((x, 1.45), (x, -1.45), (1.45, x), (-1.45, x)):
            _poly(b, l, [(p[0] + .10, p[1]), (p[0], p[1] + .10), (p[0] - .10, p[1]), (p[0], p[1] - .10)])
    for r, on in ((1.10, 255), (.92, 0), (.80, 255), (.52, 0), (.36, 255), (.18, 0)):
        P = []
        n = 6
        for k in range(4 * n):
            t = k / n
            i, f = int(t), t - int(t)
            A = [(0, r), (r, 0), (0, -r), (-r, 0)]
            p = np.array(A[i]) * (1 - f) + np.array(A[(i + 1) % 4]) * f
            f2 = (k % n + 1) / n
            q = np.array(A[i]) * (1 - f2) + np.array(A[(i + 1) % 4]) * f2
            P += [tuple(p), (p[0], q[1]) if i % 2 == 0 else (q[0], p[1])]
        _poly(b, l, P, on)
    for s in (1, -1):
        for t in (1, -1):
            _poly(b, l, [(s * 1.10, t * .52), (s * 1.10, t * 1.10), (s * .52, t * 1.10)])
    b.put('inlay', F(l))


def tin_ribs(b):
    """DBX_0142: somebody lived under it. They are still paying for it."""
    m = _new(b)
    for x0, x1, z0, z1, a in ((-1.9, .5, -.10, 1.9, -7), (-.3, 1.95, -1.05, 1.0, 9), (-1.8, .4, -1.95, -.05, 4)):
        c = np.array(((x0 + x1) / 2, (z0 + z1) / 2))
        t = math.radians(a)
        R = lambda p: (c[0] + (p[0] - c[0]) * math.cos(t) - (p[1] - c[1]) * math.sin(t), c[1] + (p[0] - c[0]) * math.sin(t) + (p[1] - c[1]) * math.cos(t))
        _poly(b, m, [R(p) for p in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], 0)
        n = int((x1 - x0) / .19)
        for k in range(n):
            x = x0 + (x1 - x0) * (k + .5) / n
            _line(b, m, [R((x, z0 + .04)), R((x, z1 - .04))], .10)
        for x in (x0 + .3, x1 - .3):
            _dot(b, m, R((x, z1 - .22)), .055, 0)
    b.put('raised', F(m) * inside(b))


def two_tags(b):
    """Yours is the one underneath."""
    m = _new(b)
    for (x, z), a, w in (((.34, .34), -16, 0), ((-.26, -.40), 12, 1)):
        t = math.radians(a)
        R = lambda p, q: (x + p * math.cos(t) - q * math.sin(t), z + p * math.sin(t) + q * math.cos(t))
        T = lambda s: [R((p + (.58 if i < 13 else -.58)) * 1.0, q) for i, (p, q) in enumerate([(s * math.cos(u), s * math.sin(u)) for u in L(-math.pi / 2, math.pi / 2, 13)] + [(s * math.cos(u), s * math.sin(u)) for u in L(math.pi / 2, 1.5 * math.pi, 13)])]
        _poly(b, m, T(.70), 0), _poly(b, m, T(.62)), _poly(b, m, T(.53), 0), _poly(b, m, T(.49)), _dot(b, m, R(-.98, 0), .075, 0)
        if w:
            for k, (n0, n1) in enumerate(((-.70, .62), (-.70, .30), (-.70, .74), (-.70, .10))):
                q0 = n0
                while q0 < n1:
                    _line(b, m, [R(q0, .27 - .18 * k), R(min(n1, q0 + .10), .27 - .18 * k)], .055, on=0)
                    q0 += .19
    for P in (S((-1.25, -.50), (-1.62, .10), (-1.40, .80), (-.80, .62)), S((-.80, .62), (-.90, 1.2), (-.1, 1.62), (.9, 1.60))):
        for p in P[::2]:
            _dot(b, m, p, .055)
    b.put('raised', F(m) * inside(b))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
BK = (.030, .026, .024)
SHEET = dict(eleven_times=(eleven_times, 'town_biscuit', 0, _p(*BK)), bag_courses=(bag_courses, 'bag_cloth', 0, dict(**OWN)), jet_over=(jet_over, 'town_violet', 0, _p(.60, .58, .54)), blast_wall=(blast_wall, 'town_dust', 0, dict(**OWN)), kit_label=(kit_label, 'war_sand', 0, _p(*BK)), no_hands=(no_hands, 'war_olive', 0, dict(proud=(.62, .58, .48), stand=.12, **_p(*BK))),
             stop_or=(stop_or, 'town_dust', 0, _p(.44, .030, .020)), rug_square=(rug_square, 'old_rug', 0, _p(.480, .390, .240)), tin_ribs=(tin_ribs, 'shed_tin', 0, dict(**OWN)), two_tags=(two_tags, 'war_olive', 0, dict(proud=(.52, .52, .52), polish=.95, stand=.12)))
