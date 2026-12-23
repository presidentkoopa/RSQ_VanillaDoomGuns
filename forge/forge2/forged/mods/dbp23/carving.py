"""Cut and painted in the tomb of DBP 23, Evil Egypt. Drawn new, the signs are nobody's; docs/mods/dbp23/KIT.md says which picture each came from."""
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


def red_eye(b):
    """DB23_057: it was shut on the way in."""
    m, l = _new(b), _new(b)
    _line(b, m, S((-1.64, .78), (-.90, 1.20), (.10, 1.28), (1.0, 1.02), (1.66, .60)), .15, .10)
    _poly(b, m, C((-1.60, .10), (-.80, .66), (.10, .76), (.90, .44), (1.66, .16), (.90, -.06), (.10, -.34), (-.70, -.26)))
    _poly(b, m, C((-1.24, .12), (-.70, .48), (.10, .58), (.80, .30), (1.20, .15), (.70, .06), (.10, -.18), (-.60, -.12)), 0)
    _dot(b, l, (.02, .20), .33)
    _line(b, m, S((-.30, -.28), (-.36, -.80), (-.62, -1.46)), .14, .07)
    P = S((.40, -.24), (.70, -.86), (1.20, -1.20), (1.56, -.98), (1.40, -.68), (1.14, -.86))
    _line(b, m, P, .15, .08)
    b.put('raised', F(m)), b.put('inlay', F(l))


def wide_beetle(b):
    """DB23_021: pushes the sun up. On this side of the wall it pushes it down."""
    m, l = _new(b), _new(b)
    _dot(b, l, (0, 1.22), .40), _dot(b, m, (0, 1.22), .54, line=.08)
    _poly(b, m, C((0, .52), (.40, .30), (.56, -.30), (.38, -.98), (0, -1.16), (-.38, -.98), (-.56, -.30), (-.40, .30))), _dot(b, m, (0, .50), .24)
    _line(b, m, [(0, .16), (0, -1.10)], .05, on=0), _line(b, m, S((-.46, .10), (0, .20), (.46, .10)), .05, on=0)
    for s in (1, -1):
        for k in range(8):
            a = math.radians(38 - 11 * k)
            d = np.array((s * math.cos(a), math.sin(a)))
            o = np.array((s * .50, .06 - .07 * k))
            r = 1.24 - .055 * k
            n = np.array((-d[1], d[0]))
            _poly(b, m, [o + n * .04, o + d * r * .8 + n * .085, o + d * r, o + d * r * .8 - n * .075, o - n * .04])
        for z, x, w in ((.42, .34, .84), (-.98, .60, -1.50)):
            _line(b, m, S((s * .26, z - .10 if z > 0 else z), (s * x, z + (.30 if z > 0 else -.12)), (s * (x - .10 if z > 0 else x + .10), w if z > 0 else -1.46)), .085, .05)
    b.put('raised', F(m)), b.put('inlay', F(l))


def two_walkers(b):
    """DB23_019: they walk to the left on every wall. Follow them and see."""
    m = _new(b)
    for x, k in ((-.72, 0), (.82, 1)):
        q = lambda *P: [(x + a, c) for a, c in P]
        _poly(b, m, q((-.30, .74), (.34, .74), (.18, .10), (.22, -.10), (-.16, -.10), (-.12, .10)))
        _poly(b, m, q((-.20, -.12), (.24, -.12), (.34, -.72), (-.36, -.72)))
        _line(b, m, q((-.16, -.70), (-.34, -1.18), (-.40, -1.56)), .13, .09), _line(b, m, q((.16, -.70), (.22, -1.18), (.24, -1.56)), .13, .09), _line(b, m, q((-.40, -1.56), (-.62, -1.60)), .10, .06), _line(b, m, q((.24, -1.56), (.02, -1.60)), .10, .06)
        _line(b, m, q((-.28, .68), (-.52, .30), (-.70, .42)), .10, .07), _line(b, m, q((.32, .68), (.40, .20), (.36, -.24)), .10, .07)
        _line(b, m, q((0, .74), (0, .92)), .15)
        if k:
            _poly(b, m, q((-.14, .88), (.16, .88), (.20, 1.22), (.16, 1.60), (.05, 1.28), (-.02, 1.58), (-.10, 1.24), (-.44, 1.08), (-.44, 1.0)))
            _dot(b, m, (x - .06, 1.12), .035, 0)
        else:
            _poly(b, m, q((-.16, .90), (.18, .90), (.26, 1.50), (.02, 1.62), (-.18, 1.40), (-.26, 1.10)))
            _dot(b, m, (x - .10, 1.22), .06, 0), _poly(b, m, q((-.20, 1.02), (-.02, 1.0), (-.02, 1.05), (-.22, 1.08)), 0)
        _line(b, m, q((-.70, 1.30), (-.70, -1.56)), .05), _dot(b, m, (x - .70, 1.38), .10)
    b.put('raised', F(m) * inside(b))


def sign_rows(b):
    """DB23_082: the same sentence, four times. Nobody has read out the last word."""
    m, rng = _new(b), np.random.default_rng(23)

    def wave(c):
        for z in (.14, -.04, -.22):
            _line(b, m, [(c[0] - .28 + .095 * k, c[1] + z + (.05 if k % 2 else -.03)) for k in range(7)], .06)

    def hand(c):
        _line(b, m, [(c[0] - .28, c[1] - .12), (c[0] + .22, c[1] - .12)], .10), [_line(b, m, [(c[0] + .02 + .08 * k, c[1] - .10), (c[0] - .06 + .10 * k, c[1] + .24)], .06) for k in range(4)]

    def jar(c):
        _poly(b, m, [(c[0] - .16, c[1] + .28), (c[0] + .16, c[1] + .28), (c[0] + .09, c[1] + .14), (c[0] + .24, c[1] - .08), (c[0] + .10, c[1] - .30), (c[0] - .10, c[1] - .30), (c[0] - .24, c[1] - .08), (c[0] - .09, c[1] + .14)])

    def foot(c):
        _line(b, m, [(c[0] - .04, c[1] + .28), (c[0] - .04, c[1] - .20)], .12), _line(b, m, [(c[0] - .06, c[1] - .22), (c[0] + .24, c[1] - .24)], .12, .07)

    def disc(c):
        _dot(b, m, c, .24, line=.09), _dot(b, m, c, .07)

    def reed(c):
        _line(b, m, [(c[0], c[1] - .30), (c[0], c[1] + .06)], .07), _poly(b, m, [(c[0] - .12, c[1]), (c[0] + .10, c[1] + .02), (c[0] + .14, c[1] + .30), (c[0] - .10, c[1] + .20)])

    def half(c):
        _poly(b, m, [(c[0] + .26 * math.cos(a), c[1] - .14 + .28 * math.sin(a)) for a in L(0, math.pi, 16)])

    def horn(c):
        _line(b, m, S((c[0] - .28, c[1] - .16), (c[0] - .06, c[1] - .12), (c[0] + .16, c[1] + .04), (c[0] + .26, c[1] + .22)), .15, .05), [_line(b, m, [(c[0] + .16, c[1] + .06), (c[0] + .02, c[1] + .18)], .05)]
    G = (wave, hand, jar, foot, disc, reed, half, horn)
    W = (5, 0, 2, 6), (4, 3, 7, 1), (6, 5, 5, 2), (0, 7, 3, 4)
    for i in range(4):
        x = 1.29 - .86 * i
        _line(b, m, [(x - .43, -1.66), (x - .43, 1.66)], .035) if i < 3 else None
        for j in range(4):
            G[W[i][j]]((x, 1.26 - .84 * j))
    b.put('cut', F(m))


def bad_king(b):
    """DB23_108: he had the paint done first, and then the face."""
    m, l, s2 = _new(b), _new(b), _new(b)
    H = C((0, 1.66), (.70, 1.46), (.94, .90), (1.18, .10), (1.50, -.70), (1.12, -.96), (.70, -.94), (0, -.96), (-.70, -.94), (-1.12, -.96), (-1.50, -.70), (-1.18, .10), (-.94, .90), (-.70, 1.46))
    _poly(b, m, H)
    for k in range(9):
        z = 1.42 - .30 * k
        _line(b, m, [(-1.6, z - .16), (0, z + .10), (1.6, z - .16)], .07, on=0)
    _poly(b, m, C((0, .98), (.56, .78), (.66, .16), (.44, -.40), (.28, -.98), (0, -1.10), (-.28, -.98), (-.44, -.40), (-.66, .16), (-.56, .78)), 0)
    _poly(b, s2, C((0, .90), (.48, .72), (.58, .16), (.38, -.36), (.24, -.90), (0, -1.0), (-.24, -.90), (-.38, -.36), (-.58, .16), (-.48, .72)))
    for s in (1, -1):
        _poly(b, s2, C((s * .10, .20), (s * .30, .34), (s * .50, .28), (s * .44, .02), (s * .24, -.02)), 0), _dot(b, l, (s * .29, .16), .085)
        _poly(b, s2, [(s * .02, -.06), (s * .10, -.24), (s * .02, -.22)], 0)
    for k in range(5):
        _line(b, s2, [(-.20 + .10 * k, -.44), (-.20 + .10 * k, -.68)], .035, on=0)
    _line(b, s2, [(-.32, -.56), (.32, -.56)], .035, on=0), _poly(b, m, [(-.13, -1.08), (.13, -1.08), (.17, -1.60), (-.17, -1.60)])
    for k in range(3):
        _line(b, m, [(-.2, -1.18 - .14 * k), (.2, -1.18 - .14 * k)], .035, on=0)
    b.put('raised', np.maximum(F(m), F(s2))), b.put('inlay', F(l))


def sun_wheel(b):
    """DB23_022: twelve hours of night, and a door in each."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70), _dot(b, m, (0, 0), 1.52, 0)
    for k in range(12):
        a = TAU * k / 12
        P = lambda r, d: pol(r, a + d)
        _poly(b, m, [P(.60, -.20), P(.60, .20), P(1.46, .17), P(1.46, -.17)]), _poly(b, m, [P(.92, -.085), P(.92, .085), P(1.34, .075), P(1.34, -.075)], 0)
    _dot(b, m, (0, 0), .52), _dot(b, m, (0, 0), .40, 0), _dot(b, l, (0, 0), .33)
    b.put('raised', F(m)), b.put('inlay', F(l))


def lotus_border(b):
    """DB23_040: round the top of every room."""
    m = _new(b)
    for z in (1.60, -.02, -1.60):
        _poly(b, m, box((-E, E), (z - .07, z + .07)))
    for j, z in enumerate((.20, -1.40)):
        for k in range(5):
            x = -1.40 + .70 * k
            if (k + j) % 2 == 0:
                for a, r in ((-52, .86), (-26, 1.02), (0, 1.16), (26, 1.02), (52, .86)):
                    d = np.array((math.sin(math.radians(a)), math.cos(math.radians(a))))
                    n = np.array((d[1], -d[0]))
                    o = np.array((x, z))
                    _poly(b, m, [o, o + d * r * .55 + n * .10, o + d * r, o + d * r * .55 - n * .10])
            else:
                _line(b, m, [(x, z), (x, z + .70)], .06), _poly(b, m, C((x - .02, z + .64), (x + .15, z + .84), (x, z + 1.12), (x - .15, z + .84)))
    b.put('raised', F(m) * inside(b))


def feather_wall(b):
    """Heavier than you would think. That is the trick of the scales."""
    m = _new(b)
    for j in range(8):
        z = 1.52 - .44 * j
        for k in range(-4, 5):
            x = .46 * k + (.23 if j % 2 else 0)
            Q = _new(b)
            _poly(b, Q, C((x - .21, z + .30), (x - .22, z), (x - .10, z - .26), (x, z - .32), (x + .10, z - .26), (x + .22, z), (x + .21, z + .30)))
            m = np.where(Q > 0, 0, m)
            Q2 = _new(b)
            _poly(b, Q2, C((x - .17, z + .30), (x - .18, z), (x - .08, z - .21), (x, z - .27), (x + .08, z - .21), (x + .18, z), (x + .17, z + .30))), _line(b, Q2, [(x, z + .2), (x, z - .16)], .035, on=0)
            m = np.maximum(m, Q2)
    b.put('raised', F(m) * inside(b))


def night_boat(b):
    """It goes under, and comes round. One seat."""
    m, l = _new(b), _new(b)
    P = S((-1.62, .62), (-1.42, .10), (-.90, -.44), (0, -.62), (.90, -.44), (1.42, .10), (1.62, .62))
    Q = S((1.40, .50), (1.20, .12), (.80, -.10), (0, -.18), (-.80, -.10), (-1.20, .12), (-1.40, .50))
    _poly(b, m, list(map(tuple, P)) + list(map(tuple, Q)))
    for s in (1, -1):
        _line(b, m, S((s * 1.52, .54), (s * 1.52, .90), (s * 1.24, 1.04)), .13, .07)
    for x in (-.40, .40):
        _line(b, m, [(x, -.12), (x, .82)], .08)
    _poly(b, m, [(-.60, .80), (.60, .80), (.70, .98), (-.70, .98)]), _dot(b, l, (0, .32), .30), _line(b, m, [(-1.04, .74), (-1.30, -1.0)], .06), _poly(b, m, C((-1.28, -.80), (-1.18, -1.0), (-1.32, -1.30), (-1.44, -1.02)))
    for j in range(3):
        _line(b, l, [(-1.6 + .20 * k, -1.06 - .22 * j + (.06 if k % 2 else 0)) for k in range(17)], .055)
    for k in range(5):
        _line(b, m, [(-.8 + .4 * k, -.24 if abs(k - 2) < 2 else -.18), (-.8 + .4 * k, -.44)], .05, on=0)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def coil_snake(b):
    """On the last door, tail to the left. It was to the right."""
    m, l = _new(b), _new(b)
    P = S((-1.60, -1.30), (-.60, -1.50), (.80, -1.42), (1.30, -1.02), (.70, -.74), (-.60, -.80), (-1.0, -.44), (-.40, -.16), (.40, -.14), (.50, .30), (.10, .70))
    W = np.interp(L(0, 1, len(P)), [0, .3, .75, 1], [.08, .28, .32, .30])
    m = np.maximum(m, b.stroke(P, W))
    _poly(b, m, C((.06, 1.66), (.46, 1.40), (.66, .92), (.44, .36), (.10, .16), (-.26, .36), (-.50, .92), (-.32, 1.40)))
    for k in range(5):
        _line(b, m, [(-.20, 1.06 - .17 * k), (.34, 1.06 - .17 * k)], .045, on=0)
    _poly(b, m, C((.06, 1.60), (.22, 1.48), (.24, 1.26), (.08, 1.14), (-.10, 1.26), (-.10, 1.48)), 0), _poly(b, m, C((.06, 1.54), (.17, 1.45), (.19, 1.28), (.08, 1.20), (-.05, 1.28), (-.05, 1.45)))
    for s in (1, -1):
        _dot(b, l, (.07 + s * .075, 1.38), .042)
    for k in range(8, len(P) - 12, 5):
        d = P[k + 1] - P[k - 1]
        d = d / np.linalg.norm(d)
        n = np.array((-d[1], d[0])) * W[k] * .40
        _line(b, m, [P[k] - n, P[k] + n], .035, on=0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def shut_door(b):
    """DB23_055: doors in doors, and the last one is painted on."""
    m, l = _new(b), _new(b)
    for k in range(5):
        w, t = 1.66 - .28 * k, 1.66 - .24 * k
        _poly(b, m, [(-w, -1.70), (-w * .90, t), (w * .90, t), (w, -1.70)], 255 if k % 2 == 0 else 0)
    _poly(b, l, [(-.36, -1.70), (-.33, .42), (.33, .42), (.36, -1.70)]), _line(b, l, [(0, -1.7), (0, .42)], .035, on=0)
    for k in range(9):
        _poly(b, m, box((-1.32 + .30 * k, -1.14 + .30 * k), (1.50, 1.60)), 0)
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
RD, AM = (1.0, .070, .020), (1.0, .56, .050)
SHEET = dict(red_eye=(red_eye, 'tomb_red', 0, dict(**OWN, **_l(AM))), wide_beetle=(wide_beetle, 'tomb_sand', 0, dict(proud=(.020, .135, .150), polish=.8, stand=.17, **_l(RD))), two_walkers=(two_walkers, 'tomb_sand', 0, dict(**OWN)), sign_rows=(sign_rows, 'tomb_brown', 0, {}), bad_king=(bad_king, 'tomb_iron', 0, dict(proud=(.42, .32, .19), stand=.17, **_l(RD))), sun_wheel=(sun_wheel, 'tomb_brown', 0, dict(**OWN, **_l(AM))),
             lotus_border=(lotus_border, 'glaze_green', 0, dict(proud=(.52, .46, .33), stand=.14)), feather_wall=(feather_wall, 'glaze_blue', 0, dict(**OWN)), night_boat=(night_boat, 'black_pitch', 0, dict(proud=(.36, .23, .10), stand=.15, **_l(RD))), coil_snake=(coil_snake, 'tomb_red', 0, dict(**OWN, **_l(AM))), shut_door=(shut_door, 'coffin_wood', 0, dict(**OWN, **_p(.170, .010, .008))))
