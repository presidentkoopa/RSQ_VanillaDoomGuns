"""What Combined Arms Gaiden puts on a screen: squares. Every mark is drawn on a grid, the way it was meant. Drawn new; docs/mods/gaiden/KIT.md says which picture each came from."""
import math

import numpy as np

from ...kit.carving import _line, _new, _poly, box

F = lambda m: m.astype(np.float32) / 255
W = 1.75
TAU = 2 * math.pi


def cells(b, m, rows, on='#', c=(0, 0), size=None, mirror=False):
    """A picture out of letters. on: which letters to fill. mirror: the rows are its left half (the last column is the middle)."""
    R = [r + r[-2::-1] for r in rows] if mirror else rows
    n = max(map(len, R))
    s = size or 2 * W / max(n, len(R))
    for j, r in enumerate(R):
        for i, ch in enumerate(r):
            if ch in on:
                x, z = c[0] + (i - n / 2) * s, c[1] + (len(R) / 2 - j - 1) * s
                _poly(b, m, box((x - .002, x + s + .002), (z - .002, z + s + .002)))
    return s


def put(b, rows, raised='', inlay='#', **k):
    m, l = _new(b), _new(b)
    if raised:
        cells(b, m, rows, raised, **k)
    cells(b, l, rows, inlay, **k)
    if raised:
        b.put('raised', F(m) * (1 - F(l)))
    b.put('inlay', F(l))


SKULL = ['...####', '..#####', '.######', '.######', '.######', '.#....#', '.#....#', '.##..##', '.#####.', '..####.', '..#####', '..#.#.#', '..#.#.#']
STAR = ['.......#', '......##', '......##', '.....###', '########', '.#######', '..######', '...#####', '...#####', '..######', '..####..', '.###....', '.#......']
BOLT = ['.......####', '......####.', '.....####..', '....####...', '...#######.', '..#######..', '......###..', '.....###...', '....###....', '....##.....', '...##......', '...#.......']
HAMMER = ['...####.......', '..#o####......', '.#ooo##=#.....', '#oo###==##....', '####.==####...', '.##.==######..', '..#==#######..', '...=########..', '....######=#..', '...#o.###==##.', '..#o#..#==###.', '.#o#....#####.', '#o#......###..', '##............']


def skull(b):
    """Behind the yellow door, the blue door and the red door."""
    put(b, SKULL, mirror=True)


def star(b):
    """It fills up when you hurt things. Let go of it all at once."""
    put(b, STAR, mirror=True, size=.245)


def bolt_tile(b):
    m, l = _new(b), _new(b)
    _poly(b, m, box((-1.7, 1.7), (-1.7, 1.7))), _poly(b, m, box((-1.5, 1.5), (-1.5, 1.5)), 0)
    for s in (1, -1):
        for t in (1, -1):
            _poly(b, m, box(sorted((s * 1.7, s * 1.28)), sorted((t * 1.7, t * 1.28))))
    cells(b, l, BOLT, size=.215)
    b.put('raised', F(m)), b.put('inlay', F(l))


def square_wave(b):
    """SQV2, SQV4: it comes out of the gun square and gets bigger."""
    m, l = _new(b), _new(b)
    for r, w in ((1.70, .10), (1.20, .14), (.74, .10)):
        _poly(b, m, box((-r, r), (-r, r))), _poly(b, m, box((-r + w, r - w), (-r + w, r - w)), 0)
    for k in range(4):
        a = TAU * k / 4
        c, s = round(math.cos(a)), round(math.sin(a))
        for r, q in ((1.60, .22), (1.10, .16)):
            _poly(b, m, box(sorted((c * r - q, c * r + q)), sorted((s * r - q, s * r + q))))
    n = 12
    for i in range(n):
        for j in range(n):
            e = max(abs(i - 5.5), abs(j - 5.5))
            if e < 4 or (i + j) % 2:
                x, z = (i - n / 2) * .10, (j - n / 2) * .10
                _poly(b, l, box((x, x + .10), (z, z + .10)))
    b.put('inlay', np.maximum(F(m), F(l)))


def ripples(b):
    """Rings, getting wider, all the way across the room."""
    m = _new(b)
    s = .125
    for r in (3, 6.5, 10.5, 13.4):
        for i in range(-14, 14):
            for j in range(-14, 14):
                if abs(math.hypot(i + .5, j + .5) - r) < .55:
                    _poly(b, m, box((i * s, i * s + s), (j * s, j * s + s)))
    b.put('inlay', F(m))


def visor(b):
    """TLSST00: he has no face. He has this, and it is not happy."""
    m, l = _new(b), _new(b)
    _poly(b, m, [(-1.7, .55), (-1.45, .80), (1.45, .80), (1.7, .55), (1.7, -.40), (1.2, -.85), (-1.2, -.85), (-1.7, -.40)]), _poly(b, m, [(-1.55, .50), (-1.38, .66), (1.38, .66), (1.55, .50), (1.55, -.34), (1.12, -.71), (-1.12, -.71), (-1.55, -.34)], 0)
    H = [0, 0, 1, 0, -1, 0, 0, 3, -3, 1, 0, 0, 2, -2, 0, 0, -1, 1, 0, 0]
    s = .13
    for i, v in enumerate(H):
        x = (i - len(H) / 2) * s
        p = H[i - 1] if i else 0
        _poly(b, l, box((x, x + s), (min(v, p) * s - s / 2 if i else -s / 2, max(v, p) * s + s / 2)))
    b.put('raised', F(m)), b.put('inlay', F(l))


def crack(b):
    """RT1ST40: how you are doing."""
    m = _new(b)
    for P in ([(-.1, 1.7), (.05, 1.3), (-.25, .9), (.15, .5), (-.05, .05)], [(.15, .5), (.7, .75), (.95, 1.25), (1.4, 1.35)], [(-.05, .05), (-.65, .1), (-.95, -.35), (-1.5, -.3)], [(-.05, .05), (.3, -.5), (.05, -.95), (.35, -1.65)], [(.3, -.5), (.95, -.45), (1.2, -.85), (1.65, -.8)], [(-.25, .9), (-.85, .85), (-1.1, 1.2)], [(.05, -.95), (-.5, -1.2)]):
        for p, q in zip(P, P[1:]):
            n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1])) / .06) + 1
            for t in np.linspace(0, 1, n):
                x, z = (math.floor((p[k] + (q[k] - p[k]) * t) / .125) * .125 for k in (0, 1))
                _poly(b, m, box((x, x + .125), (z, z + .125)))
    b.put('inlay', F(m))


def wrecking(b):
    """WCRW: a hammer, and what it did."""
    m = _new(b)
    cells(b, m, HAMMER, '#o', c=(0, .28), size=.215)
    l = _new(b)
    cells(b, l, HAMMER, '=', c=(0, .28), size=.215)
    for i, j in ((-6, -6), (-5, -7), (-3, -6), (-2, -7), (0, -7), (1, -6), (3, -7), (5, -6), (6, -7), (6, -4), (-7, -7), (4, -5)):
        _poly(b, m, box((i * .225, i * .225 + .225), (j * .225, j * .225 + .225)))
    b.put('inlay', F(m)), b.put('cut', F(l))


def meters(b):
    """HP, AP, and the one that matters."""
    m, l = _new(b), _new(b)
    for z in (.85, .10, -1.15):
        _poly(b, m, box((-.72, 1.70), (z - .27, z + .27))), _poly(b, m, box((-.62, 1.60), (z - .17, z + .17)), 0)
    for z, n in ((.85, 9), (.10, 5), (-1.15, 12)):
        for k in range(n):
            _poly(b, l, box((-.58 + .18 * k, -.58 + .18 * k + .13), (z - .13, z + .13)))
    b.put('raised', F(m)), b.words('HP', (-1.24, .85), .40, 'inlay', kind='plain', track=.03), b.words('AP', (-1.24, .10), .40, 'inlay', kind='plain', track=.03), b.words('SP', (-1.24, -1.15), .40, 'inlay', kind='plain', track=.03), b.put('inlay', F(l))


def two_player(b):
    """Arti is fast. Telos is not, and does not need to be."""
    m = _new(b)
    _poly(b, m, box((-1.7, 1.7), (.06, 1.45))), _poly(b, m, box((-1.7, 1.7), (-1.45, -.06)))
    b.put('raised', F(m)), b.words('RAPID', (0, .97), .42, 'inlay', kind='plain', track=.06), b.words('FIREPOWER', (0, .43), .30, 'inlay', kind='plain', track=.04)
    b.words('BRUTAL', (0, -.55), .42, 'inlay', kind='plain', track=.06), b.words('EFFICIENCY', (0, -1.09), .29, 'inlay', kind='plain', track=.03)


def sprocket(b):
    """RDBTA0's hem: a strip of lit squares, on and off."""
    m, l = _new(b), _new(b)
    for z in (-1.4, .9):
        _poly(b, m, box((-1.75, 1.75), (z - .10, z + .60)))
        for k in range(12):
            for j in range(2):
                if (k + j) % 2:
                    _poly(b, l, box((-1.62 + .27 * k, -1.62 + .27 * k + .25), (z + .25 * j, z + .25 * j + .25)))
    for k in range(5):
        x = -1.45 + .62 * k
        _poly(b, l, [(x, -.35), (x + .22, -.35), (x + .50, .0 + .05), (x + .22, .45), (x, .45), (x + .28, .05)])
    b.put('raised', F(m)), b.put('inlay', F(l))


def fade(b):
    """RTIDCL: how an eight-bit machine makes a glow."""
    m = _new(b)
    n, s = 34, 3.4 / 34
    B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
    for i in range(n):
        for j in range(n):
            if 1.15 - math.hypot(i - n / 2 + .5, j - n / 2 + .5) / (n / 2) > B[i % 4, j % 4] * .95 + .12:
                x, z = (i - n / 2) * s, (j - n / 2) * s
                _poly(b, m, box((x, x + s), (z, z + s)))
    b.put('inlay', F(m))


_p = lambda *c: dict(paint=True, gold=c)
_r = lambda c, g, **k: dict(proud=c, polish=1.2, paint=True, gold=g, **k)
SHEET = dict(skull=(skull, 'chip_black', 0, _p(1.0, .55, .06)), star=(star, 'lance_blue', 0, _p(1.0, .58, .06)), bolt_tile=(bolt_tile, 'chip_black', 0, _r((.30, .30, .34), (.55, .28, 1.0), wake=(.5, .2, 1.0), stand=.13)), square_wave=(square_wave, 'chip_black', 0, _p(1.0, .42, .03)),
             ripples=(ripples, 'telos_blue', 0, _p(.92, .92, .95)), visor=(visor, 'chip_black', 0, _r((.035, .14, .62), (.86, .62, 1.0), wake=(.7, .4, 1.0), stand=.14)), crack=(crack, 'arti_dome', 0, _p(.006, .006, .030)), wrecking=(wrecking, 'moon_boot', 0, _p(.010, .020, .30)),
             meters=(meters, 'hammer_navy', 0, _r((.62, .62, .66), (.92, .92, .95))), two_player=(two_player, 'chip_black', 0, _r((.030, .035, .30), (.92, .90, .92))), sprocket=(sprocket, 'moon_boot', 0, _r((.02, .021, .024), (.02, .85, .70))), fade=(fade, 'rizer_red', 0, _p(1.0, .72, .22)))
