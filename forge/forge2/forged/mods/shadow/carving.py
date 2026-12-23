"""What Shadow Warrior's world carves, paints, stencils and brushes on things. Drawn new; docs/mods/shadow/KIT.md says which wall each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r, turn=0.0):
    c, k, s = np.asarray(c, float), math.cos(turn), math.sin(turn)
    return lambda x, y: c + r * np.array([x * k - y * s, x * s + y * k])


def _ring(c, r, n=90):
    return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _both(b, m, l, into):
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)
    return a


# ---- crests, round
def tomoe(b, c, r, into='raised', n=3, rim=True, turn=0.0):
    """Commas chasing each other round a ring, each with an eye. On its cloths, its roof ends, its doors."""
    m = _new(b)
    if rim:
        _dot(b, m, c, r), _dot(b, m, c, r * .89, 0)
    for k in range(n):
        u = _in(c, r, turn + 2 * math.pi * k / n)
        a = np.linspace(0, 1, 40)
        P = np.array([u((.40 + .385 * t ** .85) * math.cos(1.35 - 1.72 * t), (.40 + .385 * t ** .85) * math.sin(1.35 - 1.72 * t)) for t in a])
        _line(b, m, P, r * np.interp(a, [0, .12, .35, .75, 1], [.46, .42, .25, .10, .02]))
        _dot(b, m, P[0], r * .235)
    for k in range(n):
        u = _in(c, r, turn + 2 * math.pi * k / n)
        _dot(b, m, u(.40 * math.cos(1.35), .40 * math.sin(1.35)), r * .085, 0)
    return lay(b, m, into)


def serpents(b, c, r, into='raised'):
    """Dark and light, but what divides them is a serpent: its head over one, its tail under the other, and each half has its eye."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _dot(b, m, c, r), _dot(b, m, c, r * .90, 0)
    t = np.linspace(0, 1, 90)
    P = np.array([u(.40 * math.sin(2 * math.pi * q) * (1 - .10 * q), .80 - 1.58 * q) for q in t])
    w = r * np.interp(t, [0, .05, .12, .5, .85, 1], [.10, .24, .19, .25, .13, .02])
    back = np.linspace(math.pi / 2, -math.pi / 2, 50)
    _poly(b, m, [u(.84 * math.cos(a), .84 * math.sin(a)) for a in back] + P[::-1].tolist())
    keep = _new(b)
    b.stroke(P, w * 1.42, None, keep)
    m = np.minimum(m, 255 - keep)
    _line(b, m, P, w)
    T = np.gradient(P, axis=0)
    N = np.c_[-T[:, 1], T[:, 0]] / np.linalg.norm(T, axis=1)[:, None]
    for i in range(12, 84, 3):                                 # scales across its back
        _line(b, l, S(P[i] - N[i] * w[i] * .46, P[i] + T[i] * .9, P[i] + N[i] * w[i] * .46), r * .018)
    h = P[4]
    for s in (1, -1):
        _dot(b, l, h + np.array([s * .055, .02]) * r, r * .032)
        _line(b, m, S(h + np.array([s * .08, .08]) * r, h + np.array([s * .20, .11]) * r, h + np.array([s * .27, .03]) * r), r * .045, r * .012)
    _dot(b, m, u(.44, -.36), r * .13, 0), _dot(b, m, u(-.44, .36), r * .13)
    return _both(b, m, l, into)


def bagua(b, c, r, into='raised'):
    """Eight marks of three bars each, whole or broken, round a square stood on its corner: the red panel's sign."""
    m = _new(b)
    c = np.asarray(c, float)
    _dot(b, m, c, r), _dot(b, m, c, r * .93, 0)
    for k in range(8):
        a = math.pi * k / 4 + math.pi / 2
        o, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        for j in range(3):
            q, w = .52 + .125 * j, .185 + .045 * j
            for s0, s1 in (((-1, 1),) if (k >> j) & 1 else ((-1, -.20), (.20, 1))):
                _line(b, m, [c + r * (o * q + t * w * s0), c + r * (o * q + t * w * s1)], r * .070)
    _poly(b, m, [c + r * np.array(p) for p in ((0, .36), (.36, 0), (0, -.36), (-.36, 0))])
    _poly(b, m, [c + r * np.array(p) for p in ((0, .25), (.25, 0), (0, -.25), (-.25, 0))], 0)
    _dot(b, m, c, r * .10)
    return lay(b, m, into)


def plum(b, c, r, into='raised', rim=True):
    """Five petals and their threads, in a ring: over its doors and lattices."""
    m, l, u = _new(b), _new(b), _in(c, r)
    if rim:
        _dot(b, m, c, r), _dot(b, m, c, r * .90, 0)
    for k in range(5):
        a = math.pi / 2 + 2 * math.pi * k / 5
        f = lambda q, d: u(q * math.cos(a + d), q * math.sin(a + d))
        _poly(b, m, C(f(.17, 0), f(.42, -.50), f(.68, -.42), f(.77, -.14), f(.72, 0), f(.77, .14), f(.68, .42), f(.42, .50)))
        for d in (-.22, 0, .22):
            _line(b, l, [f(.20, d * .8), f(.52, d)], r * .020), _dot(b, l, f(.56, d), r * .032)
    for k in range(5):
        a = math.pi / 2 + 2 * math.pi * (k + .5) / 5
        _line(b, m, [u(.15 * math.cos(a), .15 * math.sin(a)), u(.74 * math.cos(a), .74 * math.sin(a))], r * .045, on=0)
    _dot(b, m, c, r * .17, 0), _dot(b, m, c, r * .12)
    return _both(b, m, l, into)


# ---- borders and grounds
def hooks(b, xr, z, tall, into='raised'):
    """The blue and gold band round its halls: square hooks that lock into the ones across from them, a rail above and below."""
    n = max(1, int(round((xr[1] - xr[0]) / (tall * 1.15))))
    s, m, w = (xr[1] - xr[0]) / n, _new(b), tall * .095
    for y in (.05, .95):
        _line(b, m, [(xr[0], z + y * tall), (xr[1], z + y * tall)], w)
    for k in range(n):
        at = lambda x, y: (xr[0] + (k + x) * s, z + y * tall)
        for P in ([(.02, .05), (.02, .74), (.44, .74), (.44, .42), (.24, .42)], [(.98 - .02, .95), (.96, .26), (.54, .26), (.54, .58), (.74, .58)]):
            for p, q in zip(P, P[1:]):
                _line(b, m, [at(*p), at(*q)], w)
    return lay(b, m, into, box(xr, (z - .02 * tall, z + 1.02 * tall)) if into == 'raised' else None, mat=False)


def seas(b, xr, zr, size=.62, into='cut'):
    """Wave behind wave, each three rings deep: for a grip or a whole side."""
    m = _new(b)
    row = 0
    z = zr[1] + size * .2
    while z > zr[0] - size:
        x = xr[0] - size + (row % 2) * size
        while x < xr[1] + size * 2:
            _dot(b, m, (x, z), size * 1.02, 0)
            for q in (.95, .68, .41):
                _dot(b, m, (x, z), size * q, line=size * .085)
            _dot(b, m, (x, z), size * .13)
            x += size * 2
        z -= size * .5
        row += 1
    d = np.clip(b.inside(box(xr, zr)) * b.k / 2, 0, 1)
    b.put(into, m.astype(np.float32) / 255 * d)


def bamboo(b, xr, zr, into='raised', n=4, seed=3):
    """Canes, their joints, and leaves in threes. A screen's picture."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    W, H = xr[1] - xr[0], zr[1] - zr[0]
    for k in range(n):
        x, lean = xr[0] + W * (k + .5) / n + rng.uniform(-.03, .03) * W, rng.uniform(-.035, .035) * W
        w = W * .052 * rng.uniform(.8, 1.25)
        joints = np.sort(np.r_[0, np.cumsum(rng.uniform(.17, .27, 6))]) + rng.uniform(-.12, 0)
        f = lambda t: np.array([x + lean * (t - .5) + .012 * W * math.sin(5 * t + k), zr[0] + H * t])
        for p, q in zip(joints, joints[1:]):
            t = np.linspace(p + .008, q - .008, 12)
            _line(b, m, [f(v) for v in t if v < 1.05], [w * (1 + .28 * abs(2 * i / 11 - 1) ** 6) for i, v in enumerate(t) if v < 1.05]) if p < 1 else None
            if 0 < q < 1:
                for s in ((1, -1) if rng.random() < .45 else ((1,) if rng.random() < .5 else (-1,))):
                    o = f(q)
                    e = o + np.array([s * W * .06, H * .05])
                    _line(b, m, [o, e], w * .28, w * .16)
                    for a in (.35, -.25, -.85):
                        a += rng.uniform(-.2, .2)
                        L = W * rng.uniform(.10, .15)
                        d, nn = np.array([s * math.cos(a), math.sin(a)]), np.array([-math.sin(a), s * math.cos(a)])
                        _poly(b, m, C(e, e + d * L * .35 + nn * L * .10, e + d * L, e + d * L * .35 - nn * L * .10))
                        _line(b, l, [e + d * L * .08, e + d * L * .85], W * .004)
    d = np.clip(b.inside(box(xr, zr)) * b.k / 2, 0, 1)
    a = m.astype(np.float32) / 255 * d
    b.put(into, a), b.put('cut', l.astype(np.float32) / 255 * a)


def dragon(b, P, r, into='raised'):
    """A long one laid along a line, tail first: back fins all the way, a pale ribbed belly, claws at the bends, whiskers. r: half as thick as it is."""
    m, l = _new(b), _new(b)
    P = spline(P, 24)
    n = len(P)
    t = np.linspace(0, 1, n)
    w = 2 * r * np.interp(t, [0, .10, .35, .75, .93, 1], [.06, .38, .85, 1.0, .72, .62])
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for q in np.arange(r * .6, L[-1] - r * 1.2, r * .85):     # fins, leaning back
        i = int(np.searchsorted(L, q))
        h = w[i] * .62
        _poly(b, m, S(P[i] + N[i] * w[i] * .36 - T[i] * h * .1, P[i] + N[i] * (w[i] * .5 + h * .55) - T[i] * h * .35, P[i] + N[i] * (w[i] * .5 + h) - T[i] * h * 1.05).tolist() + S(P[i] + N[i] * (w[i] * .5 + h) - T[i] * h * 1.05, P[i] + N[i] * (w[i] * .5 + h * .35) + T[i] * h * .25, P[i] + N[i] * w[i] * .36 + T[i] * h * .75).tolist())
    _line(b, m, P, w)
    _line(b, l, [P[i] - N[i] * w[i] * .16 for i in range(int(n * .08), int(n * .95))], r * .06)                 # where the belly starts
    for q in np.arange(r * 1.0, L[-1] - r * .7, r * .26):
        i = int(np.searchsorted(L, q))
        _line(b, l, S(P[i] - N[i] * w[i] * .16, P[i] - N[i] * w[i] * .34 + T[i] * r * .05, P[i] - N[i] * w[i] * .50), r * .045)
        if int(round(q / (r * .26))) % 2:
            for f in (.04, .24):
                c = P[i] + N[i] * w[i] * f
                _line(b, l, S(c - N[i] * w[i] * .10 - T[i] * r * .08, c + T[i] * r * .15, c + N[i] * w[i] * .10 - T[i] * r * .08), r * .045)
    for f, s in ((.36, -1), (.68, -1)):                         # its feet
        i = int(n * f)
        o = P[i] - N[i] * w[i] * .30
        k = o - N[i] * r * 1.15 + T[i] * r * .75
        e = k - N[i] * r * .55 - T[i] * r * .35
        _line(b, m, S(o, (o + k) / 2 - T[i] * r * .2, k, e), r * .62, r * .30)
        for a in (-.9, -.2, .5):
            d = -N[i] * math.cos(a) + T[i] * math.sin(a)
            _line(b, m, S(e, e + d * r * .45, e + d * r * .75 + T[i] * r * .10), r * .24, r * .03)
    o, x, y = P[-1], T[-1], N[-1]
    h = lambda a, c: o + r * (x * a + y * c)
    _poly(b, m, C(h(-.5, .75), h(.15, .98), h(.75, .72), h(1.35, .62), h(1.95, .50), h(2.05, .18), h(1.45, .10), h(.85, -.02), h(.35, -.55), h(-.4, -.75)))     # its head
    _poly(b, m, C(h(.15, -.45), h(.75, -.40), h(1.35, -.34), h(1.72, -.26), h(1.62, -.55), h(.95, -.82), h(.15, -.85)))                    # and its jaw
    for q in np.arange(.75, 1.75, .24):
        _poly(b, m, [h(q, -.02 + .08 * (q - .7)), h(q + .10, -.27), h(q + .19, .0 + .08 * (q - .7))])
    _line(b, m, S(h(-.1, .85), h(-.85, 1.30), h(-1.55, 1.25), h(-2.0, 1.55)), r * .30, r * .05)                                     # horn
    _line(b, m, S(h(-.45, .70), h(-1.1, .85), h(-1.7, .70)), r * .22, r * .04)
    for e in (.62, .30):
        _line(b, m, S(h(1.85, .45), h(2.35, .30 + e), h(2.75, .1 + e), h(3.05, .55 + e * .8)), r * .10, r * .03)
    _line(b, m, S(h(.3, -.75), h(-.05, -1.25), h(-.55, -1.35)), r * .20, r * .03)
    _dot(b, l, h(.62, .48), r * .13), _line(b, l, S(h(.30, .55), h(.62, .72), h(1.0, .52)), r * .07), _dot(b, l, h(1.75, .36), r * .07)
    return _both(b, m, l, into)


def carp(b, c, r, into='raised', turn=0.0, bend=1):
    """One koi from above, turning."""
    m, l, u = _new(b), _new(b), _in(c, r, turn)
    t = np.linspace(0, 1, 40)
    P = np.array([u(-.92 + 1.75 * q, bend * .30 * math.sin(2.6 * q)) for q in t])
    w = r * np.interp(t, [0, .12, .45, .75, .92, 1], [.05, .13, .42, .50, .36, .16])
    T = np.gradient(P, axis=0)
    N = np.c_[-T[:, 1], T[:, 0]] / np.linalg.norm(T, axis=1)[:, None]
    T /= np.linalg.norm(T, axis=1)[:, None]
    o = P[2]
    for s in (1, -1):                                         # tail and the four fins, each a veil with rays
        for a, d, L, spread in ((o, -T[2] + N[2] * s * .55, .55, .30), (P[28], -T[28] * .55 + N[28] * s, .46, .26), (P[15], -T[15] * .8 + N[15] * s, .28, .14)):
            d = d / np.linalg.norm(d)
            n = np.array([-d[1], d[0]])
            _poly(b, m, C(a, a + r * (d * L * .55 + n * spread * .8), a + r * (d * L + n * spread * .75), a + r * (d * L * .86), a + r * (d * L * .98 - n * spread * .6), a + r * (d * L * .5 - n * spread * .5)))
            for k in (-.45, 0, .5):
                _line(b, l, [a + r * d * L * .25, a + r * (d * L * .82 + n * spread * k)], r * .014)
    _line(b, m, P, w)
    for i in range(6, 30, 2):
        for f in (np.array([-.34, 0, .34]) if (i // 2) % 2 else np.array([-.17, .17])):
            q = P[i] + N[i] * w[i] * f
            _line(b, l, S(q - N[i] * w[i] * .13 - T[i] * r * .035, q + T[i] * r * .045, q + N[i] * w[i] * .13 - T[i] * r * .035), r * .016)
    _line(b, l, S(P[31] - N[31] * w[31] * .46, P[32] + T[32] * r * .05, P[31] + N[31] * w[31] * .46), r * .025)
    for s in (1, -1):
        _dot(b, l, P[35] + N[35] * s * w[35] * .34, r * .035), _line(b, m, S(P[38] + N[38] * s * r * .05, P[38] + T[38] * r * .10 + N[38] * s * r * .14, P[38] + T[38] * r * .06 + N[38] * s * r * .22), r * .025, r * .008)
    return _both(b, m, l, into)


def pond(b, c, r, into='raised'):
    """Two koi, nose to tail."""
    for k in (0, 1):
        o = np.asarray(c, float) + (0, r * (.52 if k else -.52))
        carp(b, o, r * .78, into, math.pi * k - .12, 1)


def snarl(b, c, r, into='raised'):
    """The face over the stone doors: all brow and teeth."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(0, .62), u(-.42, .74), u(-.90, 1.0), u(-.80, .52), u(-.78, .08), u(-.62, -.42), u(-.36, -.82), u(0, -.96), u(.36, -.82), u(.62, -.42), u(.78, .08), u(.80, .52), u(.90, 1.0), u(.42, .74)))
    for s in (1, -1):
        _poly(b, m, C(u(s * .14, .16), u(s * .34, .34), u(s * .62, .42), u(s * .58, .20), u(s * .34, .08)), 0), _dot(b, m, u(s * .40, .24), r * .065)
        _line(b, l, S(u(s * .05, .30), u(s * .26, .52), u(s * .62, .66), u(s * .80, .82)), r * .055, r * .02), _line(b, l, S(u(s * .02, .42), u(s * .22, .64), u(s * .50, .80)), r * .035, r * .012)
        _line(b, l, S(u(s * .20, -.10), u(s * .46, -.10), u(s * .60, -.34), u(s * .50, -.62)), r * .045, r * .015), _line(b, l, S(u(s * .62, .02), u(s * .66, -.12), u(s * .60, -.24)), r * .03)
        _poly(b, m, C(u(s * .04, -.10), u(s * .13, -.02), u(s * .17, -.12), u(s * .08, -.16)), 0)
    _poly(b, m, C(u(-.44, -.28), u(0, -.20), u(.44, -.28), u(.36, -.60), u(0, -.76), u(-.36, -.60)), 0)
    for x, h in ((-.33, .30), (-.20, .13), (-.07, .12), (.07, .12), (.20, .13), (.33, .30)):
        _poly(b, m, [u(x - .062, -.20), u(x + .062, -.20), u(x * 1.02, -.27 - h)])
        _poly(b, m, [u(x * .86 - .055, -.74 + .12 * abs(x)), u(x * .86 + .055, -.74 + .12 * abs(x)), u(x * .88, -.60 + (.05 if abs(x) > .3 else 0))])
    return _both(b, m, l, into)


# ---- painted, brushed, stencilled: decals. engraved(..., paint=True, gold=INK)
INK, SEAL, HAZARD, WHITE = (.010, .009, .010), (.52, .020, .012), (.70, .32, .018), (.66, .64, .58)
# ordinary words, stroke by stroke as they are written, on a square of 100 (up is up)
WORDS = dict(fire=[[(22, 66), (30, 52), (34, 42)], [(80, 70), (72, 56), (62, 46)], [(50, 92), (50, 60), (42, 34), (14, 6)], [(50, 58), (60, 34), (88, 8)]],
             strength=[[(16, 66), (60, 70), (82, 68), (80, 36), (72, 10), (58, 14)], [(46, 94), (44, 60), (34, 28), (10, 4)]],
             blade=[[(16, 82), (58, 86), (82, 84), (80, 44), (72, 10), (56, 16)], [(46, 84), (42, 50), (30, 24), (8, 6)]],
             death=[[(8, 90), (50, 92), (94, 92)], [(40, 90), (30, 66), (10, 46)], [(32, 72), (52, 74), (46, 46), (30, 20), (10, 6)], [(28, 54), (38, 48), (42, 40)], [(86, 68), (74, 56), (62, 50)], [(64, 82), (62, 40), (64, 16), (78, 10), (92, 14), (92, 28)]],
             endure=[[(24, 88), (56, 92), (76, 90), (72, 66), (66, 52), (54, 54)], [(48, 90), (42, 68), (16, 48)], [(30, 74), (38, 68), (42, 62)], [(14, 30), (12, 18), (8, 8)], [(30, 34), (32, 12), (44, 4), (66, 4), (76, 10), (76, 24)], [(46, 40), (54, 34), (58, 26)], [(80, 38), (88, 30), (92, 20)]])


def brush(b, word, at, tall, into='inlay', seed=4, dry=.5):
    """One word with a wide brush: fat where it lands, dry where it leaves. word: fire, strength, blade, death, endure."""
    rng, m, hair = np.random.default_rng(seed), _new(b), _new(b)
    at = np.asarray(at, float)
    for st in WORDS[word]:
        P = at + (spline(np.array(st, float), 12) / 100 - .5) * tall
        n = len(P)
        L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
        t = np.linspace(0, 1, n)
        w = tall * .125 * np.interp(t, [0, .06, .25, .7, 1], [.75, 1.15, .85, .80, .22 if L > tall * .5 else .62]) * (1 + .06 * np.sin(17 * t + rng.uniform(0, 6)))
        _line(b, m, P, w)
        T = np.gradient(P, axis=0)
        N = np.c_[-T[:, 1], T[:, 0]] / np.maximum(np.linalg.norm(T, axis=1), 1e-6)[:, None]
        if L > tall * .5:                                      # where the hairs part
            for _ in range(5):
                k, a = rng.uniform(-.42, .42), int(n * rng.uniform(.35, .65))
                _line(b, hair, P[a:] + N[a:] * (w[a:] * k)[:, None], tall * .003, tall * .016 * dry)
    y, x = np.mgrid[0:b.h, 0:b.w]
    g = cv2.resize(rng.random((max(4, b.h // 5), max(4, b.w // 5))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    a = m.astype(np.float32) / 255 * (1 - hair.astype(np.float32) / 255) * np.clip((g - .02) * 12, .35, 1)
    b.put(into, a)


def seal(b, word, at, size, into='inlay', seed=6):
    """The maker's stamp beside it: a red square, the word left out of it, worn."""
    rng, m, q = np.random.default_rng(seed), _new(b), _new(b)
    x, y = at
    h = size / 2
    _poly(b, m, spline([(x - h, y - h * .92), (x, y - h), (x + h * .96, y - h), (x + h, y), (x + h, y + h * .95), (x, y + h), (x - h, y + h), (x - h * .98, y)], 3, closed=True))
    for st in WORDS[word]:
        _line(b, q, np.array([x, y]) + (spline(np.array(st, float), 8) / 100 - .5) * size * .74, size * .085)
    g = cv2.resize(rng.random((max(4, b.h // 6), max(4, b.w // 6))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.put(into, (m.astype(np.float32) - np.minimum(m, q)) / 255 * np.clip((g - .12) * 8, .15, 1))


def stencil(b, lines, at, cap, into='inlay', bars=True, seed=9):
    """A crate's or a crane's lettering, sprayed through card: bridges across the letters, worn off in patches, warning bars over and under."""
    rng = np.random.default_rng(seed)
    q = type(b)((b.x0, b.x1), (b.z0, b.z1), b.k)
    n, wide = len(lines), 0
    for i, t in enumerate(lines):
        wide = max(wide, q.words(t, (at[0], at[1] + ((n - 1) / 2 - i) * cap * 1.45), cap, 'inlay', kind='plain'))
    a = q.inlay
    y = np.mgrid[0:b.h, 0:b.w][0] / b.k + b.z0
    for i in range(n):                                         # the card holds the letters' middles in
        z = at[1] + ((n - 1) / 2 - i) * cap * 1.45
        a = a * (np.abs(y - z) > cap * .045)
    if bars:
        m = _new(b)
        for z in (at[1] + (n / 2) * cap * 1.45 + cap * .22, at[1] - (n / 2) * cap * 1.45 - cap * .22):
            w, h = wide / 2, cap * .20
            for x in np.arange(-w, w - h, h * 2.4):
                _poly(b, m, [(at[0] + x, z - h), (at[0] + x + h * 1.2, z - h), (at[0] + x + h * 2.2, z + h), (at[0] + x + h, z + h)])
        a = np.maximum(a, m.astype(np.float32) / 255)
    big = cv2.resize(rng.random((max(4, b.h // 40), max(4, b.w // 40))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    fine = cv2.resize(rng.random((max(4, b.h // 4), max(4, b.w // 4))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.put(into, (a * np.clip((big * .55 + fine * .45 - .20) * 9, 0, 1)).astype(np.float32))


def cut_spray(b, at, long, turn=25.0, into='inlay', seed=3):
    """What a sword throws: one thin arc, breaking into drops along it, all flying the same way."""
    rng, m = np.random.default_rng(seed), _new(b)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    f = lambda t, o=0.0: np.array(at) + long * np.array([(t - .5) * c - (.42 * math.sin(math.pi * t) - .21 + o) * s, (t - .5) * s + (.42 * math.sin(math.pi * t) - .21 + o) * c])
    t = np.linspace(.02, .62, 50)
    _line(b, m, [f(q) for q in t], long * .036 * np.interp(t, [.02, .15, .45, .62], [.15, 1, .75, .1]) * (1 + .5 * np.sin(t * 60) * rng.uniform(.5, 1, 50)))
    for _ in range(90):
        q = rng.uniform(.08, 1.05)
        o = abs(rng.normal(0, .035 + .05 * q)) * rng.choice([1, 1, -.4])
        w, L = long * rng.uniform(.003, .015) * (1.3 - .5 * q), rng.uniform(.01, .05)
        _line(b, m, [f(q, o), f(q + L, o + L * .3)], w * 1.7, w * .5), _dot(b, m, f(q, o), w * .95)
    b.put(into, m.astype(np.float32) / 255)


_f = dict(proud='own')
W = (-1.75, 1.75)


def _kakejiku(b):
    brush(b, 'endure', (-.1, .25), 2.7), seal(b, 'fire', (1.25, -1.35), .62)


# name: (how it is drawn, what on, blood thrown at it 0..1 (blood's; none here), how it is cut)
SHEET = dict(tomoe=(lambda b: tomoe(b, (0, 0), 1.7), 'indigo', 0, dict(proud=(.55, .60, .70))), serpents=(lambda b: serpents(b, (0, 0), 1.75), 'temple_bronze', 0, dict(proud=(.95, .60, .20), polish=.9, stand=.10)), bagua=(lambda b: bagua(b, (0, 0), 1.75), 'shrine_boards', 0, dict(proud=(.95, .60, .18), polish=.9)), plum=(lambda b: plum(b, (0, 0), 1.7), 'shrine_boards', 0, dict(proud=(.90, .56, .16), polish=.92, stand=.08)),
             hooks=(lambda b: (hooks(b, W, .35, 1.1), hooks(b, W, -1.45, 1.1)), 'dojo_stone', 0, dict(proud=(.90, .56, .15), polish=.95)), seas=(lambda b: seas(b, W, W, into='inlay'), 'indigo', 0, dict(paint=True, gold=WHITE)), bamboo=(lambda b: bamboo(b, W, W), 'shrine_boards', 0, dict(proud=(.030, .016, .012), polish=.95)),
             dragon=(lambda b: dragon(b, [(-1.75, -.75), (-1.25, -.15), (-.75, -.70), (-.15, -.95), (.10, -.20), (-.35, .55), (.10, 1.15), (.62, .80), (.92, .62)], .27), 'riot_steel', 0, dict(proud=(.95, .55, .14), polish=.95)), pond=(lambda b: pond(b, (0, 0), 1.75), 'riot_steel', 0, dict(proud=(.86, .60, .30), polish=.85)),
             snarl=(lambda b: snarl(b, (0, 0), 1.65), 'dojo_stone', 0, dict(proud=(.56, .48, .37), polish=.7, stand=.16)), word=(_kakejiku, 'straw_lantern', 0, dict(paint=True, gold=INK)), stencil=(lambda b: stencil(b, ['C4', 'DANGER'], (0, 0), .55), 'riot_steel', 0, dict(paint=True, gold=HAZARD)),
             cut_spray=(lambda b: cut_spray(b, (0, 0), 3.4), 'dojo_stone', 0, dict(paint=True, gold=(.30, .006, .004))))
