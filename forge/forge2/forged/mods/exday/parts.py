"""Extermination Day: its own fittings: what was on the street and in the shops when it stopped. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, turned
from ..knack import C3, ball, balls, bush, coil, flame, fret, rough, slab
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


_tip = lambda fn, a, k=1.0: lambda: at(fn(), (0, 0, 0), (a, 0, 0), scale=k)


def street_plug(vox=.030):
    """UHDRA0: dry. We asked it (plug_caps, plug_chain)."""
    v = Mud((-1.5, 1.5), (-1.4, 1.2), (-2.0, 1.9), vox)
    v.add(v.lathe([(-1.85, 1.02), (-1.62, 1.02), (-1.56, .74), (.55, .72), (.62, .92), (.80, .92), (.88, .74), (1.12, .62), (1.34, .36), (1.44, .20)]), .02).add(v.hull([(.17 * math.cos(TAU * k / 5), .17 * math.sin(TAU * k / 5), z) for k in range(5) for z in (1.4, 1.66)]), .02)
    v.add(v.lathe([(-1.22, .36), (1.22, .36)], (0, .05), axis='x'), .06).add(v.lathe([(-1.10, .50), (-.5, .50)], (0, -.32), axis='y'), .06)
    for k in range(8):
        a = TAU * (k + .5) / 8
        v.add(v.egg((.88 * math.cos(a), .88 * math.sin(a), -1.60), (.10, .10, .10))).add(v.egg((.83 * math.cos(a), .83 * math.sin(a), .80), (.07, .07, .08)))
    for k in range(10):
        a = TAU * k / 10
        v.cut(v.worm([(.78 * math.cos(a), .78 * math.sin(a), -1.4), (.76 * math.cos(a), .76 * math.sin(a), -.95)], .045), .05)
    return rough(v, 4, .014).mesh()


def plug_caps():
    v = Mud((-1.6, 1.6), (-1.5, .6), (-.9, .7), .024)
    N = lambda c, r, o, ax: [tuple(np.array((o, r * math.cos(TAU * k / 5), r * math.sin(TAU * k / 5))) + np.array(c)) if ax == 'x' else (c[0] + r * math.cos(TAU * k / 5), o, c[2] + r * math.sin(TAU * k / 5)) for k in range(5)]
    for s in (1, -1):
        v.add(v.lathe(sorted([(s * 1.12, .46), (s * 1.30, .46), (s * 1.38, .34)]), (0, .05), axis='x')).add(v.hull(N((0, 0, .05), .15, s * 1.3, 'x') + N((0, 0, .05), .15, s * 1.54, 'x')), .01)
    v.add(v.lathe([(-1.20, .46), (-1.12, .60), (-.96, .60)], (0, -.32), axis='y')).add(v.hull(N((0, 0, -.32), .17, -1.15, 'y') + N((0, 0, -.32), .17, -1.40, 'y')), .01)
    return v.mesh()


def plug_chain():
    return chain([tuple(p) for p in C3((1.18, -.38, .20), (.95, -.80, -.55), (.62, -.92, -.62), (.48, -.98, -.36))], .17, .028)


def wet_board(vox=.026):
    """SIGNX0 (board_words, board_man)."""
    v = Mud((-1.4, 1.4), (-1.2, 1.2), (-2.0, 2.0), vox)
    for s in (1, -1):
        v.add(v.hull([(x, s * y + e, z) for x, y, z in ((-1.02, .12, 1.75), (1.02, .12, 1.75), (1.20, .88, -1.80), (-1.20, .88, -1.80)) for e in (-.06, .06)]), .0)
    v.cut(v.box((-.48, .48), (-9, 9), (1.34, 1.54), .08), .02)
    for s in (1, -1):
        v.cut(v.hull([(x, y, z) for y in (-9, 9) for x, z in ((-.72, -1.95), (.72, -1.95), (.58, -1.50), (-.58, -1.50))]), .02)
    return rough(v, 5, .008).mesh()


_F = lambda z: -.88 + (.76 / 3.55) * (z + 1.80) - .075                    # the front of the board at height z


def _on_board(P, w):
    return tube([(x, _F(z), z) for x, z in P], w, 8)


def board_words():
    G = dict(W=[[(0, 1), (.2, 0), (.5, .7), (.8, 0), (1, 1)]], E=[[(.9, 1), (0, 1), (0, 0), (.9, 0)], [(0, .5), (.7, .5)]], T=[[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], I=[[(.5, 0), (.5, 1)]], S=[[(.9, .9), (.5, 1), (.1, .8), (.2, .55), (.8, .42), (.9, .18), (.5, 0), (.08, .12)]], H=[[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]])
    out = []
    for t, z, w, h in (('WET', .72, .42, .44), ('ISH', -1.32, .34, .34)):
        n = len(t)
        for k, c in enumerate(t):
            x0 = (k - n / 2) * (w + .16) + .08
            out += [_on_board([(x0 + w * a, z + h * b) for a, b in S], .050) for S in G[c]]
    return join(out)


def board_man():
    P = [([(.24, .02), (-.10, -.34)], .125), ([(-.10, -.34), (-.42, -.12), (-.68, -.36)], .07), ([(-.10, -.38), (-.50, -.50), (-.76, -.74)], .07), ([(.22, .0), (.54, -.20), (.62, -.48)], .055), ([(.14, .0), (-.18, .16), (-.40, .04)], .055), ([(-.62, -.88), (.62, -.88)], .035)]
    return join([_on_board(p, w) for p, w in P] + [ball((.36, _F(.24), .24), .15, 14)])


def gum_globe(vox=.028):
    """CADYA0: they are all the red one (globe_gum, globe_steel, globe_glint)."""
    v = Mud((-1.2, 1.2), (-1.3, 1.2), (-1.0, 2.1), vox)
    v.add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((.72, .66, -.86), (.86, .78, -.62), (.70, .62, .22))]), .04).add(v.lathe([(.16, .80), (.34, .80)]), .02)
    v.add(v.lathe([(1.50, .52), (1.62, .58), (1.80, .40), (1.92, .16), (2.0, .10)]))
    v.cut(v.box((-.26, .26), (-9, -.55), (-.80, -.48), .04), .02)
    return rough(v, 4, .010).mesh()


def globe_gum():
    rng = np.random.default_rng(5)
    P = []
    for k in range(900):
        p = rng.uniform(-1, 1, 3)
        q = np.linalg.norm(p)
        if .60 < q < .84 and p[2] < .42 and all(np.linalg.norm(p - o) > .20 for o in P):
            P.append(p)
    return balls([(p[0], p[1], p[2] + .98) for p in P], .118, 12)


def globe_glint():
    """The glass is only its edge and its shine: full glass would hide the sweets."""
    return join([tube([(.90 * math.cos(a), .90 * math.sin(a), z) for a in L(0, TAU, 50)], .028, 8) for z in (.40, 1.52)] + [tube([(.0 + .90 * math.cos(b) * math.cos(a), .90 * math.cos(b) * math.sin(a), .98 + .90 * math.sin(b)) for b in L(-.66, .64, 16)], .020, 6) for a in (-2.2, -.95, .6, 2.2)])


def globe_steel():
    v = Mud((-1.0, 1.0), (-1.3, 1.0), (-2.1, .5), .026)
    v.add(v.lathe([(-2.0, .82), (-1.88, .84), (-1.78, .40), (-1.70, .16), (-.8, .16)]))
    v.add(v.lathe([(-.86, .30), (-.62, .34)], (0, -.18), axis='y')).add(v.box((-.36, .36), (-1.0, -.82), (-.25, -.11), .05), .03)
    v.add(v.hull([(x, y, z) for x in (-.30, .30) for y, z in ((-.60, -.50), (-1.02, -.80), (-.62, -.86))]), .02)
    return v.mesh()


def kerb_bin(vox=.030):
    """UTRSA0: something in it is still talking (bin_lid, bin_bits)."""
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-1.9, 1.0), vox)
    v.add(v.lathe([(-1.78, .92), (.72, 1.12)])).cut(v.lathe([(-1.5, .84), (1.5, 1.08)]))
    for k in range(18):
        a = TAU * k / 18
        v.add(v.worm([(.93 * math.cos(a), .93 * math.sin(a), -1.60), (1.10 * math.cos(a), 1.10 * math.sin(a), .48)], .085), .03)
    for z, r in ((-1.70, .98), (.72, 1.16)):
        v.add(v.worm(np.array([(r * math.cos(a), r * math.sin(a), z) for a in L(0, TAU, 50)]), .07))
    for s in (1, -1):
        v.add(v.worm(C3((s * 1.08, -.26, .22), (s * 1.34, -.24, .16), (s * 1.34, .24, .16), (s * 1.08, .26, .22)), .06))
    v.cut(v.egg((.55, -1.35, -.65), (.55, .42, .45)), .25)
    return rough(v, 3, .030).mesh()


def bin_lid():
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-.3, .8), .028)
    v.add(v.lathe([(-.08, 1.26), (.06, 1.26), (.20, 1.0), (.36, .40), (.40, .0)])).cut(v.lathe([(-.6, 1.16), (-.0, 1.16), (.14, .9), (.26, .3)]))
    for r, z in ((.62, .30), (.95, .20)):
        v.add(v.worm(np.array([(r * math.cos(a), r * math.sin(a), z) for a in L(0, TAU, 44)]), .055), .03)
    v.add(v.worm(C3((-.30, 0, .36), (-.24, 0, .62), (.24, 0, .62), (.30, 0, .36)), .065))
    return at(rough(v, 3, .030).mesh(), (.42, .10, 1.10), (4, 24, 0))


def bin_bits():
    """A bun, a tin, and a boot."""
    v = Mud((-1.2, 1.0), (-1.2, 1.0), (.2, 1.6), .028)
    v.add(v.egg((-.42, -.10, .74), (.78, .80, .34))).add(v.egg((-.62, -.42, .98), (.34, .32, .22)), .06).add(v.lathe([(.7, .20), (1.22, .20)], (-.15, -.45)))
    return rough(v, 5, .07).mesh()


def bank_lamp(vox=.026):
    """ABAJA0: his name is still under it (lamp_shade, lamp_bulb)."""
    v = Mud((-1.4, 1.4), (-1.0, 1.0), (-1.9, 1.5), vox)
    v.add(v.lathe([(-1.75, .86), (-1.62, .90), (-1.50, .66), (-1.40, .30), (-1.20, .13), (-.40, .10), (-.30, .17), (-.18, .10), (.55, .09)])).add(v.lathe([(-1.32, .055), (1.32, .055)], (0, .60), axis='x'))
    for s in (1, -1):
        v.add(v.lathe(sorted([(s * 1.14, .16), (s * 1.24, .10)]), (0, .60), axis='x'))
    v.add(v.egg((0, 0, .60), (.17, .17, .17)), .03).add(v.worm([(.50, -.30, .42), (.50, -.30, -.42)], .020)).add(v.egg((.50, -.30, -.50), (.07, .07, .11)))
    return v.mesh()


def lamp_shade():
    v = Mud((-1.5, 1.5), (-.9, .9), (.2, 1.5), .026)
    S = lambda r, e, h: v.hull([(x, r * math.cos(a), .52 + h * math.sin(a)) for x in (-e, e) for a in L(0, math.pi, 14)])
    v.add(S(.64, 1.26, .66)).cut(S(.55, 1.4, .57)).cut(v.box((-9, 9), (-9, 9), (-9, .52)))
    for x in (-1.22, 1.22):
        v.add(v.hull([(x + e, .60 * math.cos(a), .52 + .62 * math.sin(a)) for e in (-.03, .03) for a in L(0, math.pi, 14)]))
    return v.mesh()


def lamp_bulb():
    return turned([(-.92, 0), (-.92, .13), (.92, .13), (.92, 0)], (0, 0, .62), 'x', 20)


def set_light(vox=.028):
    """FILMA0: they got one good shot of it. It is of the floor (light_lens, light_legs)."""
    v = Mud((-1.6, 1.6), (-1.6, 1.3), (-.3, 2.1), vox)
    v.add(v.lathe([(-.62, .78), (.30, .74), (.62, .48), (.78, .20)], (0, .95), axis='y')).cut(v.lathe([(-9, .66), (-.45, .66)], (0, .95), axis='y'), .01)
    for k in range(3):
        v.add(v.worm(np.array([(.78 * math.cos(a), -.45 + .28 * k + .10, .95 + .78 * math.sin(a)) for a in L(0, TAU, 40)]), .035), .01)
    for a, op in ((0, .55), (math.pi / 2, .62), (math.pi, .42), (-math.pi / 2, .50)):
        d, n = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        c = np.array((0, -.62, .95))
        P = [c + d * .72 + n * t for t in (-.42, .42)] + [c + d * (.72 + .75 * op) + np.array((0, -.62, 0)) + n * t for t in (-.60, .60)]
        v.add(v.hull([tuple(p + q) for p in P for q in (np.array((0, .025, 0)), np.array((0, -.025, 0)), d * .03)]))
    for s in (1, -1):
        v.add(v.worm(C3((s * .84, .05, .95), (s * .98, .05, .30), (s * .55, .05, -.05), (0, .05, -.10)), .065))
    return rough(v, 4, .008).mesh()


def light_lens():
    v = Mud((-.8, .8), (-.8, -.1), (.1, 1.8), .026)
    v.add(v.lathe([(-.56, .66), (-.40, .66)], (0, .95), axis='y'))
    for r in (.22, .42, .60):
        v.add(v.worm(np.array([(r * math.cos(a), -.57, .95 + r * math.sin(a)) for a in L(0, TAU, 40)]), .055), .02)
    return v.mesh()


def light_legs():
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (-2.1, .0), .026)
    v.add(v.lathe([(-1.55, .08), (-.05, .08)], (0, .05))).add(v.lathe([(-.92, .14), (-.72, .14)], (0, .05)))
    for k in range(3):
        a = TAU * k / 3 + .9
        v.add(v.worm([(0, .05, -.82), (1.02 * math.cos(a), .05 + 1.02 * math.sin(a), -1.98)], .06)).add(v.egg((1.04 * math.cos(a), .05 + 1.04 * math.sin(a), -2.0), (.10, .10, .08))).add(v.worm([(0, .05, -1.50), (.60 * math.cos(a), .05 + .60 * math.sin(a), -1.50)], .035))
    v.add(v.worm(C3((.62, .6, -.1), (.9, .5, -.9), (.45, .3, -1.6), (.95, -.1, -1.95)), .04))
    return v.mesh()


def half_lunch(vox=.028):
    """FOD2A0: warm (lunch_meat, lunch_leaf, lunch_plate)."""
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-1.0, 1.4), vox)
    v.add(v.egg((0, 0, .30), (1.18, 1.18, .82))).cut(v.box((-9, 9), (-9, 9), (-.06, .30)), .04).cut(v.box((-9, 9), (-9, 9), (-9, -.75)), .06)
    v.cut(v.box((-9, 9), (-9, 9), (-.40, .30)), .05).add(v.lathe([(-.78, 1.02), (-.62, 1.14), (-.42, 1.12)]))
    for x, y, r in ((1.02, -.86, .46), (.56, -1.20, .42), (1.32, -.36, .42)):
        v.cut(v.lathe([(-9, r), (9, r)], (x, y)), .02)
    return rough(v, 4, .024).mesh()


def _bitten(v):
    for x, y, r in ((1.00, -.82, .46), (.55, -1.16, .42), (1.30, -.34, .42)):
        v.cut(v.lathe([(-9, r), (9, r)], (x, y)), .02)
    return v


def lunch_meat():
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-.6, .3), .028)
    return rough(_bitten(v.add(v.lathe([(-.42, 1.12), (-.30, 1.20), (-.14, 1.20), (-.04, 1.12)]))), 6, .09).mesh()


def lunch_leaf():
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-.3, .6), .026)
    P = np.array([((1.20 + .12 * math.sin(11 * a)) * math.cos(a), (1.20 + .12 * math.sin(11 * a)) * math.sin(a), .10 + .10 * math.sin(17 * a)) for a in L(0, TAU, 150)])
    v.add(v.lathe([(.02, 1.12), (.16, 1.12)])).add(v.worm(P, .085), .05)
    return _bitten(v).mesh()


def lunch_plate():
    return turned([(-1.02, 0), (-1.02, .80), (-.96, 1.10), (-.86, 1.62), (-.80, 1.62), (-.84, 1.05), (-.84, 0)], (0, 0, 0), 'z', 64)


# ================================================================ on a gun
def plug_brake(vox=.028):
    """Muzzle: it fits the street, too. Everything fits the street."""
    v = Mud((-.1, 3.6), (-1.2, 1.2), (-1.2, 1.2), vox)
    v.add(v.lathe([(0, .74), (.42, .74), (.50, .62), (.9, .62), (1.0, .94), (1.25, .94), (1.35, .72), (2.7, .72), (2.8, .92), (3.2, .92), (3.3, .80)], axis='x')).cut(v.lathe([(-9, .44), (2.6, .44), (3.0, .60), (9, .60)], axis='x'), .01)
    for k in range(8):
        a = TAU * k / 8
        v.add(v.egg((1.25, .83 * math.cos(a), .83 * math.sin(a)), (.09, .075, .075)))
    for k in range(6):
        a = TAU * (k + .5) / 6
        v.cut(v.hull([(x, q * math.cos(a + d), q * math.sin(a + d)) for q in (.50, 1.0) for x, d in ((1.6, -.20), (1.6, .20), (2.45, .20), (2.45, -.20))]), .01)
    return rough(v, 4, .012).mesh()


def plug_lugs():
    v = Mud((2.6, 3.4), (-1.3, 1.3), (-1.3, 1.3), .024)
    for k in range(5):
        a = TAU * k / 5 + .3
        v.add(v.worm([(3.0, .86 * math.cos(a), .86 * math.sin(a)), (3.0, 1.10 * math.cos(a), 1.10 * math.sin(a))], .12))
    return v.mesh()


def curb_sight():
    """Top: no left turn. No right turn. Good."""
    v = Mud((-.8, .8), (-1.4, 1.4), (-.05, 2.9), .026)
    v.add(v.box((-.75, .75), (-.46, .46), (0, .28), .05)).add(v.box((-.14, .14), (-.14, .14), (.2, .70), .03), .03)
    O = lambda r: [(r * math.cos(TAU * (k + .5) / 8), 1.62 + r * math.sin(TAU * (k + .5) / 8)) for k in range(8)]
    v.add(v.hull([(x, y, z) for y, z in O(1.16) for x in (-.09, .09)])).cut(v.hull([(x, y, z) for y, z in O(.90) for x in (-3, 3)]), .01)
    v.cut(v.egg((0, .92, 2.30), (.5, .10, .10)), .01)
    return rough(v, 5, .008).mesh()


def curb_cross():
    T = lambda *Q: tube([(0, y, z) for y, z in Q], .024, 6)
    return join([ball((0, 0, 1.62), .045, 10), T((-.88, 1.62), (-.22, 1.62)), T((.22, 1.62), (.88, 1.62)), T((0, .74), (0, 1.40))])


_L = dict(to=(0, .98, -.36), turn=(0, 0, 180), scale=.42)


def side_set():
    """Side: and, action."""
    v = Mud((-1.0, 1.0), (-.05, 1.2), (-.7, .7), .028)
    v.add(v.box((-.80, .80), (0, .22), (-.42, .42), .05)).add(v.lathe([(.1, .20), (.40, .16)], (0, .05), axis='y'), .03).add(v.worm([(0, .3, .05), (0, .80, .05)], .13), .03)
    return join([v.mesh(), at(set_light(), **_L)])


def side_lens():
    return at(light_lens(), **_L)


def door_axe(vox=.024):
    """Under: it said break glass. He did not have any glass (axe_steel)."""
    v = Mud((.6, 5.0), (-.4, .4), (-1.4, .0), vox)
    v.add(v.worm(C3((.7, 0, -.62), (2.6, 0, -.58), (4.75, 0, -.66)), (.13, .11, .14)))
    v.add(v.hull([(x, s * .20, z) for s in (1, -1) for x, z in ((3.72, -.36), (4.44, -.36), (4.46, -.98), (3.70, -.98))]), .03)
    return rough(v, 4, .006).mesh()


def axe_steel():
    v = Mud((2.8, 5.4), (-.4, .4), (-2.6, .5), .022)
    E = [(2.98 + .24 * k, -2.02 - .16 * math.sin(math.pi * k / 9)) for k in range(10)]
    v.add(v.hull([(3.76, s * .17, -.96) for s in (1, -1)] + [(4.42, s * .17, -.96) for s in (1, -1)] + [(x, 0, z) for x, z in E]), .0)
    for s in (1, -1):
        v.cut(v.lathe([(-9, .86), (9, .86)], (4.08 + s * 1.36, -1.10), axis='y'), .02)
    v.add(v.hull([(3.78, s * .15, -.38) for s in (1, -1)] + [(4.38, s * .15, -.38) for s in (1, -1)] + [(4.06, 0, .36), (4.14, 0, .36)]), .0)
    return v.mesh()


def axe_grip():
    v = Mud((-.1, 1.8), (-.6, .6), (-1.2, .1), .028)
    v.add(v.box((0, 1.5), (-.36, .36), (-.30, 0), .05)).add(v.box((.1, 1.45), (-.32, .32), (-1.0, -.2), .12), .03)
    for k in range(5):
        v.cut(v.box((.24 + .24 * k, .32 + .24 * k), (.27, 9), (-.9, -.34), .02), .01)
    return rough(v, 4, .008).mesh()


def gum_mag(vox=.028):
    """Magazine: a quarter each. It does not give change."""
    v = Mud((-1.2, 1.2), (-.85, .85), (-3.9, .1), vox)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05)).add(v.box((-1.0, 1.0), (-.56, .56), (-1.0, -.55), .08), .02).add(v.box((-1.0, 1.0), (-.56, .56), (-3.72, -2.75), .08), .02)
    for x in (.90, -.90):
        v.add(v.box((x - .10, x + .10), (-.52, .52), (-2.9, -.9), .03), .01)
    v.add(v.box((-.9, .9), (-.16, .16), (-2.9, -.9)))
    for s in (1, -1):
        v.cut(v.box((-.24, .24), sorted((s * .44, s * 9)), (-3.60, -3.38), .04), .01)
    return rough(v, 4, .010).mesh()


def mag_gum():
    rng = np.random.default_rng(3)
    P = []
    for _ in range(4000):
        p = np.array((rng.uniform(-.64, .64), rng.choice((-1, 1)) * rng.uniform(.30, .40), rng.uniform(-2.58, -1.15)))
        if all(np.linalg.norm(p - o) > .25 for o in P):
            P.append(p)
    return balls([tuple(p) for p in P], .150, 12)


def mag_slot():
    v = Mud((-.6, .6), (-.8, .8), (-3.4, -2.8), .022)
    for s in (1, -1):
        v.add(v.lathe(sorted([(s * .50, .22), (s * .66, .20)]), (0, -3.08), axis='y')).add(v.box((-.28, .28), sorted((s * .6, s * .74)), (-3.13, -3.03), .03), .02)
    return v.mesh()


_hang = lambda p: at(p, (0, 0, -2.55), (0, 8, 180), scale=.48)


def tiny_board():
    """Careful. The gun is wet."""
    return _hang(wet_board())


def tiny_words():
    return _hang(board_words())


def tiny_man():
    return _hang(board_man())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.78)], .26, .035)])


SHEET = dict(street_plug=(street_plug, 'day_red', 0), wet_board=(wet_board, 'day_yellow', 0), gum_globe=(gum_globe, 'day_red', 0), kerb_bin=(kerb_bin, 'day_bin', 0), bank_lamp=(bank_lamp, 'day_brass', 0), set_light=(set_light, 'day_tyre', 0), half_lunch=(_tip(half_lunch, 18), 'day_bun', 0))
WITH = dict(street_plug=[('plug_caps', plug_caps, 'day_yellow'), ('plug_chain', plug_chain, 'day_bin')], wet_board=[('board_words', board_words, 'day_tyre'), ('board_man', board_man, 'day_tyre')], gum_globe=[('globe_gum', globe_gum, 'gum_balls'), ('globe_steel', globe_steel, 'day_chrome'), ('globe_glint', globe_glint, 'day_chrome')], kerb_bin=[('bin_lid', bin_lid, 'day_bin'), ('bin_bits', bin_bits, 'day_box')],
            bank_lamp=[('lamp_shade', lamp_shade, 'bank_shade'), ('lamp_bulb', lamp_bulb, 'set_lamp')], set_light=[('light_lens', light_lens, 'set_lamp'), ('light_legs', light_legs, 'day_bin')], half_lunch=[('lunch_meat', _tip(lunch_meat, 18), 'day_patty'), ('lunch_leaf', _tip(lunch_leaf, 18), 'day_leaf_green'), ('lunch_plate', _tip(lunch_plate, 18), 'day_wash_tile')])

# what this mod puts on a gun. Its own guns: docs/mods/exday/KIT.md. Nothing here fires
ATTACH = dict(
    PlugBrake=dict(tag='Fits the Street', place='muzzle', size=2, does=dict(hurt=1.12, kick=.84, long=3.3), parts=[('body', plug_brake, 'day_red', 0.0), ('lugs', plug_lugs, 'day_chrome', 0.0)]),
    CurbSight=dict(tag='No Left No Right Good', place='top', size=2, does=dict(sight=(0, 0, 1.62)), parts=[('sign', curb_sight, 'day_red', 0.0), ('cross', curb_cross, 'bar_tube', 0.0)]),
    SetLamp=dict(tag='And Action', place='side', size=2, does=dict(light=1), parts=[('can', side_set, 'day_tyre', 0.0), ('lens', side_lens, 'set_lamp', 0.0)]),
    DoorAxe=dict(tag='Break Glass', place='under', size=3, does=dict(blade=120), parts=[('axe', door_axe, 'day_red', 0.0), ('steel', axe_steel, 'day_bin', 0.0), ('grip', axe_grip, 'day_tyre', 0.0)]),
    GumMag=dict(tag='It Does Not Give Change', place='magazine', size=2, does=dict(more=25), parts=[('case', gum_mag, 'day_red', 0.0), ('gum', mag_gum, 'gum_balls', 0.0), ('slot', mag_slot, 'day_chrome', 0.0)]),
    TinyWet=dict(tag='The Gun Is Wet', place='charm', size=1, does={}, parts=[('board', tiny_board, 'day_yellow', 0.0), ('words', tiny_words, 'day_tyre', 0.0), ('man', tiny_man, 'day_tyre', 0.0), ('chain', tiny_ring, 'day_chrome', 0.0)]))
