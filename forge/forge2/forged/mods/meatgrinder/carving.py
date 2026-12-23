"""What Meatgrinder leaves on things. The mod has no signs of its own, only splashes; the rest here is a butcher's: what he paints on his wall, chalks on his board and stamps on what he sells.
Drawn new; docs/mods/meatgrinder/KIT.md says what each is for."""
import math

import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay  # noqa: F401
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
TAU = 2 * math.pi


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def speckle(b, at=(0, 0), r=1.6, seed=3, n=1500, lean=(-.2, -.3), into='inlay', dot=.032):
    """Its splash: square specks by the hundred, dense at one side, a few long ones going the way it went."""
    rng, m = np.random.default_rng(seed), _new(b)
    c = np.asarray(at, float) + np.asarray(lean) * r
    for _ in range(n):
        q = r * abs(rng.normal(0, .46)) ** 1.15
        a = rng.uniform(0, TAU)
        p = c + (q * math.cos(a) * 1.1 - lean[0] * q * .9, q * math.sin(a) - lean[1] * q * .9)
        s = dot * rng.choice((1, 1, 1, 2, 3), p=(.35, .25, .15, .17, .08))
        L = s * (1 if rng.random() < .8 else rng.uniform(2, 4))
        p = np.round(p / dot) * dot
        _poly(b, m, box((p[0], p[0] + L), (p[1], p[1] + s)))
    b.put(into, m.astype(np.float32) / 255)


def drips(b, xr, z, long, n=7, seed=5, into='inlay'):
    """What the ceiling does afterwards. Each run stops, thinks, and goes on a little to one side."""
    rng, m = np.random.default_rng(seed), _new(b)
    for k in range(n):
        x, y, w = rng.uniform(*xr), z, rng.uniform(.07, .16)
        _line(b, m, [(x - w * 1.6, z), (x + w * 1.6, z)], w * 1.3)
        end = z - long * rng.uniform(.35, 1)
        while y > end:
            q = rng.uniform(.18, .55)
            _line(b, m, [(x, y), (x, y - q)], w, w * .85)
            y -= q
            d = rng.choice((-1, 0, 1)) * w * .7
            _line(b, m, [(x, y), (x + d, y - w * .3)], w * .85)
            x += d
            w *= .93
        _dot(b, m, (x, y), w * .75)
    _line(b, m, [(xr[0] - .1, z + .02), (xr[1] + .1, z + .02)], .16)
    b.put(into, m.astype(np.float32) / 255)


def dragged(b, xr, z, wide, seed=6, into='inlay'):
    """Somebody was taken that way."""
    rng, m = np.random.default_rng(seed), _new(b)
    for _ in range(46):
        q = rng.normal(0, .24)
        a, e = sorted(rng.uniform(*xr, 2))
        x = np.linspace(a, max(e, a + .4), 16)
        o = .10 * wide * np.sin(1.5 * x + .6)
        _line(b, m, np.c_[x, z + q * wide + o], np.linspace(.09, .012, 16) * rng.uniform(.5, 1.3))
    for s in (-.30, .30):                                      # and he had heels
        x = np.linspace(xr[0], xr[1], 50)
        _line(b, m, np.c_[x, z + s * wide + .10 * wide * np.sin(1.5 * x + .6)], np.interp(x, [xr[0], xr[1]], [.17, .05]))
    b.put(into, m.astype(np.float32) / 255)


def cuts(b, c=(0, 0), r=1.75, into='inlay'):
    """The butcher's chart of something with claws: where each joint comes off, and what it is worth."""
    m, l, u = _new(b), _new(b), _in(c, r)
    body = C(u(-.30, .62), u(-.52, .60), u(-.74, .36), u(-.95, -.02), u(-.90, -.22), u(-.76, -.10), u(-.58, .16), u(-.50, .22), u(-.46, -.18), u(-.56, -.50), u(-.52, -.88), u(-.60, -.98), u(-.24, -.98), u(-.24, -.62), u(-.08, -.32),
             u(.08, -.32), u(.24, -.62), u(.24, -.98), u(.60, -.98), u(.52, -.88), u(.56, -.50), u(.46, -.18), u(.50, .22), u(.58, .16), u(.76, -.10), u(.90, -.22), u(.95, -.02), u(.74, .36), u(.52, .60), u(.30, .62), u(.22, .84), u(.10, .99), u(-.10, .99), u(-.22, .84))
    _poly(b, m, body)
    for s in (1, -1):
        _poly(b, m, [u(s * .16, .92), u(s * .32, 1.04), u(s * .22, .80)])
    for P in ([(-.30, .60), (0, .52), (.30, .60)], [(-.56, .52), (-.42, .20)], [(.56, .52), (.42, .20)], [(-.50, .18), (0, .10), (.50, .18)], [(0, .50), (0, -.30)], [(-.50, -.18), (0, -.12), (.50, -.18)], [(-.56, -.52), (-.24, -.50)], [(.56, -.52), (.24, -.50)], [(-.82, .22), (-.68, .08)], [(.82, .22), (.68, .08)]):
        q = S(*[u(*p) for p in P]) if len(P) > 2 else np.linspace(u(*P[0]), u(*P[1]), 21)
        for k in range(0, len(q) - 1, 4):
            _line(b, l, q[k:k + 3], r * .030)
    t = _new(b)
    m2 = np.minimum(m, 255 - l)
    b.put(into, m2.astype(np.float32) / 255)
    from ...kit.ornament import Board
    q = Board((b.x0, b.x1), (b.z0, b.z1), b.k)
    for k, (x, z) in enumerate(((0, .74), (-.22, .34), (.22, .34), (-.24, -.03), (.24, -.03), (-.36, -.34), (.36, -.34), (-.38, -.72), (.38, -.72))):
        q.words(str(k + 1), u(x, z), r * .125, 'inlay', kind='plain')
    b.inlay = np.clip(b.inlay - q.inlay, 0, 1)
    return t


def stamped(b, text=('INSPECTED', 'NOT PASSED'), c=(0, 0), r=1.75, into='inlay'):
    """The round stamp on a side of something."""
    rng, m = np.random.default_rng(8), _new(b)
    for q, w in ((.96, .06), (.84, .02)):
        _dot(b, m, c, r * q, line=r * w)
    _line(b, m, [(c[0] - r * .80, c[1] + r * .24), (c[0] + r * .80, c[1] + r * .24)], r * .03), _line(b, m, [(c[0] - r * .80, c[1] - r * .24), (c[0] + r * .80, c[1] - r * .24)], r * .03)
    b.put(into, m.astype(np.float32) / 255)
    b.words(text[0], (c[0], c[1] + r * .46), r * .125, into, kind='plain'), b.words(text[1], c, r * .155, into, kind='plain'), b.words('No 9', (c[0], c[1] - r * .48), r * .17, into, kind='plain')
    import cv2
    n = cv2.resize(rng.random((max(4, b.h // 7), max(4, b.w // 7))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.put('ground', np.zeros_like(b.ground)), setattr(b, into, getattr(b, into) * np.clip((n - .13) * 6, .0, 1))      # ink does not take everywhere


def cleavers(b, c=(0, 0), r=1.75, into='raised'):
    """Two cleavers crossed."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        t = math.radians(48)
        f = lambda x, y: (c[0] + s * r * (x * math.cos(t) - y * math.sin(t)), c[1] + r * (x * math.sin(t) + y * math.cos(t)))
        g = _new(b)
        B = [f(-.10, .16), f(.92, .20), f(1.0, .10), f(.98, -.30), f(-.06, -.26), f(-.12, -.10)]
        _line(b, g, B + B[:1], r * .10)
        m = np.minimum(m, 255 - g)
        _poly(b, m, B), _dot(b, m, f(.84, .06), r * .07, 0), _line(b, l, [f(-.02, -.19), f(.94, -.22)], r * .022)
        H = [f(-1.02, .10), f(-.98, -.10), f(-.12, -.07), f(-.12, .10)]
        _line(b, g, H + H[:1], r * .08)
        _poly(b, m, H)
        for q in (-.82, -.55, -.28):
            _dot(b, l, f(q, .01), r * .032)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def tally(b, xr, z, tall, n=17, seed=2, into='cut'):
    """He keeps count. In fives."""
    rng, m = np.random.default_rng(seed), _new(b)
    s = (xr[1] - xr[0]) / (n / 5 * 6)
    x = xr[0] + s * .6
    for k in range(n):
        if k % 5 == 4:
            _line(b, m, [(x - s * 4.6, z + tall * .22), (x - s * .4, z + tall * .80)], tall * .075, tall * .03)
            x += s
        else:
            o = rng.uniform(-.05, .05, 4)
            _line(b, m, [(x + o[0], z + tall * (.03 + o[1])), (x + o[2], z + tall * (.97 + o[3]))], tall * .07, tall * .035)
            x += s
    b.put(into, m.astype(np.float32) / 255)


def sawteeth(b, xr, z, tall, into='raised'):
    """A bar of teeth, raked."""
    m = _new(b)
    n = max(4, int((xr[1] - xr[0]) / (tall * .62)))
    s = (xr[1] - xr[0]) / n
    _poly(b, m, box(xr, (z, z + tall * .42)))
    for k in range(n):
        x = xr[0] + k * s
        _poly(b, m, [(x, z + tall * .40), (x + s * .20, z + tall * .98), (x + s * .42, z + tall * 1.0), (x + s * .98, z + tall * .40)])
        _dot(b, m, (x + s * .5, z + tall * .20), tall * .07, 0)
    return lay(b, m, into)


def brass_row(b, xr, z, tall, seed=4, into='raised'):
    """Cartridges in a row, and where some are missing."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    n = max(3, int((xr[1] - xr[0]) / (tall * .30)))
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        x = xr[0] + (k + .5) * s
        w = s * .40
        if rng.random() < .16:
            for q in (0, .14):                                 # an empty loop: the row's own outline, twice round the bottom
                _line(b, m, [(x - w, z + (.62 - q) * tall), (x - w, z + q * tall), (x + w, z + q * tall), (x + w, z + (.62 - q) * tall)], tall * .018)
            continue
        _poly(b, m, [(x - w, z), (x + w, z), (x + w, z + .62 * tall), (x + w * .72, z + .68 * tall)] + spline([(x + w * .72, z + .68 * tall), (x + w * .60, z + .88 * tall), (x, z + tall), (x - w * .60, z + .88 * tall), (x - w * .72, z + .68 * tall)], 6).tolist() + [(x - w, z + .62 * tall)])
        _line(b, l, [(x - w, z + .09 * tall), (x + w, z + .09 * tall)], tall * .025), _line(b, l, [(x - w * .8, z + .66 * tall), (x + w * .8, z + .66 * tall)], tall * .02)
    b.put(into, m.astype(np.float32) / 255), b.put('cut', l.astype(np.float32) / 255)


def holes(b, P=((-.8, .7, .34), (.75, .35, .42), (-.25, -.75, .38)), into='cut'):
    """Shot through: petals bent back round each."""
    m, e = _new(b), _new(b)
    for i, (x, z, r) in enumerate(P):
        rng = np.random.default_rng(i)
        n = 7
        for k in range(n):
            a = TAU * (k + rng.uniform(-.2, .2)) / n
            f = lambda q, d: (x + r * q * math.cos(a + d), z + r * q * math.sin(a + d))
            _poly(b, e, [f(1.0, -.36), f(rng.uniform(1.35, 1.75), rng.uniform(-.1, .1)), f(1.0, .36)])
            _line(b, m, [f(.9, .45), f(rng.uniform(1.4, 2.2), .45 + rng.uniform(-.1, .1))], r * .10, r * .01)
        _dot(b, e, (x, z), r * 1.02), _dot(b, m, (x, z), r * .82)
    b.put('raised', e.astype(np.float32) / 255), b.put(into, m.astype(np.float32) / 255)


def careful(b, c=(0, 0), r=1.75, into='inlay'):
    """The plate on the hopper."""
    m, e, k = _new(b), _new(b), _new(b)
    u = _in(c, r)
    P = box((c[0] - r, c[0] + r), (c[1] - r * .92, c[1] + r * .92))
    _poly(b, m, P)
    for s in (1, -1):                                          # two rollers with teeth, turning in, and four fingers on their way down between them
        _dot(b, k, u(s * .52, -.03), r * .29), _dot(b, k, u(s * .52, -.03), r * .20, 0)
        for i in range(12):
            a = TAU * i / 12
            _line(b, k, [u(s * .52 + .27 * math.cos(a), -.03 + .27 * math.sin(a)), u(s * .52 + .35 * math.cos(a), -.03 + .35 * math.sin(a))], r * .055, r * .03)
        A = [u(s * .52 + .11 * math.cos(q), -.03 + .11 * math.sin(q)) for q in np.linspace(math.pi / 2 - s * 2.2, math.pi / 2 + s * 1.4, 14)]
        _line(b, k, A, r * .045), _poly(b, k, [A[-1] + r * np.array([-s * .10, .02]), A[-1] + r * np.array([s * .08, .03]), A[-1] + r * np.array([-s * .01, -.13])])
    _poly(b, k, [u(-.17, .50), u(-.19, .70), u(-.13, .88), u(.13, .88), u(.19, .70), u(.17, .50)])
    for i, t in enumerate((.20, .06, .10, .24)):
        _line(b, k, [u(-.135 + i * .09, .54), u(-.120 + i * .08, t)], r * .076, r * .066)
    _line(b, k, [u(.15, .66), u(.30, .56), u(.33, .44)], r * .085, r * .07)
    from ...kit.ornament import Board
    q = Board((b.x0, b.x1), (b.z0, b.z1), b.k)
    q.words('MIND YOUR', u(0, -.50), r * .20, 'inlay', kind='plain'), q.words('FINGERS', u(0, -.77), r * .20, 'inlay', kind='plain')
    b.put(into, np.clip(m.astype(np.float32) / 255 - np.maximum(q.inlay, k.astype(np.float32) / 255), 0, 1))
    for a, d in zip(P, P[1:] + P[:1]):
        _line(b, e, [a, d], r * .05)
    b.put('raised', e.astype(np.float32) / 255)


RED, BLUE, GREEN, CHALK, YEL, INK = (.40, .005, .004), (.006, .02, .55), (.035, .22, .012), (.78, .75, .68), (.84, .54, .03), (.035, .02, .16)
W = (-1.75, 1.75)
pt = lambda c: dict(paint=True, gold=c)
_f = dict(proud='own')
# name: (how it is drawn, what on, spatter 0..1 (its own, not blood's), how it is cut)
SHEET = dict(speckle=(speckle, 'tinned', 0, pt(RED)), speckle_blue=((lambda b: speckle(b, seed=9, lean=(.25, .1))), 'tinned', 0, pt(BLUE)), drips=((lambda b: drips(b, (-1.6, 1.6), 1.7, 3.1)), 'grinder_black', 0, pt((.55, .010, .008))), dragged=((lambda b: dragged(b, W, 0, 2.6)), 'tinned', 0, pt(RED)),
             cuts=(cuts, 'grinder_black', 0, pt(CHALK)), stamped=(stamped, 'dead_skin', 0, pt(INK)), cleavers=(cleavers, 'grinder_black', 0, dict(proud=(.70, .69, .67), polish=1.0)), tally=((lambda b: (tally(b, W, .2, 1.35, 13), tally(b, W, -1.55, 1.35, 9, 5))), 'sawn_bone', 0, dict(ground=(.05, .006, .003))),
             sawteeth=((lambda b: (sawteeth(b, W, .25, 1.25), sawteeth(b, W, -1.45, 1.25))), 'grinder_black', 0, dict(proud=(.66, .65, .63), polish=1.0)), brass_row=((lambda b: brass_row(b, W, -1.2, 2.5)), 'grinder_black', 0, dict(proud=(.86, .56, .18), polish=1.0)), holes=((lambda b: holes(b, into='inlay')), 'torn_steel', 0, dict(proud=(.70, .69, .66), polish=1.0, paint=True, gold=(.002, .002, .002))), careful=(careful, 'grinder_black', 0, pt(YEL)))
