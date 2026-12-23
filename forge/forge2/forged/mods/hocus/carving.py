"""What a wizard cuts in gold, draws on floors and burns into walls by mistake. Drawn new; docs/mods/hocus/KIT.md says which picture each came from."""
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
TAU = 2 * math.pi


def lay(b, m, into='raised', field=None, **k):
    """kit/carving's, but what is outside the field is left alone (it comes out half sunk there)."""
    g, r = b.ground.copy(), b.raised.copy()
    a = _lay(b, m, into, field, **k)
    if field is not None:
        f = b.fill(field) > .5
        b.ground, b.raised = np.where(f, b.ground, g), np.where(f, b.raised, r)
    return a


def _in(c, r, turn=0.0):
    c = np.asarray(c, float)
    a, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda x, y: c + r * np.array([x * a - y * s, x * s + y * a])


def _fine(b, l, a):
    b.put('cut', l.astype(np.float32) / 255 * a)


# ---- the letters on the wand. Pictures of sounds: a hook, a drop, a slash. They spell nothing in any language
SIGILS = [
    [('c', (.10, .62), (.50, .78), (.88, .60)), ('c', (.50, .78), (.55, .40), (.20, .05)), ('d', (.80, .22), .075)],
    [('c', (.16, .92), (.10, .35), (.55, .08), (.90, .34)), ('d', (.55, .62), .085)],
    [('c', (.12, .85), (.66, .80), (.52, .46), (.20, .42)), ('c', (.36, .43), (.86, .34), (.70, .02))],
    [('c', (.50, .98), (.50, .02)), ('c', (.14, .66), (.50, .40), (.88, .72)), ('d', (.18, .20), .07), ('d', (.82, .20), .07)],
    [('c', (.86, .84), (.30, .94), (.12, .50), (.40, .10), (.86, .26)), ('c', (.44, .54), (.72, .58), (.92, .48))],
    [('c', (.10, .10), (.36, .90), (.58, .30), (.90, .92)), ('d', (.86, .22), .085)],
    [('c', (.18, .94), (.82, .74), (.20, .46), (.84, .26), (.24, .02))],
    [('c', (.50, .94), (.16, .52), (.50, .24), (.84, .52), (.50, .94)), ('c', (.50, .24), (.50, .0)), ('d', (.50, .56), .08)],
    [('c', (.10, .30), (.50, .98), (.90, .30)), ('c', (.24, .02), (.52, .20), (.80, .02)), ('d', (.50, .48), .075)],
    [('c', (.14, .92), (.14, .46), (.50, .34), (.86, .46), (.86, .92)), ('c', (.50, .72), (.50, .04))],
]


def sigil(b, m, k, at, tall, w=.13, turn=0.0):
    """One letter, on a drawing. Its strokes start fat and end in a point, as a wet brush's do."""
    a, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    u = lambda p: np.array(at) + tall * np.array([(p[0] - .5) * .82 * a - (p[1] - .5) * s, (p[0] - .5) * .82 * s + (p[1] - .5) * a])
    for q in SIGILS[k % len(SIGILS)]:
        if q[0] == 'd':
            _dot(b, m, u(q[1]), tall * q[2])
        else:
            P = S(*[u(p) for p in q[1:]]) if len(q) > 3 else np.linspace(u(q[1]), u(q[2]), 12)
            _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .15, .6, 1], [.65, 1.15, .85, .18]) * tall * w)


def spell(b, xr, z, tall, seed=1, into='inlay'):
    """A line of them."""
    rng, m = np.random.default_rng(seed), _new(b)
    n = max(1, int((xr[1] - xr[0]) / (tall * .98)))
    s = (xr[1] - xr[0]) / n
    order = [int(q) for _ in range(n // len(SIGILS) + 1) for q in rng.permutation(len(SIGILS))]
    for k in range(n):
        sigil(b, m, order[k], (xr[0] + (k + .5) * s, z + tall / 2), tall * .92)
    b.put(into, m.astype(np.float32) / 255)


def circle(b, c, r, into='inlay', n=7, seed=3):
    """The floor under a big spell: rings, a star of seven that never lifts the chalk, a letter in every gap, a small moon at each point."""
    rng, m, w = np.random.default_rng(seed), _new(b), r * .026
    for q, k in ((.99, 1.5), (.92, .8), (.66, 1.1), (.26, 1.2), (.21, .7)):
        _dot(b, m, c, r * q, line=w * k)
    p = lambda k, q: (c[0] + r * q * math.sin(TAU * k / n), c[1] + r * q * math.cos(TAU * k / n))
    for k in range(n):
        _line(b, m, [p(k, .66), p(k + 3, .66)], w * 1.1)
    _dot(b, m, c, r * .205, 0)
    for k in range(n):
        q = _new(b)
        _dot(b, q, p(k, .66), r * .098), _dot(b, q, p(k, .66), r * .075, 0)
        g = _new(b)
        _dot(b, g, p(k, .66), r * .098)
        m = np.maximum(np.minimum(m, 255 - g), q)
        _dot(b, m, p(k, .66), r * .056), _dot(b, m, p(k, .690), r * .046, 0)
    for k in range(n * 3):
        sigil(b, m, int(rng.integers(len(SIGILS))), p(k / 3 + 1 / 6, .79), r * .165, .15, -360 * (k / 3 + 1 / 6) / n)
    eye(b, c, r * .155, m)
    b.put(into, m.astype(np.float32) / 255)


def eye(b, c, r, m):
    u = _in(c, r)
    _poly(b, m, C(u(-1, 0), u(-.5, .42), u(0, .56), u(.5, .42), u(1, 0), u(.5, -.42), u(0, -.56), u(-.5, -.42)))
    _dot(b, m, c, r * .42, 0), _dot(b, m, c, r * .24)


def sparkle(b, m, c, r, turn=0.0, thin=.17):
    """A star with four long points: what everything here gives off."""
    P = []
    for k in range(4):
        a = math.radians(turn) + math.pi / 2 * k
        L = r * (1 if k % 2 == 0 else .72)
        P += [(c[0] + L * math.sin(a), c[1] + L * math.cos(a)), (c[0] + r * thin * math.sin(a + math.pi / 4), c[1] + r * thin * math.cos(a + math.pi / 4))]
    _poly(b, m, P)


def stars(b, xr, zr, n=16, seed=2, into='inlay'):
    """The robe's: sparkles, small five-pointed ones, dots, and a moon."""
    rng, m, at = np.random.default_rng(seed), _new(b), []
    s = math.sqrt((xr[1] - xr[0]) * (zr[1] - zr[0]) / n)
    for _ in range(4000):
        p = (rng.uniform(*xr), rng.uniform(*zr))
        if len(at) < n and all(math.hypot(p[0] - q[0], p[1] - q[1]) > s * .74 for q in at):
            at.append(p)
    for k, p in enumerate(at):
        r = s * rng.uniform(.22, .40)
        if k == 0:
            _dot(b, m, p, r * 1.2), _dot(b, m, (p[0] + r * .55, p[1] + r * .35), r * .98, 0)
        elif k % 3 == 1:
            a0 = rng.uniform(0, 1)
            _poly(b, m, [(p[0] + r * .72 * q * math.sin(a0 + math.pi * i / 5), p[1] + r * .72 * q * math.cos(a0 + math.pi * i / 5)) for i in range(10) for q in [(1, .42)[i % 2]]])
        elif k % 3 == 2:
            sparkle(b, m, p, r * 1.15, rng.uniform(-12, 12))
        else:
            _dot(b, m, p, r * .22), _dot(b, m, (p[0] + r * .8, p[1] - r * .5), r * .13)
    b.put(into, m.astype(np.float32) / 255 * b.fill(box(xr, zr)))


def moon(b, c, r, into='raised'):
    """A long thin moon holding a star on its tongue, rays behind."""
    m, l = _new(b), _new(b)
    for k in range(24):
        a = TAU * k / 24
        L = 1.0 if k % 2 == 0 else .86
        _poly(b, m, [(c[0] + r * .80 * math.sin(a - .05), c[1] + r * .80 * math.cos(a - .05)), (c[0] + r * L * math.sin(a), c[1] + r * L * math.cos(a)), (c[0] + r * .80 * math.sin(a + .05), c[1] + r * .80 * math.cos(a + .05))])
    _dot(b, m, c, r * .74, line=r * .045)
    q, h = _new(b), _new(b)
    _dot(b, q, (c[0] - r * .04, c[1]), r * .62), _dot(b, h, (c[0] + r * .20, c[1] + r * .06), r * .50)
    q = np.minimum(q, 255 - h)
    m = np.maximum(m, q)
    sparkle(b, m, (c[0] + r * .24, c[1] + r * .06), r * .34)
    for a in (150, 172, 194, 216):                                # small hollows on its back
        t = math.radians(a)
        _dot(b, l, (c[0] - r * .04 + r * .55 * math.cos(t), c[1] + r * .55 * math.sin(t)), r * .028)
    _fine(b, l, lay(b, m, into))


def bolt(b, c, r, into='raised', turn=0.0, sparks=True):
    """Pocket lightning: a fat jag, a thin one beside it, what jumped off."""
    m, u = _new(b), _in(c, r, turn)
    _poly(b, m, [u(.20, 1.0), u(-.52, .02), u(-.10, .06), u(-.42, -1.0), u(.52, .26), u(.10, .20), u(.46, 1.0)])
    l = _new(b)
    _line(b, l, [u(.26, .84), u(-.24, .14), u(.10, .16)], r * .05, r * .02), _line(b, l, [u(.10, .16), u(-.22, -.56)], r * .05, r * .01)
    if sparks:
        for s, P in ((1, [(.78, .72), (.52, .46), (.74, .42), (.56, .10)]), (-1, [(.72, -.34), (.50, -.10), (.80, -.02), (.62, .26)])):
            _line(b, m, [u(s * x, y) for x, y in P], r * .10, r * .02)
        for x, y, q in ((-.80, .62, .20), (.76, -.62, .24), (-.72, .92, .12), (.40, -.84, .10)):
            sparkle(b, m, u(x, y), r * q)
    _fine(b, l, lay(b, m, into))


def comet(b, c, r, into='raised', turn=0.0):
    """A fireball going past: a round hot head, five tails that curl at their ends."""
    m, l, u = _new(b), _new(b), _in(c, r, turn)
    for y0, y1, x1, w in ((.36, .74, -.62, .16), (.20, .36, -1.0, .20), (0, .02, -.80, .22), (-.20, -.34, -1.02, .20), (-.36, -.70, -.66, .16)):
        s = 1 if y1 >= 0 else -1
        P = S(u(.40, y0 * .7), u((x1 + .4) / 2, y0 * 1.1), u(x1, y1), u(x1 + .05, y1 + s * .16), u(x1 + .18, y1 + s * .12))
        _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .5, .85, 1], [w * 1.7, w, w * .5, w * .25]) * r)
        _line(b, l, P[4:-14], r * .035, r * .012)
    _dot(b, m, u(.44, 0), r * .50)
    t = np.linspace(0, 1, 50)
    _line(b, l, [u(.44 + .34 * (1 - .9 * k) * math.cos(7 * k + .5), .34 * (1 - .9 * k) * math.sin(7 * k + .5)) for k in t], r * .055, r * .02)
    for x, y, q in ((-.30, .92, .07), (-.92, .02, .05), (-.40, -.90, .06)):
        _dot(b, m, u(x, y), r * q)
    _fine(b, l, lay(b, m, into))


def phoenix(b, c, r, into='raised'):
    """The bird out of the fire wand, wings up, tail in three tongues with an eye in each."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        for k in range(7):                                        # long feathers, fanned
            a = math.radians(18 + k * 14.5)
            L = (.98, 1.02, 1.0, .94, .84, .72, .60)[k]
            p0 = u(s * (.12 + .25 * math.sin(a) * .5), .10 + .10 * math.cos(a))
            tip = u(s * (.10 + L * math.sin(a)), .06 + L * math.cos(a) * .95)
            mid = (p0 + tip) / 2 + np.array([-s * .06, .06]) * r
            P, g = S(p0, mid, tip), _new(b)
            wd = np.interp(np.linspace(0, 1, len(P)), [0, .5, .85, 1], [.10, .15, .13, .02]) * r
            _line(b, g, P, wd + r * .035)
            m, l = np.minimum(m, 255 - g), np.minimum(l, 255 - g)
            _line(b, m, P, wd), _line(b, l, P[3:-2], r * .022)
        for k in range(4):                                        # and short ones over their roots
            a = math.radians(30 + k * 21)
            P, g = [u(s * .10, .10), u(s * (.10 + .42 * math.sin(a)), .10 + .42 * math.cos(a))], _new(b)
            _line(b, g, P, r * .10, r * .20)
            m, l = np.minimum(m, 255 - g), np.minimum(l, 255 - g)
            _line(b, m, P, r * .07, r * .165)
        for q, L in (((.16, -.52, .30, -.72, .44, -1.0), 1), ((.24, -.42, .50, -.52, .78, -.66), .8)):
            P = S(u(s * .05, -.28), *[u(s * q[i], q[i + 1]) for i in (0, 2, 4)])
            _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .5, .80, .93, 1], [.05, .07, .20 * L, .14 * L, .01]) * r)
            _dot(b, l, P[int(len(P) * .82)], r * .052 * L, line=r * .02), _line(b, l, P[4:int(len(P) * .70)], r * .018)
    P = S(u(0, -.3), u(.02, -.66), u(0, -1.10))
    _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .5, .78, .93, 1], [.06, .08, .22, .15, .01]) * r), _dot(b, l, P[int(len(P) * .80)], r * .055, line=r * .02), _line(b, l, P[3:int(len(P) * .66)], r * .018)
    g = _new(b)
    body = [*S(u(-.02, .56), u(-.16, .40), u(-.10, .22), u(-.24, .0), u(-.14, -.30), u(0, -.46)), *S(u(.14, -.30), u(.24, .0), u(.12, .20), u(.10, .36))]
    _poly(b, g, np.array(c) + (np.array(body) - c) * 1.12)
    m, l = np.minimum(m, 255 - g), np.minimum(l, 255 - g)
    _poly(b, m, body)
    _dot(b, m, u(-.01, .46), r * .135), _poly(b, m, [u(.08, .54), u(.34, .42), u(.24, .40), u(.24, .34), u(.08, .38)])
    for x, y in ((-.10, .84), (.02, .90), (-.20, .74)):           # its crest
        _line(b, m, [u(-.04, .54), u(x, y)], r * .05, r * .03), _dot(b, m, u(x, y), r * .035)
    _dot(b, l, u(.03, .48), r * .035)
    for k in range(4):
        for x in (-.09, 0, .09):
            _line(b, l, S(u(x - .045, .08 - k * .11), u(x, .04 - k * .11), u(x + .045, .08 - k * .11)), r * .022)
    _fine(b, l, lay(b, m, into))


def palm(b, c, r, into='raised'):
    """The hand that does it: open, a turned-in moon in its palm, light coming off its fingers."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(-.34, -.86), u(-.40, -.40), u(-.42, .0), u(-.20, .12), u(.10, .12), u(.34, .04), u(.40, -.34), u(.32, -.86)))
    for x0, x1, L, w in ((-.33, -.44, .52, .165), (-.13, -.16, .74, .175), (.085, .11, .72, .175), (.29, .38, .50, .155)):
        P = [u(x0, -.05), u((x0 + x1) / 2, .22), u(x1, L)]
        _line(b, m, P, r * w * 1.05, r * w * .82)
        for q in (.24, .44):
            p = np.array(P[0]) + (np.array(P[2]) - P[0]) * ((q + .05) / (L + .05))
            _line(b, l, [p - (r * w * .30, 0), p + (r * w * .30, 0)], r * .022)
        for a in (-26, 0, 26):
            d = np.array([math.sin(math.radians(a) + (x1 - x0) * 1.4), math.cos(math.radians(a) + (x1 - x0) * 1.4)])
            _line(b, m, [np.array(P[2]) + d * r * .135, np.array(P[2]) + d * r * (.27 if a == 0 else .21)], r * .032, r * .012)
    _line(b, m, S(u(.30, -.46), u(.56, -.26), u(.70, .06)), r * .20, r * .14)
    _poly(b, m, box(sorted((u(-.40, 0)[0], u(.38, 0)[0])), sorted((u(0, -1.02)[1], u(0, -.84)[1]))))
    _line(b, l, [u(-.40, -.84), u(.38, -.84)], r * .03)
    q = _new(b)
    _dot(b, q, u(-.02, -.30), r * .25, line=r * .03)
    eye(b, u(-.02, -.30), r * .20, q)
    _fine(b, np.maximum(l, q), lay(b, m, into))


def filigree(b, xr, zr, into='raised', seed=0):
    """The big gun's scrollwork: one stem up the middle, curls thrown out in pairs, buds in the gaps. The same both ways."""
    m, l, c = _new(b), _new(b), ((xr[0] + xr[1]) / 2, (zr[0] + zr[1]) / 2)
    X, Z = (xr[1] - xr[0]) / 2, (zr[1] - zr[0]) / 2
    def curl(p, a0, R, way, leaves=(), turns=1.35, w=.15):
        t = np.linspace(0, 1, 60)
        q = R * (1 - .86 * t ** .9)
        a = a0 + way * turns * TAU * t
        o = np.array(p) - R * np.array([math.cos(a0), math.sin(a0)])
        P = o + np.c_[q * np.cos(a), q * np.sin(a)]
        for i, L in leaves:                                       # leaves off its back, growing the way it is going
            d = P[i + 1] - P[i - 1]
            d /= np.linalg.norm(d)
            out = (P[i] - o) / np.linalg.norm(P[i] - o)
            d = d * .55 + out * .83
            n, g, L = np.array([-d[1], d[0]]), P[i], L * R
            _poly(b, m, C(g - d * L * .15, g + n * L * .26 + d * L * .4, g + d * L * 1.15, g - n * L * .26 + d * L * .4)), _line(b, l, [g + d * L * .15, g + d * L * .85], R * .045, R * .015)
        _line(b, m, P, np.interp(t, [0, .15, .8, 1], [.6, 1, .5, .35]) * R * w * 2)
        _dot(b, m, P[-1], R * .15), _line(b, l, P[6:-8], R * .05, R * .02)
    for sx in (1, -1):
        for sz in (1, -1):
            hand, a0, R = -sx * sz, math.pi if sx > 0 else 0.0, min(X, Z)
            f = lambda x, z: (c[0] + sx * x * X, c[1] + sz * z * Z)
            curl(f(.05, .10), a0, .36 * R, hand, ((13, .75), (22, .85), (30, .6)))
            curl(f(.05, .60), a0, .20 * R, hand, ((12, .9), (22, 1.0), (31, .7)))
            curl(f(.60, .78), math.pi / 2 * -sz + (0 if sx > 0 else 0), .17 * R, hand, ((20, .8),))
    _line(b, m, [(c[0], zr[0] + .10 * Z), (c[0], zr[1] - .10 * Z)], .055 * min(X, Z) * 2)
    for z in (0, .46, -.46, .90, -.90):
        r = min(X, Z) * (.12 if z == 0 else .085)
        _poly(b, m, [(c[0], c[1] + z * Z + r * 1.5), (c[0] + r, c[1] + z * Z), (c[0], c[1] + z * Z - r * 1.5), (c[0] - r, c[1] + z * Z)])
    _fine(b, l, lay(b, m, into, box(xr, zr), rim=.07))


def elements(b, c, r, into='raised'):
    """Four small plates: fire, water, air, earth, as an apothecary writes them, each with a jewel's place under it."""
    m = _new(b)
    for k, (x, y) in enumerate(((-.52, .52), (.52, .52), (-.52, -.52), (.52, -.52))):
        o = (c[0] + r * x, c[1] + r * y)
        q, s = r * .46, 1 if k in (0, 2) else -1
        _poly(b, m, C(*[(o[0] + q * a, o[1] + q * d) for a, d in ((-.92, -.92), (0, -1), (.92, -.92), (1, 0), (.92, .92), (0, 1), (-.92, .92), (-1, 0))]))
        i = _new(b)
        T = [(o[0], o[1] + s * q * .58), (o[0] + q * .60, o[1] - s * q * .44), (o[0] - q * .60, o[1] - s * q * .44)]
        _line(b, i, T + T[:2], q * .115)
        if k in (2, 3):
            _line(b, i, [(o[0] - q * .56, o[1] + s * q * .10), (o[0] + q * .56, o[1] + s * q * .10)], q * .10)
        m = np.minimum(m, 255 - i)
    sparkle(b, m, c, r * .26)
    lay(b, m, into)


def lozenges(b, xr, z, tall, into='raised'):
    """The gold band's border: cut stones and pearls, turn about, between two lines."""
    m, l = _new(b), _new(b)
    n = max(2, round((xr[1] - xr[0]) / (tall * 1.05)))
    s = (xr[1] - xr[0]) / n
    for y in (.06, .94):
        _line(b, m, [(xr[0], z + y * tall), (xr[1], z + y * tall)], tall * .09)
    for k in range(n):
        x, y = xr[0] + (k + .5) * s, z + tall / 2
        w, h = s * .36, tall * .30
        _poly(b, m, [(x - w, y), (x, y + h), (x + w, y), (x, y - h)])
        _line(b, l, [(x - w * .55, y), (x, y + h * .55), (x + w * .55, y), (x, y - h * .55), (x - w * .55, y)], tall * .03)
        for p, q in (((x - w, y), (x - w * .55, y)), ((x + w, y), (x + w * .55, y)), ((x, y + h), (x, y + h * .55)), ((x, y - h), (x, y - h * .55))):
            _line(b, l, [p, q], tall * .022)
        if k:
            _dot(b, m, (xr[0] + k * s, y), tall * .085)
            for d in (.24, -.24):
                _dot(b, m, (xr[0] + k * s, y + d * tall), tall * .045)
    _fine(b, l, lay(b, m, into, box(xr, (z, z + tall)) if into == 'raised' else None, mat=False))


def feathers(b, xr, zr, size=.8, into='raised'):
    """Laid feathers, tips down, each row over the one under it: a phoenix's shoulder, a gauntlet's back."""
    m, l, row = _new(b), _new(b), 0
    z = zr[0] - size * .3
    while z < zr[1] + size * .5:
        for k in range(-1, int((xr[1] - xr[0]) / (size * .62)) + 2):
            x = xr[0] + (k + .5 * (row % 2)) * size * .62
            sh = lambda e: C((x, z - size * .10 + e), (x + size * .30 - e, z + size * .32), (x + size * .26 - e, z + size * .95), (x, z + size * 1.1 - e), (x - size * .26 + e, z + size * .95), (x - size * .30 + e, z + size * .32))
            g, q = _new(b), _new(b)
            _poly(b, g, sh(-.02 * size)), _poly(b, q, sh(size * .03))
            m, l = np.minimum(m, 255 - g), np.minimum(l, 255 - g)
            m = np.maximum(m, q)
            _line(b, l, [(x, z + size * .02), (x, z + size * .9)], size * .035)
            for h in np.linspace(.12, .70, 5):
                for s in (1, -1):
                    _line(b, l, [(x, z + size * (h + .10)), (x + s * size * .20, z + size * h)], size * .018)
        z += size * .52
        row += 1
    f = b.fill(box(xr, zr))
    a = m.astype(np.float32) / 255 * f
    b.ground = np.maximum(b.ground, f * (1 - a))
    b.put(into, a)
    _fine(b, l, a)


# ---- marks magic leaves. Paint and burns
ARC, POOF, CHALK = (.55, .80, 1.0), (.62, .30, .95), (.88, .86, .80)


def scorch(b, at, r, seed=4, into='inlay'):
    """Where lightning went into something: a branching burn, fine as frost."""
    rng, m, at = np.random.default_rng(seed), _new(b), np.asarray(at, float)
    def grow(p, a, L, w, d):
        P = [p]
        for _ in range(max(3, int(L / (r * .055)))):
            a += rng.normal(0, .30)
            P.append(P[-1] + r * .055 * np.array([math.cos(a), math.sin(a)]))
            if d and rng.random() < .30:
                grow(P[-1], a + rng.choice((1, -1)) * rng.uniform(.45, .95), L * rng.uniform(.35, .62), w * .62, d - 1)
        _line(b, m, P, w, w * .25)
    for k in range(8):
        grow(at, TAU * k / 8 + rng.uniform(-.2, .2), r * rng.uniform(.65, 1.0), r * .050, 3)
    _dot(b, m, at, r * .085)
    b.put(into, m.astype(np.float32) / 255)


def poof(b, at, r, seed=6, into='inlay'):
    """Somebody was standing there: a cloud's outline, stars leaving it."""
    rng, m = np.random.default_rng(seed), _new(b)
    P = [(at[0] + r * .62 * math.cos(a) * rng.uniform(.9, 1.1), at[1] + r * .50 * math.sin(a) * rng.uniform(.9, 1.1), r * rng.uniform(.20, .30)) for a in np.linspace(0, TAU, 9, endpoint=False)]
    for x, z, q in P:
        _dot(b, m, (x, z), q)
    _dot(b, m, at, r * .60)
    k = _new(b)
    for x, z, q in P:
        _dot(b, k, (x, z), q - r * .055)
    _dot(b, k, at, r * .56)
    m = np.minimum(m, 255 - k)
    for x, z, q in P[::2]:
        t = np.linspace(.3, 2.6, 14)
        _line(b, m, [(x - (x - at[0]) * .28 + q * .5 * math.cos(a), z - (z - at[1]) * .28 + q * .5 * math.sin(a)) for a in t + rng.uniform(0, 3)], r * .045, r * .015)
    for a in np.linspace(.2, .2 + TAU, 8, endpoint=False):
        sparkle(b, m, (at[0] + r * 1.12 * math.cos(a), at[1] + r * 1.0 * math.sin(a)), r * rng.uniform(.12, .24), rng.uniform(-20, 20))
    b.put(into, m.astype(np.float32) / 255)


def swoosh(b, P, w, seed=8, into='inlay'):
    """The line a wand leaves in the air, coming apart into sparkles at its old end."""
    rng, m, P = np.random.default_rng(seed), _new(b), spline(P, 16)
    n = len(P)
    t = np.linspace(0, 1, n)
    for d, k in ((0, .30), (.42, .14), (-.45, .11)):
        T = np.gradient(P, axis=0)
        N = np.c_[-T[:, 1], T[:, 0]] / np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
        s = int(n * (.12 + abs(d) * .4))
        _line(b, m, (P + N * d * w * np.sin(t * math.pi)[:, None])[s:], w * k * np.interp(t, [0, .7, 1], [.15, 1, .35])[s:])
    for _ in range(26):
        k = int(n * rng.random() ** 1.6)
        q = P[k] + rng.normal(0, w * .55, 2)
        (sparkle(b, m, q, w * rng.uniform(.12, .42), rng.uniform(-15, 15)) if rng.random() < .6 else _dot(b, m, q, w * rng.uniform(.03, .08)))
    sparkle(b, m, P[-1], w * .95, 0, .14)
    b.put(into, m.astype(np.float32) / 255)


_f = dict(proud='own')
_p = lambda c, **k: dict(paint=True, gold=c, **k)
HOT = (1.0, .42, .04)
# name: (how it is drawn, what on, dirt: none, how it is cut)
SHEET = dict(circle=(lambda b: circle(b, (0, 0), 1.80), 'spell_violet', 0, dict(gold=(.62, .30, 1.0))), spell=(lambda b: [spell(b, W, .98 - k * .80, .70, k + 1) for k in range(4)], 'conjured_gold', 0, dict(gold=(.030, .008, .090), paint=True)), moon=(lambda b: moon(b, (0, 0), 1.78), 'conjured_gold', 0, _f),
             bolt=(lambda b: bolt(b, (0, 0), 1.60), 'spell_violet', 0, dict(proud=(1.0, .72, .16), polish=1.0)), comet=(lambda b: comet(b, (.10, 0), 1.45, turn=-24), 'moon_steel', 0, _f), phoenix=(lambda b: phoenix(b, (0, .02), 1.62), 'conjured_gold', 0, _f), palm=(lambda b: palm(b, (-.10, .05), 1.60), 'moon_steel', 0, dict(proud=(.60, .72, .80), polish=.9)),
             filigree=(lambda b: filigree(b, W, (-1.75, 1.75)), 'moon_steel', 0, dict(proud=(.42, .50, .56), polish=.8)), elements=(lambda b: elements(b, (0, 0), 1.72), 'conjured_gold', 0, _f), stars=(lambda b: stars(b, W, (-1.75, 1.75)), 'hat_felt_plain', 0, _p((1.0, .66, .14))),
             edges=(lambda b: (lozenges(b, W, .60, 1.05), spell(b, W, -.42, .74, 3, 'raised'), lozenges(b, W, -1.70, 1.05)), 'conjured_gold', 0, _f), feathers=(lambda b: feathers(b, W, (-1.7, 1.7), 1.0), 'moon_steel', 0, _f),
             scorch=(lambda b: scorch(b, (0, 0), 1.75), 'vellum', 0, _p((.012, .010, .014))), poof=(lambda b: poof(b, (0, 0), 1.35), 'spell_violet', 0, _p(CHALK)), swoosh=(lambda b: swoosh(b, [(-1.6, -1.5), (-.4, -1.25), (.95, -.75), (.55, .15), (-.75, .0), (-.95, .85), (.1, 1.30), (1.25, 1.05)], .62), 'plum_wood', 0, _p((1.0, .74, .22))))
