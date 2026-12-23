"""DBP 23, Evil Egypt: its own fittings: what was left with the dead, and what had moved in. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


_tipped = lambda fn: lambda: at(fn(), (0, 0, 0), (34, 0, 0), scale=.92)


def king_mask(vox=.034):
    """DB23_108: the lid of somebody (mask_skull, mask_eyes)."""
    v = Mud((-1.9, 1.9), (-1.1, 1.0), (-2.0, 1.95), vox)
    v.add(v.egg((0, .10, .75), (1.12, .85, 1.0)))
    for s in (1, -1):
        v.add(v.hull([(s * x, y, z) for x, y, z in ((.50, -.40, 1.0), (.50, .5, 1.0), (1.05, -.25, .9), (1.05, .4, .9), (.55, -.45, -.80), (.55, .35, -.80), (1.62, -.10, -.72), (1.62, .3, -.72), (1.36, -.1, -1.05), (1.36, .3, -1.05))]), .10)
        v.add(v.hull([(s * x, y, z) for x, y, z in ((.44, -.62, -.60), (.44, -.2, -.60), (.98, -.48, -.60), (.98, -.1, -.60), (.40, -.60, -1.75), (.40, -.3, -1.75), (.86, -.50, -1.75), (.86, -.25, -1.75))]), .08)
    v.add(v.box((-1.0, 1.0), (.0, .65), (-1.6, .5), .10), .08)
    for k in range(17):
        z = 1.62 - .20 * k
        P = [(-1.7, z - .26), (-.8, z - .06), (0, z), (.8, z - .06), (1.7, z - .26)]
        t = v.F * 0 - 9
        for (x0, z0), (x1, z1) in zip(P, P[1:]):
            t = np.maximum(t, v.hull([(x, y, q + e) for y in (-1.2, .15) for x, q in ((x0, z0), (x1, z1)) for e in (-.045, .045)]))
        v.F = np.maximum(np.minimum(v.F, -t), v.F - .075).astype(np.float32)
    v.cut(v.hull([(s * x, y, z) for s in (1, -1) for y in (-1.3, -.15) for x, z in ((.52, 1.02), (.66, .30), (.42, -.75), (.60, .75))]), .05)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.14, -.80, -.86), (.14, -.55, -.86), (.19, -.86, -1.72), (.19, -.60, -1.72))]), .03)
    v.add(v.box((-.68, .68), (-.80, -.30), (1.02, 1.20), .05), .03)
    return v.mesh()


def mask_skull():
    v = Mud((-.8, .8), (-1.0, .2), (-1.0, 1.15), .026)
    v.add(v.egg((0, -.22, .45), (.60, .52, .66))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.32, -.70, .10), (.40, -.2, .10), (.24, -.66, -.74), (.26, -.2, -.70))]), .10)
    for s in (1, -1):
        v.add(v.worm(C3((s * .05, -.70, .46), (s * .28, -.74, .56), (s * .52, -.52, .44)), .075), .05).add(v.worm(C3((s * .22, -.66, .04), (s * .44, -.54, .10), (s * .56, -.24, .24)), .075), .05)
        v.cut(v.egg((s * .25, -.74, .28), (.18, .28, .15)), .04).cut(v.egg((s * .05, -.78, .04), (.04, .16, .09)), .02)
    v.cut(v.box((-.28, .28), (-9, -.52), (-.44, -.41), .01), .01)
    for x in L(-.20, .20, 5):
        v.cut(v.box((x - .012, x + .012), (-9, -.55), (-.58, -.24), .005), .01)
    return v.mesh()


def mask_eyes():
    return balls([(s * .25, -.58, .28) for s in (1, -1)], .085, 14)


def tomb_beetle(vox=.032):
    """DB23_021 (beetle_legs, beetle_sun)."""
    v = Mud((-1.4, 1.4), (-1.1, .6), (-1.9, 1.3), vox)
    v.add(v.egg((0, 0, -.55), (1.12, .72, 1.22))).add(v.egg((0, -.02, .48), (.92, .60, .42)), .04).add(v.egg((0, -.05, .92), (.50, .42, .28)), .04)
    v.cut(v.box((-.022, .022), (-9, .1), (-1.8, .16)), .012)
    for s in (1, -1):
        v.cut(v.worm(C3((s * .06, -.62, .10), (s * .6, -.52, .16), (s * 1.05, -.1, .16)), .035), .02)
        for k in range(4):
            x = .24 + .22 * k
            v.cut(v.worm(C3((s * x, -.74, .0), (s * x * 1.08, -.74, -.7), (s * x * .8, -.60, -1.5)), .024), .02)
        v.add(v.egg((s * .40, -.22, 1.0), (.12, .14, .12)), .02)
        v.add(v.hull([(s * .10, -.12, 1.10), (s * .34, -.12, 1.06), (s * .30, -.10, 1.22), (s * .12, -.10, 1.24), (s * .10, .05, 1.10), (s * .34, .05, 1.06)]), .02)
    v.F = np.minimum(v.F, .32 - v.Y).astype(np.float32)
    return v.mesh()


def beetle_legs():
    out = []
    for s in (1, -1):
        for P, r in ((((.7, 0, .55), (1.35, -.20, .95), (1.30, -.25, 1.60), (.98, -.20, 1.78)), .10), (((.95, .0, -.2), (1.60, -.25, .05), (1.95, -.10, -.35)), .085), (((.95, 0, -.8), (1.60, -.25, -1.10), (1.55, -.10, -1.85), (1.75, -.05, -2.0)), .09)):
            Q = C3(*[(s * x, y, z) for x, y, z in P])
            out.append(tube(Q, L(r, r * .5, len(Q)), 10))
            for k in range(6, len(Q) - 3, 4):
                out.append(tube([Q[k], Q[k] + (s * .11, 0, .05)], [.035, .006], 6))
    return join(out)


def beetle_sun():
    return ball((0, -.18, 1.92), .46, 26)


def jar_dog(vox=.032):
    """The third of four (jar_seal, jar_inside)."""
    v = Mud((-1.2, 1.2), (-1.35, 1.0), (.18, 2.35), vox)
    v.add(v.lathe([(.35, .78), (.50, .82), (.62, .66)])).add(v.egg((0, .05, .95), (.56, .58, .58)), .06)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.28, -.35, 1.18), (.28, -.35, .82), (.13, -1.18, .92), (.12, -1.14, .74))]), .08).add(v.egg((0, -1.18, .90), (.11, .09, .08)), .03)
    for s in (1, -1):
        v.add(v.hull([(s * .14, -.10, 1.30), (s * .46, -.06, 1.14), (s * .20, .22, 1.30), (s * .44, .22, 1.16), (s * .40, .12, 2.22)]), .04).cut(v.hull([(s * .22, -.20, 1.42), (s * .40, -.18, 1.34), (s * .38, -.05, 1.95), (s * .30, .05, 1.42), (s * .38, .05, 1.38)]), .02)
        v.cut(v.egg((s * .27, -.50, 1.12), (.10, .12, .055), turn=-18 * s), .02).cut(v.worm([(s * .10, -1.2, .80), (s * .24, -.5, .84)], .022), .01)
    return v.mesh()


def jar_body():
    P = [(-1.95, 0), (-1.95, .62), (-1.86, .70), (-1.40, .92), (-.60, 1.10), (.02, 1.02), (.28, .84), (.36, .84), (.36, 0)]
    return turned(P, (0, 0, 0), 'z', 72)


def jar_seal():
    out = [turned([(z - .05, .0), (z - .05, r + .035), (z + .05, r + .035), (z + .05, 0)], (0, 0, 0), 'z', 72) for z, r in ((-1.44, .91), (-.60, 1.10), (.06, .99))]
    v = Mud((-.35, .35), (-1.3, -.9), (-1.2, -.75), .022)
    v.add(v.box((-.26, .26), (-1.19, -1.0), (-1.16, -.86), .03))
    return join(out + [v.mesh()])


def lily_column(vox=.036):
    """DB23_052: this one is holding up the red half."""
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-2.3, 2.3), vox)
    v.add(v.lathe([(-2.2, 1.12), (-1.95, 1.12), (-1.86, .92)])).add(v.lathe([(-1.9, .52), (-1.7, .66), (-1.0, .70), (.9, .56)]), .03)
    for k in range(8):
        a = TAU * k / 8
        v.add(v.worm(np.array([(.62 * math.cos(a), .62 * math.sin(a), -1.65), (.64 * math.cos(a), .64 * math.sin(a), -1.0), (.52 * math.cos(a), .52 * math.sin(a), .85)]), (.16, .19, .14)), .03)
        v.add(v.hull([(.40 * math.cos(a), .40 * math.sin(a), 1.0), *[(.86 * math.cos(a + d), .86 * math.sin(a + d), 1.55) for d in (-.24, .24)], *[(.70 * math.cos(a + d), .70 * math.sin(a + d), 1.55) for d in (-.24, .24)], (1.12 * math.cos(a), 1.12 * math.sin(a), 2.0), (.95 * math.cos(a), .95 * math.sin(a), 2.0)]), .03)
    for z in (.88, 1.0):
        v.add(v.lathe([(z - .05, .66), (z + .05, .66)]), .02)
    v.add(v.lathe([(1.0, .45), (1.9, .78), (2.0, .60)])).add(v.box((-.84, .84), (-.84, .84), (2.0, 2.22), .04))
    return rough(v, 4, .018).mesh()


def eye_door(vox=.032):
    """Behind the third stone from the left (door_eye)."""
    v = Mud((-1.8, 1.8), (-.75, .6), (-1.8, 1.8), vox)
    v.add(v.box((-1.6, 1.6), (-.20, .45), (-1.6, 1.6), .06))
    P = C3((-1.38, 0, .06), (-.70, 0, .52), (.06, 0, .62), (.80, 0, .34), (1.42, 0, .12), (.80, 0, -.10), (.06, 0, -.36), (-.60, 0, -.30), (-1.38, 0, .06))
    v.cut(v.hull([(x, y, z) for x, _, z in P for y in (-1, -.06)]), .02).add(v.worm(P + (0, -.24, 0), .085), .02)
    v.add(v.worm(C3((-1.40, -.24, .74), (-.7, -.24, 1.08), (.2, -.24, 1.14), (.95, -.24, .90), (1.42, -.24, .56)), (.12, .13, .13, .10, .06)), .02)
    v.add(v.worm(C3((-.26, -.24, -.38), (-.32, -.24, -.8), (-.54, -.24, -1.32)), (.11, .05)), .02).add(v.worm(C3((.36, -.24, -.34), (.62, -.24, -.86), (1.06, -.24, -1.14), (1.34, -.24, -.94), (1.20, -.24, -.70), (1.0, -.24, -.86)), (.11, .10, .09, .07, .06, .05)), .02)
    return rough(v, 6, .020).mesh()


def door_eye():
    return at(ball((0, 0, 0), .40, 26), (.02, -.16, .12))


def wrapped_hand(vox=.030):
    """It came up through the sand and has not let go (hand_nails, hand_ring)."""
    v = Mud((-1.4, 1.5), (-1.0, .9), (-2.3, 2.3), vox)
    v.add(v.worm([(0, .05, -2.15), (-.03, .02, -.75)], (.46, .40)), .05).add(v.hull([(x, y, z) for y in (-.18, .24) for x, z in ((-.42, -.70), (.36, -.70), (-.68, .36), (.62, .40))]), .14)
    for x, x2, l, y in ((-.55, -.86, 1.40, -.50), (-.18, -.26, 1.72, -.62), (.20, .26, 1.64, -.50), (.54, .80, 1.25, -.35)):
        v.add(v.worm(C3((x, .03, .30), ((x + x2) / 2, .10, .30 + l * .45), (x2, y * .4, .30 + l * .80), (x2, y, .30 + l)), (.19, .175, .155, .10)), .05)
    v.add(v.worm(C3((-.40, -.05, -.45), (-.92, -.25, -.10), (-1.10, -.55, .45)), (.21, .185, .12)), .08)
    rng = np.random.default_rng(3)
    for z, r in ((-1.9, .52), (-1.62, .50), (-1.36, .49), (-1.05, .47), (-.80, .47)):
        v.add(v.meet(v.hoop((0, .04, z + .0), r - .02, .10, 'z'), v.F * 0 + 9), .02)
    for a, z in ((.16, -.36), (-.12, -.10), (.14, .16)):
        v.add(v.worm(C3((-.66, .0, z - a), (-.3, -.26, z - a * .4), (.3, -.26, z + a * .4), (.68, .02, z + a), (.3, .33, z + a * .4), (-.3, .33, z - a * .4), (-.66, .0, z - a)), .085), .02)
    v.add(v.worm(C3((.40, -.15, -1.7), (.80, -.30, -1.9), (.86, -.10, -2.2)), (.06, .05)), .02)
    return v.mesh()


def hand_nails():
    v = Mud((-1.4, 1.2), (-1.0, .2), (.3, 2.3), .022)
    for x, y, z, u in ((-.86, -.50, 1.70, .02), (-.26, -.62, 2.02, .0), (.26, -.50, 1.94, 0), (.80, -.35, 1.55, 0), (-1.10, -.55, .45, -.1)):
        v.add(v.worm(C3((x, y + .06, z - .04), (x + u, y - .10, z + .05), (x + u, y - .24, z - .02)), (.075, .055, .010)))
    return v.mesh()


def hand_ring():
    return join([at(ring(.205, .05), (.235, .02, .88), (0, 8, 0)), ball((.25, -.22, .90), .11, 14)])


def pit_brazier(vox=.034):
    """DB23_100 (brazier_fire)."""
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-2.0, .95), vox)
    v.add(v.lathe([(-.35, .30), (-.20, .80), (.10, 1.16), (.42, 1.30), (.56, 1.30)])).cut(v.lathe([(-.05, .30), (.10, .86), (.42, 1.14), (9, 1.14)]), .03).add(v.lathe([(.46, 1.38), (.60, 1.38)]), .02).cut(v.lathe([(.30, 1.12), (9, 1.12)]), .02)
    for k in range(3):
        a = TAU * k / 3 + .5
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((1.22 * c, 1.22 * s, .40), (1.0 * c, 1.0 * s, -.30), (.55 * c, .55 * s, -.95), (1.02 * c, 1.02 * s, -1.75), (1.28 * c, 1.28 * s, -1.80)), (.12, .11, .10, .10, .12)), .03).add(v.egg((1.30 * c, 1.30 * s, .44), (.17, .17, .20)), .03)
    v.add(v.meet(v.hoop((0, 0, -.98), .56, .07, 'z'), v.F * 0 + 9), .03)
    return rough(v, 8, .012).mesh()


def brazier_fire():
    rng = np.random.default_rng(6)
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (-.1, .75), .034)
    for _ in range(34):
        a, r = rng.uniform(0, TAU), .95 * math.sqrt(rng.uniform())
        v.add(v.box((r * math.cos(a) - .16, r * math.cos(a) + .16), (r * math.sin(a) - .16, r * math.sin(a) + .16), (.1, .42 + .22 * (1 - r)), .07))
    return v.mesh()


# ================================================================ on a gun
def lily_brake(vox=.030):
    """Muzzle: it opens at night."""
    v = Mud((-.1, 3.5), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(v.lathe([(0, .74), (.30, .74), (.42, .66), (1.5, .64)], axis='x'))
    for x in (.42, .66, .90):
        v.add(v.meet(v.hoop((x, 0, 0), .68, .075, 'x'), v.F * 0 + 9), .01)
    for k in range(10):
        a = TAU * k / 10
        r = lambda x, q, d: (x, q * math.cos(a + d), q * math.sin(a + d))
        out = k % 2 == 0
        T, R = (3.2, 1.16) if out else (2.75, .95)
        v.add(v.hull([r(1.1, .52, 0), r(1.1, .74, 0), *[r(2.1, q, d) for q in (.62, .86) for d in (-.29, .29)], r(T, R, 0), r(T, R - .10, 0)]), .02)
    v.add(v.lathe([(1.0, .66), (2.2, .72)], axis='x')).cut(v.lathe([(-9, .47), (2.1, .47), (2.3, .56), (9, .72)], axis='x'), .01)
    return v.mesh()


def lash_sight():
    """Top: it blinks when you do."""
    v = Mud((-.95, .95), (-1.45, 1.45), (-.05, 2.55), .028)
    v.add(v.box((-.80, .80), (-.50, .50), (0, .30), .05)).add(v.hull([(x, y, z) for x in (-.16, .16) for y, z in ((-.40, .28), (.40, .28), (-.22, .90), (.22, .90))]), .04)
    P = np.array([(0, a, c) for _, a, c in C3((0, -1.36, 1.46), (0, -.70, 2.0), (0, 0, 2.16), (0, .70, 2.0), (0, 1.36, 1.46), (0, .70, .98), (0, 0, .82), (0, -.70, .98), (0, -1.36, 1.46))])
    v.add(v.worm(P, .115), .02).add(v.worm(C3((0, -1.20, 2.02), (0, 0, 2.44), (0, 1.20, 2.02)), (.05, .10, .05)), .01)
    for s in (1, -1):
        v.add(v.worm([(0, s * .36, 2.10), (0, s * .42, 2.38)], .045), .01)
    return v.mesh()


def lash_mark():
    return join([at(ring(.30, .024), (0, 0, 1.48), (0, 0, 90)), ball((0, 0, 1.48), .038, 9)] + [tube([(0, .30 * c, 1.48 + .30 * s), (0, .60 * c, 1.48 + .56 * s)], .018, 6) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))])


def side_beetle():
    """Side: holding the sun. It does not get tired."""
    v = Mud((-1.0, 1.0), (-.05, .5), (-.42, .42), .030)
    v.add(v.box((-.85, .85), (0, .22), (-.32, .32), .05))
    return join([v.mesh()])


_B = dict(to=(-.10, .42, 0), turn=(0, 0, 180), scale=.56)


def _lay(m):
    return at(at(m, (0, 0, 0), (0, 90, 0)), _B['to'], _B['turn'], scale=_B['scale'])


def side_shell():
    return _lay(tomb_beetle())


def side_legs():
    return _lay(beetle_legs())


def side_sun():
    return _lay(beetle_sun())


def hook_sword(vox=.030):
    """Under: for the opening of the mouth, and other places."""
    v = Mud((.5, 5.0), (-.25, .25), (-2.6, .2), vox)
    v.add(v.hull([(x, y, z) for y in (-.07, .07) for x, z in ((.7, -.36), (.7, -.62), (2.05, -.36), (2.05, -.62))]))
    c = (3.15, -1.02)
    n = 34
    for k in range(n - 1):
        T = [math.radians(155 - 205 * (k + q) / (n - 1)) for q in (0, 1)]
        w = [.17 + .20 * math.sin(math.pi * min(1, (k + q) / (n - 1) * 1.05) ** .9) for q in (0, 1)]
        P = []
        for t, q in zip(T, w):
            for r, y in ((1.02 - .16, .085), (1.02 - .16, -.085), (1.02 + .02, .075), (1.02 + .02, -.075), (1.02 + q, .008), (1.02 + q, -.008)):
                P.append((c[0] + r * 1.22 * math.cos(t), y, c[1] + r * math.sin(t)))
        v.add(v.hull(P), .01 if k else .05)
    return v.mesh()


def hook_grip():
    v = Mud((-.1, 1.8), (-.5, .5), (-.95, .1), .030)
    v.add(v.box((0, 1.6), (-.36, .36), (-.34, 0), .05)).add(v.box((.1, 1.5), (-.24, .24), (-.80, -.2), .08), .03)
    for k in range(6):
        v.cut(v.box((.18 + .22 * k, .215 + .22 * k), (-9, 9), (-9, -.40), .01), .02).add(v.box((.18 + .22 * k, .22 + .22 * k), (-.21, .21), (-.77, -.3), .02))
    return v.mesh()


def jar_mag():
    """Magazine: what they took out of him, in brass."""
    return turned([(-3.05, 0), (-3.05, .62), (-2.95, .70), (-2.3, .88), (-1.4, .95), (-.90, .84), (-.66, .70), (-.66, 0)], (0, 0, 0), 'z', 64)


def mag_collar():
    v = Mud((-1.1, 1.1), (-1.1, 1.1), (-3.2, .1), .030)
    v.add(v.box((-.72, .72), (-.44, .44), (-.72, 0), .05)).add(v.lathe([(-.80, .84), (-.58, .84)]), .02)
    for z, r in ((-1.40, .97), (-2.55, .84)):
        v.add(v.meet(v.hoop((0, 0, z), r, .06, 'z'), v.F * 0 + 9), .01)
    for s in (1, -1):
        v.add(v.worm(C3((s * .82, 0, -.75), (s * 1.0, 0, -1.4), (s * .90, 0, -2.5)), .055), .02)
    return v.mesh()


def mag_dog():
    v, f, b = jar_dog()
    v = np.asarray(v) * np.array((1.02, 1.02, .95), np.float32)
    v = np.c_[v[:, 0], -v[:, 1], -v[:, 2]] + np.array((0, 0, -2.62), np.float32)
    return at((v.astype(np.float32), f, b), (0, 0, 0), (0, 0, 180))


_hang = lambda p: at(p, (.05, 0, -1.98), (0, 6, 180), scale=.40)


def tiny_beetle():
    """It moved."""
    return _hang(tomb_beetle())


def tiny_legs():
    return _hang(beetle_legs())


def tiny_sun():
    return _hang(beetle_sun())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.04, 0, -1.02)], .24, .035)])


SHEET = dict(king_mask=(king_mask, 'glaze_blue', 0), tomb_beetle=(tomb_beetle, 'beetle_shell', 0), jar_dog=(jar_dog, 'black_pitch', 0), lily_column=(lily_column, 'tomb_red', 0), eye_door=(eye_door, 'tomb_sand', 0), wrapped_hand=(wrapped_hand, 'grave_linen', 0), pit_brazier=(_tipped(pit_brazier), 'tomb_iron', 0))
WITH = dict(king_mask=[('mask_skull', mask_skull, 'dry_skull'), ('mask_eyes', mask_eyes, 'eye_red')], tomb_beetle=[('beetle_legs', beetle_legs, 'tomb_iron'), ('beetle_sun', beetle_sun, 'eye_red')], jar_dog=[('jar_body', jar_body, 'glaze_white'), ('jar_seal', jar_seal, 'tomb_brass')], eye_door=[('door_eye', door_eye, 'eye_red')], wrapped_hand=[('hand_nails', hand_nails, 'black_pitch'), ('hand_ring', hand_ring, 'tomb_brass')], pit_brazier=[('brazier_fire', _tipped(brazier_fire), 'tomb_vein')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    LilyBrake=dict(tag='Opens at Night', place='muzzle', size=2, does=dict(kick=.80, hurt=1.05, long=3.2), parts=[('lily', lily_brake, 'tomb_brass', 0.0)]),
    LashSight=dict(tag='Do Not Blink', place='top', size=2, does=dict(sight=(0, 0, 1.48)), parts=[('eye', lash_sight, 'tomb_iron', 0.0), ('mark', lash_mark, 'eye_red', 0.0)]),
    SunPusher=dict(tag='Does Not Get Tired', place='side', size=2, does=dict(light=1), parts=[('plate', side_beetle, 'tomb_brass', 0.0), ('shell', side_shell, 'beetle_shell', 0.0), ('legs', side_legs, 'tomb_iron', 0.0), ('sun', side_sun, 'sun_amber', 0.0)]),
    HookSword=dict(tag='Opening of the Mouth', place='under', size=3, does=dict(blade=100), parts=[('blade', hook_sword, 'tomb_brass', 0.0), ('grip', hook_grip, 'black_pitch', 0.0)]),
    JarMag=dict(tag='What They Took Out', place='magazine', size=2, does=dict(more=45), parts=[('jar', jar_mag, 'glaze_white', 0.0), ('collar', mag_collar, 'tomb_brass', 0.0), ('dog', mag_dog, 'black_pitch', 0.0)]),
    TinyBeetle=dict(tag='It Moved', place='charm', size=1, does={}, parts=[('shell', tiny_beetle, 'beetle_shell', 0.0), ('legs', tiny_legs, 'tomb_iron', 0.0), ('sun', tiny_sun, 'eye_red', 0.0), ('chain', tiny_ring, 'tomb_brass', 0.0)]))
