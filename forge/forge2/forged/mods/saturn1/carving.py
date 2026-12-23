"""What is stencilled, bolted and lit in Back to Saturn X, episode one. Drawn new; docs/mods/saturn1/KIT.md says which picture each came from."""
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


def big_fan(b):
    """FAN128: it keeps the whole town breathing. It has a bite out of it."""
    m, c = _new(b), _new(b)
    _dot(b, c, (0, 0), 1.70)
    for r, w in ((1.66, .10), (1.30, .055), (.96, .055), (.64, .055)):
        _dot(b, m, (0, 0), r, line=w)
    for k in range(18):
        a = TAU * k / 18
        d, n = np.array(pol(1, a)), np.array(pol(1, a + TAU / 4))
        _poly(b, m, [d * .30 + n * .03, d * 1.66 + n * .10, d * 1.66 - n * .04, d * .30 - n * .03])
    _dot(b, m, (0, 0), .36), _dot(b, m, (0, 0), .27, 0, line=.045)
    b.put('raised', F(m)), b.put('cut', F(c) * (1 - F(m)))


def ship_ring(b):
    """SHNPRT08: step in. It draws a line round you, and then you are the other line."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-E, E, -E, E, .30)), _dot(b, m, (0, 0), 1.52, 0), _dot(b, l, (0, 0), 1.45, line=.13)
    q = _new(b)
    for a, off in ((.95, -.42), (.95, -.14), (.95, .16), (.95, .46), (-.55, -.20), (-.55, .24), (.15, .05)):
        d, n = np.array(pol(1, a)), np.array(pol(1, a + TAU / 4))
        _line(b, q, [n * off - d * 1.6, n * off + d * 1.6], .075)
    k = _new(b)
    _dot(b, k, (0, 0), 1.34)
    b.put('raised', F(m)), b.put('inlay', np.maximum(F(l), F(q) * F(k)))


def cell_keys(b):
    """KEYB3264: this door, this colour."""
    m = _new(b)
    for i in (0, 1):
        for j in range(4):
            c = (-.84 + 1.68 * i, 1.29 - .86 * j)
            for s in (1, -1):
                for q in range(5):
                    z = c[1] + .30 - .15 * q
                    w = .62 - .16 * abs(q - 2)
                    _poly(b, m, box(sorted((c[0] + s * .10, c[0] + s * w)), (z - .055, z + .055)))
            _poly(b, m, box((c[0] - .62, c[0] + .62), (c[1] - .035, c[1] + .035)), 0)
    b.put('inlay', F(m))


def face_door(b):
    """MTRST1S: they say it is a pump. It has a mouth."""
    m, l, c = _new(b), _new(b), _new(b)
    _poly(b, m, [(-1.10, 1.68), (1.10, 1.68), (1.62, 1.0), (1.70, -.20), (1.40, -1.10), (.95, -1.68), (-.95, -1.68), (-1.40, -1.10), (-1.70, -.20), (-1.62, 1.0)])
    for s in (1, -1):
        _poly(b, m, [(s * .22, .92), (s * 1.10, 1.02), (s * 1.24, .56), (s * .40, .34)], 0), _poly(b, l, [(s * .34, .82), (s * 1.02, .90), (s * 1.12, .62), (s * .44, .46)])
        _line(b, m, [(s * 1.38, .20), (s * 1.02, -.02), (s * 1.02, -.78), (s * .66, -1.30)], .075, on=0)
        _dot(b, m, (s * 1.34, -.30), .16, 0), _dot(b, m, (s * 1.34, -.30), .09)
    _poly(b, m, cham(-.74, .74, -.98, -.02, .16), 0)
    for k in range(4):
        _poly(b, m, cham(-.66, .66, -.90 + .22 * k, -.76 + .22 * k, .03))
    _poly(b, m, cham(-.40, .40, 1.18, 1.50, .06), 0), _poly(b, l, cham(-.32, .32, 1.25, 1.43, .04))
    b.put('raised', F(m)), b.put('inlay', F(l))


def cage_x(b):
    """LITFCBLU: a lamp, a grille, a cross to stop you taking it."""
    m, l, h = _new(b), _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for P in ([(-1.36, 1.50), (1.36, 1.50), (0, .20)], [(-1.36, -1.50), (1.36, -1.50), (0, -.20)], [(-1.50, 1.36), (-1.50, -1.36), (-.20, 0)], [(1.50, 1.36), (1.50, -1.36), (.20, 0)]):
        _poly(b, m, P, 0), _poly(b, l, P)
    for q in L(-3.2, 3.2, 25):
        _line(b, h, [(q - 1.8, -1.8), (q + 1.8, 1.8)], .075), _line(b, h, [(q - 1.8, 1.8), (q + 1.8, -1.8)], .075)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)) * (1 - F(h)))


def loose_wire(b):
    """TECHCBL2: that panel was never put back."""
    m, c = _new(b), _new(b)
    _poly(b, m, box((-E, E), (1.02, E))), _poly(b, m, box((-E, E), (-E, -1.02)))
    for s in (1, -1):
        for x in L(-1.5, 1.5, 7):
            _dot(b, m, (x, s * 1.38), .09, 0)
    h = np.zeros((b.h, b.w), np.float32)
    rng = np.random.default_rng(8)
    for z0, z1, w in ((-.62, .30, .30), (.60, -.38, .26), (-.10, .62, .22), (.22, -.74, .20), (-.40, -.05, .16)):
        P = S((-1.9, z0), (-.9, z0 + rng.uniform(-.25, .25)), (.0, (z0 + z1) / 2 + rng.uniform(-.35, .35)), (.9, z1 + rng.uniform(-.2, .2)), (1.9, z1))
        o, e = _new(b), _new(b)
        _line(b, o, P, w * .72), _line(b, e, P, w * 1.05)
        h = np.where(o > 0, 1, np.where(e > 0, 0, h))
    k = inside(b)
    b.put('raised', np.maximum(h, F(m)).astype(np.float32) * k)


def you_are_here(b):
    """ZZHUB21: it is always wrong, and it is always the only one."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-E, E, -E, E, .14)), _poly(b, m, cham(-1.54, 1.54, -1.54, 1.54, .10), 0)
    P = [(-1.20, -.42), (-1.20, .20), (-.78, .20), (-.78, .92), (-.20, .92), (-.20, .56), (.30, .56), (.30, .92), (.92, .92), (.92, .26), (1.20, .26), (1.20, -.60), (.72, -.60), (.72, -.20), (.20, -.20), (.20, -.60), (-.62, -.60), (-.62, -.42), (-1.20, -.42)]
    _line(b, l, P, .06)
    for a, c in (((-.78, .20), (-.20, .20)), ((-.20, .56), (-.20, -.05)), ((.30, .56), (.30, .05)), ((.92, .26), (.55, .26))):
        _line(b, l, [a, c], .045)
    _dot(b, l, (.02, .24), .11)
    b.put('raised', F(m)), b.words('YOU WERE HERE', (0, -1.12), .20, 'inlay', kind='plain', track=.02), b.words('LEVEL 2', (0, 1.26), .17, 'inlay', kind='plain', track=.03)
    b.put('inlay', np.maximum(F(l), 0))


def pipe_turn(b):
    """PIPECR11: hot. The other ones were green."""
    r = _new(b).astype(np.float32)
    for k in range(5):
        q = 1.54 - .36 * k
        P = [(-1.9, q), (q, q), (q, -1.9)]
        a = _new(b)
        _line(b, a, P, .30)
        r = np.maximum(r, F(a))
        for x, z in ((q - .26, q), (q, q - .26)):
            j = _new(b)
            _poly(b, j, box((x - .07, x + .07), (z - .17, z + .17)) if z == q else box((x - .17, x + .17), (z - .07, z + .07)))
            r = np.where(j > 0, .55, r)
    b.put('raised', (r * inside(b)).astype(np.float32))


def sorry_text(b):
    """ZESSEL53: the message at the way out."""
    m = _new(b)
    for s in (1, -1):
        for k in range(5):
            z = 1.40 - .40 * k
            _poly(b, m, [(s * 1.24, z), (s * 1.62, z + .22), (s * 1.62, z + .02), (s * 1.24, z - .20)])
    _poly(b, m, [(0, .62), (.44, .08), (.20, .08), (0, .32), (-.20, .08), (-.44, .08)])
    b.words('EXIT', (0, 1.14), .46, 'inlay', kind='plain', track=.04), b.words('MIND THE STEP', (0, -.98), .21, 'inlay', kind='plain', track=.02), b.words('THERE IS NO STEP', (0, -1.36), .17, 'inlay', kind='plain', track=.02)
    b.put('inlay', F(m))


def push_two(b):
    """DOORBG4: two halves, a seam that slants, and stripes nobody painted straight."""
    m, p = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E)))
    for s in (1, -1):
        _poly(b, m, [(s * .30, 1.46), (s * 1.42, 1.46), (s * 1.42, .30), (s * .92, .02), (s * .30, .02)], 0), _poly(b, m, [(s * .42, 1.32), (s * 1.28, 1.32), (s * 1.28, .38), (s * .88, .16), (s * .42, .16)])
        for k in range(3):
            _line(b, m, [(s * .60, 1.08 - .26 * k), (s * 1.10, 1.08 - .26 * k)], .08, on=0)
        for k in range(3):
            _poly(b, p, [(s * (.34 + .42 * k), -1.02), (s * (.56 + .42 * k), -1.02), (s * (.36 + .42 * k), -.42), (s * (.14 + .42 * k), -.42)])
        _poly(b, m, [(s * 1.42, -1.26), (s * .22, -1.26), (s * .22, -1.50), (s * 1.42, -1.50)], 0)
    _line(b, m, [(0, 1.76), (0, .50), (.12, .30), (-.12, -.10), (0, -.30), (0, -1.76)], .06, on=0)
    b.put('raised', F(m)), b.put('inlay', F(p))


def tape_face(b):
    """M_DOOM: what everybody saw first. It was already in the machine."""
    m, l = _new(b), _new(b)
    _poly(b, m, cham(-E, E, -1.16, 1.16, .12)), _poly(b, m, cham(-1.06, .74, -.76, .56, .06), 0)
    for s in (1, -1):
        for k in range(7):
            _line(b, m, [(s * 1.30, -.80 + .24 * k), (s * 1.58, -.80 + .24 * k)], .07, on=0)
    _dot(b, l, (-.62, -.10), .30), _dot(b, l, (-.62, -.10), .17, 0), _dot(b, l, (.30, -.10), .40), _dot(b, l, (.30, -.10), .17, 0)
    _poly(b, m, cham(.86, 1.16, -.72, .52, .08), 0), _poly(b, m, cham(.92, 1.10, -.10, .28, .05))
    for k in range(3):
        _dot(b, l, (.92 + .10 * k, -.90), .03)
    b.put('raised', F(m)), b.words('PLAY', (-.70, .84), .17, 'inlay', kind='plain', track=.04), b.put('inlay', F(l))


def small_blue(b):
    """ZZSUNK10: the map under the water: the air is going out of something."""
    m, rng = _new(b), np.random.default_rng(12)
    got = []
    while len(got) < 17:
        r = rng.choice([.30, .22, .16, .10, .07])
        c = rng.uniform(-1.45, 1.45, 2)
        if all(np.hypot(*(c - q)) > r + s + .08 for q, s in got):
            got.append((c, r))
            _dot(b, m, c, r)
            if r > .09:
                _dot(b, m, c, r * .74, 0), _line(b, m, [pol(r * .48, a, c) for a in L(1.9, 2.9, 8)], r * .20)
    b.put('inlay', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.16)
CY, RD = (.12, .66, .95), (1.0, .045, .025)
SHEET = dict(big_fan=(big_fan, 'fan_iron', 0, dict(**OWN)), ship_ring=(ship_ring, 'fan_iron', 0, dict(**OWN, **_l(CY))), cell_keys=(cell_keys, 'deck_black', 0, _l((1.0, .74, .10))), face_door=(face_door, 'town_grey', 0, dict(**OWN, **_l(RD))), cage_x=(cage_x, 'bronze_black', 0, dict(**OWN, **_l((1.0, .44, .060)))), loose_wire=(loose_wire, 'bronze_black', 0, dict(**OWN)),
             you_are_here=(you_are_here, 'deck_black', 0, dict(**OWN, **_l(RD))), pipe_turn=(pipe_turn, 'bronze_moss', 0, dict(**OWN)), sorry_text=(sorry_text, 'town_brown', 0, _p(.66, .62, .52)), push_two=(push_two, 'town_olive', 0, dict(**OWN, **_p(.52, .34, .050))), tape_face=(tape_face, 'deck_black', 0, dict(**OWN, **_l((.62, .74, .78)))), small_blue=(small_blue, 'town_grey', 0, _p(.030, .200, .340)))
