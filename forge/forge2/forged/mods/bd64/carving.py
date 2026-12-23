"""What is written, thrown and scratched on things in Brutal Doom 64. Drawn new; docs/mods/bd64/KIT.md says which picture each came from.
Nothing here is carved by anybody: it is stencilled by a quartermaster, or it is what a fight leaves. Its letters are square and made of dots."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay, stencil
from ...kit.solids import spline

S = lambda *P: spline(P, 10)
F = lambda m: m.astype(np.float32) / 255


def _blob(b, m, c, r, rng, rough=.22, n=9, on=255):
    """A round thing that is not round."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    q = r * (1 + rng.uniform(-rough, rough, n))
    _poly(b, m, spline([(c[0] + a * math.cos(u), c[1] + a * math.sin(u)) for a, u in zip(q, t)], 8, closed=True), on)


def _worn(b, seed=3, much=.3, layer='inlay'):
    """Paint that has been carried about: holes in it, and long scrapes."""
    rng = np.random.default_rng(seed)
    n = cv2.resize(rng.random((b.h // 9 + 1, b.w // 9 + 1)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) * .6 + cv2.resize(rng.random((b.h // 34 + 1, b.w // 34 + 1)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) * .5
    k = np.clip((n - np.quantile(n, .42 * much)) * 14 + .5, 0, 1)
    m = _new(b)
    for _ in range(int(16 * much)):
        p, a, l = (rng.uniform(b.x0, b.x1), rng.uniform(b.z0, b.z1)), rng.normal(.5, .16), rng.uniform(.5, 1.6)
        _line(b, m, [p, (p[0] + l * math.cos(a), p[1] + l * math.sin(a))], .022, .005)
    setattr(b, layer, getattr(b, layer) * k * (1 - F(m)))


# the square letters of its menus, five dots high
DOTS = dict(K='101 101 110 101 101', I='1 1 1 1 1', L='100 100 100 100 111', S='111 100 111 001 111', A='111 101 111 101 101', R='110 101 110 101 101', M='11111 10101 10101 10101 10101', O='111 101 101 101 111', N='1111 1001 1001 1001 1001')
DOTS.update({'0': '111 101 101 101 111', '1': '1 1 1 1 1', '2': '111 001 111 100 111', '3': '111 001 111 001 111', '4': '101 101 111 001 001', '5': '111 100 111 001 111', '6': '111 100 111 101 111', '7': '111 001 001 001 001', '%': '101 001 010 100 101'})


def dots(b, m, text, at, tall, wide=1.35):
    """Its lettering: every stroke a run of oblong dots. at: the middle."""
    h = tall / 5
    w = h * wide
    rows = [DOTS[c].split() for c in text]
    x = at[0] - (sum(len(r[0]) + .7 for r in rows) - .7) * w / 2
    for r in rows:
        for j, l in enumerate(r):
            for i, c in enumerate(l):
                if c == '1':
                    z = at[1] + tall / 2 - (j + 1) * h
                    _poly(b, m, box((x + i * w - .004, x + (i + 1) * w + .004), (z - .004, z + h + .004)))
        x += (len(r[0]) + .7) * w


# ---------------------------------------------------------------- what is thrown
def burst(b, c, r, seed=4):
    """Hit from the front: a wet middle, long spokes flung out of it, drops past their ends."""
    rng, m = np.random.default_rng(seed), _new(b)
    c = np.asarray(c, float)
    _blob(b, m, c, r * .30, rng, .30, 13)
    for _ in range(46):
        a, l = rng.uniform(0, 2 * math.pi), r * rng.uniform(.35, 1.0)
        d = np.array([math.cos(a), math.sin(a)])
        side = np.array([-d[1], d[0]]) * rng.normal(0, .05) * r
        q = c + d * l + side
        _line(b, m, [c + d * r * .18, c + d * l * .6 + side * .3, q], [r * rng.uniform(.05, .11), r * .022, r * .008])
        _blob(b, m, q, r * rng.uniform(.012, .042), rng)
        if rng.random() < .6:
            _blob(b, m, c + d * (l + r * rng.uniform(.05, .22)) + side, r * rng.uniform(.008, .022), rng)
    for _ in range(90):
        a, l = rng.uniform(0, 2 * math.pi), r * abs(rng.normal(0, .42))
        _blob(b, m, c + l * np.array([math.cos(a), math.sin(a)]), r * rng.uniform(.006, .026), rng)
    b.put('inlay', F(m)), b.put('raised', F(m) * .8)


def runs(b, x0, x1, z, long, seed=7):
    """A slash of it across the top, and what was heavy going down in lines that end in beads."""
    rng, m = np.random.default_rng(seed), _new(b)
    P = S((x0, z + .16), (x0 * .5 + x1 * .5, z + .34), (x1, z - .10))
    _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .15, .4, .7, 1], [.03, .34, .46, .30, .03]))
    for x in np.linspace(x0, x1, 40):
        _blob(b, m, (x + rng.normal(0, .06), z + .22 + rng.normal(0, .26)), rng.uniform(.02, .12), rng, .35)
    for x in np.linspace(x0 + .25, x1 - .2, 9) + rng.uniform(-.12, .12, 9):
        l, w = long * rng.uniform(.25, 1.0), rng.uniform(.05, .11)
        _line(b, m, [(x, z + .15), (x + .01, z - l * .25), (x, z - l * .9), (x, z - l)], [w * 2.6, w, w * .55, w * .75])
        _blob(b, m, (x, z - l), w * .72, rng, .08)
    b.put('inlay', F(m)), b.put('raised', F(m) * .8)


def scratch(b, c, r):
    """Four claws, once, from the top left: deep where they went in, a burr of metal turned up along one lip."""
    m, u = _new(b), _new(b)
    for k, (o, l0, l1) in enumerate(((-.54, .74, .80), (-.18, 1.0, .98), (.18, .96, 1.0), (.52, .66, .76))):
        n, d = np.array([.64, .77]), np.array([.77, -.64])
        c0 = np.asarray(c, float) + n * o * r
        P = S(c0 - d * l0 * r, c0 - d * r * .2 + n * r * .05, c0 + d * r * .4 + n * r * .05, c0 + d * l1 * r - n * r * .03)
        w = np.interp(np.linspace(0, 1, len(P)), [0, .10, .5, 1], [.012, .15, .105, .006]) * r
        _line(b, u, P + n * r * .055, w * .8), _line(b, m, P, w)
        for t in (.3, .5, .72):                                     # where it chattered
            q = P[int(t * len(P))]
            _line(b, m, [q, q + n * r * .10 + d * r * .05], .03 * r, .006)
    b.put('cut', F(m)), b.put('raised', F(u) * (1 - F(m)))


def cracked(b, c, r, seed=12):
    """His visor, starred by a round: a hole, rays that fork, short rings between them that never close."""
    rng, l, h = np.random.default_rng(seed), _new(b), _new(b)
    c, n = np.asarray(c, float), 13
    A = np.linspace(0, 2 * math.pi, n, endpoint=False) + rng.uniform(-.16, .16, n)
    R = rng.uniform(.62, 1.0, n) * r
    at = lambda a, q: c + q * np.array([math.cos(a), math.sin(a)])
    for a, q in zip(A, R):
        P = [at(a + rng.normal(0, .05) * (t > .1), q * t) for t in np.linspace(.08, 1, 8)]
        _line(b, l, P, .055 * r, .008 * r)
        if rng.random() < .75:
            s = rng.choice((-1, 1))
            _line(b, l, [P[4], P[4] + .16 * r * np.array([math.cos(a + s * .7), math.sin(a + s * .7)]), P[4] + .34 * r * np.array([math.cos(a + s * .45), math.sin(a + s * .45)])], .026 * r, .006 * r)
    for t in (.20, .36, .55):
        for i in range(n):
            if rng.random() < (.95 if t < .3 else .62):
                a, e = A[i], A[(i + 1) % n] + (2 * math.pi if i == n - 1 else 0)
                if t * r < min(R[i], R[(i + 1) % n]) * .9:
                    _line(b, l, [at(a, t * r * rng.uniform(.92, 1.08)), at((a + e) / 2, t * r * .93), at(e, t * r * rng.uniform(.92, 1.08))], .022 * r, .012 * r)
    _blob(b, h, c, r * .085, rng, .3, 9)
    b.put('inlay', F(l) * (1 - F(h))), b.put('cut', F(h))


# ---------------------------------------------------------------- what is stencilled
def ammo(b, xr, zr):
    """The side of the big tin: a pressed panel, the word, a cross for the count, and the lot under it."""
    b.border(box(xr, zr), .10, .07), b.border(box(xr, zr), .24, .03)
    x = (xr[0] + xr[1]) / 2
    stencil(b, 'AMMO', (x, .42), .60)
    stencil(b, 'CAL 7.62  240', (x, -.50), .20), stencil(b, 'KEEP DRY', (x, -1.0), .20)
    _worn(b, 5, .34)


def shells(b, xr, zr, n=4):
    """The shell box: the word pressed into the lid, and four of them drawn in a row."""
    m, i, w = _new(b), _new(b), (xr[1] - xr[0]) / (n + .6)
    b.border(box(xr, zr), .08, .06)
    for k in range(n):
        x = xr[0] + (k + .8) * w
        _poly(b, i, box((x - w * .30, x + w * .30), (-1.05, .40)))
        for s in (-.18, 0, .18):
            _line(b, i, [(x + s * w, -1.0), (x + s * w, .38)], .025, on=0)
        _poly(b, m, box((x - w * .30, x + w * .30), (-1.42, -1.09))), _poly(b, m, box((x - w * .37, x + w * .37), (-1.55, -1.40)))
        _poly(b, i, box((x - w * .30, x + w * .30), (.40, .47)), 0)
    b.put('raised', F(m)), b.put('inlay', F(i))
    stencil(b, 'SHELLS', (0, 1.02), .40)
    _worn(b, 8, .22)


def medic(b, c, r):
    """The lid of the field kit: a red cross, two latches, a scuffed ring where somebody's thumb always goes."""
    i, m = _new(b), _new(b)
    c = np.asarray(c, float)
    a, w = r * .56, r * .20
    _poly(b, i, [c + q for q in ((-w, -a), (w, -a), (w, -w), (a, -w), (a, w), (w, w), (w, a), (-w, a), (-w, w), (-a, w), (-a, -w), (-w, -w))])
    b.put('inlay', F(i))
    for s in (1, -1):
        _poly(b, m, box((c[0] + s * r * .66 - r * .13, c[0] + s * r * .66 + r * .13), (c[1] + r * .52, c[1] + r * .98)))
        _poly(b, m, box((c[0] + s * r * .66 - r * .07, c[0] + s * r * .66 + r * .07), (c[1] + r * .58, c[1] + r * .74)), 0)
    b.put('raised', F(m)), b.border(box((c[0] - r, c[0] + r), (c[1] - r, c[1] + r)), .05, .05)
    b.cut *= 1 - F(m)
    _worn(b, 9, .30)


def bands(b, xr, zr):
    """Round a rocket: two red bands, one broad and one thin, arrows for this end up, and what it is."""
    i, x = _new(b), xr
    for z0, z1 in ((.95, 1.55), (.62, .74), (-1.55, -1.35)):
        _poly(b, i, box(x, (z0, z1)))
    for k in (-1.2, -.6, 0, .6, 1.2):
        _poly(b, i, [(k - .16, -.98), (k + .16, -.98), (k + .16, -.82), (k, -.64), (k - .16, -.82)]), _poly(b, i, [(k - .16, -1.10), (k, -.92), (k + .16, -1.10), (k + .16, -1.0), (k, -.82), (k - .16, -1.0)], 0)
    b.put('inlay', F(i))
    stencil(b, 'ROCKET HE', (0, .18), .30), stencil(b, 'NOSE FORWARD', (0, -.36), .175)
    for z in (1.72, .50, -1.22, -1.68):
        b.lines([(xr[0], z), (xr[1], z)], .035)
    _worn(b, 10, .32)


def kills(b, xr, zr):
    """The board at the end: its square letters, and the count under them kept by hand with a knife."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(3)
    dots(b, m, 'KILLS', (0, 1.05), .86, 1.15)
    b.put('inlay', F(m)), b.put('raised', F(m))
    x, n = xr[0] + .22, 0
    for row, count in ((.05, 5), (-.72, 5), (-1.49, 3)):
        x = xr[0] + .16
        for g in range(count):
            for k in range(4):
                q = x + k * .135
                _line(b, l, [(q + rng.normal(0, .015), row + .26 + rng.normal(0, .03)), (q + rng.normal(0, .02), row - .26 + rng.normal(0, .03))], .05, .02)
            if not (row < -1 and g == 2):
                _line(b, l, [(x - .08, row - .16), (x + .49, row + .17)], .055, .016)
            x += .70
    b.put('cut', F(l))


# ---------------------------------------------------------------- its machines
def lock_on(b, c, r):
    """What the rocket launcher's little screen shows: a cone of ground, a thing in it, four corners closing."""
    i, d, c = _new(b), _new(b), np.asarray(c, float)
    _poly(b, d, spline([c + (r * x, r * z) for x, z in ((-.95, -.72), (-.95, .72), (-.72, .95), (.72, .95), (.95, .72), (.95, -.72), (.72, -.95), (-.72, -.95))], 1, closed=True))
    b.put('ground', F(d))
    f = [c + (0, -.86 * r)]
    for q in (.42, .78, 1.16, 1.52):
        t = np.linspace(math.pi * .28, math.pi * .72, 24)
        _line(b, i, [f[0] + q * r * np.array([math.cos(a), math.sin(a)]) for a in t], .028 * r)
    for a in (.28, .39, .5, .61, .72):
        _line(b, i, [f[0] + .10 * r * np.array([math.cos(a * math.pi), math.sin(a * math.pi)]), f[0] + 1.52 * r * np.array([math.cos(a * math.pi), math.sin(a * math.pi)])], .024 * r)
    q = c + (r * .16, r * .18)
    _poly(b, i, [q + r * np.array(p) for p in ((0, .15), (.13, -.09), (-.13, -.09))])
    for sx in (1, -1):
        for sz in (1, -1):
            _line(b, i, [q + r * np.array((sx * .30, sz * .16)), q + r * np.array((sx * .30, sz * .30)), q + r * np.array((sx * .16, sz * .30))], .045 * r)
    b.put('inlay', F(i) * F(d)), b.ground.__imul__(1 - b.inlay)
    b.border(box((c[0] - r, c[0] + r), (c[1] - r, c[1] + r)), .02, .04)
    k = _new(b)
    dots(b, k, '64', c + (-.62 * r, .70 * r), .22 * r)
    b.put('inlay', F(k))


def arms(b, xr, zr):
    """The rack of guns on his bar: nine holes in a plate, the ones he carries lit."""
    m, i, w, h = _new(b), _new(b), (xr[1] - xr[0]) / 3, (zr[1] - zr[0]) / 3
    for n in range(9):
        x, z = xr[0] + (n % 3 + .5) * w, zr[1] - (n // 3 + .5) * h
        _poly(b, m, box((x - w * .42, x + w * .42), (z - h * .42, z + h * .42)))
        if n < 7:
            dots(b, i, str(n + 1), (x, z), h * .52, 1.2)
    lit = np.isin(np.clip(((b.z1 - (np.arange(b.h)[:, None] / b.k + b.z0)) - (b.z1 - zr[1])) // h, 0, 2) * 3 + np.clip((np.arange(b.w)[None] / b.k + b.x0 - xr[0]) // w, 0, 2), (0, 1, 2, 4))
    b.put('ground', F(m) * (1 - F(i))), b.put('inlay', F(i) * lit), b.put('raised', F(i) * ~lit * .8)
    b.border(box((xr[0] - .1, xr[1] + .1), (zr[0] - .1, zr[1] + .1)), .0, .05)


def louvers(b, xr, zr, n=9):
    """The back of the twin saw: a hatch of ribs with a bolt in each corner and a stamped number."""
    m, d = _new(b), _new(b)
    _poly(b, d, [(xr[0] + .3, zr[0] + .75), (xr[1] - .3, zr[0] + .75), (xr[1] - .55, zr[1] - .15), (xr[0] + .55, zr[1] - .15)])
    b.put('ground', F(d))
    for k in range(n):
        x0, x1 = (np.interp(k, [0, n - 1], [xr[0] + a, xr[1] - a]) for a in (.62, .80))
        _line(b, m, [(x0, zr[0] + .92), (x1, zr[1] - .32)], .20, .17)
    b.put('raised', F(m)), b.ground.__imul__(1 - F(m))
    b.words('SAW 2 - 6417', (0, zr[0] + .38), .20, 'cut', kind='plain')
    r, q = _new(b), _new(b)
    for x in (xr[0] + .16, xr[1] - .16):
        for z in (zr[0] + .2, zr[1] - .2):
            _dot(b, r, (x, z), .11), _dot(b, q, (x, z), .16)
    b.put('raised', F(r)), b.put('cut', (F(q) - F(r)).clip(0))


def map_chip(b, c, r):
    """The computer map: a card with one corner bitten off, a square spiral of track, a light that says it works."""
    m, l, i, c = _new(b), _new(b), _new(b), np.asarray(c, float)
    u = lambda *P: [c + r * np.array(p) for p in P]
    _poly(b, m, u((-.80, .95), (.28, .95), (.44, .62), (.62, .20), (.90, -.28), (.90, -.95), (-.80, -.95)))
    d = b.inside(F(m))
    b.put('raised', np.clip((d - .02) * b.k, 0, 1) * np.clip((.16 - d) * b.k, 0, 1)), b.put('ground', np.clip((d - .16) * b.k, 0, 1))
    for P in (((-.50, .25), (-.50, -.68), (.58, -.68), (.58, -.34), (.30, .02), (.30, .28), (-.22, .28), (-.22, -.38), (.24, -.38), (.24, -.12), (.02, -.12)), ((-.06, .74), (.16, .74), (.16, .48)), ((-.36, -.68), (-.36, -.95 + .16)), ((.10, -.68), (.10, -.95 + .16))):
        _line(b, l, u(*P[:1]) + [q for p in P[1:] for q in u(p)], .085 * r)
        for p in (P[0], P[-1]):
            _dot(b, l, u(p)[0], .085 * r)
    b.put('raised', F(l)), b.ground.__imul__(1 - F(l))
    _poly(b, i, u((-.60, .48), (-.30, .48), (-.30, .76), (-.60, .76)))
    b.put('inlay', F(i)), b.raised.__imul__(1 - F(i))


# ---------------------------------------------------------------- the other side
def eye_star(b, c, r):
    """The floating eye's cage: a star of five bent from one green wire, a slit eye shut up in it."""
    m, l, i, c = _new(b), _new(b), _new(b), np.asarray(c, float)
    at = lambda q, a: c + r * q * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    P = []
    for k in range(5):
        a = 90 + 72 * k + (0, 5, -4, 3, -6)[k]
        P += [at(.98, a), at(.50, a + 36)]
    P = spline(P, 9, closed=True)
    w = .070 * r * (1 + .35 * np.sin(np.linspace(0, 40, len(P))))
    _line(b, i, np.vstack([P, P[:2]]), np.r_[w, w[:2]])
    t = np.linspace(0, 2 * math.pi, 60)
    _line(b, i, [c + r * .56 * np.array([math.cos(a) * 1.02, math.sin(a) * .96]) for a in t], .055 * r)
    eye = np.vstack([S(c + (-.44 * r, 0), c + (0, .25 * r), c + (.44 * r, 0)), S(c + (.44 * r, 0), c + (0, -.23 * r), c + (-.44 * r, 0))])
    _poly(b, m, eye)
    d = _new(b)
    _dot(b, d, c, .17 * r), _dot(b, d, c, .13 * r, 0), _line(b, d, [c + (0, .125 * r), c, c + (0, -.125 * r)], [.012 * r, .075 * r, .012 * r])
    b.put('inlay', F(i)), b.put('raised', F(m) * (1 - F(d))), b.put('cut', F(d))
    v, rng = _new(b), np.random.default_rng(2)
    for a in np.linspace(0, 2 * math.pi, 14, endpoint=False):
        q = np.array([math.cos(a) * .36, math.sin(a) * .15]) * r
        _line(b, v, [c + q, c + q * .75 + rng.normal(0, .015, 2) * r, c + q * .56], .018 * r, .005)
    b.put('cut', F(v) * F(m) * .8)


def gut_line(b, xr, z, tall, n=7):
    """A border: one gut, folded back and forth along the edge as it fell, tied off at the end."""
    k, w = (xr[1] - xr[0]) / n, tall * .30
    for j in range(2):                                              # the folds that lie under, then the ones over them
        m, sh = _new(b), _new(b)
        for i in range(n):
            if i % 2 == j:
                x = xr[0] + i * k
                P = S((x - .10 * k, z - tall * .30), (x + .20 * k, z + tall * .32), (x + .62 * k, z + tall * .34), (x + .80 * k, z - tall * .05), (x + .98 * k, z - tall * .34), (x + 1.18 * k, z - tall * .25))
                _line(b, sh, P, w * 1.30), _line(b, m, P, w)
                for t in np.linspace(.08, .92, 9):
                    q = int(t * (len(P) - 2))
                    d = P[q + 1] - P[q]
                    d = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-9)
                    _line(b, m, [P[q] - d * w * .5, P[q] - d * w * .12], .035, .01, on=0)
        for a in ('raised', 'cut'):
            setattr(b, a, getattr(b, a) * (1 - F(sh)))
        b.put('cut', (F(sh) - F(m)).clip(0)), b.put('raised', F(m))


W = (-1.8, 1.8)
Z = box(W, W)
_f = dict(proud='own')
_p = lambda c, **k: dict(dict(paint=True, gold=c, proud='own'), **k)
_g = lambda c, p=.9, asleep=.8: dict(gold=tuple(x * asleep for x in c), wake=c, power=p, proud='own', paint=True)
SOOT, CREAM = (.012, .010, .008), (.42, .40, .30)
RED, GRN = (.20, .003, .003), (.018, .115, .009)
_wet = lambda c: dict(paint=True, gold=c, proud=c, polish=.95, ground=c, stand=.07)
# name: (how it is drawn, what on, how much of it is over everything 0..1, how it is cut)
SHEET = dict(burst=(lambda b: burst(b, (0, .05), 1.72), 'graft_steel', 0, _wet(RED)), runs=(lambda b: runs(b, -1.6, 1.6, .85, 2.5), 'graft_steel', 0, _wet(GRN)), scratch=(lambda b: scratch(b, (0, 0), 1.7), 'cannon_blue', 0, dict(proud=(.62, .68, .80), polish=.9, stand=.10)),
             cracked=(lambda b: cracked(b, (-.1, .1), 1.75), 'night_violet', 0, _p((.62, .66, .72))), ammo=(lambda b: ammo(b, W, (-1.75, 1.75)), 'box_olive', 0, _p(CREAM)), shells=(lambda b: shells(b, W, (-1.75, 1.75)), 'box_olive', 0, _p((.34, .020, .014), proud=(.62, .44, .16), polish=.9)),
             medic=(lambda b: medic(b, (0, 0), 1.75), 'box_olive', 0, _p((.36, .012, .010))), bands=(lambda b: bands(b, W, W), 'rocket_tan', 0, _p((.27, .016, .012))), kills=(lambda b: kills(b, W, W), 'graft_steel', .12, _p((.40, .008, .008))),
             lock_on=(lambda b: lock_on(b, (0, 0), 1.75), 'cannon_blue', 0, _g((.06, .85, .10), .9)), arms=(lambda b: arms(b, (-1.65, 1.65), (-1.65, 1.65)), 'cannon_blue', 0, _g((1.0, .06, .03), .9)), louvers=(lambda b: louvers(b, W, (-1.75, 1.75)), 'graft_steel', .18, _f),
             map_chip=(lambda b: map_chip(b, (0, 0), 1.8), 'graft_steel', 0, _g((.06, .85, .10), 1.0)), eye_star=(lambda b: eye_star(b, (0, 0), 1.8), 'torn_meat', 0, _g((.16, .85, .03), .7)), gut_line=(lambda b: [gut_line(b, (-2.1, 2.1), z, 1.05) for z in (1.15, -.02, -1.2)], 'gut_pale', 0, dict(proud='own', polish=.2, stand=.13)))
