"""DBP 51, Deadly Ritual: its own fittings: what is on the altar, and what lives behind it. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _snake(v, P, r, up=(0, -1, 0)):
    """A snake along P, tail first, r thick, its head at the end; up: which way the top of the head looks."""
    P = np.asarray(P, float)
    t = L(0, 1, len(P))
    v.add(v.worm(P, np.interp(t, [0, .25, .7, .92, 1], [r * .15, r * .85, r, r * .72, r * .62])), .02)
    d = P[-1] - P[-4]
    d = d / np.linalg.norm(d)
    u = np.asarray(up, float)
    u = u - d * u.dot(d)
    u = u / np.linalg.norm(u)
    s = np.cross(d, u)
    p = lambda f, w, h: tuple(P[-1] + r * (d * f + s * w + u * h))
    v.add(v.hull([p(f, q * w, h) for q in (1, -1) for f, w, h in ((-.2, .7, .45), (-.2, .7, -.5), (.9, 1.55, .15), (.9, 1.5, -.35), (1.3, .9, .75), (2.9, .75, .20), (2.9, .75, -.30), (3.2, .35, -.05))]), .03)
    v.cut(v.hull([p(f, q * w, h) for q in (1, -1) for f, w, h in ((1.3, 2.2, -.16), (3.6, 2.2, -.05), (3.6, 2.2, -.17), (1.3, 2.2, -.22))]), .008)
    for q in (1, -1):
        v.add(v.worm([p(1.55, q * .95, .42), p(1.75, q * .95, .42)], r * .26), .01).cut(v.worm([p(2.75, q * .35, .2), p(2.75, q * .35, .6)], r * .10), .005)
    return v


def _wave_blade(v, p0, d, n, l, w, t, waves=3.0, amp=.10, k=40):
    """A wriggling blade from p0 along d, n across it: l long, w half wide, t half thick."""
    p0, d, n = (np.asarray(q, float) for q in (p0, d, n))
    s = np.cross(d, n)
    A = lambda q: p0 + d * l * q + n * amp * math.sin(TAU * waves * q) * (1 - .55 * q)
    for i in range(k):
        a, b2 = i / k, (i + 1) / k
        P = []
        for q in (a, b2):
            h, e = w * max(.02, (1 - q) ** .5), t * max(.15, 1 - q * .7)
            P += [A(q) + n * h, A(q) - n * h, A(q) + s * e, A(q) - s * e]
        v.add(v.hull([tuple(x) for x in P]), .008)
    return v


def rite_knife(vox=.028):
    """CRED03, stood in its block (knife_hilt, knife_block)."""
    v = Mud((-.7, .7), (-.3, .3), (-1.3, 1.75), vox)
    _wave_blade(v, (0, 0, 1.0), (0, 0, -1), (1, 0, 0), 2.25, .30, .085, 3.0, .15)
    return v.mesh()


def knife_hilt():
    v = Mud((-1.0, 1.0), (-.6, .6), (.7, 2.4), .028)
    v.add(v.hull([(-.92, 0, 1.16), (.92, 0, 1.16), (0, -.17, 1.08), (0, .17, 1.08), (0, 0, .82), (0, 0, 1.28), (-.5, 0, .98), (.5, 0, .98)]), .02)
    v.add(v.worm(C3((0, 0, 1.2), (.03, 0, 1.6), (-.04, 0, 2.0)), (.18, .22, .16)), .04)
    for k in range(5):
        z = 1.34 + .13 * k
        v.add(v.meet(v.hoop((.02 * math.sin(k), 0, z), .20, .045, 'z'), v.F * 0 + 9), .01)
    v.add(v.egg((-.03, 0, 2.12), (.24, .22, .20)), .04)
    for s in (1, -1):
        v.add(v.egg((s * .82, 0, 1.17), (.13, .12, .13)), .03)
    return v.mesh()


def knife_block():
    v = Mud((-1.5, 1.5), (-1.2, 1.2), (-2.2, .0), .034)
    v.add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((1.3, 1.0, -2.05), (1.3, 1.0, -1.75), (.80, .66, -.55), (.62, .50, -.35))])).cut(v.box((-.45, .45), (-.13, .13), (-1.4, 9), .03), .02)
    for s in (1, -1):
        v.cut(v.egg((s * .42, -.86, -1.0), (.17, .16, .14)), .03)
    v.cut(v.box((-.50, .50), (-9, -.84), (-1.60, -1.38), .03), .02)
    return rough(v, 5, .026).mesh()


def temple_grin(vox=.034):
    """DBX_0067: over the door (grin_teeth, grin_eyes, grin_paint)."""
    v = Mud((-2.0, 2.0), (-1.2, .8), (-1.9, 2.0), vox)
    v.add(v.egg((0, .15, .10), (1.42, .72, 1.40)))
    for s in (1, -1):
        v.add(v.egg((s * .62, -.42, .52), (.46, .34, .42)), .08).cut(v.egg((s * .62, -.78, .50), (.27, .24, .24)), .04)
        v.add(v.worm(C3((s * .10, -.62, .82), (s * .52, -.74, 1.10), (s * 1.02, -.52, .98), (s * 1.44, -.20, 1.44)), (.16, .19, .17, .04)), .06)
        v.add(v.worm(C3((s * 1.20, -.05, .30), (s * 1.72, .05, .16), (s * 1.74, .05, -.42), (s * 1.34, .0, -.52)), .13), .05).add(v.egg((s * .74, -.46, -.10), (.34, .26, .24)), .10)
        v.add(v.egg((s * .22, -.86, .04), (.18, .15, .14)), .06).cut(v.egg((s * .20, -1.04, -.02), (.07, .09, .06)), .02)
    v.add(v.egg((0, -.80, .16), (.19, .24, .28)), .08)
    v.cut(v.hull([(x, y, z) for y in (-1.4, -.16) for x, z in ((-1.02, -.36), (0, -.28), (1.02, -.36), (.90, -1.05), (0, -1.24), (-.90, -1.05))]), .06)
    v.add(v.worm(C3((-1.02, -.44, -.30), (0, -.66, -.22), (1.02, -.44, -.30)), .10), .04).add(v.worm(C3((-.92, -.40, -1.10), (0, -.60, -1.32), (.92, -.40, -1.10)), .12), .05)
    for k in range(5):
        a = math.radians(50 + 20 * k)
        v.add(v.hull([(1.18 * math.cos(a) + q * math.sin(a) * .20, y, .30 + 1.15 * math.sin(a) - q * math.cos(a) * .20) for q in (1, -1) for y in (-.05, .28)] + [(1.72 * math.cos(a), .15, .30 + 1.62 * math.sin(a))]), .04)
    return rough(v, 7, .016).mesh()


def grin_teeth():
    v = Mud((-1.2, 1.2), (-.95, .0), (-1.4, -.1), .026)
    for k in range(7):
        x = -.78 + .26 * k
        big = k in (1, 5)
        v.add(v.worm([(x, -.40 - .12 * math.cos(x), -.28), (x, -.50 - .14 * math.cos(x), -.94 if big else -.66)], (.12, .02)))
        if k < 6:
            v.add(v.worm([(x + .13, -.40 - .10 * math.cos(x), -1.18), (x + .13, -.46 - .12 * math.cos(x), -.86)], (.11, .025)))
    return v.mesh()


def grin_eyes():
    return balls([(s * .62, -.62, .50) for s in (1, -1)], .19, 18)


def snake_stones(vox=.034):
    """S2 (stones_red, stones_black)."""
    v = Mud((-2.0, 2.0), (-.75, .75), (-1.8, 1.8), vox)
    for x0, x1, z0, z1, y in ((-1.8, -.62, .30, 1.6, -.40), (-.38, .72, .52, 1.6, -.48), (.96, 1.8, .10, 1.6, -.38), (-1.8, -1.0, -1.0, .06, -.46), (-.76, .56, -.66, .28, -.42), (.80, 1.8, -1.6, -.14, -.48), (-1.8, -.20, -1.6, -1.24, -.40), (.04, .56, -1.6, -.90, -.44)):
        v.add(v.box((x0, x1), (y, .5), (z0, z1), .15))
    v.add(v.box((-1.76, 1.76), (.10, .5), (-1.56, 1.56), .02))
    return rough(v, 3, .038).mesh()


def stones_red():
    v = Mud((-2.0, 2.0), (-1.0, .4), (-1.9, 1.9), .030)
    _snake(v, C3((-1.75, -.10, .18), (-.95, -.14, .18), (-.52, -.14, .60), (-.50, -.14, 1.25), (-.10, -.40, 1.55), (.40, -.62, 1.10), (.30, -.72, .70)), .165)
    _snake(v, C3((1.75, -.10, -.02), (1.0, -.14, .02), (.70, -.16, -.40), (.68, -.16, -.76), (.0, -.18, -.80), (-.60, -.22, -.94), (-1.05, -.54, -1.04), (-1.35, -.68, -.80)), .15)
    return v.mesh()


def stones_black():
    v = Mud((-2.0, 2.0), (-1.0, .4), (-1.9, 1.9), .030)
    _snake(v, C3((.70, -.10, -1.7), (.68, -.12, -1.0), (.74, -.16, -.30), (.84, -.16, .32), (.86, -.18, .90), (1.05, -.46, 1.30), (1.40, -.62, 1.10)), .14)
    return v.mesh()


def feed_bowl(vox=.034):
    """The stone in the middle of the floor (bowl_full, bowl_ring)."""
    v = Mud((-1.9, 1.9), (-1.9, 1.9), (-1.6, .85), vox)
    v.add(v.lathe([(-1.45, 1.25), (-1.10, 1.25), (-.95, .80), (-.55, .72), (-.20, 1.25), (.30, 1.62), (.62, 1.62)])).cut(v.lathe([(.05, .60), (.25, 1.12), (.45, 1.30), (9, 1.30)]), .04)
    for k in range(6):
        a = TAU * k / 6
        c, s = math.cos(a), math.sin(a)
        v.add(v.egg((1.34 * c, 1.34 * s, -.10), (.30, .30, .34)), .08).cut(v.worm([(1.62 * c - .11 * s, 1.62 * s + .11 * c, .0), (1.70 * c - .11 * s, 1.70 * s + .11 * c, .0)], .06), .02).cut(v.worm([(1.62 * c + .11 * s, 1.62 * s - .11 * c, .0), (1.70 * c + .11 * s, 1.70 * s - .11 * c, .0)], .06), .02).cut(v.worm([(1.58 * c - .10 * s, 1.58 * s + .10 * c, -.22), (1.58 * c + .10 * s, 1.58 * s - .10 * c, -.22)], .05), .02)
    v.cut(v.hull([(x, y, z) for x in (-.14, .14) for y, z in ((-2, .30), (-1.0, .40), (-2, 1), (-1.0, 1))]), .04)
    return rough(v, 11, .020).mesh()


def bowl_full():
    v = Mud((-1.4, 1.4), (-1.95, 1.4), (-1.2, .60), .030)
    v.add(v.lathe([(.28, 1.05), (.44, 1.28)])).add(v.worm(C3((0, -1.0, .40), (0, -1.55, .36), (0, -1.72, .10), (.02, -1.68, -.45)), (.10, .11, .09, .07)), .06).add(v.egg((.02, -1.67, -.56), (.085, .085, .13)), .03)
    return v.mesh()


def bowl_ring():
    return bush([(.60, 1.30), (.70, 1.32), (.72, 1.48), (.70, 1.64), (.60, 1.66)], axis='z', n=64)


def wall_torch(vox=.030):
    """BLODRIP1 (torch_rope, torch_flame)."""
    v = Mud((-.8, .8), (-1.3, .7), (-2.1, 1.0), vox)
    v.add(v.worm([(0, .10, -1.95), (0, -.55, .55)], (.12, .17)))
    for k in range(6):
        a = TAU * k / 6
        v.add(v.worm(C3((.15 * math.cos(a), -.50 + .15 * math.sin(a), .35), (.36 * math.cos(a), -.60 + .36 * math.sin(a), .62), (.40 * math.cos(a), -.66 + .40 * math.sin(a), .95)), (.05, .055, .03)), .02)
    v.add(v.meet(v.hoop((0, -.62, .66), .37, .05, 'z'), v.F * 0 + 9), .01)
    v.add(v.box((-.42, .42), (.28, .50), (-1.75, -.45), .06)).add(v.box((-.20, .20), (-.35, .35), (-1.20, -.98), .04), .03).cut(v.egg((0, .30, -.62), (.08, .5, .08)), .01)
    return rough(v, 9, .010).mesh()


def torch_rope():
    out = []
    for k in range(6):
        z = -.10 + .075 * k
        y = -.55 + .65 * (.55 - z) / 2.5
        out.append(tube([(.20 * math.cos(a), y + .20 * math.sin(a), z) for a in L(0, TAU, 22, endpoint=False)], .045, 7, close=True))
    return join(out + [ball((0, -.62, .70), .33, 16)])


def torch_flame():
    v = Mud((-.8, .8), (-1.4, .2), (.5, 2.6), .030)
    v.add(v.egg((0, -.62, .98), (.38, .38, .34)))
    for x, y, t, l in ((0, -.62, .06, 1.42), (-.20, -.58, -.24, .92), (.20, -.70, .24, 1.05), (.02, -.86, -.05, .80), (.05, -.42, .10, .85)):
        v.add(v.worm(C3((x, y, .9), (x + t * .5 + .07, y, .9 + l * .35), (x + t * .5 - .08, y, .9 + l * .7), (x + t, y, .9 + l)), (.24, .20, .11, .012)), .08)
    return v.mesh()


def small_god(vox=.030):
    """DBX_0028: he is not on the list. Leave something anyway (god_eyes, god_bowl)."""
    v = Mud((-1.3, 1.3), (-1.2, 1.0), (-2.1, 2.1), vox)
    v.add(v.box((-.98, .98), (-.80, .75), (-2.0, -1.66), .06)).add(v.egg((0, .05, -.85), (.80, .62, .92)), .05)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.74, -.52, -.05), (.74, .5, -.05), (.86, -.60, .95), (.86, .5, .95), (.56, -.45, 1.30), (.56, .4, 1.30))]), .10)
    for s in (1, -1):
        v.add(v.worm(C3((s * .72, -.05, -.30), (s * 1.06, -.25, -.85), (s * .62, -.72, -1.02), (s * .30, -.86, -.82)), (.21, .19, .16, .12)), .06).add(v.egg((s * .62, -.52, -1.45), (.34, .42, .28)), .06)
        v.cut(v.egg((s * .40, -.70, .52), (.28, .24, .19)), .03).add(v.worm(C3((s * .06, -.66, .74), (s * .42, -.70, .92), (s * .84, -.50, .74)), .10), .05)
        v.add(v.egg((s * .92, -.05, .42), (.14, .24, .30)), .04).cut(v.egg((s * 1.02, -.12, .28), (.2, .07, .09)), .02)
    v.add(v.hull([(-.10, -.62, .60), (.10, -.62, .60), (-.20, -.82, .24), (.20, -.82, .24), (0, -.40, .30)]), .05).cut(v.box((-.52, .52), (-9, -.44), (-.02, .15), .03), .03)
    for k in range(4):
        v.add(v.box((-.44 + .235 * k, -.27 + .235 * k), (-.60, -.35), (-.01, .14), .02), .01)
    for k, a in enumerate((60, 78, 102, 120)):
        t = math.radians(a)
        v.add(v.hull([(.95 * math.cos(t) * 1.2 + q * .13, y, 1.18) for q in (1, -1) for y in (-.25, .25)] + [(1.5 * math.cos(t) * 1.1, 0, 1.18 + .72 * math.sin(t))]), .04)
    return rough(v, 13, .012).mesh()


def god_eyes():
    return balls([(s * .40, -.56, .52) for s in (1, -1)], .135, 16)


def god_bowl():
    return join([turned([(-.98, 0), (-.96, .16), (-.80, .36), (-.70, .40), (-.70, .34), (-.80, .28), (-.80, 0)], (0, -.98, .05), 'z', 32), ball((0, -.98, -.72), .13, 12), ball((.15, -1.04, -.71), .09, 10)])


def fly_cage(vox=.030):
    """Somebody has to catch them (cage_ties, cage_flies)."""
    out = []
    for k in range(9):
        a = TAU * k / 9
        c, s = math.cos(a), math.sin(a)
        out.append(tube(C3((.72 * c, .72 * s, -1.35), (1.05 * c, 1.05 * s, -.4), (.95 * c, .95 * s, .55), (.22 * c, .22 * s, 1.35)), .075, 10))
    out += [turned([(-1.52, 0), (-1.52, .86), (-1.30, .86), (-1.29, 0)], (0, 0, 0), 'z', 40), turned([(1.20, 0), (1.20, .34), (1.42, .30), (1.50, 0)], (0, 0, 0), 'z', 32), at(ring(.20, .05), (0, 0, 1.68))]
    return join(out)


def cage_ties():
    out = []
    for z, r in ((-.95, .92), (-.05, 1.06), (.72, .84)):
        for q in (-.05, .05):
            out.append(tube([(r * math.cos(a), r * math.sin(a), z + q) for a in L(0, TAU, 44, endpoint=False)], .045, 7, close=True))
    return join(out)


def cage_flies():
    rng = np.random.default_rng(36)
    P = [(.55 * math.cos(a) * r, .55 * math.sin(a) * r, z) for a, r, z in zip(rng.uniform(0, TAU, 15), rng.uniform(.3, 1.2, 15), L(-1.0, .7, 15))]
    return join([ball(p, q, 12) for p, q in zip(P, rng.uniform(.07, .15, 15))])


# ================================================================ on a gun
def snake_brake(vox=.028):
    """Muzzle: two of them, wrapped round it. They face forward."""
    v = Mud((-.1, 3.9), (-1.2, 1.2), (-1.2, 1.2), vox)
    for q in (0, math.pi):
        t = L(0, 1, 70)
        P = np.c_[.25 + 2.7 * t, (.74 + .05 * t) * np.cos(q + 9.5 * t), (.74 + .05 * t) * np.sin(q + 9.5 * t)]
        a = q + 9.5
        P = np.r_[P, [(3.12, .84 * math.cos(a + .25), .84 * math.sin(a + .25)), (3.24, .86 * math.cos(a + .32), .86 * math.sin(a + .32))]]
        _snake(v, P, .17, (0, math.cos(a + .32), math.sin(a + .32)))
    return v.cut(v.lathe([(-9, .50), (9, .50)], axis='x')).mesh()


def brake_core():
    return bush([(0, .47), (0, .74), (.22, .74), (.26, .60), (3.2, .60), (3.26, .66), (3.5, .66), (3.5, .47)], n=56)


def ring_sight():
    """Top: a ring of the old green. It was on a finger. The finger was that size."""
    v = Mud((-.95, .95), (-1.2, 1.2), (-.05, 2.75), .028)
    v.add(v.rodx(0, 1.50, 1.06, -.26, .26, .16)).cut(v.rodx(0, 1.50, .74, -9, 9), .06)
    for k in range(10):
        a = TAU * k / 10
        v.cut(v.worm([(-.4, 1.08 * math.cos(a), 1.50 + 1.08 * math.sin(a)), (.4, 1.08 * math.cos(a), 1.50 + 1.08 * math.sin(a))], .06), .03)
    return v.mesh()


def sight_claws():
    v = Mud((-.95, .95), (-1.3, 1.3), (-.05, 2.0), .028)
    v.add(v.box((-.80, .80), (-.50, .50), (0, .30), .05)).add(v.box((-.36, .36), (-.42, .42), (.2, .52), .05), .04)
    for s in (1, -1):
        for x in (-.32, .32):
            v.add(v.worm(C3((x * .8, s * .30, .35), (x, s * .86, .55), (x, s * 1.12, 1.10), (x * .55, s * .98, 1.52)), (.12, .10, .08, .03)), .03)
    return v.mesh()


def ring_mark():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .020, 6)
    return join([P(*[(s * y, z) for y, z in ((.70, 1.50), (.52, 1.56), (.36, 1.44), (.20, 1.50))]) for s in (1, -1)] + [P((0, .80), (.06, .98), (-.06, 1.12), (0, 1.28)), ball((0, 0, 1.50), .038, 9)])


def side_grip():
    """Side: a torch, tied on. It burns forward, whichever way that is."""
    v = Mud((-1.2, 1.2), (-.05, .75), (-.45, .45), .030)
    v.add(v.box((-.90, .90), (0, .20), (-.30, .30), .04))
    for x in (-.55, .15):
        v.add(v.box((x - .12, x + .12), (.1, .62), (-.20, .20), .05), .03)
    return v.mesh()


def _straight(what):
    """The wall torch again, without the wall: along x, burning at +x."""
    if what == 'stick':
        out = [tube([(-1.5, .62, 0), (.55, .62, 0)], [.13, .17], 12)]
        for k in range(6):
            a = TAU * k / 6
            out.append(tube(C3((.35, .62 + .15 * math.cos(a), .15 * math.sin(a)), (.68, .62 + .33 * math.cos(a), .33 * math.sin(a)), (1.05, .62 + .36 * math.cos(a), .36 * math.sin(a))), .042, 8))
        out.append(at(ring(.34, .045), (.76, .62, 0), (0, 0, 90)))
        return join(out)
    if what == 'rope':
        return join([tube([(x, .62 + .20 * math.cos(a), .20 * math.sin(a)) for a in L(0, TAU, 22, endpoint=False)], .045, 7, close=True) for x in (-.68, -.60, -.52, .02, .10, .18, .26)] + [ball((.80, .62, 0), .29, 16)])
    v = Mud((.6, 2.5), (-.1, 1.4), (-.7, .9), .030)
    v.add(v.egg((1.05, .62, 0), (.32, .33, .33)))
    for y, z, t, l in ((0, 0, .22, 1.20), (-.18, .0, .06, .78), (.18, -.05, .10, .85), (0, .2, .34, .75), (0, -.2, -.02, .70)):
        v.add(v.worm(C3((.95, .62 + y, z), (.95 + l * .4, .62 + y * 1.1, z + t * .2), (.95 + l * .7, .62 + y, z + t * .55), (.95 + l, .62 + y, z + t)), (.21, .17, .10, .012)), .07)
    return v.mesh()


def side_stick():
    return _straight('stick')


def side_rope():
    return _straight('rope')


def side_flame():
    return _straight('flame')


def wave_knife(vox=.028):
    """Under: it has been told what it is for."""
    v = Mud((.9, 5.1), (-.25, .25), (-1.45, -.1), vox)
    return _wave_blade(v, (1.35, 0, -.74), (1, 0, 0), (0, 0, 1), 3.5, .36, .10, 3.0, .15).mesh()


def wave_guard():
    v = Mud((-.1, 2.0), (-.6, .6), (-1.75, .1), .030)
    v.add(v.box((0, 1.2), (-.36, .36), (-.34, 0), .05)).add(v.box((.1, 1.1), (-.22, .22), (-1.0, -.2), .08), .04)
    v.add(v.hull([(1.36, 0, -.02), (1.36, 0, -1.50), (1.20, -.20, -.74), (1.20, .20, -.74), (1.62, 0, -.74), (1.10, 0, -.74), (1.52, 0, -.35), (1.52, 0, -1.15)]), .03)
    for z in (-.04, -1.48):
        v.add(v.egg((1.35, 0, z), (.12, .12, .12)), .03)
    return v.mesh()


def god_mag():
    """Magazine: three small gods, one on the other. The bottom one has not complained yet."""
    v = Mud((-1.05, 1.05), (-1.0, 1.0), (-4.1, .1), .030)
    v.add(v.box((-.74, .74), (-.44, .44), (-.6, 0), .05))
    for k in range(3):
        z = -1.10 - 1.12 * k
        v.add(v.box((-.84, .84), (-.52, .52), (z - .50, z + .52), .16), .02).cut(v.box((-9, 9), (-9, 9), (z - .575, z - .535)), .01) if k < 2 else v.add(v.box((-.84, .84), (-.52, .52), (z - .50, z + .52), .16), .02)
        for s in (1, -1):
            v.cut(v.egg((s * .36, .56, z + .16), (.22, .16, .13)), .02).add(v.worm(C3((s * .06, .54, z + .28), (s * .38, .58, z + .40), (s * .72, .48, z + .28)), .07), .03).add(v.egg((s * .86, .0, z + .02), (.10, .20, .24)), .03)
        v.add(v.hull([(-.08, .50, z + .18), (.08, .50, z + .18), (-.15, .66, z - .06), (.15, .66, z - .06), (0, .40, z)]), .04).cut(v.box((-.42, .42), (.44, 9), (z - .34, z - .18), .02), .02)
        for q in range(4):
            v.add(v.box((-.36 + .19 * q, -.21 + .19 * q), (.40, .54), (z - .33, z - .19), .02))
    return v.mesh()


def gmag_eyes():
    return balls([(s * .36, .49, -1.10 - 1.12 * k + .16) for k in range(3) for s in (1, -1)], .10, 12)


def tiny_grin():
    """Guess who."""
    return _hang(temple_grin())


_hang = lambda p: at(p, (.05, 0, -1.92), (0, 6, 180), scale=.42)


def tiny_teeth():
    return _hang(grin_teeth())


def tiny_eyes():
    return _hang(grin_eyes())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.02, 0, -1.18)], .26, .035)])


SHEET = dict(rite_knife=(rite_knife, 'wave_steel', 0), temple_grin=(temple_grin, 'jade_wall', 0), snake_stones=(snake_stones, 'river_grey', 0), feed_bowl=(feed_bowl, 'river_brown', 0), wall_torch=(wall_torch, 'temple_teak', 0), small_god=(small_god, 'jade_deep', 0), fly_cage=(fly_cage, 'temple_teak', 0))
WITH = dict(fly_cage=[('cage_ties', cage_ties, 'sago_rope'), ('cage_flies', cage_flies, 'fly_green')], rite_knife=[('knife_hilt', knife_hilt, 'hammer_gold'), ('knife_block', knife_block, 'jade_deep')], temple_grin=[('grin_teeth', grin_teeth, 'lashed_log'), ('grin_eyes', grin_eyes, 'fly_orange')], snake_stones=[('stones_red', stones_red, 'snake_red'), ('stones_black', stones_black, 'snake_black')], feed_bowl=[('bowl_full', bowl_full, 'altar_blood'), ('bowl_ring', bowl_ring, 'hammer_gold')],
            wall_torch=[('torch_rope', torch_rope, 'sago_rope'), ('torch_flame', torch_flame, 'torch_fire')], small_god=[('god_eyes', god_eyes, 'fly_teal'), ('god_bowl', god_bowl, 'hammer_gold')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    SnakeBrake=dict(tag='They Face Forward', place='muzzle', size=2, does=dict(hurt=1.12, kick=.88, long=3.5), parts=[('snakes', snake_brake, 'snake_red', 0.0), ('core', brake_core, 'temple_teak', 0.0)]),
    RingSight=dict(tag='The Finger Was That Size', place='top', size=2, does=dict(sight=(0, 0, 1.50)), parts=[('ring', ring_sight, 'jade_wall', 0.0), ('claws', sight_claws, 'hammer_gold', 0.0), ('mark', ring_mark, 'fly_orange', 0.0)]),
    TiedTorch=dict(tag='Burns Forward', place='side', size=2, does=dict(light=1), parts=[('plate', side_grip, 'temple_teak', 0.0), ('stick', side_stick, 'temple_teak', 0.0), ('rope', side_rope, 'sago_rope', 0.0), ('fire', side_flame, 'torch_fire', 0.0)]),
    RiteKnife=dict(tag='Knows What It Is For', place='under', size=3, does=dict(blade=105), parts=[('blade', wave_knife, 'wave_steel', 0.0), ('guard', wave_guard, 'hammer_gold', 0.0)]),
    GodMag=dict(tag='Three Small Gods', place='magazine', size=2, does=dict(more=45), parts=[('gods', god_mag, 'jade_deep', 0.0), ('eyes', gmag_eyes, 'fly_teal', 0.0)]),
    TinyGrin=dict(tag='Guess Who', place='charm', size=1, does={}, parts=[('mask', tiny_grin, 'jade_wall', 0.0), ('teeth', tiny_teeth, 'lashed_log', 0.0), ('eyes', tiny_eyes, 'fly_orange', 0.0), ('chain', tiny_ring, 'hammer_gold', 0.0)]))
