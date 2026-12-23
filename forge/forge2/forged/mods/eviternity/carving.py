"""What is set into Eviternity's walls and floors. Drawn new; docs/mods/eviternity/KIT.md says which picture each came from."""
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


def star7(b, m, r, turn=0.0, on=255, hole=True):
    """Seven points, each two-sided, a gap down the middle."""
    for k in range(7):
        a = math.pi / 2 + TAU * k / 7 + turn
        _poly(b, m, [pol(r, a), pol(r * .40, a + TAU / 14), pol(r * .17, a), pol(r * .40, a - TAU / 14)], on)
    if hole:
        for k in range(7):
            a = math.pi / 2 + TAU * k / 7 + turn
            _line(b, m, [pol(r * .1, a + TAU / 14), pol(r * .5, a + TAU / 14)], r * .035, on=0 if on else 255)
        _dot(b, m, (0, 0), r * .15, 0 if on else 255), _dot(b, m, (0, 0), r * .085, on)


def seven_star(b):
    """OTLPTA1: the pad. It turns slowly; you do not see it start."""
    f, l, s = _new(b), _new(b), _new(b)
    _poly(b, f, cham(-E, E, -E, E, .30)), _poly(b, f, cham(-1.44, 1.44, -1.44, 1.44, .50), 0), _poly(b, l, cham(-1.38, 1.38, -1.38, 1.38, .48))
    for s_ in (1, -1):
        for t in (1, -1):
            _dot(b, f, (s_ * 1.50, t * 1.50), .08, 0)
    star7(b, s, 1.26, .12)
    b.put('raised', np.maximum(F(f), F(s))), b.put('inlay', F(l) * (1 - F(s)))


def star_wheel(b):
    """OTLPTD: a map of somewhere, folded so that both ends touch."""
    m = _new(b)
    for r, w in ((1.62, .045), (1.46, .03)):
        _dot(b, m, (0, 0), r, line=w)
    n = 12
    P = [pol(1.54, TAU * k / n + .1) for k in range(n)]
    for k in range(n):
        for j in (4, 5):
            _line(b, m, [P[k], P[(k + j) % n]], .032 if j == 5 else .022)
    for k, p in enumerate(P):
        _dot(b, m, p, .15 if k % 3 == 0 else .10), _dot(b, m, p, .055, 0)
    _dot(b, m, (0, 0), .30), _dot(b, m, (0, 0), .19, 0), _dot(b, m, (0, 0), .11)
    b.put('inlay', F(m))


def hex_chain(b):
    """OIRONL8: a lit crack running round the edge of six-sided plates."""
    r, l = _new(b), _new(b)
    s = .52
    H = lambda c, k: [pol(k, TAU * j / 6, c) for j in range(6)]
    for i in range(-3, 4):
        for j in range(-3, 4):
            c = (1.5 * s * i, math.sqrt(3) * s * (j + .5 * (i % 2)))
            _poly(b, r, H(c, s * .86))
            if (i, j) in ((-2, 0), (-1, 0), (0, 0), (1, -1), (2, 0), (-1, -1), (0, 1), (2, 1)):
                _line(b, l, H(c, s) + H(c, s)[:1], .075)
    k = inside(b)
    b.put('raised', F(r) * (1 - F(l)) * k), b.put('inlay', F(l) * k)


def lattice(b):
    """ODOORA: a gate. You can see what is behind it, which is the point."""
    m, c = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for P in ([(-1.44, 1.48), (-.10, 1.48), (-1.44, .78)], [(.10, 1.48), (1.44, 1.48), (1.44, .78)], [(-1.20, .66), (0, 1.32), (1.20, .66)], [(-1.44, .44), (1.44, .44), (1.44, .10), (-1.44, .10)], [(-1.44, -.12), (-1.44, -1.30), (-.98, -.72), (-.98, -.30), (-1.20, -.12)], [(1.44, -.12), (1.44, -1.30), (.98, -.72), (.98, -.30), (1.20, -.12)], [(-.92, -.12), (.92, -.12), (.70, -.48), (-.70, -.48)], [(-.74, -.72), (.74, -.72), (1.28, -1.48), (-1.28, -1.48)]):
        c0 = np.mean(P, 0)
        _poly(b, m, P, 0), _poly(b, c, [tuple(c0 + (np.array(p) - c0) * .92) for p in P])
    for x in (-1.6, 1.6):
        for z in L(-1.6, 1.6, 6):
            _dot(b, m, (x, z), .055, 0)
    h = _new(b)
    for q in L(-3.4, 3.4, 32):
        _line(b, h, [(q - 1.8, -1.8), (q + 1.8, 1.8)], .035), _line(b, h, [(q - 1.8, 1.8), (q + 1.8, -1.8)], .035)
    b.put('raised', F(m)), b.put('cut', F(c) * (1 - F(h)))


def held_globe(b):
    """OLGHTN: a lamp, and four hands on it so that it does not get out."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E))), _dot(b, m, (0, 0), 1.42, 0), _dot(b, l, (0, 0), 1.34)
    for k in range(4):
        a = TAU / 8 + TAU * k / 4
        d, n = np.array(pol(1, a)), np.array(pol(1, a + TAU / 4))
        _poly(b, m, [d * 2.3 + n * .46, d * 1.60 + n * .40, d * 1.22 + n * .17, d * 1.02, d * 1.22 - n * .17, d * 1.60 - n * .40, d * 2.3 - n * .46])
        for q in (-.19, 0, .19):
            _line(b, m, [d * 1.56 + n * q, d * 1.92 + n * q], .07, on=0)
    k = inside(b)
    b.put('raised', F(m) * k), b.put('inlay', F(l) * (1 - F(m)))


def way_lines(b):
    """OLLLA: a road that turns every few steps, everywhere at once."""
    m = _new(b)
    u = .58
    for i in range(-3, 4):
        for j in range(-3, 4):
            c = (u * 2 * i + (u if j % 2 else 0), u * j)
            _line(b, m, [(c[0] - u, c[1]), (c[0] - u, c[1] + u), (c[0], c[1] + u)], .085)
            if (i * 3 + j) % 2:
                _line(b, m, [(c[0] - u / 2, c[1] + u), (c[0] - u / 2, c[1] + u / 2), (c[0], c[1] + u / 2)], .085)
    b.put('inlay', F(m) * inside(b))


def burst(b):
    """OTLPTC: the other pad: it breaks you into this many pieces."""
    r, l = _new(b), _new(b)
    _poly(b, r, cham(-E, E, -E, E, .22)), _poly(b, r, cham(-1.50, 1.50, -1.50, 1.50, .20), 0)
    rng = np.random.default_rng(14)
    for k in range(12):
        for q in range(8):
            a, d = TAU * k / 12 + (TAU / 24 if q % 2 else 0), .16 + .165 * q
            _dot(b, l, pol(d, a + rng.normal(0, .03)), max(.018, .070 - .006 * q) * rng.uniform(.7, 1.15))
    b.put('raised', F(r)), b.put('inlay', F(l))


def ice_teeth(b):
    """OICE_E: what hangs off everything in the third world."""
    m, rng = _new(b), np.random.default_rng(6)
    P, x = [(-1.76, 1.76), (-1.76, .9)], -1.76
    while x < 1.7:
        w = rng.uniform(.13, .30)
        z = rng.uniform(-1.3, .55) if rng.random() < .55 else rng.uniform(.2, .75)
        P += [(x + w * .12, .92 + rng.uniform(-.08, .08)), (x + w * .42, z + .2), (x + w * .5, z), (x + w * .58, z + .2), (x + w * .88, .92 + rng.uniform(-.08, .08))]
        x += w
    _poly(b, m, P + [(1.76, .9), (1.76, 1.76)])
    b.put('inlay', F(m) * inside(b))


def vent_press(b):
    """OSPRTB, OBASEK: pressed in one blow, a hundred to the hour."""
    m = _new(b)
    for i in range(4):
        for j in range(5):
            x, z = -1.30 + .866 * i, 1.32 - .66 * j
            _poly(b, m, cham(x - .38, x + .38, z - .26, z + .26, .10))
            for q in (-.12, 0, .12):
                _line(b, m, [(x - .20, z + q), (x + .20, z + q)], .055, on=0)
    b.put('raised', F(m))


def white_arch(b):
    """OMRBLP, the last world: three arches, one gold line, and light behind the middle one."""
    m, l, g = _new(b), _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for x, w, h, lit in ((0, .52, .62, 1), (-1.18, .36, .10, 0), (1.18, .36, .10, 0)):
        A = [(x - w, -1.40), (x - w, h)] + [(x + w * math.cos(a), h + w * 1.25 * math.sin(a)) for a in L(math.pi, 0, 24)] + [(x + w, -1.40)]
        _poly(b, m, A, 0)
        if lit:
            _poly(b, l, [(x + (p - x) * .86, q - .03) for p, q in A])
            for k in range(3):
                _poly(b, l, box((x - w, x + w), (-1.40 + .16 * k, -1.34 + .16 * k)), 0)
    for z in (1.50, -1.56):
        _poly(b, l, box((-E, E), (z - .07, z + .07)))
    for x in (-.70, .70):
        _line(b, m, [(x, -1.38), (x, .95)], .06, on=0)
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def cracked_crown(b):
    """BSKUA0: the skull keys have all been hit in the same place."""
    m = _new(b)
    _poly(b, m, C((0, 1.55), (.72, 1.40), (1.12, .80), (1.02, .16), (.72, -.18), (.60, -.62), (-.60, -.62), (-.72, -.18), (-1.02, .16), (-1.12, .80), (-.72, 1.40)))
    for x in L(-.46, .46, 5):
        _poly(b, m, cham(x - .095, x + .095, -.98 - .05 * (abs(x) < .3), -.68, .04))
    for s in (1, -1):
        _poly(b, m, C((s * .16, .34), (s * .34, .62), (s * .74, .58), (s * .80, .24), (s * .50, .02), (s * .22, .08)), 0)
    _poly(b, m, [(0, .06), (.15, -.28), (-.15, -.28)], 0)
    P = [(.30, 1.80), (.26, 1.20), (.52, 1.02), (.40, .78), (.74, .86), (.92, 1.16), (1.24, 1.02), (1.5, 1.5)]
    _poly(b, m, P, 0)
    for Q in ([(.26, 1.20), (.02, 1.02), (.08, .80)], [(.40, .78), (.32, .66)], [(.92, 1.16), (1.02, .84), (.90, .70)]):
        _line(b, m, Q, .045, on=0)
    b.put('inlay', F(m))


def key_edge(b):
    """BKEYA0: the notch means which way up."""
    m, l = _new(b), _new(b)
    _poly(b, m, [(-1.10, -1.55), (1.25, -1.55), (1.25, .80), (.92, .80), (.60, 1.55), (-1.10, 1.55)])
    for k in range(9):
        _poly(b, l, box((-1.42, -1.16), (-1.44 + .34 * k, -1.24 + .34 * k)))
    _line(b, l, [(-.52, 1.10), (-.52, -.95), (.82, -.95), (.82, .30), (.42, .30), (.42, -.50)], .20)
    _line(b, m, [(-.06, 1.20), (-.06, -.45)], .12, on=0), _line(b, m, [(.24, 1.20), (.24, .75)], .10, on=0)
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.16)
GOLD = (1.0, .60, .080)
SHEET = dict(seven_star=(seven_star, 'under_iron', 0, dict(**OWN, **_l((.90, .016, .012)))), star_wheel=(star_wheel, 'under_iron', 0, _l(GOLD)), hex_chain=(hex_chain, 'under_iron', 0, dict(**OWN, **_l(GOLD))), lattice=(lattice, 'dust_teal', 0, dict(**OWN)), held_globe=(held_globe, 'under_iron', 0, dict(**OWN, **_l((.10, .78, .34)))), way_lines=(way_lines, 'gold_vein', 0, _l((.92, .03, .92))),
             burst=(burst, 'under_iron', 0, dict(**OWN, **_l((.16, .92, .42)))), ice_teeth=(ice_teeth, 'deep_ice', 0, _p(.90, .93, .97)), vent_press=(vent_press, 'slant_chrome', 0, dict(**OWN)), white_arch=(white_arch, 'white_place', 0, dict(**OWN, **_p(.86, .52, .090))), cracked_crown=(cracked_crown, 'under_iron', 0, _p(.70, .40, .060)), key_edge=(key_edge, 'under_iron', 0, dict(proud=(.045, .046, .050), polish=1.0, stand=.13, **_p(.10, .22, .70))))
