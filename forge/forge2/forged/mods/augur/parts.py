"""Auger; Zenith: its own fittings: street furniture, at night, in the rain. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _neon(P, r=.045, y=0.0, shut=False):
    return tube([(x, y, z) for x, z in P], r, 9, close=shut)


def soup_sign(vox=.030):
    """Over the door (soup_bowl, soup_steam, soup_box)."""
    v = Mud((-2.0, 2.0), (-.6, .6), (-1.9, 1.9), vox)
    v.add(v.box((-1.75, 1.75), (-.05, .36), (-1.6, 1.6), .16)).add(v.meet(v.box((-1.75, 1.75), (-.22, 0), (-1.6, 1.6), .16), -v.box((-1.60, 1.60), (-9, 9), (-1.45, 1.45), .12)), .01)
    for s in (1, -1):
        v.add(v.box(sorted((s * .9, s * 1.1)), (.30, .52), (-1.75, 1.75), .03))
    return v.mesh()


def soup_bowl():
    A = L(math.pi * 1.02, math.pi * 1.98, 30)
    return join([_neon([(1.05 * math.cos(a), -.10 + 1.0 * math.sin(a)) for a in A], .055, -.20), _neon([(-1.24, -.10), (1.24, -.10)], .055, -.20), _neon([(-.46, -1.24), (.46, -1.24)], .055, -.20)] + [_neon([(.50 + s, -.02), (1.22 + s * .7, 1.20)], .040, -.17) for s in (0, .18)])


def soup_steam():
    out = []
    for k in range(3):
        x = -.78 + .40 * k
        P = C3((x, -.20, .12), (x + .13, -.20, .42), (x - .07, -.20, .78), (x + .08, -.20, 1.16))
        out.append(tube(P, .040, 9))
    for z, w in ((-.42, .72), (-.68, .55)):
        out.append(_neon([(x, z + .055 * math.sin(9 * x)) for x in L(-w, w, 34)], .035, -.20))
    return join(out)


def thirst_box(vox=.034):
    """DBP_P001: it takes coins, notes, and one other thing (thirst_cans, thirst_front)."""
    v = Mud((-1.5, 1.5), (-1.2, 1.0), (-2.1, 2.1), vox)
    v.add(v.box((-1.25, 1.25), (-.85, .85), (-1.9, 1.9), .10)).cut(v.box((-1.08, .52), (-9, -.40), (-.42, 1.62), .06), .02).cut(v.box((-.95, .80), (-9, -.60), (-1.62, -1.10), .08), .03).cut(v.box((.70, 1.08), (-9, -.78), (.10, 1.30), .04), .01)
    for z in (.22, .92):
        v.add(v.box((-1.08, .52), (-.80, -.40), (z - .03, z + .02)))
    for s in (1, -1):
        v.add(v.box(sorted((s * .75, s * 1.1)), (-.7, .7), (-2.02, -1.86), .02))
    return rough(v, 3, .006).mesh()


def thirst_cans():
    out = []
    for j, z in enumerate((-.42, .24, .94)):
        for i in range(4):
            if (i, j) == (2, 1):
                continue
            x = -.86 + .39 * i
            out.append(turned([(z + .02, 0), (z + .02, .11), (z + .06, .14), (z + .44, .14), (z + .50, .11), (z + .50, 0)], (x, -.60, 0), 'z', 22))
    return join(out)


def thirst_front():
    v = Mud((-1.4, 1.4), (-1.1, -.3), (-1.8, 1.9), .026)
    v.add(v.box((-1.06, .50), (-.46, -.40), (-.40, 1.60)))
    for k in range(5):
        z = 1.18 - .24 * k
        v.add(v.box((.77, 1.01), (-.90, -.78), (z - .07, z + .07), .03))
    v.add(v.box((-1.10, 1.10), (-.95, -.84), (1.68, 1.82), .03))
    return v.mesh()


def rain_drone(vox=.030):
    """POL6A0: it wants to know if you are enjoying your stay (drone_screen, drone_eye)."""
    v = Mud((-2.1, 2.1), (-1.2, 1.0), (-1.5, 1.4), vox)
    v.add(v.box((-.78, .78), (-.55, .55), (-.55, .72), .10)).cut(v.box((-.62, .62), (-9, -.42), (-.40, .57), .05), .02).add(v.box((-.90, .90), (-.72, .45), (.70, .82), .04), .02)
    for s in (1, -1):
        v.add(v.hull([(s * x, y, z) for x, y, z in ((.70, -.12, .30), (.70, .30, .30), (.70, -.12, .05), (.70, .30, .05), (1.55, .0, .62), (1.55, .42, .62), (1.90, .10, .20), (1.90, .40, .20), (1.62, .10, -.22), (1.62, .36, -.22))]), .04)
        for k in range(3):
            v.cut(v.worm([(s * (.98 + .24 * k), -.4, .34 + .07 * k), (s * (1.04 + .26 * k), -.4, -.04 - .05 * k)], .05), .02)
        v.add(v.lathe([(-.42, .16), (-.36, .20), (-.16, .20), (-.06, .12)], (s * 1.66, .24)), .03)
    v.add(v.lathe([(-1.22, .10), (-1.16, .28), (-.80, .34), (-.70, .22), (-.50, .20)], (0, -.08)), .03).cut(v.rody(0, -.98, .17, -9, -.28), .02)
    for x in (-.45, .5):
        v.add(v.worm([(x, .2, .8), (x * 1.1, .2, 1.25 + .1 * (x > 0))], .025), .01)
    return v.mesh()


def drone_screen():
    return at(slab((-.60, .60), (-.02, .02), (-.46, .46), .02), (0, -.44, .085))


def drone_eye():
    out = [ball((0, -.36, -.98), .15, 16)]
    out += [tube([(x + .10 * math.cos(a), -.48, .22 + .13 * math.sin(a)) for a in L(math.pi * .1, math.pi * .9, 12)], .030, 7) for x in (-.24, .24)]
    out.append(tube([(.30 * math.cos(a), -.48, .06 + .24 * math.sin(a)) for a in L(math.pi * 1.12, math.pi * 1.88, 18)], .030, 7))
    out += [ball((x * 1.1, .2, 1.25 + .1 * (x > 0)), .05, 8) for x in (-.45, .5)]
    return join(out)


def sky_dish(vox=.030):
    """COL1A0: listening. It answers, too (dish_mast)."""
    v = Mud((-2.0, 2.0), (-2.0, 2.0), (-.3, 1.5), vox)
    f = lambda r: .26 * r * r
    v.add(v.lathe([(f(r) - .05, r) for r in L(0.001, 1.75, 16)] + [(f(1.75) + .06, 1.80)])).cut(v.lathe([(f(r) + .03, r) for r in L(0.001, 1.74, 16)] + [(9, 1.76)]), .01)
    for k in range(16):
        a = TAU * k / 16
        v.add(v.worm(np.array([(r * math.cos(a), r * math.sin(a), f(r) + .02) for r in L(.2, 1.76, 9)]), .032), .02)
    for r in (.60, 1.18, 1.76):
        v.add(v.meet(v.hoop((0, 0, f(r) + .02), r, .034, 'z'), v.F * 0 + 9), .02)
    return at(v.mesh(), (0, 0, .15), (38, 0, 16))


def dish_mast():
    out = []
    for k in range(3):
        a = TAU * k / 3 + .4
        out.append(tube([(1.2 * math.cos(a), 1.2 * math.sin(a), .40), (.10 * math.cos(a), .10 * math.sin(a), 1.62)], .038, 8))
    out.append(turned([(1.42, 0), (1.42, .14), (1.62, .20), (1.80, .14), (1.82, 0)], (0, 0, 0), 'z', 24))
    a = at(join(out), (0, 0, .15), (38, 0, 16))
    v = Mud((-1.2, 1.2), (-1.1, 1.2), (-2.0, .35), .030)
    v.add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((.85, .75, -1.85), (.85, .75, -1.62), (.38, .34, -.60))])).add(v.lathe([(-.7, .36), (-.22, .36)]), .03)
    for s in (1, -1):
        v.add(v.hull([(s * x, y, z) for x in (.40, .54) for y, z in ((-.30, -.45), (.40, -.45), (.12, .24), (-.16, .24))]), .02).add(v.egg((s * .47, -.02, .06), (.16, .16, .16)), .02)
    v.cut(v.box((-.30, .30), (-9, -.42), (-1.45, -.95), .04), .02)
    return join([a, v.mesh()])


def dish_red():
    c = at(ball((0, 0, 1.90), .085, 12), (0, 0, .15), (38, 0, 16))
    return join([c, at(slab((-.22, .22), (-.03, .03), (-.16, .16), .02), (0, -.50, -1.20))])


def fork_lamp(vox=.028):
    """SMITA0: two arms up, all night (fork_tubes, fork_rings)."""
    v = Mud((-1.6, 1.6), (-.8, .8), (-2.2, 1.9), vox)
    v.add(v.lathe([(-2.1, .50), (-1.95, .56), (-1.80, .36), (-1.62, .22), (-1.1, .20), (-1.0, .30), (-.62, .30), (-.52, .18), (-.10, .18), (0, .30), (.36, .30), (.46, .20)]))
    for s in (1, -1):
        v.add(v.worm(C3((0, 0, .30), (s * .30, 0, .62), (s * .62, 0, .86)), (.15, .13, .14)), .04).add(v.worm([(s * .55, 0, .80), (s * .72, 0, .95)], .19), .02).add(v.worm([(s * 1.28, 0, 1.46), (s * 1.40, 0, 1.56)], (.17, .13)), .01)
    for z in (-.90, -.72, .10, .26):
        v.cut(v.meet(v.hoop((0, 0, z), .31, .035, 'z'), v.F * 0 + 9), .01)
    return v.mesh()


def fork_tubes():
    return join([tube([(s * .70, 0, .93), (s * 1.30, 0, 1.48)], .125, 16) for s in (1, -1)])


def fork_rings():
    return join([at(ring(.245, .040), (0, 0, z)) for z in (-1.42, -1.28, -.40, -.26)])


def air_cab(vox=.030):
    """TRE2A0's idea, our own car: it is one hour late, and so is the one it hit (cab_glass, cab_lights)."""
    v = Mud((-2.2, 2.2), (-1.2, 1.2), (-.9, 1.0), vox)
    v.add(v.hull([(x, s * y, z) for s in (1, -1) for x, y, z in ((-1.95, .55, -.10), (-1.90, .50, .06), (-1.2, .82, .22), (.9, .88, .30), (1.75, .70, .26), (1.90, .66, -.02), (1.7, .72, -.34), (-1.4, .74, -.34), (-1.85, .52, -.24))]), .08)
    v.add(v.hull([(x, s * y, z) for s in (1, -1) for x, y, z in ((-.80, .62, .24), (-.10, .52, .72), (.75, .50, .74), (1.35, .60, .28))]), .05)
    for s in (1, -1):
        v.add(v.hull([(x, s * y, z) for x, y, z in ((.7, .84, -.1), (1.9, .84, .05), (1.6, 1.06, -.42), (.8, 1.06, -.42), (.7, .84, -.42), (1.9, .84, -.30))]), .03).add(v.rodx(s * .92, -.24, .19, 1.3, 2.02, .03), .02).cut(v.rodx(s * .92, -.24, .13, 1.9, 9), .01).add(v.hull([(x, s * y, z) for x, y, z in ((-1.5, .72, -.18), (-.7, .80, -.18), (-.8, 1.0, -.44), (-1.4, .96, -.44), (-1.5, .72, -.42), (-.7, .80, -.42))]), .03)
        v.cut(v.worm([(-1.3, s * .86, .02), (1.6, s * .93, .10)], .025), .01)
    v.add(v.box((.05, .55), (-.20, .20), (.72, .86), .04), .01)
    return at(v.mesh(), (0, 0, 0), (14, 0, 24), scale=.92)


def cab_glass():
    v = Mud((-1.1, 1.5), (-.8, .8), (.1, .9), .026)
    v.add(v.hull([(x, s * y, z) for s in (1, -1) for x, y, z in ((-.80, .50, .28), (-.16, .44, .70), (-.05, .44, .70), (-.45, .52, .28))]))
    for s in (1, -1):
        v.add(v.hull([(x, s * y, z) for x, y, z in ((-.40, .60, .34), (.02, .54, .64), (.62, .52, .66), (.72, .60, .34), (-.40, .66, .34), (.02, .58, .64), (.62, .56, .66), (.72, .66, .34))]))
    return at(v.mesh(), (0, 0, 0), (14, 0, 24), scale=.92)


def cab_lights():
    out = [tube([(-1.93, s * .20, -.02), (-1.88, s * .46, -.02)], .055, 9) for s in (1, -1)] + [turned([(1.86, 0), (1.86, .135), (1.94, .135), (1.94, 0)], (0, s * .92, -.24), 'x', 20) for s in (1, -1)]
    out.append(at(slab((-.20, .20), (-.21, .21), (-.035, .035), .02), (.30, 0, .88)))
    out += [tube([(-1.2, s * .78, -.40), (1.2, s * .80, -.42)], .035, 8) for s in (1, -1)]
    return at(join(out), (0, 0, 0), (14, 0, 24), scale=.92)


def yard_hook(vox=.028):
    """GOR5A0: lowered, by nobody, a little every night (hook_block, hook_rope)."""
    v = Mud((-1.0, 1.0), (-.5, .5), (-2.2, .2), vox)
    v.add(v.lathe([(-.42, .14), (-.05, .16), (.05, .14)])).add(v.lathe([(-.62, .19), (-.42, .19)]), .02)
    v.add(v.worm(C3((0, 0, -.55), (.02, 0, -.92), (.46, 0, -1.22), (.44, 0, -1.72), (-.04, 0, -1.98), (-.52, 0, -1.72), (-.58, 0, -1.34)), (.14, .17, .19, .22, .22, .17, .04)), .03)
    v.add(v.worm(C3((.24, .0, -1.04), (-.12, 0, -1.10), (-.46, 0, -1.34)), (.055, .045)), .02)
    return v.mesh()


def hook_block():
    v = Mud((-.9, .9), (-.7, .7), (-.2, 1.7), .028)
    v.add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((.40, .34, 0), (.62, .38, .35), (.62, .38, 1.15), (.40, .34, 1.5))]), .03).cut(v.box((-9, 9), (-.17, .17), (.70, 9), .02), .01)
    for t in (1, -1):
        v.add(v.rody(0, .72, .16, *sorted((t * .30, t * .48)), .03), .01)
    return v.mesh()


def hook_rope():
    out = [turned([(-.13, 0), (-.13, .52), (-.05, .44), (.05, .44), (.13, .52), (.13, 0)], (0, 0, 1.0), 'y', 36)]
    out += [tube([(s * .47, 0, 1.0), (s * .47, 0, 2.35)], .050, 9) for s in (1, -1)]
    return join(out)


# ================================================================ on a gun
def hush_brake():
    """Muzzle: quiet hours are from now."""
    return join([bush([(0, .47), (0, .72), (.26, .72), (.30, .82), (.62, .82), (.66, .62), (3.3, .62), (3.34, .82), (3.66, .82), (3.72, .74), (3.72, .47)], n=56)] + [tube([(.55, .76 * math.cos(a), .76 * math.sin(a)), (3.42, .76 * math.cos(a), .76 * math.sin(a))], .055, 8) for a in L(0, TAU, 6, endpoint=False)])


def hush_rings():
    return join([tube([(x, .69 * math.cos(a), .69 * math.sin(a)) for a in L(0, TAU, 52, endpoint=False)], .055, 10, close=True) for x in (.95, 1.40, 1.85, 2.30, 2.75, 3.08)])


def ad_sight():
    """Top: free, with ads. You may skip in five."""
    v = Mud((-.95, .95), (-1.2, 1.2), (-.05, 2.6), .028)
    v.add(v.box((-.85, .85), (-.50, .50), (0, .32), .06)).add(v.hull([(x, y, z) for x, y, z in ((-.60, -.40, .25), (-.60, .40, .25), (.60, -.40, .25), (.60, .40, .25), (-.30, -.24, .62), (-.30, .24, .62), (.10, -.24, .62), (.10, .24, .62))]), .03)
    P = np.array([(0, y, z) for _, y, z in C3((0, -.90, .72), (0, -1.05, 1.50), (0, -.90, 2.30), (0, 0, 2.42), (0, .90, 2.30), (0, 1.05, 1.50), (0, .90, .72), (0, 0, .62), (0, -.90, .72))])
    v.add(v.worm(P, .10), .02)
    v.add(v.box((-.14, .20), (.78, 1.14), (.98, 1.30), .04), .02)
    return v.mesh()


def ad_marks():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .022, 7)
    out = [P((s * .14, 1.52), (s * .46, 1.52)) for s in (1, -1)] + [P((0, 1.66), (0, 1.98)), ball((0, 0, 1.52), .036, 9), P(*[(.46 * math.cos(a), 1.52 + .46 * math.sin(a)) for a in L(.35, math.pi - .35, 18)]), P(*[(.46 * math.cos(a), 1.52 + .46 * math.sin(a)) for a in L(math.pi + .35, TAU - .35, 18)])]
    out += [P((-.78, .90), (-.30, .90)), P((-.78, .90), (-.78, 1.06)), P((-.78, 1.06), (-.30, 1.06)), P((-.30, .90), (-.30, 1.06))]
    return join(out)


def side_drone():
    """Side: rain or shine. It has not been told about shine."""
    v = Mud((-1.4, 1.5), (-.05, 1.3), (-.75, .75), .028)
    v.add(v.box((-.80, .80), (0, .20), (-.30, .30), .04)).add(v.worm([(0, .15, 0), (0, .5, 0)], .16), .04)
    v.add(v.hull([(x, .70 + y, z) for x, y, z in ((-1.1, -.24, -.24), (-1.1, .24, -.24), (-1.1, -.24, .24), (-1.1, .24, .24), (-.7, -.40, 0), (-.7, .42, 0), (-.7, 0, .42), (-.7, 0, -.42), (.9, -.36, -.30), (.9, .36, -.30), (.9, -.36, .30), (.9, .36, .30))]), .06)
    v.cut(v.rodx(.70, 0, .28, .74, 9), .02)
    for s in (1, -1):
        v.add(v.hull([(x, .70 + y, s * z) for x, y, z in ((-.9, 0, .3), (-.2, 0, .32), (-.75, .04, .68), (-1.2, .04, .68), (-.9, .08, .3), (-.2, .08, .32), (-.75, .10, .68), (-1.2, .10, .68))]), .02)
    for k in range(4):
        v.cut(v.worm([(-.55 + .26 * k, 1.12, -.22), (-.55 + .26 * k, 1.12, .22)], .045), .02)
    return v.mesh()


def drone_beam():
    return join([turned([(.80, 0), (.80, .265), (.90, .265), (.94, .14), (.95, 0)], (0, .70, 0), 'x', 30), turned([(-1.14, 0), (-1.14, .15), (-1.10, .15), (-1.10, 0)], (0, .70, 0), 'x', 20)])


def chef_blade(vox=.028):
    """Under: the chef's own. He has been asking for it."""
    v = Mud((.9, 4.8), (-.25, .25), (-1.95, .0), vox)
    v.add(v.hull([(x, s * t, z) for s in (1, -1) for x, z, t in ((1.3, -.30, .085), (4.35, -.24, .085), (4.55, -.42, .07), (4.55, -1.1, .05), (1.3, -1.1, .05))])).add(v.hull([(x, s * t, z) for s in (1, -1) for x, z, t in ((1.45, -1.05, .05), (4.55, -1.05, .05), (4.42, -1.72, .008), (1.55, -1.78, .008))]), .01)
    v.cut(v.rody(4.10, -.58, .13, -9, 9), .01)
    for s in (1, -1):
        v.cut(v.worm([(1.6, s * .10, -.72), (3.7, s * .10, -.72)], .03), .01)
    return v.mesh()


def blade_line():
    return join([tube([(1.62, s * .072, -.72), (3.68, s * .072, -.72)], .024, 7) for s in (1, -1)])


def chef_grip():
    v = Mud((-.1, 1.7), (-.5, .5), (-1.3, .1), .030)
    v.add(v.box((0, 1.4), (-.36, .36), (-.30, 0), .05)).add(v.box((.0, 1.38), (-.25, .25), (-1.05, -.2), .12), .03)
    for k in range(6):
        for s in (1, -1):
            v.cut(v.worm([(.10 + .21 * k, s * .27, -.42), (.24 + .21 * k, s * .27, -.94)], .035), .02)
    return v.mesh()


def can_pack():
    """Magazine: two for one. Drink the first."""
    v = Mud((-1.2, 1.2), (-.8, .8), (-3.9, .1), .032)
    v.add(v.box((-.74, .74), (-.44, .44), (-.75, 0), .05)).add(v.box((-1.02, 1.02), (-.54, .54), (-.98, -.62), .08), .03).add(v.box((-1.02, 1.02), (-.54, .54), (-3.74, -3.46), .08))
    v.add(v.box((-.08, .08), (-.50, .50), (-3.6, -.8), .02), .02)
    for s in (1, -1):
        v.add(v.box(sorted((s * .94, s * 1.04)), (-.30, .30), (-3.6, -.8), .02), .02)
    return v.mesh()


def pack_cans():
    return join([turned([(z0, 0), (z0, .36), (z0 + .07, .43), (z0 + 1.0, .43), (z0 + 1.10, .36), (z0 + 1.10, .33), (z0 + 1.06, 0)], (x, 0, 0), 'z', 36) for x in (-.51, .51) for z0 in (-3.42, -2.16)])


def pack_glow():
    return join([tube([(x + .435 * math.cos(a), .435 * math.sin(a), z) for a in L(0, TAU, 36, endpoint=False)], .028, 7, close=True) for x in (-.51, .51) for z in (-3.10, -2.72, -1.84, -1.46)])


def cup_soup(vox=.024):
    """Three minutes. It has been three minutes for a year."""
    v = Mud((-1.0, 1.0), (-1.0, 1.0), (-3.2, -1.2), vox)
    v.add(v.lathe([(-3.05, .46), (-2.98, .50), (-1.86, .70), (-1.80, .76), (-1.70, .76)])).cut(v.lathe([(-2.4, .4), (-1.86, .62), (9, .66)]), .01)
    for k in range(7, 16):
        a = TAU * k / 22
        v.cut(v.worm([(.52 * math.cos(a), .52 * math.sin(a), -2.92), (.70 * math.cos(a), .70 * math.sin(a), -2.0)], .020), .02)
    return v.mesh()


def cup_fill():
    rng = np.random.default_rng(3)
    out = [turned([(-2.2, 0), (-2.2, .5), (-1.80, .63), (-1.79, 0)], (0, 0, 0), 'z', 40)]
    for _ in range(9):
        a, r = rng.uniform(0, TAU, 5), rng.uniform(.1, .52, 5)
        out.append(tube(C3(*[(r[k] * math.cos(a[k]), r[k] * math.sin(a[k]), -1.74 + rng.uniform(-.02, .06)) for k in range(5)]), .040, 7))
    out.append(tube(C3((.3, .5, -1.74), (.45, .72, -1.62), (.46, .80, -1.95), (.42, .74, -2.35)), .040, 7))
    return join(out)


def cup_sticks():
    return join([tube([(x, -.05, -1.95), (x * 1.6 + .22, .28, -.95 - .08 * (x > 0))], [.030, .046], 8) for x in (-.09, .09)] + [at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.02), (-.20, 0, -1.30)], .22, .032), tube(C3((-.66, 0, -1.72), (-.60, 0, -1.40), (0, 0, -1.22), (.60, 0, -1.40), (.66, 0, -1.72)), .035, 8)])


SHEET = dict(soup_sign=(soup_sign, 'slick_black', 0), thirst_box=(thirst_box, 'vend_white', 0), rain_drone=(rain_drone, 'slick_steel', 0), sky_dish=(sky_dish, 'slick_steel', 0), fork_lamp=(fork_lamp, 'tower_black', 0), air_cab=(air_cab, 'cab_green', 0), yard_hook=(yard_hook, 'slick_steel', 0))
WITH = dict(soup_sign=[('soup_bowl', soup_bowl, 'neon_red'), ('soup_steam', soup_steam, 'neon_amber')], thirst_box=[('thirst_cans', thirst_cans, 'cook_red'), ('thirst_front', thirst_front, 'neon_blue')], rain_drone=[('drone_screen', drone_screen, 'slick_black'), ('drone_eye', drone_eye, 'neon_red')], sky_dish=[('dish_mast', dish_mast, 'tower_grey'), ('dish_red', dish_red, 'neon_red')], fork_lamp=[('fork_tubes', fork_tubes, 'neon_green'), ('fork_rings', fork_rings, 'neon_red')],
            air_cab=[('cab_glass', cab_glass, 'slick_black'), ('cab_lights', cab_lights, 'neon_pink')], yard_hook=[('hook_block', hook_block, 'cook_red'), ('hook_rope', hook_rope, 'lagged_pipe')])

# what this mod puts on a gun. Its own guns are seen only from behind: docs/mods/augur/KIT.md. Nothing here fires
ATTACH = dict(
    HushBrake=dict(tag='Quiet Hours', place='muzzle', size=2, does=dict(quiet=.6, long=3.7), parts=[('cage', hush_brake, 'slick_black', 0.0), ('rings', hush_rings, 'neon_pink', 0.0)]),
    AdSight=dict(tag='Free, With Ads', place='top', size=2, does=dict(sight=(0, 0, 1.52)), parts=[('frame', ad_sight, 'slick_steel', 0.0), ('marks', ad_marks, 'neon_blue', 0.0)]),
    RainDrone=dict(tag='Rain or Shine', place='side', size=2, does=dict(light=1), parts=[('shell', side_drone, 'vend_white', 0.0), ('beam', drone_beam, 'neon_amber', 0.0)]),
    ChefBlade=dict(tag='He Has Been Asking for It', place='under', size=3, does=dict(blade=100), parts=[('blade', chef_blade, 'slick_steel', 0.0), ('line', blade_line, 'neon_green', 0.0), ('grip', chef_grip, 'cook_red', 0.0)]),
    CanPack=dict(tag='Two for One', place='magazine', size=2, does=dict(more=60), parts=[('frame', can_pack, 'slick_black', 0.0), ('cans', pack_cans, 'cab_green', 0.0), ('glow', pack_glow, 'neon_green', 0.0)]),
    CupSoup=dict(tag='Three Minutes', place='charm', size=1, does={}, parts=[('cup', cup_soup, 'vend_white', 0.0), ('soup', cup_fill, 'neon_amber', 0.0), ('sticks', cup_sticks, 'cook_red', 0.0)]))
