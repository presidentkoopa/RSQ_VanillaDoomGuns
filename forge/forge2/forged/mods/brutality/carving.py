"""What Project Brutality stamps, sprays, throws and claws on things. Drawn new; docs/mods/brutality/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

S = lambda *P: spline(P, 10)
W = (-1.78, 1.78)
CYAN, GREEN, RED, OCHRE, WHITE, BLOOD = (.05, .80, 1.0), (.10, .95, .06), (.95, .020, .012), (.50, .30, .030), (.52, .52, .48), (.190, .004, .003)


def _pol(c, r, a):
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def _wear(b, m, seed=2, keep=.22, grain=.45):
    """Paint through a stencil, and years: thin in patches, never the same twice."""
    rng = np.random.default_rng(seed)
    big, fine = (cv2.resize(rng.random((max(4, b.h // q), max(4, b.w // q))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) for q in (44, 4))
    return m.astype(np.float32) / 255 * np.clip((big * (1 - grain) + fine * grain - keep) * 9, 0, 1).astype(np.float32)


# ---- the company's
def jaws(b, c, r, into='raised'):
    """Three claws shut on a ball: angular, slotted, a gap between each and the next."""
    m = _new(b)
    for k in range(3):
        a = math.pi / 2 + 2 * math.pi * k / 3
        u = lambda q, d: _pol(c, r * q, a + d)
        _poly(b, m, [u(.60, -.30), u(.62, .30), u(.74, .74), u(.98, .60), u(1.0, .30), u(.90, .20), u(.90, -.20), u(1.0, -.30), u(.98, -.60), u(.74, -.74)])
        _poly(b, m, [u(.70, -.13), u(.70, .13), u(.82, .10), u(.82, -.10)], 0)
        _line(b, m, [u(.47, -.36), u(.47, .36)], r * .055)
        for s in (1, -1):
            _line(b, m, [u(.80, s * .42), u(.90, s * .50)], r * .05, on=0)
    _dot(b, m, c, r * .34)
    return lay(b, m, into)


def crate(b, rows, at, cap, into='inlay', seed=3):
    """Lines of letters sprayed through a card: every letter with a bridge down it, a rule above and below."""
    zz = at[1] + sum(q for _, q in rows) * cap * .62
    a = np.zeros((b.h, b.w), np.float32)
    keep = b.inlay.copy()
    m = _new(b)
    for s, q in rows:
        b.inlay[:] = 0
        z = zz - q * cap * .62
        wide = b.words(s, (at[0], z), cap * q, kind='plain', track=.09)
        rows_ = b.inlay.copy()
        n = len(s)
        for i in range(n):
            if s[i] in 'UACBDGOQ0689RP':
                x = at[0] - wide / 2 + wide * (i + .5) / n
                j0, j1 = (int((q_ - b.x0) * b.k) for q_ in (x - cap * q * .045, x + cap * q * .045))
                k0, k1 = (int((q_ - b.z0) * b.k) for q_ in (z - cap * q * .6, z + cap * q * .6))
                rows_[k0:k1, j0:j1] = 0
        a = np.maximum(a, rows_)
        zz -= q * cap * 1.24
    b.inlay = keep
    return a


def _crate(b):
    a = crate(b, [('UAC', 1.9), ('12 GAUGE', .74), ('BUCKSHOT', .68)], (0, .02), .47)
    m = _new(b)
    for z in (1.62, -1.62):
        _line(b, m, [(-1.6, z), (1.6, z)], .09)
    b.put('inlay', _wear(b, (np.maximum(a, m / 255.) * 255).astype(np.uint8), 5))


def comb(b, xr, zr, size=.42, into='raised'):
    """Honeycomb: the big rifle's magazine is pressed with it, and every one of its screens is made of it."""
    m = _new(b)
    h = size * math.sqrt(3)
    for i, x in enumerate(np.arange(xr[0] - size, xr[1] + size * 1.6, size * 1.5)):
        for z in np.arange(zr[0] - h, zr[1] + h, h):
            c = (x, z + (h / 2 if i % 2 else 0))
            P = [_pol(c, size, math.pi * k / 3) for k in range(7)]
            _line(b, m, P, size * .17)
    return lay(b, m, into, box(xr, zr), rim=.10)


def slashes(b, at, wide, tall, n=6, into='inlay', lean=.45, lit=4):
    """A row of leaning lights in a cut slot; `lit` of them still on."""
    m, g = _new(b), _new(b)
    x0 = at[0] - wide / 2
    _poly(b, g, [(x0 - .16 + lean * tall / 2 * -1, at[1] - tall * .66), (x0 + wide + .10 - lean * tall / 2, at[1] - tall * .66), (x0 + wide + .16 + lean * tall / 2, at[1] + tall * .66), (x0 - .10 + lean * tall / 2, at[1] + tall * .66)])
    b.put('ground', g.astype(np.float32) / 255 * .9)
    s = wide / n
    for k in range(n):
        x = x0 + s * (k + .5)
        if k < lit:
            _poly(b, m, [(x - s * .30 - lean * tall / 2, at[1] - tall / 2), (x + s * .30 - lean * tall / 2, at[1] - tall / 2), (x + s * .30 + lean * tall / 2, at[1] + tall / 2), (x - s * .30 + lean * tall / 2, at[1] + tall / 2)])
    b.put(into, m.astype(np.float32) / 255)


def bracket_sight(b, c, r, into='inlay'):
    """What the railgun's glass shows when it has found something: four corners, a broken cross, and the weak spot marked."""
    m = _new(b)
    for sx in (1, -1):
        for sz in (1, -1):
            _line(b, m, [(c[0] + sx * r * .34, c[1] + sz * r * .58), (c[0] + sx * r * .66, c[1] + sz * r * .58)], r * .05)
            _line(b, m, [(c[0] + sx * r * .64, c[1] + sz * r * .60), (c[0] + sx * r * .64, c[1] + sz * r * .30)], r * .05)
    for a in range(4):
        q = a * math.pi / 2
        _line(b, m, [_pol(c, r * .12, q), _pol(c, r * .42, q)], r * .035)
    for q in np.linspace(0, 2 * math.pi, 13)[:-1]:
        t = np.linspace(q + .07, q + .45, 10)
        _line(b, m, [_pol(c, r * .95, v) for v in t], r * .035)
    for s in (1, -1):
        _poly(b, m, [(c[0] + s * r * .05, c[1] - r * .16), (c[0] + s * r * .20, c[1] - r * .16), (c[0] + s * r * .08, c[1] - r * .34)])
    b.put(into, m.astype(np.float32) / 255)


def circuit(b, xr, zr, into='raised', n=11, seed=6):
    """Conductors: straight, then a jog, then straight, every one ending in a pad."""
    m = _new(b)
    rng = np.random.default_rng(seed)
    s = (xr[1] - xr[0]) / n
    z1, z0 = zr[1], zr[0]
    a, e = z1 - .75, lambda: max(z0 + .18, z0 + .15 + abs(rng.normal(0, .45)))
    X = lambda k: xr[0] + s * (k + .5)
    P = [[(X(k), z1), (X(k), e())] for k in range(3)]                           # straight down
    P += [[(X(k), z1), (X(k), a), (X(k + 2), a - 2 * s), (X(k + 2), e())] for k in range(3, n - 4)]      # a jog, all together
    P += [[(X(k), a - .5 - 2 * s), (X(k), z0 + .3)] for k in (3, 4)] + [[(X(k), z1), (X(k), a + .25)] for k in (n - 4, n - 3)] + [[(X(k), z1), (X(k), e())] for k in (n - 2, n - 1)]
    for q in P:
        for i, j in zip(q, q[1:]):
            _line(b, m, [i, j], s * .34)
        _dot(b, m, q[-1], s * .36), _dot(b, m, q[-1], s * .15, 0)
        if q[0][1] < z1:
            _dot(b, m, q[0], s * .36), _dot(b, m, q[0], s * .15, 0)
    return lay(b, m, into, box(xr, zr), rim=.0, mat=False)


# ---- the fight's
def burst(b, at, r, way=200.0, into='inlay', seed=1):
    """Blood thrown against a thing: a ragged heart, fingers flung out one way more than the other, drops flying off their ends."""
    rng, m = np.random.default_rng(seed), _new(b)
    for _ in range(26):
        q = rng.normal(0, r * .13, 2)
        _dot(b, m, np.array(at) + q, r * rng.uniform(.05, .17))
    w0 = math.radians(way)
    for _ in range(74):
        a = w0 + rng.normal(0, .95)
        L = r * (.30 + .70 * abs(math.cos((a - w0) / 2)) ** 3) * rng.uniform(.45, 1.15)
        c = rng.uniform(-.25, .25)
        P = [np.array(_pol(at, L * t, a + c * t * t)) for t in np.linspace(.05, 1, 14)]
        w = r * rng.uniform(.018, .060)
        _line(b, m, P, np.interp(np.linspace(0, 1, 14), [0, .4, .85, 1], [w * 2.2, w, w * .35, w * .15]))
        if rng.random() < .75:
            for t in (1.05, 1.18, 1.32)[:rng.integers(1, 4)]:
                p = np.array(_pol(at, L * t, a + c * t * t))
                _line(b, m, [p, p + r * .05 * np.array([math.cos(a), math.sin(a)])], w * rng.uniform(.5, 1.0), w * .2)
    for _ in range(40):
        a, q = rng.uniform(0, 2 * math.pi), r * rng.uniform(.35, 1.1)
        _dot(b, m, _pol(at, q, a), r * rng.uniform(.006, .022))
    b.put(into, m.astype(np.float32) / 255)


def runs(b, xr, z, long, into='inlay', n=9, seed=4):
    """And then it comes down: thin where it has passed, a fat bead at the bottom of each."""
    rng, m = np.random.default_rng(seed), _new(b)
    _line(b, m, [(x, z + .05 * math.sin(9 * x) + rng.uniform(-.02, .02)) for x in np.linspace(xr[0], xr[1], 40)], .22 + .10 * np.abs(np.sin(np.linspace(0, 11, 40))))
    for k in range(n):
        x = xr[0] + (xr[1] - xr[0]) * (k + .5 + rng.uniform(-.3, .3)) / n
        L, w = long * rng.uniform(.25, 1.0), rng.uniform(.07, .13)
        t = np.linspace(0, 1, 40)
        P = np.c_[x + .03 * np.sin(5 * t + k) * t, z - L * t]
        _line(b, m, P, w * np.interp(t, [0, .10, .55, .88, 1], [1.9, .9, .55, 1.5, 1.7]))
        _dot(b, m, P[-1], w * .92)
        if rng.random() < .4:
            _dot(b, m, P[-1] - (0, rng.uniform(.18, .32)), w * .38)
    b.put(into, m.astype(np.float32) / 255)


def clawed(b, c, long, turn=52.0, into='cut', n=4):
    """Four nails, once, hard: each opens, digs, and comes out in a tail."""
    m, e = _new(b), _new(b)
    a = math.radians(turn)
    d, o = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    for k in range(n):
        q = (k - (n - 1) / 2) * long * .15
        L = long * (1 - .10 * abs(k - 1.2))
        t = np.linspace(-.5, .5, 60)
        P = np.array([np.asarray(c) + d * L * v + o * (q + .05 * long * math.sin(2.6 * v + .4) + .010 * math.sin(38 * v + k)) + d * .04 * k * long for v in t])
        w = long * .050 * np.interp(t, [-.5, -.38, .05, .5], [.05, 1.0, .75, .02])
        _line(b, e, P + o * long * .012, w * 1.7), _line(b, m, P, w)
    m = m.astype(np.float32) / 255
    b.put('raised', np.clip(e.astype(np.float32) / 255 - m, 0, 1) * .9), b.put(into, m), b.put('ground', m)


def glass_star(b, c, r, into='cut', seed=9):
    """A visor with a round through it: long cracks out, short ones across, a hole with no glass."""
    rng, m, h = np.random.default_rng(seed), _new(b), _new(b)
    A = np.sort(rng.uniform(0, 2 * math.pi / 17, 17) + np.arange(17) * 2 * math.pi / 17)
    R = [r * rng.uniform(.55, 1.12) for _ in A]
    J = [np.cumsum(rng.normal(0, .018, 14)) for _ in A]
    f = lambda k, q: _pol(c, q * R[k], A[k] + np.interp(q, np.linspace(0, 1, 14), J[k]))
    for k in range(17):
        _line(b, m, [f(k, q) for q in np.linspace(.10, 1, 14)], r * .030, r * .008)
        if rng.random() < .6:
            q = rng.uniform(.55, .8)
            _line(b, m, [f(k, q), _pol(c, R[k] * (q + .25), A[k] + rng.choice([-.16, .16]))], r * .016, r * .005)
    for q in (.22, .38, .60):
        for k in range(17):
            if rng.random() < (.95 if q < .3 else .62):
                p, s = np.array(f(k, q * r / R[k] if q * r < R[k] else 1)), np.array(f((k + 1) % 17, q * r / R[(k + 1) % 17] if q * r < R[(k + 1) % 17] else 1))
                _line(b, m, [p, (p + s) / 2 * .99 + np.asarray(c) * .01 + rng.normal(0, .012, 2), s], r * .020)
    P = [_pol(c, r * .10 * rng.uniform(.75, 1.3), a) for a in np.linspace(0, 2 * math.pi, 14)[:-1]]
    _poly(b, h, P)
    b.put(into, m.astype(np.float32) / 255), b.put('ground', h.astype(np.float32) / 255), b.put('cut', h.astype(np.float32) / 255)


def tally(b, xr, z, tall, n=23, into='cut', seed=5):
    """How many, scratched with a knife point: in fives."""
    rng, m = np.random.default_rng(seed), _new(b)
    s = (xr[1] - xr[0]) / (math.ceil(n / 5) * 5.4)
    x = xr[0] + s
    for k in range(1, n + 1):
        if k % 5:
            _line(b, m, [(x + rng.uniform(-.03, .03), z + tall / 2 + rng.uniform(-.07, .07)), (x + rng.uniform(-.05, .05), z - tall / 2 + rng.uniform(-.07, .07))], .050, .018)
            x += s
        else:
            _line(b, m, [(x - s * 4.6, z - tall * .25 + rng.uniform(-.06, .06)), (x + s * .1, z + tall * .28 + rng.uniform(-.06, .06))], .052, .015)
            x += s * 1.4
    b.put(into, m.astype(np.float32) / 255)


# ---- hell's
def ladder(b, xr, z, tall, into='raised', n=9):
    """Ribs off a spine, to run along or round a gun that was grown."""
    m, l = _new(b), _new(b)
    s = (xr[1] - xr[0]) / n
    t = np.linspace(xr[0] - .1, xr[1] + .1, 120)
    _line(b, m, np.c_[t, 0 * t + z], tall * (.10 + .045 * np.cos((t - xr[0]) / s * 2 * math.pi)))
    for k in range(-1, n + 1):
        x = xr[0] + s * (k + .5)
        for q in (1, -1):
            P = S((x, z), (x + s * .50, z + q * tall * .14), (x + s * .45, z + q * tall * .34), (x - s * .25, z + q * tall * .50))
            _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [s * .42, s * .34, s * .05]))
            _line(b, l, P[4:-8], s * .05)
    a = lay(b, m, into, box(xr, (z - tall * .56, z + tall * .56)), rim=.0)
    b.put('cut', l.astype(np.float32) / 255 * a)


def scan_skull(b, c, r, into='inlay'):
    """The mark that says now: a skull with teeth, drawn in lines as a bad screen draws it."""
    m = _new(b)
    u = lambda x, z: (c[0] + r * x, c[1] + r * z)
    half = [(0, .62), (.30, .60), (.52, .48), (.66, .22), (.64, -.02), (.74, -.16), (.66, -.34), (.50, -.44), (.46, -.74), (.26, -.96), (0, -.90)]     # ours: horned, short in the jaw, grinning
    _poly(b, m, [u(*p) for p in half] + [u(-x, z) for x, z in half[::-1]])
    for s in (1, -1):
        _poly(b, m, [u(s * x, z) for x, z in ((.30, .60), (.58, .40), (.86, .52), (1.0, .78), (.94, 1.02), (.84, .80), (.66, .68))])                 # horns
        _poly(b, m, [u(s * x, z) for x, z in ((.10, .02), (.50, .24), (.54, .04), (.40, -.12), (.18, -.12))], 0)                                      # eyes
        _dot(b, m, u(s * .34, .02), r * .06)
    _poly(b, m, [u(0, -.10), u(.09, -.28), u(-.09, -.28)], 0)
    _poly(b, m, [u(-.44, -.36), u(-.20, -.44), u(.20, -.44), u(.44, -.36), u(.34, -.64), u(.16, -.76), u(-.16, -.76), u(-.34, -.64)], 0)
    for x, w, t in ((-.30, .06, .20), (-.12, .045, .11), (.03, .045, .11), (.13, .04, .10), (.30, .06, .20)):                                         # fangs from above, pegs from below
        _poly(b, m, [u(x - w, -.385), u(x + w, -.385), u(x, -.42 - t)])
    for x in (-.20, -.05, .10, .23):
        _poly(b, m, [u(x - .045, -.78), u(x + .045, -.78), u(x, -.62)])
    y = np.arange(b.h) / b.k + b.z0
    a = m.astype(np.float32) / 255 * np.where((y / (r * .115)) % 1 < .70, 1, 0)[:, None]
    for z, d in ((.55, .07), (-.02, -.09), (-.70, .06)):                       # lines that slip
        j0, j1 = (int((c[1] + r * q - b.z0) * b.k) for q in (z - .05, z + .05))
        a[j0:j1] = np.roll(a[j0:j1], int(d * r * b.k), 1)
    b.put(into, a.astype(np.float32))


def summons(b, c, r, into='cut'):
    """Where they come through: two rings and a star that were scratched in and burnt, a hooked mark in every gap."""
    m = _new(b)
    for q, w in ((1.0, .050), (.80, .035)):
        _dot(b, m, c, r * q, line=r * w)
    P = [_pol(c, r * .79, -math.pi / 2 + 2 * math.pi * k / 5) for k in range(5)]
    for k in range(5):
        p, q = np.array(P[k]), np.array(P[(k + 2) % 5])
        o = (q - p)[::-1] * (1, -1) / np.linalg.norm(q - p) * r * .035
        _line(b, m, [p + o, q + o], r * .036), _line(b, m, [p - o, q - o], r * .020)
        a = -math.pi / 2 + 2 * math.pi * (k + .5) / 5
        d, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        o = np.asarray(c) + d * r * .90
        _line(b, m, S(o - t * r * .11, o - d * r * .035, o + t * r * .10 + d * r * .03), r * .035, r * .010)
        _line(b, m, [o + d * r * .05, o - d * r * .06], r * .028)
        if k % 2:
            _dot(b, m, o + t * r * .15, r * .018)
    b.put(into, m.astype(np.float32) / 255), b.put('inlay', m.astype(np.float32) / 255 * .9)                       # burnt red down in the scratch: black on steel was lost


# name: (how it is drawn, what on, blood thrown at it 0..1 (blood's; none here), how it is cut)
SHEET = dict(jaws=(lambda b: jaws(b, (0, -.12), 1.72), 'field_green', 0, dict(proud=(.40, .41, .38), polish=.8, stand=.09)), crate=(_crate, 'field_green', 0, dict(paint=True, gold=OCHRE)), comb=(lambda b: comb(b, W, W), 'party_black', 0, dict(proud=(.24, .25, .24), polish=.8, stand=.09)),
             slashes=(lambda b: (slashes(b, (0, .75), 2.6, .80), slashes(b, (0, -.75), 2.6, .80, lit=2)), 'plasma_shell', 0, dict(paint=True, gold=CYAN, wake=CYAN, power=2.2)), bracket_sight=(lambda b: bracket_sight(b, (0, 0), 1.75), 'party_black', 0, dict(paint=True, gold=RED)), circuit=(lambda b: circuit(b, W, W), 'card_board', 0, dict(proud=(.62, .62, .60), polish=.95)),
             burst=(lambda b: burst(b, (.55, -.35), 1.95, 150), 'bare_steel', 0, dict(paint=True, gold=BLOOD)), runs=(lambda b: runs(b, W, 1.45, 2.9), 'plasma_shell', 0, dict(paint=True, gold=BLOOD)), clawed=(lambda b: clawed(b, (0, 0), 3.05), 'field_green', 0, dict(proud=(.55, .55, .52), polish=.9, stand=.10)),
             glass_star=(lambda b: glass_star(b, (.1, .1), 1.75), 'plasma_shell', 0, dict(stand=.05)), tally=(lambda b: (tally(b, W, .85, 1.1, 24), tally(b, W, -.85, 1.1, 17, seed=8)), 'party_black', 0, dict(proud=(.5, .5, .5), ground=(.34, .34, .33))),
             ladder=(lambda b: ladder(b, W, 0, 3.2, n=6), 'demon_iron', 0, dict(proud=(.42, .33, .26), polish=.7, stand=.14)), scan_skull=(lambda b: scan_skull(b, (0, 0), 1.72), 'party_black', 0, dict(paint=True, gold=RED)), summons=(lambda b: summons(b, (0, 0), 1.72), 'bare_steel', 0, dict(paint=True, gold=(.42, .030, .008), stand=.10, ground=(.020, .004, .002))))
