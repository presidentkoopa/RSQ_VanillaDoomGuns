"""Final Doomer's marks, by set. Nine wars, nine hands: a mark is used in its own set and nowhere else. Drawn new; see docs/mods/finaldoomer/KIT.md.

The star people's letters and the numbers on the gauges say nothing. The brush writes real words: a seal (two signs) and numbers one to nine."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
T = np.linspace


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def _round(c, r):
    c = np.asarray(c, float)
    return lambda a, q: c + r * q * np.array([math.sin(2 * math.pi * a), math.cos(2 * math.pi * a)])


def _done(b, m, l, into):
    a = lay(b, m, into)
    if l is not None:
        b.put('cut', l.astype(np.float32) / 255 * a)


def _dark(b, m, P):
    b.put('ground', b.fill(P) * (1 - m.astype(np.float32) / 255))


def _ring(c, r, n=80):
    return [(c[0] + r * math.sin(a), c[1] + r * math.cos(a)) for a in T(0, 2 * math.pi, n, endpoint=False)]


# ================================================================ PLUTONIA
def _leaf(b, m, l, o, a, L, w):
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    f = lambda t, q: np.asarray(o, float) + d * t * L + n * q * w
    _poly(b, m, [f(t, q) for t, q in ((0, 0), (.12, .55), (.34, 1.0), (.62, .80), (.86, .34), (1.05, 0), (.86, -.34), (.62, -.80), (.34, -1.0), (.12, -.55))])
    _line(b, l, [f(.04, 0), f(.96, 0)], w * .13, w * .05)
    for t in (.28, .48, .66):
        for s in (1, -1):
            _line(b, l, [f(t, 0), f(t + .17, s * .62 * (1.1 - t))], w * .08, w * .03)


def overgrowth(b, xr, zr, seed=5, into='raised', thick=1.0):
    """The jungle taking it back: two stems wound round each other from corner to corner, tendrils, leaves in pairs."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    x0, x1, z0, z1 = *xr, *zr
    h, w = z1 - z0, (z1 - z0) * .042 * thick
    t = T(0, 1, 120)
    n = max(1.2, (x1 - x0) / h * 1.25)
    ends = []
    for k in (0, 1):
        P = np.c_[x0 + (x1 - x0) * t, (z0 + z1) / 2 + h * .17 * np.sin(2 * math.pi * n * t + k * 2.6) * (1 + .25 * np.sin(t * 9 + k))]
        _line(b, m, P, w * (1.0 if k else 1.5) * (1 + .22 * np.sin(t * 34)))
        for j in range(8, 118, 13):
            d = P[j + 1] - P[j - 1]
            a = math.atan2(d[1], d[0])
            s = 1 if (j // 13 + k) % 2 else -1
            L = h * rng.uniform(.18, .25)
            q = a + s * rng.uniform(.75, 1.15)
            o = P[j] + np.array([math.cos(q), math.sin(q)]) * L * .28
            _line(b, m, S(P[j], P[j] + np.array([math.cos(a + s * .4), math.sin(a + s * .4)]) * L * .16, o), w * .5)
            ends.append((o, q, L, L * rng.uniform(.26, .34)))
            if j % 2:                                         # a tendril that found nothing to hold
                e = P[j] - np.array([math.cos(q), math.sin(q)]) * h * .10
                u = np.array([math.cos(q + math.pi), math.sin(q + math.pi)])
                v = np.array([-u[1], u[0]]) * s
                g = h * .055
                _line(b, m, S(P[j], e + u * g, e + u * g * 2.6 + v * g, e + u * g * 2.4 + v * g * 2.4, e + u * g * 1.2 + v * g * 2.2, e + u * g * 1.5 + v * g * 1.4), w * .42, w * .14)
    for o, a, L, k in ends:
        z = _new(b)
        _leaf(b, z, l, o, a, L * 1.12, k * 1.22)
        m[:] = np.minimum(m, 255 - z)
        q2 = _new(b)
        _leaf(b, q2, _new(b), o, a, L, k)
        m[:] = np.maximum(m, q2)
    m[:] = np.minimum(m, (b.fill(box(xr, zr)) * 255).astype(np.uint8))
    _dark(b, m, box(xr, zr))
    _done(b, m, l, into)


def dead_number(b, at, cap, text='28', into='inlay'):
    """Whoever carried it before: a number in chalk, crossed out, and a row of nicks."""
    m = _new(b)
    keep = getattr(b, into).copy()
    setattr(b, into, np.zeros_like(keep))
    b.words(text, at, cap=cap, into=into, kind='plain', track=cap * .12)
    rng = np.random.default_rng(4)
    n = cv2.resize(rng.random((b.h // 9, b.w // 9)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    w = cap * len(text) * .48
    for s in (1, -1):
        _line(b, m, S((at[0] - w, at[1] - s * cap * .50), (at[0], at[1] + cap * .06), (at[0] + w, at[1] + s * cap * .56)), cap * .13, cap * .09)
    for k in range(9):
        x = at[0] - w + k * cap * .19
        _line(b, m, [(x, at[1] - cap * .86), (x + rng.uniform(-.04, .04) * cap, at[1] - cap * 1.18)], cap * .055)
    a = np.maximum(getattr(b, into), m.astype(np.float32) / 255) * np.clip((n - .22) * 4, 0, 1)
    setattr(b, into, np.maximum(keep, a))


# ================================================================ ANCIENT ALIENS
def _spiral(b, m, f, w, turns=2):
    """A square curl winding in, in a cell 0..1."""
    P, a, e, step = [(0.0, 0.0)], 0.0, 1.0, .5 / (turns * 2 + .3) * 1.05
    x0, y0, x1, y1 = 0.0, 0.0, 1.0, 1.0
    for _ in range(turns):
        P += [(x1, y0), (x1, y1), (x0 + step, y1), (x0 + step, y0 + step)]
        x0, y0, x1, y1 = x0 + step * 1.0, y0 + step, x1 - step, y1 - step
    for p, q in zip(P, P[1:]):
        _line(b, m, [f(*p), f(*q)], w)


def star_road(b, xr, z, tall, into='raised'):
    """Curls off the staff's horns: half a temple's frieze, half a wiring diagram, with pads where the lines end."""
    m = _new(b)
    n = max(1, round((xr[1] - xr[0]) / (tall * 1.05)))
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        o = xr[0] + k * s
        g = 1 if k % 2 == 0 else -1
        f = lambda x, y: (o + s * (.13 + .74 * x), z + tall * (.5 + g * (-.36 + .72 * y)))
        _spiral(b, m, f, tall * .075, 2)
        e = f(0, 0)
        _line(b, m, [(o - s * .13 if k else o, e[1]), e], tall * .075)
        _dot(b, m, f(.50, .52), tall * .062)
    for q in (z + tall * .02, z + tall * .98):
        _line(b, m, [(xr[0], q), (xr[1], q)], tall * .040)
    _dark(b, m, box(xr, (z, z + tall)))
    return lay(b, m, into)


def star_words(b, xr, zr, size=.5, seed=3, into='inlay'):
    """What the bow writes over its own limbs in green light: hooks, forks and dots, two rows of them, and a triangle that means you."""
    rng, m = np.random.default_rng(seed), _new(b)
    K = [((0, 0), (0, 1), (.6, 1)), ((0, 1), (.6, 1), (.6, 0)), ((0, 0), (.6, 0), (.6, .5), (0, .5)), ((0, 1), (0, .45), (.6, .45), (.6, 0)), ((.3, 1), (.3, 0)), ((0, 1), (0, 0), (.6, 0), (.6, 1)), ((0, .5), (.6, .5)), ((0, 0), (.3, .55), (.6, 0)), ((0, 1), (.6, .5), (0, 0))]
    nz = max(1, int((zr[1] - zr[0]) / (size * 1.55)))
    for j in range(nz):
        z, x, k = zr[1] - size - j * (zr[1] - zr[0]) / nz, xr[0], 0
        while x < xr[1] - size * .6:
            for q in rng.choice(len(K), 1 if rng.random() < .35 else 2, replace=False):
                P = [(x + p[0] * size, z + p[1] * size) for p in K[q]]
                for a, e in zip(P, P[1:]):
                    _line(b, m, [a, e], size * .125)
            if rng.random() < .3:
                _dot(b, m, (x + size * .3, z - size * .22), size * .085)
            x += size * .92
            k += 1
    b.put(into, m.astype(np.float32) / 255)


def star_sun(b, c, r, into='inlay'):
    """Its title: a sun going down in bars behind six-sided stones."""
    m, u = _new(b), _in(c, r)
    disc = _new(b)
    _dot(b, disc, u(0, .28), r * .66)
    for k in range(8):
        y = .28 - .60 + .155 * k
        _poly(b, disc, box((c[0] - r, c[0] + r), (u(0, y)[1] - r * .042 * (1 - k / 8), u(0, y)[1] + r * .042 * (1 - k / 8))), 0)
    hexes = _new(b)
    for i, j in ((-1.5, 0), (-.5, 0), (.5, 0), (1.5, 0), (-1, 1), (0, 1), (1, 1), (-.5, 2), (.5, 2)):
        o = np.array([i * .50, -.22 - j * .43])
        H = [u(*(o + .275 * np.array([math.sin(k * math.pi / 3), math.cos(k * math.pi / 3)]))) for k in range(6)]
        _poly(b, hexes, H)
        for q, on in ((.90, 0), (.74, 255), (.62, 0)):
            _poly(b, hexes, [u(*(o + .275 * q * np.array([math.sin(k * math.pi / 3), math.cos(k * math.pi / 3)]))) for k in range(6)], on)
        disc[:] = np.minimum(disc, 255 - (b.fill(H) * 255).astype(np.uint8))
    b.put(into, disc.astype(np.float32) / 255)
    b.put('raised', hexes.astype(np.float32) / 255)


# ================================================================ JAPANESE COMMUNITY PROJECT
SIGNS = {'一': '.06,.50 .94,.53', '二': '.18,.76 .82,.78|.04,.20 .96,.22', '三': '.14,.84 .86,.86|.20,.52 .80,.53|.03,.14 .97,.16', '七': '.05,.50 .95,.64|.44,.94 .42,.20 .56,.08 .92,.10 .94,.28', '九': '.38,.95 .36,.52 .06,.04|.12,.68 .70,.71 .66,.22 .74,.08 .94,.10 .96,.28',
         '封': '.10,.90 .44,.90|.27,1.0 .27,.60|.03,.60 .52,.61|.10,.38 .44,.38|.27,.56 .27,.08|.01,.05 .52,.10|.58,.70 .99,.71|.84,.97 .84,.06 .70,.12|.64,.46 .74,.32',
         '印': '.42,.94 .22,.80 .10,.78|.12,.80 .10,.12 .46,.22|.14,.48 .44,.49|.58,.84 .92,.85 .90,.26 .76,.30|.60,.86 .58,-.04'}


def brush(b, m, P, w, rng):
    """One stroke of a wet brush: it sits down, thins as it travels, presses again, and runs dry in streaks."""
    P = spline(np.asarray(P, float), 9) if len(P) > 2 else T(P[0], P[1], 16)
    n = len(P)
    for h in range(9):
        o = (h - 4) / 4
        e = n if rng.random() < .6 else max(5, int(n * rng.uniform(.75, .98)))
        d = np.gradient(P, axis=0)
        N = np.c_[-d[:, 1], d[:, 0]] / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
        q = w * np.interp(T(0, 1, n), [0, .12, .5, .9, 1], [.72, .50, .36, .52, .30])
        _line(b, m, (P + N * (q * o * .92)[:, None])[:e], w * .19, w * .12)


def writing(b, text, at, tall, into='inlay', seed=2, down=True):
    """Signs written with it, one under another."""
    rng, m = np.random.default_rng(seed), _new(b)
    for k, ch in enumerate(text):
        o = np.asarray(at, float) + ((0, ((len(text) - 1) / 2 - k) * tall * 1.12) if down else ((k - (len(text) - 1) / 2) * tall * 1.08, 0)) - (tall * .47, tall * .5)
        for s in SIGNS[ch].split('|'):
            brush(b, m, [o + tall * np.array([float(v) for v in p.split(',')]) * (.94, 1) for p in s.split(' ')], tall * .105, rng)
    b.put(into, m.astype(np.float32) / 255)


def ofuda(b, c, w, h, into='inlay', seed=2):
    """A slip that shuts something in: a frame, a mouth over it, the seal, a tail of knots."""
    m, c = _new(b), np.asarray(c, float)
    u = lambda x, y: c + np.array([x * w / 2, y * h / 2])
    for q, t in ((.90, .030), (.80, .012)):
        P = [u(-q, -.955 + (.90 - q) * .25), u(q, -.955 + (.90 - q) * .25), u(q, .955 - (.90 - q) * .25), u(-q, .955 - (.90 - q) * .25)]
        for a, e in zip(P, P[1:] + P[:1]):
            _line(b, m, [a, e], w * t)
    for s in (1, -1):
        _line(b, m, S(u(s * .62, .70), u(s * .40, .86), u(s * .16, .78), u(0, .66)), w * .050, w * .018), _line(b, m, S(u(s * .58, -.62), u(s * .10, -.68), u(-s * .40, -.76), u(-s * .54, -.84)), w * .040, w * .016)
    for x in (-.42, 0, .42):
        _dot(b, m, u(x, .80 + (.06 if x == 0 else 0)), w * .036)
    P = [u(-.40 + .80 * t, -.90 + .045 * (k % 2)) for k, t in enumerate(T(0, 1, 9))]
    for a, e in zip(P, P[1:]):
        _line(b, m, [a, e], w * .022)
    b.put(into, m.astype(np.float32) / 255)
    writing(b, '封印', u(0, .0), h * .285, into, seed)


def ripples(b, xr, zr, size=.62, into='cut'):
    """Waves laid over each other like scales."""
    m = _new(b)
    s = size
    rows = int((zr[1] - zr[0]) / (s * .25)) + 5
    for j in range(rows):
        z = zr[1] - j * s * .25
        for k in range(-1, int((xr[1] - xr[0]) / s) + 3):
            c = (xr[0] + (k + (.5 if j % 2 else 0)) * s, z)
            _dot(b, m, c, s * .5, 0)
            for q in (.475, .33, .185):
                _dot(b, m, c, s * q, line=s * .055)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    a = m.astype(np.float32) / 255 * b.fill(box(xr, zr))
    b.put(into, a)


def two_powers(b, c, r, into='raised'):
    """Dark and light chasing each other, with fire round the outside of it."""
    m, l, o = _new(b), _new(b), _round(c, r)
    n = 14
    for k in range(n):
        a = k / n
        _poly(b, m, S(o(a - .034, .72), o(a - .018, .86), o(a + .036, .99)).tolist() + S(o(a + .036, .99), o(a + .022, .83), o(a + .040, .72)).tolist())
    _dot(b, m, c, r * .74, 0), _dot(b, m, c, r * .71), _dot(b, m, c, r * .655, 0)
    R = r * .62
    half = [np.asarray(c, float) + R * np.array([math.sin(t), math.cos(t)]) for t in T(0, math.pi, 50)]
    half += [np.asarray(c, float) + (0, -R / 2) + R / 2 * np.array([math.sin(t), math.cos(t)]) for t in T(math.pi, 0, 30)]
    half += [np.asarray(c, float) + (0, R / 2) + R / 2 * np.array([-math.sin(t), math.cos(t)]) for t in T(math.pi, 0, 30)]
    _poly(b, m, half)
    _dot(b, m, (c[0], c[1] + R / 2), R * .145, 0), _dot(b, m, (c[0], c[1] - R / 2), R * .145)
    _dark(b, m, _ring(c, r * .69))
    return lay(b, m, into)


# ================================================================ ALIEN VENDETTA
def vendetta(b, c, r, into='inlay'):
    """The badge on the staff: three wedges stacked to one point, a slot each side."""
    m, u = _new(b), _in(c, r)
    for y, w, h in ((.62, .92, .52), (.16, .62, .46), (-.26, .34, .62)):
        P = [u(-w, y), u(-w * .42, y), u(0, y - h * .52), u(w * .42, y), u(w, y), u(0, y - h - .10)]
        _poly(b, m, P)
    for s in (1, -1):
        _poly(b, m, [u(s * .98, .24), u(s * .80, .10), u(s * .40, -.58), u(s * .56, -.52)])
        _poly(b, m, [u(s * .10, .86), u(s * .92, .86), u(s * .82, .74), u(s * .10, .74)])
    b.put(into, m.astype(np.float32) / 255)


def hornet(b, xr, zr, n=5, into='inlay'):
    """Wedges in two rows that point the way it fires, worn at the tips."""
    m = _new(b)
    s = (xr[1] - xr[0]) / n
    h = zr[1] - zr[0]
    for row in (0, 1):
        z = zr[0] + h * (.27 + .46 * row)
        for k in range(n):
            x = xr[0] + k * s
            _poly(b, m, [(x + s * .08, z - h * .19), (x + s * .52, z - h * .19), (x + s * .96, z), (x + s * .52, z + h * .19), (x + s * .08, z + h * .19), (x + s * .50, z)])
    rng = np.random.default_rng(3)
    g = cv2.resize(rng.random((b.h // 10, b.w // 10)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.put(into, m.astype(np.float32) / 255 * np.clip((g - .12) * 6, 0, 1))


# ================================================================ WHITEMARE
def frost(b, c, r, seed=4, into='raised'):
    """Ice growing in from an edge: a star of six ferns, no two alike."""
    rng, m = np.random.default_rng(seed), _new(b)

    def fern(o, a, L, w, d):
        P = [np.asarray(o, float)]
        for k in range(10):
            a += rng.uniform(-.045, .045)
            P.append(P[-1] + L / 10 * np.array([math.cos(a), math.sin(a)]))
        _line(b, m, P, w, w * .35)
        if d:
            for k in range(1, 10):
                q = L * .52 * (1 - k / 11) * rng.uniform(.75, 1.1)
                for s in (1, -1):
                    fern(P[k], a + s * 1.02, q, w * .60, d - 1)
    for k in range(6):
        fern(c, k * math.pi / 3 + math.pi / 6 + rng.uniform(-.05, .05), r * rng.uniform(.86, 1.0), r * .040, 2)
    _dot(b, m, c, r * .07)
    return lay(b, m, into)


def heat(b, xr, z, tall, full=.62, into='inlay'):
    """The bar on its status plate: how hot it is, in steps, a line past which it is too hot, a flame at the end."""
    m, cut = _new(b), _new(b)
    n = 14
    s = (xr[1] - xr[0] - tall * 1.2) / n
    for k in range(n):
        x = xr[0] + k * s
        P = [(x + s * .10, z + tall * .10), (x + s * .80, z + tall * .10), (x + s * 1.02, z + tall * .90), (x + s * .32, z + tall * .90)]
        if k < n * full:
            _poly(b, m, P)
        else:
            for a, e in zip(P, P[1:] + P[:1]):
                _line(b, m, [a, e], tall * .035)
    x = xr[0] + n * .80 * s
    _line(b, cut, [(x - s * .05, z - tall * .12), (x + s * .25, z + tall * 1.12)], tall * .05)
    c = np.array([xr[1] - tall * .48, z + tall * .46])
    u = lambda a, e: c + tall * np.array([a, e])
    _poly(b, m, C(u(0, -.44), u(-.32, -.28), u(-.36, .02), u(-.20, .20), u(-.20, .42), u(-.02, .26), u(.06, .62), u(.24, .28), u(.36, .06), u(.32, -.26))), _poly(b, m, C(u(0, -.36), u(-.15, -.24), u(-.10, -.02), u(.03, .14), u(.10, -.04), u(.16, -.22)), 0)
    b.put(into, m.astype(np.float32) / 255), b.put('cut', cut.astype(np.float32) / 255)
    b.border(box((xr[0] - tall * .16, xr[1] + tall * .16), (z - tall * .24, z + tall * 1.24)), back=tall * .06, w=tall * .06, into='raised')


# ================================================================ one each for the other four
def spent(b, c, r, into='raised'):
    """Doom II: six chambers of the big gun, from the front, and brass falling away under it."""
    m, l, o = _new(b), _new(b), _round((c[0], c[1] + r * .22), r * .74)
    q = (c[0], c[1] + r * .22)
    R = r * .74
    for k in range(6):
        _dot(b, m, o((k + .5) / 6, .62), R * .37)
    _dot(b, m, q, R * .52)
    _dot(b, m, q, R * .98, line=R * .10)
    for k in range(6):
        _dot(b, m, o((k + .5) / 6, .62), R * .235, 0), _dot(b, m, o((k + .5) / 6, .62), R * .235, line=R * .03)
        a = k / 6
        _line(b, m, [o(a, .80), o(a, .95)], R * .13)
    _dot(b, m, q, R * .16, 0), _dot(b, m, q, R * .09)
    for x, z, t in ((-.62, -.70, 24), (-.28, -.84, -38), (.10, -.72, 65), (.46, -.88, 8), (.78, -.66, -55)):
        a = math.radians(t)
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        p = np.asarray(c, float) + r * np.array([x, z])
        f = lambda s, w: p + r * (d * s + n * w)
        _poly(b, m, [f(-.13, -.048), f(.09, -.048), f(.12, -.034), f(.15, -.034), f(.15, .034), f(.12, .034), f(.09, .048), f(-.13, .048)]), _line(b, l, [f(-.105, -.05), f(-.105, .05)], r * .014)
    _done(b, m, l, into)


def pellets(b, c, r, into='inlay'):
    """TNT: where every shot of the tactical gun goes: a six-sided net, ringed and measured. Nothing about it is luck."""
    m, u = _new(b), _in(c, r)
    for q in (.98, .66, .34):
        P = [u(q * math.sin(k * math.pi / 3), q * math.cos(k * math.pi / 3)) for k in range(6)]
        for a, e in zip(P, P[1:] + P[:1]):
            _line(b, m, [a, e], r * .018)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i + j) <= 2:
                p = np.array([(i + j / 2) * .33, j * .286])
                _dot(b, m, u(*p), r * (.060 if (i, j) != (0, 0) else .085))
                if max(abs(i), abs(j), abs(i + j)) == 2:
                    _dot(b, m, u(*p), r * .098, line=r * .014)
    for k in range(4):
        a = k * math.pi / 2
        _line(b, m, [u(1.0 * math.cos(a), 1.0 * math.sin(a)), u(.82 * math.cos(a), .82 * math.sin(a))], r * .022)
        for q in range(1, 5):
            x = .82 + .036 * q
            _line(b, m, [u(x * math.cos(a) - .03 * math.sin(a), x * math.sin(a) + .03 * math.cos(a)), u(x * math.cos(a) + .03 * math.sin(a), x * math.sin(a) - .03 * math.cos(a))], r * .012)
    b.put(into, m.astype(np.float32) / 255)


def x_spark(b, c, r, seed=9, into='inlay'):
    """Back to Saturn X: four bolts out of one white point, crossing a ringed planet's edge."""
    rng, m, g = np.random.default_rng(seed), _new(b), _new(b)

    def bolt(p, a, L, w, d):
        P = [np.asarray(p, float)]
        n = 9
        for k in range(n):
            q = a + rng.uniform(-.62, .62)
            P.append(P[-1] + L / n * np.array([math.cos(q), math.sin(q)]))
            if d and rng.random() < .5:
                bolt(P[-1], a + rng.choice([-1, 1]) * rng.uniform(.5, 1.0), L * rng.uniform(.25, .42), w * .5, d - 1)
        for k in range(n):
            _line(b, m, [P[k], P[k + 1]], w * (1 - k / n * .75), w * (1 - (k + 1) / n * .75))
    for k, L in ((0, 1.05), (1, 1.0), (2, 1.05), (3, .95)):
        bolt(c, math.radians(35 + 90 * k + (10 if k % 2 else 0)), r * L, r * .085, 2)
    _dot(b, m, c, r * .13)
    e = lambda t, q: (c[0] + r * q * (.80 * math.cos(t) * math.cos(-.35) - .22 * math.sin(t) * math.sin(-.35)), c[1] + r * q * (.80 * math.cos(t) * math.sin(-.35) + .22 * math.sin(t) * math.cos(-.35)))
    for q in (1.0, 1.12, 1.20):
        _line(b, g, [e(t, q) for t in T(0, 2 * math.pi, 100)], r * (.030 if q == 1.12 else .014))
    b.put(into, m.astype(np.float32) / 255), b.put('raised', g.astype(np.float32) / 255 * (1 - m.astype(np.float32) / 255))


def hammerite(b, c, r, into='raised'):
    """Hellbound: struck into the hammer's face so that whoever it lands on keeps it: an anvil's cross of wedges in a ring of rivets."""
    m, o = _new(b), _round(c, r)
    u = _in(c, r)
    P = [o((k + .5) / 8, 1.0 / math.cos(math.pi / 8) * .97) for k in range(8)]
    _poly(b, m, P), _poly(b, m, [o((k + .5) / 8, 1.0 / math.cos(math.pi / 8) * .86) for k in range(8)], 0)
    for k in range(8):
        _dot(b, m, o(k / 8, .915), r * .045, 0)
    for k in range(4):
        a = k / 4
        _poly(b, m, [o(a, .10), o(a - .052, .72), o(a - .022, .60), o(a, .80), o(a + .022, .60), o(a + .052, .72)])
        a += .125
        _poly(b, m, [o(a - .06, .22), o(a, .64), o(a + .06, .22), o(a, .14)])
    _dot(b, m, c, r * .17, 0), _dot(b, m, c, r * .13)
    _dark(b, m, [o((k + .5) / 8, 1.0 / math.cos(math.pi / 8) * .86) for k in range(8)])
    return lay(b, m, into)


_f, _p = dict(proud='own'), lambda gold, **k: dict(dict(paint=True, gold=gold), **k)
_l = lambda gold, wake, **k: dict(dict(gold=gold, wake=wake, power=5.0), **k)
W = (-1.75, 1.75)
# name: (how it is drawn, what on, blood, how it is cut)
SHEET = dict(overgrowth=(lambda b: overgrowth(b, W, (-1.1, 1.1)), 'jungle_steel', 0, dict(proud=(.050, .125, .018), polish=.95)), dead_number=(lambda b: dead_number(b, (0, .35), 1.35), 'wet_camo', 0, _p((.62, .60, .52))),
             star_road=(lambda b: (star_road(b, W, .12, 1.5), star_road(b, W, -1.5, 1.1)), 'idol_blue', 0, _f), star_words=(lambda b: star_words(b, W, (-1.4, 1.5), .62), 'star_black', 0, _l((.30, .72, .06), (.22, .85, .03))), star_sun=(lambda b: star_sun(b, (0, .12), 1.65), 'trooper_shell', 0, _p((1.0, .20, .16))),
             ofuda=(lambda b: ofuda(b, (0, 0), 2.1, 3.6), 'seal_paper', 0, _p((.46, .012, .010))), ripples=(lambda b: ripples(b, W, W, .95), 'shrine_lacquer', 0, {}), two_powers=(lambda b: two_powers(b, (0, 0), 1.72), 'shrine_lacquer', 0, dict(proud=(.78, .74, .66), polish=.95)), numbers=(lambda b: writing(b, '七九三', (0, 0), 1.12), 'amber_plate', 0, _p((.020, .014, .010))),
             vendetta=(lambda b: vendetta(b, (0, .05), 1.55), 'vendetta_black', 0, _p((.50, .36, .016))), hornet=(lambda b: hornet(b, W, (-1.0, 1.0)), 'vendetta_black', 0, _p((.50, .36, .016))),
             frost=(lambda b: frost(b, (0, 0), 1.75), 'thermo_orange', 0, dict(proud=(.86, .93, .97), polish=.95)), heat=(lambda b: heat(b, (-1.45, 1.45), -.35, .72), 'frost_plate', 0, _l((1.0, .26, .015), (1.0, .22, .02), paint=True)),
             spent=(lambda b: spent(b, (0, 0), 1.7), 'earth_chrome', 0, dict(proud=(.72, .73, .76), polish=.6, ground=(.006, .006, .007))), pellets=(lambda b: pellets(b, (0, 0), 1.7), 'lab_rubber', 0, _p((.42, .44, .46))), x_spark=(lambda b: x_spark(b, (0, 0), 1.6), 'saturn_silver', 0, _l((.030, .16, .85), (.22, .46, 1.0), paint=True)), hammerite=(lambda b: hammerite(b, (0, 0), 1.7), 'pit_iron', 0, _f))
