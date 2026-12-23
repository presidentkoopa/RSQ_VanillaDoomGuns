"""What pirates cut into their planks, paint on their bottles and burn into their decks. Drawn new; docs/mods/pirate/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np
from scipy import ndimage as nd

from ...kit.carving import _dot, _line, _new, _poly, box, stencil
from ...kit.carving import lay as _lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r, turn=0.0):
    c = np.asarray(c, float)
    a, b = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda x, y: c + r * np.array([x * a - y * b, x * b + y * a])


def lay(b, m, into='raised', field=None, **k):
    """kit/carving's, but what is outside the field is left alone (it comes out half sunk there)."""
    g = b.ground.copy()
    a = _lay(b, m, into, field, **k)
    if field is not None:
        b.ground = np.where(b.fill(field) > .5, b.ground, g)
    return a


def _fine(b, l, a):
    b.put('cut', l.astype(np.float32) / 255 * a)


def _bone(b, m, p, q, w):
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = (q - p) / np.linalg.norm(q - p)
    n = np.array([-d[1], d[0]])
    _line(b, m, [p, (p + q) / 2, q], np.array([w * 1.1, w * .72, w * 1.1]))
    for e, s in ((p, -1), (q, 1)):
        for y in (1, -1):
            _dot(b, m, e + d * s * w * .25 + n * y * w * .52, w * .62)


def jolly(b, c, r, into='raised'):
    """The flag's own: a grinning skull in a knotted kerchief, a patch on one eye, its bones crossed UNDER it, as on the grog bottles."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        _bone(b, m, u(-.66 * s, -.98), u(.66 * s, -.42), r * .17)
    gap = _new(b)
    _poly(b, gap, C(u(0, .98), u(-.66, .72), u(-.76, .15), u(-.50, -.28), u(-.40, -.62), u(0, -.72), u(.40, -.62), u(.50, -.28), u(.76, .15), u(.66, .72)))
    m = np.minimum(m, 255 - gap)
    _poly(b, m, C(u(-.60, .34), u(-.66, .10), u(-.52, -.16), u(-.34, -.26), u(-.33, -.56), u(0, -.64), u(.33, -.56), u(.34, -.26), u(.52, -.16), u(.66, .10), u(.60, .34)))
    _poly(b, m, [*S(u(-.66, .38), u(0, .30), u(.66, .38)), *S(u(.66, .44), u(.52, .80), u(0, .96), u(-.52, .80), u(-.66, .44))])             # kerchief
    _poly(b, m, C(u(.62, .40), u(.76, .50), u(.98, .52), u(.90, .36), u(1.02, .16), u(.82, .10), u(.72, .28)))                              # its knot and tails
    _line(b, l, S(u(-.68, .47), u(0, .40), u(.68, .47)), r * .035)
    _line(b, l, S(u(.64, .42), u(.78, .40), u(.90, .44)), r * .03), _line(b, l, S(u(.66, .38), u(.80, .28), u(.88, .20)), r * .03)
    for x, y in ((-.36, .60), (.02, .56), (.38, .60), (-.18, .78), (.20, .78)):
        _dot(b, l, u(x, y), r * .055)
    _poly(b, m, C(u(-.12, .10), u(-.30, .22), u(-.50, .12), u(-.46, -.10), u(-.22, -.12)), 0)                                                # one eye
    _line(b, l, S(u(-.64, .06), u(-.10, .24), u(.10, .26), u(.62, -.02)), r * .04)                                                          # the strap, and the patch on the other
    p = _new(b)
    _poly(b, p, C(u(.10, .20), u(.52, .18), u(.52, -.02), u(.32, -.18), u(.12, -.04)))
    e = _new(b)
    _poly(b, e, C(u(.14, .16), u(.48, .15), u(.47, -.01), u(.32, -.13), u(.16, -.03)))
    l = np.maximum(l, np.minimum(p, 255 - e))
    _poly(b, m, [u(0, .02), u(-.11, -.20), u(-.02, -.16), u(.02, -.16), u(.11, -.20)], 0)
    for i in range(-3, 4):
        _line(b, l, [u(i * .095, -.31), u(i * .088, -.55)], r * .035)
    _line(b, l, S(u(-.34, -.40), u(0, -.45), u(.34, -.40)), r * .04)
    _poly(b, m, C(u(.12, -.32), u(.20, -.32), u(.19, -.41), u(.12, -.42)), 0)                                                                # and a tooth gone
    _fine(b, l, lay(b, m, into))


def galleon(b, c, r, into='raised'):
    """A ship under full sail."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, [*S(u(-.86, -.18), u(-.60, -.32), u(.10, -.36), u(.62, -.28), u(.92, -.10)), *S(u(.80, -.40), u(.62, -.66), u(0, -.72), u(-.58, -.66), u(-.78, -.40))])
    _poly(b, m, [u(-.86, -.18), u(-.90, .06), u(-.62, .02), u(-.56, -.30)])                                                                 # her stern castle
    _line(b, m, [u(.80, -.16), u(1.12, .08)], r * .06, r * .03)
    for x, h, w in ((-.50, .52, .24), (.02, .82, .32), (.50, .60, .26)):
        _line(b, m, [u(x, -.3), u(x, h + .12)], r * .045)
        for k, (z, t) in enumerate(((-.12, .34), (.26, .30), (.56, .22)) if h > .55 else ((-.12, .30), (.20, .24))):
            q = w * (1 - .20 * k)
            _poly(b, m, [*S(u(x - q, z), u(x - q * .7, z + t * .5), u(x - q * .8, z + t)), *S(u(x + q * .8, z + t), u(x + q * 1.25, z + t * .5), u(x + q, z))])
            _line(b, l, S(u(x + q * .30, z + .03), u(x + q * .58, z + t * .5), u(x + q * .30, z + t - .03)), r * .022)
            _line(b, l, [u(x - q, z - .012), u(x + q, z - .012)], r * .028)
        _poly(b, m, [u(x, h + .12), u(x - .24, h + .09), u(x - .16, h + .04), u(x - .24, h - .02), u(x, h)])                                  # flags go the other way: she is running before the wind
    for k in range(6):
        _dot(b, l, u(-.44 + k * .20, -.47), r * .038)
    _line(b, l, S(u(-.72, -.36), u(0, -.42), u(.78, -.32)), r * .022), _line(b, l, S(u(-.70, -.56), u(0, -.60), u(.68, -.52)), r * .022)
    for k in range(3):
        _dot(b, l, u(-.80 + k * .09, -.08), r * .028)
    _fine(b, l, lay(b, m, into))


def coin(b, c, r, into='raised'):
    """A doubloon: the ship, a ring of beads, a word of advice, edges that were never round."""
    m, rng = _new(b), np.random.default_rng(4)
    t = np.linspace(0, 2 * math.pi, 26, endpoint=False)
    R = r * (1 + rng.uniform(-.045, .02, 26))
    out = spline(np.c_[c[0] + R * np.cos(t), c[1] + R * np.sin(t)], 6, closed=True)
    d = b.inside(out)
    b.put('raised', ((d > 0) & (d < r * .07)).astype(np.float32))
    b.put('ground', (d >= r * .07).astype(np.float32) * .55)
    for k in range(44):
        a = 2 * math.pi * k / 44
        _dot(b, m, (c[0] + r * .86 * math.cos(a), c[1] + r * .86 * math.sin(a)), r * .030)
    b.put('raised', m.astype(np.float32) / 255)
    for word, a0, s in (('SEE NAPLES', 90, -1), ('AND DRINK', -90, 1)):
        n = len(word)
        for k, ch in enumerate(word):
            a = math.radians(a0 + s * (k - (n - 1) / 2) * 13)
            if ch != ' ':
                b.words(ch, (c[0] + r * .70 * math.cos(a), c[1] + r * .70 * math.sin(a)), r * .13, 'raised', math.degrees(a) + (-90 if s < 0 else 90))
    galleon(b, (c[0], c[1] - r * .02), r * .50, into)


def chart(b, xr, zr, seed=6):
    """A burnt-edged treasure map: an island, palms, a skull-shaped rock, soundings, a dotted road to an X."""
    rng, l, c = np.random.default_rng(seed), _new(b), np.array([(xr[0] + xr[1]) / 2, (zr[0] + zr[1]) / 2])
    w, h = (xr[1] - xr[0]) / 2, (zr[1] - zr[0]) / 2
    n = 40
    e = np.array([((x if x is not None else 0), (y if y is not None else 0)) for x, y in [(-1 + 2 * k / n, -1) for k in range(n)] + [(1, -1 + 2 * k / n) for k in range(n)] + [(1 - 2 * k / n, 1) for k in range(n)] + [(-1, 1 - 2 * k / n) for k in range(n)]])
    e = c + e * (w, h) * (1 - np.abs(rng.normal(0, .025, len(e)))[:, None])
    sheet = b.fill(spline(e, 3, closed=True))
    d = cv2.distanceTransform((sheet > .5).astype(np.uint8), cv2.DIST_L2, 5) / b.k
    b.put('cut', ((d > 0) & (d < .045)).astype(np.float32))
    t = np.linspace(0, 2 * math.pi, 22, endpoint=False)
    R = np.array([.60, .66, .58, .70, .62, .50, .55, .66, .52, .60, .72, .64, .40, .55, .68, .60, .52, .63, .70, .56, .48, .62])
    isle = spline(np.c_[c[0] - w * .08 + w * .95 * R * np.cos(t), c[1] + h * .80 * R * np.sin(t)], 6, closed=True)
    out = cv2.distanceTransform((b.fill(isle) < .5).astype(np.uint8), cv2.DIST_L2, 5) / b.k
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    for k, s in enumerate((.0, .09, .20, .33)):                                                   # the shore, and the sea round it in lines that fade
        ring = np.clip(1 - np.abs(out - s - .02) * b.k / (2.6 if k == 0 else 1.5), 0, 1)
        b.put('cut', ring * (1 if k == 0 else (.75 - .15 * k)) * np.where(np.sin(x * 9 + y * 5 + k) > (-1 if k == 0 else -.35), 1, 0) * (d > .08))
    u = lambda q, z: c + (w * q, h * z)
    for q, z, s in ((-.42, .20, .30), (-.26, .30, .34), (.20, -.34, .28)):                        # palms
        p = u(q, z)
        _line(b, l, S(p, p + (s * .10, s * .5), p + (s * .02, s)), s * .11, s * .05)
        for a in (20, 65, 115, 160, -10, 190):
            v = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * s * .55
            _line(b, l, S(p + (s * .02, s), p + (s * .02, s) + v * .6 + (0, s * .10), p + (s * .02, s) + v - (0, s * .14)), s * .09, s * .02)
    for q, z in ((-.02, .34), (.10, .28), (.22, .36)):                                            # hills
        _line(b, l, S(u(q, z) - (.16, .02), u(q, z) + (0, .20), u(q, z) + (.17, -.02)), .035)
        for k in range(3):
            _line(b, l, [u(q, z) + (.03 + k * .04, .13 - k * .045), u(q, z) + (.06 + k * .035, .02 - k * .02)], .018)
    P = S(u(-.62, -.62), u(-.44, -.28), u(-.14, -.26), u(.02, .02), u(.28, .06), u(.36, -.10))
    for k in range(2, len(P) - 4, 4):
        _line(b, l, [P[k], P[k + 2]], .045)
    b.put('cut', l.astype(np.float32) / 255)
    x_ = _new(b)
    for s in (1, -1):
        _line(b, x_, S(u(.36, -.10) + (-.16, -.16 * s), u(.36, -.10) + (.01, .01 * s), u(.36, -.10) + (.17, .15 * s)), .09, .05)
    b.put('inlay', x_.astype(np.float32) / 255)
    rose(b, u(.66, .62), min(w, h) * .26, 'cut', text=False)


def rose(b, c, r, into='raised', text=True):
    """A compass rose off a chart: eight points split down their middles, a lily for north."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for k in (1, 3, 5, 7, 0, 2, 4, 6):
        a, L, w = math.pi * k / 4, (.92 if k % 2 == 0 else .60), (.15 if k % 2 == 0 else .11)
        f = lambda q, s: u(q * math.sin(a) + s * math.cos(a), q * math.cos(a) - s * math.sin(a))
        _poly(b, m, [f(.0, 0), f(w * 1.3, -w), f(L, 0), f(w * 1.3, w)])
        _line(b, l, [f(.10, 0), f(L, 0)], r * .022)
        for q in np.linspace(w * 1.6, L * .88, 7):                                              # one half of each is hatched
            _line(b, l, [f(q, .0), f(q - .02, w * (L - q) / (L - w * 1.3))], r * .018)
    for R, w in ((.44, .035), (.72, .022), (.78, .022)):
        q = _new(b)
        _dot(b, q, c, r * R, line=r * w)
        m = np.maximum(m, q)
    for k in range(32):
        a = 2 * math.pi * k / 32
        _line(b, m, [u(.72 * math.sin(a), .72 * math.cos(a)), u(.78 * math.sin(a), .78 * math.cos(a))], r * .022)
    if text:
        _poly(b, m, C(u(0, .92), u(-.07, 1.02), u(0, 1.24), u(.07, 1.02)))
        for s in (1, -1):
            _line(b, m, S(u(s * .03, .94), u(s * .15, 1.0), u(s * .19, 1.12), u(s * .12, 1.10)), r * .06, r * .03)
        _line(b, m, [u(-.12, .95), u(.12, .95)], r * .05)
    a = lay(b, m, into)
    if into == 'raised':
        _fine(b, l, a)
        for ch, x, y in (('E', 1.06, 0), ('S', 0, -1.08), ('W', -1.08, 0)) if text else ():
            b.words(ch, u(x, y), r * .16, into)


def cable(b, xr, z, tall, into='raised'):
    """A rope along an edge: strands that lie over each other, hairs cut in each."""
    m, l, s = _new(b), _new(b), tall * .62
    for k in range(int((xr[1] - xr[0]) / s) + 3):
        x = xr[0] + (k - 1) * s
        P = S((x, z + tall * .06), (x + s * .35, z + tall * .22), (x + s * .75, z + tall * .78), (x + s * 1.10, z + tall * .94))
        _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [.10, .50, .10]) * tall)
        for d in (-.10, .04, .16):
            _line(b, l, P[4:-4] + (d * tall, -d * tall * .4), tall * .022)
    gap = _new(b)
    for k in range(int((xr[1] - xr[0]) / s) + 3):
        x = xr[0] + (k - .5) * s
        _line(b, gap, S((x, z), (x + s * .35, z + tall * .20), (x + s * .75, z + tall * .80), (x + s * 1.10, z + tall)), tall * .055)
    f = b.fill(box(xr, (z, z + tall)))
    a = np.clip(m.astype(np.float32) / 255 - gap.astype(np.float32) / 255, 0, 1) * f
    if into == 'raised':
        b.ground = np.maximum(b.ground, f) * (1 - a)
    b.put(into, a)
    _fine(b, l, a * .8)


def arm(b, P, w, into='raised', suckers=True):
    """One arm of the thing under the ship: thick at its first point, curling to nothing at its last, suckers down its inside."""
    m, l, P = _new(b), _new(b), spline(P, 14)
    n = len(P)
    t = np.linspace(0, 1, n)
    W = w * (1 - .90 * t ** .85)
    _line(b, m, P, W)
    T = np.gradient(P, axis=0)
    N = np.c_[-T[:, 1], T[:, 0]] / np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = w * .3
    while suckers and s < L[-1] * .97:
        k = int(np.searchsorted(L, s))
        q = P[k] + N[k] * W[k] * .20
        _dot(b, l, q, W[k] * .21, line=max(W[k] * .07, .012)), _dot(b, l, q, W[k] * .07)
        s += max(W[k] * .56, .05)
    _line(b, l, P[2:] - N[2:] * W[2:, None] * .16, W[2:] * .06)
    for k in range(6, n - 10, 5):                                                                    # wrinkles over its back
        _line(b, l, S(P[k] - N[k] * W[k] * .20, P[k] - N[k] * W[k] * .34 + T[k] * 1.2, P[k] - N[k] * W[k] * .47), W[k] * .045)
    a = lay(b, m, into)
    _fine(b, l, a)


def kraken(b, c, r):
    """Its arms coming up from below, round nothing yet."""
    u = _in(c, r)
    arm(b, [u(-.30, -1.05), u(-.62, -.40), u(-.86, .30), u(-.50, .84), u(-.10, .58), u(-.22, .24), u(-.46, .34), u(-.42, .52)], r * .42)
    arm(b, [u(.42, -1.05), u(.60, -.52), u(.40, .02), u(.62, .56), u(.98, .52), u(.92, .16), u(.70, .20), u(.76, .38)], r * .38)
    arm(b, [u(.06, -1.05), u(-.02, -.62), u(-.22, -.30), u(-.10, -.04), u(.12, -.10), u(.10, -.32), u(-.02, -.28)], r * .26)


def anchor(b, c, r, into='raised'):
    """An anchor fouled in its own cable."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _line(b, m, [u(0, .60), u(0, -.78)], r * .13, r * .18)
    _dot(b, m, u(0, .80), r * .15, line=r * .075)
    _line(b, m, [u(-.46, .50), u(.46, .50)], r * .11), _dot(b, m, u(-.48, .50), r * .095), _dot(b, m, u(.48, .50), r * .095)
    P = S(u(-.80, -.26), u(-.60, -.66), u(0, -.88), u(.60, -.66), u(.80, -.26))
    _line(b, m, P, r * np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [.10, .19, .10]))
    for s in (1, -1):
        _poly(b, m, [u(s * .90, -.02), u(s * .52, -.34), u(s * .70, -.36), u(s * .72, -.52), u(s * .98, -.38)])
        _line(b, l, [u(s * .84, -.12), u(s * .70, -.40)], r * .025)
    a0 = m.copy()
    R = S(u(.10, .84), u(.50, .78), u(.44, .20), u(-.20, .10), u(-.44, -.16), u(-.10, -.36), u(.34, -.30), u(.52, -.06), u(.30, .12))
    gap, rp = _new(b), _new(b)
    _line(b, gap, R, r * .17), _line(b, rp, R, r * .11)
    over = np.zeros(len(R), bool)
    over[18:52] = True
    m = np.minimum(m, 255 - gap)
    m = np.maximum(m, rp)
    front = _new(b)
    _line(b, front, R[52:70], r * .15)                                                                # and goes behind it once
    m = np.where(front > 0, np.maximum(np.minimum(m, 255 - 0), a0), m)
    T = np.gradient(R, axis=0)
    N = np.c_[-T[:, 1], T[:, 0]] / np.linalg.norm(T, axis=1)[:, None]
    for k in range(0, len(R) - 2, 2):
        if not 50 < k < 70:
            _line(b, l, [R[k] - N[k] * r * .05 - T[k] * .5, R[k] + N[k] * r * .05 + T[k] * .5], r * .022)
    _fine(b, l, lay(b, m.astype(np.uint8), into))


def crate(b, word='LEAD', xr=(-1.6, 1.6), zr=(-1.1, 1.1)):
    """The orange shot crate: three slats, balls showing between them, its word stencilled on the middle one."""
    m, l, h = _new(b), _new(b), (zr[1] - zr[0]) / 3
    for k in range(3):
        z = zr[0] + k * h
        _poly(b, m, box((xr[0], xr[1]), (z + h * .13, z + h * .87)))
        for x in (xr[0] + .12, xr[1] - .12):
            for y in (.30, .70):
                _dot(b, l, (x, z + h * y), .05)
        for q in (.24, .55, .72):
            for x0, x1 in (((xr[0] + .3, xr[1] - .3),) if k != 1 else ((xr[0] + .3, -.95), (.95, xr[1] - .3))):
                _line(b, l, S((x0, z + h * q), ((x0 + x1) / 2, z + h * (q + .07 * (k != 1))), (x1, z + h * (q - .04))), .018)
    lay(b, m, 'raised')
    g = b.fill(box((xr[0] + .08, xr[1] - .08), (zr[0] + h * .13, zr[1] - h * .13))) * (1 - b.raised)
    b.put('ground', g)
    for k in (1, 2):
        for x in np.arange(xr[0] + .25, xr[1] - .1, .21):
            _dot(b, l, (x, zr[0] + k * h), .035)
    b.put('cut', l.astype(np.float32) / 255 * np.clip(b.raised + g, 0, 1))
    stencil(b, word, ((xr[0] + xr[1]) / 2, (zr[0] + zr[1]) / 2 - .01), h * .58)


def label(b, c, r, words=('GROG', 'DO NOT INHALE')):
    """What is pasted on the green bottles: a paper shield, a skull over an X, and advice."""
    u, l = _in(c, r), _new(b)
    paper = [*S(u(-.66, .95), u(0, 1.05), u(.66, .95)), *S(u(.74, .60), u(.70, 0), u(.56, -.70)), *S(u(.50, -.88), u(.20, -.98), u(0, -1.06), u(-.20, -.98), u(-.50, -.88)), *S(u(-.56, -.70), u(-.70, 0), u(-.74, .60))]
    d = b.inside(paper)
    b.put('raised', (d > 0).astype(np.float32))
    b.put('cut', np.clip(1 - np.abs(d - r * .07) * b.k / 1.6, 0, 1) + .6 * np.clip(1 - np.abs(d - r * .11) * b.k / 1.0, 0, 1))
    m = _new(b)
    q = _in(u(0, .24), r * .42)
    _poly(b, m, C(q(0, .85), q(-.62, .62), q(-.72, .05), q(-.42, -.28), q(-.34, -.66), q(.34, -.66), q(.42, -.28), q(.72, .05), q(.62, .62)))
    for s in (1, -1):
        _poly(b, m, C(q(s * .14, .10), q(s * .34, .24), q(s * .54, .08), q(s * .34, -.14)), 0)
    _poly(b, m, [q(0, -.06), q(-.10, -.26), q(.10, -.26)], 0)
    for i in (-2, -1, 0, 1, 2):
        _line(b, m, [q(i * .13, -.40), q(i * .12, -.68)], r * .02, on=0)
    for s in (1, -1):
        _bone(b, m, u(-.26 * s, -.30), u(.26 * s, -.08), r * .075)
    b.put('inlay', m.astype(np.float32) / 255)
    b.words(words[0], u(0, .76), r * .20, 'inlay'), b.words(words[1], u(0, -.60), r * .050, 'inlay')
    for z in (-.44, -.74):
        _line(b, l, [u(-.40, z), u(.40, z)], r * .018)
    b.put('inlay', l.astype(np.float32) / 255)


def swell(b, xr, z, tall, into='raised'):
    """A sea running along an edge: one curling wave after another."""
    m, l = _new(b), _new(b)
    n = max(1, round((xr[1] - xr[0]) / (tall * 1.5)))
    s = (xr[1] - xr[0]) / n
    for k in range(-1, n + 1):
        u = lambda x, y: (xr[0] + (k + x) * s, z + y * tall)
        P = [*S(u(-.45, .0), u(-.10, .10), u(.18, .36), u(.36, .72), u(.62, .94), u(.88, .86), u(.98, .62), u(.86, .46), u(.72, .54), u(.80, .66)), *S(u(.82, .60), u(.76, .74), u(.62, .62), u(.60, .34), u(.78, .14), u(1.10, .04), u(1.1, 0))]
        _poly(b, m, P)
        for d in (.07, .14, .21):
            _line(b, l, S(u(-.10 + d, .06 - d * .15), u(.26 + d * .8, .34 - d * .2), u(.44 + d * .7, .70 - d * .4), u(.60 + d * .55, .84 - d * .35)), tall * .022)
        for x, y, r in ((.98, .90, .035), (1.06, .74, .028), (.90, 1.0, .025)):
            _dot(b, m, u(x, y), r * tall)
    lay(b, m, into, box(xr, (z, z + tall * 1.04)) if into == 'raised' else None, mat=False)
    _fine(b, l, b.raised if into == 'raised' else m.astype(np.float32) / 255)


def tally(b, xr, zr, n=33, seed=5, into='cut'):
    """Men who are not here any more: knife cuts by fives, and the last lot not done yet."""
    rng, m = np.random.default_rng(seed), _new(b)
    s = (zr[1] - zr[0]) / 3.0
    x, z = xr[0] + s * .15, zr[1] - s
    while n > 0:
        g = min(5, n)
        for k in range(min(g, 4)):
            j = lambda: rng.uniform(-.035, .035) * s
            P = S((x + k * s * .22 + j(), z + s * .08 + j()), (x + k * s * .22 + j(), z + s * .45), (x + k * s * .22 + j(), z + s * .86 + j()))
            _line(b, m, P, s * rng.uniform(.06, .09), s * .02)
        if g == 5:
            _line(b, m, S((x - s * .14, z + s * rng.uniform(.12, .25)), (x + s * .33, z + s * .48), (x + s * .80, z + s * rng.uniform(.70, .84))), s * .09, s * .02)
        n, x = n - g, x + s * 1.18
        if x + s * .7 > xr[1]:
            x, z = xr[0] + s * .15 + rng.uniform(0, .1) * s, z - s
    b.put(into, m.astype(np.float32) / 255)


def ports(b, xr, z, tall, n=None, into='raised'):
    """A row of gun ports with their guns run out, between two wales."""
    n = n or max(1, round((xr[1] - xr[0]) / (tall * 1.0)))
    s, m, l = (xr[1] - xr[0]) / n, _new(b), _new(b)
    f = box(xr, (z, z + tall))
    for y in (.02, .90):
        _poly(b, m, box(xr, (z + y * tall, z + (y + .08) * tall)))
    for k in range(n):
        c = (xr[0] + (k + .5) * s, z + tall * .47)
        q = tall * .27
        _poly(b, m, box((c[0] - q * 1.18, c[0] + q * 1.18), (c[1] - q * 1.10, c[1] + q * 1.10))), _poly(b, m, box((c[0] - q * .98, c[0] + q * .98), (c[1] - q * .92, c[1] + q * .92)), 0)
        _dot(b, m, c, q * .74), _dot(b, m, c, q * .44, 0)
        _dot(b, l, c, q * .60, line=q * .05)
        _poly(b, m, [(c[0] - q * 1.18, c[1] + q * 1.20), (c[0] + q * 1.18, c[1] + q * 1.20), (c[0] + q * 1.32, c[1] + q * 1.52), (c[0] - q * 1.32, c[1] + q * 1.52)])
        for x in (-.7, .7):
            _dot(b, l, (c[0] + x * q, c[1] + q * 1.36), q * .08)
        if k:
            for y in (.22, .47, .72):
                _dot(b, m, (xr[0] + k * s, z + y * tall), tall * .035)
    a = lay(b, m, into, f if into == 'raised' else None, mat=False)
    _fine(b, l, a)


def motto(b, lines=('NO PREY', 'NO PAY'), xr=(-1.7, 1.7), zr=(-1.1, 1.1)):
    """The ship's articles, on a board nailed up: letters stand out of it, a nail at each corner."""
    out = [*S((xr[0], zr[0] + .15), (xr[0] + .06, zr[0] + .02), ((xr[0] + xr[1]) / 2, zr[0] + .06), (xr[1] - .05, zr[0]), (xr[1], zr[0] + .12)), *S((xr[1] - .05, 0), (xr[1], zr[1] - .1)), *S((xr[1] - .08, zr[1]), (0, zr[1] - .05), (xr[0] + .08, zr[1] - .02)), *S((xr[0], zr[1] - .12), (xr[0] + .05, .1))]
    b.panel(out, .10, .02)
    h = (zr[1] - zr[0] - .5) / len(lines)
    a = b.raised.copy()
    for i, t in enumerate(lines):
        b.words(t, ((xr[0] + xr[1]) / 2, zr[1] - .25 - (i + .5) * h), min(h * .62, (xr[1] - xr[0] - .6) / (.98 * len(t))), 'raised')
    m = _new(b)
    for x in (xr[0] + .24, xr[1] - .24):
        for z in (zr[0] + .24, zr[1] - .24):
            _dot(b, m, (x, z), .085)
    b.put('raised', m.astype(np.float32) / 255)
    b.ground = b.ground * (1 - b.raised) * (1 - a)


def cutlasses(b, c, r, into='raised'):
    """Two of them crossed: broad curved blades, a bowl guard, a turned grip."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        f = lambda x, y: u(s * x, y)
        back = S(f(-.50, -.55), f(-.10, -.02), f(.22, .46), f(.42, 1.0))
        edge = S(f(.42, 1.0), f(.46, .52), f(.18, -.02), f(-.34, -.66))
        q, g = _new(b), _new(b)
        _poly(b, g, [*S(f(-.58, -.52), f(-.18, .02), f(.14, .50), f(.40, 1.12)), *S(f(.50, 1.06), f(.54, .52), f(.26, -.06), f(-.28, -.72))])
        m = np.minimum(m, 255 - g) if s < 0 else m
        l = np.minimum(l, 255 - g) if s < 0 else l
        _poly(b, q, [*back, *edge])
        _line(b, l, S(f(-.42, -.54), f(-.02, -.02), f(.29, .48), f(.40, .82)), r * .025)
        _line(b, q, [f(-.42, -.60), f(-.72, -.94)], r * .12), _dot(b, q, f(-.75, -.98), r * .09)
        _poly(b, q, C(f(-.60, -.48), f(-.28, -.74), f(-.38, -.92), f(-.58, -.96), f(-.72, -.92), f(-.70, -.84), f(-.52, -.80), f(-.46, -.68), f(-.62, -.56)))
        for k in range(5):
            _line(b, l, [f(-.52 - .04 * k, -.66 - .045 * k), f(-.44 - .04 * k, -.73 - .045 * k)], r * .02)
        m = np.maximum(m, q)
    _fine(b, l, lay(b, m, into))


# ---- decals: paint, not cutting
GROG, SOOT = (.055, .50, .035), (.010, .009, .008)


def splash(b, at, r, seed=3, into='inlay'):
    """Grog, spat: a fat middle, long throws, and it is still fizzing."""
    rng, m, at = np.random.default_rng(seed), _new(b), np.asarray(at, float)
    n = 18
    R = r * np.where(np.arange(n) % 2, rng.uniform(.34, .48, n), rng.uniform(.55, 1.0, n))
    P = [at + R[k] * np.array([math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)]) for k in range(n)]
    _poly(b, m, spline(P, 6, closed=True))
    for k in range(0, n, 2):
        _dot(b, m, P[k], r * rng.uniform(.05, .11))
    for _ in range(26):
        a, q = rng.uniform(0, 2 * math.pi), r * rng.uniform(.8, 1.35)
        _dot(b, m, at + q * np.array([math.cos(a), math.sin(a)]), r * rng.uniform(.015, .07))
    for _ in range(4):
        x, L = at[0] + r * rng.uniform(-.45, .45), r * rng.uniform(.6, 1.15)
        _line(b, m, [(x, at[1]), (x, at[1] - L)], r * .09, r * .05), _dot(b, m, (x, at[1] - L), r * .055)
    f = _new(b)
    for _ in range(34):                                                                          # its bubbles have burst: rings with nothing in them
        a, q = rng.uniform(0, 2 * math.pi), r * .62 * math.sqrt(rng.random())
        _dot(b, f, at + q * np.array([math.cos(a), math.sin(a)]), r * rng.uniform(.02, .055))
    b.put(into, np.clip(m.astype(np.float32) / 255 - f.astype(np.float32) / 255, 0, 1))


def powder(b, at, r, seed=9, into='inlay'):
    """Black powder burnt against a thing: soot, thickest where it began, streaked the way it went, peppered with what did not burn."""
    rng, at = np.random.default_rng(seed), np.asarray(at, float)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k + np.array([b.z0 - at[1], b.x0 - at[0]])[:, None, None]
    q, a = np.hypot(x, y) / r, np.arctan2(y, x)
    ray = np.interp(a, np.linspace(-math.pi, math.pi, 97), nd.gaussian_filter1d(np.r_[(v := rng.random(96)), v[0]], .8, mode='wrap'))
    n = cv2.resize(rng.random((max(4, b.h // 6), max(4, b.w // 6))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    m = np.clip((1.05 - q * (1.25 - .75 * ray)) * 1.9 + (n - .5) * .7, 0, 1) * np.clip((q - .10) * 6, .35, 1)
    p = _new(b)
    for _ in range(90):
        t, d = rng.uniform(0, 2 * math.pi), r * rng.uniform(.3, 1.5)
        _dot(b, p, at + d * np.array([math.cos(t), math.sin(t)]), r * rng.uniform(.006, .022))
    b.put(into, np.maximum(m, p.astype(np.float32) / 255).astype(np.float32))


_f = dict(proud='own')
W = (-1.75, 1.75)
_p = lambda c: dict(paint=True, gold=c)
# name: (how it is drawn, what on, blood on it (none: these are painted), how it is cut)
SHEET = dict(jolly=(lambda b: jolly(b, (-.08, .08), 1.62), 'gun_iron', 0, dict(proud=(.62, .56, .44))), coin=(lambda b: coin(b, (0, 0), 1.75), 'doubloon', 0, _f), chart=(lambda b: chart(b, W, (-1.6, 1.6)), 'sailcloth', 0, dict(paint=True, gold=(.42, .018, .008), ground=(.05, .025, .01))),
             rose=(lambda b: rose(b, (0, -.08), 1.40), 'ship_brass', 0, _f), galleon=(lambda b: galleon(b, (-.05, 0), 1.60), 'salt_oak', 0, _f), kraken=(lambda b: kraken(b, (0, 0), 1.70), 'salt_oak', 0, _f), anchor=(lambda b: anchor(b, (0, 0), 1.70), 'gun_iron', 0, dict(proud=(.44, .44, .42))),
             cutlasses=(lambda b: cutlasses(b, (0, -.02), 1.62), 'ship_brass', 0, _f), crate=(lambda b: crate(b), 'shot_crate', 0, dict(proud='own', paint=True, gold=(.045, .018, .008))), label=(lambda b: label(b, (0, 0), 1.65), 'grog_glass', 0, dict(paint=True, gold=(.030, .020, .012), proud=(.60, .48, .30), polish=1.0)),
             edges=(lambda b: (cable(b, W, 1.15, .55), swell(b, W, -.55, 1.15), cable(b, W, -1.70, .55)), 'ship_brass', 0, _f), ports=(lambda b: ports(b, W, -.95, 1.9), 'salt_oak', 0, _f), motto=(lambda b: motto(b), 'salt_oak', 0, _f), tally=(lambda b: tally(b, W, (-1.6, 1.6)), 'salt_oak', 0, {}),
             splash=(lambda b: splash(b, (0, .25), 1.35), 'sailcloth', 0, _p(GROG)), powder=(lambda b: powder(b, (0, 0), 1.45), 'ship_brass', 0, _p(SOOT)))
