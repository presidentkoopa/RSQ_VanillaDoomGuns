"""The Unseen Evil's own fittings. Doom 64 is under it (../d64); this is what looks out: faces cut in granite, heads run together, an eye with nobody round it, cloth and candles somebody still tends.
Only the Unseen Evil's. In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.unseen import parts as P
ATTACH: what this mod puts on a gun, each standing as forge2/mounts.py says its place stands."""
import math

import numpy as np

from ...kit.bin import at, chain, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
L = np.linspace


def ball(c, r, n=26, flat=1.0):
    t = L(0, math.pi, n)
    v, f, b = turned([(-r * math.cos(a), r * math.sin(a)) for a in t], n=n * 2)
    return (v * (1, flat, 1) + np.asarray(c, float)).astype(np.float32), f, b


# ================================================================ the faces
def ram_lord(vox=.034):
    """The great face in the granite: a skullcap with a seam, horns curled right round like a ram's, a jaw that shuts from below (lord_eyes)."""
    v = Clay((-2.35, 2.35), (-1.75, .42), (-2.25, 2.25), vox)
    e, w = v.eggs, v.worms
    v.add(v.box((-2.1, 2.1), (-.10, .36), (-2.1, 2.1), .10))
    v.add(v.egg((0, .05, .55), (1.20, 1.10, 1.25)), .10)                                              # the cap
    v.add(v.worm(C3((0, -.60, 1.72), (0, -1.02, 1.20), (0, -1.14, .72)), L(.05, .13, 15)), .08)        # its seam
    v.add(v.egg((0, -.35, -.55), (1.02, .78, 1.10)), .14)
    v.add(w(C3((.06, -1.18, .34), (.50, -1.24, .52), (1.06, -.90, .84)), L(.24, .16, 15)), .12)        # brows, one hard V
    v.add(v.egg((0, -1.12, .02), (.30, .36, .40)), .12).add(e((.24, -1.10, -.14), (.18, .22, .15)), .08)          # a flat nose
    v.cut(e((.15, -1.40, -.18), (.08, .16, .07), turn=14), .02)
    v.cut(e((.55, -1.10, .22), (.34, .36, .15), turn=26), .05)
    v.add(w(C3((.44, -1.0, -.02), (.90, -.84, .06), (1.18, -.45, .44)), .17), .12)
    P = C3((.72, -.42, 1.32), (1.16, -.60, 1.72), (1.74, -.55, 1.52), (1.92, -.52, .94), (1.62, -.62, .52), (1.32, -.74, .74), (1.42, -.80, 1.06))
    t = L(0, 1, len(P))
    v.add(w(P, (.32 - .27 * t ** 1.3) * (1 + .09 * np.abs(np.sin(t * 13 * math.pi)))), .06)            # horns, ringed, curled in on themselves
    v.cut(v.egg((0, -1.25, -.72), (.72, .40, .27)), .06)                                               # mouth
    for x, l in ((.10, .30), (.30, .36), (.50, .28)):
        v.add(w([(x, -1.10 + x * .25, -.42), (x, -1.16 + x * .25, -.42 - l)], [.105, .03]), .03)
    v.add(w(C3((.02, -1.02, -1.12), (.42, -.96, -1.10), (.86, -.62, -.92)), .24), .12)                 # the lower jaw, out past the upper
    for x, l in ((.20, .28), (.42, .24)):
        v.add(w([(x, -1.16 + x * .22, -.98), (x, -1.20 + x * .22, -.98 + l)], [.10, .03]), .03)
    v.add(w(C3((.78, -.86, -1.05), (.86, -1.10, -.62), (.76, -1.14, -.16)), L(.21, .03, 15)), .05)     # tusks
    v.add(v.egg((0, -.88, -1.42), (.40, .30, .24)), .12)
    for s in (.0, .30):
        v.cut(w(C3((.20, -1.22, .78 + s), (.55, -1.12, .92 + s), (.90, -.86, 1.12 + s * .7)), .028), .02)
    return v.mesh()


def lord_eyes():
    return join([ball((s * .55, -.84, .20), .16) for s in (1, -1)])


def shut_mouth(vox=.032):
    """The other one: long, bald, folded back over the skull, and cords where its mouth ought to open (mute_eyes)."""
    v = Clay((-1.65, 1.65), (-1.55, .45), (-2.45, 2.3), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .55), (1.18, 1.05, 1.52)))
    v.add(v.egg((0, .0, -.95), (.92, .82, 1.15)), .20)
    v.cut(v.box((-9, 9), (.36, 9), (-9, 9)), .05)
    v.add(w(C3((.05, -1.02, .06), (.44, -1.06, .24), (.96, -.62, .54)), L(.19, .13, 15)), .11)
    for k, x in enumerate((.0, .26, .52, .78)):                                                         # folds of its scalp
        v.add((v.worm if k == 0 else w)(C3((x * .5, -.98 + x * .12, .42 + x * .3), (x, -.86 + x * .20, 1.10 + x * .1), (x * 1.05, -.30, 1.86 - x * .25)), L(.09, .07, 15)), .07)
    v.add(v.worm(C3((0, -1.0, .10), (0, -1.16, -.22), (0, -1.08, -.42)), L(.10, .15, 15)), .08)
    v.cut(e((.09, -1.24, -.42), (.05, .12, .06)), .02)
    v.cut(e((.46, -.98, .02), (.30, .32, .13), turn=20), .05)
    v.add(w(C3((.34, -.86, -.22), (.78, -.66, -.20), (.98, -.28, .10)), .15), .11)
    v.cut(v.egg((0, -1.02, -1.02), (.64, .40, .42)), .07)
    for k in range(9):                                                                                  # and it is strung shut
        x = -.60 + k * .15
        y = -.86 + .55 * x * x
        v.add(v.worm(C3((x * 1.05, y + .05, -.50), (x * .96, y - .06, -.95), (x * .92, y + .02, -1.42)), [.075 if k % 2 else .10] * 14 + [.09]), .05)
    v.add(w(C3((.02, -.80, -1.62), (.46, -.70, -1.52), (.74, -.40, -1.14)), .17), .12)
    v.add(v.egg((0, -.70, -1.78), (.36, .28, .22)), .10)
    return v.mesh()


def mute_eyes():
    return join([ball((s * .46, -.76, .0), .15) for s in (1, -1)])


def nailed_mask(vox=.032):
    """A gargoyle's face taken down and nailed up again (D64_GSTONEFALL): thin, ears like blades, laughing (mask_nails)."""
    v = Clay((-2.1, 2.1), (-1.45, .35), (-2.2, 2.6), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .15), (.92, .80, 1.05))).add(v.egg((0, -.15, -.85), (.60, .62, .72)), .16)
    v.cut(v.box((-9, 9), (.24, 9), (-9, 9)), .04)
    for q in (0, 1):                                                                                    # its ears: two plates each, one inside the other
        v.add(w(C3((.66, -.05, .30 + .2 * q), (1.18 - .12 * q, -.12, .95), (1.62 - .30 * q, -.05, 1.75), (1.72 - .38 * q, .05, 2.48 - .5 * q)), L(.30 - .08 * q, .025, 22)), .08)
    v.cut(w(C3((.86, -.42, .62), (1.24, -.40, 1.24), (1.50, -.26, 1.90)), L(.12, .02, 15)), .04)
    v.add(v.worm(C3((0, -.45, 1.10), (0, -.72, 1.52), (0, -.52, 2.05)), L(.22, .03, 15)), .10)
    v.add(w(C3((.04, -.86, .36), (.38, -.92, .52), (.86, -.52, .96)), L(.17, .09, 15)), .09)
    v.add(v.worm(C3((0, -.78, .40), (0, -1.10, -.02), (0, -1.34, -.24)), L(.10, .16, 15)), .07)          # a hooked nose
    v.cut(e((.36, -.84, .20), (.24, .28, .13), turn=28), .04)
    v.add(w(C3((.22, -.86, -.12), (.56, -.70, .0), (.88, -.30, .28)), .14), .09)
    v.cut(v.egg((0, -.88, -.72), (.40, .40, .33)), .05)
    for x, l in ((.08, .17), (.21, .32), (.33, .16)):
        v.add(w([(x, -.80 + x * .25, -.44), (x, -.84 + x * .25, -.44 - l)], [.07, .015]), .02)
    for x in (.14, .28):
        v.add(w([(x, -.70 + x * .25, -1.02), (x, -.76 + x * .25, -.80)], [.065, .02]), .02)
    v.add(w(C3((.02, -.72, -1.30), (.30, -.62, -1.16), (.52, -.35, -.86)), .14), .09)
    v.add(v.worm(C3((0, -.68, -1.34), (0, -.72, -1.75), (.05, -.62, -2.10)), L(.18, .03, 15)), .08)      # a goat's chin
    v.add(w(C3((.50, -.25, -.70), (.82, -.20, -1.0), (.80, -.22, -1.40)), L(.12, .02, 15)), .06)
    return v.mesh()


def mask_nails():
    out = []
    for x, z in ((0, .92), (.62, -.30), (-.62, -.30)):
        y = -.72 if x == 0 else -.52
        out.append(at(turned([(-.42, 0), (-.42, .16), (-.34, .19), (-.27, .13), (-.24, .06), (.5, .05), (.5, 0)], axis='y', n=9), (x, y, z), turn=(8 * (1 if x >= 0 else -1), 0, 6 * x)))
    return join(out)


# ================================================================ the heads
def _head(v, c, k=1.0, turn=0.0, yaw=0.0, open_=.5):
    """A cooked head. turn: tipped sideways, yaw: looking aside; radians."""
    ct, st, cy, sy = math.cos(turn), math.sin(turn), math.cos(yaw), math.sin(yaw)

    def u(P):
        P = np.atleast_2d(np.asarray(P, float)) * k
        P = np.c_[P[:, 0] * cy - P[:, 1] * sy, P[:, 0] * sy + P[:, 1] * cy, P[:, 2]]
        return np.c_[P[:, 0] * ct - P[:, 2] * st, P[:, 1], P[:, 0] * st + P[:, 2] * ct] + np.asarray(c, float)
    T, Y = math.degrees(turn), math.degrees(yaw)
    E = lambda p, r: v.egg(u(p)[0], np.array(r) * k, turn=T, yaw=Y)
    W = lambda P, r: v.worm(u(P), np.asarray(r) * k)
    v.add(E((0, .10, .30), (.68, .80, .70)), .03 * k)
    v.add(E((0, -.30, -.28), (.46, .44, .56)), .12 * k)
    v.add(E((0, -.38, -.78 - .10 * open_), (.33, .28, .22)), .10 * k)
    for s in (1, -1):
        v.add(W([(s * .06, -.70, .18), (s * .32, -.68, .26), (s * .58, -.36, .14)], [.10, .11, .08]), .07 * k)
        v.add(W([(s * .24, -.60, -.14), (s * .46, -.46, -.12), (s * .60, -.10, .02)], [.09, .09, .06]), .07 * k)
        v.cut(E((s * .26, -.72, .03), (.17, .26, .13)), .04 * k)
        v.add(W([(s * .44, -.20, -.30), (s * .36, -.36, -.72)], [.07, .08]), .05 * k)
    v.cut(E((0, -.74, -.16), (.075, .16, .11)), .03 * k)
    v.cut(E((0, -.70, -.50 - .06 * open_), (.21, .28, .08 + .14 * open_)), .04 * k)
    for x in (-.13, -.04, .05, .14):
        v.add(W([(x, -.60, -.38), (x, -.61, -.38 - .09)], [.045, .03]), .012 * k)


def pole_heads(vox=.032):
    """Three of them on three iron spikes, the way they are left in its yards (pole_spikes)."""
    v = Clay((-2.0, 2.0), (-1.05, 1.0), (-2.45, 2.0), vox)
    _head(v, (0, 0, .85), 1.0, .06, .10, 1.0)
    _head(v, (-1.18, .05, -.30), .80, .20, .45, .3)
    _head(v, (1.18, .05, -.75), .80, -.16, -.40, .7)
    rng = np.random.default_rng(3)
    for c, k, n in (((0, 0, -.15), .28, 7), ((-1.18, 0, -1.05), .22, 5), ((1.18, 0, -1.50), .22, 4)):  # what hangs out of them
        for j in range(n):
            a = 2 * math.pi * j / n
            p = np.array([c[0] + k * math.cos(a), c[1] + k * math.sin(a), c[2] + .12])
            v.add(v.worm(C3(p, p + (0, 0, -.22), p + (rng.uniform(-.06, .06), 0, -rng.uniform(.35, .85))), L(.10, .025, 15)), .05)
    for j in range(11):                                                                                 # and what lies at the bottom
        a, r = rng.uniform(0, 6.28), rng.uniform(.2, 1.5)
        v.add(v.egg((r * math.cos(a), .42 * r * math.sin(a), -2.30), (rng.uniform(.25, .5), rng.uniform(.2, .34), rng.uniform(.10, .22))), .10)
    return v.mesh()


def pole_spikes():
    out = []
    for x, z in ((0, 1.98), (-1.18, .62), (1.18, .14)):
        out.append(tube([(x, .05, -2.30), (x, .05, z - .55), (x, .05, z - .5), (x, .05, z)], [.10, .085, .13, .008], 8))
    return join(out)


def head_spill(vox=.032):
    """What comes through its ceilings: three heads at the top, all of them running down into one hot point (spill_point is the same thing, burning)."""
    v = Clay((-1.9, 1.9), (-1.1, .9), (-2.6, 1.75), vox)
    _head(v, (0, -.05, .85), .86, 0, 0, .8)
    _head(v, (-1.0, .10, .55), .80, .22, -.35, .4)
    _head(v, (1.0, .10, .55), .80, -.22, .35, 1.0)
    rng = np.random.default_rng(5)
    for k in range(19):
        x = L(-1.45, 1.45, 19)[k]
        y = -.30 + .42 * abs(x) + rng.uniform(-.12, .12)
        end = -2.45 + 1.35 * (abs(x) / 1.45) ** .8 + rng.uniform(-.10, .30)
        P = C3((x, y, .20 - .18 * abs(x)), (x * .88 + rng.uniform(-.08, .08), y - .10, -.35), (x * .60 + rng.uniform(-.06, .06), y * .7, end * .62), (x * .36, .0, end))
        v.add(v.worm(P, np.interp(L(0, 1, len(P)), [0, .5, 1], [.24, .19, .02])), .10)
    v.add(v.egg((0, .15, -.35), (1.05, .42, .85)), .12)
    return v.mesh()


def crowd_block(vox=.036):
    """A brick of the wall the crowd is in: nine of them, no room, hair over everything."""
    rng = np.random.default_rng(12)
    v = Clay((-2.15, 2.15), (-1.05, .45), (-1.65, 1.65), vox)
    v.add(v.box((-1.95, 1.95), (-.05, .38), (-1.45, 1.45), .08))
    for x, z, k, t, y, o in ((-1.30, .72, .82, .30, .25, 1.0), (-.30, .82, .74, -.22, -.2, .4), (.62, .66, .86, .16, -.1, 1.0), (1.45, .86, .70, -.35, -.35, .6), (-1.52, -.55, .74, -.24, .35, .5), (-.72, -.52, .84, .12, .1, .9), (.22, -.62, .72, -.30, -.15, 1.0), (1.02, -.60, .82, .24, -.25, .3), (1.68, -.42, .62, -.10, -.4, .9)):
        _head(v, (x, .02 + rng.uniform(-.08, .10), z), k, t, y, o)
    for _ in range(20):
        p, a = np.array([rng.uniform(-1.8, 1.8), rng.uniform(-1.3, 1.3)]), rng.uniform(-.7, .7) + (math.pi if rng.random() < .5 else 0)
        P = [p]
        for k in range(4):
            a += rng.uniform(-.4, .4)
            P.append(P[-1] + .34 * np.array([math.cos(a), math.sin(a)]))
        P = np.array(P)
        v.add(v.worm(spline(np.c_[P[:, 0], -.34 - .22 * rng.random(5), P[:, 1]], 4), L(.075, .025, 17)), .05)
    v.F = v.meet(v.F, v.box((-1.98, 1.98), (-9, 9), (-1.48, 1.48)), .05).astype(np.float32)
    return v.mesh()


# ================================================================ things with no owner
def lone_eye(vox=.030):
    """An eye as big as a fist over three claws, dripping (the_eye, the_iris)."""
    v = Clay((-1.35, 1.35), (-1.35, 1.35), (-2.35, 1.4), vox)
    R = 1.12
    for k in range(9):                                                                                  # the lid it tore out of, hanging off the back and under
        a = 2 * math.pi * k / 9
        c, s = math.cos(a), math.sin(a)
        P = C3((.95 * c, .55 + .30 * s, .80 * s - .1), (.80 * c, .30, -.55 + .25 * s), (.42 * c, .10 + .25 * s, -1.02), (.24 * c + .08 * math.sin(k * 5), .10 * s, -1.35 - .55 * abs(math.sin(k * 2.1))))
        v.add(v.worm(P, np.interp(L(0, 1, len(P)), [0, .4, 1], [.20, .22, .03])), .10)
    v.add(v.egg((0, .55, -.10), (.92, .62, .92)), .10)
    v.add(v.egg((0, .10, -.80), (.60, .56, .40)), .12)
    for k in range(3):
        a = math.radians((90, 215, 325)[k])
        v.add(v.worm(C3((0, 0, -2.25), (.62 * math.cos(a), .45 * math.sin(a), -2.12), (.88 * math.cos(a), .62 * math.sin(a), -1.60), (.70 * math.cos(a), .50 * math.sin(a), -1.22)), L(.20, .025, 22)), .10)
    v.add(v.egg((0, 0, -2.22), (.58, .46, .16)), .10)
    v.cut(v.egg((0, 0, 0), (R, R, R)), .03)
    return v.mesh()


def the_eye():
    return ball((0, 0, 0), 1.10, 40)


def the_iris():
    v = Clay((-.55, .55), (-1.3, -.8), (-.7, .7), .024)
    v.add(v.meet(v.egg((0, 0, 0), (1.145,) * 3), v.rody(0, 0, .47, -2, 0)))
    t = L(0, 2 * math.pi, 27)[:-1]
    for a in t:
        v.cut(v.worm([(.17 * math.cos(a), -1.18, .30 * math.sin(a)), (.40 * math.cos(a + .05), -1.10, .42 * math.sin(a + .05))], .018), .01)
    v.cut(v.egg((0, -1.15, 0), (.115, .22, .28)), .02)
    return v.mesh()


def flying_frame(vox=.034):
    """A skin with a face in it, pulled tight on a square of iron by its corners: the thing its last wall throws (frame_eyes; frame_iron holds it)."""
    v = Clay((-2.1, 2.1), (-1.0, .30), (-2.1, 2.1), vox)
    e, w = v.eggs, v.worms
    x, z = v.x[:, None] / 1.75, v.z[None] / 1.75
    r2 = np.clip(1 - np.maximum(np.abs(x), np.abs(z)), 0, 1)
    pull = np.sin(22 * np.arctan2(z, x)) * .035 * np.clip(np.hypot(x, z) - .45, 0, 1)
    H = .06 + .30 * np.sqrt(r2) + pull
    v.add(v.meet(v.meet(np.broadcast_to((v.Y + np.float32(H)[:, None, :]), v.F.shape), np.broadcast_to(.08 - v.Y, v.F.shape)), v.box((-1.72, 1.72), (-9, 9), (-1.72, 1.72))))
    v.add(v.egg((0, -.28, .50), (.80, .34, .70)), .22).add(v.egg((0, -.28, -.55), (.56, .34, .62)), .20)
    v.add(w(C3((.05, -.62, .40), (.45, -.62, .56), (.92, -.42, .82)), L(.13, .09, 15)), .10)
    v.add(v.worm([(0, -.60, .45), (0, -.72, -.10)], [.08, .12]), .08)
    v.cut(e((.38, -.66, .22), (.24, .24, .13), turn=20), .04)
    v.add(w(C3((.25, -.58, -.10), (.62, -.46, -.02), (.95, -.34, .30)), .11), .10)
    v.cut(v.egg((0, -.62, -.66), (.50, .28, .20)), .05)
    for q in (.08, .24, .38):
        v.add(w([(q, -.54, -.48), (q, -.58, -.76)], [.06, .02]), .02).add(w([(q + .07, -.52, -.86), (q + .07, -.56, -.62)], [.055, .02]), .02)
    return v.mesh()


def frame_eyes():
    return join([ball((s * .38, -.50, .21), .11) for s in (1, -1)])


def frame_iron():
    out = []
    for s in (1, -1):
        for q in (1, -1):
            out.append(tube(C3((s * 1.30, -.42, q * 1.30), (s * 1.62, -.46, q * 1.62), (s * 1.95, -.12, q * 1.95), (s * 2.18, .12, q * 2.28)), L(.02, .17, 22), 10))
            out.append(tube(C3((s * 1.95, -.05, q * 1.95), (s * 2.22, -.05, q * 1.82), (s * 2.42, .0, q * 1.98)), L(.12, .02, 15), 10))
        out.append(tube(C3((s * 1.78, 0, -1.9), (s * 1.70, -.03, 0), (s * 1.78, 0, 1.9)), .15, 12))
        out.append(tube(C3((-1.9, 0, s * 1.78), (0, -.03, s * 1.70), (1.9, 0, s * 1.78)), .15, 12))
        out += [ball((s * 1.72, -.05, 0), .22), ball((0, -.05, s * 1.72), .22)]
    return join(out)


def hair_trunk(vox=.032):
    """The stump that thinks for it (BBRN): matted ropes twisted up a stalk, horns coming out where they like."""
    v = Clay((-1.75, 1.75), (-1.35, 1.35), (-2.5, 2.4), vox)
    v.add(v.worm(C3((0, 0, -2.2), (.10, 0, -1.2), (-.10, 0, 0), (.12, 0, 1.0), (.0, 0, 1.55)), np.interp(L(0, 1, 29), [0, .25, .6, .85, 1], [.62, .34, .62, .70, .46])))
    for k in range(17):                                                                                 # the ropes
        a = 2 * math.pi * k / 17
        q = L(0, 1, 26)
        th = a + 1.7 * q + .35 * math.sin(k * 3)
        r = np.interp(q, [0, .1, .30, .62, .85, 1], [1.35, .85, .42, .70, .74, .18])
        z = -2.38 + 4.35 * q
        P = np.c_[r * np.cos(th) + np.interp(q, [0, .5, 1], [0, -.05, .05]), r * np.sin(th) * .92, z]
        v.add(v.worm(P, np.interp(q, [0, .5, 1], [.19, .145, .08]) * (1 + .12 * np.sin(q * 30 + k))), .05)
    for k in range(9):                                                                                  # ends that hang loose
        a = 2 * math.pi * (k + .4) / 9
        z = .35 - .35 * (k % 3)
        p = np.array([.74 * math.cos(a), .70 * math.sin(a), z])
        v.add(v.worm(C3(p, p * (1.18, 1.18, 1) + (0, 0, -.40), p * (1.05, 1.05, 1) + (0, 0, -1.05 - .2 * (k % 2))), L(.12, .02, 15)), .04)
    return v.mesh()


def trunk_horns():
    out = []
    for P, r in ((((.35, -.30, 1.35), (.78, -.45, 1.55), (.95, -.42, 2.05), (.78, -.35, 2.45)), .24), (((-.50, -.42, .35), (-1.05, -.60, .32), (-1.50, -.55, .70), (-1.62, -.45, 1.20)), .24), (((.52, -.45, -.10), (1.02, -.62, -.18), (1.42, -.55, .16), (1.45, -.45, .58)), .21), (((-.15, -.62, 1.15), (-.30, -1.05, 1.28), (-.42, -1.15, 1.68)), .16)):
        P = C3(*P)
        t = L(0, 1, len(P))
        out.append(tube(P, np.maximum(.01, r * (1 - t ** 1.5)) * (1 + .08 * np.abs(np.sin(t * 22))), 16))
    return join(out)


def skull_hinge(vox=.030):
    """Off the secret door: a long iron strap that ends in a flared cross, a skull bolted over the pin (hinge_light: cold blue, in the cross)."""
    v = Clay((-2.7, 3.0), (-1.05, .35), (-1.35, 1.35), vox)
    v.add(v.plate(spline([(-1.4, .30), (.4, .24), (1.4, .17)], 8).tolist() + spline([(1.4, -.17), (.4, -.24), (-1.4, -.30)], 8).tolist(), .13, r=.05))
    for a in (0, 90, 180, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        f = lambda p, q: (1.75 + p * c - q * s, p * s + q * c)
        v.add(v.plate([f(.05, -.13), f(.42, -.10), f(.72, -.34), f(.88, -.06), f(1.02, 0), f(.88, .06), f(.72, .34), f(.42, .10), f(.05, .13)], .15, r=.05), .03)
    v.add(v.rody(1.75, 0, .42, -.28, .13, .06)).cut(v.rody(1.75, 0, .25, -9, -.16), .04)
    v.add(v.worm([(-1.75, .02, -1.2), (-1.75, .02, 1.2)], .27)).cut(v.box((-2.2, -1.3), (-9, 9), (.44, .50)), .02).cut(v.box((-2.2, -1.3), (-9, 9), (-.50, -.44)), .02)
    for z in (1.24, -1.24):
        v.add(v.egg((-1.75, .02, z), (.20, .20, .13)), .02)
    for x in (-.55, .15, .85):
        v.add(v.egg((x, -.13, 0), (.12, .11, .12)), .02)
    _head(v, (-1.75, -.42, .06), .62, 0, 0, .35)
    return v.mesh()


def hinge_light():
    return ball((1.75, -.17, 0), .22, flat=.55)


# ================================================================ what somebody still tends
def candle_tree():
    """Iron for three candles, on a foot like a tent (tree_candles, tree_flames)."""
    out = [turned([(-1.75, 0), (-1.75, .12), (-.2, .10), (-.15, .22), (.0, .24), (.05, .11), (.5, .10), (.55, .19), (.70, .19), (.75, .11), (1.15, .11), (1.20, .36), (1.28, .38), (1.32, .22), (1.32, 0)], axis='z', n=28)]
    for k in range(4):
        a = math.pi * (k / 2 + .25)
        c, s = math.cos(a), math.sin(a)
        P = C3((.04, 0, -1.30), (.30, 0, -1.80), (.48, 0, -2.30), (.85, 0, -2.62))
        out.append(tube(np.c_[P[:, 0] * c, P[:, 0] * s, P[:, 2]], L(.13, .075, 22), 8))
        out.append(tube([(.44 * c, .44 * s, -2.22), (.44 * -s, .44 * c, -2.22)], .05, 6))
    for s in (1, -1):
        out.append(tube(C3((0, 0, .60), (s * .42, 0, .72), (s * .72, 0, .28), (s * 1.12, 0, .12), (s * 1.42, 0, .42), (s * 1.40, 0, .80)), L(.105, .075, 36), 12))
        out.append(at(turned([(.70, 0), (.70, .09), (.78, .13), (.84, .34), (.92, .36), (.95, .20), (.95, 0)], axis='z', n=28), (s * 1.40, 0, 0)))
    return join(out)


def tree_candles(vox=.028):
    out = []
    for k, (x, z, h) in enumerate(((-1.40, .92, .85), (0, 1.28, 1.05), (1.40, .92, .70))):
        v = Clay((x - .45, x + .45), (-.42, .42), (z - .15, z + h + .2), vox)
        rng = np.random.default_rng(k)
        v.add(v.egg((x, 0, z), (.33, .33, .09)))
        v.add(v.worm([(x, 0, z), (x + .02, 0, z + h)], [.235, .20]), .06)
        for j in range(8):
            a = 2 * math.pi * j / 8 + k
            d = h * rng.uniform(.35, 1.0)
            v.add(v.worm([(x + .19 * math.cos(a), .19 * math.sin(a), z + h - .02), (x + .215 * math.cos(a), .215 * math.sin(a), z + h - d)], [.045, .075]), .04)
        v.cut(v.egg((x + .02, 0, z + h + .12), (.17, .17, .13)), .04)
        v.add(v.worm([(x, 0, z + h - .05), (x + .02, 0, z + h + .13)], .025))
        out.append(v.mesh())
    return join(out)


def tree_flames():
    return join([turned([(z + h + .06, 0), (z + h + .10, .05), (z + h + .20, .095), (z + h + .32, .070), (z + h + .52, .022), (z + h + .66, .003)], at=(x, 0, 0), axis='z', n=16) for x, z, h in ((-1.40, .92, .85), (0, 1.28, 1.05), (1.40, .92, .70))])


def wall_banner(vox=.030):
    """Cloth on a rod, hanging in three folds, chewed off at the bottom (banner_rod)."""
    rng = np.random.default_rng(6)
    P, x = [(-1.15, 1.85), (1.15, 1.85)], 1.15
    side = []
    z0 = -1.55
    while x > -1.15:
        side += [(x, z0 + rng.uniform(-.75, -.1)), (x - rng.uniform(.04, .12), z0 + rng.uniform(.15, .75))]
        x -= rng.uniform(.18, .36)
    P = [(-1.15, 1.85), (1.15, 1.85)] + [(1.15, -1.2)] + side + [(-1.15, -1.0)]
    v = Clay((-1.35, 1.35), (-.55, .45), (-2.45, 2.0), vox)
    d = v.side(P)
    X, Z = v.x[:, None], v.z[None]
    y = np.float32(-.02 + .16 * np.sin(X * 5.2 + .5 * np.sin(Z * 1.3)) * np.clip((1.9 - Z) / 1.6, 0, 1) + .10 * np.sin(Z * 1.9 + X))
    edge = np.clip(1 - np.abs(d - .19) / .06, 0, 1) + .7 * np.clip(1 - np.abs(d - .36) / .035, 0, 1)
    edge = edge * (Z > -1.15)
    th = np.float32(.045 + .045 * edge)
    v.add(v.meet(np.broadcast_to(th[:, None, :] - np.abs(v.Y - y[:, None, :]), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .015))
    for x in L(-1.0, 1.0, 5):
        v.add(v.rodx(0, 1.90, .17, x - .13, x + .13, .03), .02)
    v.cut(v.rodx(0, 1.90, .105, -9, 9), .01)
    return v.mesh()


def banner_rod():
    return join([tube([(-1.55, 0, 1.90), (1.55, 0, 1.90)], .095, 14), ball((-1.62, 0, 1.90), .17), ball((1.62, 0, 1.90), .17), tube([(-1.55, 0, 1.90), (0, .25, 2.55), (1.55, 0, 1.90)], .035, 8)])


def rib_drum(vox=.034):
    """A length of its pillars (COL1): a drum with a backbone let into the front, a lip of knots top and bottom."""
    v = Clay((-1.75, 1.75), (-1.75, 1.75), (-2.3, 2.3), vox)
    q = np.hypot(v.X, v.Y)
    prof = np.interp(v.z, [-2.2, -2.0, -1.55, -1.40, -1.30, 1.15, 1.25, 1.45, 1.75, 2.1, 2.2], [1.52, 1.62, 1.58, 1.34, 1.18, 1.18, 1.32, 1.24, 1.50, 1.66, 1.60]).astype(np.float32)
    v.add(v.meet(np.broadcast_to(prof[None, None] - q, v.F.shape), np.broadcast_to(2.2 - np.abs(v.Z), v.F.shape), .05))
    for k in range(18):
        a = 2 * math.pi * k / 18
        v.add(v.egg((1.52 * math.cos(a), 1.52 * math.sin(a), -1.78), (.24, .24, .30)), .05)
    for k in range(7):
        z = -1.02 + k * .33
        v.add(v.egg((0, -1.20, z), (.17, .17, .13)), .04)
        for s in (1, -1):
            v.add(v.worm(C3((s * .10, -1.24, z), (s * .50, -1.18, z + .16), (s * .92, -.84, z - .02), (s * 1.16, -.30, z - .22)), L(.105, .03, 22)), .05)
    v.add(v.worm([(0, -1.20, -1.2), (0, -1.20, 1.10)], .085), .04)
    for k in range(5):
        a = math.radians(-90 + (k - 2) * 40)
        v.add(v.egg((1.36 * math.cos(a), 1.36 * math.sin(a), 1.36), (.17, .17, .15)), .04)
    v.cut(v.meet(np.broadcast_to(.70 - q, v.F.shape), np.broadcast_to(9 - np.abs(v.Z), v.F.shape)), .05)
    return v.mesh()


def spire(vox=.034):
    """Stone that grew in its caves: one needle, a crown of thorns round its foot."""
    rng = np.random.default_rng(9)
    v = Clay((-2.0, 2.0), (-1.6, 1.6), (-2.2, 2.6), vox)
    v.add(v.worm(C3((0, 0, -2.0), (.06, 0, -.9), (-.08, 0, .5), (.04, 0, 2.55)), np.interp(L(0, 1, 22), [0, .3, .6, 1], [.95, .62, .30, .015])))
    for k in range(9):
        a = 2 * math.pi * k / 9 + .3
        r, h = (1.05, .9) if k % 2 else (1.30, 1.5)
        h *= rng.uniform(.75, 1.15)
        c, s = math.cos(a), math.sin(a) * .85
        v.add(v.worm(C3((.55 * c, .55 * s, -2.0), (r * .95 * c, r * .95 * s, -1.7), (r * 1.10 * c, r * 1.10 * s, -1.9 + h * .6), (r * 1.22 * c, r * 1.22 * s, -1.9 + h)), L(.42, .015, 22)), .12)
    for k in range(26):
        a, z = rng.uniform(0, 6.28), rng.uniform(-1.6, 1.2)
        R = np.interp(z, [-2, -.8, .5, 2.5], [.95, .62, .32, .02])
        v.add(v.egg((R * math.cos(a), R * math.sin(a), z), (.13, .13, .24)), .08)
    v.cut(v.box((-9, 9), (-9, 9), (-9, -2.05)), .04)
    return v.mesh()


def slime_shield(vox=.026):
    """The yellow sign, off its wall, screws and all."""
    b = Board((-1.95, 1.95), (-2.1, 2.1), 80)
    K.slime_sign(b, (0, 0), 1.9)
    b.raised = b.inlay.copy()
    b.cut[:] = 0
    return relief(b, K.shield((0, 0), 1.9), .16, .13, full=.05, rim=.12, vox=vox, round_=.05)


def shield_mark(vox=.026):
    """The black on it, a skin's thickness proud."""
    from scipy import ndimage as nd
    b = Board((-1.95, 1.95), (-2.1, 2.1), 80)
    K.slime_sign(b, (0, 0), 1.9)
    m = b.inlay > .5
    d = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) / b.k
    v = Vol((-1.95, 1.95), (-.45, .0), (-2.1, 2.1), vox)
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    D = nd.map_coordinates(d, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1).astype(np.float32)
    v.add(v.meet(np.broadcast_to(D[:, None, :], v.F.shape), np.broadcast_to(np.minimum(v.Y + .33, -.10 - v.Y), v.F.shape), .02))
    return v.mesh()


def gut_sleeve(long=5.0, r=1.05, seed=4, vox=.034):
    """Folds of gut wound round a bar, to be held (a grip, a pump). Its hole goes through: put a gun's bar in it. Along x."""
    v = Vol((-long / 2 - .25, long / 2 + .25), (-r - .45, r + .45), (-r - .45, r + .45), vox)
    k = 24
    a = K.folds((int((long + .8) * k), int(2 * math.pi * r * k)), .44 * k, seed, lean=.25)
    th = (np.arctan2(v.Z, v.Y) / (2 * math.pi)) % 1.0
    i = np.clip(((v.x + long / 2 + .4) * k).astype(int), 0, a.shape[0] - 1)
    j = np.clip((th[0] * a.shape[1]).astype(int), 0, a.shape[1] - 1)
    H = np.sqrt(np.clip((a - .22) / .62, 0, 1)) * .27
    h = H[i[:, None, None], j[None]].astype(np.float32)
    from scipy import ndimage as nd
    h = nd.gaussian_filter(h, 1.0)
    ends = np.float32(np.clip((long / 2 - np.abs(v.x)) / .35, 0, 1) ** .5 * .22 - .22)[:, None, None]
    v.add(v.meet(r + ends + h - np.hypot(v.Y, v.Z), np.broadcast_to(long / 2 - np.abs(v.X), v.F.shape), .05))
    v.cut(v.rodx(0, 0, r * .62, -9, 9), r=.04)
    return v.mesh()


# ================================================================ on a gun
def ember_mouth(vox=.036):
    """Three of the crowd run together round a barrel's end, faces out, jaws hanging open towards where it shoots; the bore comes out between their chins, right through."""
    v = Clay((-.1, 6.6), (-2.4, 2.4), (-2.4, 2.4), vox)
    r = np.interp(v.x, [0, .8, 1.0, 3.2, 6.0], [1.02, 1.02, 1.16, 1.10, .90]).astype(np.float32)[:, None, None]
    v.add(v.meet(np.broadcast_to(r - np.hypot(v.Y, v.Z), v.F.shape), np.broadcast_to(np.minimum(v.X, 6.0 - v.X), v.F.shape), .06))
    heads = []
    lean = math.radians(20)                                               # how far each looks ahead
    B = np.array([[0, 1, 0], [-math.sin(lean), 0, -math.cos(lean)], [-math.cos(lean), 0, math.sin(lean)]], float)          # where its own x, y, z go
    for k in range(3):
        a = 2 * math.pi * k / 3
        for j in range(5):                                                # the hair of each runs back into the collar, and strings of it lie between them
            q = a + (j - 2) * .20
            c, s = math.sin(q), math.cos(q)
            v.add(v.worm(C3((.85, 1.02 * c, 1.02 * s), (1.6, 1.42 * c, 1.42 * s), (2.7, 1.62 * c, 1.62 * s)), L(.09, .17, 15)), .08)
        for j in (-.18, 0, .18):
            q = a + math.pi / 3 + j
            c, s = math.sin(q), math.cos(q)
            v.add(v.worm(C3((1.0, 1.08 * c, 1.08 * s), (3.0, 1.30 * c, 1.30 * s), (4.6, 1.10 * c, 1.10 * s), (6.0, .96 * c, .96 * s)), np.interp(L(0, 1, 22), [0, .5, 1], [.10, .17, .05])), .08)
        u = Clay((-1.1, 1.1), (-1.25, 1.25), (-1.45, 1.35), vox)
        _head(u, (0, 0, 0), 1.22, 0, 0, 1.0)
        p, f, b = u.mesh()
        p = p @ B + (3.75, 0, 1.12)
        e = np.hypot(p[:, 1], p[:, 2])                                    # nothing of it may stand in the bore
        push = np.maximum(.86 / np.maximum(e, 1e-6), 1)
        p[:, 1:] *= push[:, None]
        heads.append(at((p.astype(np.float32), f, b), turn=(math.degrees(a), 0, 0)))
    v.cut(v.rodx(0, 0, .55, -9, 9), .05).cut(v.rodx(0, 0, .72, 5.6, 9), .06)
    return join([v.mesh()] + heads)


def peep_eye():
    """The lone eye as a sight: the pupil is a hole and you aim through it. A white ball, open front and back."""
    v = Clay((-1.5, 1.5), (-1.5, 1.5), (1.1, 4.0), .040)
    v.add(v.egg((0, 0, 2.55), (1.25,) * 3))
    v.cut(v.rodx(0, 2.55, .42, -9, 9), .10)
    v.cut(v.rodx(0, 2.55, .72, -9, -.62), .08)
    return v.mesh()


def peep_claws():
    v = Clay((-1.9, 1.9), (-1.6, 1.6), (-.1, 4.1), .042)
    v.add(v.box((-1.7, 1.7), (-.75, .75), (0, .55), .12))
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        v.add(v.worm(C3((.70 * c, .60 * s, .35), (1.35 * c, 1.05 * s, .95), (1.42 * c, 1.22 * s, 1.95), (.98 * c, 1.06 * s, 2.95)), L(.32, .035, 22)), .12)
    v.add(v.worm(C3((-.2, 0, .5), (0, 0, .9), (0, 0, 1.5)), L(.45, .30, 15)), .15)
    v.cut(v.egg((0, 0, 2.55), (1.22,) * 3), .03)
    v.cut(v.rodx(0, 2.55, .50, -9, 9), .03)
    for x in (-1.15, 1.15):
        v.cut(v.box((x - .20, x + .20), (-9, 9), (-9, .20)), .03)
    return v.mesh()


def peep_iris():
    """The ring of colour round the hole, front and back."""
    out = []
    for s in (1, -1):
        v = Clay((min(s * .4, s * 1.4), max(s * .4, s * 1.4)), (-.8, .8), (1.75, 3.35), .032)
        v.add(v.meet(v.egg((0, 0, 2.55), (1.29,) * 3), v.rodx(0, 2.55, .78, -9, 9)))
        v.cut(v.egg((0, 0, 2.55), (1.18,) * 3), .01).cut(v.rodx(0, 2.55, .46 if s > 0 else .70, -9, 9), .02)
        out.append(v.mesh())
    return join(out)


def side_candles():
    """The candle tree cut down to a wall arm: three on the gun's left."""
    out = [at(turned([(0, 0), (0, .95), (.18, .95), (.28, .60), (.45, .42), (.60, .30), (.60, 0)], axis='y', n=36), (0, 0, 0))]
    for k, x in enumerate((-1.55, 0, 1.55)):
        P = C3((0, .45, 0), (x * .5, 1.10, -.35), (x * .95, 1.75, -.30), (x, 2.05, .25), (x, 2.05, .70))
        out.append(tube(P, L(.15, .10, len(P)), 12))
        out.append(at(turned([(.62, 0), (.62, .12), (.72, .20), (.80, .46), (.90, .50), (.94, .28), (.94, 0)], axis='z', n=30), (x, 2.05, 0)))
    for a in range(4):
        q = math.radians(45 + 90 * a)
        out.append(ball((.70 * math.cos(q), .20, .70 * math.sin(q)), .11))
    return join(out)


def arm_candles():
    out = []
    for x, k, d in ((-1.55, 0, .02), (0, 1, .02), (1.55, 2, .02)):
        c = tree_candles(.034)
        n = len(c[0])
        x0 = (-1.40, 0, 1.40)[k]
        m = np.abs(c[0][:, 0] - x0) < .5
        keep = m[c[1]].all(1)
        idx = np.cumsum(m) - 1
        v = c[0][m] - (x0, 0, (.92, 1.28, .92)[k]) + (x, 2.05, .94)
        out.append((v.astype(np.float32), idx[c[1][keep]].astype(np.int32), c[2][m]))
    return join(out)


def arm_flames():
    return join([turned([(h + .06, 0), (h + .10, .06), (h + .20, .11), (h + .34, .080), (h + .58, .024), (h + .74, .003)], at=(x, 2.05, .94), axis='z', n=16) for x, h in ((-1.55, .85), (0, 1.05), (1.55, .70))])


def frame_thrower():
    """A small one of the flying frames in a yoke, looking ahead: alt fire makes it do what the wall does."""
    v = Vol((-3.6, 1.6), (-1.75, 1.75), (-3.9, .1), .05)
    v.add(v.box((-3.2, .8), (-.60, .60), (-.62, 0), .10))
    v.add(v.plate([(-3.0, -.4), (-1.2, -.4), (.4, -1.2), (.4, -2.6), (-1.4, -2.9), (-3.0, -2.0)], .42, r=.12), r=.10)
    for s in (1, -1):
        v.add(v.capsule((-1.0, 0, -.45), (.2, s * 1.40, -1.10), .22), r=.10).add(v.capsule((.2, s * 1.40, -1.10), (.95, s * 1.45, -2.05), .20), r=.06)
    for x in (-2.5, -2.0, -1.5):
        v.cut(v.capsule((x, -2, -1.2), (x + .5, -2, -2.1), .0)), v.cut(v.box((x - .08, x + .08), (-9, 9), (-2.0, -1.0)), r=.03)
    return v.mesh()


def _ahead(p):
    return at(p, (.95, 0, -2.10), turn=(0, 0, 90), scale=.74)


def spire_blade(vox=.045):
    """The needle, on its side: a bayonet of cave stone with its crown of thorns round the ring."""
    a = at(spire(vox), (4.2, 0, -1.55), turn=(0, 90, 0), scale=1.0)
    v, f, b = a
    k = np.interp(v[:, 0], [2.0, 6.9], [1.0, 1.0])
    v = v.copy()
    v[:, 0] = np.where(v[:, 0] > 3.2, 3.2 + (v[:, 0] - 3.2) * 2.1, v[:, 0])          # the needle, drawn out
    v[:, 1:] = (v[:, 1:] - (0, -1.55)) * .78 + (0, -1.55)
    return v.astype(np.float32), f, b


def spire_ring():
    v = Vol((-1.2, 3.1), (-1.3, 1.3), (-2.9, .1), .045)
    v.add(v.rodx(0, -1.55, 1.05, .4, 2.6, .10)).add(v.box((-.9, 2.3), (-.60, .60), (-1.0, 0), .10), r=.10)
    for x in (.8, 1.2, 1.6, 2.0):
        v.cut(v.meet(v.rodx(0, -1.55, 9, x - .07, x + .07), np.broadcast_to(np.minimum(np.hypot(v.Y, v.Z + 1.55) - .95, -1.0 - v.Z), v.F.shape)), r=.02)
    return v.mesh()


def lord_butt():
    """The great face on the butt of a stock, looking back over your shoulder. It takes the kick."""
    return at(ram_lord(.040), (-1.25, 0, 0), turn=(0, 0, -90), scale=1.05)


def lord_butt_eyes():
    return at(lord_eyes(), (-1.25, 0, 0), turn=(0, 0, -90), scale=1.05)


def butt_block():
    v = Vol((-1.0, .1), (-2.0, 2.0), (-2.1, 2.1), .05)
    v.add(v.box((-.88, 0), (-1.6, 1.6), (-1.75, 1.75), .14))
    for z in (-1.35, 1.35):
        for y in (-1.2, 1.2):
            v.cut(v.rodx(y, z, .22, -.9, -.6), r=.03)
    return v.mesh()


def hung_banner():
    return at(wall_banner(.034), (0, 0, -2.55), scale=.80)


def hung_rod():
    return join([at(banner_rod(), (0, 0, -2.55), scale=.80), tube([(.20 * math.sin(a), 0, -.20 + .20 * math.cos(a)) for a in L(0, 2 * math.pi, 30, endpoint=False)], .045, 8, close=True), chain([(0, .12, -.36), (0, .16, -.62)], .30, .035)])


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(ram_lord=(ram_lord, 'face_granite', 0), shut_mouth=(shut_mouth, 'face_granite', 0), nailed_mask=(nailed_mask, 'war_granite', 0), pole_heads=(pole_heads, 'scorched_head', 0), head_spill=(head_spill, 'ember_flesh', 0), crowd_block=(crowd_block, 'scorched_head', 0),
             lone_eye=(lone_eye, 'scorched_head', 0), flying_frame=(flying_frame, 'gut_tan', 0), hair_trunk=(hair_trunk, 'scorched_head', 0), skull_hinge=(skull_hinge, 'swamp_iron', 0), candle_tree=(candle_tree, 'swamp_iron', 0), wall_banner=(wall_banner, 'red_banner', 0), rib_drum=(rib_drum, 'swamp_iron', 0),
             spire=(spire, 'face_granite', 0), slime_shield=(slime_shield, 'warning_yellow', 0), gut_sleeve=(gut_sleeve, 'ember_flesh', 0))
WITH = dict(ram_lord=[('lord_eyes', lord_eyes, 'coal_red')], shut_mouth=[('mute_eyes', mute_eyes, 'coal_red')], nailed_mask=[('mask_nails', mask_nails, 'swamp_iron')], pole_heads=[('pole_spikes', pole_spikes, 'swamp_iron')], lone_eye=[('the_eye', the_eye, 'wet_eye'), ('the_iris', the_iris, 'swamp_iron')],
            flying_frame=[('frame_eyes', frame_eyes, 'coal_red'), ('frame_iron', frame_iron, 'swamp_iron')], skull_hinge=[('hinge_light', hinge_light, 'cold_light')], hair_trunk=[('trunk_horns', trunk_horns, 'tallow')], candle_tree=[('tree_candles', tree_candles, 'tallow'), ('tree_flames', tree_flames, 'candle_flame')], slime_shield=[('shield_mark', shield_mark, 'swamp_iron')], wall_banner=[('banner_rod', banner_rod, 'swamp_iron')])

ATTACH = dict(
    mouth=dict(tag='Ember Mouth', place='muzzle', size=2, does=dict(hurt=1.15, spread=1.2, long=6.0), parts=[('heads', ember_mouth, 'ember_flesh', 0)]),
    eye=dict(tag='Unseen Eye', place='top', size=2, does=dict(sight=(0, 0, 2.55)), parts=[('ball', peep_eye, 'wet_eye', 0), ('iris', peep_iris, 'coal_red', 0), ('claws', peep_claws, 'scorched_head', 0)]),
    candles=dict(tag='Three Candles', place='side', size=2, does=dict(light=1), parts=[('arm', side_candles, 'swamp_iron', 0), ('wax', arm_candles, 'tallow', 0), ('fire', arm_flames, 'candle_flame', 0)]),
    frame=dict(tag='Flying Frame', place='under', size=3, does=dict(fires='D64_IconOfSinBall', ammo='RocketAmmo', use=1, wait=50), parts=[('yoke', frame_thrower, 'fence_board', 0), ('skin', lambda: _ahead(flying_frame(.042)), 'gut_tan', 0), ('iron', lambda: _ahead(frame_iron()), 'swamp_iron', 0), ('eyes', lambda: _ahead(frame_eyes()), 'coal_red', 0)]),
    spire=dict(tag='Cave Needle', place='under', size=2, does=dict(blade=45), parts=[('stone', spire_blade, 'face_granite', 0), ('ring', spire_ring, 'swamp_iron', 0)]),
    lord=dict(tag='Granite Butt', place='stock', size=3, does=dict(kick=.7), parts=[('face', lord_butt, 'face_granite', 0), ('eyes', lord_butt_eyes, 'coal_red', 0), ('block', butt_block, 'fence_board', 0)]),
    rag=dict(tag='Little Banner', place='charm', size=1, does={}, parts=[('cloth', hung_banner, 'blue_banner', 0), ('rod', hung_rod, 'swamp_iron', 0)]))
