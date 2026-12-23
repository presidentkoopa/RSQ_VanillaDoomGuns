"""Dimension Zero: its own fittings: the lamps, the levers and the pipes of a works by a lake. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def grid_lamp(vox=.030):
    """KLITE1B: blue is the night shift. There is no night (lamp_dome, lamp_wire)."""
    v = Mud((-1.7, 1.7), (-1.2, .7), (-1.7, 1.7), vox)
    v.add(v.box((-1.5, 1.5), (0, .45), (-1.5, 1.5), .10)).add(v.lathe([(-.28, 1.30), (.1, 1.36)], axis='y')).cut(v.lathe([(-9, 1.08), (.02, 1.08)], axis='y'), .02)
    for x in (1.24, -1.24):
        for z in (1.24, -1.24):
            v.add(v.egg((x, -.02, z), (.15, .11, .15)), .01)
    return rough(v, 3, .010).mesh()


def lamp_dome():
    v = Mud((-1.2, 1.2), (-1.0, .2), (-1.2, 1.2), .032)
    return v.add(v.egg((0, .05, 0), (1.07, .86, 1.07))).cut(v.box((-9, 9), (.12, 9), (-9, 9))).mesh()


def lamp_wire():
    out = []
    f = lambda x, z: .05 - .98 * math.sqrt(max(0, 1 - (x * x + z * z) / 1.22 ** 2))
    for k in (-.66, -.22, .22, .66):
        w = math.sqrt(1.17 ** 2 - k * k)
        out += [tube([(k, f(k, t), t) for t in L(-w, w, 22)], .042, 8), tube([(t, f(t, k) - .02, k) for t in L(-w, w, 22)], .042, 8)]
    return join(out)


def shift_lever(vox=.028):
    """KSW5: up is on. On is down there (lever_red, lever_green, lever_arm)."""
    v = Mud((-1.7, 1.7), (-.8, .8), (-1.7, 1.7), vox)
    v.add(v.box((-1.5, 1.5), (-.42, .55), (-1.5, 1.5), .16)).cut(v.box((-1.26, 1.26), (-9, -.30), (-1.26, 1.26), .10), .03)
    for z in (.62, -.62):
        v.cut(v.box((-1.02, -.02), (-9, .10), (z - .44, z + .44), .04), .02)
    v.cut(v.box((.58, .82), (-9, .30), (-1.0, 1.0), .05), .02)
    for x, z in ((.34, .92), (1.06, .92), (.34, -.92), (1.06, -.92)):
        v.add(v.egg((x, -.30, z), (.09, .06, .09)))
    return rough(v, 4, .012).mesh()


def lever_red():
    return at(slab((-.44, .44), (-.10, .10), (-.38, .38), .05), (-.52, -.18, .62))


def lever_green():
    return at(slab((-.44, .44), (-.10, .10), (-.38, .38), .05), (-.52, -.18, -.62))


def lever_arm():
    v = Mud((.2, 1.2), (-1.8, .4), (-.9, .9), .026)
    v.add(v.worm([(.70, .2, .0), (.70, -.75, .42)], .085)).add(v.box((.60, .80), (-.42, -.24), (-.24, .30), .03), .02)
    v.add(v.worm([(.38, -.95, .52), (1.02, -.95, .52)], .17), .04)
    return v.mesh()


def trace_desk(vox=.030):
    """KCOM12: somebody has to watch it (desk_screen, desk_trace, desk_keys, desk_strip)."""
    v = Mud((-1.8, 1.8), (-1.5, 1.2), (-1.7, 1.7), vox)
    pr = lambda x, P: v.hull([(s * x, y, z) for s in (1, -1) for y, z in P])
    v.add(pr(1.55, ((-.20, 1.5), (.9, 1.5), (.9, -1.5), (-.45, -1.5), (-.55, -.2))), .03).add(pr(1.55, ((-.5, -.55), (-1.25, -.72), (-1.25, -.95), (-.4, -1.1))), .03)
    v.cut(v.hull([(s * 1.22, y, z) for s in (1, -1) for y, z in ((-.9, 1.26), (-.9, .02), (-.02, 1.28), (-.26, .02))]), .03)
    for k in range(3):
        v.cut(v.box((-1.2, 1.2), (-9, -.34), (-1.42 + .10 * k, -1.37 + .10 * k), .01), .01)
    return rough(v, 4, .010).mesh()


def desk_screen():
    return at(slab((-1.18, 1.18), (-.05, .05), (-.60, .60), .05), (0, -.17, .65), (-11, 0, 0))


def desk_trace():
    rng = np.random.default_rng(2)
    X = L(-1.0, 1.0, 60)
    Z = -.18 + .03 * rng.normal(0, 1, 60)
    for i, h in ((38, .15), (40, .62), (42, -.20), (44, .35)):
        Z[i] += h
    T = [tube([(x, -.07, z) for x, z in zip(X, Z)], .030, 6)] + [tube([(-1.05 + .35 * k, -.06, -.5), (-1.05 + .35 * k, -.06, .5)], .010, 5) for k in range(7)]
    return at(join(T), (0, -.17, .65), (-11, 0, 0))


def desk_keys():
    K = [slab((-1.25 + .31 * i, -1.02 + .31 * i), (-1.14 + .22 * j, -.98 + .22 * j), (-.67 + .052 * j, -.56 + .052 * j), .02) for i in range(8) for j in range(2) if (i, j) != (5, 1)]
    return join(K)


def desk_strip():
    return at(slab((-1.40, 1.40), (-.04, .04), (-.15, .15), .02), (0, -.52, -.32))


def bend_pipes(vox=.030):
    """KPIPE1D: cold, colder, and the lake (pipe_straps, pipe_wheel)."""
    v = Mud((-1.9, 1.9), (-.6, .6), (-1.9, 1.9), vox)
    for k in range(3):
        r = .55 + .74 * k
        c = (1.35, -1.35)
        P = np.array([(1.85, 0, c[1] + r)] + [(c[0] + r * math.cos(a), 0, c[1] + r * math.sin(a)) for a in L(math.pi / 2, math.pi, 18)] + [(c[0] - r, 0, -1.85)])
        v.add(v.worm(P, .30))
        for q in ((1.70, 0, c[1] + r), (c[0] - r, 0, -1.70)):
            v.add(v.egg(q, (.12, .39, .39) if q[0] == 1.70 else (.39, .39, .12)), .02)
    return rough(v, 5, .008).mesh()


def pipe_straps():
    out = []
    for a in (math.pi * .60, math.pi * .90):
        d = np.array((math.cos(a), 0, math.sin(a)))
        o = np.array((1.35, 0, -1.35))
        p0, p1 = o + d * .16, o + d * 2.42
        out.append(tube([tuple(p0 + (0, -.36, 0)), tuple(p1 + (0, -.36, 0))], .075, 8))
        out += [ball(tuple(p + (0, -.38, 0)), .13, 10) for p in (p0, p1)]
    return join(out)


def pipe_wheel():
    v = Mud((-1.0, 1.0), (-.6, .4), (-1.0, 1.0), .026)
    v.add(v.worm(np.array([(.62 * math.cos(a), -.30, .62 * math.sin(a)) for a in L(0, TAU, 40)]), .085))
    for k in range(5):
        a = TAU * k / 5 + .3
        v.add(v.worm([(0, -.34, 0), (.62 * math.cos(a), -.30, .62 * math.sin(a))], .055), .03)
    v.add(v.egg((0, -.34, 0), (.17, .15, .17)), .03).add(v.worm([(0, -.3, 0), (0, .35, 0)], .11), .02)
    return at(v.mesh(), (-.18, -.48, .16), scale=.9)


def dusk_post(vox=.030):
    """LAM2A0: they come on when it gets dark. They have never been off (post_head)."""
    O = lambda z, r, n=8: [(r * math.cos(TAU * (k + .5) / n), r * math.sin(TAU * (k + .5) / n), z) for k in range(n)]
    v = Mud((-1.1, 1.1), (-1.1, 1.1), (-2.3, 2.3), vox)
    v.add(v.hull(O(-2.2, .78) + O(-1.98, .78))).add(v.lathe([(-2.0, .40), (.85, .40)]))
    for k in range(8):
        a = TAU * k / 8
        v.add(v.worm([(.44 * math.cos(a), .44 * math.sin(a), -2.0), (.44 * math.cos(a), .44 * math.sin(a), .8)], .10), .01)
    for z in (-1.55, -.35, .60):
        for d in (-.10, .10):
            v.add(v.lathe([(z + d - .06, .60), (z + d + .06, .60)]), .01)
    v.add(v.hull(O(.82, .62) + O(.98, .92))).add(v.hull(O(1.94, .92) + O(2.08, .80)))
    for k in range(8):
        a = TAU * (k + .5) / 8
        v.add(v.worm([(.86 * math.cos(a), .86 * math.sin(a), .92), (.86 * math.cos(a), .86 * math.sin(a), 1.98)], .045), .01)
    return v.mesh()


def post_head():
    v = Mud((-1, 1), (-1, 1), (.8, 2.1), .034)
    return v.add(v.hull([(.80 * math.cos(TAU * (k + .5) / 8), .80 * math.sin(TAU * (k + .5) / 8), z) for k in range(8) for z in (.94, 1.98)])).mesh()


def works_tree(vox=.030):
    """TR02A0: the one tree. It was in the plans (tree_leaf, tree_tub)."""
    v = Mud((-1.7, 1.7), (-1.5, 1.5), (-1.4, 1.5), vox)
    v.add(v.worm(C3((0, 0, -1.3), (.10, 0, -.7), (-.06, 0, -.1)), (.26, .19, .17)))
    for k, (x, y, z) in enumerate(((-1.1, .1, .8), (1.15, -.1, .75), (-.35, -.6, 1.2), (.45, .5, 1.25), (.5, -.7, .55), (-.6, .7, .7))):
        v.add(v.worm(C3((0, 0, -.35 + .06 * k), (x * .45, y * .45, .15 + .1 * z), (x, y, z)), (.13, .09, .04)), .05)
    return rough(v, 6, .03).mesh()


def tree_leaf():
    v = Mud((-1.95, 1.95), (-1.6, 1.6), (-.3, 2.2), .034)
    rng = np.random.default_rng(5)
    for c, r in (((-1.05, 0, .72), .58), ((1.08, -.05, .70), .60), ((-.42, -.50, 1.18), .62), ((.45, .35, 1.32), .64), ((.50, -.70, .72), .50), ((-.55, .60, .85), .55), ((.05, -.1, 1.5), .52)):
        for _ in range(34):
            q = rng.normal(0, 1, 3)
            q = q / np.linalg.norm(q)
            p = np.array(c) + q * r * rng.uniform(.75, 1.05) * (1.1, 1, .85)
            v.add(v.egg(tuple(p), (rng.uniform(.09, .17), rng.uniform(.09, .17), .055), turn=rng.uniform(-60, 60)))
        v.add(v.egg(c, (r * .72, r * .68, r * .55)))
    return v.mesh()


def tree_tub():
    v = Mud((-1.0, 1.0), (-1.0, 1.0), (-2.2, -1.0), .030)
    B = lambda z, r: [(x * r, y * r, z) for x in (1, -1) for y in (1, -1)]
    v.add(v.hull(B(-2.05, .62) + B(-1.25, .80)), .02).add(v.hull(B(-1.32, .90) + B(-1.12, .90)), .02).cut(v.hull(B(-1.24, .70) + B(-.9, .72)), .02).add(v.hull(B(-1.5, .7) + B(-1.24, .70)))
    return rough(v, 4, .020).mesh()


def slime_vent(vox=.030):
    """KNUKE2: the slats are for you, not for it (vent_glow, vent_drip)."""
    v = Mud((-1.8, 1.8), (-.7, .8), (-1.5, 1.5), vox)
    v.add(v.box((-1.65, 1.65), (-.40, .60), (-1.35, 1.35), .08)).cut(v.box((-1.34, 1.34), (-9, .30), (-1.04, 1.04), .04), .02)
    for k in range(5):
        z = .84 - .42 * k
        t = .16 if k == 3 else 0
        v.add(v.hull([(x, y, z + dz - (t if x > 0 else 0)) for x in (-1.4, 1.4) for y, dz in ((-.34, -.13), (-.26, -.16), (.06, .10), (-.02, .13))]))
    for x in (1.5, -1.5):
        for z in (1.2, 0, -1.2):
            v.add(v.egg((x, -.41, z), (.09, .06, .09)))
    return rough(v, 5, .012).mesh()


def vent_glow():
    v = Mud((-1.5, 1.5), (-.1, .5), (-1.2, 1.2), .034)
    return rough(v.add(v.box((-1.36, 1.36), (.10, .34), (-1.06, 1.06), .02)), 8, .05).mesh()


def vent_drip():
    v = Mud((-1.2, 1.4), (-.9, .2), (-2.0, -.4), .026)
    for x, l, r in ((.55, .75, .11), (.86, .40, .08), (.22, .48, .09), (-.55, .28, .07)):
        v.add(v.worm([(x, -.20, -.80), (x, -.46, -1.02), (x, -.47, -1.05 - l)], r * .8), .04).add(v.egg((x, -.48, -1.05 - l), (r * 1.25, r * 1.2, r * 1.6)), .04)
    return v.mesh()


# ================================================================ on a gun
def bend_brake(vox=.028):
    """Muzzle: six of the small pipes round one that is not."""
    v = Mud((-.1, 3.5), (-1.1, 1.1), (-1.1, 1.1), vox)
    v.add(v.lathe([(0, .74), (.40, .74), (.48, .58), (2.9, .58), (3.0, .74), (3.3, .74)], axis='x')).cut(v.lathe([(-9, .44), (9, .44)], axis='x'), .01)
    for k in range(6):
        a = TAU * k / 6
        v.cut(v.lathe([(2.86, .10), (9, .10)], (.60 * math.cos(a), .60 * math.sin(a)), axis='x'), .01)
    return rough(v, 4, .008).mesh()


def brake_pipes():
    out = []
    for k in range(6):
        a = TAU * k / 6
        c, s = math.cos(a), math.sin(a)
        out.append(tube([(.42, .60 * c, .60 * s), (.62, .80 * c, .80 * s), (.85, .86 * c, .86 * s), (2.55, .86 * c, .86 * s), (2.78, .80 * c, .80 * s), (2.98, .60 * c, .60 * s)], .145, 14))
    return join(out)


def brake_straps():
    return join([at(ring(1.0, .055), (x, 0, 0), (0, 0, 90)) for x in (1.15, 2.25)])


def shift_sight():
    """Top: the round lamp, with the lamp out of it."""
    v = Mud((-1.0, 1.0), (-1.3, 1.3), (-.05, 2.7), .028)
    v.add(v.box((-.85, .85), (-.46, .46), (0, .28), .05)).add(v.box((-.24, .24), (-.40, .40), (.2, .62), .04), .03)
    v.add(v.lathe([(-.24, 1.06), (.24, 1.06)], (0, 1.52), axis='x')).cut(v.lathe([(-9, .86), (9, .86)], (0, 1.52), axis='x'), .01)
    for k in range(4):
        a = TAU * (k + .5) / 4
        v.add(v.box((-.18, .18), (1.06 * math.cos(a) - .16, 1.06 * math.cos(a) + .16), (1.52 + 1.06 * math.sin(a) - .16, 1.52 + 1.06 * math.sin(a) + .16), .03), .02)
    return rough(v, 5, .010).mesh()


def sight_grid():
    out = [ball((0, 0, 1.52), .05, 10)]
    for k in (-.44, .44):
        w = math.sqrt(.90 ** 2 - k * k)
        out += [tube([(0, k, 1.52 - w), (0, k, 1.52 + w)], .022, 6), tube([(0, -w, 1.52 + k), (0, w, 1.52 + k)], .022, 6)]
    return join(out)


_L = dict(to=(0, .30, .10), turn=(0, 0, 180), scale=.52)


def side_lamp():
    """Side: whichever shift it is, it is yours."""
    v = Mud((-1.2, 1.2), (-.05, .4), (-.9, 1.1), .030)
    v.add(v.box((-.95, .95), (0, .16), (-.60, .80), .05))
    return join([v.mesh(), at(grid_lamp(), **_L)])


def side_dome():
    return at(lamp_dome(), **_L)


def side_wire():
    return at(lamp_wire(), **_L)


def rake_blade(vox=.026):
    """Under: for the leaves. It says so on the form."""
    v = Mud((.5, 5.0), (-1.1, 1.1), (-1.7, .1), vox)
    v.add(v.worm([(.6, 0, -.70), (3.2, 0, -.78)], .13)).add(v.worm([(3.15, -.86, -.80), (3.15, .86, -.80)], .10), .04)
    for k in range(5):
        y = -.84 + .42 * k
        v.add(v.worm(C3((3.15, y, -.80), (4.15, y * 1.05, -.84), (4.85, y * 1.1, -1.10 if k != 3 else -.70)), (.095, .075, .02)), .03)
    return v.mesh()


def rake_grip():
    v = Mud((-.1, 1.7), (-.6, .6), (-1.3, .1), .028)
    v.add(v.box((0, 1.5), (-.36, .36), (-.30, 0), .05)).add(v.box((.15, 1.35), (-.32, .32), (-1.08, -.2), .10), .03)
    for k in range(4):
        v.cut(v.box((.30 + .28 * k, .40 + .28 * k), (.27, 9), (-.98, -.36), .02), .01)
    return rough(v, 4, .010).mesh()


def slime_mag(vox=.030):
    """Magazine: with shutters, so it does not see what you are doing."""
    v = Mud((-1.2, 1.2), (-.8, .8), (-3.9, .1), vox)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05)).add(v.box((-.98, .98), (-.58, .58), (-3.70, -.55), .07), .02)
    for s in (1, -1):
        v.cut(v.box((-.74, .74), sorted((s * .34, s * 9)), (-3.42, -.88), .04), .02)
        for k in range(6):
            z = -1.06 - .43 * k
            v.add(v.hull([(x, s * y, z + dz) for x in (-.8, .8) for y, dz in ((.58, -.11), (.52, -.14), (.36, .08), (.40, .12))]))
    return rough(v, 5, .010).mesh()


def mag_slime():
    return join([slab((-.80, .80), sorted((s * .30, s * .37)), (-3.46, -.84), .01) for s in (1, -1)])


_hang = lambda p: at(p, (0, 0, -2.45), (0, 8, 180), scale=.50)


def tiny_tree():
    """Leaf by leaf, it is still autumn."""
    return _hang(works_tree())


def tiny_leaf():
    return _hang(tree_leaf())


def tiny_tub():
    return _hang(tree_tub())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.50)], .26, .035)])


SHEET = dict(grid_lamp=(grid_lamp, 'works_brown', 0), shift_lever=(shift_lever, 'works_silver', 0), trace_desk=(trace_desk, 'works_silver', 0), bend_pipes=(bend_pipes, 'tide_pipe', 0), dusk_post=(dusk_post, 'works_olive', 0), works_tree=(works_tree, 'yard_bark', 0), slime_vent=(slime_vent, 'works_brown', 0))
WITH = dict(grid_lamp=[('lamp_dome', lamp_dome, 'shift_blue'), ('lamp_wire', lamp_wire, 'works_brown')], shift_lever=[('lever_red', lever_red, 'shift_red'), ('lever_green', lever_green, 'shift_green'), ('lever_arm', lever_arm, 'works_brown')], trace_desk=[('desk_screen', desk_screen, 'works_olive'), ('desk_trace', desk_trace, 'shift_red'), ('desk_keys', desk_keys, 'wire_blue'), ('desk_strip', desk_strip, 'dock_stripe')], bend_pipes=[('pipe_straps', pipe_straps, 'works_brown'), ('pipe_wheel', pipe_wheel, 'straw_pipe')],
            dusk_post=[('post_head', post_head, 'post_glass')], works_tree=[('tree_leaf', tree_leaf, 'fall_leaf'), ('tree_tub', tree_tub, 'hex_cobble')], slime_vent=[('vent_glow', vent_glow, 'slat_slime'), ('vent_drip', vent_drip, 'slat_slime')])

# what this mod puts on a gun. It has none of its own: docs/mods/dimzero/KIT.md. Nothing here fires
ATTACH = dict(
    BendBrake=dict(tag='Six Round One', place='muzzle', size=2, does=dict(hurt=1.08, kick=.80, long=3.3), parts=[('tube', bend_brake, 'works_silver', 0.0), ('pipes', brake_pipes, 'tide_pipe', 0.0), ('straps', brake_straps, 'works_brown', 0.0)]),
    ShiftSight=dict(tag='With the Lamp Out of It', place='top', size=2, does=dict(sight=(0, 0, 1.52)), parts=[('ring', shift_sight, 'works_brown', 0.0), ('grid', sight_grid, 'shift_green', 0.0)]),
    ShiftLamp=dict(tag='Your Shift', place='side', size=2, does=dict(light=1), parts=[('plate', side_lamp, 'works_olive', 0.0), ('dome', side_dome, 'shift_yellow', 0.0), ('wire', side_wire, 'works_silver', 0.0)]),
    LeafRake=dict(tag='For the Leaves', place='under', size=3, does=dict(blade=95), parts=[('rake', rake_blade, 'works_silver', 0.0), ('grip', rake_grip, 'dock_stripe', 0.0)]),
    SlimeMag=dict(tag='So It Does Not See', place='magazine', size=3, does=dict(more=45), parts=[('case', slime_mag, 'works_olive', 0.0), ('slime', mag_slime, 'slat_slime', 0.0)]),
    TinyTree=dict(tag='Still Autumn', place='charm', size=1, does={}, parts=[('trunk', tiny_tree, 'yard_bark', 0.0), ('leaf', tiny_leaf, 'fall_leaf', 0.0), ('tub', tiny_tub, 'works_brown', 0.0), ('chain', tiny_ring, 'works_silver', 0.0)]))
