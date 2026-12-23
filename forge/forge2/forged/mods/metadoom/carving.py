"""What MetaDoom has on its walls, crates, menus and collars. Drawn new; docs/mods/metadoom/KIT.md says which picture each came from.

It is a museum of itself, so the first thing here is the card that goes beside a thing: what it is, and from what year."""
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


def arc(c, r, a, e, n=40):
    return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(math.radians(a), math.radians(e), n)]


def placard(b, c=(0, 0), r=1.75, name='SHOTGUN', year='1993', lines=4):
    """The card beside the exhibit."""
    u = _in(c, r)
    out = [u(-1, -.72), u(1, -.72), u(1, .72), u(-1, .72)]
    d = b.inside(out)
    b.put('raised', ((d > 0) & (d < r * .05)).astype(np.float32)), b.put('raised', (d > r * .10).astype(np.float32) * .7)
    b.words(name, u(0, .40), r * .20, 'cut', kind='plain', track=.02), b.words('EST. ' + year, u(0, .10), r * .13, 'cut', kind='mono', track=.02)
    rng = np.random.default_rng(3)
    for k in range(lines):
        x = -.76
        while x < .74:
            w = min(rng.uniform(.05, .20), .78 - x)
            b.lines([u(x, -.14 - k * .125), u(x + w, -.14 - k * .125)], r * .032)
            x += w + .055
    for s in (1, -1):
        m = _new(b)
        _dot(b, m, u(s * .90, .62), r * .035)
        b.put('cut', m.astype(np.float32) / 255)


def circle(b, c=(0, 0), r=1.75, into='inlay', seed=4):
    """The circle behind its menus: rings, a star that does not close, arcs from other circles, and marks round the edge that mean nothing."""
    rng, m = np.random.default_rng(seed), _new(b)
    for q, w in ((.98, .022), (.80, .030), (.76, .010), (.40, .018)):
        _dot(b, m, c, r * q, line=r * w)
    P = [(c[0] + r * .78 * math.sin(TAU * k * 3 / 7), c[1] + r * .78 * math.cos(TAU * k * 3 / 7)) for k in range(8)]
    for a, e in zip(P, P[1:]):
        _line(b, m, [a, e], r * .024)
    for k in range(7):
        a = TAU * (k + .5) / 7
        q = (c[0] + r * .58 * math.sin(a), c[1] + r * .58 * math.cos(a))
        _line(b, m, arc(q, r * .17, 40 - math.degrees(a), 320 - math.degrees(a), 30), r * .014)
    for k in range(28):                                        # the ring of marks
        a = TAU * k / 28
        f = lambda x, y: (c[0] + r * ((.89 + y) * math.sin(a) + x * math.cos(a)), c[1] + r * ((.89 + y) * math.cos(a) - x * math.sin(a)))
        pick = rng.integers(0, 5)
        L = [[(-.03, -.04), (-.03, .04), (.03, .0), (-.03, -.01)], [(0, -.045), (0, .045)], [(-.035, .03), (0, -.04), (.035, .03)], [(-.03, -.04), (.03, .04), (.03, -.04), (-.03, .04)], [(-.03, .0), (.03, .0), (.03, .04)]][pick]
        for p, q in zip(L, L[1:]):
            _line(b, m, [f(*p), f(*q)], r * .014)
    for _ in range(26):                                        # and it is chalk
        _dot(b, m, c + r * rng.normal(0, .45, 2), r * rng.uniform(.010, .030), 0)
    lay(b, m, into)


def beast(b, c=(0, 0), r=1.75, into='raised'):
    """The thing that guards its three strange keys: a long fanged head, horns that fork, a star behind it."""
    m, l, u = _new(b), _new(b), _in(c, r)
    st = _new(b)
    _dot(b, st, u(0, -.12), r * .62, line=r * .06)
    P = [u(.62 * math.sin(math.pi + TAU * k * 2 / 5) * 1.5, -.12 + .62 * math.cos(math.pi + TAU * k * 2 / 5) * 1.32) for k in range(6)]
    for a, e in zip(P, P[1:]):
        _line(b, st, [a, e], r * .055)
    for s in (1, -1):
        H = S(u(s * .20, .22), u(s * .50, .40), u(s * .60, .72), u(s * .42, 1.0))
        _line(b, m, H, np.linspace(r * .20, r * .02, len(H)))
        for i, q, w in ((10, (.86, .52), .10), (17, (.84, .84), .08)):
            T = S(H[i], (H[i] + u(s * q[0], q[1])) / 2 + (0, -.03 * r), u(s * q[0], q[1]))
            _line(b, m, T, np.linspace(r * w, r * .012, len(T)))
        _poly(b, m, [u(s * .22, .16), u(s * .62, .24), u(s * .30, -.06)])
    _poly(b, m, C(u(0, .36), u(-.26, .28), u(-.36, .04), u(-.24, -.24), u(-.26, -.62), u(0, -.80), u(.26, -.62), u(.24, -.24), u(.36, .04), u(.26, .28)))
    for s in (1, -1):
        _poly(b, m, [u(s * .08, .02), u(s * .30, .16), u(s * .22, -.02)], 0)
        _line(b, l, S(u(s * .05, .30), u(s * .09, .05), u(s * .06, -.26)), r * .026), _line(b, l, S(u(s * .32, .0), u(s * .20, -.16), u(s * .22, -.40)), r * .024)
        _poly(b, m, C(u(s * .03, -.30), u(s * .11, -.27), u(s * .09, -.37)), 0)
    _poly(b, m, [u(-.20, -.44), u(.20, -.44), u(.18, -.62), u(0, -.70), u(-.18, -.62)], 0)
    for x, h in ((-.16, .16), (-.055, .09), (.055, .09), (.16, .16)):
        _poly(b, m, [u(x - .045, -.43), u(x + .045, -.43), u(x, -.43 - h)]), _poly(b, m, [u(x * .8 - .035, -.68), u(x * .8 + .035, -.68), u(x * .8, -.60)])
    big = _new(b)
    _line(b, big, [u(0, .1), u(0, -.6)], r * .82)
    st = np.minimum(st, 255 - big)
    a = lay(b, np.maximum(m, st), into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def bent_eye(b, c=(0, 0), r=1.75, into='raised'):
    """An eye in three wires somebody bent by hand. One end was never cut off."""
    m, i, u = _new(b), _new(b), _in(c, r)
    A, B_, D = (-.62, .74), (.98, .02), (-.52, -.90)
    for P in (S(u(-.98, .96), u(-.55, .72), u(.30, .46), u(*B_)), S(u(*B_), u(.30, -.36), u(-.30, -.70), u(*D)), S(u(-.40, -.98), u(-.58, -.35), u(-.72, .30), u(-.60, .92))):
        _line(b, m, P, r * .085)
    _line(b, m, C(u(-.40, .80), u(.30, .82), u(.78, .34), u(.72, -.42), u(.20, -.80), u(-.46, -.66), u(-.70, -.05)), r * .07)
    _poly(b, i, C(u(-.50, .02), u(-.18, .26), u(.20, .26), u(.52, .0), u(.20, -.22), u(-.18, -.22)))
    _dot(b, i, u(.02, .02), r * .20, 0), _dot(b, i, u(.02, .02), r * .15), _line(b, i, [u(.02, .13), u(.02, -.09)], r * .065, on=0)
    lay(b, m, into), b.put('inlay', i.astype(np.float32) / 255)


def collar(b, xr, z, tall, into='raised', seed=2):
    """The strap of the dog collar: stitching, and runes some owner sewed on between."""
    rng, m = np.random.default_rng(seed), _new(b)
    for q in (.08, .92):
        for x in np.arange(xr[0] + .05, xr[1] - .10, tall * .16):
            _line(b, m, [(x, z + q * tall), (x + tall * .10, z + q * tall)], tall * .05)
    R = [[(.0, 0), (.0, 1), (.5, .72), (.0, .45)], [(0, 0), (0, 1), (.5, .5), (.5, 0)], [(.25, 0), (.25, 1), None, (0, .7), (.5, .3)], [(0, 1), (0, 0), None, (.5, 1), (.5, 0), None, (0, .62), (.5, .38)], [(0, 0), (.5, 1), None, (0, 1), (.5, 0)], [(.25, 0), (.25, .5), (0, 1), None, (.25, .5), (.5, 1)], [(.5, 0), (0, .3), (.5, .7), (0, 1)]]
    x = xr[0] + .15
    while x < xr[1] - tall * .35:
        g = R[rng.integers(0, len(R))]
        for p, q in zip(g, g[1:]):
            if p and q:
                _line(b, m, [(x + p[0] * tall * .55, z + tall * (.22 + p[1] * .56)), (x + q[0] * tall * .55, z + tall * (.22 + q[1] * .56))], tall * .085)
        x += tall * .55
    return lay(b, m, into)


def cords(b, xr, zr, n=9, into='raised', seed=5):
    """Sinew under tension: it crosses, parts and joins again."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    x = np.linspace(xr[0], xr[1], 60)
    h = zr[1] - zr[0]
    for k in range(n):
        z0 = zr[0] + h * (k + .5) / n
        p, a, f = rng.uniform(0, 6), h / n * rng.uniform(.4, .95), rng.uniform(1.1, 2.0)
        z = np.clip(z0 + a * np.sin(f * x + p) + .3 * a * np.sin(3 * x + 2 * p), zr[0], zr[1])
        w = h / n * (.62 + .30 * np.sin(1.7 * x + p * 2))
        _line(b, m, np.c_[x, z], w), _line(b, l, np.c_[x, z + w * .2], w * .10)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def readout(b, c=(0, 0), r=1.75, left=5):
    """The assault rifle's little screen: one fat round and how much of it is left; under it the micro-missiles still in their rack."""
    i, m, u = _new(b), _new(b), _in(c, r)
    P = [u(-.98, .62), u(-.90, .72), u(.90, .72), u(.98, .62), u(.98, -.62), u(.90, -.72), u(-.90, -.72), u(-.98, -.62)]
    for a, e in zip(P, P[1:] + P[:1]):
        _line(b, m, [a, e], r * .07)
    B_ = [u(-.80, .10), u(-.80, .52), u(.40, .52)] + [u(q[0], q[1]) for q in S((.40, .52), (.68, .47), (.82, .31), (.68, .15), (.40, .10))] + [u(-.80, .10)]
    for a, e in zip(B_, B_[1:]):
        _line(b, i, [a, e], r * .035)
    for k in range(left):
        _poly(b, i, box((u(-.72 + k * .17, 0)[0], u(-.60 + k * .17, 0)[0]), (u(0, .18)[1], u(0, .44)[1])))
    for k in range(7):
        x, on = -.75 + k * .25, k < 4
        Q = [u(x - .06, -.52), u(x + .06, -.52), u(x + .06, -.24), u(x, -.12), u(x - .06, -.24)]
        _poly(b, i, Q) if on else [_line(b, i, [a, e], r * .020) for a, e in zip(Q, Q[1:] + Q[:1])]
    lay(b, m, 'raised'), b.put('inlay', i.astype(np.float32) / 255)


def ring_eye(b, c=(0, 0), r=1.75):
    """What looks back out of the other helmet: a square ring in a round one, and the three claws that hold it."""
    m, i, u = _new(b), _new(b), _in(c, r)
    for q, w in ((.95, .08), (.62, .13)):
        _dot(b, m, c, r * q, line=r * w)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        f = lambda x, y: u(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
        _poly(b, m, [f(.98, .22), f(.98, -.22), f(.40, -.10), f(.40, .10)]), _line(b, m, [f(.60, 0), f(.90, 0)], r * .05, on=0)
    for a, e in zip(box((-.26, .26), (-.20, .20)), box((-.26, .26), (-.20, .20))[1:] + box((-.26, .26), (-.20, .20))[:1]):
        _line(b, i, [u(*a), u(*e)], r * .10)
    _line(b, i, [u(-.09, 0), u(.09, 0)], r * .07)
    lay(b, m, 'raised'), b.put('inlay', i.astype(np.float32) / 255)


def timber(b, c=(0, 0), r=1.75, into='inlay'):
    """The saws were sent to Mars by mistake. The warning on them still says what they are for."""
    u, m = _in(c, r), _new(b)
    T = [u(0, .98), u(.86, -.46), u(-.86, -.46)]
    for a, e in zip(T, T[1:] + T[:1]):
        _line(b, m, [a, e], r * .11)
    _poly(b, m, [u(-.07, -.28), u(.07, -.28), u(.07, .02), u(-.07, .02)])                                            # a tree
    for k in range(3):
        _poly(b, m, [u(-.30 + .07 * k, -.10 + .20 * k), u(.30 - .07 * k, -.10 + .20 * k), u(0, .26 + .17 * k)])
    b.put(into, m.astype(np.float32) / 255), b.words('TIMBER', u(0, -.68), r * .20, into, kind='plain'), b.words('ONLY', u(0, -.93), r * .13, into, kind='plain', track=.12)


def disk(b, c=(0, 0), r=1.75):
    """A floppy disk. It should not work on a gun. It does."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, [u(-.86, -.90), u(.86, -.90), u(.86, .66), u(.62, .90), u(-.86, .90)])
    for x0, x1, z0, z1 in ((-.52, .46, .34, .90), (-.66, .66, -.90, -.02)):
        P = box((x0, x1), (z0, z1))
        for a, e in zip(P, P[1:] + P[:1]):
            _line(b, l, [u(*a), u(*e)], r * .035)
    _poly(b, m, [u(.12, .42), u(.32, .42), u(.32, .82), u(.12, .82)], 0)
    for k in range(4):
        _line(b, l, [u(-.56, -.16 - k * .19), u(.56 - (.5 if k == 3 else 0), -.16 - k * .19)], r * .018)
    for s in (1, -1):
        _poly(b, m, box((u(s * .74 - .05, 0)[0], u(s * .74 + .05, 0)[0]), (u(0, -.82)[1], u(0, -.72)[1])), 0)
    a = lay(b, m, 'raised')
    b.put('cut', l.astype(np.float32) / 255 * a), b.words('CHEAT', u(0, -.33), r * .20, 'inlay', turn=-7, kind='plain')


def niche(b, c=(0, 0), r=1.75, into='raised'):
    """The golden case the water pistol is kept in: a pointed arch, twisted columns, a cross on top, a star of light inside."""
    m, i, u = _new(b), _new(b), _in(c, r)
    A = [u(-.56, -.86)] + [u(-.56, .20)] + S(u(-.56, .20), u(-.36, .52), u(0, .78)).tolist() + S(u(0, .78), u(.36, .52), u(.56, .20)).tolist() + [u(.56, -.86)]
    _line(b, m, np.array(A), r * .07), _line(b, m, [u(-.72, -.90), u(.72, -.90)], r * .13), _line(b, m, [u(-.64, -.74), u(.64, -.74)], r * .05)
    _line(b, m, S(u(-.74, .18), u(-.46, .62), u(0, .94)), r * .05), _line(b, m, S(u(.74, .18), u(.46, .62), u(0, .94)), r * .05)
    _line(b, m, [u(0, .84), u(0, 1.02)], r * .06), _line(b, m, [u(-.09, .95), u(.09, .95)], r * .05)
    for s in (1, -1):
        for k in range(9):
            _line(b, m, [u(s * .69, -.66 + k * .10), u(s * .79, -.60 + k * .10)], r * .055)
        for k in range(4):
            q = S(u(s * .74, .18), u(s * .46, .62), u(0, .94))[6 + k * 4]
            _dot(b, m, q + np.array([s * .05, .05]) * r, r * .045)
    for k in range(8):
        a = TAU * k / 8
        _poly(b, i, [u(.05 * math.cos(a + .8), -.02 + .05 * math.sin(a + .8)), u((.42 if k % 2 == 0 else .20) * math.cos(a), -.02 + (.42 if k % 2 == 0 else .20) * math.sin(a)), u(.05 * math.cos(a - .8), -.02 + .05 * math.sin(a - .8))])
    lay(b, m, into), b.put('inlay', i.astype(np.float32) / 255)


_f = dict(proud='own')
W = (-1.8, 1.8)
CHALK, YELLOW, RED, CYAN = (.70, .66, .58), (.86, .56, .03), (.55, .02, .012), (.06, .60, .95)
# name: (how it is drawn, what on, blood 0, how it is cut)
SHEET = dict(placard=(placard, 'altar_gold', 0, dict(proud=(1.0, .80, .40), polish=.9, ground=(.012, .005, .002))), circle=(circle, 'mars_steel', 0, dict(paint=True, gold=CHALK)), beast=(beast, 'soul_plate', 0, dict(proud=(.86, .50, .24), polish=1.0)), bent_eye=(bent_eye, 'withered', 0, dict(proud=(.80, .36, .08), wake=(1.0, .10, .01), gold=(1.0, .16, .02))),
             collar=((lambda b: (collar(b, W, .12, 1.25), collar(b, W, -1.37, 1.25, seed=9))), 'toy_plastic', 0, dict(proud=(.02, .02, .02), polish=.9)), cords=((lambda b: cords(b, W, (-1.6, 1.6))), 'sinew', 0, _f), readout=(readout, 'mars_steel', 0, dict(wake=CYAN, gold=CYAN)), ring_eye=(ring_eye, 'rail_chrome', 0, dict(proud=(.96, .97, 1.0), polish=1.0, wake=CYAN, gold=CYAN)),
             timber=(timber, 'base_olive', 0, dict(paint=True, gold=YELLOW)), disk=(disk, 'mars_steel', 0, dict(proud=(.24, .27, .29), polish=1.0, paint=True, gold=RED)), niche=(niche, 'altar_gold', 0, dict(proud=(1.0, .82, .42), polish=1.0, ground=(.03, .012, .004), paint=True, gold=(.25, .85, .95))))
