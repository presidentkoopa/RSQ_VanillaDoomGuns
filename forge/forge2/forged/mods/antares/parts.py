"""Struggle: Antaresian Legacy's own fittings: somebody else's hell, better kept than ours. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np
from scipy import ndimage as nd

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


def chiselled(v, seed, by=.022):
    g = np.random.default_rng(seed).normal(0, 1, v.F.shape).astype(np.float32)
    v.F = v.F + sum(q / q.std() for q in (nd.gaussian_filter(g, 2.0), nd.gaussian_filter(g, 5.0))) / 2 * by
    return v


def _flame(c, r, tall, n=26, lean=.26):
    v, f, b = turned([(z * tall, q * r) for z, q in spline(np.array([(0, 0), (.06, .60), (.20, 1.0), (.38, .82), (.58, .44), (.80, .16), (1.0, .012)]), 5)], (0, 0, 0), 'z', n)
    v = v.copy()
    k = v[:, 2] / tall
    v[:, 0] += lean * r * np.sin(k * 5.2) * k
    return v + np.array(c, np.float32), f, b


def skull_in(v, c=(0, 0, 0), s=1.0):
    """A skull put into the clay: for stands, bowls."""
    p = lambda x, y, z: (c[0] + s * x, c[1] + s * y, c[2] + s * z)
    v.add(v.egg(p(0, .06, .24), (.82 * s, .82 * s, .72 * s)), .05 * s).add(v.hull([p(q * x, y, z) for q in (1, -1) for x, y, z in ((.46, -.70, -.1), (.40, .1, -.1), (.38, -.66, -1.0), (.34, .1, -.95))]), .16 * s)
    for q in (1, -1):
        v.add(v.worm(C3(p(q * .05, -.80, .22), p(q * .38, -.86, .36), p(q * .76, -.48, .22)), .11 * s), .07 * s).add(v.worm(C3(p(q * .34, -.72, -.26), p(q * .64, -.52, -.18), p(q * .80, -.05, .04)), .11 * s), .07 * s)
        v.cut(v.egg(p(q * .33, -.82, .03), (.24 * s, .36 * s, .20 * s)), .05 * s).cut(v.egg(p(q * .07, -.90, -.26), (.06 * s, .2 * s, .13 * s)), .02)
    v.cut(v.box((c[0] - .40 * s, c[0] + .40 * s), (-9, c[1] - .50 * s), (c[2] - .74 * s, c[2] - .70 * s)), .01)
    for x in L(-.28, .28, 6):
        v.cut(v.box((c[0] + s * (x - .016), c[0] + s * (x + .016)), (-9, c[1] - .56 * s), (c[2] - .94 * s, c[2] - .52 * s)), .01)
    return v


# ================================================================ who lives there
def horned_mask(vox=.034):
    """BBRNA1: worn by the one who is waiting. He has several (mask_horns, mask_eyes, mask_teeth)."""
    v = Mud((-1.3, 1.3), (-1.25, .7), (-2.1, 1.9), vox)
    v.add(v.egg((0, .12, .45), (1.05, .86, 1.18))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.86, -.40, .10), (.80, .30, .0), (.42, -.62, -1.25), (.38, .10, -1.15), (.12, -.55, -1.85), (.10, -.1, -1.7))]), .16)
    v.cut(v.egg((0, .85, -.1), (.78, .85, 1.35)), .05)
    v.add(v.worm(C3((0, -.70, .15), (0, -.86, .85), (0, -.45, 1.50), (0, .10, 1.68)), (.13, .06)), .10)
    for s in (1, -1):
        v.add(v.hull([(s * x, y, z) for x, y, z in ((.04, -.96, .22), (.10, -.80, .50), (.98, -.36, .84), (1.02, -.30, .56), (.5, -.3, .4))]), .06)
        v.add(v.worm(C3((s * .20, -.82, 1.05), (s * .52, -.60, 1.12), (s * .82, -.18, 1.05)), .08), .06)
        v.cut(v.egg((s * .45, -.78, .20), (.36, .34, .16), turn=s * 24), .05)
        v.add(v.worm(C3((s * .22, -.86, -.24), (s * .62, -.62, -.14), (s * .92, -.18, .10)), .12), .08)
        v.cut(v.worm(C3((s * .78, -.48, -.45), (s * .58, -.62, -.85), (s * .30, -.70, -1.20)), .055), .04)
    v.add(v.hull([(0, -1.10, -.16), (.12, -.82, -.22), (-.12, -.82, -.22), (.06, -.80, .30), (-.06, -.80, .30)]), .05).cut(v.eggs((.055, -1.0, -.24), (.04, .12, .06)), .01)
    v.cut(v.hull([(s * x, y, z) for s in (1, -1) for y in (-9, -.35) for x, z in ((.44, -.50), (.36, -1.0), (.12, -1.12))]), .05)
    return chiselled(v, 3, .010).mesh()


def mask_horns():
    out = []
    for s in (1, -1):
        for P, r in ((((.80, .0, .70), (1.35, -.02, .85), (1.75, -.10, 1.35), (1.72, -.18, 1.95)), .24), (((.92, .02, .15), (1.38, .0, .12), (1.78, -.12, .48)), .17), (((.80, .05, -.35), (1.18, .0, -.55), (1.52, -.12, -.32)), .13)):
            Q = C3(*[(s * x, y, z) for x, y, z in P])
            out.append(tube(Q, np.interp(L(0, 1, len(Q)), (0, .2, 1), (r, r * .95, .012)), 14))
    return join(out)


def mask_eyes():
    v = Mud((-.9, .9), (-.9, -.2), (-.1, .5), .024)
    for s in (1, -1):
        v.add(v.egg((s * .46, -.52, .20), (.24, .14, .10), turn=s * 24))
    return v.mesh()


def mask_teeth():
    return join([tube([(x, -.62 + .25 * abs(x), z0), (x * .92, -.70 + .25 * abs(x), z0 + s * h)], [.055, .008], 8) for x in L(-.32, .32, 5) for z0, s, h in ((-.48, -1, .30), (-1.05 + .1 * abs(x), 1, .24))])


def hooded(vox=.036):
    """HDB1A0: they line the road. The last one is not stone (hood_eyes)."""
    v = Mud((-1.35, 1.35), (-1.0, .95), (-2.3, 2.3), vox)
    v.add(v.lathe([(-2.2, 1.05), (-2.02, 1.10), (-1.86, .92)], squash=.78)).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.86, -.60, -1.9), (.86, .55, -1.9), (.42, -.40, .2), (.42, .35, .2), (.62, -.32, .95), (.60, .32, .95))]), .08)
    v.add(v.egg((0, .02, 1.42), (.46, .48, .56)), .12).add(v.worm(C3((0, -.1, 1.75), (0, .10, 2.02), (0, .42, 2.05)), (.26, .05)), .10).cut(v.egg((0, -.48, 1.36), (.27, .34, .36)), .06)
    for s in (1, -1):
        v.add(v.worm(C3((s * .58, 0, .95), (s * .92, -.16, .45), (s * .62, -.62, .10), (s * .16, -.74, .22)), (.30, .20)), .10)
        v.add(v.worm(C3((s * .62, -.50, .12), (s * .72, -.55, -.45), (s * .60, -.52, -.95)), (.22, .04)), .08)
        v.add(v.worm(C3((s * .55, -.05, 1.02), (s * .95, -.05, 1.16), (s * 1.12, -.02, 1.48)), (.20, .02)), .08)
        for x in (.16, .42, .66):
            v.cut(v.worm([(s * x * .7, -.52, -.2), (s * x * 1.1, -.72, -1.85)], (.03, .07)), .05)
    v.add(v.egg((0, -.78, .20), (.20, .15, .17)), .05)
    return chiselled(v, 7, .018).mesh()


def hood_eyes():
    return join([ball((s * .095, -.36, 1.38), .055, 12) for s in (1, -1)])


# ================================================================ what they light it with
def skull_orb(vox=.034):
    """HDB4A0: ask it anything. It knows one answer (orb_ball)."""
    v = Mud((-1.15, 1.15), (-1.15, 1.1), (-2.25, .85), vox)
    v.add(v.lathe([(-2.15, .92), (-2.0, .98), (-1.82, .92), (-1.70, .70), (-1.5, .60)]))
    skull_in(v, (0, 0, -.72), .98)
    v.add(v.lathe([(-.15, .55), (.10, .62), (.30, .80), (.42, .84), (.48, .78)]), .06).cut(v.egg((0, 0, 1.18), (1.0, 1.0, 1.0)), .02)
    for k in range(4):
        a = TAU * (k + .5) / 4
        v.add(v.worm(C3((.74 * math.cos(a), .74 * math.sin(a), .30), (1.0 * math.cos(a), 1.0 * math.sin(a), .55), (.98 * math.cos(a), .98 * math.sin(a), .80)), (.10, .02)), .04)
    return chiselled(v, 11, .014).mesh()


def orb_ball():
    return ball((0, 0, 1.18), .92, 36)


def skull_bowl(vox=.034):
    """FSKUA0 (bowl_fire)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.15), (-1.95, .95), vox)
    v.add(v.lathe([(-1.85, .80), (-1.70, .88), (-1.55, .76), (-1.40, .52), (-1.2, .50)]))
    skull_in(v, (0, 0, -.28), 1.05)
    v.add(v.lathe([(.18, .84), (.42, .96), (.72, 1.0), (.80, .94)]), .05).cut(v.egg((0, 0, 1.0), (.80, .80, .72)), .04)
    for k in range(14):
        a = TAU * k / 14
        v.cut(v.egg((1.0 * math.cos(a), 1.0 * math.sin(a), .60), (.08, .08, .10)), .02)
    return chiselled(v, 13, .016).mesh()


def bowl_fire():
    return join([_flame((x, y, .42), r, h) for x, y, r, h in ((0, 0, .50, 1.75), (.36, -.22, .28, 1.15), (-.38, -.12, .30, 1.30), (.08, .34, .28, 1.05), (-.08, -.42, .22, .85))])


def blue_torch(vox=.032):
    """SMBTA0, TBLUA0: it burns down, not up. You only notice later (torch_flame, torch_rope)."""
    v = Mud((-1.0, 1.0), (-1.0, 1.0), (-2.4, .75), vox)
    for k in range(6):
        a = TAU * k / 6
        v.add(v.worm(C3((.1 * math.cos(a), .1 * math.sin(a), -1.9), (.55 * math.cos(a), .55 * math.sin(a), -2.0), (.86 * math.cos(a), .86 * math.sin(a), -2.28)), (.17, .09)), .06)
    v.add(v.worm([(0, 0, -2.1), (0, 0, .1)], .12), .04).add(v.lathe([(-.05, .16), (.18, .40), (.50, .50), (.56, .44)]), .04).cut(v.egg((0, 0, .72), (.38, .38, .34)), .03)
    for k in range(5):
        a = TAU * k / 5 + .3
        v.add(v.worm(C3((.40 * math.cos(a), .40 * math.sin(a), .25), (.62 * math.cos(a), .62 * math.sin(a), .42), (.58 * math.cos(a), .58 * math.sin(a), .72)), (.07, .012)), .03)
    return v.mesh()


def torch_flame():
    return join([_flame((0, 0, .38), .38, 1.95, lean=.5), _flame((.16, -.12, .38), .22, 1.15), _flame((-.16, -.05, .38), .20, 1.30)])


def torch_rope():
    return join([tube(coil(.165, -1.75, -.15, 11)[:, [2, 1, 0]], .055, 8)])


# ================================================================ what they stand on, and under
def twist_column(vox=.036):
    """HDB2A0 (column_cap)."""
    v = Mud((-1.0, 1.0), (-1.0, 1.0), (-1.75, 1.75), vox)
    z = L(-1.7, 1.7, 60)
    for k in range(5):
        a = TAU * k / 5 + z * 1.55
        v.add(v.worm(np.c_[.30 * np.cos(a), .30 * np.sin(a), z], .245), .03)
    return v.mesh()


def column_cap():
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-2.4, 2.4), .036)
    for s in (1, -1):
        v.add(v.lathe(sorted([(s * 1.55, .60), (s * 1.66, .74), (s * 1.78, .60), (s * 1.92, .82), (s * 2.05, .84)]))).add(v.box((-.98, .98), (-.98, .98), sorted((s * 2.03, s * 2.30)), .05))
        for k in range(4):
            a = TAU * k / 4 + TAU / 8
            v.add(v.worm(C3((.60 * math.cos(a), .60 * math.sin(a), s * 1.62), (.98 * math.cos(a), .98 * math.sin(a), s * 1.80), (.92 * math.cos(a), .92 * math.sin(a), s * 2.02)), (.12, .09)), .05)
    return chiselled(v, 17, .014).mesh()


def hung_flag():
    """PTFLAGD: theirs (flag_pole, flag_sign)."""
    x, z = np.meshgrid(L(-1.15, 1.15, 70), L(0, 1, 90))
    low = -1.75 + .85 * np.abs(x) / 1.15
    Z = 1.55 + (low - 1.55) * z
    y = .10 * np.sin(x * 4.6 + 1.2 * z) * (.35 + z) - .10
    n, w = x.shape
    P = np.stack([x, y, Z], -1).reshape(-1, 3)
    Q = P + (0, .07, 0)
    i = np.arange(n * w).reshape(n, w)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    f = [q[:, ::-1] * 1, q + n * w]
    e = np.r_[i[0], i[1:, -1], i[-1, ::-1][1:], i[::-1, 0][1:]]
    f.append(np.stack([e[:-1], e[1:], e[1:] + n * w, e[:-1] + n * w], -1))
    F_ = np.concatenate(f)
    T = np.concatenate([F_[:, [0, 1, 2]], F_[:, [0, 2, 3]]])
    return _as(np.concatenate([P, Q]), T)


def _as(P, T):
    """Triangles in the shape the kit's own parts have."""
    v, f, b = ball((0, 0, 0), 1, 8)
    return P.astype(np.float32), np.asarray(T, f.dtype), (b if np.ndim(b) == 0 else np.zeros(len(P) if len(b) == len(v) else len(T), np.asarray(b).dtype))


def flag_pole():
    return join([turned([(-1.62, 0), (-1.60, .10), (-1.50, .17), (-1.38, .10), (-1.32, .075), (1.32, .075), (1.38, .10), (1.50, .17), (1.60, .10), (1.62, 0)], (0, -.06, 1.58), 'x', 18)] + [bush([(x - .05, .07), (x - .05, .125), (x + .05, .125), (x + .05, .07)], 'x', (0, -.06, 1.58), 18) for x in L(-1.0, 1.0, 5)])


def flag_sign():
    def draw(b, m):
        K.forked(b, m, (0, -.22), .62)
        K._line(b, m, [(-1.02, 1.36), (-1.02, -.95), (0, -1.62), (1.02, -.95), (1.02, 1.36)], .10)
        K._line(b, m, [(-.90, 1.28), (0, .82), (.90, 1.28)], .13)
    v, f, b = fret(draw, 1.25, .035, vox=.028, edge=.0, tall=1.85, dots=80)
    v = v.copy()
    z = np.clip((1.55 - v[:, 2]) / (3.3 - .85 * np.abs(v[:, 0]) / 1.15), 0, 1)
    v[:, 1] += .10 * np.sin(v[:, 0] * 4.6 + 1.2 * z) * (.35 + z) - .10 - .03
    return v, f, b


def seal_disc(vox=.036):
    """ATR_DMAA-DMJS: the floor of the last room, small enough to steal (seal_words)."""
    v = Mud((-2.1, 2.1), (-.45, .45), (-2.1, 2.1), vox)
    v.add(v.rody(0, 0, 1.95, -.16, .30, .05))
    for R, r in ((1.86, .11), (1.18, .08)):
        v.add(v.meet(v.hoop((0, -.16, 0), R, r, 'y'), v.F * 0 + 9), .02)
    for P in (((-1.9, .5), (-1.3, .35), (-.9, .75), (-.4, .55)), ((.6, -1.9), (.5, -1.3), (.95, -.9))):
        v.cut(v.worm([(x, -.18, z) for x, z in K.S(*P)], .035), .02)
    return chiselled(v, 19, .022).mesh()


def seal_words():
    def draw(b, m):
        for k in range(16):
            a = TAU * k / 16
            K.rune(b, m, 7 * k + k // 3, (1.52 * math.cos(a), 1.52 * math.sin(a)), .19, a - math.pi / 2, .17)
        K.forked(b, m, (0, -.06), .64)
    return at(fret(draw, 2.0, .05, vox=.026, edge=.0, dots=70), (0, -.17, 0))


def round_chest(vox=.034):
    """AMMOA0: open. They want you to have it (chest_iron, chest_rounds)."""
    v = Mud((-1.85, 1.85), (-1.35, 1.55), (-1.4, 1.95), vox)
    v.add(v.box((-1.6, 1.6), (-1.05, 1.05), (-1.2, .45), .05)).cut(v.box((-1.42, 1.42), (-.88, .88), (-.4, 9), .04), .02)
    v.add(v.hull([(x, y, z) for x in (-1.6, 1.6) for y, z in ((1.02, .50), (1.20, .42), (1.32, 1.75), (1.12, 1.85), (.92, 1.70))])).cut(v.hull([(x, y, z) for x in (-1.42, 1.42) for y, z in ((.5, .62), (1.10, .62), (1.18, 1.62), (.5, 1.62))]), .03)
    for z in (-.85, -.35, .15):
        v.cut(v.box((-1.5, 1.5), (-9, -1.02), (z - .02, z + .02)), .01)
    return v.mesh()


def chest_iron():
    v = Mud((-1.95, 1.95), (-1.4, 1.6), (-1.5, 2.0), .036)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box(sorted((s * 1.36, s * 1.70)), sorted((t * .82, t * 1.15)), (-1.30, .52), .04))
        v.add(v.box(sorted((s * .55, s * .85)), (-1.14, -.98), (-1.24, .52), .03))
    v.add(v.box((-1.68, 1.68), (-1.13, 1.13), (-1.30, -1.06), .04)).cut(v.box((-1.40, 1.40), (-.9, .9), (-9, 9)))
    v.add(v.box((-.26, .26), (-1.22, -1.0), (.05, .58), .04)).cut(v.rody(0, .28, .07, -9, -1.1), .01)
    for s in (1, -1):
        for z in (-.9, -.2, .3):
            v.add(v.egg((s * 1.53, -1.16, z), (.07, .055, .07)))
    return v.mesh()


def chest_rounds():
    rng, out = np.random.default_rng(3), []
    for i in range(9):
        for j in range(4):
            c = (-1.22 + .305 * i, -.62 + .40 * j, .42 + rng.uniform(-.05, .08))
            out.append(at(turned([(-.62, 0), (-.62, .125), (.10, .125), (.16, .095), (.34, .085), (.46, .02)], (0, 0, 0), 'z', 14), c, (rng.uniform(-7, 7), rng.uniform(-7, 7), 0)))
    return join(out)


def fire_tree(vox=.042):
    """COL6A0: they keep one in a pot. It has never been anything but red (tree_leaves, tree_pot)."""
    v = Mud((-1.6, 1.6), (-1.0, 1.0), (-1.6, 1.4), vox)
    for P, w in ((((0, 0, -1.4), (.22, 0, -.9), (-.18, .05, -.3), (.05, 0, .35)), (.27, .13)), (((-.12, .03, -.35), (-.62, -.05, -.05), (-1.10, -.10, .02)), (.13, .05)), (((.0, 0, .05), (.55, -.05, .30), (.98, .05, .34)), (.12, .045)), (((.03, 0, .3), (-.22, .1, .75), (-.10, .05, 1.10)), (.11, .04)), (((.18, 0, -.85), (.55, -.15, -.62), (.80, -.25, -.55)), (.09, .035))):
        v.add(v.worm(C3(*P), w), .08)
    for k in range(5):
        a = TAU * k / 5
        v.add(v.worm(C3((.05, 0, -1.2), (.30 * math.cos(a), .25 * math.sin(a), -1.42), (.58 * math.cos(a), .40 * math.sin(a), -1.52)), (.14, .03)), .07)
    return v.mesh()


def tree_leaves():
    v, rng = Mud((-2.1, 2.1), (-1.3, 1.3), (-1.1, 2.0), .040), np.random.default_rng(21)
    for c, r in (((-1.12, -.1, .16), (.72, .55, .24)), ((1.02, .05, .52), (.76, .60, .26)), ((-.12, .05, 1.30), (.86, .68, .30)), ((.86, -.26, -.44), (.46, .38, .18)), ((-.45, .1, .78), (.55, .5, .2))):
        for _ in range(int(95 * r[0])):
            p = rng.normal(0, 1, 3)
            p = p / np.linalg.norm(p) * rng.uniform(.72, 1.05)
            v.add(v.egg(tuple(np.array(c) + p * r), rng.uniform(.09, .16, 3)), .01)
        v.add(v.egg(c, tuple(np.array(r) * .82)), .05)
    return v.mesh()


def tree_pot():
    v = Mud((-1.35, 1.35), (-1.05, 1.05), (-2.25, -1.35), .034)
    v.add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((1.12, .80, -1.45), (.92, .62, -2.05))])).add(v.hull([(s * 1.20, t * .88, z) for s in (1, -1) for t in (1, -1) for z in (-1.62, -1.42)]), .02)
    v.cut(v.box((-1.02, 1.02), (-.70, .70), (-1.55, 9), .04), .02)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box(sorted((s * .62, s * .90)), sorted((t * .36, t * .60)), (-2.18, -1.98), .03))
    return v.mesh()


def war_fork(vox=.032):
    """BOSSA1's: for the long corridors (fork_blade, fork_wrap)."""
    v = Mud((-.45, .45), (-.45, .45), (-2.7, 1.0), vox)
    v.add(v.worm([(0, 0, -2.3), (0, 0, .8)], .105)).add(v.lathe([(-2.62, .02), (-2.40, .17), (-2.25, .11)]), .02)
    for z in (-1.9, .15, .62):
        v.add(v.lathe([(z - .10, .13), (z - .04, .20), (z + .04, .20), (z + .10, .13)]), .02)
    return v.mesh()


def fork_blade(vox=.028):
    v = Mud((-1.15, 1.15), (-.25, .25), (.5, 2.6), vox)
    A = [(.95 * math.cos(a), 1.62 + .92 * math.sin(a)) for a in L(math.radians(-232), math.radians(52), 40)]
    for i in range(len(A) - 1):
        k = abs(i / (len(A) - 2) - .5) * 2
        w = .24 * (1 - k ** 3) + .015
        v.add(v.worm([(A[i][0], 0, A[i][1]), (A[i + 1][0], 0, A[i + 1][1])], w), .0)
    v.F = np.minimum(v.F, (.085 - np.abs(v.Y) + .10 * np.clip(v.F, 0, 1)).astype(np.float32))
    v.add(v.worm([(0, 0, .5), (0, 0, .95)], (.15, .08)), .05).add(v.hull([(0, 0, 2.05), (.12, 0, 1.0), (-.12, 0, 1.0), (0, .05, 1.1), (0, -.05, 1.1), (.09, 0, 1.6), (-.09, 0, 1.6)]), .02)
    return v.mesh()


def fork_wrap():
    return tube(coil(.12, -1.35, -.35, 13)[:, [2, 1, 0]], .035, 8)


# ================================================================ on a gun
def twist_brake():
    """Muzzle: one of their columns, bored, lying down."""
    v = Mud((-.05, 4.1), (-1.0, 1.0), (-1.0, 1.0), .030)
    x = L(.6, 3.4, 60)
    for k in range(5):
        a = TAU * k / 5 + x * 1.5
        v.add(v.worm(np.c_[x, .46 * np.cos(a), .46 * np.sin(a)], .27), .03)
    v.cut(v.rodx(0, 0, .48, -9, 9), .02)
    return v.mesh()


def brake_caps():
    return join([bush([(.1, .50), (.1, .82), (.25, .90), (.45, .90), (.55, .78), (.70, .82), (.80, .70), (.80, .50)]), bush([(3.10, .50), (3.10, .70), (3.20, .82), (3.35, .78), (3.45, .90), (3.80, .90), (3.95, .82), (3.95, .60), (3.88, .50)])])


def fork_sight():
    """Top: a crescent, points up, and a yellow bead at the bottom of it."""
    v = Mud((-.95, .95), (-.95, .95), (-.05, 2.3), .028)
    v.add(v.box((-.8, .8), (-.50, .50), (0, .34), .05)).add(v.hull([(x, y, z) for x in (-.14, .14) for y, z in ((-.30, .3), (.30, .3), (.14, .62), (-.14, .62))]), .04)
    A = [(.68 * math.cos(a), 1.28 + .72 * math.sin(a)) for a in L(math.radians(-236), math.radians(56), 40)]
    for i in range(len(A) - 1):
        k = abs(i / (len(A) - 2) - .5) * 2
        v.add(v.worm([(0, A[i][0], A[i][1]), (0, A[i + 1][0], A[i + 1][1])], .16 * (1 - k ** 3) + .012), .01)
    for s in (1, -1):
        for x in (-.45, .45):
            v.add(v.egg((x, s * .50, .17), (.09, .06, .09)))
    return v.mesh()


def sight_bead():
    return join([tube([(0, 0, .70), (0, 0, 1.14)], [.05, .025], 8), ball((0, 0, 1.22), .085, 14)])


def side_orb():
    """Side: the small one. It only knows your name."""
    v = Mud((-1.0, 1.0), (-.05, 1.0), (-1.0, 1.0), .030)
    v.add(v.rody(0, 0, .86, 0, .30, .05)).add(v.rody(0, 0, .70, .2, .48, .05), .03)
    for k in range(8):
        a = TAU * k / 8
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.66 * c, .30, .66 * s), (.86 * c, .62, .86 * s), (.60 * c, .92, .60 * s)), (.11, .02)), .04)
        v.cut(v.egg((.86 * c, .12, .86 * s), (.07, .07, .07)), .01)
    return v.mesh()


def side_ball():
    return ball((0, .62, 0), .56, 30)


def under_fork():
    """Under: his fork, sawn off behind the blade."""
    v = Mud((-.05, 4.0), (-.55, .55), (-1.45, .08), .032)
    v.add(v.box((.2, 3.3), (-.36, .36), (-.34, 0), .05)).add(v.rodx(0, -.86, .34, .35, 3.5, .04), .03)
    for x in (.8, 2.7):
        v.add(v.box((x - .24, x + .24), (-.42, .42), (-1.26, -.1), .07), .03)
        for s in (1, -1):
            v.add(v.egg((x, s * .42, -.60), (.09, .06, .09)))
    return v.mesh()


def under_blade():
    return at(fork_blade(), (2.55, 0, -.86), (0, 90, 0), scale=1.45)


def blue_mag():
    """Magazine: a real one, with a real window. The rounds are theirs."""
    v = Mud((-1.05, 1.2), (-.65, .65), (-4.2, .1), .032)
    q = lambda z: .045 * z * z * .35
    v.add(v.hull([(x + q(z), y, z) for z in (0, -1.4) for x in (-.74, .74) for y in (-.42, .42)])).add(v.hull([(x + q(z), y, z) for z in (-1.3, -2.8) for x in (-.74, .74) for y in (-.42, .42)])).add(v.hull([(x + q(z), y, z) for z in (-2.7, -3.9) for x in (-.74, .74) for y in (-.42, .42)]))
    v.add(v.box((-.62, 1.12), (-.52, .52), (-4.08, -3.82), .06), .03)
    for z in (-.95, -1.45, -1.95, -2.45, -2.95, -3.45):
        v.cut(v.hull([(x + q(z), y, z + p) for x in (-.36, .36) for y in (-9, 9) for p in (-.14, .14)]), .03)
    return v.mesh()


def mag_rounds():
    q = lambda z: .045 * z * z * .35
    return join([turned([(-.55, 0), (-.55, .165), (.16, .165), (.24, .12), (.42, .11), (.58, .02)], (q(z), y, z), 'x', 14) for z in (-.95, -1.45, -1.95, -2.45, -2.95, -3.45) for y in (-.19, .19)])


_hang = lambda p: at(p, (.05, 0, -2.05), (0, 6, 180), scale=.44)


def tiny_mask():
    """He has several. He will not miss one."""
    return _hang(horned_mask())


def tiny_horns():
    return _hang(mask_horns())


def tiny_eyes():
    return _hang(join([mask_eyes()]))


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.03, 0, -1.28)], .26, .035)])


SHEET = dict(horned_mask=(horned_mask, 'ant_metal', 0), hooded=(hooded, 'ant_marble', 0), skull_orb=(skull_orb, 'ant_marble', 0), skull_bowl=(skull_bowl, 'ant_marble', 0), blue_torch=(blue_torch, 'gun_real', 0), twist_column=(twist_column, 'ant_marble', 0), hung_flag=(hung_flag, 'flag_blue', 0), seal_disc=(seal_disc, 'ant_rock', 0), round_chest=(round_chest, 'flag_blue', 0), fire_tree=(fire_tree, 'bark_grey', 0), war_fork=(war_fork, 'gun_real', 0))
WITH = dict(horned_mask=[('mask_horns', mask_horns, 'ant_metal'), ('mask_eyes', mask_eyes, 'eye_ember'), ('mask_teeth', mask_teeth, 'bank_steel')], hooded=[('hood_eyes', hood_eyes, 'rune_yellow')], skull_orb=[('orb_ball', orb_ball, 'orb_ice')], skull_bowl=[('bowl_fire', bowl_fire, 'hood_fire')], blue_torch=[('torch_flame', torch_flame, 'torch_blue'), ('torch_rope', torch_rope, 'flag_orange')],
            twist_column=[('column_cap', column_cap, 'ant_rock')], hung_flag=[('flag_pole', flag_pole, 'gun_real'), ('flag_sign', flag_sign, 'flag_orange')], seal_disc=[('seal_words', seal_words, 'rune_yellow')], round_chest=[('chest_iron', chest_iron, 'gun_real'), ('chest_rounds', chest_rounds, 'bank_steel')], fire_tree=[('tree_leaves', tree_leaves, 'leaf_red'), ('tree_pot', tree_pot, 'ant_marble')], war_fork=[('fork_blade', fork_blade, 'bank_steel'), ('fork_wrap', fork_wrap, 'flag_blue')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    TwistBrake=dict(tag='Their Column', place='muzzle', size=2, does=dict(hurt=1.1, kick=.8, long=4.0), parts=[('shaft', twist_brake, 'ant_marble', 0.0), ('caps', brake_caps, 'gun_real', 0.0)]),
    ForkSight=dict(tag='Points Up', place='top', size=2, does=dict(sight=(0, 0, 1.22)), parts=[('fork', fork_sight, 'ant_metal', 0.0), ('bead', sight_bead, 'rune_yellow', 0.0)]),
    OrbLamp=dict(tag='It Knows Your Name', place='side', size=2, does=dict(light=1), parts=[('claw', side_orb, 'gun_real', 0.0), ('orb', side_ball, 'orb_ice', 0.0)]),
    WarFork=dict(tag='For Long Corridors', place='under', size=3, does=dict(blade=110), parts=[('shoe', under_fork, 'gun_real', 0.0), ('blade', under_blade, 'ant_metal', 0.0)]),
    BlueMag=dict(tag='Theirs', place='magazine', size=2, does=dict(more=40), parts=[('box', blue_mag, 'gun_real', 0.0), ('rounds', mag_rounds, 'ant_metal', 0.0)]),
    TinyMask=dict(tag='He Has Several', place='charm', size=1, does={}, parts=[('mask', tiny_mask, 'ant_metal', 0.0), ('horns', tiny_horns, 'ant_metal', 0.0), ('eyes', tiny_eyes, 'eye_ember', 0.0), ('chain', tiny_ring, 'gun_real', 0.0)]))
