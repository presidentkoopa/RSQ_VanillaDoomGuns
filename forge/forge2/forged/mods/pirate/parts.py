"""Pirate Doom's own fittings: what its guns, crates, bottles and bombs would be hung with. Only Pirate Doom's. In cm, facing -y, up +z, middle at 0;
the ATTACH ones stand the way mounts.py says, x to the muzzle.

    from forge2.forged.mods.pirate import parts as P
    P.jolly()  P.cask()  ...                each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)"""
import math

import numpy as np
from scipy import ndimage as nd

from ...kit.bin import at, tube
from ...kit.ornament import Board
from ...kit.solids import join, spline
from ..clay import Clay
from ..relief import relief, swell
from ..turning import Lathe, ball, rope
from . import carving as K

C3 = lambda *P, n=7: spline(np.asarray(P, float), n)
LIN = np.linspace


# ================================================================ the flag's own
def jolly(vox=.03):
    """The grin off the bomb: a skull set down on two crossed bones, a tooth short (gold_tooth), a kerchief on it (jolly_scarf) and a patch (jolly_patch)."""
    v = Clay((-2.35, 2.35), (-1.45, 1.35), (-2.35, 1.75), vox)
    e, w = v.eggs, v.worms
    for s in (1, -1):
        p, q = np.array((-2.0 * s, .30 + .22 * s, -1.95)), np.array((2.0 * s, .30 + .22 * s, -.85))
        v.add(v.worm([p, (p + q) / 2, q], [.24, .17, .24]))
        for b, d in ((p, -1), (q, 1)):
            for y in (1, -1):
                v.add(v.egg(b + np.array((d * s * .10, 0, y * .20)), (.25, .23, .24)), .10)
    v.add(v.egg((0, .10, .58), (1.12, 1.18, 1.06)))
    v.add(v.egg((0, -.45, .20), (.90, .62, .60)), .20)
    v.add(v.egg((0, -.50, -.62), (.66, .55, .52)), .16)
    v.add(w(C3((.10, -1.08, .22), (.44, -1.10, .36), (.86, -.82, .18)), .15), .14)                                 # brows, raised: it is pleased to see you
    v.add(w(C3((.46, -.98, -.36), (.80, -.76, -.30), (1.02, -.25, -.10), (1.05, .20, .05)), LIN(.19, .09, 22)), .10)
    v.cut(e((.45, -1.08, -.04), (.30, .55, .27), turn=-10), .05)
    v.cut(np.maximum(e((.09, -1.12, -.42), (.10, .42, .17), turn=20), v.egg((0, -1.14, -.32), (.07, .40, .14))), .03)
    v.cut(e((.86, -.60, -.75), (.20, .40, .24)), .08)
    v.add(v.egg((0, -.52, -1.15), (.60, .56, .36)), .10)                                                           # the jaw, shut in a grin that goes up at its ends
    v.add(w(C3((.0, -1.06, -1.32), (.40, -.92, -1.26), (.74, -.42, -.95), (.90, -.05, -.45)), .15), .10)
    v.cut(w(C3((0, -1.13, -.90), (.30, -1.08, -.87), (.58, -.86, -.72), (.72, -.62, -.56)), .10), .04)
    for i in range(6):
        a = math.radians(7 + i * 14.5)
        x, y, z = .60 * math.sin(a), -.50 - .62 * math.cos(a), -.90 + .16 * math.sin(a) ** 2
        if i != 2:
            v.add(w([(x, y, z + .20), (x, y - .02, z + .02)], [.080, .072]), .02)
        else:                                                                                             # one of these is gold
            v.add(v.worm([(-x, y, z + .20), (-x, y - .02, z + .02)], [.080, .072]), .02)
        v.add(w([(x * .97, y + .03, z - .22), (x * .97, y, z - .04)], [.078, .066]), .02)
    return v.mesh()


def gold_tooth():
    a = math.radians(7 + 2 * 14.5)
    x, y, z = .60 * math.sin(a), -.52 - .62 * math.cos(a), -.90 + .16 * math.sin(a) ** 2
    v = Clay((x - .2, x + .2), (y - .2, y + .2), (z - .15, z + .35), .014)
    v.add(v.worm([(x, y, z + .20), (x, y - .02, z)], [.095, .088]))
    return v.mesh()


def jolly_scarf(vox=.028):
    """A kerchief tied over the dome: hem, creases, the knot behind his left ear and its two tails."""
    v = Clay((-1.35, 2.35), (-1.35, 1.6), (-.35, 1.85), vox)
    x, y, z = v.X, v.Y, v.Z
    a = np.arctan2(x, -y)
    fold = .030 * np.sin(a * 9 + z * 3.5) + .020 * np.sin(a * 17 - z * 6)
    v.add(v.egg((0, .10, .60), (1.25, 1.31, 1.17)) + np.broadcast_to(fold.astype(np.float32), v.F.shape) * .8)
    v.cut(v.egg((0, .10, .56), (1.12, 1.18, 1.05)))
    edge = .62 - .10 * np.cos(a) - .13 * (1 - np.cos(a - 2.2)) / 2
    v.cut(np.broadcast_to(np.float32(edge) - z, v.F.shape), .05)
    for d in (.0, .22):                                                                                    # the band it is rolled into at its hem
        t = LIN(0, 2 * math.pi, 60)
        P = np.c_[(1.22 - d * .10) * np.sin(t), .10 - (1.28 - d * .10) * np.cos(t), .68 - .10 * np.cos(t) - .13 * (1 - np.cos(t - 2.2)) / 2 + d]
        v.add(v.worm(P, .125 if not d else .10), .05)
    k = np.array((1.24, .16, .66))
    v.add(v.egg(k, (.26, .30, .24)), .06)
    for q, r in ((((.10, .05, -.02), (.42, .25, -.10), (.70, .15, -.42), (.95, .30, -.62)), (.10, .20, .24, .06)), (((.10, .0, .06), (.45, .10, .20), (.80, .25, .10), (1.05, .20, .24)), (.10, .18, .20, .05))):
        P = C3(*[k + np.array(p) for p in q], n=8)
        R = np.interp(LIN(0, 1, len(P)), LIN(0, 1, 4), r)
        b = v.worm(P, R)
        v.add(b, .05)
    return v.mesh()


def jolly_patch(vox=.026):
    v = Clay((-1.4, 1.4), (-1.55, 1.5), (-.6, 1.0), vox)
    d = v.side(K.C((-.80, .10), (-.70, .26), (-.42, .32), (-.14, .22), (-.12, -.04), (-.36, -.34), (-.62, -.26)))
    y0 = -1.12 + .42 * np.clip((v.x[:, None] + .42) / -.5, -.55, 1) ** 2 * (v.x[:, None] < -.2) - .10 * np.clip(d / .2, 0, 1)
    v.add(v.meet(np.broadcast_to(.055 - np.abs(v.Y - np.float32(y0)[:, None, :]), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .04))
    P = C3((-1.24, .30, .12), (-1.10, -.45, .18), (-.72, -.98, .24), (-.14, -1.22, .28), (.30, -1.20, .42), (.80, -.95, .56), (1.12, -.40, .66), (1.18, .1, .70))
    for s in (-.05, .05):
        v.add(v.worm(P + (0, 0, s), .055), .03)
    return v.mesh()


# ================================================================ guns' own ironwork
def culverin(long=6.4, r=.95, vox=.028):
    """A little ship's gun: swelled breech, five rings, trunnions, a button at the back, a vent, and a bore that goes down to its chamber. Along x."""
    L = long
    P = [(-L / 2 - .62, 0), (-L / 2 - .60, .22), (-L / 2 - .42, .32), (-L / 2 - .22, .26), (-L / 2 - .12, .16), (-L / 2, .20), (-L / 2 + .06, r * .80), (-L / 2 + .20, r * 1.10), (-L / 2 + .42, r * 1.10), (-L / 2 + .46, r)]
    for t in (.24, .44, .58, .80):
        x, q = -L / 2 + L * t, r * (1 - .30 * t)
        P += [(x - .15, q), (x - .13, q + .10), (x - .05, q + .15), (x + .05, q + .15), (x + .13, q + .10), (x + .15, q - .01)]
    P += [(L / 2 - .62, r * .68), (L / 2 - .30, r * .82), (L / 2 - .16, r * .98), (L / 2 - .04, r * .98), (L / 2, r * .90), (L / 2, r * .50), (-L / 2 + 1.1, r * .46), (-L / 2 + .95, r * .30), (-L / 2 + .95, 0)]
    v = Lathe((-L / 2 - .7, L / 2 + .1), (-r * 1.9, r * 1.9), (-r * 1.3, r * 1.45), vox)
    v.add(v.spin(P))
    x = -L / 2 + L * .50
    v.add(v.rody(x, -.10 * r, r * .26, -r * 1.75, r * 1.75, .05), .06)
    v.cut(v.rodx(0, 0, r * .47, -L / 2 + 1.0, L, 0))
    v.add(v.box((-L / 2 + .55, -L / 2 + 1.15), (-.20, .20), (r * .8, r * 1.12), .05), .05).cut(v.capsule((-L / 2 + .85, 0, r * .3), (-L / 2 + .85, 0, r * 2), .07), .03)
    return v.mesh()


def cock(vox=.022):
    """A flintlock's hammer: a swan's neck, two jaws with a stone between them (flint, in its scrap of leather), and the screw that holds it."""
    v = Clay((-1.5, 2.2), (-.75, .75), (-1.7, 2.3), vox)
    neck = K.S((-.02, -1.05), (-.42, -.55), (-.52, .10), (-.05, .62), (.20, .92))
    v.add(v.plate(neck, .22, .08, width=np.interp(LIN(0, 1, len(neck)), [0, .25, .7, 1], [.95, .58, .44, .52])))
    v.add(v.rody(0, -1.12, .56, -.27, .27, .08), .06)
    v.cut(v.box((-.17, .17), (-1, 1), (-1.29, -.95)), .02)
    v.add(v.plate(K.S((-.42, .40), (-.98, .55), (-1.18, .98), (-.92, 1.22), (-.70, 1.06), (-.86, .90)), .15, .06, width=np.interp(LIN(0, 1, 51), [0, .8, 1], [.36, .20, .12])), .05)      # the thumb's curl
    v.add(v.plate([(-.18, .78), (1.28, .92), (1.42, 1.04), (1.28, 1.18), (-.20, 1.14)], .40, .08), .05)
    v.add(v.plate([(-.16, 1.62), (1.24, 1.52), (1.40, 1.64), (1.24, 1.82), (.2, 1.96), (-.10, 1.90)], .40, .08))
    v.add(v.capsule((.18, 0, .9), (.18, 0, 1.9), .17)).add(v.egg((.18, 0, 2.08), (.24, .24, .17)), .03).cut(v.box((.0, .36), (-.045, .045), (2.10, 3)))
    for k in range(7):
        v.cut(v.capsule((.55 + k * .12, -.45, 1.17), (.55 + k * .12, .45, 1.17), .025))
    for s in (1, -1):
        v.cut(v.worm(C3((-.02, s * .24, -.62), (-.34, s * .24, -.20), (-.34, s * .24, .20), (.0, s * .24, .55)), .035), .02)
    return v.mesh()


def flint(vox=.022):
    v = Clay((.2, 2.2), (-.6, .6), (1.0, 1.75), vox)
    v.add(v.meet(v.plate([(.42, 1.20), (1.50, 1.20), (2.05, 1.36), (1.55, 1.50), (.42, 1.50)], .40, .02), v.F * 0 + 9))
    rng = np.random.default_rng(3)
    for _ in range(12):                                                                                   # knapped: scoops off its edge
        x, y, z = rng.uniform(1.45, 2.0), rng.uniform(-.40, .40), rng.choice([1.10, 1.62])
        v.cut(v.egg((x, y, z), (.24, .15, .19)), .01)
    return v.mesh()


def flint_leather(vox=.022):
    v = Clay((.2, 1.6), (-.62, .62), (1.05, 1.68), vox)
    v.add(v.box((.34, 1.38), (-.50, .50), (1.14, 1.57), .09)).cut(v.box((.46, 3), (-.52, .52), (1.21, 1.50), .03))
    v.cut(v.worm([(.9, -.5, 1.62), (1.2, 0, 1.60), (1.0, .5, 1.62)], .03))
    return v.mesh()


# ================================================================ what is in the hold
def cask(long=3.4, r=1.45, hole=0.0, staves=14, vox=.032, hoops=True):
    """A keg on its side: staves with tar between them, bellied, its heads let in. hole: a bore right through it. Along x."""
    L = long / 2
    prof = lambda x: r * (1 - .20 * (x / L) ** 2)
    X = LIN(-L, L, 24)
    P = [(-L, 0), *[(x, prof(x)) for x in X], (L, 0)]
    v = Lathe((-L - .1, L + .1), (-r * 1.1, r * 1.1), (-r * 1.1, r * 1.1), vox)
    v.add(v.spin(P))
    for s in (1, -1):
        v.cut(v.rodx(0, 0, r * .70, *sorted((s * (L - .22), s * (L + 1)))), .03)
    a = np.arctan2(v.Y, v.Z)
    R = np.hypot(v.Y, v.Z)
    q = np.abs(((a / (2 * math.pi) * staves) % 1) - .5) / staves * 2 * math.pi * R                         # how far round from a seam
    seam = np.minimum(.030 - np.abs(q - 0), R - (v.F.max() * 0 + r * .60))
    depth = np.broadcast_to(R - np.float32(prof(v.x) - .055)[:, None, None], v.F.shape)
    v.cut(v.meet(np.broadcast_to(seam.astype(np.float32), v.F.shape), depth), .02)
    for s in (1, -1):                                                                                     # the boards of its heads
        for k in range(-3, 4):
            v.cut(v.box((s * (L - .22) - .04, s * (L - .22) + .04), (k * r * .24 - .018, k * r * .24 + .018), (-r * .68, r * .68)))
    if hole:
        v.cut(v.rodx(0, 0, hole, -9, 9), .04)
    else:
        v.add(v.rody(0, 0, .30, -prof(0) - .16, 0, .06), .02)
    return v.mesh()


def cask_hoops(long=3.4, r=1.45, vox=.030):
    L = long / 2
    prof = lambda x: r * (1 - .20 * (x / L) ** 2)
    v = Lathe((-L - .1, L + .1), (-r * 1.15, r * 1.15), (-r * 1.15, r * 1.15), vox)
    for x, w in ((-.86 * L, .30), (-.46 * L, .26), (.46 * L, .26), (.86 * L, .30)):
        a, b = x - w / 2, x + w / 2
        v.add(v.spin([(a, prof(a) - .05), (a, prof(a) + .05), (b, prof(b) + .05), (b, prof(b) - .05)]))
        for t in (-.10, .10):                                                                             # where its ends lap: two rivets
            for g in (40, 220):
                q = math.radians(g + t * 60)
                v.add(v.egg((x, (prof(x) + .05) * math.sin(q), (prof(x) + .05) * math.cos(q)), (.075, .075, .075)), .02)
    return v.mesh()


def bottle(vox=.028):
    """Grog: a square-shouldered case bottle, thick in the foot, fat round the lip."""
    v = Lathe((-1.35, 1.35), (-1.0, 1.0), (-2.4, 2.5), vox)
    z = v.z
    k = np.interp(z, [-2.2, -2.05, .55, .95, 1.20], [.90, .98, 1.12, .92, .42]).astype(np.float32)
    x, y = np.abs(v.X) - k[None, None], np.abs(v.Y) - (k * .72)[None, None]
    c = .32
    box_ = c - np.hypot(np.maximum(x + c, 0), np.maximum(y + c, 0)) - np.minimum(np.maximum(x + c, y + c), 0) * 0
    inside = np.where((x + c < 0) & (y + c < 0), np.minimum(-x, -y), box_)
    v.add(v.meet(np.broadcast_to(inside.astype(np.float32), v.F.shape), np.broadcast_to(np.minimum(v.Z + 2.2, 1.22 - v.Z), v.F.shape), .12))
    v.add(v.spin([(.9, 0), (.9, .52), (1.15, .40), (1.45, .30), (2.05, .27), (2.07, .36), (2.14, .39), (2.26, .38), (2.30, .31), (2.30, 0)], 'z'), .12)
    v.cut(v.egg((0, 0, -2.42), (.62, .46, .40)), .06)
    return v.mesh()


def bottle_label():
    b = Board((-1.05, 1.05), (-1.25, 1.25), 150)
    K.label(b, (0, 0), 1.05)
    out = [*K.S((-.69, .99), (0, 1.09), (.69, .99)), *K.S((.76, .62), (.72, 0), (.58, -.72)), *K.S((.52, -.92), (0, -1.10), (-.52, -.92)), *K.S((-.58, -.72), (-.72, 0), (-.76, .62))]
    b.raised = b.inlay * .8
    return at(relief(b, out, .05, .05, full=.06, vox=.018, round_=.01), (0, -.76, -.72), (4, 0, 0))


def cork():
    v = Lathe((-.5, .5), (-.5, .5), (1.9, 2.8), .02)
    v.add(v.spin([(2.0, 0), (2.0, .27), (2.62, .33), (2.66, .28), (2.66, 0)], 'z'))
    return v.mesh()


def bottle_cord():
    """Spun yarn round its neck, tied, one end left long."""
    out = [rope(np.c_[.40 * np.cos(t), .40 * np.sin(t), 1.30 + .12 * i + .02 * t], .085, m=7) for i in range(3) for t in [LIN(0, 2 * math.pi * 1.02, 40)]]
    out.append(rope(C3((.05, -.42, 1.45), (.35, -.62, 1.25), (.55, -.76, .85), (.95, -.86, .30), (1.0, -.80, -.25)), .085, m=7))
    out.append(ball((1.0, -.80, -.32), .15, 12))
    return join(out)


def chest(vox=.034):
    """A sea chest with its lid up just far enough to see why: oak boards, a bowed lid (chest_iron binds it, chest_gold fills it)."""
    v = Clay((-2.1, 2.1), (-1.5, 1.5), (-1.5, 2.1), vox)
    v.add(v.box((-1.9, 1.9), (-1.25, 1.25), (-1.35, .20), .06)).cut(v.box((-1.70, 1.70), (-1.05, 1.05), (-1.1, 3), .03))
    for z in (-.82, -.32):
        v.cut(v.box((-9, 9), (-9, -1.215), (z - .025, z + .025)), .02), v.cut(v.box((-9, 9), (1.215, 9), (z - .025, z + .025)), .02)
        for s in (1, -1):
            v.cut(v.box(sorted((s * 1.865, s * 9)), (-9, 9), (z - .025, z + .025)), .02)
    return join([v.mesh(), _lid(_chest_lid(vox))])


def _lid(p):
    """The lid, turned up on its hinge."""
    v, f, b = p
    t, o = math.radians(-26), np.array([0, 1.25, .22])
    q = v - o
    return (np.c_[q[:, 0], q[:, 1] * math.cos(t) - q[:, 2] * math.sin(t), q[:, 1] * math.sin(t) + q[:, 2] * math.cos(t)] + o).astype(np.float32), f, b


def _chest_lid(vox):
    v = Clay((-2.1, 2.1), (-1.5, 1.5), (.1, 1.5), vox)
    q = np.hypot(v.Y, (v.Z - np.float32(-.10)) * 1.02)
    v.add(v.meet(np.broadcast_to(np.minimum(1.42 - q, v.Z - .24), v.F.shape), np.broadcast_to(np.minimum(1.9 - np.abs(v.X), 1.25 - np.abs(v.Y)), v.F.shape), .05))
    v.cut(v.meet(np.broadcast_to(1.22 - q, v.F.shape), np.broadcast_to(1.70 - np.abs(v.X), v.F.shape)))
    for a in (-52, -26, 0, 26, 52):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        v.cut(v.capsule((-3, 1.44 * s, -.10 + 1.41 * c), (3, 1.44 * s, -.10 + 1.41 * c), .035), .02)
    return v.mesh()


def chest_iron(vox=.034):
    v = Clay((-2.1, 2.1), (-1.6, 1.5), (-1.55, .5), vox)
    u = Clay((-2.1, 2.1), (-1.7, 1.5), (-.05, 1.6), vox)
    q = np.hypot(u.Y, (u.Z - np.float32(-.10)) * 1.02)
    skin = u.meet(np.broadcast_to(np.minimum(np.minimum(1.50 - q, q - 1.38), u.Z - .24), u.F.shape), np.broadcast_to(1.32 - np.abs(u.Y), u.F.shape))
    for x in (-1.72, -.72, .72, 1.72):
        v.add(v.box((x - .19, x + .19), (-1.32, 1.32), (-1.42, .20), .05))
        u.add(u.meet(skin, np.broadcast_to(.19 - np.abs(u.X - np.float32(x)), u.F.shape), .02))
        for z in (-1.15, -.58, -.05):
            v.add(v.egg((x, -1.33, z), (.10, .08, .10)), .02)
        for a in (-48, -16, 16, 48):
            s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
            u.add(u.egg((x, 1.50 * s, -.10 + 1.47 * c), (.10, .10, .10)), .02)
    v.cut(v.box((-1.87, 1.87), (-1.21, 1.21), (-1.33, 9))).cut(v.box((-9, 9), (-1.0, 1.0), (-1.14, .02)))
    v.add(v.box((-.36, .36), (-1.50, -1.22), (-.62, .12), .07)).cut(v.rody(0, -.16, .11, -9, -1.38)).cut(v.box((-.05, .05), (-9, -1.38), (-.44, -.16)))
    u.add(u.box((-.17, .17), (-1.42, -1.26), (-.02, .55), .05))
    return join([v.mesh(), _lid(u.mesh())])


def chest_gold():
    """Doubloons, heaped anyhow, a few of them over the side."""
    rng, one, out = np.random.default_rng(8), _coin(24), []
    for _ in range(120):
        x, y = rng.uniform(-1.45, 1.45), rng.uniform(-.92, .75)
        z = -.10 + .42 * (1 - (x / 1.7) ** 2) * (1 - (y / 1.3) ** 2) + rng.uniform(-.10, .10)
        out.append(at(one, (x, y, z), (90 + rng.normal(0, 26), rng.normal(0, 26), rng.uniform(0, 360)), scale=1.0))
    out += [at(one, (x, y, z), t) for x, y, z, t in ((-1.15, -1.22, .22, (66, 0, 10)), (-.95, -1.10, .34, (80, 20, 0)))]
    return join(out)


def _coin(n=40, r=.34, t=.055):
    """A small one, for heaps."""
    th = LIN(0, 2 * math.pi, n, endpoint=False)
    P = [(-t, 0), (-t, r * .52), (-t * .55, r * .60), (-t * .55, r * .80), (-t, r * .86), (-t, r * .97), (0, r), (t, r * .97), (t, r * .86), (t * .55, r * .80), (t * .55, r * .60), (t, r * .52), (t, 0)]
    v = np.array([(q * math.cos(a) * (1 + .02 * math.sin(5 * a)), y, q * math.sin(a)) for y, q in P for a in th], np.float32)
    i, k = np.arange(len(P) - 1)[:, None] * n, np.arange(n)[None]
    q = np.stack([i + k, i + (k + 1) % n, i + n + (k + 1) % n, i + n + k], -1).reshape(-1, 4)
    f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]).astype(np.int32)
    return v, f[:, ::-1].copy(), np.repeat([0, .2, .1, .1, .5, .7, .4, .7, .5, .1, .1, .2, 0], n).astype(np.float32)


def doubloon(r=1.6, hole=False, vox=.018):
    """One you can read: SEE NAPLES AND DRINK round the ship. hole: somebody shot it and wears it."""
    b = Board((-r * 1.05, r * 1.05), (-r * 1.05, r * 1.05), 110)
    K.coin(b, (0, 0), r)
    a = LIN(0, 2 * math.pi, 26, endpoint=False)
    R = r * (1 + np.random.default_rng(4).uniform(-.045, .02, 26))
    out = spline(np.c_[R * np.cos(a), R * np.sin(a)], 6, closed=True)
    p = relief(b, out, .16, .13, full=.12, vox=vox, round_=.04)
    if not hole:
        return p
    v = Clay((-r * 1.05, r * 1.05), (-.40, .14), (-r * 1.05, r * 1.05), vox)
    c = (0, r * .72)
    b.raised *= (np.hypot(*np.meshgrid(LIN(b.x0, b.x1, b.w), LIN(b.z0, b.z1, b.h) - c[1])) > r * .17)
    i = np.clip((v.x - b.x0) * b.k, 0, b.w - 1)
    j = np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    H = nd.map_coordinates(nd.gaussian_filter(swell(b.raised, b.k, .12) * .11, 1), [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y + (.16 + H[:, None, :]), -v.Y), v.F.shape), np.broadcast_to(v.side(out)[:, None, :], v.F.shape), .04))
    v.cut(v.rody(c[0], c[1], r * .11, -9, 9), .05)
    return v.mesh()


# ================================================================ off the deck
def wheel(vox=.034):
    """Her wheel: eight turned spokes with their handles out past the rim."""
    v = Lathe((-2.6, 2.6), (-.6, .5), (-2.6, 2.6), vox)
    v.add(v.spin([(-.20, 1.32), (-.24, 1.40), (-.24, 1.72), (-.20, 1.80), (.20, 1.80), (.24, 1.72), (.24, 1.40), (.20, 1.32)], 'y'))
    v.add(v.spin([(-.36, 0), (-.36, .40), (-.24, .56), (.24, .56), (.30, .40), (.30, 0)], 'y'))
    s = LIN(.3, 2.50, 45)
    R = np.interp(s, [.3, .62, .70, .78, .95, 1.15, 1.32, 1.80, 1.88, 1.96, 2.18, 2.40, 2.50], [.13, .13, .19, .12, .17, .15, .12, .12, .15, .10, .17, .15, .06])
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        v.add(v.worm(np.c_[s * math.cos(a), 0 * s, s * math.sin(a)], R), .03)
        a += math.pi / 8                                                                                  # its rim is eight pieces, pegged
        v.cut(v.meet(v.plate([(1.2 * math.cos(a), 1.2 * math.sin(a)), (1.95 * math.cos(a), 1.95 * math.sin(a))], 9, 0, width=.045), np.broadcast_to(np.abs(v.Y) - .20, v.F.shape)), .01)
    return v.mesh()


def wheel_brass(vox=.030):
    v = Lathe((-1.9, 1.9), (-.7, .5), (-1.9, 1.9), vox)
    v.add(v.spin([(-.29, 1.50), (-.29, 1.63), (-.20, 1.63), (-.20, 1.50)], 'y'))
    v.add(v.spin([(-.52, 0), (-.50, .16), (-.44, .24), (-.40, .36), (-.34, .38), (-.34, 0)], 'y'), .02)
    for k in range(16):
        a = 2 * math.pi * (k + .5) / 16
        v.add(v.egg((1.565 * math.cos(a), -.29, 1.565 * math.sin(a)), (.055, .05, .055)), .01)
    return v.mesh()


def anchor(vox=.032):
    """An anchor: iron shank and arms, flukes with a palm to each, its stock banded; anchor_rope is bent on to it and round it."""
    v = Clay((-2.1, 2.1), (-.85, .85), (-2.35, 2.35), vox)
    v.add(v.worm(C3((0, 0, 1.55), (0, 0, 0), (0, 0, -1.85)), LIN(.155, .22, 15)))
    A = C3((-1.62, 0, -.72), (-1.22, 0, -1.55), (0, 0, -2.02), (1.22, 0, -1.55), (1.62, 0, -.72))
    v.add(v.worm(A, np.interp(LIN(0, 1, len(A)), [0, .5, 1], [.10, .25, .10])), .10)
    for s in (1, -1):
        c = np.array((s * 1.42, 0, -1.10))
        d, n = np.array((s * .42, 0, .90)), np.array((-s * .90, 0, .42))
        X, Z = v.X - c[0], v.Z - c[2]
        a, b = X * d[0] + Z * d[2], X * n[0] + Z * n[2]                                                   # along the palm, and out of its face
        w = .46 * np.clip(1 - np.abs((a + .05) / .62), 0, 1) ** .55
        v.add(v.meet(np.broadcast_to(.055 - np.abs(b - .14 + .5 * v.Y ** 2 * .25), v.F.shape), v.meet(np.broadcast_to(w - np.abs(v.Y), v.F.shape), np.broadcast_to(.6 - np.abs(a + .05), v.F.shape), .02), .03), .06)
        v.add(v.worm([c + d * .30, c + d * .78], [.11, .02]), .03)
    v.add(v.worm([(-1.25, 0, 1.15), (0, 0, 1.15), (1.25, 0, 1.15)], [.13, .19, .13]), .03)
    for s in (1, -1):
        v.add(v.egg((s * 1.32, 0, 1.15), (.21, .21, .21)), .03)
    t = LIN(0, 2 * math.pi, 40)
    v.add(v.worm(np.c_[.32 * np.cos(t), 0 * t, 1.88 + .32 * np.sin(t)], .085), .03)
    return v.mesh()


def anchor_rope():
    P = C3((.02, -.35, 1.60), (.10, -.12, 1.90), (.30, .28, 2.14), (.62, .10, 1.62), (.66, -.30, .92), (.30, -.42, .35), (-.32, -.30, .02), (-.42, .22, -.25), (.20, .40, -.52), (.46, -.10, -.82), (-.05, -.42, -1.06), (-.62, -.30, -1.22), (-1.05, -.35, -1.90), n=10)
    return rope(P, .135, m=8)


def hook(vox=.028):
    """What came back instead of a hand: a steel hook out of a turned cup (hook_cup), ground to a point."""
    P = C3((0, 0, -.4), (0, 0, .55), (.30, 0, 1.15), (.95, 0, 1.62), (1.72, 0, 1.42), (2.02, 0, .72), (1.72, 0, .18), (1.30, 0, .12), n=10)
    v = Lathe((-.9, 2.4), (-.8, .8), (-.7, 2.0), vox)
    v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .3, .7, 1], [.25, .22, .17, .015])))
    v.add(v.spin([(-.50, 0), (-.50, .66), (-.34, .70), (-.22, .52), (-.02, .44), (.02, .36), (.10, .30), (.14, 0)], 'z'), .03)
    return v.mesh()


def hook_cup(vox=.030):
    v = Lathe((-1.2, 1.2), (-1.2, 1.2), (-2.5, -.3), vox)
    v.add(v.spin([(-.45, 0), (-.45, .72), (-.62, .84), (-1.10, .92), (-2.05, 1.06), (-2.10, 1.12), (-2.32, 1.12), (-2.36, 1.04), (-2.36, .84), (-1.30, .70), (-1.10, 0)], 'z'))
    for z in (-.80, -.92, -1.75, -1.87):
        v.cut(np.broadcast_to(np.minimum(.028 - np.abs(v.Z - z), np.hypot(v.X, v.Y) - np.interp(z, [-2.05, -1.1, -.62], [1.0, .86, .78])), v.F.shape), .02)
    return v.mesh()


def hook_studs():
    v = Lathe((-1.3, 1.3), (-1.3, 1.3), (-2.4, -.9), .026)
    v.add(v.spin([(-1.50, .92), (-1.50, 1.05), (-1.18, 1.00), (-1.18, .88)], 'z'))
    for k in range(10):
        a = 2 * math.pi * k / 10
        v.add(v.egg((1.03 * math.cos(a), 1.03 * math.sin(a), -1.34), (.10, .10, .10)), .02)
    return v.mesh()


def _side(f):
    """(Turned, so its wheel can be seen.)"""
    return lambda: at(f(), turn=(0, 0, -58))


def block(vox=.030):
    """A block off the rigging: an elm shell, its wheel (block_sheave), and the fall through it (block_rope)."""
    v = Lathe((-1.3, 1.3), (-.85, .85), (-1.9, 1.9), vox)
    v.add(v.egg((0, 0, 0), (1.12, .74, 1.62)))
    v.cut(v.box((-9, 9), (-.24, .24), (-1.16, 1.16), .10), .05)
    for s in (1, -1):
        v.cut(v.worm(C3((0, s * .80, 1.7), (0, s * .84, 0), (0, s * .80, -1.7)), .15), .05)
    v.add(v.rody(0, 0, .26, -.80, .80, .05), .03)
    return v.mesh()


def block_sheave():
    v = Lathe((-1.1, 1.1), (-.3, .3), (-1.1, 1.1), .026)
    v.add(v.spin([(-.19, .28), (-.19, .96), (-.13, .98), (0, .80), (.13, .98), (.19, .96), (.19, .28)], 'y'))
    for k in range(6):
        a = 2 * math.pi * k / 6
        v.cut(v.rody(.58 * math.cos(a), .58 * math.sin(a), .13, -9, 9), .03)
    return v.mesh()


def block_rope():
    a = LIN(0, math.pi, 30)
    P = np.vstack([[(1.0, 0, -2.6), (.98, 0, -1.6), (.96, 0, -.6)], np.c_[.95 * np.cos(a), 0 * a, .95 * np.sin(a)], [(-.96, 0, -.6), (-1.0, 0, -1.4), (-1.12, 0, -2.4)]])
    t = LIN(0, 2 * math.pi, 60)
    strop = np.c_[.0 * t, .80 * np.cos(t) * np.where(np.abs(np.sin(t)) > .97, .5, 1), 1.70 * np.sin(t)]
    eye = np.c_[.34 * np.cos(t), .10 + 0 * t, 2.10 + .34 * np.sin(t)]
    return join([rope(P, .17, m=8), rope(strop, .13, m=7), rope(eye, .12, m=7)] + [rope(np.c_[.17 * np.cos(q), .10 + .17 * np.sin(q), 1.72 + .05 * i + 0 * q], .055, m=6) for i in range(3) for q in [LIN(0, 2 * math.pi, 24)]])


def compass(vox=.028):
    """A boat's compass: a brass bowl hung in a ring, an ivory card cut with its points (compass_card), a needle that knows the way (compass_needle)."""
    v = Lathe((-2.0, 2.0), (-.85, .95), (-2.0, 2.0), vox)
    v.add(v.spin([(-.45, 1.42), (-.60, 1.40), (-.66, 1.30), (-.62, 1.18), (-.30, 1.14), (-.12, 1.14), (.30, .95), (.55, .5), (.62, 0), (.80, 0), (.74, .60), (.42, 1.18), (.0, 1.40)], 'y'))
    v.add(v.spin([(-.16, 1.66), (-.16, 1.86), (.16, 1.86), (.16, 1.66)], 'y'))
    for s in (1, -1):
        v.add(v.capsule((s * 1.35, 0, 0), (s * 1.75, 0, 0), .11), .03)
        v.add(v.capsule((0, 0, s * 1.80), (0, 0, s * 1.93), .13), .03)
    for k in range(24):
        a = 2 * math.pi * k / 24
        v.cut(v.capsule((1.42 * math.cos(a), -.64, 1.42 * math.sin(a)), (1.42 * math.cos(a), .10, 1.42 * math.sin(a)), .035), .015)
    return v.mesh()


def compass_card():
    b = Board((-1.2, 1.2), (-1.2, 1.2), 130)
    K.rose(b, (0, -.02), .98)
    b.cut *= 1.2
    p = relief(b, [(1.13 * math.cos(a), 1.13 * math.sin(a)) for a in LIN(0, 2 * math.pi, 80, endpoint=False)], .06, .05, full=.05, vox=.018, round_=.01)
    return at(p, (0, -.10, 0))


def compass_needle():
    v = Clay((-1.05, 1.05), (-.55, -.20), (-1.05, 1.05), .018)
    c, s = math.cos(math.radians(62)), math.sin(math.radians(62))
    u = lambda x, y: (x * c - y * s, x * s + y * c)
    v.add(v.plate([u(.95, 0), u(.0, .13), u(-.80, .05), u(-.95, .16), u(-.90, 0), u(-.95, -.16), u(-.80, -.05), u(0, -.13)], .035, .01, y=-.36))
    v.add(v.egg((0, -.38, 0), (.13, .12, .13)), .02)
    return v.mesh()


def fist(r=1.15):
    """A monkey's fist: three turns of three over a ball of lead, the end of a heaving line. A pommel, a grip's end, a thing to hit people with."""
    out, t = [], LIN(0, 2 * math.pi, 90, endpoint=False)
    for k in range(3):
        for i in (-1, 0, 1):
            o = i * r * .44
            q = math.sqrt(max(.01, (r * 1.02) ** 2 - o * o * .55)) * (1 + .055 * np.cos(4 * t + (0 if k != 1 else math.pi)) * (1 if k != 2 else -1))
            P = np.c_[q * np.cos(t), np.full_like(t, o) * .94, q * np.sin(t)]
            P = np.roll(P, k, axis=1)
            out.append(rope(np.vstack([P, P[:2]]), r * .225, m=8))
    out.append(rope(C3((.2, 0, r * .9), (.05, 0, r * 1.35), (0, .02, r * 1.75), (.10, 0, r * 2.3)), r * .22, m=8))
    for i in range(4):
        out.append(rope(np.c_[r * .31 * np.cos(t), r * .31 * np.sin(t), r * 1.32 + .13 * i + 0 * t], .075, m=6))
    return join(out)


def bomb(vox=.034):
    """A round bomb, the good kind: cast iron, a seam round it, the skull standing out of its front."""
    v = Lathe((-1.75, 1.75), (-1.95, 1.75), (-1.75, 2.3), vox)
    v.add(v.egg((0, 0, 0), (1.6, 1.6, 1.6)))
    v.add(v.spin([(1.35, 0), (1.35, .72), (1.58, .62), (1.62, .56), (1.90, .56), (1.96, .64), (2.08, .64), (2.12, .56), (2.12, .40), (1.80, .38), (1.80, 0)], 'z'), .08)
    b = Board((-1.4, 1.4), (-1.5, 1.4), 80)
    K.jolly(b, (-.06, .0), 1.15)
    h = nd.gaussian_filter(swell(b.raised, b.k, .22) * .15 - np.clip(b.cut, 0, 1) * .05, .9)
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    H = nd.map_coordinates(h, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)[:, None, :]
    d = np.sqrt(v.X ** 2 + v.Y ** 2 + v.Z ** 2)
    v.add(np.broadcast_to(np.where((v.Y < 0) & (H > .004), 1.6 + H - d, -9).astype(np.float32), v.F.shape))
    v.cut(v.worm(np.c_[1.6 * np.cos(q), .35 + 0 * q, 1.6 * np.sin(q)], .045) if (q := LIN(0, 2 * math.pi, 60)) is not None else 0, .02)
    return v.mesh()


def bomb_fuse():
    return rope(C3((0, 0, 1.75), (.02, 0, 2.3), (.22, -.10, 2.75), (.62, -.18, 2.98), (1.05, -.10, 2.90)), .13, m=8)


def bomb_spark():
    rng, c = np.random.default_rng(2), np.array((1.10, -.10, 2.90))
    out = [ball(c, .15, 10)]
    for _ in range(16):
        d = rng.normal(0, 1, 3) + (.5, 0, .1)
        d /= np.linalg.norm(d)
        L = rng.uniform(.28, .60)
        out.append(tube([c, c + d * L * .5, c + d * L + (0, 0, -.05)], [.055, .035, .004], 6))
    return join(out)


def pipe(vox=.024):
    """The clay he lights his bombs with: a leaning bowl with a heel, bored, and a stem long enough to keep the smoke out of his good eye. Along x."""
    v = Lathe((-3.3, 1.7), (-.8, .8), (-.95, 1.5), vox)
    c, a = np.array((.72, 0, .10)), math.radians(24)
    ax = np.array((math.sin(a), 0, math.cos(a)))
    s = LIN(-.55, 1.15, 26)
    R = np.interp(s, [-.55, -.35, .1, .5, .9, 1.15], [.18, .40, .58, .62, .56, .50])
    v.add(v.worm(c + ax * s[:, None], R))
    v.cut(v.meet(np.broadcast_to(9 + 0 * v.X, v.F.shape), v.worm(c + ax * LIN(-.10, 1.6, 12)[:, None], np.interp(LIN(-.1, 1.6, 12), [-.1, .2, 1.2, 1.6], [.24, .40, .42, .42]))), .03)
    P = ((v.X - c[0]) * ax[0] + (v.Z - c[2]) * ax[2]) - 1.12
    v.cut(np.broadcast_to(P.astype(np.float32), v.F.shape), .05)
    for q in (.88, 1.0):
        t = LIN(0, 2 * math.pi, 30)
        e = np.array((math.cos(a), 0, -math.sin(a)))
        r_ = float(np.interp(q, s, R)) + .02
        v.add(v.worm(c + ax * q + r_ * (np.cos(t)[:, None] * e + np.sin(t)[:, None] * np.array((0, 1, 0))), .038), .02)
    stem = C3((.55, 0, -.28), (-.10, 0, -.22), (-1.6, 0, .02), (-3.15, 0, .22))
    v.add(v.worm(stem, LIN(.21, .095, len(stem))), .10)
    v.add(v.capsule((.52, 0, -.30), (.44, 0, -.66), .13), .06)
    v.add(v.egg(stem[-1], (.09, .15, .15)), .03)
    v.cut(v.worm(stem[2:] , .04))
    v.cut(v.capsule(stem[-1], stem[-1] + (-1, 0, .05), .05))
    return v.mesh()


def pipe_ember():
    rng, c, a = np.random.default_rng(5), np.array((.72, 0, .10)), math.radians(24)
    ax, e = np.array((math.sin(a), 0, math.cos(a))), np.array((math.cos(a), 0, -math.sin(a)))
    out = []
    for _ in range(26):
        t, q = rng.uniform(0, 2 * math.pi), .33 * math.sqrt(rng.random())
        out.append(ball(c + ax * (.62 + rng.uniform(-.04, .06)) + q * (math.cos(t) * e + math.sin(t) * np.array((0, 1, 0))), rng.uniform(.07, .12), 8))
    return join(out)


def arms(r=1.0, long=6.0, vox=.036):
    """Something has hold of it: two arms round a barrel (radius r, along x), suckers inwards where they can be seen, their tips let go and curling."""
    v = Lathe((-long / 2 - .3, long / 2 + .7), (-r - 1.25, r + 1.25), (-r - 1.2, r + 1.9), vox)
    for k, (x0, w, turn, ph, dirn) in enumerate(((-long / 2 + .3, .50, 1.75, 200, 1), (long / 2 - .5, .36, 1.25, 80, -1))):
        t = LIN(0, 1, 64)
        a = math.radians(ph) + dirn * 2 * math.pi * turn * t
        W = w * (1 - .62 * t)
        R = r + W * .82
        P = np.c_[x0 + dirn * long * (.66 if k == 0 else .40) * t, R * np.sin(a), R * np.cos(a)]
        q = LIN(0, 1, 26)[1:]                                                                              # the tip, off the barrel and curled
        d = P[-1] - P[-2]
        d /= np.linalg.norm(d)
        n = np.array((0, P[-1][1], P[-1][2])) / R[-1]
        ang = q * 5.0
        rad = .62 * (1 - .62 * q)
        tip = P[-1] + np.cumsum((np.cos(ang)[:, None] * d + np.sin(ang)[:, None] * n) * (rad / 26 * 5.0)[:, None], 0)
        P, W = np.vstack([P, tip]), np.r_[W, W[-1] * (1 - .90 * q)]
        v.add(v.worm(P, W), .06)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        s = w * .8
        while s < L[-1] * .985:                                                                           # a row down its ahead side
            i = int(np.searchsorted(L, s))
            o = np.array((0, P[i][1], P[i][2]))
            o = o / max(np.linalg.norm(o), 1e-6) if i < 64 else np.cross(T[i], np.cross(n, d))
            side = np.cross(T[i], o)
            side /= max(np.linalg.norm(side), 1e-6)
            side *= np.sign(side[0]) if i < 64 and abs(side[0]) > .1 else 1
            for h in (-.42, .34):
                f = side * .86 + o * h * 1.1
                f /= np.linalg.norm(f)
                c = P[i] + f * W[i] * .96
                v.near(c, W[i] * .6 + .1, lambda q: q.add(q.egg(c, (W[i] * .27,) * 3), .02).cut(q.egg(c + f * W[i] * .22, (W[i] * .15,) * 3), .015))
            s += max(W[i] * .72, .10)
    return v.mesh()


def spar(r=1.0, long=6.6):
    """(Only for the sheet: a barrel for the arms to hold.)"""
    v = Lathe((-long / 2, long / 2), (-r - .1, r + .1), (-r - .1, r + .1), .04)
    v.add(v.spin([(-long / 2 + .05, r * .55), (-long / 2 + .05, r), (long / 2 - .05, r), (long / 2 - .05, r * .55)]))
    return v.mesh()


# ================================================================ things that go on a gun
def spyglass(vox=.032):
    """Three brass draws on two ringed feet. It is hollow and stays so: you look through it."""
    v = Lathe((-6.4, 7.0), (-1.75, 1.75), (-.1, 4.2), vox)
    c = (0, 0, 2.45)
    out = [(-6.2, .62), (-6.2, .98), (-6.05, 1.06), (-5.75, 1.06), (-5.6, .90), (-5.2, .82), (-3.4, .82), (-3.4, .98), (-3.1, 1.0), (-3.0, .94), (-.2, .94), (-.2, 1.12), (.1, 1.15), (.2, 1.08), (.5, 1.06), (5.2, 1.18), (5.3, 1.32), (5.5, 1.36), (6.5, 1.36), (6.7, 1.30), (6.7, 1.14), (.3, .92), (-.3, .80), (-3.3, .78), (-3.5, .68), (-5.6, .66)]
    v.add(v.spin(out, 'x', c))
    for x in (-2.1, 3.3):
        q = 1.02 if x < 0 else 1.18
        v.add(v.spin([(x - .30, q - .12), (x - .30, q + .16), (x - .22, q + .22), (x + .22, q + .22), (x + .30, q + .16), (x + .30, q - .12)], 'x', c), .03)
        v.add(v.plate([(x - .75, .0), (x + .75, .0), (x + .62, .34), (x + .26, .55), (x + .24, 1.4), (x - .24, 1.4), (x - .26, .55), (x - .62, .34)], .62 if x < 0 else .66, .08), .06)
        v.add(v.capsule((x, 0, 2.45 + q), (x, 0, 2.45 + q + .32), .16), .04).add(v.egg((x, 0, 2.45 + q + .40), (.24, .24, .16)), .03)
    v.add(v.box((-2.6, 3.9), (-.42, .42), (0, .26), .06), .03)
    v.cut(v.rodx(0, 2.45, .60, -9, 9))
    for x in LIN(5.62, 6.38, 4):
        v.cut(np.broadcast_to(np.minimum(.035 - np.abs(v.X - np.float32(x)), np.hypot(v.Y, v.Z - 2.45) - 1.31), v.F.shape), .02)
    return v.mesh()


def spy_wrap(vox=.030):
    """Whipped with tarred line where a hand goes."""
    t = LIN(0, 2 * math.pi * 17, 17 * 40)
    x = .72 + t / t[-1] * 1.95
    q = 1.085 + (x - .5) / 4.7 * .12
    return rope(np.c_[x, q * np.sin(t), 2.45 + q * np.cos(t)], .062, m=6)


def spy_glass(vox=.02):
    """Only the ground edge of each lens, and two hairs across the front: nothing shuts the hole."""
    v = Lathe((-6.2, 6.6), (-1.3, 1.3), (1.1, 3.8), .034)
    v.add(v.spin([(6.05, 1.20), (6.30, 1.20), (6.24, 1.0), (6.05, .90), (5.98, 1.0)], 'x', (0, 0, 2.45)))
    v.add(v.spin([(-6.0, .72), (-5.7, .72), (-5.75, .60), (-5.9, .52), (-5.98, .60)], 'x', (0, 0, 2.45)))
    return v.mesh()


def spy_hairs():
    return join([tube([(5.9, -1.2, 2.45), (5.9, 0, 2.45), (5.9, 1.2, 2.45)], .022, 6), tube([(5.9, 0, 1.25), (5.9, 0, 2.45), (5.9, 0, 3.65)], .022, 6)])


def keg_muffler():
    """A rum keg on the end of the barrel. It has a hole right through it; the noise stays in, mostly."""
    return at(cask(5.6, 2.15, .95, 16, .038), (3.6, 0, 0))


def keg_iron(vox=.034):
    a = at(cask_hoops(5.6, 2.15, .036), (3.6, 0, 0))
    v = Lathe((-.4, 7.6), (-1.7, 1.7), (-1.7, 1.7), vox)
    v.add(v.spin([(-.30, .92), (-.30, 1.30), (-.10, 1.38), (.50, 1.38), (.60, 1.22), (.95, 1.22), (.95, .92)])).add(v.spin([(6.20, .92), (6.20, 1.20), (6.45, 1.32), (6.9, 1.36), (7.0, 1.28), (7.0, .92)]))
    for k in range(6):
        q = 2 * math.pi * k / 6
        v.cut(v.capsule((-.5, 1.42 * math.sin(q), 1.42 * math.cos(q)), (.52, 1.42 * math.sin(q), 1.42 * math.cos(q)), .16), .03)
    v.cut(v.rodx(0, 0, .92, -9, 9), .05)
    return join([a, v.mesh()])


def lantern_iron(vox=.030):
    """A stern lantern, small: a foot against the gun, a hook, a six-sided cage with nothing in the way of the light."""
    c = np.array((0, 3.2, -1.5))
    v = Lathe((-1.8, 1.8), (-.1, 5.0), (-4.2, 2.6), vox)
    v.add(v.box((-.62, .62), (0, .28), (-1.25, .85), .07))
    for z in (-.95, .55):
        v.add(v.egg((0, .30, z), (.17, .10, .17)), .02)
    P = C3((0, .15, -.70), (0, .85, -.50), (0, 1.35, .45), (0, 2.05, 1.45), (0, 2.95, 1.62), (0, 3.32, 1.15), n=9)
    v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .8, 1], [.22, .15, .12])), .06)
    v.add(v.egg(P[-1] + (0, .10, -.02), (.16, .16, .16)), .03)
    t = LIN(0, 2 * math.pi, 40)
    v.add(v.worm(np.c_[0 * t, c[1] + .33 * np.sin(t), 1.02 + .30 * np.cos(t)], .075), .02)
    z = lambda q: c[2] + q
    v.add(v.spin([(z(2.22), 0), (z(2.20), .16), (z(2.05), .24), (z(1.95), .18), (z(1.84), .30), (z(1.72), .62), (z(1.50), .78), (z(1.38), .74), (z(1.26), 1.00), (z(1.10), 1.32), (z(.98), 1.34), (z(.98), .80), (z(1.2), .55), (z(1.6), .40), (z(1.7), 0)], 'z', (0, c[1], 0)), .02)
    v.add(v.spin([(z(-1.62), 0), (z(-1.62), .40), (z(-1.50), .55), (z(-1.40), 1.05), (z(-1.24), 1.30), (z(-1.10), 1.30), (z(-1.05), 1.10), (z(-1.05), 0)], 'z', (0, c[1], 0)))
    v.add(v.egg((0, c[1], z(-1.75)), (.17, .17, .22)), .04)
    for k in range(6):
        a = 2 * math.pi * k / 6
        p = np.array((math.cos(a), math.sin(a), 0))
        v.add(v.capsule(c + p * 1.08 + (0, 0, -1.1), c + p * 1.14 + (0, 0, 1.05), .085), .03)
        v.add(v.egg(c + p * 1.12, (.13, .13, .10)), .02)
        a2 = a + math.pi / 6
        v.cut(v.capsule(c + np.array((math.cos(a2), math.sin(a2), 0)) * .5 + (0, 0, 1.52), c + np.array((math.cos(a2), math.sin(a2), 0)) * 1.2 + (0, 0, 1.52), .09), .02)       # chimney holes
    return v.mesh()


def lantern_wax():
    v = Lathe((-.7, .7), (2.5, 3.9), (-2.7, -1.2), .024)
    v.add(v.spin([(-2.62, 0), (-2.62, .62), (-2.50, .60), (-2.46, .42), (-1.62, .40), (-1.52, .34), (-1.60, .15), (-1.62, 0)], 'z', (0, 3.2, 0)))
    for a, L, r in ((20, .55, .085), (110, .85, .10), (170, .35, .07), (250, .65, .09), (310, .30, .07)):
        x, y = .40 * math.cos(math.radians(a)), 3.2 + .40 * math.sin(math.radians(a))
        v.add(v.worm([(x, y, -1.58), (x, y, -1.58 - L)], [r * .8, r]), .05)
    v.add(v.capsule((0, 3.2, -1.7), (.03, 3.2, -1.40), .035))
    return v.mesh()


def lantern_flame():
    v = Clay((-.5, .5), (2.7, 3.7), (-1.55, -.2), .020)
    P = C3((0, 3.2, -1.36), (-.02, 3.2, -1.10), (.04, 3.2, -.78), (-.03, 3.2, -.38))
    v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .35, .7, 1], [.12, .25, .14, .01])))
    return v.mesh()


def cutlass_blade(vox=.030):
    """Broad, curved, clipped, with a fuller down it, notched where somebody parried."""
    back, edge = K.S((3.2, -1.25), (9, -1.12), (15, -.72), (20.6, .55)), K.S((20.6, .55), (17.2, -1.35), (13.5, -2.42), (8, -2.72), (3.2, -2.62))
    v = Clay((2.9, 20.9), (-.32, .32), (-3.0, .8), vox)
    d = v.side(np.vstack([back, edge]))
    top = v.side(np.vstack([back, [(22, 3), (3, 3)]]))                                                    # how far above the back
    e = np.clip(d, 0, 9)
    lower = np.clip(-top, 0, 9)
    v.add(v.plate(d, np.minimum(.17, .012 + np.where(lower > .55, e * .26, .17)), .015))
    for s in (1, -1):
        v.cut(v.worm(C3((3.0, s * .235, -1.72), (8, s * .235, -1.62), (13.0, s * .235, -1.30), (16.4, s * .235, -.72)), .13), .03)
    for x, z, r in ((8.7, -2.86, .22), (12.1, -2.74, .16), (14.8, -2.18, .19)):
        v.cut(v.rody(x, z, r, -9, 9), .01)
    return v.mesh()


def cutlass_hilt(vox=.032):
    """What holds it on: a bar with two rings over the barrel, a shell guard, a ball behind."""
    v = Clay((-3.4, 3.9), (-1.5, 1.5), (-3.6, .1), vox)
    v.add(v.box((-2.6, 2.4), (-.50, .50), (-.42, 0), .07))
    for x in (-1.9, 1.7):
        v.add(v.box((x - .30, x + .30), (-.62, .62), (-.60, -.06), .08), .03)
        for s in (1, -1):
            v.add(v.egg((x, s * .62, -.32), (.15, .09, .15)), .02)
    v.add(v.plate(K.S((-2.4, -.4), (-1.0, -1.35), (.8, -1.85), (3.4, -1.95)), .30, .09, width=np.interp(LIN(0, 1, 31), [0, .5, 1], [.55, .75, 1.35])), .10)
    a = (v.X - 3.1) + .35 * ((v.Y / 1.2) ** 2 + ((v.Z + 1.95) / 1.5) ** 2)                               # the shell: a dish, its hollow to the hand
    r = np.hypot(v.Y / 1.22, (v.Z + 1.95) / 1.45)
    th = np.arctan2(v.Y, v.Z + 1.95)
    v.add(v.meet(np.broadcast_to((.10 + .035 * np.cos(th * 13) * np.clip(r * 1.6 - .5, 0, 1) - np.abs(a)).astype(np.float32), v.F.shape), np.broadcast_to(((1.0 + .035 * np.cos(th * 13)) - r).astype(np.float32), v.F.shape), .03), .06)
    P = C3((3.0, 0, -3.2), (1.2, 0, -3.3), (-1.4, 0, -2.6), (-2.75, 0, -1.1), n=9)
    v.add(v.worm(P, .17), .06)
    v.add(v.egg((-2.75, 0, -.85), (.34, .34, .34)), .08)
    return v.mesh()


def swivel_gun():
    """A swivel gun off the rail, hung upside down from its yoke."""
    return at(culverin(9.4, 1.30, .034), (3.6, 0, -2.55))


def swivel_yoke(vox=.032):
    v = Clay((-3.2, 8.2), (-2.4, 2.4), (-3.5, .1), vox)
    x = 3.6
    v.add(v.box((x - 2.5, x + 2.5), (-.62, .62), (-.38, 0), .07))
    v.add(v.capsule((x, 0, -.3), (x, 0, -.80), .42), .10)
    U = C3((x, -1.98, -2.68), (x, -1.98, -1.7), (x, -1.35, -.95), (x, 0, -.76), (x, 1.35, -.95), (x, 1.98, -1.7), (x, 1.98, -2.68))
    v.add(v.worm(U, .20), .06)
    for s in (1, -1):
        v.add(v.rody(x, -2.68, .46, *sorted((s * 1.72, s * 2.24)), .06), .04)
    v.cut(v.rody(x, -2.68, .30, -2.10, 2.10), .02)
    for s in (1, -1):
        v.add(v.egg((x + s * 1.9, 0, -.40), (.20, .20, .12)), .02)
    return v.mesh()


def swivel_fuse():
    x = 3.6 - 9.4 / 2 + .85
    return rope(C3((x, 0, -2.55 + 1.05), (x, 0, -.95), (x - .45, .30, -.55), (x - 1.25, .55, -.70), (x - 1.75, .60, -1.30)), .11, m=8)


def horn(vox=.034):
    """A powder horn slung under the magazine: polished, scratched with the coast it came home along."""
    v = Clay((-5.4, 6.2), (-1.7, 1.7), (-6.2, .2), vox)
    P = C3((-3.8, 0, -1.55), (-2.2, 0, -3.35), (.4, 0, -4.25), (3.2, 0, -3.70), (4.9, 0, -2.15), n=10)
    R = np.interp(LIN(0, 1, len(P)), [0, .3, .7, 1], [1.35, 1.18, .72, .36])
    v.add(v.worm(P, R))
    for k in range(3):                                                                                   # rings turned at its thin end
        i = 34 + k * 2
        n = P[i + 1] - P[i - 1]
        n /= np.linalg.norm(n)
        d = (v.X - P[i][0]) * n[0] + (v.Z - P[i][2]) * n[2]
        v.add(v.meet(np.broadcast_to((.075 - np.abs(d)).astype(np.float32), v.F.shape), v.egg(P[i], (R[i] + .10,) * 3)), .02)
    return v.mesh()


def horn_brass(vox=.034):
    v = Lathe((-5.8, 6.4), (-1.7, 1.7), (-6.0, .3), vox)
    v.add(v.box((-1.7, 1.7), (-.95, .95), (-.35, 0), .08))
    v.add(v.capsule((0, 0, -.2), (0, 0, -3.4), .20), .06)
    P = C3((-3.8, 0, -1.55), (-2.2, 0, -3.35), (.4, 0, -4.25), (3.2, 0, -3.70), (4.9, 0, -2.15), n=10)
    for i, q, w in ((3, 1.38, .34), (20, 1.02, .24)):                                                      # a cap, and the band it hangs by
        n = P[i + 1] - P[max(i - 1, 0)]
        n /= np.linalg.norm(n)
        c = P[i] - n * (.55 if i == 3 else 0)
        d = (v.X - c[0]) * n[0] + (v.Z - c[2]) * n[2]
        rr = np.sqrt((v.X - c[0] - d * n[0]) ** 2 + v.Y ** 2 + (v.Z - c[2] - d * n[2]) ** 2)
        v.add(v.meet(np.broadcast_to((w - np.abs(d)).astype(np.float32), v.F.shape), np.broadcast_to((q + .10 - rr).astype(np.float32), v.F.shape), .06))
        if i == 3:
            v.add(v.egg(c - n * .30, (1.10, 1.10, 1.10)), .05)
            v.add(v.egg(c - n * 1.42, (.26, .26, .26)), .06)
    n = P[-1] - P[-3]
    n /= np.linalg.norm(n)
    a, b = P[-1], P[-1] + n * .95
    v.add(v.worm([a - n * .3, a, a + n * .15, b], [.46, .46, .28, .20])).add(v.worm([b, b + n * .28], [.27, .27]), .02)
    v.add(v.worm(C3(a + (.10, .30, .10), a + (-.35, .42, .55), a + (-.95, .30, .70)), [.09] * 15), .04)
    v.cut(v.worm([a + n * .3, b + n], .10), .02)
    return v.mesh()


def horn_coast():
    """(The scratching on the horn: a ship, cut and blacked.)"""
    b = Board((-1.1, 1.1), (-.9, .9), 120)
    K.galleon(b, (0, 0), .78)
    ys, xs = np.nonzero(b.raised > .5)
    h = nd.gaussian_filter((b.raised * (1 - .8 * np.clip(b.cut, 0, 1))), .8)
    v = Clay((-1.1, 1.1), (.4, 1.4), (-.9, .9), .022)
    i, j = np.clip((-v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    H = nd.map_coordinates(h, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)[:, None, :]
    q = 1.075 - np.sqrt(v.Y ** 2 + v.Z ** 2 * .98)
    v.add(np.broadcast_to(np.minimum(np.minimum(q + .012, .06 - q), (H - .5) * .05).astype(np.float32), v.F.shape))
    return at(v.mesh(), (-.35, 0, -4.12), (0, -8, 0))


def _perch():
    return np.array((0, 0, -3.1))


def parrot(vox=.028):
    """Carved out of a bit of mast by somebody with time, painted with what was left over. It looks at you."""
    v = Lathe((-1.5, 2.3), (-1.4, 1.4), (-6.8, -.6), vox)
    v.add(v.worm(C3((-.10, 0, -3.95), (.05, 0, -3.35), (.18, 0, -2.75), (.22, 0, -2.25)), np.interp(LIN(0, 1, 22), [0, .3, .75, 1], [.62, .92, .82, .62])))
    v.add(v.egg((.28, 0, -1.72), (.74, .66, .70)), .20)
    v.add(v.egg((.10, 0, -1.14), (.34, .28, .22), turn=-20), .16)
    T = C3((-.28, 0, -4.1), (-.62, 0, -4.95), (-.86, 0, -5.9), (-.95, 0, -6.55))
    for y, w in ((0, .30), (.24, .22), (-.24, .22)):                                                       # its tail, three long feathers
        v.add(v.worm(T * (1, 1, 1 if y == 0 else .96) + (0, y * 1.0, 0 if y == 0 else -.12), np.interp(LIN(0, 1, len(T)), [0, .8, 1], [w, w * .9, .10])), .04)
    for s in (1, -1):                                                                                      # toes over the ring
        for x in (-.12, .10, .32):
            v.add(v.worm(C3((x, s * .34, -4.05), (x + .10, s * .36, -4.38), (x + .02, s * .38, -4.62)), [.13] * 8 + [.11] * 7), .05)
    rng = np.random.default_rng(1)
    for i, z in enumerate(LIN(-3.75, -2.35, 6)):                                                           # breast feathers, one gouge each
        for y in LIN(-.62, .62, 5):
            yy = y + (.15 if i % 2 else 0)
            x = .10 + .92 * math.sqrt(max(0, 1 - (yy / .95) ** 2)) - .06
            v.near((x, yy, z), .4, lambda q: q.cut(q.worm([(x + .02, yy - .10, z + .10), (x + .05, yy, z), (x + .02, yy + .10, z + .10)], .034), .02))
    v.cut(v.worm(C3((-.22, 0, -4.4), (-.62, 0, -5.4), (-.80, 0, -6.4)) + (.0, .13, 0), .03)), v.cut(v.worm(C3((-.22, 0, -4.4), (-.62, 0, -5.4), (-.80, 0, -6.4)) + (.0, -.13, 0), .03))
    return v.mesh()


def parrot_wings(vox=.028):
    """Folded, each long feather cut in."""
    v = Lathe((-1.7, 1.2), (-1.35, 1.35), (-5.6, -1.9), vox)
    for s in (1, -1):
        v.add(v.egg((-.10, s * .74, -3.05), (.58, .30, .95), turn=-12))
        for k in range(5):
            P = C3((.28 - k * .20, s * (.86 - .02 * k), -2.75 - .05 * k), (.0 - k * .16, s * (.92 - .05 * k), -3.7), (-.42 - k * .10, s * (.60 - .06 * k), -4.55 - .16 * k))
            v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .5, 1], [.20, .20, .05])), .03)
        for z in (-2.45, -2.75, -3.05):
            for x in (-.35, -.08, .20):
                v.near((x, s, z), .4, lambda q: q.cut(q.worm([(x - .12, s * 1.03, z + .08), (x, s * 1.05, z - .05), (x + .12, s * 1.03, z + .08)], .035), .02))
    return v.mesh()


def parrot_bill(vox=.024):
    """The beak, a hook of it, and two round eyes."""
    v = Clay((.4, 2.0), (-.85, .85), (-2.8, -1.2), vox)
    P = C3((.72, 0, -1.55), (1.22, 0, -1.56), (1.50, 0, -1.92), (1.36, 0, -2.38))
    v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .3, .7, 1], [.38, .34, .22, .03])))
    v.add(v.worm(C3((.75, 0, -2.0), (1.02, 0, -2.18), (1.16, 0, -2.10)), LIN(.25, .10, 15)), .02)
    v.cut(v.worm(C3((.8, -.5, -1.92), (1.2, 0, -2.06), (.8, .5, -1.92)), .035))
    for s in (1, -1):
        v.cut(v.egg((1.05, s * .22, -1.34), (.05, .06, .05)))
    return v.mesh()


def parrot_eyes():
    out = []
    for s in (1, -1):
        v = Clay((.2, 1.1), (min(s * .3, s * .85), max(s * .3, s * .85)), (-2.0, -1.1), .02)
        v.add(v.egg((.58, s * .55, -1.56), (.27, .11, .25), yaw=-s * 18))
        out.append(v.mesh())
    return join(out)


def parrot_pupils():
    return join([ball((.68, s * .625, -1.56), .095, 12) for s in (1, -1)])


def perch(vox=.03):
    """The ring it swings in: brass, a shackle on top."""
    t = LIN(0, 2 * math.pi, 80, endpoint=False)
    hoop = tube(np.c_[0 * t + .02, 1.62 * np.sin(t), -2.72 + 1.76 * np.cos(t) - .02], .135, 14, close=True)
    q = LIN(0, 2 * math.pi, 44, endpoint=False)
    shackle = tube(np.c_[.34 * np.sin(q), 0 * q, -.42 + .40 * np.cos(q)], .095, 12, close=True)
    collar = tube(np.c_[0 * t[:2] + .02, np.array([-.26, .26]), np.full(2, -.96)], .22, 18)
    return join([hoop, shackle, collar])


# name: (its solid, its material on the sheet, blood on it: none, this place is a joke)
SHEET = dict(jolly=(jolly, 'sea_bone', 0), arms=(arms, 'ship_brass', 0), culverin=(culverin, 'gun_iron', 0), cock=(cock, 'gun_iron', 0), cask=(cask, 'salt_oak', 0), bottle=(bottle, 'grog_glass', 0), chest=(chest, 'salt_oak', 0), doubloon=(doubloon, 'doubloon', 0),
             wheel=(wheel, 'salt_oak', 0), anchor=(anchor, 'gun_iron', 0), hook=(hook, 'steel', 0), block=(_side(block), 'salt_oak', 0), compass=(compass, 'ship_brass', 0), fist=(fist, 'tarred_rope', 0), bomb=(bomb, 'gun_iron', 0), pipe=(pipe, 'smoked_clay', 0))
WITH = dict(jolly=[('gold_tooth', gold_tooth, 'doubloon'), ('jolly_scarf', jolly_scarf, 'ship_red'), ('jolly_patch', jolly_patch, 'dark_leather')], arms=[('spar', spar, 'gun_iron')], cock=[('flint', flint, 'basalt'), ('flint_leather', flint_leather, 'brown_leather')], cask=[('cask_hoops', cask_hoops, 'gun_iron')],
            bottle=[('bottle_label', bottle_label, 'sailcloth'), ('cork', cork, 'cork'), ('bottle_cord', bottle_cord, 'tarred_rope')], chest=[('chest_iron', chest_iron, 'gun_iron'), ('chest_gold', chest_gold, 'doubloon')], wheel=[('wheel_brass', wheel_brass, 'ship_brass')], anchor=[('anchor_rope', anchor_rope, 'sailcloth')],
            hook=[('hook_cup', hook_cup, 'salt_oak'), ('hook_studs', hook_studs, 'ship_brass')], block=[('block_sheave', _side(block_sheave), 'ship_brass'), ('block_rope', _side(block_rope), 'tarred_rope')], compass=[('compass_card', compass_card, 'sea_bone'), ('compass_needle', compass_needle, 'fire_blue')],
            bomb=[('bomb_fuse', bomb_fuse, 'sailcloth'), ('bomb_spark', bomb_spark, 'lamp_oil')], pipe=[('pipe_ember', pipe_ember, 'lamp_oil')])

# what this mod puts on a gun. fires: Pirate Doom VR's own small cannonball, so its set needs that mod under it, as its guns do
ATTACH = dict(
    spyglass=dict(tag='Spyglass', place='top', size=2, does=dict(sight=(0, 0, 2.45), spread=.75), parts=[('brass', spyglass, 'ship_brass', 0), ('wrap', spy_wrap, 'tarred_rope', 0), ('lens', spy_glass, 'spy_lens', 0), ('hairs', spy_hairs, 'gun_iron', 0)]),
    keg=dict(tag='Rum Keg Muffler', place='muzzle', size=2, does=dict(quiet=.55, kick=.85, long=7.0), parts=[('wood', keg_muffler, 'salt_oak', 0), ('iron', keg_iron, 'gun_iron', 0)]),
    lantern=dict(tag='Stern Lantern', place='side', size=1, does=dict(light=1), parts=[('iron', lantern_iron, 'gun_iron', 0), ('wax', lantern_wax, 'sea_bone', 0), ('flame', lantern_flame, 'lamp_oil', 0)]),
    cutlass=dict(tag='Boarding Cutlass', place='under', size=2, does=dict(blade=55), parts=[('blade', cutlass_blade, 'blade', 0), ('hilt', cutlass_hilt, 'ship_brass', 0)]),
    swivel=dict(tag='Swivel Gun', place='under', size=2, does=dict(fires='PDCannonBall3', ammo='PBallammo', use=1, wait=40), parts=[('gun', swivel_gun, 'gun_iron', 0), ('yoke', swivel_yoke, 'ship_brass', 0), ('fuse', swivel_fuse, 'sailcloth', 0)]),
    horn=dict(tag='Powder Horn', place='magazine', size=1, does=dict(more=6), parts=[('horn', horn, 'sea_bone', 0), ('brass', horn_brass, 'ship_brass', 0), ('ship', horn_coast, 'gun_iron', 0)]),
    parrot=dict(tag='Wooden Parrot', place='charm', size=1, does=dict(), parts=[('body', parrot, 'ship_red', 0), ('wings', parrot_wings, 'captain_green', 0), ('bill', parrot_bill, 'trim_yellow', 0), ('eyes', parrot_eyes, 'sea_bone', 0), ('pupils', parrot_pupils, 'jet', 0), ('ring', perch, 'ship_brass', 0)]))
