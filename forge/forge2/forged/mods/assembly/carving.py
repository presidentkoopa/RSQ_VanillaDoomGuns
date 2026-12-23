"""What Assembly Line presses, paints and stencils on its plates. Drawn new; docs/mods/assembly/KIT.md says which picture each came from. The texture maker's own badge is not here."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box
from ...kit.solids import spline

F = lambda m: m.astype(np.float32) / 255
TAU = 2 * math.pi
L = np.linspace
pol = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def rivets(b, m, x0, x1, z0, z1, n=6, r=.055):
    for t in L(0, 1, n):
        for p in ((x0 + (x1 - x0) * t, z0), (x0 + (x1 - x0) * t, z1), (x0, z0 + (z1 - z0) * t), (x1, z0 + (z1 - z0) * t)):
            _dot(b, m, p, r)


def braced(b):
    """OBASEL37: four plates, each braced corner to corner."""
    m = _new(b)
    for s in (1, -1):
        for t in (1, -1):
            x0, x1, z0, z1 = *sorted((s * .06, s * 1.74)), *sorted((t * .06, t * 1.74))
            _line(b, m, [(x0 + .2, z0 + .2), (x1 - .2, z1 - .2)], .13), _line(b, m, [(x0 + .2, z1 - .2), (x1 - .2, z0 + .2)], .13), _dot(b, m, ((x0 + x1) / 2, (z0 + z1) / 2), .20)
            _poly(b, m, box((x0, x1), (z0, z1))) if False else None
            for P in ([(x0, z0), (x1, z0)], [(x0, z1), (x1, z1)], [(x0, z0), (x0, z1)], [(x1, z0), (x1, z1)]):
                _line(b, m, P, .055)
            rivets(b, m, x0 + .13, x1 - .13, z0 + .13, z1 - .13, 5, .042)
    b.put('raised', F(m))


def louvres(b):
    """OBASEL49: it breathes out along the top."""
    m, c = _new(b), _new(b)
    for i in range(4):
        x0, x1 = -1.74 + .88 * i, -1.74 + .88 * i + .82
        _poly(b, m, box((x0, x1), (.72, 1.74))), _poly(b, m, box((x0, x1), (-1.74, .62)))
        for k in range(3):
            z = .92 + .30 * k
            _line(b, c, [(x0 + .16, z), (x1 - .16, z)], .13)
        for z in L(-1.62, .50, 8):
            _dot(b, c, (x0 + .09, z), .035), _dot(b, c, (x1 - .09, z), .035)
    b.put('raised', F(m) * (1 - F(c)))


def cutouts(b):
    """OBASEM38: a plate with as much taken out of it as they dared."""
    m = _new(b)
    _poly(b, m, box((-1.74, 1.74), (-1.74, 1.74)))
    for i in range(4):
        x, k = -1.23 + .82 * i, (.86, .34) if i % 2 else (.34, .86)
        for half in (-1, 1):                                             # one long, one short, and turn about
            z = half * .87
            for zz, h in ((z + .40 if k[0] > .5 else z + .53, k[0]), (z - .53 if k[0] > .5 else z - .40, k[1])):
                r = .15
                _line(b, m, [(x, zz - h * .42 + r * .6), (x, zz + h * .42 - r * .6)], .30, on=0)
    b.put('raised', F(m))


def jump(b):
    """OJUMPA1: stand on the lit part."""
    m, l = _new(b), _new(b)
    for i in range(8):
        for j in range(8):
            if i in (0, 7) or j in (0, 7):
                x, z = -1.75 + .4375 * i, -1.75 + .4375 * j
                _poly(b, m, box((x + .02, x + .42), (z + .02, z + .42)))
    for k in range(4):
        r = 1.24 - .115 * k
        _line(b, l, [(-r, -r), (r, -r), (r, r), (-r, r), (-r, -r)], .055)
    _poly(b, l, box((-.40, .40), (-.76, .76))), _poly(b, l, box((-.76, .76), (-.40, .40)))
    b.put('raised', F(m)), b.put('inlay', F(l))


def hazard(b):
    """OWRNGA01: how you know where the edge was."""
    m, n = _new(b), np.random.default_rng(4)
    for z in (1.18, -1.18):
        for k in range(-2, 8):
            x = -1.75 + k * .56
            _poly(b, m, [(x, z - .46), (x + .30, z - .46), (x + .80, z + .46), (x + .50, z + .46)])
    a = F(m) * np.clip(b.inside(box((-1.76, 1.76), (-1.8, 1.8))) * 40, 0, 1)
    q = cv2.resize(n.random((30, 30)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) * .6 + cv2.resize(n.random((130, 130)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) * .4
    b.put('inlay', a * np.clip((q - .27) * 10, 0, 1)), b.words('LINE 4', (0, 0), .60, 'inlay', kind='plain', track=.08)


def buttons(b):
    """OSWTCHC1: twenty-five of them, in five colours, and none of them labelled."""
    m, l, c = _new(b), _new(b), _new(b)
    rng = np.random.default_rng(3)
    for i in range(5):
        for j in range(5):
            p = (-1.36 + .68 * i, -1.36 + .68 * j)
            _dot(b, m, p, .29), _dot(b, m, p, .22, 0)
            (_dot(b, l, p, .19) if rng.random() < .45 else _dot(b, m, p, .17))
            for k in range(3):
                _dot(b, c, pol(p, .085, TAU * k / 3 + math.pi / 2), .035)
    b.put('raised', F(m) * (1 - F(c))), b.put('inlay', F(l) * (1 - F(c)))


def hexdoor(b):
    """ODOORA02: struts, and black mesh behind them."""
    m, h = _new(b), _new(b)
    for i in range(-10, 11):
        for j in range(-9, 10):
            x, z = i * .20 + (.10 if j % 2 else 0), j * .173
            _poly(b, h, [pol((x, z), .088, TAU * k / 6 + math.pi / 6) for k in range(6)])
    for P, w in (([(-1.74, -1.74), (1.74, -1.74), (1.74, 1.74), (-1.74, 1.74), (-1.74, -1.74)], .34), ([(-1.6, .16), (1.6, .16)], .24), ([(-1.5, -1.6), (-.42, .16), (.42, .16), (1.5, -1.6)], .22), ([(-1.2, 1.6), (-.42, .16)], .22), ([(1.2, 1.6), (.42, .16)], .22), ([(-1.6, .92), (1.6, .92)], .16)):
        _line(b, m, P, w)
    a = F(m) * np.clip(b.inside(box((-1.86, 1.86), (-1.86, 1.86))) * 40, 0, 1)
    b.put('raised', a), b.put('cut', F(h) * (1 - a))


def belt_way(b):
    """OTRAKA02: which way it is going, whether you like it or not."""
    m = _new(b)
    for k in range(9):
        z = -1.60 + .40 * k
        for s in (1, -1):
            _poly(b, m, box(sorted((s * 1.40, s * 1.74)), (z - .13, z + .13)))
    for k in range(4):
        z = -1.35 + .74 * k
        _poly(b, m, [(0, z + .62), (1.0, z), (1.0, z - .28), (0, z + .34), (-1.0, z - .28), (-1.0, z)])
    b.put('inlay', F(m))


def incident(b):
    """Pinned up by the lockers. Somebody has had to change the number a lot."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-1.70, 1.70), (-1.62, 1.62))), _poly(b, m, box((-1.60, 1.60), (-1.52, 1.52)), 0), _poly(b, m, box((-.62, .62), (-.52, .52))), _poly(b, m, box((-.55, .55), (-.45, .45)), 0)
    b.put('inlay', F(m)), b.words('THIS LINE HAS RUN', (0, 1.14), .175, 'inlay', kind='plain', track=.02), b.words('0', (0, .0), .62, 'inlay', kind='plain')
    b.words('DAYS WITHOUT', (0, -.82), .23, 'inlay', kind='plain', track=.03), b.words('A DEMON', (0, -1.20), .23, 'inlay', kind='plain', track=.03)


def this_up(b):
    """On every crate. Every crate is upside down."""
    m = _new(b)
    for s in (1, -1):
        x = s * .92
        _poly(b, m, [(x, -1.62), (x + .58, -.92), (x + .24, -.92), (x + .24, .22), (x - .24, .22), (x - .24, -.92), (x - .58, -.92)])
    _poly(b, m, box((-1.62, 1.62), (.36, .50)))
    b.put('inlay', F(m)), b.words('THIS SIDE', (0, 1.36), .34, 'inlay', kind='plain', track=.03), b.words('UP', (0, .84), .34, 'inlay', kind='plain', track=.05)
    n = cv2.resize(np.random.default_rng(8).random((60, 60)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.inlay = b.inlay * np.clip((n - .10) * 9, 0, 1)


def veins(b):
    """0WATER01: what is running under the floor."""
    rng = np.random.default_rng(17)
    P = np.array([(x + rng.uniform(-.32, .32), z + rng.uniform(-.32, .32)) for x in L(-2.5, 2.5, 5) for z in L(-2.5, 2.5, 5)])
    X, Z = np.meshgrid((np.arange(b.w) + .5) / b.k + b.x0, (np.arange(b.h) + .5) / b.k + b.z0)
    N = cv2.resize(rng.random((9, 9, 2)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) - .5
    X, Z = X + N[..., 0] * .7, Z + N[..., 1] * .7
    D = np.sort(np.stack([np.hypot(X - p[0], Z - p[1]) for p in P]), 0)
    a = np.clip((.10 - (D[1] - D[0])) * 22, 0, 1) * np.clip(b.inside(box((-1.78, 1.78), (-1.78, 1.78))) * 40, 0, 1)
    b.put('inlay', a.astype(np.float32))


def ladder_light(b):
    """OLGHTB02: a strip of lit rungs, all the way up."""
    m, l = _new(b), _new(b)
    for x in (-1.08, 0, 1.08):
        for s in (1, -1):
            _poly(b, m, box((x + s * .40 - .07, x + s * .40 + .07), (-1.74, 1.74)))
        for k in range(12):
            z = -1.62 + .295 * k
            _line(b, l, [(x - .24, z), (x + .24, z)], .13)
    b.put('raised', F(m)), b.put('inlay', F(l))


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
ORANGE, INK, WHITE, OWN = (1.0, .28, .015), (.012, .012, .012), (.66, .65, .60), dict(proud='own', stand=.13)
SHEET = dict(braced=(braced, 'coal_plate', 0, OWN), louvres=(louvres, 'line_orange', 0, OWN), cutouts=(cutouts, 'line_orange', 0, OWN), jump=(jump, 'soot_tile', 0, dict(**OWN, **_l(ORANGE))), hazard=(hazard, 'coal_plate', 0, _p(.90, .34, .02)), buttons=(buttons, 'press_steel', 0, dict(**OWN, **_l((1.0, .06, .02)))),
             hexdoor=(hexdoor, 'line_orange', 0, dict(proud='own', stand=.17)), belt_way=(belt_way, 'belt_rubber', 0, _p(.95, .30, .02)), incident=(incident, 'tag_white', 0, _p(*INK)), this_up=(this_up, 'crate_slat', 0, _p(*INK)), veins=(veins, 'soot_tile', 0, _l((.02, .07, 1.0))), ladder_light=(ladder_light, 'coal_plate', 0, dict(**OWN, **_l(ORANGE))))
