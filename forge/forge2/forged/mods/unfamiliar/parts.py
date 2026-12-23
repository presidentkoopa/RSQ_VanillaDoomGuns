"""Unfamiliar's own fittings: the usual things, out of a place where they grew instead of being made. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


def _flame(c, r, tall, n=26):
    P = np.array([(0, 0), (.08, .62), (.22, 1.0), (.40, .84), (.60, .46), (.82, .17), (1.0, .015)])
    v, f, b = turned([(z * tall, q * r) for z, q in spline(P, 5)], (0, 0, 0), 'z', n)
    v = v.copy()
    k = v[:, 2] / tall
    v[:, 0] += .26 * r * np.sin(k * 4.8) * k
    return v + np.array(c, np.float32), f, b


def rough(v, seed, by=.05, s=(1.6, 4.0)):
    """Cast in dirt: lumps all over what is there so far."""
    from scipy import ndimage as nd
    g = np.random.default_rng(seed).normal(0, 1, v.F.shape).astype(np.float32)
    n = sum(nd.gaussian_filter(g, q) / nd.gaussian_filter(g, q).std() for q in s) / len(s)
    v.F = v.F + n * by
    return v


# ================================================================ columns
def _bands(Z, r, w=.16, vox=.036, seed=1):
    v = Mud((-r - .5, r + .5), (-r - .5, r + .5), (Z[0][0] - .2, Z[-1][1] + .2), vox)
    for z0, z1 in Z:
        v.add(v.meet(v.lathe([(z0, r + .06), (z0 + .10, r + w), (z1 - .10, r + w), (z1, r + .06)]), v.F * 0 + 9))
        n = int(r * 8)
        for k in range(n):
            a = TAU * k / n + z0
            v.add(v.egg(((r + w) * math.cos(a), (r + w) * math.sin(a), (z0 + z1) / 2), (.13, .13, min(.17, (z1 - z0) * .42))), .05)
    return rough(v, seed, .035).mesh()


def column():
    """COL5A0: a short one, and what they left on it is still going (column_iron, column_heart, column_blood)."""
    return turned([(-1.85, 0), (-1.85, .95), (-1.0, .84), (.62, .84), (1.05, 1.02), (1.28, 1.34), (1.36, 1.38), (1.56, 1.38), (1.60, 1.32), (1.60, 0)], (0, 0, 0), 'z', 48)


def column_iron():
    return join([_bands([(-2.2, -1.42)], .95, .26, seed=3), _bands([(.10, .78)], .82, .14, seed=5)])


def column_heart(vox=.028):
    v = Mud((-.8, .85), (-.75, .7), (1.45, 3.05), vox)
    v.add(v.egg((.06, 0, 2.02), (.50, .44, .48))).add(v.egg((-.10, -.04, 1.82), (.34, .34, .34)), .14).add(v.egg((.26, .06, 2.24), (.34, .32, .30)), .12)
    v.add(v.worm(C3((.12, .0, 2.3), (.05, -.02, 2.62), (.32, .0, 2.88)), L(.17, .13, 15)), .08).add(v.worm(C3((-.10, .05, 2.2), (-.28, .0, 2.55), (-.24, .05, 2.80)), L(.12, .09, 15)), .07)
    v.cut(v.egg((.36, .0, 2.93), (.09, .14, .12)), .03).cut(v.egg((-.24, .05, 2.88), (.06, .06, .12)), .02)
    for P in (C3((-.35, -.34, 2.0), (-.05, -.46, 1.95), (.20, -.42, 1.72)), C3((.05, -.44, 2.35), (.18, -.44, 2.1), (.42, -.34, 1.9))):
        v.add(v.worm(P, L(.05, .025, 15)), .03)
    return v.mesh()


def column_blood():
    v = Mud((-1.2, 1.2), (-1.62, 1.0), (.35, 1.75), .030)
    v.add(v.egg((0, -.05, 1.60), (.86, .72, .055))).add(v.egg((.25, -.6, 1.60), (.45, .75, .05)), .05)
    for x, z in ((.18, .75), (.42, 1.05), (.0, 1.12), (.58, .55 + .6)):
        v.add(v.worm([(x, -1.18, 1.61), (x, -1.38, 1.56), (x, -1.41, 1.35), (x, -1.38, z)], [.09, .09, .07, .085]), .05)
    return v.mesh()


def flesh_pillar(vox=.036):
    """MELFA0: it joined the floor to the ceiling, and it pulls (pillar_iron)."""
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-2.2, 2.2), vox)
    z = L(-2.1, 2.1, 120)
    v.add(v.lathe(np.c_[z, .42 + .72 * (np.abs(z) / 2.1) ** 2.6]))
    rng = np.random.default_rng(4)
    for k in range(11):
        a, t, r = TAU * k / 11, rng.uniform(-1.1, 1.1), .20 * rng.uniform(.6, 1.1)
        Z = L(-2.05, 2.05, 24)
        R = .42 + .74 * (np.abs(Z) / 2.1) ** 2.6
        q = a + t * Z / 2.1
        v.add(v.worm(np.c_[R * np.cos(q), R * np.sin(q), Z], r * (.55 + .6 * np.abs(Z) / 2.1)), .08)
    for _ in range(4):
        a, zz = rng.uniform(0, TAU), rng.uniform(-.8, .8)
        v.cut(v.egg((.52 * math.cos(a), .52 * math.sin(a) - .2, zz), (.14, .16, .30)), .06)
    return v.mesh()


def pillar_iron():
    return join([_bands([(-2.5, -2.0)], 1.12, .14, seed=8), _bands([(2.0, 2.5)], 1.12, .14, seed=9)])


# ================================================================ lights
def head(c=(0, 0, 0), s=1.0, vox=.030, key=False):
    """A skull; key: the hard, cut one its keys are made of."""
    v = Mud((-1.1, 1.1), (-1.1, .95), (-1.4, 1.1), vox / s)
    if key:
        v.add(v.hull([(x * q, y, z) for q in (1, -1) for x, y, z in ((.86, .3, .55), (.62, .3, .98), (.62, -.45, .92), (.90, -.45, .35), (.72, -.62, -.18), (.55, .3, -.35), (.80, .3, -.05))]))
        v.add(v.hull([(x * q, y, z) for q in (1, -1) for x, y, z in ((.60, -.70, -.12), (.56, .1, -.2), (.40, -.72, -1.15), (.36, .0, -1.12))]), .05)
        for q in (1, -1):
            v.add(v.hull([(q * .10, -.92, .22), (q * .14, -.80, .52), (q * .92, -.52, .62), (q * .86, -.66, .30), (q * .5, -.3, .4), (q * .1, -.4, .3)]), .03)
            v.add(v.hull([(q * .30, -.86, -.30), (q * .78, -.62, -.06), (q * .80, -.50, -.34), (q * .40, -.72, -.58), (q * .3, -.3, -.3)]), .04)
        v.cut(v.eggs((.40, -.86, .08), (.25, .34, .15), turn=16), .03).cut(v.eggs((.08, -.92, -.26), (.055, .2, .12), turn=12), .02)
    else:
        v.add(v.egg((0, .05, .26), (.84, .84, .72))).add(v.box((-.44, .44), (-.72, .1), (-1.05, -.1), .14), .16)
        v.add(v.worms(C3((.06, -.80, .24), (.36, -.86, .34), (.74, -.50, .24)), .11), .07).add(v.worms(C3((.34, -.74, -.24), (.64, -.52, -.18), (.80, -.05, .04)), .11), .07)
        v.cut(v.eggs((.33, -.82, .04), (.23, .34, .19), turn=-8), .05).cut(v.eggs((.065, -.90, -.24), (.06, .2, .13), turn=12), .02)
    v.cut(v.box((-.42, .42), (-9, -.50), (-.80, -.76)), .015)
    for x in L(-.30, .30, 6):
        v.cut(v.box((x - .017, x + .017), (-9, -.60), (-1.0, -.56)), .015)
    return at(v.mesh(), c, scale=s)


def skull_stand(vox=.030):
    """CBRAA0: three candles, a twisted stem, three heads for feet and one in the middle to watch (stand_heads, stand_wax, stand_fire)."""
    v = Mud((-1.6, 1.6), (-.6, .6), (-2.2, 1.55), vox)
    z = L(-1.75, .55, 60)
    for k in range(3):
        a = TAU * k / 3 + z * 4.2
        v.add(v.worm(np.c_[.10 * np.cos(a), .10 * np.sin(a), z], .085), .02)
    for s in (1, -1):
        v.add(v.worm(C3((0, 0, .55), (s * .55, 0, .50), (s * 1.02, 0, .72), (s * 1.02, 0, 1.10)), .085), .04)
    v.add(v.worm([(0, 0, .5), (0, 0, 1.38)], .09), .04)
    for x, h in ((-1.02, 1.05), (0, 1.35), (1.02, 1.05)):
        v.add(v.lathe([(h, .14), (h + .10, .36), (h + .17, .38), (h + .17, .30)], c=(x, 0)), .03)
    return v.mesh()


def stand_heads():
    return join([head((0, -.10, .52), .32)] + [at(head((0, 0, 0), .46), (.50 * math.sin(a), -.50 * math.cos(a), -1.92), (0, 0, math.degrees(a))) for a in (-1.05, 0, 1.05)])


_WAX = ((-1.02, 1.18), (0, 1.48), (1.02, 1.18))


def stand_wax():
    return join([turned([(0, 0), (0, .17), (.62, .16), (.66, .10), (.62, 0)], (x, 0, h), 'z', 20) for x, h in _WAX])


def stand_fire():
    return join([_flame((x, 0, h + .62), .13, .58) for x, h in _WAX])


def lamp_post(vox=.030):
    """TLP2A0: the lamp in every corridor: bands, a coil, a square of light (post_bands, post_light)."""
    v = Mud((-.95, .95), (-.95, .95), (-2.5, 1.65), vox)
    v.add(v.lathe([(-2.4, .82), (-2.28, .88), (-2.12, .70), (-1.98, .44), (-1.85, .36), (.55, .36), (.62, .46), (.80, .50), (.92, .40)]))
    for z in (-1.55, -1.38, -1.21, -1.04):
        v.add(v.meet(v.hoop((0, 0, z), .36, .095, 'z'), v.F * 0 + 9), .02)
    P = lambda r, z: [(r * c, r * s, z) for c in (1, -1) for s in (1, -1)]
    v.add(v.hull(P(.44, .86) + P(.44, .98))).add(v.hull(P(.50, 1.50) + P(.36, 1.62)), .0)
    for c in (1, -1):
        for s in (1, -1):
            v.add(v.box((c * .40 - .05, c * .40 + .05), (s * .40 - .05, s * .40 + .05), (.9, 1.56), .01))
    return v.mesh()


def post_bands():
    return join([bush([(z0, .34), (z0, .44), (z0 + .05, .47), (z1 - .05, .47), (z1, .44), (z1, .34)], 'z') for z0, z1 in ((-.85, -.45), (-.30, .10), (.22, .46))])


def post_light():
    v = Mud((-.5, .5), (-.5, .5), (.85, 1.65), .026)
    v.add(v.box((-.38, .38), (-.38, .38), (.95, 1.54), .06))
    return v.mesh()


def fire_can(vox=.034):
    """FCANA0: a drum, holed, lit (can_fire, can_coal)."""
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (-1.75, .85), vox)
    v.add(v.lathe([(-1.62, .98), (-1.55, 1.04), (.60, 1.04), (.68, 1.0)]))
    for z in (-1.5, -.85, -.15, .58):
        v.add(v.meet(v.hoop((0, 0, z), 1.04, .075, 'z'), v.F * 0 + 9), .03)
    v.cut(v.lathe([(-1.3, .92), (9, .92)]), .03)
    rng = np.random.default_rng(6)
    for k in range(13):
        a, z = -math.pi / 2 + rng.uniform(-1.9, 1.9), rng.uniform(-1.3, .4)
        v.cut(v.egg((1.02 * math.cos(a), 1.02 * math.sin(a), z), (.13, .13, .13)), .03)
    return rough(v, 7, .012).mesh()


def can_fire():
    return join([_flame((0, 0, .1), .70, 2.1), _flame((.42, -.2, .1), .40, 1.45), _flame((-.45, .05, .1), .42, 1.6), _flame((-.1, -.45, .1), .34, 1.15)])


def can_coal():
    v = Mud((-.95, .95), (-.95, .95), (-1.4, .4), .036)
    v.add(v.lathe([(-1.35, .88), (.05, .88)]))
    for k in range(14):
        a, r = k * 2.4, .20 + .045 * k
        v.add(v.egg((r * math.cos(a), r * math.sin(a), .08), (.22, .22, .18)), .03)
    return v.mesh()


# ================================================================ what is in the walls
def spine_wall(vox=.036):
    """DRSPIN05: a piece out of one (spine_ribs, spine_bone)."""
    v = Mud((-2.1, 2.1), (-.65, .75), (-2.1, 2.1), vox)
    v.add(v.box((-1.95, 1.95), (-.10, .62), (-1.95, 1.95), .05)).add(v.box((-1.95, 1.95), (-.42, .1), (1.62, 1.95), .05)).add(v.box((-1.95, 1.95), (-.42, .1), (-1.95, -1.62), .05))
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.68, s * 1.95)), (-.42, .1), (-1.9, 1.9), .05))
    return rough(v, 11, .022).mesh()


def _axis():
    P = K.S((.08, 1.85), (-.34, 1.0), (.0, .20), (.36, -.60), (.02, -1.85))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    out = []
    for s in np.arange(.16, d[-1] - .1, .262):
        p = np.array([np.interp(s, d, P[:, j]) for j in (0, 1)])
        t = np.array([np.interp(s + .05, d, P[:, j]) - np.interp(s - .05, d, P[:, j]) for j in (0, 1)])
        out.append((p, t / np.hypot(*t)))
    return out


def spine_bone(vox=.030):
    v = Mud((-.95, .95), (-.65, .1), (-1.95, 1.95), vox)
    for p, t in _axis():
        n = np.array([-t[1], t[0]])
        q = lambda a, y, c=0: (p[0] + n[0] * a + t[0] * c, y, p[1] + n[1] * a + t[1] * c)
        v.add(v.worm([q(-.20, -.20), q(.20, -.20)], .125), .02).add(v.worm([q(0, -.25), q(0, -.52, .09)], [.09, .035]), .04)
        for s in (1, -1):
            v.add(v.worm([q(s * .16, -.22), q(s * .40, -.32, -.05)], [.08, .05]), .04)
    return v.mesh()


def spine_ribs():
    out = []
    for p, t in _axis():
        n = np.array([-t[1], t[0]])
        for s in (1, -1):
            Q = [p + n * s * .30, p + n * s * .72 + t * .05, p + n * s * 1.18 - t * .02, p + n * s * 1.62 - t * .16]
            Q = [(q[0], y, q[1]) for q, y in zip(Q, (-.24, -.36, -.30, -.10)) if abs(q[0]) < 1.72 and abs(q[1]) < 1.66]
            if len(Q) > 2:
                P = C3(*Q)
                out.append(tube(P, L(.075, .030, len(P)), 10))
    return join(out)


def lashed_crate(vox=.036):
    """E2CRA_6: a base crate with boards nailed over it (crate_boards, crate_nails)."""
    v = Mud((-1.65, 1.65), (-1.5, 1.5), (-1.65, 1.65), vox)
    v.add(v.box((-1.45, 1.45), (-1.25, 1.25), (-1.45, 1.45), .05))
    for x in L(-1.2, 1.2, 6)[:-1] + .24:
        v.cut(v.box((x - .035, x + .035), (-9, -1.18), (-9, 9))), v.cut(v.box((-9, 9), (x - .035, x + .035), (1.38, 9)))
        v.cut(v.box((1.38, 9), (x - .035, x + .035), (-9, 9)))
    return v.mesh()


def _board(P, y, half=.07):
    P = np.array(P, float)
    lo, hi = P.min(0) - .2, P.max(0) + .2
    v = Mud((lo[0], hi[0]), (y - half - .1, y + half + .1), (lo[1], hi[1]), .032)
    v.add(v.plate(P, half, .025, y=y))
    return v.mesh()


def crate_boards():
    out = [_board([(-1.62, 1.56), (1.60, 1.60), (1.60, 1.18), (-1.60, 1.14)], -1.33), _board([(-1.60, -1.12), (1.62, -1.16), (1.60, -1.58), (-1.62, -1.56)], -1.33), _board([(-1.60, -1.30), (-1.18, -1.40), (1.60, 1.10), (1.52, 1.42), (1.10, 1.40), (-1.60, -.92)], -1.46)]
    side = [_board([(-1.32, 1.56), (1.32, 1.58), (1.32, 1.18), (-1.32, 1.16)], 0), _board([(-1.32, -1.14), (1.32, -1.16), (1.32, -1.56), (-1.32, -1.58)], 0)]
    return join(out + [at(p, (1.53, 0, 0), (0, 0, 90)) for p in side])


def crate_nails():
    P = [(x, -1.41, z) for x in (-1.36, -.45, .45, 1.36) for z in (1.37, -1.36)] + [(-1.0, -1.54, -.92), (1.1, -1.54, .98)]
    return join([turned([(-.045, 0), (-.045, .05), (0, .065), (.03, .065), (.03, 0)], p, 'y', 10) for p in P])


def lift_gate(vox=.036):
    """ELEV2: a lift, with a pillar each side of it in case you missed it (gate_pillars, gate_lamps)."""
    v = Mud((-1.95, 1.95), (-.6, .6), (-2.1, 2.1), vox)
    v.add(v.box((-1.62, 1.62), (-.12, .45), (-1.95, 1.95), .06)).add(v.box((-1.62, 1.62), (-.40, .2), (1.55, 1.95), .07)).add(v.box((-1.62, 1.62), (-.40, .2), (-1.95, -1.68), .07))
    for s in (1, -1):
        for P in ([(.10, -1.5), (.10, 1.40), (.95, 1.40), (1.18, 1.18), (1.18, .52), (.82, .30), (.82, -.32), (1.18, -.55), (1.18, -1.5)],):
            v.add(v.plate([(s * x, z) for x, z in P], .13, .05, y=-.22), .02)
        for k in range(4):
            v.cut(v.box(sorted((s * .34, s * .92)), (-9, -.30), (.62 + .18 * k, .70 + .18 * k), .03), .02)
        v.cut(v.plate([(s * .34, -.62), (s * .92, -.72), (s * .92, -1.26), (s * .34, -1.26)], .08, .03, y=-.36), .03)
    for k in range(5):
        v.cut(v.box((-1.2 + .56 * k, -.96 + .56 * k), (-9, -.36), (1.68, 1.82), .03), .02)
    return v.mesh()


def gate_pillars():
    out = []
    for s in (1, -1):
        out += [turned([(-1.92, 0), (-1.92, .30), (-1.60, .32), (-1.52, .22), (1.52, .22), (1.60, .32), (1.92, .30), (1.92, 0)], (s * 1.42, -.42, 0), 'z', 24)] + [bush([(z - .07, .20), (z - .07, .29), (z + .07, .29), (z + .07, .20)], 'z', (s * 1.42, -.42, 0)) for z in (-.9, .9)]
    return join(out)


def gate_lamps():
    return join([ball((s * .82, -.30, -.99), .10, 12) for s in (1, -1)] + [turned([(-.10, 0), (-.10, .055), (.10, .055), (.10, 0)], (0, -.42, 1.75), 'x', 10)])


# ================================================================ what you pick up
def key_head():
    """RSKUA0: opens the red door. Which red door is your problem (key_brow, key_ring)."""
    return head((0, 0, 0), 1.55, .036)


def key_brow():
    v = Mud((-.6, .6), (-1.75, -.6), (.45, 1.65), .024)
    v.add(v.hull([(0, -1.34, 1.02)] + [(x, y, z) for x, y, z in ((0, -1.16, .74), (.26, -1.08, 1.02), (0, -.94, 1.32), (-.26, -1.08, 1.02), (0, -.7, .8), (0, -.7, 1.2))]))
    return v.mesh()


def goggles(vox=.032):
    """PVISA0: the dark, in green (goggle_eyes, goggle_strap)."""
    v = Mud((-2.0, 2.0), (-1.05, .85), (-1.0, 1.0), vox)
    v.add(v.box((-1.72, 1.72), (-.35, .45), (-.68, .68), .16)).add(v.box((-.42, .42), (-.55, .3), (.10, .82), .08), .05)
    for s in (1, -1):
        v.add(v.rody(s * .92, -.05, .68, -.82, .2, .08), .05).cut(v.rody(s * .92, -.05, .50, -9, -.52), .04)
        v.add(v.box(sorted((s * 1.55, s * 1.86)), (-.15, .5), (-.34, .34), .06), .03)
        for k in range(8):
            a = TAU * k / 8
            v.cut(v.egg((s * .92 + .69 * math.cos(a), -.68, -.05 + .69 * math.sin(a)), (.06, .13, .06)), .02)
    v.cut(v.egg((0, -.1, -.80), (.42, .8, .42)), .05).cut(v.box((-1.5, 1.5), (.2, 9), (-.45, .45), .1), .03)
    for k in range(3):
        v.cut(v.box((-.24, .24), (-9, -.50), (.26 + .16 * k, .33 + .16 * k), .02), .01)
    return v.mesh()


def goggle_eyes():
    return join([turned([(-.70, 0), (-.68, .22), (-.62, .38), (-.54, .49), (-.45, .49), (-.45, 0)], (s * .92, 0, -.05), 'y', 32) for s in (1, -1)])


def goggle_strap():
    out = []
    for s in (1, -1):
        P = C3((s * 1.80, .2, 0), (s * 1.95, .75, .05), (s * 1.45, 1.55, .10), (0, 1.95, .12))
        for q in (-.18, -.06, .06, .18):
            out.append(tube(P + (0, 0, q), .075, 8))
    return join(out + [ball((0, -.58, .62), .085, 12)])


def wire_eye():
    """CEYEA0: three wires, twisted, and an eye in them that turns (eye_ball, eye_iris, eye_foot)."""
    out = []
    for P, w in ((((-1.0, 1.75), (-.62, .95), (-.95, .0), (-1.05, -1.25)), .075), (((-1.65, 1.45), (-.40, 1.38), (.85, .80), (1.75, .12)), .085), (((-1.05, -1.25), (.10, -1.10), (1.0, -.55), (1.75, .12)), .075), (((-1.45, .85), (-.85, 1.25), (-.30, 1.05), (.15, 1.62)), .05), (((-.95, .0), (-.62, -.72), (.12, -.98), (.78, -.62)), .045)):
        Q = C3(*[(x, .16 * math.sin(3 * x + i), z) for i, (x, z) in enumerate(P)])
        w = w * np.minimum(1, np.minimum(np.arange(len(Q)) + 1, len(Q) - np.arange(len(Q))) / 4)
        out.append(tube(Q, w, 10))
    return at(join(out), (0, 0, .35))


def eye_ball():
    v, f, b = ball((0, 0, 0), 1, 28)
    return at((v * np.array((.62, .42, .40), np.float32), f, b), (.05, 0, .42))


def eye_iris():
    return turned([(-.46, 0), (-.45, .09), (-.43, .24), (-.40, .27), (-.30, .27), (-.30, 0)], (.05, 0, .42), 'y', 24)


def eye_foot():
    return join([turned([(-2.15, 0), (-2.15, .62), (-2.05, .70), (-1.96, .60), (-1.90, .30), (-1.60, .22), (-1.15, .20), (-1.10, .12), (-1.1, 0)], (-.55, 0, 0), 'z', 28), ball((-.55, 0, -1.02), .13, 12)])


def hell_tree(vox=.042):
    """TRE1A0: split down the front, and red in there (tree_wound)."""
    v = Mud((-1.85, 1.85), (-1.35, 1.35), (-2.45, 2.35), vox)
    z = L(-2.2, .5, 24)
    v.add(v.worm(np.c_[.12 * np.sin(z * 1.5), 0 * z, z], np.interp(z, (-2.2, -1.6, .5), (.95, .66, .46))))
    for P, w in ((((0, 0, .2), (-.55, .0, .95), (-1.15, -.1, 1.45), (-1.35, 0, 2.05)), (.34, .06)), (((.05, 0, .2), (.52, .05, 1.0), (.62, 0, 1.65), (1.15, .0, 2.15)), (.36, .06)), (((-.55, 0, .95), (-.35, .2, 1.55), (-.55, .2, 2.15)), (.20, .04)), (((.58, 0, 1.2), (1.1, -.2, 1.35), (1.55, -.2, 1.15)), (.17, .03)), (((0, .1, .3), (.1, .5, 1.1), (-.05, .7, 1.75)), (.28, .05)), (((-1.0, -.08, 1.35), (-1.45, -.3, 1.3), (-1.65, -.3, 1.6)), (.13, .03))):
        Q = C3(*P)
        v.add(v.worm(Q, L(*w, len(Q))), .10)
    for k in range(7):
        a = TAU * k / 7 + .2
        v.add(v.worm(C3((.5 * math.cos(a), .5 * math.sin(a), -1.75), (1.0 * math.cos(a), .85 * math.sin(a), -2.12), (1.6 * math.cos(a), 1.15 * math.sin(a), -2.32)), L(.30, .06, 15)), .12)
    v.cut(v.worm(C3((.10, -.50, .15), (.02, -.56, -.7), (.22, -.68, -1.55), (.42, -.82, -2.2)), L(.13, .34, 22)), .08)
    return rough(v, 13, .035, (1.3, 3.2)).mesh()


def tree_wound():
    P = C3((.10, -.27, .12), (.02, -.31, -.7), (.22, -.38, -1.55), (.42, -.46, -2.2))
    return tube(P, L(.12, .32, len(P)), 14)


# ================================================================ on a gun
def shaft_muzzle():
    """Muzzle: a column off the third floor, on its side, bored."""
    return bush([(.1, .52), (.1, .90), (1.0, .84), (2.4, .84), (3.0, 1.02), (3.35, 1.32), (3.45, 1.36), (3.72, 1.36), (3.78, 1.28), (3.78, .84), (3.55, .62), (3.0, .54)], n=48)


def shaft_iron():
    return join([at(_bands([(0, .80)], .86, .22, .034, 21), (0, 0, 0), (0, 90, 0)), at(_bands([(2.02, 2.62)], .82, .13, .034, 22), (0, 0, 0), (0, 90, 0)), bush([(3.70, .55), (3.70, .82), (3.84, .80), (3.86, .62), (3.80, .52)])])


def night_sight():
    """Top: a post and a notch, three green lamps. You can do this in the dark. You will have to."""
    v = Mud((-1.75, 1.85), (-.85, .85), (-.05, 1.75), .028)
    v.add(v.box((-1.6, 1.7), (-.52, .52), (0, .40), .06))
    v.add(v.hull([(x, y, z) for y in (-.68, .68) for x, z in ((-1.45, .3), (-.75, .3), (-.95, 1.50), (-1.45, 1.50))]), .03).cut(v.box((-9, -.6), (-.26, .26), (.98, 9), .02), .02)
    v.add(v.hull([(x, y, z) for y in (-.17, .17) for x, z in ((.85, .3), (1.55, .3), (1.42, 1.46), (1.12, 1.46))]), .03)
    for y in (-.46, .46):
        v.cut(v.rodx(y, 1.22, .13, -9, -1.30), .01)
    v.cut(v.rodx(0, 1.22, .12, .5, 1.26), .01)
    for k in range(5):
        v.cut(v.box((-.42 + .24 * k, -.30 + .24 * k), (-9, 9), (.34, 9), .01), .02)
    return v.mesh()


def night_dots():
    return join([turned([(-1.47, 0), (-1.47, .08), (-1.43, .115), (-1.28, .115), (-1.28, 0)], (0, y, 1.22), 'x', 16) for y in (-.46, .46)] + [turned([(1.04, 0), (1.04, .07), (1.08, .105), (1.28, .105), (1.28, 0)], (0, 0, 1.22), 'x', 16)])


_LP = dict(to=(.10, .95, .10), turn=(0, 90, 0), scale=.66)


def side_post():
    v = Mud((-.95, .9), (-.05, .95), (-.55, .75), .030)
    v.add(v.box((-.75, .70), (0, .24), (-.42, .62), .05))
    for x in (-.45, .40):
        v.add(v.box((x - .13, x + .13), (.1, .85), (-.16, .36), .05), .04)
    return join([v.mesh(), at(lamp_post(), **_LP)])


def side_bands():
    return at(post_bands(), **_LP)


def side_light():
    return at(post_light(), **_LP)


def spine_blade(vox=.032):
    """Under: a length of the wall. It is sharp because it is unhappy."""
    v = Mud((-.1, 7.3), (-.55, .55), (-2.35, .0), vox)
    n = 13
    for k in range(n):
        x, t = .5 + .44 * k, k / (n - 1)
        r = .30 * (1 - .55 * t)
        v.add(v.worm([(x, -.16 * (1 - t * .5), -.98), (x, .16 * (1 - t * .5), -.98)], r * .72), .03)
        v.add(v.worm([(x, 0, -1.0), (x + .18, 0, -1.45 + .30 * t), (x + .42, 0, -2.10 + .75 * t)], [r * .55, r * .34, .015]), .05)
        if x > 3.6:
            v.add(v.worm([(x, 0, -.95), (x + .22, 0, -.55 - .10 * t)], [r * .42, .015]), .04)
    v.add(v.worm([(.4, 0, -.98), (6.0, 0, -.98), (7.1, 0, -1.08)], [.13, .09, .012]), .06)
    return v.mesh()


def blade_glow():
    return join([ball((.72 + .44 * k, 0, -.98), .175 * (1 - .45 * k / 12), 10) for k in range(12)])


def blade_iron():
    return join([at(_bands([(x - .30, x + .30)], .40, .10, .032, s), (0, 0, -.98), (0, 90, 0)) for x, s in ((.85, 31), (2.75, 32))] + [_plateau()])


def _plateau():
    v = Mud((.1, 3.5), (-.55, .55), (-.75, .08), .032)
    v.add(v.box((.3, 3.3), (-.38, .38), (-.42, 0), .05))
    for x in (.85, 2.75):
        v.add(v.box((x - .28, x + .28), (-.42, .42), (-.70, -.1), .06), .03)
    return rough(v, 33, .010).mesh()


def flesh_mag():
    """Magazine: a piece of the pillar. It pulls, so the next round is always there."""
    v, f, b = flesh_pillar(.040)
    return at((v * np.array((.86, .62, .80), np.float32), f, b), (0, 0, -2.45))


def flesh_iron():
    v = Mud((-1.45, 1.45), (-1.1, 1.1), (-1.15, .1), .034)
    v.add(v.box((-1.12, 1.12), (-.74, .74), (-.80, 0), .06)).add(v.box((-1.25, 1.25), (-.86, .86), (-1.05, -.62), .10), .04)
    w = Mud((-1.45, 1.45), (-1.1, 1.1), (-4.5, -3.8), .034)
    w.add(w.box((-1.22, 1.22), (-.84, .84), (-4.35, -3.98), .10))
    rough(v, 41, .020)
    v.cut(v.box((-.90, .90), (-.48, .48), (-.45, 9), .03), .02)
    return join([v.mesh(), rough(w, 42, .020).mesh()])


def _tiny(p):
    return at(p, (.05, 0, -2.10), (0, 6, 180), scale=.52)


def tiny_key():
    """The yellow one. You have already been past the door."""
    return _tiny(key_head())


def tiny_brow():
    return _tiny(key_brow())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.04, 0, -1.32)], .26, .035)])


SHEET = dict(column=(column, 'shaft_moss', 0), flesh_pillar=(flesh_pillar, 'raw_muscle', 0), skull_stand=(skull_stand, 'shaft_amber', 0), lamp_post=(lamp_post, 'collar_iron', 0), fire_can=(fire_can, 'collar_iron', 0), spine_wall=(spine_wall, 'collar_iron', 0),
             lashed_crate=(lashed_crate, 'gate_blue', 0), lift_gate=(lift_gate, 'gate_red', 0), key_head=(key_head, 'key_steel', 0), goggles=(goggles, 'grip_black', 0), wire_eye=(wire_eye, 'glare_green', 0), hell_tree=(hell_tree, 'dead_bark', 0))
WITH = dict(column=[('column_iron', column_iron, 'collar_iron'), ('column_heart', column_heart, 'raw_muscle'), ('column_blood', column_blood, 'shaft_red')], flesh_pillar=[('pillar_iron', pillar_iron, 'collar_iron')], skull_stand=[('stand_heads', stand_heads, 'shaft_amber'), ('stand_wax', stand_wax, 'grip_black'), ('stand_fire', stand_fire, 'glare_gold')],
            lamp_post=[('post_bands', post_bands, 'gate_blue'), ('post_light', post_light, 'glare_blue')], fire_can=[('can_fire', can_fire, 'glare_gold'), ('can_coal', can_coal, 'split_fire')], spine_wall=[('spine_ribs', spine_ribs, 'glare_red'), ('spine_bone', spine_bone, 'key_steel')], lashed_crate=[('crate_boards', crate_boards, 'lash_plank'), ('crate_nails', crate_nails, 'key_steel')],
            lift_gate=[('gate_pillars', gate_pillars, 'key_steel'), ('gate_lamps', gate_lamps, 'glare_gold')], key_head=[('key_brow', key_brow, 'glare_red')], goggles=[('goggle_eyes', goggle_eyes, 'glare_green'), ('goggle_strap', goggle_strap, 'grip_black')], wire_eye=[('eye_ball', eye_ball, 'glare_red'), ('eye_iris', eye_iris, 'glare_gold'), ('eye_foot', eye_foot, 'collar_iron')], hell_tree=[('tree_wound', tree_wound, 'raw_muscle')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    ColumnChoke=dict(tag='Third Floor Column', place='muzzle', size=3, does=dict(hurt=1.15, kick=.8, long=3.9), parts=[('shaft', shaft_muzzle, 'shaft_red', 0.0), ('iron', shaft_iron, 'collar_iron', 0.0)]),
    NightSight=dict(tag='Three Green Lamps', place='top', size=1, does=dict(sight=(0, 0, 1.22)), parts=[('iron', night_sight, 'grip_black', 0.0), ('dots', night_dots, 'glare_green', 0.0)]),
    CorridorLamp=dict(tag='Corridor Lamp', place='side', size=2, does=dict(light=1), parts=[('post', side_post, 'collar_iron', 0.0), ('bands', side_bands, 'gate_blue', 0.0), ('light', side_light, 'glare_blue', 0.0)]),
    SpineBlade=dict(tag='Backbone', place='under', size=2, does=dict(blade=95), parts=[('bone', spine_blade, 'key_steel', 0.0), ('glow', blade_glow, 'glare_red', 0.0), ('iron', blade_iron, 'collar_iron', 0.0)]),
    FleshMag=dict(tag='It Pulls', place='magazine', size=2, does=dict(more=35), parts=[('meat', flesh_mag, 'raw_muscle', 0.0), ('iron', flesh_iron, 'collar_iron', 0.0)]),
    TinyKey=dict(tag='The Yellow Key', place='charm', size=1, does={}, parts=[('head', tiny_key, 'key_steel', 0.0), ('brow', tiny_brow, 'glare_gold', 0.0), ('chain', tiny_ring, 'collar_iron', 0.0)]))
