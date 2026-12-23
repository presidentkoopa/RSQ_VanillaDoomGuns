"""What Eviternity II has on its walls. Drawn new; docs/mods/eviternity2/KIT.md says which picture each came from."""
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


def winged_eyes(b):
    """FINTA0: be not afraid, it says. It has said that before."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        for a0, a1, r, n in ((.62, 1.18, 1.72, 7), (-.02, .48, 1.62, 6), (-.72, -.20, 1.36, 6)):
            for k in range(n):
                a = a0 + (a1 - a0) * k / (n - 1)
                q = r * (1 - .10 * abs(k - n * .45))
                P = S(*[(s * x, z) for x, z in (pol(.34, a * .6), pol(q * .6, a - .10), pol(q, a + .06))])
                for i, (p, c) in enumerate(zip(P, P[1:])):
                    _line(b, m, [p, c], .13 * (1 - .72 * i / len(P)))
    o = _new(b)
    _dot(b, o, (0, 0), .60), _dot(b, m, (0, 0), .60, 0), _dot(b, m, (0, 0), .50)
    for c, r in (((0, 0), .25), ((-.33, .20), .085), ((.33, .20), .085), ((-.30, -.24), .085), ((.30, -.24), .085), ((0, .40), .075), ((0, -.40), .075)):
        _poly(b, m, C((c[0] - r * 1.35, c[1]), (c[0], c[1] + r * .85), (c[0] + r * 1.35, c[1]), (c[0], c[1] - r * .85)), 0), _dot(b, l, c, r * .62), _poly(b, l, [(c[0], c[1] + r * .5), (c[0] + r * .13, c[1]), (c[0], c[1] - r * .5), (c[0] - r * .13, c[1])], 0)
    k = inside(b)
    b.put('raised', F(m) * k), b.put('inlay', F(l) * k)


def coin_sun(b):
    """OMESOBB: it hung over the door for a thousand years. They worked out what it was counting."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70)
    for r in (1.46, 1.10, .62):
        _dot(b, m, (0, 0), r, 0, line=.07)
    for k in range(16):
        a = TAU * k / 16
        _poly(b, m, [pol(1.66, a + .13), pol(1.66, a - .13), pol(1.52, a)], 0)
    for k in range(10):
        a = TAU * k / 10
        for q in range(3):
            _line(b, m, [pol(1.18, a - .22 + .11 * q), pol(1.38, a - .22 + .11 * q)], .055, on=0)
        _dot(b, m, pol(1.28, a + .20), .075, 0)
    for k in range(8):
        a = TAU * (k + .5) / 8
        P = [pol(.70, a - .26), pol(1.02, a - .26), pol(1.02, a + .20), pol(.80, a + .20), pol(.80, a - .02)]
        _line(b, m, P, .055, on=0)
    for s in (1, -1):
        _poly(b, m, box(sorted((s * .10, s * .42)), (.08, .28)), 0), _poly(b, l, box(sorted((s * .17, s * .35)), (.12, .24)))
    _line(b, m, [(-.10, .02), (-.10, -.12), (.10, -.12), (.10, .02)], .05, on=0), _poly(b, m, box((-.36, .36), (-.42, -.24)), 0)
    for x in L(-.24, .24, 4):
        _poly(b, m, box((x - .06, x + .06), (-.40, -.26)))
    b.put('raised', F(m)), b.put('inlay', F(l))


def snake_wall(b):
    """OMESOB88: up, over, down, and it has your measure."""
    m, l = _new(b), _new(b)
    P = S((-1.45, .95), (-1.45, -.70), (-1.02, -1.22), (-.62, -.70), (-.62, .55), (-.18, 1.06), (.24, .55), (.24, -.70), (.66, -1.22), (1.08, -.70), (1.08, .62))
    for i, (a, c) in enumerate(zip(P, P[1:])):
        _line(b, m, [a, c], .30 * min(1, .22 + 1.8 * i / len(P)))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(P), axis=0).T))]
    for s in np.arange(1.2, d[-1] - .2, .22):
        p, q = (np.array([np.interp(s + o, d, np.array(P)[:, j]) for j in (0, 1)]) for o in (0, .07))
        n = np.array([-(q - p)[1], (q - p)[0]]) / np.hypot(*(q - p))
        _line(b, m, [p + n * .11, q + (q - p), p - n * .11], .035, on=0)
    _poly(b, m, C((1.08, .55), (.76, .78), (.80, 1.22), (1.08, 1.55), (1.40, 1.30), (1.44, .82)))
    _poly(b, m, [(.60, 1.28), (.86, 1.18), (.88, 1.02), (.62, 1.08)])
    _dot(b, l, (1.12, 1.18), .095), _line(b, l, [(.62, 1.18), (.38, 1.22), (.22, 1.34)], .045), _line(b, l, [(.38, 1.22), (.20, 1.12)], .04)
    for z in (1.66, -1.62):
        _poly(b, m, box((-E, E if z < 0 else .1), (z - .07, z + .07)))
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def port_row(b):
    """OATRSS: below the line, the lights are still on."""
    m, l, c = _new(b), _new(b), _new(b)
    for z in (.62, -.95):
        _line(b, c, [(-E, z), (E, z)], .045)
        for x in L(-1.62, 1.62, 13):
            _dot(b, m, (x, z + .12), .038), _dot(b, m, (x, z - .12), .038)
    for x, lit in ((-.98, 1), (.98, 0)):
        _dot(b, m, (x, -.16), .56), _dot(b, m, (x, -.16), .36, 0)
        for k in range(8):
            _dot(b, m, pol(.46, TAU * (k + .5) / 8, (x, -.16)), .045, 0)
        if lit:
            _dot(b, l, (x, -.16), .31)
    _poly(b, l, box((-E, E), (-1.70, -1.22)))
    for k in range(3):
        _line(b, m, [(-1.40 + 1.0 * k, 1.0), (-1.40 + 1.0 * k, 1.52), (-.92 + 1.0 * k, 1.52), (-.92 + 1.0 * k, 1.0), (-1.40 + 1.0 * k, 1.0)], .06)
    b.put('raised', F(m)), b.put('cut', F(c) * (1 - F(m))), b.put('inlay', F(l))


def way_out(b):
    """OWARPE: you were told not to look at it. Everyone was."""
    m, rng = _new(b), np.random.default_rng(31)
    for k in range(76):
        a = TAU * k / 76 + rng.normal(0, .02)
        r0, r1 = rng.uniform(.46, .62), rng.uniform(1.1, 2.4)
        d, n = np.array(pol(1, a)), np.array(pol(1, a + TAU / 4))
        _poly(b, m, [d * r0, d * (r0 + .30) + n * rng.uniform(.012, .035), d * r1, d * (r0 + .30) - n * rng.uniform(.012, .035)])
    _dot(b, m, (0, 0), .34), _dot(b, m, (0, 0), .52, line=.05)
    b.put('inlay', F(m) * inside(b))


def four_signs(b):
    """M26CHAL: four things it wants you to do. Nobody has done the fourth."""
    m = _new(b)
    c = (-.84, .84)
    for k in range(5):
        _line(b, m, S(c, pol(.36, TAU * k / 5 + .5, c), pol(.70, TAU * k / 5 + .2, c)), .075)
    c = (.84, .84)
    _line(b, m, [pol(.62, a, c) for a in L(.3, 4.4, 30)], .085), _line(b, m, [(c[0] - .1, c[1] + .1), (c[0] + .66, c[1] - .30)], .075), _dot(b, m, (c[0] + .05, c[1] - .02), .09)
    c = (-.84, -.84)
    for q in (0, 1, 2):
        _line(b, m, [(c[0] - .50 + .1 * q, c[1] + .32 - .34 * q), (c[0] + .06, c[1] + .54 - .34 * q), (c[0] + .56 - .1 * q, c[1] + .32 - .34 * q)], .08)
    _line(b, m, [(c[0], c[1] - .30), (c[0], c[1] - .72)], .075)
    c = (.84, -.84)
    _line(b, m, S((c[0] - .60, c[1] + .42), (c[0] - .20, c[1] - .40), (c[0] + .10, c[1] + .20), (c[0] + .62, c[1] - .52)), .085), _line(b, m, [(c[0] - .1, c[1] + .62), (c[0] + .50, c[1] + .34)], .075), _dot(b, m, (c[0] - .42, c[1] - .52), .08)
    b.put('inlay', F(m))


def arrow_belt(b):
    """OWRNGC: the floor is going that way, with or without you."""
    m, r = _new(b), _new(b)
    for k in range(-1, 7):
        z = -1.9 + .62 * k
        _poly(b, m, [(-1.18, z), (0, z + .52), (1.18, z), (1.18, z + .30), (0, z + .82), (-1.18, z + .30)])
    for s in (1, -1):
        _poly(b, r, box(sorted((s * 1.36, s * E)), (-E, E)))
        for z in L(-1.5, 1.5, 6):
            _dot(b, r, (s * 1.55, z), .07, 0)
    k = inside(b)
    b.put('raised', F(r) * k), b.put('inlay', F(m) * k)


def old_house(b):
    """OTUDRB: a house. It has been stood on its edge, and nobody has come out."""
    m, l = _new(b), _new(b)
    for P in ([(-E, 1.6), (E, 1.6)], [(-E, .05), (E, .05)], [(-E, -1.6), (E, -1.6)], [(-1.6, -E), (-1.6, E)], [(1.6, -E), (1.6, E)], [(0, .05), (0, 1.6)], [(-.55, -1.6), (-.55, .05)], [(.55, -1.6), (.55, .05)], [(-1.6, .05), (0, 1.6)], [(1.6, .05), (0, 1.6)], [(-1.6, -1.6), (-.55, .05)], [(1.6, -1.6), (.55, .05)]):
        _line(b, m, P, .24)
    for i in (0, 1):
        for j in (0, 1):
            _poly(b, l, box((-.40 + .42 * i, -.40 + .42 * i + .36), (-1.42 + .68 * j, -1.42 + .68 * j + .60)))
    k = inside(b)
    b.put('raised', F(m) * k), b.put('inlay', F(l) * (1 - F(m)) * k)


def live_plate(b):
    """EMETLD58."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-E, E, -E, E, .22)), _poly(b, m, cham(-1.42, 1.42, -1.42, 1.42, .16), 0)
    for s in (1, -1):
        for t in (1, -1):
            _dot(b, m, (s * 1.56, t * 1.56), .09, 0)
    P = C((0, 1.22), (.12, 1.16), (1.22, -.82), (1.14, -1.02), (-1.14, -1.02), (-1.22, -.82), (-.12, 1.16))
    _poly(b, l, P)
    _poly(b, l, [(.20, .62), (-.34, -.28), (-.02, -.28), (-.16, -.84), (.40, .02), (.08, .02)], 0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def watched(b):
    """TSCRNA: four corners and a number. It means the picture is of you."""
    m = _new(b)
    for s in (1, -1):
        for t in (1, -1):
            _line(b, m, [(s * 1.50, t * .92), (s * 1.50, t * 1.50), (s * .92, t * 1.50)], .10)
    _dot(b, m, (0, 0), .74, line=.05), _dot(b, m, (0, 0), .09)
    for k in range(4):
        a = TAU * k / 4
        _line(b, m, [pol(.58, a), pol(.98, a)], .06)
    _dot(b, m, (-1.22, 1.22), .10)
    b.put('inlay', F(m)), b.words('CAM 04', (.62, -1.22), .22, 'inlay', kind='plain', track=.03)


def step_squares(b):
    """MUTTMES4: a square in a square in a square, going in."""
    r = _new(b).astype(np.float32)
    for i in (0, 1):
        for j in (0, 1):
            c = (-.87 + 1.74 * i, -.87 + 1.74 * j)
            for k, (w, v) in enumerate(((.80, .55), (.60, 1.0), (.42, .55), (.24, .0))):
                q = _new(b)
                _poly(b, q, box((c[0] - w, c[0] + w), (c[1] - w, c[1] + w)))
                r = np.where(q > 0, v, r)
    b.put('raised', r.astype(np.float32))


def deck_mark(b):
    """OATRBHX: painted on the stern, four men high."""
    m = _new(b)
    _poly(b, m, box((-1.62, 1.62), (1.24, 1.40))), _poly(b, m, box((-1.62, 1.62), (-1.40, -1.24)))
    b.put('inlay', F(m)), b.words('36', (0, .0), 1.55, 'inlay', kind='plain', track=.06)


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.16)
SHEET = dict(winged_eyes=(winged_eyes, 'night_marble', 0, dict(proud=(.52, .525, .54), polish=1.2, stand=.15, **_l((1.0, .62, .060)))), coin_sun=(coin_sun, 'temple_moss', 0, dict(proud=(.72, .46, .085), polish=1.3, stand=.18, **_l((.10, .80, .34)))), snake_wall=(snake_wall, 'temple_sand', 0, dict(proud=(.024, .230, .130), polish=1.1, stand=.18, **_p(.80, .52, .10))), port_row=(port_row, 'hull_grey', 0, dict(**OWN, **_p(.36, .070, .030))),
             way_out=(way_out, 'night_marble', 0, _l((.92, .10, .92))), four_signs=(four_signs, 'dead_beam', 0, _l((1.0, .52, .050))), arrow_belt=(arrow_belt, 'night_marble', 0, dict(**OWN, **_l((.10, .62, .32)))), old_house=(old_house, 'temple_sand', 0, dict(proud=(.050, .030, .018), stand=.17, **_l((1.0, .66, .22)))), live_plate=(live_plate, 'hull_grey', 0, dict(**OWN, **_p(.86, .54, .030))),
             watched=(watched, 'night_marble', 0, _l((.62, .70, .74))), step_squares=(step_squares, 'temple_sand', 0, dict(**OWN)), deck_mark=(deck_mark, 'bastion_blue', 0, _p(.72, .73, .74)))
