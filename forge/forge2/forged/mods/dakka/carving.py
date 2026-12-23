"""What DakkaPoints counts, bolts, stencils and burns into things. Drawn new; docs/mods/dakka/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline
from .parts import DIGIT, SEG

S = lambda *P: spline(P, 10)
C = lambda *P: spline(P, 8, closed=True)
W = (-1.78, 1.78)
TAU = 2 * math.pi
LED, ORANGE, CYAN, BONE, SOOT = (1.0, .030, .014), (.95, .30, .010), (.10, .78, 1.0), (.62, .56, .42), (.012, .012, .013)


def _pol(c, r, a):
    return np.array([c[0] + r * math.cos(a), c[1] + r * math.sin(a)])


def number(b, text, at, cap, into='inlay'):
    """Seven bars a figure, leaning; the ones that are out are still there to be seen."""
    m, o = _new(b), _new(b)
    p = cap * .74
    for i, ch in enumerate(text):
        x0 = at[0] + (i - (len(text) - 1) / 2) * p
        for k, (s, e) in SEG.items():
            f = lambda q: (x0 + q[0] * cap * .56 + .09 * q[1] * cap * .5, at[1] + q[1] * cap * .55)
            s_, e_ = np.array(f(s)), np.array(f(e))
            d = (e_ - s_) / np.linalg.norm(e_ - s_)
            n = np.array([-d[1], d[0]]) * cap * .062
            P = [s_ - d * cap * .03, s_ + d * cap * .03 + n, e_ - d * cap * .03 + n, e_ + d * cap * .03, e_ - d * cap * .03 - n, s_ + d * cap * .03 - n]
            _poly(b, m if k in DIGIT[ch] else o, P)
    b.put(into, m.astype(np.float32) / 255)
    b.put('cut', o.astype(np.float32) / 255 * .45)


def _count(b):
    for z, t in ((1.12, '01992'), (0, '10753'), (-1.12, '99999')):
        P = box((-1.72, 1.72), (z - .50, z + .50))
        b.panel(P, .06)
        number(b, t, (0, z), .84)


def pills(b, xr, z, tall, full, n=8, into='inlay'):
    """A gauge in leaning pills: `full` of them alight, a bracket round the lot."""
    m, g = _new(b), _new(b)
    s, k = (xr[1] - xr[0]) / n, tall * .22
    for i in range(n):
        x = xr[0] + s * i
        q = [(x + s * .10 - k / 2 + .0, z - tall / 2), (x + s * .86 - k / 2, z - tall / 2), (x + s * .86 + k / 2, z + tall / 2), (x + s * .10 + k / 2, z + tall / 2)]
        _poly(b, m if i < full else g, q)
    b.put(into, m.astype(np.float32) / 255), b.put('ground', g.astype(np.float32) / 255 * .9)
    e = _new(b)
    for y in (.78, -.78):
        _line(b, e, [(xr[0] - .02 + y * k * .7, z + y * tall), (xr[1] + .02 + y * k * .7, z + y * tall)], .05)
    b.put('raised', e.astype(np.float32) / 255)


def plates(b, xr, zr, n=3, into='raised'):
    """Squares of plate with a bolt in every corner, one of them put on crooked."""
    m, l = _new(b), _new(b)
    s = (xr[1] - xr[0]) / n
    for i in range(n):
        for j in range(n):
            c = np.array([xr[0] + s * (i + .5), zr[0] + s * (j + .5)])
            t = .07 if (i, j) == (1, 0) else 0
            R = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
            _poly(b, m, [c + R @ (np.array(p) * s * .465) for p in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for p in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                q = c + R @ (np.array(p) * s * .35)
                if (i, j, p) != (2, 2, (1, 1)):
                    _dot(b, l, q, s * .075, line=s * .035)
                else:
                    _dot(b, l, q, s * .055)
    a = lay(b, m, into, box(xr, zr), mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


def dagger_cross(b, c, r, into='raised'):
    """A cross that is also a dagger, off the red doors: flared arms, a long point, a chain of them down a frame."""
    m = _new(b)
    for k, z in enumerate((c[1] + r * .52, c[1] - r * .52)):
        s = r * .46
        u = lambda x, y: (c[0] + s * x, z + s * y)
        _poly(b, m, [u(-.14, .16), u(-.72, .34), u(-.86, .16), u(-.72, -.02), u(-.16, .02), u(-.20, -.55), u(0, -1.12), u(.20, -.55), u(.16, .02), u(.72, -.02), u(.86, .16), u(.72, .34), u(.14, .16), u(.22, .72), u(0, .96), u(-.22, .72)])
        _dot(b, m, u(0, .16), s * .09, 0)
    for x in (-1, 1):
        for q in np.linspace(-.92, .92, 7):
            _dot(b, m, (c[0] + x * r * .60, c[1] + q * r), r * .045)
    return lay(b, m, into, box((c[0] - r * .72, c[0] + r * .72), (c[1] - r * 1.04, c[1] + r * 1.04)), rim=.07)


def more(b, at, wide):
    """What it always says, louder each time."""
    z = at[1]
    for cap, t in ((.38, 'MORE'), (.58, 'MORE'), (.80, 'MORE')):
        b.words(t, (at[0], z), cap, kind='plain', track=.02)
        z -= cap * .50 + .52 + cap * .22
    m = b.inlay.copy()
    rng = np.random.default_rng(5)
    big = cv2.resize(rng.random((9, 9)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    fine = cv2.resize(rng.random((b.h // 5, b.w // 5)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.inlay[:] = m * np.clip((big * .5 + fine * .5 - .24) * 9, 0, 1)


def fist(b, c, r, into='inlay'):
    """A fist on its way: four knuckles, a thumb across, two chevrons behind it because it is not stopping."""
    m = _new(b)
    u = lambda x, z: (c[0] + r * z, c[1] - r * x)
    q = lambda x0, x1, z0, z1, k=.07: C(u(x0, z0 + k), u(x0, z1 - k), u(x0 + k, z1), u(x1 - k, z1), u(x1, z1 - k), u(x1, z0 + k), u(x1 - k, z0), u(x0 + k, z0))
    for i in range(4):
        x = -.60 + .30 * i
        _poly(b, m, q(x, x + .265, .22, .82 - (.05 if i in (0, 3) else 0)))
    _poly(b, m, q(-.60, .18, -.16, .16, .09)), _poly(b, m, [u(.24, .16), u(.595, .16), u(.595, -.20), u(.40, -.42), u(-.42, -.42), u(-.60, -.24), u(.16, -.24)])
    _poly(b, m, [u(-.40, -.50), u(.38, -.50), u(.38, -.62), u(-.40, -.62)])
    for k in range(2):
        z = -.74 - .24 * k
        _poly(b, m, [u(-.52, z - .16), u(0, z + .08), u(.52, z - .16), u(.52, z - .30), u(0, z - .06), u(-.52, z - .30)])
    b.put(into, m.astype(np.float32) / 255)


def crown(b, c, r, into='raised'):
    """The shotgun's flash, scalloped like a shell: three rows of lobes round a hole."""
    m = _new(b)
    for q, w, n in ((1.0, .22, 11), (.74, .19, 9), (.50, .16, 7)):
        P, L = [], []
        for t in np.linspace(math.radians(-14), math.radians(194), n * 16):
            k = (t - math.radians(-14)) / math.radians(208) * n
            P.append(_pol(c, r * (q - .09 + .11 * abs(math.sin(math.pi * k))), t))
        a0, a1 = math.radians(-14), math.radians(194)
        _poly(b, m, P + [_pol(c, r * (q - w), t) for t in np.linspace(a1, a0, 60)])
        _line(b, m, [_pol(c, r * (q - w), t) for t in np.linspace(a0, a1, 60)], r * .030, on=0)
    _poly(b, m, [_pol(c, r * .34, t) for t in np.linspace(math.radians(-14), math.radians(194), 40)], 0)
    b.put('ground', cv2.dilate(m, np.ones((9, 9))).astype(np.float32) / 255 * (1 - m.astype(np.float32) / 255))
    b.put(into, m.astype(np.float32) / 255)


def rockets(b, c, r, n=3, into='inlay'):
    """Not one: three abreast, the middle one winning."""
    m = _new(b)
    s = 2 * r / n
    for k in range(n):
        x, z = c[0] + (k - (n - 1) / 2) * s, c[1] + (.18 * r if k == n // 2 else 0)
        u = lambda a, q: (x + s * .5 * a, z + r * q)
        _poly(b, m, S(u(-.40, .22), u(-.36, .48), u(0, .82)).tolist() + S(u(0, .82), u(.36, .48), u(.40, .22)).tolist())
        _poly(b, m, [u(-.42, .14), u(.42, .14), u(.42, -.44), u(-.42, -.44)])
        _poly(b, m, [u(-.42, -.18), u(-.84, -.50), u(-.84, -.74), u(-.42, -.56)]), _poly(b, m, [u(.42, -.18), u(.84, -.50), u(.84, -.74), u(.42, -.56)])
        _poly(b, m, [u(-.20, -.52), u(.20, -.52), u(.26, -.70), u(-.26, -.70)])
        for i, L in enumerate((.12, .22, .12)):
            _line(b, m, [u(-.24 + .24 * i, -.78), u(-.24 + .24 * i, -.80 - L)], s * .07)
        _line(b, m, [u(-.42, -.06), u(.42, -.06)], r * .045, on=0)
    b.put(into, m.astype(np.float32) / 255)


def rounds(b, xr, zr, w=.27, into='raised', seed=2):
    """Cartridges, side by side, row on row, till there is no plate left to see. One is missing."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    n = int((xr[1] - xr[0]) / w)
    s, h = (xr[1] - xr[0]) / n, (zr[1] - zr[0]) / 3
    for j in range(3):
        for i in range(n):
            if (i, j) == (n - 4, 1):
                continue
            x, z = xr[0] + s * (i + .5), zr[0] + h * j + .03 + rng.uniform(-.015, .015)
            _poly(b, m, [(x - s * .42, z), (x + s * .42, z), (x + s * .42, z + h * .05), (x + s * .36, z + h * .08), (x + s * .38, z + h * .58), (x + s * .24, z + h * .66)] + S((x + s * .22, z + h * .68), (x + s * .17, z + h * .82), (x, z + h * .95)).tolist() + S((x, z + h * .95), (x - s * .17, z + h * .82), (x - s * .22, z + h * .68)).tolist() + [(x - s * .24, z + h * .66), (x - s * .38, z + h * .58), (x - s * .36, z + h * .08), (x - s * .42, z + h * .05)])
            for q in (.095, .67):
                _line(b, l, [(x - s * .36, z + h * q), (x + s * .36, z + h * q)], .022)
    a = lay(b, m, into, box(xr, zr), mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


def arcs(b, p, q, spread, n=5, into='inlay', seed=21):
    """The Lancer let go: one thick stroke, others leaving it, every one with twigs."""
    rng, m = np.random.default_rng(seed), _new(b)

    def bolt(a, z, w, deep):
        P = [np.array(a, float), np.array(z, float)]
        for lv in range(5):
            Q = [P[0]]
            for u, v in zip(P, P[1:]):
                d = v - u
                Q += [(u + v) / 2 + np.array([-d[1], d[0]]) * rng.normal(0, .10 if lv < 2 else .13), v]
            P = Q
        _line(b, m, P, w, w * .25)
        if deep:
            for k in rng.choice(np.arange(4, len(P) - 3), 4 if deep > 1 else 2, replace=False):
                d = P[k + 1] - P[k - 1]
                t = rng.choice([-1, 1]) * rng.uniform(.4, 1.0)
                R = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
                e = P[k] + R @ (d / np.linalg.norm(d)) * np.linalg.norm(np.array(z) - np.array(a)) * rng.uniform(.14, .34)
                bolt(P[k], e, w * .5, deep - 1)
    for k in range(n):
        o = (k - (n - 1) / 2) * spread
        bolt(p, (q[0], q[1] + o), .075 if k == n // 2 else .045, 2 if k == n // 2 else 1)
    _dot(b, m, p, .12)
    b.put(into, m.astype(np.float32) / 255)


def bonus(b, rows, at, cap, into='inlay'):
    """Points, chalked up."""
    for i, (t, x, k) in enumerate(rows):
        b.words(t, (at[0] + x, at[1] - i * cap * 1.36), cap * k, kind='plain', track=.03, turn=(4, -3, 2, -2)[i % 4], into=into)


def slats(b, xr, zr, n=6, into='raised'):
    """Slats over one another, the top and bottom ones marked on the slant."""
    m, l = _new(b), _new(b)
    h = (zr[1] - zr[0]) / n
    for k in range(n):
        z = zr[0] + h * k
        _poly(b, m, box(xr, (z + h * .16, z + h * .97)))
        _line(b, l, [(xr[0], z + h * .22), (xr[1], z + h * .22)], h * .10)
        if k in (0, n - 1):
            for x in np.arange(xr[0] - h, xr[1], h * .72):
                _poly(b, l, [(x, z + h * .30), (x + h * .32, z + h * .30), (x + h * .86, z + h * .90), (x + h * .54, z + h * .90)])
        else:
            for x in (xr[0] + .16, xr[1] - .16):
                _dot(b, l, (x, z + h * .56), h * .10, line=h * .04)
    a = lay(b, m, into, box(xr, zr), mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


# name: (how it is drawn, what on, blood thrown at it 0..1 (none here), how it is cut)
SHEET = dict(number=(_count, 'soot_steel', 0, dict(paint=True, gold=LED, wake=(1.0, .03, .014), power=2.0, ground=(.012, .003, .003))), pills=(lambda b: (pills(b, W, .75, .85, 6), pills(b, W, -.75, .85, 3)), 'soot_steel', 0, dict(paint=True, gold=ORANGE)), plates=(lambda b: plates(b, W, W), 'rain_plate', 0, dict(proud=(.30, .24, .16), polish=.35, stand=.12)),
             dagger_cross=(lambda b: dagger_cross(b, (0, 0), 1.72), 'rain_plate', 0, dict(proud=(.52, .012, .008), polish=1.0, stand=.11)), more=(lambda b: more(b, (0, 1.42), 3.4), 'strap_green', 0, dict(paint=True, gold=BONE)), fist=(lambda b: fist(b, (.22, 0), 1.62), 'big_white', 0, dict(paint=True, gold=SOOT)), crown=(lambda b: crown(b, (0, -.62), 1.72), 'soot_steel', 0, dict(proud=(.92, .24, .016), polish=1.0, stand=.10)),
             rockets=(lambda b: rockets(b, (0, .12), 1.72), 'strap_green', 0, dict(paint=True, gold=BONE)), rounds=(lambda b: rounds(b, W, W), 'soot_steel', 0, dict(proud=(.66, .40, .12), polish=.95, stand=.12)), arcs=(lambda b: arcs(b, (-1.7, 0), (1.55, 0), .72), 'lancer_black', 0, dict(paint=True, gold=CYAN, wake=CYAN, power=2.0)),
             bonus=(lambda b: bonus(b, [('+500', -.1, 1.0), ('+125', .35, .8), ('+75', -.45, .8), ('RUDE', .2, .95)], (0, 1.28), .66), 'rain_plate', 0, dict(paint=True, gold=(.66, .64, .58))), slats=(lambda b: slats(b, W, W), 'caution', 0, dict(proud=(.36, .30, .22), polish=.35, stand=.12)))
