"""Marks for Zhaork and Vultesh 64. It has no pictures at all (a jukebox: 67 songs), so none of this is copied from it: these are drawings of sound, and of the things that made it.
What each is of is in docs/mods/zhaork/KIT.md. Words are its own menu's and some of its songs' names. No tune of anybody's is written out here: the holes and the waves are made up."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
L = np.linspace


def _in(c, r, turn=0.0):
    c, co, si = np.asarray(c, float), math.cos(turn), math.sin(turn)
    return lambda x, y: c + r * np.array([x * co - y * si, x * si + y * co])


def _put(b, l, m, k=1.0):
    b.put(l, m.astype(np.float32) / 255 * k)


def drone(n, seed, knocks=2):
    """How loud, 0..1, along one of its songs: a long wash that never stops, and something dropped in the next room."""
    rng = np.random.default_rng(seed)
    t = L(0, 1, n)
    a = .16 + .05 * np.sin(t * 9 + seed) + .05 * np.sin(t * 23)
    for _ in range(knocks):
        c, h = rng.uniform(.1, .85), rng.uniform(.5, 1.0)
        a = np.maximum(a, np.where(t > c, h * np.exp(-(t - c) * rng.uniform(9, 22)), h * np.exp((t - c) * 160)))
    return a * (.55 + .45 * rng.random(n))


def wave(b, xr, z, tall, seed=1, into='inlay', bars=64):
    """The sound itself, as bars either side of a line."""
    m = _new(b)
    s = (xr[1] - xr[0]) / bars
    for k, h in enumerate(drone(bars, seed, 3)):
        x = xr[0] + (k + .5) * s
        _line(b, m, [(x, z - tall / 2 * h), (x, z + tall / 2 * h)], s * .52)
    _put(b, into, m)


def towers(b, xr, zr, seed=2, n=17, rows=24):
    """How loud each pitch is, in lamps: a street of towers with one light left on over each."""
    rng, m, d = np.random.default_rng(seed), _new(b), _new(b)
    w, h = (xr[1] - xr[0]) / n, (zr[1] - zr[0]) / rows
    x = L(0, 1, n)
    y = .20 + .75 * np.exp(-((x - .22) / .10) ** 2) + .50 * np.exp(-((x - .52) / .06) ** 2) + .62 * np.exp(-((x - .84) / .05) ** 2) + .13 * rng.random(n)
    for k in range(n):
        top = int(min(.98, y[k]) * rows)
        for j in range(rows):
            q = box((xr[0] + (k + .10) * w, xr[0] + (k + .90) * w), (zr[0] + (j + .14) * h, zr[0] + (j + .86) * h))
            _poly(b, d, q)
            if j < top or j == min(rows - 1, top + 2 + k % 3):
                _poly(b, m, q)
    _put(b, 'cut', d, .7), _put(b, 'inlay', m)
    b.cut *= 1 - b.inlay


def punched(b, xr, zr, tracks=22, seed=3, into='ground'):
    """A roll for a machine that plays itself: a hole is a note, a long one is held. Every so often one is held far too long."""
    rng, m = np.random.default_rng(seed), _new(b)
    h = (zr[1] - zr[0]) / tracks
    for k in range(tracks):
        z, x = zr[0] + (k + .5) * h, xr[0] + rng.uniform(0, .5)
        while x < xr[1] - .1:
            w = rng.choice([.0, .0, .06, .16, .34, 1.1], p=[.30, .22, .20, .14, .10, .04])
            e = min(xr[1] - .06, x + w)
            _line(b, m, [(x, z), (e + 1e-3, z)], h * .56)
            x = e + rng.choice([.12, .18, .30, .62])
    for z in (zr[0] - h * .9, zr[1] + h * .9):                         # the sprocket holes
        for x in np.arange(xr[0] + .06, xr[1], .24):
            _dot(b, m, (x, z), h * .42)
    _put(b, into, m)
    e = cv2.dilate(m, np.ones((7, 7), np.uint8))
    _put(b, 'raised', np.clip(e.astype(int) - m, 0, 255).astype(np.uint8), .6)


def groove(b, c, r, seed=4):
    """A record: the spiral, four gaps between the songs, and a place where the needle has gone round and round."""
    rng, l = np.random.default_rng(seed), _new(b)
    t = L(0, 2 * math.pi * 27, 6200)
    R = r * (.96 - .58 * t / t[-1])
    q = 1 + .0022 * np.sin(t * 57 + 3 * np.sin(t * 5.1)) * np.interp(np.sin(t * .37), [-1, 1], [.3, 1.6])
    for a, e in ((0, .22), (.245, .47), (.495, .70), (.725, 1.0)):
        i = slice(int(a * 6200), int(e * 6200))
        P = np.c_[c[0] + (R * q)[i] * np.cos(t[i]), c[1] + (R * q)[i] * np.sin(t[i])]
        cv2.polylines(l, [np.round(b.px(P) * 16).astype(np.int32)], False, 255, max(1, int(.011 * b.k)), cv2.LINE_AA, 4)
    _put(b, 'cut', l, .9)
    g = _new(b)
    a = L(0, 2 * math.pi, 120)
    _line(b, g, [(c[0] + r * .57 * math.cos(q_), c[1] + r * .57 * math.sin(q_)) for q_ in a], r * .022)
    _put(b, 'cut', g)
    lab = _new(b)
    _dot(b, lab, c, r * .34), _dot(b, lab, c, r * .045, 0)
    ring = _new(b)
    _dot(b, ring, c, r * .31, line=r * .018)
    k = np.clip(lab.astype(int) - ring, 0, 255).astype(np.uint8)
    b.cut *= 1 - lab.astype(np.float32) / 255
    _put(b, 'inlay', k)
    w = b.inlay.copy()
    b.words('SIDE 64', (c[0], c[1] + r * .13), cap=r * .060, into='cut', kind='plain', track=.03)
    b.words('WAIT FOR IT', (c[0], c[1] - r * .15), cap=r * .040, into='cut', kind='plain', track=.02)
    b.inlay = w * (1 - np.clip(b.cut * 1.5, 0, 1) * (lab > 0))


def dial(b, c, r):
    """What you tune it with. Between the stations there are other stations."""
    m, l, u = _new(b), _new(b), _in(c, r)
    at = lambda q, a: u(q * math.sin(a), q * math.cos(a))
    lo, hi = math.radians(-118), math.radians(118)
    for k in range(65):
        a = lo + (hi - lo) * k / 64
        big = k % 8 == 0
        _line(b, m, [at(.93, a), at(.80 if big else (.86 if k % 4 == 0 else .885), a)], r * (.026 if big else .014))
    for k in range(9):
        a = lo + (hi - lo) * k / 8
        b.words('%d' % (k * 8), at(.68, a), cap=r * .085, into='inlay', kind='plain', turn=-math.degrees(a))
    _line(b, m, [at(.965, a) for a in L(lo, hi, 90)], r * .02)
    for q, a0, a1 in ((.53, -100, -38), (.53, -30, 12), (.53, 24, 96), (.44, -84, -8), (.44, 6, 88)):
        _line(b, m, [at(q, a) for a in np.radians(L(a0, a1, 40))], r * .030)
    _put(b, 'inlay', m)
    n = _new(b)
    a = math.radians(47)
    _poly(b, n, [at(.90, a), at(-.16, a - .22), at(-.20, a), at(-.16, a + .22)])
    _dot(b, n, c, r * .12), _dot(b, n, c, r * .045, 0)
    e = cv2.dilate(n, np.ones((9, 9), np.uint8)).astype(np.float32) / 255
    b.inlay *= 1 - e
    _put(b, 'raised', n)
    b.put('cut', (e - n.astype(np.float32) / 255).clip(0, 1) * .8)
    b.words('LOST', u(-.36, -.62), cap=r * .10, into='inlay', kind='plain', track=.06), b.words('FOUND', u(.36, -.62), cap=r * .10, into='inlay', kind='plain', track=.06)


def eye_tube(b, c, r):
    """The tuning eye: it opens when something is there."""
    m, u = _new(b), _in(c, r)
    t = L(0, 2 * math.pi, 100)
    _dot(b, m, c, r), _dot(b, m, c, r * .90, 0)
    f = _new(b)
    _poly(b, f, [u(0, 0)] + [u(.84 * math.cos(a), .84 * math.sin(a)) for a in np.radians(L(-64, 244, 90))])
    for k in range(13):
        a = math.radians(-60 + 300 * k / 12)
        _line(b, f, [u(.30 * math.cos(a), .30 * math.sin(a)), u(.86 * math.cos(a), .86 * math.sin(a))], r * .016, on=0)
    _dot(b, f, c, r * .29, 0)
    _put(b, 'raised', m)
    b.put('ground', b.fill([u(.90 * math.cos(a), .90 * math.sin(a)) for a in t]) * (1 - f.astype(np.float32) / 255))
    _put(b, 'inlay', f)
    q = _new(b)
    _dot(b, q, c, r * .24), _line(b, q, [u(0, .13), u(0, -.13)], r * .07, on=0)
    _put(b, 'raised', q)
    b.ground *= 1 - b.raised


def horn_rays(b, c, r, n=15):
    """The front of the cabinet: a fan of brass over cloth, the way they made churches and wirelesses."""
    m, u = _new(b), _in(c, r)
    at = lambda q, a: u(q * math.sin(a), q * math.cos(a) - .82)
    A = np.radians(L(-74, 74, n))
    frame = [at(1.74, a) for a in np.radians(L(-52, 52, 50))]
    out = [u(-1.0, -.94)] + [u(max(-1.0, min(1.0, 1.0 * math.sin(a) * 1.0)), -.10 + 1.04 * math.cos(a)) for a in L(-math.pi / 2, math.pi / 2, 60)] + [u(1.0, -.94)]
    d = b.inside(out)
    for k, a in enumerate(A):
        _line(b, m, [at(.42, a), at(2.2, a)], r * .045, r * .085)
    for q in (.42, .30):
        _line(b, m, [at(q, a) for a in np.radians(L(-90, 90, 50))], r * .05)
    for q in (.98, 1.38):
        _line(b, m, [at(q, a) for a in np.radians(L(-90, 90, 70))], r * .03)
    a = m.astype(np.float32) / 255 * np.clip(d * b.k / 2, 0, 1)
    rim = np.clip((r * .085 - d) * b.k + .5, 0, 1) * (d > 0)
    a = np.maximum(a, rim)
    b.put('raised', a)
    b.put('ground', (d > 0) * (1 - a))


def level(b, c, r):
    """The meter, with its needle lying in the red."""
    u = _in(c, r)
    fr = [u(-1.05, -.72), u(1.05, -.72), u(1.05, .72), u(-1.05, .72)]
    b.panel(fr, rim=r * .08, back=.015)
    at = lambda q, a: u(q * math.sin(a), q * math.cos(a) - .78)
    m, l = _new(b), _new(b)
    lo, hi = math.radians(-44), math.radians(44)
    _line(b, m, [at(1.02, a) for a in L(lo, math.radians(17), 50)], r * .022)
    _line(b, m, [at(1.05, a) for a in L(math.radians(17), hi, 40)], r * .085)
    for k, x in enumerate(L(-44, 44, 12)):
        a = math.radians(x)
        _line(b, m, [at(1.02, a), at(1.13 if k % 3 else 1.18, a)], r * .022)
    _put(b, 'inlay', m)
    b.words('VU', u(0, -.32), cap=r * .16, into='inlay', kind='roman')
    n = _new(b)
    _line(b, n, [at(.12, .60), at(1.22, .60)], r * .034, r * .016), _dot(b, n, at(0, 0), r * .13)
    b.raised = np.maximum(b.raised, n.astype(np.float32) / 255 * (b.inside(fr) > r * .08))
    b.inlay *= 1 - b.raised
    b.ground *= 1 - np.maximum(b.raised, b.inlay)


def keys(b, xr, zr):
    """Its buttons, as they sit on the cabinet: one letter, one number. Somebody has worn one of them down."""
    w, h = (xr[1] - xr[0]) / 4, (zr[1] - zr[0]) / 4
    T = ['A', 'B', 'C', 'D', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', 'NEXT', 'KILL']
    b.put('ground', b.fill(box((xr[0] - .05, xr[1] + .05), (zr[0] - .05, zr[1] + .05))))
    for k, t in enumerate(T):
        x, z = xr[0] + (k % 4 + .5) * w, zr[1] - (k // 4 + .5) * h
        q, g = .43 * w, .40 * h
        c = .10
        P = [(x - q + c, z - g), (x + q - c, z - g), (x + q, z - g + c), (x + q, z + g - c), (x + q - c, z + g), (x - q + c, z + g), (x - q, z + g - c), (x - q, z - g + c)]
        m = b.fill(P)
        b.put('raised', m * (.45 if t == '6' else 1.0))
        b.ground *= 1 - m
        b.words(t, (x, z), cap=h * (.36 if len(t) == 1 else .155), into='inlay', kind='plain', track=.02)
        if t == '6':
            y_, x_ = np.mgrid[0:b.h, 0:b.w]
            n = cv2.resize(np.random.default_rng(1).random((b.h // 9, b.w // 9)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
            b.inlay = np.where(m > .5, b.inlay * np.clip((n - .45) * 8, 0, 1), b.inlay)


def cutter(b, xr, z, tall):
    """A border of sound: one groove magnified till you see it shake, doubled."""
    x = L(xr[0], xr[1], 900)
    y = np.sin(x * 9.0) * .5 + np.sin(x * 21.3 + 1.0) * .28 + np.sin(x * 3.1) * .22
    y *= .35 + .65 * np.abs(np.sin(x * 1.3 + .4))
    m = _new(b)
    for o in (.0, .16):
        _line(b, m, np.c_[x, z + tall / 2 + tall * (.30 * y + o - .08)], .045)
    for q in (.03, .97):
        _line(b, m, [(xr[0], z + q * tall), (xr[1], z + q * tall)], .055)
    _put(b, 'cut', m)


def titles(b, xr, zr):
    """The cards in its rack: the ones it keeps coming back to, one of them crossed out."""
    T = ['ALTAR OF TECH', 'VOICES IN THE BLOOD', 'EVIL CHURCH', 'SLAVE MIND', 'WAIT FOR IT', 'SPACES BETWEEN', 'PERFECT HATE', 'THE EERIE LULL']
    N = [1, 44, 36, 37, 62, 55, 60, 8]                                 # their real places in the box
    h = (zr[1] - zr[0]) / len(T)
    b.put('ground', b.fill(box(xr, zr)))
    rng = np.random.default_rng(3)
    for k, t in enumerate(T):
        z = zr[1] - (k + .5) * h
        x0, x1 = xr[0] + .06, xr[1] - .06
        P = box((x0, x1), (z - h * .41, z + h * .41))
        m = b.fill(P)
        b.put('raised', m), b.put('inlay', m)
        b.ground *= 1 - m
        w = b.cut.copy()
        cap = min(.20, h * .40)
        b.words('%02d' % N[k], (x0 + .22, z), cap=cap * .95, into='cut', kind='mono', turn=rng.uniform(-1, 1))
        b.words(t, ((x0 + x1) / 2 + .20, z), cap=cap * .72, into='cut', kind='mono', turn=rng.uniform(-1.2, 1.2), track=.0)
        if k == 4:
            q = _new(b)
            for d in (-.05, .03, .08):
                _line(b, q, S((x0 + .5, z + d), ((x0 + x1) / 2, z - d * .8), (x1 - .15, z + d * .6)), .040, .020)
            _put(b, 'cut', q)
    b.inlay *= 1 - b.cut


_f = dict(proud='own')
W = (-1.8, 1.8)
_p = lambda c, **k: dict(paint=True, gold=c, proud='own', **k)
AMB, CREAM, SNOW = (1.0, .30, .04), (.62, .50, .30), (.10, .85, .45)
_g = lambda c, p=.9: dict(gold=c, wake=c, power=p, proud='own')
# name: (how it is drawn, what on, blood thrown at it 0..1, how it is cut)
SHEET = dict(horn_rays=(lambda b: horn_rays(b, (0, 0), 1.75), 'dial_brass', 0, _f), dial=(lambda b: dial(b, (0, -.05), 1.80), 'oxblood_bakelite', 0, _p(CREAM)), eye_tube=(lambda b: eye_tube(b, (0, 0), 1.65), 'dial_brass', 0, _g(SNOW, 1.0)), level=(lambda b: level(b, (0, 0), 1.65), 'magnet_iron', 0, _p(CREAM)),
             towers=(lambda b: towers(b, W, W), 'shellac', 0, _g(AMB, 1.2)), wave=(lambda b: [wave(b, W, z, 1.05, s) for s, z in ((1, 1.2), (5, 0), (9, -1.2))], 'oxblood_bakelite', 0, _g((.85, .03, .02), 1.0)), punched=(lambda b: punched(b, W, (-1.55, 1.55)), 'dial_brass', 0, dict(proud='own', ground=(.004, .003, .003))),
             groove=(lambda b: groove(b, (0, 0), 1.88), 'shellac', 0, _p((.30, .030, .020))), keys=(lambda b: keys(b, (-1.7, 1.7), (-1.7, 1.7)), 'oxblood_bakelite', 0, _p(CREAM)), cutter=(lambda b: [cutter(b, W, z, 1.0) for z in (.55, -.5, -1.55)], 'dial_brass', 0, {}), titles=(lambda b: titles(b, W, (-1.7, 1.7)), 'magnet_iron', 0, _p((.55, .43, .24), ground=(.03, .012, .008))))
