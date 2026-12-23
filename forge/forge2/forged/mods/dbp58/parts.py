"""DBP 58, Immortal Warfare: its own fittings: what is lying about in a town both sides have won eleven times. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def bag_wall(vox=.036):
    """DBX_0095 (wall_brass)."""
    v = Mud((-1.95, 1.95), (-1.2, 1.2), (-1.7, 1.6), vox)
    rng = np.random.default_rng(5)
    for j in range(5):
        z = -1.28 + .56 * j
        n = 3 if j % 2 == 0 else 2
        for i in range(n):
            x = (-1.16 + 1.16 * i) if n == 3 else (-.60 + 1.20 * i)
            if j == 4 and i == 2:
                continue
            a = rng.uniform(-6, 6)
            c = math.cos(math.radians(a))
            y = rng.uniform(-.10, .10)
            v.add(v.box((x - .60, x + .60), (y - .64, y + .64), (z - .30, z + .30), .27), .015)
            v.cut(v.worm([(x + .42 * c, y - .66, z + .30), (x + .42 * c, y - .68, z - .30)], .03), .03)
            v.add(v.hull([(x + p, y + t, z + u) for p in (.52, .72) for t, u in ((-.30, .10), (.30, .10), (-.30, -.10), (.30, -.10))]), .03)
    return rough(v, 6, .034, (3, 8)).mesh()


def wall_brass():
    rng = np.random.default_rng(3)
    out = []
    for k in range(9):
        l, r = .34, .055
        m = turned([(-l / 2, 0), (-l / 2, r), (-l / 2 + .03, r), (-l / 2 + .035, r * .8), (-l / 2 + .055, r), (l / 2 - .06, r), (l / 2 - .02, r * .7), (l / 2, r * .7), (l / 2, r * .5), (l / 2 - .05, 0)], (0, 0, 0), 'x', 14)
        out.append(at(m, (rng.uniform(-1.6, 1.6), -.85 + rng.uniform(-.2, .1), -1.52), (0, rng.uniform(-10, 10), rng.uniform(0, 360))))
    return join(out)


def next_helmet(vox=.030):
    """CREDIT26: it fits. It always fits (helmet_post, helmet_tags)."""
    v = Mud((-1.4, 1.4), (-1.6, 1.4), (-.3, 1.7), vox)
    v.add(v.egg((0, 0, .35), (1.02, 1.14, 1.05))).add(v.hull([(x, y, z) for x in (-.7, .7) for y, z in ((-1.30, .20), (-1.30, .30), (-.9, .55), (-.9, .22))]), .16).add(v.meet(v.hoop((0, .02, .22), 1.10, .08, 'z', 1.08), v.F * 0 + 9), .05)
    v.F = np.minimum(v.F, v.Z - .14).astype(np.float32)
    v.cut(v.egg((0, .02, .22), (.92, 1.02, .92)), .02)
    return v.mesh()


def helmet_post():
    v = Mud((-1.4, 1.4), (-1.6, 1.4), (-2.4, 1.0), .032)
    v.add(v.box((-.17, .17), (-.15, .15), (-2.0, .95), .03)).add(v.box((-.62, .62), (-.12, .10), (.50, .72), .03), .02)
    v.add(v.egg((0, 0, -2.10), (1.15, 1.05, .30)), .10)
    for k in range(5):
        a = TAU * k / 5
        v.add(v.egg((.8 * math.cos(a), .7 * math.sin(a), -2.0), (.30, .28, .24)), .05)
    return rough(v, 4, .030).mesh()


def helmet_tags():
    out = [tube(np.array([(.20 * math.sin(a), -.20 - .02 * math.cos(a), -.30 + .46 * math.cos(a)) for a in L(0, TAU, 40, endpoint=False)]), .024, 6, close=True)]
    for dx, r in ((-.08, 9), (.10, -13)):
        v = Mud((-.35, .35), (-.08, .08), (-.55, .55), .020)
        v.add(v.hull([(x + .19 * math.cos(a), y, z + .19 * math.sin(a)) for x in (0,) for y in (-.025, .025) for z in (-.20, .20) for a in L(0, TAU, 14)])).cut(v.rody(0, .30, .04, -1, 1))
        out.append(at(v.mesh(), (dx, -.26 - .03 * (dx > 0), -1.05), (0, r, 0)))
    return join(out)


def stopped_clock(vox=.030):
    """DBX_0067 (clock_marks, clock_glass)."""
    v = Mud((-1.8, 1.8), (-.55, .55), (-1.8, 1.8), vox)
    v.add(v.rody(0, 0, 1.62, -.30, .30, .08)).cut(v.rody(0, 0, 1.42, -9, -.10), .03)
    return rough(v, 3, .012).mesh()


def clock_marks():
    def draw(b, m):
        for k in range(60):
            a = TAU * k / 60
            K._line(b, m, [K.pol(1.20 if k % 5 else 1.10, a), K.pol(1.32, a)], .035 if k % 5 else .09)
        for k in range(12):
            b.words(str(k + 1), K.pol(.86, TAU * (3 - (k + 1)) / 12), .26, 'inlay', kind='plain')
        m |= (b.inlay * 255).astype(np.uint8)
        K._dot(b, m, (0, 0), .10)
    return at(fret(draw, 1.36, thick=.05, vox=.022), (0, -.12, 0))


def clock_glass():
    return turned([(-.115, 0), (-.115, 1.40), (-.06, 1.40), (-.06, 0)], (0, 0, 0), 'y', 56)


def last_supper(vox=.028):
    """DBX_0065, DBX_0066 (supper_rail)."""
    v = Mud((-2.0, 2.0), (-.9, .6), (-1.6, .9), vox)
    for x, r, l in ((-1.22, .52, 1.0), (.05, .66, .95)):
        z = .60 - l - r
        v.add(v.rody(x, z, r, -.34, .0, .05)).cut(v.rody(x, z, r * .84, -9, -.08), .03).add(v.hull([(x + q, y, zz) for q in (-.09, .09) for y in (-.16, -.06) for zz in (.62, .62 - l - .04)]), .03).cut(v.rody(x, .52, .05, -9, 9), .01)
    return v.mesh()


def supper_rail():
    v = Mud((-2.1, 2.1), (-.7, .6), (-1.5, 1.1), .028)
    v.add(v.rodx(-.08, .72, .06, -1.9, 1.9, .02))
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.72, s * 1.84)), (-.12, .30), (.62, .82), .03), .02).add(v.box(sorted((s * 1.62, s * 1.94)), (.24, .34), (.48, .96), .04), .02)
    for x in (-1.22, .05, 1.02, 1.48):
        v.add(v.worm(C3((x, -.06, .80), (x, -.17, .76), (x, -.16, .56), (x, -.10, .52), (x, -.05, .56)), .035), .01)
    for x, k in ((1.02, 0), (1.48, 1)):
        v.add(v.hull([(x + q, y, z) for q in (-.045, .045) for y in (-.13, -.08) for z in (.60, -.55)]), .01)
        if k:
            for q in (-.12, 0, .12):
                v.add(v.worm([(x + q * .5, -.10, -.50), (x + q, -.10, -.70), (x + q, -.13, -1.05)], (.05, .04, .025)), .01)
        else:
            v.add(v.egg((x, -.10, -.80), (.24, .13, .30)), .03).cut(v.egg((x, -.24, -.78), (.18, .14, .24)), .01)
    return v.mesh()


def cooler_box(vox=.032):
    """DBX_0028: it turns in the wind. Air comes out that has been somewhere (cooler_fan)."""
    v = Mud((-1.7, 1.7), (-1.0, 1.0), (-1.4, 1.4), vox)
    v.add(v.box((-1.5, 1.5), (-.62, .75), (-1.2, 1.2), .06)).cut(v.rody(-.36, 0, .94, -9, .1), .02).cut(v.box((.76, 1.34), (-9, -.56), (.42, .98), .04), .01)
    for k in range(4):
        r = .94 - .22 * k
        v.add(v.meet(v.hoop((-.36, -.60, 0), r, .055, 'y'), v.F * 0 + 9))
    for k in range(4):
        a = math.pi * k / 4 + .2
        v.add(v.worm([(-.36 - .94 * math.cos(a), -.60, -.94 * math.sin(a)), (-.36 + .94 * math.cos(a), -.60, .94 * math.sin(a))], .052))
    for k in range(6):
        v.cut(v.box((.76, 1.34), (-9, -.56), (-1.0 + .19 * k, -.92 + .19 * k), .02), .01)
    for x, z in ((1.0, .1), (.2, 1.05), (1.38, -.2)):
        v.cut(v.egg((x, -.62, z), (.08, .16, .08)), .02)
    return rough(v, 8, .012).mesh()


def cooler_fan():
    v = Mud((-1.4, .7), (-.5, .1), (-1.0, 1.0), .030)
    v.add(v.rody(-.36, 0, .20, -.46, -.05, .04))
    for k in range(4):
        a = TAU * k / 4 + .4
        c, s = math.cos(a), math.sin(a)
        v.add(v.hull([(-.36 + q * c - w * s, y, q * s + w * c) for q, w, y in ((.1, .06, -.34), (.1, -.06, -.26), (.82, .28, -.42), (.82, -.26, -.18), (.60, .32, -.42), (.60, -.30, -.18), (.1, .06, -.30), (.82, .28, -.38), (.82, -.26, -.14))]), .02)
    return v.mesh()


def shot_tin(vox=.032):
    """DBX_0061: belt, linked, still going in (tin_belt)."""
    v = Mud((-1.7, 1.7), (-1.1, 1.1), (-1.4, 1.5), vox)
    v.add(v.box((-1.4, 1.4), (-.68, .68), (-1.2, .62), .06)).cut(v.box((-1.28, 1.28), (-.56, .56), (-1.0, 9), .03), .01).add(v.box((-1.46, 1.46), (-.74, .74), (.44, .58), .03), .02)
    v.add(v.box((-1.0, 1.0), (-.74, -.6), (-.86, .20), .05), .02).add(v.box((-.16, .16), (-.86, -.66), (.30, .66), .04), .02)
    w = Mud((-1.7, 1.7), (-.3, 1.7), (-.2, 1.9), vox)
    w.add(w.box((-1.46, 1.46), (-.10, .06), (.0, 1.40), .04)).add(w.box((-1.46, 1.46), (-.26, .04), (1.26, 1.40), .04)).add(w.worm(C3((-.7, .06, .70), (-.6, .26, .70), (.6, .26, .70), (.7, .06, .70)), .06), .02)
    return join([rough(v, 9, .010).mesh(), at(w.mesh(), (0, .74, .55), (-28, 0, 0))])


def tin_belt():
    P = np.array([(.0, .20, .10), (-.10, .10, .55), (-.25, -.10, .86), (-.40, -.48, .92), (-.52, -.84, .72), (-.60, -.94, .20), (-.66, -.96, -.35), (-.80, -.96, -.90)])
    Q = np.asarray(C3(*P))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    out = []
    r, l = .085, .92
    rd = turned([(-l * .5, 0), (-l * .5, r), (-l * .5 + .04, r), (-l * .5 + .05, r * .8), (-l * .5 + .08, r), (l * .16, r), (l * .24, r * .52), (l * .34, r * .52), (l * .52, r * .05), (l * .52, 0)], (0, 0, 0), 'x', 16)
    n = int(d[-1] / .20)
    for k in range(n + 1):
        p = np.array([np.interp(k * .20, d, Q[:, q]) for q in range(3)])
        out.append(at(rd, tuple(p + (.42, 0, 0)), (0, 0, 0)))
    for q in (.22, .58):
        out.append(tube(Q + (q, .0, 0), .035, 6))
    return join(out)


def bent_sign(vox=.030):
    """DBX_0094 (sign_face, sign_back)."""
    v = Mud((-1.0, 1.0), (-.4, .5), (-2.4, 1.6), vox)
    v.add(v.worm(C3((0, .18, -2.3), (.04, .16, -1.2), (.02, .12, .2), (-.02, .10, 1.4)), .085)).cut(v.rody(0, .9, .04, -9, 9), .01)
    for z in (.9, .35):
        v.add(v.egg((0, -.10, z), (.075, .06, .075)))
    return v.mesh()


def _sign_plate(b, m):
    K._poly(b, m, [K.pol(1.42, TAU * (k + .5) / 8, (0, .62)) for k in range(8)])
    for p, r in (((.72, 1.22), .11), ((-.82, .10), .09), ((.30, -.42), .10)):
        K._dot(b, m, p, r, 0)


def _bend(m, k=.10):
    v = np.array(m[0], np.float32)
    v[:, 1] += k * v[:, 0] * np.abs(v[:, 0]) + .10 * np.maximum(0, v[:, 2] - 1.3) ** 2
    return (v,) + tuple(m[1:])


def sign_face():
    return _bend(at(fret(_sign_plate, 1.45, thick=.05, tall=2.1, vox=.024), (0, -.02, 0)))


def sign_words():
    def draw(b, m):
        b.words('STOP', (0, .80), .62, 'inlay', kind='plain', track=.02), b.words('OR DO NOT', (0, .16), .24, 'inlay', kind='plain', track=.03)
        m |= (b.inlay * 255).astype(np.uint8)
        q = K._new(b)
        K._poly(b, q, [K.pol(1.34, TAU * (k + .5) / 8, (0, .62)) for k in range(8)]), K._poly(b, q, [K.pol(1.26, TAU * (k + .5) / 8, (0, .62)) for k in range(8)], 0)
        m |= q
        for p, r in (((.72, 1.22), .13), ((-.82, .10), .11), ((.30, -.42), .12)):
            K._dot(b, m, p, r, 0)
    return _bend(at(fret(draw, 1.45, thick=.03, tall=2.1, vox=.020), (0, -.085, 0)))


# ================================================================ on a gun
def bean_brake():
    """Muzzle: three tins and a nail. It is quieter, a bit, and it smells of supper."""
    out = []
    for i, x in enumerate((.35, 1.42, 2.49)):
        P = [(x, .52), (x, .92), (x + .03, .98), (x + .07, .98), (x + .10, .93)]
        for k in range(6):
            q = x + .20 + .11 * k
            P += [(q, .93), (q + .03, .89), (q + .06, .93)]
        P += [(x + .92, .93), (x + .95, .98), (x + .99, .98), (x + 1.02, .92), (x + 1.02, .52)]
        out.append(bush(P, n=56))
    return join(out)


def bean_tape():
    return join([bush([(0, .47), (0, .70), (.34, .70), (.34, .47)], n=48), bush([(.30, .47), (.30, .54), (3.56, .54), (3.56, .47)], n=48)] + [bush([(x - .10, .94), (x - .10, .995), (x + .10, .995), (x + .10, .94)], n=56) for x in (1.395, 2.465)])


def post_sight():
    """Top: a ring and a post, like the first one. Like all the first ones."""
    v = Mud((-.95, .95), (-1.2, 1.2), (-.05, 2.6), .028)
    v.add(v.box((-.85, .85), (-.50, .50), (0, .28), .04)).add(v.box((-.24, .24), (-.44, .44), (.2, .56), .05), .04)
    for x in (-.62, .62):
        v.cut(v.box((x - .04, x + .04), (-9, 9), (.20, 9), .01))
    v.add(v.meet(v.hoop((0, 0, 1.50), .98, .10, 'x'), v.F * 0 + 9), .02).add(v.hull([(x, y, z) for x in (-.09, .09) for y, z in ((-.12, .5), (.12, .5), (-.035, 1.46), (.035, 1.46))]), .02)
    for s in (1, -1):
        v.add(v.worm([(0, s * .97, 1.50), (0, s * .60, 1.50)], (.055, .03)), .01)
    return rough(v, 2, .010).mesh()


def post_dot():
    return ball((0, 0, 1.50), .055, 12)


def tape_torch():
    """Side: tape. It is all tape."""
    v = Mud((-1.7, 1.7), (-.05, 1.3), (-.75, .75), .028)
    v.add(v.box((-.80, .80), (0, .20), (-.30, .30), .04)).add(v.rodx(.66, 0, .32, -1.35, .70, .04)).add(v.rodx(.66, 0, .46, .80, 1.30, .04), .06).add(v.rodx(.66, 0, .36, -1.42, -1.20, .03), .02).cut(v.rodx(.66, 0, .39, 1.16, 9), .01)
    for k in range(12):
        a = TAU * k / 12
        v.cut(v.worm([(.88, .66 + .48 * math.cos(a), .48 * math.sin(a)), (1.12, .66 + .48 * math.cos(a), .48 * math.sin(a))], .035), .01)
    return v.add(v.box((-.1, .16), (.95, 1.06), (-.08, .08), .03), .02).mesh()


def torch_wrap():
    v = Mud((-1.2, .9), (-.15, 1.2), (-.55, .55), .026)
    for x0, x1, t in ((-.82, -.38, .10), (.12, .54, -.10)):
        P = [(y, z) for y, z in [(-.04, -.33), (-.04, .33)] + [(.66 + .36 * math.cos(a), .36 * math.sin(a)) for a in L(math.pi * .60, -math.pi * .60, 16)]]
        v.add(v.hull([(x + t * (z / .36), y, z) for x in (x0, x1) for y, z in P]), .01)
        v.cut(v.hull([(x + t * (z / .36) + q, .66 + (y - .66) * .88 + 0, z * .90) for x, q in ((x0, -.2), (x1, .2)) for y, z in P]))
        v.add(v.hull([(x + t * (z / .36), y, z) for x in (x0 + .05, x1 - .08) for y, z in ((.98, .20), (1.03, .18), (.90, -.34), (.96, -.32))]), .01)
    return v.mesh()


def torch_eye():
    return turned([(1.10, 0), (1.10, .385), (1.18, .385), (1.21, .20), (1.22, 0)], (0, .66, 0), 'x', 36)


def issue_blade(vox=.026):
    """Under: standard issue. The standard is from some time ago."""
    v = Mud((.9, 5.1), (-.25, .25), (-1.3, -.1), vox)
    v.add(v.hull([(x, s * t, z) for s in (1, -1) for x, z, t in ((1.3, -.42, .05), (4.1, -.42, .05), (4.95, -.78, .008), (1.3, -.72, .085), (4.3, -.74, .07), (1.3, -1.02, .012), (4.35, -1.02, .012))]), .01)
    for s in (1, -1):
        v.cut(v.worm([(1.55, s * .13, -.60), (3.9, s * .12, -.60)], .055), .01)
    for k in range(9):
        v.cut(v.hull([(1.55 + .17 * k, y, -.36) for y in (-.2, .2)] + [(1.55 + .17 * k + .13, y, -.36) for y in (-.2, .2)] + [(1.55 + .17 * k + .03, y, -.51) for y in (-.2, .2)]), .004)
    return v.mesh()


def issue_grip():
    v = Mud((-.1, 1.7), (-.6, .6), (-1.5, .1), .030)
    v.add(v.box((0, 1.0), (-.36, .36), (-.32, 0), .05)).add(v.box((.05, 1.15), (-.25, .25), (-1.08, -.2), .10), .03).add(v.box((1.10, 1.32), (-.20, .20), (-1.38, -.12), .05), .02).cut(v.rody(1.21, -1.20, .07, -9, 9), .01)
    for k in range(5):
        v.cut(v.worm(C3((.18 + .18 * k, -.30, -.40), (.18 + .18 * k, -.30, -1.0), (.18 + .18 * k, 0, -1.12), (.18 + .18 * k, .30, -1.0), (.18 + .18 * k, .30, -.40)), .035), .02)
    return v.mesh()


def both_mags(vox=.030):
    """Magazine: two, taped, one up, one down. Both ends feed. We do not know what the other end feeds."""
    v = Mud((-2.0, 1.2), (-.7, .7), (-4.6, .3), vox)
    f = lambda t: .10 * (t / 3.6) ** 2
    for c, sgn, z0 in ((0, 1, 0), (-1.22, -1, -4.05)):
        P = [(z0 - sgn * 3.7 * k / 7) for k in range(8)]
        for k in range(7):
            X = [c + .55 * f(abs(P[q] - z0)) * 3 for q in (k, k + 1)]
            v.add(v.hull([(X[i] + s * .54, t * .40, P[k + i]) for i in (0, 1) for s in (1, -1) for t in (1, -1)]), .0)
        v.add(v.box((c - .35, c + .89), (-.46, .46), sorted((z0 - sgn * 3.62, z0 - sgn * 3.80)), .04), .02)
        for q in (-.24, .24):
            for t in (1, -1):
                v.cut(v.worm([(c + q + .02, t * .42, z0 - sgn * .7), (c + q + .22, t * .42, z0 - sgn * 3.3)], .055), .02)
    return v.mesh()


def mags_tape():
    v = Mud((-2.0, 1.2), (-.8, .8), (-3.4, -.8), .028)
    v.add(v.hull([(x, t * .46, z) for t in (1, -1) for x, z in ((-1.80, -1.45), (.68, -1.30), (.72, -2.55), (-1.80, -2.70))]), .02).add(v.hull([(x, t * .49, z) for t in (1, -1) for x, z in ((-1.82, -1.75), (.70, -1.85), (.70, -2.25), (-1.82, -2.12))]), .02)
    return rough(v, 5, .022, (3, 9)).mesh()


def mags_round():
    r, l = .13, 1.0
    rd = turned([(-l * .5, 0), (-l * .5, r), (l * .16, r), (l * .24, r * .55), (l * .32, r * .55), (l * .5, r * .05), (l * .5, 0)], (0, 0, 0), 'x', 18)
    return join([at(rd, (.02, y, z), (0, 0, 0), scale=.96) for y, z in ((-.12, .08),)] + [at(rd, (-1.20, y, z), (0, 180, 0), scale=.96) for y, z in ((.12, -4.13),)])


def own_tags():
    """Yours. Already."""
    out = []
    for dx, r, y in ((-.16, 8, .05), (.20, -12, -.05)):
        v = Mud((-.62, .62), (-.12, .12), (-1.15, 1.15), .022)
        v.add(v.hull([(.50 * math.cos(a), t, q + .50 * math.sin(a)) for t in (-.045, .045) for q in (-.50, .50) for a in L(0, TAU, 24)]))
        for s in (1, -1):
            v.cut(v.hull([(.40 * math.cos(a), t, q + .40 * math.sin(a)) for t in (s * .022, s * .2) for q in (-.50, .50) for a in L(0, TAU, 24)]), .01)
            for k, w in enumerate((.32, .22, .34, .12)):
                x0 = -.30
                while x0 < w - .05:
                    v.add(v.box((x0, x0 + .075), sorted((s * .01, s * .046)), (.22 - .24 * k - .05, .22 - .24 * k + .05), .005))
                    x0 += .12
        v.cut(v.rody(0, .82, .075, -9, 9), .01)
        out.append(at(v.mesh(), (dx, y, -2.45), (0, r, 0)))
    return join(out)


def tag_chain():
    P = C3((0, 0, -.45), (-.26, 0, -.9), (-.16, 0, -1.45), (.02, 0, -1.62), (.22, 0, -1.45), (.28, 0, -.9), (0, 0, -.45))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = int(d[-1] / .085)
    return join([at(ring(.24, .05), (0, 0, -.25))] + [ball(tuple(np.interp(k * .085, d, P[:, q]) for q in range(3)), .036, 8) for k in range(n)])


SHEET = dict(bag_wall=(bag_wall, 'bag_cloth', 0), next_helmet=(next_helmet, 'helmet_net', 0), stopped_clock=(stopped_clock, 'war_olive', 0), last_supper=(last_supper, 'pan_iron', 0), cooler_box=(cooler_box, 'war_sand', 0), shot_tin=(shot_tin, 'war_olive', 0), bent_sign=(bent_sign, 'jet_grey', 0))
WITH = dict(bag_wall=[('wall_brass', wall_brass, 'spent_brass')], next_helmet=[('helmet_post', helmet_post, 'town_dust'), ('helmet_tags', helmet_tags, 'tag_steel')], stopped_clock=[('clock_glass', clock_glass, 'kitchen_white'), ('clock_marks', clock_marks, 'pan_iron')], last_supper=[('supper_rail', supper_rail, 'tag_steel')], cooler_box=[('cooler_fan', cooler_fan, 'pan_iron')], shot_tin=[('tin_belt', tin_belt, 'spent_brass')],
            bent_sign=[('sign_face', sign_face, 'sign_paint'), ('sign_words', sign_words, 'kitchen_white')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    BeanBrake=dict(tag='Smells of Supper', place='muzzle', size=2, does=dict(quiet=.8, long=3.5), parts=[('tins', bean_brake, 'tag_steel', 0.0), ('tape', bean_tape, 'duct_wrap', 0.0)]),
    PostSight=dict(tag='Like the First One', place='top', size=2, does=dict(sight=(0, 0, 1.50)), parts=[('ring', post_sight, 'war_olive', 0.0), ('dot', post_dot, 'radio_green', 0.0)]),
    TapeTorch=dict(tag='All Tape', place='side', size=2, does=dict(light=1), parts=[('torch', tape_torch, 'war_olive', 0.0), ('tape', torch_wrap, 'duct_wrap', 0.0), ('eye', torch_eye, 'tube_white', 0.0)]),
    IssueBlade=dict(tag='Standard Issue', place='under', size=3, does=dict(blade=95), parts=[('blade', issue_blade, 'tag_steel', 0.0), ('grip', issue_grip, 'war_rubber', 0.0)]),
    BothMags=dict(tag='Both Ends', place='magazine', size=2, does=dict(more=60), parts=[('mags', both_mags, 'war_sand', 0.0), ('tape', mags_tape, 'duct_wrap', 0.0), ('rounds', mags_round, 'spent_brass', 0.0)]),
    OwnTags=dict(tag='Yours. Already', place='charm', size=1, does={}, parts=[('tags', own_tags, 'tag_steel', 0.0), ('chain', tag_chain, 'tag_steel', 0.0)]))
