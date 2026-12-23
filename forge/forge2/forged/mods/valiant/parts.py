"""Valiant's own fittings: out of a laboratory where the experiment is going very well, for the experiment. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, turned
from ..knack import C3, ball, balls, bush, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


def cham(x, y, z0, z1, c):
    return [(p, q, z) for z in (z0, z1) for p, q in ((-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c))]


def _slab(x, y, z, r=.03, vox=.026):
    v = Mud((x[0] - .1, x[1] + .1), (y[0] - .1, y[1] + .1), (z[0] - .1, z[1] + .1), vox)
    return v.add(v.box(x, y, z, r)).mesh()


# ================================================================ tanks
def specimen(vox=.034):
    """TUBEB2: a tank, a lid, a floor, four bars (tank_glass, tank_him, tank_lamps)."""
    v = Mud((-1.45, 1.45), (-1.45, 1.45), (-2.3, 2.3), vox)
    v.add(v.lathe([(-2.2, 1.22), (-2.05, 1.28), (-1.62, 1.28), (-1.50, 1.12), (-1.42, 1.12)])).add(v.lathe([(1.42, 1.12), (1.50, 1.12), (1.60, 1.28), (1.92, 1.28), (2.16, .92)]))
    for k in range(4):
        a = TAU * (k + .5) / 4 + .28
        v.add(v.worm([(1.14 * math.cos(a), 1.14 * math.sin(a), -1.6), (1.14 * math.cos(a), 1.14 * math.sin(a), 1.6)], .095), .03)
    for z in (-1.84, 1.76):
        v.cut(v.hoop((0, 0, z), 1.29, .05, 'z'), .02)
    v.add(v.lathe([(2.0, .42), (2.22, .36)]), .03)
    v.cut(v.lathe([(-1.55, 1.02), (1.55, 1.02)]), .02)
    return v.mesh()


def tank_glass():
    """The lit back of it. The front is open, so that you can see him: nothing on a gun is see-through in the game."""
    v = Mud((-1.1, 1.1), (-1.1, 1.1), (-1.6, 1.6), .034)
    v.add(v.lathe([(-1.54, 1.02), (1.54, 1.02)])).cut(v.lathe([(-9, .90), (9, .90)])).cut(v.box((-9, 9), (-9, -.30), (-9, 9)), .03)
    return v.mesh()


def tank_him(vox=.030):
    """Nobody you know. Horns, long arms, asleep."""
    v = Mud((-.95, .95), (-.6, .6), (-1.55, 1.4), vox)
    v.add(v.egg((0, 0, .32), (.38, .26, .42))).add(v.egg((0, .02, -.15), (.27, .21, .34)), .12).add(v.egg((0, -.08, .92), (.20, .22, .25)), .08)
    for s in (1, -1):
        v.add(v.worm(C3((s * .30, 0, .58), (s * .58, -.02, .22), (s * .56, -.12, -.30), (s * .46, -.22, -.66)), L(.14, .06, 15)), .07)
        v.add(v.worm(C3((s * .14, 0, -.35), (s * .24, -.16, -.80), (s * .18, .06, -1.20), (s * .22, -.10, -1.42)), L(.17, .06, 15)), .08)
        v.add(v.worm(C3((s * .13, -.02, 1.08), (s * .32, -.02, 1.18), (s * .30, -.06, 1.36)), L(.07, .008, 15)), .03)
        for k in range(3):
            v.add(v.worm([(s * .46, -.22, -.62), (s * (.40 + .07 * k), -.28, -.86)], [.035, .008]), .02)
    return v.mesh()


def tank_lamps():
    return join([_slab((-.42 + .30 * k, -.24 + .30 * k), (-1.34, -1.2), (-1.92, -1.76), .02) for k in range(3)])


def big_needle(vox=.030):
    """The title says it: vaccinated edition. This is the needle (needle_glass, needle_dose, needle_tip)."""
    v = Mud((-2.4, 1.2), (-.85, .85), (-.95, .95), vox)
    v.add(v.rodx(0, 0, .62, -1.35, -1.12, .03)).add(v.box((-1.34, -1.14), (-.26, .26), (-.90, .90), .06), .04).add(v.rodx(0, 0, .56, .78, 1.0, .03), .02).add(v.rodx(0, 0, .30, .95, 1.15), .05)
    v.add(v.rodx(0, 0, .12, -2.2, -.2)).add(v.rodx(0, 0, .46, -2.32, -2.16, .04), .03).add(v.rodx(0, 0, .43, -.30, -.12, .02), .02)
    for k in range(3):
        a = TAU * k / 3 + .5
        v.add(v.worm([(-1.2, .55 * math.cos(a), .55 * math.sin(a)), (.85, .55 * math.cos(a), .55 * math.sin(a))], .055), .02)
    return v.mesh()


def needle_glass():
    return bush([(-1.13, .44), (-1.13, .49), (.79, .49), (.79, .44)], n=40)


def needle_dose():
    return turned([(-.12, 0), (-.12, .43), (.78, .43), (.78, 0)], (0, 0, 0), 'x', 36)


def needle_tip():
    return join([turned([(1.1, 0), (1.1, .15), (1.32, .12), (1.36, .055), (2.35, .045), (2.52, .004)], (0, 0, 0), 'x', 16)])


# ================================================================ doors and what tells you about them
def x_hatch(vox=.036):
    """ESDOOR01: turns an eighth, thinks about it, opens (hatch_blues, hatch_bolt)."""
    v = Mud((-2.1, 2.1), (-.65, .6), (-2.1, 2.1), vox)
    O = [(x, z) for x, z in ((-1.7, -1.95), (1.7, -1.95), (1.95, -1.7), (1.95, 1.7), (1.7, 1.95), (-1.7, 1.95), (-1.95, 1.7), (-1.95, -1.7))]
    v.add(v.plate(O, .32, .06, y=.12))
    for s in (1, -1):
        for t in (1, -1):
            v.cut(v.hull([(s * x, y, t * z) for y in (-9, -.06) for x, z in ((.62, 1.62), (1.46, 1.62), (1.62, 1.46), (1.62, .62), (1.24, .62), (.62, 1.24))]), .04)
    for a in range(4):
        c, q = math.cos(TAU * a / 4), math.sin(TAU * a / 4)
        v.add(v.hull([(c * r - q * w, y, q * r + c * w) for r in (.6, 1.88) for w in (-.42, .42) for y in (-.32, 0)]), .05)
        for w in (-.22, 0, .22):
            v.cut(v.worm([(c * 1.0 - q * w, -.34, q * 1.0 + c * w), (c * 1.72 - q * w, -.34, q * 1.72 + c * w)], .05), .02)
    v.add(v.hull([(r * math.cos(TAU * k / 6), y, r * math.sin(TAU * k / 6)) for k in range(6) for r, y in ((.86, 0), (.86, -.34), (.72, -.46))]), .04).cut(v.rody(0, 0, .42, -9, -.30), .03)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.egg((s * 1.76, -.20, t * 1.76), (.09, .06, .09)))
    return v.mesh()


def hatch_blues():
    out = []
    for s in (1, -1):
        for t in (1, -1):
            v = Mud((min(s * .6, s * 1.6) - .1, max(s * .6, s * 1.6) + .1), (-.25, .05), (min(t * .6, t * 1.6) - .1, max(t * .6, t * 1.6) + .1), .030)
            v.add(v.hull([(s * x, y, t * z) for y in (-.14, 0) for x, z in ((.70, 1.54), (1.42, 1.54), (1.54, 1.42), (1.54, .70), (1.26, .70), (.70, 1.26))]))
            out.append(v.mesh())
    return join(out)


def hatch_bolt():
    return join([turned([(-.44, 0), (-.42, .22), (-.38, .30), (-.28, .30), (-.28, 0)], (0, 0, 0), 'y', 6)])


def count_box(n='07', vox=.034):
    """COUNT07: whatever it is counting, you are in the room with it (count_lit, count_off)."""
    v = Mud((-2.15, 2.15), (-.55, .65), (-1.45, 1.45), vox)
    v.add(v.box((-1.98, 1.98), (-.32, .55), (-1.28, 1.28), .12))
    for x in (-.94, .94):
        v.cut(v.box((x - .80, x + .80), (-9, -.12), (-1.06, 1.06), .08), .04)
    for s in (1, -1):
        for z in (-.6, 0, .6):
            v.cut(v.box(sorted((s * 1.90, s * 9)), (-.1, .35), (z - .10, z + .10), .02), .02)
        for t in (1, -1):
            v.add(v.egg((s * 1.86, -.33, t * 1.16), (.06, .05, .06)))
    return v.mesh()


def _dots(n, on):
    out = []
    for k, ch in enumerate(n):
        for r, row in enumerate(K.D[ch].split()):
            for q, bit in enumerate(row):
                if (bit == '1') == on:
                    p = (-.94 + 1.88 * k - .52 + .26 * q, 0, .84 - .28 * r)
                    out.append(turned([(-.26, 0), (-.25, .06), (-.21, .105), (-.10, .105), (-.10, 0)], p, 'y', 14))
    return join(out)


def count_lit():
    return _dots('07', True)


def count_off():
    return _dots('07', False)


def lamp_quad(vox=.034):
    """SILVER2O: four of them. Orange means: soon (quad_lamps)."""
    v = Mud((-1.75, 1.75), (-.55, .55), (-1.55, 1.55), vox)
    v.add(v.hull([(x, y, z) for x, z in ((-1.4, -1.38), (1.4, -1.38), (1.58, -1.2), (1.58, 1.2), (1.4, 1.38), (-1.4, 1.38), (-1.58, 1.2), (-1.58, -1.2)) for y in (-.18, .40)] + [(x * .93, -.34, z * .93) for x, z in ((-1.4, -1.38), (1.4, -1.38), (1.58, -1.2), (1.58, 1.2), (1.4, 1.38), (-1.4, 1.38), (-1.58, 1.2), (-1.58, -1.2))]))
    for x in (-.70, .70):
        for z in (-.60, .60):
            v.cut(v.box((x - .54, x + .54), (-9, -.08), (z - .46, z + .46), .08), .03)
    return v.mesh()


def quad_lamps():
    return join([_slab((x - .47, x + .47), (-.24, 0), (z - .39, z + .39), .07) for x in (-.70, .70) for z in (-.60, .60)])


def ring_gate(vox=.034):
    """SAWRGAT: stand it up, stand in front, do not stand in front (gate_rings)."""
    v = Mud((-1.55, 1.55), (-.6, .6), (-2.3, 2.3), vox)
    a = np.broadcast_to((1 - np.hypot(v.X / 1.28, v.Z / 2.05)) * 1.4, v.F.shape).astype(np.float32)
    c = np.broadcast_to((1 - np.hypot(v.X / 1.02, v.Z / 1.78)) * 1.2, v.F.shape).astype(np.float32)
    v.add(v.meet(a, np.broadcast_to(.30 - np.abs(v.Y), v.F.shape), .08)).cut(c, .06)
    for k in range(14):
        t = TAU * k / 14
        v.add(v.egg((1.15 * math.cos(t), -.30, 1.91 * math.sin(t)), (.085, .07, .085)))
    v.add(v.box((-1.0, 1.0), (-.48, .48), (-2.2, -1.86), .06), .06)
    return v.mesh()


def gate_rings():
    out = []
    for k, (r, w) in enumerate(((.86, .085), (.66, .05), (.50, .095), (.34, .04), (.20, .075))):
        n = 60
        off, y = .10 * (1 - r) * 1.2, .10 * k - .18
        P = [(r * 1.08 * math.cos(t) + off, y, r * 1.86 * math.sin(t)) for t in L(0, TAU, n, endpoint=False)]
        out.append(tube(P, w, 10, close=True))
    return join(out + [ball((.12, .26, 0), .09, 12)])


def pulse_box(vox=.032):
    """LIT5: a screen with somebody's heart on it. It keeps time with yours (pulse_line, pulse_glass)."""
    v = Mud((-1.75, 1.75), (-.7, .8), (-1.35, 1.45), vox)
    v.add(v.box((-1.55, 1.55), (-.35, .65), (-1.15, 1.15), .16)).cut(v.box((-1.28, 1.28), (-9, -.16), (-.55, .92), .10), .04)
    for k in range(4):
        v.add(v.rody(-1.05 + .36 * k, -.84, .11, -.48, -.2, .02), .02)
    for k in range(4):
        v.cut(v.box((.55 + .18 * k, .64 + .18 * k), (-9, -.28), (-.98, -.70), .02), .01)
    v.add(v.worm(C3((-.9, .15, 1.1), (-.55, .15, 1.36), (.55, .15, 1.36), (.9, .15, 1.1)), .075), .04)
    return v.mesh()


def pulse_glass():
    return _slab((-1.24, 1.24), (-.17, .0), (-.51, .88), .04)


def pulse_line():
    P = [(-1.2, 0), (-.80, 0), (-.68, .10), (-.56, 0), (-.44, -.10), (-.28, .56), (-.08, -.50), (.06, .12), (.18, 0), (.48, 0), (.62, .15), (.76, 0), (1.2, 0)]
    return tube([(x, -.19, z * 1.05 + .18) for x, z in P], .038, 8)


# ================================================================ boxes, bodies
def steel_crate(vox=.036):
    """ESSHAW60: louvres, a cross brace, and a lock on the side you are not on (crate_brace, crate_tape)."""
    v = Mud((-1.7, 1.7), (-1.55, 1.55), (-1.7, 1.7), vox)
    v.add(v.box((-1.42, 1.42), (-1.28, 1.28), (-1.42, 1.42), .04))
    for k in range(9):
        z = -1.16 + .29 * k
        v.cut(v.hull([(x, y, q) for x in (-1.2, 1.2) for y, q in ((-9, z - .07), (-9, z + .09), (-1.16, z + .09))]), .01).cut(v.hull([(q, y, w) for y in (-1.05, 1.05) for q, w in ((9, z - .07), (9, z + .09), (1.30, z + .09))]), .01)
    return v.mesh()


def crate_brace():
    v = Mud((-1.7, 1.7), (-1.6, 1.6), (-1.7, 1.7), .038)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box((-1.54, 1.54), sorted((s * 1.18, s * 1.42)), sorted((t * 1.24, t * 1.54)), .04)).add(v.box(sorted((s * 1.24, s * 1.54)), (-1.42, 1.42), sorted((t * 1.24, t * 1.54)), .04)).add(v.box(sorted((s * 1.24, s * 1.54)), sorted((t * 1.18, t * 1.42)), (-1.54, 1.54), .04))
        v.add(v.hull([(p + q, y, s * p - s * q) for p in (-1.3, 1.3) for q in (-.13, .13) for y in (-1.40, -1.24)])).add(v.hull([(x, .92 * p + q, s * p - s * q) for p in (-1.3, 1.3) for q in (-.13, .13) for x in (1.36, 1.50)]))
    for x in (-1.38, 1.38):
        for z in (-1.38, 1.38):
            v.add(v.egg((x, -1.43, z), (.085, .06, .085)))
    return v.mesh()


def sewn_door(vox=.036):
    """CGFLSH00: a door with a seam up the middle. It was not a door before (sewn_frame, sewn_staples)."""
    v = Mud((-1.55, 1.55), (-.5, .5), (-1.85, 1.85), vox)
    P = np.array(K.S((-.12, 1.8), (.14, .9), (-.10, .1), (.12, -.8), (-.06, -1.8)))
    v.add(v.box((-1.42, 1.42), (-.12, .3), (-1.72, 1.72), .05))
    for s in (1, -1):
        for z, r in ((1.0, .56), (.05, .60), (-.95, .58)):
            v.add(v.egg((s * .74, -.02, z), (.60, .26, r)), .15)
    v.cut(v.worm(np.c_[P[:, 0], 0 * P[:, 0] - .28, P[:, 1]], .17), .10)
    return v.mesh()


def sewn_staples():
    P = np.array(K.S((-.12, 1.8), (.14, .9), (-.10, .1), (.12, -.8), (-.06, -1.8)))
    out = []
    for k, z in enumerate(L(-1.35, 1.35, 9)):
        x, q = np.interp(z, P[::-1, 1], P[::-1, 0]), .10 * (-1) ** k
        out.append(tube(C3((x - .42, -.12, z + q), (x - .36, -.36, z + q * .8), (x, -.40, z), (x + .36, -.36, z - q * .8), (x + .42, -.12, z - q)), .05, 8))
    return join(out)


def sewn_frame():
    v = Mud((-1.8, 1.8), (-.5, .5), (-2.1, 2.1), .036)
    v.add(v.box((-1.64, 1.64), (-.30, .36), (-1.94, 1.94), .06)).cut(v.box((-1.32, 1.32), (-9, 9), (-1.62, 1.62), .06), .03)
    for s in (1, -1):
        for z in L(-1.6, 1.6, 6):
            v.add(v.egg((s * 1.48, -.31, z), (.08, .06, .08)))
        for x in (-.9, -.3, .3, .9):
            v.add(v.egg((x, -.31, s * 1.78), (.08, .06, .08)))
    return v.mesh()


def bio_post(vox=.030):
    """TITLEPIC: they had one on every door. This is the last (post_sign, post_plate)."""
    v = Mud((-.95, .95), (-.95, .95), (-2.35, 2.2), vox)
    v.add(v.lathe([(-2.25, .82), (-2.12, .86), (-1.98, .62), (-1.90, .20), (-1.7, .15), (2.0, .15)]))
    for z in (.02, 1.45):
        v.add(v.box((-.24, .24), (-.24, .2), (z - .10, z + .10), .03), .02)
    return v.mesh()


def post_plate():
    v = Mud((-1.75, 1.75), (-.55, .0), (-1.0, 2.35), .032)
    v.add(v.plate([(-1.55, 2.12), (1.55, 2.12), (1.62, 1.85), (.24, -.78), (-.24, -.78), (-1.62, 1.85)], .10, .04, y=-.28))
    for x, z in ((-1.34, 1.92), (1.34, 1.92), (0, -.55)):
        v.add(v.egg((x, -.38, z), (.075, .05, .075)))
    return v.mesh()


def post_sign():
    return at(fret(lambda b, m: K.bio(b, m, .86), 1.6, .05, vox=.022, edge=.02, dots=110), (0, -.41, 1.13))


# ================================================================ on a gun
def lab_brake(vox=.030):
    """Muzzle: laboratory issue: vents, and a lamp in each."""
    v = Mud((-.05, 4.2), (-1.05, 1.05), (-1.05, 1.05), vox)
    v.add(v.rodx(0, 0, .74, .1, 4.0, .04)).add(v.rodx(0, 0, .92, .1, .95, .05)).add(v.rodx(0, 0, .92, 3.2, 4.05, .06))
    for x in (.35, .60, 3.45, 3.72):
        v.cut(v.hoop((x, 0, 0), .93, .05, 'x'), .02)
    for k in range(6):
        a = TAU * k / 6
        c, s = math.cos(a), math.sin(a)
        v.cut(v.worm([(1.35, .74 * c, .74 * s), (2.85, .74 * c, .74 * s)], .17), .02)
    v.cut(v.rodx(0, 0, .46, -9, 9), .02)
    return v.mesh()


def brake_lamps():
    return bush([(1.15, .49), (1.15, .60), (3.05, .60), (3.05, .49)], n=40)


def bio_sight():
    """Top: look through the middle of the sign. It is the safest place in it."""
    v = Mud((-.9, .9), (-.7, .7), (-.05, .75), .028)
    v.add(v.box((-.75, .75), (-.50, .50), (0, .34), .05)).add(v.box((-.18, .18), (-.32, .32), (.25, .62), .04), .05)
    for x in (-.5, .5):
        v.cut(v.box((x - .07, x + .07), (-9, 9), (.24, 9), .01), .01)
    return v.mesh()


def sight_sign():
    def draw(b, m):
        K.bio(b, m, .62)
        K._dot(b, m, (0, 0), 1.10, line=.11)
        K._dot(b, m, (0, 0), .20, 0)
    return at(fret(draw, 1.35, .07, vox=.022, edge=.02, dots=110), (0, 0, 1.70), (0, 0, 90))


def sight_dot():
    return join([tube([(0, .02 + .20 * math.cos(a), 1.70 + .20 * math.sin(a)) for a in L(0, TAU, 28, endpoint=False)], .022, 8, close=True)])


def side_count():
    """Side: how long you have been carrying it. It only goes to ninety-nine."""
    v, f, b = count_box()
    return at((v, f, b), (0, .40, 0), (0, 0, 180), scale=.62)


def side_lit():
    return at(count_lit(), (0, .40, 0), (0, 0, 180), scale=.62)


def side_off():
    return at(count_off(), (0, .40, 0), (0, 0, 180), scale=.62)


_ND = dict(to=(3.05, 0, -.98), scale=1.35)


def under_needle():
    """Under: a needle, for people who said no."""
    v = Mud((-.05, 4.6), (-.6, .6), (-.75, .08), .032)
    v.add(v.box((.15, 4.3), (-.32, .32), (-.30, 0), .05))
    for x in (1.0, 3.85):
        v.add(v.box((x - .20, x + .20), (-.36, .36), (-.60, -.1), .05), .04)
    return join([v.mesh(), at(big_needle(), **_ND)])


def under_glass():
    return at(needle_glass(), **_ND)


def under_dose():
    return at(needle_dose(), **_ND)


def under_tip():
    v, f, b = needle_tip()
    return at((v * np.array((1.35, 1.5, 1.5), np.float32) - np.array((.40, 0, 0), np.float32), f, b), **_ND)


def _short(p):
    v, f, b = p
    return v * np.array((.62, .48, .82), np.float32), f, b


def tank_mag():
    """Magazine: one tank. He is not the ammunition. He is the loader."""
    v = Mud((-.95, .95), (-.7, .7), (-.75, .1), .032)
    v.add(v.box((-.76, .76), (-.46, .46), (-.7, 0), .06))
    return join([v.mesh(), at(_short(specimen()), (0, 0, -2.35), (0, 0, 180))])


def mag_glass():
    return at(_short(tank_glass()), (0, 0, -2.35), (0, 0, 180))


def mag_him():
    return at(_short(tank_him()), (0, 0, -2.35), (0, 0, 180))


_hang = lambda p, s=.42, z=-1.98: at(p, (.05, 0, z), (0, 6, 180), scale=s)


def tiny_plate():
    """Off the last door. You kept it as a joke. It itches."""
    return _hang(at(post_plate(), (0, .28, -.67)))


def tiny_sign():
    return _hang(at(post_sign(), (0, .28, -.67)))


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.02, 0, -1.34)], .26, .035)])


SHEET = dict(specimen=(specimen, 'lab_steel', 0), big_needle=(big_needle, 'lab_steel', 0), x_hatch=(x_hatch, 'lab_steel', 0), count_box=(count_box, 'lab_dark', 0), lamp_quad=(lamp_quad, 'lab_steel', 0), ring_gate=(ring_gate, 'goth_iron', 0), pulse_box=(pulse_box, 'panel_white', 0), steel_crate=(steel_crate, 'lab_dark', 0), sewn_door=(sewn_door, 'graft_skin', 0), bio_post=(bio_post, 'lab_steel', 0))
WITH = dict(specimen=[('tank_glass', tank_glass, 'tank_green'), ('tank_him', tank_him, 'goth_iron'), ('tank_lamps', tank_lamps, 'bank_red')], big_needle=[('needle_glass', needle_glass, 'tank_red'), ('needle_dose', needle_dose, 'bank_red'), ('needle_tip', needle_tip, 'lab_steel')], x_hatch=[('hatch_blues', hatch_blues, 'hatch_blue'), ('hatch_bolt', hatch_bolt, 'bank_orange')],
            count_box=[('count_lit', count_lit, 'bank_red'), ('count_off', count_off, 'goth_iron')], lamp_quad=[('quad_lamps', quad_lamps, 'bank_orange')], ring_gate=[('gate_rings', gate_rings, 'bank_red')], pulse_box=[('pulse_glass', pulse_glass, 'goth_iron'), ('pulse_line', pulse_line, 'bank_green')], steel_crate=[('crate_brace', crate_brace, 'lab_steel')],
            sewn_door=[('sewn_frame', sewn_frame, 'goth_iron'), ('sewn_staples', sewn_staples, 'lab_steel')], bio_post=[('post_plate', post_plate, 'sign_yellow'), ('post_sign', post_sign, 'goth_iron')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    LabBrake=dict(tag='Lit From Inside', place='muzzle', size=2, does=dict(hurt=1.1, kick=.8, long=4.0), parts=[('steel', lab_brake, 'lab_steel', 0.0), ('lamp', brake_lamps, 'bank_orange', 0.0)]),
    BioSight=dict(tag='The Sign', place='top', size=2, does=dict(sight=(0, 0, 1.70)), parts=[('foot', bio_sight, 'lab_dark', 0.0), ('sign', sight_sign, 'lab_steel', 0.0), ('dot', sight_dot, 'bank_red', 0.0)]),
    CountLamp=dict(tag='Seven Left', place='side', size=2, does=dict(light=1), parts=[('box', side_count, 'lab_dark', 0.0), ('lit', side_lit, 'bank_red', 0.0), ('off', side_off, 'goth_iron', 0.0)]),
    BigNeedle=dict(tag='This Will Not Hurt', place='under', size=3, does=dict(blade=80), parts=[('steel', under_needle, 'lab_steel', 0.0), ('glass', under_glass, 'tank_red', 0.0), ('dose', under_dose, 'bank_red', 0.0), ('tip', under_tip, 'lab_steel', 0.0)]),
    TankMag=dict(tag='He Loads It', place='magazine', size=3, does=dict(more=45), parts=[('steel', tank_mag, 'lab_steel', 0.0), ('glass', mag_glass, 'tank_green', 0.0), ('him', mag_him, 'goth_iron', 0.0)]),
    TinySign=dict(tag='Off the Last Door', place='charm', size=1, does={}, parts=[('plate', tiny_plate, 'sign_yellow', 0.0), ('sign', tiny_sign, 'goth_iron', 0.0), ('chain', tiny_ring, 'lab_steel', 0.0)]))
