"""Off the walls, the windows and the kerb in Extermination Day. Drawn new; docs/mods/exday/KIT.md says which picture each came from."""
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


def back_soon(b):
    """STORE21: the hands were moved. He does not know by whom."""
    m, l = _new(b), _new(b)
    b.words('BACK IN', (0, 1.38), .34, 'inlay', kind='plain', track=.04)
    _dot(b, m, (0, -.10), 1.12), _dot(b, m, (0, -.10), .98, 0)
    for k in range(12):
        a = TAU * k / 12
        _line(b, m, [pol(.74 if k % 3 == 0 else .82, a, (0, -.10)), pol(.92, a, (0, -.10))], .10 if k % 3 == 0 else .05)
    _line(b, l, [(0, -.10), pol(.48, 2.3, (0, -.10))], .13), _line(b, l, [(0, -.10), pol(.74, 1.25, (0, -.10))], .09), _line(b, l, [(0, -.10), pol(.74, -.6, (0, -.10))], .09), _line(b, l, [(0, -.10), pol(.62, 3.7, (0, -.10))], .09)
    _dot(b, l, (0, -.10), .13)
    b.words('A BIT', (0, -1.54), .30, 'inlay', kind='plain', track=.04)
    b.put('raised', np.maximum(F(m), F(l) * .7))


def all_must_go(b):
    """BD077: it did."""
    m = _new(b)
    P = [pol(1.74 if k % 2 else 1.50, TAU * k / 40) for k in range(40)]
    _poly(b, m, P)
    b.words('EVERYTHING', (0, .62), .26, 'inlay', kind='plain', track=.01)
    b.words('100%', (0, -.02), .62, 'inlay', kind='plain')
    b.words('OFF', (0, -.80), .44, 'inlay', kind='plain', track=.05)
    b.put('raised', F(m))


def slip_man(b):
    """SIGNX0: he fell over in every building in the city. He is very good at it."""
    m, l = _new(b), _new(b)
    _poly(b, m, [(0, 1.72), (1.74, -1.36), (1.56, -1.62), (-1.56, -1.62), (-1.74, -1.36)]), _poly(b, m, [(0, 1.36), (1.38, -1.36), (-1.38, -1.36)], 0)
    _dot(b, l, (.38, .30), .19)
    _line(b, l, [(.26, .02), (-.18, -.42)], .28), _line(b, l, [(-.18, -.42), (-.58, -.14), (-.88, -.44)], .17), _line(b, l, [(-.18, -.46), (-.66, -.62), (-.98, -.92)], .17)
    _line(b, l, [(.24, .02), (.62, -.22), (.74, -.58)], .13), _line(b, l, [(.16, .0), (-.20, .22), (-.46, .10)], .13)
    for x in (-.34, .06, .46):
        _line(b, l, [(x - .14, -1.16), (x, -1.08), (x + .14, -1.16)], .06)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def bar_sign(b):
    """DNZCIT22: the A has gone. People still come."""
    m, l = _new(b), _new(b)
    for S, dead in (([(-1.40, .92), (-1.40, -.62), (-.92, -.62), (-.68, -.36), (-.70, -.02), (-.98, .16), (-1.40, .16)], 0), ([(-1.40, .92), (-.98, .92), (-.76, .70), (-.80, .38), (-.98, .16)], 0), ([(-.40, -.62), (.0, .92), (.40, -.62)], 1), ([(-.24, -.10), (.24, -.10)], 1), ([(.74, -.62), (.74, .92), (1.22, .92), (1.44, .66), (1.40, .32), (1.16, .12), (.74, .12)], 0), ([(1.06, .12), (1.46, -.62)], 0)):
        _line(b, m if dead else l, S, .13)
    _line(b, l, C((-1.40, -1.12), (-.5, -1.28), (.5, -1.02), (1.40, -1.18)), .09)
    _line(b, m, C((-1.66, 1.28), (0, 1.52), (1.66, 1.28)), .09)
    b.put('raised', F(m)), b.put('inlay', F(l))


def green_gantry(b):
    """SIGN021: all lanes."""
    m, l = _new(b), _new(b)
    _poly(b, m, C((-1.66, 1.22), (1.66, 1.22), (1.76, 1.10), (1.76, -1.10), (1.66, -1.22), (-1.66, -1.22), (-1.76, -1.10), (-1.76, 1.10), (-1.66, 1.22))), _poly(b, m, box((-1.62, 1.62), (-1.08, 1.08)), 0)
    b.words('CITY CENTRE', (0, .74), .25, 'inlay', kind='plain', track=.02)
    b.words('ANYWHERE', (.0, .24), .29, 'inlay', kind='plain', track=.02)
    for x, up in ((-.95, 0), (0, 1), (.95, 1)):
        if up:
            _line(b, l, [(x, -.82), (x, -.36)], .13), _poly(b, l, [(x - .24, -.40), (x + .24, -.40), (x, -.10)])
        else:
            _line(b, l, [(x - .24, -.70), (x + .24, -.22)], .12), _line(b, l, [(x - .24, -.22), (x + .24, -.70)], .12)
    b.put('raised', F(m)), b.put('inlay', F(l))


def crazed_pane(b):
    """CRKGLS1: somebody left without opening it."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(12)
    c = (.18, .12)
    H = [pol(rng.uniform(.34, .62), TAU * k / 13, c) for k in range(13)]
    _poly(b, l, H)
    A = [TAU * k / 13 + rng.uniform(-.08, .08) for k in range(13)]
    R = []
    for k, a in enumerate(A):
        P = [H[k]]
        for r in (.95, 1.45, 2.2, 3.0):
            P.append(pol(r, a + rng.uniform(-.07, .07), c))
        _line(b, m, P, .045), R.append(P)
    for i in (1, 2):
        for k in range(13):
            if rng.random() < .72:
                _line(b, m, [R[k][i], R[(k + 1) % 13][i]], .032)
    b.put('inlay', np.maximum(F(m), F(l)) * inside(b))


def road_ends(b):
    """URROAD: the yellow line knew."""
    m, l = _new(b), _new(b)
    _poly(b, m, [(-1.74, -1.8), (-.34, 1.0), (.34, 1.0), (1.74, -1.8)])
    for z0, z1 in ((-1.8, -1.34), (-1.05, -.62), (-.36, -.02), (.18, .42), (.58, .74)):
        w = lambda z: .10 * (1.15 - z) / 2.0
        _poly(b, l, [(-w(z0), z0), (-w(z1), z1), (w(z1), z1), (w(z0), z0)])
    for k in range(9):
        x = -1.6 + .40 * k
        h = (.35, .62, .48, .80, .30, .70, .44, .58, .32)[k]
        _poly(b, m, [(x - .16, 1.0), (x - .16, 1.0 + h), (x + .02, 1.0 + h - .10), (x + .16, 1.0 + h + .04), (x + .16, 1.0)], 150)
    b.put('raised', (m / 255.0).astype(np.float32) * (1 - F(l)) * inside(b)), b.put('inlay', F(l) * inside(b))


def tyre_run(b):
    """TILES14: two of them, and then none."""
    m = _new(b)
    for x0 in (-.86, .62):
        for k in range(17):
            z = -1.76 + .225 * k
            dx = .26 * math.sin(.9 * z)
            f = 1.0 if k < 13 else (17 - k) * .22
            for s in (1, -1):
                _poly(b, m, [(x0 + dx + s * .05, z), (x0 + dx + s * .40 * f, z + .10), (x0 + dx + s * .40 * f, z + .20), (x0 + dx + s * .05, z + .10)])
    b.put('inlay', F(m) * inside(b))


def test_card(b):
    """TVB1: this has been a test. This has been."""
    m, l = _new(b), _new(b)
    _poly(b, m, C((-1.6, 1.5), (0, 1.62), (1.6, 1.5), (1.74, 0), (1.6, -1.5), (0, -1.62), (-1.6, -1.5), (-1.74, 0), (-1.6, 1.5)))
    _poly(b, m, box((-1.34, 1.34), (-1.18, 1.18)), 0)
    for k in range(7):
        if k % 2 == 0:
            _poly(b, l, box((-1.28 + .366 * k, -1.28 + .366 * (k + 1)), (.10, 1.12)))
    for k in range(3):
        _poly(b, l, box((-1.28 + .92 * k, -.84 + .92 * k), (-.12, .02)))
    b.words('PLEASE STAND', (0, -.40), .22, 'inlay', kind='plain', track=.01)
    b.words('SOMEWHERE ELSE', (0, -.84), .185, 'inlay', kind='plain', track=.0)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def last_bite(b):
    """BURG20: no. 4 with everything. It was everything."""
    m, l = _new(b), _new(b)
    top = [(-1.42, .30)] + [(1.42 * math.cos(a), .30 + 1.14 * math.sin(a)) for a in L(math.pi, 0, 30)] + [(1.42, .30)]
    _poly(b, m, top)
    _poly(b, m, C((-1.36, -1.30), (1.36, -1.30), (1.46, -1.0), (1.42, -.74), (-1.42, -.74), (-1.46, -1.0), (-1.36, -1.30)))
    _line(b, l, [(x, .10 + .10 * math.sin(9 * x)) for x in L(-1.52, 1.52, 60)], .18)
    _line(b, m, [(-1.36, -.36), (1.36, -.36)], .40)
    for x, z in ((.96, 1.36), (1.38, 1.02), (1.62, .56), (1.78, .10), (1.82, -.40)):
        _dot(b, m, (x, z), .40, 0), _dot(b, l, (x, z), .40, 0)
    for x, z in ((-.8, .86), (-.3, 1.12), (.22, 1.02), (-.5, .60), (.08, .66), (.56, .62), (-1.05, .52)):
        _line(b, m, [(x - .05, z - .02), (x + .05, z + .02)], .085, on=0)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
RED, GRN, WHT = (1.0, .035, .050), (.10, .90, .16), (1.0, .92, .74)
SHEET = dict(back_soon=(back_soon, 'day_red', 0, dict(proud=(.62, .60, .55), polish=.3, stand=.16, **_p(.66, .63, .57))), all_must_go=(all_must_go, 'day_tan', 0, dict(**OWN, **_p(.52, .026, .016))), slip_man=(slip_man, 'day_yellow', 0, dict(**OWN, **_p(.020, .018, .014))), bar_sign=(bar_sign, 'day_brick', 0, dict(proud=(.10, .10, .10), polish=.4, stand=.20, **_l(RED))), green_gantry=(green_gantry, 'day_green', 0, dict(proud=(.60, .60, .56), polish=.3, stand=.12, **_p(.70, .70, .64))), crazed_pane=(crazed_pane, 'day_wash_tile', 0, _p(.020, .022, .024)),
             road_ends=(road_ends, 'day_street', 0, dict(**OWN, **_p(.70, .42, .02))), tyre_run=(tyre_run, 'day_wash_tile', 0, _p(.030, .028, .026)), test_card=(test_card, 'day_bin', 0, dict(**OWN, **_l(GRN))), last_bite=(last_bite, 'day_red', 0, dict(proud=(.520, .280, .090), polish=.2, stand=.22, **_p(.14, .42, .04))))
