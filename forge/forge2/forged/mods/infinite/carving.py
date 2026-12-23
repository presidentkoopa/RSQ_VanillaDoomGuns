"""What DOOM Infinite has cut in its marble, hung in its shop and stencilled on its pipes. Drawn new; docs/mods/infinite/KIT.md says which picture each came from.

Its sign is a snake lying in an eight, biting its own tail: `endless`. `eight` is only the line of it, for borders, dials and screens."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay  # noqa: F401
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
TAU = 2 * math.pi


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def eight(n=200, w=1.0, h=.62, a=0.0, e=TAU):
    """The line of a lying eight, 2w wide."""
    t = np.linspace(a, e, n)
    return np.c_[w * np.sin(t), h * np.sin(t) * np.cos(t) * 1.35]


def endless(b, c=(0, 0), r=1.75, into='raised'):
    """The snake. It goes under itself once and over itself once, and has nearly finished its tail."""
    m, l, u = _new(b), _new(b), _in(c, r * .80)
    P = np.array([u(*q) for q in eight(260, a=.62 * math.pi, e=2.48 * math.pi)])
    w = r * np.interp(np.linspace(0, 1, 260), [0, .12, .55, .9, 1], [.05, .17, .235, .25, .22])
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]
    mid = int(np.argmin(np.hypot(*(P[60:140] - c).T))) + 60
    over = int(np.argmin(np.hypot(*(P[160:250] - c).T))) + 160
    for a, e in ((0, 259),):
        _line(b, m, P[a:e + 1], w[a:e + 1])
    g = _new(b)                                                 # where it passes over: a gap each side of the upper turn
    _line(b, g, P[over - 26:over + 26], w[over - 26:over + 26] * 1.42)
    m = np.minimum(m, 255 - g)
    _line(b, m, P[over - 27:over + 27], w[over - 27:over + 27])
    for k in range(6, 246, 4):                                   # belly plates across, scales along
        if mid - 14 < k < mid + 14:
            continue
        q = w[k] * .44
        _line(b, l, S(P[k] + N[k] * q, P[k] + T[k] * w[k] * .16, P[k] - N[k] * q), r * .012)
    for s in (-.2, .2):
        for k in range(8, 244, 4):
            if not mid - 14 < k < mid + 14:
                _dot(b, l, P[k + 2] + N[k + 2] * w[k + 2] * s, r * .010)
    p, t, n = P[-1], T[-1], N[-1]                                # its head, wide behind the eyes
    f = lambda x, y: p + r * (t * x + n * y)
    _poly(b, m, C(f(-.10, .13), f(.10, .21), f(.30, .15), f(.44, .06), f(.44, -.06), f(.30, -.15), f(.10, -.21), f(-.10, -.13)))
    for s in (1, -1):
        _dot(b, l, f(.24, s * .10), r * .032), _line(b, l, S(f(.06, s * .15), f(.22, s * .155), f(.36, s * .085)), r * .022), _dot(b, l, f(.40, s * .03), r * .012)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def _loop(b, m, c, w, thick):
    _line(b, m, np.array([(c[0] + x, c[1] + y) for x, y in eight(80, w, w * .62)]), thick)


def open_sign(b, c=(0, 0), r=1.75, into='inlay'):
    """The shop keeps hours. Six in the morning until."""
    u, m, e = _in(c, r), _new(b), _new(b)
    P = box((c[0] - .74 * r, c[0] + .74 * r), (c[1] - r * .98, c[1] + r * .98))
    for a, q in zip(P, P[1:] + P[:1]):
        _line(b, e, [a, q], r * .05)
    for s in (1, -1):
        for t in (1, -1):
            _dot(b, e, u(s * .62, t * .86), r * .055)
    for z in (.30, -.34):
        _line(b, m, [u(-.60, z), u(.60, z)], r * .06)
    b.put('raised', e.astype(np.float32) / 255)
    b.words('OPEN', u(0, -.02), r * .33, into, kind='plain', track=.0), b.words('yes, we are', u(0, .58), r * .125, into, kind='mono', track=.0), b.words('6AM -', u(-.24, -.62), r * .17, into, kind='mono', track=.0)
    _loop(b, m, u(.40, -.62), r * .17, r * .05)
    b.put(into, m.astype(np.float32) / 255)


def beware(b, what='BLOOD', c=(0, 0), r=1.75, into='inlay'):
    """The hanging triangle on every pipe that leads to something: what is in it, and what it does to you."""
    u, m, k, e = _in(c, r), _new(b), _new(b), _new(b)
    T = [u(-.98, .72), u(.98, .72), u(0, -.88)]
    _poly(b, m, T)
    for a, q in zip(T, T[1:] + T[:1]):
        _line(b, e, [a, q], r * .11)
    for s in (1, -1):
        _line(b, k, [u(s * .30, -.12), u(-s * .30, -.36)], r * .075), _dot(b, k, u(s * .32, -.11), r * .06), _dot(b, k, u(s * .32, -.37), r * .06)
    _poly(b, k, C(u(0, .32), u(-.24, .22), u(-.26, .0), u(-.13, -.14), u(-.12, -.26), u(.12, -.26), u(.13, -.14), u(.26, .0), u(.24, .22)))
    for s in (1, -1):
        _dot(b, k, u(s * .11, .06), r * .065, 0)
    _poly(b, k, [u(0, -.02), u(.04, -.10), u(-.04, -.10)], 0)
    for x in (-.05, .0, .05):
        _line(b, k, [u(x, -.18), u(x, -.26)], r * .018, on=0)
    from ...kit.ornament import Board
    q = Board((b.x0, b.x1), (b.z0, b.z1), b.k)
    q.words(what, u(0, .52), r * .20, 'inlay', kind='plain', track=.02)
    b.put(into, np.clip(m.astype(np.float32) / 255 - np.maximum(k.astype(np.float32) / 255, q.inlay), 0, 1)), b.put('raised', e.astype(np.float32) / 255)


def heads(b, xr, z, tall, into='raised'):
    """The row of heads along the top of every wall, all looking at you."""
    m, l = _new(b), _new(b)
    n = max(2, int(round((xr[1] - xr[0]) / (tall * .80))))
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        u = lambda x, y: (xr[0] + (k + .5) * s + x * s, z + y * tall)
        _poly(b, m, C(u(0, .98), u(-.36, .86), u(-.46, .56), u(-.36, .32), u(-.24, .24), u(-.20, .03), u(.20, .03), u(.24, .24), u(.36, .32), u(.46, .56), u(.36, .86)))
        for q in (1, -1):
            _poly(b, m, C(u(q * .08, .46), u(q * .20, .56), u(q * .34, .50), u(q * .22, .37)), 0)
            _line(b, l, S(u(q * .05, .58), u(q * .20, .66), u(q * .38, .58)), tall * .025)
        _poly(b, m, [u(0, .40), u(.07, .29), u(-.07, .29)], 0)
        for x in (-.14, -.047, .047, .14):
            _line(b, m, [u(x, .22), u(x, .05)], tall * .028, on=0)
        _line(b, m, [u(-.18, .135), u(.18, .135)], tall * .022, on=0)
    a = lay(b, m, into, box(xr, (z - .02 * tall, z + 1.02 * tall)) if into == 'raised' else None, mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


def laugh(b, c=(0, 0), r=1.75, into='raised'):
    """A stone face that thinks this is funny."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(-.34, .92), u(-.66, .74), u(-.72, .20), u(-.56, -.42), u(-.22, -.92), u(.22, -.92), u(.56, -.42), u(.72, .20), u(.66, .74), u(.34, .92), u(0, .80)))
    for s in (1, -1):
        _poly(b, m, S(u(s * .12, .30), u(s * .32, .44), u(s * .56, .26)).tolist() + S(u(s * .56, .26), u(s * .34, .27), u(s * .12, .30)).tolist(), 0)
        for k in range(3):
            _line(b, l, S(u(s * .06, .56 + k * .09), u(s * .32, .72 + k * .08), u(s * .58, .54 + k * .08)), r * .030)
        _line(b, l, S(u(s * .10, .10), u(s * .34, .02), u(s * .50, -.18), u(s * .44, -.52)), r * .032), _line(b, l, S(u(s * .60, .10), u(s * .58, -.12), u(s * .50, -.32)), r * .020)
    _poly(b, m, [u(-.02, .34), u(.02, .34), u(.13, .02), u(.05, -.05), u(-.05, -.05), u(-.13, .02)]), _line(b, l, [u(-.07, .34), u(-.13, .02)], r * .024), _line(b, l, [u(.07, .34), u(.13, .02)], r * .024)
    _poly(b, m, S(u(-.42, -.20), u(0, -.34), u(.42, -.20)).tolist() + S(u(.42, -.20), u(.26, -.62), u(0, -.72)).tolist() + S(u(0, -.72), u(-.26, -.62), u(-.42, -.20)).tolist(), 0)
    _poly(b, m, S(u(-.28, -.29), u(0, -.37), u(.28, -.29)).tolist() + [u(.22, -.40), u(-.22, -.40)])
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def points(b, xr, z, tall, into='raised'):
    """The holy place's hem: spears hung point down from a rail."""
    m, n = _new(b), max(3, int((xr[1] - xr[0]) / (tall * .30)))
    s = (xr[1] - xr[0]) / n
    for q, w in ((.94, .11), (.78, .05)):
        _line(b, m, [(xr[0], z + q * tall), (xr[1], z + q * tall)], tall * w)
    for k in range(n):
        x = xr[0] + (k + .5) * s
        u = lambda a, q: (x + a * s, z + q * tall)
        _line(b, m, [u(0, .78), u(0, .46)], s * .26), _dot(b, m, u(0, .50), s * .24)
        _poly(b, m, [u(-.12, .46), u(-.42, .30), u(-.14, .32), u(0, .0), u(.14, .32), u(.42, .30), u(.12, .46)])
    return lay(b, m, into)


def coffer(b, c=(0, 0), r=1.75, into='raised'):
    """One panel of the golden doors: an eight-sided boss with a flower, a rope round it, leaves in the corners."""
    m, l = _new(b), _new(b)
    oct_ = lambda q, k=.42: [(c[0] + x * r * q, c[1] + y * r * q) for x, y in ((-1, -k), (-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k))]
    P = box((c[0] - r, c[0] + r), (c[1] - r, c[1] + r))
    for a, e in zip(P, P[1:] + P[:1]):
        _line(b, m, [a, e], r * .08)
    for q, w in ((.80, .07), (.60, .045)):
        o = oct_(q)
        for a, e in zip(o, o[1:] + o[:1]):
            _line(b, m, [a, e], r * w)
    o = np.array(oct_(.70) + oct_(.70)[:1])                      # the rope between them
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]
    for q in np.linspace(0, L[-1], 60, endpoint=False):
        p = np.array([np.interp(q, L, o[:, k]) for k in (0, 1)])
        d = np.array([np.interp(q + .05, L, o[:, k]) for k in (0, 1)]) - p
        d /= max(np.linalg.norm(d), 1e-6)
        n = np.array([-d[1], d[0]])
        _line(b, m, [p - (n * .55 + d * .5) * r * .055, p + (n * .55 + d * .5) * r * .055], r * .035)
    for k in range(8):
        a = TAU * k / 8
        f = lambda q, d: (c[0] + r * q * math.cos(a + d), c[1] + r * q * math.sin(a + d))
        _poly(b, m, C(f(.14, 0), f(.30, -.30), f(.47, 0), f(.30, .30))), _line(b, l, [f(.18, 0), f(.42, 0)], r * .02)
    _dot(b, m, c, r * .15), _dot(b, l, c, r * .10, line=r * .02)
    for s in (1, -1):
        for t in (1, -1):
            u = lambda x, y: (c[0] + s * r * x, c[1] + t * r * y)
            for q in ((.62, .90), (.90, .62), (.82, .82)):
                _line(b, m, S(u(.90, .90), u((.90 + q[0]) / 2 - .02, (.90 + q[1]) / 2 - .02), u(*q)), r * .08, r * .025)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def back_soon(b, c=(0, 0), r=1.75, into='inlay'):
    """On the shutter when the shopkeeper has seen something he did not like."""
    u, m = _in(c, r), _new(b)
    P = box((c[0] - r, c[0] + r), (c[1] - r * .56, c[1] + r * .56))
    for a, e in zip(P, P[1:] + P[:1]):
        _line(b, m, [a, e], r * .045)
    for x in (-.88, -.30, .30, .88):
        for z in (-.44, .44):
            _dot(b, m, u(x, z), r * .035)
    b.put('raised', m.astype(np.float32) / 255), b.words('BACK', u(0, .18), r * .30, into, kind='plain', turn=1.5), b.words('IN A BIT', u(0, -.20), r * .24, into, kind='plain', turn=-1)


def tuned(b, c=(0, 0), r=1.75, into='inlay'):
    """This gun can be made better: a spanner and a small arrow under it."""
    m, u = _new(b), _in(c, r)
    t = math.radians(42)
    f = lambda x, y: u(x * math.cos(t) - y * math.sin(t), .14 + x * math.sin(t) + y * math.cos(t))
    _line(b, m, [f(-.56, 0), f(.56, 0)], r * .24)
    for s in (1, -1):
        _dot(b, m, f(s * .68, 0), r * .29), _poly(b, m, [f(s * .70, .13), f(s * 1.1, .15), f(s * 1.1, -.15), f(s * .70, -.13)], 0)
    _line(b, m, [f(-.38, 0), f(.38, 0)], r * .07, on=0)
    _poly(b, m, [u(-.24, -.68), u(.24, -.68), u(0, -.98)])
    b.put(into, m.astype(np.float32) / 255)


def shock(b, c=(0, 0), r=1.75, into='inlay'):
    """The little plate by the hatch: do not."""
    m, k, e = _new(b), _new(b), _new(b)
    P = box((c[0] - r * .62, c[0] + r * .62), (c[1] - r * .94, c[1] + r * .94))
    _poly(b, m, P)
    u = _in(c, r)
    _poly(b, k, [u(.16, .78), u(-.34, -.02), u(-.03, -.02), u(-.20, -.50), u(-.34, -.42), u(-.24, -.82), u(.12, -.58), u(-.02, -.56), u(.34, .20), u(.04, .20), u(.34, .78)])
    for a, q in zip(P, P[1:] + P[:1]):
        _line(b, e, [a, q], r * .07)
    b.put(into, np.minimum(m, 255 - k).astype(np.float32) / 255), b.put('raised', e.astype(np.float32) / 255)


def rain(b, xr, zr, n=150, seed=4, into='inlay'):
    """Its weather. It rains white, then green, and when the curse is high it rains blood."""
    rng, m = np.random.default_rng(seed), _new(b)
    for _ in range(n):
        z = zr[0] + (zr[1] - zr[0]) * rng.random() ** .55
        x, L = rng.uniform(*xr), rng.uniform(.10, .52) * (1 if rng.random() < .85 else 1.8)
        _line(b, m, [(x, z), (x + .012, min(zr[1], z + L))], rng.uniform(.026, .055), .006)
        if rng.random() < .22:
            _dot(b, m, (x, z), rng.uniform(.018, .034))
    b.put(into, m.astype(np.float32) / 255)


_f = dict(proud='own')
W = (-1.75, 1.75)
YEL, RED, CREAM = (.82, .50, .035), (.50, .008, .006), (.78, .76, .68)
# name: (how it is drawn, what on, blood 0..1, how it is cut)
SHEET = dict(endless=(endless, 'moss_marble', 0, _f), endless_cursed=(endless, 'cursed_marble', 0, dict(proud=(.10, .11, .06), polish=.92)), heads=((lambda b: (heads(b, W, .15, 1.45), heads(b, W, -1.55, 1.10))), 'moss_marble', 0, _f), laugh=(laugh, 'holy_stone', 0, _f), coffer=(coffer, 'relic_gold', 0, dict(proud='own', ground=(.06, .014, .003))),
             points=((lambda b: points(b, W, -1.0, 2.0)), 'holy_stone', 0, _f), open_sign=(open_sign, 'moss_marble', 0, dict(proud='own', paint=True, gold=CREAM)), beware=(beware, 'girder', 0, dict(proud=(.05, .04, .03), polish=1.0, paint=True, gold=YEL)), back_soon=(back_soon, 'shop_white', 0, dict(paint=True, gold=RED)),
             tuned=(tuned, 'legend_gold', 0, dict(paint=True, gold=(.020, .016, .012))), shock=(shock, 'girder', 0, dict(paint=True, gold=(.82, .30, .015))), rain=((lambda b: rain(b, W, W)), 'holy_stone', 0, dict(paint=True, gold=(.34, .004, .003))))
