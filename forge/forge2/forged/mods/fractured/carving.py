"""Cut, cracked and mapped in Fractured Worlds. Drawn new; docs/mods/fractured/KIT.md says which picture each came from."""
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


def _jag(p, q, n, amp, rng):
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    s = np.array((-d[1], d[0])) / max(np.hypot(*d), 1e-6)
    return [tuple(p + d * t + s * (rng.uniform(-amp, amp) if 0 < t < 1 else 0)) for t in L(0, 1, n)]


def split_globe(b):
    """It says here it is one world."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(9)
    J = _jag((.30, 1.9), (-.30, -1.9), 11, .16, rng)
    for s, d in ((-1, (-.17, .10)), (1, (.17, -.10))):
        e = _new(b)
        _dot(b, e, d, 1.40)
        cut = _new(b)
        _poly(b, cut, [(x + d[0] * .9, z) for x, z in J] + [(s * 3, -1.9), (s * 3, 1.9)])
        e = np.minimum(e, cut)
        for k in range(-2, 3):
            z = d[1] + .46 * k
            w = math.sqrt(max(.01, 1.36 ** 2 - (.46 * k) ** 2))
            _line(b, e, [(d[0] - w, z), (d[0] + w, z)], .045, on=0)
        for r in (.52, 1.0):
            _line(b, e, [(d[0] + r * math.cos(a), d[1] + 1.38 * math.sin(a)) for a in L(0, TAU, 60)], .045, on=0)
        m = np.maximum(m, e)
    g = _new(b)
    _dot(b, g, (0, 0), 1.18)
    _poly(b, l, [(x - .10, z) for x, z in J] + [(x + .10, z) for x, z in J[::-1]])
    for c, r in (((.34, 1.52), .07), ((-.50, -1.60), .09), ((.12, 1.68), .045), ((-.20, -1.70), .05)):
        _poly(b, m, [pol(r, TAU * k / 5 + .4, c) for k in range(5)])
    b.put('raised', F(m)), b.put('inlay', F(np.minimum(l, g)) * (1 - F(m)))


def fault_run(b):
    """PPOCK7: the floor of the fourth. It goes on through the wall, and out of the fifth."""
    m, rng = _new(b), np.random.default_rng(14)

    def go(p, a, w, n):
        for _ in range(n):
            q = pol(rng.uniform(.34, .62), a, p)
            _line(b, m, [p, q], w)
            if w > .06 and rng.random() < .75:
                go(q, a + rng.choice((-1, 1)) * rng.uniform(.6, 1.2), w * .55, n - 2 if n > 3 else 2)
            p, a = q, a + rng.uniform(-.45, .45)
            if max(abs(p[0]), abs(p[1])) > 1.9:
                return
    go((-1.8, .9), -.35, .17, 8), go((.3, -1.8), 1.7, .13, 6)
    b.put('inlay', F(m) * inside(b))


def pull_bars(b):
    """FFIELDG3: do not put your hand through. It arrives before you do."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        _poly(b, m, box(sorted((s * 1.20, s * E)), (-E, E)))
        for k in range(6):
            _dot(b, m, (s * 1.47, 1.42 - .568 * k), .12, 0), _dot(b, l, (s * 1.47, 1.42 - .568 * k), .07)
    for k in range(6):
        z = 1.42 - .568 * k
        _line(b, l, [(-1.12, z), (1.12, z)], .13)
        _line(b, l, [(-1.12, z - .20), (1.12, z - .20)], .035), _line(b, l, [(-1.12, z + .20), (1.12, z + .20)], .035)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def key_chip(b):
    """BSKUA0: one of these fits. It fits all of them. That is the trouble."""
    m, l = _new(b), _new(b)
    P = [(-1.10, -1.60), (-1.10, 1.30), (-.80, 1.60), (.42, 1.60), (.42, .60), (1.10, .60), (1.10, -1.60)]
    _poly(b, m, P)
    for x, zs in ((-.74, (1.20, .50, -.10, -1.20)), (-.38, (1.24, .84, -.30, -1.22)), (0, (1.24, .30, .04, -.80)), (.36, (.26, -.10, -.52, -1.22)), (.74, (.28, -.44, -.70, -1.22))):
        _line(b, l, [(x, zs[0]), (x, zs[1])], .13), _line(b, l, [(x, zs[2]), (x, zs[3])], .13), _dot(b, l, (x, zs[1]), .115)
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def nine_ways(b):
    """The chart. The lines are how far, and the far one is where you came in."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(3)
    P = [(-1.24, 1.12), (-.30, 1.34), (.86, 1.10), (1.30, .16), (.30, .28), (-.86, .10), (-1.20, -.98), (.02, -.92), (1.10, -1.18)]
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (4, 7)):
        p, q = np.array(P[i]), np.array(P[j])
        n = int(np.hypot(*(q - p)) / .15)
        for k in range(n):
            if k % 2 == 0 and 1 < k < n - 1:
                _line(b, m, [p + (q - p) * k / n, p + (q - p) * (k + .9) / n], .04)
    for k, c in enumerate(P):
        r = .17 + .06 * (k % 3)
        _dot(b, m, c, r), _dot(b, m, c, r - .055, 0)
        _line(b, m, _jag((c[0] + .04, c[1] + r), (c[0] - .04, c[1] - r), 5, .05, rng), .04)
    _dot(b, l, P[8], .11), _dot(b, m, P[8], .36, line=.04)
    b.put('inlay', np.maximum(F(m), F(l)) * inside(b))


def snapped_arch(b):
    """BRKGTH8's stones: half of it is here."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(6)
    for k in range(11):
        a0, a1 = math.pi - math.pi * k / 11, math.pi - math.pi * (k + 1) / 11
        o = (0, 0) if k < 6 else (.05 * (k - 5) ** 1.3 * .5, -.05 * (k - 5) ** 1.2)
        t = 0 if k < 6 else -.05 * (k - 5)
        P = [pol(q, a + t, (o[0], -.30 + o[1])) for q, a in ((1.02, a0 - .03), (1.62, a0 - .02), (1.62, a1 + .02), (1.02, a1 + .03))]
        _poly(b, m, P)
    for s in (1, -1):
        for k in range(3):
            d = 0 if s < 0 else .10 + .05 * k
            _poly(b, m, box(sorted((s * 1.02 + d, s * 1.62 + d if s < 0 else 1.74)), (-1.74 + .48 * k, -1.30 + .48 * k)))
    _poly(b, l, _jag((.12, 1.9), (.24, .30), 7, .09, rng) + _jag((.30, .30), (.30, 1.9), 7, .06, rng))
    b.put('raised', F(m) * inside(b) * (1 - F(l))), b.put('inlay', F(l) * inside(b))


def mind_gaps(b):
    """Painted on every edge, by somebody with one shoe."""
    m, l = _new(b), _new(b)
    for t, z, s in (('MIND THE GAP', 1.10, .255), ('AND THE GAP', .66, .26), ('BEHIND THE GAP', .24, .225)):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.02)
    _poly(b, m, [(-1.60, -.62), (-.40, -.62), (-.56, -.84), (-1.60, -.84)]), _poly(b, m, [(.40, -.62), (1.60, -.62), (1.60, -.84), (.24, -.84)])
    _poly(b, m, C((-.98, -.60), (-.62, -.60), (-.58, -.40), (-.74, -.30), (-.80, -.06), (-1.02, -.06), (-1.04, -.36)))
    for k in range(3):
        z = -1.0 - .22 * k
        _poly(b, m, [(-.10 - .05 * k, z), (.06, z), (-.02 + .05 * k, z - .15)])
    b.put('inlay', F(m))


def turn_wall(b):
    """MAG_F1: every corner of it is the same corner."""
    m = _new(b)
    s = .43
    for i in range(-5, 5):
        for j in range(-5, 5):
            c = (i * s * 2 + (s if j % 2 else 0), j * s)
            if (i + j) % 2 == 0:
                _line(b, m, [(c[0], c[1]), (c[0] + s * 1.5, c[1])], .085)
            else:
                _line(b, m, [(c[0], c[1]), (c[0] + s, c[1]), (c[0] + s, c[1] + s)], .085)
            if (i * 3 + j) % 4 == 0:
                _line(b, m, [(c[0] + s * .5, c[1]), (c[0] + s * .5, c[1] - s)], .085)
    b.put('inlay', F(m) * inside(b))


def grown_in(b):
    """It took one afternoon. We were at lunch."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(8)
    h = np.zeros((b.h, b.w), np.float32)
    for x, z, a, r, w in ((-1.3, -1.8, 112, 1.6, .24), (1.25, -1.8, 64, 1.7, .26), (-.62, -1.8, 100, 2.4, .30), (.62, -1.8, 78, 2.7, .30), (.02, -1.8, 91, 3.2, .38), (-1.0, -1.8, 122, 1.2, .18), (.98, -1.8, 52, 1.1, .18), (.32, -1.8, 84, 1.5, .22), (-.30, -1.8, 97, 1.3, .20)):
        t = math.radians(a)
        d, n = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t)))
        o = np.array((x, z))
        e, f1, f2 = _new(b), _new(b), _new(b)
        T, S1, S2 = o + d * r, o + d * (r - w * 1.3) + n * w * .5, o + d * (r - w * 1.0) - n * w * .5
        _poly(b, e, [o + n * (w * .5 + .035), S1 + n * .035, T + d * .05, S2 - n * .035, o - n * (w * .5 + .035)])
        _poly(b, f1, [o + n * w * .5, S1, T, o + d * (r - w * 1.15) + n * w * .08, o + n * w * .08]), _poly(b, f2, [o + n * w * .02, o + d * (r - w * 1.15) + n * w * .02, T, S2, o - n * w * .5])
        h = np.where(e > 0, 0, h)
        h = np.maximum(h, np.where(f1 > 0, .55, 0))
        h = np.maximum(h, np.where(f2 > 0, 1.0, 0))
    b.put('inlay', (h * inside(b)).astype(np.float32))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
RO, TE, BL = (1.0, .050, .85), (.050, .86, .84), (.10, .34, 1.0)
SHEET = dict(split_globe=(split_globe, 'world_brown', 0, dict(**OWN, **_l(TE))), fault_run=(fault_run, 'world_ash', 0, _l(RO)), pull_bars=(pull_bars, 'world_iron', 0, dict(**OWN, **_l(TE))), key_chip=(key_chip, 'world_iron', 0, dict(proud=(.42, .42, .42), polish=.9, stand=.15, **_l(RO))), nine_ways=(nine_ways, 'cell_grey', 0, _l(TE)), snapped_arch=(snapped_arch, 'world_tan', 0, dict(**OWN, **_l(BL))),
             mind_gaps=(mind_gaps, 'world_board', 0, _p(.74, .70, .60)), turn_wall=(turn_wall, 'world_iron', 0, _l(TE)), grown_in=(grown_in, 'world_brown', 0, _l(RO)))
