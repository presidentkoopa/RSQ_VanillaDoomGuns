"""What the Golden Souls paints on its toys: souls, stars, hearts, notes, frames, bunting, bulbs. Fat shapes, round corners. Drawn new; docs/mods/souls/KIT.md says where each came from."""
import math

import cv2
import numpy as np
from scipy import ndimage as nd

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.carving import lay as _lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
W = (-1.75, 1.75)


def lay(b, m, into='raised', field=None, **k):
    """kit/carving's, but what is outside the field is left alone (it comes out half sunk there)."""
    g = b.ground.copy()
    a = _lay(b, m, into, field, **k)
    if field is not None:
        b.ground = np.where(b.fill(field) > .5, b.ground, g)
    return a


def _in(c, r, turn=0.0):
    c = np.asarray(c, float)
    a, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda x, y: c + r * np.array([x * a - y * s, x * s + y * a])


def _fine(b, l, a):
    b.put('cut', l.astype(np.float32) / 255 * a)


def _fat(m, k, r):
    """Rounds every corner of a drawing off by r cm, in and out: nothing here is sharp enough to hurt anybody."""
    e = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(q * k) + 1,) * 2)
    m = cv2.morphologyEx((m > 127).astype(np.uint8) * 255, cv2.MORPH_OPEN, e(r))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, e(r))
    return cv2.GaussianBlur(m, (0, 0), 1.0)


def points(c, r, n=5, deep=.50, turn=0.0):
    """A star's outline."""
    return [(c[0] + r * q * math.sin(a), c[1] + r * q * math.cos(a)) for i in range(2 * n) for q, a in [((1, deep)[i % 2], math.pi * i / n + math.radians(turn))]]


def star(b, c, r, into='raised', turn=0.0, line=True):
    """A fat star with a smaller one cut in it."""
    m, l = _new(b), _new(b)
    _poly(b, m, points(c, r, deep=.54, turn=turn))
    m = _fat(m, b.k, r * .09)
    if line:
        q = _new(b)
        P = points(c, r * .66, deep=.54, turn=turn)
        _line(b, q, P + P[:1], r * .050)
        l = np.maximum(l, q)
        for k in range(5):
            a = math.radians(turn) + 2 * math.pi * k / 5
            _line(b, l, [(c[0] + r * .07 * math.sin(a), c[1] + r * .07 * math.cos(a)), (c[0] + r * .46 * math.sin(a), c[1] + r * .46 * math.cos(a))], r * .035, r * .012)
    a = lay(b, m, into)
    if line:
        _fine(b, l, a)


def soul(b, c, r, into='raised'):
    """A golden soul: a skull made out of something warm that will not keep still. Its edge is all licks and bulges, its grin is short of teeth."""
    m, l, u = _new(b), _new(b), _in(c, r)
    A = [(95, .98), (112, .74), (128, .97), (146, .75), (163, .92), (182, .74), (201, .95), (219, .74), (238, .94), (257, .76), (273, .92), (291, .76), (310, .97), (329, .75), (347, .93), (5, .74), (24, .97), (44, .76), (62, 1.0), (79, .76)]
    _poly(b, m, C(*[u(q * math.cos(math.radians(a)), q * math.sin(math.radians(a))) for a, q in A]))
    for x, y, q in ((-.90, .70, .07), (.95, .58, .055), (.80, -.86, .06)):                        # bits of it that got away
        _dot(b, m, u(x, y), r * q)
    for s in (1, -1):
        _poly(b, m, C(u(s * .11, .10), u(s * .16, .34), u(s * .36, .44), u(s * .52, .28), u(s * .48, .04), u(s * .28, -.04)), 0)
        _dot(b, m, u(s * .29, .19), r * .055)                                                     # it is looking at you out of them
        _line(b, l, S(u(s * .60, -.02), u(s * .50, -.16), u(s * .34, -.17)), r * .045, r * .02)
        _line(b, l, S(u(s * .12, .50), u(s * .34, .60), u(s * .56, .46)), r * .050, r * .02)
    _poly(b, m, C(u(0, .02), u(-.08, -.12), u(0, -.09), u(.08, -.12)), 0)
    g = _new(b)
    _poly(b, g, [*S(u(-.44, -.24), u(0, -.32), u(.44, -.24)), *S(u(.40, -.44), u(0, -.60), u(-.40, -.44))])
    m = np.minimum(m, 255 - g)
    for x, w in ((-.27, .10), (-.13, .115), (.04, .115), (.30, .10)):                             # a gap where one went
        _poly(b, m, box(sorted((u(x - w / 2, 0)[0], u(x + w / 2, 0)[0])), sorted((u(0, -.47)[1], u(0, -.22)[1]))))
    m = _fat(m, b.k, r * .018)
    _fine(b, l, lay(b, m, into))


def heart_outline(c, r):
    t = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    return np.c_[c[0] + r * .062 * 16 * np.sin(t) ** 3, c[1] + r * .066 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) + r * .12]


def heart(b, c, r, into='raised'):
    """A valentine off a fairground box: a rim, a smaller heart cut in it, and a shine drawn on the way a sign painter does it."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, heart_outline(c, r))
    for q, k, wide in ((np.asarray(c), .82, .050), (np.asarray(c) + (0, r * .03), .46, .085)):        # drawn as two hearts one in the other: a line round one piles up in its notch
        o, i = _new(b), _new(b)
        _poly(b, o, heart_outline(q, r * k))
        o = _fat(o, b.k, r * .05)
        i = np.clip((cv2.distanceTransform((o > 127).astype(np.uint8), cv2.DIST_L2, 5) / b.k - r * wide) * b.k * 255 + 127, 0, 255).astype(np.uint8)
        l = np.maximum(l, np.minimum(o, 255 - i))
    _line(b, l, S(u(-.58, .22), u(-.55, .40), u(-.41, .53)), r * .07, r * .03)
    _dot(b, l, u(-.57, .08), r * .038)
    _fine(b, l, lay(b, m, into))


def note(b, c, r, kind='eighth', into='raised', turn=0.0):
    """One fat note, or two under a beam."""
    m, u = _new(b), _in(c, r, turn)
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    head = lambda x, y: [u(x + .30 * math.cos(q) * math.cos(.45) - .20 * math.sin(q) * math.sin(.45), y + .30 * math.cos(q) * math.sin(.45) + .20 * math.sin(q) * math.cos(.45)) for q in t]
    if kind == 'eighth':
        _poly(b, m, head(-.22, -.68)), _line(b, m, [u(.02, -.62), u(.02, .92)], r * .11)
        _poly(b, m, [*S(u(-.03, .96), u(.16, .56), u(.50, .34), u(.56, -.08)), *S(u(.50, -.16), u(.40, .14), u(.10, .36), u(-.03, .42))])
    else:
        for x in (-.62, .42):
            _poly(b, m, head(x, -.62 + (.12 if x > 0 else 0))), _line(b, m, [u(x + .24, -.55), u(x + .24, .70 + (.12 if x > 0 else 0))], r * .10)
        for y in (0, -.30):
            _poly(b, m, [u(-.43, .74 + y), u(.71, .87 + y), u(.71, .67 + y), u(-.43, .54 + y)])
    lay(b, _fat(m, b.k, r * .02), into)


def stave(b, xr, z, tall, tune=(1, 3, 2, 5, 4, 6), into='raised'):
    """Five lines and a tune on them."""
    m = _new(b)
    for k in range(5):
        x = np.linspace(xr[0], xr[1], 60)
        _line(b, m, np.c_[x, z + tall * (.16 + .17 * k) + .05 * tall * np.sin(x * 1.9)], tall * .030)
    b.put('cut', m.astype(np.float32) / 255)
    n = len(tune)
    for i, q in enumerate(tune):
        x = xr[0] + (xr[1] - xr[0]) * (i + .55) / n
        note(b, (x, z + tall * (.22 + .085 * q) + .05 * tall * math.sin(x * 1.9)), tall * .21, 'eighth' if i % 3 else 'pair', into)
    b.cut = b.cut * (1 - nd.binary_dilation(getattr(b, into) > .5, iterations=int(tall * .012 * b.k)))


def frame(b, xr, zr, w=.52, into='raised'):
    """The frame every world hangs in, as a toy of one: two fat steps, bulbs of gold along it, a star on each corner."""
    m, l = _new(b), _new(b)
    box = lambda d: [(xr[0] + d, zr[0] + d), (xr[1] - d, zr[0] + d), (xr[1] - d, zr[1] - d), (xr[0] + d, zr[1] - d)]
    out, hole, stars = _new(b), _new(b), _new(b)
    _poly(b, out, box(w * .16))
    _poly(b, hole, box(w))
    out, hole = _fat(out, b.k, w * .30), _fat(hole, b.k, w * .10)
    for x in xr:
        for z in zr:
            q = (x + (w * .60 if x == xr[0] else -w * .60), z + (w * .60 if z == zr[0] else -w * .60))
            t = _new(b)
            _poly(b, t, points(q, w * .60, deep=.56))
            stars = np.maximum(stars, _fat(t, b.k, w * .05))
    m = np.maximum(np.minimum(out, 255 - hole), stars)
    near = cv2.dilate(stars, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(w * .07 * b.k) + 1,) * 2))
    for d in (.34, .84):                                                                          # the steps
        P = box(w * d)
        _line(b, l, P + P[:1], w * .055)
    for a, c, on in ((xr[0], xr[1], lambda t, s: (t, zr[s] + (w * .59, -w * .59)[s])), (zr[0], zr[1], lambda t, s: (xr[s] + (w * .59, -w * .59)[s], t))):
        n = max(3, round((c - a - 2.6 * w) / (w * .46)))
        for t in np.linspace(a + 1.42 * w, c - 1.42 * w, n):
            for s in (0, 1):
                _dot(b, l, on(t, s), w * .15, line=w * .05)
    l = np.where(near > 127, 0, l).astype(np.uint8)
    l = np.maximum(l, np.where(stars > 127, 0, near))
    _fine(b, l, lay(b, m, into))


def bunting(b, xr, z, tall, into='raised', n=None, sag=.18):
    """Flags on a string, every other one with something on it."""
    n = n or max(2, round((xr[1] - xr[0]) / (tall * .62)))
    m, l = _new(b), _new(b)
    y = lambda x: z + tall - sag * tall * (1 - ((x - (xr[0] + xr[1]) / 2) / ((xr[1] - xr[0]) / 2)) ** 2)
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        a, c = xr[0] + (k + .08) * s, xr[0] + (k + .92) * s
        q, f = _new(b), (a + c) / 2
        _poly(b, q, [(a, y(a) - .02 * tall), (c, y(c) - .02 * tall), (f, y(f) - tall * .74)])
        q = _fat(q, b.k, tall * .02)
        m = np.maximum(m, q)
        if k % 2 == 0:
            P = points((f, y(f) - tall * .25), tall * .15, deep=.54)
            _line(b, l, P + P[:1], tall * .035)
        else:
            for w in (.16, .32, .48):
                _line(b, l, [(f - s * .42 * (1 - w / .74), y(f) - tall * w), (f + s * .42 * (1 - w / .74), y(f) - tall * w)], tall * .035)
    x = np.linspace(xr[0], xr[1], 60)
    _line(b, m, np.c_[x, [y(q) for q in x]], tall * .075)
    _fine(b, l, lay(b, m, into))


def marquee(b, text, xr, zr, cap=None, into='inlay'):
    """A word in lights: a round-ended box, bulbs all round it, bulbs along every letter."""
    c, h = (sum(xr) / 2, sum(zr) / 2), zr[1] - zr[0]
    r = min(h, xr[1] - xr[0]) * .16
    q = lambda e: [(x + r * math.cos(t), z + r * math.sin(t)) for a, (x, z) in enumerate(((xr[1] - e - r, zr[1] - e - r), (xr[0] + e + r, zr[1] - e - r), (xr[0] + e + r, zr[0] + e + r), (xr[1] - e - r, zr[0] + e + r))) for t in np.linspace(a * math.pi / 2, (a + 1) * math.pi / 2, 9)]
    b.panel(q(.01), h * .20, .02)
    P = np.array(q(h * .115) + q(h * .115)[:1])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    m, n = _new(b), int(L[-1] / (h * .165))
    for k in range(n):
        d = L[-1] * k / n
        _dot(b, m, (np.interp(d, L, P[:, 0]), np.interp(d, L, P[:, 1])), h * .055)
    bulbs = m.astype(np.float32) / 255
    b.raised = np.maximum(b.raised - nd.binary_dilation(bulbs > .5, iterations=2) * 1.0, 0)
    b.put(into, bulbs)
    cap = cap or min(h * .42, (xr[1] - xr[0] - h * .62) / (1.12 * len(text)))
    t = b.inlay.copy()
    b.inlay[:] = 0
    b.words(text, c, cap, 'inlay', kind='plain', track=.10 * cap)
    w = b.inlay.copy()
    b.inlay = np.maximum(t, w)
    b.put('raised', nd.binary_dilation(w > .4, iterations=int(cap * .07 * b.k)).astype(np.float32) * (1 - w))
    b.ground = b.ground * (1 - b.raised) * (1 - b.inlay)


def number(b, c, r, what='7', into='raised'):
    """The gold disc on a door, with what it costs to go in."""
    m, l = _new(b), _new(b)
    _dot(b, m, c, r)
    _dot(b, m, c, r * .86, 0), _dot(b, m, c, r * .80)
    a = lay(b, m, into)
    for k in range(24):
        t = 2 * math.pi * k / 24
        _line(b, l, [(c[0] + r * .87 * math.cos(t), c[1] + r * .87 * math.sin(t)), (c[0] + r * .98 * math.cos(t), c[1] + r * .98 * math.sin(t))], r * .035)
    for s in (1, -1):
        _poly(b, l, points((c[0], c[1] + s * r * .57), r * .13, deep=.54))
    _fine(b, l, a)
    t = b.cut.copy()
    b.cut[:] = 0
    b.words(what, c, r * .74, 'cut', kind='plain')
    w = b.cut.copy()
    fat = nd.binary_dilation(w > .5, iterations=int(r * .055 * b.k)).astype(np.float32)
    b.cut = np.maximum(t, nd.gaussian_filter(np.clip(fat - w, 0, 1), .8))


def arrow(b, c, r, into='raised', turn=0.0):
    """THIS WAY, in case you were enjoying yourself: a fat arrow with a lit one inside it."""
    u, m, l = _in(c, r, turn), _new(b), _new(b)
    f = lambda k: [u(-.95 + .10 * k, .30 - .10 * k), u(.10 - .02 * k, .30 - .10 * k), u(.10 - .02 * k, .68 - .22 * k), u(.98 - .20 * k, 0), u(.10 - .02 * k, -.68 + .22 * k), u(.10 - .02 * k, -.30 + .10 * k), u(-.95 + .10 * k, -.30 + .10 * k)]
    _poly(b, m, f(0))
    a = _fat(m, b.k, r * .06)
    _poly(b, l, f(1))
    l = _fat(l, b.k, r * .03)
    lay(b, np.minimum(a, 255 - cv2.dilate(l, np.ones((5, 5), np.uint8))), into)
    b.put('inlay', l.astype(np.float32) / 255)


def clouds(b, xr, z, tall, into='raised', seed=3):
    """A bank of them, puffed up, flat underneath, each with a curl in it."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    x = xr[0]
    while x < xr[1] + tall * .3:
        r = tall * rng.uniform(.26, .42)
        q, c = _new(b), (x, z + r * .9)
        _dot(b, q, c, r), _dot(b, q, (x + r * .95, z + r * .62), r * .66), _dot(b, q, (x - r * .90, z + r * .55), r * .58)
        _poly(b, q, box((x - r * 1.2, x + r * 1.4), (z, z + r * .6)))
        gap = cv2.dilate(q, np.ones((3, 3), np.uint8), iterations=max(1, int(tall * .012 * b.k)))
        m, l = np.minimum(m, 255 - gap), np.minimum(l, 255 - gap)
        m = np.maximum(m, q)
        t = np.linspace(0, 1, 34)
        s = rng.choice((1, -1))
        _line(b, l, [(c[0] + s * r * .52 * (1 - .75 * k) * math.cos(5.2 * k + 1.2), c[1] - r * .05 + r * .52 * (1 - .75 * k) * math.sin(5.2 * k + 1.2)) for k in t], r * .10, r * .03)
        x += r * 1.75
    f = box(xr, (z, z + tall))
    _fine(b, l, lay(b, m, into, f if into == 'raised' else None, mat=False))


def rainbow(b, c, r, into='raised', n=6):
    """Its bands, standing one above the next, a cloud at each foot."""
    m = _new(b)
    for k in range(n):
        q = r * (1 - k * .105)
        P = [(c[0] + q * math.cos(t), c[1] + q * math.sin(t)) for t in np.linspace(math.pi, 0, 70)]
        _line(b, m, P, r * .078)
    for s in (1, -1):
        for x, y, q in ((.98, .02, .20), (.72, -.03, .24), (.48, .01, .17), (1.16, -.06, .15)):
            _dot(b, m, (c[0] + s * r * x, c[1] + r * y), r * (q + .045), 0)
        for x, y, q in ((.98, .02, .20), (.72, -.03, .24), (.48, .01, .17), (1.16, -.06, .15)):
            _dot(b, m, (c[0] + s * r * x, c[1] + r * y), r * q)
        _poly(b, m, box(sorted((c[0] + s * r * .34, c[0] + s * r * 1.28)), (c[1] - r * .26, c[1] - r * .06)))
    P = points((c[0], c[1] + r * .10), r * .24, deep=.54)
    _poly(b, m, P)
    lay(b, _fat(m, b.k, r * .008), into)


def keys(b, xr, z, tall, into='raised'):
    """A keyboard along an edge."""
    m, n = _new(b), max(7, round((xr[1] - xr[0]) / (tall * .24)))
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        x = xr[0] + k * s
        _poly(b, m, box((x + s * .05, x + s * .95), (z, z + tall)))
    ink = _new(b)
    for k in range(n):
        if k % 7 not in (2, 6) and k < n - 1:
            x = xr[0] + (k + 1) * s
            _poly(b, m, box((x - s * .36, x + s * .36), (z + tall * .36, z + tall)), 0), _poly(b, ink, box((x - s * .29, x + s * .29), (z + tall * .40, z + tall)))
    m = np.maximum(m, ink)
    a = lay(b, m, into, box(xr, (z - .01, z + tall + .01)) if into == 'raised' else None, mat=False)
    b.put('inlay', ink.astype(np.float32) / 255)
    return a


def scales(b, xr, zr, size=.5, into='raised'):
    """Roof tiles of the golden house: scallops, each row over the one below, a lick of shade on every one."""
    m, l, row = _new(b), _new(b), 0
    z = zr[0] - size
    while z < zr[1] + size:
        for k in range(-1, int((xr[1] - xr[0]) / size) + 2):
            c = (xr[0] + (k + .5 * (row % 2)) * size, z + size * .5)
            g, q = _new(b), _new(b)
            sh = lambda e: [*[(c[0] + (size * .5 - e) * math.cos(t), c[1] + (size * .62 - e) * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 18)], (c[0] + size * .5 - e, c[1] + size * .75), (c[0] - size * .5 + e, c[1] + size * .75)]
            _poly(b, g, sh(0)), _poly(b, q, sh(size * .05))
            m, l = np.minimum(m, 255 - g), np.minimum(l, 255 - g)
            m = np.maximum(m, q)
            _line(b, l, [(c[0] + size * .30 * math.cos(t), c[1] + .05 * size + size * .38 * math.sin(t)) for t in np.linspace(math.pi * 1.12, math.pi * 1.55, 14)], size * .05, size * .02)
        z += size * .56
        row += 1
    # the rows were laid bottom to top; the look wants the upper over the lower, which is what painting them in this order gives
    f = b.fill(box(xr, zr))
    a = m.astype(np.float32) / 255 * f
    b.ground = np.maximum(b.ground, f * (1 - a))
    b.put(into, a)
    _fine(b, l, a)


def orbits(b, c, r, seed=4, into='inlay'):
    """The wallpaper with the planets on it: circles through circles, stars where they cross, a hexagon in the middle with a star asleep in it."""
    rng, m = np.random.default_rng(seed), _new(b)
    w = r * .022
    for x, y, q in ((0, 0, .98), (.35, .15, .62), (-.42, .22, .50), (.05, -.45, .46), (-.1, .55, .36), (.62, -.40, .30), (-.60, -.46, .30)):
        _dot(b, m, (c[0] + r * x, c[1] + r * y), r * q, line=w)
    P = [(c[0] + r * .30 * math.sin(math.pi * k / 3), c[1] + r * .30 * math.cos(math.pi * k / 3)) for k in range(7)]
    _dot(b, m, c, r * .33, 0), _line(b, m, P, w * 1.4)
    _poly(b, m, points(c, r * .16, deep=.5)), _dot(b, m, c, r * .33, line=w)
    for x, y, q in ((.98, 0, .06), (-.72, .66, .07), (-.42, -.28, .06), (.35, .77, .055), (.97, .15, .05), (.05, .01, 0), (.05, -.91, .08), (-.92, .22, .05), (.62, -.10, .06), (-.30, -.46, .045), (.33, -.40, .05), (-.1, .91, .06)):
        if q:
            _poly(b, m, points((c[0] + r * x, c[1] + r * y), r * q * 1.3, deep=.46, turn=rng.uniform(0, 60)))
    for x, y, q in ((-.60, -.46, .085), (.62, -.40, .10), (-.1, .55, .07)):
        _dot(b, m, (c[0] + r * x, c[1] + r * y), r * q)
    _line(b, m, [(c[0] + r * (.62 + .20 * math.cos(t)), c[1] + r * (-.40 + .06 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 30)], w)
    b.put(into, m.astype(np.float32) / 255)


def garland(b, xr, z, tall, into='raised'):
    """Daisies and leaves in a row."""
    m, l = _new(b), _new(b)
    n = max(1, round((xr[1] - xr[0]) / tall))
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        c = np.array((xr[0] + (k + .5) * s, z + tall * .5))
        for t in (0, 180):
            for y in (.16, -.16):
                p = c + (s * .5 * math.cos(math.radians(t)), 0)
                d = np.array((-math.cos(math.radians(t)) * .30, y * 1.6)) * tall
                _poly(b, m, C(p, p + d * .5 + (0, y * .35 * tall), p + d, p + d * .55 - (0, y * .25 * tall)))
                _line(b, l, [p + d * .15, p + d * .85], tall * .025)
        g = _new(b)
        _dot(b, g, c, tall * .47)
        m, l = np.minimum(m, 255 - g), np.minimum(l, 255 - g)
        for j in range(8):
            a = 2 * math.pi * j / 8
            e = np.array((math.cos(a), math.sin(a)))
            nrm = np.array((-e[1], e[0]))
            _poly(b, m, C(c + e * tall * .13, c + e * tall * .30 + nrm * tall * .105, c + e * tall * .43, c + e * tall * .30 - nrm * tall * .105))
            _line(b, l, [c + e * tall * .20, c + e * tall * .33], tall * .022)
        _dot(b, m, c, tall * .155, 0), _dot(b, m, c, tall * .125)
        for j in range(5):
            _dot(b, l, c + tall * .06 * np.array((math.cos(j * 1.257), math.sin(j * 1.257))), tall * .018)
    _fine(b, l, lay(b, m, into, box(xr, (z, z + tall)) if into == 'raised' else None, mat=False))


# ---- paint and stickers
SUN, PINK, INK = (1.0, .60, .03), (.90, .10, .35), (.03, .02, .06)


def burst(b, at, r, text='TOOT', seed=2):
    """A sticker: a cartoon bang with a noise in it."""
    rng, m = np.random.default_rng(seed), _new(b)
    n = 13
    P = [(at[0] + r * q * math.sin(a) * 1.10, at[1] + r * q * math.cos(a) * .88) for i in range(2 * n) for q, a in [((rng.uniform(.88, 1.08), rng.uniform(.62, .70))[i % 2], math.pi * i / n)]]
    _poly(b, m, P)
    a = m.astype(np.float32) / 255
    b.put('raised', a * .35)
    d = b.inside(a)
    b.put('cut', np.clip(1 - np.abs(d - r * .02) * b.k / (r * .03 * b.k), 0, 1))
    b.put('inlay', a * np.clip(1 - np.abs(d - r * .10) * b.k / 3, 0, 1))
    t = b.inlay.copy()
    b.inlay[:] = 0
    b.words(text, at, min(r * .52, r * 1.12 / (1.02 * len(text))), 'inlay', turn=9, kind='plain')
    b.inlay = np.maximum(t, b.inlay)


def drips(b, at, wide, long, seed=5, into='inlay'):
    """Icing that has started down the side."""
    rng, m = np.random.default_rng(seed), _new(b)
    _poly(b, m, box((at[0] - wide / 2, at[0] + wide / 2), (at[1] - long * .10, at[1] + long * .16)))
    x = at[0] - wide / 2
    while x < at[0] + wide / 2:
        w = wide * rng.uniform(.055, .10)
        L = long * rng.uniform(.18, .95)
        if x + w * 2 <= at[0] + wide / 2 + .02:
            _line(b, m, [(x + w, at[1]), (x + w, at[1] - L)], w * 1.5, w * 1.3), _dot(b, m, (x + w, at[1] - L), w * .92)
        x += w * 2.15
    e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(wide * .010 * b.k) + 1,) * 2)
    b.put(into, cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, e), (0, 0), 1.2).astype(np.float32) / 255)


def zigzag(b, xr, zr, n=4, into='inlay'):
    """The waterfall's wiggle, in stripes."""
    m, h = _new(b), (zr[1] - zr[0]) / n
    x = np.linspace(xr[0], xr[1], 200)
    for k in range(n):
        y = zr[0] + (k + .5) * h + h * .26 * (2 / math.pi) * np.arcsin(.985 * np.sin(x * 4.6 + k * .6))
        _poly(b, m, [*np.c_[x, y + h * .24], *np.c_[x, y - h * .24][::-1]])
    b.put(into, m.astype(np.float32) / 255 * b.fill(box(xr, zr)))


_f = dict(proud='own')
_p = lambda c, **k: dict(paint=True, gold=c, **k)
# name: (how it is drawn, what on, dirt thrown at it (none here), how it is cut)
SHEET = dict(soul=(lambda b: soul(b, (0, .02), 1.70), 'soul_gold', 0, dict(proud=(1.0, .86, .42), polish=.9, stand=.11, ground=(.25, .06, .004))), star=(lambda b: star(b, (0, -.12), 1.78), 'toy_violet', 0, dict(proud=(1.0, .62, .12), polish=1.0)), heart=(lambda b: heart(b, (0, 0), 1.62), 'toy_red', 0, _f), note=(lambda b: (note(b, (-.72, -.10), 1.35, 'eighth'), note(b, (.86, .25), .82, 'pair', turn=10)), 'toy_white', 0, dict(proud=(.02, .02, .03), polish=1.0)),
             frame=(lambda b: frame(b, (-1.82, 1.82), (-1.82, 1.82), .74), 'soul_gold', 0, _f), marquee=(lambda b: marquee(b, 'BONUS', (-1.78, 1.78), (-.80, .80)), 'toy_red', 0, dict(proud=(.72, .02, .02), gold=(1.0, .82, .45), paint=True)), number=(lambda b: number(b, (0, 0), 1.70, '24'), 'soul_gold', 0, dict(proud=(1.0, .86, .42), polish=.8, stand=.09, ground=(.10, .03, .005))),
             arrow=(lambda b: arrow(b, (0, 0), 1.72), 'toy_white', 0, _p((1.0, .52, .02), proud=(.62, .66, .74))), rainbow=(lambda b: rainbow(b, (0, -.72), 1.42), 'rainbow_glass', 0, dict(proud=(.96, .95, .98), polish=.9)), orbits=(lambda b: orbits(b, (0, 0), 1.70), 'star_jar', 0, _p((1.0, .70, .12))),
             edges=(lambda b: (bunting(b, W, .62, 1.15), keys(b, W, -.40, .82), garland(b, W, -1.75, 1.15)), 'toy_white', 0, _p((.015, .015, .02))), clouds=(lambda b: (clouds(b, W, -1.65, 1.5), clouds(b, W, .25, 1.4, seed=8)), 'toy_blue', 0, dict(proud=(.88, .92, 1.0), polish=1.0)),
             scales=(lambda b: scales(b, W, (-1.7, 1.7), .70), 'toy_red', 0, _f), stave=(lambda b: stave(b, W, -1.0, 2.0), 'piano_black', 0, dict(proud=(1.0, .72, .22), polish=1.0)), burst=(lambda b: burst(b, (0, 0), 1.55), 'toy_yellow', 0, _p((.62, .012, .02), proud=(1.0, .92, .55))),
             drips=(lambda b: drips(b, (0, 1.35), 3.6, 2.9), 'wafer', 0, _p((.95, .42, .55))), zigzag=(lambda b: zigzag(b, W, (-1.7, 1.7)), 'toy_green', 0, _p((.95, .90, .72))))
