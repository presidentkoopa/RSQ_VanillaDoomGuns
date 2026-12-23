"""Pressed into clay in Elementalism. Drawn new; docs/mods/elem/KIT.md says which picture each came from."""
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


def lit_one(b):
    """The first. She said she only wanted to see."""
    m, l = _new(b), _new(b)
    _poly(b, m, C((0, 1.72), (.10, 1.0), (.72, .52), (1.12, -.28), (.92, -1.10), (.38, -1.52), (0, -1.58), (-.46, -1.50), (-1.0, -1.04), (-1.10, -.36), (-.78, .16), (-.62, .74), (-.36, .42), (-.30, 1.06), (0, 1.72)))
    _poly(b, l, C((.10, .42), (.18, -.06), (.56, -.52), (.46, -1.06), (.06, -1.26), (-.42, -1.10), (-.56, -.66), (-.32, -.32), (-.18, .04), (.10, .42)))
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def filled_one(b):
    """The second. It is a long way down, and it is all his."""
    m = _new(b)
    for k in range(4):
        z = .95 - .72 * k
        X = L(-2, 2, 80)
        T = [(x, z + .22 * math.sin(3.6 * x + k * 1.3) + .10 * math.sin(7.2 * x + k)) for x in X]
        _poly(b, m, T + [(x, y - .20 - .07 * math.sin(3.6 * x + k * 1.3 + 1.2)) for x, y in T[::-1]])
    for x, z, r in ((-1.05, 1.52, .13), (-.65, 1.68, .08), (.82, 1.56, .10)):
        _dot(b, m, (x, z), r)
    b.put('inlay', F(m) * inside(b))


def planted_one(b):
    """The third. He put it in upside down. It did not mind."""
    m, l = _new(b), _new(b)

    def grow(p, a, r, w, n, s):
        q = pol(r, a, p)
        _line(b, m if s > 0 else l, [p, q], w, w * .7)
        if n:
            for d in (-.42, .10, .52) if n > 2 else (-.45, .45):
                grow(q, a + d, r * .70, w * .66, n - 1, s)
    grow((0, -.10), math.pi / 2, .58, .24, 4, 1), grow((0, -.30), -math.pi / 2, .42, .20, 3, -1)
    _line(b, m, [(-E, -.20), (E, -.20)], .06)
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l) * inside(b) * (1 - F(m)))


def empty_one(b):
    """The fourth. There is nothing on it. It is moving."""
    m = _new(b)
    for z, x0, r, s in ((.92, -1.70, .42, 1), (.28, -1.30, .30, -1), (-.36, -1.72, .52, -1), (-.02, -1.72, .22, 1)):
        x1 = .55 if r > .4 else (.95 if r > .25 else .1)
        c = (x1, z + s * r)
        P = [(x0, z), (x1, z)] + [pol(r * (1 - .13 * max(0, t - 2.4)), -s * math.pi / 2 + s * t, c) for t in L(.1, 4.6, 34)]
        _line(b, m, P, .135)
    b.put('inlay', F(m) * inside(b))


def drain_eye(b):
    """5TWIST3: it was a plughole. It got ideas."""
    m = _new(b)
    for k in range(7):
        a0 = TAU * k / 7
        o = [pol(.34 + 1.45 * t, a0 + 2.1 * t) for t in L(0, 1, 26)]
        i = [pol(.34 + 1.45 * t, a0 + 2.1 * t + .56 * (1 - t) ** .7 * (.35 + t)) for t in L(1, 0, 26)]
        _poly(b, m, o + i)
    _dot(b, m, (0, 0), .30, 0), _dot(b, m, (0, 0), .16)
    b.put('inlay', F(m) * inside(b))


def wire_beast(b):
    """WOLFW06: he is only lines. Do not stand between two of them."""
    m = _new(b)
    H = [(-.98, 1.72), (-.62, .98), (-.20, .82), (.20, .82), (.62, .98), (.98, 1.72), (1.12, .70), (1.30, .10), (.98, -.22), (.62, -.52), (.36, -1.42), (0, -1.66), (-.36, -1.42), (-.62, -.52), (-.98, -.22), (-1.30, .10), (-1.12, .70), (-.98, 1.72)]
    _line(b, m, H, .07)
    for s in (1, -1):
        for P in ([(.98, 1.72), (.80, .72), (.62, .98)], [(.80, .72), (1.12, .70)], [(.80, .72), (.20, .82)], [(.80, .72), (.72, .18), (1.30, .10)], [(.20, .82), (.26, .20), (.72, .18)], [(.26, .20), (.0, .02)], [(.72, .18), (.62, -.52), (.26, .20)], [(.26, .20), (.24, -.92), (.62, -.52)], [(.24, -.92), (.36, -1.42)], [(.24, -.92), (0, -1.08)]):
            _line(b, m, [(s * x, z) for x, z in P], .045)
        _poly(b, m, [(s * .34, .30), (s * .64, .44), (s * .60, .26)])
    _line(b, m, [(0, .82), (0, .02), (0, -1.08)], .045), _poly(b, m, [(-.22, -1.02), (.22, -1.02), (0, -1.26)]), _line(b, m, [(0, -1.2), (0, -1.66)], .045)
    b.put('inlay', F(m))


def mill_train(b):
    """gear1, gear2, Gear3: the river turns this one. This one turns the river."""
    m, l = _new(b), _new(b)

    def gear(c, r, n, t):
        P = []
        for k in range(n):
            for d, q in ((-.30, r - .20), (-.20, r), (.20, r), (.30, r - .20)):
                P.append(pol(q, TAU * (k + d) / n + t, c))
        _poly(b, m, P), _dot(b, m, c, r * .56, 0), _dot(b, m, c, r * .24)
        for k in range(4):
            _line(b, m, [c, pol(r * .62, TAU * k / 4 + t, c)], r * .16)
        _dot(b, l, c, r * .11)
    gear((-.72, .62), 1.06, 14, 0), gear((.90, -.34), .92, 12, .13), gear((-.62, -1.18), .62, 8, .2)
    b.put('raised', F(m) * inside(b) * (1 - F(l))), b.put('inlay', F(l))


def kiln_rings(b):
    """CLAYGEO3: done with a string, on a wet afternoon, by all four."""
    m = _new(b)
    for k in range(12):
        a = TAU * k / 12
        _dot(b, m, pol(.82, a), .82, line=.05)
    _dot(b, m, (0, 0), 1.66, line=.10), _dot(b, m, (0, 0), .20)
    b.put('inlay', F(m) * inside(b))


def four_ways(b):
    """The hub: each thinks that the other three are the door."""
    m, l = _new(b), _new(b)
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        c = pol(1.06, a)
        _dot(b, m, c, .62), _dot(b, m, c, .46, 0)
        _line(b, m, [pol(.30, a), pol(.48, a)], .14)
    _dot(b, m, (0, 0), .34), _dot(b, l, (0, 0), .17)
    c = pol(1.06, TAU / 8)
    _poly(b, l, C((c[0], c[1] + .34), (c[0] + .20, c[1] - .04), (c[0], c[1] - .28), (c[0] - .20, c[1] - .04), (c[0], c[1] + .34)))
    c = pol(1.06, TAU * 3 / 8)
    for d in (.14, -.12):
        _line(b, l, [(c[0] + x, c[1] + d + .07 * math.sin(11 * x)) for x in L(-.30, .30, 24)], .10)
    c = pol(1.06, TAU * 5 / 8)
    _poly(b, l, [(c[0] - .34, c[1] - .20), (c[0] - .08, c[1] + .24), (c[0] + .06, c[1] + .02), (c[0] + .14, c[1] + .12), (c[0] + .34, c[1] - .20)])
    c = pol(1.06, TAU * 7 / 8)
    _line(b, l, [pol(.05 + .045 * t, 1.9 * t, c) for t in L(0, 5.2, 50)], .085)
    b.put('raised', F(m)), b.put('inlay', F(l))


def not_fair(b):
    """Scratched in the clay under the fourth chair."""
    m = _new(b)
    for k, (t, s) in enumerate((('SHE GOT FIRE', .27), ('HE GOT THE SEA', .235), ('HE GOT TREES', .27), ('I GOT WEATHER', .25))):
        b.words(t, (0, 1.02 - .66 * k), s, 'inlay', kind='plain', track=.02)
    _line(b, m, [(-1.5, -1.42), (-.4, -1.36), (.5, -1.44), (1.45, -1.38)], .06)
    b.put('raised', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
EM, SE, LE, DU, WI = (1.0, .26, .012), (.012, .58, .84), (.24, .84, .03), (.42, .12, 1.0), (1.0, .015, .34)
SHEET = dict(lit_one=(lit_one, 'kiln_black', 0, dict(proud=(.480, .150, .022), polish=.4, stand=.20, **_l(EM))), filled_one=(filled_one, 'filled_marble', 0, _l(SE)), planted_one=(planted_one, 'planted_marble', 0, dict(**OWN, **_p(.030, .036, .010))), empty_one=(empty_one, 'empty_marble', 0, _p(.075, .085, .105)), drain_eye=(drain_eye, 'kiln_black', 0, _l(DU)), wire_beast=(wire_beast, 'stand_iron', 0, _l(WI)), mill_train=(mill_train, 'mill_wood', 0, dict(proud=(.34, .33, .31), polish=.7, stand=.18, **_l(SE))),
             kiln_rings=(kiln_rings, 'kiln_red', 0, _p(.075, .026, .014)), four_ways=(four_ways, 'kiln_pale', 0, dict(**OWN, **_l(LE))), not_fair=(not_fair, 'kiln_pale', 0, _p(.200, .085, .040)))
