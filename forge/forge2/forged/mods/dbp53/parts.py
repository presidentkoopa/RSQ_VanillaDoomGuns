"""DBP 53, Plutonian Sunrise: its own fittings: what the army left in the leaves. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _leaf3(v, c, r, d, n, t=.022):
    """A leaf in clay: at c, r its size, d the way it points, n its face."""
    c, d, n = (np.asarray(q, float) for q in (c, d, n))
    d = d / np.linalg.norm(d)
    n = n - d * n.dot(d)
    n = n / np.linalg.norm(n)
    s = np.cross(d, n)
    for a, q, w in ((0, 1.0, .24), (56, .80, .20), (-56, .80, .20), (108, .74, .17), (-108, .74, .17)):
        u = d * math.cos(math.radians(a)) + s * math.sin(math.radians(a))
        e = np.cross(u, n)
        v.add(v.hull([tuple(c + n * h * t + p) for h in (1, -1) for p in (-u * .06 * r, u * q * r - n * .10 * r, u * q * .5 * r + e * w * r, u * q * .5 * r - e * w * r)]), .008)
    return v.add(v.worm([tuple(c), tuple(c - d * r * .75 + n * .08 * r)], t * 1.2), .01)


def pine_crate(vox=.034):
    """0040 (crate_iron, crate_warm)."""
    v = Mud((-1.8, 1.8), (-1.5, 1.5), (-1.3, 1.3), vox)
    v.add(v.box((-1.5, 1.5), (-1.1, 1.1), (-1.0, .72), .03)).cut(v.box((-1.32, 1.32), (-.92, .92), (-.80, 9), .02), .01)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.24, s * 1.60)), (-1.24, -1.04), (-1.08, .80), .03)).add(v.box((-1.60, 1.60), (-1.22, -1.04), sorted((s * .74 - .14 - .12, s * .74 + .14 - .12)), .03))
        v.add(v.box(sorted((s * 1.48, s * 1.62)), (-1.16, 1.16), (.40, .80), .03)).add(v.box(sorted((s * 1.48, s * 1.62)), (-1.16, 1.16), (-1.08, -.70), .03))
    for k in range(4):
        x = -.98 + .56 * k
        v.add(v.hull([(x + a, y, z) for y in (-1.17, -1.05) for a, z in ((0, -.72), (.26, -.72), (.60, .46), (.34, .46))]), .01)
    return rough(v, 5, .008).mesh()


def crate_iron():
    v = Mud((-1.9, 1.9), (-1.4, 1.4), (-1.3, 1.1), .030)
    for s in (1, -1):
        for z in (-1.0, .72):
            v.add(v.box(sorted((s * 1.30, s * 1.66)), (-1.29, -1.20), (z - .14, z + .14), .02)).add(v.egg((s * 1.42, -1.30, z), (.05, .05, .05))).add(v.egg((s * 1.56, -1.30, z), (.05, .05, .05)))
        v.add(v.worm(C3((s * 1.62, -.40, .0), (s * 1.80, -.34, -.18), (s * 1.80, .34, -.18), (s * 1.62, .40, .0)), .07), .02)
    return v.mesh()


def crate_warm():
    v = Mud((-1.4, 1.4), (-1.0, 1.0), (-.4, 1.1), .034)
    for i in range(5):
        for j in range(3):
            x, y = -1.04 + .52 * i, -.60 + .60 * j
            v.add(v.lathe([(-.2, .20), (.56, .20), (.62, .14), (.80, .10), (.96, .0)], (x, y)), .01)
    return v.mesh()


def truck_nose(vox=.036):
    """DBX_0127: just the front of it. It had followed us as far as the gate (nose_glass, nose_lamps, nose_tyres)."""
    v = Mud((-2.0, 2.0), (-1.5, 1.3), (-1.8, 1.9), vox)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.55, -.50, .20), (1.55, 1.1, .20), (1.40, -.10, 1.55), (1.40, 1.1, 1.60), (1.55, -.5, -.2), (1.55, 1.1, -.2))]), .05).add(v.box((-1.50, 1.50), (-1.05, 1.1), (-.95, .30), .12), .06)
    v.cut(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.28, -1.5, .46), (1.28, .14, .46), (1.18, -1.5, 1.34), (1.18, .3, 1.34))]), .03).add(v.hull([(s * .05, y, z) for s in (1, -1) for y, z in ((-.52, .40), (-.30, .40), (-.18, 1.42), (.0, 1.42))]))
    v.cut(v.box((-.72, .72), (-9, -.90), (-.72, .10), .06), .02)
    for k in range(6):
        v.add(v.box((-.70, .70), (-1.06, -.80), (-.66 + .13 * k, -.60 + .13 * k), .015))
    for s in (1, -1):
        v.add(v.rody(s * 1.12, -.22, .32, -1.18, -.8, .05), .03).cut(v.rody(s * 1.12, -.22, .24, -9, -1.02), .02)
        v.add(v.worm(C3((s * 1.48, -.30, .90), (s * 1.82, -.55, .92), (s * 1.84, -.56, .60)), .045), .02).add(v.box(sorted((s * 1.70, s * 1.96)), (-.62, -.54), (.62, 1.14), .04), .02)
    v.add(v.box((-1.74, 1.74), (-1.30, -1.0), (-1.16, -.84), .05), .02).add(v.box((-.50, .50), (-1.34, -1.24), (-1.12, -.88), .02))
    return rough(v, 9, .012).mesh()


def nose_glass():
    v = Mud((-1.4, 1.4), (-.7, .7), (.3, 1.5), .032)
    return v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.30, -.20, .42), (1.30, .10, .42), (1.20, .10, 1.38), (1.20, .3, 1.38))])).mesh()


def nose_lamps():
    return join([turned([(-1.14, 0), (-1.12, .12), (-1.05, .22), (-1.0, .24), (-1.0, 0)], (s * 1.12, 0, -.22), 'y', 32) for s in (1, -1)])


def nose_tyres():
    v = Mud((-1.9, 1.9), (-1.2, 1.3), (-1.8, -.3), .034)
    for s in (1, -1):
        v.add(v.rodx(.15, -1.0, .72, *sorted((s * 1.0, s * 1.46)), .10))
        for k in range(20):
            a = TAU * k / 20
            v.cut(v.box(sorted((s * .9, s * 1.6)), (.15 + .74 * math.cos(a) - .035, .15 + .74 * math.cos(a) + .035), (-1.0 + .74 * math.sin(a) - .06, -1.0 + .74 * math.sin(a) + .06)), .02)
    return v.mesh()


def last_tree(vox=.034):
    """DBX_0135 (tree_leaves)."""
    v = Mud((-2.0, 2.0), (-1.4, 1.4), (-2.1, 2.1), vox)
    global _TIPS
    rng, _TIPS = np.random.default_rng(11), []

    def grow(p, d, n, r, l):
        P = [p]
        for _ in range(3):
            d = d + rng.normal(0, .14, 3)
            d = d / np.linalg.norm(d)
            p = p + d * l
            P.append(p)
        v.add(v.worm(np.array(P), L(r, r * .72, 4)), .05)
        if n:
            for s in (1, -1):
                e = d + np.array((s * rng.uniform(.4, .8), rng.uniform(-.55, .55), .05))
                grow(p, e / np.linalg.norm(e), n - 1, r * .66, l * .82)
        else:
            _TIPS.append((p, d))
    grow(np.array((0, 0, -1.7)), np.array((0, 0, 1.0)), 3, .30, .40)
    for a in (0, 1.3, 2.4, 3.6, 5.0):
        v.add(v.worm(C3((.15 * math.cos(a), .15 * math.sin(a), -1.5), (.5 * math.cos(a), .5 * math.sin(a), -1.84), (.95 * math.cos(a), .95 * math.sin(a), -1.98)), (.20, .13, .04)), .08)
    v.cut(v.egg((.02, -.30, -.95), (.10, .16, .17)), .05)
    return v.mesh()


def tree_leaves():
    last_tree()
    rng = np.random.default_rng(4)
    v = Mud((-2.4, 2.4), (-1.8, 1.8), (-2.2, 2.4), .036)
    for p, d in _TIPS:
        for _ in range(3):
            c = np.clip(p + rng.normal(0, .20, 3), (-1.9, -1.3, -1.8), (1.9, 1.3, 1.9))
            _leaf3(v, c, rng.uniform(.30, .42), rng.normal(0, 1, 3) + (0, 0, -.5), rng.normal(0, .5, 3) + (0, -1, .2), .030)
    for c in ((.8, -.7, -2.0), (-.9, -.4, -2.0), (.1, -1.0, -2.0)):
        _leaf3(v, c, .40, (rng.normal(), rng.normal(), .02), (0, -.3, 1), .030)
    return v.mesh()


def skull_plank(vox=.032):
    """KEENA0 (plank_wood, plank_bolts)."""
    v = Mud((-1.3, 1.3), (-1.2, .3), (-1.5, 1.4), vox)
    v.add(v.egg((0, -.15, .40), (.88, .62, .80))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.50, -.62, .0), (.56, .1, .0), (.42, -.60, -1.08), (.46, .1, -1.08))]), .14)
    for s in (1, -1):
        v.cut(v.hull([(s * x, y, z) for y in (-1.2, -.34) for x, z in ((.14, .16), (.40, .32), (.68, .20), (.62, -.10), (.26, -.14))]), .05).add(v.worm(C3((s * .10, -.72, .40), (s * .42, -.76, .52), (s * .78, -.44, .36)), .10), .06).add(v.egg((s * .62, -.42, -.22), (.17, .16, .13)), .07)
    v.cut(v.hull([(x, y, z) for y in (-1.2, -.5) for x, z in ((0, -.02), (.13, -.34), (-.13, -.34))]), .02).cut(v.box((-.44, .44), (-9, -.54), (-.76, -.72), .01), .01)
    for x in L(-.34, .34, 6):
        v.cut(v.box((x - .015, x + .015), (-9, -.55), (-1.02, -.46), .005), .01)
    v.F = np.minimum(v.F, .16 - v.Y).astype(np.float32)
    return v.mesh()


def plank_wood():
    v = Mud((-1.9, 1.9), (-.2, .7), (-1.9, 1.9), .034)
    for k in range(4):
        x = -1.26 + .84 * k
        v.add(v.box((x - .40, x + .40), (.12, .46), (-1.72 + .04 * (k % 2), 1.70 - .05 * ((k + 1) % 2)), .03))
    return v.add(v.box((-1.6, 1.6), (.40, .62), (-1.2, 1.2), .02)).mesh()


def plank_bolts():
    v = Mud((-1.9, 1.9), (-.2, .3), (-1.9, 1.9), .030)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box(sorted((s * 1.14, s * 1.60)), (.02, .14), sorted((t * 1.14, t * 1.60)), .03)).add(v.egg((s * 1.37, .02, t * 1.37), (.13, .11, .13)))
    return v.mesh()


def warm_cell(vox=.034):
    """DBX_0110: the thing the camp was for. It still is (cell_core, cell_pipes)."""
    v = Mud((-1.6, 1.6), (-1.2, 1.2), (-2.1, 2.1), vox)
    for z0, z1 in ((-1.95, -1.25), (1.25, 1.95)):
        v.add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((1.3, .92, z0), (1.3, .92, z1), (1.42, .70, (z0 + z1) / 2), (1.05, 1.04, (z0 + z1) / 2))]), .02)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box(sorted((s * .98, s * 1.26)), sorted((t * .62, t * .88)), (-1.4, 1.4), .03), .02)
    for z in (-.62, 0, .62):
        v.add(v.meet(v.hoop((0, 0, z), .80, .09, 'z'), v.F * 0 + 9), .01)
        for s in (1, -1):
            for t in (1, -1):
                v.add(v.worm([(s * .55, t * .58, z), (s * 1.1, t * .74, z)], .07), .02)
    for x in (-.8, -.4, 0, .4, .8):
        v.cut(v.box((x - .09, x + .09), (-9, -.88), (-1.78, -1.42), .03), .01)
    v.cut(v.box((-.62, .62), (-9, -.94), (1.42, 1.78), .03), .01)
    return rough(v, 3, .010).mesh()


def cell_core():
    return join([turned([(-1.3, 0), (-1.3, .62), (1.3, .62), (1.3, 0)], (0, 0, 0), 'z', 44), at(slab((-.58, .58), (-.02, .05), (-.15, .15), .02), (0, -.94, 1.60))])


def cell_pipes():
    out = []
    for s in (1, -1):
        out.append(tube(C3((s * 1.36, -.20, 1.45), (s * 1.62, -.30, .80), (s * 1.58, -.34, -.60), (s * 1.36, -.20, -1.45)), .12, 14))
        out.append(tube(C3((s * 1.36, .25, 1.45), (s * 1.56, .25, .90), (s * 1.56, .25, -.90), (s * 1.36, .25, -1.45)), .09, 12))
    return join(out)


def wire_post(vox=.030):
    """The corner one. It leans in (post_wire)."""
    v = Mud((-1.7, 1.7), (-.8, .8), (-2.0, 2.0), vox)
    v.add(v.box((-.30, .30), (-.26, .26), (-1.9, 1.75), .05)).cut(v.hull([(x, y, z) for x, z in ((-.5, 1.62), (.5, 1.86), (.5, 2.2), (-.5, 2.2)) for y in (-1, 1)]), .02)
    v.add(v.hull([(x, y, z) for y in (-.13, .13) for x, z in ((-1.35, -1.9), (-1.05, -1.9), (-.12, .42), (-.12, .02))]), .02)
    for z in (1.20, .35, -.50):
        v.cut(v.worm(C3((-.32, -.30, z), (0, -.34, z), (.32, -.30, z)), .05), .02)
    return rough(v, 12, .016).mesh()


def post_wire():
    out = []
    for i, z in enumerate((1.20, .35, -.50)):
        for q in (0, math.pi):
            P = [(1.6 * t, -.30 - .03 * math.cos(20 * t + q) + .02, z + .045 * math.sin(20 * t + q) - .12 * t * t) for t in L(-1, 1, 70)]
            out.append(tube(np.array(P), .034, 6))
        for k in range(5):
            x = -1.28 + .64 * k + .14 * i
            for a in (40, 140, 220, 320):
                d = np.array((math.cos(math.radians(a)), .35 * (1 if a < 180 else -1), math.sin(math.radians(a)))) * .23
                c = np.array((x, -.30, z - .12 * (x / 1.6) ** 2))
                out.append(tube([c, c + d], [.032, .006], 6))
            out.append(ball(tuple(np.array((x, -.30, z - .12 * (x / 1.6) ** 2))), .06, 8))
    return join(out)


def set_radio(vox=.030):
    """The last thing said on it was a cough, and then: over (radio_dial, radio_bits)."""
    v = Mud((-1.9, 1.9), (-1.0, 1.0), (-1.4, 1.4), vox)
    v.add(v.box((-1.6, 1.6), (-.70, .75), (-1.15, .98), .10)).cut(v.box((-1.44, 1.44), (-9, -.60), (-1.0, .84), .05), .02)
    v.add(v.rody(-.82, -.06, .56, -.72, -.5, .04), .02)
    for k in range(4):
        z = -.36 + .20 * k
        v.cut(v.box((-1.24, -.40), (-9, -.62), (z - .035, z + .035), .02), .01)
    v.cut(v.box((.0, 1.28), (-9, -.50), (.26, .68), .03), .01)
    for x, z, r in ((.26, -.22, .22), (1.0, -.22, .22), (.10, -.72, .10), (.42, -.72, .10), (.74, -.72, .10), (1.06, -.72, .10)):
        v.add(v.rody(x, z, r, -.86, -.5, .03), .01).cut(v.box((x - .02, x + .02), (-9, -.82), (z, z + r), .01), .005)
    for s in (1, -1):
        v.add(v.worm(C3((s * 1.05, .1, .95), (s * 1.02, .1, 1.24), (0, .1, 1.30)), .08), .03)
    return rough(v, 7, .006).mesh()


def radio_dial():
    return at(slab((-.62, .62), (-.03, .06), (-.20, .20), .02), (.64, -.52, .47))


def radio_bits():
    out = [tube([(.30, -.60, .33), (.30, -.60, .61)], .022, 6)]
    out += [tube([(.10 + .135 * k, -.59, .55), (.10 + .135 * k, -.59, .55 + (.10 if k % 2 == 0 else .06))], .012, 5) for k in range(9)]
    out.append(tube([(1.42, .3, .9), (1.62, .3, 2.7)], [.05, .02], 10))
    out.append(ball((1.62, .3, 2.72), .06, 10))
    c = coil(.13, 0, 1.5, 11)
    out.append(at(tube(c, .040, 7), (-1.55, -.55, -.6), (0, 70, 0)))
    return join(out)


# ================================================================ on a gun
def stack_brake():
    """Muzzle: off the truck. It coughs first."""
    return join([bush([(0, .47), (0, .70), (.28, .70), (.32, .62), (3.3, .62), (3.5, .70), (3.62, .70), (3.62, .60), (3.5, .52), (3.4, .47)], n=56), bush([(.5, .60), (.5, .70), (.62, .70), (.62, .60)], n=56), bush([(2.95, .60), (2.95, .70), (3.07, .70), (3.07, .60)], n=56)])


def stack_shield():
    v = Mud((.4, 3.2), (-1.0, 1.0), (-1.0, 1.0), .028)
    v.add(v.rodx(0, 0, .88, .62, 2.95, .02)).cut(v.rodx(0, 0, .79, -9, 9))
    for i in range(5):
        for k in range(12):
            a = TAU * (k + .5 * (i % 2)) / 12
            v.cut(v.hull([(x, q * math.cos(a + d), q * math.sin(a + d)) for q in (.6, 1.1) for x, d in ((.86 + .43 * i - .14, 0), (.86 + .43 * i + .14, 0), (.86 + .43 * i, .14), (.86 + .43 * i, -.14))]), .01)
    return v.mesh()


def mirror_sight():
    """Top: his mirror, with the glass out. Closer than they appear."""
    v = Mud((-.95, .95), (-1.3, 1.3), (-.05, 2.65), .028)
    v.add(v.box((-.80, .80), (-.50, .50), (0, .28), .05)).add(v.worm(C3((-.45, 0, .26), (-.50, .0, .50), (0, 0, .72)), .09), .03).add(v.worm(C3((.45, 0, .26), (.50, .0, .50), (0, 0, .72)), .09), .03)
    P = np.array([(0, y, z) for _, y, z in C3((0, -.70, .74), (0, -1.06, 1.0), (0, -1.10, 1.90), (0, -.86, 2.36), (0, .86, 2.36), (0, 1.10, 1.90), (0, 1.06, 1.0), (0, .70, .74), (0, -.70, .74))])
    v.add(v.worm(P, .13), .02)
    for s in (1, -1):
        v.add(v.hull([(x, s * y, z) for x in (-.10, .24) for y, z in ((1.08, 1.05), (1.18, 1.05), (1.20, 2.0), (1.10, 2.0))]), .03)
    return v.mesh()


def mirror_mark():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .020, 6)
    return join([P((-.72, 1.52), (-.20, 1.52)), P((.20, 1.52), (.72, 1.52)), P((-.42, 1.14), (.42, 1.14)), P((-.26, .98), (.26, .98)), ball((0, 0, 1.52), .040, 9)])


def side_head():
    """Side: the left one. The right one is still looking for it."""
    v = Mud((-1.15, 1.3), (-.05, 1.45), (-.75, .75), .028)
    v.add(v.box((-.95, .55), (0, .20), (-.30, .30), .04)).add(v.box((-.35, .05), (.1, .5), (-.14, .14), .04), .04)
    v.add(v.rodx(.78, 0, .64, .10, .84, .04)).add(v.rodx(.78, 0, .70, .66, .90, .03)).add(v.egg((.08, .78, 0), (.78, .60, .60)), .06)
    return v.cut(v.rodx(.78, 0, .56, .60, 9), .02).mesh()


def head_glass():
    v = Mud((.4, 1.15), (.1, 1.45), (-.7, .7), .026)
    v.add(v.egg((.62, .78, 0), (.34, .57, .57)))
    v.F = np.minimum(v.F, v.X - .56).astype(np.float32)
    for k in range(6):
        y = .78 - .45 + .18 * k
        v.cut(v.worm([(1.0, y, -.6), (1.0, y, .6)], .02), .01)
    return v.mesh()


def brush_hook(vox=.028):
    """Under: for keeping the paths clear. Whatever is on them."""
    v = Mud((.5, 5.2), (-.25, .25), (-1.8, .1), vox)
    P = [((1.1, -.36), (1.1, -1.02)), ((2.0, -.34), (2.0, -1.10)), ((3.0, -.34), (3.0, -1.26)), ((3.8, -.40), (3.9, -1.42)), ((4.35, -.56), (4.6, -1.40)), ((4.72, -.92), (5.02, -1.16))]
    for (a, b2), (c, d) in zip(P, P[1:]):
        v.add(v.hull([(p[0], s * .075, p[1]) for p in (a, c) for s in (1, -1)] + [(p[0] + .0, s * .07, (p[1] + q[1]) / 2) for p, q in ((a, b2), (c, d)) for s in (1, -1)] + [(p[0], s * .008, p[1]) for p in (b2, d) for s in (1, -1)]), .008)
    for x, z in ((1.7, -1.07), (2.5, -1.18), (2.62, -1.20), (3.5, -1.36)):
        v.cut(v.egg((x, 0, z - .02), (.05, .3, .055)), .01)
    return v.mesh()


def hook_wrap():
    v = Mud((-.1, 1.9), (-.55, .55), (-1.2, .1), .030)
    v.add(v.box((0, 1.6), (-.36, .36), (-.32, 0), .05)).add(v.box((.05, 1.5), (-.20, .20), (-1.02, -.2), .10), .03)
    for k in range(7):
        x = .16 + .19 * k
        v.add(v.worm(C3((x, -.27, -.40), (x + .05, -.28, -.98), (x + .08, 0, -1.10), (x + .10, .28, -.98), (x + .12, .27, -.40)), .075), .02)
    return v.mesh()


def can_mag():
    """Magazine: twenty litres. Rounds, now."""
    v = Mud((-1.2, 1.2), (-.75, .75), (-3.9, .1), .032)
    v.add(v.box((-.72, .72), (-.44, .44), (-.7, 0), .05)).add(v.box((-1.0, 1.0), (-.56, .56), (-3.7, -.62), .22), .03)
    for s in (1, -1):
        for a in (1, -1):
            v.cut(v.worm([(-.68, s * .60, -2.2 + a * 1.05), (.68, s * .60, -2.2 - a * 1.05)], .10), .04)
    v.cut(v.box((-9, 9), (-.015, .015), (-9, -.7)), .02)
    for y in (-.26, 0, .26):
        v.add(v.worm(C3((-1.0, y, -.95), (-1.14, y, -1.05), (-1.14, y, -1.75), (-1.0, y, -1.85)), .07), .02)
    return v.mesh()


def can_marks():
    v = Mud((-.6, .6), (.4, .7), (-2.6, -1.8), .022)
    v.add(v.box((-.46, .46), (.55, .61), (-2.42, -1.98), .02)).cut(v.box((-.40, .40), (.59, 9), (-2.36, -2.04), .01), .005)
    v2 = turned([(1.0, 0), (1.0, .17), (1.16, .17), (1.17, .12), (1.17, 0)], (0, 0, -3.2), 'x', 20)
    return join([v.mesh(), v2])


def last_leaf():
    """Last one."""
    v = Mud((-1.1, 1.1), (-.5, .5), (-3.4, -.9), .022)
    _leaf3(v, (0, 0, -2.05), 1.02, (.05, 0, -1), (0, 1, .12), .040)
    for a, q in ((0, .85), (56, .66), (-56, .66), (108, .6), (-108, .6)):
        t = math.radians(a)
        v.add(v.worm(C3((0, .06, -2.05), (math.sin(t) * q * .5, .07, -2.05 - math.cos(t) * q * .5), (math.sin(t) * q, .0, -2.05 - math.cos(t) * q)), (.035, .025, .010)), .01)
    return v.mesh()


def leaf_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.25)], .24, .035)])


SHEET = dict(truck_nose=(truck_nose, 'truck_grey', 0), last_tree=(last_tree, 'burnt_bark', 0), pine_crate=(_tip(pine_crate, 34, .80), 'crate_pine', 0), wire_post=(wire_post, 'burnt_bark', 0), skull_plank=(skull_plank, 'skull_brass', 0), warm_cell=(warm_cell, 'camp_grey', 0), set_radio=(set_radio, 'field_drab', 0))
WITH = dict(wire_post=[('post_wire', post_wire, 'camp_grey')], pine_crate=[('crate_iron', _tip(crate_iron, 34, .80), 'camp_grey'), ('crate_warm', _tip(crate_warm, 34, .80), 'skull_brass')], truck_nose=[('nose_glass', nose_glass, 'warm_glass'), ('nose_lamps', nose_lamps, 'lamp_head'), ('nose_tyres', nose_tyres, 'camp_rubber')], last_tree=[('tree_leaves', tree_leaves, 'leaf_fall')], skull_plank=[('plank_wood', plank_wood, 'tar_plank'), ('plank_bolts', plank_bolts, 'camp_grey')],
            warm_cell=[('cell_core', cell_core, 'lamp_ember'), ('cell_pipes', cell_pipes, 'camp_rubber')], set_radio=[('radio_dial', radio_dial, 'lamp_ember'), ('radio_bits', radio_bits, 'camp_rubber')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    StackBrake=dict(tag='Coughs First', place='muzzle', size=2, does=dict(kick=.80, long=3.6), parts=[('pipe', stack_brake, 'camp_grey', 0.0), ('shield', stack_shield, 'truck_grey', 0.0)]),
    MirrorSight=dict(tag='Closer Than They Appear', place='top', size=2, does=dict(sight=(0, 0, 1.52)), parts=[('frame', mirror_sight, 'camp_grey', 0.0), ('mark', mirror_mark, 'lamp_ember', 0.0)]),
    LeftLamp=dict(tag='The Left One', place='side', size=2, does=dict(light=1), parts=[('shell', side_head, 'truck_grey', 0.0), ('glass', head_glass, 'lamp_head', 0.0)]),
    PathHook=dict(tag='Keeps the Paths Clear', place='under', size=3, does=dict(blade=95), parts=[('blade', brush_hook, 'camp_grey', 0.0), ('grip', hook_wrap, 'camp_canvas', 0.0)]),
    CanMag=dict(tag='Twenty Litres', place='magazine', size=2, does=dict(more=60), parts=[('can', can_mag, 'camp_orange', 0.0), ('marks', can_marks, 'camp_grey', 0.0)]),
    LastLeaf=dict(tag='Last One', place='charm', size=1, does={}, parts=[('leaf', last_leaf, 'leaf_fall', 0.0), ('chain', leaf_ring, 'skull_brass', 0.0)]))
