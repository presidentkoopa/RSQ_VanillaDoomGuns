"""DBP 49, Maosoleum Nefarium: its own fittings: what you find in a very large grave, by night. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def moon_rose(vox=.032):
    """DB_0225 (rose_panes)."""
    v = Mud((-2.0, 2.0), (-.65, .6), (-2.0, 2.0), vox)
    v.add(v.rody(0, 0, 1.86, -.28, .40, .05)).cut(v.rody(0, 0, 1.50, -9, 9), .02).add(v.meet(v.hoop((0, -.28, 0), 1.70, .13, 'y'), v.F * 0 + 9), .02)
    for k in range(12):
        a = TAU * (k + .5) / 12
        v.add(v.worm(C3((.40 * math.cos(a), 0, .40 * math.sin(a)), (.95 * math.cos(a), -.04, .95 * math.sin(a)), (1.18 * math.cos(a), -.04, 1.18 * math.sin(a))), .065), .02)
        for s in (1, -1):
            e = a + s * TAU / 24
            v.add(v.worm(C3((1.12 * math.cos(a), -.04, 1.12 * math.sin(a)), (1.38 * math.cos(a + s * .14), -.04, 1.38 * math.sin(a + s * .14)), (1.54 * math.cos(e), -.04, 1.54 * math.sin(e))), .055), .02)
        for r in (1.78,):
            v.cut(v.egg((r * math.cos(a), -.36, r * math.sin(a)), (.07, .09, .07)), .01)
    v.add(v.meet(v.hoop((0, -.04, 0), .40, .085, 'y'), v.F * 0 + 9), .02).add(v.egg((0, -.10, 0), (.17, .12, .17)), .02)
    for k in range(3):
        a = TAU * k / 6
        v.add(v.worm([(-.4 * math.cos(a), -.04, -.4 * math.sin(a)), (.4 * math.cos(a), -.04, .4 * math.sin(a))], .04), .01)
    return v.mesh()


def rose_panes():
    return turned([(.04, 0), (.04, 1.56), (.16, 1.56), (.16, 0)], (0, 0, 0), 'y', 64)


def hood_statue(vox=.034):
    """DB_0149 (statue_inside, statue_foot)."""
    v = Mud((-1.6, 1.6), (-1.35, 1.1), (-2.0, 2.25), vox)
    v.add(v.lathe([(-1.9, 1.12), (-1.2, .92), (-.2, .74), (.55, .84), (1.05, .46), (1.2, .30)], squash=.80)).add(v.egg((0, .06, 1.42), (.62, .62, .72)), .14).add(v.hull([(-.12, .30, 2.0), (.12, .30, 2.0), (0, .55, 1.75), (-.3, .3, 1.5), (.3, .3, 1.5)]), .12)
    v.cut(v.egg((0, -.55, 1.34), (.36, .62, .52)), .05)
    for s in (1, -1):
        v.add(v.worm(C3((s * .80, .0, .72), (s * 1.10, -.35, .05), (s * .62, -.86, -.10), (s * .12, -1.0, .10)), (.32, .32, .27, .17)), .10)
        for x, w in ((.16, .05), (.44, .06), (.74, .06)):
            v.cut(v.worm(C3((s * x * .72, -.74 + .24 * x, -.45), (s * x * .95, -.80 + .28 * x, -1.1), (s * x * 1.22, -.92 + .34 * x, -1.95)), w), .05)
        v.cut(v.worm(C3((s * .96, -.62, -.20), (s * .70, -.92, -.38), (s * .35, -1.02, -.30)), .04), .03)
        v.add(v.worm(C3((s * .10, -1.0, .02), (s * .06, -1.06, .34)), (.09, .05)), .03)
    return rough(v, 4, .014).mesh()


def statue_inside():
    return join([ball((s * .125, -.50, 1.40), .062, 14) for s in (1, -1)])


def statue_foot():
    v = Mud((-1.6, 1.6), (-1.4, 1.4), (-2.5, -1.75), .036)
    return rough(v.add(v.box((-1.42, 1.42), (-1.2, 1.2), (-2.10, -1.82), .04)).add(v.box((-1.52, 1.52), (-1.3, 1.3), (-2.42, -2.08), .05)), 6, .018).mesh()


def head_drum(vox=.032):
    """COL6A0: the pillar, without the ceiling (drum_heads)."""
    v = Mud((-1.8, 1.8), (-1.8, 1.8), (-2.0, 2.0), vox)
    v.add(v.lathe([(-1.9, 1.5), (-1.66, 1.5), (-1.60, 1.32), (-1.30, 1.38), (-1.10, 1.10), (1.10, 1.02), (1.24, 1.30), (1.44, 1.24), (1.56, 1.62), (1.86, 1.66)]))
    for k in range(16):
        a = TAU * k / 16
        v.add(v.egg((1.36 * math.cos(a), 1.36 * math.sin(a), -1.45), (.17, .17, .17)), .03)
    rng = np.random.default_rng(3)
    P = np.array([(1.10 * math.cos(-2.2 + .5 * t), 1.10 * math.sin(-2.2 + .5 * t), 1.1 - 2.2 * t + .16 * math.sin(9 * t)) for t in L(0, 1, 14)])
    v.cut(v.worm(P, .035), .02)
    return rough(v, 8, .020).mesh()


def _face(v, c, a, k):
    """One of the heads: at c, turned to a, k its size."""
    d, s, u = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)), np.array((0, 0, 1))
    p = lambda x, y, z: tuple(np.asarray(c) + k * (s * x + d * y + u * z))
    v.add(v.egg(p(0, 0, .10), (.46 * k, .46 * k, .44 * k)), .02).add(v.hull([p(q * x, y, z) for q in (1, -1) for x, y, z in ((.24, .40, -.10), (.28, .10, -.10), (.17, .38, -.56), (.17, .10, -.52))]), .05 * k)
    for q in (1, -1):
        v.cut(v.worm([p(q * .18, .30, .04), p(q * .19, .60, .04)], .125 * k), .02 * k).add(v.worm([p(q * .05, .47, .20), p(q * .32, .38, .22)], .055 * k), .03 * k)
    v.cut(v.worm([p(0, .40, -.14), p(0, .60, -.14)], .055 * k), .01)
    for x in (-.11, -.035, .035, .11):
        v.cut(v.worm([p(x, .40, -.34), p(x, .40, -.52)], .016 * k), .005)
    return v


def drum_heads():
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (.25, 1.25), .026)
    for k in range(7):
        a = TAU * k / 7 - .3
        _face(v, (1.0 * math.cos(a), 1.0 * math.sin(a), .78), a, .74)
    v.cut(v.lathe([(-9, .95), (9, .95)]))
    return v.mesh()


def burning_head(vox=.030):
    """SKULA1: he kept the hat (head_brim, head_fire)."""
    v = Mud((-1.0, 1.0), (-1.1, 1.0), (-1.5, 1.1), vox)
    v.add(v.egg((0, .10, .20), (.84, .86, .74))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.48, -.66, -.15), (.50, .1, -.15), (.34, -.66, -1.10), (.38, .1, -1.05), (.22, -.76, -1.22))]), .12)
    for s in (1, -1):
        v.cut(v.hull([(s * x, y, z) for y in (-1.2, -.35) for x, z in ((.12, .10), (.62, .36), (.60, -.02), (.26, -.14))]), .04).add(v.worm(C3((s * .40, -.66, -.22), (s * .72, -.42, -.14), (s * .82, .0, .05)), .11), .06)
    v.cut(v.hull([(-.10, -1.1, -.36), (.10, -1.1, -.36), (0, -1.1, -.10), (-.08, -.6, -.36), (.08, -.6, -.36), (0, -.6, -.12)]), .02).cut(v.box((-.36, .36), (-9, -.42), (-.98, -.60), .03), .03)
    for x in L(-.27, .27, 5):
        v.add(v.worm([(x, -.62, -.56), (x, -.68, -.74 - (.08 if abs(x) > .2 else 0))], (.07, .025)), .01).add(v.worm([(x, -.62, -1.04), (x, -.68, -.88)], (.07, .025)), .01)
    return v.mesh()


def head_brim():
    v = Mud((-1.95, 1.95), (-1.35, 1.35), (.25, 1.15), .032)
    v.add(v.lathe([(.42, 1.25), (.50, 1.25), (.62, .86), (.84, .84), (1.02, .60), (1.08, .0)], (0, .08)))
    for s in (1, -1):
        v.add(v.worm(C3((s * .85, .05, .50), (s * 1.35, .05, .46), (s * 1.62, .05, .74), (s * 1.78, .05, 1.0)), (.18, .14, .02)), .06)
    v.cut(v.lathe([(-9, .82), (.52, .80), (.80, .74), (.92, .4), (.93, .0)], (0, .08)), .02)
    return v.mesh()


def head_fire():
    v = Mud((-1.5, 1.5), (-1.0, 1.2), (-.7, 2.6), .034)
    rng = np.random.default_rng(5)
    v.add(v.egg((0, .25, 1.0), (.70, .55, .50)))
    for x, y, t, l in ((0, .2, 0, 1.75), (-.42, .2, -.3, 1.30), (.42, .25, .3, 1.42), (-.22, .5, -.1, 1.5), (.22, .45, .1, 1.2), (-.82, .3, -.4, .9), (.84, .3, .4, 1.0)):
        z0 = .85 if abs(x) < .6 else .15
        v.add(v.worm(C3((x, y, z0), (x + t * .5 + .10, y, z0 + l * .35), (x + t * .5 - .10, y + .05, z0 + l * .7), (x + t + .04, y + .05, z0 + l)), (.32, .27, .15, .012)), .10)
    return join([v.mesh()] + [ball((s * .36, -.36, .10), .12, 14) for s in (1, -1)] + [ball((0, -.25, -.78), .26, 16)])


def box_ajar(vox=.034):
    """DB_0030: it was nailed from the inside as well (box_lid, box_light, box_nails)."""
    P = [(-.55, 1.95), (.55, 1.95), (1.05, 1.05), (.62, -1.95), (-.62, -1.95), (-1.05, 1.05)]
    v = Mud((-1.4, 1.4), (-.9, 1.0), (-2.2, 2.2), vox)
    v.add(v.plate(P, .55, .04, y=.20)).cut(v.plate([(x * .84, z * .91) for x, z in P], 9, .02))
    v.add(v.plate(P, .07, .02, y=.72))
    return rough(v, 5, .010).mesh()


def box_lid():
    P = [(-.62, 2.05), (.62, 2.05), (1.15, 1.10), (.70, -2.05), (-.70, -2.05), (-1.15, 1.10)]
    v = Mud((-1.4, 1.4), (-.5, .35), (-2.2, 2.2), .034)
    v.add(v.plate(P, .09, .03)).add(v.plate([(x * .72, z * .80) for x, z in P], .17, .05, y=-.05), .02)
    v.cut(v.worm([(-.45, -.24, -1.2), (.1, -.24, -.2), (-.1, -.24, .3), (.35, -.24, 1.2)], .028), .02)
    return at(rough(v, 9, .010).mesh(), (.52, -.72, -.06), (4, 13, 16))


def box_light():
    P = [(-.50, 1.80), (.50, 1.80), (.90, .98), (.54, -1.80), (-.54, -1.80), (-.90, .98)]
    v = Mud((-1.1, 1.1), (.2, .8), (-2.0, 2.0), .034)
    return v.add(v.plate(P, .14, .06, y=.50)).mesh()


def box_nails():
    out = []
    for x, z in ((-.52, 1.75), (.52, 1.75), (.92, .95), (-.92, .95), (.56, -1.75), (-.56, -1.75)):
        out.append(at(turned([(0, 0), (0, .10), (.05, .10), (.07, .05), (.12, 0)][::1], (0, 0, 0), 'y', 14), (.52 + x, -.95, z - .06)))
    v = Mud((-1.3, 1.3), (-.5, 1.1), (-1.5, 1.4), .032)
    for z, x in ((1.0, 1.03), (-.95, .80)):
        for s in (1, -1):
            v.add(v.box(sorted((s * (x - .02), s * (x + .10))), (-.30, .74), (z - .12, z + .12), .02))
    return join(out + [v.mesh()])


def yard_gate(vox=.032):
    """DB_0098 (gate_vine)."""
    v = Mud((-2.0, 2.0), (-.35, .35), (-2.0, 2.2), vox)
    for z, t in ((-1.55, .11), (.62, .11)):
        v.add(v.box((-1.82, 1.82), (-t, t), (z - .10, z + .10), .02))
    v.add(v.worm(C3((-1.72, 0, .62), (-1.3, 0, 1.35), (0, 0, 1.72), (1.3, 0, 1.35), (1.72, 0, .62)), .10), .02)
    for k in range(9):
        x = -1.72 + .43 * k
        t = .62 + 1.12 * (1 - abs(x / 1.72) ** 2.2)
        v.add(v.worm([(x, 0, -1.9), (x, 0, t)], .075)).add(v.hull([(x, 0, t + .42), (x - .13, 0, t + .10), (x + .13, 0, t + .10), (x, .10, t + .10), (x, -.10, t + .10), (x, 0, t - .06)]), .01)
        if k % 2 and 0 < k < 8:
            v.add(v.meet(v.hoop((x, 0, -.42), .19, .055, 'y'), v.F * 0 + 9), .02)
    v.add(v.box((-.42, .42), (-.17, .17), (-.80, -.10), .03), .02).cut(v.rody(0, -.36, .10, -9, 9), .01).cut(v.hull([(x, y, z) for y in (-1, 1) for x, z in ((-.035, -.38), (.035, -.38), (-.07, -.68), (.07, -.68))]), .01)
    return v.mesh()


def gate_vine():
    out = [tube(np.array([(-1.9 + .55 * t + .20 * math.sin(7 * t + p), -.17 * math.cos(7 * t + p) , -1.9 + 3.0 * t) for t in L(0, 1, 60)]), L(.09, .02, 60), 8) for p in (0, 2.6)]
    out.append(tube(np.array([(-1.6 + 2.6 * t, -.16 + .30 * math.sin(14 * t) * .4, .1 + .55 * math.sin(3 * t) + .05 * math.sin(20 * t)) for t in L(0, 1, 60)]), L(.065, .012, 60), 8))
    return join(out)


def wick_head(vox=.030):
    """DB_0256: somebody's, and it makes a good dry stand (wick_wax, wick_flame)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-1.5, .9), vox)
    v.add(v.egg((0, .10, -.10), (.88, .92, .76))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.44, -.68, -.40), (.46, .1, -.40), (.32, -.70, -1.12), (.34, .05, -1.05))]), .14)
    for s in (1, -1):
        v.cut(v.egg((s * .34, -.86, -.28), (.23, .34, .22)), .05).add(v.worm(C3((s * .36, -.70, -.58), (s * .66, -.50, -.52), (s * .84, -.02, -.30)), .11), .06).add(v.worm(C3((s * .08, -.84, -.06), (s * .36, -.86, .02), (s * .70, -.54, -.10)), .09), .05)
        v.cut(v.egg((s * .07, -.90, -.62), (.06, .2, .12)), .02)
    for x in L(-.25, .25, 6):
        v.cut(v.box((x - .013, x + .013), (-9, -.55), (-1.12, -.80), .005), .01)
    return v.mesh()


def wick_wax():
    v = Mud((-1.2, 1.2), (-1.4, 1.2), (-1.4, 2.0), .030)
    v.add(v.lathe([(.40, .40), (1.48, .34), (1.56, .36)], (0, .1))).cut(v.lathe([(1.46, .24), (9, .27)], (0, .1)), .02).add(v.egg((0, .1, .60), (.66, .66, .16)), .08)
    for a, l, r in ((-1.9, .95, .105), (-1.2, .55, .09), (-2.6, .62, .09), (-.4, .7, .09), (.6, .5, .08), (2.4, .7, .09), (-1.55, .35, .08)):
        c, s = math.cos(a), math.sin(a)
        P = C3((.33 * c, .1 + .33 * s, 1.52), (.42 * c, .1 + .42 * s, .8), (.72 * c, .1 + .74 * s, .48), (.98 * c, .1 + 1.0 * s, .48 - l * .7), (.99 * c, .1 + 1.0 * s, .48 - l))
        v.add(v.worm(P, (r * .8, r, r, r, r * 1.25)), .05)
    return v.mesh()


def wick_flame():
    return join([flame((0, .1, 1.52), .17, .78, lean=.10)])


# ================================================================ on a gun
def drum_brake(vox=.028):
    """Muzzle: a slice off a pillar. Seven faces, all singing."""
    v = Mud((-.1, 2.9), (-1.1, 1.1), (-1.1, 1.1), vox)
    v.add(v.lathe([(0, .70), (.30, .70), (.36, .84), (.58, .84), (.64, .66), (2.1, .66), (2.16, .88), (2.40, .92), (2.50, .84), (2.72, .84), (2.76, .74)], axis='x'))
    v.cut(v.lathe([(-9, .47), (9, .47)], axis='x'), .01)
    return v.mesh()


def brake_heads():
    v = Mud((-1.0, 1.0), (-1.0, 1.0), (-1.0, 1.0), .024)
    for k in range(6):
        a = TAU * k / 6 + .26
        _face(v, (.60 * math.cos(a), .60 * math.sin(a), .06), a, .66)
        v.cut(v.worm([(.4 * math.cos(a), .4 * math.sin(a), -.16), (1.0 * math.cos(a), 1.0 * math.sin(a), -.18)], .075), .01)
    v.cut(v.lathe([(-9, .475), (9, .475)]))
    return at(v.mesh(), (1.36, 0, 0), (0, 90, 0))


def lancet_sight():
    """Top: the little window in the porch. Something is always just past it."""
    v = Mud((-.95, .95), (-1.15, 1.15), (-.05, 2.95), .028)
    v.add(v.box((-.80, .80), (-.50, .50), (0, .32), .05)).add(v.box((-.18, .18), (-.62, .62), (.28, .56), .04), .03)
    A = lambda w, z0, z1, t: [(0, y, z) for y, z in [(-w, z0), (-w, z1)] + [(-w + 2 * w * q, z1 + t * (1 - abs(2 * q - 1) ** 1.8)) for q in L(0, 1, 18)] + [(w, z1), (w, z0)]]
    v.add(v.worm(np.array(A(.86, .58, 1.55, 1.12)), .125), .02).add(v.worm([(0, -.86, .62), (0, .86, .62)], .12), .02)
    for s in (1, -1):
        v.add(v.worm(C3((0, s * .80, 1.62), (0, s * .52, 1.98), (0, 0, 2.02)), .05), .02).add(v.worm(C3((0, s * .80, .98), (0, s * .40, .92), (0, 0, .70)), .05), .02)
    return v.mesh()


def lancet_glass():
    v = Mud((-.12, .12), (-.95, .95), (.55, 2.75), .022)
    P = [(-.80, 1.55)] + [(-.80 + 1.60 * q, 1.55 + 1.04 * (1 - abs(2 * q - 1) ** 1.8)) for q in L(0, 1, 18)] + [(.80, 1.55)]
    v.add(v.hull([(x, y, z) for x in (-.03, .03) for y, z in P])).cut(v.hull([(x, y, z) for x in (-1, 1) for y, z in ((-.95, 1.4), (-.80, 1.62), (-.52, 1.98), (0, 2.02), (.52, 1.98), (.80, 1.62), (.95, 1.4))]))
    return v.mesh()


def lancet_mark():
    return join([tube([(0, y0, 1.42), (0, y1, 1.42)], .018, 6) for y0, y1 in ((-.62, -.14), (.14, .62))] + [tube([(0, 0, .92), (0, 0, 1.28)], .018, 6), ball((0, 0, 1.42), .038, 9)])


def side_candles():
    """Side: three, and they do not go out in the wind. Nor in water."""
    v = Mud((-1.2, 1.2), (-.05, 1.1), (-.75, .5), .028)
    v.add(v.box((-.90, .90), (0, .20), (-.30, .30), .04)).add(v.worm(C3((0, .18, -.05), (0, .50, -.30), (0, .72, -.34)), .10), .03)
    v.add(v.worm(C3((-.80, .72, -.12), (-.42, .72, -.36), (0, .72, -.34), (.42, .72, -.36), (.80, .72, -.12)), .085), .03)
    for x, z in ((-.80, -.06), (0, -.26), (.80, -.06)):
        v.add(v.lathe([(z - .05, .16), (z + .03, .27), (z + .10, .27)], (x, .72)), .02)
    return v.mesh()


def side_wax():
    return join([turned([(z, 0), (z, .16), (z + h, .15), (z + h - .04, .10), (z + h - .05, 0)], (x, .72, 0), 'z', 20) for x, z, h in ((-.80, .03, .52), (0, -.17, .92), (.80, .03, .34))])


def side_flames():
    return join([flame((x, .72, z), .11, .50, lean=.08) for x, z in ((-.80, .54), (0, .74), (.80, .36))])


def grave_spade(vox=.030):
    """Under: bring your own."""
    v = Mud((.6, 5.2), (-.75, .75), (-1.35, .1), vox)
    S2 = [(1.9, .58, .045), (2.6, .62, .040), (3.6, .60, .034), (4.3, .44, .025), (4.85, .06, .010)]
    for a, c in zip(S2, S2[1:]):
        Ya = [L(-a[1], a[1], 6), L(-c[1], c[1], 6)]
        for i in range(5):
            P = []
            for (x, w, t), yy in ((a, Ya[0]), (c, Ya[1])):
                for y in yy[i:i + 2]:
                    P += [(x, y, -.94 + .30 * (y / .62) ** 2 + q) for q in (-t, t)]
            v.add(v.hull(P), .01)
    for s in (1, -1):
        v.add(v.box((1.86, 2.05), sorted((s * .16, s * .64)), (-.80, -.58), .02), .02)
    v.add(v.worm(C3((1.0, 0, -.62), (1.9, 0, -.72), (2.6, 0, -.88)), (.20, .19, .06)), .04).cut(v.egg((3.1, .28, -.80), (.10, .10, .2)), .01)
    return v.mesh()


def spade_neck():
    v = Mud((-.1, 2.0), (-.55, .55), (-1.0, .1), .030)
    v.add(v.box((0, 1.7), (-.36, .36), (-.30, 0), .05)).add(v.rodx(0, -.60, .27, .05, 1.55, .05), .03)
    for x in (.25, .80, 1.35):
        v.add(v.rodx(0, -.60, .32, x - .06, x + .06, .02), .01)
    return v.mesh()


def coffin_mag():
    """Magazine: fifty, laid head to foot."""
    P = [(-.46, 0), (.46, 0), (.60, -.7), (.98, -1.45), (.60, -3.9), (-.60, -3.9), (-.98, -1.45), (-.60, -.7)]
    v = Mud((-1.2, 1.2), (-.8, .8), (-4.1, .1), .032)
    v.add(v.plate(P[2:], .52, .05)).add(v.box((-.72, .72), (-.44, .44), (-.8, 0), .04), .02)
    Q = [(x * .74, -2.3 + (z + 2.3) * .78) for x, z in P[2:]]
    v.add(v.plate(Q, .62, .04), .01).cut(v.box((-9, 9), (-.32, -.28), (-9, -.84)), .008).cut(v.box((-9, 9), (.28, .32), (-9, -.84)), .008)
    return v.mesh()


def mag_plate():
    v = Mud((-1.25, 1.25), (-.85, .85), (-4.0, -.8), .028)
    for s in (1, -1):
        v.add(v.box((-.30, .30), sorted((s * .58, s * .70)), (-2.05, -1.70), .02))
        for x, z in ((.40, -1.12), (-.40, -1.12), (.78, -1.5), (-.78, -1.5), (.46, -3.72), (-.46, -3.72)):
            v.add(v.egg((x, s * .53, z), (.07, .07, .07)))
        for q in (1, -1):
            v.add(v.box(sorted((q * .72, q * .92)), sorted((s * .20, s * .58)), (-2.5, -2.3), .02))
    for q in (1, -1):
        v.add(v.worm(C3((q * .86, -.30, -2.4), (q * 1.05, 0, -2.52), (q * .86, .30, -2.4)), .055), .02)
    return v.mesh()


def tiny_ghost(vox=.022):
    """He does not know."""
    v = Mud((-1.1, 1.1), (-.8, .8), (-3.3, -1.1), vox)
    v.add(v.lathe([(-2.95, .66), (-2.6, .58), (-2.1, .50), (-1.7, .46), (-1.42, .34), (-1.28, .16)], squash=.8), .02)
    for k in range(9):
        a = TAU * k / 9
        v.cut(v.egg((.64 * math.cos(a), .52 * math.sin(a), -3.02), (.13, .13, .26)), .05)
        a += TAU / 18
        v.add(v.worm(C3((.55 * math.cos(a), .44 * math.sin(a), -2.6), (.62 * math.cos(a), .50 * math.sin(a), -2.9), (.70 * math.cos(a), .56 * math.sin(a), -3.12)), (.10, .11, .04)), .05)
    for s in (1, -1):
        v.add(v.worm(C3((s * .40, .15, -1.95), (s * .74, .30, -1.80), (s * .86, .42, -2.05)), (.15, .12, .05)), .06)
        v.cut(v.egg((s * .15, .42, -1.62), (.085, .16, .125)), .02)
    v.cut(v.egg((0, .44, -1.92), (.07, .16, .11)), .02).cut(v.lathe([(-9, .50), (-2.7, .44), (-2.4, .2), (-2.38, 0)], squash=.8), .02)
    return v.mesh()


def ghost_eyes():
    return join([ball((0, .02, -1.72), .26, 16)])


def ghost_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.30)], .24, .035)])


SHEET = dict(moon_rose=(moon_rose, 'marble_ash', 0), hood_statue=(hood_statue, 'marble_moss', 0), head_drum=(head_drum, 'marble_ash', 0), burning_head=(burning_head, 'grey_bone', 0), box_ajar=(box_ajar, 'coffin_oak', 0), yard_gate=(yard_gate, 'gate_iron', 0), wick_head=(wick_head, 'grey_bone', 0))
WITH = dict(moon_rose=[('rose_panes', rose_panes, 'moon_blue')], hood_statue=[('statue_inside', statue_inside, 'cold_fire'), ('statue_foot', statue_foot, 'marble_night')], head_drum=[('drum_heads', drum_heads, 'grey_bone')], burning_head=[('head_brim', head_brim, 'old_lead'), ('head_fire', head_fire, 'cold_fire')], box_ajar=[('box_lid', box_lid, 'coffin_oak'), ('box_light', box_light, 'cold_fire'), ('box_nails', box_nails, 'gate_iron')],
            yard_gate=[('gate_vine', gate_vine, 'dead_vine')], wick_head=[('wick_wax', wick_wax, 'cold_wax'), ('wick_flame', wick_flame, 'cold_fire')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    DrumBrake=dict(tag='Seven Faces, All Singing', place='muzzle', size=2, does=dict(kick=.78, long=2.8), parts=[('drum', drum_brake, 'old_lead', 0.0), ('heads', brake_heads, 'grey_bone', 0.0)]),
    LancetSight=dict(tag='Window in the Porch', place='top', size=2, does=dict(sight=(0, 0, 1.42)), parts=[('arch', lancet_sight, 'gate_iron', 0.0), ('glass', lancet_glass, 'moon_ember', 0.0), ('mark', lancet_mark, 'moon_plain', 0.0)]),
    ThreeCandles=dict(tag='Do Not Go Out', place='side', size=2, does=dict(light=1), parts=[('arm', side_candles, 'gate_iron', 0.0), ('wax', side_wax, 'cold_wax', 0.0), ('fire', side_flames, 'cold_fire', 0.0)]),
    GraveSpade=dict(tag='Bring Your Own', place='under', size=3, does=dict(blade=95), parts=[('blade', grave_spade, 'grave_silver', 0.0), ('neck', spade_neck, 'coffin_oak', 0.0)]),
    CoffinMag=dict(tag='Head to Foot', place='magazine', size=2, does=dict(more=50), parts=[('box', coffin_mag, 'coffin_oak', 0.0), ('plate', mag_plate, 'grave_silver', 0.0)]),
    TinyGhost=dict(tag='He Does Not Know', place='charm', size=1, does={}, parts=[('sheet', tiny_ghost, 'cold_wax', 0.0), ('light', ghost_eyes, 'cold_fire', 0.0), ('chain', ghost_ring, 'gate_iron', 0.0)]))
