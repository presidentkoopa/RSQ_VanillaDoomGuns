"""What QCDE prints on its boxes, its screens and its walls after a match. Drawn new; docs/mods/qcde/KIT.md says which picture each came from. No game's badge or logo is here."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
F = lambda m: m.astype(np.float32) / 255
W = (-1.75, 1.75)
TAU = 2 * math.pi
pol = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def _shell(b, m, x, z, r, t):
    _poly(b, m, box((x - r, x + r), (z - t * .18, z + t * .5))), _poly(b, m, box((x - r, x + r), (z - t * .5, z - t * .24))), _poly(b, m, box((x - r * 1.25, x + r * 1.25), (z - t * .56, z - t * .48)))


def _rocket(b, m, x, z, L):
    _poly(b, m, C((x - L * .5, z), (x - L * .5, z + L * .11), (x + L * .22, z + L * .13), (x + L * .5, z), (x + L * .22, z - L * .13), (x - L * .5, z - L * .11)))
    for s in (1, -1):
        _poly(b, m, [(x - L * .5, z + s * L * .08), (x - L * .20, z + s * L * .10), (x - L * .44, z + s * L * .27), (x - L * .56, z + s * L * .27)])


def _nail(b, m, x, z, L):
    _line(b, m, [(x - L * .45, z), (x + L * .28, z)], L * .09), _poly(b, m, [(x + L * .5, z), (x + L * .24, z + L * .055), (x + L * .24, z - L * .055)]), _line(b, m, [(x - L * .47, z - L * .11), (x - L * .47, z + L * .11)], L * .08)


def _bolt(b, m, c, r, on=255):
    u = lambda x, z: (c[0] + r * x, c[1] + r * z)
    _poly(b, m, [u(.22, 1.0), u(-.52, -.10), u(-.08, -.10), u(-.30, -1.0), u(.52, .18), u(.08, .18), u(.46, 1.0)], on)


def ammo_plates(b):
    """Four boxes, four pictures: nobody has time to read."""
    m, l = _new(b), _new(b)
    for (x, z) in ((-.9, .9), (.9, .9), (-.9, -.9), (.9, -.9)):
        R = lambda e: C((x - .78 + e, z - .40), (x - .78 + e, z + .40), (x - .40, z + .74 - e), (x + .40, z + .74 - e), (x + .78 - e, z + .40), (x + .78 - e, z - .40), (x + .40, z - .74 + e), (x - .40, z - .74 + e))
        _poly(b, m, R(0)), _poly(b, m, R(.12), 0)
        for s in (1, -1):
            for q in (.22, -.22):
                _poly(b, m, box(sorted((x + s * .76, x + s * .88)), (z + q - .09, z + q + .09)))
    for k in (-.27, 0, .27):
        _shell(b, l, -.9 + k, .9, .095, .78)
    _rocket(b, l, .9, .9, 1.12)
    for k in (.24, 0, -.24):
        _nail(b, l, -.9, -.9 + k, 1.0)
    _bolt(b, l, (.9, -.9), .50)
    b.put('raised', F(m)), b.put('inlay', F(l))


def rank_wings(b):
    """You are ahead. For now."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        for k in range(4):
            z0, L = .62 - .34 * k, 1.36 - .26 * k
            _poly(b, m, [(s * .42, z0), (s * (.42 + L), z0 + .46 - .05 * k), (s * (.30 + L * .82), z0 + .02), (s * .42, z0 - .27)])
    _poly(b, m, [(-.52, 1.10), (0, 1.55), (.52, 1.10), (.52, -.62), (0, -1.36), (-.52, -.62)])
    _poly(b, m, [(-.40, 1.02), (0, 1.36), (.40, 1.02), (.40, -.56), (0, -1.15), (-.40, -.56)], 0)
    b.put('inlay', F(m)), b.words('1', (0, .12), 1.05, 'inlay', kind='plain')


def scope_set(b):
    """Four ways to look at the same man."""
    m = _new(b)
    c = (-.9, .9)
    _dot(b, m, c, .62, line=.07), _dot(b, m, c, .08)
    for a in range(4):
        _line(b, m, [pol(c, .38, a * TAU / 4), pol(c, .82, a * TAU / 4)], .075)
    c = (.9, .9)
    for a in range(3):
        t = TAU * a / 3 + math.pi / 2
        _poly(b, m, [pol(c, .20, t), pol(c, .80, t - .20), pol(c, .70, t), pol(c, .80, t + .20)])
    _dot(b, m, c, .06)
    x, z = -.9, -.9
    for s in (1, -1):
        for t in (1, -1):
            _line(b, m, [(x + s * .70, z + t * .28), (x + s * .70, z + t * .70)], .09), _line(b, m, [(x + s * .70, z + t * .70), (x + s * .28, z + t * .70)], .09)
    _line(b, m, [(x - .2, z), (x + .2, z)], .07), _line(b, m, [(x, z - .2), (x, z + .2)], .07)
    x, z = .9, -.9
    for k, w in enumerate((.72, .50, .34, .20)):
        _line(b, m, [(x - w, z + .42 - .34 * k), (x - w * .28, z + .42 - .34 * k)], .06), _line(b, m, [(x + w * .28, z + .42 - .34 * k), (x + w, z + .42 - .34 * k)], .06)
    _line(b, m, [(x, z + .74), (x, z + .5)], .06), _dot(b, m, (x, z + .42), .05)
    b.put('inlay', F(m))


def pad_rings(b):
    """Stand here and you are up there."""
    m, l = _new(b), _new(b)
    for r, w in ((1.66, .10), (1.12, .16), (.52, .10)):
        _dot(b, m, (0, 0), r, line=w)
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        for q in (1.52, 1.0):
            d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            _poly(b, l, [d * q, d * (q - .34) + n * .34, d * (q - .34) + n * .15, d * (q - .17), d * (q - .34) - n * .15, d * (q - .34) - n * .34])
    for k in range(12):
        a = TAU * (k + .5) / 12
        _dot(b, m, pol((0, 0), 1.39, a), .06)
    _dot(b, l, (0, 0), .26)
    b.put('raised', F(m)), b.put('inlay', F(l))


def fight(b):
    """The word it starts with, leaning into it."""
    m = _new(b)
    P = lambda z0, z1, e: [(-1.74 + (z0 + 1) * .28 + e, z0), (1.52 + (z0 + 1) * .10 - e, z0), (1.52 + (z1 + 1) * .28 - e, z1), (-1.74 + (z1 + 1) * .28 + e, z1)]
    _poly(b, m, P(-.72, .62, 0)), _poly(b, m, P(-.62, .52, .10), 0)
    for k in range(6):
        x = -1.45 + k * .56
        _poly(b, m, [(x, .86), (x + .30, .86), (x + .44, 1.26), (x + .14, 1.26)]), _poly(b, m, [(x - .1, -1.38), (x + .20, -1.38), (x + .34, -.98), (x + .04, -.98)])
    b.put('inlay', F(m)), b.words('FIGHT', (.02, -.06), .56, 'inlay', kind='plain', track=.03)


def shaft(b):
    """What the lightning leaves: one white line and all its children."""
    rng, m = np.random.default_rng(8), _new(b)

    def child(p, a, L, w):
        for _ in range(max(2, int(L / .13))):
            a += rng.normal(0, .5)
            q = p + .13 * np.array([math.cos(a), math.sin(a)])
            _line(b, m, [p, q], w)
            p, w = q, w * .86
    for z0, w, n in ((.12, .15, 26), (1.12, .075, 22), (-1.05, .085, 22)):
        x = np.linspace(-1.75, 1.75, n)
        z = z0 + np.convolve(rng.normal(0, .26, n + 2), (.3, .4, .3), 'valid') * 1.25
        _line(b, m, list(zip(x, z)), w)
        for k in range(2, n - 2, 3):
            child(np.array([x[k], z[k]]), rng.choice([-1, 1]) * rng.uniform(.5, 1.0), rng.uniform(.35, .8), w * .55)
    a = F(m) * np.clip(b.inside(box(W, W)) * 40, 0, 1)
    b.put('inlay', a)


def splat(b):
    """A nail at full charge, off a wall: a ring, a hole, spokes."""
    rng, m, l = np.random.default_rng(4), _new(b), _new(b)
    for k in range(46):
        a, r = rng.uniform(0, TAU), rng.uniform(.95, 1.68)
        _line(b, m, [pol((0, 0), .5, a), pol((0, 0), r, a)], .11 * rng.uniform(.5, 1.3), .012)
    P = [pol((0, 0), .86 + .10 * rng.normal(), TAU * k / 22) for k in range(22)]
    _poly(b, m, spline(P, 6, closed=True)), _dot(b, l, (0, 0), .40)
    for k in range(9):
        a = TAU * k / 9 + rng.uniform(-.2, .2)
        _line(b, l, [pol((0, 0), .3, a), pol((0, 0), rng.uniform(.55, .85), a + rng.normal(0, .2))], .07, .015)
    b.put('inlay', F(m) * (1 - F(l))), b.put('cut', F(l))


def panel(b):
    """The side of a gun: seams that go round corners, slots, three little lamps."""
    b.border(box((-1.85, 1.85), (-1.85, 1.85)), .05, .05)
    m, l = _new(b), _new(b)
    for P in ([(-1.8, .95), (-.55, .95), (-.20, .60), (.70, .60), (1.05, .95), (1.8, .95)], [(-1.8, -.70), (-1.0, -.70), (-.62, -1.08), (1.8, -1.08)], [(-.20, .60), (-.20, .05), (-.62, -.37), (-.62, -1.08)], [(1.05, .95), (1.05, 1.8)], [(.70, .60), (.70, -1.08)]):
        _line(b, m, P, .045)
    for k in range(5):
        x = -1.52 + .24 * k
        _poly(b, m, [(x, .15), (x + .11, .15), (x + .29, .68), (x + .18, .68)])
    for k in range(4):
        _poly(b, m, box((.95, 1.62), (-.72 + .28 * k, -.60 + .28 * k)))
    for k in range(3):
        _poly(b, l, box((-.05 + .24 * k, .11 + .24 * k), (-.86, -.62)))
    for p in ((-1.62, 1.62), (1.62, 1.62), (-1.62, -1.62), (1.62, -1.62), (.25, .18)):
        _dot(b, m, p, .10, line=.035)
    b.put('cut', F(m)), b.put('inlay', F(l))


def bones_when(b):
    """Somebody holds this up every match."""
    b.words('BONES', (0, .52), .62, 'inlay', kind='plain', track=.04), b.words('WHEN?', (0, -.42), .62, 'inlay', kind='plain', track=.02)
    m = _new(b)
    _line(b, m, [(-1.45, -1.18), (-.2, -1.26), (.6, -1.14), (1.45, -1.22)], .09)
    b.put('inlay', F(m))


def score_bar(b):
    """Yours, theirs, and the clock between them."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        _poly(b, m, [(s * .62, .62), (s * 1.78, .62), (s * 1.60, -.10), (s * .62, -.10)])
    _poly(b, l, [(-.55, .78), (.55, .78), (.40, -.30), (-.40, -.30)]), _poly(b, l, [(-.43, .68), (.43, .68), (.31, -.20), (-.31, -.20)], 0)
    for k in range(10):
        for s in (1, -1):
            _poly(b, m if k < (8 if s > 0 else 5) else l, box(sorted((s * (.10 + .165 * k), s * (.22 + .165 * k))), (-.98, -.62)))
    b.put('inlay', np.maximum(F(l), 0)), b.put('raised', F(m))
    q = b.inlay.copy()
    b.inlay[:] = 0
    b.words('17', (1.14, .26), .46, 'inlay', kind='plain'), b.words('16', (-1.14, .26), .46, 'inlay', kind='plain')
    n = b.inlay.copy()
    b.inlay[:] = 0
    b.words('0:09', (0, .24), .19, 'inlay', kind='plain')
    b.raised = b.raised * (1 - n)
    b.cut = np.maximum(b.cut, n)
    b.inlay = np.maximum(b.inlay, q)


def warn_slashes(b):
    """Tape on the floor of the rail alley, worn through where everybody runs."""
    m = _new(b)
    rng = np.random.default_rng(3)
    for z in (1.12, -1.12):
        for k in range(-1, 7):
            x = -1.75 + k * .58
            _poly(b, m, [(x, z - .42), (x + .32, z - .42), (x + .74, z + .42), (x + .42, z + .42)])
    a = F(m) * np.clip(b.inside(box((-1.78, 1.78), (-1.8, 1.8))) * 40, 0, 1)
    n = cv2.resize(rng.random((26, 26)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) * .6 + cv2.resize(rng.random((120, 120)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) * .4
    b.put('inlay', a * np.clip((n - .30) * 10, 0, 1))
    b.words('RAIL', (0, 0), .62, 'inlay', kind='plain', track=.22)


def hellmouth(b):
    """The arena's own face over the last door: horns, a fire in each eye, a grille for a mouth."""
    m, l, i = _new(b), _new(b), _new(b)
    half = [(0, .92), (.42, .98), (.74, .72), (.80, .30), (.66, -.10), (.72, -.46), (.52, -.96), (.24, -1.30), (0, -1.34)]
    _poly(b, m, [p for p in half] + [(-x, z) for x, z in half[::-1]])
    for s in (1, -1):
        _poly(b, m, spline([(s * .50, .86), (s * .95, .98), (s * 1.22, 1.34), (s * 1.24, 1.74), (s * 1.62, 1.34), (s * 1.66, .84), (s * 1.24, .46), (s * .76, .40)], 8, closed=True))
        _poly(b, l, [(s * .12, .16), (s * .62, .44), (s * .64, .18), (s * .34, .0)]), _poly(b, i, [(s * .24, .18), (s * .54, .34), (s * .54, .20), (s * .34, .09)])
        _line(b, l, [(s * .16, .62), (s * .66, .74)], .05)
    _poly(b, l, [(0, .02), (.13, -.26), (-.13, -.26)]), _poly(b, l, [(-.46, -.44), (.46, -.44), (.36, -.92), (.16, -1.10), (-.16, -1.10), (-.36, -.92)])
    k = _new(b)
    for x in L_(-.36, .36, 7):
        _line(b, k, [(x, -.40), (x * .9, -1.14)], .055)
    a = F(m) * (1 - F(l)) + F(l) * F(k) * (np.abs(F(k)) > 0)
    b.put('raised', np.clip(a, 0, 1)), b.put('inlay', F(i))


L_ = np.linspace


def chevrons(b):
    """Run this way. Faster."""
    m = _new(b)
    for k in range(5):
        x, w = -1.65 + k * .62, .30 + .035 * k
        _poly(b, m, [(x, 1.15), (x + w, 1.15), (x + w + .62, 0), (x + w, -1.15), (x, -1.15), (x + .62, 0)])
    b.put('inlay', F(m) * np.clip(b.inside(box((-1.8, 1.8), (-1.8, 1.8))) * 40, 0, 1))


_f, _p = dict(proud='own'), lambda *c: dict(paint=True, gold=c)
WHITE, INK, AMBER = (.74, .74, .72), (.010, .010, .012), (.90, .42, .030)
SHEET = dict(ammo_plates=(ammo_plates, 'black_gunmetal', 0, dict(proud=(.55, .20, .02), polish=1.5, paint=True, gold=AMBER, stand=.10)), rank_wings=(rank_wings, 'black_gunmetal', 0, dict(gold=(1.0, .66, .16))), scope_set=(scope_set, 'rail_green', 0, _p(*INK)),
             pad_rings=(pad_rings, 'black_gunmetal', 0, dict(proud=(.42, .42, .45), polish=1.2, paint=True, gold=(.95, .30, .02), wake=(1.0, .30, .02), stand=.12)), fight=(fight, 'launcher_red', 0, _p(*WHITE)), shaft=(shaft, 'shaft_teal', 0, _p(.70, .92, 1.0)),
             splat=(splat, 'gun_yellow', 0, _p(.022, .018, .014)), panel=(panel, 'nail_blue', 0, dict(paint=True, gold=(.02, .90, .30), wake=(.02, 1.0, .3))), bones_when=(bones_when, 'paper_card', 0, _p(.62, .010, .012)),
             score_bar=(score_bar, 'black_gunmetal', 0, dict(proud=(.40, .012, .010), polish=1.4, paint=True, gold=WHITE)), warn_slashes=(warn_slashes, 'shell_orange', 0, _p(*INK)), hellmouth=(hellmouth, 'strogg_rust', 0, dict(proud='own', paint=True, gold=(1.0, .36, .02), wake=(1.0, .36, .02), stand=.18)),
             chevrons=(chevrons, 'gaunt_violet', 0, _p(*WHITE)))
