"""Eviternity II's own fittings: off a ship, out of a temple, and through a door. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


# ================================================================ past the door
def _feathers(v, spread, n0=(8, 7, 7), k0=1.0):
    for s in (1, -1):
        for (a0, a1, r, y), n in zip(((.55, 1.22, 2.15, .10), (-.05, .46, 2.0, .02), (-.80, -.22, 1.65, .10)), n0):
            for k in range(n):
                t = k / (n - 1)
                a, q = a0 + (a1 - a0) * t, r * (1 - .32 * abs(t - .55)) * k0
                p = lambda u, d, yy: (s * u * math.cos(a + d), yy + .05 * (k % 2), u * math.sin(a + d))
                P = C3(p(.45, -.1, y), p(q * .62, -.10, y - .22 * spread), p(q, .05, y + .12))
                v.add(v.worm(P, (.10, .115, .02)), .02)
        for a in (.30, .85, -.42):
            v.add(v.worm([(s * .35 * math.cos(a), .12, .35 * math.sin(a)), (s * 1.05 * math.cos(a), .10, 1.05 * math.sin(a))], (.20, .09)), .06)
    return v


def winged_orb(vox=.034):
    """FINTA0: be not afraid (orb_body, orb_eyes, orb_pupils)."""
    v = Mud((-2.35, 2.35), (-.65, .75), (-1.7, 2.25), vox)
    return _feathers(v, 1.0).mesh()


_EYES = [((0, -.62, 0), .22), ((-.42, -.46, .24), .095), ((.42, -.46, .24), .095), ((-.38, -.46, -.28), .095), ((.38, -.46, -.28), .095), ((0, -.44, .47), .085), ((0, -.44, -.47), .085), ((-.60, -.22, .02), .07), ((.60, -.22, .02), .07)]


def orb_body():
    v = Mud((-.85, .85), (-.9, .75), (-.85, .85), .026)
    v.add(v.egg((0, 0, 0), (.66, .62, .66)))
    for (x, y, z), r in _EYES:
        v.add(v.egg((x * .94, y * .94, z * .94), (r * 1.75, r * 1.3, r * 1.35)), .04).cut(v.egg((x * 1.05, y * 1.12, z * 1.05), (r * 1.30, r * 1.3, r * .95)), .02)
    return rough(v, 3, .010).mesh()


def orb_eyes():
    return join([ball((x * .98, y * .98, z * .98), r * 1.02, 18) for (x, y, z), r in _EYES])


def orb_pupils():
    out = []
    for (x, y, z), r in _EYES:
        d = np.array((x, y, z)) / np.linalg.norm((x, y, z))
        c = np.array((x, y, z)) * .98 + d * r * .93
        v, f, b = ball((0, 0, 0), 1, 12)
        out.append((v * np.array((r * .20, r * .22, r * .62), np.float32) + c.astype(np.float32), f, b))
    return join(out)


def torn_door(vox=.036):
    """OWARPE: stone round the edge, so that you know it was a wall (door_light, door_shards)."""
    v, rng = Mud((-1.85, 1.85), (-.6, .6), (-2.25, 2.25), vox), np.random.default_rng(5)
    v.add(v.box((-1.65, 1.65), (-.32, .32), (-2.05, 2.05), .05))
    P = [((1.02 + .30 * rng.uniform(-1, 1)) * math.cos(a), (1.45 + .34 * rng.uniform(-1, 1)) * math.sin(a)) for a in L(0, TAU, 19)[:-1]]
    v.cut(v.plate(P, 9, .02), .02)
    for x, z in ((-1.65, .7), (1.65, -.7), (-.6, -2.05), (.7, 2.05)):
        v.cut(v.worm([(x, -.34, z), (x * .72, -.34, z * .78)], .035), .02)
    for z in (-1.35, -.68, 0, .68, 1.35):
        v.cut(v.box((-9, 9), (-9, -.29), (z - .025, z + .025)), .01)
    return rough(v, 7, .024).mesh()


def door_light():
    v = Mud((-1.5, 1.5), (.0, .3), (-1.9, 1.9), .036)
    return v.add(v.box((-1.4, 1.4), (.08, .20), (-1.85, 1.85), .02)).mesh()


def door_shards():
    rng, out = np.random.default_rng(9), []
    for _ in range(9):
        a, r = rng.uniform(0, TAU), rng.uniform(.25, .75)
        c = np.array((1.1 * r * math.cos(a), -.35 - .4 * rng.random(), 1.5 * r * math.sin(a)))
        v = Mud((-.3, .3), (-.3, .3), (-.3, .3), .026)
        v.add(v.hull([tuple(rng.uniform(-1, 1, 3) * .20 * rng.uniform(.5, 1.0)) for _ in range(8)]))
        out.append(at(v.mesh(), tuple(c)))
    return join(out)


# ================================================================ out of the temple
def sun_disc(vox=.034):
    """OMESOBB (disc_eyes, disc_back)."""
    v = Mud((-2.15, 2.15), (-.75, .35), (-2.15, 2.15), vox)
    v.add(v.rody(0, 0, 1.85, -.12, .12, .03))
    for R, r in ((1.76, .10), (1.36, .065), (.84, .08)):
        v.add(v.meet(v.hoop((0, -.12, 0), R, r, 'y'), v.F * 0 + 9), .02)
    for k in range(16):
        a = TAU * k / 16
        v.add(v.hull([(1.72 * math.cos(a + d), y, 1.72 * math.sin(a + d)) for d in (-.13, .13) for y in (-.12, .10)] + [(2.06 * math.cos(a), 0, 2.06 * math.sin(a))]), .02)
        v.add(v.egg((1.56 * math.cos(a), -.14, 1.56 * math.sin(a)), (.10, .07, .10)), .01)
    for k in range(8):
        a = TAU * (k + .5) / 8
        for q in (-.16, 0, .16):
            v.add(v.worm([(.98 * math.cos(a + q), -.13, .98 * math.sin(a + q)), (1.24 * math.cos(a + q * .8), -.13, 1.24 * math.sin(a + q * .8))], .05), .01)
    v.add(v.egg((0, -.10, 0), (.74, .34, .78)), .05)
    for s in (1, -1):
        v.add(v.box(sorted((s * .10, s * .56)), (-.50, -.2), (.02, .34), .05), .02).cut(v.box(sorted((s * .18, s * .48)), (-9, -.40), (.09, .27), .03), .01).add(v.box(sorted((s * .60, s * .84)), (-.32, 0), (-.30, .22), .06), .03).cut(v.rody(s * .72, -.04, .06, -9, -.2), .01)
    v.add(v.hull([(-.08, -.3, .28), (.08, -.3, .28), (-.20, -.60, -.14), (.20, -.60, -.14), (-.20, -.3, -.20), (.20, -.3, -.20)]), .03).add(v.box((-.46, .46), (-.44, -.1), (-.56, -.26), .05), .02).cut(v.box((-.36, .36), (-9, -.36), (-.49, -.33), .02), .01)
    for x in L(-.24, .24, 4):
        v.add(v.box((x - .055, x + .055), (-.43, -.3), (-.48, -.34), .01))
    return rough(v, 11, .012).mesh()


def disc_eyes():
    return join([slab(sorted((s * .20, s * .46)), (-.45, -.3), (.105, .255), .02) for s in (1, -1)])


def gold_snake(vox=.034):
    """OMESOB88: do not feed it money (snake_eyes, snake_perch)."""
    v = Mud((-1.75, 1.9), (-.75, .8), (-1.85, 2.0), vox)
    P = C3((-1.45, .1, 1.15), (-1.40, .0, -.55), (-.95, -.05, -1.35), (-.45, .0, -.55), (-.40, .05, .55), (.05, .05, 1.20), (.48, 0, .55), (.50, -.05, -.60), (.98, -.05, -1.30), (1.40, .0, -.45), (1.38, -.05, .70), (1.15, -.25, 1.25))
    v.add(v.worm(P, np.interp(L(0, 1, len(P)), (0, .25, .9, 1), (.02, .24, .27, .22))))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for s in np.arange(1.0, d[-1] - .5, .20):
        p, q = (np.array([np.interp(s + o, d, P[:, j]) for j in range(3)]) for o in (0, .12))
        t = (q - p) / np.linalg.norm(q - p)
        n = np.cross(t, (0, 1, 0))
        r = float(np.interp(s / d[-1], (0, .25, 1), (.02, .24, .27)))
        v.cut(v.worm([p + n * r * .75 + (0, -r * .72, 0), q + (0, -r * 1.04, 0), p - n * r * .75 + (0, -r * .72, 0)], .025), .01)
    h = np.array((1.0, -.42, 1.42))
    v.add(v.egg(tuple(h), (.36, .42, .27), turn=14), .08).add(v.hull([tuple(h + q) for q in ((-.20, -.15, .16), (.24, -.15, .16), (-.13, -.72, .04), (.15, -.72, .04), (-.18, -.2, -.02), (.2, -.2, -.02))]), .08).add(v.hull([tuple(h + q) for q in ((-.16, -.1, -.14), (.18, -.1, -.14), (-.10, -.60, -.26), (.12, -.60, -.26), (0, -.1, -.24))]), .06)
    for s in (1, -1):
        v.cut(v.egg(tuple(h + (s * .24 + .02, -.24, .12)), (.09, .12, .07)), .02).add(v.worm(C3(tuple(h + (s * .10, .1, .22)), tuple(h + (s * .20, .35, .48)), tuple(h + (s * .18, .62, .56))), (.10, .015)), .04).add(v.worm([tuple(h + (s * .09 + .01, -.62, .02)), tuple(h + (s * .09 + .01, -.64, -.16))], (.035, .006)), .01)
    return v.mesh()


def snake_eyes():
    h = np.array((1.0, -.42, 1.42))
    return join([ball(tuple(h + (s * .22 + .02, -.21, .12)), .075, 12) for s in (1, -1)] + [tube(C3(tuple(h + (0, -.5, -.08)), tuple(h + (0, -.90, -.10)), tuple(h + (0, -1.10, .0))), .02, 6)])


def snake_perch():
    v = Mud((-1.95, 1.95), (-.95, .95), (-2.25, -1.35), .036)
    v.add(v.box((-1.75, 1.75), (-.72, .72), (-1.95, -1.55), .05)).add(v.box((-1.88, 1.88), (-.85, .85), (-2.18, -1.92), .04), .02)
    for k in range(6):
        x = -1.45 + .58 * k
        v.cut(v.box((x - .20, x + .20), (-9, -.66), (-1.88, -1.64), .02), .01).add(v.box((x - .10, x + .10), (-.72, -.5), (-1.82, -1.70), .01))
    return rough(v, 13, .024).mesh()


def step_block(vox=.036):
    """MUTTMES2: a wall of them, and one is a button (block_core)."""
    v = Mud((-1.65, 1.65), (-1.2, 1.2), (-1.65, 1.65), vox)
    v.add(v.box((-1.5, 1.5), (-.95, .95), (-1.5, 1.5), .05))
    for y0, w in ((-.95, 1.24), (-.70, .92), (-.45, .62)):
        v.cut(v.box((-w, w), (-9, y0 + .24), (-w, w), .02), .02)
    for s in (1, -1):
        for t in (1, -1):
            v.cut(v.egg((s * 1.52, -.95, t * 1.50), (.26, .30, .24)), .04)
    return rough(v, 17, .026).mesh()


def block_core():
    v = Mud((-.6, .6), (-.6, .1), (-.6, .6), .028)
    return v.add(v.hull([(s * x, y, t * x) for s in (1, -1) for t in (1, -1) for x, y in ((.44, 0), (.44, -.18), (.16, -.46))])).mesh()


# ================================================================ off the ship
def port_light(vox=.034):
    """OATRSS03: whoever is in there has seen you (port_glass, port_dogs)."""
    v = Mud((-1.75, 1.75), (-.75, .6), (-1.75, 1.75), vox)
    v.add(v.box((-1.6, 1.6), (.05, .45), (-1.6, 1.6), .04)).add(v.rody(0, 0, 1.38, -.18, .3, .05), .03).add(v.meet(v.hoop((0, -.18, 0), 1.04, .15, 'y'), v.F * 0 + 9), .03)
    v.cut(v.rody(0, 0, .84, -9, .12), .03)
    for k in range(12):
        a = TAU * k / 12
        v.add(v.egg((1.24 * math.cos(a), -.19, 1.24 * math.sin(a)), (.075, .06, .075)))
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.egg((s * 1.46, .03, t * 1.46), (.09, .06, .09)))
    return rough(v, 19, .008).mesh()


def port_dogs():
    v = Mud((-1.8, 1.8), (-.85, .3), (-1.6, 1.6), .032)
    v.add(v.box((1.05, 1.55), (-.42, .1), (-.40, .40), .06)).add(v.worm([(1.42, -.40, -.52), (1.42, -.40, .52)], .10), .03)
    for a in (2.4, 3.9):
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.0 * c, -.30, 1.0 * s), (1.48 * c, -.36, 1.48 * s)], .10), .02).add(v.egg((1.10 * c, -.42, 1.10 * s), (.19, .16, .19)), .03).add(v.worm([(1.10 * c - .24 * s, -.50, 1.10 * s + .24 * c), (1.10 * c + .24 * s, -.50, 1.10 * s - .24 * c)], .065), .02)
    return v.mesh()


def port_glass():
    return turned([(-.02, 0), (.0, .5), (.06, .86), (.14, .86), (.14, 0)], (0, 0, 0), 'y', 40)


def deck_gun(vox=.036):
    """HMS something: two guns, one of them loaded since 1916 (gun_tubes, gun_ring)."""
    v = Mud((-1.65, 1.65), (-1.6, 1.75), (-1.0, 1.15), vox)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.30, -.55, -.62), (1.30, 1.30, -.62), (.95, -1.25, -.62), (1.10, -.45, .62), (1.05, 1.15, .72), (.80, -1.02, .20), (.80, -.80, .55), (1.1, 1.45, -.4))]))
    for s in (1, -1):
        v.cut(v.box(sorted((s * .20, s * .66)), (-9, -.62), (-.42, .55), .06), .03)
        for y in (-.1, .75):
            v.add(v.box(sorted((s * 1.14, s * 1.38)), (y - .22, y + .22), (-.18, .14), .05), .03).cut(v.box(sorted((s * 1.32, s * 9)), (y - .14, y + .14), (-.08, .04), .01))
    v.add(v.box((-.42, .42), (.35, 1.0), (.62, .92), .06), .03).cut(v.box((-.30, .30), (-9, .42), (.74, .84), .01)).add(v.worm([(.62, .9, .6), (.62, .9, 1.05)], .06), .02)
    for k in range(8):
        v.add(v.egg((-1.05 + .30 * k, -1.13 + .02 * abs(k - 3.5), -.50), (.05, .05, .05)))
    return rough(v, 23, .008).mesh()


def gun_tubes():
    return join([at(bush([(-.9, .07), (-.9, .28), (-.2, .28), (.1, .23), (.8, .20), (1.25, .18), (1.28, .215), (1.48, .225), (1.52, .18), (1.52, .095), (1.3, .095)], 'x', n=28), (s * .43, -.55, .10), (0, -6, -90)) for s in (1, -1)])


def gun_ring():
    return turned([(-1.02, 0), (-1.02, 1.42), (-.88, 1.48), (-.78, 1.42), (-.76, 1.12), (-.60, 1.10), (-.6, 0)], (0, .2, 0), 'z', 48)


def quay_lamp(vox=.032):
    """TLMPA0: brass, on the last street in the world (lamp_glass, lamp_brass)."""
    v = Mud((-.9, .9), (-.9, .9), (-2.45, 2.3), vox)
    v.add(v.lathe([(-2.35, .74), (-2.22, .80), (-2.05, .62), (-1.9, .40), (-1.6, .36), (-1.5, .30), (.72, .24), (.82, .40), (.95, .44), (1.0, .40)]))
    for k in range(6):
        a = TAU * k / 6
        v.add(v.worm([(.36 * math.cos(a), .36 * math.sin(a), .95), (.40 * math.cos(a), .40 * math.sin(a), 1.75)], .045), .01)
    v.add(v.lathe([(1.70, .46), (1.78, .54), (1.86, .50), (2.02, .26), (2.10, .12), (2.24, .03)]), .01)
    return v.mesh()


def lamp_glass():
    return turned([(.98, 0), (.98, .30), (1.35, .34), (1.74, .30), (1.74, 0)], (0, 0, 0), 'z', 28)


def lamp_brass():
    return join([bush([(z0, .22), (z0, r), (z0 + .06, r + .05), (z1 - .06, r + .05), (z1, r), (z1, .22)], 'z', n=36) for z0, z1, r in ((-1.35, -1.12, .34), (-.55, -.40, .29), (-.30, -.15, .29), (.42, .60, .28))])


# ================================================================ what grows, what burns
def spring_tree(vox=.040):
    """SP30A0: the second world. It is always the same week of April (tree_bloom, tree_fallen)."""
    v = Mud((-1.5, 1.5), (-1.2, 1.2), (-2.3, 1.5), vox)
    for P, w in ((((0, 0, -2.1), (.12, 0, -1.3), (-.05, .02, -.4)), (.30, .20)), (((-.03, 0, -.6), (-.45, -.05, .05), (-.95, -.05, .55)), (.17, .05)), (((-.03, 0, -.5), (.40, .05, .15), (.85, .05, .75)), (.17, .05)), (((-.05, 0, -.4), (-.10, .08, .4), (.05, .05, 1.2)), (.16, .05)), (((-.4, -.04, .0), (-.55, .2, .55), (-.42, .3, 1.0)), (.10, .04)), (((.35, .05, .1), (.38, -.3, .55), (.52, -.5, .95)), (.10, .04))):
        v.add(v.worm(C3(*P), w), .08)
    for k in range(6):
        a = TAU * k / 6 + .2
        v.add(v.worm(C3((.05, 0, -1.85), (.35 * math.cos(a), .32 * math.sin(a), -2.10), (.72 * math.cos(a), .60 * math.sin(a), -2.22)), (.15, .03)), .07)
    return rough(v, 29, .020, (1.2, 3.0)).mesh()


def _bloom(v, C_, seed, n=100):
    rng = np.random.default_rng(seed)
    for c, r in C_:
        for _ in range(int(n * r[0])):
            p = rng.normal(0, 1, 3)
            p = p / np.linalg.norm(p) * rng.uniform(.70, 1.08)
            v.add(v.egg(tuple(np.array(c) + p * r), rng.uniform(.08, .15, 3)), .01)
        v.add(v.egg(c, tuple(np.array(r) * .80)), .04)
    return v


def tree_bloom():
    v = Mud((-2.1, 2.1), (-1.6, 1.6), (-.4, 2.35), .040)
    return _bloom(v, (((-1.05, -.05, .72), (.66, .60, .42)), ((1.0, .05, .92), (.70, .62, .44)), ((.02, .05, 1.52), (.86, .74, .52)), ((-.35, -.62, .62), (.50, .42, .32)), ((.48, -.62, 1.02), (.52, .42, .36)), ((-.5, .55, 1.15), (.60, .5, .42))), 3).mesh()


def tree_fallen():
    v, rng = Mud((-1.5, 1.5), (-1.3, 1.3), (-2.4, -2.0), .032), np.random.default_rng(6)
    for _ in range(90):
        a, r = rng.uniform(0, TAU), 1.25 * math.sqrt(rng.random())
        v.add(v.egg((r * math.cos(a), r * .85 * math.sin(a), -2.26), (rng.uniform(.05, .10), rng.uniform(.05, .10), .035)))
    v.add(v.meet(v.egg((0, 0, -2.30), (1.05, .9, .06)), v.F * 0 + 9), .02)
    return v.mesh()


def lit_sword(vox=.030):
    """SP24A1: stuck in the ground where he left it (sword_fire, sword_hilt)."""
    v = Mud((-.5, .5), (-.22, .22), (-2.5, .95), vox)
    v.add(v.hull([(0, 0, -2.4)] + [(s * .26, 0, z) for s in (1, -1) for z in (-1.8, .8)] + [(0, q * .10, z) for q in (1, -1) for z in (-1.8, .8)]))
    v.cut(v.worm([(0, -.12, .7), (0, -.12, -1.5)], .05), .02).cut(v.worm([(0, .12, .7), (0, .12, -1.5)], .05), .02)
    return rough(v, 31, .010).mesh()


def sword_hilt():
    v = Mud((-1.2, 1.2), (-.4, .4), (.5, 2.35), .030)
    v.add(v.box((-.98, .98), (-.13, .13), (.78, .98), .04)).add(v.worm([(0, 0, .9), (0, 0, 1.85)], .13), .03)
    for s in (1, -1):
        v.add(v.egg((s * 1.0, 0, .88), (.16, .15, .16)), .03)
    for k in range(6):
        v.add(v.meet(v.hoop((0, 0, 1.12 + .12 * k), .135, .04, 'z'), v.F * 0 + 9))
    v.add(v.egg((0, 0, 2.02), (.24, .22, .22)), .03)
    return v.mesh()


def sword_fire():
    return join([flame((x, y, z), r, h, lean=q) for x, y, z, r, h, q in ((-.24, -.10, -1.7, .17, 1.2, -.8), (.24, .06, -1.2, .16, 1.1, .8), (-.24, .05, -.6, .15, 1.0, -.8), (.26, -.08, -.1, .16, .85, .8), (0, -.14, -2.1, .16, 1.0, .4), (.05, -.16, -.9, .13, .9, -.5))])


# ================================================================ on a gun
def navy_brake():
    """Muzzle: the end of the forward gun, in small."""
    return bush([(.1, .50), (.1, .92), (.35, .96), (.95, .96), (1.15, .86), (1.3, .70), (2.3, .66), (2.45, .72), (2.55, .92), (3.0, 1.0), (3.45, 1.0), (3.60, .94), (3.60, .72), (3.45, .60), (2.8, .50)], n=64)


def brake_bands():
    out = [bush([(x - .08, .60), (x - .08, r), (x + .08, r), (x + .08, .60)], n=56) for x, r in ((.52, 1.02), (.78, 1.02), (2.82, 1.05), (3.22, 1.05))]
    return join(out + [ball((1.8, .69 * math.cos(a), .69 * math.sin(a)), .075, 10) for a in L(0, TAU, 9)[:-1]])


def port_sight():
    """Top: a porthole, taken out of the wall. Now you are the one looking in."""
    v = Mud((-.95, .95), (-1.15, 1.15), (-.05, 2.6), .030)
    v.add(v.box((-.8, .8), (-.52, .52), (0, .36), .05)).add(v.hull([(x, y, z) for x in (-.20, .20) for y, z in ((-.46, .3), (.46, .3), (.34, .75), (-.34, .75))]), .04)
    v.add(v.rodx(0, 1.50, .98, -.20, .20, .05), .03).cut(v.rodx(0, 1.50, .74, -9, 9), .03)
    for k in range(10):
        a = TAU * k / 10
        for s in (1, -1):
            v.add(v.egg((s * .20, .86 * math.cos(a), 1.50 + .86 * math.sin(a)), (.05, .06, .06)))
    v.add(v.box((-.16, .16), (.90, 1.10), (1.20, 1.80), .04), .02)
    return v.mesh()


def sight_wire():
    return join([tube([(0, .24 * math.cos(a), 1.50 + .24 * math.sin(a)) for a in L(0, TAU, 28, endpoint=False)], .022, 8, close=True), ball((0, 0, 1.50), .04, 10)] + [tube([(0, c * .24, 1.50 + s * .24), (0, c * .76, 1.50 + s * .76)], .020, 6) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))])


_QL = dict(to=(-.05, .58, 0), turn=(0, 90, 0), scale=.58)


def side_lamp():
    """Side: off the last street."""
    v = Mud((-.95, .95), (-.05, .75), (-.4, .4), .030)
    v.add(v.box((-.60, .60), (0, .20), (-.30, .30), .04))
    for x in (-.42, .34):
        v.add(v.box((x - .10, x + .10), (.1, .70), (-.22, .22), .05), .03)
    return join([v.mesh(), at(quay_lamp(), **_QL)])


def side_glass():
    return at(lamp_glass(), **_QL)


def side_brass():
    return at(lamp_brass(), **_QL)


def lit_blade():
    """Under: what he left in the ground, and it is still warm."""
    v, f, b = lit_sword()
    return at((v, f, b), (4.1, 0, -.92), (0, -90, 0), scale=1.30)


def blade_shoe():
    v = Mud((-.05, 3.6), (-.65, .65), (-1.55, .08), .032)
    v.add(v.box((.2, 3.1), (-.38, .38), (-.34, 0), .05)).add(v.box((.4, 3.0), (-.42, .42), (-1.32, -.30), .08), .04)
    v.cut(v.box((2.7, 9), (-.14, .14), (-1.27, -.57)), .01)
    for x in (.8, 1.7, 2.6):
        for s in (1, -1):
            v.add(v.egg((x, s * .43, -.84), (.11, .08, .11)))
    return v.mesh()


def blade_fire():
    return join([at(flame((0, 0, 0), .14, .85, lean=.5), (x, s * .10, -.92 + s * .30), (0, 90, 0)) for x, s in ((3.4, 1), (3.9, -1), (4.6, 1), (5.2, -1), (5.7, 1))])


def shell_mag():
    """Magazine: a ready rack: four for the forward gun, sawn down till they fitted."""
    v = Mud((-1.2, 1.2), (-.8, .8), (-4.05, .1), .034)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05))
    for z in (-.72, -3.72):
        v.add(v.box((-1.05, 1.05), (-.62, .62), (z - .22, z + .22), .06), .02)
    v.add(v.box((-.98, .98), (-.10, .10), (-3.7, -.7), .03), .02)
    for s in (1, -1):
        v.add(v.box(sorted((s * .92, s * 1.05)), (-.50, .50), (-3.7, -.7), .03), .02)
    for z in (-1.70, -2.75):
        v.add(v.box((-1.02, 1.02), (-.60, .60), (z - .09, z + .09), .03), .02)
    return v.mesh()


def mag_shells():
    return join([turned([(-3.55, 0), (-3.55, .235), (-3.46, .235), (-3.44, .205), (-1.75, .205), (-1.65, .17), (-1.55, .17), (-1.52, .185), (-1.25, .16), (-1.02, .09), (-.90, .01)], (x, y, 0), 'z', 22) for x in (-.68, -.23, .23, .68) for y in (-.33, .33)])


_hang = lambda p: at(p, (.05, 0, -1.92), (0, 6, 180), scale=.44)


def tiny_wings():
    """It follows you with every one of them."""
    return _hang(winged_orb())


def tiny_body():
    return _hang(orb_body())


def tiny_eyes():
    return _hang(orb_eyes())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.03, 0, -1.58)], .26, .035)])


SHEET = dict(winged_orb=(winged_orb, 'wing_silver', 0), torn_door=(torn_door, 'night_marble', 0), sun_disc=(sun_disc, 'sun_gold', 0), gold_snake=(gold_snake, 'snake_jade', 0), step_block=(step_block, 'temple_sand', 0), port_light=(port_light, 'hull_grey', 0), deck_gun=(deck_gun, 'hull_grey', 0), quay_lamp=(quay_lamp, 'quay_iron', 0), spring_tree=(spring_tree, 'dead_beam', 0), lit_sword=(lit_sword, 'wing_silver', 0))
WITH = dict(winged_orb=[('orb_body', orb_body, 'wing_silver'), ('orb_eyes', orb_eyes, 'rod_lamp'), ('orb_pupils', orb_pupils, 'night_marble')], torn_door=[('door_light', door_light, 'warp_magenta'), ('door_shards', door_shards, 'night_marble')], sun_disc=[('disc_eyes', disc_eyes, 'snake_jade')], gold_snake=[('snake_eyes', snake_eyes, 'rod_ember'), ('snake_perch', snake_perch, 'temple_moss')], step_block=[('block_core', block_core, 'sun_gold')],
            port_light=[('port_glass', port_glass, 'rod_lamp'), ('port_dogs', port_dogs, 'sun_gold')], deck_gun=[('gun_tubes', gun_tubes, 'hull_grey'), ('gun_ring', gun_ring, 'quay_iron')], quay_lamp=[('lamp_glass', lamp_glass, 'rod_lamp'), ('lamp_brass', lamp_brass, 'sun_gold')], spring_tree=[('tree_bloom', tree_bloom, 'cherry_pink'), ('tree_fallen', tree_fallen, 'cherry_pink')], lit_sword=[('sword_hilt', sword_hilt, 'dead_beam'), ('sword_fire', sword_fire, 'rod_ember')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    NavyBrake=dict(tag='Forward Gun', place='muzzle', size=3, does=dict(hurt=1.2, kick=.75, long=3.6), parts=[('tube', navy_brake, 'hull_grey', 0.0), ('bands', brake_bands, 'sun_gold', 0.0)]),
    PortSight=dict(tag='Looking In', place='top', size=2, does=dict(sight=(0, 0, 1.50)), parts=[('port', port_sight, 'hull_grey', 0.0), ('wire', sight_wire, 'rod_ember', 0.0)]),
    QuayLamp=dict(tag='The Last Street', place='side', size=2, does=dict(light=1), parts=[('post', side_lamp, 'quay_iron', 0.0), ('glass', side_glass, 'rod_lamp', 0.0), ('brass', side_brass, 'sun_gold', 0.0)]),
    LitBlade=dict(tag='Still Warm', place='under', size=3, does=dict(blade=120), parts=[('blade', lit_blade, 'wing_silver', 0.0), ('shoe', blade_shoe, 'dead_beam', 0.0), ('fire', blade_fire, 'rod_ember', 0.0)]),
    ShellMag=dict(tag='Ready Rack', place='magazine', size=3, does=dict(more=50), parts=[('rack', shell_mag, 'bastion_blue', 0.0), ('shells', mag_shells, 'sun_gold', 0.0)]),
    TinyOrb=dict(tag='Be Not Afraid', place='charm', size=1, does={}, parts=[('wings', tiny_wings, 'wing_silver', 0.0), ('body', tiny_body, 'wing_silver', 0.0), ('eyes', tiny_eyes, 'rod_lamp', 0.0), ('chain', tiny_ring, 'wing_silver', 0.0)]))
