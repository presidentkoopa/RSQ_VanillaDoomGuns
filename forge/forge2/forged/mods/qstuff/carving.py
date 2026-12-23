"""What is hammered into QStuff Ultra's iron. Drawn new; docs/mods/qstuff/KIT.md says which skin each came from."""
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


def stitched(b):
    """spikemine: five pieces, one thread. It was in a hurry to be finished."""
    m, c = _new(b), _new(b)
    for P in (((-E, .55), (-.9, .70), (-.35, .30), (.05, .45), (.62, 1.0), (.75, E)), ((-.35, .30), (-.45, -.35), (-.10, -.95), (-.25, -E)), ((.05, .45), (.75, .10), (1.15, -.35), (E, -.42)), ((-.10, -.95), (.55, -1.05), (1.15, -.35))):
        Q = S(*P)
        _line(b, c, Q, .06)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(Q), axis=0).T))]
        for s in np.arange(.14, d[-1] - .08, .235):
            p = np.array([np.interp(s, d, np.array(Q)[:, j]) for j in (0, 1)])
            t = np.array([np.interp(s + .04, d, np.array(Q)[:, j]) - np.interp(s - .04, d, np.array(Q)[:, j]) for j in (0, 1)])
            t /= np.hypot(*t) + 1e-9
            n = np.array([-t[1], t[0]])
            _line(b, m, [p + n * .17 + t * .05, p - n * .17 - t * .05], .062)
    b.put('cut', F(c) * (1 - F(m))), b.put('raised', F(m))


def rivet_frame(b):
    """MEGAhealth: a frame with a rivet every inch, and a slot at the bottom for whatever drips."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-E, E), (-E, E))), _poly(b, m, box((-1.16, 1.16), (-1.16, 1.16)), 0)
    for k in range(7):
        q = -1.44 + .48 * k
        for p in ((q, 1.44), (q, -1.44), (1.44, q), (-1.44, q)):
            _dot(b, m, p, .125, 0), _dot(b, m, p, .085)
    _poly(b, m, box((-.94, .94), (-.42, .94))), _poly(b, m, box((-.72, .72), (-.20, .72)), 0)
    _poly(b, l, C((0, .66), (.10, .40), (.30, .12), (.24, -.12), (0, -.18), (-.24, -.12), (-.30, .12), (-.10, .40)))
    _poly(b, l, box((-.80, .80), (-.94, -.66)))
    for x in (-.4, 0, .4):
        _poly(b, l, box((x - .03, x + .03), (-.94, -.66)), 0)
    b.put('raised', F(m)), b.put('inlay', F(l))


def nail_row(b):
    """NailSmall, NailLarge: how many are left."""
    m = _new(b)
    for k in range(7):
        x, u = -1.38 + .46 * k, .10 * (k % 2)
        _poly(b, m, box((x - .17, x + .17), (1.18 - u, 1.36 - u))), _poly(b, m, [(x - .085, 1.18 - u), (x + .085, 1.18 - u), (x + .085, -.86 - u), (x, -1.36 - u), (x - .085, -.86 - u)])
    b.put('inlay', F(m))


def cell_coils(b):
    """Plasmalarge: white fire on a wire, red glass under it, and studs you should not touch both of."""
    m, l = _new(b), _new(b)
    for z in (.98, -.42):
        _poly(b, m, box((-E, E), (z - .56, z + .56))), _poly(b, m, box((-1.18, 1.18), (z - .32, z + .32)), 0)
        _line(b, l, [(-1.10, z), (1.10, z)], .055)
        for x in L(-.84, .84, 5):
            _poly(b, l, C((x - .13, z), (x, z + .20), (x + .13, z), (x, z - .20)))
        for s in (1, -1):
            _poly(b, m, box(sorted((s * 1.34, s * 1.58)), (z - .12, z + .12)), 0), _poly(b, l, box(sorted((s * 1.40, s * 1.52)), (z - .06, z + .06)))
    for k in range(9):
        _poly(b, m, box((-1.70 + .425 * k - .045, -1.70 + .425 * k + .045), (-1.70, -1.14)))
    b.put('raised', F(m)), b.put('inlay', F(l))


def shield_boards(b):
    """empathy: a round of boards, iron on it, and the place where it stopped something."""
    m, c, l = _new(b), _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70), _dot(b, m, (0, 0), 1.48, 0)
    d = _new(b)
    _dot(b, d, (0, 0), 1.48)
    for x in L(-1.2, 1.2, 7):
        _line(b, c, [(x, -1.6), (x, 1.6)], .045)
    for z in (.62, -.62):
        w = math.sqrt(1.6 ** 2 - z * z)
        _line(b, m, [(-w, z), (w, z)], .24)
        for x in L(-w + .28, w - .28, 5):
            _dot(b, m, (x, z), .07, 0)
    for k in range(16):
        a = TAU * k / 16
        _dot(b, m, (1.59 * math.cos(a), 1.59 * math.sin(a)), .06, 0)
    rng = np.random.default_rng(4)
    n = 22
    _poly(b, l, [((.62 if k % 2 else .26) * rng.uniform(.6, 1.15) * math.cos(TAU * k / n) + .05, (.62 if k % 2 else .26) * rng.uniform(.6, 1.15) * math.sin(TAU * k / n)) for k in range(n)])
    _line(b, l, [(.05, -.1), (.10, -.95)], .10), _line(b, l, [(-.18, -.1), (-.2, -.55)], .07)
    b.put('raised', F(m) * (1 - F(l))), b.put('cut', F(c) * F(d) * (1 - F(m)) * (1 - F(l))), b.put('inlay', F(l))


def four_runes(b):
    """SB_RUNE1-4: you need all four. These four are ours."""
    m = _new(b)
    q = lambda r, a, n, x=0, z=0: [(x + r * math.cos(t), z + r * math.sin(t)) for t in L(a, a + n, 30)]
    R = ([q(.36, 0, TAU, 0, .22), [(-.36, -.42), (.36, -.42)], [(-.18, -.66), (.18, -.66)]], [[(-.36, -.60), (-.36, .60), (.36, .60), (.36, -.24), (-.02, -.24), (-.02, .22)]],              # an eye over water, a way in, a comb, a hook with a stone
         [[(-.36, .56), (.36, .56)], [(-.36, .56), (-.36, -.10)], [(0, .56), (0, -.60)], [(.36, .56), (.36, -.10)]], [q(.32, math.pi, -math.pi * 1.25, 0, .30), [(-.32, .30), (-.32, -.62)], q(.07, 0, TAU, .16, -.42)])
    for k, G in enumerate(R):
        c = (-.84 + 1.68 * (k % 2), .84 - 1.68 * (k // 2))
        O = ((-.9, -1), (.9, -1), (1, -.9), (1, .9), (.9, 1), (-.9, 1), (-1, .9), (-1, -.9))
        _poly(b, m, [(c[0] + x * .74, c[1] + z * .76) for x, z in O]), _poly(b, m, [(c[0] + x * .66, c[1] + z * .68) for x, z in O], 0)
        for P in G:
            _line(b, m, [(c[0] + x, c[1] + z * .82) for x, z in P], .125)
    b.put('inlay', F(m))


def belly_ribs(b):
    """LightGunPickup: the underside of the Thunderbolt, a rib at a time."""
    r = _new(b)
    for k in range(7):
        z = -1.62 + .47 * k
        _poly(b, r, [(-1.60, z), (-1.30, z + .17), (1.30, z + .17), (1.60, z), (1.60, z + .16), (1.30, z + .35), (-1.30, z + .35), (-1.60, z + .16)])
    for s in (1, -1):
        for k in range(7):
            _dot(b, r, (s * 1.46, -1.40 + .47 * k + .02), .05, 0)
    b.put('raised', F(r))


def plait(b):
    """v_hammer: what holds the head on: cord, gone round until there was no more cord."""
    h = _new(b).astype(np.float32)
    seg = [(math.cos(TAU * x / 1.75 + TAU * q / 3), x, q) for q in range(3) for x in np.arange(-1.9, 1.9, .05)]        # the ones on top last
    f = lambda x, q: (x, .56 * math.sin(TAU * x / 1.75 + TAU * q / 3))
    for _, x, q in sorted(seg):
        o, e = _new(b), _new(b)
        P = [f(x - .06, q), f(x, q), f(x + .06, q)]
        _line(b, e, P, .40), _line(b, o, [f(x - .12, q), f(x, q), f(x + .12, q)], .29)
        h = np.where(o > 0, 255, np.where(e > 0, 0, h))
    m = _new(b)
    for s in (1, -1):
        for k in range(3):
            _poly(b, m, box((-E, E), sorted((s * (.98 + .26 * k), s * (1.15 + .26 * k)))))
    k = np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1)
    b.put('raised', np.maximum(h / 255, F(m)).astype(np.float32) * k)


def hot_teeth(b):
    """LavaNailgun: teeth down the side, and it is hot between them."""
    r, l = _new(b), _new(b)
    _poly(b, l, box((-1.62, 1.62), (-1.05, 1.05)))
    _poly(b, r, box((-E, E), (1.05, 1.62))), _poly(b, r, box((-E, E), (-1.62, -1.05)))
    for k in range(6):
        x = -1.38 + .55 * k
        _poly(b, r, [(x - .24, 1.1), (x + .24, 1.1), (x + .10, -.10), (x, -.24), (x - .10, -.10)]), _poly(b, r, [(x + .275 - .24, -1.1), (x + .275 + .24, -1.1), (x + .275 + .10, .02), (x + .275, .16), (x + .275 - .10, .02)] if k < 5 else [(0, 0), (0, 0), (0, 0)])
    for s in (1, -1):
        for k in range(6):
            _dot(b, r, (-1.38 + .55 * k, s * 1.34), .10, 0)
    b.put('raised', F(r)), b.put('inlay', F(l) * (1 - F(r)))


def sting_plates(b):
    """Centroid: down its back, each one over the next."""
    r, l = _new(b), _new(b)
    for k in range(6):
        z, w = 1.36 - .54 * k, 1.30 - .12 * k
        _poly(b, l, C((0, z + .46), (w * .7, z + .34), (w, z - .02), (w * .66, z - .36), (0, z - .46), (-w * .66, z - .36), (-w, z - .02), (-w * .7, z + .34)))
        _poly(b, r, C((0, z + .40), (w * .7, z + .30), (w * .95, z), (w * .60, z - .24), (0, z - .32), (-w * .60, z - .24), (-w * .95, z), (-w * .7, z + .30)))
        _poly(b, r, [(-.07, z + .20), (.07, z + .20), (.03, z - .22), (-.03, z - .22)], 0)
        for s in (1, -1):
            _line(b, r, S((s * w, z), (s * (w + .22), z + .08), (s * (w + .40), z - .16)), .09)
    k = np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1)
    b.put('raised', F(r) * k), b.put('inlay', F(l) * (1 - F(r)) * k)


def star_gate(b):
    """The way out of every map: an arch of stones, and the sky is on the wrong side of it."""
    r, l = _new(b), _new(b)
    A = lambda q, n=40: [(-q, -E)] + [(q * math.cos(a), .20 + q * math.sin(a)) for a in L(math.pi, 0, n)] + [(q, -E)]
    _poly(b, r, A(1.54)), _poly(b, r, A(1.06), 0)
    for a in L(0, math.pi, 8):
        _line(b, r, [(1.0 * math.cos(a), .20 + 1.0 * math.sin(a)), (1.62 * math.cos(a), .20 + 1.62 * math.sin(a))], .055, on=0)
    for z in (-.36, -.92, -1.46):
        for s in (1, -1):
            _line(b, r, [(s * 1.0, z), (s * 1.62, z)], .055, on=0)
    d = _new(b)
    _poly(b, d, A(.98))
    rng = np.random.default_rng(21)
    for _ in range(70):
        p, q = (rng.uniform(-.95, .95), rng.uniform(-1.7, 1.15)), rng.choice([.018, .026, .045])
        _poly(b, l, [(p[0], p[1] + q * 1.6), (p[0] + q, p[1]), (p[0], p[1] - q * 1.6), (p[0] - q, p[1])])
    for k in range(3):
        _line(b, l, [(t * math.cos(3.4 * t + TAU * k / 3), -.18 + t * math.sin(3.4 * t + TAU * k / 3)) for t in L(.06, .98, 60)], .035)
    b.put('raised', F(r)), b.put('inlay', F(l) * F(d))


def went_in(b):
    """axe: this is not decoration."""
    rng, m = np.random.default_rng(9), _new(b)
    P = [(-1.76, 1.76), (-1.76, .55)]
    x = -1.76
    while x < 1.6:
        w = rng.uniform(.16, .34)
        n = rng.uniform(-1.35, .25)
        P += [(x + w * .22, .50 + rng.uniform(-.1, .1)), (x + w * .34, n + .16), (x + w * .5, n), (x + w * .66, n + .16), (x + w * .8, .52 + rng.uniform(-.1, .1))]
        x += w
    P += [(1.76, .55), (1.76, 1.76)]
    _poly(b, m, P)
    for _ in range(26):
        p, q = (rng.uniform(-1.6, 1.6), rng.uniform(-1.6, .2)), rng.uniform(.02, .075)
        _poly(b, m, C((p[0], p[1] + q * 1.5), (p[0] + q, p[1]), (p[0], p[1] - q), (p[0] - q, p[1])))
    b.put('inlay', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.15)
LAVA = (1.0, .20, .012)
SHEET = dict(stitched=(stitched, 'sewn_hide', 0, dict(proud=(.115, .072, .036), stand=.10)), rivet_frame=(rivet_frame, 'cellar_iron', 0, dict(**OWN, **_p(.62, .020, .014))), nail_row=(nail_row, 'box_olive', 0, _p(.060, .036, .016)), cell_coils=(cell_coils, 'cellar_iron', 0, dict(**OWN, **_l((.46, .62, 1.0)))), shield_boards=(shield_boards, 'shield_wood', 0, dict(proud=(.20, .13, .075), polish=.8, stand=.13, **_p(.22, .006, .005))),
             four_runes=(four_runes, 'dark_bronze', 0, _l(LAVA)), belly_ribs=(belly_ribs, 'nail_blue', 0, dict(**OWN)), plait=(plait, 'cellar_iron', 0, dict(proud=(.31, .20, .085), stand=.16)), hot_teeth=(hot_teeth, 'nail_blue', 0, dict(**OWN, **_l(LAVA))), sting_plates=(sting_plates, 'sting_shell', 0, dict(**OWN, **_p(.36, .012, .008))),
             star_gate=(star_gate, 'box_tan', 0, dict(**OWN, **_l((.62, .30, 1.0)))), went_in=(went_in, 'cellar_iron', 0, _p(.230, .004, .004)))
