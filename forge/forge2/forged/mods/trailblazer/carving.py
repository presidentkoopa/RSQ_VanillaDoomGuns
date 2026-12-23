"""Trailblazer's marks: the engraver's, the tinker's, the zipper on his sleeve, and what comes up through the Seam. Drawn new; docs/mods/trailblazer/KIT.md says
which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r, turn=0.0):
    c, t = np.asarray(c, float), math.radians(turn)
    return lambda x, y: c + r * np.array([x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)])


def old_sinner(b, c, r, into='raised'):
    """His mark: a skull with a patch over one eye and a smoke in what is left of its mouth."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(-.02, .96), u(-.50, .86), u(-.76, .46), u(-.74, .05), u(-.60, -.16), u(-.46, -.24), u(-.44, -.56), u(-.18, -.66), u(.16, -.66), u(.42, -.56), u(.46, -.24), u(.62, -.14), u(.74, .08), u(.74, .48), u(.46, .86)))
    _poly(b, m, C(u(-.52, .22), u(-.34, .32), u(-.12, .18), u(-.16, -.04), u(-.40, -.08), u(-.55, .04)), 0)
    _dot(b, m, u(-.30, .10), r * .055)
    _poly(b, m, C(u(-.02, -.06), u(-.12, -.28), u(0, -.24), u(.11, -.28)), 0)
    for k in range(6):
        _line(b, l, [u(-.33 + .135 * k, -.40), u(-.32 + .13 * k, -.63)], r * .035)
    _line(b, l, S(u(-.44, -.42), u(0, -.36), u(.44, -.42)), r * .035)
    _poly(b, l, C(u(.08, .26), u(.30, .32), u(.58, .24), u(.60, .02), u(.44, -.14), u(.22, -.12), u(.10, .04)))                      # the patch
    _line(b, l, S(u(.12, .26), u(-.22, .56), u(-.66, .66)), r * .055), _line(b, l, S(u(.56, .22), u(.66, .30), u(.74, .34)), r * .055)
    _line(b, l, S(u(-.44, .74), u(-.34, .56), u(-.42, .46)), r * .03, r * .01)
    s = [u(.18, -.50), u(.92, -.78)]
    _line(b, m, s, r * .17, on=0), _line(b, m, s, r * .11)
    q = [np.asarray(s[1]) + r * np.array([.03, .05]), u(1.02, -.44), u(.84, -.18), u(1.02, .10), u(.90, .40)]                        # smoke
    _line(b, m, S(*q), r * .055, r * .012)
    a = lay(b, m, into, mat=False)
    k = l.astype(np.float32) / 255 * a
    b.put('cut', k)


def lockplate(b, xr, z, tall, into='inlay'):
    """A dead man's hand let into a lock plate: a card spade with an A on either side of it, a screw in each end, straight cuts going out behind like light through shutters."""
    m = _new(b)
    x0, x1 = xr
    O = spline([(x0, z), (x0 + tall * .35, z + tall * .46), (0, z + tall * .52), (x1 - tall * .35, z + tall * .46), (x1, z), (x1 - tall * .35, z - tall * .46), (0, z - tall * .52), (x0 + tall * .35, z - tall * .46)], 10, closed=True)
    d = b.inside(O)
    b.put('raised', np.clip((d - .0) * b.k / 2, 0, 1) * np.clip((.075 - d) * b.k / 2, 0, 1))
    for k in range(-9, 10):                                                                                   # the light: straight, stopping short of the spade
        a = math.radians(k * 10)
        for s in (1, -1):
            e = np.array([s * math.cos(a), math.sin(a)])
            _line(b, m, [np.array([0, z]) + e * tall * .30, np.array([0, z]) + e * tall * 1.6], .026)
    for s in (1, -1):
        A = _in((s * tall * .56, z), tall * .19)
        _poly(b, m, [A(-1.0, -1.15), A(1.0, -1.15), A(1.0, 1.15), A(-1.0, 1.15)], 0)
        _line(b, m, [A(-.62, -.85), A(0, .85), A(.62, -.85)], tall * .055), _line(b, m, [A(-.38, -.25), A(.38, -.25)], tall * .045)
        w = (s * ((x1 - x0) / 2 - tall * .16), z)
        _dot(b, m, w, tall * .085, 0), _dot(b, m, w, tall * .060), _line(b, m, [(w[0] - tall * .05, z - tall * .03), (w[0] + tall * .05, z + tall * .03)], .035, on=0)
    sp = _in((0, z), tall * .24)
    _poly(b, m, C(sp(0, 1.0), sp(-.50, .30), sp(-.86, -.22), sp(-.56, -.60), sp(-.14, -.34), sp(.14, -.34), sp(.56, -.60), sp(.86, -.22), sp(.50, .30))), _poly(b, m, [sp(-.08, -.30), sp(.08, -.30), sp(.28, -.95), sp(-.28, -.95)])
    b.put(into, m.astype(np.float32) / 255 * (d > .11))


def zipper(b, P, wide=.34, into='raised'):
    """The zip on his sleeve: two rows of teeth that take turns, tape either side."""
    m, t = _new(b), _new(b)
    Q = spline(np.asarray(P, float), 30)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    D = np.gradient(Q, axis=0)
    N = np.c_[-D[:, 1], D[:, 0]] / np.maximum(np.linalg.norm(D, axis=1), 1e-6)[:, None]
    for s in (1, -1):
        _line(b, t, Q + N * s * wide * 1.05, wide * .9)
    for k, d in enumerate(np.arange(.05, L[-1], wide * .30)):
        q, n = np.array([np.interp(d, L, Q[:, i]) for i in (0, 1)]), np.array([np.interp(d, L, N[:, i]) for i in (0, 1)])
        s = 1 if k % 2 else -1
        _line(b, m, [q - n * s * wide * .16, q + n * s * wide * .58], wide * .24), _dot(b, m, q - n * s * wide * .16, wide * .15)
    a = m.astype(np.float32) / 255
    b.put('raised', a), b.put('inlay', a)
    for s in (1, -1):
        for d in np.arange(.06, L[-1], .11):
            q, n = np.array([np.interp(d, L, Q[:, i]) for i in (0, 1)]), np.array([np.interp(d, L, N[:, i]) for i in (0, 1)])
            u = np.array([n[1], -n[0]])
            c = q + n * s * wide * 1.36
            w = _new(b)
            _line(b, w, [c - u * .028, c + u * .028], .022)
            b.put('cut', w.astype(np.float32) / 255)


def three_round(b, c, r, into='inlay'):
    """The tinker's sign for three at once: three muzzles leaning together."""
    m, u = _new(b), _in(c, r)
    for k in range(3):
        a = math.pi / 2 + 2 * math.pi * k / 3
        p = u(.48 * math.cos(a), .48 * math.sin(a))
        _dot(b, m, p, r * .42), _dot(b, m, p, r * .27, 0), _dot(b, m, p, r * .09)
    for k in range(3):
        a = math.pi / 2 + 2 * math.pi * k / 3
        _dot(b, m, u(.48 * math.cos(a), .48 * math.sin(a)), r * .27, 0), _dot(b, m, u(.48 * math.cos(a), .48 * math.sin(a)), r * .09)
    _poly(b, m, [u(0, .16), u(.14, -.08), u(-.14, -.08)])
    return lay(b, m, into, mat=False)


def full_wheel(b, c, r, n=6, into='inlay'):
    """The tinker's sign for not stopping: a cylinder seen from behind, every hole full, an arrow round it."""
    m, u = _new(b), _in(c, r)
    _dot(b, m, u(0, 0), r * .70)
    for k in range(n):
        a = 2 * math.pi * k / n + math.pi / n
        _dot(b, m, u(.70 * math.cos(a), .70 * math.sin(a)), r * .13, 0)
        a += math.pi / n
        p = u(.42 * math.cos(a), .42 * math.sin(a))
        _dot(b, m, p, r * .185, 0), _dot(b, m, p, r * .13), _dot(b, m, p, r * .05, 0)
    _dot(b, m, u(0, 0), r * .10, 0)
    t = np.radians(np.linspace(100, -200, 70))
    _line(b, m, [u(.92 * math.cos(a), .92 * math.sin(a)) for a in t], r * .075)
    a = t[-1]
    p, d, o = np.array([.92 * math.cos(a), .92 * math.sin(a)]), np.array([math.sin(a), -math.cos(a)]), np.array([math.cos(a), math.sin(a)])
    _poly(b, m, [u(*(p + d * .24)), u(*(p + o * .15)), u(*(p - o * .15))])
    return lay(b, m, into, mat=False)


def endless(b, c, r, into='raised'):
    """The number that has no end, made of two polished links."""
    m, l, u = _new(b), _new(b), _in(c, r)
    t = np.linspace(0, 2 * math.pi, 160, endpoint=False)
    P = np.array([u(math.cos(a) / (1 + .55 * math.sin(a) ** 2), 1.05 * math.sin(a) * math.cos(a) / (1 + .55 * math.sin(a) ** 2)) for a in t])
    for lo, hi in ((0, 80), (80, 160)):
        q = P[np.arange(lo - 8, hi + 8) % 160]
        _line(b, m, q, r * .34, on=0), _line(b, m, q, r * .25)
        _line(b, l, q[8:-8] + np.array([-.02, .035]) * r, r * .035)
    a = lay(b, m, into, mat=False)
    b.put('inlay', l.astype(np.float32) / 255 * a)


def rift(b, c, r, arms=5, into='inlay'):
    """What the special bombs open: everything goes round and then goes in."""
    m, u = _new(b), _in(c, r)
    for k in range(arms):
        for j, (w, o) in enumerate(((.17, 0), (.05, .32), (.03, .50))):
            t = np.linspace(0, 1, 70)
            q = .10 + .88 * t ** 1.15
            a = 2 * math.pi * k / arms + o + 3.4 * (1 - t) ** 1.25
            _line(b, m, np.array([u(x * math.cos(y), x * math.sin(y)) for x, y in zip(q, a)]), r * w * np.sin(np.linspace(.12, math.pi - .02, 70)) ** .7 + .004)
    _dot(b, m, c, r * .10)
    b.put(into, m.astype(np.float32) / 255)


def buckshot(b, c, r, n=15, seed=5):
    """Where the short one was pointed: holes with bright torn edges, paint gone round each."""
    rng, h, p, m = np.random.default_rng(seed), _new(b), _new(b), _new(b)
    C_ = []
    while len(C_) < n:
        a, q = rng.uniform(0, 6.28), r * math.sqrt(rng.random()) * .92
        x = np.asarray(c, float) + q * np.array([math.cos(a), math.sin(a)])
        if all(np.hypot(*(x - y)) > r * .20 for y in C_):
            C_.append(x)
    for x in C_:
        k = r * rng.uniform(.085, .115)
        P = [x + k * rng.uniform(1.5, 2.6) * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 6.28, 14)[:-1]]
        _poly(b, p, P)
        _dot(b, m, x, k * 1.32), _dot(b, m, x, k * .86, 0), _dot(b, h, x, k * .88)
        for _ in range(3):
            a = rng.uniform(0, 6.28)
            d = np.array([math.cos(a), math.sin(a)])
            _line(b, h, [x + d * k, x + d * k * rng.uniform(1.8, 3.0)], k * .20, .005)
    a = h.astype(np.float32) / 255
    b.put('raised', m.astype(np.float32) / 255 * (1 - a)), b.put('cut', a), b.put('ground', a)
    b.put('inlay', p.astype(np.float32) / 255 * (1 - a) * (1 - m.astype(np.float32) / 255))


def crate_stencil(b, text, at, cap, box_=True, into='inlay'):
    """Painted through tin on the lid of a box: letters with bridges in them, a frame that did not quite take."""
    keep = b.inlay.copy()
    b.inlay[:] = 0
    b.words(text, at, cap, 'inlay', kind='plain', track=.09)
    a = b.inlay.copy()
    ys, xs = np.nonzero(a > .5)
    if len(xs):
        x0, x1, z0, z1 = xs.min() / b.k + b.x0, xs.max() / b.k + b.x0, ys.min() / b.k + b.z0, ys.max() / b.k + b.z0
        br = _new(b)
        for x in np.arange(x0 + cap * .30, x1, cap * .745):
            _line(b, br, [(x, z0 - .05), (x, z1 + .05)], cap * .055)
        a = a * (1 - br.astype(np.float32) / 255)
        if box_:
            f, g = _new(b), .20 * cap + .08
            for p, q in (((x0 - g, z0 - g), (x1 + g, z0 - g)), ((x0 - g, z1 + g), (x1 + g, z1 + g)), ((x0 - g, z0 - g), (x0 - g, z1 + g)), ((x1 + g, z0 - g), (x1 + g, z1 + g))):
                p, q = np.array(p), np.array(q)
                d = (q - p) / np.linalg.norm(q - p)
                m = (p + q) / 2
                _line(b, f, [p + d * .12, m - d * .10], cap * .08), _line(b, f, [m + d * .10, q - d * .12], cap * .08)
            a = np.maximum(a, f.astype(np.float32) / 255)
    n = np.random.default_rng(4).random((b.h // 5 + 2, b.w // 5 + 2)).astype(np.float32)
    n = cv2.GaussianBlur(cv2.resize(n, (b.w, b.h), interpolation=cv2.INTER_CUBIC), (0, 0), 2.0)
    b.inlay = np.maximum(keep, a * np.clip((n - .30) * 12, 0, 1)).astype(np.float32)


def seam(b, c, r, seed=9, into='inlay'):
    """The Seam: a crack in the world, lava in it, plates of black lifting on either side."""
    rng, m = np.random.default_rng(seed), _new(b)

    def crack(p, a, L, w, deep):
        P = [np.asarray(p, float)]
        n = 7 if deep else 5
        for k in range(n):
            a += rng.choice([-1, 1]) * rng.uniform(.15, .55)
            P.append(P[-1] + L / n * np.array([math.cos(a), math.sin(a)]))
        for k in range(n):
            _line(b, m, [P[k], P[k + 1]], w * (1 - .75 * k / n), w * (1 - .75 * (k + 1) / n))
        if deep:
            for k in range(1, n):
                if rng.random() < .75:
                    crack(P[k], a + rng.choice([-1, 1]) * rng.uniform(.7, 1.3), L * rng.uniform(.3, .55), w * .5, deep - 1)
    for a in (.35, .35 + math.pi, 1.9, 1.9 + math.pi * .95):
        crack(c, a, r * 1.05, r * .11, 1)
    q = m.astype(np.float32) / 255
    d = cv2.distanceTransform((q < .5).astype(np.uint8), cv2.DIST_L2, 5) / b.k
    b.put('raised', (np.clip(1 - np.abs(d - .07) / .06, 0, 1) * (q < .5) * .9).astype(np.float32))
    b.put(into, q)


def hot_wing(b, c, r, into='inlay'):
    """Flames down the side, as on a fender: tongues that swell, turn over and run back to nothing, a lighter one inside each."""
    u = _in(c, r)
    m, q = _new(b), _new(b)
    T = [((-.92, .44), (-.45, .58), (.05, .86), (.55, .74), (.98, .86), .30), ((-.92, .16), (-.35, .20), (.15, .46), (.55, .22), (.86, .36), .27), ((-.92, -.10), (-.30, -.08), (.25, .06), (.62, -.16), (1.0, -.04), .29),
         ((-.92, -.34), (-.40, -.38), (.08, -.24), (.40, -.52), (.72, -.44), .25), ((-.92, -.54), (-.45, -.66), (.05, -.62), (.52, -.88), (.96, -.80), .27)]
    for k, w, sh in ((m, 1.0, 0), (q, .42, .10)):
        for a, e, f, g, h, wd in T:
            P = S(u(*a), u(*e), u(f[0] - sh, f[1]), u(g[0] - sh * 1.6, g[1]), u(h[0] - sh * 4.0, h[1]))
            n = np.linspace(0, 1, len(P))
            _line(b, k, P, r * wd * w * np.interp(n, [0, .30, .55, .8, 1], [1.05, 1.12, .66, .30, .015]))
    _poly(b, m, [u(-1.04, -.66), u(-1.04, .60), u(-.72, .60), u(-.62, 0), u(-.72, -.66)])
    a, e = m.astype(np.float32) / 255, q.astype(np.float32) / 255
    b.put(into, a)
    s = cv2.dilate(m, np.ones((9, 9), np.uint8)).astype(np.float32) / 255 - a
    b.put('raised', np.clip(s, 0, 1) * .8), b.put('cut', np.clip(cv2.dilate(q, np.ones((5, 5), np.uint8)).astype(np.float32) / 255 - e, 0, 1))


def cord_wrap(b, xr, zr, step=.42):
    """Green cord wound on the machete's grip: turns that cross in diamonds over the hide."""
    m, l = _new(b), _new(b)
    w, h = xr[1] - xr[0], zr[1] - zr[0]
    n = int(w / step)
    for k in range(-3, n + 3):
        for s in (1, -1):
            x = xr[0] + (k + .5) * step
            P = np.array([(x + s * h * .42 * (t - .5), zr[0] + h * t) for t in np.linspace(0, 1, 24)])
            _line(b, m, P, step * .34, on=0), _line(b, m, P, step * .25)
            for t in np.linspace(.02, .98, 15):
                p = P[0] + (P[-1] - P[0]) * t
                _line(b, l, [p + (-step * .10, -.02), p + (step * .10, .035)], .018)
    a = lay(b, m, 'raised', box(xr, zr), .0, mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a * .7)


_cat = lambda *F: (lambda b: [f(b) for f in F] and None)
W = (-1.8, 1.8)
WHITE, LAVA = (.80, .78, .70), (1.0, .26, .020)
_p = lambda *c: dict(paint=True, gold=c)
SHEET = dict(old_sinner=(lambda b: old_sinner(b, (-.1, -.05), 1.65), 'jacket', 0, dict(proud=(.80, .77, .70), polish=.9, stand=.07)), lockplate=(_cat(lambda b: lockplate(b, W, .62, 1.75), lambda b: lockplate(b, (-1.2, 1.2), -1.15, 1.10)), 'gambler_blue', 0, dict(gold=(.86, .87, .90))), zipper=(_cat(lambda b: zipper(b, [(-1.8, .9), (-.4, .55), (.8, .95), (1.8, .8)]), lambda b: zipper(b, [(-1.8, -.7), (0, -.95), (1.8, -.6)], .46)), 'jacket', 0, dict(gold=(.86, .82, .70), stand=.05)),
             three_round=(lambda b: three_round(b, (0, -.08), 1.75), 'issue_olive', 0, _p(*WHITE)), full_wheel=(lambda b: full_wheel(b, (0, 0), 1.70), 'issue_olive', 0, _p(*WHITE)), endless=(lambda b: endless(b, (0, 0), 1.70), 'gambler_blue', 0, dict(proud=(.86, .87, .90), polish=1.0, gold=(1.0, 1.0, 1.0), stand=.08)),
             rift=(lambda b: rift(b, (0, 0), 1.75), 'pipe_iron', 0, dict(paint=True, gold=(.42, .20, .95), wake=(.30, .10, 1.0))), buckshot=(lambda b: buckshot(b, (0, 0), 1.70), 'junk_yellow', 0, dict(proud=(.80, .80, .82), polish=1.0, paint=True, gold=(.13, .12, .11), stand=.05)),
             stencil=(_cat(lambda b: crate_stencil(b, '2 BORE', (0, .85), .52), lambda b: crate_stencil(b, 'LOUD', (0, -.80), .74)), 'bourbon_wood', 0, _p(.82, .62, .10)), seam=(lambda b: seam(b, (0, 0), 1.75), 'pipe_iron', 0, dict(proud='own', paint=True, gold=LAVA, wake=(1.0, .22, .02))),
             hot_wing=(lambda b: hot_wing(b, (.05, 0), 1.72), 'jacket', 0, _p(1.0, .34, .025)), cord_wrap=(lambda b: cord_wrap(b, W, (-1.3, 1.3)), 'jacket', 0, dict(proud=(.17, .24, .07), polish=1.0, stand=.07)))
