"""What Combined Arms stencils, stamps and lights up on its things. Drawn new; docs/mods/combinedarms/KIT.md says which picture each came from.

It is a game of square dots, so most of it is drawn in them: `pixels` puts a picture made of letters down as little tiles."""
import math

import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay  # noqa: F401
from ...kit.solids import spline

FONT = dict(A='01110 11011 11011 11111 11011 11011', B='11110 11011 11110 11011 11011 11110', C='01111 11000 11000 11000 11000 01111', D='11110 11011 11011 11011 11011 11110', E='11111 11000 11110 11000 11000 11111', F='11111 11000 11110 11000 11000 11000', G='01111 11000 11011 11011 11011 01111', H='11011 11011 11111 11011 11011 11011',
            I='11 11 11 11 11 11', J='00011 00011 00011 00011 11011 01110', K='11011 11011 11110 11110 11011 11011', L='11000 11000 11000 11000 11000 11111', M='1100011 1110111 1111111 1101011 1100011 1100011', N='110011 111011 111111 110111 110011 110011', O='01110 11011 11011 11011 11011 01110', P='11110 11011 11011 11110 11000 11000',
            Q='01110 11011 11011 11011 01110 00011', R='11110 11011 11011 11110 11011 11011', S='01111 11000 01110 00011 00011 11110', T='111111 001100 001100 001100 001100 001100', U='11011 11011 11011 11011 11011 01110', V='11011 11011 11011 11011 01110 00100', W='1100011 1100011 1101011 1111111 1110111 1100011', X='11011 11011 01110 01110 11011 11011',
            Y='11011 11011 01110 00100 00100 00100', Z='11111 00011 00110 01100 11000 11111', **{'0': '01110 11011 11011 11011 11011 01110', '1': '0110 1110 0110 0110 0110 1111', '2': '11110 00011 01110 11000 11000 11111', '3': '11110 00011 01110 00011 00011 11110', '4': '11011 11011 11111 00011 00011 00011', '5': '11111 11000 11110 00011 00011 11110',
            '6': '01110 11000 11110 11011 11011 01110', '7': '11111 00011 00110 00110 01100 01100', '8': '01110 11011 01110 11011 11011 01110', '9': '01110 11011 11011 01111 00011 01110',
            '!': '11 11 11 11 00 11', '.': '00 00 00 00 11 11', '-': '0000 0000 1111 1111 0000 0000', '?': '11110 00011 00110 00110 00000 00110'})


def pixels(b, rows, at, dot, into='raised', on='1', gap=.0, m=None):
    """A picture in tiles: rows from the top, its middle at `at`, `dot` cm a tile, `gap` of each left open round it."""
    new = m is None
    m = _new(b) if new else m
    w, h = max(len(r) for r in rows), len(rows)
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in on:
                x, z = at[0] + (i - w / 2) * dot, at[1] + (h / 2 - j - 1) * dot
                _poly(b, m, box((x + gap * dot, x + dot * (1 - gap)), (z + gap * dot, z + dot * (1 - gap))))
    return lay(b, m, into) if new else m


def words(b, text, at, dot, into='raised', m=None, gap=.0):
    """Its own fat letters. They always shout."""
    rows = [''] * 6
    for ch in text.upper():
        g = FONT.get(ch, '000 000 000 000 000 000').split()
        rows = [r + q + '0' for r, q in zip(rows, g)]
    return pixels(b, [r[:-1] for r in rows], at, dot, into, m=m, gap=gap)


def cut_box(c, w, h, k):
    """A box with its corners cut off."""
    x, z = c
    return [(x - w + k, z - h), (x + w - k, z - h), (x + w, z - h + k), (x + w, z + h - k), (x + w - k, z + h), (x - w + k, z + h), (x - w, z + h - k), (x - w, z - h + k)]


def crate_mark(b, c=(0, 0), r=1.75, into='inlay'):
    """The two letters stencilled on a crate, a bridge in the C as a stencil needs, and paint that missed."""
    m = _new(b)
    for s, t in ((-1, 'C'), (1, 'A')):
        words(b, t, (c[0] + s * r * .50, c[1]), r * .155, m=m)
    _line(b, m, [(c[0] - r * .52, c[1] - r * .5), (c[0] - r * .52, c[1] + r * .5)], r * .05, on=0)
    for s in (1, -1):                                          # brackets at its corners
        for t in (1, -1):
            p = lambda x, z: (c[0] + s * x * r, c[1] + t * z * r)
            _line(b, m, [p(1.0, .55), p(1.0, .82), p(.72, .82)], r * .06)
    rng = np.random.default_rng(4)
    for _ in range(60):
        _dot(b, m, (c[0] + rng.normal(0, .6) * r, c[1] + rng.normal(0, .5) * r), r * rng.uniform(.006, .022))
    lay(b, m, into)


def maker(b, c=(0, 0), r=1.75):
    """The plate on the back of the big gun: C_A, two lines nobody reads, a screw in each corner."""
    out = cut_box(c, r, r * .74, r * .26)
    d = b.inside(out)
    b.put('raised', ((d > 0) & (d < r * .075)).astype(np.float32))
    b.put('raised', ((d > r * .16)).astype(np.float32) * .75)
    m = _new(b)
    words(b, 'C', (c[0] - r * .40, c[1] + r * .02), r * .075, m=m), words(b, 'A', (c[0] + r * .40, c[1] + r * .02), r * .075, m=m)
    _poly(b, m, box((c[0] - r * .14, c[0] + r * .14), (c[1] - r * .21, c[1] - r * .12)))
    rng = np.random.default_rng(2)
    for z in (.42, -.40, -.50):
        x = -.62 if z < 0 else -.55
        while x < .55:
            w = rng.uniform(.03, .12)
            _line(b, m, [(c[0] + x * r, c[1] + z * r), (c[0] + (x + w) * r, c[1] + z * r)], r * .035)
            x += w + .06
    b.put('cut', m.astype(np.float32) / 255)
    for s in (1, -1):
        for t in (1, -1):
            q = (c[0] + s * r * .80, c[1] + t * r * .54)
            k = _new(b)
            _dot(b, k, q, r * .055)
            b.put('raised', k.astype(np.float32) / 255), b.lines([(q[0] - r * .04, q[1] - r * .02), (q[0] + r * .04, q[1] + r * .02)], r * .02)


def heat(b, c=(0, 0), r=1.75, full=.62, into='inlay'):
    """The heat gauge: glass, ticks, two warning pips, and how hot it is."""
    m, k = _new(b), _new(b)
    x, z = c[0], c[1]
    _line(b, m, [(x, z - r * .55), (x, z + r * .85)], r * .46), _dot(b, m, (x, z - r * .62), r * .42)
    _line(b, m, [(x, z - r * .55), (x, z + r * .85)], r * .28, on=0), _dot(b, m, (x, z - r * .62), r * .33, 0)
    for i in range(9):
        q = z - r * .15 + i * r * .125
        _line(b, m, [(x + r * .27, q), (x + r * (.50 if i % 4 == 0 else .40), q)], r * .045)
    for q in (.72, .22):
        _dot(b, m, (x - r * .40, z + r * q), r * .085), _dot(b, m, (x - r * .40, z + r * q), r * .035, 0)
    lay(b, m, 'raised')
    _line(b, k, [(x, z - r * .6), (x, z - r * .30 + r * 1.1 * full)], r * .15), _dot(b, k, (x, z - r * .62), r * .26)
    b.put(into, k.astype(np.float32) / 255)


KEYFACE = ['..1111111111..', '.111111111111.', '.110000000011.', '.110111111011.', '.110100001011.', '.110101101011.', '.110100001011.', '.110111111011.', '.110000000011.', '.111111111111.', '.111100001111.', '.110011110011.', '.110101101011.', '.110011110011.', '.111111111111.', '..11.11.11.1..']


def keycard(b, c=(0, 0), r=1.75):
    """A key is a small square robot with one eye. This one."""
    m = _new(b)
    pixels(b, [q.replace('.', '0') for q in KEYFACE], c, r * .125, m=m)
    lay(b, m, 'raised')
    _q = _new(b)
    _dot(b, _q, (c[0], c[1] + r * .31), r * .10)
    b.put('inlay', _q.astype(np.float32) / 255)


def quad(b, c=(0, 0), r=1.75):
    """The stone the monk throws and does not let go off until he says: four cells round a fifth, a node between each."""
    m, i = _new(b), _new(b)
    u = lambda x, z: (c[0] + r * x, c[1] + r * z)
    _poly(b, m, [u(0, .98), u(.98, 0), u(0, -.98), u(-.98, 0)])
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        p = (.42 * math.cos(a), .42 * math.sin(a))
        _dot(b, m, u(*p), r * .27, 0), _dot(b, i, u(*p), r * .20)
        q = (.76 * math.cos(a - math.pi / 4), .76 * math.sin(a - math.pi / 4))
        w = .17
        _poly(b, m, box((u(q[0] - w, 0)[0], u(q[0] + w, 0)[0]), (u(0, q[1] - w)[1], u(0, q[1] + w)[1]))), _dot(b, m, u(*q), r * .115, 0), _dot(b, i, u(*q), r * .06)
        _line(b, m, [u(.30 * math.cos(a - math.pi / 4), .30 * math.sin(a - math.pi / 4)), u(.60 * math.cos(a - math.pi / 4), .60 * math.sin(a - math.pi / 4))], r * .10)
    _dot(b, m, c, r * .26, 0), _dot(b, i, c, r * .185)
    lay(b, m, 'raised'), b.put('inlay', i.astype(np.float32) / 255)


def block(b, c=(0, 0), r=1.75):
    """The block the rod makes: four slopes up to a square, as if seen from above."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((c[0] - r, c[0] + r), (c[1] - r, c[1] + r)))
    for q, w in ((.94, .045), (.46, .10), (.28, .045)):
        P = box((c[0] - r * q, c[0] + r * q), (c[1] - r * q, c[1] + r * q))
        for a, e in zip(P, P[1:] + P[:1]):
            _line(b, l, [a, e], r * w)
    for s in (1, -1):
        for t in (1, -1):
            _line(b, l, [(c[0] + s * r * .92, c[1] + t * r * .92), (c[0] + s * r * .46, c[1] + t * r * .46)], r * .10)
    b.put('raised', m.astype(np.float32) / 255 * .6), b.put('cut', l.astype(np.float32) / 255)
    k = _new(b)
    _poly(b, k, box((c[0] - r * .26, c[0] + r * .26), (c[1] - r * .26, c[1] + r * .26)))
    b.put('inlay', k.astype(np.float32) / 255)


HEART = ['01100110', '11111111', '11111111', '11111111', '01111110', '00111100', '00011000']
SHIELD = ['11111111', '11011011', '11000011', '11100111', '01100110', '01111110', '00111100', '00011000']


def counter(b, c=(0, 0), r=1.75, n='37'):
    """Its counter: a framed window with a cut corner, a heart, a number, two bars."""
    m, i, k = _new(b), _new(b), _new(b)
    u = lambda x, z: (c[0] + r * x, c[1] + r * z)
    P = [u(-1, -.80), u(.80, -.80), u(1, -.60), u(1, .80), u(-.72, .80), u(-1, .52)]
    for a, e in zip(P, P[1:] + P[:1]):
        _line(b, m, [a, e], r * .10)
    for x in (-.4, 0, .4):
        _poly(b, m, box((u(x - .05, 0)[0], u(x + .05, 0)[0]), (u(0, .78)[1], u(0, .92)[1])))
    pixels(b, HEART, u(-.62, .28), r * .070, m=i), words(b, n, u(.26, .28), r * .105, m=i)
    for z, f in ((-.28, .9), (-.52, .55)):
        _line(b, m, [u(-.84, z - .09), u(.84, z - .09)], r * .03)
        for j in range(12):
            if j < 12 * f:
                _poly(b, k, box((u(-.82 + j * .138, 0)[0], u(-.72 + j * .138, 0)[0]), (u(0, z - .05)[1], u(0, z + .06)[1])))
    lay(b, m, 'raised'), b.put('inlay', np.maximum(i, k).astype(np.float32) / 255)


def cracked(b, c=(0, 0), r=1.75, seed=3, into='cut'):
    """A visor that stopped something: a hole, and what ran out of it."""
    rng, m = np.random.default_rng(seed), _new(b)
    n = 11
    A = np.sort(rng.uniform(0, 2 * math.pi, n) * .25 + np.linspace(0, 2 * math.pi, n, endpoint=False) * .98)
    _poly(b, m, [(c[0] + r * q * math.cos(a), c[1] + r * q * math.sin(a)) for a, q in zip(np.linspace(0, 2 * math.pi, 13, endpoint=False), rng.uniform(.10, .24, 13))])

    def run(p, a, L, w, deep):
        P = [np.array(p, float)]
        k = max(3, int(L / (r * .10)))
        for _ in range(k):
            a += rng.normal(0, .32)
            P.append(P[-1] + r * .11 * np.array([math.cos(a), math.sin(a)]))
            if deep and rng.random() < .34:
                run(P[-1], a + rng.choice((-1, 1)) * rng.uniform(.6, 1.2), L * rng.uniform(.25, .5), w * .6, deep - 1)
        _line(b, m, P, np.linspace(w, w * .25, len(P)))
    for a in A:
        run((c[0] + r * .16 * math.cos(a), c[1] + r * .16 * math.sin(a)), a, r * rng.uniform(.55, .95), r * .045, 2)
    lay(b, m, into)


def dither(b, xr, zr, dot=.10, up=True, into='inlay'):
    """Solid to nothing in a chessboard of dots: how this mod draws light, dust and distance."""
    B8 = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64
    nx, nz = int((xr[1] - xr[0]) / dot), int((zr[1] - zr[0]) / dot)
    rows = []
    for j in range(nz):
        t = (j + .5) / nz if up else 1 - (j + .5) / nz                   # from the top
        rows.append(''.join('1' if t * 1.06 > B8[j % 8, i % 8] else '0' for i in range(nx)))
    return pixels(b, rows, ((xr[0] + xr[1]) / 2, (zr[0] + zr[1]) / 2), dot, into)


def hazard(b, xr, zr, n=5, into='inlay'):
    """The stripe along anything that will hurt you, with a notched edge: the fists' housings and the box of small skeletons both have it."""
    m, s, h = _new(b), (xr[1] - xr[0]) / n, zr[1] - zr[0]
    for i in range(-1, n + 1):
        x = xr[0] + i * s
        _poly(b, m, [(x, zr[0]), (x + s * .5, zr[0]), (x + s * .5 + h * .7, zr[1]), (x + h * .7, zr[1])])
    q = _new(b)
    _poly(b, q, box(xr, zr))
    b.put(into, np.minimum(m, q).astype(np.float32) / 255)
    e = _new(b)
    for z in zr:
        _line(b, e, [(xr[0], z), (xr[1], z)], h * .07)
    for i in range(n * 2):
        x = xr[0] + (i + .5) * s / 2
        for z, d in ((zr[0], -1), (zr[1], 1)):
            _poly(b, e, box((x - s * .13, x + s * .13), sorted((z, z + d * h * .11))))
    b.put('raised', e.astype(np.float32) / 255)


def ladder(b, xr, z, tall, into='raised', n=None):
    """The ladder that comes off an arrow: two rails of squares, a rung between each pair."""
    m = _new(b)
    n = n or max(3, int((xr[1] - xr[0]) / (tall * .40)))
    s = (xr[1] - xr[0]) / n
    for i in range(n):
        x = xr[0] + (i + .5) * s
        for q in (.10, .90):
            _poly(b, m, box((x - s * .42, x + s * .42), (z + tall * (q - .10), z + tall * (q + .10)))), _dot(b, m, (x, z + tall * q), s * .10, 0)
        _line(b, m, [(x, z + tall * .2), (x, z + tall * .8)], s * .30)
    return lay(b, m, into)


def zigzag(b, xr, z, tall, n=6, into='inlay', w=.13):
    """A bolt that cannot decide: the sharp zigzag of its lightning, struck twice."""
    x = np.linspace(xr[0], xr[1], n + 1)
    P = [(q, z + tall * (.12 if i % 2 else .88)) for i, q in enumerate(x)]
    m, k = _new(b), _new(b)
    for a, e in zip(P, P[1:]):
        _line(b, m, [a, e], tall * w)
        _line(b, k, [(a[0], a[1] - tall * .26), (e[0], e[1] - tall * .26)], tall * w * .4)
    b.put(into, np.maximum(m, k).astype(np.float32) / 255)


def cover_line(b, c=(0, 0), r=1.75, lines=('YOUR GUN', 'WANTS ITS', 'OWN GUN'), into='inlay'):
    """A strapline off a magazine's cover, as a sticker."""
    m = _new(b)
    for i, t in enumerate(lines):
        w = sum(len(FONT.get(ch, '000').split()[0]) + 1 for ch in t)
        d = min(r * 1.85 / w, r * .085)
        words(b, t, (c[0], c[1] + r * (.56 - i * .56)), d, m=m)
    b.put(into, m.astype(np.float32) / 255)
    e = _new(b)
    P = cut_box(c, r, r * .92, r * .12)
    for a, q in zip(P, P[1:] + P[:1]):
        _line(b, e, [a, q], r * .035)
    b.put('raised', e.astype(np.float32) / 255)


def punch(b, c=(0, 0), r=1.75, into='raised'):
    """The other hand's turn: a fist in a banded sleeve, and where it was a moment ago."""
    m, l, u = _new(b), _new(b), lambda x, z: (c[0] + r * x, c[1] + r * z)
    _poly(b, m, spline([u(-.02, -.50), u(-.06, .10), u(.08, .54), u(.40, .60), u(.50, .0), u(.40, -.60)], 8, closed=True))
    for i in range(4):                                         # four fingers folded, seen end on
        _line(b, m, [u(.46, .42 - i * .28), u(.86 - .03 * i, .42 - i * .28)], r * .245)
    _line(b, l, [u(.50, .60), u(.50, -.58)], r * .035)
    k = _new(b)
    _line(b, k, spline([u(.10, -.02), u(.40, .05), u(.66, .16)], 8), r * .34, r * .26)
    m = np.minimum(m, 255 - k)
    _line(b, m, spline([u(.08, -.04), u(.38, .03), u(.64, .14)], 8), r * .26, r * .19)
    l = np.minimum(l, 255 - k)
    for k, x in enumerate((-.20, -.42, -.64)):
        w = .60 - .03 * k
        _poly(b, m, [u(x - .085, -w), u(x + .085, -w), u(x + .085, w), u(x - .085, w)])
    for z, L in ((.42, .16), (.14, .22), (-.14, .18), (-.42, .12)):
        _line(b, m, [u(-.80 - L, z), u(-.80, z)], r * .015, r * .085)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


_f = dict(proud='own')
W = (-1.75, 1.75)
RED, CYAN, BLACK, CREAM = (.42, .035, .020), (.05, .75, .95), (.012, .012, .014), (.80, .78, .70)
# name: (how it is drawn, what on, blood 0, how it is cut)
SHEET = dict(crate_mark=(crate_mark, 'crate_wood', 0, dict(paint=True, gold=(.022, .010, .008))), maker=(maker, 'blast_tan', 0, _f), heat=(heat, 'monk_white', 0, dict(proud='own', paint=True, gold=(.78, .020, .012))), keycard=(keycard, 'arti_blue', 0, dict(proud=(.86, .87, .90), polish=1.0, paint=True, gold=(.95, .30, .03))),
             quad=(quad, 'monk_white', 0, dict(proud='own', paint=True, gold=(.16, .72, .03))), block=(block, 'visor_blue', 0, dict(proud='own', paint=True, gold=(.45, .55, 1.0))), counter=(counter, 'hud_glass', 0, dict(proud=(.42, .58, .70), polish=1.0, wake=CYAN, gold=CYAN)),
             cracked=(cracked, 'visor_blue', 0, {}), dither=((lambda b: dither(b, W, W, .125)), 'arti_blue', 0, dict(paint=True, gold=(.010, .016, .080))), hazard=((lambda b: (hazard(b, W, (.25, 1.25)), hazard(b, W, (-1.25, -.25), 7))), 'module_orange', 0, dict(paint=True, gold=BLACK)),
             ladder=((lambda b: ladder(b, W, -.9, 1.8)), 'crate_wood', 0, _f), zigzag=((lambda b: (zigzag(b, W, .15, 1.3), zigzag(b, W, -1.4, 1.3, 9))), 'visor_pink', 0, dict(paint=True, gold=CREAM)), cover_line=(cover_line, 'arti_blue', 0, dict(proud='own', paint=True, gold=CREAM)), punch=(punch, 'monk_white', 0, dict(proud=(.10, .11, .16), polish=1.0)))
