"""Fittings for Zhaork and Vultesh 64: a jukebox with no pictures. All of this is ours, made from what it is and what its songs are called (docs/mods/zhaork/KIT.md); nothing here is copied, and nothing could be.
An old set, left on. In cm, facing -y, up +z, middle at 0; long ones along +x.

    from forge2.forged.mods.zhaork import parts as P
ATTACH: what it would put on a gun, each standing as forge2/mounts.py says its place stands."""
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


def ball(c, r, n=22, flat=1.0):
    t = L(0, math.pi, n)
    v, f, b = turned([(-r * math.cos(a), r * math.sin(a)) for a in t], n=n * 2)
    return (v * (1, flat, 1) + np.asarray(c, float)).astype(np.float32), f, b


def disc(r, n=120):
    return [(r * math.cos(a), r * math.sin(a)) for a in L(0, 2 * math.pi, n, endpoint=False)]


# ================================================================ what the sound comes out of
def horn(long=5.6, mouth=2.35, throat=.34, petals=9, vox=.040):
    """A gramophone's horn along x, in nine leaves with a seam up each; open all the way down."""
    v = Vol((-.15, long + .25), (-mouth - .35, mouth + .35), (-mouth - .35, mouth + .35), vox)
    t = np.clip(v.x / long, 0, 1)
    R = (throat + .16 + (mouth - throat - .16) * t ** 2.7).astype(np.float32)
    th = np.arctan2(v.Z[0], v.Y[0])
    lobe = np.abs(np.sin(th * petals / 2)).astype(np.float32)
    rho = np.hypot(v.Y, v.Z)
    out = R[:, None, None] * (1 + (.12 * t ** 2).astype(np.float32)[:, None, None] * (lobe[None] - .55))
    wall = np.float32(.10 + .05 * (1 - t))[:, None, None]
    v.add(v.meet(np.broadcast_to(np.minimum(out - rho, rho - (out - wall)), v.F.shape), np.broadcast_to(np.minimum(v.X, long - v.X + .16 * lobe[None] - .08), v.F.shape), .02))
    seam = np.float32(.045) - np.abs(np.abs(np.sin(th * petals / 2)) * 2 / petals * rho[0])
    v.add(v.meet(np.broadcast_to(seam[None], v.F.shape), np.broadcast_to(np.minimum(np.minimum(out + .06 - rho, rho - out + .06), np.minimum(v.X - .8, long - .05 - v.X)), v.F.shape)), .03)
    v.add(v.meet(v.rodx(0, 0, .72, 0, .55, .08), np.broadcast_to(rho - throat, v.F.shape)))
    v.add(v.meet(v.rodx(0, 0, .80, .72, .92, .06), np.broadcast_to(rho - throat, v.F.shape)))
    v.cut(v.rodx(0, 0, throat, -1, .9), .03)
    return v.mesh()


def loudspeaker(vox=.032):
    """A cone in a pressed frame: ribs of the basket seen past its edge, the paper puckered round the rim (the_cone, dust_cap)."""
    v = Clay((-2.3, 2.3), (-.55, 1.55), (-2.3, 2.3), vox)
    q = np.hypot(v.X, v.Z)
    v.add(v.meet(np.broadcast_to(np.minimum(2.15 - q, q - 1.72), v.F.shape), np.broadcast_to(np.minimum(v.Y + .30, .02 - v.Y), v.F.shape), .06))
    for k in range(8):
        a = 2 * math.pi * k / 8
        c, s = math.cos(a), math.sin(a)
        v.cut(v.rody(1.95 * c, 1.95 * s, .10, -2, 2), .03)
        a += math.pi / 8
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.85 * c, -.05, 1.85 * s), (1.35 * c, .80, 1.35 * s), (.75 * c, .95, .75 * s)], [.16, .13, .16]), .05)
    v.add(v.rody(0, 0, .92, .85, 1.45, .10)).add(v.rody(0, 0, 1.08, 1.0, 1.12, .04))
    return v.mesh()


def the_cone(vox=.030):
    v = Clay((-1.85, 1.85), (-.5, 1.1), (-1.85, 1.85), vox)
    q = np.hypot(v.x[:, None], v.z[None])
    th = np.arctan2(v.z[None], v.x[:, None])
    y = np.interp(q, [0, .40, .62, 1.32, 1.42, 1.56, 1.70, 1.80], [.78, .78, .72, -.02, -.06, -.26, -.10, -.08]) + .022 * np.sin(th * 40) * np.clip((q - 1.36) * 9, 0, 1) + .014 * np.sin(q * 46) * (q < 1.3)
    v.add(v.meet(np.broadcast_to(.05 - np.abs(v.Y - np.float32(y)[:, None, :]), v.F.shape), np.broadcast_to(np.float32(1.78 - q)[:, None, :], v.F.shape)))
    return v.mesh()


def dust_cap():
    return ball((0, .62, 0), .48, flat=.62)


def organ(vox=.034):
    """Five pipes off the church (song 36): mouths cut in their feet, a carved shoe under them all."""
    v = Clay((-2.0, 2.0), (-.65, .75), (-2.6, 2.6), vox)
    for k in range(5):
        x, r, h = -1.44 + k * .72, .33 - .02 * abs(k - 2), (1.35, 1.85, 2.45, 2.05, 1.55)[k]
        v.add(v.worm([(x, 0, -1.95), (x, 0, -1.30)], [.10, r]))
        v.add(v.meet(np.broadcast_to(r - np.hypot(v.X - np.float32(x), v.Y), v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.30, h - v.Z), v.F.shape), .02))
        v.add(v.meet(np.broadcast_to(r + .05 - np.hypot(v.X - np.float32(x), v.Y), v.F.shape), np.broadcast_to(np.minimum(v.Z - h + .14, h - v.Z), v.F.shape), .02))
        v.cut(v.meet(np.broadcast_to(r - .07 - np.hypot(v.X - np.float32(x), v.Y), v.F.shape), np.broadcast_to(v.Z + 1.05, v.F.shape)), .02)      # hollow
        v.cut(v.plate([(x - r * .72, -1.12), (x + r * .72, -1.12), (x + r * .60, -.80), (x, -.62), (x - r * .60, -.80)], .4, .02, y=-.45), .02)              # its mouth
        v.add(v.box((x - r * .80, x + r * .80), (-r - .10, -r + .10), (-1.24, -1.12), .03), .02)
        for s in (1, -1):
            v.add(v.box((x + s * r * .86 - .04, x + s * r * .86 + .04), (-r - .06, -r * .2), (-1.24, -.66), .02), .02)
    v.add(v.box((-1.95, 1.95), (-.55, .55), (-2.45, -1.90), .08)).add(v.box((-1.85, 1.85), (-.62, .30), (-2.12, -2.02), .03), .02)
    for x in (-1.56, -.78, 0, .78, 1.56):
        v.add(v.egg((x, -.55, -2.28), (.13, .08, .11)), .03)
    return v.mesh()


# ================================================================ what is inside it
def valve_guts(vox=0):
    """A valve: its base with eight pins, the plate and the grid, wires, a getter (valve_glass goes over it)."""
    out = [turned([(-2.35, 0), (-2.35, .74), (-2.28, .80), (-1.72, .80), (-1.66, .76), (-1.40, .76), (-1.36, .70), (-1.36, 0)], axis='z', n=48)]
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8
        out.append(at(turned([(-2.90, .0), (-2.90, .05), (-2.85, .075), (-2.3, .075), (-2.3, 0)], axis='z', n=12), (.52 * math.cos(a), .52 * math.sin(a), 0)))
    out.append(turned([(-2.92, 0), (-2.92, .13), (-2.3, .16), (-2.3, 0)], axis='z', n=16))
    v = Vol((-.55, .55), (-.40, .40), (-1.3, 1.25), .030)
    v.add(v.box((-.42, .42), (-.24, .24), (-.90, .75), .06)).cut(v.box((-.36, .36), (-.18, .18), (-2, 2), .04))
    for z in (-.6, -.1, .4):
        v.cut(v.box((-.20, .20), (-2, 2), (z - .12, z + .12)), r=.03)
    for s in (1, -1):
        v.add(v.box((s * .47 - .06, s * .47 + .06), (-.05, .05), (-1.25, .95), .02))
    v.add(v.rody(0, 0, .001, 0, .01))
    out.append(v.mesh())
    for z in (.98, -1.05):
        out.append(at(turned([(-.035, 0), (-.035, .62), (.035, .62), (.035, 0)], axis='z', n=36), (0, 0, z)))
    out.append(at(turned([(1.35, 0), (1.35, .26), (1.40, .26), (1.40, 0)], axis='z', n=24), (0, 0, 0)))
    return join(out)


GLASS = spline([(-1.36, .70), (-1.1, .84), (-.6, .93), (.2, .93), (.8, .85), (1.25, .64), (1.5, .38), (1.62, .20), (1.80, .11), (2.05, .02)], 8)


def valve_glass():
    return turned([(-1.36, 0)] + [tuple(q) for q in GLASS] + [(2.05, 0)], axis='z', n=72)


def valve_crown():
    """The silver smoke inside the top of the glass."""
    return turned([(.82, 0), (.80, .80)] + [(z, r + .012) for z, r in GLASS if .80 < z < 1.60] + [(1.60, 0)], axis='z', n=72)


def broken_glass(vox=.028):
    """What is left of one after it has been dropped: a jagged cup round the foot."""
    v = Vol((-1.05, 1.05), (-1.05, 1.05), (-1.45, 1.2), vox)
    r = np.interp(v.z, GLASS[:, 0], GLASS[:, 1]).astype(np.float32)[None, None]
    q, th = np.hypot(v.X, v.Y), np.arctan2(v.Y[:, :, 0], v.X[:, :, 0])
    k = (th / (2 * math.pi) % 1) * 11
    f = np.abs(k - np.floor(k) - .5) * 2
    top = -.95 + 1.15 * f * (.35 + .65 * np.abs(np.sin(np.floor(k) * 2.3))) + 1.15 * np.exp(-((k - 2.5) / 1.5) ** 2)
    v.add(v.meet(np.broadcast_to(.035 - np.abs(q - r + .03), v.F.shape), np.broadcast_to(np.minimum(np.float32(top)[:, :, None] - v.Z, v.Z + 1.38) * .7, v.F.shape), .01))
    return v.mesh()


def valve_fire():
    """The heater, which is what you see at night."""
    P = []
    for k in range(9):
        z = L(-.8, .68, 9)[k]
        P += [(-.11 if k % 2 else .11, 0, z), (.11 if k % 2 else -.11, 0, z)]
    return tube(np.array(P, float), .035, 8)


def valve_wire():
    """The heater as it is seen through the glass, from three sides: it has to lie in the glass, a baked picture cannot be looked into."""
    out = []
    for a in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 - 2.094):
        lie = lambda z, s: (float(np.interp(z, GLASS[:, 0], GLASS[:, 1])) + .004) * np.array([math.cos(a + s), math.sin(a + s), 0]) + (0, 0, z)
        P = []                                                         # two tall hairpins. A zigzag here made the three of them footballs with laces
        for k, s in enumerate((-.30, -.10, .10, .30)):
            P += [lie(z, s) for z in (L(-.98, .60, 12) if k % 2 == 0 else L(.60, -.62, 12))]
        out.append(tube(np.array(P, float), .034, 8))
        for s in (-.55, .55):                                          # and the two posts it is strung between
            Q = [(float(np.interp(z, GLASS[:, 0], GLASS[:, 1])) * math.cos(a + s), float(np.interp(z, GLASS[:, 0], GLASS[:, 1])) * math.sin(a + s), z) for z in L(-1.1, .74, 12)]
            out.append(tube(np.array(Q), .018, 6))
    return join(out)


def reel(vox=.026):
    """Three windows in a spool of pressed brass (reel_tape is wound on it)."""
    v = Vol((-2.2, 2.2), (-.50, .50), (-2.2, 2.2), vox)
    for y in (-.36, .36):
        v.add(v.rody(0, 0, 2.05, y - .05, y + .05, .03))
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        f = lambda r, d: (r * math.cos(a + d), r * math.sin(a + d))
        W = [f(1.72, d) for d in L(-.72, .72, 24)] + spline([f(1.60, .80), f(1.05, .62), f(.80, 0), f(1.05, -.62), f(1.60, -.80)], 6).tolist()
        v.cut(v.plate(W, 9, r=0), r=.03)
        v.cut(v.rody(*f(1.35, math.pi / 3), .085, -9, 9), .02)
    v.add(v.rody(0, 0, .62, -.42, .42, .05))
    v.cut(v.rody(0, 0, .20, -9, 9), .03)
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        v.cut(v.capsule((.16 * math.cos(a), -2, .16 * math.sin(a)), (.33 * math.cos(a), -2, .33 * math.sin(a)), .0))
        v.cut(v.plate([(0, 0), (.34 * math.cos(a), .34 * math.sin(a))], 9, r=0, width=.12), r=.02)
    v.add(v.plate(disc(2.05), .42, r=.0) * 0 - 9)
    return v.mesh()


def reel_tape():
    v, f, b = turned([(-.29, .55), (-.29, 1.62), (.29, 1.62), (.29, .55), (-.29, .55)], axis='y', n=90)
    loose = tube(C3((1.62, 0, 0), (1.70, 0, -.7), (1.95, 0, -1.5), (1.75, 0, -2.35), (2.25, 0, -2.75)), .02, 4)
    p = np.array(loose[0])
    p[:, 1] = np.where(p[:, 1] > 0, .25, -.25)
    return join([(v, f, b), (p.astype(np.float32), loose[1], loose[2])])


def pinned_drum(vox=.030):
    """A music box: the drum with its pins (box_comb: the steel teeth they pluck)."""
    v = Clay((-2.4, 2.4), (-1.1, 1.1), (-1.1, 1.1), vox)
    v.add(v.rodx(0, 0, .82, -1.95, 1.95, .04)).add(v.rodx(0, 0, .95, -2.1, -1.95, .03)).add(v.rodx(0, 0, .95, 1.95, 2.1, .03)).add(v.rodx(0, 0, .22, -2.35, 2.35, .04))
    rng = np.random.default_rng(6)
    for k in range(26):
        x, a = -1.80 + 3.6 * k / 25, rng.uniform(0, 6.28)
        for _ in range(rng.integers(3, 7)):
            a += rng.uniform(.5, 1.6)
            v.add(v.worm([(x, .80 * math.cos(a), .80 * math.sin(a)), (x, .96 * math.cos(a), .96 * math.sin(a))], [.045, .032]))
    for k in range(20):
        a = 2 * math.pi * k / 20
        v.cut(v.capsule((-2.3, .97 * math.cos(a), .97 * math.sin(a)), (-1.93, .97 * math.cos(a), .97 * math.sin(a)), .075), .01)
    return v.mesh()


def box_comb(vox=.028):
    v = Vol((-2.25, 2.25), (-2.45, -.85), (-1.35, -.05), vox)
    v.add(v.box((-2.1, 2.1), (-2.35, -1.80), (-1.25, -.55), .05)).add(v.box((-2.0, 2.0), (-2.30, -.98), (-.62, -.50), .02))
    for k in range(25):
        x = -1.80 + 3.6 * (k + .5) / 25
        v.cut(v.box((x - .022, x + .022), (-2.0 + .30 * k / 25, 9), (-.9, .2)), r=.01)
    for x in (-1.6, 0, 1.6):
        v.add(v.meet(np.broadcast_to(.20 - np.hypot(v.X - np.float32(x), v.Y + 2.08), v.F.shape), np.broadcast_to(np.minimum(v.Z + .7, -.42 - v.Z), v.F.shape), .03))
        v.cut(v.box((x - .16, x + .16), (-2.10, -2.06), (-.48, 0)))
    return v.mesh()


# ================================================================ what you touch
def record(r=2.0, vox=.026):
    """A side of shellac, a bite out of its edge (record_label)."""
    b = Board((-2.1, 2.1), (-2.1, 2.1), 100)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k - 2.1
    q = np.hypot(x, y)
    h = np.where((q > .80) & (q < 1.92), .028 * np.sin(q * 2 * math.pi / .075), 0) + np.where(q > 1.92, .04, 0)
    for a in (1.12, 1.42, 1.66):
        h = np.where(np.abs(q - a) < .022, -.03, h)
    P = disc(r, 200)
    c = np.array([1.55, 1.42])
    bite = [p for p in P if np.hypot(*(np.array(p) - c)) > .34]
    k = next(i for i in range(len(P)) if P[i] not in bite)
    P = bite[:k] + [(1.30, 1.50), (1.36, 1.30), (1.24, 1.16), (1.45, 1.10), (1.56, 1.22)][::-1] + bite[k:]
    part = relief(b, P, .10, .05, extra=h, vox=vox, round_=.03)
    return part


def record_label():
    v = Vol((-.85, .85), (-.25, .05), (-.85, .85), .02)
    v.add(v.rody(0, 0, .72, -.17, -.05, .01)).cut(v.rody(0, 0, .58, -9, -.155)).add(v.rody(0, 0, .55, -.17, -.05)).cut(v.rody(0, 0, .08, -9, 9))
    return v.mesh()


def tuner(vox=.026):
    """The big knob: a skirt cut into sixty-four, a fluted grip, a finger-hole worn in it."""
    v = Clay((-1.95, 1.95), (-1.5, .25), (-1.95, 1.95), vox)
    q = np.hypot(v.X, v.Z)
    prof = np.interp(v.y, [-1.4, -1.25, -.62, -.55, -.30, .0, .2], [.98, 1.08, 1.16, 1.22, 1.62, 1.82, 1.82]).astype(np.float32)
    v.add(v.meet(np.broadcast_to(prof[None, :, None] - q, v.F.shape), np.broadcast_to(np.minimum(v.Y + 1.4, .2 - v.Y), v.F.shape), .06))
    for k in range(18):
        a = 2 * math.pi * k / 18
        v.cut(v.worm([(1.17 * math.cos(a), -1.6, 1.17 * math.sin(a)), (1.25 * math.cos(a), -.60, 1.25 * math.sin(a))], .095), .03)
    for k in range(64):
        a = 2 * math.pi * k / 64
        r0 = 1.46 if k % 8 == 0 else 1.60
        v.cut(v.worm([(r0 * math.cos(a), -.44 + .30 * (r0 - 1.36), r0 * math.sin(a)), (1.86 * math.cos(a), -.02, 1.86 * math.sin(a))], .024), .008)
    v.cut(v.rody(0, 0, .74, -9, -1.30), .05)
    v.cut(v.egg((.36, -1.40, .40), (.27, .20, .27)), .06)
    v.add(v.plate([(-.05, .70), (.05, .70), (.03, .15), (-.03, .15)], .05, .01, y=-1.32), .01)
    return v.mesh()


def tone_arm():
    """The arm, the head and its needle, a weight behind (arm_needle)."""
    P = C3((2.6, 0, .25), (1.6, 0, .35), (.4, 0, .22), (-1.0, 0, .02), (-1.75, 0, -.10))
    out = [tube(P, L(.17, .115, len(P)), 16)]
    out.append(at(turned([(0, 0), (0, .36), (.08, .42), (.62, .42), (.70, .36), (.70, 0)], n=36), (2.35, 0, .27)))
    out.append(at(turned([(-.7, 0), (-.7, .62), (-.6, .66), (-.15, .66), (-.1, .30), (.55, .28), (.6, 0)], axis='z', n=44), (1.55, 0, -.15)))
    v = Vol((-3.0, -1.4), (-.60, .60), (-.75, .35), .026)
    v.add(v.plate([(-1.5, .12), (-1.6, -.30), (-2.3, -.52), (-2.85, -.42), (-2.90, -.12), (-2.5, .16)], .36, r=.10))
    v.cut(v.box((-2.6, -1.9), (-.18, .18), (.02, 9), .05), r=.03)
    for y in (-.36, .36):
        for x in (-2.4, -2.1, -1.8):
            v.cut(v.rody(x, -.18, .06, y - .06, y + .06), .01)
    out.append(v.mesh())
    return join(out)


def arm_needle():
    return join([tube([(-2.55, 0, -.42), (-2.62, 0, -.72), (-2.74, 0, -1.10), (-2.78, 0, -1.24)], [.085, .07, .045, .004], 14), at(turned([(-.1, 0), (-.1, .13), (.1, .13), (.1, 0)], axis='z', n=6), (-2.55, 0, -.52))])


def forks(vox=.028):
    """Two tuning forks on one foot, not quite the same note."""
    v = Clay((-1.7, 1.7), (-.45, .45), (-2.7, 2.7), vox)
    for x, h, w in ((-.72, 2.5, .40), (.72, 2.05, .40)):
        for s in (1, -1):
            v.add(v.box((x + s * w - .115, x + s * w + .115), (-.15, .15), (-.45, h), .03))
        t = L(math.pi, 2 * math.pi, 20)
        v.add(v.worm(np.c_[x + w * np.cos(t), 0 * t, -.45 + w * np.sin(t)], .145), .05)
        v.add(v.worm([(x, 0, -.80), (x, 0, -1.85)], [.13, .105]), .05).add(v.egg((x, 0, -1.02), (.18, .18, .09)), .03)
    v.add(v.box((-1.45, 1.45), (-.36, .36), (-2.45, -1.85), .10)).cut(v.box((-1.25, 1.25), (-9, 9), (-2.30, -2.02), .06), .04)
    return v.mesh()


def listening(vox=.030):
    """An ear, in a brass ring. It is not decoration; it is how the thing knows you are there (ear_ring)."""
    v = Clay((-1.55, 1.55), (-1.0, .40), (-2.1, 2.1), vox)
    E = [(.35, -1.55), (.05, -1.70), (-.28, -1.42), (-.42, -.85), (-.30, -.30), (-.10, .10)]
    v.add(v.meet(v.egg((.05, .0, .10), (1.18, .50, 1.72)), np.broadcast_to(.22 - v.Y, v.F.shape)))
    v.add(v.egg((-.05, -.12, -1.32), (.50, .34, .46)), .16)                                            # lobe
    v.cut(v.egg((.10, -.62, .22), (.86, .42, 1.25)), .10)
    v.add(v.worm(C3((-.55, -.32, .02), (-.30, -.44, .20), (-.62, -.40, .80), (-.55, -.42, 1.32), (.10, -.40, 1.62), (.78, -.38, 1.25), (1.04, -.34, .45), (.90, -.32, -.35), (.52, -.30, -.95), (.10, -.28, -1.35)), np.interp(L(0, 1, 64), [0, .1, .3, .8, 1], [.08, .14, .20, .17, .20])), .09)      # the rolled edge
    v.add(v.worm(C3((-.12, -.34, 1.02), (.36, -.38, .92), (.62, -.36, .40), (.56, -.36, -.22), (.18, -.36, -.72), (-.22, -.36, -.66)), np.interp(L(0, 1, 36), [0, .3, 1], [.10, .17, .15])), .09)       # the fold inside it
    v.add(v.worm(C3((.20, -.34, 1.18), (.50, -.38, .80), (.62, -.36, .40)), [.10] * 14 + [.12]), .08)
    v.add(v.egg((-.60, -.34, -.18), (.20, .24, .28), turn=-20), .08)                                     # the flap in front of the hole
    v.cut(v.egg((-.12, -.42, -.12), (.32, .60, .30)), .06)                                              # and the hole goes in
    return v.mesh()


def ear_ring():
    v = Vol((-2.0, 2.0), (-.45, .60), (-2.5, 2.5), .032)
    e = np.hypot(v.X / 1.55, v.Z / 2.08)
    v.add(v.meet(np.broadcast_to(np.minimum((1.16 - e) * 1.6, (e - .90) * 1.6), v.F.shape), np.broadcast_to(np.minimum(v.Y + .06, .45 - v.Y), v.F.shape), .07))
    v.add(v.meet(np.broadcast_to((1.0 - e) * 1.6, v.F.shape), np.broadcast_to(np.minimum(v.Y - .15, .42 - v.Y), v.F.shape)))
    for k in range(10):
        a = 2 * math.pi * (k + .5) / 10
        x, z = 1.55 * 1.03 * math.cos(a), 2.08 * 1.03 * math.sin(a)
        v.cut(v.rody(x, z, .115, -9, .02), .02).cut(v.box((x - .10, x + .10), (-9, .06), (z - .02, z + .02)))
    return v.mesh()


def jack_coil():
    """Song 59, more or less: a cloth cable that has wound itself up, and its plug (coil_jack)."""
    t = L(0, 2 * math.pi * 6.5, 520)
    R = 1.15 + .10 * np.sin(t * .37)
    P = np.c_[R * np.cos(t), -.55 + 1.1 * t / t[-1] + .05 * np.sin(t * 2.3), R * np.sin(t)]
    tail = C3(P[-1], P[-1] + (.25, .10, -.9), (1.55, .3, -1.65), (2.05, .1, -1.55), (2.45, 0, -1.1))
    head = C3((-.55, -.95, -1.95), (-.9, -.85, -1.55), P[0] + (.1, -.15, .4), P[0])
    return tube(np.vstack([head, P, tail]), .135, 10)


def coil_jack():
    j = turned([(0, 0), (0, .15), (.35, .26), (1.05, .26), (1.10, .16), (1.12, .105), (1.75, .105), (1.78, .07), (1.84, .07), (1.87, .105), (2.02, .105), (2.10, .06), (2.18, .10), (2.30, .02), (2.31, 0)], n=26)
    return at(at(j, turn=(0, -62, 0)), (2.38, 0, -1.2), turn=(0, 0, 0))


def arch(vox=.030):
    """The front of the cabinet, whole (arch_cloth behind it)."""
    b = Board((-2.0, 2.0), (-2.0, 2.0), 80)
    K.horn_rays(b, (0, 0), 1.9)
    up = b.raised.copy()
    out = [(-1.9, -1.786)] + [(1.9 * max(-1.0, min(1.0, math.sin(a))), 1.9 * (-.10 + 1.04 * math.cos(a))) for a in L(-math.pi / 2, math.pi / 2, 60)] + [(1.9, -1.786)]
    v = Vol((-2.0, 2.0), (-.45, .10), (-2.0, 2.0), vox)
    from scipy import ndimage as nd
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    d = nd.distance_transform_edt(up > .5) / b.k - nd.distance_transform_edt(up <= .5) / b.k
    D = nd.map_coordinates(d, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1).astype(np.float32)
    v.add(v.meet(np.broadcast_to(D[:, None, :], v.F.shape), np.broadcast_to(np.minimum(v.Y + .36, .05 - v.Y), v.F.shape), .05))
    return v.mesh()


def arch_cloth():
    out = [(-1.8, -1.70)] + [(1.8 * math.sin(a), 1.8 * (-.10 + 1.04 * math.cos(a))) for a in L(-math.pi / 2, math.pi / 2, 60)] + [(1.8, -1.70)]
    v = Vol((-1.9, 1.9), (-.25, .15), (-1.9, 1.9), .04)
    d = v.side(out)
    v.add(v.meet(np.broadcast_to(d[:, None, :], v.F.shape), np.broadcast_to(np.minimum(v.Y + .05 + .10 * np.clip(d[:, None, :], 0, 1), .08 - v.Y), v.F.shape)))
    return v.mesh()


# ================================================================ on a gun
def horn_muzzle():
    """The horn, with a clamp to hold it on a barrel. The shot comes out of the middle of it."""
    v = Vol((-.1, 2.3), (-1.35, 1.35), (-1.35, 1.75), .045)
    v.add(v.rodx(0, 0, 1.05, 0, 2.1, .10)).add(v.box((.35, 1.75), (-.28, .28), (.8, 1.62), .06), r=.05)
    v.cut(v.rodx(0, 0, .58, -1, 9), r=.04).cut(v.box((-9, 9), (-.04, .04), (.5, 9)))
    for x in (.70, 1.40):
        v.add(v.rody(x, 1.25, .16, -.45, .45, .03))
    return join([v.mesh(), at(horn(7.2, 2.6, .50, 9, .050), (1.6, 0, 0))])


def fork_sight(vox=.030):
    """A tuning fork stood up on a rail. Aim between the prongs; when they are both still it is on."""
    v = Vol((-2.3, 2.3), (-1.2, 1.2), (-.1, 4.4), .038)
    v.add(v.box((-2.0, 2.0), (-.72, .72), (0, .55), .10))
    for x in (-1.35, 1.35):
        v.cut(v.box((x - .22, x + .22), (-9, 9), (-9, .20)), r=.04)
    for s in (1, -1):
        v.add(v.box((1.05, 1.40), (s * .62 - .12, s * .62 + .12), (1.65, 4.1), .04))
        for z in (3.0, 3.35, 3.7):
            v.cut(v.box((.9, 1.6), (s * .62 - .03 + s * .11, s * .62 + .03 + s * .11), (z - .05, z + .05)), r=.01)
    t = L(math.pi, 2 * math.pi, 16)
    for a, e in zip(t, t[1:]):
        v.add(v.capsule((1.225, .62 * math.cos(a), 1.65 + .62 * math.sin(a)), (1.225, .62 * math.cos(e), 1.65 + .62 * math.sin(e)), .17), r=.03)
    v.add(v.capsule((1.225, 0, .4), (1.225, 0, 1.1), .19), r=.08)
    v.add(v.box((1.12, 1.33), (-.03, .03), (1.1, 2.55), .01))                                          # a hair of steel between them
    v.add(v.box((-1.75, -1.35), (-.62, .62), (.4, 3.05), .06), r=.05)                                   # and the rear leaf: a ring
    v.cut(v.rodx(0, 2.55, .30, -9, 0), r=.04).add(v.meet(v.rodx(0, 2.55, .56, -1.82, -1.28, .05), np.broadcast_to(np.hypot(v.Y, v.Z - 2.55) - .30, v.F.shape)))
    return v.mesh()


def _valves(k=.62):
    return [(-1.75, 0), (0, 0), (1.75, 0)], k


def valve_shelf():
    v = Vol((-3.1, 3.1), (-.1, 2.4), (-2.1, .1), .05)
    v.add(v.box((-2.9, 2.9), (0, 2.2), (-1.7, -.9), .10)).add(v.box((-2.9, 2.9), (0, .35), (-1.7, 1.0) if False else (-1.9, .0), .08), r=.05)
    for x in L(-2.4, 2.4, 9):
        v.cut(v.box((x - .12, x + .12), (2.0, 9), (-1.5, -1.1)), r=.03)
    for x in (-1.75, 0, 1.75):
        v.add(v.meet(np.broadcast_to(.68 - np.hypot(v.X - np.float32(x), v.Y - 1.25), v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.2, -.72 - v.Z), v.F.shape), .04))
    return v.mesh()


def _on_shelf(p):
    return join([at(p, (x, 1.25, .66), scale=s) for x, s in ((-1.75, .62), (0, .70), (1.75, .62))])


def reel_mag():
    """The spool under a magazine: what it feeds is wound up in there."""
    v = Vol((-3.6, 3.6), (-1.45, 1.45), (-6.2, .9), .06)
    v.add(v.box((-1.6, 1.6), (-1.25, 1.25), (-1.5, .7), .12)).cut(v.box((-1.25, 1.25), (-.92, .92), (-.6, 9), .08), r=.05)
    v.add(v.rody(0, -3.1, 2.75, -1.05, 1.05, .12), r=.15)
    for s in (1, -1):
        v.cut(v.rody(0, -3.1, 2.45, *((.86, 9) if s > 0 else (-9, -.86))), r=.06)
    v.cut(v.box((-9, 9), (-.60, .60), (-9, -5.55)), r=.05)
    return v.mesh()


def _spools(p):
    return join([at(p, (0, s * 1.02, -3.1), turn=(0, 0, 180 if s > 0 else 0), scale=1.10) for s in (1, -1)])


def needle_blade():
    """The needle, grown: it goes under a barrel and it is as long as a hand."""
    v = Vol((-2.6, 9.6), (-.75, .75), (-2.3, .1), .05)
    v.add(v.box((-2.3, 1.4), (-.55, .55), (-.75, 0), .10)).add(v.plate([(-2.4, -.55), (1.6, -.55), (3.2, -1.05), (3.2, -1.55), (1.0, -2.05), (-2.2, -1.75)], .60, r=.14), r=.08)
    for x in (-1.7, -1.2, -.7, -.2):
        for s in (1, -1):
            v.cut(v.rody(x, -1.25, .15, *((.50, 9) if s > 0 else (-9, -.50))), r=.03)
    v.cut(v.box((.4, 2.4), (-.10, .10), (-9, -1.5)), r=.03)
    return v.mesh()


def needle_steel():
    return at(turned([(2.6, 0), (2.6, .34), (3.4, .36), (3.5, .30), (4.2, .29), (4.3, .36), (4.5, .36), (4.6, .25), (7.6, .17), (9.0, .05), (9.4, .004)], n=30), (0, 0, -1.30))


def speaker_butt():
    v = Vol((-2.4, .1), (-2.0, 2.0), (-3.0, 3.0), .055)
    v.add(v.plate([(0, -2.2), (0, 2.2), (-.5, 2.7), (-2.0, 2.7), (-2.2, 2.4), (-2.2, -2.4), (-2.0, -2.7), (-.5, -2.7)], 1.75, r=.22))
    v.cut(v.rodx(0, 0, 1.52, -9, -1.45), r=.08)
    for z in (-2.32, 2.32):
        for y in L(-1.0, 1.0, 5):
            v.cut(v.capsule((-9, y - .12, z), (-2.0, y - .12, z), .07), r=.01)
    return v.mesh()


def _in_butt(p):
    return at(p, (-1.98, 0, 0), turn=(0, 0, -90), scale=.70)


def hung_record(p):
    return join([at(p, (0, 0, -3.35), scale=.92), at(p, (0, 0, -3.35), turn=(0, 0, 180), scale=.92)])           # a side each side


def record_chain():
    return join([chain([(0, 0, 0), (0, 0, -1.45)], .42, .05), tube([(.26 * math.sin(a), .0, -1.70 + .26 * math.cos(a)) for a in L(0, 2 * math.pi, 30, endpoint=False)], .045, 8, close=True)])


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(horn=((lambda: at(horn(), turn=(0, 0, -48))), 'dial_brass', 0), loudspeaker=(loudspeaker, 'magnet_iron', 0), valve=(valve_guts, 'magnet_iron', 0), organ=(organ, 'dial_brass', 0), listening=(listening, 'oxblood_bakelite', 0), record=(record, 'shellac', 0),
             reel=(reel, 'dial_brass', 0), pinned_drum=((lambda: at(pinned_drum(), turn=(24, 0, 0))), 'dial_brass', 0), tone_arm=(tone_arm, 'dial_brass', 0), tuner=(tuner, 'dial_brass', 0), forks=(forks, 'magnet_iron', 0), jack_coil=(jack_coil, 'grille_cloth', 0), arch=(arch, 'oxblood_bakelite', 0))
WITH = dict(loudspeaker=[('the_cone', the_cone, 'cone_paper'), ('dust_cap', dust_cap, 'cone_paper')], valve=[('valve_fire', valve_fire, 'valve_amber'), ('broken_glass', broken_glass, 'static_glass')], listening=[('ear_ring', ear_ring, 'dial_brass')], record=[('record_label', record_label, 'oxblood_bakelite')], reel=[('reel_tape', reel_tape, 'tape')],
            pinned_drum=[('box_comb', lambda: at(box_comb(), turn=(24, 0, 0)), 'magnet_iron')], tone_arm=[('arm_needle', arm_needle, 'magnet_iron')], jack_coil=[('coil_jack', coil_jack, 'dial_brass')], arch=[('arch_cloth', arch_cloth, 'grille_cloth')])

ATTACH = dict(
    horn=dict(tag='The Horn', place='muzzle', size=3, does=dict(long=8.8, spread=1.25, hurt=1.1), parts=[('horn', horn_muzzle, 'dial_brass', 0)]),
    fork=dict(tag='Tuning Fork Sight', place='top', size=2, does=dict(sight=(0, 0, 2.55)), parts=[('fork', fork_sight, 'magnet_iron', 0)]),
    valves=dict(tag='Three Valves', place='side', size=2, does=dict(light=1), parts=[('shelf', valve_shelf, 'magnet_iron', 0), ('glass', lambda: _on_shelf(valve_glass()), 'valve_smoke', 0), ('wire', lambda: _on_shelf(valve_wire()), 'hot_wire', 0), ('crowns', lambda: _on_shelf(valve_crown()), 'magnet_iron', 0), ('guts', lambda: _on_shelf(valve_guts()), 'oxblood_bakelite', 0)]),
    reels=dict(tag='Long Player', place='magazine', size=2, does=dict(more=30), parts=[('can', reel_mag, 'magnet_iron', 0), ('spool', lambda: _spools(reel()), 'dial_brass', 0), ('tape', lambda: _spools(join([turned([(-.29, .55), (-.29, 1.62), (.29, 1.62), (.29, .55), (-.29, .55)], axis='y', n=90)])), 'tape', 0)]),
    needle=dict(tag='The Needle', place='under', size=2, does=dict(blade=40), parts=[('head', needle_blade, 'oxblood_bakelite', 0), ('steel', needle_steel, 'magnet_iron', 0)]),
    speaker=dict(tag='Echo Butt', place='stock', size=3, does=dict(kick=.75), parts=[('box', speaker_butt, 'oxblood_bakelite', 0), ('frame', lambda: _in_butt(loudspeaker()), 'dial_brass', 0), ('cone', lambda: _in_butt(the_cone()), 'cone_paper', 0), ('cap', lambda: _in_butt(dust_cap()), 'cone_paper', 0)]),
    side=dict(tag='Side 64', place='charm', size=1, does={}, parts=[('disc', lambda: hung_record(record()), 'shellac', 0), ('label', lambda: hung_record(record_label()), 'oxblood_bakelite', 0), ('chain', record_chain, 'dial_brass', 0)]))
