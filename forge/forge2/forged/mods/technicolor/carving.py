"""What Technicolor Antichrist Box paints, bends in neon and cuts in marble. Drawn new; docs/mods/technicolor/KIT.md says which picture each came from. No Latin, and no seals out of anybody's book."""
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


def seven(b):
    """OTLPTA51: the way out: a star with seven points, going round."""
    m, l = _new(b), _new(b)
    _poly(b, l, box((-1.55, 1.55), (-1.55, 1.55)))
    P = [pol((0, -.05), 1.42, math.pi / 2 + TAU * k / 7) for k in range(7)]
    s = _new(b)
    for k in range(7):
        _line(b, s, [P[k], P[(k + 3) % 7]], .13)
    _dot(b, s, (0, -.05), .20, line=.09)
    for k in range(9):
        for p in ((-1.68, -1.68 + .42 * k), (1.68, -1.68 + .42 * k), (-1.68 + .42 * k, 1.68), (-1.68 + .42 * k, -1.68)):
            _dot(b, m, p, .06)
    b.put('raised', np.maximum(F(m), F(s))), b.put('inlay', F(l) * (1 - F(s)))


def fallen(b):
    """INTER01: the sign over the door, two tubes, one inside the other. It is hung the way it is on purpose."""
    m, l = _new(b), _new(b)
    O = lambda e: [(-.30 + e, 1.70 - e), (.30 - e, 1.70 - e), (.30 - e, -.42 - e), (1.15 - e, -.42 - e), (1.15 - e, -.98 + e), (.30 - e, -.98 + e), (.30 - e, -1.70 + e), (-.30 + e, -1.70 + e), (-.30 + e, -.98 + e), (-1.15 + e, -.98 + e), (-1.15 + e, -.42 - e), (-.30 + e, -.42 - e)]
    _line(b, l, O(0) + O(0)[:2], .10)
    _line(b, m, [(0, 1.42), (0, -1.42)], .10), _line(b, m, [(-.86, -.70), (.86, -.70)], .10)
    b.put('inlay', F(l)), b.put('raised', F(m) * (1 - F(l)))


def maze(b):
    """OLLLLA06: lines that go somewhere, if you have the time."""
    rng, m = np.random.default_rng(10), _new(b)
    n, s = 8, 3.4 / 8
    p = lambda i, j: (-1.7 + s * i, -1.7 + s * j)
    for i in range(n + 1):
        for j in range(n + 1):
            if (i * 3 + j * 5) % 7 in (0, 1, 3) and i < n:
                _line(b, m, [p(i, j), p(i + 1, j)], .060)
            if (i * 5 + j * 2) % 7 in (0, 2, 5) and j < n:
                _line(b, m, [p(i, j), p(i, j + 1)], .060)
    b.put('inlay', F(m))


def circuit(b):
    """OTECHB05: the wall is thinking about you."""
    rng, m = np.random.default_rng(12), _new(b)
    used = set()
    n, s = 22, 3.4 / 22
    q = lambda i, j: (-1.7 + s * (i + .5), -1.7 + s * (j + .5))
    D = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    for _ in range(420):
        i, j, d = *rng.integers(0, n, 2), int(rng.integers(0, 8))
        if (i, j) in used:
            continue
        P = [(i, j)]
        for _ in range(int(rng.integers(3, 13))):
            if rng.random() < .30:
                d = (d + int(rng.choice([-1, 1]))) % 8
            a = (P[-1][0] + D[d][0], P[-1][1] + D[d][1])
            if a in used or a in P or not (0 <= a[0] < n and 0 <= a[1] < n) or (D[d][0] and D[d][1] and ((P[-1][0], a[1]) in used and (a[0], P[-1][1]) in used)):
                break
            P.append(a)
        if len(P) > 3:
            used |= set(P)
            _line(b, m, [q(*a) for a in P], .055)
            for e in (P[0], P[-1]):
                _dot(b, m, q(*e), .060, line=.030)
    b.put('inlay', F(m))


def zigzag(b):
    """OWRNGC50: this way, this way, this way."""
    m = _new(b)
    for k in range(-1, 7):
        z = -1.75 + .56 * k
        for i in range(4):
            x = -1.75 + .875 * i
            a, c = (z, z + .44) if i % 2 == 0 else (z + .44, z)
            _poly(b, m, [(x, a), (x + .875, c), (x + .875, c + .28), (x, a + .28)])
    d = np.zeros((b.h, b.w), np.float32)
    X, Z = np.meshgrid(np.arange(b.w), np.arange(b.h))
    t = max(4, int(b.k * .055))
    d = ((X % t) < t * .72) & ((Z % t) < t * .72)
    b.put('inlay', F(m) * d * np.clip(b.inside(box((-1.76, 1.76), (-1.76, 1.76))) * 40, 0, 1))


def goat(b):
    """OBKMTD97: whoever this place is for: a star on its head for a frame, horns up two of the points, ears out the sides."""
    m, l = _new(b), _new(b)
    P = [pol((0, .05), 1.68, -math.pi / 2 + TAU * k / 5) for k in range(5)]
    for k in range(5):
        _line(b, m, [P[k], P[(k + 2) % 5]], .055)
    f = [(0, .70), (.26, .66), (.40, .36), (.36, .0), (.24, -.42), (.22, -.80), (.10, -1.02), (0, -1.05)]
    face = f + [(-x, z) for x, z in f[::-1]]
    big = _new(b)
    _poly(b, big, spline(face, 5, closed=True))
    for s in (1, -1):
        _poly(b, big, C((s * .14, .58), (s * .34, .98), (s * .74, 1.30), (s * 1.02, 1.42), (s * .84, 1.02), (s * .56, .72), (s * .38, .46)))
        _poly(b, big, C((s * .36, .34), (s * .78, .44), (s * 1.26, .30), (s * .86, .12), (s * .40, .10)))
    e = cv2.dilate(big, np.ones((13, 13), np.uint8))
    m = np.maximum(np.where(e > 0, 0, m), big)
    for s in (1, -1):
        _poly(b, l, [(s * .11, .14), (s * .32, .30), (s * .28, .08)]), _line(b, l, [(s * .08, -.74), (s * .13, -.84)], .05)
        for k in range(4):
            _line(b, l, [(s * (.30 + .14 * k), .86 + .12 * k), (s * (.42 + .13 * k), .72 + .14 * k)], .028)
    _line(b, l, [(0, .52), (0, -.40)], .03), _line(b, l, S((-.12, -.92), (0, -.88), (.12, -.92)), .03)
    b.put('inlay', F(m) * (1 - F(l)))


def flame_glass(b):
    """MIDWINHP: a window with a fire in it, in lead."""
    rng = np.random.default_rng(31)
    P = np.array([(x + rng.uniform(-.13, .13), z + rng.uniform(-.13, .13)) for x in L(-1.9, 1.9, 13) for z in L(-1.9, 1.9, 13)])
    X, Z = np.meshgrid((np.arange(b.w) + .5) / b.k + b.x0, (np.arange(b.h) + .5) / b.k + b.z0)
    D = np.stack([np.hypot(X - p[0], Z - p[1]) for p in P])
    D = np.sort(D, 0)[:2]
    lead = np.clip((.055 - (D[1] - D[0])) * 60, 0, 1)
    m = _new(b)
    for x, w, h in ((0, .52, 1.62), (-.68, .36, .74), (.70, .36, .98), (-1.18, .24, .12), (1.18, .24, .22)):
        _poly(b, m, C((x, -1.55), (x - w, -1.05), (x - w * .75, -.35), (x - w * .20, h * .35), (x + w * .05, h), (x + w * .30, h * .45), (x + w * .85, -.30), (x + w, -1.0)))
    a = F(m)
    e = np.clip(cv2.dilate(a, np.ones((9, 9))) - a, 0, 1)
    k = np.clip(b.inside(box((-1.72, 1.72), (-1.72, 1.72))) * 40, 0, 1)
    b.put('inlay', a * (1 - lead) * k), b.put('raised', np.maximum(e, (1 - a) * lead) * k)


def bulbs(b):
    """OLGHTJ07: a wall of them, and four gone."""
    m, l = _new(b), _new(b)
    for i in range(5):
        for j in range(5):
            p = (-1.36 + .68 * i, -1.36 + .68 * j)
            _poly(b, m, box((p[0] - .31, p[0] + .31), (p[1] - .31, p[1] + .31))), _dot(b, m, p, .25, 0)
            if (i, j) not in ((1, 3), (3, 0), (4, 4), (0, 1)):
                _dot(b, l, p, .20)
    b.put('raised', F(m)), b.put('inlay', F(l))


def key_band(b):
    """OMRBLR19: a border that eats its own tail, three rows, and heads over it."""
    m = _new(b)
    for z in (-1.55, -.62):
        _line(b, m, [(-1.74, z - .10), (1.74, z - .10)], .06), _line(b, m, [(-1.74, z + .66), (1.74, z + .66)], .06)
        for k in range(5):
            x = -1.70 + .70 * k
            _line(b, m, [(x, z + .02), (x, z + .52), (x + .52, z + .52), (x + .52, z + .16), (x + .20, z + .16), (x + .20, z + .34), (x + .36, z + .34)], .065), _line(b, m, [(x, z + .02), (x + .62, z + .02), (x + .62, z + .10)], .065) if x + .62 < 1.74 else None
    for k in range(5):
        x, z = -1.40 + .70 * k, .98
        s = _new(b)
        _poly(b, s, C((x, z + .50), (x + .29, z + .36), (x + .29, z + .02), (x + .17, z - .14), (x + .15, z - .42), (x - .15, z - .42), (x - .17, z - .14), (x - .29, z + .02), (x - .29, z + .36)))
        for q in (1, -1):
            _dot(b, s, (x + q * .125, z + .08), .085, 0)
        _poly(b, s, [(x, z - .04), (x + .04, z - .14), (x - .04, z - .14)], 0)
        for q in (-.07, 0, .07):
            _line(b, s, [(x + q, z - .24), (x + q, z - .42)], .018, on=0)
        m = np.maximum(m, s)
    b.put('raised', F(m))


def way_out(b):
    """OEXITB02: the only honest sign in the building."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-1.74, 1.74), (-.86, .86))), _poly(b, m, box((-1.62, 1.62), (-.74, .74)), 0), _poly(b, m, box((.52, .60), (-.74, .74)))
    x, z = 1.10, 0
    _dot(b, l, (x + .13, z + .48), .11)
    for P, w in (([(x + .05, z + .30), (x - .06, z - .06)], .17), ([(x + .05, z + .28), (x + .24, z + .12), (x + .36, z + .22)], .075), ([(x + .02, z + .28), (x - .20, z + .20), (x - .28, z + .02)], .075), ([(x - .05, z - .06), (x + .14, z - .26), (x + .10, z - .56)], .095), ([(x - .07, z - .06), (x - .16, z - .32), (x - .40, z - .38)], .095)):
        _line(b, l, P, w)
    b.put('raised', F(m)), b.words('EXIT', (-.55, 0), .60, 'inlay', kind='plain', track=.05), b.put('inlay', F(l))


def shuffled(b):
    """M_RANDOM: it does not know what is behind the door either."""
    m, l = _new(b), _new(b)
    _poly(b, m, [pol((0, 0), 1.72, math.pi / 4 + TAU * k / 4 + d) for k in range(4) for d in (-.09, .09)]), _poly(b, m, [pol((0, 0), 1.56, math.pi / 4 + TAU * k / 4 + d) for k in range(4) for d in (-.09, .09)], 0)
    for s in (1, -1):
        for t in (1, -1):
            _dot(b, l, (s * .74, t * .74), .17)
    b.put('raised', F(m)), b.words('?', (0, 0), 1.25, 'inlay', kind='plain'), b.put('inlay', F(l))


def dead_banner(b):
    """OFLAGC07: a cross that somebody has turned over, with a head for a foot."""
    m = _new(b)
    _poly(b, m, box((-.24, .24), (-.10, 1.60))), _poly(b, m, box((-.72, .72), (.36, .78)))
    s = _new(b)
    _poly(b, s, C((0, .02), (.62, -.12), (.80, -.62), (.56, -.98), (.40, -1.10), (.36, -1.60), (-.36, -1.60), (-.40, -1.10), (-.56, -.98), (-.80, -.62), (-.62, -.12)))
    for q in (1, -1):
        _poly(b, s, C((q * .14, -.66), (q * .32, -.46), (q * .56, -.60), (q * .50, -.88), (q * .24, -.92)), 0)
    _poly(b, s, [(0, -.88), (.11, -1.12), (-.11, -1.12)], 0)
    for q in L(-.22, .22, 5):
        _line(b, s, [(q, -1.26), (q, -1.62)], .032, on=0)
    b.put('inlay', np.maximum(F(m), F(s)))


_p = lambda *c: dict(paint=True, gold=c)
_n = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
PINK, TEAL, OWN = (1.0, .030, .300), (.020, .620, .880), dict(proud='own', stand=.14)
SHEET = dict(seven=(seven, 'chapel_iron', 0, dict(**OWN, **_n(TEAL))), fallen=(fallen, 'lux_black', 0, dict(proud=(.010, .34, .50), stand=.12, **_n(PINK))), maze=(maze, 'chapel_iron', 0, _n(PINK)), circuit=(circuit, 'lux_black', 0, _n(TEAL)), zigzag=(zigzag, 'lux_black', 0, _n(TEAL)), goat=(goat, 'chapel_iron', 0, _n(TEAL)),
             flame_glass=(flame_glass, 'lux_black', 0, dict(**OWN, **_n(PINK))), bulbs=(bulbs, 'chapel_iron', 0, dict(**OWN, **_n(PINK))), key_band=(key_band, 'lux_teal', 0, dict(proud='own', stand=.16)), way_out=(way_out, 'chapel_iron', 0, dict(**OWN, **_n((.09, .95, .10)))), shuffled=(shuffled, 'lux_magenta', 0, dict(proud='own', stand=.13, **_p(.90, .88, .92))),
             dead_banner=(dead_banner, 'rite_cloth', 0, _p(.006, .006, .008)))
