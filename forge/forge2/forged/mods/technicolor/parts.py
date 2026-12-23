"""Technicolor Antichrist Box's own fittings: neon, and a black church to hang it in. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _flame(c, r, tall, n=26):
    P = np.array([(0, 0), (.07, .60), (.20, .98), (.36, .86), (.55, .50), (.78, .20), (1.0, .015)])
    v, f, b = turned([(z * tall, q * r) for z, q in spline(P, 5)], (0, 0, 0), 'z', n)
    v = v.copy()
    k = v[:, 2] / tall
    v[:, 0] += .30 * r * np.sin(k * 5.2) * k
    v[:, 1] += .20 * r * np.sin(k * 4.1 + 1) * k
    return v + np.array(c, np.float32), f, b


def skull(vox, c=(0, 0, 0), s=1.0, jaw=True):
    """A head to put on things: broad brow, square teeth."""
    v = Mud((-1.05, 1.05), (-1.15, .95), (-1.35, 1.05), vox / s)
    v.add(v.egg((0, .05, .26), (.86, .84, .72))).add(v.box((-.46, .46), (-.74, .1), (-.72, -.1), .14), .16)
    v.add(v.worms(C3((.06, -.80, .22), (.36, -.86, .36), (.74, -.50, .26)), .115), .07).add(v.worms(C3((.34, -.74, -.24), (.64, -.52, -.18), (.80, -.05, .04)), .115), .07)
    v.cut(v.eggs((.33, -.82, .05), (.23, .34, .18), turn=-12), .05).cut(v.eggs((.065, -.90, -.24), (.06, .2, .13), turn=12), .02)
    if jaw:
        v.add(v.box((-.42, .42), (-.72, -.1), (-1.15, -.70), .12), .06).cut(v.box((-.44, .44), (-9, -.45), (-.755, -.715)), .02)
    for x in L(-.33, .33, 7):
        v.cut(v.box((x - .017, x + .017), (-9, -.60), (-1.02 if jaw else -9, -.48)), .02)
    m = v.mesh()
    return at(m, c, (0, 0, 0), scale=s)


def skull_eyes(c=(0, 0, 0), s=1.0):
    return at(balls([(q * .33, -.66, .05) for q in (1, -1)], .125, 12), c, scale=s)


# ================================================================ neon
_X = [(-.34, 2.05), (.34, 2.05), (.34, -.55), (1.42, -.55), (1.42, -1.23), (.34, -1.23), (.34, -2.05), (-.34, -2.05), (-.34, -1.23), (-1.42, -1.23), (-1.42, -.55), (-.34, -.55)]


def _bend(P, e=.13):
    """Corners the way glass goes round them."""
    out, n = [], len(P)
    P = np.array(P, float)
    for i in range(n):
        a, p, c = P[i - 1], P[i], P[(i + 1) % n]
        u, w = (a - p) / np.linalg.norm(a - p), (c - p) / np.linalg.norm(c - p)
        out += [p + u * e, p + (u + w) * e * .30, p + w * e]
    return out


def sign_outer():
    """INTER01: two tubes and four clips (sign_inner, sign_back, sign_wire)."""
    return tube([(x, -.32, z) for x, z in _bend(_X)], .085, 14, close=True)


def sign_inner():
    return join([tube([(0, -.30, 1.72), (0, -.30, -1.74)], .075, 14), tube([(-1.10, -.30, -.89), (-.13, -.30, -.89)], .075, 14), tube([(.13, -.30, -.89), (1.10, -.30, -.89)], .075, 14)])


def sign_back(vox=.034):
    v = Mud((-1.8, 1.8), (-.35, .55), (-2.4, 2.4), vox)
    v.add(v.box((-.62, .62), (.02, .30), (-2.30, 2.30), .07)).add(v.box((-1.70, 1.70), (.02, .30), (-1.50, -.28), .07), .02).add(v.box((-.42, .42), (.25, .52), (.2, 1.5), .06), .03)
    for x, z in ((.34, 1.3), (-.34, 1.3), (.34, .2), (-.34, .2), (1.0, -.55), (-1.0, -.55), (1.0, -1.23), (-1.0, -1.23), (.34, -1.7), (-.34, -1.7)):
        v.add(v.rody(x, z, .07, -.24, .1, .01), .02)
    for x, z in ((.46, 2.12), (-.46, 2.12), (.46, -2.12), (-.46, -2.12), (1.55, -.42), (-1.55, -.42), (1.55, -1.36), (-1.55, -1.36)):
        v.add(v.egg((x, 0, z), (.07, .06, .07)), .02)
    return v.mesh()


def sign_wire():
    out = [tube(C3((0, -.28, -1.74), (0, -.05, -2.0), (.22, .1, -2.42), (.55, .2, -2.35), (.62, .3, -1.9)), .045, 8), tube(C3((.13, -.28, -.89), (.07, -.10, -.89), (.0, -.10, -.89), (-.07, -.10, -.89), (-.13, -.28, -.89)), .04, 8)]
    return join(out + [ball(p, .085, 10) for p in ((0, -.30, 1.76), (1.14, -.30, -.89), (-1.14, -.30, -.89))])


def tube_rack(vox=.036):
    """OLGHTA04, OLGHTA05: four fat tubes in an iron tray (rack_teal, rack_pink)."""
    v = Mud((-2.0, 2.0), (-.55, .55), (-2.2, 2.2), vox)
    v.add(v.box((-1.85, 1.85), (-.10, .42), (-2.05, 2.05), .08))
    for t in (1, -1):
        v.add(v.box((-1.85, 1.85), (-.42, .2), sorted((t * 1.62, t * 2.05)), .07), .02)
        for k in range(5):
            v.cut(v.box((-1.50 + .70 * k, -1.32 + .70 * k), (-9, -.36), sorted((t * 1.74, t * 1.93)), .03), .02)
    for k in range(5):
        x = -1.76 + .88 * k
        v.add(v.box((x - .09, x + .09), (-.42, .2), (-1.8, 1.8), .04), .02)
    return v.mesh()


def _racked(ks):
    out = []
    for k in ks:
        x = -1.32 + .88 * k
        out += [turned([(-1.55, 0), (-1.55, .16), (-1.45, .20), (1.45, .20), (1.55, .16), (1.55, 0)], (x + d, -.20, 0), 'z', 20) for d in (-.145 if False else 0,)]
    return join(out)


def rack_teal():
    return _racked((0, 2))


def rack_pink():
    return _racked((1, 3))


def seven_gate():
    """OTLPTA21: stand in the frame and be somewhere else (gate_star, gate_pool)."""
    def draw(b, m):
        K._poly(b, m, K.box((-2.05, 2.05), (-2.05, 2.05))), K._poly(b, m, K.box((-1.62, 1.62), (-1.62, 1.62)), 0)

    def more(v):
        for k in range(8):
            q = -1.84 + .526 * k
            for p in ((q, 1.84), (q, -1.84), (1.84, q), (-1.84, q)):
                v.add(v.egg((p[0], -.30, p[1]), (.085, .085, .085)), .02)
    return fret(draw, 2.2, .30, vox=.034, edge=.05, more=more)


def gate_star():
    def draw(b, m):
        P = [K.pol((0, -.04), 1.66, math.pi / 2 + .12 + TAU * k / 7) for k in range(7)]
        for k in range(7):
            K._line(b, m, [P[k], P[(k + 3) % 7]], .17)
        K._dot(b, m, (0, -.04), .26, line=.12)
        K._poly(b, m, K.box((1.72, 9), (-9, 9)), 0), K._poly(b, m, K.box((-9, -1.72), (-9, 9)), 0)
    return fret(draw, 1.85, .09, y=-.08, vox=.028, edge=.03)


def gate_pool():
    v = Mud((-1.7, 1.7), (-.1, .3), (-1.7, 1.7), .034)
    v.add(v.box((-1.64, 1.64), (.10, .22), (-1.64, 1.64), .02))
    return v.mesh()


# ================================================================ the church
def torch(vox=.030):
    """CTGSA0: three claws, a ribbed shaft, a foot like a flower (torch_fire)."""
    v = Mud((-1.05, 1.05), (-1.05, 1.05), (-2.55, 1.3), vox)
    v.add(v.lathe([(-2.45, .72), (-2.34, .78), (-2.20, .52), (-1.98, .22), (-1.80, .30), (-1.66, .16), (-1.40, .15), (.10, .17), (.22, .34), (.36, .20), (.52, .30), (.70, .52), (.82, .56), (.86, .40)]))
    for k in range(7):
        v.add(v.hoop((0, 0, -1.30 + .20 * k), .16, .055, 'z'), .03)
    for k in range(3):
        a = TAU * k / 3 + .5
        f = lambda r, z: (r * math.cos(a), r * math.sin(a), z)
        v.add(v.worm(C3(f(.32, .30), f(.78, .55), f(.74, .98), f(.46, 1.22)), L(.12, .025, 22)), .04)
        v.add(v.worm(C3(f(.12, -1.95), f(.52, -2.02), f(.86, -2.38)), L(.13, .05, 15)), .06)
        v.add(v.worm(C3(f(.20, .16), f(.52, .06), f(.62, -.22)), L(.08, .015, 15)), .03)
    return v.mesh()


def torch_fire():
    return join([_flame((0, 0, .66), .44, 2.0), _flame((.18, -.12, .70), .22, 1.15), _flame((-.20, .08, .70), .20, .95)])


def cage_lamp(vox=.030):
    """HLT3A0: a white light on a long chain (cage_light, cage_chain)."""
    v = Mud((-1.15, 1.15), (-1.15, 1.15), (-1.5, 1.35), vox)
    P = lambda r, z: [(r * math.cos(TAU * (k + .5) / 6), r * math.sin(TAU * (k + .5) / 6), z) for k in range(6)]
    v.add(v.hull(P(.98, .62) + P(.98, .76) + P(.34, 1.10))).add(v.lathe([(1.0, .22), (1.22, .20), (1.28, .12)]), .03).add(v.hull(P(.98, -1.12) + P(.98, -.98)), .0).add(v.hull(P(.98, -1.10) + P(.52, -1.40)), .0)
    for k in range(6):
        a = TAU * (k + .5) / 6
        v.add(v.worm([(.90 * math.cos(a), .90 * math.sin(a), -1.05), (.90 * math.cos(a), .90 * math.sin(a), .70)], .085), .03)
    for z in (-.2,):
        v.add(v.hoop((0, 0, z), .86, .045, 'z'), .02)
    return v.mesh()


def cage_light():
    return turned([(-1.0, 0), (-1.0, .62), (-.9, .72), (.52, .72), (.62, .62), (.62, 0)], (0, 0, 0), 'z', 6)


def cage_chain():
    return chain([(0, 0, 1.22), (0, 0, 2.8)], .42, .065)


def lancet(e=0.0, z0=-2.05):
    a, z = 1.18 - e, .55
    r = 2.36
    P = [(-a, z0 + e)]
    t1 = math.acos((r - 1.18) / (r - e)) if r - e > 0 else 0
    P += [(1.18 + (r - e) * math.cos(math.pi - t), z + (r - e) * math.sin(math.pi - t)) for t in L(0, t1, 16)]
    return P + [(-x, q) for x, q in P[::-1]]


def fire_window():
    """MIDWINHC: a fire in lead, tall as a man (window_lead, window_flame, window_sky)."""
    def draw(b, m):
        K._poly(b, m, lancet(-.26, -2.10)), K._poly(b, m, lancet(.0, -1.95), 0)
    return fret(draw, 1.7, .30, tall=2.75, vox=.034, edge=.08, more=lambda v: v.add(v.box((-1.62, 1.62), (-.46, .36), (-2.42, -2.02), .07), .03))


def _fire(b, m, on=255):
    C = K.C
    for x, w, h in ((0, .50, 2.0), (-.60, .32, .90), (.62, .32, 1.15)):
        K._poly(b, m, C((x, -1.72), (x - w, -1.15), (x - w * .75, -.35), (x - w * .20, h * .35), (x + w * .05, h), (x + w * .30, h * .45), (x + w * .85, -.30), (x + w, -1.1)), on)


def window_flame():
    def draw(b, m):
        k = K._new(b)
        _fire(b, m), K._poly(b, k, lancet(.02, -1.98)), np.minimum(m, k, out=m)
    return fret(draw, 1.4, .07, tall=2.6, vox=.026, edge=.01)


def window_sky():
    def draw(b, m):
        K._poly(b, m, lancet(.02, -1.98)), _fire(b, m, 0)
    return fret(draw, 1.4, .055, tall=2.6, vox=.026, edge=.01, y=.02)


def window_lead():
    def draw(b, m):
        import cv2
        k, q = K._new(b), K._new(b)
        _fire(b, q)
        m[:] = cv2.dilate(q, np.ones((5, 5), np.uint8)) - cv2.erode(q, np.ones((3, 3), np.uint8))
        for z in (-.95, .05, 1.05):
            K._line(b, m, [(-2, z), (2, z)], .055)
        K._line(b, m, lancet(.05, -1.98) + [lancet(.05, -1.98)[0]], .09), K._poly(b, k, lancet(.0, -1.98)), np.minimum(m, k, out=m)
    return fret(draw, 1.4, .115, tall=2.6, vox=.026, edge=.02)


def hung_cloth(vox=.03):
    """OFLAGC07: a teal cloth on an iron bar, and a head on it (cloth_bar, cloth_skull)."""
    x, z = L(-1.42, 1.42, 110), L(-2.0, 1.72, 130)
    X, Z = np.meshgrid(x, z, indexing='ij')
    t = (1.72 - Z) / 3.72
    s = 1 - .34 * t ** .8
    sag = .36 * (1 - (X / 1.42) ** 2) * (1 - t) ** 2
    Y = .13 * np.sin(X * 8.5) * (.35 + .65 * t) + .06 * np.sin(X * 17 + 1) * t
    Zz = Z - sag - .28 * (1 - np.abs(X) / 1.42) * t ** 3
    P = np.stack([X * s, Y - .02, Zz], -1).reshape(-1, 3)
    Q = np.stack([X * s, Y + .02, Zz], -1).reshape(-1, 3)
    n = X.size
    I = np.arange(n).reshape(X.shape)
    a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    f = np.r_[np.c_[a, b, c], np.c_[a, c, d]]
    R = np.r_[I[:, 0], I[-1, 1:], I[-2::-1, -1], I[0, -2::-1]]
    E = np.c_[R[:-1], R[1:]]
    F = np.r_[f, f[:, ::-1] + n, np.c_[E[:, 1], E[:, 0], E[:, 0] + n], np.c_[E[:, 1], E[:, 0] + n, E[:, 1] + n]]
    return np.r_[P, Q].astype(np.float32), np.ascontiguousarray(F.astype(np.int32)), np.zeros(2 * n, np.float32)


def cloth_bar():
    out = [tube([(-1.85, 0, 1.82), (1.85, 0, 1.82)], .10, 12)]
    for s in (1, -1):
        out += [turned([(0, 0), (0, .16), (.12, .24), (.24, .16), (.52, 0)] if s > 0 else [(-.52, 0), (-.24, .16), (-.12, .24), (0, .16), (0, 0)], (s * 1.85, 0, 1.82), 'x', 16), at(ring(.17, .045), (s * 1.36, 0, 1.80), (0, 0, 90)), chain([(s * 1.6, 0, 1.9), (0, 0, 2.6)], .26, .035)]
    return join(out + [at(ring(.16, .045), (0, 0, 2.66))])


def cloth_skull():
    return skull(.030, (0, -.30, -.55), .62)


def quad_face(vox=.034):
    """QSGNA0: the four-barrelled one's breech: somebody cast a face in it, and it watches you load (quad_eyes, quad_bores)."""
    v = Mud((-1.9, 1.9), (-1.6, 1.3), (-2.0, 1.9), vox)
    v.add(v.box((-1.72, 1.72), (-.10, 1.05), (-1.50, 1.62), .16))                                   # the block they are all bored in
    for x in (-1.05, 1.05):
        for z in (-.98, 1.10):
            v.add(v.rody(x, z, .72, -.42, 1.15, .08), .04).cut(v.rody(x, z, .42, -9, .4), .03)
    v.add(v.egg((0, -.45, .15), (.92, .78, 1.10)), .12).add(v.box((-.60, .60), (-1.15, .3), (-1.62, -.5), .16), .16)
    v.add(v.worms(C3((.08, -1.18, .30), (.42, -1.20, .55), (.98, -.72, .52)), L(.13, .11, 15)), .08)
    v.add(v.worms(C3((.30, -1.16, -.32), (.72, -.92, -.18), (.98, -.55, .05)), .13), .09)
    v.cut(v.eggs((.42, -1.20, .18), (.26, .34, .14), turn=16), .05).cut(v.eggs((.09, -1.24, -.18), (.06, .2, .14), turn=14), .02)
    v.cut(v.box((-.44, .44), (-9, -.72), (-1.36, -.66), .08), .04)
    for k in range(5):
        x = -.34 + .17 * k
        for z0, z1 in ((-.68, -.92), (-1.34, -1.10)):
            v.add(v.worm([(x, -1.02, z0), (x, -1.06, z1)], [.075, .03]), .02)
    return v.mesh()


def quad_eyes():
    return balls([(s * .42, -.98, .18) for s in (1, -1)], .125, 14)


def quad_bores():
    """All four, loaded."""
    return join([turned([(-.40, 0), (-.40, .10), (-.36, .13), (-.38, .17), (-.38, .36), (-.34, .41), (.1, .41), (.1, 0)], (x, 0, z), 'y', 32) for x in (-1.05, 1.05) for z in (-.98, 1.10)])


def skull_door():
    """BIGDOORF: it opens for one thing, and the thing is on it (door_iron, door_head, door_eyes)."""
    v = Mud((-2.1, 2.1), (-.5, .5), (-2.2, 2.2), .036)
    v.add(v.box((-1.95, 1.95), (-.20, .34), (-2.05, 2.05), .06))
    for x in L(-1.62, 1.62, 6):
        v.cut(v.box((x - .30 + .27, x - .30 + .33), (-9, -.12), (-1.9, 1.9)), .02)
    return v.mesh()


def door_iron():
    v = Mud((-2.15, 2.15), (-.62, .1), (-2.2, 2.2), .034)
    for z in (-1.72, -.86, .86, 1.72):
        v.add(v.box((-2.0, 2.0), (-.32, -.1), (z - .15, z + .15), .04))
        for x in L(-1.80, 1.80, 9):
            v.add(v.egg((x, -.32, z), (.075, .075, .075)), .02)
    v.add(v.box((-.78, .78), (-.42, -.1), (-.92, .92), .08), .02)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.egg((s * .64, -.42, t * .78), (.07, .06, .07)), .02)
    return v.mesh()


def door_head():
    return skull(.028, (0, -.62, .08), .66)


def door_eyes():
    return skull_eyes((0, -.62, .08), .66)


def tusk_leg(vox=.034):
    """FUSLA0: a leg off the thing that walks on them: a head at the top, rings of horn, an iron point (leg_point, leg_glow)."""
    v = Mud((-1.05, 1.05), (-1.0, .95), (-1.35, 1.0), vox)
    z = L(-1.3, .9, 200)
    v.add(v.lathe(np.c_[z, np.interp(z, (-1.3, .9), (.42, .72)) + .07 * np.abs(np.sin((z + 1.3) * 7.2))]))
    m = v.mesh()
    return join([at(m, (0, 0, -.35)), skull(.032, (0, -.12, 1.42), .84, jaw=False)])


def leg_point():
    return join([turned([(-2.62, 0), (-2.55, .05), (-1.75, .42), (-1.60, .50), (-1.52, .46), (-1.52, 0)], (0, 0, 0), 'z', 28), bush([(.50, .66), (.50, .86), (.78, .88), (.78, .66)], 'z')])


def leg_glow():
    return skull_eyes((0, -.12, 1.42), .84)


def the_box(vox=.036):
    """The box itself: a set nobody unplugged (box_glass, box_tubes, box_metal). There is only one thing on."""
    v = Mud((-2.15, 2.15), (-1.35, 1.35), (-1.85, 1.65), vox)
    v.add(v.box((-1.95, 1.95), (-.95, .85), (-1.50, 1.50), .22)).add(v.hull([(s * 1.4, .8, t * 1.1) for s in (1, -1) for t in (1, -1)] + [(s * .8, 1.25, t * .6) for s in (1, -1) for t in (1, -1)]), .05)
    v.cut(v.box((-1.62, .92), (-9, -.62), (-1.10, 1.14), .28), .06).cut(v.box((1.14, 1.72), (-9, -.84), (-1.18, 1.20), .08), .03)
    for x in (-1.35, 1.35):
        v.add(v.lathe([(-1.78, .15), (-1.45, .22)], c=(x, -.35))).add(v.lathe([(-1.78, .15), (-1.45, .22)], c=(x, .45)))
    return v.mesh()


def box_glass():
    v = Mud((-1.65, .95), (-1.05, -.4), (-1.15, 1.2), .032)
    X, Z = (v.X + .35) / 1.27, (v.Z - .02) / 1.12
    v.add(v.meet(v.box((-1.58, .88), (-9, -.50), (-1.06, 1.10), .26), np.broadcast_to(v.Y + .84 - .20 * (X ** 2 + Z ** 2), v.F.shape)))
    return v.mesh()


def _screen(P, c=(-.35, .02), s=.42):
    return [(c[0] + x * s, -.86 + .20 * ((x * s / 1.27) ** 2 + (z * s / 1.12) ** 2), c[1] + z * s) for x, z in P]


def box_tubes():
    return tube(_screen(_bend(_X, .16)), .050, 10, close=True)


def box_metal():
    out = [turned([(-1.02, 0), (-1.0, .16), (-.90, .22), (-.80, .22), (-.80, 0)], (1.43, 0, z), 'y', 20) for z in (.80, .22)]
    out += [tube([(1.24, -.86, z), (1.62, -.86, z)], .035, 8) for z in L(-.95, -.25, 6)]
    for s in (1, -1):
        out += [tube([(.0 + s * .08, .1, 1.45), (s * 1.25, .2, 2.65)], [.045, .03], 8), ball((s * 1.25, .2, 2.65), .085, 10)]
    return join(out + [turned([(1.42, 0), (1.42, .32), (1.56, .26), (1.62, .12), (1.62, 0)], (0, .1, 0), 'z', 24)])


def cell_crate(vox=.034):
    """TCLKA0: five to a box, and the box is on (crate_cells, crate_bars)."""
    v = Mud((-1.95, 1.95), (-1.0, 1.0), (-1.4, 1.5), vox)
    v.add(v.box((-1.75, 1.75), (-.80, .80), (-1.25, .85), .08)).add(v.hull([(s * 1.75, t * .80, .80) for s in (1, -1) for t in (1, -1)] + [(s * 1.40, t * .50, 1.32) for s in (1, -1) for t in (1, -1)]), .02)
    v.cut(v.box((-1.48, 1.48), (-9, -.12), (-.92, .58), .06), .04)
    for x in (-.8, 0, .8):
        v.cut(v.box((x - .24, x + .24), (-.30, .30), (1.20, 9), .05), .02)
    for k in range(6):
        for s in (1, -1):
            v.add(v.egg((-1.62 + .648 * k, -.80, (.72 if s > 0 else -1.08)), (.06, .05, .06)), .015)
    return v.mesh()


def _cell(k):
    x = -1.16 + .58 * k
    return turned([(-.80, 0), (-.80, .20), (-.70, .225), (.36, .225), (.46, .20), (.46, 0)], (x, -.42, 0), 'z', 20)


def crate_cells():
    return join([_cell(k) for k in (0, 2, 4)])


def crate_pink():
    return join([_cell(k) for k in (1, 3)])


def crate_bars():
    return join([bush([(z - .07, .21), (z - .07, .265), (z + .07, .265), (z + .07, .21)], 'z', (-1.16 + .58 * k, -.42, 0)) for k in range(5) for z in (-.62, .28)])


# ================================================================ on a gun
def neon_choke():
    """Muzzle: chrome, cut away between its rings, a hoop of gas in every gap."""
    P = [(0, .52), (0, .98), (.15, 1.06), (.62, 1.06), (.70, .84)]
    for k in range(3):
        x = 1.12 + .78 * k
        P += [(x, .84), (x + .06, 1.10 + .07 * k), (x + .30, 1.12 + .07 * k), (x + .36, .86 + .0 * k)]
    return bush(P + [(3.18, .86), (3.26, 1.30), (3.62, 1.36), (3.80, 1.26), (3.80, .92), (3.62, .74), (3.0, .60), (1.0, .54)])


def choke_pink():
    t = L(0, TAU, 48, endpoint=False)
    return join([tube(np.c_[0 * t + x, r * np.cos(t), r * np.sin(t)], .105, 12, close=True) for x, r in ((.91, .97), (2.47, 1.04))])


def choke_teal():
    t = L(0, TAU, 48, endpoint=False)
    return join([tube(np.c_[0 * t + x, r * np.cos(t), r * np.sin(t)], .105, 12, close=True) for x, r in ((1.69, 1.0), (3.04, 1.07))])


def seven_sight():
    """Top: an iron ring, seven thorns pointing in. He stands where they meet."""
    def draw(b, m):
        K._dot(b, m, (0, 0), 1.36, line=.20), K._poly(b, m, K.box((-.44, .44), (-1.85, -1.30)))
        for k in range(7):
            a = -math.pi / 2 + TAU * (k + .5) / 7
            d, n = np.array(K.pol((0, 0), 1, a)), np.array(K.pol((0, 0), 1, a + math.pi / 2))
            K._poly(b, m, [d * 1.36 + n * .17, d * .50, d * 1.36 - n * .17]), K._poly(b, m, [d * 1.30 + n * .12, d * 1.76, d * 1.30 - n * .12])
    return at(fret(draw, 1.85, .11, vox=.024, edge=.03), (0, 0, 1.95), FWD)


def seven_neon():
    t = L(0, TAU, 60, endpoint=False)
    return at(tube(np.c_[1.36 * np.cos(t), 0 * t - .12, 1.36 * np.sin(t)], .055, 10, close=True), (0, 0, 1.95), FWD)


def seven_foot():
    v = Mud((-1.3, 1.3), (-.75, .75), (-.05, .72), .030)
    v.add(v.box((-1.15, 1.15), (-.58, .58), (0, .36), .05)).add(v.box((-.36, .36), (-.54, .54), (.22, .62), .07), .06)
    for x in (-.80, .80):
        v.add(v.rody(x, .18, .14, -.70, .70, .03), .02)
    return v.mesh()


def seven_bead():
    return ball((0, 0, 1.95), .06, 14)


def side_tray():
    """Side: two tubes, one of each."""
    v = Mud((-1.95, 2.35), (-.05, 1.15), (-.85, 1.0), .030)
    v.add(v.box((-1.7, 2.1), (0, .34), (-.68, .84), .06))
    for x in (-1.62, 2.02):
        v.add(v.box((x - .16, x + .16), (.1, .98), (-.72, .88), .07), .03)
    v.cut(v.box((-1.2, 1.6), (.26, 9), (-.50, .66), .05), .02)
    for x in (-1.62, 2.02):
        for z in (-.30, .46):
            v.add(v.rodx(.66, z, .27, x - .22, x + .22, .04), .02)
    return v.mesh()


def _side(z):
    return turned([(-1.48, 0), (-1.48, .17), (-1.40, .20), (1.80, .20), (1.88, .17), (1.88, 0)], (0, .66, z), 'x', 20)


def side_pink():
    return _side(.46)


def side_teal():
    return _side(-.30)


def fallen_blade():
    """Under: the sign off the door, sharpened."""
    v = Mud((-.1, 7.6), (-.42, .42), (-2.45, .0), .032)
    d = v.side([(.2, -.92), (4.9, -.92), (4.9, -.28), (5.45, -.28), (5.45, -.92), (6.2, -.92), (7.45, -1.22), (6.2, -1.52), (5.45, -1.52), (5.45, -2.16), (4.9, -2.16), (4.9, -1.52), (.2, -1.52)])
    v.add(v.plate(d, np.clip(d * .75, .006, .17), .0))
    for x in (5.175,):
        v.cut(v.rody(x, -1.22, .13, -9, 9), .02)
    return v.mesh()


def blade_neon():
    return join([tube([(3.9, y, -1.22), (4.85, y, -1.22)], .055, 10) for y in (.17, -.17)])


def blade_rig():
    v = Mud((.0, 3.9), (-.62, .62), (-1.85, .05), .030)
    v.add(v.box((.15, 3.5), (-.36, .36), (-.42, 0), .05))
    for x in (.75, 2.85):
        v.add(v.box((x - .28, x + .28), (-.46, .46), (-1.72, -.1), .08), .03)
        for z in (-.62, -1.50):
            for y in (-.46, .46):
                v.add(v.egg((x, y, z), (.095, .07, .095)), .02)
    return v.mesh()


def twin_case():
    """Magazine: two cells side by side, a pink and a teal. They do not mix."""
    v = Mud((-1.55, 1.55), (-1.05, 1.05), (-4.1, .1), .034)
    v.add(v.box((-1.12, 1.12), (-.74, .74), (-.80, 0), .06)).add(v.box((-1.35, 1.35), (-.88, .88), (-1.15, -.62), .10), .03).add(v.box((-1.35, 1.35), (-.88, .88), (-3.95, -3.42), .10))
    v.cut(v.box((-.88, .88), (-.48, .48), (-.45, 9), .03), .02)
    for s in (1, -1):
        for y in (-.62, .62):
            v.add(v.box((s * 1.22 - .10, s * 1.22 + .10), (y - .10, y + .10), (-3.6, -1.0), .03), .02)
        v.add(v.box((-.09, .09), (s * .74 - .08, s * .74 + .08), (-3.6, -1.0), .03), .02)
    return v.mesh()


def case_pink():
    return turned([(-3.5, 0), (-3.5, .56), (-1.05, .56), (-1.05, 0)], (.62, 0, 0), 'z', 32)


def case_teal():
    return turned([(-3.5, 0), (-3.5, .56), (-1.05, .56), (-1.05, 0)], (-.62, 0, 0), 'z', 32)


def _tiny(p):
    return at(p, (.05, 0, -2.35), (0, 6, 180), scale=.50)


def tiny_box():
    """It is still on."""
    return _tiny(the_box(.055))


def tiny_glass():
    return _tiny(box_glass())


def tiny_tubes():
    return _tiny(box_tubes())


def tiny_metal():
    return join([_tiny(box_metal()), at(ring(.24, .05), (0, 0, -.25)), tube(C3((0, 0, -.46), (.02, .0, -1.0), (.05, .0, -1.55)), .04, 10)])


SHEET = dict(sign_back=(sign_back, 'chapel_iron', 0), tube_rack=(tube_rack, 'chapel_iron', 0), seven_gate=(seven_gate, 'chapel_iron', 0), the_box=(the_box, 'lux_magenta', 0), quad_face=(quad_face, 'quad_black', 0), cell_crate=(cell_crate, 'chapel_iron', 0),
             torch=(torch, 'torch_gold', 0), cage_lamp=(cage_lamp, 'chapel_iron', 0), fire_window=(fire_window, 'lux_black', 0), hung_cloth=(hung_cloth, 'rite_cloth', 0), skull_door=(skull_door, 'lux_teal', 0), tusk_leg=(tusk_leg, 'old_bone', 0))
WITH = dict(sign_back=[('sign_outer', sign_outer, 'neon_pink'), ('sign_inner', sign_inner, 'neon_teal'), ('sign_wire', sign_wire, 'wire_vinyl')], tube_rack=[('rack_teal', rack_teal, 'neon_teal'), ('rack_pink', rack_pink, 'neon_pink')], seven_gate=[('gate_star', gate_star, 'lux_black'), ('gate_pool', gate_pool, 'goo_teal')],
            the_box=[('box_glass', box_glass, 'lux_black'), ('box_tubes', box_tubes, 'neon_teal'), ('box_metal', box_metal, 'altar_chrome')], quad_face=[('quad_eyes', quad_eyes, 'neon_pink'), ('quad_bores', quad_bores, 'torch_gold')], cell_crate=[('crate_cells', crate_cells, 'neon_teal'), ('crate_pink', crate_pink, 'neon_pink'), ('crate_bars', crate_bars, 'altar_chrome')],
            torch=[('torch_fire', torch_fire, 'neon_pink')], cage_lamp=[('cage_light', cage_light, 'neon_white'), ('cage_chain', cage_chain, 'chapel_iron')], fire_window=[('window_lead', window_lead, 'chapel_iron'), ('window_flame', window_flame, 'pane_pink'), ('window_sky', window_sky, 'pane_teal')], hung_cloth=[('cloth_bar', cloth_bar, 'chapel_iron'), ('cloth_skull', cloth_skull, 'old_bone')],
            skull_door=[('door_iron', door_iron, 'chapel_iron'), ('door_head', door_head, 'old_bone'), ('door_eyes', door_eyes, 'neon_pink')], tusk_leg=[('leg_point', leg_point, 'altar_chrome'), ('leg_glow', leg_glow, 'neon_teal')])

# what this mod puts on a gun. Nothing here fires
ATTACH = dict(
    NeonChoke=dict(tag='Neon Choke', place='muzzle', size=2, does=dict(hurt=1.2, kick=.9, long=3.8), parts=[('chrome', neon_choke, 'altar_chrome', 0.0), ('pink', choke_pink, 'neon_pink', 0.0), ('teal', choke_teal, 'neon_teal', 0.0)]),
    SevenSight=dict(tag='Seven Thorns', place='top', size=2, does=dict(sight=(0, 0, 1.95)), parts=[('ring', seven_sight, 'chapel_iron', 0.0), ('neon', seven_neon, 'neon_pink', 0.0), ('foot', seven_foot, 'quad_black', 0.0), ('bead', seven_bead, 'neon_teal', 0.0)]),
    TubeLight=dict(tag='Two Tubes', place='side', size=2, does=dict(light=1), parts=[('tray', side_tray, 'chapel_iron', 0.0), ('pink', side_pink, 'neon_pink', 0.0), ('teal', side_teal, 'neon_teal', 0.0)]),
    FallenBlade=dict(tag='The Sign off the Door', place='under', size=2, does=dict(blade=90), parts=[('blade', fallen_blade, 'altar_chrome', 0.0), ('neon', blade_neon, 'neon_pink', 0.0), ('rig', blade_rig, 'chapel_iron', 0.0)]),
    TwinCell=dict(tag='Pink and Teal', place='magazine', size=2, does=dict(more=40), parts=[('case', twin_case, 'chapel_iron', 0.0), ('pink', case_pink, 'neon_pink', 0.0), ('teal', case_teal, 'neon_teal', 0.0)]),
    TinyBox=dict(tag='The Box', place='charm', size=1, does={}, parts=[('box', tiny_box, 'lux_magenta', 0.0), ('glass', tiny_glass, 'lux_black', 0.0), ('tubes', tiny_tubes, 'neon_teal', 0.0), ('metal', tiny_metal, 'altar_chrome', 0.0)]))
