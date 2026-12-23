"""Pinned up, painted over and left on the fridge in DMAX 2021. Drawn new; docs/mods/dmax/KIT.md says which picture each came from."""
import math

import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
F = lambda m: m.astype(np.float32) / 255
TAU = 2 * math.pi
L = np.linspace
E = 1.74
pol = lambda r, a, c=(0, 0): (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
inside = lambda b: np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1)
cham = lambda x0, x1, z0, z1, c: [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]


def biscuit(b):
    """COOQA0: the last one. Everybody saw it. Nobody will say."""
    m, l, rng = _new(b), _new(b), np.random.default_rng(6)
    P = [pol(1.55 + .05 * math.sin(7 * a) + .03 * math.sin(13 * a + 1), a) for a in L(0, TAU, 90)]
    _poly(b, m, P)
    for x, z, r in ((1.02, 1.28, .44), (1.40, .78, .36), (.52, 1.56, .28)):
        _dot(b, m, (x, z), r, 0)
    for x, z, r in ((-.85, .75, .24), (-.10, .85, .19), (-.35, -.05, .27), (.62, .10, .22), (-1.05, -.35, .18), (-.65, -.98, .24), (.22, -.85, .21), (.98, -.62, .20), (-.32, 1.22, .13), (1.18, .02, .11)):
        _poly(b, l, [pol(r * rng.uniform(.8, 1.1), TAU * k / 7 + rng.uniform(-.1, .1), (x, z)) for k in range(7)])
    for c, r in (((1.24, 1.42), .07), ((1.58, 1.24), .05), ((.92, 1.66), .05)):
        _dot(b, m, c, r)
    b.put('inlay', F(m) * (1 - F(l)))


def all_doors(b):
    """The hall. Fifty-eight, and the one that is open is not yours."""
    m, l = _new(b), _new(b)
    n = 0
    for j in range(6):
        for i in range(10):
            if j == 5 and i in (0, 9):
                continue
            x, z = -1.53 + .34 * i, 1.42 - .57 * j
            P = [(x - .12, z - .23), (x - .12, z + .12)] + [(x + .12 * math.cos(a), z + .12 + .10 * math.sin(a)) for a in L(math.pi, 0, 9)] + [(x + .12, z - .23)]
            _poly(b, l if n == 36 else m, P)
            if n != 36:
                _dot(b, m, (x + .07, z - .05), .025, 0)
            n += 1
    b.put('raised', F(m)), b.put('inlay', F(l))


def two_reels(b):
    """ALP_REE1: the one on the left is what you said. The one on the right is what you are about to."""
    m, l = _new(b), _new(b)
    for x, f in ((-.86, .72), (.86, .42)):
        _dot(b, l, (x, .30), f), _dot(b, l, (x, .30), .26, 0)
        _dot(b, m, (x, .30), .80, line=.07), _dot(b, m, (x, .30), .20), _dot(b, m, (x, .30), .08, 0)
        for k in range(3):
            a = TAU * k / 3 + .5 + (x > 0)
            _line(b, m, [pol(.18, a, (x, .30)), pol(.78, a, (x, .30))], .13)
    _line(b, l, [(-1.28, -.28), (-.62, -1.22), (.62, -1.22), (1.28, -.28)], .06)
    _poly(b, m, box((-.42, .42), (-1.42, -1.02))), _dot(b, m, (-.62, -1.14), .12), _dot(b, m, (.62, -1.14), .12)
    for k in range(3):
        _poly(b, m, box((-1.62 + .30 * k, -1.42 + .30 * k), (1.36, 1.56)))
    _dot(b, l, (1.52, 1.46), .10)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def swivel(b):
    """CHA1A1: do not. He will be back."""
    m, l = _new(b), _new(b)
    _poly(b, m, C((-.72, .42), (.72, .42), (.82, 1.0), (.62, 1.62), (-.62, 1.62), (-.82, 1.0)))
    _poly(b, m, C((-.98, -.20), (.98, -.20), (1.02, .08), (.80, .22), (-.80, .22), (-1.02, .08)))
    for s in (1, -1):
        _line(b, m, [(s * .70, .72), (s * 1.22, .66), (s * 1.22, .02), (s * .90, -.02)], .10)
    _line(b, m, [(0, -.2), (0, -1.05)], .17)
    for x, z in ((-1.02, -1.38), (-.42, -1.46), (.42, -1.46), (1.02, -1.38)):
        _line(b, m, [(0, -1.02), (x, z + .06)], .10), _dot(b, m, (x, z - .06), .11)
    for k in range(4):
        _line(b, l, [(-.42, 1.36 - .20 * k), (.42, 1.36 - .20 * k)], .05)
    b.put('inlay', F(m) * (1 - F(l)))


def fridge_note(b):
    """DOOWALL3."""
    m = _new(b)
    for k, (t, z, s) in enumerate((('TO WHOEVER ATE', 1.18, .215), ('MY SANDWICH', .76, .27), ('IT WAS NOT', .18, .27), ('A SANDWICH', -.24, .27))):
        b.words(t, (0, z), s, 'inlay', kind='plain', track=.02)
    b.words('- 37', (.92, -.88), .28, 'inlay', kind='plain')
    P = [(-1.72, 1.70), (1.70, 1.72), (1.72, -1.10), (1.22, -1.66), (-1.70, -1.70)]
    _poly(b, m, P)
    f = _new(b)
    _poly(b, f, [(1.72, -1.10), (1.22, -1.66), (1.16, -1.12)])
    b.put('raised', np.where(f > 0, 1.0, .62 * F(m)).astype(np.float32))


def swag_leads(b):
    """ALP_WIR2: they all go to one plug."""
    m, l = _new(b), _new(b)
    for k, (d, w) in enumerate(((.55, .10), (1.05, .13), (1.62, .10), (2.15, .14), (2.72, .10))):
        P = [(x, 1.42 - d * (1 - (x / 1.9) ** 2)) for x in L(-1.9, 1.9, 40)]
        _line(b, m if k % 2 else l, P, w)
        for q in (1, -1):
            _dot(b, m, (q * (1.02 - .13 * k), 1.42 - d * (1 - ((1.02 - .13 * k) / 1.9) ** 2)), .11)
    b.put('raised', F(m) * inside(b)), b.put('inlay', F(l) * (1 - F(m)) * inside(b))


def shop_cat(b):
    """JX128: it is not in the credits. It did most of it."""
    m, l = _new(b), _new(b)
    P = C((-1.15, .10), (-1.05, .72), (-.70, .98), (0, 1.02), (.70, .98), (1.05, .72), (1.15, .10), (.92, -.52), (.45, -.94), (0, -1.02), (-.45, -.94), (-.92, -.52), (-1.15, .10))
    _poly(b, m, P)
    for s in (1, -1):
        _poly(b, m, [(s * 1.06, .52), (s * 1.12, 1.66), (s * .36, .98)]), _poly(b, l, [(s * .94, .86), (s * 1.0, 1.38), (s * .62, 1.02)])
        _poly(b, l, [(s * .46 + .30 * math.cos(a), .20 + (.25 if s < 0 else .05) * math.sin(a)) for a in L(0, TAU, 24)])
        for k in range(3):
            _line(b, m, [(s * .72, -.34 - .10 * k), (s * 1.66, -.12 - .28 * k)], .04)
        _line(b, l, C((0, -.42), (s * .10, -.62), (s * .34, -.60)), .055)
    _poly(b, l, [(-.14, -.20), (.14, -.20), (0, -.38)])
    b.put('inlay', F(m) * (1 - F(l)))
    e = _new(b)
    _line(b, e, [(-.46, .38), (-.46, .02)], .07)
    b.put('raised', F(e))


def aisle_tile(b):
    """RR0CFMC: number nineteen's mother chose this."""
    m, l = _new(b), _new(b)
    s = .88
    for i in range(-1, 3):
        for j in range(-1, 3):
            c = ((i - .5) * 2 * s, (j - .5) * 2 * s)
            for q in range(4):
                a = TAU * q / 4 + TAU / 8
                e = pol(s * 1.414, a, c)
                _line(b, m, C(pol(s, a - TAU / 8, c), pol(.50, a - .35, c), pol(.50, a + .35, c), pol(s, a + TAU / 8, c)), .075)
            _dot(b, l, c, .24), _dot(b, l, c, .13, 0)
            _poly(b, m, [(c[0] + s + x * .20, c[1] + s + z * .20) for x, z in ((1, 0), (0, 1), (-1, 0), (0, -1))])
    b.put('inlay', np.maximum(F(m), F(l)) * inside(b))


def cake_cut(b):
    """CAKEA0: fifty-eight ways."""
    m, l, k2 = _new(b), _new(b), _new(b)
    _poly(b, m, [(-1.45, -1.10), (1.45, -1.10), (1.45, -.30), (-1.45, -.30)]), _poly(b, m, [(-1.45, -.18), (1.45, -.18), (1.45, .50), (-1.45, .50)])
    P = [(-1.55, .92), (1.55, .92), (1.55, .42)]
    for i in range(7):
        x = 1.55 - .443 * i
        d = (.30, .12, .42, .18, .34, .10, .28)[i]
        P += [(x - .02, .42 - d), (x - .20, .36 - d), (x - .38, .42 - d), (x - .443, .44)]
    _poly(b, l, P)
    for k in range(5):
        x = -1.1 + .55 * k
        _line(b, m, [(x, .92), (x, 1.36)], .10), _poly(b, l, C((x, 1.40), (x + .10, 1.54), (x, 1.78), (x - .10, 1.54), (x, 1.40)))
    _poly(b, m, box((-1.78, 1.78), (-1.36, -1.20)))
    _poly(b, m, [(.42, -1.2), (.56, -1.2), (.56, .5), (.42, .5)], 0)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def lead_dev(b):
    """UACHOLO3: the sign over the hall. It was meant to say something else."""
    m = _new(b)
    _poly(b, m, box((-E, E), (-1.15, 1.15))), _poly(b, m, box((-1.62, 1.62), (-1.0, 1.0)), 0)
    b.words('58 AUTHORS', (0, .52), .30, 'inlay', kind='plain', track=.02)
    b.words('58 ENDINGS', (0, .02), .30, 'inlay', kind='plain', track=.02)
    b.words('1 TOILET', (0, -.52), .36, 'inlay', kind='plain', track=.03)
    b.put('raised', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
OWN = dict(proud='own', stand=.17)
RED, AMB, MAG = (1.0, .045, .02), (1.0, .42, .02), (.95, .03, .85)
SHEET = dict(biscuit=(biscuit, 'fridge_white', 0, _p(.440, .220, .075)), all_doors=(all_doors, 'door_blue', 0, dict(proud=(.46, .46, .47), polish=.8, stand=.12, **_l(AMB))), two_reels=(two_reels, 'deck_black', 0, dict(proud=(.52, .52, .52), polish=.8, stand=.18, **_p(.130, .060, .030))), swivel=(swivel, 'fridge_white', 0, _p(.36, .030, .026)), fridge_note=(fridge_note, 'fridge_white', 0, dict(proud=(.660, .560, .170), polish=.1, stand=.07, **_p(.045, .040, .110))), swag_leads=(swag_leads, 'door_plain', 0, dict(proud=(.300, .022, .014), polish=.4, stand=.24, **_p(.030, .030, .036))),
             shop_cat=(shop_cat, 'door_orange', 0, dict(proud=(.02, .02, .02), polish=.4, stand=.12, **_p(.022, .020, .022))), aisle_tile=(aisle_tile, 'door_red', 0, _p(.62, .50, .32)), cake_cut=(cake_cut, 'door_green', 0, dict(proud=(.500, .290, .130), polish=.2, stand=.18, **_p(.74, .68, .60))), lead_dev=(lead_dev, 'deck_black', 0, dict(**OWN, **_l(RED))))
