"""What HacX prints, scores and lights its guns with. Drawn new; docs/mods/hacx/KIT.md says which gun each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay  # noqa: F401
from ...kit.solids import spline

F = lambda m: m.astype(np.float32) / 255
H6 = lambda c, r, t=0.0: [(c[0] + r * math.cos(math.pi * k / 3 + t), c[1] + r * math.sin(math.pi * k / 3 + t)) for k in range(6)]


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def _xy(b):
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    return x + b.x0, y + b.z0


def _noise(b, cm, seed, n=3):
    rng, out = np.random.default_rng(seed), 0
    for k in range(n):
        q = max(4, int((b.x1 - b.x0) / cm * 2 ** k))
        out = out + cv2.resize(rng.random((q, q)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) / 2 ** k
    return out / sum(1 / 2 ** k for k in range(n))


def cells(b, outline, r=.26, seed=3, into='inlay'):
    """Honeycomb print that breaks up at one end: solid cells, then outlines, then a few on their own."""
    rng, m = np.random.default_rng(seed), _new(b)
    d = b.inside(outline)
    s = r * math.sqrt(3)
    for j in range(int((b.z1 - b.z0) / (1.5 * r)) + 2):
        for i in range(int((b.x1 - b.x0) / s) + 2):
            c = (b.x0 + i * s + (j % 2) * s / 2, b.z0 + j * 1.5 * r)
            q = b.px(c)[0]
            if not (0 <= q[0] < b.w and 0 <= q[1] < b.h) or d[int(q[1]), int(q[0])] < r * .5:
                continue
            t = (c[0] - b.x0) / (b.x1 - b.x0) + rng.uniform(-.22, .22)
            if t < .50:
                _poly(b, m, H6(c, r * .88, math.pi / 6))
            elif t < .80:
                _poly(b, m, H6(c, r * .88, math.pi / 6)), _poly(b, m, H6(c, r * .66, math.pi / 6), 0)
            elif t < .92:
                _poly(b, m, H6(c, r * .34, math.pi / 6))
    b.put(into, F(m) * (d > 0))


def bars(b, xr, zr, text='0117 5520 3', into='inlay', seed=4):
    """A bar code, its number under it."""
    rng, m, x = np.random.default_rng(seed), _new(b), xr[0]
    u, H = (xr[1] - xr[0]) / 95, zr[1] - zr[0]
    k = 0
    while x < xr[1] - u:
        w, g = u * rng.choice((1, 1, 2, 3)), u * rng.choice((1, 1, 2, 3))
        w = min(w, xr[1] - x)
        z = zr[0] + (0 if k in (0, 1) or x > xr[1] - 5 * u else H * .17)
        _poly(b, m, box((x, x + w), (z, zr[1])))
        x, k = x + w + g, k + 1
    b.put(into, F(m))
    b.words(text, ((xr[0] + xr[1]) / 2, zr[0] + H * .05), H * .085, into, kind='mono')


def chevrons(b, xr, z, tall, n=5, w=.34, into='inlay', fade=True):
    """>>>>> this way: thinner as they go."""
    m, s = _new(b), (xr[1] - xr[0]) / n
    for k in range(n):
        t = s * w * (1 - .55 * k / max(1, n - 1) if fade else 1)
        x = xr[0] + k * s
        _poly(b, m, [(x, z), (x + t, z), (x + t + tall * .42, z + tall / 2), (x + t, z + tall), (x, z + tall), (x + tall * .42, z + tall / 2)])
    b.put(into, F(m))


def barrier(b, xr, zr, n=9, lean=.62, into='inlay', frame=True):
    """Hazard bands with a straight edge and a broken one."""
    m, H = _new(b), zr[1] - zr[0]
    s = (xr[1] - xr[0] + H * lean) / n
    for k in range(n + 1):
        x = xr[0] - H * lean + k * s
        _poly(b, m, [(x, zr[0]), (x + s * .5, zr[0]), (x + s * .5 + H * lean, zr[1]), (x + H * lean, zr[1])])
    q = _new(b)
    _poly(b, q, box(xr, zr))
    m = np.minimum(m, q)
    if frame:
        for z in (zr[0] - H * .10, zr[1] + H * .10):
            _line(b, m, [(xr[0], z), (xr[1], z)], H * .055)
    b.put(into, F(m))


def trefoil(b, c, r, into='inlay', ring=True):
    """It is radioactive."""
    m = _new(b)
    if ring:
        _dot(b, m, c, r), _dot(b, m, c, r * .90, 0)
    for k in range(3):
        a = np.linspace(math.radians(60 + 120 * k), math.radians(120 + 120 * k), 24)
        _poly(b, m, [(c[0] + r * .78 * math.cos(t), c[1] + r * .78 * math.sin(t)) for t in a] + [(c[0] + r * .24 * math.cos(t), c[1] + r * .24 * math.sin(t)) for t in a[::-1]])
    _dot(b, m, c, r * .15)
    b.put(into, F(m))


def bolt(b, m, c, r, on=255):
    u = _in(c, r)
    _poly(b, m, [u(.10, 1.0), u(-.42, -.10), u(-.06, -.05), u(-.20, -.62), u(-.38, -.55), u(-.10, -1.05), u(.22, -.70), u(.02, -.68), u(.40, .22), u(.06, .14), u(.42, 1.0)], on)


def volts(b, c, r, into='inlay'):
    """The plate on anything that bites: a word, a bolt in a triangle, what will happen."""
    m, u = _new(b), _in(c, r)
    R = lambda P, q, on: _poly(b, m, box((u(P[0], 0)[0], u(P[1], 0)[0]), (u(0, q[0])[1], u(0, q[1])[1])), on)
    R((-1, 1), (-.80, .80), 255), R((-.95, .95), (-.75, .28), 0), R((-.02, .02), (-.70, .22), 255)
    T = lambda s, on: _poly(b, m, [u(-.50 + s * .42 * math.cos(math.radians(a)), -.31 + s * .42 * math.sin(math.radians(a))) for a in (90, 210, 330)], on)
    T(1.10, 255), T(.86, 0), bolt(b, m, u(-.50, -.31), r * .17)
    b.put(into, F(m))
    q = b.inlay.copy()
    b.inlay[:] = 0
    b.words('WARNING', u(0, .54), r * .22, 'inlay', kind='plain')
    w = b.inlay.copy()
    b.inlay[:] = 0
    b.words('HIGH', u(.47, -.08), r * .100, 'inlay', kind='plain'), b.words('VOLTAGE', u(.47, -.34), r * .100, 'inlay', kind='plain')
    b.inlay[:] = np.maximum(np.clip(q - w, 0, 1), b.inlay)


def traces(b, xr, zr, n=15, seed=6, into='inlay'):
    """A circuit seen from above: lines that run together, turn together, stop at pads; a chip with its legs."""
    rng, m = np.random.default_rng(seed), _new(b)
    W, H = xr[1] - xr[0], zr[1] - zr[0]
    cx, cz, s = xr[0] + W * .60, zr[0] + H * .46, min(W, H) * .19
    _poly(b, m, box((cx - s, cx + s), (cz - s, cz + s))), _poly(b, m, box((cx - s * .84, cx + s * .84), (cz - s * .84, cz + s * .84)), 0), _dot(b, m, (cx - s * .55, cz + s * .55), s * .12)
    w = H / n * .26
    for side in range(4):
        d, e = ((1, 0), (0, 1), (-1, 0), (0, -1))[side], ((0, 1), (-1, 0), (0, -1), (1, 0))[side]
        for k in range(7):
            o = (k - 3) / 3.6
            p = np.array([cx, cz]) + s * (np.array(d) + np.array(e) * o)
            P = [p, p + np.array(d) * s * (.35 + .16 * abs(k - 3))]
            t = (np.array(d) + np.array(e) * np.sign(o or 1)) * s * (.35 + .16 * abs(k - 3) * rng.uniform(.6, 1.6))
            P += [P[-1] + t, P[-1] + t + np.array(d) * rng.uniform(.3, 2.2) * s]
            P = [np.clip(q, (xr[0] + .06, zr[0] + .06), (xr[1] - .06, zr[1] - .06)) for q in P]
            for a, c in zip(P, P[1:]):
                _line(b, m, [a, c + 1e-5], w)
            _dot(b, m, P[-1], w * 1.35), _dot(b, m, P[-1], w * .55, 0)
    b.put(into, F(m))


def arc(b, p, q, seed=1, wide=.10, forks=5, into='inlay', m=None):
    """Lightning from p to q, with twigs that go nowhere."""
    rng, own = np.random.default_rng(seed), m is None
    m = _new(b) if own else m

    def bend(p, q, k, d):
        P = [np.asarray(p, float), np.asarray(q, float)]
        for _ in range(k):
            out = [P[0]]
            for a, c in zip(P, P[1:]):
                n = np.array([-(c - a)[1], (c - a)[0]])
                out += [(a + c) / 2 + n * rng.uniform(-d, d), c]
            P = out
        return np.array(P)
    P = bend(p, q, 5, .20)
    _line(b, m, P, wide * (1 - .35 * np.linspace(0, 1, len(P))))
    for _ in range(forks):
        k = int(rng.integers(2, len(P) - 6))
        d = P[min(k + 5, len(P) - 1)] - P[k]
        a = rng.choice((-1, 1)) * rng.uniform(.5, 1.0)
        d = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)]) / max(np.linalg.norm(d), 1e-6)
        Q = bend(P[k], P[k] + d * rng.uniform(.10, .30) * np.linalg.norm(P[-1] - P[0]), 4, .22)
        _line(b, m, Q, wide * np.linspace(.55, .10, len(Q)))
    if own:
        b.put(into, F(m))
    return m


def zap(b, c, r, seed=8, into='inlay', arms=9):
    """What a tazer ball leaves on a wall: a star of forked twigs."""
    rng, m = np.random.default_rng(seed), _new(b)

    def twig(p, a, L, w, d):
        q = np.array(p) + L * np.array([math.cos(a), math.sin(a)])
        k = (np.array(p) + q) / 2 + rng.uniform(-.16, .16, 2) * L
        _line(b, m, spline([p, k, q], 6), w, w * .62)
        if d:
            for s in (1, -1):
                twig(q, a + s * rng.uniform(.35, .85), L * rng.uniform(.52, .80), w * .62, d - 1)
    for k in range(arms):
        a = 2 * math.pi * (k + rng.uniform(-.2, .2)) / arms
        twig(np.array(c) + r * .16 * np.array([math.cos(a), math.sin(a)]), a, r * rng.uniform(.26, .36), r * .075, 2)
    _dot(b, m, c, r * .23), _dot(b, m, c, r * .10, 0)
    b.put(into, F(m))


def flake(b, c, r, into='inlay'):
    """A snow crystal in a six-sided nut: it is cold in there."""
    m = _new(b)
    _poly(b, m, H6(c, r, math.pi / 6)), _poly(b, m, H6(c, r * .88, math.pi / 6), 0)
    for k in range(6):
        a = math.pi * k / 3 + math.pi / 2
        f = lambda q, t: (c[0] + r * (q * math.cos(a) - t * math.sin(a)), c[1] + r * (q * math.sin(a) + t * math.cos(a)))
        _line(b, m, [f(0, 0), f(.72, 0)], r * .075)
        for q, L in ((.26, .16), (.43, .20), (.58, .12)):
            for s in (1, -1):
                _line(b, m, [f(q, 0), f(q + L * .75, s * L)], r * .060)
    b.put(into, F(m))


def contours(b, step=.09, seed=9, into='cut'):
    """Hills on a map: thin lines, every fifth one thick."""
    n = _noise(b, 1.5, seed, 2)
    gy, gx = np.gradient(n)
    g = np.hypot(gx, gy) * b.k + 1e-6
    a = 0
    for k, w in ((1, .012), (5, .030)):
        q = np.abs(((n / (step * k) + .5) % 1) - .5) * step * k / g
        a = np.maximum(a, np.clip((w - q) * b.k + .5, 0, 1) * (1 if k == 5 else .75))
    b.put(into, a.astype(np.float32))


def plate(b, c, r, rows=('PART NO. RZ-0117-C', 'LOT 5520   9 MM', 'NOT FOR HOME USE'), into='inlay'):
    """What is printed on a tube by the people who made it."""
    for k, t in enumerate(rows):
        b.words(t, (c[0], c[1] + r * (.32 - .32 * k)), r * .112, into, kind='mono', track=.02)
    m, u = _new(b), _in(c, r)
    _line(b, m, [u(-1.1, .56), u(1.1, .56)], r * .025), _line(b, m, [u(-1.1, -.56), u(-.2, -.56)], r * .025), _line(b, m, [u(-1.1, -.56), u(-1.1, .56)], r * .025)
    b.put(into, F(m))


def ghost(b, c, r, seed=12, into='inlay'):
    """A skull on a bad line: drawn in scan lines, some of them pushed aside, blocks gone."""
    rng, m, u = np.random.default_rng(seed), _new(b), _in(c, r)
    M_ = lambda P: P + [(-x, y) for x, y in P[::-1]]
    _poly(b, m, spline([u(*p) for p in M_([(0, .96), (.44, .88), (.72, .54), (.72, .12), (.56, -.14), (.52, -.34), (.40, -.44)])], 8, closed=True))
    _poly(b, m, [u(-.40, -.40), u(.40, -.40), u(.38, -.70), u(.24, -.96), u(-.24, -.96), u(-.38, -.70)])
    for s in (1, -1):
        _poly(b, m, spline([u(s * x, y) for x, y in ((.12, .10), (.20, .30), (.44, .34), (.56, .16), (.42, -.04), (.20, -.04))], 8, closed=True), 0)
        _poly(b, m, [u(s * .02, -.10), u(s * .12, -.28), u(s * .03, -.26)], 0)
    for x in np.linspace(-.26, .26, 5):
        _line(b, m, [u(x, -.50), u(x, -.78)], r * .028, on=0)
    _line(b, m, [u(-.36, -.64), u(.36, -.64)], r * .03, on=0)
    a = F(m)
    z = _xy(b)[1]
    out, n = np.zeros_like(a), 58
    row = np.floor((z - b.z0) / (b.z1 - b.z0) * n).astype(int)[:, 0]
    shift = np.where(rng.random(n + 1) < .20, rng.uniform(-.30, .30, n + 1), 0) * r * b.k
    for k in range(1, n):
        if shift[k - 1] and rng.random() < .5:
            shift[k] = shift[k - 1]
    for j in range(b.h):
        out[j] = np.roll(a[j], int(shift[row[j]]))
    t = ((z - b.z0) / (b.z1 - b.z0) * n) % 1
    out *= np.clip((t - .20) * 12, 0, 1) * np.clip((.98 - t) * 12, 0, 1)
    for _ in range(9):
        x, y = u(rng.uniform(-.9, .7), rng.uniform(-.8, .8))
        i, j = b.px((x, y))[0].astype(int)
        w, h = int(rng.uniform(.12, .5) * r * b.k), int(rng.uniform(.04, .10) * r * b.k)
        out[max(0, j):j + h, max(0, i):i + w] = rng.choice((0, 0, .9))
    b.put(into, out.astype(np.float32))


def louvres(b, xr, zr, n=6, lean=.55, into='cut'):
    """The slanted slots on every slide, long and short by turns."""
    m, H, s = _new(b), zr[1] - zr[0], (xr[1] - xr[0]) / n
    for k in range(n):
        x, h = xr[0] + (k + .25) * s, H * (1 if k < n - 2 else .62 if k < n - 1 else .34)
        _line(b, m, [(x, zr[0]), (x + h * lean, zr[0] + h)], s * .42)
    a = lay(b, m, into)
    e = cv2.dilate(m, np.ones((9, 9), np.uint8))
    b.put('raised', F(np.where(m > 0, 0, e)) * .5)
    return a


def shards(b, c, r, seed=5, into='inlay'):
    """The print along the cryogun's side: triangles and slivers that point where it points."""
    rng, m, u = np.random.default_rng(seed), _new(b), _in(c, r)
    _poly(b, m, [u(-1.0, -.42), u(-.50, .46), u(.0, -.42)]), _poly(b, m, [u(-.38, .46), u(.10, -.36), u(.58, .46)]), _poly(b, m, [u(.10, .10), u(.28, .40), u(-.08, .40)], 0), _poly(b, m, [u(-.50, .12), u(-.30, -.28), u(-.70, -.28)], 0)
    for k in range(6):
        x, y, L = .62 + .02 * k, .40 - .16 * k, rng.uniform(.12, .40)
        _poly(b, m, [u(x, y), u(x + L, y), u(x + L - .05, y - .07), u(x - .05, y - .07)])
    for k in range(14):
        x = -.98 + k * .145
        _line(b, m, [u(x, -.60), u(x + .05, -.66)], r * .022), _line(b, m, [u(x + .05, -.66), u(x, -.72)], r * .022)
    _line(b, m, [u(-1.0, .60), u(.35, .60)], r * .03), _line(b, m, [u(.42, .60), u(.50, .60)], r * .03), _dot(b, m, u(.62, .60), r * .03)
    b.put(into, F(m))


def danger(b, c, r, word='DANGER', under='LIGHT COMES OUT HERE', into='inlay'):
    """A band of tape round a mouth you should not look into."""
    m, u = _new(b), _in(c, r)
    for s in (1, -1):
        T = lambda k, on: _poly(b, m, [u(s * .84 + k * .15 * math.cos(math.radians(a)), .17 + k * .15 * math.sin(math.radians(a))) for a in (90, 210, 330)], on)
        T(1.0, 255), T(.70, 0), _line(b, m, [u(s * .84, .24), u(s * .84, .165)], r * .026), _dot(b, m, u(s * .84, .118), r * .015)
    for z in (.42, -.42):
        _line(b, m, [u(-1.0, z), u(1.0, z)], r * .04)
    b.put(into, F(m))
    b.words(word, u(0, .18), r * .21, into, kind='plain'), b.words(under, u(0, -.19), r * .080, into, kind='plain')


W = (-1.75, 1.75)
CYAN, YEL, INK, ORG = (.006, .26, .56), (.86, .44, .02), (.010, .011, .013), (.70, .13, .008)
_p = lambda c, **k: dict(paint=True, gold=c, **k)
_l = lambda c, p=1.1: dict(paint=True, gold=tuple(x * .5 for x in c), lit=c, power=p)
# name: (how it is drawn, what on, blood, how it is cut)
SHEET = dict(cells=(lambda b: cells(b, box((-1.9, 1.9), (-1.8, 1.8))), 'cryo_shell', 0, _p(CYAN)), bars=(lambda b: (bars(b, (-1.5, 1.5), (-.9, 1.3)), chevrons(b, (-1.5, 1.2), -1.55, .40, 6, into='inlay')), 'cryo_shell', 0, _p(CYAN)), shards=(lambda b: shards(b, (-.05, 0), 1.75), 'cryo_shell', 0, _p(CYAN)),
             flake=(lambda b: flake(b, (0, 0), 1.7), 'cryo_shell', 0, _p(CYAN)), barrier=(lambda b: barrier(b, (-1.8, 1.8), (-1.0, 1.0), 7), 'speckle', 0, _p(YEL)), volts=(lambda b: volts(b, (0, 0), 1.75), 'hazard_yellow', 0, _p(INK)),
             trefoil=(lambda b: trefoil(b, (0, 0), 1.65), 'nuke_orange', 0, _p(INK)), danger=(lambda b: danger(b, (0, 0), 1.72), 'flaked_black', 0, _p(YEL)), plate=(lambda b: plate(b, (0, 0), 1.6), 'rez_drab', 0, _p((.46, .47, .46))),
             louvres=(lambda b: louvres(b, (-1.7, 1.5), (-1.0, 1.1), 7), 'trigrid', 0, dict(proud='own', stand=.13)), contours=(contours, 'steel', 0, dict(ground=(.010, .040, .26))), traces=(lambda b: traces(b, (-1.85, 1.85), (-1.85, 1.85)), 'trigrid', 0, _l((.02, .85, .06), .5)),
             arc=(lambda b: (arc(b, (-1.8, .9), (1.8, .5), 3, .13), arc(b, (-1.8, -.7), (1.8, -.9), 5, .10)), 'speckle', 0, _l((.25, .62, 1.0), 2.2)), zap=(lambda b: zap(b, (0, 0), 1.75), 'flaked_black', 0, _l((.03, .85, .02), .55)), ghost=(lambda b: ghost(b, (0, 0), 1.8), 'dead_glass', 0, _l((1.0, .018, .022), .7)))
