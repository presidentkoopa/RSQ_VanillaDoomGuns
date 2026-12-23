"""What the ships, crates, cards and guns of Rogue Rebel have cut into them and painted on. Drawn new; docs/mods/wardust/KIT.md says from which picture."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

S = lambda *P: spline(P, 10)


def _rect(b, m, x0, z0, x1, z1, on=255, r=.0):
    if r:
        P = []
        for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
            P += [(cx + r * math.cos(math.radians(a + t)), cz + r * math.sin(math.radians(a + t))) for t in (0, 30, 60, 90)]
        _poly(b, m, P, on)
    else:
        _poly(b, m, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], on)


def _split(rng, x0, z0, x1, z1, small):
    w, h = x1 - x0, z1 - z0
    if max(w, h) < small * 1.6 or (max(w, h) < small * 3.2 and rng.random() < .30):
        return [(x0, z0, x1, z1)]
    t = rng.uniform(.30, .70)
    if w > h:
        return _split(rng, x0, z0, x0 + w * t, z1, small) + _split(rng, x0 + w * t, z0, x1, z1, small)
    return _split(rng, x0, z0, x1, z0 + h * t, small) + _split(rng, x0, z0 + h * t, x1, z1, small)


def hull(b, xr, zr, small=.42, seed=5):
    """The outside of a ship: plates of every size at three heights, vents, bolts, pipes between. Heights are in `raised`."""
    rng, a, l = np.random.default_rng(seed), np.zeros((b.h, b.w), np.float32), _new(b)
    for x0, z0, x1, z1 in _split(rng, *(xr[0], zr[0], xr[1], zr[1]), small):
        g, m = .018, _new(b)
        _rect(b, m, x0 + g, z0 + g, x1 - g, z1 - g)
        if rng.random() < .25 and min(x1 - x0, z1 - z0) > small * .5:       # a corner cut off
            c = .30 * min(x1 - x0, z1 - z0)
            _poly(b, m, [(x1 - g - c, z1), (x1, z1), (x1, z1 - g - c)], 0)
        a = np.maximum(a, m.astype(np.float32) / 255 * rng.choice([.35, .55, .75, 1.0], p=[.25, .3, .3, .15]))
        w, h, k = x1 - x0, z1 - z0, rng.random()
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        if k < .28:                                                          # louvres
            n = max(3, int(max(w, h) / .13))
            for i in range(n):
                t = (i + .5) / n
                P = [(x0 + w * t, z0 + h * .22), (x0 + w * t, z1 - h * .22)] if w > h else [(x0 + w * .22, z0 + h * t), (x1 - w * .22, z0 + h * t)]
                _line(b, l, P, .055)
        elif k < .50:                                                        # a box on it
            q = _new(b)
            _rect(b, q, x0 + w * .22, z0 + h * .25, x0 + w * rng.uniform(.5, .8), z1 - h * .25)
            a = np.maximum(a, np.clip(a + q.astype(np.float32) / 255 * .30, 0, 1.2) * (q > 0))
        elif k < .64:                                                        # a round port
            _dot(b, l, (cx, cz), min(w, h) * .28, line=.035), _dot(b, l, (cx, cz), min(w, h) * .11)
        elif k < .78:                                                        # bolts
            for sx in (x0 + .09, x1 - .09):
                for sz in (z0 + .09, z1 - .09):
                    _dot(b, l, (sx, sz), .028)
        elif k < .90:
            _line(b, l, [(x0 + w * .15, cz), (cx, cz), (cx, z1 - h * .15)], .035)
    for _ in range(3):                                                       # pipes over it all
        z = rng.uniform(zr[0] + .3, zr[1] - .3)
        x = np.sort(rng.uniform(*xr, 3))
        q = _new(b)
        d = rng.uniform(.2, .5) * rng.choice([-1, 1])
        _line(b, q, [(xr[0], z), (x[0], z), (x[1], z + d), (xr[1], z + d)], .075)
        a = np.maximum(a, q.astype(np.float32) / 255 * 1.15)
    lay(b, np.clip(a, 0, 1.2) / 1.2, 'raised', None, mat=False)
    b.put('cut', l.astype(np.float32) / 255)
    b.put('ground', np.clip(1 - a * 4, 0, 1).astype(np.float32) * (b.inside(box(xr, zr)) > 0))


# ---- its writing: square letters, a door for every sound. Not a real alphabet, not anyone else's
GLYPH = {c: s for c, s in zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', (
    '0,0 0,1 1,1 1,.5 .4,.5', '0,1 1,1 1,0 0,0|.5,1 .5,.5', '1,1 0,1 0,.4|.5,.6 1,.6 1,0 0,0', '0,0 1,0 1,1|0,1 .5,1 .5,.45', '0,1 1,1|0,.5 1,.5|0,0 1,0', '0,0 0,1 1,1|.5,.6 1,.6 1,.1', '1,.7 1,1 0,1 0,0 1,0 1,.4 .5,.4', '0,1 0,0|1,1 1,.4 .45,.4 .45,0', '0,0 1,0|.5,.4 .5,1|0,1 1,1',
    '1,1 1,0 0,0 0,.4|.4,.6 .4,1', '0,1 0,0|1,1 .45,.5 1,0|.45,.5 .45,.0', '0,1 0,0 1,0 1,.4', '0,0 0,1 1,1 1,0|.5,.7 .5,0', '0,0 0,.6|0,1 1,1 1,0', '0,0 0,1 1,1 1,0 .4,0|.4,.4 .6,.4', '0,0 0,1 1,1 1,.4 .4,.4 .4,0', '1,0 1,1 0,1 0,.4 .6,.4 .6,0', '0,0 0,1 .6,1|1,1 1,.5 .3,.5|1,.2 1,0',
    '1,1 0,1 0,.55 1,.55 1,0 .3,0', '0,1 1,1|.5,.7 .5,0 1,0', '0,1 0,0 1,0 1,1|.5,1 .5,.4', '0,1 0,.4 .5,0 1,.4 1,1', '0,1 0,0 1,0 1,1|.5,.6 .5,.0|.3,1 .7,1', '0,1 .4,.6 .4,.4 0,0|1,1 .6,.6|.6,.4 1,0', '0,1 0,.5 1,.5 1,1|.5,.5 .5,0', '0,1 1,1 1,.6 0,.4 0,0 1,0',
    '0,0 0,1 1,1 1,0 0,0', '.2,1 .5,1 .5,0', '0,1 1,1 1,.5 0,.5 0,0 1,0', '0,1 1,1 1,0 0,0|.4,.5 1,.5', '0,1 0,.4 1,.4|.7,.8 .7,0', '1,1 0,1 0,.5 1,.5 1,0 0,0', '1,1 0,1 0,0 1,0 1,.5 .3,.5', '0,1 1,1 1,.6 .4,.0', '0,0 0,1 1,1 1,0 0,0|.3,.5 .7,.5', '1,0 1,1 0,1 0,.5 .7,.5'))}


def script(b, text, at, tall, into='inlay', turn=0, w=.17, middle=True):
    """Words in the writing on its cards and crates. turn 90: up the side."""
    m, n = _new(b), len(text)
    st = tall * 1.02
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    o = np.asarray(at, float)
    for k, ch in enumerate(text.upper()):
        for part in GLYPH.get(ch, '').split('|'):
            if part:
                P = []
                for p in part.split(' '):
                    x, y = (float(v) for v in p.split(','))
                    x, y = (k - (n - 1) / 2 if middle else k + .5) * st + (x - .5) * tall * .62, (y - .5) * tall
                    P.append(o + (x * c - y * s, x * s + y * c))
                for p, q in zip(P, P[1:]):
                    _line(b, m, [p, q], tall * w)
    return lay(b, m, into, mat=False)


def keycard(b, c, r):
    """A code card's face: hexagons, a row of blocks, a rule, its owner's name up the side. The coloured edge is `inlay`."""
    m, u = _new(b), lambda x, y: np.asarray(c, float) + r * np.array([x, y])
    hexa = lambda x, y, q: [u(x + q * math.cos(math.pi * k / 3 + math.pi / 6), y + q * math.sin(math.pi * k / 3 + math.pi / 6)) for k in range(6)]
    w = _new(b)
    _poly(b, w, hexa(-.42, .62, .15)), _poly(b, w, hexa(-.42, -.62, .11))
    for i in range(3):
        _rect(b, w, *u(-.56 + i * .14, -.20), *u(-.46 + i * .14, -.11))
        if i < 2:
            _rect(b, w, *u(-.49 + i * .14, -.07), *u(-.39 + i * .14, .02))
    _line(b, w, [u(-.05, .85), u(-.05, -.85)], r * .025), _line(b, w, [u(.18, .85), u(.18, .45)], r * .025)
    lay(b, w, 'raised', mat=False)
    _poly(b, m, hexa(-.13, .50, .15)), _poly(b, m, hexa(-.42, .33, .15))
    _rect(b, m, *u(-.86, -1), *u(-.76, 1)), _rect(b, m, *u(.76, .10), *u(.86, 1)), _poly(b, m, [u(.76, .10), u(.86, .10), u(.76, -.02)])
    lay(b, m, 'inlay', mat=False)
    script(b, 'LEVELSIX', u(.47, 0), r * .22, 'raised', 90)


def console(b, xr, zr, seed=8, lights=True):
    """A wall of controls: rows of square keys, some lit, round lamps, sliders, a meter."""
    rng, m, l, i_ = np.random.default_rng(seed), _new(b), _new(b), _new(b)
    z, row = zr[1], 0
    kinds = ['keys', 'lamps', 'slide', 'small', 'keys', 'meter', 'small']
    hs = dict(keys=.42, lamps=.36, slide=.66, small=.27, meter=.46)
    while z - hs[kinds[row % 7]] > zr[0]:
        k = kinds[row % 7]
        h = hs[k]
        z -= h
        _line(b, l, [(xr[0], z), (xr[1], z)], .022)
        if k in ('keys', 'small'):
            q = h * .82
            n = int((xr[1] - xr[0]) / q)
            for j in range(n):
                x = xr[0] + (j + .5) * (xr[1] - xr[0]) / n
                if rng.random() < .10:
                    continue
                t = i_ if lights and rng.random() < .28 else m
                _rect(b, t, x - q * .36, z + h * .16, x + q * .36, z + h * .84, r=.03)
        elif k == 'lamps':
            n = int((xr[1] - xr[0]) / .34)
            for j in range(n):
                x = xr[0] + (j + .5) * (xr[1] - xr[0]) / n
                _dot(b, m, (x, z + h / 2), .125), _dot(b, i_ if rng.random() < .45 else l, (x, z + h / 2), .075)
        elif k == 'slide':
            n = int((xr[1] - xr[0]) / .42)
            for j in range(n):
                x = xr[0] + (j + .5) * (xr[1] - xr[0]) / n
                _line(b, l, [(x, z + h * .14), (x, z + h * .86)], .045)
                y = z + h * rng.uniform(.25, .75)
                _rect(b, m, x - .13, y - .055, x + .13, y + .055, r=.02)
        else:
            _rect(b, l, xr[0] + .05, z + h * .18, xr[1] - .05, z + h * .82)
            n, on = 22, int(22 * .62)
            for j in range(n):
                x = xr[0] + .12 + (j + .5) * (xr[1] - xr[0] - .24) / n
                if j < on:
                    _line(b, i_, [(x, z + h * .28), (x, z + h * .72)], .06)
        row += 1
    l = np.minimum(l, 255 - np.maximum(m, 0))
    lay(b, m, 'raised', mat=False), b.put('cut', l.astype(np.float32) / 255 * (1 - i_.astype(np.float32) / 255)), b.put('inlay', i_.astype(np.float32) / 255)


def louvres(b, xr, zr, n=9, into='raised'):
    """Slanted slats in a frame with cut corners."""
    m = _new(b)
    c, (x0, x1), (z0, z1) = .32, xr, zr
    O = [(x0 + c, z0), (x1, z0), (x1, z1 - c), (x1 - c, z1), (x0, z1), (x0, z0 + c)]
    _poly(b, m, O)
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    k = 1 - .22 / ((x1 - x0) / 2)
    _poly(b, m, [(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in O], 0)
    for i in range(n):
        z = z0 + .30 + (z1 - z0 - .60) * (i + .5) / n
        w = (z1 - z0 - .6) / n
        _poly(b, m, [(x0 + .34, z - w * .30), (x1 - .34, z - w * .30), (x1 - .34, z + w * .22), (x0 + .34, z + w * .22)])
    lay(b, m, into, O, mat=False)


def stripes(b, xr, z, tall, into='inlay', n=7):
    """Danger. Slanted bars between two lines, the last few running out."""
    m = _new(b)
    s = (xr[1] - xr[0]) / n
    for k in range(-1, n + 1):
        x = xr[0] + k * s
        _poly(b, m, [(x, z), (x + s * .5, z), (x + s * .5 + tall * .55, z + tall), (x + tall * .55, z + tall)])
    for y in (z - .09, z + tall + .09):
        _line(b, m, [(xr[0], y), (xr[1], y)], .05)
    a = m.astype(np.float32) / 255 * (b.inside(box(xr, (z - .2, z + tall + .2))) > 0)
    b.put(into, a)


def reticle(b, c, r, into='inlay'):
    """What its scopes draw: a broken ring, corner brackets, ticks for the drop."""
    m, u = _new(b), lambda x, y: np.asarray(c, float) + r * np.array([x, y])
    for a0 in (12, 102, 192, 282):
        t = np.radians(np.linspace(a0, a0 + 66, 30))
        _line(b, m, [u(math.cos(a), math.sin(a)) for a in t], r * .045)
        t = np.radians(np.linspace(a0 + 20, a0 + 46, 12))
        _line(b, m, [u(.86 * math.cos(a), .86 * math.sin(a)) for a in t], r * .025)
    for s in (1, -1):
        for q in (1, -1):
            _line(b, m, [u(s * .42, q * .28), u(s * .42, q * .42), u(s * .28, q * .42)], r * .03)
        _line(b, m, [u(s * .16, 0), u(s * .62, 0)], r * .022)
    _line(b, m, [u(0, .16), u(0, .62)], r * .022), _line(b, m, [u(0, -.12), u(0, -.80)], r * .022)
    for k in range(5):
        _line(b, m, [u(-.14 + .02 * k, -.22 - .12 * k), u(.14 - .02 * k, -.22 - .12 * k)], r * .022)
    _dot(b, m, u(0, 0), r * .035)
    return lay(b, m, into, mat=False)


def track(b, xr, zr, into='inlay'):
    """The screen of its map box: a green plan of nothing you know, a grid, one thing that moves."""
    g, m = _new(b), _new(b)
    w, h = xr[1] - xr[0], zr[1] - zr[0]
    f = lambda x, y: (xr[0] + w * x, zr[0] + h * y)
    for k in range(9):
        _line(b, g, [f(k / 8, 0), f(k / 8, 1)], .014), _line(b, g, [f(0, k / 8), f(1, k / 8)], .014)
    for d in (0, .07):
        _line(b, m, S(f(.05, .95 - d), f(.32, .90 - d), f(.45, .62 - d), f(.78, .55 - d), f(.98, .20 - d)), .035)
        _line(b, m, S(f(.12 + d, .0), f(.20 + d, .32), f(.42 + d, .44)), .035)
    for k in range(3):
        _dot(b, m, f(.66, .70), .10 + .13 * k, line=.026)
    _dot(b, m, f(.66, .70), .05), _poly(b, m, [f(.30, .22), f(.38, .22), f(.34, .31)])
    for k in range(5):
        _line(b, m, [f(.62, .10 + .045 * k), f(.62 + .3 * (.5 + .5 * math.sin(k * 2.2)), .10 + .045 * k)], .03)
    b.put('cut', g.astype(np.float32) / 255 * .5), b.put(into, m.astype(np.float32) / 255)


def trench(b, xr, zr, step=.30, seed=3):
    """Lines that run, turn at 45 and end in a dot: what is drawn on the walls of the big ships and inside its machines."""
    rng, m = np.random.default_rng(seed), _new(b)
    n = int((zr[1] - zr[0]) / step)
    for k in range(n):
        z, x = zr[0] + (k + .5) * step, xr[0]
        P = [(x, z)]
        while x < xr[1] - .5 and len(P) < 12:
            x += rng.uniform(.35, 1.1)
            P.append((x, z))
            if rng.random() < .55:
                d = step * rng.choice([-1, 1]) if 0 < k < n - 1 else 0
                P.append((x + abs(d), z + d)) if d else None
                P.append((x + abs(d) + .25, z + d)) if d else None
                x += abs(d) + .25
                P.append((x + abs(d), z)) if d else None
                x += abs(d)
            if rng.random() < .22:
                break
        P = [p for p in P if p[0] < xr[1]]
        for p, q in zip(P, P[1:]):
            _line(b, m, [p, q], .045)
        _dot(b, m, P[-1], .085), _dot(b, m, P[-1], .035, 0)
    lay(b, m, 'cut', mat=False)


def burn(b, at, r, seed=4, into='inlay'):
    """A blaster hit: a hole, a ring of soot, scorch thrown out in spikes."""
    rng, m = np.random.default_rng(seed), np.zeros((b.h, b.w), np.float32)
    y, x = np.mgrid[0:b.h, 0:b.w]
    dx, dy = x / b.k + b.x0 - at[0], y / b.k + b.z0 - at[1]
    d, a = np.hypot(dx, dy) / r, np.arctan2(dy, dx)
    f = sum(rng.uniform(.4, 1) * np.cos(k * a + rng.uniform(0, 6.3)) / 1.6 for k in (5, 8, 13, 21, 34)) / 2.2
    e = 1 + .42 * f
    m = np.clip((e - d) * 3.0, 0, 1) * (.55 + .45 * np.clip(1.15 - d, 0, 1))
    b.put(into, (m ** 1.2).astype(np.float32))
    b.put('cut', np.clip((.30 + .05 * f - d) * 12, 0, 1).astype(np.float32))


def whirl(b, c, r, into='raised'):
    """The hole in space its black grenade opens: three arms, each tearing off."""
    m, u = _new(b), lambda q, a: np.asarray(c, float) + r * q * np.array([math.cos(a), math.sin(a)])
    for k in range(3):
        o = 2 * math.pi * k / 3 + .4
        out = [u(.20 + .82 * t, o + 1.55 * t) for t in np.linspace(0, 1, 26)]
        inn = [u(.20 + .82 * t - .34 * math.sin(math.pi * min(1, t * 1.15)) ** .8 * (1 - t * .55), o + 1.55 * t + .55 * (1 - t) ** .6) for t in np.linspace(1, 0, 26)]
        _poly(b, m, out + inn)
        for t in (.50, .72, .88):
            p, q = u(.20 + .82 * t, o + 1.55 * t), u(.20 + .82 * t + .16, o + 1.55 * t + .34)
            _line(b, m, S(p, (np.asarray(p) + q) / 2 + .02, q), r * .10, r * .008)
    _dot(b, m, c, r * .30), _dot(b, m, c, r * .19, 0)
    lay(b, m, into, mat=False)


def tally(b, c, r, into='inlay'):
    """What a soldier paints on his own gun: strokes for each, crossed at five, and a bar over it for the bad day."""
    rng, m = np.random.default_rng(12), _new(b)
    for row in range(3):
        for g in range(2):
            x0, z0 = c[0] - r * .92 + g * r * .98, c[1] + r * (.40 - row * .62)
            n = 4 if (row, g) != (2, 1) else 2
            for k in range(n):
                x = x0 + k * r * .19 + rng.uniform(-.02, .02)
                _line(b, m, [(x, z0 + rng.uniform(-.02, .03)), (x + rng.uniform(-.04, .04), z0 + r * .44)], r * .070, r * .050)
            if n == 4:
                _line(b, m, [(x0 - r * .10, z0 + r * .08), (x0 + r * .70, z0 + r * .36)], r * .070, r * .045)
    a = m.astype(np.float32) / 255
    n = cv2.GaussianBlur(rng.random((b.h, b.w)).astype(np.float32), (0, 0), 1.6)
    b.put(into, a * np.clip((n - .43) * 20, 0, 1))


def mine_face(b, c, r):
    """The lid of a mine: a press plate, a spoked rim, marks for right way up."""
    m, l, i_ = _new(b), _new(b), _new(b)
    _dot(b, m, c, r), _dot(b, m, c, r * .90, 0), _dot(b, m, c, r * .86)
    for q in (.58, .34):
        _dot(b, l, c, r * q, line=r * .035)
    for k in range(24):
        a = 2 * math.pi * k / 24
        _line(b, l, [(c[0] + r * .66 * math.cos(a), c[1] + r * .66 * math.sin(a)), (c[0] + r * .80 * math.cos(a), c[1] + r * .80 * math.sin(a))], r * .035)
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        _poly(b, i_, [c + u * r * .30 + v * r * .075, c + u * r * .97 + v * r * .15, c + u * r * .97 - v * r * .15, c + u * r * .30 - v * r * .075])
    _dot(b, m, c, r * .24, 0), _dot(b, m, c, r * .20)
    lay(b, m, 'raised', mat=False)
    i = i_.astype(np.float32) / 255
    b.put('cut', l.astype(np.float32) / 255 * (1 - i)), b.put('inlay', i)


_cat = lambda *F: (lambda b: [f(b) for f in F] and None)
W = (-1.8, 1.8)
_f, _p = dict(proud='own'), lambda *c: dict(paint=True, gold=c)
SHEET = dict(hull=(lambda b: hull(b, W, W), 'ship_grey', 0, dict(proud='own', stand=.09)), console=(lambda b: console(b, (-1.7, 1.7), (-1.75, 1.75)), 'console_black', 0, dict(proud=(.17, .18, .20), wake=(1.0, .16, .05), gold=(.80, .09, .03), paint=True)),
             keycard=(lambda b: keycard(b, (0, 0), 1.85), 'console_black', 0, dict(proud=(.86, .87, .88), polish=1.0, gold=(.62, .010, .008), paint=True)), script=(_cat(lambda b: script(b, 'ROGUE', (0, 1.0), .62), lambda b: script(b, 'WAR', (0, .0), .78), lambda b: script(b, 'BAY 12', (0, -1.0), .52)), 'ship_grey', 0, _p(.78, .80, .80)),
             louvres=(lambda b: louvres(b, (-1.7, 1.7), (-1.6, 1.6)), 'crinkle_black', 0, dict(proud='own', stand=.10)), stripes=(_cat(lambda b: stripes(b, W, .2, .95), lambda b: stripes(b, W, -1.35, .55, n=12)), 'shell_white', .3, _p(.62, .15, .012)),
             reticle=(lambda b: reticle(b, (0, 0), 1.65), 'console_black', 0, dict(wake=(1.0, .05, .02), gold=(.85, .035, .02), paint=True)), tracker=(lambda b: track(b, (-1.7, 1.7), (-1.6, 1.6)), 'console_black', 0, dict(wake=(.06, 1.0, .35), gold=(.05, .70, .26), paint=True)),
             trench=(lambda b: trench(b, W, (-1.75, 1.75)), 'droid_dark', 0, {}), burns=(_cat(lambda b: burn(b, (-.55, .55), 1.05), lambda b: burn(b, (1.0, -.75), .62, 7), lambda b: burn(b, (-1.1, -1.2), .40, 9)), 'shell_white', 0, _p(.016, .014, .013)),
             whirl=(lambda b: whirl(b, (0, 0), 1.60), 'droid_dark', 0, _f), tally=(lambda b: tally(b, (0, .05), 1.55), 'crinkle_black', 0, _p(.72, .70, .62)), mine_face=(lambda b: mine_face(b, np.array([0, 0.]), 1.75), 'mine_steel', 0, _p(.60, .15, .012)))
