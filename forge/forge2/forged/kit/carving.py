"""Carving that belongs somewhere: more words for ornament.py's Board, by the kind of place or people they come from.

    from forge2.forged.kit import carving as C
    b = Board((0, 20), (-3, 3))
    C.frets(b, (0, 20), -2.8, .8)                a band of temple steps along the bottom
    C.serpent(b, [(1, 0), (6, 1), (11, -1), (18, .5)], .9)
    C.glyphs(b, (2, 18), (1, 2.6), 'nile')

Everything takes `into`: 'raised' (stands up out of a sunk field), 'cut' (cut into plain metal or stone) or 'inlay' (another metal, or paint, let in).
Every picture is drawn here. The glyphs are pictures, not writing: they say nothing in any language. Runes are real letters and spell what they are given.

    python -m forge2.forged.kit.carving <out folder>      a plaque of each (then the studio line in forge2/forged/samples.py)"""
import math

import cv2
import numpy as np
from scipy import ndimage as nd

from .ornament import Board
from .solids import spline


def _new(b):
    return np.zeros((b.h, b.w), np.uint8)


def _poly(b, m, P, on=255):
    cv2.fillPoly(m, [np.round(b.px(P) * 16).astype(np.int32)], on, cv2.LINE_AA, 4)


def _dot(b, m, c, r, on=255, line=0):
    q = b.px(c)[0]
    cv2.circle(m, (int(q[0] * 16), int(q[1] * 16)), max(1, int(r * b.k * 16)), on, max(1, int(line * b.k)) if line else -1, cv2.LINE_AA, 4)


def _line(b, m, P, w, w1=None, on=255):
    if on:
        b.stroke(np.asarray(P, float), w, w1, m)
    else:
        q = _new(b)
        b.stroke(np.asarray(P, float), w, w1, q)
        m[:] = np.minimum(m, 255 - q)


def lay(b, m, into='raised', field=None, rim=.0, mat=True):
    """Put a drawing (0..255) on the board. field: an outline it is sunk in and kept inside."""
    a = m.astype(np.float32) / 255 if m.dtype == np.uint8 else m
    if field is not None:
        d = b.panel(field, rim) if into == 'raised' else b.inside(field)
        t = np.clip(d * b.k / 2, 0, 1)
        a = a * t
        if into == 'raised':
            b.ground = b.ground * (1 - a)
            if mat:
                b.matting(d, a)
    b.put(into, a)
    return a


def box(xr, zr):
    return [(xr[0], zr[0]), (xr[1], zr[0]), (xr[1], zr[1]), (xr[0], zr[1])]


# ================================================================ ruins
def key(b, xr, z, tall, into='raised', w=.13):
    """A Greek key, running along."""
    n = max(1, int(round((xr[1] - xr[0]) / (tall * 1.18))))
    s, m = (xr[1] - xr[0]) / n, _new(b)
    u = lambda x, y: (x * s, z + y * tall)
    for i in range(n):
        o = xr[0] + i * s
        P = [(.0, .07), (.0, .93), (.80, .93), (.80, .30), (.28, .30), (.28, .64), (.54, .64)]
        q = [(o + u(x + .08, y)[0], u(x, y)[1]) for x, y in P]
        for a, c in zip(q, q[1:]):
            _line(b, m, [a, c], w * tall)
    _line(b, m, [(xr[0], z + .07 * tall), (xr[1], z + .07 * tall)], w * tall)
    return lay(b, m, into, box((xr[0], xr[1]), (z - .02 * tall, z + 1.02 * tall)) if into == 'raised' else None)


def frets(b, xr, z, tall, into='raised'):
    """The stepped fret of Mexico: a stair, and a square hook that curls back over it."""
    n = max(1, int(round((xr[1] - xr[0]) / (tall * 1.5))))
    s, m = (xr[1] - xr[0]) / n, _new(b)
    for i in range(n):
        o = xr[0] + i * s
        at = lambda x, y: (o + x * s, z + y * tall)
        P = [at(0, 0)]
        for k in range(4):
            P += [at(.13 * k, .06 + .22 * k), at(.13 * (k + 1), .06 + .22 * k)]
        _poly(b, m, P + [at(.52, 0)])
        w = .13 * tall
        for a, c in zip([at(.92, .06), at(.92, .92), at(.42, .92), at(.42, .82)], [at(.92, .92), at(.42, .92), at(.42, .82)]):
            _line(b, m, [a, c], w)
        for a, c in zip([at(.92, .30), at(.66, .30), at(.66, .62), at(.78, .62)], [at(.66, .30), at(.66, .62), at(.78, .62)]):
            _line(b, m, [a, c], w * .9)
    return lay(b, m, into, box(xr, (z - .03 * tall, z + 1.03 * tall)) if into == 'raised' else None)


def sun(b, c, r, into='raised', rays=16):
    """A sun stone: rings within rings, steps, beads and points, and a face in the middle."""
    m = _new(b)
    c = np.asarray(c, float)
    u = lambda a, q: c + q * r * np.array([math.sin(a), math.cos(a)])
    _dot(b, m, c, r * .985, line=r * .045)
    for k in range(rays * 3):
        _dot(b, m, u(2 * math.pi * k / (rays * 3), .905), r * .030)
    _dot(b, m, c, r * .83, line=r * .03)
    for k in range(rays):
        a, d = 2 * math.pi * k / rays, math.pi / rays
        if k % 2 == 0:
            _poly(b, m, [u(a - d * .80, .56), u(a, .80), u(a + d * .80, .56)])
            _poly(b, m, [u(a - d * .34, .585), u(a, .70), u(a + d * .34, .585)], 0)
        else:
            for q in (.60, .68, .76):
                _line(b, m, [u(a - d * .5, q), u(a, q + .02), u(a + d * .5, q)], r * .035)
    _dot(b, m, c, r * .53, line=r * .03)
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8
        P = [u(a - .27, .36), u(a - .27, .49), u(a + .27, .49), u(a + .27, .36)]
        _poly(b, m, P)
        _dot(b, m, u(a, .425), r * .035, 0)
    _dot(b, m, c, r * .32)
    f = lambda x, y: c + r * .32 * np.array([x, y])           # the face
    for s in (1, -1):
        _poly(b, m, spline([f(s * .18, .10), f(s * .42, .28), f(s * .68, .14), f(s * .42, .0)], 8, closed=True), 0)
        _dot(b, m, f(s * .42, .13), r * .030)
        _line(b, m, [f(s * .12, .36), f(s * .45, .50), f(s * .76, .34)], r * .022, on=0)
        _line(b, m, [f(s * .30, -.55), f(s * .62, -.30), f(s * .74, -.05)], r * .016, on=0)
    _line(b, m, [f(0, .25), f(-.13, -.16), f(.13, -.16)], r * .018, on=0)
    _poly(b, m, spline([f(-.34, -.36), f(0, -.30), f(.34, -.36), f(.22, -.62), f(-.22, -.62)], 6, closed=True), 0)
    _poly(b, m, [f(-.15, -.40), f(.15, -.40), f(.10, -.86), f(-.10, -.86)])
    t = np.linspace(0, 2 * math.pi, 80, endpoint=False)
    return lay(b, m, into, [u(a, 1.02) for a in t] if into == 'raised' else None, mat=False)


def _nile():
    """Small pictures in a box 1 by 1: [(kind, points or centre, width or radius, on)]"""
    s = lambda *P: spline(P, 8)
    c = lambda *P: spline(P, 8, closed=True)
    return dict(
        eye=[('l', s((.05, .55), (.30, .74), (.62, .72), (.95, .52)), .07, 1), ('l', s((.05, .55), (.35, .42), (.65, .42), (.95, .52)), .06, 1), ('d', (.48, .57), .12, 1), ('l', s((.03, .74), (.35, .92), (.72, .88), (.98, .72)), .06, 1),
             ('l', s((.40, .42), (.36, .24), (.38, .08)), .06, 1), ('l', s((.60, .42), (.76, .20), (.92, .14), (.95, .26), (.85, .28)), .05, 1)],
        ankh=[('l', c((.5, .52), (.30, .78), (.5, .97), (.70, .78)), .09, 1), ('l', [(.5, .52), (.5, .03)], .12, 1), ('l', [(.18, .48), (.82, .48)], .12, 1)],
        water=[('l', [(.02 + .12 * i, .5 + (.10 if i % 2 else -.10) + o) for i in range(9)], .07, 1) for o in (-.28, 0, .28)],
        sun=[('o', (.5, .5), .36, 1), ('d', (.5, .5), .11, 1)],
        bird=[('f', c((.10, .60), (.25, .82), (.40, .84), (.50, .66), (.78, .46), (.98, .18), (.62, .28), (.36, .30), (.24, .48)), 0, 1), ('f', [(.13, .72), (.0, .66), (.14, .60)], 0, 1), ('d', (.29, .73), .035, 0), ('l', [(.44, .32), (.42, .04), (.28, .04)], .05, 1),
              ('l', [(.58, .30), (.56, .04), (.42, .04)], .05, 1), ('l', s((.42, .56), (.62, .44), (.86, .28)), .03, 0)],
        reed=[('f', c((.40, .10), (.34, .55), (.52, .97), (.66, .55), (.56, .10)), 0, 1), ('l', [(.50, .04), (.51, .82)], .035, 0)] + [('l', [(.51, .30 + .12 * i), (.62, .38 + .12 * i)], .025, 0) for i in range(4)],
        beetle=[('f', c((.5, .08), (.26, .26), (.24, .52), (.5, .64), (.76, .52), (.74, .26)), 0, 1), ('f', c((.34, .66), (.5, .84), (.66, .66), (.5, .60)), 0, 1), ('l', [(.5, .10), (.5, .58)], .03, 0), ('l', [(.27, .50), (.73, .50)], .03, 0), ('o', (.5, .93), .06, 1)]
        + [('l', [(.5 + q * .24, z), (.5 + q * .40, z + d), (.5 + q * .44, z + d * 2.2)], .045, 1) for q in (1, -1) for z, d in ((.52, .11), (.40, -.02), (.24, -.08))],
        jar=[('f', c((.34, .06), (.22, .42), (.36, .70), (.64, .70), (.78, .42), (.66, .06)), 0, 1), ('l', [(.30, .84), (.70, .84)], .10, 1), ('l', [(.5, .70), (.5, .84)], .20, 1), ('l', [(.26, .42), (.74, .42)], .04, 0)],
        snake=[('l', s((.96, .20), (.76, .34), (.58, .18), (.40, .34), (.26, .30), (.24, .56), (.34, .80)), .085, 1), ('f', c((.24, .78), (.36, .97), (.56, .88), (.42, .76)), 0, 1), ('d', (.40, .87), .025, 0)],
        feather=[('f', c((.42, .04), (.36, .60), (.44, .95), (.68, .90), (.60, .55), (.54, .04)), 0, 1), ('l', s((.48, .05), (.48, .6), (.60, .86)), .03, 0)],
        horns=[('l', s((.10, .92), (.16, .58), (.50, .44), (.84, .58), (.90, .92)), .09, 1), ('d', (.5, .72), .17, 1), ('l', [(.5, .44), (.5, .06)], .10, 1), ('l', [(.30, .06), (.70, .06)], .09, 1)],
        hand=[('f', c((.30, .10), (.26, .44), (.40, .56), (.64, .54), (.70, .30), (.62, .08)), 0, 1)] + [('l', [(.33 + .10 * i, .50), (.32 + .115 * i, .90 - .05 * abs(i - 1.5))], .08, 1) for i in range(4)] + [('l', [(.66, .30), (.86, .50)], .09, 1)],
        temple=[('f', [(.08, .06), (.20, .62), (.40, .62), (.40, .06)], 0, 1), ('f', [(.92, .06), (.80, .62), (.60, .62), (.60, .06)], 0, 1), ('l', [(.16, .68), (.84, .68)], .07, 1), ('o', (.5, .85), .09, 1), ('l', s((.40, .85), (.22, .92), (.04, .82)), .06, 1), ('l', s((.60, .85), (.78, .92), (.96, .82)), .06, 1)])


def _maya(rng):
    """One block: a rounded square with something in it, and bars and dots for a number at its side."""
    c = lambda *P: spline(P, 8, closed=True)
    out = [('f', c((.30, .06), (.94, .06), (.96, .50), (.94, .94), (.30, .94), (.27, .50)), 0, 1)]
    k = int(rng.integers(6))
    f = lambda x, y: (.62 + x * .30, .5 + y * .38)
    if k == 0:                                                # a face
        out += [('f', c(f(-.1, .55), f(.45, .55), f(.45, .15), f(-.1, .15)), 0, 0), ('d', f(.17, .35), .05, 1), ('l', [f(-.55, .5), f(-.75, -.1), f(-.45, -.15)], .035, 0), ('l', spline([f(-.55, -.45), f(-.1, -.35), f(.35, -.6)], 6), .06, 0), ('o', f(.72, -.2), .06, 0)]
    if k == 1:                                                # a sky band
        out += [('l', [f(-.8, .8), f(.8, -.8)], .06, 0), ('l', [f(-.8, -.8), f(.8, .8)], .06, 0), ('d', f(0, .62), .045, 0), ('d', f(0, -.62), .045, 0), ('d', f(.6, 0), .045, 0), ('d', f(-.6, 0), .045, 0)]
    if k == 2:                                                # a paw
        out += [('d', f(-.1, -.25), .13, 0)] + [('d', f(-.62 + .42 * i, .48 - .10 * abs(i - 1.5)), .055, 0) for i in range(4)]
    if k == 3:                                                # a shell
        out += [('l', [f(.75 * math.cos(t) * (1 - t / 9), .75 * math.sin(t) * (1 - t / 9)) for t in np.linspace(0, 7.4, 60)], .045, 0)]
    if k == 4:                                                # a house
        out += [('l', [f(-.7, -.7), f(-.7, 0), f(0, .7), f(.7, 0), f(.7, -.7)], .05, 0), ('l', [f(0, -.7), f(0, .1)], .13, 0)]
    if k == 5:                                                # a crossed eye
        out += [('o', f(0, .1), .16, 0), ('d', f(0, .1), .06, 0), ('l', [f(-.7, -.65), f(.7, -.65)], .05, 0), ('l', [f(-.5, -.85), f(.5, -.85)], .035, 0)]
    n = int(rng.integers(1, 14))
    for i in range(n // 5):
        out.append(('l', [(.17 - .10 * i, .08), (.17 - .10 * i, .92)], .065, 1))
    for i in range(n % 5):
        out.append(('d', (.17 - .10 * (n // 5), .5 + (i - (n % 5 - 1) / 2) * .24), .05, 1))
    return out


def _stamp(b, m, what, at, size):
    P = lambda q: np.asarray(at, float) + np.asarray(q, float) * size
    for kind, q, w, on in what:
        if kind == 'f':
            _poly(b, m, P(q), 255 if on else 0)
        elif kind == 'l':
            _line(b, m, P(q), w * size, on=on)
        elif kind == 'd':
            _dot(b, m, P(q), w * size, 255 if on else 0)
        else:
            _dot(b, m, P(q), w * size, 255 if on else 0, line=.07 * size)


def glyphs(b, xr, zr, kind='nile', size=None, into='cut', seed=3, frame=False):
    """Rows of small pictures: nile, maya. frame: in a rope-tied ring, as a king's name is."""
    rng = np.random.default_rng(seed)
    tall = zr[1] - zr[0]
    size = size or tall * .86
    gap = size * (.16 if kind == 'nile' else .10)
    rows, cols = max(1, int((tall + gap) / (size + gap))), max(1, int((xr[1] - xr[0] + gap) / (size + gap)))
    m, book, last = _new(b), _nile(), None
    x0, z0 = xr[0] + (xr[1] - xr[0] - cols * (size + gap) + gap) / 2, zr[0] + (tall - rows * (size + gap) + gap) / 2
    for j in range(rows):
        for i in range(cols):
            if kind == 'nile':
                k = last
                while k == last:
                    k = str(rng.choice(sorted(book)))
                last, what = k, book[k]
            else:
                what = _maya(rng)
            _stamp(b, m, what, (x0 + i * (size + gap), z0 + (rows - 1 - j) * (size + gap)), size)
    if frame:
        g = size * .16
        a, c, r = (xr[0] - g, zr[0] - g), (xr[1] + g, zr[1] + g), (tall + 2 * g) / 2
        t = np.linspace(0, math.pi, 24)
        P = [(c[0] + r * .6 * math.sin(q), (a[1] + c[1]) / 2 + r * math.cos(q)) for q in t] + [(a[0] - r * .6 * math.sin(q), (a[1] + c[1]) / 2 - r * math.cos(q)) for q in t]
        _line(b, m, P + P[:1], size * .09)
        _line(b, m, [(a[0] - r * .68, a[1]), (a[0] - r * .68, c[1])], size * .10)
    return lay(b, m, into)


def serpent(b, path, w, into='raised', field=None, eye=True, plumes=0):
    """A snake along a line of points, head at the last one: scales cut across it, a belly line, a forked tongue. plumes: feathers down its back."""
    P = spline(path, 40)
    n = len(P)
    t = np.linspace(0, 1, n)
    W = w * np.interp(t, [0, .25, .80, .93, 1], [.10, .75, 1, .72, .80])
    m, cuts = _new(b), _new(b)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    if plumes:
        for d in np.linspace(L[-1] * .12, L[-1] * .92, plumes):
            i = int(np.searchsorted(L, d))
            for k in (-.35, 0, .35):
                q = N[i] * math.cos(k - .5) - T[i] * math.sin(k + .7)
                a = P[i] + N[i] * W[i] * .42
                b.leaf(m, cuts, a, q, 1, W[i] * 1.0, W[i] * .32)
    b.stroke(P, W, m=m)
    h, f, s = P[-1], T[-1], N[-1]
    u = lambda x, y: h + f * x * w + s * y * w
    _poly(b, m, spline([u(-.30, .40), u(.18, .74), u(.72, .60), u(1.30, .26), u(1.42, 0), u(1.30, -.26), u(.72, -.60), u(.18, -.74), u(-.30, -.40)], 8, closed=True))
    for y in (1, -1):
        _line(b, m, spline([u(1.40, 0), u(1.72, .03 * y), u(1.90, .20 * y), u(2.06, .22 * y)], 6), w * .07)
        _dot(b, m, u(.62, .34 * y), w * .13, 0)
        _line(b, cuts, spline([u(.95, .36 * y), u(.60, .54 * y), u(.25, .56 * y)], 6), w * .045)
        _dot(b, cuts, u(1.20, .11 * y), w * .035)
    if eye:
        e = _new(b)
        for y in (1, -1):
            _dot(b, e, u(.62, .34 * y), w * .085)
        b.put('inlay', e.astype(np.float32) / 255)
    d, step = L[-1] * .05, w * .40                             # diamonds down its back
    while d < L[-1] * .955:
        i, j = int(np.searchsorted(L, d)), min(n - 1, int(np.searchsorted(L, d + step)))
        k = (i + j) // 2
        q = W[k] * .40
        if q > .02:
            for y in (1, -1):
                _line(b, cuts, [P[i], P[k] + N[k] * q * y, P[j]], max(w * .055, 1.4 / b.k))
                _line(b, cuts, [P[k] + N[k] * q * y, P[k] + N[k] * W[k] * .52 * y], max(w * .04, 1.2 / b.k))
        d += max(step * W[k] / w, w * .1)
    a = lay(b, m, into, field)
    b.put('cut', cuts.astype(np.float32) / 255 * (m > 100))
    return a


# ================================================================ travellers
def compass(b, c, r, into='inlay', cut='cut'):
    """A wind rose: eight points, each split light and dark, two rings and their ticks."""
    m, l = _new(b), _new(b)
    c = np.asarray(c, float)
    u = lambda a, q: c + q * r * np.array([math.sin(a), math.cos(a)])
    for k in (1, 3, 5, 7, 0, 2, 4, 6):
        a, long = k * math.pi / 4, (.92 if k % 2 == 0 else .60)
        _poly(b, m, [u(a, long), u(a + math.pi / 8, .20), u(a, 0)])
        _poly(b, m, [u(a, long), u(a - math.pi / 8, .20), u(a, 0)], 0)
        _line(b, l, [u(a, long), u(a - math.pi / 8, .20), u(a, 0)], r * .022)
    _dot(b, l, c, r * .74, line=r * .022)
    _dot(b, l, c, r * .68, line=r * .014)
    for k in range(32):
        a = 2 * math.pi * k / 32
        _line(b, l, [u(a, .68), u(a, .74 if k % 4 else .80)], r * .016)
    P = [u(0, .93), u(-.045, 1.06), u(0, 1.22), u(.045, 1.06)]
    _poly(b, m, P)
    a = m.astype(np.float32) / 255
    b.put(into, a)
    b.put(cut, l.astype(np.float32) / 255 * (1 - a))


def chart(b, xr, zr, seed=5, route=True, rose=None, scale=1.0):
    """An old map cut into the metal: coasts with their sea lines, hills, rhumb lines, a dotted road and a cross in gold where it ends."""
    rng = np.random.default_rng(seed)
    f = np.zeros((b.h, b.w), np.float32)
    n = nd.zoom(rng.standard_normal((9, int(9 * max(1, b.w / b.h)) + 1)), (b.h / 9, b.w / (int(9 * max(1, b.w / b.h)) + 1)), order=3)[:b.h, :b.w]
    f[:n.shape[0], :n.shape[1]] = n
    g = nd.gaussian_filter(rng.standard_normal((b.h, b.w)), .10 * scale * b.k)
    f = nd.gaussian_filter(f, .12 * scale * b.k) + g / max(g.std(), 1e-6) * .16
    land = f > np.percentile(f, 56)
    land = nd.binary_opening(land, iterations=max(1, int(.05 * b.k)))
    inside = b.fill(box(xr, zr)) > .5
    d = (cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform(land.astype(np.uint8), cv2.DIST_L2, 5)) / b.k
    d = nd.gaussian_filter(d, .012 * b.k)
    line = lambda at, w: np.clip((w / 2 - np.abs(d - at)) * b.k + .5, 0, 1)
    l = line(0, .045 * scale)
    for at, w, s in ((.09, .018, .75), (.17, .014, .55), (.27, .012, .40)):
        l = np.maximum(l, line(at * scale, max(w * scale, 1.2 / b.k)) * s)
    m = _new(b)
    c = np.array(rose if rose else (xr[0] + (xr[1] - xr[0]) * .80, zr[0] + (zr[1] - zr[0]) * .28), float)
    far = xr[1] - xr[0] + zr[1] - zr[0]
    for k in range(16):
        a = math.pi * k / 8
        _line(b, m, [c, c + far * np.array([math.sin(a), math.cos(a)])], max(.010 * scale, 1.1 / b.k))
    l = np.maximum(l, m.astype(np.float32) / 255 * (d > .02) * .45)
    deep = np.argwhere((d < -.16 * scale) & inside)
    h, put = _new(b), []
    for q in deep[rng.permutation(len(deep))][:4000]:          # hills
        p = np.array([q[1], q[0]]) / b.k + (b.x0, b.z0)
        if all(np.hypot(*(p - o)) > .40 * scale for o in put) and len(put) < 60:
            put.append(p)
            s = scale * rng.uniform(.10, .17)
            _line(b, h, [p + (-s, 0), p + (0, s * 1.15), p + (s, 0)], .028 * scale)
            _line(b, h, [p + (s * .2, s * .75), p + (s * .3, 0)], .018 * scale)
    b.put('cut', np.maximum(l, h.astype(np.float32) / 255) * inside)
    if route and len(put) > 3:
        a, z = min(put, key=lambda p: p[0]), max(put, key=lambda p: p[0])
        mid = (a + z) / 2 + np.array([-(z - a)[1], (z - a)[0]]) * .22
        P = spline([a, mid, z], 60)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        r = _new(b)
        for q in np.arange(0, L[-1] - .18 * scale, .17 * scale):
            s = [[np.interp(v, L, P[:, k]) for k in (0, 1)] for v in (q, q + .085 * scale)]
            _line(b, r, s, .045 * scale)
        for y in (1, -1):
            _line(b, r, [z + scale * np.array([-.13, -.13 * y]), z + scale * np.array([.13, .13 * y])], .06 * scale)
        b.put('inlay', r.astype(np.float32) / 255 * inside)
        b.cut *= 1 - .9 * nd.gaussian_filter(r.astype(np.float32) / 255, .02 * b.k)
    if rose is not False:
        r = .36 * min(zr[1] - zr[0], 2.2)
        hole = _new(b)
        _dot(b, hole, c, r * .84)
        b.cut *= 1 - hole.astype(np.float32) / 255
        b.inlay *= 1 - hole.astype(np.float32) / 255
        compass(b, c, r)


# ================================================================ the north
def weave(b, curves, w, into='raised', field=None, line=True):
    """Bands that pass over and under each other. curves: [(points, height at each point)]"""
    m, cuts = _new(b), _new(b)
    S = []

    def piece(im, P, N, a, c, on):                            # from a to c across the band. Square ends: a round one would bite into the same band's next piece
        _poly(b, im, np.vstack([P + N * a, (P + N * c)[::-1]]), on)
    for P, H in curves:
        P, H = np.asarray(P, float), np.asarray(H, float)
        T = np.gradient(P, axis=0)
        T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
        N = np.c_[-T[:, 1], T[:, 0]]
        for i in range(0, len(P) - 1, 3):
            j = min(len(P), i + 5)
            a = max(0, i - 4)
            S.append((H[i:j].mean(), P[i:j], N[i:j], P[a:j + 4], N[a:j + 4]))
    for _, P, N, Q, O in sorted(S, key=lambda q: q[0]):
        for y in (1, -1):                                     # the shadow it throws on what is under it
            piece(m, P, N, y * w * .44, y * w * .75, 0)
        piece(cuts, P, N, -w * .75, w * .75, 0)
        piece(m, Q, O, -w / 2, w / 2, 255)
        if line:
            piece(cuts, Q, O, -w * .08, w * .08, 255)
    a = lay(b, m, into, field)
    if line and into == 'raised':
        b.put('cut', cuts.astype(np.float32) / 255 * a)
    return a


def plait(b, xr, zr, strands=3, w=None, into='raised', turns=None):
    """A plait along a band."""
    L, A = xr[1] - xr[0], (zr[1] - zr[0]) / 2
    w = w or A * .36
    n = turns or max(1, round(L / (A * 4.6)))
    t = np.linspace(0, 1, 160 * n)
    C = []
    for k in range(strands):
        q = 2 * math.pi * (n * t + k / strands)
        C.append((np.c_[xr[0] + L * t, (zr[0] + zr[1]) / 2 + (A - w * .85) * np.sin(q)], np.sin(2 * q)))
    return weave(b, C, w, into, box(xr, zr) if into == 'raised' else None)


def knot(b, c, r, into='raised', nx=3, ny=4, w=None, field=True):
    """One endless band knotted in a square. nx, ny: how many times it crosses each way (no factor in common)."""
    c, w = np.asarray(c, float), w or r * .62 / max(nx, ny)
    tri = lambda q: np.arcsin(np.cos(q)) / (math.pi / 2)
    f = math.pi / (2 * nx)
    at = lambda q: np.c_[tri(nx * q), tri(ny * q + f)]
    turn = np.sort(np.r_[[k * math.pi / nx for k in range(2 * nx)], [((k * math.pi - f) / ny) % (2 * math.pi) for k in range(2 * ny)]])
    V, over = at(turn), []
    for i in range(len(V)):                                   # where it crosses itself: over and under by turns, row by row
        a, e = V[i], V[(i + 1) % len(V)] - V[i]
        for j in range(i + 1, len(V)):
            p, g = V[j], V[(j + 1) % len(V)] - V[j]
            d = e[0] * g[1] - e[1] * g[0]
            if abs(d) < 1e-9:
                continue
            u, v = ((p - a)[0] * g[1] - (p - a)[1] * g[0]) / d, ((p - a)[0] * e[1] - (p - a)[1] * e[0]) / d
            if 1e-6 < u < 1 - 1e-6 and 1e-6 < v < 1 - 1e-6:
                over.append((i, u, j, v, a + e * u, np.sign(e[0] * e[1])))
    rows = {z: k for k, z in enumerate(sorted({round(float(q[4][1]), 3) for q in over}))}
    span = lambda i: (turn[(i + 1) % len(turn)] - turn[i]) % (2 * math.pi)
    H = []
    for i, u, j, v, q, up in over:
        h = up * (1 if rows[round(float(q[1]), 3)] % 2 else -1)
        H += [((turn[i] + span(i) * u) % (2 * math.pi), h), ((turn[j] + span(j) * v) % (2 * math.pi), -h)]
    H = np.array(sorted(H))
    t = np.linspace(0, 2 * math.pi * 1.012, 1215)               # a little past where it began, so there is no join
    x, y = at(t).T
    round_ = lambda v: np.sin(v * math.pi / 2) * .8 + v * .2
    P = c + np.c_[round_(x), round_(y)] * (r - w * .7)
    h = np.interp(t % (2 * math.pi), np.r_[H[-1, 0] - 2 * math.pi, H[:, 0], H[0, 0] + 2 * math.pi], np.r_[H[-1, 1], H[:, 1], H[0, 1]])
    return weave(b, [(P, h)], w, into, box((c[0] - r - w * .1, c[0] + r + w * .1), (c[1] - r - w * .1, c[1] + r + w * .1)) if field and into == 'raised' else None)


RUNES = dict(F='0,0 0,1|0,.55 .45,.80|0,.80 .45,1.05', U='0,0 0,1 .5,.7 .5,0', TH='0,0 0,1|0,.75 .4,.52 0,.30', A='0,0 0,1 .45,.72|0,.72 .45,.45', R='0,0 0,1 .45,.75 0,.5 .5,0', K='.4,.85 0,.5 .4,.15', G='0,0 .55,1|0,1 .55,0', W='0,0 0,1 .4,.75 0,.5',
             H='0,0 0,1|.5,0 .5,1|0,.65 .5,.35', N='.25,0 .25,1|0,.65 .5,.35', I='0,0 0,1', J='.35,.95 0,.7 .35,.45|.15,.55 .5,.30 .15,.05', P='.5,1 .3,.8 0,1 0,0 .3,.2 .5,0', Z='.25,0 .25,1|0,1 .25,.65 .5,1', S='.4,1 0,.7 .4,.35 0,0', T='.25,0 .25,1|0,.72 .25,1 .5,.72',
             B='0,0 0,1 .4,.75 0,.5 .4,.25 0,0', E='0,0 0,1 .27,.7 .55,1 .55,0', M='0,0 0,1 .55,.5|.55,0 .55,1 0,.5', L='0,0 0,1 .4,.7', NG='.25,1 .5,.5 .25,0 0,.5 .25,1', D='0,0 0,1 .55,0 .55,1 0,0', O='0,0 .45,.55 .22,1 0,.55 .45,0')
RUNES.update(C=RUNES['K'], Q=RUNES['K'], V=RUNES['F'], Y=RUNES['J'], X=RUNES['K'])


def runes(b, text, at, tall=.6, into='cut', w=.11, middle=True):
    """The old northern letters, spelling `text`. Returns how long it came out."""
    out, x, i, t = [], 0.0, 0, text.upper()
    while i < len(t):
        k = t[i:i + 2] if t[i:i + 2] in RUNES else t[i]
        i += len(k)
        if k not in RUNES:
            if k == ' ':
                out += [(x + .12, [(0, .32)]), (x + .12, [(0, .68)])]
                x += .42
            continue
        L = [[tuple(float(v) for v in p.split(',')) for p in s.split(' ')] for s in RUNES[k].split('|')]
        out += [(x, l) for l in L]
        x += max(p[0] for l in L for p in l) + .30
    m, o = _new(b), np.asarray(at, float) - ((x - .30) * tall / 2 if middle else 0, tall / 2)
    for x0, l in out:
        P = o + (np.array(l) + (x0, 0)) * tall
        if len(l) == 1:
            _dot(b, m, P[0], tall * w * .7)
        for p, q in zip(P, P[1:]):
            _line(b, m, [p, q], tall * w)
    lay(b, m, into)
    return (x - .30) * tall


# ================================================================ the east
def waves(b, outline, size=.8, into='cut', w=.05):
    """Blue-sea waves: rings laid like roof tiles, each over the row behind."""
    d = np.clip(b.inside(outline) * b.k, 0, 1)
    ys, xs = np.nonzero(d > 0)
    if not len(ys):
        return
    x0, x1, z0, z1 = b.x0 + xs.min() / b.k, b.x0 + xs.max() / b.k, b.z0 + ys.min() / b.k, b.z0 + ys.max() / b.k
    m, j = _new(b), int((z1 - z0) / (size * .5)) + 1
    while j >= -2:                                            # from the top row down, so each covers what is behind it
        for i in range(-1, int((x1 - x0) / (size * 2)) + 2):
            c = (x0 + i * size * 2 + (size if j % 2 else 0), z0 + j * size * .5)
            _dot(b, m, c, size, 0)
            for q in (.97, .70, .43, .16):
                _dot(b, m, c, size * q, line=w * size / .8)
        j -= 1
    b.put(into, m.astype(np.float32) / 255 * d)


def clouds(b, xr, zr, n=5, into='raised', seed=2, field=True):
    """Curled clouds with their tails blown one way."""
    rng = np.random.default_rng(seed)
    m, cuts = _new(b), _new(b)
    tall = zr[1] - zr[0]
    for i in range(n):
        r = tall * rng.uniform(.20, .27)
        c = np.array([xr[0] + (xr[1] - xr[0]) * (i + .42) / n, zr[0] + tall * (.36 if i % 2 else .62)])
        _line(b, m, spline([c + (r * .4, -r * .72), c + (r * 1.6, -r * .95), c + (r * 2.7, -r * .45), c + (r * 3.5, -r * .75)], 12), r * .55, r * .05)
        for o, q in (((-.75, -.25), .62), ((.72, -.20), .66), ((0, .28), .88)):
            p = c + np.array(o) * r
            _dot(b, m, p, r * q * 1.12, 0)
            _dot(b, cuts, p, r * q * 1.12, 0)
            _dot(b, m, p, r * q)
            t = np.linspace(0, 1, 60)
            a = -.6 + 2 * math.pi * 1.35 * t
            _line(b, cuts, p + (np.c_[np.cos(a), np.sin(a)] * (r * q * (.78 - .64 * t))[:, None]), r * .10)
    a = lay(b, m, into, box(xr, zr) if field and into == 'raised' else None)
    b.put('cut', cuts.astype(np.float32) / 255 * a)


# ================================================================ graves
def skull(b, c, r, into='raised', bones=True):
    """A skull, and two crossed bones behind it."""
    c, m, l = np.asarray(c, float), _new(b), _new(b)
    u = lambda x, y: c + r * np.array([x, y])
    if bones:
        for s in (1, -1):
            p, q = u(-1.15 * s, -.95), u(1.15 * s, .62)
            _line(b, m, [p, q], r * .20)
            for e, d in ((p, -1), (q, 1)):
                w = (q - p) / np.linalg.norm(q - p)
                n = np.array([-w[1], w[0]])
                for y in (1, -1):
                    _dot(b, m, e + w * d * r * .06 + n * y * r * .12, r * .15)
    head = spline([u(0, .98), u(-.62, .78), u(-.80, .22), u(-.62, -.22), u(-.40, -.36), u(-.36, -.78), u(0, -.88), u(.36, -.78), u(.40, -.36), u(.62, -.22), u(.80, .22), u(.62, .78)], 8, closed=True)
    big = _new(b)
    _poly(b, big, c + (head - c) * 1.09)
    m = np.minimum(m, 255 - big)
    _poly(b, m, head)
    for s in (1, -1):
        _poly(b, m, spline([u(s * .16, .14), u(s * .38, .30), u(s * .62, .16), u(s * .54, -.12), u(s * .26, -.14)], 8, closed=True), 0)
        _line(b, l, spline([u(s * .16, .38), u(s * .42, .50), u(s * .68, .36)], 6), r * .05)
        _line(b, l, spline([u(s * .66, -.06), u(s * .50, -.30), u(s * .34, -.36)], 6), r * .05)
    _poly(b, m, spline([u(0, .02), u(-.13, -.26), u(0, -.20), u(.13, -.26)], 5, closed=True), 0)
    for i in range(-3, 4):
        _line(b, l, [u(i * .092, -.42), u(i * .085, -.70)], r * .035)
    _line(b, l, [u(-.33, -.56), u(.33, -.56)], r * .035)
    for a in ((.10, .92, .02, .66), (.02, .66, .16, .52)):
        _line(b, l, [u(a[0], a[1]), u(a[2], a[3])], r * .025)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def web(b, c, r, into='cut', spokes=11, w=.022, seed=4, spider=True):
    """A cobweb."""
    rng, m, c = np.random.default_rng(seed), _new(b), np.asarray(c, float)
    A = np.sort(np.arange(spokes) * 2 * math.pi / spokes + rng.uniform(-.13, .13, spokes))
    R = r * rng.uniform(.85, 1.0, spokes)
    e = lambda k, q: c + q * R[k % spokes] * np.array([math.cos(A[k % spokes]), math.sin(A[k % spokes])])
    for k in range(spokes):
        _line(b, m, [c, e(k, 1)], w)
        for q in np.linspace(.12, .93, 8) + rng.uniform(-.02, .02, 8):
            p, s = e(k, q), e(k + 1, q)
            _line(b, m, spline([p, (p + s) / 2 * .90 + c * .10, s], 8), w * .8)
    if spider:
        p = e(2, .55)
        _dot(b, m, p, r * .075), _dot(b, m, p + (r * .07, r * .05), r * .045)
        for s in (1, -1):
            for i in range(4):
                a = .5 + .45 * i
                q = p + r * .13 * np.array([math.cos(a * s + .6), math.sin(a * s + .6)])
                _line(b, m, [p, q, q + r * .08 * np.array([math.cos(a * s * 1.3), -.9])], w * .8)
    lay(b, m, into)


def arches(b, xr, z, tall, into='raised', n=None):
    """Church windows: pointed arches in a row, each with two lights and a ring over them."""
    n = n or max(1, int(round((xr[1] - xr[0]) / (tall * .62))))
    s, m = (xr[1] - xr[0]) / n, _new(b)
    w = s * .10

    def arch(x0, x1, foot, spring):
        r = x1 - x0
        t = np.linspace(0, math.pi / 3, 14)
        return [(x0, foot)] + [(x1 - r * math.cos(a), spring + r * math.sin(a)) for a in t] + [(x0 + r * math.cos(a), spring + r * math.sin(a)) for a in t[::-1]] + [(x1, foot)]
    for i in range(n):
        x0 = xr[0] + i * s
        top = tall - s * .87
        _line(b, m, arch(x0 + w / 2, x0 + s - w / 2, z, z + top), w)
        for k in (0, 1):
            _line(b, m, arch(x0 + w * .9 + k * (s / 2 - w * .5), x0 + s / 2 + k * (s / 2 - w * .9) + w * .0, z, z + top - s * .10), w * .55)
        c = (x0 + s / 2, z + top + s * .40)
        _dot(b, m, c, s * .165, line=w * .55)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            _dot(b, m, (c[0] + s * .075 * math.cos(a), c[1] + s * .075 * math.sin(a)), s * .055, line=w * .3)
    return lay(b, m, into, box(xr, (z, z + tall + w * .2)) if into == 'raised' else None, mat=False)


# ================================================================ soldiers and machines
def stencil(b, text, at, cap=.6, into='inlay', turn=0.0):
    """Letters sprayed through a plate: each has its bridges."""
    keep = getattr(b, into).copy()
    setattr(b, into, np.zeros_like(keep))
    n = b.words(text, at, cap, into, turn, track=.09, kind='plain')
    a = getattr(b, into)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k + np.array([b.z0 - at[1], b.x0 - at[0]])[:, None, None]
    u = x * c + y * s
    f = np.clip((np.abs(u[..., None] - np.arange(-n / 2, n / 2 + .01, cap * .36)[None, None]).min(-1) - cap * .035) * b.k, 0, 1) if n < 9 else 1
    lab, k = nd.label(a > .4)
    out = np.zeros_like(a)
    for i in range(1, k + 1):                                 # a bridge up the middle of each letter
        q = lab == i
        mid = (u[q].min() + u[q].max()) / 2
        out = np.maximum(out, a * nd.binary_dilation(q, iterations=2) * np.clip((np.abs(u - mid) - cap * .045) * b.k + .5, 0, 1))
    setattr(b, into, np.maximum(keep, out if k else a * f))
    return n


def hazard(b, outline, step=.5, into='inlay', turn=45):
    """Slanting stripes."""
    d = np.clip(b.inside(outline) * b.k, 0, 1)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    u = x * math.cos(math.radians(turn)) + y * math.sin(math.radians(turn))
    e = np.abs((u / step) % 1 - .5) - .25
    b.put(into, (np.clip(-e * step * b.k + .5, 0, 1) * d).astype(np.float32))


def circuit(b, outline, step=.16, into='cut', seed=6, w=.03, fill=.7):
    """Traces that run straight or at 45 degrees and end in pads, never crossing."""
    rng = np.random.default_rng(seed)
    d = b.inside(outline)
    nx, ny = int((b.x1 - b.x0) / step), int((b.z1 - b.z0) / step)
    ok = np.array([[d[min(b.h - 1, int((j + .5) * step * b.k)), min(b.w - 1, int((i + .5) * step * b.k))] > step * .6 for i in range(nx)] for j in range(ny)])
    m, want = _new(b), ok.sum() * fill
    D = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    at = lambda q: (b.x0 + (q[0] + .5) * step, b.z0 + (q[1] + .5) * step)
    used, tries = 0, 0
    while used < want and tries < 4000:
        tries += 1
        q = [int(rng.integers(nx)), int(rng.integers(ny))]
        if not ok[q[1], q[0]]:
            continue
        k, P = int(rng.integers(4)) * 2, [tuple(q)]
        ok[q[1], q[0]] = False
        for _ in range(int(rng.integers(4, 26))):
            if rng.random() < .16:
                k = (k + int(rng.choice((-1, 1)))) % 8
            for z in (0, 1, -1):
                n = (P[-1][0] + D[(k + z) % 8][0], P[-1][1] + D[(k + z) % 8][1])
                diag = D[(k + z) % 8][0] and D[(k + z) % 8][1]
                if 0 <= n[0] < nx and 0 <= n[1] < ny and ok[n[1], n[0]] and not (diag and not ok[P[-1][1], n[0]] and not ok[n[1], P[-1][0]]):
                    k = (k + z) % 8
                    P.append(n)
                    ok[n[1], n[0]] = False
                    break
            else:
                break
        used += len(P)
        if len(P) > 2:
            for a, c in zip(P, P[1:]):
                _line(b, m, [at(a), at(c)], w)
            for e in (P[0], P[-1]):
                _dot(b, m, at(e), step * .34), _dot(b, m, at(e), step * .14, 0)
    lay(b, m, into)


def plate(b, xr, zr, lines, cap=.22):
    """A maker's plate: a sunk panel with a rim, a rivet at each corner, and lines of plain letters that stand up."""
    lay(b, _new(b), 'raised', box(xr, zr), rim=.06, mat=False)
    n = len(lines)
    for i, t in enumerate(lines):
        z = zr[1] - (zr[1] - zr[0]) * (i + .75) / (n + .5)
        k = b.raised.copy()
        long = b.words(t, ((xr[0] + xr[1]) / 2, z), cap, 'raised', kind='plain')
        room = xr[1] - xr[0] - .5
        if long > room:
            b.raised = k
            b.words(t, ((xr[0] + xr[1]) / 2, z), cap * room / long, 'raised', kind='plain')
    m = _new(b)
    for x in (xr[0] + .17, xr[1] - .17):
        for z in (zr[0] + .17, zr[1] - .17):
            _dot(b, m, (x, z), .07)
    b.put('raised', m.astype(np.float32) / 255)
    b.ground *= 1 - b.raised


# ================================================================ the plaques
W, H = 6.4, 4.0
ALL = box((-W / 2 + .3, W / 2 - .3), (-H / 2 + .3, H / 2 - .3))


def _plaques():
    e = (-W / 2 + .35, W / 2 - .35)

    def temple(b):
        frets(b, e, -1.65, .85), frets(b, e, .80, .85), glyphs(b, (e[0], e[1]), (-.62, .62), 'maya', 1.05, 'cut')

    def nile(b):
        key(b, e, 1.15, .5), key(b, e, -1.65, .5), glyphs(b, (-2.2, 2.2), (-.62, .62), 'nile', .88, 'inlay', frame=True)

    def north(b):
        plait(b, e, (.45, 1.65)), runes(b, 'the wolf waits', (0, -.05), .52), plait(b, e, (-1.65, -.55), 3)

    def grave(b):
        skull(b, (0, .1), 1.15), web(b, (-2.3, 1.2), 1.0, spider=False), web(b, (2.2, -.9), 1.1)

    def marines(b):
        stencil(b, 'M41  07', (0, .85), .72), hazard(b, box(e, (-1.65, -1.05))), plate(b, (-2.6, 2.6), (-.85, .15), ['WEAPON RIFLE CAL 10 MM', 'SERIAL 0417  LOT 9'])
    return dict(
        temple=(temple, 'sandstone', dict(proud='own')), sun_stone=(lambda b: sun(b, (0, 0), 1.75), 'gold', dict(proud='own')), nile=(nile, 'bronze', dict(proud='own')), serpent=(lambda b: serpent(b, [(-2.6, -1.2), (-1.7, .9), (-.6, .7), (.0, -.8), (1.0, -.9), (1.35, .0), (1.6, .45)], .62, field=ALL, plumes=12), 'green_bronze', dict(proud='own')),
        map=(lambda b: chart(b, (-W / 2 + .2, W / 2 - .2), (-H / 2 + .2, H / 2 - .2)), 'old_brass', dict(gold=(.62, .06, .02), paint=True)), compass=(lambda b: compass(b, (0, -.12), 1.5), 'walnut', {}), north=(north, 'old_silver', {}), knot=(lambda b: (knot(b, (-1.5, 0), 1.35), knot(b, (1.5, 0), 1.35, nx=2, ny=3)), 'black_iron', {}),
        waves=(lambda b: waves(b, ALL, .85), 'jade', {}), clouds=(lambda b: clouds(b, e, (-1.6, 1.6), 4), 'red_lacquer', dict(proud=(.85, .55, .16))), grave=(grave, 'black_iron', {}), church=(lambda b: arches(b, e, -1.6, 3.1, n=5), 'old_silver', {}),
        marines=(marines, 'olive_paint', dict(gold=(.62, .60, .52), paint=True)), circuit=(lambda b: circuit(b, ALL), 'parkerised', {}), hazard=(lambda b: (hazard(b, box(e, (.9, 1.65)), .7), stencil(b, 'DANGER', (0, 0), .84), hazard(b, box(e, (-1.65, -.9)), .7)), 'black_paint', dict(gold=(.75, .42, .01), paint=True)), scroll=(lambda b: b.scrolls(ALL, size=(.22, .9)), 'blued', {}))


def main(out, across=4):
    import json
    import os
    from PIL import Image
    from .solids import Vol, save
    os.makedirs(out, exist_ok=True)
    v = Vol((-W / 2 - .1, W / 2 + .1), (-.35, .35), (-H / 2 - .1, H / 2 + .1), .03)
    v.add(v.box((-W / 2, W / 2), (-.25, .25), (-H / 2, H / 2), .10))
    a, f, c = v.mesh()
    parts, look, P = {}, [], _plaques()
    cell = (W + .7, H + 1.0)
    looks = []
    for i, (n, (draw, metal, more)) in enumerate(P.items()):
        b = Board((-W / 2, W / 2), (-H / 2, H / 2), 160)
        draw(b)
        b.save(os.path.join(out, n))
        looks.append(b.look())
        o = ((i % across) * cell[0], 0, -(i // across) * cell[1])
        parts[n] = ((a + np.array(o, np.float32)), f, c)
        look.append('MT[%r] = LIB[%r](); m_ = M.all[-1]; engraved(m_, %r, %r, **%r)' % (n, metal, n, (o[0] - W / 2, o[0] + W / 2, o[2] - H / 2, o[2] + H / 2), dict(dict(stand=.03), **more)))
    save(os.path.join(out, 'parts.npz'), parts)
    down = -(-len(P) // across)
    json.dump(dict(parts={n: [P[n][1], 1000] for n in P}, sky='gun'), open(os.path.join(out, 'weapon.json'), 'w'))
    json.dump([list(P), across], open(os.path.join(out, 'names.json'), 'w'))
    mid = ((across - 1) * cell[0] / 2, 0, -(down - 1) * cell[1] / 2 - .2)
    open(os.path.join(out, 'look.py'), 'w').write('\n'.join(look) + '\nCAM = dict(sheet=((0, -1, 0), %r, %r, 0, %r))\nSTAGE = dict(fstop=22, wall=14)\n' % (mid, down * cell[1] * 1.03 / .514, down * cell[1] / (across * cell[0])))
    h, w = looks[0].shape[:2]
    s = Image.new('RGB', (w * across, h * down))
    for i, q in enumerate(looks):
        s.paste(Image.fromarray(q), (i % across * w, i // across * h))
    s.thumbnail((2000, 2000))
    s.save(os.path.join(out, 'drawn.png'))


if __name__ == '__main__':
    import sys
    main(sys.argv[1])
