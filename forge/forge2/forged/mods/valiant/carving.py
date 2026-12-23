"""What Valiant puts on its walls. Drawn new; docs/mods/valiant/KIT.md says which picture each came from."""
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
cham = lambda x0, x1, z0, z1, c: [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]


def bio(b, m, s=1.0, c=(0, 0)):
    """The sign on the title. Three rings that do not close, one that does."""
    p = lambda r, a: (c[0] + s * r * math.cos(a), c[1] + s * r * math.sin(a))
    A = [math.pi / 2 + TAU * k / 3 for k in range(3)]
    for a in A:
        _dot(b, m, p(.62, a), .72 * s)
    for a in A:
        _dot(b, m, p(.76, a), .545 * s, 0)
    for a in A:
        _line(b, m, [p(1.05, a), p(1.6, a)], .20 * s, on=0)
        _line(b, m, [p(0, a), p(.40, a)], .10 * s, on=0)
    _dot(b, m, c, .17 * s, 0)
    t = L(0, TAU, 73)
    g = _new(b)
    for a in A:
        q = L(a + math.pi / 3 - .43, a + math.pi / 3 + .43, 14)
        _line(b, g, [p(.62, u) for u in q], .15 * s)
    m[:] = np.maximum(m, g)


def biohazard(b):
    m = _new(b)
    bio(b, m, 1.24, (0, -.10))
    b.put('inlay', F(m))


D = {'0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110', '2': '01110 10001 00001 00110 01000 10000 11111', '3': '01110 10001 00001 00110 00001 10001 01110', '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110', '6': '01110 10000 11110 10001 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000', '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00001 01110'}


def count_down(b, n='07'):
    """COUNT07: it starts at ten."""
    m, l = _new(b), _new(b)
    for k, ch in enumerate(n):
        cx = -.86 + 1.72 * k
        _poly(b, m, cham(cx - .82, cx + .82, -1.16, 1.16, .14)), _poly(b, m, cham(cx - .70, cx + .70, -1.04, 1.04, .10), 0)
        for r, row in enumerate(D[ch].split()):
            for q, bit in enumerate(row):
                p = (cx - .50 + .25 * q, .82 - .273 * r)
                _dot(b, l, p, .105 if bit == '1' else .03)
    b.put('raised', F(m)), b.put('inlay', F(l))


def hatch_x(b):
    """ESDOOR01: four blue corners and a bolt in the middle. It turns, and then it opens."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-E, E, -E, E, .24))
    for s in (1, -1):
        _poly(b, m, [(s * .62, 1.52), (s * 1.38, 1.52), (s * 1.52, 1.38), (s * 1.52, .62), (s * 1.18, .62), (s * .62, 1.18)], 0), _poly(b, m, [(s * .62, -1.52), (s * 1.38, -1.52), (s * 1.52, -1.38), (s * 1.52, -.62), (s * 1.18, -.62), (s * .62, -1.18)], 0)
        for t in (1, -1):
            _poly(b, l, [(s * .72, t * 1.42), (s * 1.34, t * 1.42), (s * 1.42, t * 1.34), (s * 1.42, t * .72), (s * 1.22, t * .72), (s * .72, t * 1.22)])
    H = lambda r: [(r * math.cos(TAU * k / 6), r * math.sin(TAU * k / 6)) for k in range(6)]
    _poly(b, m, H(.70), 0), _poly(b, m, H(.58)), _poly(b, m, H(.30), 0), _poly(b, l, H(.22))
    for k in range(4):
        a = TAU * k / 4
        for q in (-.17, 0, .17):
            d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            _line(b, m, [(d[0] * .92 + n[0] * q, d[1] * .92 + n[1] * q), (d[0] * 1.5 + n[0] * q, d[1] * 1.5 + n[1] * q)], .05, on=0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def heart_line(b):
    """LIT5: still going."""
    m, g = _new(b), _new(b)
    for q in L(-1.5, 1.5, 9):
        _line(b, g, [(q, -1.5), (q, 1.5)], .022), _line(b, g, [(-1.5, q), (1.5, q)], .022)
    P = [(-1.6, 0), (-1.05, 0), (-.92, .16), (-.78, 0), (-.62, -.16), (-.42, 1.22), (-.18, -1.05), (.0, .22), (.14, 0), (.55, 0), (.72, .26), (.90, 0), (1.6, 0)]
    _line(b, m, P, .10)
    b.put('cut', F(g) * (1 - F(m)) * .6), b.put('inlay', F(m))


def ring_gate(b):
    """SAWRGAT: a lens on its end. You go in small."""
    m = _new(b)
    for k, (r, w) in enumerate(((1.62, .17), (1.28, .10), (1.02, .20), (.70, .07), (.52, .15), (.26, .06))):
        P = [(r * .62 * math.cos(t) + .10 * (1 - r / 1.62) * 1.5, r * math.sin(t)) for t in L(.35 * k, .35 * k + TAU * (.86 if k % 2 else 1), 80)]
        _line(b, m, P, w)
    _poly(b, m, C((.15, .17), (.23, 0), (.15, -.17), (.07, 0)))
    b.put('inlay', F(m))


def map_grid(b):
    """SAWSEC81: where you are is not marked."""
    m, l = _new(b), _new(b)
    for q in L(-1.5, 1.5, 7):
        _line(b, m, [(q, -1.5), (q, 1.5)], .03), _line(b, m, [(-1.5, q), (1.5, q)], .03)
    P = [(-1.25, -1.0), (-1.25, -.25), (-.5, -.25), (-.5, .75), (.25, .75), (.25, 1.25), (1.25, 1.25), (1.25, .25), (.75, .25), (.75, -.75), (-.25, -.75), (-.25, -1.25), (-1.0, -1.25), (-1.25, -1.0)]
    _line(b, m, P, .11)
    for a, c in (((-.5, .25), (.25, .25)), ((.25, .75), (.25, .5)), ((.25, .25), (.25, -.3)), ((1.25, .75), (.75, .75))):
        _line(b, m, [a, c], .08)
    b.put('inlay', F(m))


def tank_man(b):
    """TUBEB2: somebody is in. Knock."""
    m, l, d = _new(b), _new(b), _new(b)
    _poly(b, m, box((-1.30, 1.30), (-E, E))), _poly(b, m, box((-1.06, 1.06), (-1.42, 1.42)), 0), _poly(b, l, box((-1.0, 1.0), (-1.36, 1.36)))
    for z in (-1.56, 1.56):
        for x in L(-1.05, 1.05, 6):
            _dot(b, m, (x, z), .06, 0)
    for s in (1, -1):
        _poly(b, d, C((s * .02, .70), (s * .22, .72), (s * .52, .60), (s * .60, .22), (s * .66, -.22), (s * .56, -.42), (s * .46, -.20), (s * .40, .16), (s * .34, -.10), (s * .40, -.62), (s * .34, -1.10), (s * .46, -1.26), (s * .16, -1.26), (s * .14, -.70), (s * .02, -.30)))
        _poly(b, d, C((s * .10, 1.06), (s * .30, 1.10), (s * .40, 1.26), (s * .36, 1.04), (s * .22, .94)))
    _dot(b, d, (0, .92), .20), _poly(b, d, box((-.2, .2), (-.2, .7)))
    g = _new(b)
    for x, w in ((-.86, .05), (.74, .12), (.90, .04)):
        _poly(b, g, box((x - w, x + w), (-1.36, 1.36)))
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(d)) * (1 - .0 * F(g)))


def small_print(b):
    """NUKEPOIS: a triangle, upside down, yellow. There is one near every thing you should not have opened."""
    m, l = _new(b), _new(b)
    T = lambda k, o=0: [(-1.62 * k, 1.12 * k + o), (1.62 * k, 1.12 * k + o), (1.40 * k, .74 * k + o), (.22 * k, -1.52 * k + o), (-.22 * k, -1.52 * k + o), (-1.40 * k, .74 * k + o)]
    _poly(b, l, T(1.0)), _poly(b, l, T(.90, .02), 0), _poly(b, l, T(.85, .025))
    bio(b, t := _new(b), .54, (0, .12))
    _poly(b, t, box((-1.10, 1.10), (.80, .90)))
    b.put('inlay', F(l) * (1 - F(t)))


def lamp_grid(b):
    """FLITE, SILVER2: how to say 'look here' and 'do not look here' with the same lamp."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-E, E, -E, E, .12))
    for i in range(4):
        for j in range(3):
            x, z = -1.14 + .76 * i, 1.06 - 1.06 * j
            _poly(b, m, cham(x - .27, x + .27, z - .43, z + .43, .06), 0), _poly(b, l, cham(x - .20, x + .20, z - .36, z + .36, .04))
    b.put('raised', F(m)), b.put('inlay', F(l))


def way_x(b):
    """SAWEXIT: this one is the exit. The X means yes."""
    m = _new(b)
    for s in (1, -1):
        _poly(b, m, [(s * -1.52, 1.52), (s * -.86, 1.52), (s * 1.52, -1.52), (s * .86, -1.52)])
    b.put('inlay', F(m))


def pinned(b):
    """CGMTSK03, CGFLSH00: closed. Badly."""
    r, l = _new(b), _new(b)
    P = np.array(S((-.12, E), (.14, .9), (-.10, .1), (.12, -.8), (-.06, -E)))
    for s in (1, -1):
        _poly(b, l, [*(P + (s * .10, 0)), *P[::-1]])
    for k, z in enumerate(L(-1.5, 1.5, 11)):
        x = np.interp(z, P[::-1, 1], P[::-1, 0])
        q = .13 * (-1) ** k
        _line(b, r, [(x - .52 - .05 * (k % 3), z + q), (x, z), (x + .54, z - q + .04)], .075)
        for s in (1, -1):
            _dot(b, r, (x + s * (.55 + .02 * (k % 3)), z - s * q), .075)
    for x in (-1.35, 1.35):
        for z in (-1.3, -.45, .45, 1.3):
            _dot(b, r, (x, z), .11)
    b.put('raised', F(r)), b.put('inlay', F(l) * (1 - F(r)))


def trace_wall(b):
    """COMPOHSO: a chip the size of a house, and all the roads go to it."""
    m, l = _new(b), _new(b)
    _poly(b, l, box((-1.62, -.40), (.36, 1.62)))
    for k in range(5):
        q = .50 + .235 * k
        x = .25 + .30 * k
        _line(b, m, [(-.36, q), (x, q), (x, -.30 - .28 * k), (1.62, -.30 - .28 * k)] if k < 4 else [(-.36, q), (1.62, q)], .10)
        u = -1.50 + .24 * k
        _line(b, m, [(u, .32), (u, -.32 - .27 * (4 - k)), (-1.62 if k < 2 else -.30 + .10 * k, -.32 - .27 * (4 - k))], .10)
        if k > 1:
            _dot(b, m, (-.30 + .10 * k, -.32 - .27 * (4 - k)), .11)
    b.put('raised', F(m)), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.15)
SHEET = dict(biohazard=(biohazard, 'blood_marble', 0, _p(.70, .71, .73)), count_down=(count_down, 'lab_dark', 0, dict(**OWN, **_l((1.0, .025, .015)))), hatch_x=(hatch_x, 'lab_steel', 0, dict(**OWN, **_p(.012, .024, .300))), heart_line=(heart_line, 'goth_iron', 0, _l((1.0, .030, .020))), ring_gate=(ring_gate, 'goth_iron', 0, _l((.90, .014, .012))), map_grid=(map_grid, 'lab_dark', 0, _l((.10, .82, .16))),
             tank_man=(tank_man, 'lab_steel', 0, dict(**OWN, **_l((.040, .085, 1.0)))), small_print=(small_print, 'panel_moss', 0, _p(.86, .54, .030)), lamp_grid=(lamp_grid, 'lab_steel', 0, dict(**OWN, **_l((1.0, .27, .014)))), way_x=(way_x, 'goth_iron', 0, _p(.56, .014, .012)), pinned=(pinned, 'graft_skin', 0, dict(proud=(.58, .58, .60), polish=1.2, stand=.12, **_p(.200, .004, .006))), trace_wall=(trace_wall, 'panel_rust', 0, dict(**OWN, **_p(.012, .024, .260))))
