"""GMOTA's marks: what is on its tiles, meters, maps and title. Drawn new; docs/mods/gmota/KIT.md says which picture each came from."""
import math

import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def tile(b, c, r, sign):
    """An upgrade as it lies on the floor: a bevelled square, lit from its top left, a sign on it. sign(u, paint) draws it."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, [u(-1, -1), u(1, -1), u(1, 1), u(-1, 1)]), _poly(b, m, [u(-.80, -.80), u(.80, -.80), u(.80, .80), u(-.80, .80)], 0)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        _line(b, l, [u(x * .80, y * .80), u(x * .98, y * .98)], r * .03)
    a = lay(b, m, 'raised', mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)
    q = _new(b)
    sign(u, lambda P: _poly(b, q, P), lambda P, w, e=None: _line(b, q, P, w * r, None if e is None else e * r), lambda p, k: _dot(b, q, p, k * r), lambda P: _poly(b, q, P, 0))
    b.put('inlay', q.astype(np.float32) / 255)


def s_bow(u, poly, line, dot, off):
    line(S(u(-.62, .22), u(-.40, .46), u(0, .56), u(.40, .46), u(.62, .22)), .13), line([u(-.62, .22), u(0, -.10), u(.62, .22)], .035), line([u(0, .50), u(0, -.62)], .11)
    poly([u(-.17, .50), u(0, .74), u(.17, .50)]), poly([u(-.16, -.62), u(0, -.46), u(.16, -.62), u(.16, -.40), u(0, -.24), u(-.16, -.40)])


def s_beast(u, poly, line, dot, off):
    """A snarling head from the side."""
    poly(C(u(-.55, .10), u(-.40, .48), u(-.05, .58), u(.30, .46), u(.62, .20), u(.60, .04), u(.20, .02), u(.24, -.10), u(.52, -.22), u(.40, -.40), u(.05, -.44), u(-.30, -.52), u(-.58, -.30)))
    poly([u(-.42, .42), u(-.52, .74), u(-.14, .52)])
    off([u(.02, .26), u(.26, .26), u(.06, .14)])
    for k in range(4):
        poly([u(.21 + .10 * k, .04), u(.31 + .10 * k, .04), u(.26 + .10 * k, -.11)])
    for k in range(3):
        poly([u(.20 + .10 * k, -.14 - .03 * k), u(.30 + .10 * k, -.17 - .03 * k), u(.25 + .10 * k, -.02)])


def s_rise(u, poly, line, dot, off):
    for k in range(3):
        y = -.52 + .36 * k
        poly([u(-.46, y), u(0, y + .34), u(.46, y), u(.46, y + .16), u(0, y + .50), u(-.46, y + .16)])


def s_scatter(u, poly, line, dot, off):
    poly([u(-.66, -.13), u(-.22, -.13), u(-.22, -.30), u(.04, 0), u(-.22, .30), u(-.22, .13), u(-.66, .13)])
    for a in (-52, -26, 0, 26, 52):
        t = math.radians(a)
        for q in (.36, .62):
            dot(u(-.02 + q * math.cos(t), q * math.sin(t)), .055)


def meter(b, c, wide, tall, full=.62, n=16):
    """A life bar: a framed trough with a cap at each end, cells in it, some of them empty."""
    m, i_, l = _new(b), _new(b), _new(b)
    x0, x1, z0, z1 = c[0] - wide / 2, c[0] + wide / 2, c[1] - tall / 2, c[1] + tall / 2
    k = tall * .28
    _poly(b, m, [(x0 + k, z0), (x1 - k, z0), (x1, z0 + k), (x1, z1 - k), (x1 - k, z1), (x0 + k, z1), (x0, z1 - k), (x0, z0 + k)])
    f = tall * .20
    _poly(b, m, box((x0 + f * 1.3, x1 - f * 1.3), (z0 + f, z1 - f)), 0)
    s = (wide - 2.6 * f - .06) / n
    for j in range(n):
        q = box((x0 + 1.3 * f + .03 + j * s + s * .10, x0 + 1.3 * f + .03 + (j + 1) * s - s * .10), (z0 + f + .035, z1 - f - .035))
        _poly(b, i_ if j < full * n else l, q)
    lay(b, m, 'raised', mat=False)
    b.put('inlay', i_.astype(np.float32) / 255), b.put('ground', l.astype(np.float32) / 255)


def heart(b, c, r, crack=False, into='raised'):
    """A whole life: a heart with a rim and a shine."""
    m, l, u = _new(b), _new(b), _in(c, r)
    f = lambda k: C(u(0, .46 * k), u(.28 * k, .80 * k), u(.70 * k, .80 * k), u(.96 * k, .42 * k), u(.80 * k, -.12 * k), u(.40 * k, -.58 * k), u(0, -.94 * k), u(-.40 * k, -.58 * k), u(-.80 * k, -.12 * k), u(-.96 * k, .42 * k), u(-.70 * k, .80 * k), u(-.28 * k, .80 * k))
    _poly(b, m, f(1.0)), _poly(b, m, f(.84), 0)
    lay(b, m, into, mat=False)
    q = _new(b)
    _poly(b, q, f(.77)), _poly(b, q, C(u(-.52, .40), u(-.36, .58), u(-.18, .48), u(-.34, .28)), 0), _dot(b, q, u(-.56, .18), r * .06, 0)
    b.put('inlay', q.astype(np.float32) / 255)


def lattice(b, c, r, into='raised'):
    """The blue lattice round its title, as a castle's window: straight bars crossing over and under in a battlemented frame, a stud on every crossing."""
    m, l, u = _new(b), _new(b), _in(c, r)
    bars = [(s, k) for k in (-1.0, -.5, 0, .5, 1.0) for s in (1, -1)]
    for s, k in bars:                                                                                         # x - s z = 2k, kept inside the frame
        lo, hi = max(-.80, 2 * k * .80 - .80), min(.80, 2 * k * .80 + .80)
        if hi - lo > .05:
            P = [u(lo, s * (lo - 2 * k * .80)), u(hi, s * (hi - 2 * k * .80))]
            _line(b, m, P, r * .13), _line(b, l, P, r * .028)
    for x in (-.8, 0, .8):
        for z in (-.8, 0, .8):
            _dot(b, m, u(x, z), r * .12), _dot(b, l, u(x, z), r * .115, 0), _dot(b, l, u(x, z), r * .045)
    for x in (-.4, .4):
        for z in (-.4, .4):
            _dot(b, m, u(x, z), r * .12), _dot(b, l, u(x, z), r * .115, 0), _dot(b, l, u(x, z), r * .045)
    for a in range(4):
        t = lambda x, y, q=a: u(*[(x, y), (-y, x), (-x, -y), (y, -x)][q])
        _line(b, m, [t(-.86, .86), t(.86, .86)], r * .13)
        for x in (-.84, -.42, 0, .42, .84):
            _poly(b, m, [t(x - .11, .86), t(x + .11, .86), t(x + .11, 1.02), t(x - .11, 1.02)])
    k = lay(b, m, into, mat=False)
    b.put('cut', l.astype(np.float32) / 255 * k)
    return k


def crescent(b, c, r, turn=25, into='inlay'):
    """The path of a big sword: one fat stroke, thin at both ends, three lines following it."""
    m = _new(b)
    for k, (q, w) in enumerate(((1.0, .40), (.66, .055), (.55, .035), (1.10, .03))):
        t = np.radians(np.linspace(-78 + 8 * k, 78 - 10 * k, 60))
        P = np.array([np.asarray(c, float) + r * q * np.array([math.cos(a + math.radians(turn)), math.sin(a + math.radians(turn))]) - r * .55 * np.array([math.cos(math.radians(turn)), math.sin(math.radians(turn))]) for a in t])
        _line(b, m, P, r * w * np.sin(np.linspace(.0, math.pi, 60)) ** .8 + .004)
    b.put(into, m.astype(np.float32) / 255)


def lockon(b, c, r, into='inlay'):
    """A thing you are about to hit: thick corners, four darts pointing in, a small cross."""
    m, u = _new(b), _in(c, r)
    for sx in (1, -1):
        for sy in (1, -1):
            _poly(b, m, [u(sx * .92, sy * .92), u(sx * .42, sy * .92), u(sx * .42, sy * .76), u(sx * .76, sy * .76), u(sx * .76, sy * .42), u(sx * .92, sy * .42)])
    for a in range(4):
        t = a * math.pi / 2
        q = lambda x, y: u(x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t))
        _poly(b, m, [q(.40, 0), q(.66, .17), q(.66, -.17)])
    _line(b, m, [u(-.22, 0), u(.22, 0)], r * .05), _line(b, m, [u(0, -.22), u(0, .22)], r * .05)
    return lay(b, m, into, mat=False)


def flametongue(b, xr, z, tall, n=6, seed=3, into='raised'):
    """A border of licking fire, each tongue with another inside it."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    s = (xr[1] - xr[0]) / n
    _line(b, m, [(xr[0], z), (xr[1], z)], tall * .12)
    for k in range(n):
        x, h, d = xr[0] + (k + .5) * s, tall * (1.0 if k % 2 else .74), 1 if k % 3 else -1
        f = lambda a, y, q=1.0: (x + d * a * s * q, z + y * h * q)
        T = lambda q: C(f(-.44, 0, q), f(-.48, .30, q), f(-.18, .56, q), f(-.10, .78, q), f(-.32, 1.0, q), f(.12, .84, q), f(.30, .56, q), f(.24, .42, q), f(.44, .30, q), f(.46, 0, q))
        _poly(b, m, T(1.0)), _poly(b, l, T(.52))
    a = lay(b, m, into, mat=False)
    b.put('inlay', l.astype(np.float32) / 255)


def dragon(b, c, r, into='raised'):
    """A wyvern flying at you: the banner over the last door."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        _poly(b, m, [u(s * .10, .18), u(s * .34, .62), u(s * .56, .98), u(s * 1.0, .86)] + S(u(s * 1.0, .86), u(s * .80, .62), u(s * .86, .34)).tolist() + S(u(s * .86, .34), u(s * .62, .36), u(s * .56, .06)).tolist() + S(u(s * .56, .06), u(s * .38, .16), u(s * .12, -.16)).tolist())
        for q in ((.86, .34), (.56, .06), (1.0, .86)):
            _line(b, l, [u(s * .56, .94), u(s * q[0], q[1])], r * .030, r * .015)
        _line(b, m, S(u(s * .10, -.20), u(s * .34, -.42), u(s * .22, -.62)), r * .12, r * .07)
        for k in range(3):
            _line(b, m, [u(s * .22, -.60), u(s * (.10 + .12 * k), -.78)], r * .05, r * .01)
        _line(b, m, S(u(s * .06, .46), u(s * .22, .60), u(s * .20, .80)), r * .07, r * .015)
    _poly(b, m, C(u(0, .32), u(-.15, .18), u(-.17, -.12), u(-.09, -.42), u(.09, -.42), u(.17, -.12), u(.15, .18)))
    _poly(b, m, C(u(0, .62), u(-.14, .52), u(-.11, .34), u(0, .22), u(.11, .34), u(.14, .52)))
    t = np.linspace(0, 1, 40)
    P = [u(.16 * math.sin(6.5 * q) * (1 - .2 * q), -.36 - .62 * q) for q in t]
    _line(b, m, P, r * np.interp(t, [0, 1], [.14, .02]))
    _poly(b, m, [u(.12, -1.06), u(-.04, -.98), u(.04, -.88)])
    for s in (1, -1):
        _poly(b, l, [u(s * .03, .44), u(s * .11, .50), u(s * .10, .42)])
    for k in range(5):
        _line(b, l, [u(-.10, .14 - .11 * k), u(.10, .14 - .11 * k)], r * .025)
    a = lay(b, m, into, mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


def quest(b, text, at, cap, into='raised'):
    """Its title's letters: slabs with slanted feet and a line of light through them. Built here from strokes."""
    G = dict(A='0,0 0,.75 .25,1 .75,1 1,.75 1,0|0,.42 1,.42', B='0,0 0,1 .8,1 .95,.8 .7,.52 1,.28 .85,0 0,0|0,.52 .7,.52', C='1,.8 .8,1 .2,1 0,.8 0,.2 .2,0 .8,0 1,.2', D='0,0 0,1 .7,1 1,.7 1,.3 .7,0 0,0', E='1,1 0,1 0,0 1,0|0,.5 .7,.5', G='1,.8 .8,1 .2,1 0,.8 0,.2 .2,0 1,0 1,.45 .6,.45', H='0,0 0,1|1,0 1,1|0,.5 1,.5',
             I='.5,0 .5,1', L='0,1 0,0 .9,0', M='0,0 0,1 .5,.55 1,1 1,0', N='0,0 0,1 1,0 1,1', O='.2,0 .8,0 1,.2 1,.8 .8,1 .2,1 0,.8 0,.2 .2,0', Q='.2,0 .8,0 1,.2 1,.8 .8,1 .2,1 0,.8 0,.2 .2,0|.6,.35 1.05,-.12', R='0,0 0,1 .8,1 1,.8 .8,.5 0,.5|.5,.5 1,0', S='1,.85 .8,1 .15,1 0,.8 .15,.55 .85,.45 1,.2 .85,0 .15,0 0,.15', T='0,1 1,1|.5,1 .5,0', U='0,1 0,.2 .2,0 .8,0 1,.2 1,1', V='0,1 .5,0 1,1', W='0,1 .2,0 .5,.5 .8,0 1,1', Y='0,1 .5,.5 1,1|.5,.5 .5,0')
    m, l = _new(b), _new(b)
    st = cap * 1.02
    o = np.asarray(at, float) - (len(text) * st / 2 - cap * .15, cap / 2)
    for k, ch in enumerate(text.upper()):
        for part in G.get(ch, '').split('|'):
            P = [o + (k * st + float(p.split(',')[0]) * cap * .66, float(p.split(',')[1]) * cap) for p in part.split(' ') if p]
            for p, q in zip(P, P[1:]):
                _line(b, m, [p, q], cap * .21), _line(b, l, [p + (0, cap * .035), q + (0, cap * .035)], cap * .045)
    a = lay(b, m, into, mat=False)
    b.put('inlay', l.astype(np.float32) / 255 * a)


def burst(b, c, r, n=8, into='inlay'):
    """The white star where a blow lands: long rays, short rays, a hollow in the middle."""
    m, c = _new(b), np.asarray(c, float)
    P = []
    for k in range(n * 4):
        q = {0: 1.0, 2: .56}.get(k % 4, .30)
        a = 2 * math.pi * k / (n * 4) + .1
        P.append(c + r * q * np.array([math.cos(a), math.sin(a)]))
    _poly(b, m, P), _dot(b, m, c, r * .16, 0)
    for k in range(n):
        a = 2 * math.pi * (k + .5) / n + .1
        _dot(b, m, c + r * .84 * np.array([math.cos(a), math.sin(a)]), r * .035)
    b.put(into, m.astype(np.float32) / 255)


_f, _p = dict(proud='own'), lambda *c: dict(paint=True, gold=c, proud='own')
_cat = lambda *F: (lambda b: [f(b) for f in F] and None)
WHITE, RED, BLUE = (.88, .92, 1.0), (.75, .022, .018), (.050, .30, .90)
SHEET = dict(tile_bow=(lambda b: tile(b, (0, 0), 1.75, s_bow), 'arcane_blue', 0, _p(*WHITE)), tile_beast=(lambda b: tile(b, (0, 0), 1.75, s_beast), 'chest_red', 0, _p(*WHITE)), tile_rise=(lambda b: tile(b, (0, 0), 1.75, s_rise), 'slayer_green', 0, _p(1.0, .86, .30)), tile_scatter=(lambda b: tile(b, (0, 0), 1.75, s_scatter), 'knight_purple', 0, _p(.45, .90, 1.0)),
             meters=(_cat(lambda b: meter(b, (0, .95), 3.6, .85, .8), lambda b: meter(b, (0, -.10), 3.6, .85, .45), lambda b: meter(b, (0, -1.15), 3.6, .85, .95)), 'wyrm_iron', 0, dict(proud='own', paint=True, gold=(.85, .04, .03), wake=(1.0, .1, .05))), heart=(lambda b: heart(b, (0, .05), 1.75), 'treasure_gold', 0, _p(*RED)),
             lattice=(lambda b: lattice(b, (0, 0), 1.72), 'arcane_blue', 0, dict(proud=(.62, .86, 1.0), polish=1.0)), crescent=(lambda b: crescent(b, (.1, 0), 1.75), 'bomb_black', 0, _p(.70, .88, 1.0)), lockon=(lambda b: lockon(b, (0, 0), 1.80), 'bomb_black', 0, _p(.95, .40, .75)),
             flames=(_cat(lambda b: flametongue(b, (-1.8, 1.8), .15, 1.6, 5), lambda b: flametongue(b, (-1.8, 1.8), -1.7, 1.2, 8, 5)), 'chest_red', 0, _p(1.0, .62, .08)), dragon=(lambda b: dragon(b, (0, .05), 1.72), 'bomb_black', 0, dict(proud=(.88, .070, .030), polish=1.0)), title=(_cat(lambda b: quest(b, 'QUEST', (0, .75), .72), lambda b: quest(b, 'HERO', (0, -.65), .92)), 'arcane_blue', 0, dict(proud=(.45, .74, 1.0), polish=1.0, paint=True, gold=WHITE, stand=.09)),
             burst=(lambda b: burst(b, (0, 0), 1.80), 'knight_purple', 0, _p(*WHITE)))
