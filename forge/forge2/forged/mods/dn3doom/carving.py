"""What Duke Nukem 3D's world stamps, stencils, scratches and splashes on things. Drawn new; docs/mods/dn3doom/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def _wedge(c, r0, r1, a0, a1, n=16):
    A, B = np.linspace(a0, a1, n), np.linspace(a1, a0, n)
    return [(c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a)) for a in A] + [(c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a)) for a in B]


def _noise(b, cell, seed):
    rng = np.random.default_rng(seed)
    return cv2.resize(rng.random((max(4, b.h // cell), max(4, b.w // cell))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)


def _wear(b, a, seed=9, big=40, fine=4, at=.20):
    """Paint that has been rubbed: gone in patches."""
    return (a * np.clip((_noise(b, big, seed) * .55 + _noise(b, fine, seed + 1) * .45 - at) * 9, 0, 1)).astype(np.float32)


# ---- cast and stamped
def trefoil(b, c, r, into='raised', rim=True, cracked=True, seed=3):
    """Three blades round a hub, as it is cast into the side of every shotgun: a plain warning sign, its plate cracked."""
    m, l = _new(b), _new(b)
    if rim:
        _dot(b, m, c, r), _dot(b, m, c, r * .87, 0)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        _poly(b, m, _wedge(c, r * .26, r * .76, a - math.radians(29), a + math.radians(29)))
    _dot(b, m, c, r * .165)
    if cracked:
        rng = np.random.default_rng(seed)
        for k in range(7):
            a, q = rng.uniform(0, 2 * math.pi), rng.uniform(.3, .8)
            P = [np.array([c[0] + r * q * math.cos(a), c[1] + r * q * math.sin(a)])]
            d = rng.uniform(0, 2 * math.pi)
            for _ in range(rng.integers(4, 9)):
                d += rng.uniform(-.9, .9)
                P.append(P[-1] + r * .085 * np.array([math.cos(d), math.sin(d)]))
            _line(b, l, P, r * .020, r * .006)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def sun_badge(b, c, r, into='raised'):
    """The card's sign: a disc between four short bars and four chevrons, everything pointing in."""
    m = _new(b)
    c = np.asarray(c, float)
    _dot(b, m, c, r * .27)
    for k in range(8):
        a = math.pi * k / 4
        o, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        if k % 2:
            for q in (.52, .74):
                _line(b, m, [c + r * (o * (q + .16) + t * .20), c + r * (o * q), c + r * (o * (q + .16) - t * .20)], r * .085)
        else:
            _poly(b, m, [c + r * (o * .40 + t * .075), c + r * (o * .96 + t * .15), c + r * (o * .96 - t * .15), c + r * (o * .40 - t * .075)])
    return lay(b, m, into)


def tread(b, xr, zr, size=.62, into='raised'):
    """The sole of the Boot: chevron lugs back to back, bars down the edges. For any grip that must not slip."""
    m = _new(b)
    n, k = int((zr[1] - zr[0]) / size) + 1, (xr[1] - xr[0]) / 2
    mid = (xr[0] + xr[1]) / 2
    for j in range(-1, n + 1):
        z = zr[0] + size * j
        for s in (1, -1):
            f = lambda x, y: (mid + s * x * k, z + y * size)
            _poly(b, m, [f(.06, .05), f(.34, .42), f(.34, .86), f(.06, .49)]), _poly(b, m, [f(.42, .50), f(.70, .13), f(.70, .57), f(.42, .94)])
            _poly(b, m, [f(.79, .10), f(.97, .10), f(.97, .72), f(.79, .72)])
    return lay(b, m, into, box(xr, zr) if into == 'raised' else None, mat=False)


def keypad(b, c, w, into='raised', cols=3, rows=4):
    """Twelve keys and their numbers, off the trip bomb."""
    s = w / cols
    m, x0, z0 = _new(b), c[0] - w / 2, c[1] + rows * s / 2
    for j in range(rows):
        for i in range(cols):
            x, z = x0 + (i + .5) * s, z0 - (j + .5) * s
            h = s * .37
            _poly(b, m, spline([(x - h, z - h * .7), (x - h * .7, z - h), (x + h * .7, z - h), (x + h, z - h * .7), (x + h, z + h * .7), (x + h * .7, z + h), (x - h * .7, z + h), (x - h, z + h * .7)], 4, closed=True))
    a = lay(b, m, into, [(x0 - s * .12, z0 - rows * s - s * .12), (x0 + w + s * .12, z0 - rows * s - s * .12), (x0 + w + s * .12, z0 + s * .12), (x0 - s * .12, z0 + s * .12)] if into == 'raised' else None, mat=False)
    q = type(b)((b.x0, b.x1), (b.z0, b.z1), b.k)
    for j in range(rows):
        for i in range(cols):
            q.words('123456789*0#'[j * cols + i], (x0 + (i + .5) * s, z0 - (j + .5) * s), s * .34, 'inlay', kind='plain')
    b.put('cut', q.inlay * a)


def lamps(b, xr, z, tall, n=9, lit=6, into='inlay'):
    """The ticks down the sides of the shrinker's cage: little blocks in a frame, as many alight as it has charge. The lit ones are `inlay`."""
    s, m, f = (xr[1] - xr[0]) / n, _new(b), _new(b)
    for k in range(n):
        x = xr[0] + k * s
        P = [(x + s * .16, z), (x + s * .66, z), (x + s * .84, z + tall), (x + s * .34, z + tall)]
        _poly(b, f, [(x + s * .06, z - s * .12), (x + s * .72, z - s * .12), (x + s * .96, z + tall + s * .12), (x + s * .28, z + tall + s * .12)])
        _poly(b, f, P, 0)
        _poly(b, m, P) if k < lit else None
    b.put('raised', f.astype(np.float32) / 255), b.put(into, m.astype(np.float32) / 255)


def scope_bars(b, c, w, h, into='inlay'):
    """The map scanner's screen: bars that go wide, narrow and wide again, in a stamped frame."""
    m, f = _new(b), _new(b)
    x, z = c
    _poly(b, f, box((x - w * .62, x + w * .62), (z - h * .62, z + h * .62))), _poly(b, f, box((x - w * .53, x + w * .53), (z - h * .54, z + h * .54)), 0)
    for s in (1, -1):
        for t in (1, -1):
            _poly(b, f, [(x + s * w * .62, z + t * h * .62), (x + s * w * .72, z + t * h * .70), (x + s * w * .72, z + t * h * .30), (x + s * w * .62, z + t * h * .22)])
    for k in range(9):
        q = z + h * (.44 - .11 * k)
        _line(b, m, [(x - w * (.10 + .092 * abs(k - 4)), q), (x + w * (.10 + .092 * abs(k - 4)), q)], h * .052)
    b.put('raised', f.astype(np.float32) / 255), b.put(into, m.astype(np.float32) / 255)


# ---- engraved and printed
def rosette(b, c, r, into='cut', n=24):
    """Banknote work: lines that wind round and round and never meet, a dollar sign in the middle."""
    m = _new(b)
    t = np.linspace(0, 2 * math.pi, 900)
    for k, (q, a, w) in enumerate(((.92, .07, .012), (.84, .09, .010), (.72, .10, .010), (.60, .10, .010))):
        for ph in (0, math.pi):
            R = r * (q + a * np.sin(n * t + ph))
            _line(b, m, np.c_[c[0] + R * np.cos(t), c[1] + R * np.sin(t)], r * w)
    _dot(b, m, c, r * 1.0, line=r * .02), _dot(b, m, c, r * .46, line=r * .02)
    b.put(into, m.astype(np.float32) / 255)
    b.words('$', c, r * .56, into, kind='roman')


def palm(b, c, r, into='raised'):
    """A palm in front of a setting sun cut into bars, waves under it: off his credit card."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _dot(b, m, u(0, .10), r * .72)
    for k, z in enumerate((-.02, -.17, -.30, -.41, -.50)):
        _line(b, m, [u(-1, z), u(1, z)], r * (.026 + .012 * k), on=0)
    _poly(b, m, box((c[0] - r, c[0] + r), (c[1] - r, c[1] - r * .56)), 0)
    keep = _new(b)
    T = S(u(.42, -.62), u(.30, -.20), u(.24, .18), u(.34, .52))
    top = T[-1]
    fr = [(-2.85, .74), (-3.35, .62), (2.35, .66), (1.72, .50), (.75, .60), (.12, .66), (-.55, .56)]
    for q, w0 in ((keep, .05), (m, 0)):
        _line(b, q, T, r * (.115 + w0 * 1.4), r * (.070 + w0 * 1.4))
        for a, L in fr:
            d = np.array([math.cos(a), math.sin(a)])
            P = S(top, top + r * (d * L * .45 + (0, .13)), top + r * (d * L * .85 + (0, -.02)), top + r * (d * L + (0, -.24)))
            nn = len(P)
            for i in range(2, nn, 2):
                t = P[i] - P[i - 1]
                t /= np.linalg.norm(t)
                for s in (1, -1):
                    e = np.array([-t[1], t[0]]) * s
                    _line(b, q, [P[i], P[i] + r * (e * .13 + t * .07 + (0, -.05)) * (1 - .55 * i / nn)], r * (.030 + w0), r * (.008 + w0))
            _line(b, q, P, r * (.036 + w0), r * (.012 + w0))
        if q is keep:
            m[:] = np.minimum(m, 255 - keep)
    for k in range(7):
        t = k / 7
        _line(b, l, S(u(.36 - .12 * t, -.52 + 1.0 * t), u(.42 - .16 * t, -.55 + 1.0 * t)), r * .012)
    for k, z in enumerate((-.68, -.80, -.92)):
        x = np.linspace(-.95 + .12 * k, .95 - .12 * k, 90)
        _line(b, m, [u(v, z + .030 * math.sin(v * 13 + k * 1.7)) for v in x], r * .045)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def flames(b, xr, z, tall, n=5, into='inlay', seed=2):
    """Paint-shop flames along a barrel: long tongues all blown one way (to +x), each with a hole in its root."""
    rng, m = np.random.default_rng(seed), _new(b)
    W, s = xr[1] - xr[0], tall / n
    _poly(b, m, box((xr[0], xr[0] + W * .16), (z, z + tall)))
    for k in range(n):
        q, L, d = z + (k + .5) * s, W * rng.uniform(.55, .98) * (1 if k % 2 == 0 else .72), s * rng.uniform(-.5, .5)
        x = xr[0] + W * .12
        _poly(b, m, S((x, q + s * .56), (x + L * .28, q + s * .42), (x + L * .60, q + s * .12 + d), (x + L, q + d * 1.5)).tolist() + S((x + L, q + d * 1.5), (x + L * .52, q - s * .22 + d), (x + L * .25, q - s * .36), (x, q - s * .56)).tolist())
    for k in range(n - 1):
        q, L = z + (k + 1) * s, W * rng.uniform(.10, .20)
        _poly(b, m, C((xr[0] + W * .10, q), (xr[0] + W * .14, q + s * .20), (xr[0] + W * .14 + L * .5, q + s * .10), (xr[0] + W * .14 + L, q), (xr[0] + W * .14 + L * .5, q - s * .12), (xr[0] + W * .14, q - s * .20)), 0)
    b.put(into, m.astype(np.float32) / 255)


def barcode(b, xr, zr, into='inlay', seed=7, number='90210'):
    """Bars and a number, off a key card."""
    rng, m = np.random.default_rng(seed), _new(b)
    x, tall = xr[0], zr[1] - zr[0]
    while x < xr[1]:
        w = (xr[1] - xr[0]) * rng.choice([.008, .008, .016, .024])
        _poly(b, m, box((x, min(xr[1], x + w)), (zr[0] + tall * .26, zr[1])))
        x += w + (xr[1] - xr[0]) * rng.choice([.008, .012, .018])
    b.put(into, m.astype(np.float32) / 255)
    b.words(number, ((xr[0] + xr[1]) / 2, zr[0] + tall * .09), tall * .15, into, kind='mono', track=tall * .10)


def stencil(b, lines, at, cap, into='inlay', seed=5):
    """Sprayed on through card, worn."""
    q = type(b)((b.x0, b.x1), (b.z0, b.z1), b.k)
    n = len(lines)
    for i, t in enumerate(lines):
        q.words(t, (at[0], at[1] + ((n - 1) / 2 - i) * cap * 1.4), cap, 'inlay', kind='plain')
    a = q.inlay
    x = np.mgrid[0:b.h, 0:b.w][1] / b.k
    a = a * (np.abs((x / (cap * .52)) % 1 - .5) > .045)
    b.put(into, _wear(b, a, seed))


def chevrons(b, xr, z, tall, into='inlay', step=None, seed=4):
    """The black and yellow band, all of it leaning, chipped."""
    step, m = step or tall * .9, _new(b)
    x = xr[0] - tall
    while x < xr[1]:
        _poly(b, m, [(x, z), (x + step * .5, z), (x + step * .5 + tall, z + tall), (x + tall, z + tall)])
        x += step
    a = m.astype(np.float32) / 255 * b.fill(box(xr, (z, z + tall)))
    b.put(into, _wear(b, a, seed, 30, 3, .16))


# ---- what happened to it
def tally(b, at, tall, n=13, into='cut', seed=6):
    """How many so far, in fives, with a nail."""
    rng, m = np.random.default_rng(seed), _new(b)
    x, z = at
    k = 0
    while k < n:
        g = min(5, n - k)
        for j in range(min(4, g)):
            o = rng.uniform(-.04, .04, 4) * tall
            _line(b, m, S((x + o[0], z + tall + o[1]), (x + rng.uniform(-.03, .03) * tall, z + tall / 2), (x + o[2], z + o[3])), tall * .060, tall * .030)
            x += tall * .22
        if g == 5:
            _line(b, m, S((x - tall * 1.05, z + tall * .18), (x - tall * .5, z + tall * .52), (x + tall * .08, z + tall * .84)), tall * .065, tall * .025)
        x += tall * .34
        k += g
    b.put(into, m.astype(np.float32) / 255)


def holes(b, P, r=.16, seed=8):
    """Shot at. Each a punched hole, its rim pushed up, cracks out of it, the paint gone round it."""
    rng, d, m, l = np.random.default_rng(seed), _new(b), _new(b), _new(b)
    for x, z in P:
        q = r * rng.uniform(.8, 1.2)
        R = [(x + q * k * math.cos(a), z + q * k * math.sin(a)) for a, k in zip(np.linspace(0, 2 * math.pi, 15, endpoint=False), rng.uniform(1.45, 2.1, 15))]
        _poly(b, m, spline(R, 4, closed=True))
        _poly(b, d, spline([(x + q * k * math.cos(a), z + q * k * math.sin(a)) for a, k in zip(np.linspace(0, 2 * math.pi, 11, endpoint=False), rng.uniform(.85, 1.1, 11))], 4, closed=True))
        for _ in range(rng.integers(4, 7)):
            a = rng.uniform(0, 2 * math.pi)
            p, L = [np.array([x + q * math.cos(a), z + q * math.sin(a)])], q * rng.uniform(1.5, 3.4)
            for _ in range(5):
                a += rng.uniform(-.35, .35)
                p.append(p[-1] + L / 5 * np.array([math.cos(a), math.sin(a)]))
            _line(b, l, p, q * .16, q * .03)
    D = d.astype(np.float32) / 255
    b.put('raised', np.clip(m.astype(np.float32) / 255 - D, 0, 1)), b.put('ground', D), b.put('cut', np.maximum(l.astype(np.float32) / 255 * (1 - D), D))


def slimed(b, xr, z, long, seed=12, into='inlay', n=11):
    """Something hatched above it: a sheet of slime along the top, ropes of it hanging, each ending in a drop."""
    rng, m = np.random.default_rng(seed), _new(b)
    W = xr[1] - xr[0]
    x = np.linspace(xr[0], xr[1], 120)
    e = z - long * (.10 + .06 * np.sin(x * 5.1) + .05 * np.sin(x * 11.7 + 2))
    _poly(b, m, [(xr[0], z + long)] + list(zip(x, e)) + [(xr[1], z + long)])
    for k in range(n):
        o = xr[0] + W * (k + rng.uniform(.15, .85)) / n
        L, w = long * rng.uniform(.18, .95), W * rng.uniform(.018, .042)
        P = [(o + .025 * W * math.sin(3 * t + k) * t, z - L * t) for t in np.linspace(-.05, 1, 26)]
        _line(b, m, P, np.interp(np.linspace(0, 1, 26), [0, .12, .7, 1], [w * 3.4, w * 1.5, w * .62, w * .8]))
        _dot(b, m, P[-1], w * .92), _dot(b, m, (P[-1][0], P[-1][1] - w * .3), w * .80)
    for _ in range(9):
        _dot(b, m, (rng.uniform(*xr), z - long * rng.uniform(.4, 1.0)), W * rng.uniform(.006, .016))
    b.put(into, m.astype(np.float32) / 255)


YELLOW, WHITE, SLIME, RED, FIRE = (.76, .46, .020), (.68, .66, .60), (.170, .260, .030), (.58, .020, .012), (.86, .200, .014)
_f = dict(proud='own')
W = (-1.75, 1.75)
# name: (how it is drawn, what on, blood (Blood's own; none here), how it is cut)
SHEET = dict(trefoil=(lambda b: trefoil(b, (0, 0), 1.75), 'duke_black', 0, dict(proud=(.80, .50, .06), polish=.9)), sun_badge=(lambda b: sun_badge(b, (0, 0), 1.7), 'burner_red', 0, dict(proud=(.70, .66, .64), polish=.95)), tread=(lambda b: tread(b, W, W), 'rubber', 0, dict(proud=(.060, .055, .052), polish=.8, stand=.16)), keypad=(lambda b: keypad(b, (0, 0), 2.5), 'duke_black', 0, dict(proud=(.62, .56, .56), polish=.95)),
             lamps=(lambda b: (lamps(b, W, .55, .75), lamps(b, W, -1.25, .75, lit=3)), 'alien_mauve', 0, dict(gold=YELLOW, paint=True)), scope_bars=(lambda b: scope_bars(b, (0, 0), 2.4, 2.5), 'duke_black', 0, dict(gold=(.95, .02, .01), paint=True)),
             rosette=(lambda b: rosette(b, (0, 0), 1.75), 'dish_white', 0, dict(ground=(.020, .060, .022))), palm=(lambda b: palm(b, (0, 0), 1.75), 'tube_steel', 0, dict(proud=(.95, .55, .16), polish=.8)), flames=(lambda b: flames(b, (-2.0, 1.9), -1.4, 2.8), 'duke_black', 0, dict(gold=FIRE, paint=True)),
             barcode=(lambda b: barcode(b, W, (-1.1, 1.1)), 'dish_white', 0, dict(gold=(.010, .010, .012), paint=True)), stencil=(lambda b: stencil(b, ['HIGH', 'VOLTAGE'], (0, 0), .50), 'freezer_yellow', 0, dict(gold=(.012, .011, .010), paint=True)), chevrons=(lambda b: (chevrons(b, (-2, 2), .4, .95), chevrons(b, (-2, 2), -1.5, .95)), 'tube_steel', 0, dict(gold=YELLOW, paint=True)),
             tally=(lambda b: (tally(b, (-1.65, .35), 1.15, 14), tally(b, (-1.65, -1.35), 1.15, 9, seed=9)), 'duke_black', 0, dict(ground=(.42, .38, .36))), holes=(lambda b: holes(b, [(-.9, .8), (.5, 1.05), (.95, -.35), (-.35, -.6), (-1.2, -1.15), (.25, -1.4)], .20), 'freezer_yellow', 0, _f), slimed=(lambda b: slimed(b, (-2, 2), 1.0, 2.7), 'tube_steel', 0, dict(gold=SLIME, paint=True)))
