"""Super Mario Doom's own fittings: a toy box somebody took to a war. Fat, round, loud. None of them is anybody's character: the shapes are this kit's own, in the spirit of that mod's props.
In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.mario import parts as P
    P.grump()  P.pipe()  ...        each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)

Everything in ATTACH stands on its own (0, 0, 0) as forge2/mounts.py says: x ahead, y left, z up."""
import math

import numpy as np

from ...kit.bin import at, chain, tube
from ...kit.solids import join, spline
from ..knack import ball, bush
from ..mud import Mud

C3 = lambda *P: spline(np.asarray(P, float), 7)
LIN = np.linspace
TAU = 2 * math.pi


def star(r, inner=.52, n=5, c=(0, 0), turn=0.0, fat=6):
    """A star with its corners rounded off, as a toy's are."""
    P = []
    for k in range(2 * n):
        a = math.pi / 2 + math.pi * k / n + turn
        q = r if k % 2 == 0 else r * inner
        P.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a)))
    return spline(np.array([((np.array(P[i]) * (fat - 1) + np.array(P[(i + s) % (2 * n)])) / fat).tolist() for i in range(2 * n) for s in (-1, 1)]), 4, closed=True)


def puff(v, d, half, edge):
    """An outline blown up like a cushion."""
    t = np.clip(d / edge, 0, 1)
    return v.plate(d, (half * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) + .02 * np.minimum(d, 0)).astype(np.float32), .02)


def bolt_heads(P, r=.22):
    """Cartoon rivets, domes as big as buttons: [(where, which way)]"""
    out = []
    for c, d in P:
        c, d = np.array(c, float), np.array(d, float)
        out.append(ball(c + d * r * .10, r, 12))
    return join(out)


# ================================================================ the toy box
def fat_star(vox=.034):
    """A star, stuffed, with a curl pressed into it."""
    v = Mud((-2.2, 2.2), (-.95, .95), (-2.1, 2.2), vox)
    v.add(puff(v, v.side(star(2.05, .56)), .80, .85))
    t = LIN(0, 1, 44)
    a, q = 1.9 + 2.15 * TAU * t, .10 + .74 * t
    v.cut(v.worm(np.c_[q * np.cos(a), -.84 + .20 * q ** 2, -.02 + q * np.sin(a)], .135 * np.interp(t, [0, .1, .85, 1], [.8, 1, 1, .3])), .06)
    return v.mesh()


def pipe(vox=.036):
    """A length of water pipe with a rolled lip: the end of a big barrel. Open right through. Its lip and band: pipe_lip; its bolts: pipe_bolts."""
    return bush([(-2.0, 1.02), (-2.0, 1.36), (1.9, 1.36), (1.9, 1.02)], 'z', n=120)


pipe_lip = lambda: join([bush([(1.05, 1.02), (1.05, 1.62), (1.20, 1.80), (1.42, 1.86), (1.80, 1.86), (2.02, 1.78), (2.12, 1.60), (2.12, 1.22), (1.98, 1.02)], 'z', n=120), bush([(-1.55, 1.30), (-1.55, 1.52), (-1.42, 1.60), (-1.02, 1.60), (-.90, 1.52), (-.90, 1.30)], 'z', n=120)])
pipe_bolts = lambda: bolt_heads([((1.84 * math.sin(a), -1.84 * math.cos(a), 1.60), (math.sin(a), -math.cos(a), 0)) for a in np.arange(8) * TAU / 8 + .2])


def grump(vox=.034):
    """A padlock that will not. The keyhole is its mouth. Its shackle, eyes and pupils: grump_loop, grump_eyes, grump_dots."""
    v = Mud((-2.05, 2.05), (-1.25, 1.15), (-2.15, 1.35), vox)
    v.add(v.box((-1.75, 1.75), (-.85, .85), (-1.95, .85), .50))
    v.add(v.box((-1.75 - .16, 1.75 + .16), (-1.0, .98), (.42, .82), .16), .06)
    for s in (1, -1):
        v.add(v.lathe([(.7, .60), (1.05, .58), (1.18, .44)], (s * 1.02, 0)), .06)
        v.add(v.worm([(s * .12, -.98, .02), (s * .62, -1.02, .20), (s * 1.12, -.92, .50)], [.17, .23, .16]), .05)                    # brows, down in the middle
        v.cut(v.egg((s * .62, -.95, -.28), (.46, .34, .46)), .05)
    v.add(v.rody(0, -1.18, .62, -1.02, -.6, .08), .06)
    v.cut(v.rody(0, -1.02, .27, -2, -.55), .05)
    v.cut(v.plate([(-.17, -1.02), (.17, -1.02), (.27, -1.58), (-.27, -1.58)], .8, .05, y=-1.2), .05)
    return v.mesh()


grump_loop = lambda: tube(C3((-1.02, 0, .9), (-1.02, 0, 1.75), (-.72, 0, 2.38), (0, 0, 2.66), (.72, 0, 2.38), (1.02, 0, 1.75), (1.02, 0, .9)), .36, 22)
grump_eyes = lambda: join([ball((s * .62, -.72, -.28), .40, 18) for s in (1, -1)])
grump_dots = lambda: join([ball((s * .50, -1.05, -.30), .13, 12) for s in (1, -1)])


def bomb(vox=.036):
    """A round one, with a collar and a stitched patch over an old hole. Fuse and spark: bomb_fuse, bomb_spark."""
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-1.75, 2.15), vox)
    v.add(v.egg((0, 0, 0), (1.62, 1.62, 1.62)))
    return v.mesh()


bomb_collar = lambda: bush([(1.32, .32), (1.32, .74), (1.42, .84), (1.78, .84), (1.88, .74), (1.88, .46), (1.70, .32)], 'z', n=70)


def bomb_fuse():
    from ..turning import rope
    return rope(C3((0, 0, 1.55), (.02, 0, 2.05), (.30, -.05, 2.42), (.78, -.10, 2.52), (1.10, -.12, 2.30)), .16, 3.0)


def bomb_spark(at_=(1.18, -.13, 2.22), size=1.0):
    out = []
    for k in range(12):
        a, b = 2.4 * k, math.asin(-.9 + 1.8 * (k + .5) / 12)
        d = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)])
        L = size * (.62 if k % 2 else .40)
        out.append(tube([np.array(at_) + d * .08, np.array(at_) + d * L * .5, np.array(at_) + d * L], [.13 * size, .08 * size, .01], 8))
    return join(out + [ball(at_, .20 * size, 12)])


def patch():
    """A square patch on a round thing, sewn on: the stitches are part of it."""
    v = Mud((-1.8, .6), (-1.85, -.6), (-1.35, .35), .030)
    sh = v.near((-2, -2, -2), (2, 2, 2), lambda u: np.float32(1.68) - np.sqrt(u.X ** 2 + u.Y ** 2 + u.Z ** 2))
    d = v.side([(-1.20, -1.02), (-.18, -.86), (-.30, .10), (-1.30, -.08)])
    v.add(v.meet(sh, np.broadcast_to(d[:, None, :], v.F.shape), .05)), v.cut(v.egg((0, 0, 0), (1.58,) * 3))
    for a, b in (((-1.20, -1.02), (-.18, -.86)), ((-.18, -.86), (-.30, .10)), ((-.30, .10), (-1.30, -.08)), ((-1.30, -.08), (-1.20, -1.02))):
        a, b = np.array(a), np.array(b)
        o = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
        for t in (.2, .5, .8):
            c = a + (b - a) * t
            P = [c - o * .15, c, c + o * .15]
            P = [(p[0], -math.sqrt(max(.1, (1.70 if i == 1 else 1.61) ** 2 - p[0] ** 2 - p[1] ** 2)), p[1]) for i, p in enumerate(P)]
            v.add(v.worm(P, .055), .01)
    return v.mesh()


def windup(vox=.032):
    """The key in a clockwork thing's back: two fat ears with holes in them, a barrel, a shaft with a square end."""
    v = Mud((-2.3, 2.3), (-.65, .65), (-2.2, 1.75), vox)
    for s in (1, -1):
        v.add(v.plate(spline([(s * .20, .30), (s * .78, 1.30), (s * 1.62, 1.42), (s * 2.12, .66), (s * 1.72, -.22), (s * .82, -.30), (s * .20, -.10)], 8, closed=True), .30, .22), .10)
        v.cut(v.rody(s * 1.32, .58, .44, -1, 1), .10)
    v.add(v.lathe([(-.62, .30), (-.55, .46), (.46, .46), (.60, .30)]), .10)
    v.add(v.lathe([(-2.05, .20), (-.5, .24)]), .06)
    v.add(v.box((-.24, .24), (-.24, .24), (-2.12, -1.55), .05), .03)
    v.add(v.lathe([(-.98, .20), (-.92, .38), (-.72, .38), (-.66, .20)]), .03)
    return v.mesh()


def coin(vox=.028):
    """Money: thick, milled, a star in a ring on it and a numeral over that."""
    v = Mud((-2.0, 2.0), (-.45, .45), (-2.0, 2.0), vox)
    v.add(v.rody(0, 0, 1.85, -.30, .30, .10))
    for s in (1, -1):
        v.cut(v.rody(0, 0, 1.52, s * .30 - .09, s * .30 + .09), .04)
        v.add(v.meet(puff(v, v.side(star(1.36, .56, fat=8)), .40, .50), np.broadcast_to(s * v.Y, v.F.shape)), .03)
    for k in range(48):
        a = TAU * k / 48
        v.cut(v.capsule((1.88 * math.cos(a), -1, 1.88 * math.sin(a)), (1.88 * math.cos(a), 1, 1.88 * math.sin(a)), .050))
    v.cut(v.plate([(-.20, .30), (.02, .46), (.02, -.52)], .06, 0, y=-.42, width=.16), .03), v.cut(v.plate([(-.24, -.52), (.28, -.52)], .06, 0, y=-.42, width=.15), .03)
    return v.mesh()


def _hoops(x):
    P = [(x, -1.06, -1.3), (x, -1.06, .15)] + [(x, -1.06 * math.cos(t), .15 + 1.06 * math.sin(t)) for t in LIN(.15, math.pi - .15, 14)] + [(x, 1.06, .15), (x, 1.06, -1.3)]
    return np.array(P)


def chest(vox=.036):
    """What everybody hopes for: a boarded chest with a round lid. Its iron: chest_iron; the lock on it: chest_lock."""
    v = Mud((-1.95, 1.95), (-1.25, 1.25), (-1.55, 1.45), vox)
    lid = v.meet(np.broadcast_to(np.float32(1.04) - np.hypot(v.Y, np.maximum(v.Z - np.float32(.15), 0)), v.F.shape), np.broadcast_to(v.Z + np.float32(1.40), v.F.shape), .10)
    v.add(v.meet(lid, np.broadcast_to(np.float32(1.72) - np.abs(v.X), v.F.shape), .10))
    v.cut(v.box((-3, 3), (-3, -.90), (.04, .12)), .03), v.cut(v.box((-3, 3), (.90, 3), (.04, .12)), .03), v.cut(v.box((-3, -1.62), (-3, 3), (.04, .12)), .03), v.cut(v.box((1.62, 3), (-3, 3), (.04, .12)), .03)
    for z in (-.95, -.48):
        for s in (1, -1):
            v.cut(v.capsule((-3, s * 1.06, z), (3, s * 1.06, z), .045), .02)
    for a in (25, 55, 90, 125, 155):
        t = math.radians(a)
        v.cut(v.capsule((-3, -1.06 * math.cos(t), .15 + 1.06 * math.sin(t)), (3, -1.06 * math.cos(t), .15 + 1.06 * math.sin(t)), .045), .02)
    return v.mesh()


def chest_iron(vox=.036):
    v = Mud((-2.0, 2.0), (-1.35, 1.35), (-1.65, 1.5), vox)
    r = np.hypot(v.Y, np.maximum(v.Z - np.float32(.15), 0))
    shell = v.meet(np.broadcast_to(np.minimum(np.float32(1.18) - r, r - np.float32(1.0)), v.F.shape), np.broadcast_to(v.Z + np.float32(1.52), v.F.shape), .05)
    for x0, x1 in ((-1.86, -1.38), (-.24, .24), (1.38, 1.86)):
        v.add(v.meet(shell, np.minimum(v.X - np.float32(x0), np.float32(x1) - v.X), .06))
    v.add(v.box((-1.86, 1.86), (-1.18, 1.18), (-1.52, -1.24), .07), .03)
    for x in (-1.62, 1.62):
        for y, z in ((-1.18, -.75), (-1.18, -.10), (-.98, .82), (0, 1.33), (.98, .82)):
            v.add(v.egg((x, y, z), (.15,) * 3), .02)
    return v.mesh()


def chest_lock(vox=.028):
    v = Mud((-.6, .6), (-1.55, -1.0), (-.75, .45), vox)
    v.add(v.box((-.42, .42), (-1.42, -1.05), (-.60, .30), .12))
    v.cut(v.rody(0, -.06, .11, -2, -1.25), .02), v.cut(v.plate([(0, -.06), (0, -.36)], .2, 0, y=-1.45, width=.13), .02)
    return v.mesh()


def spike_log(vox=.036):
    """A post nobody climbs: a log with cones round it, its head cut to a point like a pencil's. The cones: log_cones."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-2.6, 2.5), vox)
    v.add(v.lathe([(-2.45, .92), (-2.35, 1.0), (1.05, 1.0), (1.15, .98), (2.35, .16), (2.42, .06)]))
    v.cut(v.egg((.35, -.98, -.6), (.16, .10, .24)), .08)
    for k in range(9):
        a = TAU * k / 9 + .2
        v.cut(v.capsule((1.02 * math.cos(a), 1.02 * math.sin(a), 1.02), (.30 * math.cos(a), .30 * math.sin(a), 2.25), .05), .04)
    return v.mesh()


log_cones = lambda: join([_cone(a, z) for z, o in ((-1.75, 0), (-.75, .5), (.25, 0)) for a in (np.arange(4) + o) * TAU / 4 - 1.2])


def _cone(a, z):
    p = bush([(.88, .02), (.88, .40), (1.02, .44), (1.10, .36), (1.72, .05), (1.75, .02)], 'x', (0, 0, 0), 28)
    return at(p, (0, 0, z), (0, 0, math.degrees(a)))


def boing(n=4.0, wire=.20, r0=1.05, z0=-1.25, z1=1.25):
    """A spring to jump on. Its pads: boing_pads."""
    t = LIN(0, 1, 170)
    flat = np.interp(t, [0, .06, .94, 1], [0, .02, .98, 1])
    a = n * TAU * t
    R = r0 * (1 - .16 * np.sin(math.pi * t))
    return tube(np.c_[R * np.cos(a), R * np.sin(a), z0 + (z1 - z0) * flat], wire, 14)


boing_pads = lambda: join([bush([(z - .28, .02), (z - .28, 1.36), (z - .16, 1.50), (z + .16, 1.50), (z + .28, 1.36), (z + .28, .02)], 'z', n=80) for z in (-1.55, 1.55)])


def pointer(vox=.034):
    """A glove that says that way. Three fingers folded, two lines sewn on its back, a rolled cuff (pointer_cuff)."""
    v = Mud((-2.0, 2.9), (-.95, .95), (-1.35, 1.45), vox)
    v.add(v.egg((-.30, 0, -.05), (1.10, .62, .95)))
    v.add(v.worm(C3((.35, -.05, .55), (1.40, -.05, .62), (2.35, -.05, .58)), LIN(.42, .37, 15)), .14)                                 # the one that points
    v.add(v.worm(C3((-.35, -.35, .60), (.05, -.42, 1.02), (.62, -.40, 1.10)), LIN(.38, .32, 15)), .10)                                # thumb, up
    for k, z in enumerate((.02, -.44, -.86)):
        L = .92 - .14 * k
        v.add(v.worm(C3((.35, .05, z), (L, -.10, z), (L + .02, -.52, z), (.42, -.60, z)), .285 - .015 * k), .045)
    for z in (.18, -.22):
        v.cut(v.worm(C3((-1.05, .54, z), (-.45, .66, z), (.05, .60, z)), .045), .03)
        v.cut(v.worm(C3((-1.05, -.54, z), (-.72, -.60, z), (-.35, -.62, z)), .045), .03)
    v.cut(v.rodx(0, -.05, .55, -3, -1.12), .06)
    return v.mesh()


pointer_cuff = lambda: tube(np.c_[-1.30 + 0 * LIN(0, TAU, 60, False), .62 * np.cos(LIN(0, TAU, 60, False)), -.05 + .84 * np.sin(LIN(0, TAU, 60, False))], .27, 16, close=True)


def cloud(vox=.044):
    """Weather for a grip's end or a charm: eight lumps and a flat bottom, no face on it."""
    v = Mud((-2.4, 2.4), (-1.15, 1.15), (-1.15, 1.55), vox)
    for x, z, r, y in ((-1.62, -.38, .66, 0), (-.86, .18, .86, -.10), (.22, .50, 1.02, 0), (1.14, .06, .78, -.14), (1.78, -.44, .56, 0), (.35, -.25, .92, -.18), (-.65, -.35, .88, -.18), (1.05, -.42, .68, .15)):
        v.add(v.egg((x, y, z), (r * .90, r * .92, r * .95)), .07)                                  # each lump by itself: melted together it was a potato
    v.cut(v.box((-9, 9), (-9, 9), (-9, -.80)), .10)
    return v.mesh()


def daisy(vox=.030):
    """A flower with too many petals, as a child draws one, two leaves. Its middle, stalk and leaves: daisy_eye, daisy_stalk."""
    v = Mud((-1.95, 1.95), (-.65, .55), (-1.05, 2.75), vox)
    for k in range(9):
        a = TAU * k / 9 + math.pi / 2
        d = np.array([math.cos(a), math.sin(a)])
        P = [(.35 * d[0], -.02, .85 + .35 * d[1]), (1.05 * d[0], -.16, .85 + 1.05 * d[1]), (1.45 * d[0], -.04, .85 + 1.45 * d[1])]
        v.add(v.worm(P, [.20, .40, .33]), .03)
        v.cut(v.worm([(.80 * d[0], -.56, .85 + .80 * d[1]), (1.40 * d[0], -.47, .85 + 1.40 * d[1])], [.09, .06]), .05)
    return v.mesh()


def daisy_eye(vox=.028):
    v = Mud((-.9, .9), (-.95, .3), (0, 1.75), vox)
    v.add(v.egg((0, -.20, .85), (.70, .48, .70)))
    for k in range(34):
        q, a = .66 * math.sqrt((k + .5) / 34), 2.4 * k
        y = -.20 - .48 * math.sqrt(max(0, 1 - (q / .70) ** 2))
        v.cut(v.egg((q * math.cos(a), y, .85 + q * math.sin(a)), (.055,) * 3), .02)
    return v.mesh()


def daisy_stalk(vox=.032):
    v = Mud((-1.65, 1.65), (-.6, .55), (-2.35, .55), vox)
    v.add(v.worm(C3((0, .10, .4), (.12, .12, -.8), (-.05, .05, -2.15)), .16))
    for s, z in ((1, -1.55), (-1, -1.75)):
        P = spline([(s * .02, z), (s * .50, z + .72), (s * 1.42, z + .95), (s * 1.02, z + .20)], 8, closed=True)
        v.add(v.plate(P, .11, .08, y=.05), .06)
        v.cut(v.worm([(s * .15, -.07, z + .16), (s * 1.20, -.07, z + .78)], .045), .04)
    return v.mesh()


def anchor(vox=.034):
    """From the bottom of a level with water in it: fat, short-armed, a ring through its eye (anchor_ring)."""
    v = Mud((-2.0, 2.0), (-.55, .55), (-2.25, 1.85), vox)
    v.add(v.worm([(0, 0, 1.1), (0, 0, -1.7)], [.28, .38]))
    v.add(v.hoop((0, 0, 1.35), .30, .19), .06)
    v.add(v.worm([(-.98, 0, .72), (.98, 0, .72)], .22), .08)
    v.add(v.eggs((1.02, 0, .72), (.32,) * 3), .04)
    v.add(v.worms(C3((0, 0, -1.72), (.72, 0, -1.58), (1.28, 0, -1.02), (1.42, 0, -.42)), np.interp(LIN(0, 1, 22), [0, .7, 1], [.42, .32, .22])), .10)
    for s in (1, -1):
        v.add(v.plate([(s * .82, -.62), (s * 1.92, -.80), (s * 1.62, .22)], .24, .10), .08)
    v.cut(v.rody(0, 1.35, .15, -1, 1), .03)
    return v.mesh()


anchor_ring = lambda: tube(np.array([(.52 * math.cos(a) * .35, .52 * math.cos(a), 1.72 + .52 * math.sin(a)) for a in LIN(0, TAU, 44, False)]), .13, 12, close=True)


def toy_key(vox=.030):
    """A key for a door as big as a house: three knobs for a bow, a bit like a flag."""
    v = Mud((-1.35, 1.6), (-.5, .5), (-2.35, 2.25), vox)
    for x, z in ((0, 1.52), (-.68, .72), (.68, .72)):
        v.add(v.rody(x, z, .66, -.28, .28, .14), .10)
    for x, z in ((0, 1.52), (-.68, .72), (.68, .72)):
        v.cut(v.rody(x, z, .32, -1, 1), .08)
    v.add(v.lathe([(-2.2, .10), (-2.12, .27), (.35, .27)]), .08)
    for z in (.02, -.28):
        v.add(v.lathe([(z - .11, .27), (z - .07, .42), (z + .07, .42), (z + .11, .27)]), .02)
    v.add(v.box((.1, 1.12), (-.18, .18), (-2.05, -1.05), .08), .04)
    v.cut(v.box((.52, .80), (-1, 1), (-2.3, -1.72), .03), .04), v.cut(v.box((.92, 1.4), (-1, 1), (-1.50, -1.28), .02), .04)
    return v.mesh()


def torch(vox=.034):
    """A stick wound with tape, a dish on it. The dish and foot: torch_dish; the fire: torch_fire."""
    v = Mud((-.6, .6), (-.6, .6), (-2.6, .7), vox)
    v.add(v.lathe([(-2.35, .30), (.6, .36)]))
    t = LIN(0, 1, 90)
    a = 4.5 * TAU * t
    v.cut(v.worm(np.c_[.36 * np.cos(a), .36 * np.sin(a), -2.0 + 2.2 * t], .055), .04)
    return v.mesh()


torch_dish = lambda: join([bush([(.35, .30), (.35, .50), (.62, .95), (.80, 1.12), (.98, 1.12), (1.02, .98), (.86, .86), (.66, .40), (.66, .02), (.35, .02)], 'z', n=80), bush([(-2.62, .02), (-2.62, .66), (-2.48, .74), (-2.32, .66), (-2.18, .40), (-2.18, .02)], 'z', n=60)])


def flame(o=(0, 0, .8), s=1.0, vox=.034, lean=.0):
    """Fire as a fat drop with three tongues."""
    o = np.asarray(o, float)
    v = Mud((o[0] - 1.1 * s, o[0] + 1.1 * s), (o[1] - .85 * s, o[1] + .85 * s), (o[2] - .25 * s, o[2] + 2.3 * s), vox)
    v.add(v.egg(o + s * np.array((0, 0, .55)), (.72 * s, .60 * s, .66 * s)))
    for P, r in ((((0, 0, .7), (.12, 0, 1.35), (-.10 + lean, 0, 2.1)), .50), (((-.38, 0, .55), (-.72, -.05, 1.05), (-.58, 0, 1.55)), .32), (((.38, .02, .5), (.76, 0, .95), (.70, 0, 1.40)), .32), (((.10, -.35, .55), (.22, -.52, .95), (.12, -.42, 1.3)), .25)):
        Q = C3(*P)
        v.add(v.worm(o + s * Q, s * r * np.interp(LIN(0, 1, len(Q)), [0, .4, 1], [1, .78, .04])), .16 * s)
    return v.mesh()


def column(vox=.036):
    """A fat clay column, fluted, a ring at either end: it goes round a barrel, which is why it has no middle."""
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-2.3, 2.3), vox)
    v.add(v.lathe([(-2.15, 1.50), (-2.05, 1.62), (-1.62, 1.62), (-1.50, 1.42), (-1.38, 1.42), (-1.28, 1.52), (-1.10, 1.52), (-1.0, 1.24), (-.5, 1.36), (.5, 1.36), (1.0, 1.24), (1.10, 1.52), (1.28, 1.52), (1.38, 1.42), (1.50, 1.42), (1.62, 1.62), (2.05, 1.62), (2.15, 1.50)]))
    for k in range(14):
        a = TAU * k / 14
        v.cut(v.worm([(1.40 * math.cos(a), 1.40 * math.sin(a), -.78), (1.48 * math.cos(a), 1.48 * math.sin(a), 0), (1.40 * math.cos(a), 1.40 * math.sin(a), .78)], .17), .05)
    v.cut(v.lathe([(-9, .82), (9, .82)]), .10)
    return v.mesh()


# ================================================================ what it hangs on a gun
def horn(vox=.036):
    """A toy horn's bell for a muzzle, bored all the way: louder, shorter-tempered."""
    return bush([(-.9, .62), (-.9, 1.12), (-.72, 1.22), (.70, 1.22), (.85, 1.05), (2.2, 1.02), (3.8, 1.22), (5.2, 1.72), (6.2, 2.42), (6.55, 2.82), (6.80, 2.92), (7.02, 2.82), (7.02, 2.60), (6.45, 2.20), (5.4, 1.50), (4.0, .95), (2.4, .70), (.5, .62)], 'x', n=120)


horn_bands = lambda: join([bush([(x - w, r - .10), (x - w, r + .13), (x - w * .5, r + .20), (x + w * .5, r + .20 + s), (x + w, r + .13 + s), (x + w, r - .10)], 'x', n=90) for x, r, w, s in ((-.02, 1.20, .26, 0), (2.55, 1.05, .22, 0), (4.6, 1.44, .22, .16))] + [bush([(6.62, 2.66), (6.62, 2.92), (6.72, 3.04), (6.95, 3.06), (7.08, 2.96), (7.08, 2.66)], 'x', n=120)])


def horn_bulb(vox=.04):
    """The rubber ball it is honked by, hung under it."""
    v = Mud((-.9, 2.6), (-1.0, 1.0), (-3.5, -.9), vox)
    v.add(v.egg((1.35, 0, -2.45), (1.08, .90, .88)))
    v.add(v.worm(C3((.0, 0, -1.05), (-.10, 0, -1.75), (.45, 0, -2.30)), .24), .10)
    for k in range(3):
        v.cut(v.hoop((1.05 + .42 * k, 0, -2.45), .92 - .16 * k * k * .5, .045, 'x'), .03)
    return v.mesh()


def ring_sight(vox=.032):
    """Look through the star: a hoop on a stubby spring post, five points turned in to the middle, a bead there. Bead: ring_bead."""
    v = Mud((-1.4, 1.4), (-1.75, 1.75), (-.05, 4.3), vox)
    v.add(v.box((-1.2, 1.2), (-.95, .95), (0, .50), .16))
    v.add(v.lathe([(.35, .62), (.62, .62), (.80, .40), (1.0, .40)]), .08)
    v.add(v.hoop((0, 0, 2.55), 1.42, .24, 'x'), .10)
    for k in range(5):
        a = TAU * k / 5
        d = np.array([0, math.sin(a), math.cos(a)])
        v.add(v.worm([np.array([0, 0, 2.55]) + d * 1.35, np.array([0, 0, 2.55]) + d * .95, np.array([0, 0, 2.55]) + d * .60], [.24, .14, .035]), .06)
    return v.mesh()


ring_bead = lambda: join([tube(C3((0, 0, .98), (0, 0, 1.6), (0, 0, 2.40)), LIN(.085, .055, 15), 10), ball((0, 0, 2.55), .15, 14)])


def lamp_case(vox=.036):
    """A street lamp's head, off its post, on an arm. Its glass is open: lamp_fire burns in it."""
    c = (0, 2.55)
    v = Mud((-1.45, 1.45), (-.05, 4.05), (-2.05, 2.55), vox)
    v.add(v.lathe([(-1.55, .60), (-1.45, .98), (-1.18, 1.05), (-1.10, .90), (-1.02, .30)], c), .02)
    v.add(v.lathe([(1.02, .95), (1.10, 1.32), (1.26, 1.32), (1.75, .58), (1.82, .34), (1.98, .34)], c), .02)
    v.add(v.egg((c[0], c[1], 2.18), (.28,) * 3), .06)
    for k in range(6):
        a = TAU * k / 6 + .3
        v.add(v.worm([(c[0] + .86 * math.cos(a), c[1] + .86 * math.sin(a), -1.2), (c[0] + .98 * math.cos(a), c[1] + .98 * math.sin(a), 1.12)], .095), .03)
    v.add(v.box((-.75, .75), (0, .38), (-1.0, 1.0), .14))
    v.add(v.worm(C3((0, .25, -.55), (0, .75, -1.35), (0, 1.6, -1.42)), .21), .10)
    v.add(v.worm([(0, .25, .55), (0, 1.75, 1.16)], .17), .08)
    return v.mesh()


lamp_fire = lambda: flame((0, 2.55, -1.02), .82, .034)


def cannon(vox=.040):
    """A stub of a toy cannon under the barrel, a bomb sitting in it. Its rings: cannon_rings; the bomb is this kit's own."""
    v = Mud((-3.6, 4.2), (-2.05, 2.05), (-4.5, .05), vox)
    z = -2.35
    v.add(v.lathe([(-2.9, .80), (-2.65, 1.45), (-2.2, 1.78), (-1.0, 1.72), (3.2, 1.52), (3.9, 1.62)], (0, z), 'x'))
    v.add(v.egg((-3.05, 0, z), (.42,) * 3), .10)
    v.add(v.box((-2.0, 2.0), (-.75, .75), (-1.0, 0), .14), .12)
    v.cut(v.rodx(0, z, 1.24, -1.4, 9), .08)
    v.add(v.worm(C3((-1.9, 0, -3.9), (-2.35, 0, -4.22), (-3.1, 0, -4.10)), LIN(.26, .16, 15)), .10)                                       # a lever to let it off
    return v.mesh()


cannon_rings = lambda: join([bush([(x - .26, r - .2), (x - .26, r + .14), (x - .14, r + .24), (x + .14, r + .24), (x + .26, r + .14), (x + .26, r - .2)], 'x', (0, 0, -2.35), 100) for x, r in ((-1.0, 1.72), (1.2, 1.62), (3.72, 1.62))])
_load = lambda f: (lambda: at(f(), (2.75, 0, -2.35), (0, 62, 0), scale=.70))


def boing_stock():
    """A spring between two pads, to take what comes back."""
    return at(boing(4.5, .21, 1.05, -1.9, 1.9), (-2.75, 0, 0), (0, 90, 0))


boing_ends = lambda: at(join([bush([(z - .30, .02), (z - .30, 1.38), (z - .16, 1.54), (z + .16, 1.54), (z + .30, 1.38), (z + .30, .02)], 'z', n=80) for z in (-2.35, 2.35)]), (-2.75, 0, 0), (0, 90, 0))


def boing_butt(vox=.040):
    v = Mud((-6.5, -5.2), (-1.35, 1.35), (-2.8, 2.6), vox)
    v.add(v.box((-6.35, -5.3), (-1.15, 1.15), (-2.55, 2.35), .42))
    for z in LIN(-1.9, 1.7, 6):
        v.cut(v.capsule((-6.42, -2, z), (-6.42, 2, z), .13), .06)
    return v.mesh()


def ribbon(vox=.03):
    """Two tails of striped tape and the loop the coin hangs from."""
    v = Mud((-.95, .95), (-.45, .45), (-1.75, .06), vox)
    v.add(v.hoop((0, 0, -.34), .27, .085))
    for s in (1, -1):
        v.add(v.plate([(s * .06, -.52), (s * .42, -1.55)], .055, .02, y=s * .07, width=.52), .02)
    v.add(v.box((-.36, .36), (-.16, .16), (-.72, -.46), .06), .03)
    return v.mesh()


# name: (its solid, its material on the sheet, blood on it 0..1: none here, that is Blood's)
SHEET = dict(fat_star=(fat_star, 'toy_yellow', 0), pipe=(lambda: at(pipe(), turn=(28, 0, 0)), 'toy_blue', 0), grump=(grump, 'toy_red', 0), bomb=(bomb, 'fuse_black', 0), windup=(windup, 'tin_money', 0), coin=(coin, 'tin_money', 0),
             chest=(chest, 'honey_log', 0), spike_log=(spike_log, 'honey_log', 0), boing=(boing, 'tin_grey', 0), pointer=(pointer, 'glove', 0), cloud=(cloud, 'cloud_stuff', 0), daisy=(daisy, 'sunset', 0),
             anchor=(anchor, 'castle_block', 0), toy_key=(toy_key, 'toy_blue', 0), torch=(torch, 'honey_log', 0), column=(lambda: at(column(), turn=(24, 0, 0)), 'toy_red', 0))
WITH = dict(pipe=[('pipe_lip', lambda: at(pipe_lip(), turn=(28, 0, 0)), 'toy_yellow'), ('pipe_bolts', lambda: at(pipe_bolts(), turn=(28, 0, 0)), 'toy_red')], grump=[('grump_loop', grump_loop, 'tin_grey'), ('grump_eyes', grump_eyes, 'eye_white'), ('grump_dots', grump_dots, 'fuse_black')],
            bomb=[('bomb_collar', bomb_collar, 'tin_grey'), ('bomb_fuse', bomb_fuse, 'glove'), ('bomb_spark', bomb_spark, 'flame'), ('patch', patch, 'toy_red')], chest=[('chest_iron', chest_iron, 'toy_blue'), ('chest_lock', chest_lock, 'tin_money')], spike_log=[('log_cones', log_cones, 'tin_grey')],
            boing=[('boing_pads', boing_pads, 'toy_red')], pointer=[('pointer_cuff', pointer_cuff, 'toy_red')], daisy=[('daisy_eye', daisy_eye, 'toy_yellow'), ('daisy_stalk', daisy_stalk, 'toy_green')], anchor=[('anchor_ring', anchor_ring, 'tin_grey')],
            torch=[('torch_dish', torch_dish, 'tin_money'), ('torch_fire', flame, 'flame')])
ATTACH = dict(
    horn=dict(tag='Honker', place='muzzle', size=2, does=dict(hurt=1.12, kick=1.1, spread=1.1, long=7), parts=[('bell', horn, 'toy_yellow', 0), ('bands', horn_bands, 'toy_red', 0), ('bulb', horn_bulb, 'fuse_black', 0)]),
    ring=dict(tag='Star Ring', place='top', size=1, does=dict(sight=(0, 0, 2.55)), parts=[('hoop', ring_sight, 'toy_red', 0), ('bead', ring_bead, 'toy_yellow', 0)]),
    lamp=dict(tag='Street Lamp', place='side', size=1, does=dict(light=1), parts=[('case', lamp_case, 'fuse_black', 0), ('fire', lamp_fire, 'flame', 0)]),
    cannon=dict(tag='Toy Cannon', place='under', size=3, does=dict(fires='Rocket', ammo='RocketAmmo', wait=40), parts=[('tube', cannon, 'toy_green', 0), ('rings', cannon_rings, 'toy_yellow', 0), ('bomb', _load(bomb), 'fuse_black', 0), ('collar', _load(bomb_collar), 'tin_grey', 0), ('fuse', _load(bomb_fuse), 'glove', 0), ('spark', _load(bomb_spark), 'flame', 0)]),
    boing=dict(tag='Boing Stock', place='stock', size=2, does=dict(kick=.5), parts=[('coil', boing_stock, 'tin_grey', 0), ('ends', boing_ends, 'toy_yellow', 0), ('butt', boing_butt, 'toy_blue', 0)]),
    penny=dict(tag='Lucky Coin', place='charm', size=1, does={}, parts=[('coin', lambda: at(coin(), (0, 0, -2.75), scale=.62), 'tin_money', 0), ('ribbon', ribbon, 'picnic', 0)]))
