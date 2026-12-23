"""What was cut into Ancient Aliens' stone, and what was plugged into it later. Drawn new; docs/mods/aliens/KIT.md says which picture each came from."""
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

# its writing: ours, not theirs: every letter in a box five by five. None of them has arms bent the same way round: the first set did, and looked like something nobody wants on a gun
G = ('11111 10001 10101 10001 11011', '11111 00000 11111 10001 10001', '10001 10001 11111 00100 00100', '11111 10000 10111 10001 11111', '11011 11011 00000 11111 10001', '00100 01110 11011 10001 10001', '11111 10101 10101 10001 10001', '10001 11011 01110 00100 11111', '11111 00001 11101 00001 11111', '01110 10001 10101 10001 01110')


def letter(b, m, g, c, s):
    """One letter, s across, its middle at c."""
    q = s / 5
    for r, row in enumerate(G[g % len(G)].split()):
        for k, bit in enumerate(row):
            if bit == '1':
                x, z = c[0] - s / 2 + q * k, c[1] + s / 2 - q * r
                _poly(b, m, box((x, x + q * 1.02), (z - q * 1.02, z)))


def alien_text(b):
    """ALNTXT: it is on every wall, in six colours. It is one word."""
    m = _new(b)
    for j in range(4):
        for i in range(4):
            if (i, j) not in ((3, 1), (0, 3)):
                letter(b, m, 3 * i + 7 * j + i * j, (-1.23 + .82 * i, 1.23 - .82 * j), .66)
    b.put('inlay', F(m))


def eye_delta(b):
    """ILLUMI: it is on the top of the tomb, and on the money, and now it is on this."""
    m = _new(b)
    T = lambda k, o=0: [(0, 1.55 * k + o), (1.62 * k, -1.25 * k + o), (-1.62 * k, -1.25 * k + o)]
    _poly(b, m, T(1.0)), _poly(b, m, T(.84, -.03), 0)
    U, D = S((-.74, -.42), (-.30, -.06), (.24, -.04), (.80, -.42)), S((-.74, -.42), (-.25, -.68), (.25, -.68), (.80, -.42))
    _line(b, m, U, .10), _line(b, m, D, .09), _dot(b, m, (.02, -.36), .235), _dot(b, m, (.02, -.36), .09, 0)
    _line(b, m, S((-.80, -.02), (-.30, .26), (.30, .26), (.78, .0)), .09)
    _line(b, m, S((-.10, -.68), (-.16, -.86), (-.12, -1.00)), .08), _line(b, m, S((.16, -.68), (.38, -.92), (.62, -.94), (.62, -.80)), .075)
    for k in range(5):
        a = math.pi / 2 + (k - 2) * .30
        _line(b, m, [(.55 * math.cos(a) * .6, .30 + .24 * math.sin(a)), (.95 * math.cos(a) * .5, .30 + .50 * math.sin(a))], .05)
    b.put('inlay', F(m))


def _strokes(b, m, SS, k=1.0, c=(0, 0)):
    for P, w in SS:
        Q = S(*[(c[0] + k * x, c[1] + k * z) for x, z in P])
        n = len(Q)
        for i, (a, d) in enumerate(zip(Q, Q[1:])):
            _line(b, m, [a, d], w * (.45 + .55 * math.sin(math.pi * min(1, .12 + .88 * i / n))))


def wolf_night(b):
    """WOLFW05: painted on a rock in light. It sings when you turn your back."""
    m = _new(b)
    _strokes(b, m, [(((-.30, 1.62), (-.22, 1.25), (-.40, .98), (-.72, .62), (-.82, .10), (-.62, -.50), (-.52, -1.10), (-.60, -1.50)), .11), (((-.30, 1.62), (-.08, 1.36), (.10, 1.18), (.26, 1.22), (.20, 1.02), (.34, .82)), .10), (((-.22, 1.25), (-.02, 1.02), (.10, .80), (-.02, .66)), .07),
                    (((.34, .82), (.62, .40), (.86, -.20), (1.02, -.80), (.92, -1.30), (.55, -1.48), (.18, -1.44)), .12), (((.92, -1.30), (1.35, -1.36), (1.62, -1.08), (1.48, -.72)), .10), (((-.60, -1.50), (-.30, -1.50), (-.24, -1.28), (-.20, -.55), (.02, -.10)), .08),
                    (((.18, -1.44), (.10, -1.20), (.26, -.80), (.55, -.62)), .08), (((-.40, .60), (-.28, .28), (-.42, .02), (-.30, -.25)), .06), (((-.12, .52), (.02, .20), (-.10, -.02)), .055), (((.42, .30), (.52, -.05), (.44, -.30)), .055)])
    _dot(b, m, (-1.12, 1.10), .36, line=.06)
    b.put('inlay', F(m))


def bison_wall(b):
    """BISON05."""
    m = _new(b)
    _strokes(b, m, [(((-1.58, -.10), (-1.50, .28), (-1.15, .62), (-.70, 1.02), (-.20, 1.10), (.35, .78), (.90, .62), (1.38, .52), (1.56, .10), (1.42, -.40), (1.38, -1.10)), .13), (((-1.58, -.10), (-1.62, -.42), (-1.38, -.62), (-1.15, -.45), (-1.05, -.75), (-.82, -.92), (-.72, -.55)), .10), (((-1.42, .30), (-1.62, .62), (-1.44, .86)), .085),
                    (((-.72, -.55), (-.30, -.40), (.30, -.48), (.82, -.35)), .10), (((-.72, -.55), (-.66, -1.10), (-.44, -1.14), (-.40, -.45)), .085), (((-.12, -.42), (-.05, -1.15), (.14, -1.15), (.12, -.45)), .075), (((.82, -.35), (1.02, -.72), (.96, -1.14), (1.20, -1.14), (1.38, -1.10)), .09), (((1.56, .10), (1.70, -.18), (1.62, -.52)), .065),
                    (((-.70, 1.02), (-.62, .55), (-.80, .12), (-.60, -.30)), .075), (((-.42, .80), (-.30, .40), (-.45, .10)), .06), (((-1.02, .42), (-1.02, .08), (-1.15, -.18)), .06), (((.35, .50), (.70, .30), (1.0, .32)), .05)])
    _dot(b, m, (-1.30, .10), .065)
    b.put('inlay', F(m))


def idol_face(b):
    """INCDECO1: they look alike, him and the pilot."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for s in (1, -1):
        _poly(b, m, box(sorted((s * .20, s * .98)), (.30, .98)), 0), _poly(b, l, box(sorted((s * .32, s * .84)), (.42, .84))), _poly(b, l, box(sorted((s * .52, s * .66)), (.55, .72)), 0)
        for P in ([(1.12, .98), (1.12, -.62), (1.56, -.62), (1.56, .98), (1.30, .98), (1.30, -.36)], [(.14, 1.18), (1.56, 1.18)], [(.14, 1.52), (.42, 1.52), (.42, 1.36), (.70, 1.36), (.70, 1.52), (.98, 1.52), (.98, 1.36), (1.26, 1.36), (1.26, 1.52), (1.56, 1.52)]):
            _line(b, m, [(s * x, z) for x, z in P], .085, on=0)
    _line(b, m, [(-.16, .30), (-.16, -.10), (-.40, -.10), (-.40, -.34), (.40, -.34), (.40, -.10), (.16, -.10), (.16, .30)], .085, on=0)
    _poly(b, m, box((-1.02, 1.02), (-1.48, -.56)), 0)
    for k in range(5):
        for z0, z1 in ((-.96, -.66), (-1.38, -1.08)):
            _poly(b, m, box((-.90 + .37 * k, -.90 + .37 * k + .30), (z0, z1)))
    for s in (1, -1):
        for k in range(3):
            _line(b, m, [(s * 1.18, -.88 - .26 * k), (s * 1.56, -.88 - .26 * k)], .08, on=0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def sun_calendar(b):
    """AZT_14: it ends in 2012. They had run out of stone."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70)
    for r in (1.48, 1.02, .60):
        _dot(b, m, (0, 0), r, 0, line=.075)
    for k in range(24):
        a = TAU * k / 24
        _dot(b, m, (1.58 * math.cos(a), 1.58 * math.sin(a)), .045, 0)
    for k in range(12):
        a = TAU * k / 12
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        if k % 3 == 0:
            _poly(b, l, [d * 1.42, d * 1.08 + n * .20, d * 1.08 - n * .20])
        else:
            _poly(b, m, [d * 1.12 + n * .14, d * 1.38 + n * .14, d * 1.38 - n * .14, d * 1.12 - n * .14], 0), _dot(b, m, d * 1.25, .06)
    for k in range(8):
        a = TAU * (k + .5) / 8
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        _line(b, m, [d * .70 + n * .16, d * .92, d * .70 - n * .16], .07, on=0)
    for s in (1, -1):
        _poly(b, m, C((s * .10, .10), (s * .24, .26), (s * .42, .20), (s * .34, .02), (s * .18, .0)), 0)
    _line(b, m, [(-.24, -.26), (.24, -.26)], .10, on=0), _poly(b, l, C((0, -.28), (.09, -.36), (.0, -.56), (-.09, -.36)))
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def key_steps(b):
    """EGYPTTRM: up, over, in, and it never gets there."""
    m, l = _new(b), _new(b)
    for j, z in enumerate((.98, -.98)):
        for k in range(3):
            x = -1.70 + 1.16 * k
            P = [(0, -.52), (0, .52), (.86, .52), (.86, -.20), (.30, -.20), (.30, .16), (.56, .16)]
            _line(b, m, [(x + (p if j == 0 else 1.10 - p), z + q) for p, q in P], .135)
    for z in (1.66, .28, -.28, -1.66):
        _poly(b, m, box((-E, E), (z - .055, z + .055)))
    for k in range(9):
        _poly(b, l, [(-1.6 + .40 * k, .13), (-1.47 + .40 * k, 0), (-1.6 + .40 * k, -.13), (-1.73 + .40 * k, 0)])
    k = np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1)
    b.put('raised', F(m) * k), b.put('inlay', F(l) * k)


def last_sun(b):
    """SKYBLT4: the sun going down behind the hills in strips. Something is in front of it."""
    m, d = _new(b), _new(b)
    _dot(b, m, (0, .22), 1.28)
    for k, z in enumerate((.52, .18, -.12, -.38, -.60, -.80)):
        _poly(b, m, box((-1.5, 1.5), (z - .025 - .018 * k, z + .025 + .018 * k)), 0)
    P = [(-1.76, -.62), (-1.30, -.40), (-.95, -.72), (-.55, -.28), (-.20, -.80), (.30, -.62), (.70, -.22), (1.12, -.70), (1.45, -.50), (1.76, -.74), (1.76, -1.76), (-1.76, -1.76)]
    _poly(b, m, [(x, z - .10) for x, z in P], 0), _line(b, m, [(x, z - .16) for x, z in P[:10]], .055)
    for k in range(4):
        _line(b, m, [(-1.7, -1.04 - .13 * k * (1 + .35 * k)), (1.7, -1.04 - .13 * k * (1 + .35 * k))], .035)
    for x in L(-3.2, 3.2, 9):
        _line(b, m, [(x * .28, -.98), (x * .62, -1.74)], .03)
    u = _new(b)
    _poly(b, u, C((-.62, .74), (0, .60), (.62, .74), (.24, .88), (0, .90), (-.24, .88))), _poly(b, u, C((-.24, .86), (0, 1.10), (.24, .86), (0, .82)))
    b.put('inlay', F(m) * (1 - F(u)) * np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1))


def hoop_light(b):
    """7TWDTE: turning. Stand in it."""
    m, rng = _new(b), np.random.default_rng(5)
    for k in range(5):
        for _ in range(7):
            a, n, r = rng.uniform(0, TAU), rng.uniform(.8, 2.4), .98 + .13 * (k - 2)
            _line(b, m, [((r + .10 * math.sin(3 * t + k)) * math.cos(t), (r + .10 * math.sin(3 * t + k)) * math.sin(t)) for t in L(a, a + n, 30)], rng.uniform(.025, .065))
    for k in range(5):
        a = TAU * k / 5 + .3
        _line(b, m, [((1.10 + .5 * q) * math.cos(a + .7 * q), (1.10 + .5 * q) * math.sin(a + .7 * q)) for q in L(0, 1, 16)], .05)
    b.put('inlay', F(m))


def lit_slashes(b):
    """TRML1: the trim off the ship: a slot, a light, a slot, a light, all leaning the way it flies."""
    m, l = _new(b), _new(b)
    for z in (1.08, 0, -1.08):
        _poly(b, m, [(-E, z - .46), (E, z - .46), (E, z + .30), (1.36, z + .46), (-E, z + .46)])
        for k in range(6):
            x = -1.50 + .52 * k
            P = [(x, z - .28), (x + .20, z - .28), (x + .44, z + .26), (x + .24, z + .26)]
            if P[2][0] < 1.66:
                _poly(b, m, P, 0)
                if (k + int(z * 2)) % 3 != 1:
                    _poly(b, l, [(x + .04, z - .22), (x + .17, z - .22), (x + .37, z + .20), (x + .24, z + .20)])
    b.put('raised', F(m)), b.put('inlay', F(l))


def ship_tracks(b):
    """UFOTECH5."""
    m, rng = _new(b), np.random.default_rng(17)
    for _ in range(26):
        x, z = rng.integers(-7, 8, 2) * .22
        P, d = [(x, z)], rng.integers(0, 4)
        for _ in range(rng.integers(2, 5)):
            s = rng.integers(1, 5) * .22
            x, z = np.clip(x + s * (1, 0, -1, 0)[d], -1.58, 1.58), np.clip(z + s * (0, 1, 0, -1)[d], -1.58, 1.58)
            P.append((x, z))
            d = (d + rng.choice([1, 3])) % 4
        _line(b, m, P, rng.choice([.035, .05, .075]))
        if rng.random() < .5:
            _poly(b, m, box((x - .09, x + .09), (z - .09, z + .09)))
    b.put('inlay', F(m))


def field_mark(b):
    """Cut into the wheat one night, seen only from the air."""
    m = _new(b)
    _dot(b, m, (0, 0), 1.62, line=.10), _dot(b, m, (0, 0), .52, line=.10), _dot(b, m, (0, 0), .20)
    for k in range(6):
        a = TAU * k / 6
        for q in range(5):
            r, t = .72 + .19 * q, a + .20 * q
            _dot(b, m, (r * math.cos(t), r * math.sin(t)), .17 - .024 * q)
        _line(b, m, [(1.62 * math.cos(a + .5), 1.62 * math.sin(a + .5)), (1.30 * math.cos(a + .5), 1.30 * math.sin(a + .5))], .07)
    b.put('inlay', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
MAG, TEAL, VIO, LIME, ORG = (1.0, .025, .33), (.020, .60, .78), (.36, .12, 1.0), (.30, .86, .040), (1.0, .26, .018)
OWN = dict(proud='own', stand=.16)
SHEET = dict(alien_text=(alien_text, 'ship_hull', 0, _l(MAG)), eye_delta=(eye_delta, 'tomb_sand', 0, _l(MAG)), wolf_night=(wolf_night, 'brick_violet', 0, _l(MAG)), bison_wall=(bison_wall, 'idol_brown', 0, _l(VIO)), idol_face=(idol_face, 'idol_brown', 0, dict(**OWN, **_l(TEAL))), sun_calendar=(sun_calendar, 'tomb_sand', 0, dict(**OWN, **_p(.42, .035, .016))), key_steps=(key_steps, 'brick_teal', 0, dict(**OWN, **_p(.62, .22, .030))),
             last_sun=(last_sun, 'star_violet', 0, _l((1.0, .16, .10))), hoop_light=(hoop_light, 'ship_hull', 0, _l(TEAL)), lit_slashes=(lit_slashes, 'ship_hull', 0, dict(**OWN, **_l(LIME))), ship_tracks=(ship_tracks, 'ship_hull', 0, _l(ORG)), field_mark=(field_mark, 'star_orange', 0, _p(.78, .56, .20)))
