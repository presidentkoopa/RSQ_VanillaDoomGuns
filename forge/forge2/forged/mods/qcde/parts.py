"""QCDE's own fittings: what is bolted, wound, racked and spinning on an arena's guns, and what lies about between them. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, circle, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)                                       # made facing -y; now it faces -x, where the eye is
pol = lambda r, a, y=0.0, c=(0, 0): (c[0] + r * math.cos(a), y, c[1] + r * math.sin(a))


def bolts(P, r=.10, out=.07, axis='y'):
    """Six-sided heads. P: where each one's face is."""
    s = -1 if axis == 'y' else 1
    return join([turned([(-out, 0), (-out, r * .8), (-out * .6, r), (out, r), (out, 0)], p, axis, 6) for p in P])


# ================================================================ things that go on a fist
def _blade_wheel(R=1.75, n=6, hub=.52, half=.075, y=0.0, vox=.026):
    """WPN1: six leaves, each hooked the way it turns, ground on one side; a deep hub."""
    def draw(b, m):
        for k in range(n):
            a = TAU * k / n
            q = lambda r, d: (r * math.cos(a + d), r * math.sin(a + d))
            K._poly(b, m, np.vstack([spline([q(.30, -.55), q(R * .55, -.30), q(R * .86, -.13), q(R, .10)], 8), spline([q(R, .10), q(R * .78, .22), q(R * .55, .28), q(.30, .75)], 8)]))
            K._dot(b, m, q(R * .62, .0), .10, 0)
        K._dot(b, m, (0, 0), hub), K._dot(b, m, (0, 0), .17, 0)

    def more(v):
        v.add(v.meet(v.hoop((0, y, 0), hub * .92, .15), v.F * 0 + 9), .04)
    return fret(draw, R + .1, half, y=y, vox=vox, edge=.055, more=more)


def gaunt_wheel():
    return at(_blade_wheel(1.72), (.62, -.42, .30))


def gaunt_shell(vox=.034):
    """The housing: one hooked shell over the fist, a cowl over the wheel's root, a bar to hold."""
    v = Mud((-2.4, 1.4), (-.75, .95), (-1.75, 1.7), vox)
    P = spline([(-.55, 1.45), (-1.35, 1.52), (-2.05, .95), (-2.22, .05), (-1.98, -.85), (-1.35, -1.50), (-.35, -1.55), (.42, -1.18), (.15, -.92), (-.62, -1.0), (-1.28, -.68), (-1.45, .0), (-1.18, .55), (-.55, .72), (.15, .62), (.55, .92), (.20, 1.32)], 6, closed=True)
    v.add(v.plate(P, .62, .16, y=.25))
    v.cut(v.plate(spline([(-.75, 1.22), (-1.35, 1.22), (-1.78, .78), (-1.92, .1)], 8), 9, .0, width=.055), .02)
    for k in range(4):                                                                 # slots in the cowl
        v.cut(v.box((-.95 + .28 * k, -.80 + .28 * k), (-9, -.20), (.86, 1.16), .03), .03)
    v.cut(v.plate(spline([(-1.70, -.80), (-1.18, -1.24), (-.35, -1.30)], 8), .14, .02, y=-.42, width=.20), .03)
    return v.mesh()


def gaunt_iron():
    """The black part: motor, arm, grip, hoses."""
    v = Mud((-1.7, 1.5), (-.62, .95), (-1.1, 1.2), .034)
    v.add(v.rody(.62, .30, .62, -.25, .85, .10)).add(v.rody(.62, .30, .42, -.33, .3, .05))
    v.add(v.box((-1.45, .4), (-.12, .72), (.05, .62), .12), .08)
    v.add(v.rody(-.95, -.35, .19, -.4, .8, .05)).add(v.box((-1.12, -.78), (.0, .5), (-.85, .3), .08), .05)
    for k in range(4):
        v.cut(v.box((-.62 + .22 * k, -.50 + .22 * k), (-9, .06), (.14, .54), .02), .02)
    hub = turned([(-.72, 0), (-.72, .10), (-.66, .24), (-.52, .30), (-.40, .30), (-.40, 0)], (.62, 0, .30), 'y', 32)
    return join([v.mesh(), hub] + [tube(C3((-.35, -.2, .55 + d), (-.15, -.55, -.15 + d), (.25, -.4, -.72 + d), (.0, .1, -1.05)), .085, 12) for d in (0, -.22)] + [bolts([pol(.40, TAU * k / 5, -.36, (.62, .30)) for k in range(5)], .055, .04)])


def spike_cuff(vox=.036):
    """Q3A1: iron over the knuckles, a pyramid on every plate, all pointing at somebody."""
    v = Mud((-1.8, 1.8), (-1.5, 1.2), (-.55, 2.35), vox)
    v.add(v.meet(v.egg((0, .35, .55), (1.55, 1.35, 1.75)), v.box((-9, 9), (-9, 1.05), (-.45, 9)), .08))
    v.cut(v.egg((0, .55, .25), (1.25, 1.12, 1.45)), .03).cut(v.box((-9, 9), (.62, 9), (-9, 9)), .03)
    for z, n_, wide in ((.02, 6, 82), (.72, 5, 76), (1.40, 4, 72), (1.95, 2, 40)):
        for p in L(-wide, wide, n_):
            t = math.sqrt(max(.02, 1 - ((z - .55) / 1.75) ** 2))
            x = 1.55 * t * math.sin(math.radians(p))
            c = np.array([x, .35 - 1.35 * t * math.cos(math.radians(p)), z])
            n = np.array([x / 1.55 ** 2, (c[1] - .35) / 1.35 ** 2, (z - .55) / 1.75 ** 2])
            n /= np.linalg.norm(n)
            a = np.cross(n, (0, 0, 1.0)); a /= np.linalg.norm(a)
            e = np.cross(a, n)
            q = .29
            v.add(v.hull([c + n * .62] + [c + a * s * q + e * t2 * q - n * d for s in (1, -1) for t2 in (1, -1) for d in (-.10, .35)]), .015)
    return v.mesh()


def cuff_band():
    """The wrist: a sprung steel band, a hinge pin each side, a lining."""
    v = Mud((-1.9, 1.9), (-1.4, 1.2), (-1.75, .0), .034)
    r = lambda z0, z1, R, e: v.lathe([(z0, R - .04), (z0 + .07, R), (z1 - .07, R), (z1, R - .04)], c=(0, .35), squash=.88)
    v.add(r(-1.65, -.35, 1.42, 0)).add(r(-1.52, -1.26, 1.52, 0), .04).add(r(-.72, -.46, 1.52, 0), .04)
    v.cut(v.lathe([(-9, 1.26), (9, 1.26)], c=(0, .35), squash=.88), .03).cut(v.box((-9, 9), (.62, 9), (-9, 9)), .03)
    v.cut(v.box((-.62, .62), (-9, -.98), (-1.13, -.85), .05), .03)
    out = [v.mesh()]
    for s in (1, -1):
        out += [turned([(-.14, 0), (-.14, .30), (-.07, .36), (.10, .36), (.10, 0)] if s < 0 else [(-.10, 0), (-.10, .36), (.07, .36), (.14, .30), (.14, 0)], (s * 1.55, .30, -1.0), 'x', 32), ball((s * 1.72, .30, -1.0), .13, 12)]
    return join(out)


def scale_plate(vox=.034):
    """Q4A1: a forearm of overlapping plates, a lamp under every other one (scale_lamps), one blade out of the wrist (scale_blade)."""
    v = Mud((-1.65, 1.65), (-1.35, .9), (-2.2, 2.3), vox)
    for k in range(6):
        z, w = 1.85 - .72 * k, .98 + .10 * k
        P = [(-w, z + .28), (-w * .5, z + .42), (0, z + .46), (w * .5, z + .42), (w, z + .28), (w * 1.02, z - .32), (w * .55, z - .50), (0, z - .64), (-w * .55, z - .50), (-w * 1.02, z - .32)]
        d = v.side(P)
        r = w + .22 - .0 * k
        shell = v.meet(np.broadcast_to(r - np.hypot(v.X, (v.Y - .35) * 1.0) - .34 * (v.Z - z + .6) / 1.0, v.F.shape), d[:, None, :], .05)
        shell = v.meet(shell, np.broadcast_to(np.hypot(v.X, v.Y - .35) - (r - .46), v.F.shape), .03)
        v.add(v.meet(shell, np.broadcast_to(.38 - v.Y, v.F.shape)))
        if k % 2:
            for x in (-.30, .30):
                v.cut(v.box((x - .19, x + .19), (-9, .0), (z - .30, z - .02), .05), .03)
        for s in (1, -1):
            a = math.radians(38)
            v.add(v.egg((s * r * math.sin(a), .35 - r * math.cos(a) + .04, z - .06), (.075, .075, .075)), .02)
    return v.mesh()


def scale_lamps():
    out = []
    for k in (1, 3, 5):
        z, w = 1.85 - .72 * k, .98 + .10 * k
        for x in (-.30, .30):
            out.append(turned([(-.17, 0), (-.17, .10), (-.12, .15), (.12, .15), (.17, .10), (.17, 0)], (x, .35 - math.sqrt((w + .22) ** 2 - x * x) - .02, z - .16), 'x', 20))
    return join(out)


def scale_blade():
    v = Mud((.9, 2.35), (-.45, .75), (-1.6, 1.3), .028)
    d = v.side(np.vstack([spline([(1.05, -1.35), (1.85, -.95), (2.20, .05), (2.05, 1.18)], 10), spline([(2.05, 1.18), (1.72, .35), (1.05, .05)], 10)]))
    v.add(v.plate(d, np.clip(d * .55, .004, .10), .0, y=.15))
    v.add(v.box((.95, 1.45), (-.05, .35), (-1.15, -.10), .06), .05)
    return v.mesh()


# ================================================================ engines
def coil_frame(vox=.036):
    """HIA7: the cannon's core: two six-sided end plates with spokes, three rails, a handle; copper between, one blue tube through the middle."""
    v = Mud((-2.35, 2.35), (-1.5, 1.5), (-1.55, 1.95), vox)
    hx = lambda R: [(R * math.cos(math.radians(60 * k + 30)), R * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    for x0, x1 in ((-2.1, -1.72), (1.72, 2.1)):
        s = [np.array([(x, y, z) for x in (x0, x1) for y, z in hx(1.42)])]
        v.add(v.meet(v.hull(s[0]), v.F * 0 + 9))
        for k in range(6):
            a = math.radians(60 * k + 60)
            v.cut(v.hull([(x, r * math.cos(a + d), r * math.sin(a + d)) for x in (x0 - .2, x1 + .2) for r, d in ((.52, .28), (.52, -.28), (1.10, .36), (1.10, -.36))]), .03)
        v.cut(v.rodx(0, 0, .30, x0 - .3, x1 + .3), .02)
    for a in (90, 210, 330):
        t = math.radians(a)
        v.add(v.rodx(1.26 * math.cos(t), 1.26 * math.sin(t), .13, -1.9, 1.9, .03), .03)
        for x in (-2.12, 2.12):
            v.add(v.egg((x, 1.26 * math.cos(t), 1.26 * math.sin(t)), (.10, .19, .19)), .03)
    v.add(v.worm(C3((-1.0, 0, 1.30), (-.92, 0, 1.72), (0, 0, 1.80), (.92, 0, 1.72), (1.0, 0, 1.30)), .115), .06)
    return v.mesh()


def coil_wire():
    out = []
    for c in (-1.05, 0, 1.05):
        for r in (.92, .80):
            out.append(tube(coil(r, c - .36, c + .36, 6), .068, 10))
        out.append(bush([(c - .40, .50), (c - .40, .74), (c + .40, .74), (c + .40, .50)]))
    return join(out)


def coil_spools():
    return join([bush([(x - .055, .46), (x - .055, 1.04), (x + .055, 1.04), (x + .055, .46)]) for c in (-1.05, 0, 1.05) for x in (c - .46, c + .46)])


def coil_tube():
    return turned([(-2.05, 0), (-2.0, .22), (-1.9, .28), (1.9, .28), (2.0, .22), (2.05, 0)], (0, 0, 0), 'x', 32)


def eye_shell(vox=.036):
    """WPN8: the big one's middle: fat enamel lobes shut round a round green window (eye_iron, eye_core)."""
    v = Mud((-2.35, 2.2), (-1.15, .95), (-1.75, 1.75), vox)
    v.add(v.plate(spline([(-2.15, -.35), (-1.95, .55), (-1.25, 1.18), (-.35, 1.32), (.10, 1.05), (-.55, .72), (-1.02, .05), (-.92, -.55), (-1.35, -1.05), (-1.95, -.95)], 6, closed=True), .72, .22))
    v.add(v.plate(spline([(.62, 1.52), (1.55, 1.30), (2.02, .62), (1.95, .15), (1.48, .35), (1.10, .82), (.45, 1.12)], 6, closed=True), .72, .20))
    v.add(v.plate(spline([(-.62, -1.12), (.15, -1.02), (.92, -.90), (1.40, -.42), (1.92, -.55), (1.82, -1.10), (1.05, -1.52), (-.20, -1.60)], 6, closed=True), .72, .20))
    for k in range(4):
        v.cut(v.box((-1.78 + .20 * k, -1.67 + .20 * k), (-9, -.55), (.10, .62), .03), .03)
    v.cut(v.plate(spline([(-.10, -1.33), (.90, -1.24), (1.52, -.86)], 8), .12, .02, y=-.74, width=.09), .02)
    return v.mesh()


def eye_iron():
    v = Mud((-1.75, 1.85), (-.98, .85), (-1.35, 1.45), .034)
    v.add(v.rody(.20, 0, 1.16, -.62, .75, .10)).add(v.box((-1.5, 1.7), (-.42, .62), (-.62, .55), .12), .08)
    v.add(v.hoop((.20, -.64, 0), .84, .17), .05)
    for k in range(8):
        a = TAU * (k + .5) / 8
        v.add(v.box(*[(q - .13, q + .13) for q in (.20 + 1.06 * math.cos(a),)], (-.80, -.4), (1.06 * math.sin(a) - .13, 1.06 * math.sin(a) + .13), .04), .03)
    v.cut(v.rody(.20, 0, .70, -9, -.30), .04)
    return join([v.mesh()] + [tube(C3((x, -.45, .75), (x + .28, -.86, 1.10), (x + .62, -.55, 1.28)), .10, 12) for x in (-.72, -.42)])


def eye_core():
    return turned([(-.62, 0), (-.60, .20), (-.52, .42), (-.38, .60), (-.25, .68), (-.2, .68), (-.2, 0)], (.20, 0, 0), 'y', 48)


def eye_bars():
    """Three claws over the light."""
    return join([tube(C3(pol(.86, a, -.74, (.20, 0)), pol(.55, a + .10, -.90, (.20, 0)), pol(.24, a + .05, -.80, (.20, 0))), [.13] * 5 + [.12] * 5 + list(L(.12, .05, 5)), 12) for a in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 - TAU / 3)])


def nail_crown(vox=.034):
    """WPND: ten bores in a ring, a collar, a gearbox. It arrives before you hear it (nail_shroud, nail_feed)."""
    v = Mud((-2.0, 2.45), (-1.3, 1.3), (-1.3, 1.3), vox)
    v.add(v.rodx(0, 0, 1.0, -1.9, -.9, .12))
    for k in range(8):
        a = TAU * k / 8
        y, z = .72 * math.cos(a), .72 * math.sin(a)
        v.add(v.rodx(y, z, .235, -1.0, 2.3, .05), .02)
        v.cut(v.rodx(y, z, .135, 1.0, 9), .02)
    for x in (-.35, 2.0):
        v.add(v.rodx(0, 0, 1.06, x - .12, x + .12, .04), .02)
        for k in range(8):
            a = TAU * k / 8
            v.cut(v.rodx(.72 * math.cos(a), .72 * math.sin(a), .135, 1.0, 9), .02)
    v.cut(v.rodx(0, 0, .30, .9, 9), .04)
    return v.mesh()


def nail_shroud():
    v = Mud((-2.1, 1.35), (-1.5, 1.5), (-1.55, 1.6), .036)
    v.add(v.rodx(0, 0, 1.36, .1, 1.2, .10)).add(v.rodx(0, 0, 1.24, -2.0, -1.0, .14)).add(v.box((-1.9, 1.0), (-.42, .42), (1.0, 1.50), .10), .08)
    v.cut(v.rodx(0, 0, 1.12, -.9, 9), .03)
    for k in range(5):
        a = math.radians(-160 + 35 * k)
        v.cut(v.worm([(.38, 1.3 * math.cos(a), 1.3 * math.sin(a)), (.95, 1.3 * math.cos(a), 1.3 * math.sin(a))], .12), .03)
    for x in (-1.45, -.95, -.45):
        v.cut(v.box((x - .06, x + .28), (-.28, .28), (1.40, 9), .03), .03)
    return v.mesh()


def nail_feed():
    """The belt: nails on their sides, round and in underneath."""
    P = C3((-1.45, -.90, -.55), (-1.45, -1.25, -1.25), (-1.45, -.60, -1.95), (-1.45, .35, -2.05))
    out = []
    for q in P[::2]:
        out += [tube([q - (.42, 0, 0), q + (.34, 0, 0), q + (.55, 0, 0)], [.115, .115, .015], 10), turned([(-.05, 0), (-.05, .17), (.05, .17), (.05, 0)], q - (.42, 0, 0), 'x', 14)]
    return join(out)


# ================================================================ what lies about
def power_orb():
    """PWRBA: hangs over the middle of the map and hums."""
    return ball((0, 0, .15), 1.02, 40)


def orb_cage(vox=.034):
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-2.1, 1.75), vox)
    for ax, sq in (('y', 1), ('x', 1), ('z', 1)):
        v.add(v.hoop((0, 0, .15), 1.42, .105, ax), .04)
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)):
        d = np.array(d, float)
        v.add(v.worm([d * 1.52 + (0, 0, .15), d * 1.06 + (0, 0, .15)], [.17, .05]), .04)
        v.add(v.egg(d * 1.46 + (0, 0, .15), (.24, .24, .24)), .05)
    v.add(v.lathe([(-2.05, 1.15), (-1.92, 1.20), (-1.78, 1.0), (-1.62, .42), (-1.40, .30), (-1.2, .22)]), .06)
    for k in range(6):
        a = TAU * k / 6
        v.cut(v.egg((1.0 * math.cos(a), 1.0 * math.sin(a), -1.80), (.12, .12, .2)), .02)
    return v.mesh()


def spike_mine(vox=.034):
    """STIBA: a lump of iron with a spike on every side it has. One seam, four rivets, no switch."""
    v = Mud((-2.15, 2.15), (-2.15, 2.15), (-2.15, 2.15), vox)
    v.add(v.egg((0, 0, 0), (1.05, 1.05, 1.05)))
    g = (1 + 5 ** .5) / 2
    N = np.array([(0, s, t * g) for s in (1, -1) for t in (1, -1)] + [(s, t * g, 0) for s in (1, -1) for t in (1, -1)] + [(s * g, 0, t) for s in (1, -1) for t in (1, -1)], float)
    N /= np.linalg.norm(N[0])
    for n in N:
        v.add(v.worm([n * .85, n * 1.10], [.40, .34]), .06), v.add(v.worm([n * 1.05, n * 1.5, n * 2.02], [.24, .15, .02]), .03)
        a = np.cross(n, (.3, .2, 1.0)); a /= np.linalg.norm(a)
        b = np.cross(n, a)
        for k in range(4):
            t = TAU * k / 4
            v.add(v.egg(n * 1.12 + .30 * (a * math.cos(t) + b * math.sin(t)), (.05, .05, .05)), .015)
    v.cut(v.hoop((0, 0, 0), 1.06, .045, 'z'), .02)
    return v.mesh()


def _round_box(e, z=1.12, x=1.55):
    return spline([(-x + e, -z * .5), (-x + e, z * .5), (-x * .62, z - e), (x * .62, z - e), (x - e, z * .5), (x - e, -z * .5), (x * .62, -z + e), (-x * .62, -z + e)], 6, closed=True)


def ammo_box(vox=.034):
    """The box: round-shouldered, a colour you can see from the far door, a picture let into its lid (box_iron, box_mark)."""
    v = Mud((-1.75, 1.75), (-.95, .95), (-1.3, 1.3), vox)
    v.add(v.plate(_round_box(0), .80, .20)).cut(v.plate(_round_box(.42), .20, .05, y=-.90), .05)
    v.cut(v.plate(_round_box(-.05), .035, .0, y=.28), .02)
    return v.mesh()


def box_iron():
    v = Mud((-1.95, 1.95), (-1.0, 1.0), (-1.5, 1.7), .034)
    for s in (1, -1):
        for z in (.52, -.52):
            v.add(v.box(sorted((s * 1.36, s * 1.72)), (-.62, .62), (z - .20, z + .20), .07)), v.cut(v.box(sorted((s * 1.62, s * 9)), (-.30, .30), (z - .08, z + .08), .03), .02)
        v.add(v.box((s * .78 - .16, s * .78 + .16), (-.55, .55), (-1.32, -.98), .06))
    v.add(v.worm(C3((-.72, 0, 1.02), (-.62, 0, 1.45), (0, 0, 1.52), (.62, 0, 1.45), (.72, 0, 1.02)), .12), .05)
    v.add(v.plate(_round_box(.40), .06, .02, y=-.68))
    return v.mesh()


def box_mark():
    """Rockets: a rocket. Standing up off the lid so a thumb can read it."""
    def draw(b, m):
        K._rocket(b, m, .02, 0, 1.95)
    return fret(draw, 1.2, .085, y=-.78, tall=.9, edge=.05, vox=.022)


def jump_tanks(vox=.036):
    """MDA1 of the UT pack: two fat orange bottles you fire at your own feet (tanks_iron)."""
    v = Mud((-2.35, 2.35), (-1.25, 1.25), (-1.75, 1.75), vox)
    for s in (1, -1):
        v.add(v.lathe([(-1.60, .86), (-1.50, .98), (-1.38, 1.02), (.95, 1.02), (1.30, .86), (1.52, .52), (1.62, .30)], c=(s * 1.16, 0)))
        for z in (-1.08, .72):
            v.cut(v.hoop((s * 1.16, 0, z), 1.03, .045, 'z'), .02)
        v.cut(v.lathe([(-9, .80), (-1.45, .80), (-1.22, .12), (-1.15, .02)], c=(s * 1.16, 0)), .03)
    return v.mesh()


def tanks_iron():
    out = []
    v = Mud((-1.1, 1.1), (-1.15, .75), (-1.3, 2.25), .036)
    v.add(v.box((-.42, .42), (-.78, .55), (-1.1, 1.25), .10))
    for k in range(6):
        v.cut(v.box((-.30, .30), (-9, -.66), (-.92 + .24 * k, -.80 + .24 * k), .03), .02)
    v.add(v.rodx(0, 1.72, .17, -1.0, 1.0, .04), .03).add(v.box((-.17, .17), (-.17, .17), (1.1, 1.75), .05), .08)
    v.add(v.box((-.30, .30), (-.92, -.55), (.72, 1.08), .05), .03)
    out.append(v.mesh())
    for s in (1, -1):
        out += [turned([(1.50, 0), (1.50, .42), (1.62, .46), (1.78, .40), (1.92, .24), (1.92, 0)], (s * 1.16, 0, 0), 'z', 32), turned([(-1.62, 0), (-1.60, .14), (-1.32, .20), (-1.05, .10), (-1.05, 0)], (s * 1.16, 0, 0), 'z', 24)]
        out += [bush([(z - .10, 1.0), (z - .10, 1.09), (z + .10, 1.09), (z + .10, 1.0)], 'z', (s * 1.16, 0, 0)) for z in (-.62, .28)]
    return join(out)


def tanks_lamp():
    return turned([(-1.02, 0), (-1.0, .08), (-.94, .125), (-.86, .14), (-.86, 0)], (0, 0, .90), 'y', 24)


_TIP = (52, 0, 0)


def ripper_rack(vox=.036):
    """U6C5: a rail, a saw on it, another one behind. Bronze and pale steel, teeth both ways (ripper_disc, ripper_iron)."""
    v = Mud((-2.35, 2.35), (-.85, .85), (-1.0, 1.35), vox)
    v.add(v.box((-2.2, 1.9), (-.42, .42), (-.62, -.12), .08))
    for s in (1, -1):
        v.add(v.box((-2.25, 2.15), (s * .60 - .14, s * .60 + .14), (-.72, .30), .06), .03)
        v.cut(v.box((-2.0, 9), (s * .42 - .10, s * .42 + .10), (.02, .14)), .01)
        for x in L(-1.9, 1.7, 7):
            v.cut(v.egg((x, s * .76, -.42), (.11, .12, .11)), .02)
        v.add(v.hull([(x, s * .60 + d, z) for d in (-.09, .09) for x, z in ((1.55, .2), (2.05, .2), (2.22, 1.18), (2.02, 1.18), (1.72, .62))]), .04)
    for k in range(6):
        v.cut(v.box((-1.95 + .34 * k, -1.80 + .34 * k), (-.30, .30), (-9, -.52), .02), .02)
    return at(v.mesh(), (0, 0, 0), _TIP)


def _saw(R=1.25, n=20, half=.05):
    def draw(b, m):
        K._poly(b, m, [p for k in range(n) for p in ((R * .84 * math.cos(TAU * k / n), R * .84 * math.sin(TAU * k / n)), (R * math.cos(TAU * (k + .12) / n), R * math.sin(TAU * (k + .12) / n)), (R * .87 * math.cos(TAU * (k + .5) / n), R * .87 * math.sin(TAU * (k + .5) / n)))])
        K._dot(b, m, (0, 0), .20, 0)
        for k in range(5):
            K._dot(b, m, (R * .52 * math.cos(TAU * k / 5), R * .52 * math.sin(TAU * k / 5)), R * .15, 0)
    return at(fret(draw, R + .08, half, vox=.024, edge=.045), (0, 0, 0), (90, 0, 0))


def ripper_disc():
    return at(join([at(_saw(), (.78, 0, .38)), at(_saw(), (-1.05, 0, .38))]), (0, 0, 0), _TIP)


def ripper_iron():
    return at(join([p for x in (.78, -1.05) for p in (turned([(-.10, 0), (-.10, .30), (.05, .34), (.22, .24), (.30, .12), (.30, 0)], (x, 0, .40), 'z', 24), tube([(x, 0, -.2), (x, 0, .4)], .16, 14))] + [tube([(-2.2, 0, -.95), (1.5, 0, -.95)], .14, 14)] + [turned([(-.10, 0), (-.10, .24), (.10, .24), (.10, 0)], (x, 0, -.95), 'x', 24) for x in (-1.9, -.5, .9)]), (0, 0, 0), _TIP)


def horn_claw(vox=.036):
    """U1C5: it was dug out of something's back: two horns, ribbed, and a wet place between them (claw_cells, claw_flesh)."""
    v = Mud((-2.25, 2.25), (-1.0, .95), (-1.8, 2.35), vox)
    for s, h in ((1, 1.0), (-1, .82)):
        Q = C3((s * .35, .15, -1.25), (s * 1.15, .1, -.72), (s * 1.78, -.02, .30), (s * 1.70, -.18, 1.35 * h), (s * 1.05, -.30, 2.2 * h))
        t = L(0, 1, len(Q))
        v.add(v.worm(Q, (.56 * (1 - t) ** .7 + .03) * (1 + .09 * np.abs(np.sin(t * 34)))), .08)
    for k in range(3):
        v.add(v.worm(C3((-.72 + .3 * k, .25, -1.45), (-.75 + .72 * k, .55, -.4), (-.42 + .42 * k, .30, .55)), L(.17, .06, 15)), .06)
    v.add(v.egg((0, .30, -.72), (.95, .52, .80)), .12)
    return v.mesh()


def claw_cells():
    return join([at(ball((0, 0, 0), 1.0, 18), p) for p in ()] or [_egg((x, -.36, z), r) for x, z, r in ((0, .28, (.30, .24, .36)), (-.34, -.38, (.28, .24, .34)), (.36, -.32, (.29, .25, .36)), (.02, -.98, (.33, .26, .34)))])


def _egg(c, r, turn=0):
    v, f, b = ball((0, 0, 0), 1.0, 20)
    return at((v * np.array(r, np.float32), f, b), c, (0, turn, 0))


def claw_flesh():
    v = Mud((-1.1, 1.1), (-.62, .5), (-1.6, .95), .030)
    for x, z in ((0, .28), (-.34, -.38), (.36, -.32), (.02, -.98)):
        v.add(v.hoop((x, -.30, z), .36, .125), .10)
    v.add(v.egg((0, .08, -.42), (.78, .34, 1.12)), .10)
    for x, z in ((0, .28), (-.34, -.38), (.36, -.32), (.02, -.98)):
        v.cut(v.egg((x, -.42, z), (.29, .30, .34)), .04)
    return v.mesh()


def totem(vox=.032):
    """TOTMA: thrown down, it stands up and guards the place: a red spine, two grey leaves cut with nobody's letters."""
    v = Mud((-1.5, 1.5), (-.45, .45), (-2.3, 2.1), vox)
    for s in (1, -1):
        v.add(v.plate([(s * .34, 1.62), (s * 1.42, 1.82), (s * 1.18, 1.40), (s * 1.18, -1.42), (s * .74, -1.88), (s * .42, -1.55)], .16, .05))
        v.cut(v.plate([(s * .98, 1.12), (s * .98, -1.22), (s * .74, -1.48), (s * .60, -1.32), (s * .60, 1.12)], .09, .02, y=-.20), .02)
        for z in (.85, .25, -.35, -.95):
            v.cut(v.plate([(s * .66, z), (s * .79, z + .22), (s * .92, z), (s * .79, z - .10), (s * .79, z - .34)], 9, .0, width=.055), .01)
    return v.mesh()


def totem_spine():
    v = Mud((-.95, .95), (-.5, .5), (-2.35, 2.35), .030)
    v.add(v.box((-.21, .21), (-.24, .24), (-1.55, 1.95), .05)).add(v.hull([(0, 0, -2.3), *[(s * .21, t * .22, -1.45) for s in (1, -1) for t in (1, -1)]]), .02)
    v.add(v.box((-.32, .32), (-.32, .32), (1.72, 2.22), .08), .04)
    v.add(v.worms(C3((.10, -.18, .85), (.45, -.20, 1.15), (.82, -.18, 1.66)), L(.13, .07, 15)), .05)
    for z in (.55, -.05, -.65):
        v.add(v.box((-.34, .34), (-.28, .28), (z - .08, z + .08), .03), .03)
    v.cut(v.box((-.065, .065), (-9, -.16), (-1.35, .42), .02), .02)
    return v.mesh()


def totem_light():
    return turned([(-1.33, 0), (-1.31, .05), (.38, .05), (.40, 0)], (0, -.19, 0), 'z', 12)


def team_flag(vox=.030):
    """BFLA: somebody else's, just now: cloth with the wind in it, torn where it was grabbed (flag_pole)."""
    x, z = L(-1.05, 2.05, 110), L(.10, 1.95, 70)
    X, Z = np.meshgrid(x, z, indexing='ij')
    t = (X + 1.05) / 3.1
    Y = .34 * t * np.sin(X * 2.9 + Z * .7) + .10 * t * np.sin(X * 6.1 - Z * 2.0)
    Z2 = Z - .28 * t ** 1.6 + .05 * np.sin(X * 3.3) * t
    rng = np.random.default_rng(5)
    end = np.interp(z, L(.1, 1.95, 15), 2.05 - np.abs(rng.normal(0, .17, 15)) - np.where(np.arange(15) % 4 == 2, .28, 0))
    keep = X <= end[None, :]
    keep &= ~(np.hypot(X - 1.15, (Z - 1.35) * 1.2) < .13) & ~(np.hypot((X - .35) * 1.4, Z - .52) < .10)
    n = X.size
    P = np.stack([X, Y - .022, Z2], -1).reshape(-1, 3)
    Q = np.stack([X, Y + .022, Z2], -1).reshape(-1, 3)
    I = np.arange(n).reshape(X.shape)
    k = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]
    a, b, c, d = (I[s] for s in ((slice(0, -1), slice(0, -1)), (slice(1, None), slice(0, -1)), (slice(1, None), slice(1, None)), (slice(0, -1), slice(1, None))))
    q = np.stack([a[k], b[k], c[k], d[k]], -1)
    f = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]                      # the edge: sides that only one triangle has
    key, rev = e[:, 0] * n + e[:, 1], e[:, 1] * n + e[:, 0]
    o = e[~np.isin(key, rev)]
    F = np.r_[f, f[:, ::-1] + n, np.c_[o[:, 1], o[:, 0], o[:, 0] + n], np.c_[o[:, 1], o[:, 0] + n, o[:, 1] + n]]
    u, i = np.unique(F, return_inverse=True)
    return np.r_[P, Q][u].astype(np.float32), np.ascontiguousarray(i.reshape(-1, 3).astype(np.int32)), np.zeros(len(u), np.float32)


def flag_pole():
    x = -1.13
    out = [tube([(x, 0, -2.25), (x, 0, 2.05)], .095, 16), turned([(2.0, 0), (2.0, .17), (2.10, .20), (2.18, .12), (2.28, .16), (2.62, .0)], (x, 0, 0), 'z', 24)]
    out += [at(ring(.15, .035), (x, 0, z), (90, 0, 0)) for z in (.20, 1.02, 1.84)]
    out += [turned([(z - .16, 0), (z - .16, .15), (z + .16, .15), (z + .16, 0)], (x, 0, 0), 'z', 20) for z in (-.62, -1.95)] + [tube(coil(.135, -.15, .15, 5) @ np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]) + (x, 0, -1.25), .035, 8)]
    return join(out)


def jump_pad(vox=.036):
    """Every map has one, and somebody waiting where it lands: a black dish, ribs, three arrows of light going out (pad_light)."""
    v = Mud((-2.3, 2.3), (-2.3, 2.3), (-.75, .65), vox)
    v.add(v.lathe([(-.62, 2.1), (-.42, 2.2), (-.12, 2.12), (.10, 1.78), (.12, 1.62)]))
    v.cut(v.lathe([(-.30, .30), (-.20, 1.05), (.05, 1.50), (.4, 1.66), (.5, 1.7)]), .04)
    for k in range(12):
        a = TAU * k / 12
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.46 * c, 1.46 * s, .02), (1.80 * c, 1.80 * s, .12), (2.16 * c, 2.16 * s, -.20)], [.10, .125, .09]), .04)
    v.add(v.hoop((0, 0, -.18), 1.02, .09, 'z'), .04).add(v.lathe([(-.4, .42), (-.16, .40), (-.04, .26), (.0, .1)]), .05)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        v.add(v.box((2.02 * math.cos(a) - .26, 2.02 * math.cos(a) + .26), (2.02 * math.sin(a) - .26, 2.02 * math.sin(a) + .26), (-.70, -.32), .08), .05)
    return at(v.mesh(), (0, 0, 0), (32, 0, 0))


def pad_light():
    t = L(0, TAU, 64, endpoint=False)
    out = [tube(np.c_[r * np.cos(t), r * np.sin(t), 0 * t + z], w, 12, close=True) for r, z, w in ((1.30, .0, .085), (.72, -.19, .065))] + [ball((0, 0, .02), .22, 16)]
    return at(join(out), (0, 0, 0), (32, 0, 0))


def frost_bottle():
    """MDAD: what the freezer drinks: a blue bottle in a sprung clip (bottle_iron, bottle_band)."""
    return turned(np.vstack([[(-1.82, 0)], spline([(-1.80, .35), (-1.66, .72), (-1.30, .86), (.9, .86), (1.42, .72), (1.72, .40), (1.80, .30)], 6), [(1.82, 0)]]), (0, 0, 0), 'z', 56)


def bottle_iron():
    v = Mud((-1.35, 1.35), (-1.15, 1.35), (-2.3, 2.45), .034)
    v.add(v.lathe([(1.66, .36), (1.72, .44), (2.0, .44), (2.08, .30), (2.35, .28), (2.42, .22)])).cut(v.rody(0, 2.20, .09, -9, 9), .02)
    v.add(v.box((-.30, .30), (.86, 1.10), (-2.2, 1.75), .05))
    for z in (-1.75, -1.35):
        v.cut(v.rody(0, z, .13, -9, 9), .02)
    for z in (-1.02, 1.05):
        v.add(v.meet(v.lathe([(z - .13, .99), (z + .13, .99)]), v.F * 0 + 9), .03)
    v.cut(v.lathe([(-1.5, .87), (1.5, .87)]))
    v.add(v.box((-.36, .36), (-.62, .98), (-2.2, -2.02), .05), .06)
    for z in (-1.02, 1.05):
        v.add(v.box((.80, 1.22), (-.24, .24), (z - .17, z + .17), .05), .03)
    return v.mesh()


def bottle_band():
    return bush([(-.22, .855), (-.22, .905), (.42, .905), (.42, .855)], 'z')


# ================================================================ on a gun
def blast_horn():
    """Q1A5, the wrong way round, which is the point: a bronze horn on the end of it, open all the way."""
    return bush([(0, .52), (0, .92), (.18, 1.0), (.62, 1.02), (.90, .92), (1.8, 1.0), (2.8, 1.26), (3.4, 1.60), (3.78, 1.95), (3.98, 2.0), (4.05, 1.90), (3.98, 1.78), (3.6, 1.52), (3.0, 1.12), (2.0, .82), (1.0, .62), (.6, .50)])


def blast_iron():
    out = [bush([(x - w, r - .05), (x - w, r + .10), (x + w, r + .10), (x + w, r - .05)]) for x, r, w in ((.36, 1.0, .20), (1.50, .97, .10), (2.30, 1.12, .10))]
    for k in range(6):
        a = TAU * k / 6
        f = lambda r, x: (x, r * math.cos(a), r * math.sin(a))
        out.append(tube([f(1.10, .45), f(1.09, 1.5), f(1.22, 2.3), f(1.50, 3.0)], [.095, .095, .095, .05], 12))
    return join(out)


def rail_ring():
    """Top: a round window in a green shell, open right through."""
    v = Mud((-1.55, 1.55), (-1.15, 1.15), (.35, 3.15), .028)
    v.add(v.rody(0, 1.85, 1.16, -.82, .82, .14)).add(v.box((-.62, .62), (-.70, .70), (.5, 1.1), .12), .12)
    v.add(v.box((-.30, .30), (-1.0, .92), (2.82, 3.08), .06), .05)
    v.cut(v.rody(0, 1.85, .84, -9, 9), .07)
    for s in (1, -1):
        for k in range(3):
            v.cut(v.box(sorted((s * 1.02, s * 9)), (-.50 + .38 * k, -.28 + .38 * k), (1.55, 2.15), .03), .03)
    return at(v.mesh(), (0, 0, 0), FWD)


def rail_foot():
    v = Mud((-1.35, 1.35), (-.72, .72), (-.05, .85), .030)
    v.add(v.box((-1.2, 1.2), (-.58, .58), (0, .36), .07)).add(v.box((-.62, .62), (-.44, .44), (.25, .72), .08), .08)
    for x in (-.88, .88):
        v.add(v.rody(x, .18, .14, -.70, .70, .04), .02)
    return join([v.mesh(), at(bush([(-.62, .80), (-.62, .885), (.62, .885), (.62, .80)], 'x'), (0, 0, 1.85))])


def rail_wires():
    """Three claws, a gap in the middle just wide enough for a head."""
    out = [tube([(0, .84 * math.cos(a), 1.85 + .84 * math.sin(a)), (0, .30 * math.cos(a), 1.85 + .30 * math.sin(a))], [.065, .022], 10) for a in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 - TAU / 3)]
    return join(out)


def rail_dot():
    return ball((0, 0, 1.85), .052, 14)


def orb_lamp():
    return at(_egg((0, 0, 0), (.62, .62, .62)), (.30, 1.22, .10))


def orb_grip(vox=.028):
    """Side: a claw that has hold of the power orb. It lights the room, and everybody knows you have it."""
    v = Mud((-.95, 1.45), (-.05, 2.1), (-1.1, 1.2), vox)
    v.add(v.box((-.75, 1.15), (0, .24), (-.62, .78), .06)).add(v.lathe([(.1, .42), (.45, .40), (.70, .55)], c=(.30, .10), axis='y'), .08)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        q = lambda r, y: (.30 + r * math.cos(a), y, .10 + r * math.sin(a))
        v.add(v.worm(C3(q(.40, .52), q(.80, .85), q(.84, 1.32), q(.48, 1.82)), L(.15, .05, 22)), .05)
    for x in (-.52, .92):
        v.add(v.egg((x, .24, .08), (.11, .07, .11)), .02)
    return v.mesh()


def under_wheel():
    return at(_blade_wheel(1.62), (4.0, 0, -1.65))


def under_shell(vox=.034):
    """Under: the gauntlet with nobody's fist in it, hung by its motor."""
    v = Mud((-.35, 4.6), (-.72, .72), (-2.45, .05), vox)
    v.add(v.box((0, 2.6), (-.40, .40), (-.55, 0), .10))
    P = spline([(.15, -.35), (.15, -1.10), (.75, -1.60), (1.65, -1.72), (2.15, -1.45), (2.95, -.42), (3.55, -.10), (4.35, -.22), (4.20, -.02), (2.4, .0), (.8, -.02)], 6, closed=True)
    v.add(v.plate(P, .60, .16), .04).cut(v.box((2.2, 9), (-.17, .17), (-9, -.10)), .03)
    for k in range(4):
        v.cut(v.hull([(x, y, z) for y in (-.9, -.50) for x, z in ((.55 + .30 * k, -.55), (.68 + .30 * k, -.55), (.90 + .30 * k, -1.15), (.77 + .30 * k, -1.15))]), .02), v.cut(v.hull([(x, y, z) for y in (.50, .9) for x, z in ((.55 + .30 * k, -.55), (.68 + .30 * k, -.55), (.90 + .30 * k, -1.15), (.77 + .30 * k, -1.15))]), .02)
    return v.mesh()


def under_motor():
    v = Mud((1.8, 4.6), (-.72, .72), (-2.3, -.4), .030)
    for s in (1, -1):
        v.add(v.plate([(2.15, -.72), (2.55, -.62), (4.18, -1.42), (4.28, -1.75), (4.02, -1.98), (3.72, -1.92), (2.15, -1.32)], .11, .04, y=s * .32))
        v.add(v.rody(4.0, -1.65, .36, *sorted((s * .20, s * .58)), .06), .03)
    v.add(v.rody(4.0, -1.65, .15, -.5, .5))
    return v.mesh()


def bolt_tubes(vox=.032):
    """Under: three short tubes, one above two, and a bolt waiting in each (bolt_shell, bolt_heads)."""
    v = Mud((-.1, 4.5), (-1.15, 1.15), (-2.25, .0), vox)
    for y, z in ((0, -.72), (-.52, -1.58), (.52, -1.58)):
        v.add(v.rodx(y, z, .50, .3, 4.3, .06), .03)
        v.add(v.rodx(y, z, .56, 3.85, 4.38, .06), .02)
    for y, z in ((0, -.72), (-.52, -1.58), (.52, -1.58)):
        v.cut(v.rodx(y, z, .37, .9, 9), .03)
    v.add(v.rodx(0, -1.28, .72, 0, .8, .12), .05)
    return v.mesh()


def bolt_shell():
    v = Mud((.2, 3.6), (-1.25, 1.25), (-2.35, .05), .034)
    P = [(0, -.10), (-.62, -.42), (-1.16, -1.50), (-1.10, -1.98), (-.60, -2.22), (.60, -2.22), (1.10, -1.98), (1.16, -1.50), (.62, -.42)]
    v.add(v.meet(v.hull([(x, y, z) for x in (.75, 3.30) for y, z in P]), v.F * 0 + 9)).add(v.box((.5, 3.2), (-.42, .42), (-.62, 0), .08), .05)
    v.cut(v.hull([(x, y, z) for x in (.95, 1.30, 2.85, 3.05) for y in (-2, 2) for z in ((-1.32, -1.05) if x in (.95, 3.05) else (-1.45, -.92))]), .03)
    for y, z in ((0, -.72), (-.52, -1.58), (.52, -1.58)):
        v.cut(v.rodx(y, z, .505, -9, 9), .0)
    v.cut(v.rodx(0, -1.28, .72, -9, .9), .0)
    return v.mesh()


def bolt_heads():
    out = []
    for y, z in ((0, -.72), (-.52, -1.58), (.52, -1.58)):
        out += [turned([(2.2, 0), (2.2, .30), (3.75, .30), (3.95, .22), (4.22, .02), (4.23, 0)], (0, y, z), 'x', 24)]
    return join(out)


def nail_can(vox=.034):
    """Magazine: a blue can of nails, a slot down each side so you can see how it is going (can_nails, can_iron)."""
    v = Mud((-1.65, 1.65), (-1.0, 1.0), (-4.4, .1), vox)
    a = lambda z0, z1, w: [(-1.45, z0), (1.25, z0), (1.45, z0 + .25), (1.45, z1), (-1.45, z1)]
    v.add(v.plate(a(-3.9, -.62, 0), .82, .16))
    v.cut(v.box((-1.18, 1.18), (-.60, .60), (-3.6, 9), .05), .02)
    for x in (-.62, .62):
        v.cut(v.box((x - .24, x + .24), (-9, 9), (-3.35, -1.05), .10), .04)
    for z in (-3.62, -.86):
        for s in (1, -1):
            v.cut(v.box((-9, 9), sorted((s * .78, s * 9)), (z - .035, z + .035)), .01)
    return v.mesh()


def can_nails():
    out = []
    for k in range(11):
        z = -3.38 + .245 * k
        for y in (-.40, 0, .40):
            out += [tube([(-1.02, y, z), (.72, y, z), (1.08, y, z)], [.085, .085, .012], 8), turned([(-.04, 0), (-.04, .125), (.04, .125), (.04, 0)], (-1.05, y, z), 'x', 12)]
    return join(out)


def can_iron():
    v = Mud((-1.7, 1.7), (-1.05, 1.05), (-4.35, .1), .034)
    v.add(v.box((-1.32, 1.32), (-.72, .72), (-.70, 0), .08)).cut(v.box((-1.05, 1.05), (-.46, .46), (-9, 9), .04), .03)
    v.add(v.box((-1.55, 1.55), (-.92, .92), (-4.22, -3.84), .12))
    for x in L(-1.1, 1.1, 6):
        v.cut(v.box((x - .07, x + .07), (-9, -.84), (-4.14, -3.92), .02), .02), v.cut(v.box((x - .07, x + .07), (.84, 9), (-4.14, -3.92), .02), .02)
    return v.mesh()


def _sign(p):
    return at(p, (.06, 0, -2.55), (0, 6, 180))                  # its words on the left, where he sees them


def sign_board():
    """A bit of card on a stick, hung off the gun by its string. Everybody has seen it. Nobody has the bones."""
    v = Mud((-1.25, 1.25), (-.12, .12), (-.85, .90), .024)
    P = [(-1.12, -.70), (-.2, -.75), (1.10, -.68), (1.14, .20), (1.08, .74), (.1, .78), (-1.10, .72), (-1.15, -.1)]
    v.add(v.plate(P, .055, .02)).cut(v.rody(0, .60, .055, -9, 9), .01)
    return _sign(at(v.mesh(), (0, 0, .55)))


def sign_words():
    def draw(b, m):
        b.words('BONES', (0, .24), .345, 'raised', kind='plain', track=.03), b.words('WHEN?', (0, -.28), .345, 'raised', kind='plain', track=.02)
        m[:] = np.maximum(m, (b.raised * 255).astype(np.uint8))
    return _sign(at(fret(draw, 1.1, .035, y=-.052, tall=.85, edge=.0, vox=.017, dots=120), (0, 0, .46)))


def sign_stick():
    v = Mud((-.2, .2), (-.02, .24), (-1.7, 1.0), .024)
    v.add(v.box((-.11, .11), (.05, .17), (-1.6, .95), .03))
    return _sign(v.mesh())


def sign_string():
    t = [(0, 0, -.45), (.02, .0, -.95), (.05, .0, -1.44)]
    return join([tube(C3(*t), .035, 10), at(ring(.24, .05), (0, 0, -.25)), ball((.05, 0, -1.44), .075, 12)])


SHEET = dict(gaunt_shell=(gaunt_shell, 'gaunt_violet', 0), spike_cuff=(spike_cuff, 'strogg_rust', 0), scale_plate=(scale_plate, 'black_gunmetal', 0), coil_frame=(coil_frame, 'black_gunmetal', 0), eye_shell=(eye_shell, 'core_magenta', 0), nail_crown=(nail_crown, 'black_gunmetal', 0),
             orb_cage=(orb_cage, 'black_gunmetal', 0), spike_mine=(spike_mine, 'strogg_rust', 0), ammo_box=(ammo_box, 'launcher_red', 0), jump_tanks=(jump_tanks, 'shell_orange', 0), ripper_rack=(ripper_rack, 'rune_bronze', 0), horn_claw=(horn_claw, 'tar_horn', 0),
             totem=(totem, 'blade_steel', 0), team_flag=(team_flag, 'flag_cloth', 0), jump_pad=(jump_pad, 'black_gunmetal', 0), frost_bottle=(frost_bottle, 'shaft_blue', 0))
WITH = dict(gaunt_shell=[('gaunt_wheel', gaunt_wheel, 'blade_steel'), ('gaunt_iron', gaunt_iron, 'black_gunmetal')], spike_cuff=[('cuff_band', cuff_band, 'blade_steel')], scale_plate=[('scale_lamps', scale_lamps, 'lamp_amber'), ('scale_blade', scale_blade, 'blade_steel')],
            coil_frame=[('coil_wire', coil_wire, 'coil_copper'), ('coil_spools', coil_spools, 'gun_yellow'), ('coil_tube', coil_tube, 'shaft_blue')], eye_shell=[('eye_iron', eye_iron, 'black_gunmetal'), ('eye_core', eye_core, 'core_green'), ('eye_bars', eye_bars, 'blade_steel')],
            nail_crown=[('nail_shroud', nail_shroud, 'nail_blue'), ('nail_feed', nail_feed, 'rune_bronze')], orb_cage=[('power_orb', power_orb, 'quad_fire')], ammo_box=[('box_iron', box_iron, 'black_gunmetal'), ('box_mark', box_mark, 'gun_yellow')],
            jump_tanks=[('tanks_iron', tanks_iron, 'black_gunmetal'), ('tanks_lamp', tanks_lamp, 'warn_red')], ripper_rack=[('ripper_disc', ripper_disc, 'blade_steel'), ('ripper_iron', ripper_iron, 'black_gunmetal')], horn_claw=[('claw_cells', claw_cells, 'slime_lit'), ('claw_flesh', claw_flesh, 'gaunt_violet')],
            totem=[('totem_spine', totem_spine, 'launcher_red'), ('totem_light', totem_light, 'arc_violet')], team_flag=[('flag_pole', flag_pole, 'black_gunmetal')], jump_pad=[('pad_light', pad_light, 'quad_fire')],
            frost_bottle=[('bottle_iron', bottle_iron, 'black_gunmetal'), ('bottle_band', bottle_band, 'shell_orange')])

# what this mod puts on a gun. fires: its own bolt, for its own bolts, so its set needs the mod under it
ATTACH = dict(
    BlastHorn=dict(tag='Bronze Blast Horn', place='muzzle', size=3, does=dict(hurt=1.25, kick=1.15, long=4.0), parts=[('horn', blast_horn, 'rune_bronze', 0.0), ('iron', blast_iron, 'black_gunmetal', 0.0)]),
    RailRing=dict(tag='Rail Ring', place='top', size=2, does=dict(sight=(0, 0, 1.85)), parts=[('ring', rail_ring, 'rail_green', 0.0), ('foot', rail_foot, 'black_gunmetal', 0.0), ('wires', rail_wires, 'black_gunmetal', 0.0), ('dot', rail_dot, 'warn_red', 0.0)]),
    OrbLamp=dict(tag='Stolen Power Orb', place='side', size=2, does=dict(light=1), parts=[('claw', orb_grip, 'black_gunmetal', 0.0), ('orb', orb_lamp, 'quad_fire', 0.0)]),
    UnderWheel=dict(tag='Gauntlet Wheel', place='under', size=3, does=dict(blade=100), parts=[('shell', under_shell, 'gaunt_violet', 0.0), ('motor', under_motor, 'black_gunmetal', 0.0), ('wheel', under_wheel, 'blade_steel', 0.0)]),
    ThreeBolt=dict(tag='Three-Bolt', place='under', size=3, does=dict(fires='TriboltBolt', ammo='QCBoltAmmo', use=1, wait=24), parts=[('tubes', bolt_tubes, 'black_gunmetal', 0.0), ('shell', bolt_shell, 'bolt_lime', 0.0), ('bolts', bolt_heads, 'warn_red', 0.0)]),
    NailCan=dict(tag='Can of Nails', place='magazine', size=2, does=dict(more=50), parts=[('can', nail_can, 'nail_blue', 0.0), ('iron', can_iron, 'black_gunmetal', 0.0), ('nails', can_nails, 'rune_bronze', 0.0)]),
    BonesSign=dict(tag='Bones When?', place='charm', size=1, does={}, parts=[('board', sign_board, 'paper_card', 0.0), ('words', sign_words, 'flag_cloth', 0.0), ('stick', sign_stick, 'gun_yellow', 0.0), ('string', sign_string, 'black_gunmetal', 0.0)]))
