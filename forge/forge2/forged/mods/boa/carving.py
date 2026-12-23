"""Blade of Agony's marks: its signs, its safe, its radar, the plan on the blackboard, the film before the film, and what the dead leave on the walls. Drawn new; docs/mods/boa/KIT.md says
which picture each came from. Nobody's insignia is here and never will be."""
import math

import cv2
import numpy as np
from scipy import ndimage as nd

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
F = lambda m: m.astype(np.float32) / 255
W = (-1.8, 1.8)


def _in(c, r, turn=0.0):
    c, t = np.asarray(c, float), math.radians(turn)
    return lambda x, y: c + r * np.array([x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)])


def _arc(c, r, a0, a1, n=48):
    t = np.radians(np.linspace(a0, a1, n))
    return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]


def _round(xr, zr, r):
    """A box with round corners."""
    (x0, x1), (z0, z1) = xr, zr
    return np.vstack([_arc(c, r, a, a + 90, 10) for c, a in (((x1 - r, z1 - r), 0), ((x0 + r, z1 - r), 90), ((x0 + r, z0 + r), 180), ((x1 - r, z0 + r), 270))])


def _tatty(b, a, seed=1, much=.5, size=5.0):
    """Paint that did not quite take, chalk that skipped."""
    n = nd.gaussian_filter(np.random.default_rng(seed).random((b.h, b.w)).astype(np.float32), b.k / 100 * size / 2)
    n = (n - n.min()) / (n.max() - n.min())
    return a * np.clip((n - .5 + (1 - much) * .32) * 14 + .5, 0, 1)


def mine_skull(b, c, r, into='inlay'):
    """The sign on the wire: a flat-headed skull, two bones behind it, a word under it."""
    m, u = _new(b), _in(c, r)
    for s in (1, -1):
        _line(b, m, [u(-s * .80, .62), u(s * .80, -.30)], r * .13)
        for x, y in ((-s * .80, .62), (s * .80, -.30)):
            d = np.array([s * 1.60, -.92]) / math.hypot(1.60, .92) * (1 if x * s > 0 else -1)
            n = np.array([-d[1], d[0]])
            for q in (1, -1):
                _dot(b, m, u(x + d[0] * .04 + n[0] * q * .10, y + d[1] * .04 + n[1] * q * .10), r * .105)
    head = C(u(-.20, .94), u(-.52, .76), u(-.60, .38), u(-.50, .06), u(-.30, -.02), u(-.27, -.24), u(0, -.29), u(.27, -.24), u(.30, -.02), u(.50, .06), u(.60, .38), u(.52, .76), u(.20, .94))
    halo = _new(b)
    _poly(b, halo, head)
    m[:] = np.where(cv2.dilate(halo, np.ones((int(.09 * r * b.k),) * 2, np.uint8)) > 0, 0, m)
    _poly(b, m, head)
    for s in (1, -1):
        _poly(b, m, C(u(s * .12, .28), u(s * .20, .44), u(s * .40, .42), u(s * .43, .22), u(s * .27, .12)), 0)
        _line(b, m, [u(s * .09, -.10), u(s * .09, -.25)], r * .035, on=0)
    _poly(b, m, [u(0, .20), u(-.09, .02), u(.09, .02)], 0), _line(b, m, [u(0, -.10), u(0, -.25)], r * .035, on=0)
    b.put(into, F(m))
    b.words('MINEN', u(0, -.80), r * .32, into, kind='plain', track=.08)


def street_plate(b, name='LINDENSTR.', number='7', into='inlay'):
    """The house numbers of a street that is not there any more."""
    m = _new(b)
    _poly(b, m, _round(W, W, .30)), _poly(b, m, _round((-1.68, 1.68), (-1.68, 1.68), .22), 0)
    _line(b, m, [(-1.35, -.55), (1.35, -.55)], .07)
    for x in (-1.45, 1.45):
        for z in (-1.45, 1.45):
            _dot(b, m, (x, z), .09)
    b.put(into, F(m)), b.words(number, (0, .50), 1.45, into, kind='roman'), b.words(name, (0, -1.02), .31, into, kind='plain', track=.02)


def soul_wheel(b, c, r, into='inlay'):
    """Three of them, chasing each other round and never catching."""
    m = _new(b)
    for k in range(3):
        u = _in(c, r, 120 * k)
        t = np.linspace(0, 1, 40)
        a = np.radians(82 + 128 * t)
        R = .62 + .07 * np.sin(t * 6)
        _line(b, m, [u(R[i] * math.cos(a[i]), R[i] * math.sin(a[i])) for i in range(40)], list(r * (.46 * (1 - t) ** .8 + .012)))
        for j, (q, w) in enumerate(((.28, .055), (-.24, .055))):                                             # what streams off it
            aa = np.radians(np.linspace(112, 176 - 14 * j, 22))
            _line(b, m, [u((.62 + q + .06 * math.sin(i * .5 + j)) * math.cos(x), (.62 + q + .06 * math.sin(i * .5 + j)) * math.sin(x)) for i, x in enumerate(aa)], r * w, r * .01)
        h = _in(u(.085, .62), r * .235, 120 * k + 180)
        for s in (1, -1):
            _poly(b, m, C(h(.10 + .04, s * .16), h(.30, s * .44), h(-.16, s * .50), h(-.30, s * .22)), 0)
        _poly(b, m, C(h(.28, -.12), h(.28, .12), h(.84, .17), h(1.02, 0), h(.84, -.17)), 0)
    b.put(into, F(m))
    ring = _new(b)
    _dot(b, ring, c, r * 1.02, line=.05)
    b.put('cut', F(ring))


def xray(b, into='inlay'):
    """A chest, held up to the light. The bullet is still in it."""
    a = np.zeros((b.h, b.w), np.float32)

    def bone(P, w, w1=None, k=.55):
        m = _new(b)
        _line(b, m, P, w, w1)
        e = F(m)
        a[:] = 1 - (1 - a) * (1 - k * (e * .45 + .75 * np.clip(e - nd.minimum_filter(e, int(.05 * b.k)), 0, 1)))
    for k in range(10):
        z = 1.62 - k * .34
        m = _new(b)
        _poly(b, m, C((-.15, z + .12), (0, z + .09), (.15, z + .12), (.13, z - .10), (0, z - .13), (-.13, z - .10)))
        a[:] = np.maximum(a, F(m) * .50)
    for s in (1, -1):
        bone(S((s * .12, 1.40), (s * .70, 1.62), (s * 1.30, 1.50), (s * 1.62, 1.34)), .17, .13)
        bone(S((s * 1.52, 1.22), (s * 1.42, .60), (s * 1.02, .10), (s * .92, .58), (s * 1.16, 1.18)), .06, .06, .35)
        for k in range(7):
            z, w = 1.18 - k * .33, .82 + .62 * math.sin(math.pi * min(1, (k + 1.6) / 7.2))
            bone(S((s * .15, z), (s * w * .55, z + .20), (s * w, z - .10), (s * w * 1.06, z - .42), (s * w * .72, z - .74), (s * w * .40, z - .80 + .03 * k)), .125, .075, .42)
    b.put(into, np.clip(a, 0, 1))
    m = _new(b)
    u = _in((.52, -.12), .30, 38)
    _poly(b, m, [u(-.80, -.36), u(.10, -.36), u(.55, -.26), u(.88, 0), u(.55, .26), u(.10, .36), u(-.80, .36)])
    keep = 1 - F(cv2.dilate(m, np.ones((9, 9), np.uint8)))
    b.inlay *= keep
    b.put(into, F(m)), b.words('L', (-1.55, -1.55), .30, into, kind='plain')


def radar(b, c, r, into='inlay'):
    """The set in the tower: rings, a cross, the hand going round, four of them coming."""
    m = _new(b)
    for q, w in ((1.0, .055), (.68, .025), (.36, .025)):
        _dot(b, m, c, r * q, line=w)
    for k in range(4):
        u = _in(c, r, 90 * k)
        _line(b, m, [u(.05, 0), u(1.0, 0)], .022)
    for k in range(36):
        u = _in(c, r, 10 * k)
        _line(b, m, [u(.93 if k % 3 else .88, 0), u(1.0, 0)], .028)
    yy, xx = np.mgrid[0:b.h, 0:b.w].astype(np.float32)
    x, z = xx / b.k + b.x0 - c[0], yy / b.k + b.z0 - c[1]
    a, d = np.degrees(np.arctan2(z, x)) % 360, np.hypot(x, z)
    sweep = np.where(d < r * .97, np.clip(1 - ((a - 52) % 360) / 75, 0, 1) ** 1.6, 0)
    p = _new(b)
    for (x, z), q in (((.42, .74), .085), ((.62, .62), .070), ((.28, .55), .070), ((-.40, -.38), .055)):
        _dot(b, p, _in(c, r)(x, z), r * q)
    b.put(into, np.maximum(np.maximum(F(m) * .8, sweep * .62), F(p)).astype(np.float32))
    return sweep


def safe_dial(b, c, r):
    """The door that wants three numbers: nought to twenty-three round a knurled knob, a red mark at the top."""
    m, l = _new(b), _new(b)
    _dot(b, m, c, r), _dot(b, m, c, r * .92, 0), _dot(b, m, c, r * .52), _dot(b, l, c, r * .40, line=.05)
    for k in range(36):
        u = _in(c, r, 10 * k)
        _line(b, l, [u(.44, 0), u(.53, 0)], .045)
    u = _in(c, r)
    _poly(b, m, [u(-.075, 1.02), u(.075, 1.02), u(0, .84)])
    for s in (1, -1):
        _poly(b, m, [u(s * .10, .10), u(s * .36, .07), u(s * .36, -.07), u(s * .10, -.10)], 0)
    a = lay(b, m, 'raised', mat=False)
    b.put('cut', F(l) * a)
    t = _new(b)
    for k in range(48):
        q = _in(c, r, 7.5 * k)
        _line(b, t, [q(.60, 0), q(.655 if k % 2 == 0 else .63, 0)], .030)
    b.put('inlay', F(t))
    for k in range(24):
        q = math.radians(90 - 15 * k)
        b.words(str(k), (c[0] + r * .765 * math.cos(q), c[1] + r * .765 * math.sin(q)), r * .100, 'inlay', turn=-15 * k, kind='plain', track=.008)


def heat_rows(b):
    """How this game tells you to let go of the trigger: the barrel itself, and it is going red."""
    m, l, g = _new(b), _new(b), _new(b)
    for i, (z, full) in enumerate(((1.15, .25), (0, .62), (-1.15, 1.0))):
        _poly(b, m, [(-1.75, z - .42), (-1.10, z - .42), (-1.10, z - .27), (1.18, z - .27), (1.18, z - .36), (1.75, z - .30), (1.75, z + .30), (1.18, z + .36), (1.18, z + .27), (-1.10, z + .27), (-1.10, z + .42), (-1.75, z + .42)])
        for k in range(8):
            x = 1.02 - k * .27
            for s in (1, -1):
                _line(b, l, [(x, z + s * .12 - .05), (x, z + s * .12 + .05)], .11)
        x = 1.72 - 3.40 * full
        _poly(b, g, [(1.72, z - .26), (1.14, z - .23), (max(x, -1.06), z - .23), (max(x, -1.06), z + .23), (1.14, z + .23), (1.72, z + .26)])
        if x < -1.1:
            _poly(b, g, box((x, -1.12), (z - .37, z + .37)))
    a = lay(b, m, 'raised', mat=False)
    b.put('cut', F(l) * a), b.put('inlay', F(g) * a * (1 - F(l)))


def watch_eye(b, c, r, into='inlay'):
    """They have not seen you yet: an eye, and round it a ring that fills up."""
    m, u = _new(b), _in(c, r)
    for k in range(20):
        a = 90 - 18 * k
        w = .15 if k < 13 else .045
        _line(b, m, _arc(c, r * .90, a - (2.6 if k < 13 else 4.5), a + (2.6 if k < 13 else 4.5), 8), r * w)
    P = np.vstack([S(u(-.64, 0), u(-.30, .30), u(0, .38), u(.30, .30), u(.64, 0)), S(u(.64, 0), u(.30, -.27), u(0, -.34), u(-.30, -.27), u(-.64, 0))])
    _poly(b, m, P)
    q = _new(b)
    _poly(b, q, P)
    inner = cv2.erode(q, np.ones((int(.10 * r * b.k),) * 2, np.uint8))
    m[inner > 0] = 0
    e = _new(b)
    _dot(b, e, u(.03, .02), r * .26), _dot(b, e, u(.03, .02), r * .12, 0), _dot(b, e, u(.12, .11), r * .055)
    m[:] = np.maximum(m, np.minimum(e, inner))
    b.put(into, F(m))


def target(b, c, r, into='inlay'):
    """Off the range behind the headquarters. Somebody was good, and somebody had a cold."""
    m, h, t = _new(b), _new(b), _new(b)
    for q, on in ((1.0, 255), (.86, 0), (.70, 255), (.56, 0), (.42, 255), (.28, 0), (.15, 255)):
        _dot(b, m, c, r * q, on)
    rng = np.random.default_rng(8)
    for x, y in ((.02, .06), (.09, -.02), (-.05, -.05), (.05, .15), (-.62, .38), (.50, -.70)):
        p = _in(c, r)(x, y)
        _dot(b, h, p, .075)
        for _ in range(6):
            a = rng.uniform(0, 6.28)
            _line(b, t, [p, p + rng.uniform(.10, .17) * np.array([math.cos(a), math.sin(a)])], .040, .008)
        _dot(b, t, p, .10)
    b.put(into, F(m) * (1 - F(t))), b.put('cut', np.maximum(F(h), F(t) * .35))


def battle_chalk(b, into='inlay'):
    """The plan, as it stood at four in the morning."""
    m, d = _new(b), _new(b)
    _line(b, m, S((-1.75, .35), (-1.1, .55), (-.55, .15), (.05, .30), (.45, -.05), (1.1, .10), (1.75, -.25)), .045)                       # the river
    _line(b, m, S((-1.75, .22), (-1.1, .42), (-.55, .02), (.05, .17), (.45, -.18), (1.1, -.03), (1.75, -.38)), .035)
    for x in (-.36, -.22):
        _line(b, m, [(x, .32), (x + .03, -.10)], .040)                                                                                   # the bridge
    for x, z in ((.75, 1.25), (1.15, 1.02), (.95, .72)):
        _line(b, m, [(x - .11, z - .11), (x + .11, z + .11)], .055), _line(b, m, [(x - .11, z + .11), (x + .11, z - .11)], .055)
    ring = S((.45, 1.02), (.62, 1.48), (1.05, 1.52), (1.42, 1.15), (1.32, .66), (.90, .46), (.52, .62), (.47, 1.06))
    _line(b, m, ring, .035)

    def arrow(P, w=.075):
        Q = S(*P)
        _line(b, m, Q[:-2], w)
        t = Q[-1] - Q[-6]
        t /= np.linalg.norm(t)
        n = np.array([-t[1], t[0]])
        for s in (1, -1):
            _line(b, m, [Q[-1], Q[-1] - t * .24 + n * s * .15], w)
    arrow([(-1.30, -1.00), (-1.55, -.10), (-1.20, .95), (-.40, 1.40), (.36, 1.22)]), arrow([(-.62, -.95), (-.40, -.40), (-.22, .45), (.10, .75), (.38, .84)])
    Q = S((1.35, -1.05), (1.60, -.50), (1.45, .10), (1.36, .48))
    for i in range(0, len(Q) - 4, 6):
        _line(b, m, Q[i:i + 4], .055)
    for x in (-1.45, -1.22, -.99):
        _poly(b, m, [(x - .09, -1.22), (x + .09, -1.22), (x + .09, -1.12), (x - .09, -1.12)])
    b.put(into, F(m)), b.words('PLAN B', (.42, -1.42), .40, into, kind='plain', track=.05, turn=2), b.words('04.00', (-1.38, -1.50), .17, into, kind='plain')
    b.inlay[:] = _tatty(b, b.inlay, 5, .40, 3.2)
    _line(b, d, S((-1.6, 1.45), (-1.0, 1.62), (-.5, 1.50)), .30)
    b.put(into, F(d) * .10)


def crate_stencil(b, into='inlay'):
    """The lid of a box you should put down slowly."""
    m = _new(b)
    _poly(b, m, box(W, W)), _poly(b, m, box((-1.70, 1.70), (-1.70, 1.70)), 0)
    for x in (-.95, .95):
        _poly(b, m, box((x - .10, x + .10), (-1.9, 1.9)), 0)
    u = _in((-1.02, .02), .42)
    for k in range(3):                                                                    # three shells on their feet
        x = -1.36 + k * .32
        _poly(b, m, np.vstack([[(x - .12, -.50), (x + .12, -.50), (x + .12, .12)], S((x + .10, .16), (x + .07, .40), (x, .56), (x - .07, .40), (x - .10, .16)), [(x - .12, .12)]]))
        _line(b, m, [(x - .16, .14), (x + .16, .14)], .035, on=0), _line(b, m, [(x - .16, -.42), (x + .16, -.42)], .03, on=0)
    b.put(into, F(m)), b.words('8,8 CM', (.58, .26), .36, into, kind='plain', track=.03), b.words('FLAK', (.58, -.28), .40, into, kind='plain', track=.06)
    b.words('NICHT WERFEN', (0, -1.12), .225, into, kind='plain', track=.03), b.words('24 STK', (0, 1.15), .33, into, kind='plain', track=.06)
    b.inlay[:] = _tatty(b, b.inlay, 3, .52, 6)
    return u


def dead_hands(b, into='inlay'):
    """They could still climb. Nobody had expected that."""
    m = _new(b)
    for (x, z), r, turn, mirror in (((-.92, .72), .62, 14, 1), ((.50, 1.00), .56, -12, -1), ((-.18, -.40), .66, 5, 1), ((1.08, -.10), .58, -22, -1)):
        u = lambda a, c, q=_in((x, z), r, turn), s=mirror: q(a * s, c)
        _poly(b, m, C(u(-.42, .12), u(-.40, -.45), u(0, -.62), u(.38, -.48), u(.46, .05), u(.20, .22), u(-.12, .24)))
        for a, ln, w in ((-.36, .62, .17), (-.12, .84, .18), (.13, .80, .18), (.37, .58, .16)):
            _line(b, m, S(u(a, .18), u(a * 1.14, .18 + ln * .5), u(a * 1.24, .18 + ln)), r * w, r * w * .85), _line(b, m, [u(a * 1.05 - .1, .30), u(a * 1.05 + .1, .31)], r * .035, on=0)
        _line(b, m, S(u(.36, -.30), u(.66, -.10), u(.88, .20)), r * .20, r * .15)
        rng = np.random.default_rng(int(x * 100) % 97)
        for a in (-.34, -.10, .14, .33):                                                    # and down the wall
            _line(b, m, S(u(a, -.35), u(a + rng.uniform(-.05, .05), -1.0), u(a + rng.uniform(-.06, .06), -1.0 - rng.uniform(.4, 1.4))), r * .15, r * .02)
    b.put(into, F(m)), b.inlay.__imul__(np.clip(b.inside(box((-1.85, 1.85), (-1.85, 1.85))) * b.k, 0, 1))
    b.inlay[:] = _tatty(b, b.inlay, 9, .55, 4)


def maze_hatch(b, c=(0, 0), r=1.75):
    """A hatch on the moon: channels folded round each other, five slots of light in the middle."""
    m, i_ = _new(b), _new(b)
    _poly(b, m, _round((c[0] - r, c[0] + r), (c[1] - r, c[1] + r), .22))
    for k in range(4):
        u = _in(c, r, 90 * k)
        for P in ([(-.86, .72), (-.86, .86), (.30, .86)], [(.44, .86), (.86, .86), (.86, .62)], [(-.72, .58), (-.72, .72), (.10, .72), (.10, .58), (.58, .58)], [(.24, .72), (.72, .72), (.72, .48)], [(-.58, .44), (-.58, .58), (-.04, .58), (-.04, .44), (.44, .44), (.44, .30)]):
            _line(b, m, [u(*p) for p in P], r * .050, on=0)
            for p in P[1:-1]:
                _dot(b, m, u(*p), r * .025, 0)
        _dot(b, m, u(.93, .93), r * .035, 0)
    _poly(b, m, box((c[0] - r * .29, c[0] + r * .29), (c[1] - r * .29, c[1] + r * .29)), 0), _poly(b, m, box((c[0] - r * .25, c[0] + r * .25), (c[1] - r * .25, c[1] + r * .25)))
    for k in range(5):
        z = c[1] + r * (.17 - k * .085)
        _poly(b, i_, box((c[0] - r * .17, c[0] + r * .17), (z - r * .024, z + r * .024)))
    a = lay(b, m, 'raised', mat=False)
    b.put('ground', np.clip(b.inside(box((c[0] - r * .98, c[0] + r * .98), (c[1] - r * .98, c[1] + r * .98))) * b.k, 0, 1) * (1 - a) * .95), b.put('inlay', F(i_))


def shell_hits(b, seed=12):
    """What a wall looks like when it has been argued with: craters, and the cracks that run between them."""
    rng = np.random.default_rng(seed)
    deep, l = np.zeros((b.h, b.w), np.float32), _new(b)
    H = [((-.75, .62), .52), ((.85, -.55), .66), ((.62, 1.15), .27), ((-1.05, -1.05), .34), ((-.05, -.35), .16), ((1.45, .55), .13), ((-1.55, 1.40), .14), ((.05, -1.45), .18)]
    for (x, z), r in H:
        n = 26
        R = r * (1 + .16 * nd.gaussian_filter1d(rng.normal(size=n), .8, mode='wrap'))
        P = spline([(x + R[k] * math.cos(6.283 * k / n), z + R[k] * math.sin(6.283 * k / n)) for k in range(n)], 4, closed=True)
        m = _new(b)
        _poly(b, m, P)
        d = b.inside(F(m))
        deep = np.maximum(deep, np.clip(d / (r * .62), 0, 1) ** .7 * .95 * (.75 + .25 * nd.gaussian_filter(rng.random((b.h, b.w)).astype(np.float32), 3) * 2))
        for k in range(2 if r > .4 else rng.integers(0, 2)):                       # one or two cracks off a big one. More, and they were spiders
            a, L = rng.uniform(0, 6.28), r * rng.uniform(1.6, 2.6)
            p, q = np.array([x + r * .9 * math.cos(a), z + r * .9 * math.sin(a)]), []
            for _ in range(8):
                q.append(p.copy())
                a += rng.normal(0, .55)
                p = p + L / 8 * np.array([math.cos(a), math.sin(a)])
            _line(b, l, q, .030, .006)
    rim = np.clip(nd.gaussian_filter((deep > .02).astype(np.float32), 5) * 2, 0, 1) * (deep <= .02)
    b.put('raised', rim * .55)                                                             # the burst lip round each
    b.put('cut', np.clip(np.maximum(deep, F(l) * .9), 0, 1)), b.put('ground', np.clip(deep * .55, 0, 1))


def countdown(b, n='3', c=(0, 0), r=1.5, into='inlay'):
    """The film before the film: two rings, a cross, a number, and the hand halfway round."""
    m = _new(b)
    _dot(b, m, c, r, line=.075), _dot(b, m, c, r * .84, line=.045)
    _line(b, m, [(-1.95, c[1]), (1.95, c[1])], .035), _line(b, m, [(c[0], -1.95), (c[0], 1.95)], .035)
    yy, xx = np.mgrid[0:b.h, 0:b.w].astype(np.float32)
    a = np.degrees(np.arctan2(xx / b.k + b.x0 - c[0], yy / b.k + b.z0 - c[1])) % 360
    b.put(into, np.maximum(np.where(a < 130, .42, 0).astype(np.float32), F(m)))
    q = _new(b)
    _dot(b, q, c, r * .60)
    keep = b.inlay * (1 - F(q))
    b.inlay[:] = 0
    b.words(n, c, 1.30, into, kind='plain')
    b.inlay[:] = np.maximum(b.inlay, keep + F(q) * 0)
    rng = np.random.default_rng(4)
    s = _new(b)
    for _ in range(9):                                                                     # scratches in it, and a hair
        x = rng.uniform(-1.8, 1.8)
        _line(b, s, S((x, 1.9), (x + rng.uniform(-.05, .05), 0), (x + rng.uniform(-.05, .05), -1.9)), .014)
    _line(b, s, S((-1.55, -1.1), (-1.2, -1.3), (-1.3, -1.6), (-.95, -1.55)), .022)
    b.put(into, F(s) * .7)


def saucer_plan(b, into='inlay'):
    """The thing in the last hangar, from the side and from above, with its sizes on it."""
    m, t = _new(b), .034
    P = S((-1.55, .78), (-.95, .98), (-.52, 1.04), (-.40, 1.30), (0, 1.42), (.40, 1.30), (.52, 1.04), (.95, .98), (1.55, .78))
    _line(b, m, P, t), _line(b, m, S((-1.55, .78), (-.9, .60), (0, .55), (.9, .60), (1.55, .78)), t), _line(b, m, [(-1.55, .78), (1.55, .78)], .020), _line(b, m, [(-.52, 1.04), (.52, 1.04)], .020)
    for x in (-.62, 0, .62):
        _line(b, m, _arc((x, .57), .10, 180, 360, 20), t)
    for x in (-.26, 0, .26):
        _dot(b, m, (x, 1.18), .055, line=.022)
    c = (0, -.84)
    for r, w in ((.92, t), (.85, .018), (.42, t), (.16, .024)):
        _dot(b, m, c, r, line=w)
    for k in range(12):
        u = _in(c, 1.0, 30 * k)
        _line(b, m, [u(.42, 0), u(.90, 0)], .018), _dot(b, m, u(.72, .19), .045, line=.018)
    for k in range(3):
        _dot(b, m, _in(c, 1.0, 120 * k + 90)(.62, 0), .13, line=.022)
    for z0, z1, x in ((.78, .20, -1.55), (.78, .20, 1.55)):
        _line(b, m, [(x, z0), (x, z1 + .02)], .014)
    _line(b, m, [(-1.55, .27), (-.36, .27)], .016), _line(b, m, [(.36, .27), (1.55, .27)], .016)
    for s in (1, -1):
        _poly(b, m, [(s * 1.55, .27), (s * 1.40, .305), (s * 1.40, .235)])
    _line(b, m, [(1.10, -1.72), (1.85, -1.72), (1.85, -1.30), (1.10, -1.30), (1.10, -1.72)], .022), _line(b, m, [(1.10, -1.51), (1.85, -1.51)], .016)
    b.put(into, F(m)), b.words('21 M', (0, .27), .15, into, kind='plain'), b.words('V 7', (1.47, -1.40), .12, into, kind='plain'), b.words('1:50', (1.47, -1.62), .11, into, kind='plain')
    b.words('GEHEIM', (-1.36, -1.66), .12, into, kind='plain', turn=12)


BLACK, CREAM, SOUL = (.012, .012, .013), (.80, .77, .68), (.006, .56, .33)
_f, _p = dict(proud='own'), lambda *c: dict(paint=True, gold=c)
SHEET = dict(mine_skull=(lambda b: mine_skull(b, (0, .22), 1.55), 'minen_red', 0, _p(*CREAM)), street_plate=(lambda b: street_plate(b), 'street_blue', 0, _p(*CREAM)), soul_wheel=(lambda b: soul_wheel(b, (0, 0), 1.60), 'agony_steel', 0, dict(paint=True, gold=(.030, .74, .45), wake=(.02, 1.0, .5))),
             xray=(lambda b: xray(b), 'xray_film', 0, _p(.50, .80, .86)), radar=(lambda b: radar(b, (0, 0), 1.72), 'xray_film', 0, dict(paint=True, gold=(.18, .80, .22), wake=(.2, 1.0, .2))), safe_dial=(lambda b: safe_dial(b, (0, 0), 1.80), 'works_grey', 0, dict(proud='own', paint=True, gold=(.76, .74, .66), stand=.07)),
             heat_rows=(lambda b: heat_rows(b), 'works_grey', 0, dict(proud='own', paint=True, gold=(.85, .065, .018), wake=(1.0, .12, .02), stand=.08)), watch_eye=(lambda b: watch_eye(b, (0, 0), 1.85), 'mask_rubber', 0, _p(.78, .74, .52)), target=(lambda b: target(b, (0, 0), 1.72), 'news_paper', 0, _p(*BLACK)),
             battle_chalk=(lambda b: battle_chalk(b), 'slate_board', 0, _p(.74, .75, .72)), crate_stencil=(lambda b: crate_stencil(b) and None, 'crate_green', 0, _p(.70, .66, .52)), dead_hands=(lambda b: dead_hands(b), 'board_concrete', 0, dict(paint=True, gold=SOUL, wake=(.02, 1.0, .5))),
             maze_hatch=(lambda b: maze_hatch(b), 'moon_hull', 0, dict(proud='own', paint=True, gold=(.30, .95, .22), wake=(.2, 1.0, .1), stand=.08)), shell_hits=(lambda b: shell_hits(b), 'board_concrete', 0, dict(ground=(.075, .068, .058), stand=.14)), countdown=(lambda b: countdown(b), 'news_paper', 0, _p(.030, .028, .026)),
             saucer_plan=(lambda b: saucer_plan(b), 'blue_print', 0, _p(.74, .82, .90)))
