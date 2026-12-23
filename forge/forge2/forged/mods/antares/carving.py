"""What the Antaresians cut into the blue. Drawn new; docs/mods/antares/KIT.md says which picture each came from. The letters are ours."""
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

# ten letters, in a box -1..1, straight strokes with one bent: rubbed off a wall nobody could read
A = ([[(-.6, 1), (-.6, -1), (.6, -1), (.6, -.3)]], [[(-.6, 1), (.6, 1), (-.6, 0), (.6, 0)], [(.6, 0), (.6, -1)]], [[(-.6, 1), (.6, 1)], [(0, 1), (0, -1)], [(-.45, -.1), (.45, -.1)]], [[(-.6, -1), (-.6, 1), (.6, 1)], [(-.6, .1), (.3, .1), (.3, -1)]], [[(.6, 1), (-.6, 1), (-.6, -1), (.6, -1)], [(0, .1), (.6, .1)]],
     [[(-.6, 1), (0, .2), (.6, 1)], [(0, .2), (0, -1)], [(-.45, -.55), (0, -.55)]], [[(-.6, -1), (.6, -1), (.6, 1), (-.6, 1), (-.6, .2)], [(-.1, .2), (-.1, -.4)]], [[(-.6, 1), (-.6, -1)], [(.6, 1), (.6, -1)], [(-.6, .4), (.6, -.4)]], [[(-.6, 1), (.6, 1), (.6, .2), (-.6, .2), (-.6, -1)], [(.1, -.3), (.6, -1)]], [[(-.6, .5), (0, 1), (.6, .5), (.6, -1)], [(-.6, -.2), (.6, -.2)], [(-.6, .5), (-.6, -1)]])


def rune(b, m, g, c, s, turn=0.0, w=.17, on=255):
    k, q = math.cos(turn), math.sin(turn)
    for P in A[g % 10]:
        _line(b, m, [(c[0] + s * (x * .62 * k - z * q), c[1] + s * (x * .62 * q + z * k)) for x, z in P], 2 * s * w, on=on)


def forked(b, m, c=(0, 0), s=1.0, on=255):
    """Their sign: three prongs down, two bars up, a post through."""
    t = lambda x, z: (c[0] + s * x, c[1] + s * z)
    _line(b, m, [t(0, 1.45), t(0, -.9)], .20 * s, on=on)
    for z, w in ((1.02, .42), (.52, .74)):
        _line(b, m, [t(-w, z), t(w, z)], .20 * s, on=on)
    _line(b, m, [t(-.86, -.40), t(-.86, .02), t(.86, .02), t(.86, -.40)], .20 * s, on=on)
    for x, z in ((-.86, -.40), (0, -.90), (.86, -.40)):
        _poly(b, m, [t(x - .24, z - .02), t(x + .24, z - .02), t(x + .13, z - .30), t(x, z - .62), t(x - .13, z - .30)], on)


def forked_sign(b):
    m = _new(b)
    forked(b, m, (0, -.02), 1.08)
    b.put('inlay', F(m))


def seal(b):
    """ATR_DMAA-DMJS: it is the floor of the last room, and you are standing on it."""
    m, r = _new(b), _new(b)
    for R in (1.70, 1.08):
        _dot(b, r, (0, 0), R, line=.09)
    for k in range(18):
        a = TAU * k / 18
        rune(b, m, 7 * k + k // 3, (1.39 * math.cos(a), 1.39 * math.sin(a)), .165, a - math.pi / 2, .16)
    forked(b, m, (0, -.05), .58)
    b.put('raised', F(r)), b.put('inlay', F(m) * (1 - F(r)))


def brushed(b):
    """ATR_NWBA: painted on in a hurry with something wide."""
    m = _new(b)
    for P, w in ((((-1.32, 1.05), (-1.0, 1.42), (-.62, 1.10), (-.98, .72), (-1.30, .34)), .20), (((-.80, .55), (-.50, .30)), .22), (((.40, 1.42), (.62, .95), (1.25, .30)), .22), (((1.28, 1.40), (.95, .85), (.42, .22)), .19), (((-1.25, -.30), (-1.05, -.85), (-1.28, -1.42)), .21), (((-1.12, -.80), (-.70, -.62), (-.42, -.95), (-.50, -1.40)), .18), (((.34, -.42), (.80, -.28), (1.32, -.52)), .20), (((.38, -.92), (.85, -.74), (1.30, -1.02)), .20), (((.62, -1.42), (1.05, -1.32)), .22)):
        Q = S(*P)
        for i, (a, c) in enumerate(zip(Q, Q[1:])):
            _line(b, m, [a, c], w * (.40 + .75 * math.sin(math.pi * (i + 1) / (len(Q) + 1)) ** .7))
    b.put('inlay', F(m))


def horned(b):
    """BBRNA1: the one who is waiting."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        for P, w in ((((.62, .52), (1.15, .72), (1.52, 1.22), (1.50, 1.66)), .34), (((.80, .02), (1.28, .05), (1.62, .42)), .24), (((.72, -.42), (1.15, -.55), (1.45, -.32)), .18)):
            Q = S(*[(s * x, z) for x, z in P])
            for i, (a, c) in enumerate(zip(Q, Q[1:])):
                _line(b, m, [a, c], w * (1 - .92 * i / len(Q)))
    _poly(b, m, C((0, 1.62), (.42, 1.20), (.80, .70), (.92, .10), (.72, -.52), (.42, -1.05), (0, -1.68), (-.42, -1.05), (-.72, -.52), (-.92, .10), (-.80, .70), (-.42, 1.20)))
    for s in (1, -1):
        _poly(b, m, [(s * .12, .02), (s * .78, .42), (s * .74, .06), (s * .30, -.18)], 0), _poly(b, l, [(s * .20, .02), (s * .70, .32), (s * .66, .08), (s * .32, -.10)])
        _line(b, m, S((s * .06, 1.35), (s * .34, .92), (s * .20, .40)), .06, on=0), _line(b, m, S((s * .80, .0), (s * .56, -.42), (s * .30, -.62)), .07, on=0)
    _poly(b, m, [(0, -.12), (.12, -.44), (-.12, -.44)], 0), _poly(b, m, C((-.40, -.66), (0, -.58), (.40, -.66), (.24, -1.02), (0, -1.10), (-.24, -1.02)), 0)
    for x in L(-.28, .28, 5):
        _poly(b, m, [(x - .055, -.60), (x + .055, -.60), (x, -.86)])
    b.put('raised', F(m)), b.put('inlay', F(l))


def hooded(b):
    """ANTA6_4: there is one in every wall of the long corridor. Count them going in."""
    m, c = _new(b), _new(b)
    _poly(b, m, [(-1.20, -E), (-1.20, .70)] + [(1.20 * math.cos(a), .70 + 1.02 * math.sin(a)) for a in L(math.pi, 0, 30)] + [(1.20, -E)]), _poly(b, m, [(-1.02, -1.62), (-1.02, .70)] + [(1.02 * math.cos(a), .70 + .84 * math.sin(a)) for a in L(math.pi, 0, 30)] + [(1.02, -1.62)], 0)
    f = _new(b)
    _poly(b, f, C((0, 1.40), (.30, 1.18), (.38, .82), (.72, .55), (.80, .10), (.55, -.20), (.62, -.90), (.82, -1.60), (-.82, -1.60), (-.62, -.90), (-.55, -.20), (-.80, .10), (-.72, .55), (-.38, .82), (-.30, 1.18)))
    _poly(b, f, C((0, 1.16), (.17, 1.0), (.17, .78), (0, .58), (-.17, .78), (-.17, 1.0)), 0)
    for s in (1, -1):
        for P in (((.10, .40), (.16, -.40), (.12, -1.58)), ((.34, -.25), (.36, -.90), (.44, -1.58)), ((.62, .42), (.30, .08), (.05, .16))):
            _line(b, f, S(*[(s * x, z) for x, z in P]), .05, on=0)
    _dot(b, c, (.075, .88), .045), _dot(b, c, (-.075, .88), .045)
    b.put('raised', np.maximum(F(m), F(f))), b.put('inlay', F(c))


def deep_maze(b):
    """ATR_FLOK: on the bias, so that you lose the way sooner."""
    m = _new(b)
    R = lambda x, z: ((x - z) * .7071, (x + z) * .7071)
    for i in range(-3, 4):
        for j in range(-3, 4):
            c = (1.12 * i, 1.12 * j)
            q = 1 if (i + j) % 2 else -1
            _line(b, m, [R(c[0] + q * x, c[1] + z) for x, z in ((-.46, -.46), (-.46, .46), (.46, .46), (.46, -.18), (-.12, -.18), (-.12, .14), (.14, .14))], .13)
    b.put('raised', F(m) * np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1))


def skull_row(b):
    """ANTA1_2: along the top of every wall."""
    m, l = _new(b), _new(b)
    for z in (1.02, -.10, -1.22):
        for k in range(4):
            x = -1.29 + .86 * k
            s = _new(b)
            _poly(b, s, C((x, z + .46), (x + .30, z + .38), (x + .38, z + .08), (x + .26, z - .14), (x + .20, z - .40), (x - .20, z - .40), (x - .26, z - .14), (x - .38, z + .08), (x - .30, z + .38)))
            for q in (1, -1):
                _dot(b, s, (x + q * .16, z + .06), .105, 0)
            _poly(b, s, [(x, z - .06), (x + .05, z - .17), (x - .05, z - .17)], 0)
            for q in (-.10, 0, .10):
                _line(b, s, [(x + q, z - .27), (x + q, z - .42)], .028, on=0)
            m = np.maximum(m, s)
        _poly(b, m, box((-E, E), (z - .53, z - .465)))
    b.put('raised', F(m))


def ring_weave(b):
    """ANTG3_6: links, over and under, for as long as the wall is."""
    h = np.zeros((b.h, b.w), np.float32)
    _poly(b, t := _new(b), box((-E, E), (1.34, 1.66))), _poly(b, t, box((-E, E), (-1.66, -1.34)))
    O = [(x, z, k) for k, z in enumerate((.62, 0, -.62)) for x in L(-1.86, 1.86, 5) + (.465 if k % 2 else 0)]
    for x, z, k in O:
        o, e = _new(b), _new(b)
        _dot(b, e, (x, z), .52, line=.25), _dot(b, o, (x, z), .52, line=.15)
        h = np.where(o > 0, 1, np.where(e > 0, 0, h))
    b.put('raised', (np.maximum(h, F(t)) * np.clip(b.inside(box((-E, E), (-E, E))) * 40, 0, 1)).astype(np.float32))


def war_flag(b):
    """PTFLAGD."""
    m, l = _new(b), _new(b)
    _poly(b, m, box((-1.62, 1.62), (1.42, 1.70)))
    for s in (1, -1):
        _dot(b, m, (s * 1.60, 1.56), .19)
    O = [(-1.12, 1.44), (1.12, 1.44), (1.12, -.90), (0, -1.70), (-1.12, -.90)]
    _line(b, l, O, .12)
    for k in range(2):
        z = .98 - .40 * k
        _line(b, l, [(-.98, z), (0, z - .62), (.98, z)], .14)
    forked(b, l, (0, -.52), .46)
    b.put('raised', F(m)), b.put('inlay', F(l) * (1 - F(m)))


def spark(b):
    """APBXA0: where it hits you."""
    m = _new(b)
    for k in range(4):
        a = TAU * k / 4
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        for r0, r1, w in ((0, .62, .42), (.55, 1.02, .26), (.95, 1.38, .15), (1.32, 1.66, .07)):
            _poly(b, m, [d * r0 + n * w, d * r1 + n * w, d * r1 - n * w, d * r0 - n * w])
        for s in (1, -1):
            _line(b, m, [d * .42 + n * s * .30, d * .42 + n * s * .72, d * .78 + n * s * .72, d * .78 + n * s * 1.04, d * 1.14 + n * s * 1.04], .11)
            _line(b, m, [d * 1.0 + n * s * .15, d * 1.0 + n * s * .42, d * 1.36 + n * s * .42], .08)
    b.put('inlay', F(m))


def stage_sign(b):
    """PTRESUPL: it is telling you how much is left. It is lying."""
    m = _new(b)
    _poly(b, m, box((-1.66, 1.66), (-.62, .62))), _poly(b, m, box((-1.56, 1.56), (-.52, .52)), 0)
    b.put('raised', F(m)), b.words('STAGE 4', (0, .05), .40, 'inlay', kind='plain', track=.04)


_p = lambda *c: dict(paint=True, gold=c)
_l = lambda c, **k: dict(paint=True, gold=c, wake=c, **k)
YEL, BLU = (1.0, .66, .040), (.10, .38, 1.0)
OWN = dict(proud='own', stand=.16)
SHEET = dict(forked_sign=(forked_sign, 'ant_marble', 0, _l(YEL)), seal=(seal, 'ant_rock', 0, dict(**OWN, **_l(YEL))), brushed=(brushed, 'ant_metal', 0, _p(.90, .56, .040)), horned=(horned, 'ant_marble', 0, dict(**OWN, **_l((1.0, .12, .020)))), hooded=(hooded, 'ant_rock', 0, dict(proud=(.030, .110, .440), polish=.8, stand=.17, **_l(YEL))), deep_maze=(deep_maze, 'star_black', 0, dict(proud=(.020, .085, .400), polish=1.0, stand=.12)),
             skull_row=(skull_row, 'moss_marble', 0, dict(**OWN)), ring_weave=(ring_weave, 'ember_marble', 0, dict(**OWN)), war_flag=(war_flag, 'flag_blue', 0, dict(proud=(.20, .13, .075), polish=.8, stand=.14, **_p(.86, .40, .035))), spark=(spark, 'black_flint', 0, _l(BLU)), stage_sign=(stage_sign, 'gun_real', 0, dict(proud=(.020, .085, .360), polish=1.0, stand=.12, **_l((.36, .78, .60)))))
