"""Ancient Aliens' own fittings: half of it out of a tomb, half of it off a ship, and somebody has wired the two together. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np
from scipy import ndimage as nd

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, turned
from ..knack import C3, ball, balls, bush, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


def windworn(v, seed, by=.030, s=(2.0, 6.0)):
    g = np.random.default_rng(seed).normal(0, 1, v.F.shape).astype(np.float32)
    v.F = v.F + sum(q / q.std() for q in (nd.gaussian_filter(g, k) for k in s)) / len(s) * by
    return v


def _slab(x, y, z, r=.03, vox=.026):
    v = Mud((x[0] - .1, x[1] + .1), (y[0] - .1, y[1] + .1), (z[0] - .1, z[1] + .1), vox)
    return v.add(v.box(x, y, z, r)).mesh()


# ================================================================ off the ship
def claw_lamp(vox=.030):
    """COLUA0: a light held at both ends by something with fingers (lamp_core)."""
    v = Mud((-.95, .95), (-.95, .95), (-2.45, 2.45), vox)
    for s in (1, -1):
        v.add(v.lathe(sorted([(s * 2.0, .30), (s * 1.86, .52), (s * 1.62, .56), (s * 1.50, .40)])), .02).add(v.worm([(0, 0, s * 1.9), (0, 0, s * 2.38)], [.20, .015]), .06)
        for k in range(5):
            a = TAU * (k + .5) / 5
            c, q = math.cos(a), math.sin(a)
            v.add(v.worm(C3((.46 * c, .46 * q, s * 1.72), (.72 * c, .72 * q, s * 1.98), (.66 * c, .66 * q, s * 2.30)), (.11, .012)), .05)
            v.add(v.worm(C3((.50 * c, .50 * q, s * 1.60), (.60 * c, .60 * q, s * 1.20), (.40 * c, .40 * q, s * .80)), (.11, .015)), .04)
        v.add(v.meet(v.hoop((0, 0, s * 1.18), .56, .055, 'z'), v.F * 0 + 9), .02)
    return v.mesh()


def lamp_core():
    return turned([(-1.62, 0), (-1.62, .34), (-1.3, .38), (1.3, .38), (1.62, .34), (1.62, 0)], (0, 0, 0), 'z', 36)


def saucer(vox=.036):
    """What is parked behind the pyramid (saucer_lights, saucer_dome, saucer_belly)."""
    v = Mud((-2.35, 2.35), (-2.35, 2.35), (-1.0, .95), vox)
    v.add(v.lathe([(-.62, .60), (-.48, 1.10), (-.12, 2.12), (-.02, 2.22), (.06, 2.12), (.34, 1.15), (.52, .82), (.58, .60)]))
    for k in range(16):
        a = TAU * k / 16
        v.cut(v.worm([(1.08 * math.cos(a), 1.08 * math.sin(a), .42), (1.98 * math.cos(a), 1.98 * math.sin(a), .165)], .05), .02)
    v.add(v.meet(v.hoop((0, 0, .50), .82, .085, 'z'), v.F * 0 + 9), .03).add(v.meet(v.hoop((0, 0, -.50), 1.02, .075, 'z'), v.F * 0 + 9), .03)
    for k in range(12):
        a = TAU * (k + .5) / 12
        v.cut(v.egg((1.66 * math.cos(a), 1.66 * math.sin(a), -.32), (.20, .20, .14)), .02)
    return v.mesh()


def saucer_lights():
    return join([ball((1.62 * math.cos(a), 1.62 * math.sin(a), -.27), .145, 14) for a in (TAU * (k + .5) / 12 for k in range(12))])


def saucer_dome():
    return turned([(.48, 0), (.48, .74), (.72, .66), (.92, .42), (1.0, .14), (1.01, 0)], (0, 0, 0), 'z', 36)


def saucer_belly():
    return turned([(-.86, 0), (-.85, .20), (-.74, .48), (-.58, .72), (-.5, .74), (-.5, 0)], (0, 0, 0), 'z', 36)


def ring_pod(vox=.032):
    """7TWDTE, SPHERE: two hoops, and nothing in the middle that you would like to meet (pod_hoops, pod_seed)."""
    v = Mud((-1.9, 1.9), (-.85, .85), (-2.2, 1.95), vox)
    v.add(v.meet(v.hoop((0, 0, 0), 1.52, .23, 'y'), v.F * 0 + 9))
    for k in range(6):
        a = TAU * (k + .5) / 6
        c, s = math.cos(a), math.sin(a)
        v.add(v.hull([(r * c - w * s, y, r * s + w * c) for r, w in ((1.30, .16), (1.30, -.16), (1.84, .24), (1.84, -.24)) for y in (-.30, .30)]), .04)
    v.add(v.hull([(x, y, z) for x, z in ((-.95, -2.1), (.95, -2.1), (.55, -1.5), (-.55, -1.5)) for y in (-.6, .6)]), .05)
    for k in range(3):
        v.cut(v.box((-.5, .5), (-9, -.45), (-2.0 + .15 * k, -1.93 + .15 * k), .01))
    return v.mesh()


def pod_hoops():
    t = L(0, TAU, 60, endpoint=False)
    A = np.c_[1.08 * np.cos(t), 0 * t, 1.08 * np.sin(t)]
    q = lambda P, a, b: at(tube(P, .062, 10, close=True), (0, 0, 0), (a, 0, b))
    return join([q(A, 28, 20), q(A * .84, -42, 10), q(A * .66, 74, 30)])


def pod_seed():
    v = Mud((-.5, .5), (-.5, .5), (-.6, .6), .024)
    v.add(v.egg((0, 0, 0), (.27, .27, .40)))
    for k in range(3):
        a = TAU * k / 3
        v.cut(v.worm([(.22 * math.cos(a), .22 * math.sin(a), -.34), (.30 * math.cos(a), .30 * math.sin(a), 0), (.22 * math.cos(a), .22 * math.sin(a), .34)], .05), .02)
    return v.mesh()


def sleeper(vox=.032):
    """KEENA0: he has been in there since they built it round him (sleeper_him, sleeper_eyes)."""
    v = Mud((-1.65, 1.65), (-1.05, .75), (-2.35, 2.1), vox)
    v.add(v.egg((0, .05, .15), (1.38, .62, 1.62))).add(v.worm(C3((0, -.1, -1.2), (0, -.18, -1.75), (0, -.05, -2.25)), (.42, .02)), .20)
    v.cut(v.egg((0, -.62, .22), (.84, .66, 1.12)), .06)
    for s in (1, -1):
        for x0, w in ((1.05, .15), (1.30, .10)):
            v.add(v.worm(C3((s * .10, -.52, 1.72), (s * x0 * .82, -.56, 1.25), (s * x0, -.50, .15), (s * x0 * .62, -.55, -.95), (s * .06, -.48, -1.55)), (w * .6, w * .8)), .07)
        for z in (.95, .25, -.45):
            v.cut(v.egg((s * 1.34, -.25, z), (.16, .4, .20)), .04)
    v.add(v.hull([(0, -.62, 2.02), (-.26, -.42, 1.55), (.26, -.42, 1.55), (0, -.72, 1.45), (0, -.1, 1.6)]), .06)
    return windworn(v, 5, .012).mesh()


def sleeper_him():
    v = Mud((-.85, .85), (-.95, .3), (-1.0, 1.35), .030)
    v.add(v.egg((0, -.20, .55), (.62, .50, .66))).add(v.egg((0, -.32, -.10), (.32, .34, .42)), .20)
    v.cut(v.eggs((.27, -.66, .42), (.24, .22, .16), turn=-28), .05).cut(v.eggs((.05, -.70, .06), (.035, .1, .07)), .02).cut(v.box((-.16, .16), (-9, -.55), (-.24, -.19), .01), .02)
    for k in range(3):
        v.cut(v.worm(C3((-.40, -.56, .86 + .13 * k), (0, -.72 + .06 * k, .90 + .14 * k), (.40, -.56, .86 + .13 * k)), .03), .02)
    return v.mesh()


def sleeper_eyes():
    v = Mud((-.6, .6), (-.8, -.2), (.15, .7), .024)
    v.add(v.eggs((.27, -.50, .42), (.17, .13, .10), turn=-28))
    return v.mesh()


def lit_beam(vox=.034):
    """TRML1: a yard of the trim (beam_lit)."""
    v = Mud((-2.4, 2.4), (-.75, .75), (-.95, .95), vox)
    v.add(v.hull([(x, y, z) for x, y, z in ((-2.25, -.45, -.62), (2.25, -.45, -.62), (2.25, .5, -.72), (-2.25, .5, -.72), (-2.25, -.45, .62), (1.95, -.45, .62), (2.25, .5, .72), (-2.25, .5, .72), (2.25, -.45, .30))]))
    for z in (-.66, .66):
        v.add(v.box((-2.25, 2.0), (-.58, .3), (z - .11, z + .11), .04), .03)
    for k in range(6):
        x = -1.92 + .60 * k
        v.cut(v.hull([(x + p, y, z) for y in (-9, -.22) for p, z in ((0, -.42), (.30, -.42), (.60, .42), (.30, .42))]), .03)
    return v.mesh()


def beam_lit():
    out = []
    for k in (0, 1, 3, 4):
        x = -1.92 + .60 * k
        v = Mud((x - .1, x + .7), (-.4, 0), (-.45, .45), .026)
        out.append(v.add(v.hull([(x + p, y, z) for y in (-.32, -.1) for p, z in ((.06, -.36), (.27, -.36), (.52, .36), (.31, .36))])).mesh())
    return join(out)


# ================================================================ out of the sand
def desert_arm(vox=.036):
    """COL3A0: it is older than you and it does not need you (arm_pins, arm_foot)."""
    v = Mud((-1.55, 1.55), (-.9, .9), (-2.2, 2.35), vox)
    P = [([(0, 0, -2.0), (0, 0, 2.05)], .50, 11), (C3((0, 0, -.55), (-.72, -.05, -.45), (-1.02, -.05, .05), (-1.0, -.05, 1.15)), .31, 8), (C3((0, 0, .05), (.70, .05, .12), (1.0, .05, .55), (.98, .05, 1.45)), .30, 8)]
    for Q, r, n in P:
        v.add(v.worm(Q, r), .10)
    for Q, r, n in P:
        Q = np.array(Q, float) if len(Q) > 2 else np.c_[0 * L(0, 1, 12), 0 * L(0, 1, 12), L(-2.0, 2.05, 12)]
        t = np.gradient(Q, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        u = np.cross(t, (0, 1, 0))
        u /= np.linalg.norm(u, axis=1)[:, None]
        w = np.cross(t, u)
        for k in range(n):
            a = TAU * k / n
            v.cut(v.worm(Q + (u * math.cos(a) + w * math.sin(a)) * r * 1.04, .055), .05)
    return v.mesh()


def arm_pins():
    out, rng = [], np.random.default_rng(3)
    for x, z0, z1, r in ((0, -1.8, 2.1, .50), (-1.0, .1, 1.2, .31), (.98, .6, 1.5, .30)):
        for k in range(int((z1 - z0) * 11)):
            a, z = rng.uniform(-2.9, .1), rng.uniform(z0, z1)
            p = np.array([x + r * math.cos(a), r * math.sin(a), z])
            for q in (-.35, .35):
                d = np.array([math.cos(a + q), math.sin(a + q), rng.uniform(-.3, .6)])
                out.append(tube([p, p + d * .15], [.016, .004], 5))
    return join(out)


def arm_foot():
    v = Mud((-1.35, 1.35), (-1.1, 1.1), (-2.5, -1.7), .036)
    v.add(v.meet(v.egg((0, 0, -2.25), (1.2, .95, .34)), v.Z + 2.40)).add(v.egg((.7, -.4, -2.1), (.26, .22, .18)), .06).add(v.egg((-.75, -.25, -2.1), (.20, .18, .15)), .06)
    return windworn(v, 9, .03).mesh()


def cow_head(vox=.034):
    """COL2A0: a cow, a long time ago (cow_horns)."""
    v = Mud((-1.2, 1.2), (-.95, .95), (-2.2, 1.35), vox)
    v.add(v.egg((0, .05, .62), (.78, .58, .60))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.60, -.35, .4), (.60, .35, .4), (.30, -.42, -1.55), (.32, .15, -1.60), (.40, -.40, -1.90), (.38, .05, -1.95))]), .14)
    v.add(v.eggs((.70, -.10, .28), (.26, .32, .24)), .10)
    v.cut(v.eggs((.60, -.34, .26), (.23, .30, .22), turn=-10), .05).cut(v.eggs((.16, -.55, -1.42), (.11, .30, .42), turn=6), .05).cut(v.worm(C3((0, -.62, .7), (.05, -.55, .1), (-.03, -.5, -.6)), .022), .02)
    for s in (1, -1):
        for k in range(4):
            v.cut(v.egg((s * .50, -.05, -.65 - .24 * k), (.10, .20, .09)), .03)
    v.cut(v.egg((0, .75, .3), (.45, .5, .5)), .06)
    return windworn(v, 11, .018).mesh()


def cow_horns():
    out = []
    for s in (1, -1):
        P = C3((s * .62, .02, .95), (s * 1.25, -.02, 1.10), (s * 1.85, -.10, 1.45), (s * 2.05, -.20, 2.05))
        out.append(tube(P, np.interp(L(0, 1, len(P)), (0, .15, 1), (.20, .22, .012)), 14))
    return join(out)


def stone_idol(vox=.036):
    """INCDECO1: look again at the goggles (idol_eyes, idol_cable)."""
    v = Mud((-1.75, 1.75), (-1.1, .95), (-1.85, 1.95), vox)
    v.add(v.box((-1.5, 1.5), (-.55, .75), (-1.65, 1.62), .06)).add(v.box((-1.62, 1.62), (-.74, .75), (1.20, 1.72), .06), .02)
    for s in (1, -1):
        v.add(v.box(sorted((s * .14, s * 1.02)), (-.80, -.4), (.22, 1.04), .07), .02).cut(v.box(sorted((s * .28, s * .88)), (-9, -.62), (.36, .90), .05), .02)
        v.add(v.box(sorted((s * 1.14, s * 1.60)), (-.78, .2), (-.75, 1.06), .06), .02).cut(v.box(sorted((s * 1.26, s * 1.48)), (-9, -.66), (-.58, .88), .04), .02)
        for k in range(3):
            v.cut(v.box(sorted((s * (.12 + .50 * k), s * (.40 + .50 * k))), (-9, -.64), (1.34, 1.58), .03), .02)
        v.cut(v.eggs((.13, -.98, -.10), (.06, .16, .06)), .02)
    v.add(v.hull([(-.16, -.6, .5), (.16, -.6, .5), (-.34, -.94, -.12), (.34, -.94, -.12), (-.36, -.6, -.28), (.36, -.6, -.28)]), .04)
    v.add(v.box((-1.02, 1.02), (-.76, -.3), (-1.50, -.42), .06), .02).cut(v.box((-.88, .88), (-9, -.60), (-1.38, -.54), .04), .02)
    for x in L(-.66, .66, 5):
        for z in (-.75, -1.17):
            v.add(v.box((x - .145, x + .145), (-.72, -.5), (z - .175, z + .175), .03))
    return windworn(v, 15, .024).mesh()


def idol_eyes():
    out = [_slab(sorted((s * .31, s * .85)), (-.68, -.5), (.39, .87), .04) for s in (1, -1)]
    return join(out)


def idol_cable():
    P = C3((1.45, -.20, -1.45), (1.95, -.45, -1.55), (2.05, -.75, -1.95), (1.35, -1.10, -2.05), (.4, -1.25, -1.98))
    return join([tube(P, .10, 12), bush([(-.10, .09), (-.10, .17), (.10, .17), (.10, .09)], 'x', (1.60, -.27, -1.47), 16), ball((.4, -1.25, -1.98), .15, 12)])


def key_stone(vox=.036):
    """EGYPTWAL, ALNTXT: they wrote on it. Then somebody else did (stone_words)."""
    v = Mud((-1.35, 1.35), (-.75, .75), (-2.15, 2.15), vox)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.08, -.50, -1.95), (1.08, .50, -1.95), (.80, -.38, 1.42), (.80, .38, 1.42), (0, -.30, 1.98), (0, .30, 1.98), (.42, -.34, 1.84), (.42, .34, 1.84))]))
    v.add(v.box((-1.22, 1.22), (-.62, .62), (-2.08, -1.70), .06), .03)
    rng = np.random.default_rng(7)
    for _ in range(9):
        a, z = rng.choice([1, -1]), rng.uniform(-1.6, 1.6)
        v.cut(v.egg((a * np.interp(z, (-1.95, 1.42), (1.08, .8)), rng.choice([1, -1]) * .45, z), rng.uniform(.10, .24, 3)), .05)
    v.cut(v.worm([(.95, -.6, .35), (.35, -.55, .62), (.05, -.5, 1.15), (-.35, -.5, 1.4)], .035), .02)
    return windworn(v, 19, .028).mesh()


def stone_words():
    def draw(b, m):
        for j in range(4):
            for i in range(2):
                K.letter(b, m, 2 * j + 3 * i, (-.36 + .72 * i, 1.20 - .80 * j), .58)
    f = fret(draw, 1.0, .035, vox=.022, edge=.0, tall=1.7, dots=90)
    return at(f, (0, -.455, -.22), (-2.0, 0, 0))


def eye_tomb(vox=.036):
    """ILLUMI: steps, a door nobody has found, and a light on top that was not in the plans (tomb_cap, tomb_eye)."""
    v = Mud((-2.15, 2.15), (-2.15, 2.15), (-1.7, 1.05), vox)
    for k in range(6):
        r, z = 1.98 - .285 * k, -1.55 + .40 * k
        v.add(v.box((-r, r), (-r, r), (z, z + .43), .04))
    v.add(v.hull([(s * .34, y, z) for s in (1, -1) for y, z in ((-2.02, -1.5), (-1.78, -1.14), (-.54, .82), (-.3, .82), (-.3, -1.5))]), .02)
    for k in range(17):
        t = k / 17
        v.cut(v.box((-.24, .24), (-9, -1.98 + 1.46 * t), (-1.47 + 2.34 * t, -1.40 + 2.34 * t)), .01)
    return windworn(v, 23, .018).mesh()


def tomb_cap():
    v = Mud((-.7, .7), (-.7, .7), (.95, 2.25), .028)
    v.add(v.hull([(x, y, 1.12) for x in (-.52, .52) for y in (-.52, .52)] + [(0, 0, 2.08)]))
    return v.mesh()


def tomb_eye():
    v = Mud((-.4, .4), (-.65, 0), (1.1, 1.75), .020)
    v.add(v.meet(v.egg((0, -.33, 1.38), (.25, .14, .115)), v.F * 0 + 9)).cut(v.egg((0, -.48, 1.38), (.07, .10, .10)), .01)
    return v.mesh()


# ================================================================ on a gun
def claw_choke():
    """Muzzle: a lamp holder with the lamp shot out of it."""
    v = Mud((-.05, 4.2), (-1.25, 1.25), (-1.25, 1.25), .030)
    v.add(v.lathe([(.1, .78), (.35, .90), (1.0, .90), (1.2, .74), (1.9, .74), (2.1, .92), (2.5, .92), (2.6, .80)], axis='x'))
    for k in range(6):
        a = TAU * k / 6
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((2.3, .82 * c, .82 * s), (3.0, 1.10 * c, 1.10 * s), (3.6, .98 * c, .98 * s), (4.05, .62 * c, .62 * s)), (.17, .02)), .06)
        v.add(v.worm(C3((1.15, .82 * c, .82 * s), (.75, 1.06 * c, 1.06 * s), (.30, 1.05 * c, 1.05 * s)), (.13, .015)), .05)
    v.cut(v.rodx(0, 0, .48, -9, 9), .02)
    return v.mesh()


def choke_glow():
    return join([bush([(1.28, .70), (1.28, .80), (1.82, .80), (1.82, .70)], n=40), bush([(2.52, .50), (2.52, .72), (2.70, .66), (2.70, .50)], n=40)])


def tomb_sight():
    """Top: a triangle. The eye goes in it. It is yours."""
    v = Mud((-.95, .95), (-1.05, 1.05), (-.05, 2.75), .030)
    v.add(v.box((-.8, .8), (-.52, .52), (0, .34), .05)).add(v.box((-.55, .55), (-.40, .40), (.3, .56), .04), .02)
    v.add(v.hull([(x, y, z) for x in (-.16, .16) for y, z in ((-.95, .52), (.95, .52), (0, 2.62))]), .02).cut(v.hull([(x, y, z) for x in (-1, 1) for y, z in ((-.66, .72), (.66, .72), (0, 2.24))]), .03)
    return windworn(v, 29, .010).mesh()


def sight_eye():
    U = C3((0, -.52, 1.16), (0, -.24, 1.38), (0, .24, 1.38), (0, .52, 1.16))
    D = C3((0, -.52, 1.16), (0, -.24, .95), (0, .24, .95), (0, .52, 1.16))
    return join([tube(U, .032, 8), tube(D, .032, 8), tube([(0, .13 * math.cos(a), 1.165 + .13 * math.sin(a)) for a in L(0, TAU, 24, endpoint=False)], .024, 8, close=True)])


_SL = dict(to=(0, .62, 0), turn=(0, 90, 0), scale=.68)


def side_claw():
    v = Mud((-.95, .95), (-.05, .75), (-.4, .4), .030)
    v.add(v.box((-.62, .62), (0, .22), (-.32, .32), .04))
    for x in (-.80, .80):
        v.add(v.box((x - .10, x + .10), (.0, .62), (-.16, .16), .04), .04)
    v.add(v.box((-.85, .85), (0, .16), (-.18, .18), .04))
    return join([v.mesh(), at(claw_lamp(), **_SL)])


def side_core():
    return at(lamp_core(), **_SL)


def glass_club():
    """Under: a paddle of wood with glass set in the edge. They took heads off horses with it."""
    v = Mud((-.05, 7.3), (-.5, .5), (-1.85, .08), .032)
    v.add(v.box((.2, 3.2), (-.34, .34), (-.34, 0), .05)).add(v.hull([(x, y, z) for y in (-.17, .17) for x, z in ((.35, -.55), (.35, -1.10), (6.2, -.50), (6.75, -.80), (6.2, -1.20))]), .03)
    for x in (.75, 2.6):
        v.add(v.box((x - .22, x + .22), (-.36, .36), (-1.22, -.1), .06), .03)
    for k in range(3):
        v.cut(v.hoop((3.5 + .16 * k, 0, -.82), .30, .03, 'x'), .01)
    return v.mesh()


def club_glass():
    rng, out = np.random.default_rng(13), []
    for k in range(9):
        x = 3.25 + .37 * k
        for s, z0 in ((-1, np.interp(x, (.35, 6.2, 6.75), (-1.10, -1.20, -.85))), (1, np.interp(x, (.35, 6.2, 6.75), (-.55, -.50, -.78)))):
            if (s > 0 and x < 3.5) or x > 6.45:
                continue
            v = Mud((x - .3, x + .35), (-.16, .16), (z0 - .55, z0 + .55), .022)
            t = rng.uniform(.30, .42)
            v.add(v.hull([(x - .16, 0, z0 + s * .02), (x + .17, 0, z0 + s * .02), (x - .13, .075, z0 - s * .10), (x + .14, .075, z0 - s * .10), (x - .13, -.075, z0 - s * .10), (x + .14, -.075, z0 - s * .10), (x + .10, 0, z0 + s * t), (x - .10, 0, z0 + s * t * .82)]))
            out.append(v.mesh())
    return join(out)


def club_wrap():
    return join([bush([(x - .06, .34), (x - .06, .43), (x + .06, .43), (x + .06, .34)], 'x', (0, 0, -.82), 30) for x in (3.18,)] + [tube([(x, .24 * math.cos(a), -.82 + .33 * math.sin(a)) for a in L(0, TAU, 28, endpoint=False)], .04, 8, close=True) for x in (2.95, 3.04, 3.30, 3.39)])


def word_mag():
    """Magazine: a stone with the last page of the story on it. When it is empty you will know the ending."""
    v = Mud((-1.2, 1.2), (-.8, .8), (-4.15, .1), .034)
    v.add(v.box((-.74, .74), (-.44, .44), (-.8, 0), .05)).add(v.hull([(s * x, y, z) for s in (1, -1) for x, z in ((.82, -.55), (.98, -3.95)) for y in (-.54, .54)]), .03).add(v.box((-1.06, 1.06), (-.64, .64), (-4.05, -3.70), .05), .02).add(v.box((-.94, .94), (-.62, .62), (-.82, -.52), .05), .02)
    for x, z in ((.95, -1.6), (-.96, -2.8), (.9, -3.4)):
        v.cut(v.egg((x, -.5, z), (.20, .22, .26)), .05)
    return windworn(v, 31, .020).mesh()


def mag_words():
    def draw(b, m):
        for j in range(4):
            for i in range(2):
                K.letter(b, m, 5 * j + 3 * i + 1, (-.36 + .72 * i, 1.10 - .73 * j), .55)
    f = fret(draw, .95, .035, vox=.022, edge=.0, tall=1.6, dots=90)
    return join([at(f, (0, -.555, -2.26)), at(f, (0, .555, -2.26), (0, 0, 180))])


_hang = lambda p, z=-1.78, s=.34: at(p, (.05, 0, z), (-14, 6, 180), scale=s)


def tiny_saucer():
    """It is not to scale. You hope."""
    return _hang(saucer())


def tiny_lights():
    return _hang(join([saucer_lights(), saucer_belly()]))


def tiny_dome():
    return _hang(saucer_dome())


def tiny_cow():
    v, f, b = cow_head()
    w, g, c = cow_horns()
    return at(join([(v, f, b), (w, g, c)]), (.02, -.05, -2.72), (-24, 14, 168), scale=.17)


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.03, 0, -1.36)], .26, .035), tube([(.04, 0, -2.0), (.03, 0, -2.50)], .018, 6)])


SHEET = dict(claw_lamp=(claw_lamp, 'ship_hull', 0), saucer=(saucer, 'ship_hull', 0), ring_pod=(ring_pod, 'ship_hull', 0), sleeper=(sleeper, 'lizard_dark', 0), lit_beam=(lit_beam, 'ship_hull', 0), desert_arm=(desert_arm, 'cactus_skin', 0), cow_head=(cow_head, 'sun_bone', 0), stone_idol=(stone_idol, 'idol_brown', 0), key_stone=(key_stone, 'tomb_sand', 0), eye_tomb=(eye_tomb, 'tomb_sand', 0))
WITH = dict(claw_lamp=[('lamp_core', lamp_core, 'glow_lime')], saucer=[('saucer_lights', saucer_lights, 'glow_magenta'), ('saucer_dome', saucer_dome, 'star_violet'), ('saucer_belly', saucer_belly, 'glow_teal')], ring_pod=[('pod_hoops', pod_hoops, 'glow_violet'), ('pod_seed', pod_seed, 'glow_magenta')], sleeper=[('sleeper_him', sleeper_him, 'idol_brown'), ('sleeper_eyes', sleeper_eyes, 'glow_orange')], lit_beam=[('beam_lit', beam_lit, 'glow_teal')],
            desert_arm=[('arm_pins', arm_pins, 'sun_bone'), ('arm_foot', arm_foot, 'tomb_sand')], cow_head=[('cow_horns', cow_horns, 'idol_brown')], stone_idol=[('idol_eyes', idol_eyes, 'glow_teal'), ('idol_cable', idol_cable, 'star_magenta')], key_stone=[('stone_words', stone_words, 'glow_magenta')], eye_tomb=[('tomb_cap', tomb_cap, 'wire_magenta'), ('tomb_eye', tomb_eye, 'glow_magenta')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    ClawChoke=dict(tag='Lamp Holder', place='muzzle', size=3, does=dict(hurt=1.15, kick=.8, long=4.0), parts=[('claws', claw_choke, 'ship_hull', 0.0), ('light', choke_glow, 'glow_magenta', 0.0)]),
    TombSight=dict(tag='The Eye Is Yours', place='top', size=2, does=dict(sight=(0, 0, 1.165)), parts=[('stone', tomb_sight, 'tomb_sand', 0.0), ('eye', sight_eye, 'glow_magenta', 0.0)]),
    ClawLamp=dict(tag='Night Light', place='side', size=2, does=dict(light=1), parts=[('claws', side_claw, 'ship_hull', 0.0), ('core', side_core, 'glow_teal', 0.0)]),
    GlassClub=dict(tag='Head of a Horse', place='under', size=3, does=dict(blade=115), parts=[('wood', glass_club, 'idol_brown', 0.0), ('glass', club_glass, 'obsidian', 0.0), ('wrap', club_wrap, 'star_teal', 0.0)]),
    WordMag=dict(tag='The Last Page', place='magazine', size=2, does=dict(more=40), parts=[('stone', word_mag, 'tomb_sand', 0.0), ('words', mag_words, 'glow_violet', 0.0)]),
    TinySaucer=dict(tag='Borrowed a Cow', place='charm', size=1, does={}, parts=[('hull', tiny_saucer, 'ship_hull', 0.0), ('lights', tiny_lights, 'glow_magenta', 0.0), ('dome', tiny_dome, 'star_violet', 0.0), ('cow', tiny_cow, 'sun_bone', 0.0), ('chain', tiny_ring, 'sun_bone', 0.0)]))
