"""Stamped, stencilled and lit up in Dimension Zero. Drawn new; docs/mods/dimzero/KIT.md says which picture each came from."""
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


def _bolts(b, m, r=.09, d=1.56):
    for x in (d, -d):
        for z in (d, -d):
            _dot(b, m, (x, z), r)


def grid_eye(b):
    """KLITE1G: green is your shift. It has been green since you came."""
    m, l = _new(b), _new(b)
    _dot(b, l, (0, 0), 1.36)
    for k in range(-2, 3):
        w = math.sqrt(1.36 ** 2 - (.46 * k) ** 2)
        _line(b, l, [(-w, .46 * k), (w, .46 * k)], .075, on=0), _line(b, l, [(.46 * k, -w), (.46 * k, w)], .075, on=0)
    _dot(b, m, (0, 0), 1.60), _dot(b, m, (0, 0), 1.42, 0), _bolts(b, m)
    b.put('raised', F(m)), b.put('inlay', F(l))


def three_bends(b):
    """KPIPE1C: in, round, and out by the way it came."""
    m = _new(b)
    for k in range(3):
        r = .80 + .98 * k
        c = (1.90, -1.90)
        P = [(2.4, c[1] + r)] + [pol(r, a, c) for a in L(math.pi / 2, math.pi, 24)] + [(c[0] - r, -2.4)]
        _line(b, m, P, .66)
    for k in range(3):
        r = .80 + .98 * k
        _line(b, m, [pol(r, a, (1.90, -1.90)) for a in L(math.pi * .60, math.pi * .88, 14)], .12, on=140)
    s = _new(b)
    for a in (.52, .98):
        _line(b, s, [pol(q, math.pi * a, (1.90, -1.90)) for q in (.36, 3.22)], .22)
    b.put('raised', F(np.maximum((m > 0) * np.where(m == 140, 160, 215), s)) * inside(b))


def small_print(b):
    """CRUSH, KILLALL, RELEASE: the three buttons. This is the fourth."""
    m = _new(b)
    _poly(b, m, box((-E, E), (-1.12, 1.12)))
    for x in (1.48, -1.48):
        for z in (.88, -.88):
            _dot(b, m, (x, z), .10, 0)
    b.words('ARE YOU', (0, .42), .40, 'inlay', kind='plain', track=.04)
    b.words('SURE', (0, -.40), .56, 'inlay', kind='plain', track=.06)
    b.put('raised', F(m))


def trace_low(b):
    """KCOM9: nothing. Nothing. Nothing. That."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(4)
    _poly(b, m, box((-E, E), (-1.45, 1.45))), _poly(b, m, box((-1.42, 1.42), (-1.18, 1.18)), 0)
    for x in L(-1.05, 1.05, 4):
        _line(b, l, [(x, -1.08), (x, 1.08)], .02)
    for z in (-.7, 0, .7):
        _line(b, l, [(-1.32, z), (1.32, z)], .02)
    X = L(-1.32, 1.32, 90)
    Y = -.45 + .06 * rng.normal(0, 1, 90)
    for i, h in ((58, .35), (60, 1.35), (62, -.38), (64, .8), (66, -.2)):
        Y[i] += h
    _line(b, l, list(zip(X, Y)), .06)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def bright_loom(b):
    """KWIRE5: every one of these was somebody's afternoon."""
    m, rng = _new(b), np.random.default_rng(12)
    for k in range(17):
        x = -1.72 + .215 * k
        z, P = 1.9, [(x, 1.9)]
        while z > -1.9:
            z -= rng.uniform(.25, .8)
            P.append((x, z))
            if rng.random() < .55:
                x2 = -1.72 + .215 * np.clip(k + rng.choice((-1, 1)), 0, 16)
                if rng.random() < .5:
                    _line(b, m, [(x, z), (x2, z)], .07)
            if rng.random() < .22:
                z -= .16
                _line(b, m, P, .075)
                P = [(x, z)]
        if len(P) > 1:
            _line(b, m, P, .075)
        for _ in range(2):
            _dot(b, m, (x, rng.uniform(-1.6, 1.6)), .085)
    b.put('inlay', F(m) * inside(b))


def dock_none(b):
    """KSIGN01."""
    m = _new(b)
    _poly(b, m, box((-E, E), (-1.0, 1.0))), _poly(b, m, box((-1.60, 1.60), (-.84, .84)), 0)
    b.words('LOADING DOCK', (0, .42), .235, 'inlay', kind='plain', track=.03)
    b.words('0', (-1.0, -.32), .62, 'inlay', kind='plain')
    b.words('THERE IS', (.42, -.16), .20, 'inlay', kind='plain', track=.03), b.words('NO BOAT', (.42, -.50), .20, 'inlay', kind='plain', track=.03)
    b.put('raised', F(m))


def gone_sun(b):
    """TRAM_FT: ten minutes, once a day, if you stand on the crate."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-1.62, 1.62))), _poly(b, m, box((-1.50, 1.50), (-1.40, 1.40)), 0)
    e = _new(b)
    _dot(b, e, (.30, -.05), .56), _poly(b, e, box((-2, 2), (-2, -.12)), 0)
    l = np.maximum(l, e)
    for k in range(7):
        z, w = -.28 - .16 * k, .60 - .05 * k + .16 * (k % 2)
        _line(b, l, [(.30 - w, z), (.30 + w * .8, z)], .055)
    h = _new(b)
    _poly(b, h, [(-1.5, -.12), (-1.5, .62), (-1.12, .95), (-.86, .70), (-.62, .80), (-.10, .10), (.02, -.12)]), _poly(b, h, [(1.5, -.12), (1.5, .50), (1.22, .66), (.92, .20), (.70, -.12)])
    for k in range(3):
        _line(b, l, [(-.95 + .5 * k, 1.12 - .13 * (k % 2)), (-.25 + .55 * k, 1.12 - .13 * (k % 2))], .05)
    b.put('raised', np.maximum(F(m), F(h) * .55)), b.put('inlay', F(l) * (1 - F(m)) * (1 - F(h)))


def leaf_down(b):
    """TR02A0: swept on Mondays. It has not been Monday."""
    m, rng = _new(b), np.random.default_rng(10)
    for c, a, s in (((-.95, 1.05), 28, .82), ((.85, .55), -38, .95), ((-.62, -.72), 118, .92), ((.95, -1.18), 200, .66), ((.02, 1.48), 80, .40), ((-1.45, -.05), 160, .40), ((.22, -.18), 250, .38), ((-1.42, -1.50), 30, .40)):
        t = math.radians(a)
        rot = lambda p: (c[0] + s * (p[0] * math.cos(t) - p[1] * math.sin(t)), c[1] + s * (p[0] * math.sin(t) + p[1] * math.cos(t)))
        H = [(0, -.62), (.10, -.50), (.52, -.50), (.44, -.24), (.74, -.02), (.50, .10), (.54, .40), (.26, .34), (0, .86)]
        _poly(b, m, [rot(p) for p in H + [(-x, z) for x, z in H[::-1]]])
        _line(b, m, [rot((0, -.56)), rot((.05, -.98))], .07 * s)
        _line(b, m, [rot((0, -.5)), rot((0, .62))], .05 * s, on=0)
        for q in (1, -1):
            _line(b, m, [rot((0, -.30)), rot((q * .40, .02))], .04 * s, on=0), _line(b, m, [rot((0, .02)), rot((q * .30, .26))], .035 * s, on=0)
    b.put('inlay', F(m) * inside(b))


def slat_eyes(b):
    """KVENT2: we do not open that one."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E))), _poly(b, m, box((-1.40, 1.40), (-1.40, 1.40)), 0)
    for k in range(7):
        z = 1.20 - .40 * k
        _poly(b, m, [(-1.42, z + .10), (1.42, z + .10), (1.42, z - .10), (-1.42, z - .10)], 170)
    g = _new(b)
    for c, r in (((-.42, -.20), .15), ((.02, -.20), .15), ((.86, .60), .09), ((1.12, .60), .09)):
        _dot(b, g, c, r)
        _line(b, g, [(c[0], c[1] - r), (c[0], c[1] + r)], .05, on=0)
    b.put('raised', np.where(m > 200, 1.0, np.where(m > 100, .62, 0)).astype(np.float32)), b.put('inlay', F(g) * (m < 100))


def warn_two(b):
    """KDOOR9: it opens towards you. Then it opens."""
    m = _new(b)
    for s in (1, -1):
        for k in range(4):
            x = .14 + .44 * k
            _poly(b, m, [(s * x, 1.72), (s * (x + .26), 1.72), (s * (x + .26 + .62), .10), (s * (x + .26), -1.72), (s * x, -1.72), (s * (x + .62), .10)])
    _poly(b, m, box((-.05, .05), (-1.9, 1.9)), 0)
    b.put('inlay', F(m) * inside(b))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
GR, RD, YE, BL = (.05, .92, .08), (1.0, .035, .02), (1.0, .58, .02), (.05, .14, 1.0)
SHEET = dict(grid_eye=(grid_eye, 'works_brown', 0, dict(**OWN, **_l(GR))), three_bends=(three_bends, 'works_olive', 0, dict(proud=(.045, .200, .180), polish=.35, stand=.22)), small_print=(small_print, 'works_brown', 0, dict(proud=(.40, .40, .40), polish=.85, stand=.14, **_p(.62, .016, .010))), trace_low=(trace_low, 'works_silver', 0, dict(**OWN, **_l(RD))), bright_loom=(bright_loom, 'works_olive', 0, _p(.44, .47, .62)), dock_none=(dock_none, 'works_brown', 0, dict(**OWN, **_l(YE))),
             gone_sun=(gone_sun, 'works_brown', 0, dict(**OWN, **_l((1.0, .30, .03)))), leaf_down=(leaf_down, 'hex_cobble', 0, _p(.50, .17, .02)), slat_eyes=(slat_eyes, 'works_silver', 0, dict(**OWN, **_l(GR))), warn_two=(warn_two, 'works_silver', 0, _p(.10, .10, .11)))
