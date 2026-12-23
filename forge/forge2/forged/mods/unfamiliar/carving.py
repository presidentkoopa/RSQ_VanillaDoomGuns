"""What Unfamiliar has let into its walls. Drawn new; docs/mods/unfamiliar/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
F = lambda m: m.astype(np.float32) / 255
TAU = 2 * math.pi
L = np.linspace
pol = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
edge = lambda b, e=1.76: np.clip(b.inside(box((-e, e), (-e, e))) * 40, 0, 1)


def backbone(b):
    """DRSPIN13: it runs through every wall in the third part, and it is lit from the far end."""
    m, l = _new(b), _new(b)
    P = S((.10, 1.95), (-.42, 1.15), (-.05, .35), (.45, -.45), (.10, -1.25), (-.25, -1.95))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for k, s in enumerate(np.arange(.08, d[-1], .235)):
        p = np.array([np.interp(s, d, P[:, j]) for j in (0, 1)])
        t = np.array([np.interp(min(s + .05, d[-1]), d, P[:, j]) - np.interp(max(s - .05, 0), d, P[:, j]) for j in (0, 1)])
        t /= np.hypot(*t)
        n = np.array([-t[1], t[0]])
        _poly(b, m, [p + n * .20 + t * .08, p + n * .13 - t * .08, p - n * .13 - t * .08, p - n * .20 + t * .08, p - n * .10 + t * .03, p + n * .10 + t * .03])
        for q in (1, -1):
            r = 1.75
            Q = [p + n * q * .16, p + n * q * r * .42 + t * .07, p + n * q * r * .78 - t * .02, p + n * q * r - t * .20]
            Q = S(*Q)
            for a, c, w in zip(Q, Q[1:], L(.085, .022, len(Q))):
                _line(b, l, [a, c], w)
    k = edge(b)
    b.put('raised', F(m) * k), b.put('inlay', F(l) * (1 - F(m)) * k)


def ringed_cross(b):
    """ADEL_N02: a window in five colours, always this one: a grid, and a ring to look through."""
    m, l = _new(b), _new(b)
    _poly(b, l, box((-1.60, 1.60), (-1.60, 1.60)))
    for x in (-1.60, -.98, .98, 1.60):
        _line(b, m, [(x, -1.72), (x, 1.72)], .16), _line(b, m, [(-1.72, x), (1.72, x)], .16)
    _dot(b, m, (0, 0), .92, line=.17), _line(b, m, [(-.92, 0), (.92, 0)], .11), _line(b, m, [(0, -.92), (0, .92)], .11), _dot(b, m, (0, 0), .40, line=.10)
    for k in range(4):
        a = TAU * k / 4
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        _line(b, m, [d * .62 + n * .15, d * .62 - n * .15], .09)
        for s in (1, -1):
            _line(b, m, [d * 1.0 + n * s * .45, d * 1.60 + n * s * .45], .10)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def red_moon(b):
    """BOSSBACK: the last thing on the screen: a thin moon, lying on its back over a fire."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, .72), 1.10), _dot(b, m, (0, 1.02), 1.13, 0)
    rng = np.random.default_rng(8)
    P = [(-1.76, -1.76)]
    x = -1.76
    while x < 1.76:
        w, h = rng.uniform(.09, .20), rng.uniform(.18, .62)
        P += [(x, -1.34 + rng.uniform(-.06, .06)), (x + w * .55, -1.34 + h), (x + w * .75, -1.20 + h * .3)]
        x += w
    _poly(b, m, P + [(1.76, -1.34), (1.76, -1.76)])
    for k in range(16):
        p = (rng.uniform(-1.6, 1.6), rng.uniform(-.75, -.2))
        _poly(b, m, [(p[0], p[1] + .05), (p[0] + .03, p[1]), (p[0], p[1] - .05), (p[0] - .03, p[1])])
    b.put('inlay', F(m) * edge(b))


def scribble(b):
    """COMP03_G: what its screens show, and nobody has ever read one."""
    rng, m = np.random.default_rng(3), _new(b)
    for _ in range(64):
        if rng.random() < .5:
            z, x, w = round(rng.uniform(-1.4, 1.4) / .10) * .10, rng.uniform(-1.45, .9), rng.uniform(.3, 1.6)
            _line(b, m, [(x, z), (min(1.45, x + w), z)], rng.choice([.025, .035, .055]))
        else:
            x, z, w = round(rng.uniform(-1.4, 1.4) / .10) * .10, rng.uniform(-1.45, .9), rng.uniform(.3, 1.6)
            _line(b, m, [(x, z), (x, min(1.45, z + w))], rng.choice([.025, .035, .055]))
    f = _new(b)
    _poly(b, f, box((-1.76, 1.76), (-1.76, 1.76))), _poly(b, f, box((-1.55, 1.55), (-1.55, 1.55)), 0)
    b.put('raised', F(f)), b.put('inlay', F(m))


def wire_eye(b):
    """CEYEA0: somebody drew it in the air, in light, and it can see."""
    m, l = _new(b), _new(b)
    for P, w in ((((-1.05, 1.62), (-.60, .85), (-.95, -.10), (-1.02, -1.30)), .10), (((-1.62, 1.35), (-.30, 1.28), (.80, .70), (1.72, .02)), .11), (((-1.02, -1.30), (.10, -1.15), (1.0, -.62), (1.72, .02)), .10), (((-1.45, .75), (-.85, 1.10), (-.40, .92), (.05, 1.45)), .07), (((-.95, -.10), (-.60, -.85), (.15, -1.02), (.72, -.72)), .06), (((1.72, .02), (1.42, .22), (1.35, -.18), (1.72, .02)), .06)):
        _line(b, m, S(*P), w)
    E = lambda k: S((-.62, .02), (-.20, .38 * k), (.28, .36 * k), (.72, .06))
    e = [*E(1), *E(-.9)[::-1]]
    _poly(b, l, e)
    p = _new(b)
    _dot(b, p, (.04, .04), .245), _poly(b, p, C((.04, .26), (.115, .04), (.04, -.18), (-.035, .04)), 0)
    b.put('inlay', np.maximum(F(m), F(l) * (1 - F(p))))


def skull_plate(b):
    """BOSFA0, DOORN18: four bolts and a head."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-1.74, 1.74), (-1.74, 1.74)))
    for s in (1, -1):
        for t in (1, -1):
            _dot(b, m, (s * 1.44, t * 1.44), .17, 0), _dot(b, m, (s * 1.44, t * 1.44), .12)
    P = C((0, 1.36), (.66, 1.18), (.92, .58), (.82, .0), (.62, -.30), (.56, -.88), (.36, -1.30), (-.36, -1.30), (-.56, -.88), (-.62, -.30), (-.82, .0), (-.92, .58), (-.66, 1.18))
    o = _new(b)
    _poly(b, o, P), _line(b, o, list(P) + [P[0]], .10, on=0)
    h = _new(b)
    for s in (1, -1):
        _poly(b, h, C((s * .12, .18), (s * .34, .40), (s * .66, .26), (s * .62, -.08), (s * .30, -.18)))
    _poly(b, h, [(0, -.12), (.15, -.44), (.05, -.50), (0, -.40), (-.05, -.50), (-.15, -.44)])
    for x in L(-.40, .40, 7):
        _line(b, h, [(x, -.72), (x, -1.12)], .035)
    _line(b, h, [(-.46, -.92), (.46, -.92)], .035)
    r = cv2.dilate(o, np.ones((9, 9), np.uint8))
    b.put('raised', F(m) * (1 - F(r))), b.put('inlay', F(o) * (1 - F(h)))


def lashed(b):
    """E2CRA_5: somebody did not want it opened."""
    m, l = _new(b), _new(b)
    for k in range(6):
        _poly(b, l, box((-1.74 + .582 * k, -1.74 + .582 * k + .55), (-1.74, 1.74)))
    for P in ([(-1.80, 1.76), (1.80, 1.70), (1.80, 1.20), (-1.80, 1.26)], [(-1.80, -1.20), (1.80, -1.26), (1.80, -1.74), (-1.80, -1.70)], [(-1.80, -1.20), (-1.20, -1.22), (1.80, 1.02), (1.80, 1.20), (1.24, 1.22), (-1.80, -.98)]):
        _poly(b, m, P)
    n = _new(b)
    for x in (-1.5, -.5, .5, 1.5):
        _dot(b, n, (x, 1.48 - x * .01), .05), _dot(b, n, (x, -1.47 - x * .01), .05)
    b.put('raised', F(m) * (1 - F(n))), b.put('cut', (1 - F(m)) * (1 - F(l)) * edge(b, 1.74))


def lane_lamp(b):
    """ADEL_N22: a bar of light in a cage, top and bottom the same."""
    m, l = _new(b), _new(b)
    for x in (-1.12, 0, 1.12):
        for s in (1, -1):
            for k in range(2):
                z = s * (1.50 - .34 * k)
                for q in (-.30, 0, .30):
                    _poly(b, l, box((x + q - .10, x + q + .10), (z - .13, z + .13)))
        _poly(b, l, box((x - .24, x + .24), (-.86, .86)))
        for s in (1, -1):
            _poly(b, l, box(sorted((x + s * .34, x + s * .42)), (-.86, .86)))
            _line(b, m, [(x + s * .50, -1.74), (x + s * .50, 1.74)], .08)
    b.put('raised', F(m)), b.put('inlay', F(l))


def bulkhead(b):
    """DOORN, ELEV2: the way between two parts of the base. It goes up."""
    m, l = _new(b), _new(b)
    _poly(b, m, [(-1.62, -1.74), (-1.62, 1.44), (-1.30, 1.74), (1.30, 1.74), (1.62, 1.44), (1.62, -1.74)])
    for P in ([(-1.22, .22), (-1.22, 1.26), (-1.02, 1.42), (-.22, 1.42), (-.22, .60), (-.44, .38), (-.44, .22)], [(-1.22, -.10), (-.44, -.10), (-.44, -.28), (-.22, -.50), (-.22, -1.44), (-1.22, -1.44)]):
        for s in (1, -1):
            Q = [(s * x, z) for x, z in P]
            _line(b, m, Q + Q[:1], .06, on=0)
    _line(b, m, [(0, -1.74), (0, 1.74)], .05, on=0)
    for s in (1, -1):
        for k in range(3):
            _poly(b, m, box(sorted((s * .52, s * 1.06)), (.62 + .20 * k, .72 + .20 * k)), 0)
        _poly(b, l, box(sorted((s * .62, s * .96)), (-.72, -.50)))
    _poly(b, l, box((-.13, .13), (-.09, .27)))
    b.put('raised', F(m)), b.put('inlay', F(l))


def head_chain(b):
    """OKEYSR01: the colour of the door is the colour of the heads down its side."""
    m = _new(b)
    for x in (-1.10, 0, 1.10):
        for k in range(4):
            z = 1.32 - .88 * k
            s = _new(b)
            _poly(b, s, C((x, z + .40), (x + .27, z + .32), (x + .35, z + .06), (x + .22, z - .14), (x + .20, z - .36), (x - .20, z - .36), (x - .22, z - .14), (x - .35, z + .06), (x - .27, z + .32)))
            for q in (1, -1):
                _poly(b, s, [(x + q * .06, z + .02), (x + q * .27, z + .13), (x + q * .23, z - .08), (x + q * .09, z - .08)], 0)
            _poly(b, s, [(x, z - .08), (x + .05, z - .19), (x - .05, z - .19)], 0)
            for q in (-.09, 0, .09):
                _line(b, s, [(x + q, z - .26), (x + q, z - .37)], .022, on=0)
            m = np.maximum(m, s)
            if k < 3:
                _line(b, m, [(x, z - .34), (x, z - .50)], .09)
    b.put('inlay', F(m))


def go_back(b):
    """M_BACK_D."""
    m = _new(b)
    for x in (-.62, .52):
        _poly(b, m, [(x + .98, 1.36), (x + .38, 1.36), (x - .80, 0), (x + .38, -1.36), (x + .98, -1.36), (x - .16, 0)])
    b.put('inlay', F(m))


def starfire(b):
    """APBXA0, SPKBA0: every light in it does this to your eyes."""
    rng, m = np.random.default_rng(12), _new(b)
    for k in range(48):
        a, r = TAU * k / 48 + rng.normal(0, .03), rng.uniform(.55, 1.15) if k % 4 else rng.uniform(1.35, 1.72)
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        w = .030 if k % 4 else .060
        _poly(b, m, [d * .30 + n * w, d * r, d * .30 - n * w])
    _dot(b, m, (0, 0), .40)
    b.put('inlay', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
RED, OWN = (1.0, .050, .015), dict(proud='own', stand=.15)
SHEET = dict(backbone=(backbone, 'collar_iron', 0, dict(**OWN, **_l(RED))), ringed_cross=(ringed_cross, 'collar_iron', 0, dict(**OWN, **_l((.16, .92, .14)))), red_moon=(red_moon, 'grip_black', 0, _l((.92, .050, .010))), scribble=(scribble, 'grip_black', 0, dict(proud=(.40, .40, .41), polish=1.2, stand=.12, **_l((.08, .80, .12)))), wire_eye=(wire_eye, 'mars_rock', 0, _l((.14, .95, .12))),
             skull_plate=(skull_plate, 'collar_iron', 0, dict(**OWN, **_p(.52, .30, .17))), lashed=(lashed, 'gate_red', 0, dict(proud=(.34, .19, .075), stand=.18)), lane_lamp=(lane_lamp, 'collar_iron', 0, dict(**OWN, **_l((.55, .12, 1.0)))), bulkhead=(bulkhead, 'gate_blue', 0, dict(**OWN, **_l((1.0, .55, .06)))), head_chain=(head_chain, 'shaft_slate', 0, _p(.86, .60, .12)),
             go_back=(go_back, 'gate_moss', 0, _p(.74, .74, .72)), starfire=(starfire, 'shaft_red', 0, _p(1.0, .82, .42)))
