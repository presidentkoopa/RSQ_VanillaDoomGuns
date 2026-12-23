"""What Treasure Tech stamps, paints and carves. Drawn new, with a fat line; docs/mods/ttech/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay  # noqa: F401
from ...kit.solids import spline

F = lambda m: m.astype(np.float32) / 255
C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r, turn=0.0):
    c, k, s = np.asarray(c, float), math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda x, y: c + r * np.array([x * k - y * s, x * s + y * k])


def star5(c, r, fat=.52, turn=90.0, n=5, soft=6):
    """A star with round points, fat enough to hug."""
    P = []
    for k in range(2 * n):
        a, q = math.radians(turn) + math.pi * k / n, r * (1 if k % 2 == 0 else fat)
        P.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a)))
    out = []
    for k, p in enumerate(P):
        a, b, p = np.array(P[k - 1]), np.array(P[(k + 1) % len(P)]), np.array(p)
        t = .16 if k % 2 == 0 else .10
        q0, q1 = p + (a - p) * t, p + (b - p) * t
        out += [(1 - u) ** 2 * q0 + 2 * u * (1 - u) * p + u * u * q1 for u in np.linspace(0, 1, soft)]
    return out


def stars(b, c, r, into='raised'):
    """What goes round your head when you are hit: a big one, two small ones, a ring they run on."""
    m, l = _new(b), _new(b)
    u = _in(c, r)
    t = np.linspace(0, 2 * math.pi, 70)
    _line(b, m, [u(.92 * math.cos(a), -.20 + .30 * math.sin(a)) for a in t], r * .065)
    for (x, y), q, tn in (((0, .24), .62, 90), ((-.72, -.30), .33, 78), ((.72, -.30), .33, 102)):
        _poly(b, m, star5(u(x, y), r * q * 1.16, .58, tn), 0), _poly(b, m, star5(u(x, y), r * q, .55, tn)), _poly(b, l, star5(u(x, y), r * q * .66, .55, tn))
        _poly(b, l, star5(u(x, y), r * q * .56, .55, tn), 0)
    a = lay(b, m, into)
    b.put('cut', F(l) * a)


def meter(b, c, r, word='HEAT', full=.72, into='inlay', n=14):
    """A word, two marks after it if it is too late, a bar in a box."""
    m, u = _new(b), _in(c, r)
    q = lambda x0, x1, y0, y1, on=255: _poly(b, m, [u(x0, y0), u(x1, y0), u(x1, y1), u(x0, y1)], on)
    q(-1, 1, -.62, .04), q(-.92, .92, -.54, -.04, 0)
    for k in range(int(n * full)):
        x = -.86 + k * 1.72 / n
        q(x, x + 1.72 / n * .66, -.47, -.11)
    for k in range(2):
        x = .66 + .20 * k
        _poly(b, m, [u(x, .62), u(x + .13, .62), u(x + .10, .30), u(x + .03, .30)]), q(x + .02, x + .11, .14, .24)
    b.put(into, F(m))
    b.words(word, u(-.22, .38), r * .36, into, kind='plain', track=.02)


def comb(b, xr, zr, r=.34, seed=5, into='raised'):
    """Honeycomb in wax: round-cornered cells, some capped, some run over (the honey is `inlay`)."""
    rng, wall, hon = np.random.default_rng(seed), _new(b), _new(b)
    s, C_ = r * math.sqrt(3), []
    for j in range(int((zr[1] - zr[0]) / (1.5 * r)) + 1):
        for i in range(int((xr[1] - xr[0]) / s) + 1):
            c = (xr[0] + s * .5 + i * s + (j % 2) * s / 2, zr[0] + r + j * 1.5 * r)
            if c[0] + s * .4 < xr[1] and c[1] + r * .8 < zr[1]:
                C_.append(c)
    hx = lambda c, q: [(c[0] + q * math.cos(math.pi * k / 3 + math.pi / 6), c[1] + q * math.sin(math.pi * k / 3 + math.pi / 6)) for k in range(6)]
    for c in C_:
        _poly(b, wall, hx(c, r * 1.10))
    for c in C_:
        t = rng.random()
        if t < .20:                                           # capped
            _poly(b, wall, hx(c, r * .80), 90)
            continue
        P = spline(hx(c, r * .74), 5, closed=True)
        _poly(b, wall, P, 0)
        if t < .72:
            _poly(b, hon, P)
        if t > .60:
            d = rng.uniform(.5, 1.5) * r
            x = c[0] + rng.uniform(-.2, .2) * r
            _line(b, hon, [(x, c[1] - r * .5), (x, c[1] - r * .5 - d)], r * .20, r * .13), _dot(b, hon, (x, c[1] - r * .5 - d), r * .15)
    k = 2 * int(.03 * b.k) + 1
    a = cv2.GaussianBlur(F(wall), (k, k), 0) * (1 - F(hon))
    b.put(into, a), b.put('ground', ((F(wall) < .1) & (cv2.dilate(wall, np.ones((9, 9), np.uint8)) > 0)).astype(np.float32) * (1 - F(hon)) * .8)
    b.put('inlay', F(hon))


def bee(b, c, r, turn=0.0, into='inlay'):
    """Small, round, cross, stripes and a sting. It is drawn as it flies: a line behind it that loops."""
    m, u = _new(b), _in(c, r, turn)
    for s, (x, y, w, h, t) in ((1, (-.05, .52, .24, .40, 24)), (1, (.26, .50, .19, .33, -14))):
        a = np.linspace(0, 2 * math.pi, 30, endpoint=False)
        k, q = math.cos(math.radians(t)), math.sin(math.radians(t))
        E = lambda f: [u(x + f * (w * math.cos(v) * k - h * math.sin(v) * q), y + f * (w * math.cos(v) * q + h * math.sin(v) * k)) for v in a]
        _poly(b, m, E(1)), _poly(b, m, E(.74), 0)
    P = C(u(-.62, -.02), u(-.38, .27), u(.05, .34), u(.48, .28), u(.76, .04), u(.70, -.24), u(.40, -.36), u(-.02, -.37), u(-.42, -.24))
    g = _new(b)
    _poly(b, g, P)
    m = np.where(cv2.dilate(g, np.ones((13, 13), np.uint8)) > 0, 0, m).astype(np.uint8)
    q = _new(b)
    _poly(b, q, P)
    for x in (-.30, .02, .32):                                # the stripes are left out
        _line(b, q, S(u(x - .02, .5), u(x + .05, 0), u(x - .02, -.5)), r * .135, on=0)
    m = np.maximum(m, q)
    _poly(b, m, [u(-.62, .06), u(-.92, -.06), u(-.58, -.12)])
    _dot(b, m, u(.60, .06), r * .085, 0), _line(b, m, [u(.46, .22), u(.68, .15)], r * .045, on=0)
    for x in (.62, .74):
        _line(b, m, S(u(x, .20), u(x + .08, .42), u(x + .20, .48)), r * .045), _dot(b, m, u(x + .20, .48), r * .055)
    L = S(u(-1.0, -.10), u(-1.18, -.34), u(-1.0, -.60), u(-.72, -.50), u(-.80, -.28), u(-1.12, -.42), u(-1.30, -.86))
    for k in range(0, len(L) - 4, 6):
        _line(b, m, L[k:k + 4], r * .05)
    b.put(into, F(m))


def keyskull(b, c, r, into='raised'):
    """A lock that is a skull: round head, no jaw to speak of, a keyhole where the nose was."""
    m, u = _new(b), _in(c, r)
    M_ = lambda P: P + [(-x, y) for x, y in P[::-1]]
    _poly(b, m, C(*[u(*p) for p in M_([(0, .92), (.52, .84), (.86, .46), (.84, .02), (.60, -.28), (.50, -.40)])]))
    for k in range(4):
        x = -.375 + k * .25
        _poly(b, m, C(u(x - .11, -.36), u(x + .11, -.36), u(x + .10, -.80), u(x, -.88), u(x - .10, -.80)))
    for s in (1, -1):
        _poly(b, m, C(u(s * .18, .18), u(s * .26, .42), u(s * .52, .46), u(s * .66, .22), u(s * .52, -.02), u(s * .30, .0)), 0), _dot(b, m, u(s * .40, .20), r * .075)
    _dot(b, m, u(0, -.02), r * .105, 0), _poly(b, m, [u(-.045, -.04), u(.045, -.04), u(.095, -.36), u(-.095, -.36)], 0)
    a = lay(b, m, into)
    l = _new(b)
    _line(b, l, S(u(.30, .80), u(.42, .66), u(.34, .58), u(.46, .50)), r * .035, r * .015)
    b.put('cut', F(l) * a)


def corners(b, xr, zr, into='raised'):
    """The gold corners of a good chest, all four: a fat strap each way with a round end and a rivet, a gusset between them, a star on it. No curls."""
    m, l = _new(b), _new(b)
    cx, cz, W, H = (xr[0] + xr[1]) / 2, (zr[0] + zr[1]) / 2, (xr[1] - xr[0]) / 2, (zr[1] - zr[0]) / 2
    r = min(W, H)
    for sx in (1, -1):
        for sz in (1, -1):
            f = lambda x, y: (cx + sx * (W - r * x), cz + sz * (H - r * y))
            _poly(b, m, [f(0, 0), f(.62, 0), f(.56, .14), f(.14, .56), f(0, .62)])
            for q in ((lambda x, y: f(x, y)), (lambda x, y: f(y, x))):
                _line(b, m, [q(.13, .13), q(.72, .13)], r * .26), _dot(b, m, q(.74, .13), r * .165)
                _dot(b, l, q(.74, .13), r * .075), _dot(b, m, q(.74, .13), r * .050), _line(b, l, [q(.40, .045), q(.60, .045)], r * .022)
            tn = 45 if sx * sz > 0 else 135
            _poly(b, l, star5(f(.215, .215), r * .185, .55, tn)), _poly(b, l, star5(f(.215, .215), r * .125, .55, tn), 0)
    a = lay(b, m, into)
    b.put('cut', F(l) * a)


def flag(b, xr, zr, n=9, into='inlay', wave=.10):
    """A chequered flag, flown: it bends, and the far end is torn."""
    rng, m, H = np.random.default_rng(4), _new(b), zr[1] - zr[0]
    s = (xr[1] - xr[0]) / n
    f = lambda x, y: (x, zr[0] + y * H + wave * H * math.sin(2 * math.pi * (x - xr[0]) / (xr[1] - xr[0]) * 1.25))
    k = max(2, int(round(H / s)))
    for i in range(n):
        for j in range(k):
            if (i + j) % 2 == 0:
                x0, x1 = xr[0] + i * s, xr[0] + (i + 1) * s
                if i == n - 1:
                    x1 -= s * rng.uniform(.1, .7)
                X = np.linspace(x0, x1, 8)
                _poly(b, m, [f(x, j / k) for x in X] + [f(x, (j + 1) / k) for x in X[::-1]])
    for y in (0, 1):
        _line(b, m, [f(x, y) for x in np.linspace(xr[0], xr[1] - s * .5, 40)], H * .025)
    b.put(into, F(m))


def roundel(b, c, r, n='8', into='inlay'):
    """The number on the door of the car the gun was made from."""
    m = _new(b)
    _dot(b, m, c, r), _dot(b, m, c, r * .86, 0), _dot(b, m, c, r * .80)
    for k, (y, w) in enumerate(((.30, .16), (0, .10), (-.20, .05))):       # speed, both sides
        for s in (1, -1):
            _line(b, m, [(c[0] + s * r * 1.08, c[1] + y * r), (c[0] + s * r * (1.45 - .06 * k), c[1] + y * r)], r * w)
    keep = b.inlay.copy()
    b.inlay[:] = 0
    b.words(n, c, r * .95, 'inlay', kind='plain')
    w = b.inlay.copy()
    b.inlay[:] = np.maximum(keep, np.clip(F(m) - w, 0, 1))


def blast(b, c, r, word='POP!', seed=6, into='inlay'):
    """It went off: a jagged cloud with a word in it."""
    rng, m, u = np.random.default_rng(seed), _new(b), _in(c, r)

    def jag(q0, q1, n=15):
        P = []
        for k in range(2 * n):
            a, q = math.pi * k / n, (q0 if k % 2 == 0 else q1) * rng.uniform(.88, 1.06)
            P.append(u(q * 1.12 * math.cos(a), q * .86 * math.sin(a)))
        return P
    s = rng.bit_generator.state
    _poly(b, m, jag(1.0, .74))
    rng.bit_generator.state = s
    _poly(b, m, jag(.90, .66), 0)
    rng.bit_generator.state = s
    _poly(b, m, jag(.82, .60))
    keep = b.inlay.copy()
    b.inlay[:] = 0
    b.words(word, u(0, .0), r * .36, 'inlay', 7, kind='plain', track=.0)
    w = cv2.dilate(b.inlay, np.ones((5, 5)))
    b.inlay[:] = np.maximum(keep, np.clip(F(m) - w, 0, 1))


def paw(b, c, r, into='raised'):
    """The bear's: a broad pad, five toes, claws that went in further."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(0, .10), u(-.40, .08), u(-.66, -.22), u(-.60, -.62), u(-.26, -.70), u(0, -.60), u(.26, -.70), u(.60, -.62), u(.66, -.22), u(.40, .08)))
    for x, y, q, t in ((-.78, .10, .16, 28), (-.44, .40, .185, 13), (0, .50, .20, 0), (.44, .40, .185, -13), (.78, .10, .16, -28)):
        a = np.linspace(0, 2 * math.pi, 26, endpoint=False)
        k, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        _poly(b, m, [u(x + q * math.cos(v) * k - q * 1.3 * math.sin(v) * s, y + q * math.cos(v) * s + q * 1.3 * math.sin(v) * k) for v in a])
        f = lambda d, w: u(x - s * d + k * w, y + k * d + s * w)
        P = S(f(q * 1.50, 0), f(q * 1.9, .02), f(q * 2.9, 0))
        _line(b, l, P, r * np.linspace(.085, .015, len(P)))
    a = lay(b, m, into, None)
    b.put('cut', F(l))


def chart(b, c, r, seed=3, into='inlay'):
    """Half a map: a coast, waves, a palm, a line of dashes that goes the long way, and the cross."""
    rng, m, u = np.random.default_rng(seed), _new(b), _in(c, r)
    coast = S(u(-1.0, .42), u(-.72, .30), u(-.62, .52), u(-.30, .58), u(-.10, .84), u(.26, .78), u(.40, .94), u(.72, .72), u(.98, .80))
    low = S(u(-1.0, -.52), u(-.70, -.60), u(-.50, -.44), u(-.22, -.66), u(.10, -.60), u(.30, -.82), u(.66, -.70), u(.98, -.86))
    for P in (coast, low):
        _line(b, m, P, r * .045)
        for k in range(3, len(P) - 3, 5):
            d = P[k + 1] - P[k - 1]
            n = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6) * (1 if P is coast else -1)
            _line(b, m, [P[k] + n * r * .05, P[k] + n * r * rng.uniform(.09, .15)], r * .022)
    D = S(u(-.80, -.20), u(-.52, .10), u(-.22, -.16), u(.10, -.30), u(.26, .06), u(.10, .34), u(.42, .44), u(.62, .16))
    for k in range(0, len(D) - 4, 6):
        _line(b, m, D[k:k + 4], r * .05)
    x = _in(u(.66, -.12), r * .19)
    for s in (1, -1):
        _line(b, m, S(x(-1, -s), x(-.1, .05 * s), x(1, s)), r * .085, r * .05)
    p = _in(u(-.50, -.02), r)
    _line(b, m, S(p(0, 0), p(.03, .14), p(-.01, .28)), r * .055, r * .035)
    for a in (-10, 28, 66, 118, 156, 192):
        q = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * .20
        _line(b, m, S(p(-.01, .28), p(-.01 + q[0] * .6, .30 + q[1] * .7), p(-.01 + q[0], .26 + q[1] * .5)), r * .045, r * .012)
    for x, y in ((-.05, .58 - 1.02), (.62, -.48), (-.86, .10), (.86, .46)):
        _line(b, m, S(u(x - .10, y), u(x - .05, y + .05), u(x, y), u(x + .05, y + .05), u(x + .10, y)), r * .026)
    b.put(into, F(m))


def rubble(b, xr, zr, seed=8, into='raised'):
    """The block wall: soft stones shut in their courses, each with a swirl worn in it."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    n = max(1, int(round((zr[1] - zr[0]) / .95)))
    h = (zr[1] - zr[0]) / n
    for j in range(n):
        x = xr[0] - (.55 if j % 2 else 0)
        while x < xr[1]:
            w = rng.uniform(1.15, 1.55)
            x0, x1, z0, z1 = max(x, xr[0]) + .04, min(x + w, xr[1]) - .04, zr[0] + j * h + .04, zr[0] + (j + 1) * h - .04
            x += w
            if x1 - x0 < .25:
                continue
            c, q = np.array([(x0 + x1) / 2, (z0 + z1) / 2]), np.array([(x1 - x0) / 2, (z1 - z0) / 2])
            _poly(b, m, C(*[c + q * (math.copysign(abs(math.cos(a)) ** .45, math.cos(a)), math.copysign(abs(math.sin(a)) ** .45, math.sin(a))) * rng.uniform(.93, 1.0) for a in np.linspace(.2, 6.48, 14, endpoint=False)]))
            if x1 - x0 > .7:
                a = np.linspace(rng.uniform(0, 6), rng.uniform(8, 11), 40)
                _line(b, l, [c + q * (.62 * (1 - .07 * v / 1.0) * math.cos(v), .55 * (1 - .07 * v / 1.0) * math.sin(v)) + (rng.uniform(-.004, .004),) * 2 for v in a - a[0] + rng.uniform(0, 1)], .045, .018)
    k = 2 * int(.05 * b.k) + 1
    a = cv2.GaussianBlur(F(m), (k, k), 0) * F(m)
    b.put(into, a), b.put('ground', (1 - F(m)) * (b.fill(box(xr, zr)))), b.put('cut', F(l) * a * .9)


def coins(b, xr, z, tall, into='raised'):
    """A row of them, lying over each other like roof tiles, a different thing struck on each."""
    r = tall / 2
    n = max(1, int((xr[1] - xr[0] - tall) / (r * 1.30)))
    s, m, l = (xr[1] - xr[0] - tall) / n, _new(b), _new(b)
    for k in range(n + 1):
        c = (xr[0] + r + k * s, z + r)
        _dot(b, m, c, r * 1.07, 0), _dot(b, l, c, r * 1.07, 0), _dot(b, m, c, r), _dot(b, l, c, r * .80, line=r * .06)
        if k % 3 == 0:
            _poly(b, l, star5(c, r * .55))
        elif k % 3 == 1:
            _line(b, l, S(*[(c[0] + r * x, c[1] + r * y) for x, y in ((.26, .28), (0, .42), (-.27, .24), (0, 0), (.27, -.24), (0, -.42), (-.26, -.28))]), r * .13), _line(b, l, [(c[0], c[1] + r * .58), (c[0], c[1] - r * .58)], r * .09)
        else:
            _poly(b, l, C(*[(c[0] + r * x, c[1] + r * y) for x, y in ((0, .50), (.36, .18), (.24, -.14), (.18, -.42), (-.18, -.42), (-.24, -.14), (-.36, .18))])), [_dot(b, l, (c[0] + r * q, c[1] + r * .10), r * .09, 0) for q in (.15, -.15)]
    a = lay(b, m, into)
    b.put('cut', F(l) * a)


W = (-1.8, 1.8)
_f = dict(proud='own', stand=.09)
_g = dict(proud=(1.0, .62, .14), polish=.95, stand=.10)              # gold (or what proud= says) laid on something else: on its own colour a mark cannot be read
_p = lambda c, **k: dict(paint=True, gold=c, **k)
DARK, SNOW, SUN = (.016, .010, .040), (.88, .87, .93), (1.0, .50, .02)
# name: (how it is drawn, what on, blood, how it is cut)
SHEET = dict(stars=(lambda b: stars(b, (0, 0), 1.75), 'ink_steel', 0, _g), meter=(lambda b: meter(b, (0, 0), 1.7), 'ink_steel', 0, _p((.95, .06, .03), lit=(1.0, .05, .02), power=1.1)), comb=(lambda b: comb(b, (-1.9, 1.9), (-1.85, 1.9)), 'hornet_amber', 0, dict(proud='own', stand=.14, paint=True, gold=(.95, .30, .008), lit=(1.0, .28, .01), power=.45)),
             bee=(lambda b: (bee(b, (.45, .25), 1.25, 12), bee(b, (-1.0, -1.25), .55, -8)), 'hornet_amber', 0, _p(DARK)), keyskull=(lambda b: keyskull(b, (0, 0), 1.75), 'buster_red', 0, dict(_g, proud=(.80, .81, .88))), corners=(lambda b: corners(b, (-1.85, 1.85), (-1.85, 1.85)), 'chest_wood', 0, _g),
             flag=(lambda b: flag(b, (-1.7, 1.75), (-1.0, 1.0)), 'rally_white', 0, _p(DARK)), roundel=(lambda b: roundel(b, (0, 0), 1.25), 'buster_red', 0, _p(SNOW)), blast=(lambda b: blast(b, (0, 0), 1.65), 'kuma_teal', 0, _p(SUN)), paw=(lambda b: paw(b, (0, -.15), 1.55), 'kuma_teal', 0, _f),
             chart=(lambda b: chart(b, (0, 0), 1.8), 'parchment', 0, _p((.20, .045, .016))), rubble=(lambda b: rubble(b, (-1.9, 1.9), (-1.9, 1.9)), 'lilac_stone', 0, dict(proud='own', stand=.14)), coins=(lambda b: (coins(b, (-1.85, 1.85), .15, 1.35), coins(b, (-1.85, 1.85), -1.45, 1.0)), 'chest_wood', 0, _g))
