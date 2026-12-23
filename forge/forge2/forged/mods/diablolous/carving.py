"""What Diablolous Ex puts on its walls, its screens and the inside of its lifts. Drawn new; docs/mods/diablolous/KIT.md says which picture each came from. No company's name, nobody's face."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
F = lambda m: m.astype(np.float32) / 255
TAU = 2 * math.pi
L = np.linspace
pol = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
CJK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'


def kanji(b, m, text, at, size, down=False):
    """Signs in Japanese, each `size` cm square, across or down."""
    f = ImageFont.truetype(CJK, 300)
    for k, ch in enumerate(text):
        im = Image.new('L', (420, 420))
        ImageDraw.Draw(im).text((210, 210), ch, 255, font=f, anchor='mm')
        o = (k - (len(text) - 1) / 2) * size
        x, z = (at[0], at[1] - o) if down else (at[0] + o, at[1])
        s = size * b.k / 330
        u, v = (x - b.x0) * b.k, (z - b.z0) * b.k
        A = np.array([[s, 0, u - 210 * s], [0, -s, v + 210 * s]], np.float32)
        m[:] = np.maximum(m, cv2.warpAffine(np.asarray(im), A, (b.w, b.h), flags=cv2.INTER_AREA))


def cut(P, e):
    return [(x - e * np.sign(x), z - e * np.sign(z)) for x, z in P]


def oni(b):
    """DORD: DEMON, on a roller door, in the only language that gets it into one letter."""
    m, l = _new(b), _new(b)
    for k in range(12):
        _poly(b, m, box((-1.76, 1.76), (-1.74 + .295 * k, -1.74 + .295 * k + .235)))
    kanji(b, l, '鬼', (0, .02), 2.7)
    b.put('raised', F(m)), b.put('inlay', F(l))


def push(b):
    """SWTCHI: it says PUSH. So people do."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-1.05, 1.05), (-1.70, 1.70))), _poly(b, m, box((-.86, .86), (-1.51, 1.51)), 0)
    a = _new(b)
    _poly(b, l, box((-.76, .76), (-1.41, 1.41))), kanji(b, a, '押す', (0, 0), 1.22, down=True)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(a)))


def lift(b):
    """HOLOH: two people going up."""
    m = _new(b)
    R = lambda e: C((-1.0 + e, -1.35), (-1.0 + e, 1.35), (-.78, 1.70 - e), (.78, 1.70 - e), (1.0 - e, 1.35), (1.0 - e, -1.35), (.78, -1.70 + e), (-.78, -1.70 + e))
    _poly(b, m, R(0)), _poly(b, m, R(.10), 0)
    _poly(b, m, box((-.72, .72), (-.10, 1.30))), _poly(b, m, box((-.63, .63), (-.01, 1.21)), 0), _poly(b, m, box((-.46, .46), (.10, .18)))
    for x in (-.24, .24):
        _dot(b, m, (x, 1.02), .10), _poly(b, m, box((x - .15, x + .15), (.58, .88))), _poly(b, m, box((x - .10, x - .015), (.24, .62))), _poly(b, m, box((x + .015, x + .10), (.24, .62)))
    for k in range(5):
        _poly(b, m, box((-.70, .70), (-1.34 + .22 * k, -1.34 + .22 * k + .06 + .025 * k)))
    b.put('inlay', F(m))


def readout(b):
    """HOLOB: numbers nobody asked for, in the air, all night."""
    m, a = _new(b), _new(b)

    def pane(x0, x1, z0, z1, c=.18):
        P = [(x0, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1), (x0 + c, z1), (x0, z1 - c)]
        _line(b, m, P + P[:2], .045)
    pane(-1.72, .42, .62, 1.70), pane(.56, 1.72, .62, 1.70), pane(-1.72, -.70, -.62, .48), pane(-.56, 1.72, -.62, .48), pane(-1.72, 1.72, -1.70, -.76)
    rng = np.random.default_rng(7)
    for k in range(15):
        x, h = -.44 + .092 * k, .78 * math.exp(-((k - 4) / 4.2) ** 2) + rng.uniform(.04, .15)
        _poly(b, m, box((x, x + .065), (-.52, -.52 + h)))
    for k in range(5):
        _poly(b, m, box((.68, .68 + rng.uniform(.4, .92)), (.78 + .17 * k, .85 + .17 * k)))
    _poly(b, m, C((-1.50, .92), (-1.30, 1.42), (-.88, 1.52), (-.52, 1.30), (-.18, 1.34), (.20, 1.05), (-.12, .84), (-.60, .80), (-.94, .98), (-1.22, .78)))
    for r in (.13, .24):
        _dot(b, m, (-1.21, -.04), r + .10, line=.05)
    _line(b, m, [(-1.21, -.50), (-1.21, .40)], .035), _line(b, m, [(-1.62, -.04), (-.80, -.04)], .035)
    P = [(-1.56 + .165 * k, -1.22 + rng.normal(0, .13) + (.28 if k in (6, 13) else 0)) for k in range(20)]
    _line(b, m, P, .05), kanji(b, a, '死', (1.36, .16), .50)
    b.put('inlay', np.maximum(F(m), F(a)))


def invaders(b):
    """ARCDD: in the lounge, next to the drinks. It is always this wave."""
    A = ['.######.', '########', '#..##..#', '#..##..#', '###..###', '.######.', '.#.##.#.', '##....##']                    # ours: a head on three legs
    m = _new(b)
    s = .062
    for r in range(3):
        for c in range(5):
            if (r, c) in ((0, 3), (1, 1)):
                continue
            for j, row in enumerate(A):
                for i, ch in enumerate(row):
                    if ch == '#':
                        x, z = -1.52 + .64 * c + s * i, 1.52 - .66 * r - s * j
                        _poly(b, m, box((x, x + s * 1.03), (z - s * 1.03, z)))
    for x in (-1.2, .0, 1.2):
        _poly(b, m, [(x - .26, -.92), (x - .26, -.70), (x - .15, -.58), (x + .15, -.58), (x + .26, -.70), (x + .26, -.92), (x + .13, -.92), (x + .13, -.80), (x - .13, -.80), (x - .13, -.92)])
    _poly(b, m, [(.32, -1.62), (.32, -1.44), (.52, -1.44), (.52, -1.32), (.64, -1.32), (.64, -1.44), (.84, -1.44), (.84, -1.62)]), _poly(b, m, box((.56, .60), (-1.14, -.42))), _line(b, m, [(-1.72, -1.72), (1.72, -1.72)], .04)
    b.put('inlay', F(m))


def cubes(b):
    """BUILDD: the lobby wall. It cost more than you did."""
    m, l = _new(b), _new(b)
    r = .50
    h = r * math.sqrt(3) / 2
    for j in range(-3, 4):
        for i in range(-3, 4):
            x, z = i * 2 * h + (h if j % 2 else 0), j * 1.5 * r
            p = [pol((x, z), r * .965, math.pi / 2 + TAU * k / 6) for k in range(6)]
            _poly(b, m, [p[0], p[1], (x, z), p[5]]), _poly(b, l, [p[1], p[2], p[3], (x, z)])
    k = np.clip(b.inside(box((-1.76, 1.76), (-1.76, 1.76))) * 40, 0, 1)
    b.put('raised', F(m) * k), b.put('cut', F(l) * k * .6)


def kill_it(b):
    """DECG: a sticker. IT put it on the server."""
    m = _new(b)
    P = ['..########..', '.##########.', '############', '############', '##...##...##', '##...##...##', '#####..#####', '.###....###.', '..########..', '..#.#..#.#..', '..#.#..#.#..']
    s = .185
    _poly(b, m, box((-1.62, 1.62), (-1.66, 1.70))), _poly(b, m, box((-1.50, 1.50), (-1.54, 1.58)), 0)
    for j, row in enumerate(P):
        for i, ch in enumerate(row):
            if ch == '#':
                x, z = -1.11 + s * i, 1.44 - s * j
                _poly(b, m, box((x, x + s * 1.01), (z - s * 1.01, z)))
    _poly(b, m, box((-1.38, 1.38), (-1.42, -.74)))
    a = b.inlay.copy()
    b.words('REBOOT', (0, -1.08), .33, 'inlay', kind='plain', track=.06)
    t = b.inlay.copy()
    b.inlay = a
    b.put('inlay', F(m) * (1 - t))


def edge_plate(b):
    """FLORE: the end of the floor. It is a long way down to the street."""
    m, l = _new(b), _new(b)
    H = lambda x, z: [(-x, 0), (-x + z, z), (x - z, z), (x, 0), (x - z, -z), (-x + z, -z)]
    for z in (1.42, -1.42):
        _line(b, l, [(-1.76, z), (1.76, z)], .07)
    for z in L(-1.18, 1.18, 8):
        for x in L(-1.62, 1.62, 14):
            if abs(x) + abs(z) > 1.98 or abs(z) > .88:
                _poly(b, m, box((x - .07, x + .07), (z - .035, z + .035)))
    s, h = _new(b), _new(b)
    for k in range(-6, 7):
        _poly(b, s, [(k * .52, -.72), (k * .52 + .27, -.72), (k * .52 + .27 + .84, .72), (k * .52 + .84, .72)])
    _poly(b, h, H(1.58, .70)), _poly(b, h, H(.62, .20), 0)
    _poly(b, l, box((-.34, .34), (-.09, .09)))
    o = _new(b)
    _line(b, o, H(1.70, .80) + H(1.70, .80)[:2], .055)
    b.put('raised', F(m)), b.put('inlay', np.maximum(np.maximum(F(l), F(np.minimum(s, h))), F(o)))


def waves(b):
    """SHOWB: on the bathroom door, in case the word was not enough."""
    m = _new(b)
    for k, z in enumerate((.62, -.12, -.86)):
        x = L(-1.80, 1.80, 90)
        y = z + .26 * np.abs(np.sin((x + .35 * k) * 1.75)) ** .8
        _poly(b, m, list(zip(x, y)) + [(1.80, z - .34), *zip(x[::-1], y[::-1] - .46 - .06 * np.sin(x[::-1] * 3))])
    kanji(b, m, 'トイレ', (-.62, 1.32), .52)
    b.put('inlay', F(m) * np.clip(b.inside(box((-1.76, 1.76), (-1.76, 1.76))) * 40, 0, 1))


def night_map(b):
    """CITYA: the view, straight down."""
    rng, m, l = np.random.default_rng(23), _new(b), _new(b)
    c = np.array((.25, .15))
    for r in (.42, .86, 1.36, 1.95, 2.6):
        _line(b, m, [pol(c, r * (1 + .04 * math.sin(3 * a + r)), a) for a in L(0, TAU, 60)], .045 if r != 1.36 else .10)
    for k in range(13):
        a = TAU * k / 13 + rng.uniform(-.12, .12)
        P = [pol(c, r, a + .10 * math.sin(r * 2 + k)) for r in L(.2, 3.2, 14)]
        _line(b, m, P, .10 if k % 4 == 0 else .040)
        for r in L(.5, 2.4, 9):
            if rng.random() < .75:
                t = a + rng.uniform(.06, .20) / r
                _line(b, m, [pol(c, r, t), pol(c, r + rng.uniform(.1, .26), t)], .028)
    for _ in range(26):
        p = rng.uniform(-1.7, 1.7, 2)
        _dot(b, l, p, rng.uniform(.03, .07))
    k = np.clip(b.inside(box((-1.76, 1.76), (-1.76, 1.76))) * 40, 0, 1)
    b.put('inlay', np.maximum(F(m), F(l)) * k)


def pad_h(b):
    """HELIA: the boss does not use the stairs."""
    m = _new(b)
    _dot(b, m, (0, 0), 1.46, line=.13)
    for s in (1, -1):
        _poly(b, m, box(sorted((s * .34, s * .66)), (-.72, .72)))
        for t in (1, -1):
            _poly(b, m, [(s * 1.76, t * 1.76), (s * 1.30, t * 1.76), (s * 1.30, t * 1.66), (s * 1.66, t * 1.66), (s * 1.66, t * 1.30), (s * 1.76, t * 1.30)])
    _poly(b, m, box((-.40, .40), (-.13, .13)))
    b.put('inlay', F(m))


def seams(b):
    """WALLG2, FLORM: a wall that comes off in pieces, and where to put the key."""
    m, l = _new(b), _new(b)
    for P in ([(-1.76, .52), (-.50, .52), (-.30, .32), (1.76, .32)], [(-.30, .32), (-.30, -1.76)], [(.62, 1.76), (.62, .32)], [(-1.76, -.88), (-.30, -.88)], [(.92, .32), (.92, -.52), (1.10, -.70), (1.76, -.70)]):
        _line(b, m, P, .045)
    for k in range(4):
        _poly(b, m, box((-1.55 + .18 * k, -1.46 + .18 * k), (-1.52, -1.22)))
    for z in (-1.46, -1.26, -1.06):
        _poly(b, m, box((.98, 1.52), (z, z + .08)))
    for p in ((-1.55, 1.52), (.42, 1.52), (1.55, 1.52), (-1.55, .28), (-.50, -.66), (1.52, .10)):
        _dot(b, m, p, .055)
    for p in ((1.32, .82), (-.02, -.02), (-1.50, -.66)):
        _poly(b, l, box((p[0] - .11, p[0] + .11), (p[1] - .11, p[1] + .11)))
    b.border(box((-1.85, 1.85), (-1.85, 1.85)), .04, .05)
    b.put('cut', F(m)), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
AMBER, CYAN, INK, OWN = (.95, .42, .020), (.015, .520, .950), (.010, .011, .012), dict(proud='own', stand=.13)
SHEET = dict(oni=(oni, 'corp_dark', 0, dict(**OWN, **_p(.80, .36, .025))), push=(push, 'corp_dark', 0, dict(**OWN, **_l(AMBER))), lift=(lift, 'screen_black', 0, _l(AMBER)), readout=(readout, 'screen_black', 0, _l(CYAN)), invaders=(invaders, 'screen_black', 0, _l((1.0, .05, .16))), cubes=(cubes, 'corp_dark', 0, dict(proud='own', stand=.16)),
             kill_it=(kill_it, 'corp_white', 0, _p(*INK)), edge_plate=(edge_plate, 'corp_dark', 0, dict(**OWN, **_p(.82, .38, .020))), waves=(waves, 'corp_white', 0, _p(.020, .20, .22)), night_map=(night_map, 'screen_black', 0, _l((1.0, .42, .06))), pad_h=(pad_h, 'corp_dark', 0, _p(.72, .36, .04)), seams=(seams, 'corp_grey', 0, _p(.85, .40, .02)))
