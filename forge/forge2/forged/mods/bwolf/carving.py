"""What Brutal Wolfenstein II scratches, stamps and sprays: the torn title, the prison's stones, case files, warhead bands, counted heads. Drawn new; KIT.md says from which picture.
No party signs, no portraits: none of that is in here."""
import math

import cv2
import numpy as np
from scipy import ndimage as nd

from ...kit.carving import _dot, _line, _new, _poly, box, stencil
from ...kit.carving import lay as _lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def lay(b, m, into='raised', field=None, **k):
    g = b.ground.copy()
    a = _lay(b, m, into, field, **k)
    if field is not None:
        b.ground = np.where(b.fill(field) > .5, b.ground, g)
    return a


def _fine(b, l, a=.9):
    b.put('cut', l.astype(np.float32) / 255 * a)


def claws(b, c=(0, 0), r=1.6, n=4, into='cut', seed=4):
    """The scratches through its title: a paw's worth, ragged, each one dug in and lifted out."""
    m, rng = _new(b), np.random.default_rng(seed)
    for i in range(n):
        u = (i - (n - 1) / 2) / n * 2
        P = S((c[0] + r * (u * .95 + .42), c[1] + r * (.92 - abs(u) * .22)), (c[0] + r * (u * .85 + .10), c[1] + r * .20), (c[0] + r * (u * .75 - .34), c[1] - r * (.86 - abs(u) * .30)))
        P = P + rng.normal(0, .010 * r, P.shape)
        t = np.linspace(0, 1, len(P))
        _line(b, m, P, r * .125 * np.sin(np.pi * np.clip(t * .94 + .03, 0, 1)) ** .6 * rng.uniform(.75, 1.15, len(P)))
        for k in rng.integers(4, len(P) - 4, 3):                                              # splinters off its sides
            d = P[k] - P[k - 1]
            nn = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-6) * rng.choice([-1, 1])
            _line(b, m, [P[k], P[k] + nn * r * .10 + d / max(np.hypot(*d), 1e-6) * r * .12], [r * .03, r * .006])
    b.put(into, m.astype(np.float32) / 255)


def ribs(b, xr=(-1.6, 1.6), zr=(-1.6, 1.6), n=9, lean=.18, into='raised'):
    """The P38's grip: rolled ribs that lean with the hand, a screw's washer in the middle of them."""
    m, h = _new(b), (zr[1] - zr[0]) / n
    for i in range(n):
        z = zr[0] + (i + .5) * h
        _line(b, m, S((xr[0] + .06, z - lean), (0, z + .03), (xr[1] - .06, z + lean)), h * .62)
    c = ((xr[0] + xr[1]) / 2, (zr[0] + zr[1]) / 2)
    _dot(b, m, c, h * 1.25, 0), _dot(b, m, c, h * 1.0)
    l = _new(b)
    _line(b, l, [(c[0] - h * .7, c[1] - h * .35), (c[0] + h * .7, c[1] + h * .35)], h * .20)
    lay(b, m, into, box(xr, zr), mat=False)
    _fine(b, l)


def stones(b, xr=(-1.7, 1.7), zr=(-1.7, 1.7), size=.95, seed=8, into='raised'):
    """The manual's border: hewn blocks of every size locked together, black between them, a pale top edge."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    z = zr[0]
    while z < zr[1] - .05:
        h = min(size * rng.choice([.55, .75, 1.0]), zr[1] - z)
        h = zr[1] - z if zr[1] - z - h < .25 else h
        x = xr[0]
        while x < xr[1] - .05:
            w = size * rng.uniform(.6, 1.35)
            w = xr[1] - x if xr[1] - x - w < .35 else min(w, xr[1] - x)
            j = lambda: rng.uniform(-.05, .05) * size
            e = .045 * size
            split = rng.random() < .25 and h > .5
            for z0, z1 in ([(z, z + h * .5), (z + h * .5, z + h)] if split else [(z, z + h)]):
                _poly(b, m, [(x + e, z0 + e + j() * .3), (x + w * .5, z0 + e), (x + w - e, z0 + e + j() * .3), (x + w - e, z1 - e), (x + w * .45, z1 - e + j() * .2), (x + e, z1 - e)])
                if rng.random() < .45:
                    p = np.array((x + w * rng.uniform(.25, .7), z1 - e))
                    _line(b, l, [p, p + (j() * 2, -h * .18), p + (j() * 3, -h * .36)], [.030, .018, .008])
            x += w
        z += h
    lay(b, m, into, box(xr, zr), mat=False)
    _fine(b, l, .8)


def band(b, xr=(-1.75, 1.75), z=0.0, tall=.62, n=10):
    """Under every warhead: a row of vents, red, black, orange, red, between two rolled beads."""
    m, l = _new(b), _new(b)
    s = (xr[1] - xr[0]) / n
    for i in range(n):
        _poly(b, m, box((xr[0] + (i + .20) * s, xr[0] + (i + .80) * s), (z - tall * .32, z + tall * .32)))
    b.put('inlay', m.astype(np.float32) / 255)
    r = _new(b)
    for q in (-1, 1):
        _line(b, r, [(xr[0], z + q * tall * .55), (xr[1], z + q * tall * .55)], tall * .15)
    b.put('raised', r.astype(np.float32) / 255)


def stamp(b, c=(0, 0), r=1.45, top='CASE CLOSED', low='AGENT W.J.B.', into='inlay', seed=2):
    """The round stamp on the reports: two rings, words round it, a key across the middle, half the ink missing."""
    m = _new(b)
    _dot(b, m, c, r, line=r * .055), _dot(b, m, c, r * .92, line=r * .022), _dot(b, m, c, r * .58, line=r * .03)
    a = m.astype(np.float32) / 255
    keep = getattr(b, into).copy()
    setattr(b, into, np.zeros_like(keep))
    for text, mid, way in ((top, 90, -1), (low, 270, 1)):
        step = min(14.5, 150 / max(len(text), 1))
        for i, ch in enumerate(text):
            t = mid + way * (i - (len(text) - 1) / 2) * step
            q = math.radians(t)
            if ch != ' ':
                b.words(ch, (c[0] + r * .745 * math.cos(q), c[1] + r * .745 * math.sin(q)), r * .20, into, t - 90 if way < 0 else t + 90, kind='plain')
    a = np.maximum(a, getattr(b, into))
    k = _new(b)                                                                                # the key
    _dot(b, k, (c[0] - r * .30, c[1]), r * .15, line=r * .065)
    _line(b, k, [(c[0] - r * .16, c[1]), (c[0] + r * .40, c[1])], r * .075)
    for x, d in ((.24, .17), (.36, .22)):
        _line(b, k, [(c[0] + r * x, c[1]), (c[0] + r * x, c[1] - r * d)], r * .07)
    a = np.maximum(a, k.astype(np.float32) / 255)
    n = nd.gaussian_filter(np.random.default_rng(seed).random(a.shape).astype(np.float32), b.k * .035)
    n = (n - n.min()) / np.ptp(n)
    setattr(b, into, np.maximum(keep, a * np.clip((n - .24) * 9, .15, 1)))


def tally(b, at=(0, 0), n=17, tall=.9, into='cut', seed=5):
    """Heads, counted: fours and a stroke through, cut with a knife point and not very straight."""
    rng, m = np.random.default_rng(seed), _new(b)
    five, w = math.ceil(n / 5), tall * .19
    per = min(five, 4)
    for i in range(n):
        g, k = divmod(i, 5)
        x = at[0] + (g % per - (per - 1) / 2) * w * 5.0
        z = at[1] + ((five - 1) // per / 2 - g // per) * tall * 1.35
        j = lambda s=.03: rng.uniform(-s, s) * tall
        if k < 4:
            _line(b, m, [(x + (k - 1.5) * w + j(), z + tall / 2 + j(.06)), (x + (k - 1.5) * w + j(.05), z), (x + (k - 1.5) * w + j(.06), z - tall / 2 + j(.06))], [tall * .10, tall * .075, tall * .02])
        else:
            _line(b, m, [(x - w * 2.2, z - tall * .30 + j()), (x + w * 2.2, z + tall * .32 + j())], [tall * .02, tall * .10])
    b.put(into, m.astype(np.float32) / 255)


def splash(b, c=(0, 0), r=1.5, seed=3, into='inlay', drip=True):
    """Its blood: one heavy hit, fingers thrown out of it, drops past those, and it runs."""
    rng, m = np.random.default_rng(seed), _new(b)
    T = np.linspace(0, 2 * math.pi, 26, endpoint=False)
    R = rng.uniform(.34, .55, 26) * r
    _poly(b, m, C(*[(c[0] + q * math.cos(t), c[1] + q * math.sin(t)) for t, q in zip(T, R)]))
    for _ in range(15):
        t, d = rng.uniform(0, 2 * math.pi), rng.uniform(.65, 1.05) * r
        u = np.array((math.cos(t), math.sin(t)))
        _line(b, m, [np.array(c) + u * r * .3, np.array(c) + u * d * .7, np.array(c) + u * d], [r * .14, r * .030, r * .055])
        _dot(b, m, np.array(c) + u * (d + r * rng.uniform(.06, .22)), r * rng.uniform(.02, .055))
    if drip:
        for x in rng.uniform(-.38, .38, 5) * r:
            L = rng.uniform(.5, 1.0) * r
            _line(b, m, [(c[0] + x, c[1] - r * .25), (c[0] + x + rng.uniform(-.02, .02), c[1] - r * .25 - L * .6), (c[0] + x, c[1] - r * .25 - L)], [r * .09, r * .035, r * .065])
    b.put(into, m.astype(np.float32) / 255)


def arcs(b, p=(-1.6, 0), q=(1.6, 0), n=3, wild=.34, seed=6, into='inlay'):
    """What leaps off a Tesla cell: trunks that split, never the same way twice."""
    rng, m = np.random.default_rng(seed), _new(b)

    def bolt(a, z, w, depth):
        P = [np.asarray(a, float), np.asarray(z, float)]
        s = np.linalg.norm(P[1] - P[0]) * wild
        for _ in range(5):
            P = [x for u, v in zip(P[:-1], P[1:]) for x in (u, (u + v) / 2 + rng.normal(0, s * .5, 2))] + [P[-1]]
            s *= .52
        _line(b, m, P, np.linspace(w, w * .45, len(P)))
        if depth:
            for k in rng.integers(5, len(P) - 3, 3):
                d = P[k + 1] - P[k]
                t = rng.uniform(-1.1, 1.1)
                v = np.array((d[0] * math.cos(t) - d[1] * math.sin(t), d[0] * math.sin(t) + d[1] * math.cos(t)))
                bolt(P[k], P[k] + v / max(np.linalg.norm(v), 1e-6) * rng.uniform(.4, .9), w * .5, depth - 1)
    for i in range(n):
        y = (i - (n - 1) / 2) * .62
        bolt((p[0], p[1] + y * .55), (q[0], q[1] + y), .060, 1)
    b.put(into, m.astype(np.float32) / 255)


def ember_cracks(b, xr=(-1.7, 1.7), zr=(-1.7, 1.7), n=26, seed=9, into='inlay'):
    """The floor of a boss's room: plates of black crust, light between them."""
    rng = np.random.default_rng(seed)
    P = np.c_[rng.uniform(*xr, n), rng.uniform(*zr, n)]
    y, x = np.mgrid[0:b.h, 0:b.w].astype(np.float32) / b.k + np.array([b.z0, b.x0], np.float32)[:, None, None]
    j = cv2.resize(rng.normal(0, 1, (2, max(4, b.h // 24), max(4, b.w // 24))).astype(np.float32).transpose(1, 2, 0), (b.w, b.h), interpolation=cv2.INTER_CUBIC) * .055
    D = np.sort(np.stack([np.hypot(x + j[..., 0] - p[0], y + j[..., 1] - p[1]) for p in P]), 0)
    g = D[1] - D[0]
    b.put(into, (np.clip((.085 - g) * b.k * .5, 0, 1) * (b.fill(box(xr, zr)))).astype(np.float32))


def scream(b, c=(0, 0), r=1.55, into='raised'):
    """The hell guard's face off the counter: no hair, a brow like a shelf, and a mouth open as far as it goes."""
    u = lambda x, y: (c[0] + x * r, c[1] + y * r)
    m, l = _new(b), _new(b)
    _poly(b, m, C(u(0, 1.0), u(-.50, .88), u(-.70, .46), u(-.80, .30), u(-.74, .02), u(-.58, -.06), u(-.52, -.62), u(-.30, -.98), u(.30, -.98), u(.52, -.62), u(.58, -.06), u(.74, .02), u(.80, .30), u(.70, .46), u(.50, .88)))
    for s in (1, -1):
        _poly(b, m, C(u(.12 * s, .16), u(.34 * s, .32), u(.56 * s, .28), u(.50 * s, .06), u(.26 * s, .02)), 0)
        _dot(b, m, u(.35 * s, .15), r * .075)
        _line(b, l, S(u(.08 * s, .34), u(.34 * s, .50), u(.62 * s, .42)), r * .05)
        _line(b, l, S(u(.22 * s, -.04), u(.46 * s, -.20), u(.44 * s, -.62)), r * .04)
        _line(b, l, S(u(.18 * s, .66), u(.30 * s, .74), u(.44 * s, .66)), r * .028)
    _poly(b, m, [u(0, .12), u(-.12, -.08), u(-.04, -.05), u(.04, -.05), u(.12, -.08)], 0)
    _poly(b, m, C(u(0, -.14), u(-.34, -.20), u(-.36, -.56), u(-.22, -.84), u(.22, -.84), u(.36, -.56), u(.34, -.20)), 0)
    for i in range(-2, 3):
        _poly(b, m, [u(i * .115 - .046, -.19), u(i * .115 + .046, -.19), u(i * .115 + .036, -.33), u(i * .115 - .036, -.33)])
        _poly(b, m, [u(i * .098 - .040, -.80), u(i * .098 + .040, -.80), u(i * .098 + .032, -.69), u(i * .098 - .032, -.69)])
    lay(b, m, into, None)
    _fine(b, l)


def halt(b, text='HALT!', small='STAND STILL', at=(0, .12), cap=.66):
    stencil(b, text, at, cap), stencil(b, small, (at[0], at[1] - cap * .95), cap * .30)
    m = _new(b)
    for z in (at[1] + cap * .82, at[1] - cap * 1.30):
        _line(b, m, [(-1.6, z), (1.6, z)], cap * .075)
    b.put('inlay', m.astype(np.float32) / 255)


def holes(b, P=((-.9, .7), (.5, .95), (.0, -.2), (1.0, -.7), (-.8, -1.0)), r=.20, seed=7):
    """Shot at, and it held: a dent with a rim pushed up, cracks out of it."""
    rng, m, u = np.random.default_rng(seed), _new(b), _new(b)
    for p in P:
        q = r * rng.uniform(.75, 1.25)
        _dot(b, u, p, q * 1.5), _dot(b, u, p, q, 0)
        _dot(b, m, p, q * .92)
        for t in rng.uniform(0, 2 * math.pi, 6):
            d = np.array((math.cos(t), math.sin(t)))
            _line(b, m, [np.array(p) + d * q * 1.35, np.array(p) + d * q * 2.0 + rng.normal(0, q * .15, 2), np.array(p) + d * q * rng.uniform(2.2, 3.2)], [q * .16, q * .09, q * .02])
    b.put('raised', u.astype(np.float32) / 255 * .6), b.put('cut', m.astype(np.float32) / 255)


def verboten(b, xr=(-1.15, 1.15), zr=(-1.55, 1.55)):
    """The notice on every door: one loud word and nine lines nobody read, a rounded border, four nails."""
    m, w, h = _new(b), xr[1] - xr[0], zr[1] - zr[0]
    o = lambda e: C((xr[0] + e, zr[0] + .22), (xr[0] + e + .04, zr[0] + e + .04), (xr[0] + .22, zr[0] + e), (0, zr[0] + e), (xr[1] - .22, zr[0] + e), (xr[1] - e - .04, zr[0] + e + .04), (xr[1] - e, zr[0] + .22), (xr[1] - e, 0),
                    (xr[1] - e, zr[1] - .22), (xr[1] - e - .04, zr[1] - e - .04), (xr[1] - .22, zr[1] - e), (0, zr[1] - e), (xr[0] + .22, zr[1] - e), (xr[0] + e + .04, zr[1] - e - .04), (xr[0] + e, zr[1] - .22), (xr[0] + e, 0))
    _poly(b, m, o(0)), _poly(b, m, o(.075), 0)
    rng = np.random.default_rng(1)
    for i in range(9):
        z, x = zr[1] - 1.02 - i * .205, xr[0] + .24
        while x < xr[1] - .30:
            q = min(rng.uniform(.10, .42), xr[1] - .24 - x)
            _line(b, m, [(x, z), (x + q, z)], .062)
            x += q + .10
            if i == 8 and x > 0:
                break
    b.put('inlay', m.astype(np.float32) / 255)
    b.words('VERBOTEN!', (0, zr[1] - .52), .185, 'inlay', 0, kind='plain')
    l = _new(b)
    for x in (xr[0] + .17, xr[1] - .17):
        for z in (zr[0] + .17, zr[1] - .17):
            _dot(b, l, (x, z), .05)
    _fine(b, l)


_f = dict(proud='own')
_p = lambda c: dict(paint=True, gold=c)
BLOOD, BONE, BLUEWHITE = (.300, .008, .005), (.620, .580, .460), (.35, .85, .95)
SHEET = dict(claws=(lambda b: claws(b, into='inlay'), 'war_black', 0, _p((.46, .45, .43))), ribs=(lambda b: ribs(b), 'oxblood_bakelite', 0, _f), stones=(lambda b: stones(b), 'grey_blocks', 0, _f), band=(lambda b: (band(b, z=.75), band(b, z=-.75)), 'warhead_grey', 0, _p((.75, .11, .02))),
             stamp=(lambda b: stamp(b), 'file_card', 0, _p((.020, .045, .160))), tally=(lambda b: tally(b, n=12, tall=1.35, into='inlay'), 'hell_hide', 0, _p((.022, .012, .008))), splash=(lambda b: splash(b, (0, .35), 1.2), 'knight_turquoise', 0, _p(BLOOD)), arcs=(lambda b: arcs(b), 'war_black', 0, _p(BLUEWHITE)),
             cracks=(lambda b: ember_cracks(b), 'war_black', 0, _p((.95, .20, .02))), scream=(lambda b: scream(b), 'lid_leather', 0, _f), halt=(lambda b: halt(b), 'ammo_olive', 0, _p(BONE)), holes=(lambda b: holes(b), 'warhead_grey', 0, _f), verboten=(lambda b: verboten(b), 'hull_red', 0, _p((.78, .70, .50))))
