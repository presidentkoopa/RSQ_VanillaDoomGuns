"""What DoomRL Arsenal prints, stamps and lights up. Drawn new; docs/mods/doomrl/KIT.md says which picture each came from.

Two things to know. A set of armour has a badge, a drawing in a ring; `badge(b, what)` draws eight of them. And what was put into a weapon is written on it in letters: `sockets(b, 'PTSS')`."""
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


# ---------------------------------------------------------------- the badges: each fills m inside a circle of 1
def _trefoil(b, m, l, u, r):
    _dot(b, m, u(0, 0), r * .13)
    for k in range(3):
        a = math.pi / 2 + TAU * k / 3 + math.pi
        t = np.linspace(a - .50, a + .50, 16)
        _poly(b, m, [u(.22 * math.cos(q), .22 * math.sin(q)) for q in t] + [u(.80 * math.cos(q), .80 * math.sin(q)) for q in t[::-1]])


def _hounds(b, m, l, u, r):
    """Three heads, one behind another."""
    for k in (2, 1, 0):
        o = lambda x, y: u(x * .84 + .02 - .20 * k, y * .84 + .17 * k - .20)
        P = [(-.62, -.95), (-.62, .30), (-.50, .92), (-.26, .48), (-.02, .44), (.10, .30), (.62, .22), (.72, .10), (.70, -.06), (.36, -.14), (.62, -.24), (.56, -.34), (.12, -.34), (.02, -.52), (.10, -.95)]
        _line(b, m, [o(*p) for p in P], r * .09, on=0), _poly(b, m, [o(*p) for p in P])
        _poly(b, m, [o(-.10, .24), o(.10, .16), o(-.08, .13)], 0), _dot(b, m, o(.62, .13), r * .035, 0)
        for t in (.36, .48, .60):
            _poly(b, m, [o(t - .05, -.15), o(t + .04, -.17), o(t, -.27)])


def _filter(b, m, l, u, r):
    """A respirator."""
    for s in (1, -1):
        _poly(b, m, C(u(s * .08, .52), u(s * .30, .80), u(s * .66, .74), u(s * .74, .40), u(s * .46, .16), u(s * .12, .22)))
        _line(b, m, [u(s * .72, .46), u(s * .88, .42)], r * .16)
        _dot(b, m, u(s * .40, .48), r * .19, 0), _dot(b, m, u(s * .40, .48), r * .12)
        _poly(b, m, C(u(s * .16, .06), u(s * .52, .02), u(s * .66, -.34), u(s * .46, -.72), u(s * .16, -.78)))
    _dot(b, m, u(0, -.30), r * .37, 0), _dot(b, m, u(0, -.30), r * .31)
    for k in range(5):
        _line(b, m, [u(-.24, -.46 + k * .08), u(.24, -.46 + k * .08)], r * .030, on=0)


def _ghost(b, m, l, u, r):
    """Whoever wears this is not all here."""
    P = [u(-.42, -.82)] + [u(-.42, .20)] + S(u(-.42, .20), u(-.36, .66), u(0, .86), u(.36, .66), u(.42, .20)).tolist() + [u(.42, -.82), u(.27, -.60), u(.14, -.82), u(0, -.60), u(-.14, -.82), u(-.27, -.60)]
    _poly(b, m, P), _poly(b, m, C(u(-.24, .42), u(0, .60), u(.24, .42), u(.20, .22), u(0, .16), u(-.20, .22)), 0), _line(b, m, [u(-.12, .36), u(.12, .36)], r * .05)
    for k in range(3):
        _line(b, m, [u(-.13 + .02 * k, .06 - .09 * k), u(.13 - .02 * k, .06 - .09 * k)], r * .035, on=0)


def _fall(b, m, l, u, r):
    """It comes down, and the ground knows."""
    _poly(b, m, [u(-.15, .86), u(.15, .86), u(.15, .06), u(.42, .06), u(0, -.36), u(-.42, .06), u(-.15, .06)])
    for k in range(3):
        d = .13 * k
        _line(b, m, np.array([u(-.62 + .10 * k, -.06 - d), u(0, -.56 - d), u(.62 - .10 * k, -.06 - d)]), r * .055)


def _magma(b, m, l, u, r):
    rng = np.random.default_rng(4)
    t = np.linspace(-1, 1, 40)
    _poly(b, m, [u(x, -.18 + .20 * math.cos(x * 1.7) + .02 * math.sin(9 * x)) for x in t] + [u(.6, -.80), u(-.6, -.80)])

    def grow(p, a, L, w, d):
        q = p + L * np.array([math.cos(a), math.sin(a)])
        _line(b, m, [u(*p), u(*q)], r * w)
        if d:
            for s in (-1, 1):
                grow(q, a + s * rng.uniform(.25, .75), L * rng.uniform(.62, .85), w * .72, d - 1)
    for x in (-.52, .02, .54):
        grow(np.array([x, .02]), math.pi / 2 + rng.uniform(-.2, .2), .28, .055, 4)
    _poly(b, l, [u(-.3, -.5), u(.0, -.42), u(-.1, -.62)])


def _longtooth(b, m, l, u, r):
    """A square skull with teeth like a gate."""
    _poly(b, m, [u(*p) for p in ((-.44, .74), (.44, .74), (.62, .56), (.62, .06), (.72, -.10), (.60, -.26), (.34, -.26), (.28, -.42), (-.28, -.42), (-.34, -.26), (-.60, -.26), (-.72, -.10), (-.62, .06), (-.62, .56))])
    for s in (1, -1):
        _poly(b, m, [u(s * .18, .30), u(s * .48, .36), u(s * .46, .08), u(s * .22, .06)], 0)
    _poly(b, m, [u(0, .02), u(.14, -.14), u(.05, -.18), u(-.05, -.18), u(-.14, -.14)], 0)
    for k in range(5):
        _poly(b, m, [u(-.27 + k * .115, -.40), u(-.19 + k * .115, -.40), u(-.20 + k * .115, -.80 + .03 * (k % 2)), u(-.26 + k * .115, -.80 + .03 * (k % 2))])


def _halo(b, m, l, u, r):
    """A saint of whatever this is."""
    t = np.linspace(0, TAU, 60)
    _line(b, m, np.array([u(.56 * math.cos(a), .62 + .13 * math.sin(a)) for a in t]), r * .075)
    P = C(u(-.26, .36), u(.26, .36), u(.54, .0), u(.46, -.62), u(.20, -.80), u(-.20, -.80), u(-.46, -.62), u(-.54, .0))
    _poly(b, m, P), _poly(b, m, C(u(-.34, .10), u(0, .22), u(.34, .10), u(.26, -.14), u(-.26, -.14)), 0)
    for k in range(3):
        _line(b, m, [u(-.17, -.36 - k * .12), u(.17, -.36 - k * .12)], r * .05, on=0)


BADGES = dict(trefoil=_trefoil, hounds=_hounds, filter=_filter, ghost=_ghost, fall=_fall, magma=_magma, longtooth=_longtooth, halo=_halo)


def badge(b, what='trefoil', c=(0, 0), r=1.75, into='inlay'):
    """A set's badge: the drawing let in, in a raised ring."""
    m, l, k = _new(b), _new(b), _new(b)
    BADGES[what](b, m, l, _in(c, r * .92), r * .92)
    _dot(b, k, c, r * .80)
    _dot(b, l, c, r * .80)
    m = np.minimum(m, k)
    e = _new(b)
    _dot(b, e, c, r * .92, line=r * .12)
    b.put('raised', e.astype(np.float32) / 255), b.put(into, m.astype(np.float32) / 255)


# ---------------------------------------------------------------- how a weapon says what has been done to it
def sockets(b, what='PTSS', c=(0, 0), r=1.75, holes=4, turn=0):
    """The four holes a weapon has for modpacks, with the letter of each that is filled."""
    e = _new(b)
    s = r * 2 / holes
    for k in range(holes):
        x = c[0] - r + (k + .5) * s
        q = s * .40
        P = [(x - q, c[1] - q * 1.05), (x + q, c[1] - q * 1.05), (x + q, c[1] + q * .75), (x + q * .62, c[1] + q * 1.15), (x - q * .62, c[1] + q * 1.15), (x - q, c[1] + q * .75)]
        for a, d in zip(P, P[1:] + P[:1]):
            _line(b, e, [a, d], s * .085)
        if k < len(what):
            b.words(what[k], (x, c[1] - q * .10), s * .40, 'inlay', kind='plain')
        else:
            for t in (-1, 1):
                _line(b, e, [(x - q * .3, c[1] - q * .3 * t), (x + q * .3, c[1] + q * .3 * t)], s * .04)
    for d in (-1, 1):
        _line(b, e, [(c[0] - r, c[1] + d * s * .62), (c[0] + r, c[1] + d * s * .62)], s * .05)
    b.put('raised', e.astype(np.float32) / 255)


def assembly(b, c=(0, 0), r=1.75):
    """An assembly you have not found: a gun, two packs, and what they make, which is a question."""
    m, u = _new(b), _in(c, r)
    g = [(-.98, .62), (-.30, .62), (-.30, .42), (-.62, .40), (-.66, .30), (-.74, .30), (-.80, .02), (-.98, .02), (-.90, .40), (-.98, .42)]
    _poly(b, m, [u(*p) for p in g])
    for x in (.06, .52):
        P = [u(x - .17, .06), u(x + .17, .06), u(x + .17, .52), u(x + .10, .64), u(x - .10, .64), u(x - .17, .52)]
        _poly(b, m, P), _poly(b, m, box((u(x - .10, 0)[0], u(x + .10, 0)[0]), (u(0, .22)[1], u(0, .44)[1])), 0)
        _line(b, m, [u(x - .32, .33), u(x - .22, .33)], r * .035), _line(b, m, [u(x - .27, .28), u(x - .27, .38)], r * .035)
    _line(b, m, [u(-.02, -.02), u(-.02, -.22)], r * .05), _poly(b, m, [u(-.12, -.18), u(.08, -.18), u(-.02, -.34)])
    b.put('inlay', m.astype(np.float32) / 255)
    b.words('?', u(-.02, -.66), r * .46, 'inlay', kind='plain')


def digits(b, text='88.8', c=(0, 0), tall=1.5, into='inlay', ghost=True):
    """Seven-bar numbers, with the bars that are off just showing."""
    ON = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', '-': 'g', ' ': ''}
    m, g = _new(b), _new(b)
    n = len(text.replace('.', ''))
    w = tall * .52
    x = c[0] - n * w * 1.32 / 2 + w * .16
    for ch in text:
        if ch == '.':
            _dot(b, m, (x - w * .15, c[1] - tall / 2), tall * .045)
            continue
        p = lambda a, d: (x + a * w + d * w * .10, c[1] - tall / 2 + d * tall)
        T = dict(a=(p(.14, 1), p(.86, 1)), b=(p(1, .94), p(1, .56)), c=(p(1, .44), p(1, .06)), d=(p(.14, 0), p(.86, 0)), e=(p(0, .06), p(0, .44)), f=(p(0, .56), p(0, .94)), g=(p(.14, .5), p(.86, .5)))
        for k, (a, e) in T.items():
            _line(b, m if k in ON[ch] else g, [a, e], tall * .10)
        x += w * 1.32
    b.put(into, m.astype(np.float32) / 255)
    if ghost:
        b.put('cut', g.astype(np.float32) / 255 * .35)


def bars(b, xr, z, tall, full=.7, n=22, into='inlay'):
    """Health, stamina, a reload: small upright bars between two caps."""
    m, e, s = _new(b), _new(b), (xr[1] - xr[0]) / n
    for i in range(n):
        x = xr[0] + (i + .5) * s
        _line(b, m if i < n * full else e, [(x, z + tall * .22), (x, z + tall * .78)], s * .52)
    f = _new(b)
    for q in (0, 1):
        _line(b, f, [(xr[0] - s * .4, z + q * tall), (xr[1] + s * .4, z + q * tall)], tall * .10)
    for q in xr:
        _line(b, f, [(q, z), (q, z + tall)], tall * .16)
    b.put(into, m.astype(np.float32) / 255), b.put('raised', f.astype(np.float32) / 255), b.put('cut', e.astype(np.float32) / 255 * .5)


def drop_here(b, c=(0, 0), r=1.75, into='inlay'):
    """Where to put a thing down: an arrow onto a ring on the floor."""
    m, u = _new(b), _in(c, r)
    t = np.linspace(0, TAU, 28)
    for a, e in zip(t[::2], t[1::2]):
        _line(b, m, [u(.86 * math.cos(q), -.62 + .24 * math.sin(q)) for q in np.linspace(a, e, 6)], r * .07)
    for k in range(6):
        _line(b, m, [u(-.13, .86 - k * .16), u(.13, .86 - k * .16)], r * .10)
    _poly(b, m, [u(-.34, -.06), u(.34, -.06), u(0, -.56)])
    b.put(into, m.astype(np.float32) / 255)


_f = dict(proud='own')
W = (-1.75, 1.75)
YEL, GRN, RED, WHT, ORA, VIO = (.80, .55, .02), (.12, .62, .01), (.80, .018, .012), (.72, .72, .66), (.80, .26, .012), (.32, .03, .62)
pt = lambda c: dict(proud=(.52, .53, .55), polish=1.0, paint=True, gold=c)
# name: (how it is drawn, what on, blood 0, how it is cut)
SHEET = dict(trefoil=((lambda b: badge(b, 'trefoil')), 'receiver_black', 0, pt(YEL)), hounds=((lambda b: badge(b, 'hounds')), 'receiver_black', 0, pt(WHT)), filter=((lambda b: badge(b, 'filter')), 'receiver_black', 0, pt(GRN)), ghost=((lambda b: badge(b, 'ghost')), 'onyx', 0, pt(VIO)),
             fall=((lambda b: badge(b, 'fall')), 'receiver_black', 0, pt((.01, .10, .70))), magma=((lambda b: badge(b, 'magma')), 'onyx', 0, pt(ORA)), longtooth=((lambda b: badge(b, 'longtooth')), 'receiver_black', 0, pt((.62, .58, .42))), halo=((lambda b: badge(b, 'halo')), 'onyx', 0, pt(YEL)),
             sockets=((lambda b: (sockets(b, 'PT', (0, .75), 1.75, 4), sockets(b, 'BBFF', (0, -.75), 1.75, 4))), 'canister', 0, dict(proud='own', wake=(.95, .55, .05), gold=(.95, .55, .05))), assembly=(assembly, 'canister', 0, dict(wake=(.35, 1.0, .04), gold=(.35, 1.0, .04))),
             digits=((lambda b: digits(b, '221', (0, 0), 1.65)), 'onyx', 0, dict(wake=(1.0, .02, .01), gold=RED, paint=True)), bars=((lambda b: (bars(b, (-1.55, 1.55), .25, 1.0, .8), bars(b, (-1.55, 1.55), -1.25, 1.0, .35, 14))), 'receiver_black', 0, dict(proud=(.5, .5, .5), polish=.8, wake=(.45, 1.0, .02), gold=GRN, paint=True)), drop_here=(drop_here, 'canister', 0, dict(paint=True, gold=YEL)))
