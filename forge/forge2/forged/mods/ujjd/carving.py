"""What UJJD paints on its crates, hangs on its walls and draws on its chalkboards. Drawn new; docs/mods/ujjd/KIT.md says which picture each came from.

Its lettering is a brush's, fat and uneven: `brush(b, 'GOONS', ...)`."""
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


PEN = dict(A='.05,0 .3,.6 .5,1|.5,1 .7,.55 .98,.02|.2,.36 .8,.38', B='.1,0 .14,.5 .1,1|.1,1 .8,.94 .7,.58 .16,.54|.16,.54 1,.46 .9,.04 .1,0', C='.92,.86 .5,1 .08,.6 .2,.12 .6,.0 .95,.16', D='.12,0 .16,.5 .1,1|.1,1 .9,.86 .95,.3 .12,0', E='.9,.96 .14,.98|.14,.98 .14,.5 .1,.02|.14,.52 .72,.54|.1,.02 .95,.04', F='.95,.96 .14,.98|.14,.98 .16,.5 .1,0|.16,.52 .75,.55',
           G='.9,.86 .5,1 .08,.6 .2,.1 .6,.0 .92,.16 .92,.46|.92,.46 .55,.46', H='.1,0 .14,.5 .1,1|.9,0 .86,.5 .92,1|.14,.52 .86,.50', I='.5,0 .52,.5 .5,1|.2,.98 .8,.98|.2,.02 .8,.02', J='.3,.98 .95,.98|.68,.98 .70,.3 .45,.0 .1,.18', K='.12,0 .16,.5 .1,1|.9,1 .5,.6 .16,.46|.3,.54 .6,.3 .95,0', L='.14,1 .16,.5 .1,.04|.1,.04 .9,.02',
           M='.04,0 .12,.5 .18,1|.18,1 .5,.4|.5,.4 .82,1|.82,1 .88,.5 .98,0', N='.1,0 .14,.5 .12,1|.12,1 .5,.5 .88,.02|.88,.02 .86,.5 .92,1', O='.5,1 .08,.7 .12,.2 .5,0|.5,0 .92,.24 .9,.76 .5,1', P='.12,0 .16,.5 .1,1|.1,1 .95,.92 .85,.5 .16,.46', R='.12,0 .16,.5 .1,1|.1,1 .92,.92 .8,.54 .16,.48|.36,.48 .65,.25 .95,0',
           S='.88,.86 .5,1 .12,.78 .5,.52|.5,.52 .92,.30 .55,.0 .08,.14', T='.0,.96 .5,1 1,.96|.5,.98 .48,.5 .5,0', U='.1,1 .1,.3 .5,0 .88,.3 .9,1', V='.05,1 .3,.5 .5,0|.5,0 .72,.5 .95,1', W='0,1 .12,.4 .26,0|.26,0 .5,.62|.5,.62 .74,0|.74,0 .88,.4 1,1', X='.05,0 .5,.5 .95,1|.05,1 .5,.5 .95,0', Y='.05,1 .5,.5|.95,1 .5,.5|.5,.5 .48,.25 .5,0', Z='.1,.96 .92,.96|.92,.96 .5,.5 .08,.04|.08,.04 .95,.04')
PEN['!'] = '.5,1 .5,.6 .48,.34|.48,.05 .5,.02'
PEN[':'] = '.5,.72 .5,.70|.5,.18 .5,.16'
PEN['.'] = '.4,.05 .42,.03'
PEN['-'] = '.2,.5 .8,.5'
PEN['5'] = '.85,.97 .2,.96|.2,.96 .16,.6|.16,.6 .7,.64 .9,.32 .55,.0 .1,.12'
PEN['0'] = PEN['O']


def brush(b, text, at, tall, into='inlay', fat=.20, seed=3, m=None):
    rng, new = np.random.default_rng(seed), m is None
    m = _new(b) if new else m
    adv = {'I': .62, '!': .45, ':': .5, '.': .4, 'M': 1.1, 'W': 1.1, ' ': .5}
    w = sum(adv.get(c, .84) for c in text.upper()) - .12
    x = at[0] - w * tall * .80 / 2
    for ch in text.upper():
        k = .80 * tall
        o = np.array([0, rng.uniform(-.03, .03)]) * tall
        for s in PEN.get(ch, '').split('|') if ch in PEN else []:
            q = np.array([[float(v) for v in p.split(',')] for p in s.split(' ')])
            q = q * ((adv.get(ch, .84) - .16) * k, tall) + (x, at[1] - tall / 2) + o
            P = spline(q, 9) if len(q) > 2 else np.linspace(q[0], q[1], 9)
            _line(b, m, P, tall * fat * np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.95, 1.08, .86]))
        x += adv.get(ch, .84) * k
    if new:
        b.put(into, m.astype(np.float32) / 255)
    return m


def crate(b, words=('THIS', 'END', 'UP'), c=(0, 0), r=1.75, arrow=True):
    """One side of a crate: a frame of boards, and what it wants of you."""
    m, l = _new(b), _new(b)
    P = box((c[0] - r, c[0] + r), (c[1] - r, c[1] + r))
    for a, e in zip(P, P[1:] + P[:1]):
        _line(b, m, [a, e], r * .30)
    q = _new(b)
    _poly(b, q, P)
    m = np.minimum(m, q)
    for s in (1, -1):
        for t in (1, -1):
            _line(b, l, [(c[0] + s * r, c[1] + t * r), (c[0] + s * r * .85, c[1] + t * r * .85)], r * .02), _dot(b, l, (c[0] + s * r * .925, c[1] + t * r * .74), r * .03), _dot(b, l, (c[0] + s * r * .74, c[1] + t * r * .925), r * .03)
    lay(b, m, 'raised')
    b.put('cut', l.astype(np.float32) / 255)
    n, x = len(words), c[0] - (r * .20 if arrow else 0)
    k = _new(b)
    for i, w in enumerate(words):
        brush(b, w, (x, c[1] + r * .46 * (n - 1) / 2 - i * r * .46), r * min(.36, 1.7 / (len(w) * .78)), m=k, seed=i)
    if arrow:
        _line(b, k, [(c[0] + r * .56, c[1] - r * .52), (c[0] + r * .56, c[1] + r * .22)], r * .12), _poly(b, k, [(c[0] + r * .32, c[1] + r * .16), (c[0] + r * .80, c[1] + r * .16), (c[0] + r * .56, c[1] + r * .58)])
    b.put('inlay', k.astype(np.float32) / 255)


def target(b, m, c, r, on=255):
    _dot(b, m, c, r, on), _dot(b, m, c, r * .70, 0 if on else 255), _dot(b, m, c, r * .40, on), _dot(b, m, c, r * .16, 0 if on else 255)


def how(b, what='bounce', c=(0, 0), r=1.75, into='inlay'):
    """The little picture that says what a gun does: squares, arrows, a target. what: straight, bounce, seek, spread, through."""
    m, g = _new(b), _new(b)
    for k in range(9):
        for q in (0, 1):
            o = -r + k * r / 4
            _line(b, g, [(c[0] + o, c[1] - r * .62), (c[0] + o, c[1] + r * .62)] if q == 0 else [(c[0] - r, c[1] + o * .62), (c[0] + r, c[1] + o * .62)], r * .012)
    b.put('cut', g.astype(np.float32) / 255 * .6)
    u = _in(c, r)
    ar = lambda p, a, s=.10: (_line(b, m, [p - r * s * np.array([math.cos(a), math.sin(a)]), p], r * .035), _poly(b, m, [p + r * s * .9 * np.array([math.cos(a), math.sin(a)]), p + r * s * .6 * np.array([-math.sin(a), math.cos(a)]), p - r * s * .6 * np.array([-math.sin(a), math.cos(a)])]))
    shot = lambda p, s=.13: (_dot(b, m, p + (-r * s * .55, 0), r * s), _dot(b, m, p + (r * s * .55, 0), r * s))
    if what == 'straight':
        for x in (-.75, -.1, .55):
            shot(u(x, 0)), ar(u(x + .32, 0), 0)
    if what == 'bounce':
        for x, z in ((-.76, -.22), (0, .28), (.76, -.22)):
            shot(u(x, z))
        ar(u(-.38, .10), math.radians(38)), ar(u(.36, .10), math.radians(-38)), _line(b, m, [u(-1, -.42), u(1, -.42)], r * .05)
    if what == 'seek':
        shot(u(-.76, -.30)), ar(u(-.36, -.28), 0), shot(u(.02, -.12)), ar(u(.36, .10), math.radians(48)), target(b, m, u(.70, .34), r * .24)
    if what == 'spread':
        shot(u(-.80, 0), .10)
        for a in (-28, -14, 0, 14, 28):
            t = math.radians(a)
            p = u(-.1 + .3 * math.cos(t), .75 * math.sin(t))
            _dot(b, m, p, r * .08), ar(p + r * .34 * np.array([math.cos(t), math.sin(t)]), t, .09), _dot(b, m, p + r * .60 * np.array([math.cos(t), math.sin(t)]), r * .065)
    if what == 'through':
        shot(u(-.78, 0)), ar(u(-.42, 0), 0), target(b, m, u(.0, 0), r * .26), ar(u(.42, 0), 0), shot(u(.78, 0))
    b.put(into, m.astype(np.float32) / 255)


def board(b, good='BOUNCES', bad='BORING.', c=(0, 0), r=1.75):
    """A chalkboard in a wooden frame. Somebody has thought about this gun and been honest."""
    e, m, u = _new(b), _new(b), _in(c, r)
    P = box((c[0] - r, c[0] + r), (c[1] - r * .84, c[1] + r * .84))
    for a, q in zip(P, P[1:] + P[:1]):
        _line(b, e, [a, q], r * .13)
    _line(b, e, [u(-1.0, -.80), u(1.0, -.80)], r * .22)
    b.put('raised', e.astype(np.float32) / 255)
    brush(b, 'PROS:', u(-.56, .56), r * .20, m=m, fat=.15), brush(b, good, u(.14, .28), r * .22, m=m, fat=.15, seed=5), brush(b, 'CONS:', u(-.56, -.06), r * .20, m=m, fat=.15, seed=6), brush(b, bad, u(.14, -.34), r * .22, m=m, fat=.15, seed=7)
    _line(b, m, [u(.42, -.74), u(.66, -.74)], r * .06)
    b.put('inlay', m.astype(np.float32) / 255)


def button(b, what='star', c=(0, 0), r=1.75):
    """A thing to stand on or shoot: a cushion with a star or a shout in it."""
    m, k = _new(b), _new(b)
    sq = lambda q, z: C(*[(c[0] + r * q * x, c[1] + r * q * y) for x, y in ((-1, -z), (-z, -1), (z, -1), (1, -z), (1, z), (z, 1), (-z, 1), (-1, z))])
    _poly(b, m, sq(.98, .84))
    b.put('raised', m.astype(np.float32) / 255 * .55)
    _poly(b, k, sq(.80, .84))
    b.put('raised', k.astype(np.float32) / 255 * .95)
    l = _new(b)
    if what == 'star':
        _poly(b, l, [(c[0] + r * .62 * (1 if q % 2 == 0 else .46) * math.sin(math.pi * q / 5), c[1] - r * .03 + r * .62 * (1 if q % 2 == 0 else .46) * math.cos(math.pi * q / 5)) for q in range(10)])
    else:
        _poly(b, l, [(c[0] - r * .17, c[1] + r * .60), (c[0] + r * .17, c[1] + r * .60), (c[0] + r * .10, c[1] - r * .16), (c[0] - r * .10, c[1] - r * .16)]), _dot(b, l, (c[0], c[1] - r * .42), r * .15)
    b.put('inlay', l.astype(np.float32) / 255)


def cluster(b, c=(0, 0), r=1.75):
    """Cut stones growing out of a wall, each with its one white face."""
    e, i, u = _new(b), _new(b), _in(c, r)
    for x, y, s in ((-.30, .12, .52), (.34, .30, .40), (.18, -.44, .46), (-.52, -.56, .26), (.70, -.16, .22), (-.02, .74, .20)):
        g = _new(b)
        D = [u(x, y + s), u(x + s, y), u(x, y - s), u(x - s, y)]
        for a, q in zip(D, D[1:] + D[:1]):
            _line(b, g, [a, q], r * .09)
        e, i = np.minimum(e, 255 - g), np.minimum(i, 255 - g)
        _poly(b, e, D, 0), _poly(b, i, D, 0), _poly(b, e, D)
        d = [np.array(u(x, y)) + (np.array(q) - u(x, y)) * .52 for q in D]
        for a, q in zip(D, d):
            _line(b, e, [a, q], r * .022, on=0)
        for a, q in zip(d, d[1:] + d[:1]):
            _line(b, e, [a, q], r * .022, on=0)
        _poly(b, i, [D[3], D[0], d[0], d[3]])
    b.put('raised', e.astype(np.float32) / 255), b.put('inlay', i.astype(np.float32) / 255)


def sun(b, n='500', c=(0, 0), r=1.75):
    """What it is worth."""
    e, i = _new(b), _new(b)
    for k in range(12):
        a = TAU * k / 12
        f = lambda q, d: (c[0] + r * q * math.cos(a + d), c[1] + r * q * math.sin(a + d))
        _poly(b, e, [f(.66, -.24), f(1.0, 0), f(.66, .24)]), _line(b, e, [f(.68, 0), f(.96, 0)], r * .018, on=0)
    _dot(b, e, c, r * .72)
    _dot(b, e, c, r * .58, 0)
    _dot(b, i, c, r * .52)
    b.put('raised', e.astype(np.float32) / 255)
    k = _new(b)
    brush(b, n, c, r * .42, m=k, fat=.22)
    b.put('inlay', np.minimum(i, 255 - k).astype(np.float32) / 255)


def works(b, xr, zr, seed=4, into='inlay'):
    """Hot lines on navy: a circuit, all corners, a pad where each stops."""
    rng, m = np.random.default_rng(seed), _new(b)
    g = .28
    nx, nz = int((xr[1] - xr[0]) / g), int((zr[1] - zr[0]) / g)
    used = np.zeros((nx + 1, nz + 1), bool)
    p = lambda i, j: (xr[0] + i * g, zr[0] + j * g)
    for _ in range(46):
        i, j = int(rng.integers(0, nx + 1)), int(rng.integers(0, nz + 1))
        if used[i, j]:
            continue
        P = [(i, j)]
        used[i, j] = True
        d = int(rng.integers(0, 4))
        for _ in range(int(rng.integers(3, 11))):
            if rng.random() < .35:
                d = (d + rng.choice((1, 3))) % 4
            a = (P[-1][0] + (1, 0, -1, 0)[d], P[-1][1] + (0, 1, 0, -1)[d])
            if not (0 <= a[0] <= nx and 0 <= a[1] <= nz) or used[a]:
                break
            used[a] = True
            P.append(a)
        if len(P) < 3:
            continue
        _line(b, m, [p(*q) for q in P], .065)
        for q in (P[0], P[-1]):
            _poly(b, m, box((p(*q)[0] - .085, p(*q)[0] + .085), (p(*q)[1] - .085, p(*q)[1] + .085)))
    b.put(into, m.astype(np.float32) / 255)


def lolly(b, c=(0, 0), r=1.75, arms=7, into='inlay'):
    """A sweet with a whirl in it."""
    m, e = _new(b), _new(b)
    for k in range(arms):
        a0 = TAU * k / arms
        t = np.linspace(0, 1, 26)
        f = lambda o: [(c[0] + r * .90 * q * math.cos(a0 + o + 2.1 * q), c[1] + r * .90 * q * math.sin(a0 + o + 2.1 * q)) for q in t]
        _poly(b, m, f(0) + f(math.pi / arms)[::-1])
    _dot(b, e, c, r * .95, line=r * .10)
    b.put('raised', e.astype(np.float32) / 255), b.put(into, m.astype(np.float32) / 255)


def boom(b, text='POW!', c=(0, 0), r=1.75, into='inlay'):
    """Two eyes are optional."""
    m = _new(b)
    rng = np.random.default_rng(6)
    _poly(b, m, [(c[0] + r * q * math.cos(TAU * k / 22 + .1), c[1] + r * .86 * q * math.sin(TAU * k / 22 + .1)) for k in range(22) for q in ((1.0 + rng.uniform(-.13, .0)) if k % 2 == 0 else .66,)])
    k = _new(b)
    brush(b, text, (c[0], c[1] - r * .02), r * .46, m=k, fat=.22)
    b.put(into, np.minimum(m, 255 - k).astype(np.float32) / 255)


W = (-1.75, 1.75)
pt = lambda c: dict(proud='own', paint=True, gold=c)
INK, CHALK, WHITE, ORANGE, YEL, BLUE, RED = (.030, .004, .040), (.80, .82, .80), (.95, .95, 1.0), (1.0, .28, .01), (1.0, .80, .03), (.02, .10, .70), (.80, .010, .020)
# name: (how it is drawn, what on, blood 0, how it is cut)
SHEET = dict(end_up=(crate, 'crate_orange', 0, pt(INK)), tnt=((lambda b: crate(b, ('TNT',), arrow=False)), 'crate_orange', 0, pt(INK)), bounce=((lambda b: how(b, 'bounce')), 'ink_black', 0, pt(YEL)), seek=((lambda b: how(b, 'seek')), 'ink_black', 0, pt(YEL)), board=(board, 'ink_black', 0, dict(pt(CHALK), proud=(.62, .34, .16), polish=1.6)),
             star=((lambda b: button(b, 'star')), 'blaster_blue', 0, pt(WHITE)), shout=((lambda b: button(b, 'shout')), 'lab_pink', 0, pt(WHITE)), cluster=(cluster, 'pipe_violet', 0, pt((.55, 1.0, .85))), sun=(sun, 'sun_gold', 0, pt(RED)), works=((lambda b: works(b, W, W)), 'ink_black', 0, dict(wake=ORANGE, gold=ORANGE)),
             lolly=(lolly, 'toy_yellow', 0, pt((.90, .12, .01))), boom=(boom, 'blaster_blue', 0, pt(YEL)))
