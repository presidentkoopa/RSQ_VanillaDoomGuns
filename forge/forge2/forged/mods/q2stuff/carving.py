"""What the Strogg press into a plate. Drawn new; docs/mods/q2stuff/KIT.md says which skin each came from."""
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


def _cham(x0, x1, z0, z1, c):
    return [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]


def boat_cut(b):
    """BFG10K: the line where two halves of it meet: along, down, twice under an arch, and away."""
    m = _new(b)
    A = lambda x: [(x - .30 + .30 * (1 - math.cos(t)) * 1.0, -.95 + .52 * math.sin(t)) for t in L(0, math.pi, 12)]
    P = [(-E, .92), (-1.22, .92), (-.92, .50), (-.92, -.62), (-.92, -.95), *A(-.62 + 0), *A(.08), (.38, -.95), (.62, -.95), (.98, -.52), (E, -.52)]
    _line(b, m, P, .085), _line(b, m, [(-E, 1.24), (-1.08, 1.24), (-.60, .74), (.72, .74), (1.02, 1.04), (E, 1.04)], .055)
    for x in (-1.45, 1.40):
        _dot(b, m, (x, .22 if x < 0 else .30), .10, line=.045)
    b.put('cut', F(m))


def heat_slots(b):
    """Blaster: the cover came off and nobody put it back."""
    r, h = _new(b), _new(b)
    _poly(b, r, _cham(-1.46, 1.46, -.98, .98, .30)), _poly(b, r, _cham(-1.24, 1.24, -.76, .76, .18), 0)
    for k in range(4):
        x = -.90 + .60 * k
        _poly(b, h, [(x - .19, -.56), (x + .15, -.56), (x + .21, .56), (x - .13, .56)])
    for s in (1, -1):
        for k in range(5):
            _poly(b, r, box((-1.2 + .52 * k, -.88 + .52 * k), sorted((s * 1.30, s * 1.44))))
    b.put('raised', F(r)), b.put('inlay', F(h))


def cell_windows(b):
    """Cells: two windows and three straps, with more bolts than it needs."""
    m, l = _new(b), _new(b)
    for x in (-1.42, 0, 1.42):
        _poly(b, m, box((x - .26, x + .26), (-E, E)))
        for k in range(7):
            _dot(b, m, (x, -1.44 + .48 * k), .085, 0)
    for z in (-1.60, 0, 1.60):
        _poly(b, m, box((-E, E), (z - .13, z + .13)))
    for x in (-.71, .71):
        for z in (-.80, .80):
            _poly(b, l, _cham(x - .38, x + .38, z - .60, z + .60, .10))
    b.put('raised', F(m)), b.put('inlay', F(l))


def vent_diag(b):
    """Silencer: three cuts, slanted, and a step."""
    c, r = _new(b), _new(b)
    for k in range(3):
        x = -.95 + .78 * k
        _poly(b, c, [(x - .26, -.80), (x + .04, -.80), (x + .52, .72), (x + .22, .72)])
    _poly(b, r, [(-E, 1.16), (.30, 1.16), (.58, 1.42), (E, 1.42), (E, 1.62), (.48, 1.62), (.20, 1.36), (-E, 1.36)]), _poly(b, r, box((-E, E), (-1.42, -1.20)))
    b.put('cut', F(c)), b.put('raised', F(r))


_N = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}


def digit(b, m, d, c, w, h, on=255):
    """Its numbers: stencil bars, a gap at every corner."""
    x, z, t, g = c[0], c[1], w * .34, w * .035
    W, H = w / 2, h / 2
    B = dict(a=[(-W, H), (W, H), (W - t * .55, H - t), (-W + t * .55, H - t)], d=[(-W, -H), (W, -H), (W - t * .55, -H + t), (-W + t * .55, -H + t)], g=[(-W + t * .5, 0), (-W + t, t / 2), (W - t, t / 2), (W - t * .5, 0), (W - t, -t / 2), (-W + t, -t / 2)],
             f=[(-W, H - t * .35), (-W + t, H - t * 1.15), (-W + t, t * .75), (-W, g * 2)], b=[(W, H - t * .35), (W - t, H - t * 1.15), (W - t, t * .75), (W, g * 2)], e=[(-W, -H + t * .35), (-W + t, -H + t * 1.15), (-W + t, -t * .75), (-W, -g * 2)], c=[(W, -H + t * .35), (W - t, -H + t * 1.15), (W - t, -t * .75), (W, -g * 2)])
    for k in _N[d]:
        _poly(b, m, [(x + p, z + q) for p, q in B[k]], on)


def stencil_num(b):
    """g_grenadelauncher, QFNT: the number of the one who carried it before."""
    m = _new(b)
    digit(b, m, '0', (-.80, .16), 1.20, 2.10), digit(b, m, '5', (.80, .16), 1.20, 2.10)
    for k in range(9):
        w = .09 if k % 3 else .17
        _poly(b, m, box((-1.36 + .33 * k, -1.36 + .33 * k + w), (-1.52, -1.20)))
    b.put('inlay', F(m))


def key_board(b):
    """YellowKey: turn the card over and this is the back of it."""
    m, l = _new(b), _new(b)
    _poly(b, l, _cham(-1.50, 1.50, .52, 1.52, .22))
    for k in range(4):
        _poly(b, l, box((-1.32, 1.32), (.70 + .20 * k, .72 + .20 * k)), 0)
    rng = np.random.default_rng(5)
    for k in range(4):
        for _ in range(9):
            x = rng.uniform(-1.25, 1.1)
            _poly(b, l, box((x, x + rng.uniform(.04, .16)), (.74 + .20 * k, .86 + .20 * k)), 0)
    for k in range(7):
        _dot(b, m, (-1.26 + .42 * k, -1.52), .14)
    for x, w, z, h in ((-1.05, .36, -.30, .28), (0, .46, -.24, .34), (1.05, .36, -.30, .28), (-.55, .22, -.98, .16), (.55, .22, -.98, .16)):
        _poly(b, m, box((x - w, x + w), (z - h, z + h)))
    for x in (-1.05, -.55, 0, .55, 1.05):
        _line(b, l, [(x, -1.30), (x, .50)], .055)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def injectors(b):
    """MediumHealth: two needles in their tray. One of them has been used."""
    r, l, c = _new(b), _new(b), _new(b)
    _poly(b, c, _cham(-1.58, 1.58, -1.50, 1.50, .20))
    for x in (-.72, .72):
        _poly(b, r, box((x - .10, x + .10), (-1.36, 1.36))), _poly(b, r, box((x - .40, x + .40), (1.08, 1.24))), _poly(b, r, _cham(x - .30, x + .30, -.70, .84, .08))
        _poly(b, r, [(x - .10, -1.0), (x + .10, -1.0), (x + .02, -1.42), (x - .02, -1.42)])
        for k in range(6 if x < 0 else 2):
            _poly(b, l, box((x - .36, x + .36), (-.58 + .235 * k, -.45 + .235 * k)))
    b.put('cut', F(c) * (1 - F(r)) * (1 - F(l)) * .8), b.put('inlay', F(l)), b.put('raised', F(r) * (1 - F(l)))


def rope_band(b):
    """Barrel: a twisted band pressed round it, and rivets over."""
    r = _new(b)
    for k in range(-1, 9):
        x = -1.74 + .435 * k
        _poly(b, r, C((x + .02, -.40), (x + .30, -.36), (x + .62, .10), (x + .74, .40), (x + .42, .36), (x + .10, -.10)))
    r = (r * (np.abs(b.Z) < .5)).astype(np.uint8) if hasattr(b, 'Z') else r
    for s in (1, -1):
        _poly(b, r, box((-E, E), sorted((s * .56, s * .72))))
        for k in range(5):
            _dot(b, r, (-1.40 + .70 * k, s * 1.16), .15)
        _poly(b, r, box((-E, E), sorted((s * 1.56, s * 1.70))))
    b.put('raised', F(r))


def coil_board(b):
    """g_railgun: looking in at the side while it is on."""
    m, l = _new(b), _new(b)
    _poly(b, m, _cham(-E, E, -1.42, 1.42, .40)), _poly(b, m, _cham(-1.52, 1.52, -1.20, 1.20, .30), 0)
    for k in range(6):
        x = -1.16 + .464 * k
        _poly(b, l, _cham(x - .155, x + .155, -.18, .92, .06)), _poly(b, l, box((x - .10, x + .10), (.02, .12)), 0), _poly(b, l, box((x - .10, x + .10), (.56, .66)), 0)
        _line(b, l, [(x, -.18), (x, -.46), (x + (.232 if k % 2 == 0 else -.232), -.62), (x + (.232 if k % 2 == 0 else -.232), -.96)], .06)
    _line(b, l, [(-1.34, -.98), (1.34, -.98)], .08)
    b.put('raised', F(m)), b.put('inlay', F(l))


def their_words(b):
    """screen/skin: what it says on the panel on your chest. Ours, not a real alphabet: every letter is hooks and stops."""
    G = {0: [[(0, 1), (0, 0), (.6, 0)], [(.35, 1), (.35, .45)]], 1: [[(0, 1), (.6, 1), (.6, .5), (0, .5)], [(.3, .5), (.3, 0)]], 2: [[(0, 0), (0, 1), (.6, 1)], [(0, .45), (.4, .45)], [(.6, .45), (.6, 0)]], 3: [[(0, 1), (.6, .5), (0, 0)], [(.6, 1), (.6, .85)]], 4: [[(.6, 1), (0, 1), (0, .5), (.6, .5), (.6, 0)], [(0, .2), (0, 0)]], 5: [[(0, 1), (0, 0)], [(.3, 1), (.3, .35)], [(.6, 1), (.6, 0), (.3, 0)]], 6: [[(0, 0), (0, .6), (.6, .6), (.6, 0)], [(.15, 1), (.45, 1)]]}
    m = _new(b)
    for r, row in enumerate(([0, 4, 1, 6, 2], [5, 3, 2], [6, 0, 5, 1], [2, 4])):
        for k, g in enumerate(row):
            for P in G[g]:
                _line(b, m, [(-1.46 + .62 * k + x * .66, .92 - .80 * r + z * .56) for x, z in P], .095)
    for k in range(3):
        _poly(b, m, box((.98 + .20 * k, 1.10 + .20 * k), (-1.48, -1.48 + .22 * (k + 1))))
    b.put('inlay', F(m))


def back_bone(b):
    """Tank: chrome down the middle of its back, where you are supposed to shoot."""
    r, l = _new(b), _new(b)
    for k in range(6):
        z = 1.44 - .575 * k
        w = .46 - .02 * k
        _poly(b, r, [(0, z + .26), (w * .55, z + .20), (w, z + .02), (w * .72, z - .22), (0, z - .30), (-w * .72, z - .22), (-w, z + .02), (-w * .55, z + .20)])
        for s in (1, -1):
            P = S((s * (w + .10), z + .02), (s * .92, z + .10), (s * 1.34, z - .02), (s * 1.66, z - .30))
            for a, c, q in zip(P, P[1:], L(.24, .10, len(P))):
                _line(b, r, [a, c], q)
        _poly(b, l, _cham(-.13, .13, z - .12, z + .12, .05))
    k = np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1)
    b.put('raised', F(r) * (1 - F(l)) * k), b.put('inlay', F(l) * k)


def rounds(b):
    """Bullets, Slugs: the top of the box: a hundred of them, looking at you."""
    m, r = _new(b), _new(b)
    _poly(b, r, box((-E, E), (-E, E))), _poly(b, r, box((-1.52, 1.52), (-1.52, 1.52)), 0)
    for j in range(6):
        for i in range(6 - j % 2):
            c = (-1.26 + .505 * i + (j % 2) * .252, -1.22 + .488 * j)
            _dot(b, m, c, .215), _dot(b, m, c, .125, 0), _dot(b, m, c, .075)
    b.put('raised', F(r)), b.put('inlay', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.15)
SHEET = dict(boat_cut=(boat_cut, 'bfg_black', 0, {}), heat_slots=(heat_slots, 'gun_violet', 0, dict(**OWN, **_l((1.0, .22, .012)))), cell_windows=(cell_windows, 'gun_violet', 0, dict(**OWN, **_l((.20, .72, .040)))), vent_diag=(vent_diag, 'gun_violet', 0, dict(**OWN)), stencil_num=(stencil_num, 'gren_red', 0, _p(.030, .022, .018)),
             key_board=(key_board, 'card_orange', 0, dict(proud=(.10, .085, .075), stand=.13, **_l((1.0, .52, .05)))), injectors=(injectors, 'med_green', 0, dict(proud=(.42, .42, .44), polish=1.2, stand=.12, **_p(.78, .30, .05))), rope_band=(rope_band, 'drum_grey', 0, dict(**OWN)), coil_board=(coil_board, 'bfg_black', 0, dict(**OWN, **_l((1.0, .040, .015)))),
             their_words=(their_words, 'rocket_olive', 0, _l((.24, .62, .98))), back_bone=(back_bone, 'case_rust', 0, dict(proud=(.62, .62, .64), polish=1.3, stand=.17, **_l((1.0, .10, .02)))), rounds=(rounds, 'case_rust', 0, dict(**OWN, **_p(.62, .40, .17))))
