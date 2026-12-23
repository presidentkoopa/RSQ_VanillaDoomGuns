"""What is painted, bolted and grown on Paranoidiac's walls. Drawn new; docs/mods/paranoidiac/KIT.md says which picture each came from. No badge of the place itself is drawn: its signs, not its emblem.
Half is a workplace, so half of it is notices. The other half grew."""
import math

import cv2
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
L = np.linspace


def _in(c, r, turn=0.0):
    c, co, si = np.asarray(c, float), math.cos(turn), math.sin(turn)
    return lambda x, y: c + r * np.array([x * co - y * si, x * si + y * co])


def _put(b, l, m, k=1.0):
    b.put(l, m.astype(np.float32) / 255 * k)


def _wear(b, seed=2, much=.33):
    """Paint goes first where people walk."""
    n = np.random.default_rng(seed)
    q = cv2.GaussianBlur(cv2.resize(n.random((b.h // 5, b.w // 5)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC), (0, 0), 2.0)
    big = cv2.resize(n.random((5, 5)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.inlay *= np.clip((q + .30 * big - much) * 9, 0, 1)


def _bolts(b, P, r):
    m, d = _new(b), _new(b)
    for p in P:
        _dot(b, m, p, r), _dot(b, d, p, r * 1.5), _line(b, d, [np.asarray(p) - (r * .6, 0), np.asarray(p) + (r * .6, 0)], r * .35)
    _put(b, 'raised', m)
    b.put('cut', np.clip(d.astype(int) - m, 0, 255) / 255 * .8)


# ---------------------------------------------------------------- notices
def way(b, xr, zr, text='TEST LAB'):
    """Three stripes along a corridor, and what the top one leads to."""
    w, h = xr[1] - xr[0], zr[1] - zr[0]
    b.put('inlay', b.fill(box(xr, (zr[1] - h * .46, zr[1]))))
    for k in (0, 1):
        b.put('inlay', b.fill(box(xr, (zr[0] + k * h * .24, zr[0] + k * h * .24 + h * .13))))
    t = b.inlay.copy()
    b.inlay[:] = 0
    b.words(text, (xr[0] + w * .625, zr[1] - h * .23), cap=h * .145, into='inlay', kind='plain', track=.02)
    a = _new(b)
    u = lambda x, y: (xr[0] + x * w, zr[1] - h * .23 + y * h)
    _poly(b, a, [u(.04, 0), u(.13, .13), u(.13, .055), u(.24, .055), u(.24, -.055), u(.13, -.055), u(.13, -.13)])
    b.inlay = t * (1 - np.maximum(b.inlay, a.astype(np.float32) / 255))
    _wear(b, 3, .28)


def door_plate(b, c, r, top='LAB', name='B-104'):
    u = _in(c, r)
    P = [u(-1, -.62), u(1, -.62), u(1, .62), u(-1, .62)]
    b.panel(P, rim=r * .045, back=.012)
    b.ground *= 0
    b.put('raised', b.fill([u(-.95, .06), u(.95, .06), u(.95, .57), u(-.95, .57)]) * .8)
    b.put('inlay', b.fill([u(-.95, .06), u(.95, .06), u(.95, .57), u(-.95, .57)]))
    keep = b.inlay.copy()
    b.inlay[:] = 0
    b.words(top, u(0, .315), cap=r * .28, into='inlay', kind='plain')
    b.inlay = keep * (1 - b.inlay)
    b.words(name, u(0, -.27), cap=r * .36, into='cut', kind='plain')
    _bolts(b, [u(x, y) for x in (-.90, .90) for y in (-.52, .52)], r * .035)


def tri(b, c, r, what='flame'):
    """A warning on three sides: flame, or volts."""
    m, u = _new(b), _in(c, r)
    q = lambda k: [u(k * 1.08 * math.sin(a), -.14 + k * 1.08 * math.cos(a)) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3)]
    o = _new(b)
    P = q(.96)
    for a, e in zip(P, P[1:] + P[:1]):
        _line(b, m, [a, e], r * .15)
    if what == 'flame':
        _poly(b, m, C(u(.0, -.50), u(-.26, -.42), u(-.33, -.16), u(-.20, .06), u(-.19, -.10), u(-.10, .10), u(-.02, .46), u(.08, .22), u(.14, .30), u(.20, .06), u(.27, .12), u(.33, -.16), u(.25, -.42)))
        _poly(b, m, C(u(0, -.46), u(-.14, -.32), u(-.03, -.10), u(.03, -.20), u(.13, -.30)), 0)
        _line(b, m, [u(-.36, -.545), u(.36, -.545)], r * .055)
    else:
        _poly(b, m, [u(.10, .50), u(-.24, -.10), u(-.03, -.10), u(-.10, -.38), u(-.20, -.35), u(-.04, -.60), u(.10, -.42), u(.00, -.40), u(.24, .06), u(.03, .06), u(.24, .50)])
    _put(b, 'inlay', m)


def trefoil(b, c, r):
    """Three blades, and the word."""
    m, u = _new(b), _in(c, r)
    d = b.inside([u(-.82, -1.0), u(.82, -1.0), u(.82, 1.0), u(-.82, 1.0)])
    b.put('inlay', np.clip(1 - np.abs(d - r * .05) / (r * .022), 0, 1) * (d > 0))
    bar = b.fill([u(-.70, .58), u(.70, .58), u(.70, .87), u(-.70, .87)])
    k = b.inlay.copy()
    b.inlay[:] = 0
    b.words('CAUTION', u(0, .725), cap=r * .17, into='inlay', kind='plain')
    b.inlay = np.maximum(k, bar * (1 - b.inlay))
    for j in range(3):
        a0 = math.radians(60 + 120 * j)
        A = L(a0, a0 + math.pi / 3, 20)
        _poly(b, m, [u(.13 * math.cos(a), .02 + .13 * math.sin(a)) for a in A] + [u(.50 * math.cos(a), .02 + .50 * math.sin(a)) for a in A[::-1]])
    _dot(b, m, u(0, .02), r * .085)
    _put(b, 'inlay', m)
    b.words('HIGH RADIATION', u(0, -.66), cap=r * .115, into='inlay', kind='plain', track=.0), b.words('AREA', u(0, -.85), cap=r * .115, into='inlay', kind='plain')


def readout(b, c, r):
    """The panel by the door, saying no."""
    u = _in(c, r)
    b.panel([u(-1.0, -.62), u(1.0, -.62), u(1.0, .62), u(-1.0, .62)], rim=r * .10, back=.015)
    b.words('ACCESS', u(0, .24), cap=r * .28, into='inlay', kind='mono', track=.0), b.words('DENIED', u(0, -.20), cap=r * .28, into='inlay', kind='mono', track=.0)
    y = (np.arange(b.h) / b.k)[:, None]
    b.inlay *= np.clip(.35 + 1.6 * np.abs(np.sin(y * math.pi / .055)), 0, 1)
    b.ground *= 1 - b.inlay * .8
    _bolts(b, [u(x, y_) for x in (-.93, .93) for y_ in (-.55, .55)], r * .028)


def stopped(b, c, r):
    """Its office clock, stopped, with something thrown at it: the four on its walls stand near six minutes past six."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _dot(b, m, c, r), _dot(b, m, c, r * .90, 0)
    _put(b, 'raised', m)
    i = _new(b)
    for k in range(60):
        a = 2 * math.pi * k / 60
        _line(b, i, [u(.86 * math.sin(a), .86 * math.cos(a)), u((.77 if k % 5 == 0 else .82) * math.sin(a), (.77 if k % 5 == 0 else .82) * math.cos(a))], r * (.028 if k % 5 == 0 else .013))
    _put(b, 'inlay', i)
    for k in range(1, 13):
        a = 2 * math.pi * k / 12
        b.words('%d' % k, u(.63 * math.sin(a), .63 * math.cos(a)), cap=r * .13, into='inlay', kind='plain')
    h = _new(b)
    for a, q, w in ((math.radians(6.1 * 30), .42, .075), (math.radians(6 * 6), .70, .05)):
        _line(b, h, [u(-.12 * math.sin(a), -.12 * math.cos(a)), u(q * math.sin(a), q * math.cos(a))], r * w, r * w * .55)
    _dot(b, h, c, r * .07)
    b.inlay *= 1 - cv2.dilate(h, np.ones((7, 7), np.uint8)).astype(np.float32) / 255
    _put(b, 'raised', h)
    rng = np.random.default_rng(5)
    for a in (.6, 1.5, 2.3, 3.6, 5.2):
        P = [np.array([.30, .34])]
        for _ in range(6):
            a += rng.uniform(-.35, .35)
            P.append(P[-1] + .16 * np.array([math.cos(a), math.sin(a)]))
        _line(b, l, [u(*p) for p in P if np.hypot(*p) < .9], r * .020, r * .005)
    _put(b, 'cut', l)


# ---------------------------------------------------------------- machinery
def teeth_door(b, xr, z, tall):
    """The blast doors' edge: blocks that shut into each other, striped above and below."""
    m, st = _new(b), _new(b)
    w = xr[1] - xr[0]
    n = max(2, round(w / (tall * .42)))
    s = w / n
    zm = z + tall / 2
    for k in range(-1, n + 1):
        x = xr[0] + (k + .5) * s
        for q, y in ((0, 1), (.5, -1)):
            X = x + q * s
            P = np.array(box((X - s * .30, X + s * .30), sorted((zm + y * tall * .02, zm + y * tall * .19))))
            P[:, 0] = P[:, 0].clip(*xr)
            _poly(b, m, P)
            P = np.array(box((X - s * .30, X + s * .30), sorted((zm + y * tall * .19, zm + y * tall * .24))))
            P[:, 0] = P[:, 0].clip(*xr)
            _poly(b, m, P, 150)
        for y0, y1 in ((z, z + tall * .22), (z + tall * .78, z + tall)):
            Q = np.array([(x - s * .5, y0), (x, y0), (x + s * .35, y1), (x - s * .15, y1)])
            Q[:, 0] = Q[:, 0].clip(*xr)
            _poly(b, st, Q)
    b.put('ground', b.fill(box(xr, (z + tall * .24, z + tall * .76))) * (1 - m.astype(np.float32) / 255))
    _put(b, 'raised', m), _put(b, 'inlay', st)
    for q in (.23, .77):
        b.lines([(xr[0], z + q * tall), (xr[1], z + q * tall)], tall * .02)


def fan_lock(b, c, r):
    """The round doors: eight heavy leaves round a wheel."""
    m, l, u = _new(b), _new(b), _in(c, r)
    t = L(0, 2 * math.pi, 100)
    _dot(b, m, c, r), _dot(b, m, c, r * .93, 0)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        f = lambda q, d: u(q * math.cos(a + d), q * math.sin(a + d))
        _poly(b, m, [f(.88, d) for d in L(-.32, .32, 14)] + [f(.50, d) for d in L(.25, -.25, 8)])
        _poly(b, l, [f(.80, d) for d in L(-.22, .22, 10)] + [f(.60, d) for d in L(.16, -.16, 6)])
        _dot(b, l, f(.70, 0), r * .05, 0)
    _dot(b, m, c, r * .43), _dot(b, m, c, r * .37, 0), _dot(b, m, c, r * .33)
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 2
        _poly(b, m, C(u(.27 * math.cos(a), .27 * math.sin(a)), u(.20 * math.cos(a + .42), .20 * math.sin(a + .42)), u(.13 * math.cos(a), .13 * math.sin(a)), u(.20 * math.cos(a - .42), .20 * math.sin(a - .42))), 0)
    a = m.astype(np.float32) / 255
    b.put('ground', b.fill([u(math.cos(q), math.sin(q)) for q in t]) * (1 - a))
    b.put('raised', a), b.put('cut', l.astype(np.float32) / 255 * a * .7)
    i = _new(b)
    _dot(b, i, c, r * .07)
    _put(b, 'inlay', i)
    b.raised *= 1 - i.astype(np.float32) / 255


def board(b, xr, zr, seed=4):
    """A control panel: rows of switches, dials, a slot of lamps. Somebody has written nothing on any of it."""
    rng, m, l, i = np.random.default_rng(seed), _new(b), _new(b), _new(b)
    w = xr[1] - xr[0]
    z = zr[1]
    for h, what in ((.42, 'lamps'), (.62, 'dials'), (.46, 'toggles'), (.80, 'faders'), (.46, 'keys'), (.42, 'lamps')):
        h *= (zr[1] - zr[0]) / 3.18
        z -= h
        c = z + h / 2
        _line(b, l, [(xr[0], z), (xr[1], z)], .022)
        n = dict(lamps=16, dials=6, toggles=11, faders=9, keys=13)[what]
        s = w / n
        for k in range(n):
            x = xr[0] + (k + .5) * s
            on = rng.random() < .45
            if what == 'lamps':
                _dot(b, l, (x, c), s * .36), _dot(b, i if on else m, (x, c), s * .25)
            elif what == 'keys':
                _poly(b, m, box((x - s * .36, x + s * .36), (c - h * .27, c + h * .27)))
                if on and k % 3 == 0:
                    _poly(b, i, box((x - s * .22, x + s * .22), (c - h * .12, c + h * .12)))
            elif what == 'dials':
                a = rng.uniform(-2.2, 2.2)
                _dot(b, m, (x, c - .02), s * .27), _line(b, l, [(x, c - .02), (x + s * .25 * math.sin(a), c - .02 + s * .25 * math.cos(a))], .035)
                for q in L(-2.3, 2.3, 9):
                    _line(b, l, [(x + s * .34 * math.sin(q), c - .02 + s * .34 * math.cos(q)), (x + s * .42 * math.sin(q), c - .02 + s * .42 * math.cos(q))], .02)
            elif what == 'toggles':
                _dot(b, m, (x, c), s * .24), _line(b, l, [(x, c - .0), (x, c + (h * .30 if on else -h * .30))], .05), _dot(b, m, (x, c + (h * .30 if on else -h * .30)), s * .15)
            else:
                _line(b, l, [(x, z + h * .14), (x, z + h * .86)], .04)
                y = z + h * rng.uniform(.25, .75)
                _poly(b, m, box((x - s * .27, x + s * .27), (y - .055, y + .055)))
    a, k = m.astype(np.float32) / 255, i.astype(np.float32) / 255
    b.put('raised', a), b.put('cut', l.astype(np.float32) / 255 * (1 - a) * (1 - k)), b.put('inlay', k)


def studs(b, c, r):
    """Its floor: four quarters with a lamp sunk at each crossing."""
    u = _in(c, r)
    m, i, l = _new(b), _new(b), _new(b)
    _poly(b, m, [u(-1, -1), u(1, -1), u(1, 1), u(-1, 1)])
    for q in (-.5, .5):
        _line(b, m, [u(-1, q), u(1, q)], r * .05, on=0), _line(b, m, [u(q, -1), u(q, 1)], r * .05, on=0)
    for x in (-.5, .5):
        for y in (-.5, .5):
            _dot(b, m, u(x, y), r * .22, 0), _dot(b, m, u(x, y), r * .18), _dot(b, m, u(x, y), r * .125, 0), _dot(b, i, u(x, y), r * .105)
            for k in range(8):
                a = math.pi * k / 4
                _line(b, l, [u(x + .14 * math.cos(a), y + .14 * math.sin(a)), u(x + .165 * math.cos(a), y + .165 * math.sin(a))], r * .02)
    a = m.astype(np.float32) / 255
    b.put('raised', a), b.put('ground', b.fill([u(-1, -1), u(1, -1), u(1, 1), u(-1, 1)]) * (1 - a)), _put(b, 'inlay', i), _put(b, 'cut', l)
    b.ground *= 1 - b.inlay


# ---------------------------------------------------------------- the other place
def lattice(b, zone, step=.52, seed=5, thick=.075):
    """Bone with more hole than bone: no two holes alike, every edge rounded."""
    rng = np.random.default_rng(seed)
    x0, z0 = np.min(zone, 0)
    x1, z1 = np.max(zone, 0)
    P = []
    for _ in range(4000):
        q = np.array([rng.uniform(x0 - .4, x1 + .4), rng.uniform(z0 - .4, z1 + .4)])
        if all(np.hypot(*((q - p) * (1.0, .72))) > step * .78 for p in P):
            P.append(q)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    d = cKDTree(np.array(P) * (1.0, .72)).query(np.c_[(x + b.x0).ravel(), (y + b.z0).ravel()] * (1.0, .72), k=2)[0]
    e = nd.gaussian_filter((d[:, 1] - d[:, 0]).reshape(b.h, b.w), step * .055 * b.k)
    t = np.clip(b.inside(zone) * b.k / 3, 0, 1)
    a = np.clip((thick * 1.9 - e) * b.k / 3 + .5, 0, 1) * t
    b.put('raised', a), b.put('ground', t * (1 - a))
    return np.clip(thick * 1.9 - e, 0, 1)


def grown(b, xr, zr, seed=6):
    """A trunk of cord down the middle of a wall and what it sends out to hold on by."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    xm = (xr[0] + xr[1]) / 2
    n = 9
    s = (zr[1] - zr[0]) / n
    for k in range(-1, n + 1):
        z = zr[0] + (k + .5) * s
        for q in (1, -1):
            w = (xr[1] - xr[0]) / 2
            e = z + rng.uniform(-.7, .5) * s
            P = S((xm + q * .10, z + s * .55), (xm + q * w * .30, z + s * .20), (xm + q * w * .66, e), (xm + q * w * 1.02, e - s * .25))
            _line(b, m, P, np.interp(L(0, 1, len(P)), [0, .4, 1], [.22, .13, .05]) * w * .9)
            _line(b, l, P[3:-8] + (0, .02), .020)
            if rng.random() < .8:
                j = int(len(P) * rng.uniform(.35, .7))
                p = P[j]
                _line(b, m, S(p, p + (q * w * .20, s * .35), p + (q * w * .38, s * .30)), w * .09, w * .02)
    for o, w in ((-.09, .17), (.09, .17), (0, .20)):
        z = L(zr[0] - .1, zr[1] + .1, 90)
        _line(b, m, np.c_[xm + o + .07 * np.sin(z * 3.1 + o * 40), z], w)
        _line(b, l, np.c_[xm + o + .07 * np.sin(z * 3.1 + o * 40) + w * .42, z], .025)
    a = lay(b, m, 'raised', box(xr, zr), mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


_f = dict(proud='own')
W = (-1.8, 1.8)
Z = box(W, W)
_p = lambda c, **k: dict(paint=True, gold=c, proud='own', **k)
BLACK, RED, CREAM = (.022, .018, .014), (.42, .022, .014), (.66, .62, .50)
_g = lambda c, p=.9: dict(gold=c, wake=c, power=p, proud='own')
# name: (how it is drawn, what on, blood thrown at it 0..1, how it is cut)
SHEET = dict(way=(lambda b: way(b, W, (-1.2, 1.2)), 'wet_concrete', 0, _p(RED)), door_plate=(lambda b: door_plate(b, (0, 0), 1.75), 'lab_cream', 0, _p((.50, .075, .035), ground=(.02, .018, .015))), trefoil=(lambda b: trefoil(b, (0, 0), 1.78), 'sign_yellow', 0, _p(BLACK)),
             flame=(lambda b: tri(b, (0, 0), 1.70, 'flame'), 'sign_yellow', 0, _p(BLACK)), volts=(lambda b: [tri(b, (0, 0), 1.70, 'volts'), _wear(b, 5, .22)], 'safety_orange', 0, _p(BLACK)), readout=(lambda b: readout(b, (0, 0), 1.75), 'lab_steel', 0, _g((1.0, .035, .015), 1.0)),
             stopped=(lambda b: stopped(b, (0, 0), 1.75), 'lab_cream', 0, _p(BLACK)), teeth_door=(lambda b: teeth_door(b, W, -1.5, 3.0), 'lab_steel', 0, _p((.80, .42, .02))), fan_lock=(lambda b: fan_lock(b, (0, 0), 1.78), 'lab_green', 0, _p((.45, .02, .015))),
             board=(lambda b: board(b, W, W), 'lab_green', 0, _g((.95, .50, .05), .9)), studs=(lambda b: studs(b, (0, 0), 1.80), 'lab_steel', 0, _g((1.0, .62, .28), .8)), lattice=(lambda b: lattice(b, Z), 'alien_bone', 0, dict(proud=(.66, .59, .44), polish=.55)), grown=(lambda b: grown(b, W, W), 'ember_sinew', 0, _f))
