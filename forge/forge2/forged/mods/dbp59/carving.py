"""Engraved, printed and pasted up in DBP 59, Zeppelin Armada. Drawn new; docs/mods/dbp59/KIT.md says which picture each came from."""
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


def _cog(b, m, c, r, n, on=255, hub=True, spokes=5, a0=0.0):
    P = []
    for k in range(n):
        for t, q in ((-.32, 1), (-.20, 1.17), (.20, 1.17), (.32, 1)):
            P.append(pol(r * q, a0 + TAU * (k + t) / n, c))
    _poly(b, m, P, on)
    if hub:
        _dot(b, m, c, r * .80, 0)
        for k in range(spokes):
            _line(b, m, [c, pol(r * .84, a0 + TAU * k / spokes, c)], r * .15)
        _dot(b, m, c, r * .28), _dot(b, m, c, r * .12, 0)


def cog_train(b):
    """DBX_0308: turn the small one eleven hundred times. The big one is the lunch bell."""
    m = _new(b)
    _cog(b, m, (-.62, .52), .84, 22), _cog(b, m, (.72, .84), .46, 12, a0=.10), _cog(b, m, (.60, -.62), .66, 17, a0=.12, spokes=6), _cog(b, m, (-.62, -1.12), .48, 13, a0=.2, spokes=4), _cog(b, m, (1.48, .10), .30, 8, hub=False), _dot(b, m, (1.48, .10), .10, 0), _cog(b, m, (-1.56, -.52), .24, 7, hub=False), _dot(b, m, (-1.56, -.52), .08, 0)
    b.put('raised', F(m) * inside(b))


def ship_side(b):
    """DBX_0235: the flagship, broadside. The small ones are also the flagship, further off."""
    m = _new(b)

    def ship(c, k, full=True):
        q = lambda *P: [(c[0] + k * x, c[1] + k * z) for x, z in P]
        T = L(0, math.pi, 30)
        up = [(-1.5 * math.cos(t), .46 * math.sin(t) ** .85) for t in T]
        _poly(b, m, q(*up, *[(x, -z) for x, z in up[::-1]]))
        _poly(b, m, q((1.05, .24), (1.60, .66), (1.72, .66), (1.52, .02), (1.72, -.62), (1.60, -.62), (1.05, -.24)))
        _poly(b, m, q((-.72, -.52), (.36, -.52), (.26, -.82), (-.56, -.82)))
        for x in (-.5, .14):
            _line(b, m, q((x, -.38), (x, -.56)), .05 * k)
        if full:
            for r in (.70, .30):
                _line(b, m, q(*[(-1.44 * math.cos(t), .46 * r * math.sin(t) ** .85) for t in T]), .035 * k, on=0), _line(b, m, q(*[(-1.44 * math.cos(t), -.46 * r * math.sin(t) ** .85) for t in T]), .035 * k, on=0)
            for x in (-.8, -.3, .2, .7):
                _line(b, m, q(*[(x + .10 * math.cos(t) * (1 if x > 0 else -1), .42 * math.sin(t) * math.sqrt(1 - (x / 1.55) ** 2)) for t in L(-math.pi / 2, math.pi / 2, 14)]), .03 * k, on=0)
            for i in range(4):
                _dot(b, m, q((-.44 + .20 * i, -.66))[0], .055 * k, 0)
        else:
            _line(b, m, q((-1.4, 0), (1.3, 0)), .05 * k, on=0)
    ship((-.05, .30), 1.02), ship((-1.05, 1.42), .32, False), ship((.95, 1.50), .24, False)
    for c, w in (((-.9, -1.02), .72), ((.6, -1.22), .92), ((-.2, -1.50), 1.1)):
        for x, r in ((-.5, .20), (-.16, .30), (.22, .25), (.52, .17)):
            p = (c[0] + w * x, c[1])
            _poly(b, m, [(p[0] + r * math.cos(a), p[1] + r * math.sin(a)) for a in L(0, math.pi, 18)])
            _poly(b, m, [(p[0] + (r - .07) * math.cos(a), p[1] - .02 + (r - .07) * math.sin(a)) for a in L(0, math.pi, 18)], 0)
    b.put('inlay', F(m) * inside(b))


def grand_ascent(b):
    """DBX_0367: on every wall in the city, up to the height a man can reach. And above that."""
    m = _new(b)
    for q, w in ((1.66, .07), (1.52, .03)):
        for s in (1, -1):
            _line(b, m, [(-q, s * q), (q, s * q)], w), _line(b, m, [(s * q, -q), (s * q, q)], w)
    for z in (.42, -.60):
        _line(b, m, [(-1.2, z), (-.14, z)], .03), _line(b, m, [(.14, z), (1.2, z)], .03), _poly(b, m, [(0, z + .09), (.09, z), (0, z - .09), (-.09, z)])
    b.put('inlay', F(m))
    for t, z, s in (('GRAND', 1.16, .38), ('ASCENT', .72, .38), ('NIGHTLY', .10, .28), ('WEATHER OR NOT', -.28, .20), ('DESCENT', -.94, .30), ('NOT INCLUDED', -1.29, .20)):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.03)


def red_line(b):
    """The gauge by the furnace. It has only ever been past the red, so nobody knows."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70), _dot(b, m, (0, 0), 1.48, 0)
    A = lambda t: math.radians(225 - 270 * t)
    _poly(b, l, [pol(1.34, A(t)) for t in L(.74, 1.0, 20)] + [pol(1.08, A(t)) for t in L(1.0, .74, 20)])
    d = _new(b)
    for k in range(41):
        t = k / 40
        _line(b, d, [pol(1.10 if k % 5 == 0 else 1.20, A(t)), pol(1.34, A(t))], .05 if k % 5 == 0 else .025)
    for k in range(9):
        _dot(b, d, pol(.88, A(k / 8)), .04)
    n = A(.93)
    _poly(b, d, [pol(1.16, n), pol(.12, n + 1.4), pol(.34, n + math.pi), pol(.12, n - 1.4)]), _dot(b, d, (0, 0), .16)
    b.put('raised', np.maximum(F(m), F(d))), b.put('inlay', F(l) * (1 - F(d)))
    b.words('LUNCH', (0, -.62), .20, 'raised', kind='plain', track=.04)


def eight_winds(b):
    """On the bridge floor. North is painted over, and there is a new one."""
    m, l = _new(b), _new(b)
    _dot(b, m, (0, 0), 1.70, line=.07), _dot(b, m, (0, 0), 1.24, line=.05)
    for k in range(32):
        a = TAU * k / 32
        _line(b, m, [pol(1.26, a), pol(1.38 if k % 4 else 1.50, a)], .035)
    for r, w, a0 in ((1.02, .17, TAU / 8), (1.62, .24, 0)):
        for k in range(4):
            a = a0 + TAU * k / 4
            _poly(b, m, [pol(r, a), pol(w, a + TAU / 8), (0, 0)]), _poly(b, l, [pol(r, a), pol(w, a - TAU / 8), (0, 0)])
    a = TAU * .165
    _line(b, l, [(0, 0), pol(1.18, a)], .06), _poly(b, l, [pol(1.62, a), pol(1.14, a + .12), pol(1.14, a - .12)])
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def lit_street(b):
    """DBX_0026: the city, from the rail. The windows all went on at once."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(59)
    x = -1.74
    H = []
    while x < 1.7:
        w = rng.uniform(.34, .62)
        H.append((x, min(1.74, x + w), rng.uniform(-.3, 1.0)))
        x += w
    for i, (a, d, t) in enumerate(H):
        _poly(b, m, box((a, d - .04), (-1.74, t)))
        c = (a + d) / 2 - .02
        if i % 3 == 0:
            _poly(b, m, [(a - .02, t), (c, t + .52), (d - .02, t)])
        elif i % 3 == 1:
            _poly(b, m, box((c - .10, c + .02), (t, t + .34))), _poly(b, m, box((c - .13, c + .05), (t + .30, t + .38)))
        else:
            _poly(b, m, [(a, t), (a + .08, t + .22), (d - .12, t + .22), (d - .04, t)])
        n = 2 if d - a > .46 else 1
        z = t - .18
        while z > -1.62:
            for q in range(n):
                u = c + (q - (n - 1) / 2) * .22
                if rng.random() < .78:
                    _poly(b, l, box((u - .065, u + .065), (z - .11, z + .05)))
            z -= .27
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def pipe_board(b):
    """DBX_0109: the plumbing of the first class lounge. It is also the organ."""
    r = np.zeros((b.h, b.w), np.float32)
    Q = ([(-1.9, 1.30), (.90, 1.30), (.90, -1.90)], [(-1.9, .84), (.44, .84), (.44, -.46), (-1.9, -.46)], [(-1.9, .38), (-.10, .38), (-.10, 0), (-1.9, 0)], [(1.36, 1.9), (1.36, -1.9)], [(-1.9, -.92), (-.02, -.92), (-.02, -1.9)], [(-1.9, -1.38), (-.48, -1.38), (-.48, -1.9)])
    for P in Q:
        e, o = _new(b), _new(b)
        _line(b, e, P, .42), _line(b, o, P, .34)
        r = np.where(o > 0, .75, np.where(e > 0, 0, r))
        for (x0, z0), (x1, z1) in zip(P, P[1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 1.1))
            for k in range(n):
                t = (k + .5) / n
                c = (x0 + (x1 - x0) * t, z0 + (z1 - z0) * t)
                j = _new(b)
                _poly(b, j, box((c[0] - .06, c[0] + .06), (c[1] - .21, c[1] + .21)) if z0 == z1 else box((c[0] - .21, c[0] + .21), (c[1] - .06, c[1] + .06)))
                r = np.where(j > 0, 1.0, r)
    b.put('raised', (r * inside(b)).astype(np.float32))


def big_moustache(b):
    """DBX_0402: on the money, on the menu, and over the captain's bed."""
    m = _new(b)
    for s in (1, -1):
        _poly(b, m, C((s * .02, .30), (s * .34, .46), (s * .78, .30), (s * 1.10, -.06), (s * 1.42, .06), (s * 1.50, .42), (s * 1.30, .56), (s * 1.62, .60), (s * 1.70, .10), (s * 1.44, -.32), (s * 1.00, -.46), (s * .48, -.36), (s * .06, -.10)))
        for k in range(4):
            _line(b, m, S((s * (.16 + .20 * k), .24 - .05 * k), (s * (.34 + .22 * k), -.02 - .08 * k), (s * (.44 + .23 * k), -.28 - .03 * k)), .028, on=0)
    b.put('inlay', F(m)), b.words('WANTED', (0, 1.18), .40, 'inlay', kind='plain', track=.05), b.words('ON THE BRIDGE', (0, -1.0), .24, 'inlay', kind='plain', track=.03), b.words('AT ONCE', (0, -1.38), .24, 'inlay', kind='plain', track=.03)


def one_way(b):
    """The other half was never printed."""
    m = _new(b)
    P = cham(-1.70, 1.70, -1.02, 1.02, .22)
    _poly(b, m, P), _poly(b, m, cham(-1.60, 1.60, -.92, .92, .20), 0), _poly(b, m, cham(-1.54, 1.54, -.86, .86, .18))
    for k in range(9):
        _dot(b, m, (.84, .80 - .20 * k), .045, 0)
    for k in range(8):
        _line(b, m, [(1.08 + .06 * k, -.56), (1.08 + .06 * k, .56)], .02 + .018 * ((k * 5) % 3), on=0)
    b.put('raised', F(m))
    for t, x, z, s in (('ADMIT ONE', -.42, .50, .24), ('UP', -.42, -.02, .52), ('ONLY', -.42, -.54, .28)):
        b.words(t, (x, z), s, 'inlay', kind='plain', track=.03)


def rivet_run(b):
    """DBX_0134: the hull. One of these is only drawn on."""
    m = _new(b)
    for z in (1.16, 0, -1.16):
        _poly(b, m, box((-E, E), (z - .54, z + .54)))
    r = _new(b)
    for j, z in enumerate((1.58, .74, .42, -.42, -.74, -1.58)):
        for k in range(9):
            _dot(b, r, (-1.56 + .39 * k, z), .095)
    h = F(m) * .55
    b.put('raised', np.maximum(h, F(r)))
    for k in range(9):
        q = _new(b)
        _dot(b, q, (-1.56 + .39 * k, 0), .05)
        b.put('cut', F(q))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
INK, AMB = (.045, .024, .014), (1.0, .56, .100)
SHEET = dict(cog_train=(cog_train, 'rivet_blue', 0, dict(proud=(.34, .18, .070), polish=.95, stand=.17)), ship_side=(ship_side, 'bill_paper', 0, _p(*INK)), grand_ascent=(grand_ascent, 'bill_paper', 0, _p(.260, .026, .016)), red_line=(red_line, 'dial_enamel', 0, dict(proud=(.070, .046, .030), stand=.12, **_p(.52, .030, .018))), eight_winds=(eight_winds, 'cabin_walnut', 0, dict(proud=(.62, .40, .140), polish=.95, stand=.10, **_p(.46, .36, .22))), lit_street=(lit_street, 'rivet_blue', 0, dict(**OWN, **_l(AMB))),
             pipe_board=(pipe_board, 'city_soot', 0, dict(proud=(.52, .20, .090), polish=.95, stand=.20)), big_moustache=(big_moustache, 'bill_paper', 0, _p(*INK)), one_way=(one_way, 'plush_red', 0, dict(proud=(.62, .52, .34), stand=.08, **_p(*INK))), rivet_run=(rivet_run, 'ship_brass', 0, dict(**OWN)))
