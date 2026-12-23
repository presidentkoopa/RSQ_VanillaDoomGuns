"""What Doom 64's walls and floors have cut, bolted and painted on them. Drawn new; docs/mods/d64/KIT.md says which picture each came from.
Its floors are square tiles with one strong figure in each: rings, stars, crosses of plate. Its hell is bones laid in rows. Nothing is written but stencils."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r, turn=0.0):
    c, co, si = np.asarray(c, float), math.cos(turn), math.sin(turn)
    return lambda x, y: c + r * np.array([x * co - y * si, x * si + y * co])


def _rivets(b, P, r):
    """Round heads standing up, each in its own dark ring."""
    m, d = _new(b), _new(b)
    for p in P:
        _dot(b, m, p, r), _dot(b, d, p, r * 1.55)
    b.put('raised', m.astype(np.float32) / 255)
    b.put('cut', np.clip(d.astype(np.float32) - m, 0, 255) / 255 * .8)


def _gap(b, m, P, w):
    _line(b, m, P, w, on=0)


# ---------------------------------------------------------------- the floors that send you somewhere
def port(b, c, r):
    """The base's teleport pad: rings in rings on a bolted square, a blue eye in the middle and four round it."""
    m, l, u = _new(b), _new(b), _in(c, r)
    t = np.linspace(0, 2 * math.pi, 100)
    ring = lambda q: [u(q * math.cos(a), q * math.sin(a)) for a in t]
    _poly(b, m, [u(-1, -1), u(1, -1), u(1, 1), u(-1, 1)])
    _poly(b, m, ring(.93), 0), _poly(b, m, ring(.88)), _poly(b, m, ring(.60), 0), _poly(b, m, ring(.55)), _poly(b, m, ring(.36), 0), _poly(b, m, ring(.31)), _poly(b, m, ring(.17), 0)
    a = lay(b, m, 'raised', None)
    b.put('ground', b.fill(ring(.93)) * (1 - a))
    for k in range(4):
        q = k * math.pi / 2
        _dot(b, l, u(.74 * math.cos(q), .74 * math.sin(q)), r * .10)
        i = _new(b)
        _dot(b, i, u(.74 * math.cos(q), .74 * math.sin(q)), r * .062)
        b.put('inlay', i.astype(np.float32) / 255)
    b.put('cut', l.astype(np.float32) / 255 * (1 - np.clip(b.inlay * 2, 0, 1)))
    b.raised *= 1 - l.astype(np.float32) / 255
    i = _new(b)
    _dot(b, i, c, r * .125)
    b.put('inlay', i.astype(np.float32) / 255)
    _rivets(b, [u(.74 * math.cos(q), .74 * math.sin(q)) for q in np.radians([30, 60, 120, 150, 210, 240, 300, 330])] + [u(.90 * x, .90 * y) for x in (1, -1) for y in (1, -1)], r * .032)
    for s in (1, -1):                                                 # seams of the square, out from the ring
        b.lines([u(s, .0), u(s * .94, .0)], r * .03), b.lines([u(0, s), u(0, s * .94)], r * .03)


def hell_port(b, c, r):
    """The other side's pad: a star of eight thin points round an eye, green let into the corners."""
    m, l, i, u = _new(b), _new(b), _new(b), _in(c, r)
    _poly(b, m, [u(-1, -1), u(1, -1), u(1, 1), u(-1, 1)])
    for s in (1, -1):
        for q in (1, -1):                                             # corners cut to a triangle with a step, a light in it
            f = lambda x, y: u(s * x, q * y)
            _poly(b, m, [f(.93, .93), f(.52, .93), f(.60, .84), f(.74, .74), f(.84, .60), f(.93, .52)], 0)
            _poly(b, i, [f(.88, .88), f(.66, .88), f(.88, .66)])
    t = np.linspace(0, 2 * math.pi, 100)
    _poly(b, m, [u(.80 * math.cos(a), .80 * math.sin(a)) for a in t], 0), _poly(b, m, [u(.75 * math.cos(a), .75 * math.sin(a)) for a in t])
    star = _new(b)
    P = []
    for k in range(16):
        a = math.pi * k / 8 + math.pi / 2
        R = .30 if k % 2 else (.72 if k % 4 == 0 else .52)
        P.append(u(R * math.cos(a), R * math.sin(a)))
    for p, q in zip(P, P[1:] + P[:1]):
        _line(b, star, [p, q], r * .055)
    for k in range(8):                                                # a groove down every point of it
        a = math.pi * k / 4 + math.pi / 2
        R = .64 if k % 2 == 0 else .46
        _line(b, l, [u(.31 * math.cos(a), .31 * math.sin(a)), u(R * math.cos(a), R * math.sin(a))], r * .05, r * .015)
    a = m.astype(np.float32) / 255
    b.put('raised', np.maximum(a * .0, star.astype(np.float32) / 255))
    b.put('raised', a * (1 - b.fill([u(.75 * math.cos(q), .75 * math.sin(q)) for q in t])))
    b.put('ground', b.fill([u(.80 * math.cos(q), .80 * math.sin(q)) for q in t]) * (1 - np.maximum(star.astype(np.float32) / 255, .55 * b.fill(P))))
    b.put('ground', (1 - a) * b.fill([u(-1, -1), u(1, -1), u(1, 1), u(-1, 1)]) * .9)
    e = _new(b)
    _poly(b, e, C(u(-.25, 0), u(-.10, .115), u(.10, .115), u(.25, 0), u(.10, -.115), u(-.10, -.115)))
    b.put('raised', e.astype(np.float32) / 255)
    d = _new(b)
    _dot(b, d, c, r * .085)
    b.put('inlay', np.maximum(d, i).astype(np.float32) / 255)
    b.raised *= 1 - i.astype(np.float32) / 255
    b.put('cut', l.astype(np.float32) / 255)


def crypt_port(b, c, r):
    """The castle's: eight black windows cut in a circle of cracked stone, a diamond of nothing in the middle."""
    m, i, u = _new(b), _new(b), _in(c, r)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        f = lambda q, d: u(q * math.cos(a + d), q * math.sin(a + d))
        R = [f(.96, d) for d in np.linspace(-.33, .33, 14)]
        _poly(b, m, R + [f(.60, .06), f(.60, -.06)])
        _dot(b, i, f(.80, .0), r * .035)
    _poly(b, m, [u(.27, 0), u(0, .27), u(-.27, 0), u(0, -.27)])
    _line(b, i, [u(-.07, 0), u(.07, 0)], r * .035), _line(b, i, [u(0, -.07), u(0, .07)], r * .035)
    b.put('ground', m.astype(np.float32) / 255)
    e = cv2.dilate(m, np.ones((13, 13), np.uint8)).astype(np.float32) / 255 - m.astype(np.float32) / 255
    b.put('raised', np.clip(e, 0, 1) * .75)
    l, rng = _new(b), np.random.default_rng(3)
    for a, n in ((.35, 5), (1.9, 4), (3.6, 5), (4.9, 4)):             # it is old
        p = np.array([.30 * math.cos(a), .30 * math.sin(a)])
        P = [p]
        for _ in range(n):
            a += rng.uniform(-.8, .8)
            P.append(P[-1] + .10 * np.array([math.cos(a), math.sin(a)]))
        _line(b, l, [u(*q) for q in P], r * .028, r * .006)
    b.put('cut', l.astype(np.float32) / 255)
    b.put('inlay', i.astype(np.float32) / 255)


# ---------------------------------------------------------------- strips that say which key a door wants
def capsules(b, x, zr, w, into='inlay'):
    """A lamp strip: long light, round light, long light, each in its own bolted link."""
    m, i = _new(b), _new(b)
    tall = zr[1] - zr[0]
    n = max(1, round(tall / (w * 3.6)))
    s = tall / n
    for k in range(n):
        z = zr[0] + k * s
        for a, e, q in ((.05, .62, .34), (.70, .95, .30)):
            _poly(b, m, [(x - w * .5, z + a * s + w * .16), (x - w * .32, z + a * s), (x + w * .32, z + a * s), (x + w * .5, z + a * s + w * .16), (x + w * .5, z + e * s - w * .16), (x + w * .32, z + e * s), (x - w * .32, z + e * s), (x - w * .5, z + e * s - w * .16)])
        hole = _new(b)
        _line(b, hole, [(x, z + .18 * s), (x, z + .49 * s)], w * .50), _dot(b, hole, (x, z + .825 * s), w * .25)
        m = np.minimum(m, 255 - hole)
        _line(b, i, [(x, z + .20 * s), (x, z + .47 * s)], w * .32), _dot(b, i, (x, z + .825 * s), w * .17)
    lay(b, m, 'raised', box((x - w * .62, x + w * .62), zr), mat=False)
    b.ground = np.maximum(b.ground - i.astype(np.float32) / 255, 0)
    b.put(into, i.astype(np.float32) / 255)


def imp_skull(b, c, r, into='raised'):
    """One of the little horned heads that stand on each other's shoulders up a door frame."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(0, .50), u(-.40, .40), u(-.50, .05), u(-.30, -.28), u(-.22, -.82), u(.22, -.82), u(.30, -.28), u(.50, .05), u(.40, .40)))
    for s in (1, -1):
        _line(b, m, S(u(s * .30, .34), u(s * .62, .42), u(s * .74, .72), u(s * .56, .98)), r * .24, r * .05)
        _line(b, m, S(u(s * .40, -.10), u(s * .62, -.22), u(s * .60, -.50)), r * .16, r * .06)
        _poly(b, m, [u(s * .10, .02), u(s * .42, .20), u(s * .36, -.08), u(s * .16, -.14)], 0)
        _line(b, l, [u(s * .08, .40), u(s * .16, .14)], r * .05)
        _poly(b, m, [u(s * .03, -.22), u(s * .12, -.40), u(s * .03, -.42)], 0)
    for x in (-.15, -.05, .05, .15):
        _line(b, l, [u(x, -.56), u(x, -.80)], r * .035)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def skull_track(b, x, zr, w):
    n = max(1, round((zr[1] - zr[0]) / (w * 1.62)))
    s = (zr[1] - zr[0]) / n
    b.panel(box((x - w * .92, x + w * .92), zr), rim=w * .10, back=.015)
    for k in range(n):
        imp_skull(b, (x, zr[0] + (k + .50) * s), s * .50)
    b.ground *= 1 - b.raised


# ---------------------------------------------------------------- stars
def strap_star(b, c, r):
    """A star turned on its head, laid out of beams that go over and under one another, more beams behind it."""
    u = _in(c, r)
    P = [u(1.02 * math.cos(math.pi * (.5 + .4 * k) + math.pi), 1.02 * math.sin(math.pi * (.5 + .4 * k) + math.pi)) for k in range(5)]
    b.panel([u(-1.08, -1.08), u(1.08, -1.08), u(1.08, 1.08), u(-1.08, 1.08)], rim=r * .06, back=.015)
    back = _new(b)
    for z in (-.80, .02, .70):
        for d in (-.055, .055):
            _line(b, back, [u(-1.0, z + d), u(1.0, z + d)], r * .05)
    star, l = _new(b), _new(b)
    E = [(P[k], P[(k + 2) % 5]) for k in range(5)]
    for p, q in E:
        _line(b, star, [p, q], r * .17)
    for n, (p, q) in enumerate(E):
        d = (q - p) / np.linalg.norm(q - p)
        o, L = np.array([-d[1], d[0]]) * r * .088, np.linalg.norm(q - p)
        x = p + d * L * .382                                          # each goes over at its first crossing and under at its second
        for s in (1, -1):
            _line(b, l, [x - d * r * .125 + o * s, x + d * r * .125 + o * s], r * .040)
        for t0, t1 in ((.10, .32), (.44, .56), (.68, .90)):
            _line(b, l, [p + d * L * t0, p + d * L * t1], r * .024)
    a, k = star.astype(np.float32) / 255, back.astype(np.float32) / 255
    b.put('raised', np.maximum(a, k * (1 - np.clip(cv2.dilate(star, np.ones((15, 15), np.uint8)).astype(np.float32) / 255, 0, 1)) * .55))
    b.ground *= 1 - b.raised
    b.put('cut', l.astype(np.float32) / 255 * a)


def moon_star(b, c, r, into='cut'):
    """Scratched into its tan walls: a star with a pair of horns standing over it."""
    m, u = _new(b), _in(c, r)
    P = [u(.62 * math.cos(math.pi * (.5 + .4 * k) + math.pi), -.34 + .62 * math.sin(math.pi * (.5 + .4 * k) + math.pi)) for k in range(5)]
    Q = [u(.24 * math.cos(math.pi * (.7 + .4 * k) + math.pi), -.34 + .24 * math.sin(math.pi * (.7 + .4 * k) + math.pi)) for k in range(5)]
    O = [q for p in zip(P, Q) for q in p]
    for p, q in zip(O, O[1:] + O[:1]):
        _line(b, m, [p, q], r * .085)
    t = np.linspace(math.radians(118), math.radians(422), 60)
    _poly(b, m, [u(.60 * math.cos(a), .42 + .56 * math.sin(a)) for a in t] + [u(.41 * math.cos(a), .52 + .47 * math.sin(a)) for a in t[::-1]])
    _poly(b, m, C(u(0, .06), u(-.10, -.02), u(0, -.12), u(.10, -.02)))
    a = m.astype(np.float32) / 255
    b.put(into, a)
    lip = np.clip(cv2.dilate(m, np.ones((11, 11), np.uint8)).astype(np.float32) / 255 - a, 0, 1)
    b.put('raised', np.roll(np.roll(lip, 4, 0), -4, 1) * (1 - a) * .55)


# ---------------------------------------------------------------- plate
def cross_plate(b, c, r):
    """Four notched arms bolted in an X, an eight-sided boss over where they meet."""
    m, u = _new(b), _in(c, r)
    b.put('ground', b.fill([u(-1.06, -1.06), u(1.06, -1.06), u(1.06, 1.06), u(-1.06, 1.06)]) * .85)
    P = []
    for k in range(4):
        f = _in(c, r, math.pi * (k / 2 + .25))
        a = _new(b)
        _poly(b, a, [f(.10, -.15), f(.52, -.15), f(.52, -.26), f(.80, -.26), f(.80, -.15), f(1.10, -.15), f(1.33, 0), f(1.10, .15), f(.80, .15), f(.80, .26), f(.52, .26), f(.52, .15), f(.10, .15)])
        m = np.maximum(m, a)
        P += [f(.66, -.17), f(.66, .17), f(1.04, 0), f(.42, 0)]
    m = np.minimum(m, b.fill([u(-1.0, -1.0), u(1.0, -1.0), u(1.0, 1.0), u(-1.0, 1.0)]) * 255).astype(np.uint8)
    boss = lambda q: [u(q * math.cos(math.pi * (k + .5) / 4), q * math.sin(math.pi * (k + .5) / 4)) for k in range(8)]
    _poly(b, m, boss(.36), 0), _poly(b, m, boss(.32)), _poly(b, m, boss(.17), 0)
    a = m.astype(np.float32) / 255
    b.put('raised', a)
    b.ground *= 1 - a
    i = _new(b)
    _dot(b, i, c, r * .12)
    b.put('inlay', i.astype(np.float32) / 255)
    _rivets(b, P, r * .042)
    for k in range(4):
        f = _in(c, r, math.pi * (k / 2 + .25))
        b.lines([f(.34, 0), f(.36, 0)], r * .02)


def works(b, xr, zr, seed=4):
    """What is behind the panels: slots, louvres, conduits and boxes packed till nothing is left over."""
    rng, m, l, i = np.random.default_rng(seed), _new(b), _new(b), _new(b)
    todo = [(xr[0], xr[1], zr[0], zr[1])]
    while todo:
        x0, x1, z0, z1 = todo.pop()
        w, h = x1 - x0, z1 - z0
        if max(w, h) > .95 or (max(w, h) > .55 and rng.random() < .75):
            t = rng.choice([.33, .42, .5, .6])
            todo += [(x0, x0 + w * t, z0, z1), (x0 + w * t, x1, z0, z1)] if w > h * rng.uniform(.8, 1.25) else [(x0, x1, z0, z0 + h * t), (x0, x1, z0 + h * t, z1)]
            continue
        g = .024
        a, c, d, e = x0 + g, x1 - g, z0 + g, z1 - g
        if min(c - a, e - d) < .05:
            continue
        what = rng.choice(['louvre', 'louvre', 'bars', 'box', 'elbow', 'elbow', 'lamp'])
        if min(c - a, e - d) < .16:
            what = 'pipe'
        if what == 'pipe':
            _poly(b, m, box((a, c), (d, e)))
        elif what in ('louvre', 'bars'):
            n = max(2, int(((e - d) if what == 'louvre' else (c - a)) / .095))
            for k in range(n):
                q = (k + .5) / n
                if what == 'louvre':
                    _line(b, m, [(a + .04, d + (e - d) * q), (c - .04, d + (e - d) * q)], .055)
                else:
                    _line(b, m, [(a + (c - a) * q, d + .04), (a + (c - a) * q, e - .04)], .055)
        elif what == 'elbow':
            n = max(2, int(min(c - a, e - d) / .115))
            f = (lambda x, z: (x, z)) if rng.random() < .5 else (lambda x, z: (a + c - x, d + e - z))
            for k in range(n):                                        # pipes turning a corner together
                q = (k + .5) / n
                x, z = a + (c - a) * q * .85, e - (e - d) * q * .85
                _line(b, m, [f(x, d + .02), f(x, z - .06), f(x + .06, z), f(c - .02, z)], .062)
        else:
            _poly(b, m, box((a, c), (d, e)))
            q = min(c - a, e - d) * .24
            _poly(b, m, box((a + q, c - q), (d + q, e - q)), 0)
            if what == 'lamp':
                _poly(b, i, box((a + q * 1.3, c - q * 1.3), (d + q * 1.3, e - q * 1.3)))
            else:
                _poly(b, m, box((a + q * 1.6, c - q * 1.6), (d + q * 1.6, e - q * 1.6)))
    lay(b, m, 'raised', box(xr, zr), mat=False)
    k = i.astype(np.float32) / 255
    b.ground *= 1 - k
    b.put('inlay', k)


# ---------------------------------------------------------------- bones, water, creepers
def rib_row(b, xr, z, tall):
    """A backbone laid on its side: knuckles along the middle, ribs hooked back from it above and below, scales under them."""
    m, l = _new(b), _new(b)
    n = max(2, round((xr[1] - xr[0]) / (tall * .30)))
    s = (xr[1] - xr[0]) / n
    zm = z + tall / 2
    d = _new(b)
    for k in range(-1, n + 1):
        x = xr[0] + (k + .5) * s
        for y in (1, -1):
            P = S((x + .10 * s, zm + y * tall * .06), (x + .55 * s, zm + y * tall * .20), (x + .20 * s, zm + y * tall * .36), (x - .55 * s, zm + y * tall * .44))
            _line(b, d, P, np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.40, .34, .10]) * s * 1.35, on=255)
            _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.40, .34, .08]) * s)
            _line(b, l, P[4:-6] + (0, y * .06 * s), .035 * s)
    for k in range(n):
        x = xr[0] + (k + .5) * s
        _poly(b, m, C((x - .40 * s, zm), (x - .15 * s, zm + tall * .075), (x + .40 * s, zm + tall * .045), (x + .28 * s, zm), (x + .40 * s, zm - tall * .045), (x - .15 * s, zm - tall * .075)))
        _line(b, l, [(x + .42 * s, zm + tall * .06), (x + .42 * s, zm - tall * .06)], .06 * s)
    for y in (1, -1):
        _line(b, m, [(xr[0], zm + y * tall * .485), (xr[1], zm + y * tall * .485)], tall * .035)
    a = lay(b, m, 'raised', box(xr, (z, z + tall)), mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


def surf(b, xr, z, tall):
    """The wave that runs round its grey temples."""
    m = _new(b)
    n = max(1, round((xr[1] - xr[0]) / (tall * 1.25)))
    s = (xr[1] - xr[0]) / n
    for k in range(-1, n + 1):
        o = xr[0] + k * s
        u = lambda x, y: (o + x * s, z + y * tall)
        t = np.linspace(0, 1, 40)
        th, R = math.radians(215) - math.radians(470) * t, .47 - .38 * t ** .8
        P = np.vstack([[u(-.50, .10), u(-.22, .10)], [u(.56 + R[j] * math.cos(th[j]) / 1.25, .52 + R[j] * math.sin(th[j])) for j in range(40)]])
        P = spline(P, 3)
        _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .15, .8, 1], [.10, .15, .10, .12]) * tall)
    _line(b, m, [(xr[0], z + .04 * tall), (xr[1], z + .04 * tall)], .10 * tall)
    lay(b, m, 'cut', box(xr, (z - .05 * tall, z + 1.0 * tall)))


def steps(b, xr, z, tall):
    """And the notch that runs under it."""
    m = _new(b)
    n = max(1, round((xr[1] - xr[0]) / (tall * 1.7)))
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        o = xr[0] + k * s
        u = lambda x, y: (o + x * s, z + y * tall)
        _poly(b, m, [u(0, .5), u(.25, .5), u(.25, .0), u(.75, .0), u(.75, .5), u(1.0, .5), u(1.0, .78), u(.52, .78), u(.52, .28), u(.48, .28), u(.48, .78), u(0, .78)])
    lay(b, m, 'cut')


def creeper(b, xr, zr, w=.10, seed=2, into='raised'):
    """The vine that gets into everything there: green on stone, orange on brick, the same knuckled growth."""
    rng, m = np.random.default_rng(seed), _new(b)
    def go(p, a, w, n):
        P = [np.array(p, float)]
        for k in range(n):
            a += rng.uniform(-.75, .75)
            P.append(P[-1] + w * 1.9 * np.array([math.cos(a), math.sin(a)]))
            if w > .022 and rng.random() < .24:
                go(P[-1], a + rng.choice([-1, 1]) * rng.uniform(.7, 1.3), w * .66, int(n * .62))
        Q = spline(P, 4)
        _line(b, m, Q, w * np.linspace(1, .35, len(Q)) * (1 + .22 * np.sin(np.arange(len(Q)) * 1.3)))
    for k in range(4):
        x = xr[0] + (xr[1] - xr[0]) * (k + rng.uniform(.2, .8)) / 4
        go((x, zr[0] if k % 2 else zr[1]), math.pi / 2 * (1 if k % 2 else -1), w, 20)
    a = m.astype(np.float32) / 255 * (b.inside(box(xr, zr)) > 0)
    b.put(into, a)
    shade = np.clip(cv2.dilate(m, np.ones((9, 9), np.uint8)).astype(np.float32) / 255 - a, 0, 1)
    b.put('cut', shade * .7 * (b.inside(box(xr, zr)) > 0))


# ---------------------------------------------------------------- what is painted
def palm(b, c, r, word='LOCK'):
    """The reader by a locked door: the light shape of a hand, and what the door thinks about it."""
    u = _in(c, r)
    b.panel([u(-.95, -1.0), u(.95, -1.0), u(.95, 1.0), u(-.95, 1.0)], rim=r * .10, back=.015)
    m = _new(b)
    tips = [(-.60, .18, -.34, -.18), (-.34, .60, -.24, .02), (-.07, .70, -.05, .04), (.20, .62, .14, .02), (.44, .42, .30, -.04)]
    solid = _new(b)
    for x, z, a, e in tips:
        _line(b, solid, [u(a, e), u(x, z)], r * .235, r * .20)
    _poly(b, solid, C(u(-.38, -.14), u(-.30, .10), u(.0, .14), u(.36, .06), u(.42, -.20), u(.26, -.56), u(-.18, -.58)))
    inner = cv2.erode(solid, np.ones((int(r * .055 * b.k) * 2 + 1,) * 2, np.uint8))
    m = np.clip(solid.astype(int) - inner, 0, 255).astype(np.uint8)
    for q in (.30, .20, .10):                                         # the loops it reads
        for s in np.linspace(.25, 1.0, 3)[:1]:
            t = np.linspace(-.2, math.pi + .2, 24)
            _line(b, m, [u(.02 + q * .85 * math.cos(a), -.36 + q * math.sin(a)) for a in t], r * .04)
    b.put('inlay', m.astype(np.float32) / 255)
    b.words(word, u(.16, -.79), cap=r * .20, into='inlay', kind='plain', track=.05)
    b.ground *= 1 - b.inlay
    _rivets(b, [u(x * .88, y * .93) for x in (1, -1) for y in (1, -1)], r * .03)


def crate(b, xr, zr, number='3-B'):
    """Stencilled on what they shipped here: a bay number, which way is up, yellow and black along the bottom."""
    w, h = xr[1] - xr[0], zr[1] - zr[0]
    u = lambda x, y: (xr[0] + x * w, zr[0] + y * h)
    b.words(number, u(.5, .72), cap=h * .36, into='inlay', kind='plain', track=.12)
    for k, up in enumerate((0, 1)):                                   # this way up; keep it dry
        f = lambda x, y: u(.10 + .24 * k + .19 * x, .22 + .22 * y)
        for a, e in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))):
            b.lines([f(*a), f(*e)], h * .016, 'inlay')
        if up:
            t = np.linspace(0, math.pi, 20)
            b.put('inlay', b.fill([f(.5 + .36 * math.cos(a), .52 + .30 * math.sin(a)) for a in t])), b.lines([f(.5, .52), f(.5, .22), f(.62, .18), f(.66, .30)], h * .016, 'inlay')
        else:
            for x in (.30, .70):
                b.put('inlay', b.fill([f(x - .16, .52), f(x, .84), f(x + .16, .52), f(x + .06, .52), f(x + .06, .16), f(x - .06, .16), f(x - .06, .52)]))
    f = lambda x, y: u(.62 + .30 * x, .22 + .22 * y)                  # a barcode nobody scans now
    rng, x = np.random.default_rng(6), 0
    while x < 1:
        q = rng.choice([.02, .04, .06])
        b.put('inlay', b.fill(box((f(x, 0)[0], f(min(1, x + q), 0)[0]), (f(0, 0)[1], f(0, 1)[1]))))
        x += q + rng.choice([.03, .05])
    n = 7
    for k in range(-1, n):
        P = np.array([u((k + .5 * 0) / n, 0), u((k + .5) / n, 0), u((k + 1.05) / n, .13), u((k + .55) / n, .13)])
        P[:, 0] = P[:, 0].clip(*xr)
        b.put('inlay', b.fill(P))
    b.lines([u(0, .155), u(1, .155)], h * .02, 'cut'), b.lines([u(0, 1), u(1, 1)], h * .02, 'cut')
    n_ = np.random.default_rng(2)                                     # rubbed: paint goes first where things are dragged
    q = cv2.GaussianBlur(cv2.resize(n_.random((b.h // 5, b.w // 5)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC), (0, 0), 2.0)
    big = cv2.resize(n_.random((5, 5)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.inlay *= np.clip((q + .30 * big - .33) * 9, 0, 1)


_f = dict(proud='own')
W = (-1.8, 1.8)
BLUE, GREEN, RED, AMBER = (.02, .30, 1.0), (.05, .85, .16), (.85, .02, .02), (1.0, .42, .03)
_l = lambda c: dict(paint=True, gold=c, proud='own')
# name: (how it is drawn, what on, blood thrown at it 0..1, how it is cut)
SHEET = dict(port=(lambda b: port(b, (0, 0), 1.75), 'lilac_plate', 0, _l(BLUE)), hell_port=(lambda b: hell_port(b, (0, 0), 1.75), 'rib_bronze', 0, _l((.02, .80, .55))), crypt_port=(lambda b: crypt_port(b, (0, 0), 1.85), 'drab_plate', 0, _l((.95, .05, .02))),
             tracks=(lambda b: [capsules(b, x, W, .85) for x in (-1.2, 0, 1.2)], 'lilac_plate', 0, _l((1.0, .06, .06))), skull_track=(lambda b: [skull_track(b, x, W, .80) for x in (-.95, .95)], 'face_bronze', 0, _f), strap_star=(lambda b: strap_star(b, (0, 0), 1.65), 'rib_bronze', 0, _f),
             moon_star=(lambda b: moon_star(b, (0, 0), 1.7), 'drab_plate', 0, _f), cross_plate=(lambda b: cross_plate(b, (0, 0), 1.75), 'lilac_plate', 0, _l((1.0, .95, .80))), works=(lambda b: works(b, W, W), 'violet_steel', 0, _l(BLUE)), rib_row=(lambda b: [rib_row(b, W, z, 1.72) for z in (-1.80, .08)], 'rib_bronze', 0, _f),
             surf=(lambda b: [surf(b, W, .55, 1.0), steps(b, W, -1.0, .85)], 'lilac_plate', 0, _f), creeper=(lambda b: creeper(b, W, W), 'orange_rust', 0, dict(proud=(.05, .26, .03), polish=1.0)), palm=(lambda b: palm(b, (0, 0), 1.75), 'violet_steel', 0, _l(AMBER)),
             crate=(lambda b: crate(b, (-1.7, 1.7), (-1.7, 1.7)), 'drab_plate', 0, dict(paint=True, gold=(.62, .56, .40))))
