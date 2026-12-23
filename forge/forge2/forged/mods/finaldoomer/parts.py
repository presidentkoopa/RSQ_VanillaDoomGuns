"""Final Doomer's fittings, sculpted, by set: Plutonia, Ancient Aliens, the Japanese project, Alien Vendetta, Whitemare, and one or two for each of the other four.
A fitting goes on guns of its own set only. In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.finaldoomer import parts as P
    P.horns()  P.basket()  ...              each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)

ATTACH is what each set would hang on a gun: x ahead, y left, z up, standing on (0, 0, 0) as forge2/mounts.py says."""
import math

import numpy as np

from ...kit.bin import at, tube
from ...kit.solids import join, spline
from ..mud import TAU, Mud, ball

C3 = lambda *P: spline(np.asarray(P, float), 7)
ring = lambda n, r, turn=0.0: [(r * math.sin(TAU * k / n + turn), r * math.cos(TAU * k / n + turn)) for k in range(n)]


# ================================================================ PLUTONIA
def _leaf3(v, o, d, up, L, w):
    """A leaf: a blade folded along its vein, bent back at the tip."""
    o, d, up = (np.asarray(q, float) for q in (o, d, up))
    d /= np.linalg.norm(d)
    s = np.cross(d, up)
    s /= np.linalg.norm(s)
    n = np.cross(s, d)
    for q in (1, -1):
        P = [o, o + d * L * .30 + s * q * w + n * w * .28, o + d * L * .68 + s * q * w * .74 + n * w * .12, o + d * L - n * L * .16, o + d * L * .5 - n * .015]
        P += [p - n * .045 for p in P]
        v.add(v.hull(P), .006)
    v.add(v.worm([o - d * L * .12, o + d * L * .5 + n * .012, o + d * L * .96 - n * L * .14], [.035, .026, .010]), .01)


def vines(vox=.030):
    """A gun's barrel, sleeved and pierced, as it was found (vines_green: what found it first)."""
    v = Mud((-1.05, 1.05), (-2.5, 2.5), (-1.05, 1.05), vox)
    v.add(v.lathe([(-2.4, .60), (-2.36, .66), (-2.0, .66), (-1.95, .78), (-1.75, .78), (-1.70, .70), (.9, .70), (.95, .82), (1.3, .82), (1.35, .92), (2.35, .92)], axis='y'))
    for k in range(6):
        a = TAU * k / 6
        for y in (-1.25, -.45, .35):
            v.cut(v.capsule((.7 * math.sin(a), y - .15, .7 * math.cos(a)), (.7 * math.sin(a), y + .15, .7 * math.cos(a)), .13), .02)
    v.cut(v.rody(0, 0, .40, -9, 9), .04)
    return v.mesh()


def vines_green(vox=.028):
    rng = np.random.default_rng(6)
    v = Mud((-1.9, 1.9), (-2.7, 2.7), (-1.9, 1.9), vox)
    for q, turns, R0 in ((0.0, 2.1, .86), (2.3, -1.7, .90)):
        t = np.linspace(0, 1, 90)
        a = q + TAU * turns * t
        y = 2.4 - 4.7 * t
        R = R0 + .16 * (y > 1.0) + .05 * np.sin(t * 40 + q)
        P = np.c_[R * np.sin(a), y, R * np.cos(a)]
        v.add(v.worm(P, .125 - .055 * t + .015 * np.sin(t * 50)), .03)
        for j in range(5, 88, 7):
            n = P[j] * (1, 0, 1)
            n /= np.linalg.norm(n)
            d = (P[j + 1] - P[j - 1]) * (1 if j % 2 else -1) * .5 / np.linalg.norm(P[j + 1] - P[j - 1]) + n * .24 + rng.normal(0, .20, 3)
            _leaf3(v, P[j] + n * .10, d, n, rng.uniform(.66, .96), rng.uniform(.25, .33))
    return v.mesh()


def round_saw(vox=.026):
    """The wheel of its power saw, on the arm (round_saw_arm)."""
    v = Mud((-2.05, 2.05), (-.35, .25), (-2.05, 2.05), vox)
    n = 22
    P = []
    for k in range(n):
        a = TAU * k / n
        for t, r in ((0, 1.62), (.55, 1.90), (.68, 1.94), (.74, 1.60)):
            P.append((r * math.sin(a + t * TAU / n), r * math.cos(a + t * TAU / n)))
    d = v.side(P)
    v.add(v.meet(np.broadcast_to(np.minimum(.060, .012 + np.maximum(d, -.1) * .30)[:, None, :] - np.abs(v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .01))
    for x, z in ring(5, 1.02, .3):
        v.cut(v.rody(x, z, .24, -9, 9), .02)
    for k in range(5):                                                                                # slots that let it swell with heat
        a = TAU * (k + .5) / 5 + .3
        v.cut(v.worm(C3((1.25 * math.sin(a), 0, 1.25 * math.cos(a)), (1.48 * math.sin(a + .05), 0, 1.48 * math.cos(a + .05)), (1.72 * math.sin(a + .02), 0, 1.72 * math.cos(a + .02))), .035), .01)
    v.cut(v.rody(0, 0, .16, -9, 9), .01)
    return v.mesh()


def round_saw_arm(vox=.028):
    v = Mud((-.75, .75), (-.85, .75), (-2.6, .75), vox)
    v.add(v.rody(0, 0, .50, -.38, -.06, .05)), v.add(v.rody(0, 0, .50, .06, .34, .05))
    v.add(v.hull([(.36 * math.sin(a), y, .36 * math.cos(a)) for a in np.linspace(0, TAU, 6, endpoint=False) for y in (-.62, -.3)]), .02)
    v.cut(v.rody(0, 0, .14, -9, -.50), .02)
    for s in (-1, 1):
        y = .24 if s > 0 else -.24
        v.add(v.hull([(-.30, y - .07, 0), (.30, y - .07, 0), (-.30, y + .07, 0), (.30, y + .07, 0), (-.42, y - .07, -2.2), (.42, y - .07, -2.2), (-.42, y + .07, -2.2), (.42, y + .07, -2.2)]), .04)
        v.cut(v.plate([(-.16, -.75), (.16, -.75), (.20, -1.65), (-.20, -1.65)], .12, .04, y=y), .02)
    v.add(v.box((-.52, .52), (-.50, .50), (-2.55, -2.05), .08), .04)
    for x in (-.34, .34):
        v.add(v.egg((x, -.50, -2.3), (.09, .07, .09)), .01)
    return v.mesh()


# ================================================================ ANCIENT ALIENS
def _curl(v, f, w):
    """A square curl cut in; f puts a cell 0..1 on the thing."""
    P = [(.0, .0), (1, 0), (1, 1), (.24, 1), (.24, .36), (.66, .36), (.66, .66)]
    for a, e in zip(P, P[1:]):
        v.cut(v.worm([f(*a), f(*e)], w), .012)


def horns(vox=.030):
    """The staff's head: two horns that nearly meet, cut all along with curls (horns_eye: what looks out between them)."""
    v = Mud((-2.35, 2.35), (-.75, .75), (-2.35, 2.3), vox)
    v.add(v.lathe([(-2.25, .52), (-2.12, .60), (-1.95, .60), (-1.88, .42), (-.95, .46), (-.60, .66)]), .05)
    for x, y in ring(8, .50):
        v.cut(v.capsule((x, y, -1.75), (x, y, -1.05), .075), .02)
    for s in (1, -1):
        P = C3((s * .15, 0, -.62), (s * .85, 0, -.42), (s * 1.55, 0, .10), (s * 1.92, 0, .85), (s * 1.80, 0, 1.55), (s * 1.42, 0, 2.05))
        R = np.linspace(1, 0, len(P)) ** .8
        d = None
        for a, e, p, q in zip(P, P[1:], R, R[1:]):                                                    # square in section, tapering
            u = (e - a) / np.linalg.norm(e - a)
            n = np.array([-u[2], 0, u[0]])
            w0, w1, h0, h1 = .10 + .42 * p, .10 + .42 * q, .12 + .34 * p, .12 + .34 * q
            v.add(v.hull([a - u * .03 + n * i * w0 + np.array([0, j * h0, 0]) for i in (1, -1) for j in (1, -1)] + [e + u * .03 + n * i * w1 + np.array([0, j * h1, 0]) for i in (1, -1) for j in (1, -1)]))
        for k in (6, 13, 19, 25):
            a, u = P[k], (P[k + 1] - P[k - 1]) / np.linalg.norm(P[k + 1] - P[k - 1])
            n = np.array([-u[2], 0, u[0]])
            p = R[k]
            w0, h0 = (.10 + .42 * p) * .62, .12 + .34 * p
            for j in (1, -1):
                _curl(v, lambda x, y: a + u * (x - .5) * 1.9 * w0 + n * (y - .5) * 1.9 * w0 + np.array([0, j * h0, 0]), .034 + .012 * p)
    v.add(v.lathe([(-.62, .62), (-.30, .98), (.02, 1.02), (.12, .92)]), .05)
    v.cut(v.egg((0, 0, .32), (.74, .74, .52)), .05)
    return v.mesh()


def horns_eye(vox=.030):
    v = Mud((-.85, .85), (-.85, .85), (-.35, .62), vox)
    v.add(v.egg((0, 0, .10), (.70, .70, .40)))
    return v.mesh()


def trooper(vox=.030):
    """A cloaked one's mask, after it has stopped being cloaked (trooper_lights)."""
    v = Mud((-2.35, 2.35), (-1.35, .95), (-1.75, 1.85), vox)
    H = v.hulls
    v.add(v.egg((0, .10, .42), (.92, .80, .98)))
    v.add(H([(0, -.95, .55), (.55, -.68, .62), (.80, -.10, .40), (.62, -.40, -.35), (.30, -.72, -1.15), (0, -.90, -1.25), (0, .3, .5), (.7, .4, .3), (.45, .3, -.9), (0, .3, -1.1)]), .06)      # a face like a plough
    v.add(H([(0, -1.12, -.30), (.20, -.88, -.30), (.26, -.74, -1.22), (0, -1.02, -1.45), (0, -.5, -.2), (.2, -.4, -1.2)]), .03)
    v.cut(H([(.12, -1.4, .20), (.70, -1.2, .52), (.74, -1.1, .22), (.22, -1.3, .02), (.18, -.55, .16), (.66, -.34, .42), (.66, -.34, .22), (.24, -.55, .06)]), .03)
    for k in range(4):
        v.cut(v.worms([(.05, -1.10 + .02 * k, -.52 - .20 * k), (.24, -.86 + .02 * k, -.56 - .20 * k)], .028), .012)
    for s in (1, -1):
        v.add(v.worm(C3((s * .72, .10, .62), (s * 1.25, .06, .72), (s * 1.80, -.05, .52), (s * 2.25, -.18, .80)), np.linspace(.27, .03, 22)), .08)      # the long horns
        v.add(v.worm(C3((s * .35, .10, 1.20), (s * .62, .05, 1.52), (s * .50, .0, 1.78), (s * .18, -.04, 1.80)), np.linspace(.19, .03, 22)), .05)      # and the short, that nearly close
        for k in range(3):
            q = C3((s * .72, .10, .62), (s * 1.25, .06, .72), (s * 1.80, -.05, .52), (s * 2.25, -.18, .80))[4 + 3 * k]
            v.add(v.hoop(q, .25 - .03 * k, .035, 'x'), .02)
        v.cut(v.worm(C3((s * .22, -.84, .82), (s * .55, -.60, 1.05), (s * .72, -.10, 1.22)), .032), .015)
    v.cut(v.worm(C3((0, -.95, .62), (0, -.66, 1.10), (0, -.05, 1.42)), .032), .015)
    v.cut(v.box((-9, 9), (.70, 9), (-9, 9)), .05)
    return v.mesh()


def trooper_lights(vox=.028):
    v = Mud((-.85, .85), (-1.0, -.2), (-.05, .60), vox)
    v.add(v.hulls([(.24, -.72, .19), (.64, -.52, .42), (.64, -.52, .24), (.28, -.72, .10), (.20, -.45, .14), (.68, -.25, .46), (.68, -.25, .18), (.24, -.45, .04)]))
    return v.mesh()


def pylon(vox=.030):
    """Stepped, like everything they left, and humming (pylon_cap)."""
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-1.6, 1.25), vox)
    n = 5
    for k in range(n):
        r, z0, z1 = 1.62 - .29 * k, -1.5 + .46 * k, -1.5 + .46 * (k + 1)
        v.add(v.box((-r, r), (-r, r), (z0, z1 + .02), .03))
        v.cut(v.box((-r + .09, r - .09), (-9, -r + .055), (z0 + .10, z1 - .09)), .015), v.cut(v.box((-r + .09, r - .09), (r - .055, 9), (z0 + .10, z1 - .09)), .015)
        v.cut(v.box((-9, -r + .055), (-r + .09, r - .09), (z0 + .10, z1 - .09)), .015), v.cut(v.box((r - .055, 9), (-r + .09, r - .09), (z0 + .10, z1 - .09)), .015)
        m = max(1, int(r * 2 / .42))
        for j in range(m):
            x = -r + .12 + (2 * r - .24) * (j + .5) / m
            for y, s in ((-r + .05, 0), (r - .05, 0)):
                v.add(v.box((x - .09, x + .09), (y - .05, y + .05), (z0 + .12, z1 - .16)), .01), v.add(v.box((y - .05, y + .05), (x - .09, x + .09), (z0 + .12, z1 - .16)), .01)
    v.add(v.hull([(-.42, -1.75, -1.5), (.42, -1.75, -1.5), (-.42, -.28, .78), (.42, -.28, .78), (-.42, 0, -1.5), (.42, 0, -1.5), (-.42, 0, .78), (.42, 0, .78)]))      # the stair
    for k in range(16):
        t = k / 16
        v.cut(v.worm([(-.30, -1.74 + 1.47 * t, -1.40 + 2.28 * t), (.30, -1.74 + 1.47 * t, -1.40 + 2.28 * t)], .036), .008)
    v.cut(v.box((-.24, .24), (-.24, .24), (.4, 9)), .02)
    return v.mesh()


def pylon_cap():
    v = Mud((-.35, .35), (-.35, .35), (.35, 1.75), .022)
    v.add(v.hull([(x, y, .42) for x in (-.21, .21) for y in (-.21, .21)] + [(x, y, .95) for x in (-.21, .21) for y in (-.21, .21)] + [(0, 0, 1.62)]))
    return v.mesh()


# ================================================================ JAPANESE COMMUNITY PROJECT
def torii(vox=.030):
    """The gate (torii_rope: straw across it, and paper)."""
    v = Mud((-2.35, 2.35), (-.55, .55), (-2.1, 1.75), vox)
    x = np.linspace(-2.15, 2.15, 31)
    up = .20 * (np.abs(x) / 2.15) ** 2.6
    for k in range(30):                                                                               # two beams on top that lift at their ends
        a, e, p, q = x[k], x[k + 1], up[k], up[k + 1]
        v.add(v.hull([(a, y, 1.28 + p + z) for y in (-.27, .27) for z in (0, .20)] + [(e, y, 1.28 + q + z) for y in (-.27, .27) for z in (0, .20)] + [((a + e) / 2, 0, 1.52 + (p + q) / 2)]))
        if 1 <= k < 29:
            v.add(v.hull([(a, y, 1.06 + p + z) for y in (-.19, .19) for z in (0, .23)] + [(e, y, 1.06 + q + z) for y in (-.19, .19) for z in (0, .23)]))
    v.add(v.box((-1.85, 1.85), (-.13, .13), (.34, .62), .03))
    v.add(v.box((-.20, .20), (-.16, .16), (.60, 1.10), .03))
    for s in (1, -1):
        v.add(v.worm([(s * 1.34, 0, -1.95), (s * 1.20, 0, 1.12)], [.215, .18]))
        v.add(v.lathe([(-2.05, .34), (-1.82, .34), (-1.76, .27), (-1.56, .27)], (s * 1.335, 0)), .02)
        for q in (1, -1):
            v.add(v.box(sorted((s * (1.24 + q * .27), s * (1.24 + q * .19))), (-.09, .09), (.40, .56), .02), .01)
    return v.mesh()


def torii_rope():
    out = []
    t = np.linspace(-1, 1, 70)
    P = np.c_[1.24 * t, -.20 + 0 * t, .20 - .30 * (1 - t ** 2)]
    r = .13 * (1 - .45 * np.abs(t) ** 2)
    for k in range(3):
        a = t * 13 + TAU * k / 3
        out.append(tube(P + np.c_[0 * t, np.cos(a) * r * .55, np.sin(a) * r * .55], r * .62, 9))
    for x in (-.62, 0, .62):                                                                          # tassels
        z = .20 - .30 * (1 - (x / 1.24) ** 2) - .08
        for j in range(7):
            q = (j - 3) * .025
            out.append(tube(C3((x, -.20, z), (x + q, -.21 - .01 * (j % 2), z - .20), (x + q * 2.4, -.20, z - .42)), .022, 6))
    return join(out)


def _streamer(o, w=.20, drop=.17, n=4, d=1):
    """Folded paper that hangs in steps from a rope: (v, f, b)"""
    v = Mud((o[0] - w * 2.8, o[0] + w * 2.8), (o[1] - .14, o[1] + .14), (o[2] - drop * (n + 1.4), o[2] + .1), .020)
    x = o[0]
    for k in range(n):
        z = o[2] - k * drop
        v.add(v.hull([(x + d * s * w * .5 + (0 if q else d * w * .45), o[1] + y + .035 * (-1) ** k, z - q * drop * 1.05) for s in (-1, 1) for y in (-.012, .012) for q in (0, 1)]))
        x += d * w * (.45 if k % 2 == 0 else -.75)
    return v.mesh()


def torii_paper():
    return join([_streamer((x, -.24, -.02 - .16 * (1 - (x / 1.24) ** 2)), d=d) for x, d in ((-.92, 1), (-.32, -1), (.32, 1), (.92, -1))])


def tsuba(vox=.024):
    """The sword's guard: black, four lobes, diamonds let through it (tsuba_collar)."""
    v = Mud((-1.75, 1.75), (-.35, .35), (-1.75, 1.75), vox)
    a = np.linspace(0, TAU, 160, endpoint=False)
    r = 1.52 + .10 * np.cos(4 * a)
    d = v.side(np.c_[r * np.sin(a), r * np.cos(a)])
    v.add(v.meet(np.broadcast_to((.10 + .07 * np.clip(1 - np.abs(d - .10) / .10, 0, 1) ** .5)[:, None, :] - np.abs(v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .04))
    for k in range(4):
        q = TAU * k / 4
        c, s = math.sin(q), math.cos(q)
        for r0, k_ in ((.98, 1.0),):
            u, n = np.array([c, s]), np.array([s, -c])
            P = [u * (r0 + .30), u * r0 + n * .19, u * (r0 - .30), u * r0 - n * .19]
            v.cut(v.plate([tuple(p) for p in P], 9, 0), .02)
        q += TAU / 8
        for w in (.16, -.16):
            x, z = 1.0 * math.sin(q + w), 1.0 * math.cos(q + w)
            v.cut(v.rody(x, z, .085, -9, -.055), .015), v.cut(v.rody(x, z, .085, .055, 9), .015)
    v.cut(v.plate([(.0, .62), (.17, .46), (.17, -.46), (0, -.56), (-.17, -.46), (-.17, .46)], 9, 0), .015)
    for s in (1, -1):
        v.cut(v.plate([(s * .34, .26), (s * .50, .15), (s * .50, -.15), (s * .34, -.26)], 9, 0), .015)
    return v.mesh()


def tsuba_collar(vox=.024):
    v = Mud((-.45, .45), (-.95, .5), (-.85, .85), vox)
    P = [(.0, .74), (.24, .54), (.24, -.54), (0, -.68), (-.24, -.54), (-.24, .54)]
    v.add(v.plate(P, .60, .03, y=-.25)), v.cut(v.plate([(x * .62, z * .84) for x, z in P], 9, 0), .015)
    for k in range(9):
        v.cut(v.worm([(-.3, -.85, -.56 + .14 * k), (.3, -.85, -.42 + .14 * k)], .018), .008)
    return v.mesh()


def _halves(v, r, keep):
    """One half of the two powers, on a ball of r: keep 1 light, -1 dark."""
    X, Z = v.X, v.Z
    q = np.where(X > 0, 1.0, -1.0) * np.ones_like(v.Z)
    top = np.hypot(X, Z - r / 2)
    low = np.hypot(X, Z + r / 2)
    q = np.where(top < r / 2, -1.0, q)
    q = np.where(low < r / 2, 1.0, q)
    q = np.where(top < r * .14, 1.0, q)
    q = np.where(low < r * .14, -1.0, q)
    from scipy import ndimage as nd
    m = np.broadcast_to(q, v.F.shape)[:, 0, :] * keep > 0
    d = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) * v.vox
    return np.broadcast_to(d[:, None, :].astype(np.float32), v.F.shape)


def orb(keep=1, vox=.028):
    """The shrine's ball: the light half (orb_dark; orb_cage: what holds it off the ground)."""
    v = Mud((-1.5, 1.5), (-1.5, 1.5), (-1.5, 1.5), vox)
    v.add(v.meet(v.egg((0, 0, 0), (1.40, 1.40, 1.40)), _halves(v, 1.40, keep) - .012, .025))
    return v.mesh()


def orb_dark():
    return orb(-1)


def orb_cage(vox=.030):
    v = Mud((-1.95, 1.95), (-1.95, 1.95), (-2.25, .75), vox)
    v.add(v.meet(v.lathe([(-.16, 1.72), (.16, 1.72)]), -v.lathe([(-1, 1.46), (1, 1.46)]), .04))
    for x, y in ring(6, 1.60, TAU / 12):
        v.add(v.worm(C3((x, y, 0), (x * 1.06, y * 1.06, -.70), (x * .72, y * .72, -1.50), (x * .86, y * .86, -2.0)), np.linspace(.13, .10, 22)), .05), v.add(v.egg((x * .88, y * .88, -2.05), (.17, .17, .11)), .02)
        v.add(v.worm(C3((x * .98, y * .98, .10), (x * 1.08, y * 1.08, .42), (x * .92, y * .92, .62)), np.linspace(.10, .03, 15)), .03)
    v.add(v.lathe([(-1.62, .98), (-1.38, .98)]), .05)
    return v.mesh()


def bound(vox=.030):
    """Something shut in a post: paper round it, a rope round that (bound_rope; bound_post)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-1.9, 1.9), vox)
    rng = np.random.default_rng(5)
    for k, (a0, z, t) in enumerate(((0.0, .35, .06), (1.5, -.05, -.10), (3.1, .25, .08), (4.6, .0, -.05), (.75, -.55, -.12), (5.5, -.45, .12))):
        a = np.arctan2(v.X, -v.Y)
        q = (a - a0 + math.pi) % TAU - math.pi
        r = np.hypot(v.X, v.Y)
        w = .36 - np.abs(q * .92 + (v.Z - z) * t)
        h = .98 - np.abs(v.Z - z)
        lift = .930 + .012 * k + .10 * np.clip((np.abs(v.Z - z) - .60) / .38, 0, 1) ** 2 * (1 if k % 2 else .5)
        v.add(np.broadcast_to(np.minimum(np.minimum(w, h), .022 - np.abs(r - lift)), v.F.shape).astype(np.float32))
    return v.mesh()


def bound_post(vox=.030):
    v = Mud((-1.05, 1.05), (-1.05, 1.05), (-2.1, 2.1), vox)
    v.add(v.lathe([(-2.0, .90), (2.0, .90)]))
    for z in (-1.72, 1.72):
        v.add(v.hoop((0, 0, z), .90, .07, 'z'), .03)
    return v.mesh()


def bound_rope():
    out = []
    t = np.linspace(0, TAU, 160, endpoint=False)
    for z in (.62, .86):
        for k in range(3):
            a = t * 9 + TAU * k / 3
            R = 1.06 + .068 * np.cos(a)
            out.append(tube(np.c_[R * np.sin(t), R * np.cos(t), z + .068 * np.sin(a)], .078, 8, close=True))
    for s in (1, -1):
        for j in range(8):
            q = (j - 3.5) * .022
            out.append(tube(C3((s * .10, -1.16, .74), (s * .22 + q, -1.24, .40), (s * .30 + q * 2.2, -1.18, -.02)), np.linspace(.040, .020, 15), 6))
    out.append(ball((0, -1.17, .76), .17, 14))
    return join(out)


def bound_paper():
    return join([_streamer((x, -1.24, .55), d=d) for x, d in ((-.55, -1), (.55, 1))])


# ================================================================ ALIEN VENDETTA
def grav_head(vox=.028):
    """The end of the staff that makes things heavier (grav_yellow; grav_core)."""
    v = Mud((-1.25, 1.25), (-1.25, 1.25), (-2.45, 2.0), vox)
    v.add(v.lathe([(-2.35, .52), (-.95, .52), (-.88, .66), (-.62, .66), (-.55, .56), (-.30, .60), (.05, .98), (.32, 1.02), (.36, .96)]), .02)
    for x, y in ring(6, 1.0):                                                                          # six claws that hold what is in it
        u, n = np.array([x, y, 0]), np.array([y, -x, 0])
        v.add(v.hull([u * .72 + n * .16 + (0, 0, .2), u * .72 - n * .16 + (0, 0, .2), u * 1.02 + n * .16 + (0, 0, .2), u * 1.02 - n * .16 + (0, 0, .2), u * 1.10 + n * .11 + (0, 0, 1.05), u * 1.10 - n * .11 + (0, 0, 1.05), u * .84 + n * .11 + (0, 0, 1.05), u * .84 - n * .11 + (0, 0, 1.05)]), .02)
        v.add(v.hull([u * 1.10 + n * .11 + (0, 0, .95), u * 1.10 - n * .11 + (0, 0, .95), u * .84 + n * .11 + (0, 0, .95), u * .84 - n * .11 + (0, 0, .95), u * .56 + (0, 0, 1.88), u * .70 + (0, 0, 1.80)]), .02)
    v.cut(v.egg((0, 0, .72), (.72, .72, .66)), .03)
    for z in (-2.1, -1.9, -1.7):
        v.cut(v.hoop((0, 0, z), .53, .045, 'z'), .02)
    for x, y in ring(10, .60):
        v.cut(v.capsule((x * 1.06, y * 1.06, -.45), (x * 1.25, y * 1.25, -.12), .06), .015)
    return v.mesh()


def grav_yellow(vox=.026):
    v = Mud((-.85, .85), (-.85, .85), (-1.55, -.55), vox)
    v.add(v.meet(v.lathe([(-1.50, .59), (-1.46, .62), (-1.06, .62), (-1.02, .59)]), -v.lathe([(-2, .50), (0, .50)]), .01))
    v.add(v.meet(v.lathe([(-.82, .72), (-.68, .72)]), -v.lathe([(-2, .62), (0, .62)]), .02))
    for x, y in ring(6, .72):
        v.add(v.hull([(x * 1.0 + y * q, y * 1.0 - x * q, z) for q, z in ((-.16, -.70), (.16, -.70), (0, -.98))] + [(x * .80 + y * q, y * .80 - x * q, z) for q, z in ((-.16, -.70), (.16, -.70), (0, -.98))]))
    return v.mesh()


def grav_core():
    return ball((0, 0, .72), .52, 26)


def basket(vox=.030):
    """The wire cage its bullet hose spins in, three barrels in it (basket_yellow). Along y; the bores are cut right through."""
    v = Mud((-1.75, 1.75), (-1.75, 1.45), (-1.75, 1.75), vox)
    for x, z in ring(3, .58):
        v.add(v.rody(x, z, .40, -1.35, 1.3, .04)), v.add(v.rody(x, z, .47, -1.35, -1.05, .04), .01), v.cut(v.rody(x, z, .25, -9, 9), .03)
    v.add(v.rody(0, 0, .30, -.6, 1.3, .03))
    for y, r in ((-1.10, 1.28), (.75, 1.52)):
        v.add(v.hoop((0, y, 0), r, .062), .02)
    for x, z in ring(14, 1.0):
        v.add(v.worm(C3((x * 1.10, -1.55, z * 1.10), (x * 1.28, -1.10, z * 1.28), (x * 1.52, -.2, z * 1.52), (x * 1.54, .75, z * 1.54), (x * 1.38, 1.15, z * 1.38)), .046), .02)
    v.add(v.hoop((0, -1.55, 0), 1.10, .062), .02)
    v.add(v.rody(0, 0, 1.44, 1.08, 1.38, .05), .02)
    for x, z in ring(3, .58):
        v.cut(v.rody(x, z, .25, -9, 9), .0)
    return v.mesh()


def basket_yellow(vox=.030):
    v = Mud((-1.75, 1.75), (-.25, 1.2), (-1.75, 1.75), vox)
    v.add(v.meet(v.rody(0, 0, 1.68, .10, .62, .05), -v.rody(0, 0, 1.43, -9, 9), .03))
    for x, z in ring(12, 1.70, TAU / 24):
        v.add(v.egg((x, .36, z), (.075, .10, .075)), .01)
    return v.mesh()


# ================================================================ WHITEMARE
def gauges(vox=.026):
    """Two dials on a steam elbow: how much is left, how long you have (gauges_face; gauges_red)."""
    v = Mud((-2.05, 1.55), (-.95, 1.25), (-1.95, 1.75), vox)
    for (x, z), r in (((-.45, -.30), 1.05), ((-1.15, 1.02), .62)):
        v.add(v.rody(x, z, r, -.45, .35, .06)), v.add(v.rody(x, z, r * 1.07, -.62, -.34, .05), .01), v.cut(v.rody(x, z, r * .84, -9, -.42), .03)
        for a, b in ring(8, r * .955):
            v.add(v.egg((x + a, -.62, z + b), (.05, .045, .05)), .01)
        v.add(v.rody(x, z, r * .42, .3, .62, .05), .04)
    v.add(v.worm(C3((-1.15, .55, 1.02), (-1.0, .92, .55), (-.55, .92, .05), (-.45, .60, -.30)), .15), .05), v.add(v.worm(C3((-.45, .60, -.30), (.25, .85, -.40), (.95, .70, -.75), (1.10, .30, -1.45)), .19), .05)
    v.add(v.lathe([(-1.85, .30), (-1.68, .34), (-1.42, .34), (-1.36, .24)], (1.12, .28)), .04), v.cut(v.lathe([(-9, .13), (-1.5, .13)], (1.12, .28)), .02)
    return v.mesh()


def _hand3(v, c, y, a, r):
    u = np.array([math.sin(a), 0, math.cos(a)])
    p = np.array([c[0], y, c[1]])
    v.add(v.worm([p - u * r * .22, p, p + u * r * .74], [.050, .045, .014]), .01), v.add(v.egg(p, (.085, .05, .085)), .01)


def gauges_face(vox=.024):
    v = Mud((-1.85, .55), (-.60, -.25), (-1.35, 1.70), vox)
    for (x, z), r in (((-.45, -.30), 1.05), ((-1.15, 1.02), .62)):
        v.add(v.rody(x, z, r * .85, -.44, -.36))
        for k in range(11):
            a = -2.2 + 4.4 * k / 10
            u = np.array([math.sin(a), 0, math.cos(a)])
            p = np.array([x, -.445, z])
            v.cut(v.worm([p + u * r * (.62 if k % 2 == 0 else .70), p + u * r * .80], .020), .005)
    return v.mesh()


def gauges_red(vox=.022):
    v = Mud((-1.85, .55), (-.62, -.38), (-1.35, 1.70), vox)
    _hand3(v, (-.45, -.30), -.49, .85, 1.05 * .84), _hand3(v, (-1.15, 1.02), -.49, 2.35, .62 * .84)
    t = np.linspace(1.25, 2.2, 14)                                                                     # past here, run
    v.add(v.worm(np.c_[-.45 + .70 * np.sin(t), -.44 + 0 * t, -.30 + .70 * np.cos(t)], .045))
    return v.mesh()


def fusion(vox=.030):
    """The side of the gun that is a small sun: a fan, three white pipes let into a housing (fusion_pipes; fusion_heart)."""
    v = Mud((-2.05, 2.05), (-1.0, .75), (-2.05, 2.05), vox)
    v.add(v.rody(0, 0, 1.92, -.35, .6, .08)), v.cut(v.rody(0, 0, 1.52, -9, .18), .05)
    for x, z in ring(12, 1.72, .13):
        v.add(v.egg((x, -.35, z), (.085, .07, .085)), .01)
    for k in range(9):                                                                                # blades, leaning
        a = TAU * k / 9
        u = lambda q, r, y: (r * math.sin(a + q), y, r * math.cos(a + q))
        v.add(v.hull([u(0, .42, -.30), u(.30, .42, .10), u(.06, 1.46, -.30), u(.42, 1.46, .12), u(.05, .42, -.36), u(.10, 1.46, -.36), u(.36, .42, .16), u(.46, 1.46, .16)]), .01)
    v.add(v.rody(0, 0, .55, -.55, .3, .06), .03), v.cut(v.rody(0, 0, .34, -9, -.30), .03)
    return v.mesh()


def fusion_pipes():
    out = []
    for k in range(3):
        d = .30 * k
        P = C3((1.92 - .02 * k, -.40, 1.05 - d), (1.62 - d * .3, -.80, .95 - d), (1.0, -.92, -.05 - d * .8), (.1, -.86, -1.05 - d * .55), (-1.0, -.78, -1.45 - d * .25), (-1.75, -.42, -1.05 - d * .3))
        out.append(tube(P, .105, 14))
    return join(out)


def fusion_heart():
    return ball((0, -.30, 0), .32, 22)


def icicles(vox=.028):
    """An edge that was left out in it: rail, rivets (icicles_ice)."""
    v = Mud((-2.35, 2.35), (-.65, .65), (-.35, 1.35), vox)
    v.add(v.box((-2.2, 2.2), (-.45, .45), (.20, 1.15), .06)), v.add(v.box((-2.28, 2.28), (-.55, .55), (0, .30), .05), .03)
    for k in range(6):
        v.add(v.egg((-1.9 + .76 * k, -.45, .72), (.13, .09, .13)), .02)
    for x in (-1.14, .38):
        v.cut(v.box((x - .30, x + .30), (-9, -.38), (.52, .92)), .03)
    return v.mesh()


def icicles_ice(vox=.026):
    rng = np.random.default_rng(9)
    v = Mud((-2.45, 2.45), (-.75, .75), (-2.1, 1.55), vox)
    x = -2.2
    while x < 2.2:
        L, r = rng.uniform(.35, 1.0) ** 1.2 * 1.75, rng.uniform(.12, .24)
        y = rng.uniform(-.50, -.25) if rng.random() < .7 else rng.uniform(.2, .5)
        t = np.linspace(0, 1, 9)
        v.add(v.worm(np.c_[x + .03 * np.sin(t * 7 + x), y + .02 * np.cos(t * 6), .05 - L * t], r * (1 - t) ** .75 + .012), .09)
        x += r * rng.uniform(.85, 1.5)
    n = np.sin(v.X * 2.9 + 1) * .035 + np.sin(v.X * 6.1 + v.Y * 3) * .025
    v.add(np.broadcast_to(np.minimum(np.minimum(.09 + n - np.abs(v.Z - 1.20), .50 - np.abs(v.Y)), 2.26 - np.abs(v.X)), v.F.shape).astype(np.float32), .08)
    v.add(np.broadcast_to(np.minimum(np.minimum(.075 + n - np.abs(v.Z + .01), .60 - np.abs(v.Y)), 2.33 - np.abs(v.X)), v.F.shape).astype(np.float32), .08)
    return v.mesh()


# ================================================================ the other four
def knuckles(vox=.028):
    """Doom II: what the bare fist turns into when it is angry: four rings, four blades."""
    v = Mud((-2.0, 2.0), (-.45, .45), (-1.35, 1.75), vox)
    for k in range(4):
        x = -1.23 + .82 * k
        z = .10 * math.cos((k - 1.5) * .9)
        v.add(v.hoop((x, 0, z), .47, .175, squash=1.06), .06)
        v.add(v.hull([(x - .27, -.13, z + .52), (x + .27, -.13, z + .52), (x - .27, .13, z + .52), (x + .27, .13, z + .52), (x - .10, 0, z + 1.42), (x + .16, 0, z + 1.36), (x + .30, 0, z + .60), (x - .30, 0, z + .60)]), .05)
        for s in (1, -1):
            v.cut(v.worm([(x + .02, s * .125, z + .70), (x + .03, s * .045, z + 1.20)], .024), .01)
    v.add(v.worm(C3((-1.55, 0, -.40), (-1.0, 0, -.86), (0, 0, -1.02), (1.0, 0, -.86), (1.55, 0, -.40)), .20), .10)
    v.add(v.worm(C3((-1.2, 0, -.50), (0, 0, -.62), (1.2, 0, -.50)), .14), .14)
    return v.mesh()


def night_eye(vox=.028):
    """TNT: the green eye on the back of its launcher, in ribs and rubber (night_eye_glass)."""
    v = Mud((-1.75, 1.75), (-1.35, .75), (-1.75, 1.75), vox)
    v.add(v.box((-1.55, 1.55), (-.45, .6), (-1.55, 1.55), .30))
    for k in range(5):
        for s in (1, -1):
            v.cut(v.worm([(s * 1.62, -.62, -1.0 + .5 * k), (s * 1.10, -.50, -1.0 + .5 * k)], .085), .03)
    v.add(v.rody(0, 0, 1.12, -.80, 0, .06), .06), v.add(v.rody(0, 0, .98, -1.18, -.7, .05), .03), v.cut(v.rody(0, 0, .72, -9, -.55), .05)
    for x, z in ring(20, 1.0):
        v.cut(v.capsule((x, -1.3, z), (x, -.90, z), .045), .015)
    for x in (-1.22, 1.22):
        for z in (-1.22, 1.22):
            v.add(v.rody(x, z, .17, -.56, -.3, .03), .02), v.cut(v.hull([(x + .085 * math.sin(a), y, z + .085 * math.cos(a)) for a in np.linspace(0, TAU, 6, endpoint=False) for y in (-1, -.47)]), .008)
    return v.mesh()


def night_eye_glass(vox=.028):
    v = Mud((-.85, .85), (-1.05, -.3), (-.85, .85), vox)
    v.add(np.minimum(v.egg((0, -.45, 0), (.80, .48, .80)), v.rody(0, 0, .735, -2, -.50)))
    return v.mesh()


def nanocore(vox=.028):
    """Back to Saturn X: once a level, crush it (nanocore_x; nanocore_cable)."""
    v = Mud((-1.45, 1.45), (-1.45, 1.35), (-1.45, 1.45), vox)
    v.add(v.egg((0, 0, 0), (1.22, 1.22, 1.22)))
    v.cut(v.hoop((0, 0, 0), 1.24, .055, 'z'), .02)
    P = [(.72 * math.sin(TAU * k / 6 + TAU / 12), .72 * math.cos(TAU * k / 6 + TAU / 12)) for k in range(6)]
    v.cut(v.plate(P, .42, .04, y=-1.30), .03)
    for s in (1, -1):
        v.add(v.rodx(0, 0, .52, 1.05, 1.34, .05) if s > 0 else v.rodx(0, 0, .52, -1.34, -1.05, .05), .03)
        for a, b in ring(6, .52):
            v.cut(v.capsule((s * 1.0, a, b), (s * 1.5, a, b), .07), .02)
        v.add(v.hull([(s * x, y, z) for x, y, z in ((.45, -.95, .85), (.75, -.72, .85), (.45, -.70, 1.12), (.75, -.50, 1.05), (.20, -.5, .5), (.6, -.3, .5))]), .04)
    return v.mesh()


def nanocore_x(vox=.024):
    v = Mud((-.75, .75), (-1.1, -.6), (-.75, .75), vox)
    P = [(.70 * math.sin(TAU * k / 6 + TAU / 12), .70 * math.cos(TAU * k / 6 + TAU / 12)) for k in range(6)]
    v.add(v.plate(P, .10, .02, y=-.93))
    for s in (1, -1):
        v.cut(v.worm([(s * -.30, -1.05, -.36), (s * .30, -1.05, .36)], .070), .015)
    v.cut(v.hoop((0, -1.04, 0), .53, .022), .008)
    return v.mesh()


def nanocore_cable():
    P = C3((1.30, 0, 0), (1.75, .05, .05), (2.10, -.15, -.45), (1.85, -.35, -1.15), (1.05, -.30, -1.60), (.05, -.15, -1.85))
    out = [tube(P, .20, 16)]
    return join(out)


def nanocore_clips():
    P = C3((1.30, 0, 0), (1.75, .05, .05), (2.10, -.15, -.45), (1.85, -.35, -1.15), (1.05, -.30, -1.60), (.05, -.15, -1.85))
    out = []
    for k in (3, 14, 22, 30):
        d = (P[min(k + 1, len(P) - 1)] - P[k - 1]) / np.linalg.norm(P[min(k + 1, len(P) - 1)] - P[k - 1])
        out.append(tube(np.array([P[k] - d * .11, P[k] - d * .10, P[k] + d * .10, P[k] + d * .11]), [.20, .275, .275, .20], 18))
    return join(out)


def hammer(vox=.032):
    """Hellbound: eight sides of iron, one end for walls and one for whoever built them (hammer_haft)."""
    v = Mud((-2.35, 2.35), (-1.2, 1.2), (-1.15, 1.15), vox)
    oct_ = lambda x, r: [(x, r * math.sin(TAU * (k + .5) / 8), r * math.cos(TAU * (k + .5) / 8)) for k in range(8)]
    for a, b, r0, r1 in ((-2.15, -1.95, .92, 1.02), (-1.95, -.85, 1.02, 1.02), (-.85, -.55, 1.02, .74), (-.55, .55, .74, .74), (.55, .85, .74, 1.02), (.85, 1.95, 1.02, 1.02), (1.95, 2.15, 1.02, .92)):
        v.add(v.hull(oct_(a, r0) + oct_(b + .01, r1)))
    for s in (1, -1):
        v.cut(v.hoop((s * 1.40, 0, 0), 1.03, .05, 'x'), .02), v.cut(v.hoop((s * 1.25, 0, 0), 1.03, .03, 'x'), .015)
        for k in range(8):                                                                            # its face, struck with wedges
            a = TAU * k / 8
            r = .72 if k % 2 == 0 else .52
            u, n = np.array([0, math.sin(a), math.cos(a)]), np.array([0, math.cos(a), -math.sin(a)])
            p = np.array([s * 2.15, 0, 0])
            q = np.array([s * .085, 0, 0])
            v.cut(v.hull([p + u * .16 - q, p + u * r + n * .11 + q, p + u * r - n * .11 + q, p + u * .14 + q, p + u * r - q * .2, p + u * (r + .02) + q]), .008)
    v.add(v.box((-.42, .42), (-.55, .55), (-.92, .92), .08), .04), v.cut(v.box((-.27, .27), (-.34, .34), (-9, 9)), .03)
    return v.mesh()


def hammer_haft(vox=.030):
    v = Mud((-.45, .45), (-.5, .5), (-3.1, 1.25), vox)
    v.add(v.lathe([(-3.0, .30), (-1.0, .27), (1.12, .26)], squash=1.2))
    for z in np.arange(-2.85, -1.35, .17):
        t = np.linspace(0, TAU, 26)
        v.add(v.worm(np.c_[.305 * np.sin(t), .365 * np.cos(t), z + .06 * np.sin(t)], .068), .01)
    v.add(v.hull([(-.20, -.06, 1.18), (.20, -.06, 1.18), (-.20, .06, 1.18), (.20, .06, 1.18), (-.14, 0, .8), (.14, 0, .8)]))
    return v.mesh()


# ================================================================ what each set hangs on a gun: x ahead, y left, z up
BORE = .56


def _silencer(vox=.030):
    v = Mud((-.1, 9.4), (-1.2, 1.2), (-1.2, 1.2), vox)
    v.add(v.lathe([(0, .78), (.06, .86), (1.0, .86), (1.08, .98), (9.05, .98), (9.15, .90)], axis='x'))
    for x in (.25, .45, .65, .85):
        v.cut(v.hoop((x, 0, 0), .87, .035, 'x'), .015)
    for a, b in ring(8, .98):
        v.cut(v.capsule((7.6, a * 1.05, b * 1.05), (8.7, a * 1.05, b * 1.05), .10), .02)
    v.cut(v.rodx(0, 0, BORE, -1, 11), .04)
    return v.mesh()


def _slips(vox=.026):
    """Seals round it, one over another, the ends lifting."""
    v = Mud((1.7, 7.3), (-1.3, 1.3), (-1.3, 1.3), vox)
    a = np.arctan2(v.Y, v.Z)
    r = np.hypot(v.Y, v.Z)
    for k, (x, a0, t) in enumerate(((2.55, .4, .10), (3.05, 2.6, -.12), (4.75, -1.7, .08), (5.35, 1.2, -.10), (6.05, -.4, .14), (6.45, 2.9, -.06))):
        q = (a - a0 + math.pi) % TAU - math.pi
        w = .42 - np.abs(v.X - x + q * t)
        h = .95 - np.abs(q)
        lift = 1.008 + .013 * k + .11 * np.clip((np.abs(q) - .62) / .33, 0, 1) ** 2
        v.add(np.broadcast_to(np.minimum(np.minimum(w, h * .98), .020 - np.abs(r - lift)), v.F.shape).astype(np.float32))
    return v.mesh()


def _silencer_rope():
    out = []
    t = np.linspace(0, TAU, 150, endpoint=False)
    for x in (3.82, 4.06):
        for k in range(3):
            a = t * 8 + TAU * k / 3
            R = 1.10 + .066 * np.cos(a)
            out.append(tube(np.c_[x + .066 * np.sin(a), R * np.sin(t), R * np.cos(t)], .075, 8, close=True))
    for s in (1, -1):
        for j in range(7):
            q = (j - 3) * .024
            out.append(tube(C3((3.94, .30, -1.16), (3.94 + s * .14 + q, .34, -1.46), (3.94 + s * .20 + q * 2.4, .32, -1.90)), np.linspace(.040, .018, 15), 6))
    out.append(ball((3.94, .30, -1.18), .17, 14))
    return join(out)


STAR = 2.35


def _star_sight(vox=.024):
    """The staff's horns, small, with a hole where the eye was: look through it."""
    v = Mud((-1.55, 1.25), (-1.75, 1.75), (-.02, 3.95), vox)
    v.add(v.hull([(-1.35, -.55, 0), (1.05, -.55, 0), (-1.35, .55, 0), (1.05, .55, 0), (-1.0, -.42, .34), (.7, -.42, .34), (-1.0, .42, .34), (.7, .42, .34)]))
    v.add(v.lathe([(.25, .40), (.50, .46), (.62, .30), (1.25, .30), (1.55, .42)], (0, 0)), .06)
    v.add(v.meet(v.rodx(0, STAR, .92, -.26, .26, .05), -v.rodx(0, STAR, .56, -9, 9), .04), .06)
    for s in (1, -1):
        P = C3((0, s * .62, STAR - .55), (0, s * 1.12, STAR - .20), (0, s * 1.48, STAR + .45), (0, s * 1.36, STAR + 1.02), (0, s * .96, STAR + 1.42))
        R = np.linspace(1, 0, len(P)) ** .8
        for a, e, p, q in zip(P, P[1:], R, R[1:]):
            u = (e - a) / np.linalg.norm(e - a)
            n = np.array([0, -u[2], u[1]])
            v.add(v.hull([a - u * .02 + n * i * (.05 + .24 * p) + np.array([j * (.05 + .19 * p), 0, 0]) for i in (1, -1) for j in (1, -1)] + [e + u * .02 + n * i * (.05 + .24 * q) + np.array([j * (.05 + .19 * q), 0, 0]) for i in (1, -1) for j in (1, -1)]))
        for k in (7, 13, 19):
            a, u = P[k], (P[k + 1] - P[k - 1]) / np.linalg.norm(P[k + 1] - P[k - 1])
            n = np.array([0, -u[2], u[1]])
            for j in (1, -1):
                _curl(v, lambda x, y: a + u * (x - .5) * .34 * R[k] ** .5 + n * (y - .5) * .34 * R[k] ** .5 + np.array([j * (.05 + .19 * R[k]), 0, 0]), .024)
    v.cut(v.rodx(0, STAR, .56, -9, 9), .02)
    for y, z in ring(12, .74):
        v.cut(v.egg((-.27, y, STAR + z), (.05, .05, .05)), .01), v.cut(v.egg((.27, y, STAR + z), (.05, .05, .05)), .01)
    return v.mesh()


def _star_bead():
    out = [ball((0, 0, STAR), .055, 12)]
    for k in range(3):
        a = TAU * k / 3
        out.append(tube(np.array([(0, .60 * math.sin(a), STAR + .60 * math.cos(a)), (0, .16 * math.sin(a), STAR + .16 * math.cos(a))]), .020, 8))
    return join(out)


def _blaze(vox=.028):
    """Whitemare's cutter, let under the barrel: housing, vents, a clamp (its blade; the edge that glows)."""
    v = Mud((-3.0, 1.75), (-.75, .75), (-1.95, .05), vox)
    c = -1.05
    v.add(v.box((-2.8, 1.2), (-.52, .52), (c - .58, c + .52), .12)), v.add(v.hull([(1.0, -.48, c - .5), (1.0, .48, c - .5), (1.0, -.48, c + .45), (1.0, .48, c + .45), (1.62, -.22, c - .44), (1.62, .22, c - .44), (1.62, -.22, c + .36), (1.62, .22, c + .36)]), .04)
    v.add(v.box((-2.2, .4), (-.36, .36), (-.70, 0), .05), .05)
    for k in range(6):
        for s in (1, -1):
            v.cut(v.worm([(-.35 + .20 * k, s * .56, c - .30), (-.20 + .20 * k, s * .56, c + .24)], .060), .02)
    for x in (-2.35, -1.05):
        for s in (1, -1):
            v.add(v.egg((x, s * .52, c + .02), (.12, .07, .12)), .01)
    v.cut(v.box((1.2, 9), (-.10, .10), (c - .30, c + .22)), .01)
    return v.mesh()


def _blaze_blade(vox=.024):
    v = Mud((1.0, 6.4), (-.16, .16), (-1.65, -.55), vox)
    c = -1.05
    d = v.side([(1.1, c - .26), (5.35, c - .30), (6.05, c + .24), (1.1, c + .26)])
    e = np.clip((v.z[None, :] - (c - .30)) / .34, 0, 1)
    v.add(v.meet(np.broadcast_to(np.minimum(.075, .010 + .070 * e + 0 * d)[:, None, :] - np.abs(v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .008))
    for s in (1, -1):
        v.cut(v.worm([(1.8, s * .10, c + .12), (4.9, s * .10, c + .12)], .045), .01)
    return v.mesh()


def _blaze_edge():
    c = -1.05
    P = np.array([(1.70, 0, c - .275), (3.5, 0, c - .285), (5.30, 0, c - .30), (5.70, 0, c - .02), (6.03, 0, c + .22)])
    return tube(np.vstack([P[k] + (P[k + 1] - P[k]) * t for k in range(4) for t in np.linspace(0, 1, 8, endpoint=False)] + [P[-1:]]), .040, 8)


def _thumper(vox=.030):
    """Plutonia's grenade tube, cut down (its vine came with it; the grenade is in it)."""
    v = Mud((-3.1, 3.2), (-1.35, 1.35), (-2.5, .05), vox)
    c = -1.25
    v.add(v.lathe([(-2.9, .78), (-2.8, .90), (-1.6, .90), (-1.5, .98), (-1.1, .98), (-1.0, .88), (2.4, .88), (2.46, 1.0), (2.95, 1.0), (3.02, .94)], (0, c), 'x'))
    for a, b in ring(10, .92):
        v.cut(v.capsule((-.6, a, c + b), (1.9, a, c + b), .10), .02)
    v.add(v.box((-2.2, 1.6), (-.34, .34), (-.55, 0), .05), .06)
    v.cut(v.rodx(0, c, .62, -2.0, 9), .04), v.cut(v.rodx(0, c, .16, -9, -1.9), .02)
    v.add(v.hull([(-1.3, -.09, c - .85), (-.5, -.09, c - .85), (-1.15, -.09, c - 1.18), (-.85, -.09, c - 1.18), (-1.3, .09, c - .85), (-.5, .09, c - .85), (-1.15, .09, c - 1.18), (-.85, .09, c - 1.18)]), .04)
    return v.mesh()


def _thumper_round(vox=.028):
    v = Mud((-2.1, .9), (-.7, .7), (-1.95, -.55), vox)
    v.add(v.lathe([(-1.98, .58), (-1.90, .60), (-.9, .60), (-.8, .56), (-.1, .56), (.35, .42), (.62, .20), (.70, .06)], (0, -1.25), 'x')), v.cut(v.hoop((-.95, 0, -1.25), .61, .03, 'x'), .01)
    return v.mesh()


def _thumper_vine(vox=.028):
    rng = np.random.default_rng(8)
    v = Mud((-2.9, 2.9), (-1.85, 1.85), (-3.0, .15), vox)
    t = np.linspace(0, 1, 90)
    a = 2.2 + 3.4 * t * (TAU / 2.4)
    R = 1.03 + .05 * np.sin(t * 33)
    P = np.c_[2.2 - 4.7 * t, R * np.sin(a), -1.25 + R * np.cos(a)]
    P[:, 2] = np.minimum(P[:, 2], -.16)
    v.add(v.worm(P, .115 - .04 * t), .03)
    for j in range(5, 86, 7):
        n = P[j] - (P[j, 0], 0, -1.25)
        n /= np.linalg.norm(n)
        if n[2] > .55:
            continue
        d = (P[j + 1] - P[j - 1]) / np.linalg.norm(P[j + 1] - P[j - 1]) * (.5 if j % 2 else -.5) + n * .22 + rng.normal(0, .18, 3)
        _leaf3(v, P[j] + n * .09, d, n, rng.uniform(.62, .88), rng.uniform(.23, .30))
    return v.mesh()


def _wasp(vox=.026):
    """The staff's wide end, looking ahead."""
    v = Mud((-2.0, 2.15), (-.05, 2.35), (-1.2, 1.2), vox)
    c = (1.22, 0)
    v.add(v.lathe([(-1.9, .46), (-1.82, .54), (-1.2, .54), (-1.1, .62), (.6, .62), (.9, .84), (1.05, .92), (1.95, .92), (2.02, .86)], c, 'x'))
    for a, b in ring(8, .90):
        v.cut(v.capsule((1.55, 1.22 + a * 1.06, b * 1.06), (2.2, 1.22 + a * 1.06, b * 1.06), .10), .02)
    v.cut(v.rodx(c[0], c[1], .72, 1.45, 9), .04)
    for x in (-1.7, -1.55, -1.4):
        v.cut(v.hoop((x, 1.22, 0), .55, .035, 'x'), .015)
    v.add(v.box((-.85, .85), (0, .22), (-.62, .62), .05)), v.add(v.box((-.55, .55), (.1, .80), (-.24, .24), .05), .06)
    for x in (-.64, .64):
        for z in (-.42, .42):
            v.add(v.egg((x, .22, z), (.09, .06, .09)), .01)
    return v.mesh()


def _wasp_band(vox=.026):
    v = Mud((-1.0, 1.0), (.4, 2.05), (-.85, .85), vox)
    q = v.meet(v.lathe([(-.85, .69), (.42, .69)], (1.22, 0), 'x'), -v.lathe([(-2, .60), (2, .60)], (1.22, 0), 'x'), .02)
    a = np.arctan2(v.Z, v.Y - np.float32(1.22))
    w = .5 * np.abs(((a / TAU * 6 + 40) % 1) - .5) * 1.5                                                # its front edge is a row of wedges
    v.add(np.minimum(q, np.broadcast_to(.05 + w - v.X, v.F.shape).astype(np.float32)))
    v.cut(v.box((-.55, .55), (0, .75), (-.26, .26)))
    return v.mesh()


def _wasp_glass(vox=.026):
    v = Mud((1.1, 2.1), (.4, 2.05), (-.85, .85), vox)
    v.add(np.minimum(v.egg((1.40, 1.22, 0), (.48, .80, .80)), v.rodx(1.22, 0, .735, 1.38, 3)))
    return v.mesh()


def _camobox(vox=.034):
    """The jungle gun's box, clipped under the magazine; the belt goes up into it (its rounds; its vine)."""
    v = Mud((-3.4, 3.4), (-2.2, 2.2), (-5.4, 1.35), vox)
    v.add(v.box((-3.1, 3.1), (-1.7, 1.7), (-5.1, -.55), .14)), v.add(v.box((-3.2, 3.2), (-1.8, 1.8), (-1.15, -.60), .08), .02)
    for s in (1, -1):                                                                                 # pressed ribs, a cross of them
        for P in (((-2.6, -4.7), (2.6, -1.6)), ((-2.6, -1.6), (2.6, -4.7))):
            v.add(v.worm([(P[0][0], s * 1.70, P[0][1]), (P[1][0], s * 1.70, P[1][1])], .13), .08)
        v.add(v.rody(0, -3.15, .62, *(sorted((s * 1.6, s * 1.86))), .05), .05)
        v.add(v.worm(C3((s * 3.1, -.7, -1.9), (s * 3.32, -.45, -2.25), (s * 3.32, .45, -2.25), (s * 3.1, .7, -1.9)), .10), .03)
    v.add(v.box((-1.45, 1.45), (-1.20, 1.20), (-.8, 1.10), .07), .06), v.cut(v.box((-1.08, 1.08), (-.80, .80), (-.35, 9)), .03)
    v.cut(v.box((1.50, 2.85), (-1.05, 1.05), (-.95, 9)), .04)                                           # the hole the belt comes up out of
    for x in (-2.6, 2.95):
        for y in (-1.45, 1.45):
            v.add(v.egg((x, y, -.56), (.11, .11, .07)), .01)
    return v.mesh()


def _camobox_belt(vox=.026):
    v = Mud((1.2, 2.9), (-1.05, 1.05), (-1.3, .75), vox)
    for k in range(6):                                                                                # up out of the box, over, and into the collar
        t = k / 5
        x, z = 2.35 - .95 * t ** 1.6, -1.0 + 1.15 * math.sin(t * math.pi * .62)
        v.add(v.rody(x, z, .165, -.72, .25, .02)), v.add(v.worm([(x, .2, z), (x, .48, z), (x, .82, z)], [.14, .125, .02]), .01), v.add(v.rody(x, z, .180, -.76, -.68, .01))
        for y in (-.35, .02):
            v.add(v.hoop((x, y, z), .185, .038), .01)
    return v.mesh()


def _core():
    return at(at(nanocore(.032), scale=.50, turn=(0, 0, 180)), (0, 0, -1.72))


def _core_x():
    return at(at(nanocore_x(.028), scale=.50, turn=(0, 0, 180)), (0, 0, -1.72))


CABLE = C3((.68, 0, -1.72), (.98, 0, -1.55), (.92, .06, -1.02), (.42, .10, -.72), (.10, .04, -.40), (0, 0, -.16))


def _core_cable():
    return tube(CABLE, .085, 14)


def _core_clips(vox=.0):
    t = np.linspace(0, TAU, 36, endpoint=False)
    out = [tube(np.c_[.13 * np.sin(t), 0 * t, -.02 + .13 * np.cos(t)], .035, 9, close=True)]
    for k in (2, 13, 24, 33):
        d = (CABLE[k + 1] - CABLE[k - 1]) / np.linalg.norm(CABLE[k + 1] - CABLE[k - 1])
        out.append(tube(np.array([CABLE[k] - d * .065, CABLE[k] - d * .06, CABLE[k] + d * .06, CABLE[k] + d * .065]), [.085, .125, .125, .085], 16))
    return join(out)


def _hexbar(v, r, x0, x1, e=.0):
    """A six-sided bar along x, r to its flats."""
    a = np.min([np.float32(r) - np.abs(v.Y * np.float32(math.cos(k * TAU / 6)) + v.Z * np.float32(math.sin(k * TAU / 6))) for k in range(3)], axis=0)
    return v.meet(np.broadcast_to(a, v.F.shape), np.broadcast_to(np.minimum(v.X - x0, x1 - v.X), v.F.shape), e)


def _choke(vox=.026):
    """TNT: the net its pellets land in, on the end of the barrel: six sides, six windows, nothing left to luck (its marks)."""
    v = Mud((-.1, 4.3), (-1.55, 1.55), (-1.55, 1.55), vox)
    v.add(v.rodx(0, 0, .92, 0, 1.2, .06)), v.add(_hexbar(v, 1.06, .35, .95, .05), .02), v.add(_hexbar(v, 1.22, 1.15, 4.1, .10), .05)
    for x in (1.45, 1.62):
        v.cut(v.meet(_hexbar(v, 1.5, x, x + .07), -_hexbar(v, 1.16, x - 1, x + 1)), .015)
    for k in range(6):                                        # a window in each flat, through to the bore
        a = k * TAU / 6
        y, z = math.cos(a), math.sin(a)
        v.cut(v.hull([(x, y * q + z * w, z * q - y * w) for x, w in ((1.95, 0), (2.25, .34), (3.05, .34), (3.35, 0), (2.25, -.34), (3.05, -.34)) for q in (.30, 1.7)]), .035)
        v.cut(v.capsule((3.9, y * 1.35, z * 1.35), (4.4, y * 1.35, z * 1.35), .13), .02)
    v.cut(v.rodx(0, 0, BORE, -1, 9), .03), v.cut(v.lathe([(3.78, BORE - .02), (4.12, .86)], axis='x'), .02)
    return v.mesh()


def _choke_marks():
    """A bead of night paint at each corner of its mouth."""
    return join([ball((3.62, 1.36 * math.sin(k * TAU / 6), 1.36 * math.cos(k * TAU / 6)), .085, 12) for k in range(6)])


def _night_laser(vox=.026):
    """TNT: the green eye by itself, small enough to hang on a gun's side: rubber box, a tunnel for the beam, a switch on top."""
    v = Mud((-2.3, 2.5), (-.05, 2.2), (-1.05, 1.35), vox)
    v.add(v.box((-1.9, 1.35), (.45, 1.85), (-.75, .75), .20)), v.add(v.box((-1.3, 1.0), (0, .22), (-.60, .60), .05)), v.add(v.box((-.9, .6), (.1, .6), (-.32, .32), .04), .05)
    v.add(v.lathe([(1.2, .66), (1.45, .70), (2.25, .70), (2.33, .64)], (1.15, 0), 'x'), .06), v.cut(v.rodx(1.15, 0, .50, 1.55, 9), .035)
    for x in (-1.45, -1.05, -.65, -.25, .15):
        v.cut(v.worm([(x, 1.93, -.48), (x + .22, 1.93, .48)], .085), .025)
    for x in (-1.6, 1.05):
        for z in (-.52, .52):
            v.cut(v.egg((x, 1.86, z), (.10, .10, .10)), .015)
    v.add(v.lathe([(.70, .36), (1.02, .36), (1.08, .30)], (-.9, 1.15), 'z'), .03)
    v.add(v.lathe([(-2.15, .40), (-2.08, .46), (-1.85, .46)], (1.15, 0), 'x'), .03), v.cut(v.box((-9, -2.06), (1.15 - .05, 1.15 + .05), (-.34, .34)), .01)
    return v.mesh()


def _night_laser_eye(vox=.022):
    v = Mud((1.3, 2.0), (.5, 1.8), (-.62, .62), vox)
    v.add(np.minimum(v.egg((1.55, 1.15, 0), (.34, .56, .56)), v.rodx(1.15, 0, .515, 1.45, 3)))
    return v.mesh()


def _brake(vox=.028):
    """Doom II: the big chaingun's chrome on the end of a barrel: a fat square brake, three gills a side, a ring of bolts."""
    v = Mud((-.1, 5.3), (-1.65, 1.65), (-1.35, 1.35), vox)
    v.add(v.lathe([(0, .92), (.08, 1.0), (.85, 1.0), (.95, .84), (1.4, .84)], axis='x'))
    v.add(v.box((1.15, 5.1), (-1.42, 1.42), (-1.08, 1.08), .26), .10)
    for k in range(3):                                        # gills lean back, right through from side to side; bore walls stand between
        x = 1.95 + .98 * k
        v.cut(v.hull([(x + a, y, z) for a, z in ((0, -.62), (.40, -.62), (-.22, .62), (.18, .62)) for y in (-3, 3)]), .05)
    v.cut(v.box((1.7, 4.7), (-.10, .10), (1.0, 9), .02), .02), v.cut(v.box((1.7, 4.7), (-.10, .10), (-9, -1.0), .02), .02)
    for z in (-.80, .80):
        for y in (-1.10, 1.10):
            v.cut(v.rodx(y, z, .15, 4.92, 9), .02)
    v.cut(v.rodx(0, 0, BORE, -1, 9), .04), v.cut(v.lathe([(4.75, BORE - .02), (5.12, .80)], axis='x'), .03)
    return v.mesh()


def _brake_ring():
    """Black screw heads round its neck."""
    return join([ball((.46, 1.0 * math.sin(k * TAU / 8), 1.0 * math.cos(k * TAU / 8)), .12, 12) for k in range(8)])


def _phone(vox=.020):
    """Hellbound: the telephone the bomb is waiting for: a brick with a stub of aerial, worn at the corners (its keys, its window, its cord)."""
    v = Mud((-.95, .95), (-.52, .52), (-3.35, -.30), vox)
    v.add(v.box((-.62, .62), (-.32, .30), (-3.2, -1.05), .13)), v.add(v.rody(.0, -1.18, .52, -.29, .27, .10), .10)
    v.add(v.lathe([(-1.2, .15), (-.62, .13), (-.58, .16), (-.42, .16), (-.38, .11)], (.42, .02), 'z'), .04)
    v.cut(v.box((-.44, .44), (.24, 9), (-1.72, -1.18), .05), .02)
    for k in range(3):
        v.cut(v.worm([(-.16 + .16 * k, .31, -.86), (-.16 + .16 * k, .31, -.94)], .032), .01)
    v.cut(v.worm([(-.64, -.02, -1.3), (-.64, -.02, -2.9)], .030), .01), v.cut(v.worm([(.64, -.02, -1.3), (.64, -.02, -2.9)], .030), .01)
    v.add(v.hoop((-.38, 0, -.72), .15, .055, 'y'), .03)
    return v.mesh()


def _phone_keys(vox=.018):
    v = Mud((-.55, .55), (.18, .46), (-3.1, -1.75), vox)
    for r in range(4):
        for c in range(3):
            v.add(v.box((-.44 + .31 * c, -.18 + .31 * c), (.2, .385), (-2.12 - .27 * r, -1.94 - .27 * r), .045))
    return v.mesh()


def _phone_window(vox=.018):
    v = Mud((-.5, .5), (.10, .34), (-1.8, -1.1), vox)
    v.add(v.box((-.43, .43), (.12, .275), (-1.71, -1.19), .03))
    return v.mesh()


def _phone_cord():
    t = np.linspace(0, TAU, 40, endpoint=False)
    P = C3((-.38, .14, -.74), (-.30, .10, -.45), (-.03, .05, -.22), (0, .0, -.12), (.02, -.05, -.22), (-.28, -.10, -.45), (-.38, -.14, -.74), (-.38, 0, -.88))
    return join([tube(np.vstack([P, P[:1]]), .035, 9), tube(np.c_[.10 * np.sin(t), 0 * t, -.02 + .10 * np.cos(t)], .035, 9, close=True)])


# name: (its solid, its material on the sheet, blood on it)
SHEET = dict(vines=(vines, 'jungle_steel', 0), round_saw=(round_saw, 'jungle_steel', 0), horns=(horns, 'idol_blue', 0), trooper=(trooper, 'trooper_shell', 0), pylon=(pylon, 'star_black', 0), torii=(torii, 'shrine_lacquer', 0),
             tsuba=(tsuba, 'black_iron', 0), orb=(orb, 'seal_paper', 0), bound=(bound, 'seal_paper', 0), grav_head=(grav_head, 'vendetta_black', 0), basket=(basket, 'vendetta_black', 0), gauges=(gauges, 'frost_plate', 0),
             fusion=(fusion, 'thermo_orange', 0), icicles=(icicles, 'frost_plate', 0), knuckles=(knuckles, 'earth_chrome', 0), night_eye=(night_eye, 'lab_rubber', 0), nanocore=(nanocore, 'saturn_silver', 0), hammer=(hammer, 'pit_iron', 0))
WITH = dict(vines=[('vines_green', vines_green, 'leaf')], round_saw=[('round_saw_arm', round_saw_arm, 'wet_camo')], horns=[('horns_eye', horns_eye, 'glyph_green')], trooper=[('trooper_lights', trooper_lights, 'lamp_magenta')], pylon=[('pylon_cap', pylon_cap, 'lamp_magenta')],
            torii=[('torii_rope', torii_rope, 'straw_rope'), ('torii_paper', torii_paper, 'seal_paper')], tsuba=[('tsuba_collar', tsuba_collar, 'old_brass')], orb=[('orb_dark', orb_dark, 'shrine_lacquer'), ('orb_cage', orb_cage, 'black_iron')],
            bound=[('bound_post', bound_post, 'shrine_lacquer'), ('bound_rope', bound_rope, 'straw_rope'), ('bound_paper', bound_paper, 'seal_paper')], grav_head=[('grav_yellow', grav_yellow, 'wasp_yellow'), ('grav_core', grav_core, 'particle_violet')], basket=[('basket_yellow', basket_yellow, 'wasp_yellow')],
            gauges=[('gauges_face', gauges_face, 'amber_plate'), ('gauges_red', gauges_red, 'ember')], fusion=[('fusion_pipes', fusion_pipes, 'frost_plate'), ('fusion_heart', fusion_heart, 'ember')], icicles=[('icicles_ice', icicles_ice, 'rime')], night_eye=[('night_eye_glass', night_eye_glass, 'night_green')],
            nanocore=[('nanocore_x', nanocore_x, 'hot_pink'), ('nanocore_cable', nanocore_cable, 'hot_pink'), ('nanocore_clips', nanocore_clips, 'lab_rubber')], hammer=[('hammer_haft', hammer_haft, 'dark_leather')])

ATTACH = dict(SealedSilencer=dict(tag='Sealed Silencer', place='muzzle', size=2, does=dict(quiet=.8, kick=.9, long=8.9), parts=[('tube', _silencer, 'black_iron', 0.0), ('slips', _slips, 'seal_paper', 0.0), ('rope', _silencer_rope, 'straw_rope', 0.0)]),
              StarSight=dict(tag='Star Sight', place='top', size=1, does=dict(sight=(0, 0, STAR), spread=.7), parts=[('horns', _star_sight, 'idol_blue', 0.0), ('bead', _star_bead, 'glyph_green', 0.0)]),
              BlazeEdge=dict(tag='Blaze Edge', place='under', size=2, does=dict(blade=85), parts=[('housing', _blaze, 'thermo_orange', 0.0), ('blade', _blaze_blade, 'frost_plate', 0.0), ('edge', _blaze_edge, 'ember', 0.0)]),
              JungleThumper=dict(tag='Jungle Thumper', place='under', size=3, does=dict(fires='FDPlutGrenade', ammo='FDPlutRocket', use=1, wait=35), parts=[('tube', _thumper, 'jungle_steel', 0.0), ('round', _thumper_round, 'brass', 0.0), ('vine', _thumper_vine, 'leaf', 0.0)]),
              WaspLamp=dict(tag='Wasp Lamp', place='side', size=1, does=dict(light=1), parts=[('lamp', _wasp, 'vendetta_black', 0.0), ('band', _wasp_band, 'wasp_yellow', 0.0), ('glass', _wasp_glass, 'wasp_lamp', 0.0)]),
              CamoBox=dict(tag='Camo Belt Box', place='magazine', size=3, does=dict(more=60), parts=[('box', _camobox, 'wet_camo', 0.0), ('belt', _camobox_belt, 'brass', 0.0)]),
              CoreCharm=dict(tag='Spent NanoCore', place='charm', size=1, does={}, parts=[('core', _core, 'saturn_silver', 0.0), ('x', _core_x, 'hot_pink', 0.0), ('cable', _core_cable, 'hot_pink', 0.0), ('clips', _core_clips, 'lab_rubber', 0.0)]),
              PatternChoke=dict(tag='Pattern Choke', place='muzzle', size=2, does=dict(spread=.55, long=4.1), parts=[('choke', _choke, 'lab_rubber', 0.0), ('beads', _choke_marks, 'night_green', 0.0)]),
              NightLaser=dict(tag='Night Laser', place='side', size=1, does=dict(laser=1), parts=[('box', _night_laser, 'lab_rubber', 0.0), ('eye', _night_laser_eye, 'night_green', 0.0)]),
              ChromeBrake=dict(tag='Chrome Brake', place='muzzle', size=3, does=dict(kick=.55, long=5.1), parts=[('brake', _brake, 'earth_chrome', 0.0), ('screws', _brake_ring, 'black_iron', 0.0)]),
              BombPhone=dict(tag='Bomb Phone', place='charm', size=1, does={}, parts=[('case', _phone, 'pit_iron', 0.0), ('keys', _phone_keys, 'old_brass', 0.0), ('window', _phone_window, 'pit_red', 0.0), ('cord', _phone_cord, 'cord', 0.0)]))
