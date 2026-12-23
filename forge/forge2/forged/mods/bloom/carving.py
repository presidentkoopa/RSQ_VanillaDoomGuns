"""Bloom's own marks: the wall coming off the meat, the door growing teeth, what frost does, what the base paints on its drums. Drawn new; docs/mods/bloom/KIT.md
says which picture each came from. Its crypt signs are Blood's and stay in blood/."""
import math

import cv2
import numpy as np
from scipy import ndimage as nd

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _wool(b, step, seed):
    """A cloudy field, 0..1."""
    r = np.random.default_rng(seed)
    n = r.random((max(4, int(b.h / b.k / step) + 3), max(4, int(b.w / b.k / step) + 3))).astype(np.float32)
    return cv2.resize(n, (b.w, b.h), interpolation=cv2.INTER_CUBIC)


def peel(b, xr, zr, much=.5, seed=6):
    """Plaster coming away: the flakes that are left stand up, cracked, curled at their edges; between them the meat (`inlay`) with cords in it."""
    f = _wool(b, .85, seed) * .55 + _wool(b, .36, seed + 1) * .30 + _wool(b, .14, seed + 2) * .15
    on = (f > np.quantile(f, much)).astype(np.uint8)
    on = cv2.morphologyEx(on, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    inside = b.inside(box(xr, zr)) > 0
    d = cv2.distanceTransform(on, cv2.DIST_L2, 5) / b.k
    lip = np.clip(1 - d / .10, 0, 1) * on
    b.put('raised', (np.clip(.62 * on + .38 * lip, 0, 1) * inside).astype(np.float32))
    meat = (1 - on) * inside
    b.put('inlay', cv2.GaussianBlur(meat.astype(np.float32), (0, 0), 1.0) * inside * (1 - on))
    c = np.abs(_wool(b, .55, seed + 5) * .7 + _wool(b, .22, seed + 6) * .3 - .5)
    b.put('cut', (np.clip(1 - c / .022, 0, 1) * inside * np.where(on, .9, .55)).astype(np.float32))
    under = cv2.distanceTransform((1 - on).astype(np.uint8), cv2.DIST_L2, 5) / b.k
    b.put('ground', (np.clip(1 - under / .07, 0, 1) * (1 - on) * inside * .9).astype(np.float32))


def _tooth(b, m, x, foot, w, h, up=1, lean=0.0):
    """A big blunt door tooth, its root in the gum at `foot`."""
    f = lambda u, v: (x + u * w + lean * v * w, foot + up * v * h)
    _poly(b, m, C(f(-.40, .0), f(-.46, .45), f(-.40, .86), f(-.12, 1.0), f(.14, .97), f(.42, .84), f(.46, .42), f(.40, .0)))


def door_teeth(b, xr, z, tall, seed=4):
    """The jaw that comes up through the base's doors: broad crooked teeth, top and bottom, in a rope of gum."""
    rng = np.random.default_rng(seed)
    m, l, g = _new(b), _new(b), _new(b)
    for up, foot in ((1, z - tall * .52), (-1, z + tall * .52)):
        x = xr[0] - .05
        while x < xr[1]:
            w = tall * rng.uniform(.20, .32)
            if rng.random() > .07:
                h = tall * rng.uniform(.38, .50)
                _tooth(b, m, x + w / 2, foot, w, h, up, rng.uniform(-.12, .12))
                if rng.random() < .55:                                                                      # a crack up from the biting end, crooked, no two alike
                    q = x + w * rng.uniform(.25, .75)
                    P = [(q, foot + up * h * 1.02)]
                    for t in np.linspace(.88, rng.uniform(.35, .65), 5):
                        P.append((P[-1][0] + w * rng.uniform(-.10, .10), foot + up * h * t))
                    _line(b, l, P, .034, .006)
            x += w * .98
        P = [(x, foot - up * tall * .07 + tall * .035 * math.sin(9 * x + up)) for x in np.linspace(xr[0], xr[1], 60)]
        _line(b, g, P, tall * .21)
        for x in np.arange(xr[0], xr[1], .16):
            _line(b, l, S((x, foot - up * tall * .16), (x + .04, foot - up * tall * .06), (x + .02, foot + up * tall * .02)), .022, .008)
    keep = (b.inside(box(xr, (z - tall, z + tall))) > 0).astype(np.float32)
    t, q = m.astype(np.float32) / 255 * keep, g.astype(np.float32) / 255 * keep
    b.put('raised', np.maximum(t, q))
    b.put('inlay', q * np.where(t > .5, 0, 1))
    mouth = _new(b)
    _poly(b, mouth, box(xr, (z - tall * .52, z + tall * .52)))
    b.put('ground', np.clip(mouth.astype(np.float32) / 255 * keep - np.maximum(t, q), 0, 1))
    b.put('cut', l.astype(np.float32) / 255 * np.maximum(t, q) * .8)


def icicles(b, xr, z, long, seed=3, into='raised'):
    """What hangs off everything in the frozen levels: a lip of ice and spikes of every length."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    _poly(b, m, [(xr[0], z), (xr[1], z)] + [(x, z - .16 - .05 * math.sin(7 * x) - .04 * math.sin(17 * x)) for x in np.linspace(xr[1], xr[0], 60)])
    x = xr[0] + .06
    while x < xr[1] - .05:
        w, L = rng.uniform(.08, .20), long * rng.uniform(.18, 1) ** 1.5
        P = np.array([(x + .012 * math.sin(9 * t + x), z - .08 - (L + .1) * t) for t in np.linspace(0, 1, 22)])
        _line(b, m, P, w * np.interp(np.linspace(0, 1, 22), [0, .15, .6, 1], [1.5, 1, .52, .08]) * (1 + .10 * np.sin(np.linspace(0, 16, 22) + x * 5)))
        _line(b, l, P[2:-7] - (w * .18, 0), w * .16, w * .05)
        x += w * rng.uniform(.85, 2.0)
    a = lay(b, m, into, mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a * .5)


def ferns(b, c, r, n=17, seed=5, into='inlay'):
    """Frost on glass: ferns growing out from where the cold came in."""
    rng, m = np.random.default_rng(seed), _new(b)

    def grow(p, a, L, w, deep):
        P = [np.asarray(p, float)]
        for k in range(14):
            a += rng.normal(0, .045)
            P.append(P[-1] + L / 14 * np.array([math.cos(a), math.sin(a)]))
            if deep and k > 0:
                for s in (1, -1):
                    grow(P[-1], a + s * rng.uniform(.78, .98), L * (.34 if deep == 2 else .22) * (1 - k / 15) * rng.uniform(.8, 1.1), w * .55, deep - 1)
        _line(b, m, P, w, w * .25)
    for k in range(n):
        grow(c, 2 * math.pi * k / n + rng.uniform(-.25, .25), r * rng.uniform(.65, 1), .035, 2)
    b.put(into, m.astype(np.float32) / 255)


def spine(b, x, zr, wide, n=9, into='raised'):
    """A back opened out flat on the wall: a chain of vertebrae, ribs off both sides."""
    m, l = _new(b), _new(b)
    s = (zr[1] - zr[0]) / n
    for k in range(n):
        z = zr[0] + (k + .5) * s
        for q in (1, -1):
            _line(b, m, S((x + q * wide * .10, z + s * .10), (x + q * wide * .48, z + s * .30), (x + q * wide * .82, z + s * .02), (x + q * wide, z - s * .42)), s * .30, s * .10)
            _poly(b, m, C((x + q * wide * .05, z + s * .20), (x + q * wide * .20, z + s * .34), (x + q * wide * .22, z + s * .02), (x + q * wide * .06, z - s * .12)))
        _poly(b, m, C((x, z + s * .46), (x - wide * .115, z + s * .24), (x - wide * .085, z - s * .22), (x, z - s * .42), (x + wide * .085, z - s * .22), (x + wide * .115, z + s * .24)))
        _line(b, l, S((x - wide * .09, z - s * .30), (x, z - s * .22), (x + wide * .09, z - s * .30)), s * .07), _dot(b, l, (x, z + s * .08), s * .085)
    a = lay(b, m, into, box((x - wide * 1.08, x + wide * 1.08), zr))
    b.put('cut', l.astype(np.float32) / 255 * a)


def guts(b, xr, zr, wide=.36, seed=2, into='raised'):
    """Bowel, packed side by side in its loops."""
    m, l = _new(b), _new(b)
    n = max(2, int((zr[1] - zr[0]) / (wide * 1.06)))
    rows = [zr[0] + (k + .5) * (zr[1] - zr[0]) / n for k in range(n)]
    P = []
    for k, z in enumerate(rows):
        X = np.linspace(xr[0] + wide * .6, xr[1] - wide * .6, 34)
        q = [(x, z + .10 * math.sin(2.1 * x + seed)) for x in (X if k % 2 == 0 else X[::-1])]
        P += q
        if k < n - 1:
            e, d = q[-1], (1 if k % 2 == 0 else -1)
            h = (rows[k + 1] - z) / 2
            P += [(e[0] + d * h * math.sin(t) * .9, e[1] + h * (1 - math.cos(t)) + .0) for t in np.linspace(.3, math.pi - .3, 8)]
    P = np.array(P)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.arange(0, L[-1], .03)
    P = np.c_[np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])]
    _line(b, m, P, wide * (.86 + .10 * np.sin(t * 7.5)))
    T = np.gradient(P, axis=0)
    N = np.c_[-T[:, 1], T[:, 0]] / np.maximum(np.linalg.norm(T, axis=1), 1e-6)[:, None]
    for k in range(6, len(P) - 6, 28):
        _line(b, l, S(P[k] + N[k] * wide * .40, P[k] + T[k] * 2, P[k] - N[k] * wide * .40), .030, .014)
    a = lay(b, m, into, box(xr, zr), mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a * .8)


def seam(b, P, wide=.30, step=.24, seed=8):
    """Where two things have been sewn into one: a puckered lip, black thread across it, knots."""
    rng, m, l, t = np.random.default_rng(seed), _new(b), _new(b), _new(b)
    Q = spline(np.asarray(P, float), 30)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    D = np.gradient(Q, axis=0)
    N = np.c_[-D[:, 1], D[:, 0]] / np.maximum(np.linalg.norm(D, axis=1), 1e-6)[:, None]
    for s in (1, -1):
        _line(b, m, Q + N * s * wide * .27, wide * .46)
    _line(b, l, Q, .05)
    for d in np.arange(step * .5, L[-1], step):
        q, n = np.array([np.interp(d, L, Q[:, i]) for i in (0, 1)]), np.array([np.interp(d, L, N[:, i]) for i in (0, 1)])
        u = np.array([n[1], -n[0]])
        a, c = q + n * wide * rng.uniform(.48, .62) + u * rng.uniform(-.04, .04), q - n * wide * rng.uniform(.48, .62) + u * rng.uniform(-.04, .04)
        _line(b, t, S(a, (a + c) / 2 + u * .015, c), .045), _dot(b, t, a, .045), _dot(b, t, c, .045)
    k = t.astype(np.float32) / 255
    b.put('raised', np.maximum(m.astype(np.float32) / 255 * .8, k)), b.put('cut', l.astype(np.float32) / 255 * (1 - k)), b.put('inlay', k)


def wiring(b, xr, zr, seed=7, into='raised'):
    """The backs of its walls: chips, ribbons, coils and boxes with every gap filled by another wire."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    for k in range(34):
        x, z = rng.uniform(*xr), rng.uniform(*zr)
        n, d, L = int(rng.integers(2, 6)), rng.choice([0, 1]), rng.uniform(.5, 1.8)
        for i in range(n):
            o = np.array([0, i * .075]) if d else np.array([i * .075, 0])
            u = np.array([1, 0]) if d else np.array([0, 1])
            p = np.array([x, z]) + o
            q = p + u * L
            e = q + (np.array([.25, .25]) if d else np.array([-.25, .25]))
            _line(b, m, [p, q], .042), _line(b, m, [q, e], .042), _line(b, m, [e, e + u * L * .4], .042)
    for k in range(13):
        x, z, w, h = rng.uniform(xr[0], xr[1] - .5), rng.uniform(zr[0], zr[1] - .4), rng.uniform(.3, .75), rng.uniform(.22, .5)
        _poly(b, m, box((x - .05, x + w + .05), (z - .05, z + h + .05)), 0), _poly(b, m, box((x, x + w), (z, z + h)))
        for i in range(int(w / .10)):
            for y in (z - .06, z + h + .06):
                _dot(b, m, (x + .06 + i * .10, y), .024)
        if rng.random() < .5:
            _dot(b, l, (x + w * .3, z + h * .5), .055)
        else:
            _line(b, l, [(x + w * .15, z + h * .5), (x + w * .85, z + h * .5)], .05)
    a = lay(b, m, into, box(xr, zr), .05, mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


def poison(b, c, r, words='POISON'):
    """The base's warning: a triangle on its point, a word across its top, a thing with too many arms under it. Paint."""
    m, u = _new(b), lambda x, y: np.asarray(c, float) + r * np.array([x, y])
    T = lambda k: [u(0, -.92 * k - .02 * (1 - k)), u(-1.0 * k, .72 * k + .03), u(1.0 * k, .72 * k + .03)]
    _poly(b, m, T(1.0)), _poly(b, m, T(.93), 0), _poly(b, m, T(.88))
    _poly(b, m, [u(-.66, .56), u(.66, .56), u(.53, .32), u(-.53, .32)], 0)
    _dot(b, m, u(0, -.06), r * .085, 0)
    for k in range(3):                                                       # three crooks round a hole
        a = math.pi / 2 + 2 * math.pi * k / 3
        P = [u(q * math.cos(a + s), -.06 + q * math.sin(a + s)) for q, s in ((.09, 0), (.17, .18), (.25, .02), (.28, -.42), (.20, -.62))]
        _line(b, m, S(*P), r * .075, r * .030, on=0)
    b.put('inlay', m.astype(np.float32) / 255)
    q = b.inlay.copy()
    b.words(words, u(0, .44), r * .17, 'inlay', kind='plain')
    b.inlay = np.maximum(q, b.inlay)


def acid(b, xr, z, long, seed=9, into='inlay'):
    """Slime over a lip: fat slow runs with a bead on each, holes where it stretched."""
    rng, m = np.random.default_rng(seed), _new(b)
    top = [(x, z + .10 * math.sin(3 * x + 1) + .05 * math.sin(8 * x)) for x in np.linspace(xr[0], xr[1], 50)]
    _poly(b, m, top + [(x, z - .30 - .10 * math.sin(4.3 * x)) for x in np.linspace(xr[1], xr[0], 50)])
    x = xr[0] + .18
    while x < xr[1] - .1:
        w, L = rng.uniform(.14, .30), long * rng.uniform(.2, 1)
        P = np.array([(x, z - .15 - L * t) for t in np.linspace(0, 1, 20)])
        _line(b, m, P, w * np.interp(np.linspace(0, 1, 20), [0, .18, .7, 1], [2.1, .85, .55, .75])), _dot(b, m, P[-1], w * .56)
        if rng.random() < .35:
            _dot(b, m, P[-1] - (0, w * 1.9), w * .30)
        x += w * rng.uniform(1.5, 2.4)
    for _ in range(9):
        _dot(b, m, (rng.uniform(*xr), z - rng.uniform(.0, .2)), rng.uniform(.025, .06), 0)
    b.put(into, m.astype(np.float32) / 255)


def grate(b, xr, zr, n=5):
    """The floor grille of the last levels: rounded bars in a riveted frame, something red under it (`inlay`)."""
    m, g = _new(b), _new(b)
    r = .28
    _line(b, m, np.array([(xr[0] + r, zr[0] + .16), (xr[1] - r, zr[0] + .16)]), .32), _line(b, m, np.array([(xr[0] + r, zr[1] - .16), (xr[1] - r, zr[1] - .16)]), .32)
    _line(b, m, np.array([(xr[0] + .16, zr[0] + r), (xr[0] + .16, zr[1] - r)]), .32), _line(b, m, np.array([(xr[1] - .16, zr[0] + r), (xr[1] - .16, zr[1] - r)]), .32)
    for x in (xr[0] + r, xr[1] - r):
        for z in (zr[0] + r, zr[1] - r):
            _dot(b, m, (x, z), .28)
    s = (xr[1] - xr[0] - .64) / n
    for k in range(n):
        x = xr[0] + .32 + (k + .5) * s
        _line(b, m, [(x, zr[0] + .46), (x, zr[1] - .46)], s * .62)
        for z in (zr[0] + .62, 0, zr[1] - .62):
            _line(b, m, [(x - s * .5, z), (x + s * .5, z)], .14)
    l = _new(b)
    for k in range(8):
        for z in (zr[0] + .16, zr[1] - .16):
            _dot(b, l, (xr[0] + .3 + k * (xr[1] - xr[0] - .6) / 7, z), .075, line=.025)
    _poly(b, g, box((xr[0] + .2, xr[1] - .2), (zr[0] + .2, zr[1] - .2)))
    a = m.astype(np.float32) / 255
    b.put('raised', a), b.put('inlay', np.clip(g.astype(np.float32) / 255 - a, 0, 1)), b.put('cut', l.astype(np.float32) / 255 * a)


def roots(b, c, r, seed=11, into='raised'):
    """What the meat puts out over a wall it has not reached yet: cords that fork and fork, a knot where they start."""
    rng, m = np.random.default_rng(seed), _new(b)

    def cord(p, a, L, w, deep):
        P = [np.asarray(p, float)]
        for k in range(12):
            a += rng.normal(0, .20)
            P.append(P[-1] + L / 12 * np.array([math.cos(a), math.sin(a)]))
        P = spline(np.array(P), 4)
        _line(b, m, P, w, w * .45)
        if deep:
            for _ in range(2):
                k = int(rng.integers(len(P) // 3, len(P) - 2))
                cord(P[k], a + rng.choice([-1, 1]) * rng.uniform(.4, .9), L * .62, w * .55, deep - 1)
    for k in range(7):
        cord(c, 2 * math.pi * k / 7 + rng.uniform(-.2, .2), r * rng.uniform(.7, 1.0), r * .13, 3)
    _dot(b, m, c, r * .19)
    lay(b, m, into, mat=False)


_f, _p = dict(proud='own'), lambda *c: dict(paint=True, gold=c)
W = (-1.8, 1.8)
MEAT, GUM = (.30, .050, .036), (.30, .070, .055)
_cat = lambda *F: (lambda b: [f(b) for f in F] and None)
SHEET = dict(door_teeth=(lambda b: door_teeth(b, W, 0, 2.7), 'base_plate', 0, dict(proud=(.66, .48, .26), polish=.95, paint=True, gold=GUM, stand=.10)), peel=(lambda b: peel(b, W, W), 'base_plate', 0, dict(proud='own', paint=True, gold=MEAT, stand=.08)),
             roots=(lambda b: roots(b, (-.2, -.1), 1.75), 'graft_meat', 0, dict(proud='own', stand=.08)), guts=(lambda b: guts(b, W, W), 'graft_meat', 0, dict(proud='own', stand=.10)), spine=(lambda b: spine(b, 0, (-1.8, 1.8), 1.55, 6), 'sick_hide', 0, dict(proud=(.70, .56, .36), polish=.8, stand=.07)),
             seam=(_cat(lambda b: seam(b, [(-1.7, .7), (-.6, 1.05), (.5, .55), (1.7, .95)], .42), lambda b: seam(b, [(-1.7, -1.0), (0, -.6), (1.7, -1.1)], .34, .19, 3)), 'pale_skin', 0, dict(proud='own', paint=True, gold=(.012, .010, .010), stand=.06)),
             icicles=(lambda b: icicles(b, W, 1.55, 2.9), 'uac_black', .85, dict(proud=(.62, .74, .98), polish=.95, stand=.07)), ferns=(lambda b: ferns(b, (-1.5, -1.5), 3.3), 'uac_black', 0, _p(.66, .80, 1.0)),
             wiring=(lambda b: wiring(b, W, W), 'uac_black', 0, dict(proud=(.34, .33, .26), stand=.05)), poison=(lambda b: poison(b, (0, .08), 1.75), 'cannon_steel', 0, _p(.78, .52, .030)),
             acid=(lambda b: acid(b, W, 1.2, 2.3), 'cannon_steel', 0, dict(paint=True, gold=(.05, .52, .020), wake=(.20, 1.0, .08))), grate=(lambda b: grate(b, W, W), 'base_plate', 0, dict(proud='own', paint=True, gold=(.85, .040, .020), stand=.09)))
