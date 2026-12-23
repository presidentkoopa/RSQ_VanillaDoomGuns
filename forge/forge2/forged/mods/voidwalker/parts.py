"""Heretic Voidwalker's own fittings, sculpted: what its staves, wands and altars wear. Only this mod's. In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.voidwalker import parts as P
    P.hell_skull()  P.phoenix_fan()  ...    each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)"""
import math

import numpy as np

from ...kit.bin import at, buckle, strap, tube
from ...kit.ornament import Board
from ...kit.solids import join, spline, turned
from ..clay import Clay
from ..knack import C3, arc, ball, balls, bush, circle, coil, crystal, drawn, stone
from ..relief import relief
from . import carving as K


def _horn(P, r0, r1, rings=0, n=90, deep=.10):
    """A horn along a line, ringed or smooth."""
    Q = spline(np.asarray(P, float), 30)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    s = np.linspace(0, d[-1], n)
    Q = np.c_[tuple(np.interp(s, d, Q[:, k]) for k in range(3))]
    t = np.linspace(0, 1, n)
    R = (r0 + (r1 - r0) * t ** 1.25) * (1 + (deep * (np.abs(np.sin(t * rings * math.pi)) - .5) if rings else 0) * (1 - t * .6))
    return Q, R


# ---- the Hellstaff's head
def hell_skull(vox=.028):
    """Wide, long in the jaw, its eyes slanted: the skull off the Hellstaff. Its horns and eyes are pieces of their own."""
    v = Clay((-1.5, 1.5), (-1.45, 1.5), (-2.15, 1.45), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .20, .35), (1.20, 1.18, .92)))
    v.add(v.egg((0, -.30, -.30), (.86, .72, .80)), .25)
    v.add(v.egg((0, -.55, -1.10), (.50, .52, .72)), .22)                                              # a long muzzle of a face
    v.add(w(C3((.04, -.98, .02), (.44, -1.06, .24), (.95, -.72, .52), (1.18, -.28, .55)), np.linspace(.13, .17, 22)), .12)
    v.add(w(C3((.30, -.92, -.62), (.74, -.80, -.50), (1.08, -.36, -.16), (1.12, .10, -.04)), np.linspace(.13, .10, 22)), .12)
    v.cut(e((.52, -1.0, -.10), (.36, .60, .20), turn=24), .06)
    v.cut(e((.13, -1.12, -.84), (.085, .34, .24), turn=-10), .04)
    v.add(v.worm([(0, -.98, .10), (0, -1.12, -.55)], [.12, .07]), .10)
    v.cut(e((.62, -.72, -1.05), (.17, .34, .36), turn=-12), .10)
    for i in range(4):
        x = .10 + i * .125
        y = -1.02 + .30 * (x / .5) ** 2
        L = .46 if i == 2 else .26
        v.add(w([(x, y, -1.56), (x * .98, y - .03, -1.56 - L)], [.082, .022 if i == 2 else .05]), .025)
    v.add(w(C3((.01, -1.02, -1.54), (.30, -.96, -1.54), (.46, -.70, -1.48)), .10), .07)
    v.cut(v.worm(C3((0, -.98, 1.02), (.09, -1.06, .72), (-.05, -1.10, .52), (.03, -1.12, .24)), .028), .02)
    v.cut(w(C3((.08, -1.04, .66), (.34, -.98, .74), (.44, -.86, .98)), .022), .015)
    for k in range(3):
        v.cut(w(C3((1.04, -.44, .30 - .16 * k), (1.16, -.10, .34 - .18 * k), (1.18, .24, .28 - .16 * k)), .035), .03)
    return v.mesh()


def hell_horns():
    out = []
    for s in (1, -1):
        Q, R = _horn([(s * .95, .10, .62), (s * 1.55, .06, .72), (s * 2.05, -.06, 1.15), (s * 2.10, -.20, 1.85), (s * 1.72, -.26, 2.30)], .36, .05, 13)
        out.append(tube(Q, R, 24))
    return join(out)


def hell_eyes():
    return balls([(s * .52, -.60, -.10) for s in (1, -1)], .17, 18)


def _skull(v, c, k, jaw=True):
    """A small round one, for the Wings and the Tome: no more than a face."""
    x, y, z = c
    f = lambda a, b, d: (x + a * k, y + b * k, z + d * k)
    q = lambda *r: tuple(p * k for p in r)
    both = lambda c_, r_, **o: np.maximum(v.egg(f(*c_), q(*r_), **o), v.egg(f(-c_[0], c_[1], c_[2]), q(*r_), **{a: -b if a in ('turn', 'yaw') else b for a, b in o.items()}))
    v.add(v.egg(f(0, .1, .30), q(.92, .90, .80)), .05)
    v.add(v.egg(f(0, -.25, -.45), q(.58, .55, .52)), .18 * k)
    v.cut(both((.38, -.95, .06), (.28, .55, .25), turn=-8), .05 * k)
    v.cut(v.egg(f(0, -.92, -.33), q(.12, .34, .17)), .03 * k)
    if jaw:
        for i in range(5):
            v.add(v.worm([f(-.32 + .16 * i, -.80 + abs(i - 2) * .05, -.72), f(-.31 + .155 * i, -.80 + abs(i - 2) * .05, -1.0)], [.085 * k, .065 * k]), .02 * k)
        v.add(v.worm(np.array([f(-.50, -.35, -.78), f(-.34, -.68, -1.10), f(0, -.80, -1.18), f(.34, -.68, -1.10), f(.50, -.35, -.78)]), .13 * k), .06 * k)


def winged_skull(vox=.026):
    """The Wings of Wrath: a gold skull between two bat's wings, held up."""
    v = Clay((-3.1, 3.1), (-.95, .85), (-1.45, 2.05), vox)
    y0 = v.Y
    for s in (1, -1):
        arm = C3((s * .55, .20, -.10), (s * 1.10, .22, .70), (s * 1.75, .16, 1.52))
        tips = [(1.75, 1.52, 2.95, 1.62), (1.62, 1.36, 2.62, .72), (1.38, 1.04, 2.02, .02), (1.02, .55, 1.32, -.42)]
        F = [C3((s * a, .16, b), (s * (a + c) / 2 + s * .10, .02, (b + d) / 2 + .20), (s * c, .06, d)) for a, b, c, d in tips]
        edge = [(s * .50, -.40)]
        for a, b in zip(F[::-1], F[::-1][1:]):
            edge += [tuple(a[-1][[0, 2]]), tuple((a[-1] + b[-1])[[0, 2]] / 2 + np.array([-s * .26, .20]))]
        edge += [tuple(F[0][-1][[0, 2]])]
        P = np.vstack([arm[:, [0, 2]], F[0][:, [0, 2]], spline(np.array(edge[::-1]), 6)])
        d = v.side(P)
        near = np.full_like(d, 9.0)
        for q in F + [arm]:
            for p in q:
                near = np.minimum(near, np.hypot(v.x[:, None] - p[0], v.z[None] - p[2]))
        mid = np.float32(.08 + .22 * np.clip(near / .42, 0, 1))
        v.add(v.meet(np.broadcast_to(.055 - np.abs(y0 - mid[:, None, :]), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .03), .02)
        v.add(v.worm(arm, np.linspace(.20, .13, len(arm))), .06)
        for q in F:
            v.add(v.worm(q, np.linspace(.105, .035, len(q))), .06)
        v.add(v.worm(C3((s * 1.75, .14, 1.52), (s * 1.70, .02, 1.80), (s * 1.86, -.08, 1.98)), np.linspace(.09, .015, 15)), .03)
    _skull(v, (0, -.10, -.30), .92)
    return v.mesh()


# ---- the Phoenix Rod
def phoenix_fan(vox=.026):
    """The gold fan off the Phoenix Rod: feathers folded over each other, curling in at their tips, a cup in the middle for its stone."""
    v = Clay((-2.55, 2.55), (-.75, .45), (-1.65, 2.05), vox)
    for s in (1, -1):
        for k in range(5):
            a = math.radians(66 - k * 27)
            L = 2.12 - .11 * k
            d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            f = lambda t, y: (s * (d[0] * t * L + n[0] * y), -.05 + d[1] * t * L + n[1] * y)
            P = [f(.12, -.06), f(.55, -.24), f(.90, -.37), f(1.02, -.22), f(1.06, .02), f(1.0, .26), f(.88, .37), f(.55, .24), f(.12, .06)]
            sd = v.side(spline(np.array(P), 6, closed=True))
            u = (s * v.x[:, None] * n[0] + (v.z[None] + .05) * n[1])                                  # across the feather
            t = (s * v.x[:, None] * d[0] + (v.z[None] + .05) * d[1]) / L
            front = np.float32(-.02 - .055 * k - .22 * np.clip(t, 0, 1) ** 2 - .13 * np.sqrt(np.clip(1 - (u / .40) ** 2, 0, 1)))
            v.add(v.meet(np.broadcast_to(np.minimum(v.Y - front[:, None, :], front[:, None, :] + .24 - v.Y), v.F.shape), np.broadcast_to(sd[:, None, :], v.F.shape), .05), .015)
            q = np.array([f(t_, 0) for t_ in np.linspace(.25, .97, 9)])
            v.cut(v.worm(np.c_[q[:, 0], -.15 - .055 * k - .22 * np.linspace(.25, .97, 9) ** 2, q[:, 1]], np.linspace(.035, .02, 9)), .02)
    v.add(v.rody(0, -.05, .56, -.52, .25, .10), .05)
    v.add(v.meet(v.plate([(-.30, -.3), (.30, -.3), (.20, -1.10), (0, -1.55), (-.20, -1.10)], .30, .08, y=-.05), v.F * 0 + 9), .06)
    v.add(np.broadcast_to(.08 - np.sqrt((np.hypot(v.X, v.Z + .05) - .47) ** 2 + (v.Y + .52) ** 2), v.F.shape), .03)
    v.cut(v.egg((0, -.62, -.05), (.37, .34, .37)), .03)
    return v.mesh()


def phoenix_stone():
    return ball((0, -.44, -.05), .35)


# ---- the Dragon Claw
def claw_boss(vox=.026):
    """The plate of the Dragon Claw: a scaled shield coming to a point, gold round its edge (claw_rim), two horns out of its shoulders (claw_horns)."""
    b = Board((-1.6, 1.6), (-1.75, 1.55), 100)
    K.scales(b, (-1.7, 1.7), (-1.9, 1.7), .40)
    P = _claw_plate(1.0)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    dome = .42 * np.clip(1 - ((x - 1.6) / 1.55) ** 2, 0, 1)
    return relief(b, P, .20, .085, full=.12, extra=dome, vox=vox)


def _claw_plate(k):
    return [(x * k, z * k) for x, z in ((-1.18, 1.12), (-.60, 1.22), (0, 1.02), (.60, 1.22), (1.18, 1.12), (1.22, .1), (1.02, -.72), (0, -1.58), (-1.02, -.72), (-1.22, .1))]


def claw_rim():
    P = np.array(_claw_plate(1.03))
    P = np.vstack([np.linspace(a, b, 12, endpoint=False) for a, b in zip(P, np.roll(P, -1, 0))])
    y = -.22 - .42 * np.clip(1 - (P[:, 0] / 1.55) ** 2, 0, 1)
    v = Clay((-.65, .65), (-1.15, -.30), (-.65, .65), .024)                                            # and the boss in its middle
    v.add(stone(v, [((s * 1.0, -.55, t * .62), .36) for s in (1, -1) for t in (1, -1)] + [((0, -1, 0), .34), ((0, 1, 0), .5)], (0, -.58, 0), .03))
    v.cut(v.egg((0, -.98, 0), (.20, .22, .28)), .02)
    return join([tube(np.c_[P[:, 0], y, P[:, 1]], .105, 14, close=True), v.mesh()])


def claw_eye():
    v, f, b = ball((0, 0, 0), .20)
    return at((v * (1, 1, 1.4), f, b), (0, -.84, 0))


def claw_horns():
    return join([tube(*_horn([(s * 1.05, -.30, .62), (s * 1.65, -.42, .80), (s * 2.12, -.55, 1.35), (s * 2.10, -.72, 2.10), (s * 1.82, -.80, 2.55)], .34, .02, 0), 26) for s in (1, -1)])


# ---- things off its floor
def shadow_mask(vox=.024):
    """The Shadowsphere: a stone ball that is mostly a face."""
    b = Board((-1.75, 1.75), (-1.75, 1.75), 100)
    K.shadow_face(b, (0, 0), 1.45)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k - 1.75
    r2 = (x / 1.46) ** 2 + (y / 1.34) ** 2
    return relief(b, spline([(1.46 * math.cos(a), 1.34 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)], 4, closed=True), .30, .24, full=.20, extra=.98 * np.sqrt(np.clip(1.02 - r2, 0, 1)), vox=vox)


def chaos_ring(vox=.024):
    b = Board((-1.9, 1.9), (-1.9, 1.9), 90)
    K.star(b, (0, 0), 1.72)
    b.inlay[:] = 0
    return relief(b, circle(1.75), .26, .20, full=.12, vox=vox)


def chaos_star(vox=.022):
    def d(b):
        K.star(b, (0, 0), 1.72)
        b.raised[:] = b.inlay
        b.cut[:] = 0
    return at(drawn(d, 1.9, None, .12, .20, .11, vox=vox), (0, -.26, 0))


def war_mask(vox=.026):
    """The Enchanted Shield: a long iron face, brows together, its mouth a grille (war_frame: the gold round it; war_eyes)."""
    v = Clay((-1.45, 1.45), (-1.25, .15), (-1.95, 1.65), vox)
    e, w = v.eggs, v.worms
    P = [(-1.30, 1.48), (1.30, 1.48), (1.30, -.62), (0, -1.80), (-1.30, -.62)]
    v.add(v.plate(P, .12, .03))
    v.add(v.meet(v.egg((0, .10, .10), (1.08, .95, 1.42)), np.broadcast_to(.05 - v.Y, v.F.shape)), .05)
    v.add(v.worm([(0, -.90, .62), (0, -1.12, -.02)], [.15, .17]), .14)
    v.add(e((.17, -.98, -.06), (.13, .15, .11)), .06)
    v.add(w(C3((.10, -.94, .52), (.44, -.92, .66), (.88, -.60, .92)), np.linspace(.17, .12, 15)), .08)
    v.cut(e((.44, -.90, .32), (.27, .34, .13), turn=16), .03)
    v.cut(e((.62, -.80, -.38), (.20, .24, .40), turn=-20), .12)
    v.cut(v.egg((0, -.92, -.60), (.44, .32, .19)), .03)
    for i in range(6):
        x = -.325 + .13 * i
        v.add(v.worm([(x, -.76 + abs(x) * .2, -.42), (x, -.74 + abs(x) * .2, -.80)], .042), .015)
    for k in range(3):
        v.cut(w(C3((.10, -1.0, .78 + .15 * k), (.42, -.90, .90 + .15 * k), (.80, -.64, 1.10 + .12 * k)), .028), .02)
    return v.mesh()


def war_frame():
    P = np.array([(-1.30, 1.48), (1.30, 1.48), (1.30, -.62), (0, -1.80), (-1.30, -.62)])
    c = np.vstack([np.linspace(a, b, 14, endpoint=False) for a, b in zip(P, np.roll(P, -1, 0))])
    return join([tube(np.c_[c[:, 0], 0 * c[:, 0] - .08, c[:, 1]], .165, 12, close=True)] + [ball((x, -.18, z), .19, 14) for x, z in P])


def war_eyes():
    return balls([(s * .44, -.60, .31) for s in (1, -1)], .155, 16)


def mace_ball(vox=.028):
    """The Firemace's head: a steel ball in a flat ring, its mouth open, short horns bolted round it."""
    v = Clay((-2.1, 2.1), (-1.75, 1.6), (-2.1, 2.1), vox)
    v.add(v.egg((0, .05, 0), (1.32, 1.34, 1.32)))
    v.add(v.rody(0, 0, 1.62, -.13, .17, .06), .03)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.50 * c, .02, 1.50 * s), (2.02 * c, .02, 2.02 * s)], [.155, .02]), .04)
        v.add(v.worm([(.86 * c, -.86, .86 * s), (1.10 * c, -1.22, 1.10 * s)], [.19, .15]), .04)
        v.cut(v.worm([(1.04 * c, -1.12, 1.04 * s), (1.20 * c, -1.37, 1.20 * s)], .085), .02)
    v.add(v.rody(0, 0, .74, -1.58, -.6, .07), .06)
    v.cut(v.rody(0, 0, .52, -9, .6), .04)
    return v.mesh()


def hourglass():
    """The Time Bomb of the Ancients: the frame."""
    out = []
    for z in (-1.52, 1.52):
        s = 1 if z > 0 else -1
        v = Clay((-1.35, 1.35), (-1.35, 1.35), (-.32, .32), .028)
        v.add(v.box((-1.18, 1.18), (-1.18, 1.18), (-.17, .17), .06))
        v.add(np.broadcast_to(.10 - np.sqrt((np.hypot(v.X, v.Y) - .86) ** 2 + (v.Z + s * .17) ** 2), v.F.shape), .03)
        v.add(np.broadcast_to(.09 - np.sqrt((np.hypot(v.X, v.Y) - .70) ** 2 + (v.Z - s * .17) ** 2), v.F.shape), .03)
        out.append(at(v.mesh(), (0, 0, z)))
    P = [(-1.42, .16), (-1.3, .19), (-1.15, .11), (-.95, .16), (-.6, .10), (-.22, .13), (-.1, .19), (0, .20), (.1, .19), (.22, .13), (.6, .10), (.95, .16), (1.15, .11), (1.3, .19), (1.42, .16)]
    P = [(P[0][0], 0)] + P + [(P[-1][0], 0)]
    out += [turned(P, at=(x, y, 0), axis='z', n=26) for x in (-.96, .96) for y in (-.96, .96)]
    return join(out)


def hour_glass():
    q = spline(np.array([(-1.36, .55), (-1.0, .76), (-.55, .62), (-.12, .13), (0, .10), (.12, .13), (.55, .62), (1.0, .76), (1.36, .55)]), 8)
    return turned([(q[0][0], 0)] + [tuple(p) for p in q] + [(q[-1][0], 0)], axis='z', n=56)


def hour_rings():
    t = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    return join([tube(np.c_[r * np.cos(t), r * np.sin(t), 0 * t + z], w, 10, close=True) for z, r, w in ((0, .17, .07), (-1.30, .62, .08), (1.30, .62, .08), (-.68, .69, .045), (.68, .69, .045))])


def urn(vox=.028):
    """The Mystic Urn: grey stone, eight-sided and heavy at the shoulder (urn_sign: the gold loop on it)."""
    v = Clay((-1.5, 1.5), (-1.5, 1.5), (-1.9, 1.9), vox)
    n = [(math.cos(math.pi * k / 4 + math.pi / 8), math.sin(math.pi * k / 4 + math.pi / 8)) for k in range(8)]
    o = np.max([v.X * a + v.Y * b_ for a, b_ in n], 0) * 1.0
    R = np.interp(v.z, [-1.85, -1.6, -1.45, .55, 1.05, 1.25, 1.45, 1.6, 1.85], [.78, .78, .66, 1.24, 1.16, .92, .92, 1.10, 1.10]).astype(np.float32)
    v.add(v.meet(np.broadcast_to(R[None, None, :] - o, v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.75, 1.75 - v.Z), v.F.shape), .07))
    v.cut(v.meet(np.broadcast_to(.78 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(v.Z - .9, v.F.shape), .1), .05)
    for z in (.98, -1.38):
        v.cut(np.broadcast_to(.045 - np.abs(v.Z - z), v.F.shape) - 0 * v.F + np.minimum(0, np.broadcast_to(o - R[None, None, :] + .05, v.F.shape)), .02)
    return v.mesh()


def urn_sign(vox=.02):
    return at(drawn(lambda b: K.life_loop(b, (0, 0), .92), 1.05, None, .10, .12, .10, vox=vox), (0, -1.02, -.22), (-16, 0, 0))


def urn_bands():
    P = lambda r, z: np.vstack([np.linspace((r * math.cos(math.pi * k / 4), r * math.sin(math.pi * k / 4), z), (r * math.cos(math.pi * (k + 1) / 4), r * math.sin(math.pi * (k + 1) / 4), z), 8, endpoint=False) for k in range(8)])
    return join([tube(P(1.19, 1.70), .085, 10, close=True), tube(P(.86, -1.68), .085, 10, close=True)])


def tome(vox=.028):
    """The Tome of Power, shut: black boards, raised cords down its back, silver at its corners (tome_silver), a skull on it (tome_skull)."""
    v = Clay((-1.75, 1.65), (-.75, .75), (-1.85, 1.85), vox)
    v.add(v.box((-1.35, 1.45), (-.60, -.42), (-1.72, 1.72), .05))
    v.add(v.box((-1.35, 1.45), (.42, .60), (-1.72, 1.72), .05))
    v.add(v.meet(np.broadcast_to(.60 - np.hypot((v.X + 1.20) * 1.25, v.Y), v.F.shape), np.broadcast_to(np.minimum(1.72 - np.abs(v.Z), -.95 - v.X), v.F.shape), .05), .03)
    for z in (-1.15, -.40, .40, 1.15):
        v.add(v.meet(np.broadcast_to(.68 - np.hypot((v.X + 1.20) * 1.25, v.Y), v.F.shape), np.broadcast_to(np.minimum(.10 - np.abs(v.Z - z), -1.0 - v.X), v.F.shape), .05), .03)
    v.cut(v.meet(v.box((-.98, 1.30), (-.62, -.565), (-1.52, 1.52), .02), -v.box((-.92, 1.24), (-9, 9), (-1.46, 1.46))), .01)
    return v.mesh()


def tome_pages():
    v = Clay((-1.4, 1.5), (-.5, .5), (-1.75, 1.75), .03)
    v.add(v.box((-1.2, 1.34), (-.44, .44), (-1.62, 1.62), .03))
    r = np.sin(v.y * 95).astype(np.float32)[None, :, None] * .012
    v.F = np.minimum(v.F, np.broadcast_to(np.minimum(1.34 - v.X, 1.62 - np.abs(v.Z)) + r - .012, v.F.shape)).astype(np.float32)
    return v.mesh()


def tome_silver(vox=.022):
    out = []
    for z, t in ((1.72, 0), (-1.72, 1)):
        b = Board((-.55, .55), (-.55, .55), 160)
        K.corner(b, (0, 0), .50)
        b.raised = b.raised[::-1, ::-1].copy() if t else b.raised[:, ::-1].copy()
        q = relief(b, _mask(b), .06, .07, full=.05, vox=vox, round_=.02)
        out.append(at(q, (.99, -.60, z - (.46 if z > 0 else -.46))))
    v = Clay((.35, 1.75), (-.85, .75), (-.35, .35), vox)
    v.add(v.box((.62, 1.55), (-.70, -.58), (-.20, .20), .04))
    v.add(v.box((1.45, 1.58), (-.70, .70), (-.20, .20), .05), .03)
    v.add(v.rody(.72, 0, .27, -.76, -.58, .05), .03)
    v.cut(v.rody(.72, 0, .09, -9, -.66), .02)
    return join(out + [v.mesh()])


def _mask(b):
    from ..knack import outline
    return outline(b, b.raised)


def tome_skull(vox=.022):
    v = Clay((-.95, .95), (-.95, .25), (-1.15, 1.05), vox)
    _skull(v, (0, .05, .05), .80)
    v.F = np.minimum(v.F, np.broadcast_to(.10 - v.Y, v.F.shape)).astype(np.float32)
    return at(v.mesh(), (.08, -.60, .08))


def tome_studs():
    return balls([(x, -.60, z) for x in (-.72, .92) for z in (-1.22, 1.22)], .13, 14)


def serpent_torch(vox=.026):
    """The serpent torch: a snake climbing a rod, holding up a horned bowl (torch_flame)."""
    v = Clay((-1.15, 1.15), (-1.0, 1.0), (-2.7, 1.55), vox)
    v.add(v.worm([(0, 0, -2.6), (0, 0, .5)], .13))
    t = np.linspace(0, 1, 90)
    a = 2 * math.pi * 2.3 * t + .4
    r = .16 + .22 * np.interp(t, [0, .3, 1], [.6, 1, 1])
    P = np.c_[r * np.cos(a), r * np.sin(a), -2.45 + 2.75 * t]
    R = np.interp(t, [0, .35, .9, 1], [.04, .185, .20, .16])
    v.add(v.worm(P[::2], R[::2]), .04)
    h = P[-1]
    v.add(v.worm(C3(h, (h[0] * .8 - .1, -.62, .52), (-.02, -.86, .44)), np.linspace(.17, .12, 15)), .05)
    v.add(v.egg((0, -.80, .47), (.20, .26, .13)), .06)
    v.cut(v.eggs((.13, -.92, .53), (.04, .05, .03)), .01)
    v.add(v.meet(v.egg((0, 0, 1.18), (.80, .80, .86)), np.broadcast_to(1.10 - v.Z, v.F.shape), .05), .06)
    for k in range(6):                                                                                # the bowl's horns
        b = 2 * math.pi * k / 6
        c, s = math.cos(b), math.sin(b)
        v.add(v.worm(C3((.68 * c, .68 * s, .95), (.98 * c, .98 * s, 1.12), (.96 * c, .96 * s, 1.48)), np.linspace(.14, .02, 15)), .05)
    v.cut(v.egg((0, 0, 1.24), (.62, .62, .62)), .04)
    v.add(np.broadcast_to(.06 - np.sqrt((np.hypot(v.X, v.Y) - .80) ** 2 + (v.Z - .72) ** 2), v.F.shape), .02)
    return v.mesh()


def _flame(v, x, y, z, r, h, seed=0):
    rng = np.random.default_rng(seed)
    v.add(v.egg((x, y, z + r * .7), (r, r, r * .9)), .1)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-.3, .3)
        q, L = r * rng.uniform(.25, .75), h * rng.uniform(.55, .95) if k else h
        P = C3((x + q * math.cos(a), y + q * math.sin(a), z + r * .5), (x + q * 1.2 * math.cos(a + .6), y + q * 1.2 * math.sin(a + .6), z + L * .5), (x + q * .5 * math.cos(a + 1.2), y + q * .5 * math.sin(a + 1.2), z + L))
        v.add(v.worm(P, np.linspace(r * .42, .012, len(P)) * (1 + .15 * np.sin(np.linspace(0, 7, len(P))))), r * .25)


def torch_flame(vox=.028):
    v = Clay((-.75, .75), (-.75, .75), (.75, 2.95), vox)
    _flame(v, 0, 0, .80, .52, 1.95)
    return v.mesh()


def hung_skull(vox=.024):
    """The skull that swings on a rope from its ceilings (hung_rope)."""
    v = Clay((-.95, .95), (-1.05, 1.0), (-1.55, .95), vox)
    v.add(v.egg((0, .10, .22), (.74, .84, .68)))
    v.add(v.egg((0, -.34, -.38), (.48, .40, .42)), .16)
    v.add(v.worms(C3((.05, -.74, .10), (.28, -.78, .19), (.56, -.52, .10)), .085), .08)
    v.cut(v.eggs((.27, -.80, -.08), (.19, .46, .165), turn=-6), .04)
    v.cut(v.egg((0, -.80, -.36), (.075, .3, .12)), .02)
    v.add(v.worms(C3((.28, -.66, -.36), (.52, -.46, -.28), (.62, -.05, -.16)), .075), .08)
    for i in range(6):
        x = -.275 + .11 * i
        v.add(v.worm([(x, -.66 + x * x * 1.6, -.70), (x, -.68 + x * x * 1.6, -.86)], [.056, .042]), .015)
    v.add(v.worms(C3((.01, -.62, -1.24), (.24, -.54, -1.22), (.44, -.18, -1.02), (.58, .06, -.42)), np.linspace(.12, .07, 22)), .04)       # its jaw has dropped
    for i in range(6):
        x = -.25 + .10 * i
        v.add(v.worm([(x, -.60 + x * x * 1.6, -1.16), (x, -.62 + x * x * 1.6, -1.01)], [.052, .036]), .015)
    v.cut(v.worm(C3((-.30, -.62, .66), (-.16, -.74, .46), (-.24, -.76, .28)), .022), .015)
    v.cut(v.egg((.46, -.30, .58), (.13, .16, .10)), .03)
    return v.mesh()


def hung_rope(up=1.6):
    out = []
    for k in range(2):
        s = np.linspace(.62, .62 + up, 70)
        a = s * 9 + math.pi * k
        out.append(tube(np.c_[.055 * np.cos(a), .10 + .055 * np.sin(a), s], .062, 8))
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    for z, r in ((.84, .125), (.93, .13), (1.02, .125)):
        out.append(tube(np.c_[r * np.cos(t), .10 + r * np.sin(t), z + .02 * np.sin(t)], .05, 7, close=True))
    q = np.linspace(-.2, math.pi + .2, 30)
    for s in (1, -1):                                                                                 # round the head, ear to ear
        out.append(tube(np.c_[.80 * np.cos(q), .10 + s * .14 * np.sin(q) ** 2, .16 + .74 * np.sin(q)], .058, 8))
    return join(out)


def pod(vox=.030):
    """The gas pod that grows in its marshes: a net of orange ribs with green blisters pushing out through every hole (pod_blisters)."""
    v = Clay((-1.75, 1.75), (-1.6, 1.6), (-1.55, 1.55), vox)
    c, cells = _pod_cells()
    r = np.sqrt((v.X / 1.55) ** 2 + (v.Y / 1.42) ** 2 + (v.Z / 1.36) ** 2)
    u = np.stack(np.broadcast_arrays(v.X / 1.55, v.Y / 1.42, v.Z / 1.36), -1) / np.maximum(r, 1e-3)[..., None]
    d = u.astype(np.float32) @ c.T.astype(np.float32)
    s = np.partition(d, -2, axis=-1)
    gap = np.arccos(np.clip(s[..., -2], -1, 1)) - np.arccos(np.clip(s[..., -1], -1, 1))
    rib = np.clip(1 - gap / .16, 0, 1)
    v.add((1 - r + .16 * np.sqrt(rib) - .10).astype(np.float32) * 1.4)
    return v.mesh()


def _pod_cells(n=46):
    k = np.arange(n) + .5
    a, z = math.pi * (1 + 5 ** .5) * k, 1 - 2 * k / n
    p = np.c_[np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z] + np.random.default_rng(6).normal(0, .055, (n, 3))
    p /= np.linalg.norm(p, axis=1)[:, None]
    return p, n


def pod_blisters():
    c, n = _pod_cells()
    rng = np.random.default_rng(3)
    return join([ball(tuple(p * (1.55, 1.42, 1.36) * .86), rng.uniform(.17, .27), 12) for p in c])


def flask():
    """The Quartz Flask: the metal of it (flask_glass: square, full of violet)."""
    q = [(1.02, .0), (1.02, .42), (1.10, .46), (1.22, .44), (1.26, .30), (1.36, .26), (1.46, .36), (1.62, .40), (1.80, .32), (1.90, .16), (1.93, 0)]
    out = [turned(q, axis='z', n=40), bush([(.90, .34), (.90, .47), (1.02, .49), (1.04, .34)], 'z')]
    for x in (1, -1):
        for y in (1, -1):
            out += [tube([(x * .90, y * .90, -1.28), (x * .90, y * .90, .42), (x * .36, y * .36, .92)], [.075, .065, .05], 10), ball((x * .90, y * .90, -1.30), .12, 12)]
    P = lambda z, r: np.vstack([np.linspace((r * a, r * b, z), (r * c, r * d, z), 8, endpoint=False) for a, b, c, d in ((1, 1, -1, 1), (-1, 1, -1, -1), (-1, -1, 1, -1), (1, -1, 1, 1))])
    return join(out + [tube(P(-1.28, .90), .075, 10, close=True), tube(P(.42, .90), .06, 10, close=True)])


def flask_glass(vox=.030):
    v = Clay((-1.0, 1.0), (-1.0, 1.0), (-1.35, 1.1), vox)
    h = np.interp(v.z, [-1.3, .40, .92, 1.1], [.86, .86, .32, .30]).astype(np.float32)
    v.add(v.meet(np.broadcast_to(h[None, None] - np.abs(v.X), v.F.shape), np.broadcast_to(h[None, None] - np.abs(v.Y), v.F.shape), .10))
    v.F = v.meet(v.F, np.broadcast_to(np.minimum(v.Z + 1.28, 1.02 - v.Z), v.F.shape), .06).astype(np.float32)
    return v.mesh()


def wand_claw(vox=.026):
    """The Elven Wand's end: a thin grey hand come out of a cuff, holding its crystal up in its fingertips (wand_stone)."""
    v = Clay((-1.45, 1.45), (-1.25, 1.25), (-2.3, 1.75), vox)
    v.add(v.worm([(0, 0, -2.2), (0, 0, -1.2)], [.34, .30]))
    v.add(v.egg((0, 0, -.98), (.50, .34, .42)), .16)
    for z in (-2.1, -1.74, -1.42):
        v.add(np.broadcast_to(.10 - np.sqrt((np.hypot(v.X, v.Y) - .36) ** 2 + (v.Z - z) ** 2), v.F.shape), .03)
    for k in range(5):
        a = 2 * math.pi * k / 5 + .5
        c, s = math.cos(a), math.sin(a)
        L = 1.12 if k != 1 else .80
        P = [(.30 * c, .24 * s, -.92), (.86 * c, .80 * s, -.36), (1.02 * c, .95 * s, .32 * L), (.60 * c, .56 * s, .98 * L)]
        for i, (p, q, r0, r1) in enumerate(zip(P, P[1:], (.17, .145, .125), (.14, .12, .07))):
            v.add(v.worm([p, q], [r0, r1]), .05)
            v.add(v.egg(q, (.165 - .02 * i,) * 3), .04) if i < 2 else None
        v.add(v.worm(C3(P[-1], (.44 * c, .41 * s, 1.16 * L), (.36 * c, .33 * s, 1.36 * L)), np.linspace(.075, .012, 15)), .02)
        v.add(v.worm([(.12 * c, .10 * s, -1.25), P[0]], [.06, .08]), .05)
    return v.mesh()


def wand_stone(vox=.026):
    v = Clay((-.95, .95), (-.95, .95), (-.95, 1.45), vox)
    v.add(crystal(v, (0, 0, -.75), (0, 0, 1.35), .72, 6, .42, .3, .30))
    return v.mesh()


# ================================================================ what goes on a gun (../../../mounts.py says which way each stands)
_out = lambda p, to=(0, 0, 0), k=1.0: at(p, to, (0, 0, 90), scale=k)                                      # faces -y: now faces ahead


def firemace_collar(vox=.028):
    """Muzzle: half the Firemace's ball round the barrel's end, six short spouts blowing sideways, and the bore straight through it."""
    v = Clay((-.9, 3.5), (-1.95, 1.95), (-1.95, 1.95), vox)
    v.add(v.rodx(0, 0, .95, -.8, .5, .06))
    v.add(v.egg((1.30, 0, 0), (1.22, 1.30, 1.30)), .08)
    v.add(v.rodx(0, 0, 1.52, 1.14, 1.42, .06), .03)
    v.add(v.rodx(0, 0, .78, 1.8, 2.95, .06), .08)
    v.add(v.rodx(0, 0, .92, 2.95, 3.25, .07), .03)
    for k in range(6):
        a = 2 * math.pi * k / 6
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.28, 1.40 * c, 1.40 * s), (1.28, 1.88 * c, 1.88 * s)], [.13, .015]), .04)
        a += math.pi / 6
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.95, .80 * c, .80 * s), (2.32, 1.28 * c, 1.28 * s)], [.22, .17]), .05)
        v.cut(v.worm([(1.7, .4 * c, .4 * s), (2.45, 1.45 * c, 1.45 * s)], .095), .02)
    v.cut(v.rodx(0, 0, .50, -5, 9), .04)
    v.cut(v.rodx(0, 0, .74, -5, .15), .03)
    return v.mesh()


def firemace_rings():
    return join([at(bush([(-.62, .94), (-.62, 1.04), (-.40, 1.04), (-.40, .94)])), at(bush([(.12, .94), (.12, 1.04), (.30, 1.04), (.30, .94)])), balls([(1.28, 1.52 * math.cos(a), 1.52 * math.sin(a)) for a in np.arange(6) * math.pi / 3 + math.pi / 6], .10, 10)])


def whisper_mask(vox=.026):
    """Muzzle: the Shadowsphere, split round the barrel. The shot goes out through its open mouth and nobody hears whose it was."""
    v = Clay((-2.0, 2.0), (-2.9, .6), (-1.75, 2.2), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, -1.05, .22), (1.55, 1.45, 1.55)))
    v.add(v.rody(0, 0, .95, -.6, .5, .06), .10)
    v.add(w(C3((.08, -2.42, .78), (.50, -2.36, .98), (1.10, -1.86, 1.28)), np.linspace(.18, .10, 15)), .10)
    v.cut(e((.60, -2.38, .72), (.34, .36, .10), turn=26), .03)
    v.add(v.worm(C3((0, -2.44, .95), (0, -2.62, .62), (0, -2.52, .52)), [.12] * 14 + [.10]), .10)
    v.add(w(C3((.26, -2.40, .55), (.80, -2.10, .22), (.98, -1.92, -.42)), np.linspace(.10, .17, 15)), .10)
    t = np.linspace(0, 2 * math.pi, 40)
    v.add(v.worm(np.c_[.78 * np.cos(t), -2.28 + .20 * np.cos(t) ** 2, .74 * np.sin(t)], .17), .10)
    v.cut(v.egg((0, -2.75, 0), (.70, .75, .66)), .05)
    for k in range(3):
        v.cut(w(C3((.12, -2.44 + .10 * k, 1.12 + .20 * k), (.52, -2.28 + .12 * k, 1.28 + .18 * k), (1.12, -1.72 + .14 * k, 1.42 + .12 * k)), .034), .025)
        v.cut(w(C3((1.10 + .13 * k, -1.92 + .22 * k, .50), (1.24 + .10 * k, -1.72 + .22 * k, .0), (1.02 + .13 * k, -1.62 + .20 * k, -.72)), .034), .025)
    v.cut(v.rody(0, 0, .48, -9, 9), .03)
    v.cut(v.rody(0, 0, .74, -.15, 9), .03)
    for k in range(10):
        a = 2 * math.pi * (k + .5) / 10
        v.add(v.worm([(.72 * math.cos(a), -2.28, .68 * math.sin(a)), (.545 * math.cos(a), -2.42, .53 * math.sin(a))], [.12, .05]), .02)
    return _out(v.mesh())


def whisper_band():
    return bush([(-.45, .93), (-.45, 1.05), (.30, 1.05), (.30, .93)])


def talon_ring(vox=.022):
    """Sight: two dragon's claws on a gold foot, bent round until they nearly meet. What is between their points is what you hit (talon_bead)."""
    v = Clay((-1.7, 1.7), (-.95, .95), (-.02, .85), vox)
    v.add(v.box((-1.45, 1.45), (-.58, .58), (0, .26), .06))
    v.add(v.egg((0, 0, .25), (.62, .55, .40)), .10)
    for x in (-1.05, 1.05):
        v.add(v.egg((x, 0, .27), (.17, .17, .13)), .02)
        v.cut(v.box((x - .20, x + .20), (-.03, .03), (.34, .6)), .01)
    for s in (1, -1):
        v.add(v.worm([(0, s * .40, .30), (0, s * .72, .52)], [.26, .24]), .06)
    v.F = np.minimum(v.F, np.broadcast_to(v.Z, v.F.shape)).astype(np.float32)
    return v.mesh()


def talon_horns():
    return join([tube(*_horn([(0, s * .60, .42), (0, s * 1.12, 1.05), (0, s * 1.16, 1.85), (0, s * .72, 2.62), (0, s * .16, 2.86)], .26, .03), 20) for s in (1, -1)])


def talon_bead():
    v = Clay((-.35, .35), (-.35, .35), (.55, 2.1), .016)
    v.add(crystal(v, (0, 0, .62), (0, 0, 1.92), .17, 6, .5, 0, .2, .008))
    return v.mesh()


def side_torch():
    """Side: the serpent torch, clamped upright beside the barrel."""
    a = at(serpent_torch(.028), (0, 1.55, .2), (0, 0, 180), scale=.92)
    v = Clay((-.75, .75), (-.05, 1.75), (-1.6, .1), .026)
    v.add(v.box((-.62, .62), (0, .24), (-1.45, -.15), .06))
    v.add(v.box((-.24, .24), (.1, 1.30), (-1.0, -.55), .08), .06)
    v.add(v.meet(np.broadcast_to(.56 - np.hypot(v.X, v.Y - 1.28), v.F.shape), np.broadcast_to(.26 - np.abs(v.Z + .78), v.F.shape), .05), .05)
    for z in (-1.22, -.38):
        for x in (-.42, .42):
            v.add(v.egg((x, .25, z), (.10, .08, .10)), .01)
    return join([a, v.mesh()])


def side_flame():
    return at(torch_flame(), (0, 1.55, .2), scale=.92)


def ether_bow(vox=.030):
    """Under the barrel: a small ether crossbow, its limbs drawn back. The second trigger looses it."""
    v = Clay((-4.0, 4.6), (-1.0, 1.0), (-2.3, .02), vox)
    P = [(-3.6, -.55), (-3.2, -.30), (3.6, -.30), (4.1, -.55), (4.1, -1.15), (2.6, -1.45), (-1.4, -1.35), (-2.4, -1.75), (-3.3, -1.75), (-3.8, -1.1)]
    v.add(v.plate(spline(np.array(P), 6, closed=True), .52, .16))
    for x in (-1.6, 1.4):
        v.add(v.box((x - .42, x + .42), (-.42, .42), (-.6, 0), .05), .05)
    v.add(v.worm(C3((3.0, .0, -.95), (3.9, 0, -1.0), (4.3, 0, -.95)), .42), .10)
    v.cut(v.box((-2.6, 9), (-.15, .15), (-.60, -.18)), .03)                                            # the groove the bolt lies in, open at the front
    v.cut(v.box((-2.9, -2.5), (-.42, .42), (-.62, -.2)), .03)
    return v.mesh()


def ether_limbs():
    out = []
    for s in (1, -1):
        Q = spline(np.array([(3.55, s * .35, -.95), (3.75, s * 1.5, -.92), (3.05, s * 2.7, -.86), (1.75, s * 3.6, -.80), (1.45, s * 3.95, -.78)], float), 14)
        out.append(tube(Q, np.interp(np.linspace(0, 1, len(Q)), [0, .15, .9, 1], [.30, .27, .13, .17]), 16))
    return join(out)


def ether_iron():
    out = [tube(np.array([(1.5, s * 3.95, -.78), (-2.55, 0, -.42)]), .035, 8) for s in (1, -1)]
    out += [at(bush([(-.30, .34), (-.30, .46), (.30, .46), (.30, .34)], 'x', n=36), (3.68, s * .85, -.94), (0, 0, s * 84)) for s in (1, -1)]
    v = Clay((-3.2, -2.1), (-.5, .5), (-.75, .15), .024)
    v.add(v.box((-2.88, -2.52), (-.36, .36), (-.62, -.24), .05))
    v.add(v.worm([(-2.72, 0, -.3), (-2.95, 0, -.02)], [.12, .07]), .04)
    return join(out + [v.mesh()])


def ether_bolt():
    v = Clay((-2.6, 5.2), (-.35, .35), (-.72, -.10), .026)
    v.add(v.worm([(-2.5, 0, -.40), (4.3, 0, -.40)], .075))
    v.add(crystal(v, (3.7, 0, -.40), (5.1, 0, -.40), .19, 4, .55, .6, .2), .02)
    for s in (0, 1, 2):
        a = 2 * math.pi * s / 3 + math.pi / 6
        v.add(v.worm([(-2.4, 0, -.40), (-1.8, .16 * math.cos(a), -.40 + .16 * math.sin(a)), (-1.1, 0, -.40)], [.02, .05, .02]), .02)
    return join([v.mesh()] + [ball((3.55, s * 1.42, -.92), .33) for s in (1, -1)])


def holding_bag(vox=.034):
    """Magazine: the Bag of Holding, drawn up round the magazine's foot and buckled. There is more in it than there is room for."""
    v = Clay((-2.6, 2.6), (-1.9, 1.9), (-2.9, 1.2), vox)
    v.add(v.egg((0, 0, -1.25), (2.25, 1.50, 1.45)))
    v.add(v.box((-1.95, 1.95), (-1.25, 1.25), (-2.1, .1), .55), .35)
    v.add(v.box((-1.75, 1.75), (-1.02, 1.02), (-.6, .95), .22), .25)
    for k in range(22):                                                                               # gathered at its neck
        a = 2 * math.pi * k / 22
        c, s = math.cos(a), math.sin(a)
        v.cut(v.worm(C3((1.78 * c, 1.08 * s, .62), (1.92 * c, 1.16 * s, .12), (2.15 * c, 1.40 * s, -.55)), np.linspace(.09, .02, 15)), .06)
    v.add(np.broadcast_to(.13 - np.sqrt((np.hypot(v.X / 1.85, v.Y / 1.12) * 1.45 - 1.45) ** 2 + (v.Z - .92) ** 2), v.F.shape), .05)
    v.cut(v.box((-1.42, 1.42), (-.72, .72), (-.35, 9), .15), .06)                                      # the magazine goes in here
    for q in (((-1.4, -1.38, -1.1), (-.6, -1.62, -1.5), (.3, -1.62, -1.35)), ((.5, 1.62, -.9), (1.2, 1.40, -1.2), (1.7, 1.02, -1.0))):
        v.cut(v.worm(C3(*q), .035), .03)
    return v.mesh()


def holding_strap():
    q = [(2.02 * math.cos(a), 1.30 * math.sin(a), .26) for a in np.linspace(0, 2 * math.pi, 26)]
    out = [strap(np.array(q), .42, .13, (0, 0, 1), stitch=False)[0]]
    P = [(-.0, 1.34, .55), (0, 1.62, -.4), (0, 1.76, -1.2), (0, 1.52, -2.1), (0, .9, -2.62), (0, 0, -2.82), (0, -.9, -2.62), (0, -1.52, -2.1), (0, -1.76, -1.2), (0, -1.62, -.4), (0, -1.34, .55)]
    return join(out + [strap(np.array(P), .62, .14, (1, 0, 0), stitch=False)[0]])


def holding_buckle():
    return join([at(buckle(.66, .09), (0, s * 1.86, -1.15), (90, 0, 0) if s > 0 else (90, 0, 180), scale=.95) for s in (1, -1)] + [at(p, (0, s * 1.80, -.35)) for s in (1, -1) for p in [ball((0, 0, 0), .15, 12)]])


def hung_charm():
    """Charm: one of the little hanging skulls, on its rope, for no reason."""
    return at(hung_skull(.024), (0, -.05, -1.10), scale=.5)


def hung_charm_rope():
    return at(hung_rope(1.4), (0, -.05, -1.10), scale=.5)


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(hell_skull=(hell_skull, 'amber_skull', 0), winged_skull=(winged_skull, 'phoenix_gold', 0), phoenix_fan=(phoenix_fan, 'phoenix_gold', 0), claw_boss=(claw_boss, 'dragon_scale', 0), shadow_mask=(shadow_mask, 'shadow_jade', 0), chaos_ring=(chaos_ring, 'gauntlet_silver', 0),
             war_mask=(war_mask, 'gauntlet_silver', 0), mace_ball=(mace_ball, 'torch_iron', 0), wand_claw=(wand_claw, 'gauntlet_silver', 0), serpent_torch=(serpent_torch, 'torch_iron', 0), hourglass=(hourglass, 'bow_wood', 0), urn=(urn, 'shadow_jade', 0),
             tome=(tome, 'tome_hide', 0), flask=(flask, 'phoenix_gold', 0), hung_skull=(hung_skull, 'amber_skull', 0), pod=(pod, 'bow_wood', 0))
WITH = dict(hell_skull=[('hell_horns', hell_horns, 'claw_horn'), ('hell_eyes', hell_eyes, 'eye_fire')], phoenix_fan=[('phoenix_stone', phoenix_stone, 'eye_fire')], claw_boss=[('claw_rim', claw_rim, 'phoenix_gold'), ('claw_horns', claw_horns, 'claw_horn'), ('claw_eye', claw_eye, 'claw_storm')],
            chaos_ring=[('chaos_star', chaos_star, 'eye_fire')], war_mask=[('war_frame', war_frame, 'phoenix_gold'), ('war_eyes', war_eyes, 'eye_fire')], wand_claw=[('wand_stone', wand_stone, 'wand_crystal')], serpent_torch=[('torch_flame', torch_flame, 'torch_fire')],
            hourglass=[('hour_glass', hour_glass, 'claw_storm'), ('hour_rings', hour_rings, 'gauntlet_silver')], urn=[('urn_sign', urn_sign, 'phoenix_gold'), ('urn_bands', urn_bands, 'phoenix_gold')],
            tome=[('tome_pages', tome_pages, 'claw_horn'), ('tome_silver', tome_silver, 'gauntlet_silver'), ('tome_skull', tome_skull, 'gauntlet_silver'), ('tome_studs', tome_studs, 'eye_fire')], flask=[('flask_glass', flask_glass, 'quartz_violet')], hung_skull=[('hung_rope', hung_rope, 'hemp_cord')],
            pod=[('pod_blisters', pod_blisters, 'ether_green')])
ATTACH = dict(
    FiremaceCollar=dict(tag='Firemace Collar', place='muzzle', size=2, does=dict(kick=.75, spread=.85, long=3.2), parts=[('ball', firemace_collar, 'torch_iron', 0.0), ('rings', firemace_rings, 'phoenix_gold', 0.0)]),
    WhisperMask=dict(tag='Shadowsphere Mask', place='muzzle', size=2, does=dict(quiet=.75, long=2.6), parts=[('face', whisper_mask, 'shadow_jade', 0.0), ('band', whisper_band, 'phoenix_gold', 0.0)]),
    TalonSight=dict(tag='Talon Sight', place='top', size=1, does=dict(sight=(0, 0, 1.92)), parts=[('foot', talon_ring, 'phoenix_gold', 0.0), ('claws', talon_horns, 'claw_horn', 0.0), ('bead', talon_bead, 'ether_green', 0.0)]),
    SerpentTorch=dict(tag='Serpent Torch', place='side', size=1, does=dict(light=1), parts=[('snake', side_torch, 'torch_iron', 0.0), ('flame', side_flame, 'torch_fire', 0.0)]),
    EtherBow=dict(tag='Ethereal Underbow', place='under', size=2, does=dict(fires='CrossbowFX1', ammo='CrossbowAmmo', use=1, wait=30), parts=[('stock', ether_bow, 'bow_wood', 0.0), ('limbs', ether_limbs, 'bow_wood', 0.0), ('iron', ether_iron, 'gauntlet_silver', 0.0), ('bolt', ether_bolt, 'ether_green', 0.0)]),
    HoldingBag=dict(tag='Bag of Holding', place='magazine', size=2, does=dict(more=20), parts=[('bag', holding_bag, 'tome_hide', 0.0), ('strap', holding_strap, 'bow_wood', 0.0), ('buckle', holding_buckle, 'gauntlet_silver', 0.0)]),
    HungSkull=dict(tag='Hanging Skull', place='charm', size=1, does={}, parts=[('skull', hung_charm, 'amber_skull', 0.0), ('rope', hung_charm_rope, 'hemp_cord', 0.0)]))
