"""What doomablo writes on things: how good it is, what it does, whose it was. Drawn new; docs/mods/doomablo/KIT.md says which picture or script each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
F = lambda m: m.astype(np.float32) / 255
TAU = 2 * math.pi
L = np.linspace
pol = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def loot_card(b):
    """What you stop to read with something chewing on you."""
    m = _new(b)
    for e in (0, .10):
        _poly(b, m, [(-1.72 + e, -1.45 + e), (-1.45 + e * .6, -1.72 + e), (1.45 - e * .6, -1.72 + e), (1.72 - e, -1.45 + e), (1.72 - e, 1.45 - e), (1.45 - e * .6, 1.72 - e), (-1.45 + e * .6, 1.72 - e), (-1.72 + e, 1.45 - e)], 0 if e else 255)
    _line(b, m, [(-1.35, .80), (1.35, .80)], .05), _poly(b, m, [(0, .92), (.14, .80), (0, .68), (-.14, .80)])
    for z in (.36, -.16, -.68, -1.20):
        _poly(b, m, [(-1.36, z), (-1.26, z + .10), (-1.16, z), (-1.26, z - .10)])
    b.put('inlay', F(m)), b.words('LEGENDARY', (0, 1.22), .27, 'inlay', kind='plain', track=.03)
    for z, t in ((.36, '+24% DAMAGE'), (-.16, '+8 PELLETS'), (-.68, '+1 REGRET'), (-1.20, '-3% RECOIL')):
        b.words(t, (.22, z), .205, 'inlay', kind='plain', track=.02)


def _gem(b, m, l, c, r, lit):
    _poly(b, m, [pol(c, r * 1.42, TAU * k / 8 + TAU / 16) for k in range(8)]), _poly(b, m, [pol(c, r * 1.12, TAU * k / 8 + TAU / 16) for k in range(8)], 0)
    for k in range(4):
        _dot(b, m, pol(c, r * 1.32, TAU * k / 4 + TAU / 8), r * .28)
    if lit:
        _poly(b, l, [pol(c, r * .92, TAU * k / 8 + TAU / 16) for k in range(8)])
        for k in range(8):
            _line(b, l, [pol(c, r * .50, TAU * k / 8 + TAU / 16), pol(c, r * .95, TAU * k / 8 + TAU / 16)], r * .07, on=0)
        P = [pol(c, r * .50, TAU * k / 8 + TAU / 16) for k in range(9)]
        _line(b, l, P, r * .07, on=0)


def sockets(b):
    """Six steps from rubbish to worth dying for. You are on the fourth."""
    m, l = _new(b), _new(b)
    for k in range(6):
        _gem(b, m, l, (-1.12 + 1.12 * (k % 3), .62 - 1.24 * (k // 3)), .33 + .02 * k, k < 4)
    _line(b, m, [(-1.6, 0), (-.25, 0)], .06), _line(b, m, [(.25, 0), (1.6, 0)], .06), _poly(b, m, [(0, .16), (.18, 0), (0, -.16), (-.18, 0)])
    b.put('raised', F(m)), b.put('inlay', F(l))


def vampirism(b):
    """The suffix everybody wants: it drinks for you."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        _poly(b, m, C((s * .02, 1.02), (s * .55, 1.28), (s * 1.22, .98), (s * 1.58, .42), (s * 1.15, .55), (s * .62, .62), (s * .02, .52)))
        _poly(b, m, C((s * .02, -.62), (s * .62, -.70), (s * 1.12, -.30), (s * 1.52, .20), (s * 1.18, -.68), (s * .60, -1.10), (s * .02, -1.12)))
        _poly(b, m, [(s * .42, .62), (s * .88, .56), (s * .60, -.38)]), _poly(b, m, [(s * .06, .56), (s * .34, .60), (s * .22, .22)])
        _poly(b, m, [(s * .72, -.62), (s * 1.02, -.42), (s * .92, -.02)])
    _poly(b, l, C((.60, -.44), (.74, -.92), (.72, -1.22), (.60, -1.34), (.48, -1.22), (.46, -.92)))
    b.put('inlay', np.maximum(F(m) * (1 - cv2.dilate(F(l), np.ones((9, 9)))), F(l)))


def tesla(b):
    """Of Tesla: two posts and an argument between them."""
    rng, m, l = np.random.default_rng(11), _new(b), _new(b)
    for s in (1, -1):
        _poly(b, m, box(sorted((s * 1.02, s * 1.42)), (-1.62, .30)))
        for k in range(5):
            _poly(b, m, box(sorted((s * .92, s * 1.52)), (-1.40 + .34 * k, -1.26 + .34 * k)))
        _dot(b, m, (s * 1.22, .68), .42)
    for z1, w in ((.85, .10), (.62, .07), (.42, .05)):
        x = L(-.86, .86, 12)
        z = z1 + rng.normal(0, .20, 12) * np.sin(L(0, math.pi, 12))
        _line(b, l, list(zip(x, z)), w)
        for k in (3, 6, 8):
            _line(b, l, [(x[k], z[k]), (x[k] + .16, z[k] - .30), (x[k] + .06, z[k] - .52)], w * .6)
    b.put('raised', F(m)), b.put('inlay', F(l))


def flechettes(b):
    """Of Flechettes: a sheaf of darts, spreading."""
    m = _new(b)
    for a in L(-26, 26, 5):
        t = math.radians(90 - a)
        d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        o = np.array([0, -2.1])
        q = lambda r, w: o + d * r + n * w
        _poly(b, m, [q(3.72, 0), q(3.05, .10), q(3.05, -.10)]), _line(b, m, [q(3.1, 0), q(1.35, 0)], .085)
        for s in (1, -1):
            _poly(b, m, [q(1.85, s * .04), q(1.42, s * .20), q(1.02, s * .20), q(1.25, s * .04)])
    b.put('inlay', F(m))


def level_up(b):
    """One point. Spend it badly."""
    m = _new(b)
    for k, w in enumerate((1.35, 1.05, .75)):
        z = -1.40 + .62 * k
        _poly(b, m, [(0, z + .62), (w, z), (w, z - .30), (0, z + .30), (-w, z - .30), (-w, z)])
    _poly(b, m, [pol((0, .90), .46 if k % 2 == 0 else .19, math.pi / 2 + TAU * k / 10) for k in range(10)])
    for s in (1, -1):
        for k in range(3):
            _line(b, m, [pol((0, .90), .62, math.pi / 2 - s * (.75 + .42 * k)), pol((0, .90), .88 - .10 * k, math.pi / 2 - s * (.75 + .42 * k))], .06)
    b.put('inlay', F(m))


def level_plate(b):
    """Over its head, before the bar: what it is, and how far above you."""
    m, l = _new(b), _new(b)
    _poly(b, m, [(-1.72, -.42), (-1.52, -.62), (1.52, -.62), (1.72, -.42), (1.72, -1.02), (1.52, -1.22), (-1.52, -1.22), (-1.72, -1.02)]), _poly(b, m, [(-1.60, -.52), (1.60, -.52), (1.60, -1.12), (-1.60, -1.12)], 0)
    _poly(b, l, [(-1.52, -.60), (.72, -.60), (.58, -1.04), (-1.52, -1.04)])
    for s in (1, -1):
        _poly(b, m, [(s * 1.72, -.36), (s * 1.95, -.82), (s * 1.72, -1.28), (s * 1.50, -.82)])
    b.put('raised', F(m)), b.words('LV 27', (0, .92), .62, 'inlay', kind='plain', track=.05), b.words('OF BARRELS', (0, .02), .30, 'inlay', kind='plain', track=.05), b.put('inlay', F(l))


def inferno(b):
    """TELOA0: eight arms of fire in an iron cross. Use it and the room is empty."""
    m, l = _new(b), _new(b)
    for k in range(4):
        a = TAU * k / 4
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        q = lambda r, w: d * r + n * w
        _poly(b, m, [q(0, -.46), q(1.05, -.46), q(1.30, -.62), q(1.72, -.62), q(1.72, .62), q(1.30, .62), q(1.05, .46), q(0, .46)])
        _poly(b, l, [q(0, -.13), q(1.30, -.10), q(1.48, 0), q(1.30, .10), q(0, .13)])
        t = a + TAU / 8
        _dot(b, m, pol((0, 0), .80, t), .34), _poly(b, l, [pol((0, 0), .1, t - .8), pol((0, 0), .92, t), pol((0, 0), .1, t + .8)])
    _dot(b, l, (0, 0), .24), _dot(b, m, (0, 0), 1.36, line=.20)
    b.put('raised', F(m) * (1 - F(l))), b.put('inlay', F(l))


def hourglass(b):
    """SALVA0: it gives you back the minute you wasted."""
    m = _new(b)
    _dot(b, m, (0, 0), 1.62, line=.10)
    for s in (1, -1):
        _poly(b, m, box((-.88, .88), sorted((s * 1.02, s * 1.18)))), _line(b, m, [(s * .74, 1.0), (s * .74, -1.0)], .08)
        _line(b, m, spline([(-.54, s * .98), (-.50, s * .58), (-.07, s * .10), (-.05, 0)], 8), .07), _line(b, m, spline([(.54, s * .98), (.50, s * .58), (.07, s * .10), (.05, 0)], 8), .07)
    _poly(b, m, [(-.42, .52), (.42, .52), (.08, .16), (-.08, .16)]), _poly(b, m, spline([(-.46, -.94), (-.30, -.70), (0, -.44), (.30, -.70), (.46, -.94)], 6)), _line(b, m, [(0, .16), (0, -.5)], .04)
    b.put('inlay', F(m))


def sentry_stencil(b):
    """On the lid: what is in it, which way up, how long you have."""
    m = _new(b)
    _poly(b, m, box((-.62, .30), (.72, 1.28))), _poly(b, m, box((.36, 1.35), (.90, 1.10))), _poly(b, m, [(-.70, .78), (-.98, .70), (-.98, 1.30), (-.70, 1.22)])
    _poly(b, m, box((-.24, .0), (.30, .66)))
    for x in (-.95, -.12, .71):
        _line(b, m, [(-.12, .28), (x, -.52)], .10)
    _poly(b, m, box((-1.7, -1.42), (-1.62, 1.55))), _poly(b, m, box((1.42, 1.7), (-1.62, 1.55)))
    a = F(m)
    b.put('inlay', a), b.words('SENTRY', (0, -.92), .42, 'inlay', kind='plain', track=.05), b.words('STAND BACK', (0, -1.40), .23, 'inlay', kind='plain', track=.03)
    cut = 1 - np.clip(b.inside(box((-1.8, 1.8), (-1.02, -.96))) * 60, 0, 1)                    # the bridge every stencil has
    b.inlay = b.inlay * cut


def forty(b):
    """40BXA0: burnt into the front board."""
    b.words('40 MM', (0, .30), .68, 'inlay', kind='plain', track=.05)
    m = _new(b)
    for k in range(5):
        x = -1.2 + .6 * k
        _poly(b, m, box((x - .17, x + .17), (-1.35, -.92))), _poly(b, m, spline([(x - .17, -.86), (x - .15, -.62), (x, -.44), (x + .15, -.62), (x + .17, -.86)], 6)), _poly(b, m, box((x - .21, x + .21), (-1.46, -1.38)))
    _line(b, m, [(-1.65, 1.15), (1.65, 1.15)], .07), _line(b, m, [(-1.65, 1.40), (1.65, 1.40)], .07)
    n = cv2.resize(np.random.default_rng(6).random((60, 60)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.put('inlay', F(m))
    b.inlay = b.inlay * np.clip((n - .10) * 9, 0, 1)


def hazard_box(b):
    """RLGGA0: the rail gun's case: stripes round a black plate, and a dial you should not turn."""
    m, l = _new(b), _new(b)
    for k in range(-8, 9):
        _poly(b, l, [(k * .52 - 2, -2), (k * .52 - 1.74, -2), (k * .52 + 2.26, 2), (k * .52 + 2, 2)])
    keep = _new(b)
    _poly(b, keep, box((-1.75, 1.75), (-1.75, 1.75))), _poly(b, keep, box((-1.22, 1.22), (-1.22, 1.22)), 0)
    _poly(b, m, box((-1.16, 1.16), (-1.16, 1.16))), _poly(b, m, box((-1.06, 1.06), (-1.06, 1.06)), 0)
    a = F(np.minimum(l, keep))
    d = _new(b)
    for k in range(9):
        t = math.radians(210 - 30 * k)
        _line(b, d, [pol((0, -.15), .66, t), pol((0, -.15), .90 if k % 4 == 0 else .82, t)], .07)
    _line(b, d, [(0, -.15), pol((0, -.15), .62, math.radians(22))], .09), _dot(b, d, (0, -.15), .13), _poly(b, d, box((-.42, .42), (-.86, -.68)))
    b.put('raised', F(m)), b.put('inlay', np.maximum(a, F(d)))


def loot_beam(b):
    """You can see it from two rooms away, and you will go."""
    m = _new(b)
    _poly(b, m, [(-.16, -.98), (.16, -.98), (.11, 1.72), (-.11, 1.72)])
    for k, (r, w) in enumerate(((.52, .09), (1.0, .07), (1.5, .05))):
        _line(b, m, [(r * math.cos(t), -1.05 + .30 * r * math.sin(t)) for t in L(0, TAU, 60)], w)
    for x, z, r in ((-.72, .95, .26), (.62, 1.32, .18), (.88, .25, .30), (-.48, .05, .15), (-1.12, .30, .14), (1.32, 1.05, .13), (.42, -.42, .12)):
        _poly(b, m, [(x, z + r), (x + r * .16, z + r * .16), (x + r, z), (x + r * .16, z - r * .16), (x, z - r), (x - r * .16, z - r * .16), (x - r, z), (x - r * .16, z + r * .16)])
    for s in (1, -1):
        _line(b, m, [(s * .34, -.72), (s * .28, 1.55)], .04)
    b.put('inlay', F(m))


def looped_cross(b):
    """FSTMA0: on the Tome of Change: plates at its corners, a clasp, the old sign with a ring for a head."""
    m = _new(b)
    _line(b, m, [(.0 + .40 * math.cos(t), .82 + .50 * math.sin(t)) for t in L(0, TAU, 50)], .20)
    _poly(b, m, [(-.10, .34), (.10, .34), (.24, -1.35), (-.24, -1.35)]), _poly(b, m, [(-1.0, .02), (-.12, .13), (-.12, .29), (-1.0, .40)]), _poly(b, m, [(1.0, .02), (.12, .13), (.12, .29), (1.0, .40)])
    for s in (1, -1):
        for t in (1, -1):
            _poly(b, m, [(s * 1.72, t * 1.72), (s * .92, t * 1.72), (s * 1.12, t * 1.40), (s * 1.40, t * 1.12), (s * 1.72, t * .92)]), _dot(b, m, (s * 1.46, t * 1.46), .08, 0)
    b.put('raised', F(m))


_p = lambda *c: dict(paint=True, gold=c)
GOLD, WHITE, INK = (1.0, .56, .08), (.72, .72, .70), (.012, .011, .010)
SHEET = dict(loot_card=(loot_card, 'tome_hide', 0, _p(.95, .46, .05)), sockets=(sockets, 'common_iron', 0, dict(proud=(.62, .40, .12), polish=1.4, paint=True, gold=(.42, .02, .80), wake=(.55, .05, 1.0), stand=.13)), vampirism=(vampirism, 'common_iron', 0, _p(.62, .008, .010)),
             tesla=(tesla, 'common_iron', 0, dict(proud=(.62, .40, .12), polish=1.3, paint=True, gold=(.10, .55, 1.0), wake=(.1, .5, 1.0), stand=.14)), flechettes=(flechettes, 'field_olive', 0, _p(*WHITE)), level_up=(level_up, 'revolver_blue', 0, _p(*GOLD)),
             level_plate=(level_plate, 'tome_hide', 0, dict(proud=(.60, .38, .11), polish=1.3, paint=True, gold=(.78, .020, .016))), inferno=(inferno, 'tome_hide', 0, dict(proud=(.46, .46, .48), polish=1.3, paint=True, gold=(1.0, .035, .015), wake=(1.0, .04, .015), stand=.14)),
             hourglass=(hourglass, 'revolver_blue', 0, _p(.12, .58, 1.0)), sentry_stencil=(sentry_stencil, 'sentry_tin', 0, _p(.050, .085, .025)), forty=(forty, 'crate_plank', 0, _p(*INK)), hazard_box=(hazard_box, 'common_iron', 0, dict(proud=(.30, .30, .32), polish=1.2, paint=True, gold=(.92, .42, .02))),
             loot_beam=(loot_beam, 'tome_hide', 0, _p(1.0, .55, .08)), looped_cross=(looped_cross, 'tome_hide', 0, dict(proud=(.72, .42, .10), polish=1.6, stand=.12)))
