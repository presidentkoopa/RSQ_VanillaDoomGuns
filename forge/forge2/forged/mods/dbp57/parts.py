"""DBP 57, Shatter Realm: its own fittings: pieces of a base, and what is between them. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _cells(n, m, hx, hy, seed, jit=.26):
    """A flat broken into pieces: [(middle, corners)]."""
    from scipy.spatial import Voronoi
    rng = np.random.default_rng(seed)
    sx, sy = 2 * hx / n, 2 * hy / m
    P = np.array([(-hx + sx * (i + .5) + rng.uniform(-jit, jit) * sx, -hy + sy * (j + .5) + rng.uniform(-jit, jit) * sy) for i in range(n) for j in range(m)])
    V = Voronoi(np.r_[P, np.c_[-2 * hx - P[:, 0], P[:, 1]], np.c_[2 * hx - P[:, 0], P[:, 1]], np.c_[P[:, 0], -2 * hy - P[:, 1]], np.c_[P[:, 0], 2 * hy - P[:, 1]]])
    return [(P[k], V.vertices[V.regions[V.point_region[k]]]) for k in range(len(P))]


def loose_floor(vox=.034):
    """Four metres of corridor, with no corridor (floor_rock, floor_light)."""
    v = Mud((-1.9, 1.9), (-1.5, 1.5), (-.2, 1.5), vox)
    rng = np.random.default_rng(2)
    for c, R in _cells(4, 3, 1.62, 1.22, 5):
        q = np.hypot(c[0] / 1.62, c[1] / 1.22)
        z = -.02 + rng.uniform(-.03, .03) - .12 * q
        v.add(v.hull([(*(c + (p - c) * .94 + c * .05), z + h) for p in R for h in (0, .15)]), .01)
    v.add(v.hull([(x, y, z) for x in (-1.5, -1.30) for y in (.2, 1.2) for z in (.05, 1.25 - .5 * (y < .5))]), .02).add(v.hull([(x, y, z) for x in (-1.5, -.35) for y in (1.02, 1.2) for z in (.05, 1.25 - .55 * (x > -.6))]), .02)
    for z in (.45, .80):
        v.add(v.box((-1.32, -.55), (.98, 1.03), (z - .04, z + .04), .01))
    return v.mesh()


def floor_rock():
    v = Mud((-1.9, 1.9), (-1.5, 1.5), (-1.9, .1), .036)
    rng = np.random.default_rng(8)
    for c, R in _cells(4, 3, 1.62, 1.22, 5):
        q = np.hypot(c[0] / 1.62, c[1] / 1.22)
        d = max(.25, 1.5 * (1 - q * .8)) + rng.uniform(-.1, .3)
        v.add(v.hull([(*(c + (p - c) * .90 + c * .05), -.08 - .12 * q) for p in R] + [(*(c * .8 + (p - c) * .32), -.12 - d) for p in R]), .02)
    return rough(v, 6, .055).mesh()


def floor_light():
    out = []
    rng = np.random.default_rng(4)
    v = Mud((-1.7, 1.7), (-1.3, 1.3), (-.35, .2), .032)
    v.add(v.box((-1.45, 1.45), (-1.05, 1.05), (-.14, -.02), .02))
    out.append(v.mesh())
    for _ in range(7):
        c = np.array((rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1), rng.uniform(-1.9, -1.2)))
        out.append(ball(tuple(c), rng.uniform(.04, .09), 8))
    return join(out)


def torn_door(vox=.032):
    """DBX_0100: half of it (door_far, door_light)."""
    v = Mud((-1.9, 1.9), (-.7, .7), (-2.0, 2.0), vox)
    J = [(.05, 1.85), (-.15, 1.2), (.15, .7), (-.25, .15), (.10, -.4), (-.18, -1.0), (.05, -1.85)]
    P = [(-1.7, 1.85)] + [(x - .22, z) for x, z in J] + [(-1.7, -1.85)]
    for a, b2 in zip(P[1:], P[2:-1]):
        v.add(v.hull([(x, y, z) for y in (-.26, .26) for x, z in ((-1.7, a[1]), (-1.7, b2[1]), a, b2)]))
    v.cut(v.hull([(x, y, z) for y in (-1, -.14) for x, z in ((-1.35, 1.45), (-.75, 1.45), (-1.0, .2), (-1.35, .2))]), .03).cut(v.box((-1.40, -.62), (-9, -.16), (-1.40, -.30), .04), .02)
    for k in range(4):
        v.add(v.box((-1.36, -.66), (-.24, -.1), (-1.30 + .25 * k, -1.18 + .25 * k), .02))
    for z in (1.66, -1.66):
        v.add(v.egg((-1.5, -.27, z), (.08, .06, .08))).add(v.egg((-.70, -.27, z), (.08, .06, .08)))
    return v.mesh()


def door_far():
    v = Mud((-1.0, 2.3), (-.9, .9), (-2.2, 2.2), .032)
    J = [(.05, 1.85), (-.15, 1.2), (.15, .7), (-.25, .15), (.10, -.4), (-.18, -1.0), (.05, -1.85)]
    P = [(x + .20, z) for x, z in J]
    for a, b2 in zip(P, P[1:]):
        v.add(v.hull([(x, y, z) for y in (-.26, .26) for x, z in ((1.55, a[1]), (1.55, b2[1]), a, b2)]))
    v.cut(v.hull([(x, y, z) for y in (-1, -.14) for x, z in ((1.22, 1.45), (.70, 1.45), (.90, .2), (1.22, .2))]), .03).cut(v.box((.52, 1.26), (-9, -.16), (-1.40, -.30), .04), .02)
    for k in range(4):
        v.add(v.box((.56, 1.22), (-.24, -.1), (-1.30 + .25 * k, -1.18 + .25 * k), .02))
    return at(v.mesh(), (.12, .10, .16), (3, -5, -7))


def door_light():
    J = [(.05, 1.75), (-.15, 1.2), (.15, .7), (-.25, .15), (.10, -.4), (-.18, -1.0), (.05, -1.75)]
    v = Mud((-.8, .9), (-.3, .4), (-1.9, 1.9), .028)
    for a, b2 in zip(J, J[1:]):
        v.add(v.hull([(x + s, y, z) for s in (-.30, .34) for y in (.04, .14) for x, z in (a, b2)]))
    rng = np.random.default_rng(3)
    for _ in range(11):
        z = rng.uniform(-1.6, 1.6)
        x = np.interp(z, [q[1] for q in J[::-1]], [q[0] for q in J[::-1]])
        v.add(v.worm(C3((x - .24, .0, z), (x, -.16, z + rng.uniform(-.1, .1)), (x + .28, .0, z + rng.uniform(-.12, .16))), (.022, .034, .022)), .01)
    return v.mesh()


def dead_screen(vox=.030):
    """DBX_0027 (screen_glass, screen_map)."""
    v = Mud((-1.8, 1.8), (-1.1, 1.0), (-1.6, 1.5), vox)
    v.add(v.box((-1.5, 1.5), (-.62, .20), (-.95, 1.25), .10)).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.3, .1, -.7), (1.3, .1, 1.0), (.8, .85, -.4), (.8, .85, .7))]), .06)
    v.cut(v.box((-1.26, 1.26), (-9, -.42), (-.66, 1.02), .08), .03).add(v.box((-1.0, 1.0), (-.75, .55), (-1.42, -1.18), .05), .02).add(v.box((-.30, .30), (-.25, .25), (-1.3, -.85), .04), .04)
    for k in range(5):
        v.add(v.box((.20 + .22 * k, .34 + .22 * k), (-.70, -.55), (-.87, -.77), .02), .01)
    return rough(v, 4, .010).mesh()


def screen_glass():
    v = Mud((-1.4, 1.4), (-.75, -.3), (-.8, 1.2), .026)
    rng = np.random.default_rng(14)
    for c, R in _cells(5, 4, 1.24, .82, 9):
        if c[0] > .55 and c[1] > .25:
            continue
        t = rng.uniform(-.05, .05, 2)
        v.add(v.hull([(p[0], -.50 + t[0] * (p[0] - c[0]) + t[1] * (p[1] - c[1]) + y, p[1] + .18) for p in c + (R - c) * .965 for y in (-.02, .02)]))
    return v.mesh()


def screen_map():
    def draw(b, m):
        K._dot(b, m, (0, 0), .74, line=.05), K._dot(b, m, (0, 0), .40, line=.04), K._line(b, m, [(-1.1, 0), (1.1, 0)], .035), K._line(b, m, [(0, -.75), (0, .75)], .035)
        for c, r in (((-.46, .34), .20), ((.52, .24), .16), ((.18, -.44), .20), ((-.60, -.32), .12)):
            K._poly(b, m, [K.pol(r * (1 if k % 2 else .7), TAU * k / 7, c) for k in range(7)])
    return at(fret(draw, 1.16, thick=.04, tall=.80, vox=.020), (0, -.56, .18))


def lamp_slab(vox=.030):
    """DBX_0039: off the ceiling, still on (slab_lamps, slab_cable)."""
    v = Mud((-1.9, 1.9), (-.7, .7), (-1.4, 1.4), vox)
    v.add(v.box((-1.65, 1.65), (-.28, .34), (-1.10, 1.10), .07)).cut(v.box((-1.44, 1.44), (-9, -.12), (-.90, .90), .05), .02)
    for x in (-.48, .48):
        v.add(v.box((x - .06, x + .06), (-.30, .0), (-.95, .95), .02), .01)
    v.cut(v.hull([(x, y, z) for y in (-1, 1) for x, z in ((1.25, 1.2), (1.75, 1.2), (1.75, .55), (1.48, .82))]), .01)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.55, s * 1.80)), (-.10, .20), (-.6, -.3), .03), .02)
    return rough(v, 7, .010).mesh()


def slab_lamps():
    v = Mud((-1.6, 1.6), (-.35, .1), (-1.0, 1.0), .028)
    for x in (-.96, 0, .96):
        for j, z in enumerate((-.62, -.21, .21, .62)):
            if (x, j) == (.96, 3):
                continue
            v.add(v.box((x - .36, x + .36), (-.24, -.04), (z - .16, z + .16), .07))
    return v.mesh()


def slab_cable():
    out = [tube(C3((-1.2, .30, 1.0), (-1.25, .35, 1.5), (-.9, .3, 1.85), (-.95, .25, 2.15)), .07, 10), tube(C3((-.9, .30, 1.0), (-.8, .4, 1.4), (-.95, .3, 1.7), (-.80, .28, 1.95)), .055, 10)]
    for k in range(5):
        a = TAU * k / 5
        out.append(tube([(-.95, .25, 2.15), (-.95 + .10 * math.cos(a), .25 + .10 * math.sin(a), 2.32)], [.014, .010], 5))
    return join(out)


def held_pillar(vox=.034):
    """The top half is ours (pillar_light, pillar_far)."""
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (-2.1, -.0), vox)
    v.add(v.box((-.62, .62), (-.62, .62), (-1.7, 9), .08)).add(v.box((-.92, .92), (-.92, .92), (-1.95, -1.55), .08), .04)
    for s in (1, -1):
        v.cut(v.box((-.20, .20), sorted((s * .50, s * 9)), (-1.4, 9), .03), .02).cut(v.box(sorted((s * .50, s * 9)), (-.20, .20), (-1.4, 9), .03), .02)
    rng = np.random.default_rng(3)
    for c, R in _cells(4, 4, .9, .9, 6):
        z = -.42 + rng.uniform(-.16, .22)
        v.cut(v.hull([(*p, z) for p in R] + [(*p, 9) for p in R]), .0)
    return rough(v, 5, .010).mesh()


def pillar_far():
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (.0, 2.1), .034)
    v.add(v.box((-.62, .62), (-.62, .62), (-9, 1.7), .08)).add(v.box((-.92, .92), (-.92, .92), (1.55, 1.95), .08), .04)
    for z in (.95, 1.25):
        v.add(v.box((-.68, .68), (-.68, .68), (z - .05, z + .05), .03))
    rng = np.random.default_rng(3)
    for c, R in _cells(4, 4, .9, .9, 6):
        z = .42 + rng.uniform(-.16, .22)
        v.cut(v.hull([(*p, z) for p in R] + [(*p, -9) for p in R]), .0)
    return at(v.mesh(), (.12, 0, .06), (0, 6, 14))


def pillar_light():
    v = Mud((-.8, .8), (-.8, .8), (-1.0, 1.1), .028)
    v.add(v.worm(C3((0, 0, -.8), (.06, .02, 0), (.10, 0, .9)), (.36, .15, .36)), .02)
    rng = np.random.default_rng(6)
    for k in range(9):
        a = TAU * k / 9 + .2
        v.add(v.worm(C3((.46 * math.cos(a), .46 * math.sin(a), -.55), (.30 * math.cos(a + .5), .30 * math.sin(a + .5), 0), (.10 + .46 * math.cos(a + 1.0), .46 * math.sin(a + 1.0), .62)), (.05, .028, .05)), .02)
    out = [v.mesh()]
    for _ in range(8):
        a = rng.uniform(0, TAU)
        out.append(ball((.62 * math.cos(a), .62 * math.sin(a), rng.uniform(-.25, .3)), rng.uniform(.03, .06), 8))
    return join(out)


def lift_jack(vox=.030):
    """It is meant for lorries. It has the north wing (jack_piston, jack_lamp)."""
    v = Mud((-1.7, 1.7), (-1.1, 1.1), (-1.7, .5), vox)
    v.add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((1.45, .90, -1.55), (1.45, .90, -1.30), (.85, .62, -.75), (.72, .52, .10))]), .02).add(v.lathe([(-.2, .46), (.35, .46)]), .04)
    for s in (1, -1):
        v.cut(v.hull([(s * x, y, z) for y in (-9, -.52) for x, z in ((1.0, -1.18), (.60, -1.18), (.48, -.62), (.72, -.72))]), .03)
        v.add(v.rody(s * 1.18, -1.42, .17, -1.0, -.8, .03), .02)
    v.cut(v.box((-.34, .34), (-9, -.62), (-1.18, -.72), .04), .02)
    return rough(v, 8, .010).mesh()


def jack_piston():
    return join([turned([(.2, 0), (.2, .30), (1.22, .30), (1.24, .42), (1.40, .42), (1.42, .70), (1.62, .74), (1.62, 0)], (0, 0, 0), 'z', 40)])


def jack_lamp():
    return join([at(slab((-.30, .30), (-.05, .04), (-.18, .18), .03), (0, -.66, -.95))] + [tube(C3((s * .62, -.2, .1), (s * .80, -.2, .7), (s * .42, -.1, 1.45)), .035, 8) for s in (1, -1)])


def rung_ladder(vox=.030):
    """MIDLADD1: from here to nearly there (ladder_moss)."""
    v = Mud((-1.2, 1.2), (-.6, .6), (-2.1, 2.1), vox)
    for x, z0, z1 in ((-.72, -1.95, 1.95), (.72, -1.95, .72)):
        v.add(v.box((x - .11, x + .11), (-.16, .16), (z0, z1), .03))
    v.cut(v.hull([(x, y, z) for y in (-1, 1) for x, z in ((.5, .50), (1.0, .80), (1.0, 1.0), (.5, 1.0))])).cut(v.hull([(x, y, z) for y in (-1, 1) for x, z in ((-1.0, 1.62), (-.5, 1.90), (-.5, 2.2), (-1.0, 2.2))]))
    for k in range(6):
        z = -1.60 + .52 * k
        v.add(v.rodx(0, z, .075, -.70, .70 if k < 5 else -.05), .01)
    v.add(v.worm(C3((-.70, 0, 1.40), (-.20, .02, 1.36), (.18, -.10, 1.16)), (.075, .07, .06)), .01)
    return rough(v, 2, .012).mesh()


def ladder_moss():
    v = Mud((-1.3, 1.3), (-.6, .6), (-2.3, 1.9), .032)
    rng = np.random.default_rng(6)
    for _ in range(34):
        s = rng.choice((-1, 1))
        z = rng.uniform(-1.95, -.2)
        v.add(v.egg((s * .72 + rng.uniform(-.12, .12), rng.uniform(-.18, .02), z), (.14, .10, .16)), .04)
    for x, z, l in ((-.45, -1.62, .42), (.30, -1.10, .34), (.05, -1.62, .30), (-.2, -.58, .26)):
        v.add(v.egg((x, -.04, z), (.24, .11, .10)), .04).add(v.worm([(x, -.08, z), (x + .03, -.10, z - l)], (.06, .012)), .03)
    return v.mesh()


# ================================================================ on a gun
_CUTS = (.95, 1.75, 2.55)


def apart_brake(vox=.028):
    """Muzzle: four pieces. It worked better after."""
    v = Mud((-.1, 3.7), (-1.1, 1.1), (-1.1, 1.1), vox)
    rng = np.random.default_rng(57)
    X = [0] + list(_CUTS) + [3.4]
    for i, (a, b2) in enumerate(zip(X, X[1:])):
        o = (0, 0) if i == 0 else tuple(rng.uniform(-.07, .07, 2))
        w = v.F * 0 - 9
        w = np.maximum(w, v.hull([(x, o[0] + r * math.cos(TAU * (k + .5) / 8), o[1] + r * math.sin(TAU * (k + .5) / 8)) for x in (a + (.10 if i else 0), b2 - .10) for r in (.92,) for k in range(8)]))
        for k in range(10):
            t = TAU * k / 10
            for x, s in ((a + (.10 if i else 0), 1), (b2 - .10, -1)):
                if i == 0 and s == 1:
                    continue
                d = rng.uniform(.02, .14)
                w = np.minimum(w, -v.hull([(x - s * .2, q * math.cos(t + e), q * math.sin(t + e)) for q in (.2, 1.4) for e in (-.32, .32)] + [(x + s * d, q * math.cos(t), q * math.sin(t)) for q in (.2, 1.4)]))
        v.F = np.maximum(v.F, w).astype(np.float32)
    v.cut(v.lathe([(-9, .56), (9, .56)], axis='x'), .01)
    for k in range(4):
        t = TAU * (k + .5) / 4
        v.cut(v.worm([(1.35, 0, 0), (1.35, 1.2 * math.cos(t), 1.2 * math.sin(t))], .15), .02).cut(v.worm([(2.15, 0, 0), (2.15, 1.2 * math.cos(t), 1.2 * math.sin(t))], .15), .02)
    return v.mesh()


def apart_light():
    return bush([(.05, .47), (.05, .585), (3.30, .585), (3.30, .47)], n=56)


def pane_sight():
    """Top: most of a window. Aim between the cracks."""
    v = Mud((-.95, .95), (-1.3, 1.3), (-.05, 2.75), .028)
    v.add(v.box((-.80, .80), (-.50, .50), (0, .30), .05)).add(v.box((-.16, .16), (-1.14, 1.14), (.30, .56), .04), .03)
    for s, t in ((1, 2.45), (-1, 1.75)):
        v.add(v.hull([(x, s * y, z) for x in (-.14, .14) for y, z in ((.96, .4), (1.16, .4), (1.16, t), (.96, t - .22))]), .02)
    v.add(v.hull([(x, y, z) for x in (-.14, .14) for y, z in ((1.16, 2.45), (1.16, 2.26), (.20, 2.50), (.34, 2.30))]), .02)
    return rough(v, 3, .010).mesh()


def pane_glass():
    v = Mud((-.12, .12), (-1.1, 1.1), (.45, 2.4), .020)
    for c, R in _cells(5, 4, .98, .88, 21):
        z = c[1] + 1.40
        if np.hypot(c[0], z - 1.50) < .50 or (c[0] < -.3 and z > 1.75) or (c[0] < -.75 and z > 1.4):
            continue
        v.add(v.hull([(x, p[0], p[1] + 1.40) for p in c + (R - c) * .95 for x in (-.022, .022)]))
    return v.cut(v.rodx(0, 1.50, .42, -9, 9)).mesh()


def pane_mark():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .020, 6)
    return join([P((s * .12, 1.50), (s * .40, 1.50)) for s in (1, -1)] + [P((0, 1.10), (0, 1.38)), P((0, 1.62), (0, 1.90)), ball((0, 0, 1.50), .036, 9)])


def side_bank():
    """Side: two metres of ceiling, cut down. One of them flickers in time."""
    v = Mud((-1.6, 1.6), (-.05, .75), (-.65, .65), .028)
    v.add(v.box((-.90, .90), (0, .20), (-.30, .30), .04)).add(v.box((-1.35, 1.35), (.16, .56), (-.50, .50), .06), .02).cut(v.box((-1.20, 1.20), (.44, 9), (-.36, .36), .04), .02)
    v.cut(v.hull([(x, y, z) for y in (-1, 2) for x, z in ((1.05, .6), (1.45, .6), (1.45, .12), (1.22, .30))]), .01)
    for x in (-.42, .42):
        v.add(v.box((x - .04, x + .04), (.4, .58), (-.4, .4), .01), .01)
    return v.mesh()


def bank_lamps():
    v = Mud((-1.4, 1.4), (.3, .7), (-.5, .5), .024)
    for x in (-.80, 0, .80):
        for z in (-.18, .18):
            if (x, z) == (.80, .18):
                continue
            v.add(v.box((x - .32, x + .32), (.40, .53), (z - .13, z + .13), .05))
    return v.mesh()


def floor_shard(vox=.026):
    """Under: a piece of the window on level three. Either level three."""
    v = Mud((.8, 5.2), (-.3, .3), (-1.8, .0), vox)
    P = [((1.2, -.30), (1.2, -1.10)), ((2.0, -.22), (2.1, -1.36)), ((3.1, -.36), (3.0, -1.18)), ((4.0, -.52), (3.8, -1.24)), ((5.0, -.98), (4.7, -1.10))]
    for (a, b2), (c, d) in zip(P, P[1:]):
        m = lambda p, q, t: ((p[0] * (1 - t) + q[0] * t), (p[1] * (1 - t) + q[1] * t))
        v.add(v.hull([(p[0], s * w, p[1]) for p, w in ((a, .012), (b2, .010), (c, .012), (d, .010), (m(a, b2, .40), .13), (m(c, d, .45), .10)) for s in (1, -1)]))
    return v.mesh()


def shard_clamp():
    v = Mud((-.1, 2.2), (-.6, .6), (-1.4, .1), .030)
    v.add(v.box((0, 1.6), (-.36, .36), (-.32, 0), .05)).add(v.box((.2, 1.75), (-.27, .27), (-1.12, -.2), .06), .03)
    for x in (.55, 1.35):
        for s in (1, -1):
            v.add(v.rody(x, -.72, .13, *sorted((s * .2, s * .36)), .03), .01)
    for k in range(3):
        v.cut(v.box((.72 + .16 * k, .80 + .16 * k), (-9, 9), (-9, -.98), .01), .01)
    return v.mesh()


def twice_mag(vox=.030):
    """Magazine: in two places. Both of them are full."""
    v = Mud((-1.2, 1.2), (-.8, .8), (-4.2, .1), vox)
    J = lambda x: -1.95 + .12 * math.sin(7 * x) + .10 * math.sin(13 * x + 1)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05)).add(v.box((-.86, .86), (-.54, .54), (-1.9, -.6), .07), .03)
    X = L(-1.0, 1.0, 9)
    for a, b2 in zip(X, X[1:]):
        v.cut(v.hull([(x, y, z) for x in (a, b2) for y in (-1, 1) for z in (J(x), -4)]))
    w = Mud((-1.2, 1.2), (-.8, .8), (-4.2, .1), vox)
    w.add(w.box((-.86, .86), (-.54, .54), (-3.7, -1.6), .07))
    for z in (-2.7, -3.1, -3.5):
        for s in (1, -1):
            w.cut(w.box((-.60, .60), sorted((s * .46, s * 9)), (z - .07, z + .07), .02), .01)
    for a, b2 in zip(X, X[1:]):
        w.cut(w.hull([(x, y, z) for x in (a, b2) for y in (-1, 1) for z in (J(x), 1)]))
    return join([v.mesh(), at(w.mesh(), (.10, .03, -.28), (0, 4, 5))])


def twice_light():
    v = Mud((-.9, .9), (-.6, .6), (-2.8, -1.5), .028)
    v.add(v.box((-.62, .68), (-.34, .34), (-2.55, -1.7), .05))
    rng = np.random.default_rng(2)
    for _ in range(10):
        x, s = rng.uniform(-.6, .65), rng.choice((-1, 1))
        v.add(v.worm(C3((x, s * .46, -1.85), (x + .05, s * .56, -2.06), (x + rng.uniform(-.08, .12), s * .48, -2.3)), (.035, .025, .035)), .01)
    return v.mesh()


def tiny_realm(vox=.024):
    """Some assembly."""
    v = Mud((-1.0, 1.0), (-1.0, 1.0), (-3.1, -1.0), vox)
    rng = np.random.default_rng(27)
    c0 = np.array((0, 0, -2.05))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                if (i, j, k) == (0, 0, 0):
                    continue
                q = np.array((i, j, k)) * (.46 + .05 * rng.uniform()) + rng.normal(0, .025, 3)
                a = rng.normal(0, .10, 3)
                R = np.array([[1, -a[2], a[1]], [a[2], 1, -a[0]], [-a[1], a[0], 1]])
                C8 = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * .195
                if rng.random() < .3:
                    C8 = C8[1:]
                v.add(v.hull([tuple(c0 + q + R @ p) for p in C8]))
    return at(v.mesh(), (0, 0, 0), (0, 0, 28))


def tiny_core():
    return join([ball((0, 0, -2.05), .42, 20)])


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.38)], .26, .035)])


SHEET = dict(loose_floor=(_tip(loose_floor, 22, .95), 'rain_steel', 0), torn_door=(torn_door, 'rain_verd', 0), dead_screen=(dead_screen, 'rain_rust', 0), lamp_slab=(lamp_slab, 'rain_dark', 0), held_pillar=(held_pillar, 'rain_steel', 0), lift_jack=(lift_jack, 'stripe_rust', 0), rung_ladder=(rung_ladder, 'far_umber', 0))
WITH = dict(rung_ladder=[('ladder_moss', ladder_moss, 'realm_moss')], loose_floor=[('floor_rock', _tip(floor_rock, 22, .95), 'broken_crete'), ('floor_light', _tip(floor_light, 22, .95), 'realm_light')], torn_door=[('door_far', door_far, 'far_peach'), ('door_light', door_light, 'realm_light')], dead_screen=[('screen_glass', screen_glass, 'shatter_glass'), ('screen_map', screen_map, 'realm_light')], lamp_slab=[('slab_lamps', slab_lamps, 'bank_yellow'), ('slab_cable', slab_cable, 'bone_board')],
            held_pillar=[('pillar_far', pillar_far, 'far_peach'), ('pillar_light', pillar_light, 'realm_light')], lift_jack=[('jack_piston', jack_piston, 'rain_steel'), ('jack_lamp', jack_lamp, 'bank_red')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    ApartBrake=dict(tag='Worked Better After', place='muzzle', size=2, does=dict(kick=.75, long=3.4), parts=[('pieces', apart_brake, 'rain_steel', 0.0), ('light', apart_light, 'realm_light', 0.0)]),
    PaneSight=dict(tag='Most of a Window', place='top', size=2, does=dict(sight=(0, 0, 1.50)), parts=[('frame', pane_sight, 'rain_rust', 0.0), ('glass', pane_glass, 'shatter_glass', 0.0), ('mark', pane_mark, 'realm_light', 0.0)]),
    LampBank=dict(tag='Two Metres of Ceiling', place='side', size=2, does=dict(light=1), parts=[('case', side_bank, 'rain_dark', 0.0), ('lamps', bank_lamps, 'bank_yellow', 0.0)]),
    FloorShard=dict(tag='Either Level Three', place='under', size=3, does=dict(blade=100), parts=[('glass', floor_shard, 'shatter_glass', 0.0), ('clamp', shard_clamp, 'stripe_rust', 0.0)]),
    TwiceMag=dict(tag='In Two Places', place='magazine', size=2, does=dict(more=60), parts=[('halves', twice_mag, 'rain_verd', 0.0), ('light', twice_light, 'realm_light', 0.0)]),
    TinyRealm=dict(tag='Some Assembly', place='charm', size=1, does={}, parts=[('pieces', tiny_realm, 'far_peach', 0.0), ('core', tiny_core, 'realm_light', 0.0), ('chain', tiny_ring, 'rain_steel', 0.0)]))
