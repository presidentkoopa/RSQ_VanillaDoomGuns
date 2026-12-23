"""What Venturous carves, paints and prints, by the place it is found in. Drawn new; which wall each came from is in docs/mods/venturous/KIT.md.

The signs are pictures and made-up letters: they say nothing in any language. The words on crates and maps are plain English. No Latin, ever."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
T = np.linspace


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def _round(c, r):
    """Points by turn (0 at the top, clockwise, 1 is all the way) and distance."""
    c = np.asarray(c, float)
    return lambda a, q: c + r * q * np.array([math.sin(2 * math.pi * a), math.cos(2 * math.pi * a)])


def _done(b, m, l, into):
    a = lay(b, m, into)
    if l is not None:
        b.put('cut', l.astype(np.float32) / 255 * a)


def _dark(b, m, P):
    b.put('ground', b.fill(P) * (1 - m.astype(np.float32) / 255))


# ================================================================ Mesoamerica
def _hook(b, m, f, w):
    """A square curl in a cell 0..1 by 0..1, put anywhere by f."""
    P = [(.05, .05), (.95, .05), (.95, .92), (.22, .92), (.22, .38), (.62, .38), (.62, .60)]
    q = [f(*p) for p in P]
    for a, c in zip(q, q[1:]):
        _line(b, m, [a, c], w)


def sun_door(b, c, r, into='raised'):
    """The door that is a sun with somebody in it: rings of square curls, four keys at the four winds, a face showing its teeth, feathers standing off it."""
    m, l, u, o = _new(b), _new(b), _in(c, r), _round(c, r)
    _dot(b, m, c, r), _dot(b, m, c, r * .955, 0), _dot(b, m, c, r * .925), _dot(b, m, c, r * .895, 0)
    n = 26
    for k in range(n):
        _hook(b, m, lambda x, y: o((k + .08 + .84 * x) / n, .70 + .155 * y), r * .026)
    _dot(b, m, c, r * .665), _dot(b, m, c, r * .62, 0)
    for k in range(32):
        _dot(b, m, o((k + .5) / 32, .585), r * .020) if 9 < k < 22 else None
    for k in range(15):                                       # feathers, long at the top
        a = (k - 7) * .042
        L = .60 - .010 * abs(k - 7)
        _poly(b, m, [o(a - .013, .26), o(a - .019, L - .09), o(a, L), o(a + .019, L - .09), o(a + .013, .26)])
        _line(b, l, [o(a, .30), o(a, L - .05)], r * .012)
    for k in range(4):                                        # T keys
        for q, w, d in ((0, .46, -.05), (255, .40, 0), (0, .30, .036), (255, .20, .066)):
            a = k / 4
            h = lambda x, y: c + r * np.array([x * math.cos(2 * math.pi * a) + y * math.sin(2 * math.pi * a), -x * math.sin(2 * math.pi * a) + y * math.cos(2 * math.pi * a)])
            t, s, z0, z1 = w / 2, w * .20, .62 + d, .985 - max(d, 0)
            _poly(b, m, [h(-t, z1), h(t, z1), h(t, z1 - .11 + d * .7), h(s, z1 - .11 + d * .7), h(s, z0), h(-s, z0), h(-s, z1 - .11 + d * .7), h(-t, z1 - .11 + d * .7)], q)
    g = u
    u = lambda x, y: g(x * 1.28, y * 1.28 - .06)
    _poly(b, m, C(u(0, .30), u(-.25, .26), u(-.31, .02), u(-.25, -.26), u(0, -.33), u(.25, -.26), u(.31, .02), u(.25, .26)), 0)
    _poly(b, m, C(u(0, .27), u(-.22, .235), u(-.275, .02), u(-.22, -.24), u(0, -.30), u(.22, -.24), u(.275, .02), u(.22, .235)))
    for s in (1, -1):
        _dot(b, m, u(s * .40, .0), r * .085), _dot(b, m, u(s * .40, 0), r * .055, 0), _dot(b, m, u(s * .40, 0), r * .03)
        _line(b, l, S(u(s * .02, .10), u(s * .10, .155), u(s * .24, .13)), r * .034, r * .015)
        _poly(b, m, C(u(s * .045, .055), u(s * .12, .105), u(s * .215, .06), u(s * .12, .015)), 0), _dot(b, m, u(s * .125, .055), r * .028)
        _line(b, l, S(u(s * .06, -.03), u(s * .15, -.06), u(s * .22, -.02)), r * .014)
    for k in range(5):
        _line(b, l, [u(-.16 + .08 * k, .19), u(-.16 + .08 * k, .235)], r * .020)
    _line(b, l, S(u(-.045, .06), u(-.09, -.045), u(0, -.075), u(.09, -.045), u(.045, .06)), r * .016)
    _poly(b, m, C(u(0, -.105), u(-.17, -.10), u(-.19, -.17), u(-.13, -.235), u(.13, -.235), u(.19, -.17), u(.17, -.10)), 0)
    for k in range(6):
        x = -.125 + .05 * k
        _poly(b, m, [u(x - .020, -.108), u(x + .020, -.108), u(x + .016, -.160), u(x - .016, -.160)]), _poly(b, m, [u(x - .018, -.232), u(x + .018, -.232), u(x + .014, -.185), u(x - .014, -.185)])
    _dark(b, m, [o(t, 1.0) for t in T(0, 1, 90)])
    _done(b, m, l, into)


def two_serpents(b, xr, z, tall, into='raised', loops=3):
    """One snake with a head at each end, wound up and down between them, both mouths open."""
    m, l = _new(b), _new(b)
    w, mid = xr[1] - xr[0], z + tall / 2
    x0, x1 = xr[0] + w * .215, xr[1] - w * .215
    A = tall * .40
    n = loops * 2 - 1
    P = [(x0 - w * .015, mid + A * .55)]
    for k in range(n):                                        # straight runs with round turns
        x = x0 + (x1 - x0) * (k + .5) / n
        q = 1 if k % 2 else -1
        P += [(x - (x1 - x0) / n * .30, mid + q * A * .78), (x, mid + q * A), (x + (x1 - x0) / n * .30, mid + q * A * .78)]
    P += [(x1 + w * .015, mid + A * .55)]
    P = spline(P, 16)
    g = tall * .185
    N = np.gradient(P, axis=0)
    N = np.c_[-N[:, 1], N[:, 0]] / np.linalg.norm(N, axis=1)[:, None]
    _line(b, m, P, g)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = g * .34
    for j, q in enumerate(np.arange(s, L[-1] - s, s)):        # scales: crossed cuts, a belly line
        p, v = np.array([np.interp(q, L, P[:, k]) for k in (0, 1)]), np.array([np.interp(q, L, N[:, k]) for k in (0, 1)])
        t = np.array([v[1], -v[0]])
        for d in (-1, 1):
            _line(b, l, [p - v * g * .40, p + t * d * s * 1.0 + v * g * .40], g * .040)
    for d, e in ((1, P[-1]), (-1, P[0])):                     # the heads look out
        k = tall * .30
        u = lambda x, y: e + k * np.array([d * x, y])
        _poly(b, m, C(u(-.35, -.20), u(-.25, .42), u(.20, .66), u(.75, .52), u(1.28, .50), u(1.42, .22), u(.95, .12), u(.45, .02), u(.30, -.22), u(.55, -.42), u(1.05, -.50), u(1.0, -.74), u(.45, -.72), u(-.05, -.55)))
        _dot(b, m, u(.30, .33), k * .17, 0), _dot(b, m, u(.30, .33), k * .105)
        for x, y, h in ((1.18, .22, -.34), (.95, .14, -.20), (.75, .09, -.17)):
            _poly(b, m, [u(x - .08, y + .05), u(x + .09, y + .05), u(x - .02, y + h)])
        for x, h in ((.92, .28), (.70, .20)):
            _poly(b, m, [u(x - .08, -.50), u(x + .08, -.50), u(x - .04, -.50 + h)])
        _line(b, m, S(u(.35, -.20), u(.75, -.16), u(1.15, -.22), u(1.45, -.10)), k * .09, k * .03), _line(b, m, S(u(1.12, -.21), u(1.35, -.28), u(1.50, -.40)), k * .06, k * .02)
        _line(b, l, S(u(1.36, .36), u(1.22, .42), u(1.14, .34)), k * .05), _line(b, l, S(u(.05, .50), u(.45, .56), u(.95, .40)), k * .045)
        for q in (0, 1, 2):
            _line(b, m, S(u(-.10 - .14 * q, .42 - .1 * q), u(-.20 - .2 * q, .84 - .10 * q), u(.10 - .3 * q, 1.02 - .14 * q)), k * .15, k * .05)
    _dark(b, m, box(xr, (z, z + tall)))
    for q in (z + tall * .02, z + tall * .98):
        _line(b, m, [(xr[0], q), (xr[1], q)], tall * .03)
    _done(b, m, l, into)


def step_band(b, xr, z, tall, into='raised'):
    """Temple steps going up on one side and down in a square curl on the other, side by side along an edge."""
    m = _new(b)
    n = max(1, round((xr[1] - xr[0]) / (tall * 1.35)))
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        u = lambda x, y: (xr[0] + (k + x) * s, z + y * tall)
        _poly(b, m, [u(.02, .06), u(.98, .06), u(.98, .16), u(.52, .16), u(.52, .32), u(.41, .32), u(.41, .50), u(.30, .50), u(.30, .68), u(.19, .68), u(.19, .90), u(.02, .90)])
        for a, c in zip(((.62, .30), (.62, .86), (.92, .86), (.92, .42), (.76, .42)), ((.62, .86), (.92, .86), (.92, .42), (.76, .42), (.76, .66))):
            _line(b, m, [u(*a), u(*c)], tall * .10)
        _dot(b, m, u(.11, .30), tall * .06, 0)
    _dark(b, m, box(xr, (z, z + tall)))
    return lay(b, m, into)


# ================================================================ Egypt
def scarab(b, c, r, into='raised'):
    """The beetle with a falcon's wings, the sun in its hands."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        for row, (r0, r1, n) in enumerate(((.14, .60, 9), (.54, .98, 13))):      # wings: two rows of feathers round a bent arm
            for k in range(n):
                a = math.radians(-8 + 62 * k / (n - 1))
                o = np.array([s * .10, -.20])
                f = lambda q, d: u(s * (.10 + q * math.cos(a - .18 + d)), -.24 + q * math.sin(a - .18 + d) * (.92))
                R = r1 * (1 - .10 * (k / (n - 1)) ** 2)
                _poly(b, m, [f(r0, -.042), f(R - .05, -.036), f(R, 0), f(R - .05, .036), f(r0, .042)])
                _line(b, l, [f(r0 + .03, .0), f(R - .05, .0)], r * .009), _line(b, l, [f(r0, .042), f(R - .03, .038)], r * .012)
        _line(b, m, S(u(s * .12, .10), u(s * .34, .42), u(s * .62, .62), u(s * .80, .60)), r * .10, r * .05)
        for P in (((s * .15, .20), (s * .24, .36), (s * .12, .48)), ((s * .20, -.18), (s * .36, -.30), (s * .30, -.50)), ((s * .14, -.36), (s * .24, -.50), (s * .14, -.70))):
            _line(b, m, S(*[u(*p) for p in P]), r * .055, r * .035)
    _poly(b, m, C(u(0, -.50), u(-.20, -.36), u(-.25, -.05), u(-.17, .14), u(0, .17), u(.17, .14), u(.25, -.05), u(.20, -.36)), 0)
    _poly(b, m, C(u(0, -.47), u(-.18, -.34), u(-.225, -.05), u(-.15, .115), u(0, .14), u(.15, .115), u(.225, -.05), u(.18, -.34)))
    _poly(b, m, C(u(-.15, .15), u(-.13, .27), u(0, .31), u(.13, .27), u(.15, .15), u(0, .125)), 0), _poly(b, m, C(u(-.13, .165), u(-.11, .25), u(0, .285), u(.11, .25), u(.13, .165), u(0, .145)))
    _line(b, l, [u(0, .02), u(0, -.46)], r * .016), _line(b, l, S(u(-.21, .0), u(0, .05), u(.21, .0)), r * .018)
    for s in (1, -1):
        for k in (1, 2, 3):
            _line(b, l, S(u(s * .05 * k, .0), u(s * .058 * k, -.18), u(s * .035 * k, -.40)), r * .008)
        _dot(b, l, u(s * .06, .225), r * .018)
    _dot(b, m, u(0, .60), r * .17), _dot(b, l, u(0, .60), r * .135, line=r * .014)
    _dot(b, m, u(0, -.80), r * .085, line=r * .03), _line(b, m, [u(-.12, -.905), u(.12, -.905)], r * .035)
    _done(b, m, l, into)


def _sign(b, m, l, k, u, w):
    """Ten pictures off a tomb wall, each in a cell -.5...5 both ways."""
    if k == 0:                                                # an ankh
        _poly(b, m, C(u(0, .02), u(-.17, .22), u(-.13, .42), u(0, .46), u(.13, .42), u(.17, .22))), _poly(b, m, C(u(0, .09), u(-.09, .23), u(-.07, .36), u(0, .385), u(.07, .36), u(.09, .23)), 0)
        _poly(b, m, [u(-.05, .05), u(.05, .05), u(.08, -.46), u(-.08, -.46)]), _poly(b, m, [u(-.28, .09), u(0, .035), u(.28, .09), u(.28, -.07), u(0, -.015), u(-.28, -.07)])
    elif k == 1:                                              # an ibis, walking
        _poly(b, m, C(u(-.34, .02), u(-.10, .17), u(.12, .13), u(.20, -.03), u(-.02, -.14), u(-.24, -.10)))
        _line(b, m, S(u(.12, .08), u(.24, .20), u(.14, .32), u(.22, .42)), w * 1.3, w * .9), _dot(b, m, u(.20, .40), .055 * abs(u(1, 0)[0] - u(0, 0)[0])), _line(b, m, S(u(.24, .41), u(.40, .36), u(.46, .20)), w * .9, w * .3)
        _line(b, m, [u(-.02, -.10), u(.04, -.30), u(-.04, -.46), u(.12, -.46)], w * .7), _line(b, m, [u(.06, -.10), u(.18, -.28), u(.12, -.44), u(.28, -.44)], w * .7)
        _line(b, l, S(u(-.30, .02), u(-.08, .06), u(.12, .02)), w * .4), _line(b, l, S(u(-.24, -.04), u(-.06, .0), u(.08, -.04)), w * .4)
    elif k == 2:                                              # the boat with the sun in it
        _poly(b, m, S(u(-.48, .06), u(-.36, -.16), u(0, -.24), u(.36, -.16), u(.48, .06)).tolist() + S(u(.40, .02), u(.26, -.10), u(0, -.14), u(-.26, -.10), u(-.40, .02)).tolist())
        _line(b, m, S(u(-.45, .02), u(-.47, .22), u(-.38, .28)), w), _line(b, m, S(u(.45, .02), u(.47, .22), u(.38, .28)), w), _dot(b, m, u(0, .10), .17 * abs(u(1, 0)[0] - u(0, 0)[0])), _dot(b, l, u(0, .10), .12 * abs(u(1, 0)[0] - u(0, 0)[0]), line=w * .4)
        for q in (-.36, -.44):
            _line(b, m, [u(-.44 + .11 * i, q + (.03 if i % 2 else -.03)) for i in range(9)], w * .55)
    elif k == 3:                                              # the eye with its tear
        _poly(b, m, C(u(-.40, .06), u(-.15, .22), u(.12, .20), u(.40, .02), u(.10, -.08), u(-.18, -.06))), _poly(b, m, C(u(-.28, .06), u(-.12, .15), u(.10, .14), u(.26, .04), u(.08, -.02), u(-.14, -.01)), 0), _dot(b, m, u(-.02, .07), .075 * abs(u(1, 0)[0] - u(0, 0)[0]))
        _line(b, m, S(u(-.42, .24), u(-.10, .38), u(.20, .34), u(.46, .18)), w * 1.1, w * .7), _line(b, m, S(u(.02, -.06), u(.05, -.24), u(.0, -.42)), w), _line(b, m, S(u(-.16, -.05), u(-.20, -.24), u(-.38, -.32), u(-.42, -.20), u(-.32, -.18)), w * .9, w * .6)
    elif k == 4:                                              # the black dog on his chest
        _poly(b, m, box((u(-.44, 0)[0], u(.44, 0)[0]), (u(0, -.46)[1], u(0, -.20)[1]))), [_line(b, l, [u(x, -.44), u(x, -.24)], w * .45) for x in (-.30, -.10, .10, .30)]
        _poly(b, m, C(u(-.38, -.17), u(-.34, .02), u(-.06, .06), u(.12, .16), u(.14, .30), u(.36, .24), u(.38, .19), u(.24, .14), u(.22, -.02), u(.38, -.12), u(.40, -.17))), _poly(b, m, [u(.10, .26), u(.10, .48), u(.18, .30)]), _poly(b, m, [u(.17, .28), u(.21, .47), u(.25, .27)]), _line(b, m, S(u(-.36, -.10), u(-.46, -.14), u(-.47, -.34)), w, w * .6)
    elif k == 5:                                              # a feather, a loaf, a stroke
        _poly(b, m, C(u(-.20, -.44), u(-.26, .10), u(-.20, .42), u(-.02, .36), u(-.08, .0), u(-.14, -.44))), _line(b, l, S(u(-.18, -.36), u(-.18, .05), u(-.13, .32)), w * .5), _poly(b, m, [u(.32 * math.cos(a) * .5 + .24, -.10 + .20 * math.sin(a)) for a in T(0, math.pi, 16)]), _line(b, m, [u(.10, -.26), u(.38, -.26)], w * .9), _line(b, m, [u(.10, -.40), u(.38, -.40)], w * .9)
    elif k == 6:                                              # a man rowing on his knees
        _dot(b, m, u(-.04, .32), .09 * abs(u(1, 0)[0] - u(0, 0)[0])), _poly(b, m, [u(-.18, .20), u(.12, .20), u(.05, -.12), u(-.12, -.12)]), _poly(b, m, C(u(-.14, -.10), u(.10, -.08), u(.30, -.24), u(.32, -.42), u(.18, -.44), u(-.22, -.44), u(-.24, -.34))), _line(b, m, S(u(.08, .14), u(.26, .10), u(.36, .28)), w), _line(b, m, S(u(-.14, .16), u(-.30, .02), u(-.30, -.16)), w), _line(b, m, [u(.32, .46), u(.42, -.30)], w * .8), _poly(b, m, [u(.37, -.26), u(.46, -.25), u(.47, -.46), u(.38, -.46)])
    elif k == 7:                                              # a snake with horns
        _line(b, m, S(u(-.46, -.18), u(-.30, -.05), u(-.14, -.20), u(.02, -.06), u(.18, -.20), u(.26, .0), u(.30, .20)), w * .8, w * 1.3), _poly(b, m, C(u(.24, .20), u(.28, .34), u(.46, .28), u(.42, .18))), _line(b, m, [u(.30, .30), u(.24, .46)], w * .5), _line(b, m, [u(.36, .31), u(.38, .46)], w * .5), _line(b, m, [u(-.42, -.40), u(.42, -.40)], w * .8)
    elif k == 8:                                              # a jar pouring
        _poly(b, m, C(u(-.30, .24), u(-.32, .0), u(-.14, -.18), u(.04, .0), u(.02, .24))), _poly(b, m, [u(-.24, .20), u(-.04, .20), u(-.02, .40), u(-.26, .40)]), _line(b, m, S(u(0, .30), u(.22, .30), u(.28, .10), u(.28, -.44)), w * .9)
        for q in (-.30, -.42):
            _line(b, m, [u(-.36 + .11 * i, q + (.03 if i % 2 else -.03)) for i in range(6)], w * .55)
    else:                                                     # an owl looking at you
        _poly(b, m, C(u(-.20, .10), u(-.24, .30), u(-.12, .44), u(.10, .44), u(.22, .30), u(.18, .08), u(.26, -.24), u(.06, -.34), u(-.18, -.30), u(-.30, -.44), u(-.26, -.12)))
        for s in (1, -1):
            _dot(b, m, u(s * .09, .28), .065 * abs(u(1, 0)[0] - u(0, 0)[0]), 0), _dot(b, m, u(s * .09, .28), .03 * abs(u(1, 0)[0] - u(0, 0)[0]))
        _poly(b, m, [u(-.03, .25), u(.03, .25), u(0, .16)], 0), _line(b, m, [u(.0, -.32), u(-.02, -.46), u(.12, -.46)], w * .7), _line(b, l, S(u(.16, .0), u(.02, -.14), u(-.18, -.22)), w * .5), _line(b, l, S(u(.18, -.12), u(.06, -.22), u(-.10, -.28)), w * .5)


def tomb_wall(b, xr, zr, rows=2, into='raised', seed=4):
    """Pictures in rows between ruled lines, a band of stars along the top."""
    rng, m, l = np.random.default_rng(seed), _new(b), _new(b)
    top = (zr[1] - zr[0]) * .12
    h = (zr[1] - zr[0] - top) / rows
    _line(b, m, [(xr[0], zr[1] - .02), (xr[1], zr[1] - .02)], .05)
    for k in range(int((xr[1] - xr[0]) / (top * 1.05))):
        x = xr[0] + (k + .5) * top * 1.05
        for a in range(5):
            _line(b, m, [(x, zr[1] - top * .55), (x + top * .36 * math.sin(a * 2 * math.pi / 5), zr[1] - top * .55 + top * .36 * math.cos(a * 2 * math.pi / 5))], top * .15, top * .04)
    order, i = rng.permutation(10), 0
    for r in range(rows):
        z = zr[1] - top - h * (r + .5)
        _line(b, m, [(xr[0], z - h / 2 + .02), (xr[1], z - h / 2 + .02)], .045), _line(b, m, [(xr[0], z + h / 2 - .01), (xr[1], z + h / 2 - .01)], .045)
        n = max(1, int((xr[1] - xr[0]) / (h * .90)))
        s = (xr[1] - xr[0]) / n
        for k in range(n):
            q = np.array([xr[0] + (k + .5) * s, z])
            _sign(b, m, l, int(order[i % 10]), lambda x, y: q + h * .84 * np.array([x, y]), h * .062)
            i += 1
            if k:
                _line(b, m, [(xr[0] + k * s, z - h / 2), (xr[0] + k * s, z + h / 2)], .028)
    _dark(b, m, box(xr, zr))
    _done(b, m, l, into)


TURNBACK = dict(T='0,1 1,1|.5,1 .5,0', U='0,1 .1,.1 .5,0 .85,.1 .9,1', R='0,0 0,1 .8,.8 .1,.5 .85,0', N='0,0 0,1 .9,0 .9,1', B='0,0 0,1 .7,.85 .1,.52 .8,.25 0,0', A='0,0 .5,1 1,0|.2,.4 .8,.4', C='.95,.8 .5,1 .05,.5 .5,0 .95,.2', K='0,0 0,1|.8,1 .05,.5 .85,0')


def turn_back(b, at, cap, lines=('TURN', 'BACK'), seed=3, into='inlay'):
    """What somebody painted over the way in, with a wide brush, in a hurry. Letters it has: TURN BACK."""
    rng, m = np.random.default_rng(seed), _new(b)
    for j, w in enumerate(lines):
        x0, y0 = at[0] - len(w) * cap * .47, at[1] - j * cap * 1.32
        for i, ch in enumerate(w):
            for s in TURNBACK[ch].split('|'):
                Q = np.array([[float(v) for v in p.split(',')] for p in s.split(' ')]) * (.66, 1) * cap + rng.uniform(-.03, .03, 2) * cap + (x0 + i * cap * .95, y0 + rng.uniform(-.05, .05) * cap)
                P = spline(Q, 9) if len(Q) > 2 and ch in 'UCB' else np.vstack([T(a, c, 12) for a, c in zip(Q, Q[1:])])
                n = len(P)
                for h in range(9):                            # the brush: nine bunches of hair, some dry before the end of the stroke
                    o, e = (h - 4) * cap * .017, n if rng.random() < .55 else max(4, int(n * rng.uniform(.55, .95)))
                    _line(b, m, P[:e] + (o * .8, o), cap * .030, cap * .014)
    b.put(into, m.astype(np.float32) / 255)


# ================================================================ Cyclades
def bull_front(b, m, u, k=1.0):
    """The bull of the maze, face on, small."""
    _poly(b, m, C(u(0, .34 * k), u(-.22 * k, .30 * k), u(-.27 * k, .06 * k), u(-.13 * k, -.24 * k), u(-.12 * k, -.42 * k), u(.12 * k, -.42 * k), u(.13 * k, -.24 * k), u(.27 * k, .06 * k), u(.22 * k, .30 * k)))
    for s in (1, -1):
        _line(b, m, S(u(s * .16 * k, .28 * k), u(s * .46 * k, .34 * k), u(s * .60 * k, .60 * k), u(s * .50 * k, .84 * k)), abs(u(.17 * k, 0)[0] - u(0, 0)[0]), abs(u(.03 * k, 0)[0] - u(0, 0)[0]))
        _poly(b, m, C(u(s * .24 * k, .14 * k), u(s * .44 * k, .20 * k), u(s * .56 * k, .08 * k), u(s * .38 * k, .04 * k)))
        _poly(b, m, C(u(s * .08 * k, .08 * k), u(s * .14 * k, .14 * k), u(s * .20 * k, .08 * k), u(s * .13 * k, .02 * k)), 0), _dot(b, m, u(s * .055 * k, -.33 * k), abs(u(.030 * k, 0)[0] - u(0, 0)[0]), 0)


def labyrinth(b, c, r, into='raised', rings=6):
    """The maze from above, and who is at home."""
    m, o, u = _new(b), _round(c, r), _in(c, r)
    step = .66 / rings
    gap = [.0, .44, .93, .52, .09, .60, .25]
    for k in range(rings + 1):
        q = 1 - k * step
        half = .050 / q * (1 if k else 1.15)
        _line(b, m, [o(t, q - .02) for t in T(gap[k] + half, gap[k] + 1 - half, 140)], r * .040)
        if 0 < k <= rings:                                    # a wall across, beside each gap: that way is shut
            for d in ((1.9, -1.35) if k % 2 else (-1.9,)):
                a = gap[k] + d * half
                _line(b, m, [o(a, q - .02), o(a, q + step - .02)], r * .040)
    bull_front(b, m, lambda x, y: u(x * .50, y * .50 - .03))
    _dark(b, m, [o(t, .99) for t in T(0, 1, 90)])
    return lay(b, m, into)


def octopus(b, c, r, into='raised'):
    """Off a pot: eight arms and two big eyes, filling whatever it is painted on."""
    m, l, u = _new(b), _new(b), _in(c, r)
    A = [((.10, -.10), (.40, -.02), (.66, .20), (.62, .50), (.40, .54), (.34, .38), (.44, .33)), ((.12, -.18), (.50, -.14), (.86, .04), (.96, .38), (.80, .52), (.72, .38), (.80, .32)),
         ((.12, -.26), (.46, -.36), (.82, -.28), (.98, -.02), (.90, .10), (.80, .02)), ((.08, -.32), (.26, -.62), (.60, -.66), (.86, -.50), (.78, -.38), (.66, -.46)), ((.04, -.34), (.06, -.70), (.30, -.92), (.56, -.86), (.52, -.72), (.40, -.76))]
    for P in A[:4] + A[4:]:
        for s in (1, -1):
            Q = S(*[u(s * x, y) for x, y in P])
            w = T(r * .115, r * .030, len(Q))
            _line(b, m, Q, w)
            N = np.gradient(Q, axis=0)
            N = np.c_[-N[:, 1], N[:, 0]] / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None] * s
            for k in range(4, len(Q) - 3, 4):
                _dot(b, l, Q[k] - N[k] * w[k] * .22, max(.008, w[k] * .15))
    _poly(b, m, C(u(0, .92), u(-.26, .74), u(-.30, .42), u(-.17, .16), u(-.19, -.10), u(-.10, -.30), u(.10, -.30), u(.19, -.10), u(.17, .16), u(.30, .42), u(.26, .74)))
    for s in (1, -1):
        _dot(b, m, u(s * .125, .02), r * .105, 0), _dot(b, m, u(s * .125, .02), r * .080), _dot(b, l, u(s * .125, .02), r * .035)
    for y in (.72, .58, .44):
        _line(b, l, S(u(-.15, y), u(0, y - .06), u(.15, y)), r * .022)
    _done(b, m, l, into)


def shield(b, c, r, into='raised'):
    """Round and bronze: waves running round its rim, one letter on it."""
    m, o, u = _new(b), _round(c, r), _in(c, r)
    _dot(b, m, c, r), _dot(b, m, c, r * .95, 0)
    n = 18
    for k in range(n):                                        # each wave climbs and curls over the next
        P = [o((k + t) / n, q) for t, q in ((-.05, .77), (.35, .78), (.62, .84), (.78, .905), (1.02, .905), (1.12, .855), (.98, .825), (.92, .855))]
        _line(b, m, S(*P), np.r_[T(r * .055, r * .042, 40), T(r * .042, r * .018, 31)])
    _line(b, m, [o(t, .765) for t in T(0, 1, 120)], r * .028)
    _dot(b, m, c, r * .70), _dot(b, m, c, r * .665, 0)
    _poly(b, m, [u(-.09, .50), u(.09, .50), u(.46, -.44), u(.28, -.44), u(0, .29), u(-.28, -.44), u(-.46, -.44)])
    _dark(b, m, [o(t, 1) for t in T(0, 1, 90)])
    return lay(b, m, into)


# ================================================================ Atlantis
def _mark(b, m, q, s, w, rng):
    """One letter of theirs: two or three straight strokes in a leaning cell, sometimes points."""
    u = lambda x, y: q + s * np.array([x * .74 + .12 * y, y])
    K = [((-.4, -.4), (.4, .4)), ((-.4, .4), (-.4, 0), (.4, 0)), ((.4, .4), (-.1, .4), (-.4, .05)), ((-.4, -.4), (.1, -.4), (.4, -.05)), ((.4, -.4), (.4, .1), (0, .1)), ((-.4, 0), (0, .4), (.4, 0)), ((-.4, .0), (0, -.4), (.4, .0)), ((-.4, -.4), (-.4, .4)), ((-.4, -.05), (.4, -.05))]
    for k in rng.choice(len(K), 2, replace=False):
        P = [u(*p) for p in K[k]]
        for a, c in zip(P, P[1:]):
            _line(b, m, [a, c], w)
    if rng.random() < .45:
        for x in ((-.3, .0, .3) if rng.random() < .4 else (.32,)):
            _dot(b, m, u(x, -.30 if rng.random() < .5 else .34), w * .72)


def tide_script(b, xr, zr, size=.42, into='inlay', seed=7):
    """Columns of leaning letters, as they burn beside the gates."""
    rng, m = np.random.default_rng(seed), _new(b)
    nx, nz = max(1, int((xr[1] - xr[0]) / (size * .92))), max(1, int((zr[1] - zr[0]) / (size * 1.12)))
    for i in range(nx):
        for j in range(nz):
            _mark(b, m, np.array([xr[0] + (i + .5) * (xr[1] - xr[0]) / nx, zr[0] + (j + .5) * (zr[1] - zr[0]) / nz]), size, size * .13, rng)
    return lay(b, m, into)


def tide_gate(b, xr, zr, into='inlay'):
    """The doorway: slabs that lean together over the top, lit letters up both sides and across."""
    x0, x1, z0, z1 = *xr, *zr
    w, h = x1 - x0, z1 - z0
    for P in ([(x0 + w * .27, z0), (x0 + w * .27, z1 - h * .26), (x0 + w * .16, z1 - h * .12), (x0 + w * .16, z1)], [(x1 - w * .27, z0), (x1 - w * .27, z1 - h * .26), (x1 - w * .16, z1 - h * .12), (x1 - w * .16, z1)], [(x0 + w * .27, z1 - h * .26), (x1 - w * .27, z1 - h * .26)], [(x0 + w / 2, z0), (x0 + w / 2, z1 - h * .26)]):
        b.lines(P, w * .014)
    tide_script(b, (x0 + w * .03, x0 + w * .24), (z0 + h * .02, z1 - h * .20), w * .095, into, 7), tide_script(b, (x1 - w * .24, x1 - w * .03), (z0 + h * .02, z1 - h * .20), w * .095, into, 8), tide_script(b, (x0 + w * .25, x1 - w * .25), (z1 - h * .20, z1 - h * .03), w * .10, into, 9)


def deep_bull(b, c, r, into='raised'):
    """Their beast, made of flat faces: a long skull like a shield, horns turned up."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        _poly(b, m, [u(s * .22, .44), u(s * .60, .46), u(s * .80, .92), u(s * .92, .52), u(s * .78, .22), u(s * .28, .20)])
        _line(b, l, [u(s * .28, .33), u(s * .68, .34), u(s * .80, .74)], r * .022)
        _poly(b, m, [u(0, .62), u(s * .22, .66), u(s * .30, .20), u(s * .36, .04), u(s * .17, -.42), u(s * .12, -.92), u(0, -.92)])
        _line(b, l, [u(s * .22, .56), u(s * .02, .22), u(s * .02, -.86)], r * .026), _line(b, l, [u(s * .30, .10), u(s * .08, .0), u(s * .10, -.86)], r * .020), _line(b, l, [u(s * .13, .60), u(s * .015, .40)], r * .016)
        _poly(b, m, [u(s * .13, .04), u(s * .29, .12), u(s * .20, -.06)], 0)
    _done(b, m, l, into)


# ================================================================ Tibet
def _woven(b, m, P, w, hole=1.9):
    """A closed line that goes over and under itself by turns."""
    P = np.asarray(P, float)
    n = len(P)
    X = []
    Q = np.vstack([P, P[:1]])
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            a, d, c, e = Q[i], Q[i + 1] - Q[i], Q[j], Q[j + 1] - Q[j]
            q = d[0] * e[1] - d[1] * e[0]
            if abs(q) < 1e-12:
                continue
            t, s = ((c[0] - a[0]) * e[1] - (c[1] - a[1]) * e[0]) / q, ((c[0] - a[0]) * d[1] - (c[1] - a[1]) * d[0]) / q
            if 0 <= t < 1 and 0 <= s < 1:
                X += [(i + t, j + s), (j + s, i + t)]
    _line(b, m, Q, w)
    at = lambda t: Q[int(t) % n] + (Q[int(t) % n + 1] - Q[int(t) % n]) * (t % 1)
    for k, (t, _) in enumerate(sorted(X)):
        if k % 2 == 0:
            i = int(t) % n
            u = (Q[i + 1] - Q[i]) / np.linalg.norm(Q[i + 1] - Q[i])
            p = at(t)
            _line(b, m, [p - u * w * .72, p + u * w * .72], w * hole, on=0), _line(b, m, [p - u * w * 1.3, p + u * w * 1.3], w)


def endless(b, c, r, into='raised'):
    """The knot with no end, by itself: three lines each way, corner up, every end turned round into the next."""
    m, u, q = _new(b), _in(c, r), .124
    F = lambda P: [u((x - y) * q, (x + y) * q) for x, y in P]
    turn = lambda x, y, a, d, n: [(x + math.cos(math.radians(a + d * k / n)), y + math.sin(math.radians(a + d * k / n))) for k in range(n + 1)]
    P = turn(3, -1, -90, 180, 14) + turn(-3, 1, -90, -180, 14) + turn(3, 3, -90, 270, 20) + turn(1, -3, 0, -180, 14) + turn(-1, 3, 0, 180, 14) + turn(-3, -3, 0, -270, 20)
    _woven(b, m, F(P), r * .098, 1.55)
    b.put(into, m.astype(np.float32) / 255)


def flag_print(b, xr, zr, into='inlay', seed=1):
    """One flag as it comes off the wood block: a border, the horse of the wind with a jewel burning on its back, and rows of a hand nobody reads."""
    rng, m = np.random.default_rng(seed), _new(b)
    c, w, h = np.array([(xr[0] + xr[1]) / 2, (zr[0] + zr[1]) / 2]), xr[1] - xr[0], zr[1] - zr[0]
    b.border(box(xr, zr), back=.03 * w, w=.022 * w, into=into), b.border(box(xr, zr), back=.07 * w, w=.010 * w, into=into)
    u = lambda x, y: c + np.array([x * w, y * w - .02 * h])
    _poly(b, m, C(u(-.20, .06), u(-.06, .07), u(.10, .07), u(.17, .16), u(.21, .245), u(.27, .235), u(.315, .165), u(.285, .145), u(.235, .165), u(.215, .10), u(.17, -.02), u(.05, -.05), u(-.13, -.035), u(-.21, -.03)))
    for P in (((.14, .0), (.24, -.05), (.20, -.14), (.27, -.16)), ((.10, -.03), (.12, -.12), (.21, -.19), (.26, -.23)), ((-.17, .0), (-.24, -.10), (-.19, -.17), (-.25, -.24)), ((-.14, -.02), (-.13, -.12), (-.06, -.17), (-.09, -.25))):
        _line(b, m, S(*[u(*p) for p in P]), w * .050, w * .018)
    for k in range(4):
        _line(b, m, S(u(.20 - .028 * k, .235 - .042 * k), u(.12 - .03 * k, .245 - .04 * k), u(.10 - .03 * k, .19 - .035 * k)), w * .022, w * .006)
    _line(b, m, S(u(-.20, .03), u(-.31, .07), u(-.30, -.05), u(-.36, -.08)), w * .045, w * .008), _line(b, m, S(u(-.20, .02), u(-.28, .0), u(-.27, -.09)), w * .03, w * .008)
    _dot(b, m, u(.255, .195), w * .008, 0)
    _line(b, m, [u(-.09, .085), u(.05, .085)], w * .022)
    for x, y, q in ((-.055, .125, .026), (.015, .125, .026), (-.02, .165, .026)):
        _dot(b, m, u(x, y), w * q)
    _poly(b, m, C(u(-.09, .14), u(-.075, .23), u(-.05, .20), u(-.02, .30), u(.01, .205), u(.035, .23), u(.05, .14), u(-.02, .20)))
    for y in list(T(.33, .43, 3)) + list(T(-.40, -.28, 4)):
        x = -.40
        while x < .38 and not (abs(x) < .20 and .24 < y < .36):
            q = rng.uniform(.018, .034)
            _line(b, m, [u(x, y * h / w), u(x + q, y * h / w)], w * .010)
            for _ in range(rng.integers(1, 3)):
                p = x + rng.uniform(0, q)
                _line(b, m, S(u(p, y * h / w), u(p + rng.uniform(-.008, .008), y * h / w - .012), u(p - .006, y * h / w - rng.uniform(.018, .030))), w * .008, w * .004)
            x += q + .012
    b.put(into, m.astype(np.float32) / 255)


# ================================================================ Shenzhou
def dragon(b, c, r, into='raised'):
    """The dragon off the carpets, wound round a burning pearl."""
    m, l, u, o = _new(b), _new(b), _in(c, r), _round(c, r)
    Q = S(*[u(*p) for p in ((-.10, -.93), (.42, -.84), (.80, -.42), (.86, .12), (.60, .62), (.08, .86), (-.48, .74), (-.82, .32), (-.80, -.20), (-.46, -.56), (.02, -.54), (.34, -.24), (.36, .10), (.20, .27))])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    t = T(0, 1, 170)
    P = np.c_[tuple(np.interp(t * L[-1], L, Q[:, k]) for k in (0, 1))]
    W = r * np.interp(t, [0, .25, .8, 1], [.030, .130, .175, .150])
    N = np.gradient(P, axis=0)
    N = np.c_[-N[:, 1], N[:, 0]] / np.linalg.norm(N, axis=1)[:, None]
    for k in range(6, 158, 4):                                # its back
        d = N[k] * W[k] * .5
        s = -1
        v = (P[k + 1] - P[k - 1]) / np.linalg.norm(P[k + 1] - P[k - 1])
        _poly(b, m, [P[k] + s * d * .8 - v * W[k] * .22, P[k] + s * d * 1.85 - v * W[k] * .28, P[k] + s * d * .8 + v * W[k] * .22])
    for q, a in ((.22, 1), (.36, -1), (.52, 1), (.72, 1)):   # legs: claws spread
        k = int(q * 169)
        s = -a
        v = (P[k + 1] - P[k - 1]) / np.linalg.norm(P[k + 1] - P[k - 1])
        e = P[k] + s * N[k] * W[k] * 1.25 + v * W[k] * .9
        _line(b, m, S(P[k], P[k] + s * N[k] * W[k] * .9 - v * W[k] * .3, e), W[k] * .55, W[k] * .34)
        for h in (-.7, -.2, .3, .8):
            z = v * math.cos(h) + s * N[k] * math.sin(h) * 1.0
            _line(b, m, S(e, e + z * W[k] * .50 + s * N[k] * W[k] * .14, e + z * W[k] * .82), W[k] * .20, W[k] * .04)
    _line(b, m, P, W)
    for k in range(3, 160, 2):
        _line(b, l, S(P[k] - N[k] * W[k] * .42, P[k + 1] + (P[k + 1] - P[k]) * 1.1, P[k] + N[k] * W[k] * .42), r * .009)
    for k in range(5):                                        # the tail is fire
        a = .62 + .012 * (k - 2) + .006
        _line(b, m, S(P[0], u(-.24, -.92 + .035 * (k - 2)), u(-.40 + .03 * abs(k - 2), -.90 + .070 * (k - 2))), r * .045, r * .008)
    e, v, g = P[-1], np.array([-.985, -.17]), np.array([-.17, .985])
    f = lambda x, y: e + r * .270 * (v * x + g * y)
    for y, L in ((.65, 1.5), (.35, 1.75), (.05, 1.6), (-.3, 1.3)):      # mane
        _line(b, m, S(f(.0, y), f(-.8, y * 1.5 + .2), f(-L, y * 1.9 + .75)), r * .050, r * .008)
    _poly(b, m, C(f(-.5, .55), f(.10, .80), f(.55, .60), f(1.10, .62), f(1.62, .72), f(1.80, .40), f(1.55, .16), f(1.0, .10), f(.62, -.02), f(.90, -.22), f(1.36, -.28), f(1.40, -.52), f(.80, -.66), f(.10, -.62), f(-.45, -.40)))
    _dot(b, m, f(.55, .36), r * .036, 0), _dot(b, m, f(.55, .36), r * .021), _line(b, l, S(f(.20, .52), f(.58, .62), f(.95, .42)), r * .022)
    for x, y, h in ((1.48, .16, -.32), (1.18, .11, -.22), (.95, .06, -.18)):
        _poly(b, m, [f(x - .09, y + .06), f(x + .09, y + .06), f(x, y + h)])
    _poly(b, m, [f(1.12, -.28), f(1.30, -.28), f(1.24, .0)]), _line(b, m, S(f(1.68, .55), f(2.10, .80), f(2.05, 1.30), f(2.45, 1.45)), r * .022, r * .006), _line(b, m, S(f(1.55, .25), f(2.0, .25), f(2.2, -.10), f(2.55, -.05)), r * .018, r * .006)
    for y in (0, .18):
        _line(b, m, S(f(.15 - y, .70), f(-.25 - y, 1.25), f(-.85 - y, 1.45 + y)), r * .042, r * .010)
    q = np.asarray(c, float) + (-.50 * r, .18 * r)
    _dot(b, m, q, r * .125, 0), _dot(b, m, q, r * .10), _line(b, l, S(q + (-.05 * r, 0), q + (0, .03 * r), q + (.02 * r, -.03 * r)), r * .014)
    for k in range(3):
        a = .05 + k / 3
        z = lambda t, d: q + r * d * np.array([math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)])
        _line(b, m, S(z(a, .10), z(a + .08, .19), z(a + .05, .27)), r * .045, r * .008)
    _done(b, m, l, into)


def lattice(b, c, r, into='raised'):
    """A shut window: bars let into each other, a coin with a square hole in the middle."""
    m = _new(b)
    u = _in(c, r)
    w = r * .062
    L = lambda *P: [_line(b, m, [u(*a), u(*q)], w) for a, q in zip(P, P[1:])]
    for k in range(4):
        s, d = math.sin(k * math.pi / 2), math.cos(k * math.pi / 2)
        f = lambda x, y: (x * d - y * s, x * s + y * d)
        L(f(-.96, .96), f(.96, .96)), L(f(-.96, .80), f(-.40, .80), f(-.40, .58), f(-.62, .58), f(-.62, .40)), L(f(.96, .80), f(.40, .80), f(.40, .58), f(.62, .58), f(.62, .40)), L(f(-.24, .96), f(-.24, .66), f(.24, .66), f(.24, .96)), L(f(0, .66), f(0, .42)), L(f(-.80, .80), f(-.80, .24)), L(f(.80, .96), f(.80, .80))
    _dot(b, m, c, r * .43), _dot(b, m, c, r * .365, 0), _dot(b, m, c, r * .325), _poly(b, m, [u(x, y) for x, y in ((-.12, -.12), (.12, -.12), (.12, .12), (-.12, .12))], 0)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        _poly(b, m, [u(.26 * math.cos(a + d) * q, .26 * math.sin(a + d) * q) for d, q in ((-.30, .85), (0, 1.12), (.30, .85), (0, .72))], 0)
    _dark(b, m, box((c[0] - r, c[0] + r), (c[1] - r, c[1] + r)))
    return lay(b, m, into)


def firework(b, at, r, seed=2, into='inlay'):
    """Going off over the harbour: a flower of sparks that fall as they fade."""
    rng, m, at = np.random.default_rng(seed), _new(b), np.asarray(at, float)
    for ring, (n, R) in enumerate(((22, 1.0), (15, .66), (9, .34))):
        for k in range(n):
            a, q = 2 * math.pi * (k + rng.uniform(-.2, .2)) / n, r * R * rng.uniform(.86, 1.05)
            P = [at + (q * t * math.cos(a), q * t * math.sin(a) - .16 * r * t * t) for t in T(.18, 1, 14)]
            _line(b, m, P[: 11], r * .012, r * .026), _dot(b, m, P[-1], r * .030)
            if ring == 0:
                for d in (-.10, .10):
                    _dot(b, m, P[-1] + r * .085 * np.array([math.cos(a + d * 9), math.sin(a + d * 9)]), r * .013)
    b.put(into, m.astype(np.float32) / 255)


# ================================================================ Borneo
def elephant(b, c, r, into='raised'):
    """The one in the temple doors: ears like leaves, tusks, a trunk rolled up at the end."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        _poly(b, m, C(u(s * .30, .62), u(s * .62, .74), u(s * .93, .56), u(s * .95, .26), u(s * .76, .02), u(s * .60, -.06), u(s * .42, .10), u(s * .30, .28)))
        for k in range(4):
            _line(b, l, S(u(s * .44, .48 - .08 * k), u(s * (.62 + .02 * k), .50 - .13 * k), u(s * (.84 - .04 * k), .44 - .13 * k)), r * .015)
        _line(b, m, S(u(s * .27, -.06), u(s * .46, -.30), u(s * .50, -.62), u(s * .38, -.86)), r * .105, r * .022)
    _poly(b, m, C(u(0, .86), u(-.24, .80), u(-.38, .54), u(-.36, .22), u(-.30, -.02), u(-.18, -.18), u(.18, -.18), u(.30, -.02), u(.36, .22), u(.38, .54), u(.24, .80)), 0)
    _poly(b, m, C(u(0, .83), u(-.22, .77), u(-.35, .54), u(-.33, .22), u(-.27, .0), u(-.15, -.16), u(.15, -.16), u(.27, .0), u(.33, .22), u(.35, .54), u(.22, .77)))
    Q = S(u(0, .16), u(.02, -.14), u(-.05, -.44), u(-.13, -.68), u(-.03, -.90), u(.17, -.90), u(.26, -.72), u(.15, -.58), u(.04, -.67), u(.11, -.76))
    W = np.interp(T(0, 1, len(Q)), [0, .3, .7, 1], [.26, .19, .125, .055]) * r
    _line(b, m, Q, W * 1.22, on=0), _line(b, m, Q[:16], W[:16] * 1.05), _line(b, m, Q, W)
    N = np.gradient(Q, axis=0)
    N = np.c_[-N[:, 1], N[:, 0]] / np.linalg.norm(N, axis=1)[:, None]
    for k in range(12, len(Q) - 6, 3):
        _line(b, l, S(Q[k] - N[k] * W[k] * .45, Q[k] + (Q[k + 1] - Q[k]) * .9, Q[k] + N[k] * W[k] * .45), r * .013)
    for s in (1, -1):
        _poly(b, m, C(u(s * .14, .27), u(s * .21, .325), u(s * .28, .26), u(s * .20, .22)), 0), _dot(b, m, u(s * .205, .27), r * .022)
        _line(b, l, S(u(s * .10, .40), u(s * .20, .44), u(s * .30, .36)), r * .016), _line(b, l, S(u(s * .05, .70), u(s * .12, .56), u(s * .06, .44)), r * .013)
    b.rose(u(0, .60), r * .10, 8, 'cut')
    _done(b, m, l, into)


def longhouse(b, xr, zr, into='raised'):
    """The curling hook-work of the river people: two dogs that are vines, nose to nose, hooks growing off every bend."""
    m, l = _new(b), _new(b)
    c, w = np.array([(xr[0] + xr[1]) / 2, (zr[0] + zr[1]) / 2]), min((xr[1] - xr[0]) / 2, (zr[1] - zr[0]) * .62)
    for s in (1, -1):
        u = lambda x, y: c + w * np.array([s * x, y])
        A = [((.10, -.60), (.44, -.66), (.80, -.48), (.88, -.10), (.60, .10), (.34, -.04), (.40, -.26), (.56, -.22)), ((.62, .08), (.88, .24), (.86, .56), (.56, .66), (.30, .52), (.34, .32), (.50, .34))]
        for P in A:
            Q = S(*[u(*p) for p in P])
            _line(b, m, Q, np.interp(T(0, 1, len(Q)), [0, .5, 1], [.07, .115, .045]) * w)
        for P in (((.80, -.48), (.98, -.56), (1.0, -.40)), ((.88, .0), (1.02, .06), (.98, .20)), ((.60, .64), (.66, .80), (.52, .80)), ((.24, -.62), (.22, -.78), (.36, -.80)), ((.88, .44), (1.02, .52), (.96, .66)), ((.46, .08), (.36, .16), (.26, .10)), ((.56, -.64), (.62, -.80), (.74, -.74))):
            _line(b, m, S(*[u(*p) for p in P]), w * .075, w * .018)
        _poly(b, m, C(u(.42, .68), u(.34, .50), u(.20, .44), u(.05, .40), u(.05, .30), u(.18, .28), u(.14, .20), u(.06, .14), u(.12, .08), u(.30, .16), u(.42, .36))), _dot(b, m, u(.27, .40), w * .045, 0), _dot(b, m, u(.27, .40), w * .022)
        for x, y, h in ((.08, .30, -.09), (.14, .29, -.07)):
            _poly(b, m, [u(x - .02, y), u(x + .02, y), u(x, y + h)])
    _poly(b, m, [c + w * np.array(p) for p in ((0, -.45), (-.06, -.60), (0, -.80), (.06, -.60))]), _poly(b, m, [c + w * np.array(p) for p in ((0, .80), (-.07, .66), (0, .50), (.07, .66))])
    _dark(b, m, box(xr, zr))
    _done(b, m, None, into)


def pamor(b, xr, zr, waves=4.5, into='cut'):
    """The watered steel of a keris: lines that follow its bends."""
    m, mid, w = _new(b), (zr[0] + zr[1]) / 2, zr[1] - zr[0]
    x = T(xr[0], xr[1], 260)
    t = (x - xr[0]) / (xr[1] - xr[0])
    bend = np.sin(2 * math.pi * waves * t) * w * .10 * (1 - .4 * t)
    half = w * .30 * (1 - t) ** .55 + .02
    for k in range(-6, 7):
        q = k / 6.5
        _line(b, m, np.c_[x, mid + bend + half * q + np.sin(t * 75 + k * 2.1) * .018 * w * (1 - t)], w * .012 * (1 if k % 2 else 1.7))
    _line(b, m, np.r_[np.c_[x, mid + bend + half], np.c_[x, mid + bend - half][::-1]], w * .020)
    return lay(b, m, into)


# ================================================================ his own things
def route(b, xr, zr, seed=5):
    """A page of the atlas: coast, hills, a river, soundings (cut); the way flown, stop to stop, and the cross at the end of it (inlay, red)."""
    rng, m, red = np.random.default_rng(seed), _new(b), _new(b)
    w, h = xr[1] - xr[0], zr[1] - zr[0]
    u = lambda x, y: (xr[0] + x * w, zr[0] + y * h)
    x = T(0, 1, 26)
    y = .30 + .16 * np.sin(x * 7 + 1) + np.cumsum(rng.uniform(-.028, .028, 26))
    P = spline([u(a, q) for a, q in zip(x, y)], 6)
    _line(b, m, P, w * .010)
    for k in (1, 2, 3):
        Q = P - (0, k * .032 * h)
        for i in range(0, len(Q) - 5, 7 + k):
            _line(b, m, Q[i:i + 5], w * .0035)
    for a, q in ((.18, .68), (.27, .72), (.36, .66), (.80, .80), (.72, .76), (.88, .72), (.45, .80)):   # hills
        _line(b, m, [u(a - .038, q - .03), u(a, q + .05), u(a + .038, q - .03)], w * .007)
        for k in range(3):
            _line(b, m, [u(a + .006 + .009 * k, q + .034 - .02 * k), u(a + .012 + .010 * k, q - .022)], w * .004)
    _line(b, m, S(u(.55, .95), u(.52, .78), u(.60, .62), u(.55, .50), u(.60, np.interp(.60, x, y))), w * .004, w * .012)
    for k in range(1, 5):
        b.lines([u(k / 5, 0), u(k / 5, 1)], w * .0025), b.lines([u(0, k / 5), u(1, k / 5)], w * .0025)
    q = u(.86, .20)
    for k in range(16):                                       # its rose
        a, L = k * math.pi / 8, w * (.105 if k % 4 == 0 else .072 if k % 2 == 0 else .040)
        d, n = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        _poly(b, m, [q + d * L, q + n * w * .011, q]), _line(b, m, [q, q + d * L, q - n * w * .011], w * .003)
    b.lines([q + w * .060 * np.array([math.sin(a), math.cos(a)]) for a in T(0, 2 * math.pi, 40)], w * .004)
    F = S(u(.08, .16), u(.22, .42), u(.38, .50), u(.52, .66), u(.70, .60), u(.86, .56))
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F, axis=0), axis=1))]
    p = lambda t: np.array([np.interp(t, L, F[:, k]) for k in (0, 1)])
    for t in np.arange(w * .03, L[-1] - w * .05, w * .034):
        _line(b, red, [p(t), p(t + w * .020)], w * .012)
    for k in (0, 20, 30):
        _dot(b, red, F[k], w * .015), _dot(b, m, F[k], w * .023, line=w * .005)
    e = F[-1]
    for s in (1, -1):
        _line(b, red, [e + w * np.array([-.034, -.034 * s]), e + w * np.array([.034, .034 * s])], w * .017)
    b.put('cut', m.astype(np.float32) / 255), b.put('inlay', red.astype(np.float32) / 255)
    b.border(box(xr, zr), back=.02 * w, w=.008 * w), b.border(box(xr, zr), back=.036 * w, w=.004 * w)


def crate(b, at, wide, lines=('KEEP DRY', 'HANDLE WITH CARE', 'LOT 1936'), into='inlay'):
    """Stencilled on the box it came home in: arrows, a wine glass, the words, with the bridges a cut stencil needs."""
    m, keep = _new(b), getattr(b, into).copy()
    setattr(b, into, np.zeros_like(keep))
    cap, y = wide * .105, at[1]
    for t in lines:
        q = cap if len(t) < 11 else cap * .58
        b.words(t, (at[0], y), cap=q, into=into, kind='plain', track=q * .20)
        y -= cap * 1.75
    a = getattr(b, into)
    X = (np.arange(b.w) / b.k + b.x0)[None]
    a = a * np.clip((np.abs((X - at[0] + wide * .012) % (cap * .82) - cap * .41) - cap * .045) * b.k, 0, 1)
    for s in (-1, 1):                                         # up
        x, z = at[0] + s * wide * .40, at[1] + wide * .30
        _poly(b, m, [(x, z + wide * .12), (x - wide * .085, z), (x - wide * .03, z), (x - wide * .03, z - wide * .13), (x + wide * .03, z - wide * .13), (x + wide * .03, z), (x + wide * .085, z)]), _poly(b, m, box((x - wide * .10, x + wide * .10), (z - wide * .19, z - wide * .16)))
    x, z = at[0], at[1] + wide * .30                          # the glass
    _poly(b, m, S((x - wide * .085, z + wide * .12), (x - wide * .075, z + wide * .02), (x - wide * .012, z - wide * .03)).tolist() + S((x + wide * .012, z - wide * .03), (x + wide * .075, z + wide * .02), (x + wide * .085, z + wide * .12)).tolist()), _line(b, m, [(x, z - wide * .05), (x, z - wide * .13)], wide * .022), _poly(b, m, box((x - wide * .06, x + wide * .06), (z - wide * .165, z - wide * .14)))
    _line(b, m, [(x + wide * .03, z + wide * .13), (x + wide * .01, z + wide * .07), (x + wide * .04, z + wide * .04), (x + wide * .01, z + wide * .0)], wide * .012, on=0)
    n = cv2.resize(np.random.default_rng(6).random((b.h // 12, b.w // 12)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    setattr(b, into, np.maximum(keep, np.maximum(a, m.astype(np.float32) / 255) * np.clip((n - .10) * 5, .15, 1)))


_f, _in_ = dict(proud='own'), lambda gold, **k: dict(dict(paint=True, gold=gold), **k)
W = (-1.75, 1.75)
# name: (how it is drawn, what on, blood, how it is cut)
SHEET = dict(sun_door=(lambda b: sun_door(b, (0, 0), 1.78), 'ruin_teal', 0, _f), two_serpents=(lambda b: (two_serpents(b, W, -.72, 1.75), step_band(b, W, 1.12, .55), step_band(b, W, -1.38, .55)), 'ruin_teal', 0, _f),
             scarab=(lambda b: scarab(b, (0, .05), 1.75), 'lapis', 0, dict(proud=(.78, .62, .38), polish=.4)), tomb_wall=(lambda b: tomb_wall(b, W, W, 2), 'sandstone', 0, _f), turn_back=(lambda b: turn_back(b, (0, .14), .84), 'sandstone', 0, _in_((.30, .012, .006))),
             labyrinth=(lambda b: labyrinth(b, (0, 0), 1.78), 'marble', 0, _f), octopus=(lambda b: octopus(b, (0, -.02), 1.72, 'inlay'), 'cyclades_red', 0, _in_((.012, .010, .010))), shield=(lambda b: shield(b, (0, 0), 1.75), 'green_bronze', 0, _f),
             tide_gate=(lambda b: tide_gate(b, W, W), 'drowned_bronze', 0, dict(wake=(.06, .40, 1.0), gold=(.25, .62, 1.0), power=6.0)), deep_bull=(lambda b: deep_bull(b, (0, 0), 1.75), 'drowned_bronze', 0, _f),
             endless=(lambda b: endless(b, (0, 0), 1.75), 'monastery_red', 0, dict(proud=(.74, .69, .56), polish=.6)), flag_print=(lambda b: flag_print(b, (-1.55, 1.55), (-1.8, 1.8)), 'flag_blue', 0, _in_((.012, .012, .014))),
             dragon=(lambda b: dragon(b, (0, 0), 1.72), 'red_paint', 0, dict(proud=(.050, .30, .16), polish=.7)), lattice=(lambda b: lattice(b, (0, 0), 1.78), 'terracotta', 0, _f), firework=(lambda b: (firework(b, (-.35, .35), 1.15), firework(b, (.95, -.85), .65, 5)), 'black_iron', 0, dict(gold=(1.0, .30, .10))),
             elephant=(lambda b: elephant(b, (0, 0), 1.8), 'monsoon_stone', 0, _f), longhouse=(lambda b: longhouse(b, W, (-1.6, 1.6)), 'walnut', 0, _f), pamor=(lambda b: pamor(b, W, (-1.2, 1.2)), 'steel', 0, {}),
             route=(lambda b: route(b, W, (-1.35, 1.35)), 'saddle', 0, _in_((.62, .030, .014))), crate=(lambda b: crate(b, (0, .0), 2.85), 'beech', 0, _in_((.016, .015, .014))))
