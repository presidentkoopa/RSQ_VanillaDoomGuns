"""Cut, painted and switched on in DBP 9, Legend of the Hidden Tech. Drawn new; docs/mods/dbp09/KIT.md says which picture each came from."""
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


def on_air(b):
    """ONAIR: it has not gone off since we got here."""
    m = _new(b)
    _poly(b, m, cham(-1.64, 1.64, -.80, .80, .20)), _poly(b, m, cham(-1.50, 1.50, -.66, .66, .16), 0)
    for s in (1, -1):
        for k in range(9):
            _dot(b, m, (-1.44 + .36 * k, s * 1.12), .09)
    b.put('raised', F(m)), b.words('ON AIR', (0, 0), .50, 'inlay', kind='plain', track=.05), b.words('LIVE', (0, -1.50), .20, 'inlay', kind='plain', track=.10), b.words('LIVE', (0, 1.50), .20, 'inlay', kind='plain', track=.10)


def score_wall(b):
    """CRED1: the board."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-1.66, 1.66, -1.66, 1.66, .16)), _poly(b, m, cham(-1.48, 1.48, -1.48, 1.48, .10), 0)
    for z in (.62, -.24):
        _poly(b, l, box((-1.30, 1.30), (z - .02, z + .02)))
    b.put('raised', F(m)), b.put('inlay', F(l))
    for z, a, n in ((1.02, 'HOUSE', '31'), (.18, 'YOU', '0')):
        b.words(a, (-.60, z), .28, 'inlay', kind='plain', track=.02), b.words(n, (.98, z), .42, 'inlay', kind='plain', track=.02)
    b.words('BACK AFTER', (0, -.68), .25, 'inlay', kind='plain', track=.02), b.words('THIS DEATH', (0, -1.10), .25, 'inlay', kind='plain', track=.02)


def clap_now(b):
    """The audience can read. That is all we know about the audience."""
    m = _new(b)
    for s in (1, -1):
        P = [(s * .12, -.62), (s * .30, -.98), (s * .82, -.98), (s * 1.02, -.62), (s * 1.02, .10), (s * .88, .14), (s * .84, -.20), (s * .82, .58), (s * .66, .60), (s * .62, -.02), (s * .58, .74), (s * .42, .74), (s * .40, 0), (s * .34, .60), (s * .18, .58), (s * .16, -.10)]
        _poly(b, m, P)
        for a in (-.5, 0, .5):
            _line(b, m, [(s * (.58 + a * .5), 1.02), (s * (.62 + a * .85), 1.36)], .08)
    b.put('inlay', F(m)), b.words('NOW', (0, -1.38), .36, 'inlay', kind='plain', track=.08)


def step_fret(b):
    """EGYPTRM8, UNDECB7: up the side of every stair."""
    m = _new(b)
    U = [(-.84, -.52), (-.84, .52), (.44, .52), (.44, -.18), (-.20, -.18), (-.20, .10), (.08, .10), (.08, .24), (-.52, .24), (-.52, -.52)]
    for z in (.62, -.62):
        for x in (-1.0, .82):
            _poly(b, m, [(x + p * .95, z + q) for p, q in U])
            _poly(b, m, [(x + .52, z - .52), (x + .84, z - .52), (x + .84, z + .52), (x + .70, z + .52), (x + .70, z - .18), (x + .52, z - .18)])
    for z in (1.50, -1.50):
        for k in range(12):
            _poly(b, m, box((-1.70 + .29 * k, -1.52 + .29 * k), (z - .13, z + .13)))
    b.put('raised', F(m) * inside(b))


def sun_stone(b):
    """FLITE08, RTEX029: the sun. It takes a bulb."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70), _dot(b, m, (0, 0), 1.50, 0, line=.05), _dot(b, m, (0, 0), 1.08, 0, line=.05), _dot(b, m, (0, 0), .62, 0)
    for k in range(24):
        a = TAU * k / 24
        _line(b, m, [pol(1.52, a), pol(1.68, a)], .05, on=0)
    for k in range(8):
        a = TAU * (k + .5) / 8
        _poly(b, m, [pol(1.44, a), pol(1.14, a - .20), pol(1.14, a + .20)], 0)
        a = TAU * k / 8
        for r in (1.22, 1.36):
            _line(b, m, [pol(r, a - .10), pol(r, a + .10)], .05, on=0)
    for k in range(12):
        a = TAU * k / 12
        _poly(b, m, [pol(.68, a - .16), pol(.68, a + .16), pol(1.0, a)], 0)
    _dot(b, l, (0, 0), .50)
    b.put('raised', F(m)), b.put('inlay', F(l))


def snake_wall(b):
    """RTEX019: it goes all the way round the building. Nobody has found the tail."""
    m, l = _new(b), _new(b)
    P = S((-1.62, 1.30), (-.40, 1.44), (.30, 1.0), (-.50, .52), (-1.20, .20), (-.70, -.44), (.30, -.10), (1.20, .10), (1.36, -.70), (.50, -1.16), (-.60, -1.06), (-1.60, -1.40))
    _line(b, m, P, .52), _line(b, m, P, .40, on=0), _line(b, m, P, .26)
    for k in range(6, len(P) - 4, 4):
        _dot(b, m, P[k], .065, 0)
    H = _new(b)
    _poly(b, H, [(.10, 1.20), (.30, 1.64), (1.10, 1.66), (1.66, 1.36), (1.62, 1.08), (.90, 1.14), (1.58, .92), (1.50, .62), (.90, .58), (.26, .72)])
    m = np.where(H > 0, 255, m)
    for k in range(3):
        _poly(b, m, [(1.02 + .19 * k, 1.13 - .01 * k), (1.14 + .19 * k, 1.11 - .01 * k), (1.07 + .19 * k, .96)])
    _dot(b, m, (.72, 1.36), .17, 0), _dot(b, l, (.72, 1.36), .11), _line(b, m, S((.24, 1.0), (.50, .92), (.90, .84), (1.34, .74)), .05, on=0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def under_stone(b):
    """INCCMPG1: the block is out, and the wall goes on without it."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(9)
    for k, z in enumerate((1.35, -1.35)):
        for q in range(4):
            x = -1.72 + .92 * q - .46 * k
            _poly(b, m, box((max(-E, x), min(E, x + .86)), (z - .36, z + .36)))
    _poly(b, m, C((-1.8, .8), (-1.2, .98), (-.3, .84), (.5, 1.0), (1.3, .86), (1.8, .95), (1.8, 1.4), (-1.8, 1.4))), _poly(b, m, C((-1.8, -.9), (-1.0, -.84), (-.2, -1.0), (.7, -.86), (1.4, -.98), (1.8, -.9), (1.8, -1.4), (-1.8, -1.4)))
    for k in range(9):
        x, z = -1.5 + .37 * k, rng.choice((-.5, -.25, 0, .25, .5))
        P = [(x, -.76)]
        for _ in range(3):
            P += [(P[-1][0], z), (P[-1][0] + rng.choice((-.18, .18)), z)]
            z = min(.72, z + rng.uniform(.2, .5))
        P.append((P[-1][0], .74))
        _line(b, l, P, .055), _dot(b, l, P[2], .09), _dot(b, l, P[-1], .07)
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l) * (1 - F(m)))


def big_arrow(b):
    """SIGNAUD: two ways to go."""
    m = _new(b)
    for z, s in ((.86, 1), (-.62, -1)):
        _poly(b, m, [(s * 1.62, z), (s * 1.16, z + .36), (s * 1.16, z + .14), (s * -1.50, z + .14), (s * -1.50, z - .14), (s * 1.16, z - .14), (s * 1.16, z - .36)])
    b.put('inlay', F(m)), b.words('PRIZES', (-.30, 1.36), .30, 'inlay', kind='plain', track=.04), b.words('LAST WEEK', (.16, -.10), .22, 'inlay', kind='plain', track=.02), b.words('MIND THE BLOOD', (0, -1.40), .19, 'inlay', kind='plain', track=.02)


def bulb_frame(b):
    """The mirror in the dressing room. There is only the one, for all of them."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-1.70, 1.70, -1.70, 1.70, .24)), _poly(b, m, cham(-1.10, 1.10, -1.10, 1.10, .14), 0)
    for k in range(5):
        q = -1.40 + .70 * k
        for p in ((q, 1.40), (q, -1.40), (1.40, q), (-1.40, q)):
            _dot(b, m, p, .22, 0), _dot(b, l, p, .16)
    b.put('raised', F(m)), b.put('inlay', F(l))


def old_eye(b):
    """The lens. It was here before the cameras."""
    m, l = _new(b), _new(b)
    _poly(b, m, C((-1.66, 0), (-.80, .78), (0, 1.0), (.80, .78), (1.66, 0), (.80, -.78), (0, -1.0), (-.80, -.78)))
    _poly(b, m, C((-1.36, 0), (-.70, .56), (0, .74), (.70, .56), (1.36, 0), (.70, -.56), (0, -.74), (-.70, -.56)), 0)
    _dot(b, m, (0, 0), .62), _dot(b, m, (0, 0), .48, 0), _dot(b, l, (0, 0), .40), _dot(b, l, (.13, .13), .12, 0)
    for k in range(9):
        x = -1.28 + .32 * k
        for s in (1, -1):
            _line(b, m, [(x * .92, s * (1.12 - .22 * abs(x) ** 1.6 + .02)), (x * 1.06, s * (1.58 - .22 * abs(x) ** 1.6))], .11)
    b.put('raised', F(m)), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
RD, GN, SUN = (1.0, .060, .030), (.12, .92, .16), (1.0, .66, .060)
SHEET = dict(on_air=(on_air, 'stage_black', 0, dict(**OWN, **_l((1.0, .34, .040)))), score_wall=(score_wall, 'stage_black', 0, dict(**OWN, **_l(GN))), clap_now=(clap_now, 'show_steel', 0, _l(RD)), step_fret=(step_fret, 'temple_brown', 0, dict(**OWN)), sun_stone=(sun_stone, 'temple_red', 0, dict(**OWN, **_l(SUN))), snake_wall=(snake_wall, 'temple_grey', 0, dict(**OWN, **_l(GN))),
             under_stone=(under_stone, 'temple_moss', 0, dict(**OWN, **_l(GN))), big_arrow=(big_arrow, 'set_wood', 0, _p(.78, .76, .68)), bulb_frame=(bulb_frame, 'set_wood', 0, dict(proud=(.42, .42, .44), polish=.9, stand=.14, **_l((.92, .90, .80)))), old_eye=(old_eye, 'black_glass', 0, dict(proud=(.30, .19, .105), stand=.16, **_l(GN))))
