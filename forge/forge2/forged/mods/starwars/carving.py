"""What Star Wars Doom letters, stripes, plates and lights its walls with. Drawn new; docs/mods/starwars/KIT.md says which wall each came from. The letters are nobody's: they spell nothing."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

F = lambda m: m.astype(np.float32) / 255


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def pill(b, m, c, wide, tall, on=255):
    """A slot with round ends."""
    c, r = np.asarray(c, float), min(wide, tall) / 2
    d = np.array([max(0, wide / 2 - r), max(0, tall / 2 - r)])
    _line(b, m, [c - d, c + d + 1e-4], 2 * r, 2 * r, on)


# ---- its letters: cut corners, bars that do not meet, a dot here and there
CANT = ('0,1 .7,1 .35,.5 .35,0|0,.5 .12,.5', '0,0 .7,0 .7,1|.28,.38 .28,1 0,1', '0,1 0,.42 .7,.42 .7,0|.35,.72 .7,.72 .7,1', '0,0 .35,.60 .7,0|0,1 .7,1', '0,1 .4,1 .7,.7 .7,0|0,.66 .35,.32 .35,0', '.1,0 .1,1|.1,.5 .7,.5|.7,.78 .7,1|.7,0 .7,.22',
        '0,1 .7,1 0,.36 0,0 .7,0|.42,.30 .7,.30', '0,0 0,.6 .7,.6 .7,0|.35,.84 .35,1', '.7,1 .35,1 0,.62 .35,.26 .7,.26|0,0 .7,0', '0,1 .35,.45 .7,1|0,.18 .7,.18|.35,.18 .35,0', '0,.5 .35,1 .7,.5 .35,0 0,.5|.35,.40 .35,.60', '0,0 0,1 .28,1|.42,0 .7,0 .7,1|.35,.32 .35,.68',
        '0,.2 0,.8|.24,0 .24,1|.7,1 .46,.5 .7,0', '0,0 .7,0 .7,.5 .24,.5|0,.42 0,1 .7,1')


def cant(b, at, tall, n=6, into='inlay', seed=1, w=.15, turn=0.0, m=None):
    """n letters, their middle at `at`."""
    rng, own = np.random.default_rng(seed), m is None
    m = _new(b) if own else m
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    step = tall * .95
    for k, g in enumerate(rng.permutation(len(CANT) * 3)[:n] % len(CANT)):
        o = np.array([(k - n / 2) * step + tall * .12, -tall / 2])
        for p in CANT[g].split('|'):
            q = np.array([[float(v) for v in a.split(',')] for a in p.split(' ')]) * tall + o
            q = np.c_[q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c] + np.asarray(at, float)
            for a, e in zip(q, q[1:]):
                _line(b, m, [a, e], tall * w)
    if own:
        b.put(into, F(m))
    return m


def lightbars(b, xr, zr, cols=5, into='inlay', seed=2):
    """The wall lights of every corridor: columns of white slots, broken where the next one is whole."""
    rng, frame, on = np.random.default_rng(seed), _new(b), _new(b)
    s = (xr[1] - xr[0]) / cols
    H = zr[1] - zr[0]
    for k in range(cols):
        x, z = xr[0] + (k + .5) * s, zr[0]
        cuts = [0] + sorted((np.array([.5]) if k % 2 else np.array([.24, .72])) * H + rng.uniform(-.04, .04) * H) + [H]
        for a, e in zip(cuts, cuts[1:]):
            pill(b, frame, (x, z + (a + e) / 2), s * .82, e - a - s * .10), pill(b, frame, (x, z + (a + e) / 2), s * .58, e - a - s * .34, 0)
            pill(b, on, (x, z + (a + e) / 2), s * .46, e - a - s * .46)
    b.put('raised', F(frame)), b.put(into, F(on))
    b.put('ground', F(cv2.dilate(frame, np.ones((5, 5), np.uint8))) * (1 - F(frame)) * .7)


def plating(b, xr, zr, seed=11, small=.62, into='cut'):
    """Hull plates laid by somebody in a hurry: no two alike, cut corners, notches, latches, a hatch."""
    rng, l, up, dots = np.random.default_rng(seed), _new(b), _new(b), _new(b)

    def split(x0, x1, z0, z1, d=0):
        w, h = x1 - x0, z1 - z0
        if max(w, h) > small * 1.5 and (d < 2 or rng.random() < .86):
            t = rng.uniform(.30, .70)
            if w > h * rng.uniform(.7, 1.3):
                split(x0, x0 + w * t, z0, z1, d + 1), split(x0 + w * t, x1, z0, z1, d + 1)
            else:
                split(x0, x1, z0, z0 + h * t, d + 1), split(x0, x1, z0 + h * t, z1, d + 1)
            return
        g, k = .035, min(w, h) * rng.uniform(.18, .34)
        P = [(x0 + g, z0 + g), (x1 - g, z0 + g), (x1 - g, z1 - g), (x0 + g, z1 - g)]
        c = int(rng.integers(0, 6))
        if c < 4:                                             # one corner off
            a, p, q = np.array(P[c]), np.array(P[c - 1]), np.array(P[(c + 1) % 4])
            P[c:c + 1] = [tuple(a + (p - a) / np.linalg.norm(p - a) * k), tuple(a + (q - a) / np.linalg.norm(q - a) * k)]
        for a, e in zip(P, P[1:] + P[:1]):
            _line(b, l, [a, e], .030)
        what, m = rng.random(), np.array([(x0 + x1) / 2, (z0 + z1) / 2])
        if what < .22:
            _poly(b, up, [m + np.array(q) * (w * .28, h * .28) for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), pill(b, up, m, w * .30, min(.10, h * .15), 0)
        elif what < .45:
            for i in range(3):
                pill(b, dots, m + ((i - 1) * .13, 0), .06, min(.42, h * .5))
        elif what < .62:
            _dot(b, l, m, min(w, h) * .24, line=.03), _dot(b, dots, m, min(w, h) * .09)
        for q in ((x0 + .12, z1 - .12), (x1 - .12, z0 + .12)):
            _dot(b, dots, q, .028)
    split(*xr, *zr)
    b.put(into, F(l)), b.put('raised', F(up)), b.put('cut', F(dots))


def greebles(b, xr, zr, seed=7, n=95, pipes=5):
    """The clutter ships are covered in: boxes on boxes at every height, ribs, slots, and pipes that go round them. Its heights are real: 0..1 in `raised`."""
    rng, H = np.random.default_rng(seed), np.zeros((b.h, b.w), np.float32)
    W, T = xr[1] - xr[0], zr[1] - zr[0]
    for k in range(n):
        q = (1 - k / n) ** 1.3
        w, h = W * (.05 + .30 * q * rng.random()), T * (.04 + .22 * q * rng.random())
        x, z = xr[0] + (W - w) * rng.random(), zr[0] + (T - h) * rng.random()
        m, up = _new(b), rng.choice((.22, .36, .5, .68, .85))
        c = min(w, h) * rng.choice((0, 0, .3))
        _poly(b, m, [(x + c, z), (x + w, z), (x + w, z + h - c), (x + w - c, z + h), (x, z + h), (x, z + c)])
        H = np.where(m > 127, np.maximum(H * .55, up), H)
        if w > .35 and h > .18 and rng.random() < .45:         # it has ribs
            m = _new(b)
            for t in np.arange(x + .10, x + w - .08, .11):
                _line(b, m, [(t, z + h * .2), (t, z + h * .8)], .045)
            H = np.where(m > 127, up * .45, H)
        elif rng.random() < .25:
            m = _new(b)
            _dot(b, m, (x + w / 2, z + h / 2), min(w, h) * .32)
            H = np.where(m > 127, np.minimum(1, up + .18), H)
    for k in range(pipes):
        z, x = zr[0] + T * rng.random(), xr[0]
        P = [(x, z)]
        while x < xr[1]:
            x += W * rng.uniform(.10, .3)
            P.append((x, z))
            d = T * rng.choice((-.14, .14, 0))
            if zr[0] + .1 < z + d < zr[1] - .1:
                x, z = x + abs(d), z + d
                P.append((x, z))
        m, w = _new(b), rng.choice((.06, .09, .13))
        for o in ((0,) if w > .1 else (0, w * 1.5)):
            for a, e in zip(P, P[1:]):
                _line(b, m, [np.array(a) + (0, o), np.array(e) + (0, o)], w)
        r = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) / b.k / (w / 2)
        H = np.where(m > 127, .52 + .42 * np.sqrt(np.clip(1 - (1 - np.clip(r, 0, 1)) ** 2, 0, 1)), H)
    e = cv2.dilate(H, np.ones((3, 3))) - cv2.erode(H, np.ones((3, 3)))
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    o = (x + b.x0 > xr[0]) & (x + b.x0 < xr[1]) & (y + b.z0 > zr[0]) & (y + b.z0 < zr[1])
    b.put('raised', H * o), b.put('ground', ((H < .1) & o).astype(np.float32) * .85), b.put('cut', np.clip(e * 1.4, 0, .8).astype(np.float32) * o)


def warning(b, c, r, into='inlay', seed=9):
    """The sign on every bad door: a red bar with writing on it, a wedge of stripes under it. Only the paint: stripes, bar and frame are `into`, the letters are what is left of the bar."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, [u(-1, .02), u(1, .02), u(1, .56), u(-1, .56)])
    P = [u(-.90, -.08), u(.90, -.08), u(.90, -.30), u(0, -.78), u(-.90, -.30)]
    st, w = _new(b), _new(b)
    for k in range(-9, 10):
        _poly(b, st, [u(k * .20 - .5, -.9), u(k * .20 - .39, -.9), u(k * .20 + .45, 0), u(k * .20 + .34, 0)] if k else [u(-.05, -.9), u(.05, -.9), u(.05, 0), u(-.05, 0)])
    _poly(b, w, P)
    m = np.maximum(m, np.minimum(st, w))
    for a, e in zip(P, P[1:] + P[:1]):
        _line(b, m, [a, e], r * .035)
    cant(b, u(0, .29), r * .30, 6, seed=seed, m=l)
    b.put(into, np.clip(F(m) - F(l), 0, 1)), b.put('cut', F(cv2.dilate(l, np.ones((3, 3)))) * 0)
    m = _new(b)
    cant(b, u(0, .72), r * .13, 9, seed=seed + 1, m=m)
    b.put(into, F(m))


def approach(b, c, r, into='inlay', seed=5):
    """A targeting picture: a trench running away, brackets on what is at its end, rings, ticks, numbers."""
    m, u = _new(b), _in(c, r)
    L = lambda *P, w=.022: [_line(b, m, [a, e], r * w) for a, e in zip(P, P[1:])]
    v = np.array([.12, .10])
    for x, y in ((-.95, -.60), (-.45, -.60), (.05, -.60), (.60, -.60), (.95, -.52), (.95, -.05), (-.95, -.05)):
        L(u(*(v + (np.array([x, y]) - v) * .16)), u(x, y))
    for t in (.16, .24, .36, .53, .76, 1.0):
        L(u(*(v + (np.array([-.95, -.05]) - v) * t)), u(*(v + (np.array([-.95, -.60]) - v) * t)), u(*(v + (np.array([.95, -.60]) - v) * t)), u(*(v + (np.array([.95, -.05]) - v) * t)))
    for q in (.17, .30):
        _dot(b, m, u(*v), r * q, line=r * .025)
    for s in (1, -1):
        for t in (1, -1):
            L(u(v[0] + s * .40, v[1] + t * .22), u(v[0] + s * .40, v[1] + t * .36), u(v[0] + s * .26, v[1] + t * .36), w=.045)
    L(u(-.95, .92), u(.95, .92)), L(u(-.95, .62), u(.30, .62))
    for k in range(17):
        L(u(-.95 + k * .1187, .92), u(-.95 + k * .1187, .86 if k % 4 else .80))
    for k, h in enumerate((.5, .9, .7, .3, .55, .8, .4)):
        _line(b, m, [u(.50 + k * .07, .50), u(.50 + k * .07, .50 + .26 * h)], r * .042)
    cant(b, u(-.45, .73), r * .11, 9, seed=seed, m=m), cant(b, u(-.55, -.80), r * .13, 6, seed=seed + 2, m=m), cant(b, u(.55, -.80), r * .13, 5, seed=seed + 4, m=m)
    b.put(into, F(m))


def lattice(b, xr, z, tall, into='cut'):
    """The pierced stone windows of its desert towns: a square of keys, a small star between."""
    n = max(1, int(round((xr[1] - xr[0]) / (tall * 1.45))))
    s, m = (xr[1] - xr[0]) / n, _new(b)
    for k in range(n):
        u = _in((xr[0] + (k + .5) * s, z + tall / 2), tall / 2)
        R = lambda x0, x1, y0, y1, on=255: _poly(b, m, [u(x0, y0), u(x1, y0), u(x1, y1), u(x0, y1)], on)
        R(-.95, .95, -.95, .95)
        for q in (lambda x, y: (x, y), lambda x, y: (-y, x), lambda x, y: (-x, -y), lambda x, y: (y, -x)):
            P = [q(-.34, 1), q(-.34, .40), q(.40, .40), q(.40, .70), q(.0, .70)]
            for a, e in zip(P, P[1:]):
                _line(b, m, [u(*a), u(*e)], tall * .085, on=0)
        R(-.12, .12, -.12, .12, 0)
        if k:
            x = xr[0] + k * s
            for a in range(4):
                _dot(b, m, (x + tall * .075 * math.cos(a * math.pi / 2), z + tall / 2 + tall * .075 * math.sin(a * math.pi / 2)), tall * .05)
    return lay(b, m, into)


def loops(b, xr, z, tall, into='inlay'):
    """The line a hand painted along every wall in town: small loops, a tall one, small loops."""
    m, x = _new(b), xr[0]
    n = max(1, int(round((xr[1] - xr[0]) / (tall * 1.9))))
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        o = xr[0] + k * s
        P = [(o, z)]
        for q, h, w in ((.17, .30, .05), (.34, .38, .055), (.58, .98, .10), (.82, .38, .055)):
            c = o + q * s
            P += [(c + w * s * .55, z + .02 * tall), (c + w * s, z + h * tall * .45), (c, z + h * tall), (c - w * s, z + h * tall * .45), (c - w * s * .55, z + .02 * tall)]
        P += [(o + s, z)]
        S = spline(P, 9)
        _line(b, m, S, tall * .075 * (1 + .25 * np.sin(np.linspace(0, 17, len(S)))))
        _line(b, m, spline([(o + .58 * s, z + .40 * tall), (o + .605 * s, z + .52 * tall), (o + .58 * s, z + .70 * tall), (o + .555 * s, z + .52 * tall)], 8, closed=True), tall * .06)
    _line(b, m, [(xr[0], z - tall * .12), (xr[1], z - tall * .12)], tall * .06)
    b.put(into, F(m))


def tag(b, c, r, into='inlay', seed=12):
    """What somebody sprayed on the freight lift: fat letters leaning on each other, a ring round nothing, runs."""
    rng, m, hole, u = np.random.default_rng(seed), _new(b), _new(b), _in(c, r)
    for k, g in enumerate((2, 8, 4, 12)):
        o, t = np.array([-.86 + k * .44, -.36 + .07 * (k % 2)]), -9 + 6 * k
        cs, sn = math.cos(math.radians(t)), math.sin(math.radians(t))
        for p in CANT[g].split('|'):
            q = np.array([[float(v) for v in a.split(',')] for a in p.split(' ')]) * (.50, .82)
            q = np.c_[q[:, 0] * cs - q[:, 1] * sn, q[:, 0] * sn + q[:, 1] * cs] + o
            P = spline(np.array([u(*a) for a in q]), 8) if len(q) > 2 else np.linspace(u(*q[0]), u(*q[1]), 9)
            _line(b, m, P, r * .15), _line(b, hole, P, r * .035)
    m = np.minimum(m, 255 - hole)
    t = np.linspace(.4, 6.4, 60)
    _line(b, m, [u(.02 + 1.0 * math.cos(a), .06 + .70 * math.sin(a)) for a in t], r * np.linspace(.09, .03, 60))
    for k in range(9):
        x, y = rng.uniform(-.8, .8), rng.uniform(-.42, -.30)
        d = rng.uniform(.10, .42)
        _line(b, m, [u(x, y), u(x, y - d)], r * .03, r * .016), _dot(b, m, u(x, y - d), r * .02)
    a = F(m)
    fuzz = cv2.GaussianBlur(a, (0, 0), .06 * r * b.k) * (rng.random(a.shape) < .10)
    b.put(into, np.maximum(a, np.clip(fuzz * 1.2, 0, 1).astype(np.float32)))


def scorch(b, at, r, into='inlay', seed=3):
    """Where a bolt hit: a black hole, soot thrown out in needles, a ring burnt clean."""
    rng, a = np.random.default_rng(seed), np.zeros((b.h, b.w), np.float32)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    dx, dy = x + b.x0 - at[0], y + b.z0 - at[1]
    d, th = np.hypot(dx, dy) / r, np.arctan2(dy, dx)
    n = 160
    ray = np.interp((th / (2 * math.pi)) % 1, np.linspace(0, 1, n + 1), np.r_[(q := rng.beta(1.6, 2.2, n)), q[0]])
    a = np.clip((.40 + .62 * ray - d) * 3.2, 0, 1) * np.clip(1.25 - d, 0, 1)
    a = np.where((d > .16) & (d < .235), a * .25, a)
    b.put(into, a.astype(np.float32))
    b.put('cut', (np.clip((.16 - d) * 14, 0, 1)).astype(np.float32))


def stripes(b, c, r, kills=5, into='inlay', seed=6):
    """A pilot's mark: a broad chevron down the hull, a thin one inside it, and a short stroke for every one shot down."""
    rng, m, u = np.random.default_rng(seed), _new(b), _in(c, r)
    for s in (1, -1):
        _poly(b, m, [u(s * .98, .95), u(s * .62, .95), u(0, -.30), u(0, -.92)])
        _poly(b, m, [u(s * .48, .95), u(s * .38, .95), u(0, .18), u(0, -.02)])
    for k in range(kills):
        _line(b, m, [u(.52 + k * .10, -.88), u(.57 + k * .10, -.62)], r * .045)
    _line(b, m, [u(.45, -.60), u(.98, -.88)], r * .03) if kills >= 5 else None
    cant(b, u(-.66, -.76), r * .20, 3, seed=seed, m=m)
    n = cv2.resize(rng.random((b.h // 7, b.w // 7)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) + .8 * cv2.resize(rng.random((b.h // 26, b.w // 26)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.put(into, F(m) * np.clip((n - .46) * 9, 0, 1))              # it has been flown


def turbine(b, c, r, into='raised', blades=11):
    """The round vents: a studded ring, bent blades, a hub with a slot in it."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _dot(b, m, c, r), _dot(b, m, c, r * .80, 0)
    for k in range(blades):
        a = 2 * math.pi * k / blades
        f = lambda q, t: u(q * math.cos(a + t), q * math.sin(a + t))
        _poly(b, m, spline([f(.22, 0), f(.50, .16), f(.83, .22)], 8).tolist() + spline([f(.83, .47), f(.50, .36), f(.22, .30)], 8).tolist())
    _dot(b, m, c, r * .30), _dot(b, m, c, r * .22, 0), _dot(b, m, c, r * .17)
    for k in range(12):
        _dot(b, l, u(.90 * math.cos(k * math.pi / 6), .90 * math.sin(k * math.pi / 6)), r * .035)
    _line(b, l, [u(-.11, 0), u(.11, 0)], r * .04)
    t = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    a = lay(b, m, into, [u(1.02 * math.cos(q), 1.02 * math.sin(q)) for q in t] if into == 'raised' else None, mat=False)
    b.put('cut', F(l) * a)


def relic(b, c, r, into='raised'):
    """The side of a thing that keeps a voice: one cord, looped at every corner, crossing itself in the middle. It glows (inlay, lit): in plain metal it reads as scrollwork, which this place has none of."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for sx in (1, -1):
        for sy in (1, -1):
            q = lambda x, y: u(sx * x, sy * y)
            for P in (((0, 0), (.16, .22), (.18, .42), (.46, .52), (.78, .50), (.86, .70), (.70, .86), (.44, .80), (.30, .92), (0, .92)), ((0, .30), (.30, .30), (.52, .22), (.86, .30), (.92, 0)), ((.60, .67), (.50, .70), (.38, .66))):
                S = spline([q(*p) for p in P], 10)
                _line(b, m, S, r * .085), _line(b, l, S, r * .018)
    _poly(b, m, [u(0, .20), u(.20, 0), u(0, -.20), u(-.20, 0)]), _poly(b, l, [u(0, .10), u(.10, 0), u(0, -.10), u(-.10, 0)])
    a = lay(b, m, into, [u(-1.0, -1.0), u(1.0, -1.0), u(1.0, 1.0), u(-1.0, 1.0)] if into == 'raised' else None, .07, mat=False)
    if into != 'inlay':
        b.put('cut', F(l) * a)


def swordsman(b, c, r, into='raised'):
    """The hooded one on the tomb doors, both hands on a sword that stands on its point."""
    m, l, u = _new(b), _new(b), _in(c, r)
    M_ = lambda P: P + [(-x, y) for x, y in P[::-1]]
    _poly(b, m, spline([u(*p) for p in M_([(.0, .98), (.17, .93), (.25, .74), (.27, .58), (.50, .46), (.58, .20), (.50, -.05), (.55, -.50), (.60, -.94), (.30, -.98)])], 6, closed=True))
    _poly(b, m, spline([u(*p) for p in M_([(0, .86), (.12, .80), (.145, .66), (.09, .54), (0, .50)])], 6, closed=True), 0)
    _poly(b, m, spline([u(*p) for p in M_([(0, .74), (.055, .70), (.06, .60), (0, .53)])], 6, closed=True))
    for s in (1, -1):
        for P in (((.27, .56), (.14, .36), (.03, .26)), ((.46, .36), (.42, .12), (.10, .02)), ((.50, .02), (.36, -.12), (.14, -.08)), ((.20, -.16), (.24, -.55), (.22, -.96)), ((.36, -.14), (.42, -.55), (.43, -.95)), ((.13, .90), (.20, .74), (.19, .55))):
            S = spline([u(s * x, y) for x, y in P], 10)
            _line(b, l, S, r * .034, r * .014)
    for y in (.15, .06, -.03):
        _line(b, m, [u(-.10, y), u(.10, y)], r * .085), _line(b, l, [u(-.13, y - .045), u(.13, y - .045)], r * .015)
    for P, w in (([u(0, .22), u(0, .28)], .10), ([u(-.24, -.14), u(.24, -.14)], .07)):
        q = _new(b)
        _line(b, q, P, r * w)
        l = np.maximum(np.where(q > 0, 0, l), cv2.dilate(q, np.ones((9, 9), np.uint8)) - q)
        m = np.maximum(m, q)
    sw = _new(b)
    _poly(b, sw, [u(-.055, -.16), u(.055, -.16), u(.045, -.90), u(0, -.99), u(-.045, -.90)])
    e = cv2.dilate(sw, np.ones((9, 9), np.uint8))
    l = np.maximum(l, e - sw)
    m = np.maximum(m, sw)
    a = lay(b, m, into)
    k = _new(b)
    _line(b, k, [u(0, -.18), u(0, -.88)], r * .014)
    l = np.maximum(np.where(sw > 0, 0, l), k)
    b.put('cut', F(l) * a)


W, Z = (-1.75, 1.75), (-1.75, 1.75)
_f = dict(proud='own')
_p = lambda c, **k: dict(paint=True, gold=c, **k)
# name: (how it is drawn, what on, blood, how it is cut)
SHEET = dict(lightbars=(lambda b: lightbars(b, (-1.5, 1.5), (-1.7, 1.7)), 'deck_black', 0, dict(gold=(.8, .9, 1.0), paint=True, lit=(.45, .74, 1.0), power=1.5)), plating=(lambda b: plating(b, (-1.95, 1.95), (-1.95, 1.95)), 'greeble_ash', 0, _f),
             greebles=(lambda b: greebles(b, (-1.9, 1.9), (-1.9, 1.9)), 'greeble_ash', 0, dict(proud='own', stand=.14)), warning=(lambda b: warning(b, (0, 0), 1.7), 'deck_black', 0, _p((.62, .060, .022))),
             approach=(lambda b: approach(b, (0, 0), 1.75), 'red_screen', 0, _p((.95, .22, .03), lit=(1.0, .16, .02), power=.9)), cant=(lambda b: [cant(b, (0, 1.25 - .62 * k), .40, 9, seed=20 + k) for k in range(5)], 'hull_white', 0, _p((.030, .026, .028))),
             lattice=(lambda b: (lattice(b, W, .15, 1.45), lattice(b, W, -1.35, 1.0)), 'greeble_ash', 0, dict(stand=.10)), loops=(lambda b: (loops(b, (-1.95, 1.95), .35, .95), loops(b, (-1.95, 1.95), -1.35, .95)), 'hull_white', 0, _p((.36, .095, .028))),
             tag=(lambda b: tag(b, (0, 0), 1.7), 'greeble_ash', 0, _p((.62, .15, .012))), scorch=(lambda b: scorch(b, (.1, 0), 1.75), 'hull_white', 0, _p((.010, .009, .009))), stripes=(lambda b: stripes(b, (0, 0), 1.75), 'hull_white', 0, _p((.46, .052, .018))),
             turbine=(lambda b: turbine(b, (0, 0), 1.75), 'deck_black', 0, dict(proud='own', stand=.12)), relic=(lambda b: relic(b, (0, 0), 1.7, 'inlay'), 'deck_black', 0, dict(gold=(.05, .20, .55), paint=True, lit=(.04, .26, 1.0), power=.7)), swordsman=(lambda b: swordsman(b, (0, 0), 1.85), 'greeble_ash', 0, dict(proud='own', stand=.10)))
