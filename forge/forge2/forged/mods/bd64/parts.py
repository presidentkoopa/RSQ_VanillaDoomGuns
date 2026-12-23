"""Brutal Doom 64's own fittings: a soldier's tins and crates, and what he has pulled off things. Only Brutal Doom 64's. In cm, facing -y, up +z, middle at 0; long ones along +x.

    from forge2.forged.mods.bd64 import parts as P
    P.rocket_crate()  P.torn_cannon()  ...          each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)
ATTACH: what this mod puts on a gun, each standing as forge2/mounts.py says its place stands."""
import math

import numpy as np

from ...kit.bin import at, chain, tube
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay

C3 = lambda *P: spline(np.asarray(P, float), 7)
L = np.linspace
RING = lambda n, r, a0=0.0: [(r * math.cos(a0 + 2 * math.pi * k / n), r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def ball(c, r, n=26, flat=1.0):
    t = L(0, math.pi, n)
    v, f, b = turned([(-r * math.cos(a), r * math.sin(a)) for a in t], n=n * 2)
    return (v * (1, flat, 1) + np.asarray(c, float)).astype(np.float32), f, b


def rag(v, x0, r, seed=1, long=1.4, n=16, fat=.20, way=1):
    """Where something was torn off: a ragged ring of strips round the x axis at x0, hanging out to `way`, and lumps in the middle."""
    g = np.random.default_rng(seed)
    v.add(v.egg((x0, 0, 0), (long * .34, r * .92, r * .92)), .12)
    for k in range(n):
        a, l = 2 * math.pi * k / n + g.normal(0, .12), long * g.uniform(.45, 1.0)
        q = r * g.uniform(.55, .95)
        y, z = q * math.cos(a), q * math.sin(a)
        v.add(v.worm(C3((x0 - way * .25, y, z), (x0 + way * l * .5, y * g.uniform(.85, 1.1), z * g.uniform(.85, 1.1) - .05), (x0 + way * l, y * g.uniform(.6, 1.1), z * g.uniform(.6, 1.1) - .22 * l)), L(fat, fat * .22, 15)), .10)
    for _ in range(n):
        a, q = g.uniform(0, 6.283), r * math.sqrt(g.uniform(0, .6))
        s = g.uniform(.12, .26) * r
        v.add(v.egg((x0 + way * g.uniform(.05, .45) * long * .6, q * math.cos(a), q * math.sin(a)), (s * 1.2, s, s)), .08)


# ================================================================ out of the quartermaster's store
def tin_box(vox=.030):
    """The big ammunition tin: a lid that laps over, a folded handle, a latch, two pressed ribs, feet."""
    v = Vol((-2.35, 2.35), (-1.35, 1.25), (-1.75, 1.95), vox)
    v.add(v.box((-2.1, 2.1), (-1.0, 1.0), (-1.55, .85), .10)).add(v.box((-2.22, 2.22), (-1.12, 1.12), (.55, 1.12), .10), .02)
    v.add(v.box((-2.0, 2.0), (-.92, .92), (1.0, 1.26), .12), .04)
    for z in (-1.28, .30):
        v.add(v.box((-1.95, 1.95), (-1.10, 1.10), (z - .09, z + .09), .07), .05)
    v.cut(v.box((-1.62, 1.62), (-9, -.95), (-1.02, .06), .08), .03)                                  # the pressed panel the word goes on
    for s in (1, -1):
        v.add(v.box((s * 1.0 - .16, s * 1.0 + .16), (-.22, .22), (1.2, 1.52), .05), .04)
        v.add(v.box((s * 1.55 - .30, s * 1.55 + .30), (-.95, .95), (-1.70, -1.5), .05), .03)
    v.add(v.capsule((-1.0, 0, 1.40), (-.72, 0, 1.70), .10)).add(v.capsule((1.0, 0, 1.40), (.72, 0, 1.70), .10)).add(v.capsule((-.72, 0, 1.70), (.72, 0, 1.70), .16), .05)
    v.add(v.box((-.34, .34), (-1.28, -.9), (.20, .98), .05)).cut(v.box((-.20, .20), (-9, -1.20), (.34, .72), .03), .02).add(v.capsule((-.42, -1.18, .90), (.42, -1.18, .90), .08))
    return v.mesh()


def crate_frame(vox=.032):
    """The rocket crate: posts, a slat across the middle, braces in the corners."""
    v = Vol((-2.55, 2.55), (-1.25, 1.25), (-1.85, 1.85), vox)
    for y in (-.98, .98):
        for z in (-1.62, 0, 1.62):
            v.add(v.box((-2.35, 2.35), (y - .13, y + .13), (z - (.13 if z else .10), z + (.13 if z else .10)), .03))
        for x in (-2.22, 2.22):
            v.add(v.box((x - .13, x + .13), (y - .13, y + .13), (-1.7, 1.7), .03))
        for sx in (1, -1):
            for z0, z1 in ((.05, .95), (1.58, .85), (-.05, -.95), (-1.58, -.85)):
                v.add(v.capsule((sx * (1.35 if abs(z0) < 1 else 1.55), y, z0), (sx * 2.2, y, z1), .075))
    for x in (-2.22, 2.22):
        for z in (-1.62, 0, 1.62):
            v.add(v.box((x - .13, x + .13), (-1.0, 1.0), (z - .12, z + .12), .03))
    v.add(v.box((-2.3, 2.3), (-.95, .95), (-1.68, -1.54), .03))
    return v.mesh()


def crate_irons(vox=.028):
    """Its eight corners, folded out of plate, with their bolts."""
    v = Vol((-2.65, 2.65), (-1.35, 1.35), (-1.95, 1.95), vox)
    for sx in (1, -1):
        for sz in (1, -1):
            for sy in (1, -1):
                b = lambda x, y, z: v.box(tuple(sorted((sx * x[0], sx * x[1]))), tuple(sorted((sy * y[0], sy * y[1]))), tuple(sorted((sz * z[0], sz * z[1]))), .03)
                v.add(b((1.78, 2.48), (1.12, 1.22), (1.22, 1.88))).add(b((2.36, 2.48), (.62, 1.22), (1.22, 1.88))).add(b((1.78, 2.48), (.62, 1.22), (1.77, 1.88)))
                v.add(v.rody(sx * 2.0, sz * 1.62, .10, *sorted((sy * 1.18, sy * 1.30)), .03)).add(v.rody(sx * 2.26, sz * 1.40, .10, *sorted((sy * 1.18, sy * 1.30)), .03))
    return v.mesh()


def rocket(long=4.2, r=.62, at_=(0, 0, 0)):
    """One of its rockets, nose to +x: a rimmed case, a shoulder, a blunt nose with a cap."""
    k = r / .62
    return turned([(0, 0), (0, .50 * k), (.05, .60 * k), (.16, .62 * k), (.22, .53 * k), (.30, .53 * k), (.36, .62 * k), (long * .62, .62 * k), (long * .66, .57 * k), (long * .82, .53 * k), (long * .92, .40 * k), (long * .93, .30 * k), (long * .985, .24 * k), (long, .16 * k), (long, 0)], at_, n=48)


def rocket_bands(long=4.2, r=.62, at_=(0, 0, 0)):
    q = lambda a, b: turned([(a * long, r * .9), (a * long, r * 1.025), (b * long, r * 1.025), (b * long, r * .9)], at_, n=48)
    return join([q(.47, .535), q(.585, .60)])


R3 = [(-2.1, y, z) for y in (-.42,) for z in (.84, -.78)] + [(-2.1, .45, .84), (-2.1, .45, -.78)]


def crate_rockets():
    return join([rocket(at_=p, r=.60) for p in R3])


def crate_bands():
    return join([rocket_bands(at_=p, r=.60) for p in R3])


def cell_pack(vox=.028):
    """Three cells in a rack: heavy caps top and bottom, a carrying bar, coils of dark pipe between."""
    v = Vol((-2.35, 2.35), (-.95, .95), (-1.75, 1.95), vox)
    for x in (-1.55, 0, 1.55):
        for z0, z1 in ((1.02, 1.42), (-1.55, -1.08)):
            v.add(v.box((x - .60, x + .60), (-.62, .62), (z0, z1), .12))
            v.add(v.box((x - .48, x + .48), (-.72, .72), (z0 + .10, z1 - .10), .05), .02)
        for sx in (1, -1):
            v.add(v.box((x + sx * .47 - .10, x + sx * .47 + .10), (-.50, .50), (-1.2, 1.2), .04), .03)
    for x in (-.78, .78):
        v.add(v.capsule((x, 0, -1.1), (x, 0, 1.1), .19))
        for z in L(-.85, .85, 6):
            v.add(v.box((x - .30, x + .30), (-.30, .30), (z - .075, z + .075), .05))
    v.add(v.box((-1.95, 1.95), (-.34, .34), (-1.42, -1.20), .05))
    P = [(-1.75, 0, 1.35), (-1.45, 0, 1.74), (1.45, 0, 1.74), (1.75, 0, 1.35)]
    for a, b in zip(P, P[1:]):
        v.add(v.capsule(a, b, .15), .04)
    return v.mesh()


def cell_glass():
    return join([at(turned([(-1.08, 0), (-1.08, .34), (1.08, .34), (1.08, 0)], axis='z', n=44), (x, -.12, 0)) for x in (-1.55, 0, 1.55)])


def goggles(vox=.028):
    """The night goggles: two hooded eyes, a heavy bridge, a lug each side for the strap and a battery box on each brow."""
    v = Clay((-2.55, 2.55), (-1.25, .95), (-1.15, 1.35), vox)
    P = [(0, .72), (.62, .86), (1.55, .84), (2.05, .52), (2.18, .0), (1.92, -.55), (1.30, -.82), (.62, -.74), (.34, -.34), (0, -.22)]
    v.add(v.plate(P + [(-x, z) for x, z in P[::-1]], .52, r=.20))
    v.add(v.eggs((1.18, -.15, .0), (1.02, .78, .82)), .16)
    v.add(v.box((-.30, .30), (-.80, .40), (-.12, .80), .10), .10)
    for s in (1, -1):
        v.add(v.box((s * 1.28 - .28, s * 1.28 + .28), (-.42, .42), (.62, 1.18), .09), .08).add(v.box((s * 2.22 - .20, s * 2.22 + .20), (-.18, .22), (-.30, .32), .06), .06)
        v.cut(v.box((s * 2.27 - .06, s * 2.27 + .06), (-.9, .9), (-.18, .20), .02), .02)
        v.cut(v.plate([(s * .62, .36), (s * 1.70, .40), (s * 1.80, .02), (s * 1.62, -.40), (s * .86, -.40), (s * .58, -.02)], .9, r=.03, y=-1.35), .07)             # each window, a shield
        for z in (.76, .90, 1.04):
            v.cut(v.box((s * 1.28 - .2, s * 1.28 + .2), (-.9, -.36), (z - .03, z + .03)), .01)
    v.cut(v.capsule((0, -.9, .05), (0, -.9, .62), .06), .02)
    v.cut(v.egg((0, 1.35, 0), (2.4, .92, .95)), .08)
    return v.mesh()


def goggle_glass():
    v = Clay((-2.0, 2.0), (-1.1, .2), (-.6, .6), .03)
    for s in (1, -1):
        v.add(v.meet(v.plate([(s * .60, .38), (s * 1.72, .42), (s * 1.82, .02), (s * 1.64, -.42), (s * .84, -.42), (s * .56, -.02)], .6, r=.03, y=-.35), v.egg((s * 1.18, -.02, 0), (1.0, .72, .80)), .04))
    return v.mesh()


def handset(vox=.030):
    """What sets the mines off: a deep box with cheeks folded round it for the hands, a ribbed belly, a lens."""
    v = Vol((-2.45, 2.45), (-.95, .85), (-1.75, 1.45), vox)
    v.add(v.plate([(-1.35, 1.20), (1.35, 1.20), (1.35, .10), (1.05, -1.45), (.62, -1.62), (-.62, -1.62), (-1.05, -1.45), (-1.35, .10)], .62, r=.12))
    v.cut(v.plate([(-1.12, .92), (1.12, .92), (1.12, .12), (.66, -.30), (-.66, -.30), (-1.12, .12)], .5, r=.05, y=-1.03), .04)
    for z in L(-.52, -1.36, 7):
        v.cut(v.box((-.62, .62), (-9, -.54), (z - .045, z + .045)), .02)
    v.add(v.rody(.0, .42, .42, -.80, 0, .05), .03).cut(v.rody(0, .42, .30, -9, -.70), .03)
    v.add(v.box((.66, .94), (-.60, 0), (.58, .82), .03))
    for x in (.42, .92):
        v.add(v.rody(-x, .72, .10, -.64, 0, .03))
    v.add(v.box((.88, 1.14), (-.12, .14), (1.1, 1.38), .04)).add(v.box((-.62, -.30), (-.16, .16), (1.1, 1.34), .05))
    return v.mesh()


def handset_cheeks(vox=.030):
    v = Vol((-2.5, 2.5), (-1.0, .9), (-1.75, 1.25), vox)
    for s in (1, -1):
        v.add(v.plate([(s * 1.42, 1.08), (s * 2.28, .98), (s * 2.36, -.60), (s * 2.12, -.78), (s * 2.12, -1.52), (s * 1.72, -1.52), (s * 1.62, -.62), (s * 1.42, -.30)], .70, r=.14))
        v.cut(v.plate([(s * 1.70, .82), (s * 1.92, .82), (s * 1.92, -.52), (s * 1.70, -.40)], .3, r=.03, y=-.86), .04)
        v.add(v.plate(np.array([(s * 1.62, .18), (s * .95, -.42), (s * .70, -1.20)]), .10, r=.05, y=-.66, width=np.array([.42, .30, .20])), .05)
        for z in L(-1.42, -.86, 5):
            v.cut(v.box((min(s * 1.6, s * 2.3), max(s * 1.6, s * 2.3)), (-9, -.62), (z - .035, z + .035)), .015)
    return v.mesh()


def handset_lights():
    return join([ball((0, -.66, .42), .27, flat=.6), ball((.80, -.60, .70), .085)])


def antenna():
    return join([at(turned([(1.3, 0), (1.3, .085), (2.3, .080), (2.3, .055), (3.2, .052), (3.2, .034), (4.0, .030), (4.0, .075), (4.13, .075), (4.16, 0)], axis='z', n=20), (1.01, .01, 0))])


def petrol_can(vox=.030):
    """Petrol for the saw: a flat can pressed with a square and four arms, a triple bar to carry it by, a crooked spout in the corner."""
    v = Vol((-1.95, 1.75), (-.95, .95), (-2.15, 2.35), vox)
    v.add(v.plate([(-1.55, -2.0), (1.55, -2.0), (1.55, 1.62), (-.35, 1.62), (-.80, 1.25), (-1.55, 1.05)], .74, r=.20))
    for y in (-1, 1):
        lo = lambda P: v.plate(np.array(P, float), .11, r=.05, y=y * .72, width=.17)
        for a in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            v.cut(lo([(a[0] * .58, a[1] * .58 - .35), (a[0] * 1.22, a[1] * 1.22 - .45)]), .04)
        v.cut(v.plate(np.array([(-.58, -.93), (.58, -.93), (.58, .23), (-.58, .23)]), .11, r=.05, y=y * .72, width=.17, closed=True), .04)
    v.add(v.box((-1.60, 1.60), (-.10, .10), (-2.05, 1.0), .06), .05)
    for y in (-.40, 0, .40):
        v.add(v.capsule((0, y, 1.5), (0, y, 1.95), .11)).add(v.capsule((1.30, y, 1.5), (1.30, y, 1.95), .11)).add(v.capsule((0, y, 1.95), (1.30, y, 1.95), .13), .04)
    v.add(v.capsule((-1.02, 0, 1.10), (-1.18, 0, 1.55), .30), .08)
    return v.mesh()


def petrol_spout(vox=.026):
    v = Vol((-2.5, -.6), (-.6, .6), (1.2, 2.6), vox)
    v.add(v.capsule((-1.16, 0, 1.52), (-1.30, 0, 1.78), .36)).add(v.capsule((-1.28, 0, 1.75), (-2.10, 0, 2.18), .21), .06)
    v.cut(v.capsule((-1.4, 0, 1.81), (-2.8, 0, 2.55), .12), .02)
    return v.mesh()


def drum(vox=.032):
    """The barrel, with its lid split: two hoops rolled in it, a plate for the warning."""
    v = Clay((-1.75, 1.75), (-1.75, 1.75), (-2.3, 2.3), vox)
    q = np.hypot(v.X, v.Y)
    R = np.interp(v.z, [-2.2, -2.1, -1.95, -1.85, -.78, -.70, -.60, -.52, .52, .60, .70, .78, 1.85, 1.95, 2.1, 2.2], [1.46, 1.56, 1.56, 1.42, 1.42, 1.55, 1.55, 1.42, 1.42, 1.55, 1.55, 1.42, 1.42, 1.56, 1.56, 1.46]).astype(np.float32)
    v.add(v.meet(np.broadcast_to(R[None, None, :] - q, v.F.shape), np.broadcast_to(2.2 - np.abs(v.Z), v.F.shape), .04))
    v.cut(v.meet(np.broadcast_to(1.38 - q, v.F.shape), np.broadcast_to(v.Z - 1.98, v.F.shape)), .03)
    v.add(v.meet(v.box((-.80, .80), (-9, 0), (.92, 1.72), .04), np.broadcast_to(1.49 - q, v.F.shape)))
    v.cut(v.worm(C3((-1.2, -.3, 2.05), (-.4, .1, 2.0), (.3, -.25, 2.05), (1.0, .3, 2.0)), L(.05, .20, 22)), .02).cut(v.egg((.35, -.55, 1.98), (.62, .55, .30)), .05)
    v.cut(v.worm(C3((.2, -1.6, 2.3), (.05, -1.5, 1.75), (.25, -1.5, 1.4)), L(.26, .03, 15)), .03)
    return v.mesh()


def drum_slime(vox=.032):
    """What was in it: heaped in the lid, over the lip, down the side in fingers."""
    v = Clay((-1.8, 1.8), (-1.95, 1.8), (-2.0, 2.6), vox)
    g = np.random.default_rng(5)
    v.add(v.egg((.15, -.35, 1.98), (1.05, .95, .30)))
    for a, l, w in ((-1.95, 1.0, .20), (-1.72, 2.3, .26), (-1.42, 3.1, .24), (-1.20, 1.4, .30), (-.85, 2.0, .18), (-2.35, .8, .16), (-.45, 1.1, .17)):
        r = lambda q: (q * math.cos(a), q * math.sin(a))
        x, y = r(1.50)
        x0, y0 = r(1.0)
        v.add(v.worm(C3((x0, y0, 2.10), (x * 1.02, y * 1.02, 2.24), (x * 1.04, y * 1.04, 1.9), (x + g.normal(0, .06), y * 1.0, 2.0 - l * .6), (x + g.normal(0, .05), y * 1.01, 2.0 - l)), np.interp(L(0, 1, 29), [0, .3, .5, .9, 1], [w * .9, w, w * 1.25, w * .62, w * .95])), .16)
    return v.mesh()


def chest_plate(vox=.032):
    """The armour, off somebody who no longer needs it: a hollow breast with collar wings, shot through over the heart."""
    v = Clay((-2.95, 2.95), (-1.55, 1.25), (-2.25, 2.25), vox)
    P = [(0, 1.02), (.42, 1.10), (.66, 1.42), (.78, 1.95), (1.40, 1.92), (1.46, 1.20), (1.80, .72), (1.74, -.30), (1.42, -1.20), (1.52, -1.72), (.60, -1.98), (0, -2.02)]
    d = v.side(P + [(-x, z) for x, z in P[::-1]])
    clip = lambda F, e=.08: v.meet(F, np.broadcast_to(d[:, None, :], v.F.shape), e)
    v.add(v.egg((0, .30, -.15), (1.95, 1.05, 2.6))).add(v.eggs((.80, -.10, .42), (.92, .92, .80)), .10)                       # the belly, and two breast plates standing off it
    v.F = clip(v.F).astype(np.float32)
    v.cut(v.egg((0, 1.05, -.1), (1.90, 1.45, 2.7)), .05)
    v.cut(v.worm(C3((0, -1.4, .95), (0, -1.05, .2), (0, -1.0, -.35)), .07), .04)                                                 # breastbone
    for z in (-.55, -.98, -1.38):                                                                                               # three plates down the belly, each under the last
        v.cut(clip(v.worm(C3((-1.75, -.10, z + .22), (-.8, -.70, z + .04), (0, -.80, z), (.8, -.70, z + .04), (1.75, -.10, z + .22)), .06)), .03)
    v.add(clip(v.worm(C3((-1.62, -.10, -1.62), (-.8, -.62, -1.78), (0, -.76, -1.82), (.8, -.62, -1.78), (1.62, -.10, -1.62)), .13)), .04)    # rolled foot
    v.add(v.worm(C3((-.72, .05, 1.75), (-.50, -.42, 1.16), (0, -.62, .98), (.50, -.42, 1.16), (.72, .05, 1.75)), .10), .05)                 # rolled collar
    pad = v.eggs((1.78, .26, .86), (.60, .92, .78), turn=-20)
    v.add(np.minimum(pad, -v.eggs((1.82, .26, .62), (.52, .82, .74), turn=-20)), .03)                                            # shoulder caps, hollow underneath
    for s in (1, -1):
        v.add(v.rody(s * 1.10, 1.55, .15, -.42, -.10, .05), .03)
    g, h = np.random.default_rng(8), (.80, .26)
    q = [(h[0] + r * math.cos(a), h[1] + r * math.sin(a)) for a, r in zip(L(0, 2 * math.pi, 11, endpoint=False), g.uniform(.30, .52, 11))]
    v.cut(v.plate(q, 1.6, r=.02, y=-.9), .03)
    for a in L(0, 2 * math.pi, 7, endpoint=False):                                    # lips of metal, peeled out: it came from behind
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(h[0] + .40 * c, -.86, h[1] + .40 * s), (h[0] + .50 * c, -1.10, h[1] + .50 * s), (h[0] + .68 * c, -1.20, h[1] + .68 * s)], [.07, .08, .015]), .05)
    return v.mesh()


# ================================================================ pulled off things
def torn_cannon(vox=.034):
    """The cyberdemon's arm: a thick two-step barrel, a worn slot along it, bolts at the step. The bore goes through (cannon_meat)."""
    v = Clay((-2.5, 2.05), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(v.rodx(0, 0, 1.18, -.15, 1.60, .10)).add(v.rodx(0, 0, 1.02, -2.05, 0, .10), .03).add(v.rodx(0, 0, .62, -2.32, -1.9, .06), .03)
    for z in (-.38, -.66):
        v.cut(v.meet(v.box((-1.9, -.25), (-9, -.4), (z - .10, z + .10), .04), np.broadcast_to(np.hypot(v.Y, v.Z) - .90, v.F.shape)), .03)
    for y, z in RING(8, 1.02, .39):
        v.add(v.capsule((-.24, y, z), (-.02, y, z), .13), .02)
    for x in (.35, 1.25):
        v.cut(v.meet(v.rodx(0, 0, 9, x - .045, x + .045), np.broadcast_to(np.hypot(v.Y, v.Z) - 1.12, v.F.shape)), .02)
    v.cut(v.egg((.8, -1.1, .55), (.50, .25, .32)), .10).cut(v.egg((-1.2, -.9, .62), (.32, .2, .22)), .08)                         # dents
    v.cut(v.rodx(0, 0, .46, -9, 9), .05).cut(v.rodx(0, 0, .84, 1.15, 9), .08)
    return v.mesh()


def cannon_meat(vox=.034):
    v = Clay((.9, 3.3), (-1.35, 1.35), (-1.6, 1.35), vox)
    rag(v, 1.55, 1.02, seed=3, long=1.35, n=15, fat=.22)
    v.add(v.worm(C3((1.4, 0, .25), (2.2, -.05, .30), (2.75, -.1, .18)), L(.26, .20, 15)), .04)
    return v.mesh()


def cannon_bone():
    v = Clay((1.9, 3.6), (-.8, .8), (-.6, .9), .028)
    v.add(v.worm([(1.9, 0, .27), (3.0, -.1, .16)], [.20, .22])).add(v.egg((3.05, -.26, .22), (.26, .22, .24)), .05).add(v.egg((3.05, .08, .06), (.24, .22, .22)), .05)
    v.cut(v.egg((3.24, -.08, .12), (.16, .10, .14)), .03)
    return v.mesh()


def hand(v, o, d, u, s=1.0, curl=.5, seed=1, claws=False):
    """A big four-fingered hand: from the wrist at o, pointing along d, its back to u. curl 0 flat .. 1 a fist."""
    o, d, u = (np.asarray(q, float) for q in (o, d, u))
    d, u = d / np.linalg.norm(d), u / np.linalg.norm(u)
    w = np.cross(d, u)
    P = lambda a, b, c: o + s * (a * d + b * w + c * u)
    g = np.random.default_rng(seed)
    for b in (-.42, -.14, .14, .42):
        v.add(v.worm([P(-.1, b * .55, 0), P(.55, b * .85, .06), P(1.0, b * 1.1, .02)], [.34 * s, .30 * s, .22 * s]), .14 * s)
    for i, b in enumerate((-.46, -.15, .16, .45)):
        c, l, sp = curl * g.uniform(.8, 1.2), (.82, 1.0, .95, .74)[i], b * (1.35 - .5 * curl)
        a0, q = 0.0, P(1.0, b * 1.1, .02)
        for j, (k, r0, r1) in enumerate(((.62, .19, .17), (.46, .17, .145), (.36, .145, .09))):
            a0 += c * (1.05, 1.35, 1.0)[j]
            e = q + s * l * k * (math.cos(a0) * d - math.sin(a0) * u + (sp - b) * .5 * w)
            v.add(v.worm([q, e], [r0 * s, r1 * s]), .05 * s)
            if j < 2:
                v.add(v.egg(e, (r1 * 1.18 * s,) * 3), .04 * s)
            q0, q = q, e
        if claws:
            v.add(v.worm([q, q + .34 * s * (q - q0) / np.linalg.norm(q - q0) - .05 * s * u], [.10 * s, .01]), .02)
    t = P(.25, -.62, -.10)
    v.add(v.worm([P(.05, -.25, -.05), t, P(.78, -.80 + .5 * curl, -.32 - .25 * curl), P(1.12, -.62 + .7 * curl, -.45 - .3 * curl)], [.26 * s, .24 * s, .18 * s, .11 * s]), .10 * s)


def severed_arm(vox=.032):
    """The pink one's arm: a lump of muscle, an elbow, a thick wrist, a hand still closing (arm_meat, arm_bone)."""
    v = Clay((-3.0, 2.6), (-1.15, 1.1), (-1.8, 1.7), vox)
    v.add(v.worm(C3((-1.75, 0, .95), (-1.05, 0, .55), (-.35, 0, -.35), (.05, 0, -.72)), np.interp(L(0, 1, 22), [0, .25, .6, 1], [.62, .74, .64, .46])))
    v.add(v.worm(C3((.0, 0, -.72), (.55, -.05, -.45), (1.20, -.05, .20)), np.interp(L(0, 1, 15), [0, .35, 1], [.50, .52, .31])), .16)
    v.add(v.egg((-.95, -.30, .18), (.72, .48, .42), turn=-38), .14).add(v.egg((.18, .10, -1.0), (.34, .30, .26)), .12)
    hand(v, (1.20, -.05, .20), (.80, -.10, .52), (-.12, -1, -.05), .98, .55, 3, True)
    v.cut(np.broadcast_to(-(v.X + 1.62) * .85 + (v.Z - .87) * .53, v.F.shape), .10)
    for t in (0, .09, .18):
        v.cut(v.worm(C3((-.02 + t, -.62, -.30 - t), (.10 + t, -.66, -.62), (.32 + t * 1.2, -.55, -.90)), .022), .03)
    return v.mesh()


def arm_meat(vox=.032):
    v = Clay((-1.6, 1.4), (-1.0, 1.0), (-1.1, 1.0), vox)
    rag(v, 0, .60, seed=6, long=1.0, n=13, fat=.17)
    return at(at(v.mesh(), turn=(0, 32, 180)), (-1.62, 0, .87))


def arm_bone():
    v = Clay((-.4, 1.6), (-.5, .5), (-.5, .5), .026)
    v.add(v.worm([(-.3, 0, 0), (1.1, 0, .03)], [.20, .18]))
    v.cut(v.worm([(.6, 0, .02), (2, 0, .05)], .085), .02)
    for a in (0, 1.7, 3.0, 4.6):
        v.add(v.worm([(1.0, .13 * math.cos(a), .13 * math.sin(a)), (1.32, .15 * math.cos(a), .15 * math.sin(a))], [.07, .01]), .02)
    v.cut(v.worm([(.6, 0, .02), (2, 0, .05)], .085), .02)
    return at(at(v.mesh(), turn=(0, 32, 180)), (-1.75, 0, .95))


def claw_leg(vox=.030):
    """The spider's front leg: a drum of a hip, two bars, a cowled knee and a great steel claw."""
    v = Clay((-2.5, 2.5), (-1.0, 1.0), (-2.6, 2.2), vox)
    v.add(v.rody(-1.45, 1.20, .62, -.62, .62, .08))
    for y in (-.62, .62):
        a = sorted((y, y * 1.30))
        v.add(v.rody(-1.45, 1.20, .44, *a, .04))
        for k in range(5):
            q = 2 * math.pi * k / 5
            v.cut(v.rody(-1.45 + .28 * math.cos(q), 1.20 + .28 * math.sin(q), .085, *sorted((y * 1.18, y * 2))), .02)
    v.add(v.box((-2.35, -1.6), (-.44, .44), (.80, 1.62), .10), .05)
    for y in (-.32, .32):
        v.add(v.plate([(-1.35, 1.62), (.55, 1.52), (.95, 1.10), (.55, .72), (-1.30, .92)], .17, r=.05, y=y), .02)
        v.cut(v.plate([(-.80, 1.36), (.30, 1.30), (.30, .98), (-.80, 1.10)], .09, r=.03, y=y * 1.55), .03)
    v.add(v.capsule((-1.2, 0, .72), (.55, 0, .62), .15)).add(v.capsule((-.55, 0, .69), (.75, 0, .61), .22))
    v.add(v.rody(.72, 1.05, .52, -.60, .60, .08), .03).cut(v.rody(.72, 1.05, .24, -9, -.52), .03).cut(v.rody(.72, 1.05, .24, .52, 9), .03).add(v.rody(.72, 1.05, .13, -.64, .64, .03))
    v.add(v.plate([(.30, .98), (1.18, 1.22), (1.68, .35), (1.55, -.30), (.95, -.28), (.62, .20)], .46, r=.12), .04)
    v.cut(v.plate([(.92, .72), (1.28, .72), (1.40, .10), (1.08, .02)], .12, r=.03, y=-.50), .03).cut(v.plate([(.92, .72), (1.28, .72), (1.40, .10), (1.08, .02)], .12, r=.03, y=.50), .03)
    v.add(v.meet(v.plate(spline([(.82, -.18), (1.66, -.12), (2.06, -.70), (1.92, -1.55), (1.22, -2.48), (1.30, -1.60), (.98, -.95)], 8, closed=True), v.map(lambda x, z: np.interp(z, [-2.5, -1.4, -.5, 0], [.03, .22, .42, .40])), r=.10), np.broadcast_to(np.float32(1), v.F.shape)), .03)
    for z in (-.42, -.64):
        v.cut(v.box((.9, 2.0), (-9, -.33), (z - .035, z + .035)), .02)
    return v.mesh()


def claw_blood(vox=.030):
    """Up to where it went in."""
    v = Clay((.8, 2.3), (-.6, .6), (-2.75, -.7), vox)
    s = v.meet(v.plate(spline([(.82, -.18), (1.66, -.12), (2.06, -.70), (1.92, -1.55), (1.22, -2.48), (1.30, -1.60), (.98, -.95)], 8, closed=True), v.map(lambda x, z: np.interp(z, [-2.5, -1.4, -.5, 0], [.03, .22, .42, .40])), r=.10) + .022, np.broadcast_to(np.float32(-1.38) - v.Z + .16 * np.sin(v.X * 9 + v.Y * 5) + .10 * np.sin(v.X * 21), v.F.shape), .03)
    v.add(s).add(v.worm([(1.24, 0, -2.40), (1.22, 0, -2.66)], [.05, .075]), .03)
    return v.mesh()


def brain_seat(vox=.030):
    """What the spider's brain rides in: a steel collar, cheeks, a grille of teeth, sockets for two eyes."""
    v = Clay((-2.0, 2.0), (-1.75, 1.35), (-1.9, .75), vox)
    v.add(v.egg((0, 0, -.35), (1.62, 1.30, .98))).cut(v.box((-9, 9), (-9, 9), (.12, 9)), .06).cut(v.egg((0, .0, .40), (1.35, 1.08, .90)), .05)
    v.add(v.box((-1.05, 1.05), (-1.48, -.4), (-1.18, .02), .12), .10)
    v.cut(v.eggs((.55, -1.45, -.22), (.36, .40, .17), turn=20), .04)
    v.cut(v.box((-.72, .72), (-9, -1.02), (-1.02, -.58), .05), .03)
    for x in L(-.58, .58, 5):
        v.add(v.box((x - .075, x + .075), (-1.40, -.9), (-1.08, -.52), .03))
    for s in (1, -1):
        v.add(v.rodx(-.05, -.30, .48, *sorted((s * 1.35, s * 1.86)), .07), .03).cut(v.rodx(-.05, -.30, .26, *sorted((s * 1.74, s * 3))), .04)
        v.add(v.rodx(-.05, -.30, .12, *sorted((s * 1.4, s * 1.84)), .03))
        v.add(v.capsule((s * 1.0, -.62, -.02), (s * 1.12, -.72, .52), .13), .04).add(v.capsule((s * .55, .3, -1.05), (s * .60, .35, -1.55), .28), .06).cut(v.capsule((s * .57, .32, -1.4), (s * .62, .36, -2.4), .17), .03)
    return v.mesh()


def brain(vox=.028):
    """Grey matter, gone red: two halves, folds that wander, a cut down the middle."""
    v = Clay((-1.5, 1.5), (-1.35, 1.25), (-.6, 1.55), vox)
    v.add(v.eggs((.52, 0, .35), (.82, 1.10, 1.02)), .05).add(v.egg((0, .72, -.05), (.7, .42, .4)), .1)
    wob = lambda a, b, c: np.sin(5.6 * v.X + 1.6 * np.sin(3.7 * v.Z + a) + b) + np.sin(6.4 * v.Z + 1.9 * np.sin(4.1 * v.Y + c) + a) + np.sin(5.9 * v.Y + 1.8 * np.sin(4.4 * v.X + b) + c)
    n = np.abs(np.broadcast_to(wob(.4, 1.1, 2.0), v.F.shape))
    v.F = (v.F - .24 * np.clip(1 - n / .62, 0, 1) ** 1.1).astype(np.float32)
    v.cut(v.box((-.045, .045), (-9, 9), (.05, 9)), .07)
    return v.mesh()


def brain_eyes():
    return join([at(ball((0, 0, 0), .17, flat=.8), (s * .55, -1.18, -.22)) for s in (1, -1)])


def gut_pile(vox=.034):
    """A heap of it, as it falls: three lengths thrown over each other, loops standing up out of it, an end lying out."""
    v = Clay((-2.7, 2.6), (-1.75, 1.75), (-1.7, 1.2), vox)
    for k, P in enumerate(([(-1.7, -.9, -1.3), (-.9, -1.25, -1.3), (-.5, -.4, -1.3), (-1.3, .3, -1.3), (-.8, 1.1, -1.3), (.1, .6, -1.3), (.0, -.5, -1.3), (.7, -1.2, -1.3), (1.5, -.7, -1.3), (.9, .1, -1.3), (1.4, .9, -1.3), (2.1, .3, -1.3)],
                           [(1.9, -.2, -.95), (1.2, -.95, -.72), (.45, -.85, -.70), (.35, .0, -.55), (.95, .65, -.72), (.2, 1.05, -.75), (-.55, .4, -.62), (-.4, -.75, -.68), (-1.1, -.85, -.72), (-1.55, .0, -.80), (-1.15, .75, -.85)],
                           [(1.05, .35, -.55), (.80, -.35, .05), (.25, -.55, .42), (-.25, -.15, .05), (.15, .55, -.10), (-.55, .55, .20), (-1.0, .0, .28), (-.80, -.55, -.05), (-1.35, -1.0, -.60), (-2.05, -.85, -1.15), (-2.35, -.45, -1.34)])):
        q = spline(np.array(P), 7)
        n = np.arange(len(q))
        w = .30 - .02 * k + .040 * np.sin(n * 1.15 + k) + .02 * np.sin(n * .43)
        w[-8:] *= L(1, .6 if k == 2 else .9, 8)
        v.add(v.worm(q, w), .025)
    return v.mesh()


def gut_blood(vox=.036):
    v = Clay((-2.6, 2.6), (-2.0, 1.9), (-1.75, .2), vox)
    v.add(v.meet(v.egg((-.05, -.05, -1.62), (2.25, 1.62, .22)) + .06 * np.sin(v.X * 4 + 1) * np.sin(v.Y * 5), np.broadcast_to(v.Z + 1.66, v.F.shape), .02))
    v.add(v.egg((.0, -.05, -1.0), (1.45, 1.05, .52)), .05)
    return v.mesh()


def gibbet(vox=.026):
    """The hanging cage: a ringed cap, twelve bars that belly out, a floor with holes in it."""
    v = Vol((-1.35, 1.35), (-1.35, 1.35), (-2.45, 1.75), vox)
    q = np.hypot(v.X, v.Y)
    lathe = lambda P: np.broadcast_to(np.interp(v.z, [p[0] for p in P], [p[1] for p in P]).astype(np.float32)[None, None, :] - q, v.F.shape)
    v.add(v.meet(lathe([(.78, 1.10), (.86, 1.16), (1.0, 1.12), (1.08, .74), (1.24, .62), (1.34, .30), (1.52, .22)]), np.broadcast_to(np.minimum(v.Z - .78, 1.52 - v.Z), v.F.shape), .04))
    v.add(v.meet(np.broadcast_to(1.12 - q, v.F.shape), np.broadcast_to(np.minimum(v.Z + 2.12, -1.90 - v.Z), v.F.shape), .05))
    for k in range(12):
        a = 2 * math.pi * k / 12
        P = [(1.0, .85), (1.07, 0), (1.07, -1.0), (1.0, -2.0)]
        for (r0, z0), (r1, z1) in zip(P, P[1:]):
            v.add(v.capsule((r0 * math.cos(a), r0 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z1), .062))
    for z in (-.05, -1.05):
        v.add(np.float32(.055) - np.hypot(q - 1.09, v.Z - z))
    for x, y in RING(6, .62) + [(0, 0)]:
        v.cut(np.float32(.17) - np.hypot(v.X - np.float32(x), v.Y - np.float32(y)) + np.minimum(0, -1.5 - v.Z), .02)
    v.add(np.float32(.07) - np.hypot(np.hypot(v.X, v.Z - np.float32(1.62)) - .16, np.broadcast_to(v.Y, v.F.shape)))
    return v.mesh()


def gibbet_chain():
    return chain([(0, 0, 1.70), (0, 0, 3.7)], .50, .062)


def gibbet_meat(vox=.030):
    """What is left in it: a rib or two, a shank, and the rest on its way through the floor."""
    v = Clay((-1.05, 1.05), (-1.05, 1.05), (-2.95, .1), vox)
    g = np.random.default_rng(4)
    v.add(v.egg((0, 0, -1.72), (.86, .84, .34)))
    for _ in range(12):
        a, q = g.uniform(0, 6.283), g.uniform(.1, .62)
        v.add(v.egg((q * math.cos(a), q * math.sin(a), g.uniform(-1.62, -1.15)), g.uniform(.18, .34, 3)), .10)
    v.add(v.worm(C3((-.35, .1, -1.5), (-.30, .0, -.85), (.05, -.05, -.45)), L(.20, .12, 15)), .08)
    for x, y in RING(5, .62, .3) + [(0, 0)]:
        l = g.uniform(.25, .75)
        v.add(v.worm([(x, y, -1.8), (x, y, -2.12 - l * .5), (x, y, -2.12 - l)], [.10, .05, .075]), .03)
    return v.mesh()


def gibbet_bone():
    v = Clay((-.9, .9), (-1.0, .9), (-1.7, .3), .026)
    for k, (x, y) in enumerate(((.30, -.55), (.52, -.42), (.68, -.18))):
        v.add(v.worm(C3((x, y, -1.4), (x + .12, y - .14, -.9), (x - .10, y + .05, -.38 + .08 * k)), L(.075, .045, 15)))
    v.add(v.worm([(-.45, -.35, -1.45), (-.32, -.42, -.42)], .095)).add(v.egg((-.40, -.42, -.34), (.15,) * 3), .05).add(v.egg((-.22, -.42, -.36), (.14,) * 3), .05)
    return v.mesh()


def goblet(vox=.030):
    """The skull cup: a face with its lid sawn off, on a stem of finger bone and a foot. There is a hollow in it to drink from."""
    v = Clay((-1.65, 1.65), (-1.65, 1.65), (-2.25, 2.2), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .12, 1.10), (1.22, 1.30, 1.42))).add(v.egg((0, -.55, .22), (.78, .72, .72)), .22)
    v.add(w(C3((.10, -1.20, 1.02), (.52, -1.30, 1.16), (1.05, -.92, 1.02)), L(.15, .17, 15)), .10).add(w(C3((.42, -1.05, .30), (.92, -.80, .36), (1.12, -.20, .62)), L(.13, .11, 15)), .08)
    v.cut(e((.50, -1.22, .70), (.38, .52, .29), turn=16), .06).cut(e((.11, -1.30, .24), (.10, .30, .20), turn=-14), .03)
    v.cut(v.worm(C3((-.62, -1.0, -.17), (0, -1.36, -.20), (.62, -1.0, -.17)), .05), .02)
    for x in (-.46, -.28, -.10, .10, .28, .46):
        v.cut(v.capsule((x, -1.6, -.20), (x, -1.0, .02), .025), .015).cut(v.capsule((x, -1.6, -.20), (x, -1.0, -.38), .025), .015)
    v.cut(v.box((-9, 9), (-9, 9), (1.78, 9)), .07).cut(v.egg((0, .12, 1.72), (.98, 1.05, 1.02)), .06)
    q = np.hypot(v.X, v.Y - np.float32(.1))
    R = np.interp(v.z, [-2.15, -2.02, -1.88, -1.62, -1.45, -1.30, -1.12, -.98, -.80, -.62, -.40], [1.05, 1.08, .92, .42, .24, .30, .22, .32, .24, .40, .62]).astype(np.float32)
    v.add(v.meet(np.broadcast_to(R[None, None, :] - q, v.F.shape), np.broadcast_to(np.minimum(v.Z + 2.15, -.2 - v.Z), v.F.shape), .05), .10)
    return v.mesh()


def goblet_fill(vox=.030):
    v = Clay((-1.4, 1.4), (-1.6, 1.4), (-.2, 2.0), vox)
    v.add(v.meet(v.egg((0, .12, 1.72), (1.02, 1.09, 1.0)), np.broadcast_to(1.56 - v.Z, v.F.shape), .03))
    for x, l, r in ((-.32, 1.15, .085), (.14, .72, .07), (.62, 1.45, .075)):
        y = -1.12 + .30 * abs(x) ** 1.4
        v.add(v.worm(C3((x, y + .55, 1.60), (x, y + .10, 1.80), (x, y - .06, 1.62), (x * 1.02, y - .10 - .05 * l, 1.78 - l * .7), (x * 1.02, y - .02, 1.78 - l)), np.interp(L(0, 1, 29), [0, .4, .9, 1], [r * 1.6, r * 1.5, r * .8, r * 1.35])), .05)
    return v.mesh()


def stake_skull(vox=.030):
    """A head on a stake: tipped back, jaw dropped, the point out of the top."""
    v = Clay((-1.3, 1.3), (-1.45, 1.25), (-1.2, 2.0), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .18, .95), (.86, 1.02, .82))).add(v.egg((0, -.48, .32), (.56, .52, .56)), .16)
    v.add(w(C3((.06, -.86, .86), (.38, -.90, .98), (.72, -.62, .86)), .115), .07).add(w(C3((.30, -.72, .32), (.62, -.56, .38), (.80, -.10, .58)), L(.10, .08, 15)), .06)
    v.cut(e((.33, -.92, .60), (.24, .42, .22), turn=8), .05).cut(e((.075, -.96, .26), (.07, .24, .15), turn=-14), .02)
    for x in L(-.36, .36, 7):
        v.add(v.egg((x, -.84 + .8 * x * x, -.08), (.062, .09, .13)), .015)
    v.add(v.worm(C3((-.62, .12, .20), (-.52, -.42, -.42), (0, -.92, -.66), (.52, -.42, -.42), (.62, .12, .20)), np.interp(L(0, 1, 29), [0, .5, 1], [.10, .19, .10])), .04)
    for x in L(-.28, .28, 5):
        v.add(v.egg((x, -.82 + 1.1 * x * x, -.46), (.058, .08, .12)), .015)
    v.cut(v.worm(C3((-.55, -.25, 1.6), (-.30, -.55, 1.45), (-.32, -.78, 1.10)), .035), .02).cut(v.egg((0, .1, 1.80), (.20, .24, .22)), .03)
    return at(v.mesh(), (0, 0, .20), turn=(-9, 0, 14))


def stake(vox=.028):
    v = Clay((-.6, .6), (-.6, .6), (-2.6, 3.0), vox)
    v.add(v.worm([(0, .08, -2.5), (0, .06, 1.6), (0, .02, 2.85)], [.17, .15, .015]))
    for z, a in ((-.9, .5), (-1.5, 2.4), (2.1, 4.0)):
        v.add(v.worm([(0, .05, z), (.36 * math.cos(a), .05 + .36 * math.sin(a), z + .26)], [.10, .01]), .04)
    return v.mesh()


def stake_meat(vox=.034):
    v = Clay((-2.0, 2.0), (-1.4, 1.4), (-2.7, .6), vox)
    g = np.random.default_rng(12)
    v.add(v.meet(v.egg((0, 0, -2.5), (1.75, 1.2, .42)), np.broadcast_to(v.Z + 2.6, v.F.shape), .03))
    for _ in range(16):
        a, q = g.uniform(0, 6.283), g.uniform(.1, 1.05)
        v.add(v.egg((q * math.cos(a) * 1.25, q * math.sin(a) * .85, -2.42 + g.uniform(.0, .55) * (1.2 - q)), g.uniform(.18, .38, 3)), .10)
    v.add(v.egg((0, .05, -.28), (.30, .30, .34)))
    for x, y, l in ((-.18, -.10, .8), (.12, -.16, 1.15), (.22, .10, .6), (-.05, .22, .95)):
        v.add(v.worm([(x, y, -.3), (x * 1.1, y * 1.1, -.4 - l * .6), (x, y, -.4 - l)], [.13, .055, .07]), .05)
    return v.mesh()


def hound_head(vox=.030):
    """One of the two-headed dog's: a wedge of a face, ears up like horns, lips off its teeth (hound_eyes, hound_neck)."""
    v = Clay((-1.75, 1.75), (-2.55, 1.35), (-1.75, 2.35), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .30, .42), (1.22, 1.10, .98))).add(v.worm(C3((0, -.4, .28), (0, -1.30, .02), (0, -2.05, -.06)), L(.80, .42, 15)), .20)
    v.add(v.worm(C3((0, .1, -.55), (0, -.90, -.82), (0, -1.72, -.70)), L(.58, .30, 15)), .12)
    v.add(w(C3((.16, -1.32, .62), (.55, -.88, .82), (1.02, -.35, .86)), L(.15, .22, 15)), .12).add(w(C3((.45, -.95, -.05), (.92, -.42, -.05), (1.05, .25, .10)), L(.18, .30, 15)), .16)
    v.add(w(C3((.72, .25, 1.12), (1.02, .30, 1.72), (1.12, .38, 2.25)), L(.36, .02, 15)), .10).cut(e((.92, -.05, 1.50), (.15, .20, .42), turn=16), .05)
    v.cut(e((.56, -.98, .46), (.27, .32, .13), turn=26), .05).cut(e((.14, -2.42, .10), (.10, .20, .09), turn=20), .03)
    v.add(v.egg((0, -2.24, .16), (.24, .16, .16)), .06)
    P = C3((-.62, -.62, -.40), (-.44, -1.55, -.44), (0, -2.10, -.42), (.44, -1.55, -.44), (.62, -.62, -.40))
    v.cut(v.worm(P, .13), .05).cut(v.box((-.50, .50), (-1.95, -.4), (-.50, -.32), .06), .04)
    for x, y, l, r in ((.38, -1.86, .44, .095), (.50, -1.50, .24, .07), (.54, -1.16, .24, .07), (.56, -.86, .22, .065), (.15, -2.06, .20, .055)):
        v.add(w([(x, y, -.26), (x * .97, y - .02, -.30 - l)], [r, .012]), .02)
    for x, y, l, r in ((.30, -1.74, .36, .085), (.44, -1.32, .22, .065), (.48, -1.0, .22, .065)):
        v.add(w([(x, y, -.66), (x * 1.04, y - .03, -.62 + l)], [r, .012]), .02)
    for k in (0, .20, .40):
        v.cut(w(C3((.10, -1.28 + k * .9, .56 + k * .35), (.34, -1.22 + k * .9, .52 + k * .35), (.52, -1.12 + k * .9, .66 + k * .3)), .030), .03)
    return v.mesh()


def hound_eyes():
    return join([ball((s * .53, -.84, .45), .15) for s in (1, -1)])


def hound_neck(vox=.034):
    v = Clay((-.4, 1.6), (-1.35, 1.35), (-1.3, 1.3), vox)
    rag(v, 0, .98, seed=9, long=1.2, n=16, fat=.21)
    return at(v.mesh(), (0, 1.0, .10), turn=(0, 0, 90))


# ================================================================ on a gun
def mouth_cannon(vox=.042):
    """The torn cannon as a muzzle: its fat step ahead, the bore straight through it and nothing in the way."""
    v = Clay((-.1, 9.1), (-2.55, 2.55), (-2.55, 2.55), vox)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [0, 1.6, 1.7, 4.6, 4.7, 9], [1.25, 1.35, 1.92, 1.92, 2.30, 2.30]), 0, 8.9, .16))
    for y, z in RING(9, 1.96, .3):
        v.add(v.capsule((4.25, y, z), (4.66, y, z), .24), .03)
    for z in (-.70, -1.15):
        v.cut(v.meet(v.box((2.2, 4.0), (-9, -.4), (z - .16, z + .16), .05), np.broadcast_to(np.hypot(v.Y, v.Z) - 1.72, v.F.shape)), .04)
    for x in (5.6, 7.9):
        v.cut(v.meet(v.rodx(0, 0, 9, x - .08, x + .08), np.broadcast_to(np.hypot(v.Y, v.Z) - 2.2, v.F.shape)), .03)
    v.cut(v.egg((6.7, 2.25, .95), (.85, .42, .55)), .14).cut(v.egg((3.0, 1.75, 1.0), (.5, .3, .4)), .10)
    v.cut(v.rodx(0, 0, .62, -1, 10), .06).cut(v.rodx(0, 0, 1.62, 7.3, 10), .14)
    return v.mesh()


def mouth_meat(vox=.040):
    """What it was torn out of, dried on round the back. It stops short of the bore."""
    v = Clay((-.5, 3.2), (-2.5, 2.5), (-3.0, 2.5), vox)
    g = np.random.default_rng(21)
    q = np.hypot(v.Y, v.Z)
    v.add(np.broadcast_to(np.minimum(np.float32(.24) - np.abs(q - 1.42), np.minimum(v.X - .15, 1.5 - v.X)), v.F.shape))
    for k in range(17):
        a, l, r = 2 * math.pi * k / 17 + g.normal(0, .1), g.uniform(.9, 2.6), g.uniform(.16, .28)
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.35, 1.46 * c, 1.46 * s), (.7 + l * .4, 1.90 * c, 1.90 * s), (.6 + l, 2.04 * c, 2.04 * s - .10)), L(r, r * .35, 15)), .10)
    for y, l in ((-.5, 1.1), (.25, .75), (.9, .5)):
        v.add(v.worm([(.7, y, -1.6), (.72, y, -1.7 - l * .7), (.7, y, -1.7 - l)], [.16, .06, .085]), .05)
    v.cut(v.rodx(0, 0, .95, -1, 9), .03)
    return v.mesh()


NIGHT = 2.55


def night_tube(vox=.040):
    """Half the goggles on a clamp: one hooded tube to look through, right through, with the battery box on its brow."""
    v = Vol((-3.6, 3.7), (-1.75, 1.75), (-.1, 5.0), vox)
    z = NIGHT
    v.add(v.rodx(0, z, lambda x: np.interp(x, [-3.4, -2.6, -2.5, -.2, 0, 2.1, 2.3, 3.4], [1.42, 1.42, 1.16, 1.16, 1.34, 1.34, 1.52, 1.52]), -3.3, 3.4, .12))
    v.add(v.box((-1.9, 1.5), (-.62, .62), (z + .9, z + 2.15), .14), .10)
    for x in L(-1.5, 1.1, 6):
        v.cut(v.box((x - .08, x + .08), (-9, -.52), (z + 1.45, z + 1.95)), .02).cut(v.box((x - .08, x + .08), (.52, 9), (z + 1.45, z + 1.95)), .02)
    v.add(v.box((-1.9, 1.9), (-.78, .78), (.0, 1.35), .10), .12)
    for x in (-1.2, 1.2):
        v.add(v.rody(x, .62, .30, -1.02, 1.02, .05), .03)
        for s in (1, -1):
            v.cut(v.box((x - .24, x + .24), *(((s * 1.02 - .07, s * 1.02 + .07),)), (.58, .66)), .01)
    for k in range(14):
        a = 2 * math.pi * k / 14
        v.cut(v.capsule((-3.6, 1.50 * math.cos(a), z + 1.50 * math.sin(a)), (-2.7, 1.50 * math.cos(a), z + 1.50 * math.sin(a)), .12), .03)
    v.cut(v.meet(v.box((2.4, 9), (-9, 9), (-9, z), .0), np.broadcast_to(v.X * .8 + (z - v.Z) * .8 - 2.75, v.F.shape)), .05)                          # the hood: longer above
    v.cut(v.rodx(0, z, .96, -9, 9), .05).cut(v.rodx(0, z, 1.26, 1.7, 9), .06)
    return v.mesh()


def night_ring():
    """Violet, round the edge of the glass; the middle is open, to see by."""
    t = L(0, 2 * math.pi, 56, endpoint=False)
    return join([tube([(1.78, 1.10 * math.cos(a), NIGHT + 1.10 * math.sin(a)) for a in t], .125, 12, close=True), at(tube([(-2.95, 1.02 * math.cos(a), NIGHT + 1.02 * math.sin(a)) for a in t], .07, 10, close=True))])


def stick_cup(vox=.040):
    """A spring clip and a cup, wired on under the barrel, for one stick grenade."""
    v = Vol((-5.2, 5.0), (-1.75, 1.75), (-3.9, .1), vox)
    c = -2.15
    v.add(v.box((-3.6, 2.4), (-.50, .50), (-1.05, 0), .10)).add(v.box((-3.8, 2.6), (-.80, .80), (-.42, -.02), .08), .04)
    v.add(v.rodx(0, c, 1.52, .4, 3.0, .10), .05).cut(v.rodx(0, c, 1.26, .9, 9), .05).cut(v.rodx(0, c, .64, -9, 9), .03)
    v.cut(v.box((1.3, 2.6), (-9, 9), (c - .42, c + .42), .10), .04)
    for x in (-3.0, -1.4):
        v.add(v.meet(v.rodx(0, c, .86, x - .30, x + .30, .05), np.broadcast_to(v.Z + 2.55, v.F.shape), .03), .04)
    v.cut(v.rodx(0, c, .60, -9, 9), .03)
    v.add(v.capsule((-4.4, 0, -.75), (-3.2, 0, -.75), .26), .08).add(v.rodx(0, -.75, .42, -4.9, -4.3, .08), .03)
    return v.mesh()


def stick_wood():
    return turned([(-4.6, 0), (-4.6, .40), (-4.45, .50), (-3.9, .52), (-3.2, .44), (1.0, .50), (1.25, .56), (1.3, 0)], (0, 0, -2.15), n=36)


def stick_head():
    return join([turned([(1.15, 0), (1.15, .62), (1.35, .70), (1.5, 1.12), (1.62, 1.18), (4.35, 1.18), (4.5, 1.10), (4.56, .9), (4.72, .84), (4.76, 0)], (0, 0, -2.15), n=48), turned([(-4.95, 0), (-4.95, .40), (-4.88, .48), (-4.40, .48), (-4.36, .40), (-4.36, 0)], (0, 0, -2.15), n=32)])


def stick_band():
    return join([turned([(a, 1.1), (a, 1.205), (b, 1.205), (b, 1.1)], (0, 0, -2.15), n=48) for a, b in ((3.45, 3.95), (4.05, 4.14))])


def flame_skull(vox=.032):
    """The head of a lost soul: bull horns, a long jaw, holes burnt behind the eyes. It looks ahead, on a strap of iron."""
    v = Clay((-2.0, 2.0), (-1.5, 1.5), (-1.65, 1.6), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .15, .45), (1.0, 1.05, .92))).add(v.worm(C3((0, -.45, .15), (0, -.72, -.45), (0, -.70, -.95)), L(.62, .42, 15)), .16)
    v.add(w(C3((.72, .10, .82), (1.35, .02, .92), (1.80, -.10, 1.42)), L(.27, .02, 15)), .10).add(w(C3((.06, -.92, .48), (.45, -.98, .66), (.88, -.60, .62)), L(.13, .15, 15)), .08)
    v.cut(e((.42, -.98, .22), (.29, .55, .19), turn=22), .05).cut(e((.12, -1.15, -.32), (.09, .30, .15), turn=-20), .03)
    v.cut(v.box((-.36, .36), (-1.5, -.75), (-1.08, -.92), .04), .03)
    for x in (.08, .25):
        v.add(w([(x, -1.02, -.80), (x, -1.06, -1.05)], [.085, .04]), .02).add(w([(x, -1.0, -1.22), (x, -1.05, -.98)], [.08, .035]), .02)
    v.cut(v.egg((0, .25, 1.30), (.78, .82, .62)), .06)
    return v.mesh()


def flame_fire(vox=.036):
    v = Clay((-1.4, 1.4), (-1.3, 1.6), (-.2, 4.0), vox)
    v.add(v.egg((0, .15, .55), (.80, .84, .72)))
    for x, y, h, r, s in ((0, .2, 3.1, .52, .25), (.45, .05, 2.3, .36, -.22), (-.48, .15, 2.55, .38, -.30), (.15, .62, 2.0, .36, .3), (-.2, -.32, 1.75, .32, .2)):
        v.add(v.worm(C3((x * .6, y, .7), (x + s * .6, y, .7 + (h - .7) * .36), (x - s * .5, y, .7 + (h - .7) * .70), (x + s * .7, y, h)), np.interp(L(0, 1, 22), [0, .3, .7, 1], [r, r * .95, r * .45, .015])), .14)
    return v.mesh()


def flame_eyes():
    return join([ball((s * .40, -.62, .20), .17) for s in (1, -1)])


def _on_side(p):
    return at(p, (0, 2.05, .15), turn=(0, 0, 90))


def skull_strap(vox=.036):
    """The bracket it is chained to."""
    v = Vol((-1.5, 1.5), (-.1, 3.4), (-1.2, 1.0), vox)
    v.add(v.box((-1.2, 1.2), (0, .32), (-.8, .8), .08)).add(v.box((-1.25, -.75), (.1, 2.9), (-.30, .30), .08), .06).add(v.box((-1.25, .1), (1.75, 2.35), (-.75, -.45), .06), .05)
    for x in (-.5, .8):
        for z in (-.5, .5):
            v.add(v.rody(x, z, .17, .3, .48, .05), .02)
    return v.mesh()


def under_claw():
    """The spider's claw, folded to go under a barrel, point ahead."""
    v = Clay((-3.9, 8.4), (-1.25, 1.25), (-3.6, .1), .045)
    v.add(v.box((-3.0, 1.0), (-.60, .60), (-.95, 0), .10)).add(v.rody(-1.0, -1.65, 1.08, -.72, .72, .10), .10)
    for y in (-.72, .72):
        v.add(v.rody(-1.0, -1.65, .74, *sorted((y, y * 1.35)), .05))
        for k in range(5):
            q = 2 * math.pi * k / 5
            v.cut(v.rody(-1.0 + .46 * math.cos(q), -1.65 + .46 * math.sin(q), .14, *sorted((y * 1.22, y * 3))), .02)
    v.add(v.box((-3.6, -1.6), (-.45, .45), (-2.35, -1.0), .12), .06)
    v.cut(v.box((-3.3, -2.2), (-9, -.38), (-1.95, -1.35), .06), .03).cut(v.box((-3.3, -2.2), (.38, 9), (-1.95, -1.35), .06), .03)
    v.add(v.plate([(-.9, -.72), (1.4, -.62), (2.5, -1.05), (2.4, -2.35), (.8, -2.75), (-.9, -2.62)], .60, r=.14), .05)
    v.cut(v.plate([(.4, -1.15), (1.7, -1.10), (1.9, -1.85), (.6, -2.05)], .14, r=.04, y=-.66), .04).cut(v.plate([(.4, -1.15), (1.7, -1.10), (1.9, -1.85), (.6, -2.05)], .14, r=.04, y=.66), .04)
    v.add(v.plate(CLAW, v.map(lambda x, z: np.interp(x, [2, 4, 6.5, 8.2], [.54, .44, .20, .03])), r=.12), .03)
    for x in (2.95, 3.3):
        v.cut(v.box((x - .06, x + .06), (-9, -.44), (-2.4, -.9)), .02).cut(v.box((x - .06, x + .06), (.44, 9), (-2.4, -.9)), .02)
    return v.mesh()


CLAW = spline([(2.0, -.85), (3.6, -.72), (5.6, -1.10), (8.2, -2.75), (5.7, -2.45), (4.0, -2.75), (2.1, -2.55)], 8, closed=True)


def under_blood():
    v = Clay((4.6, 8.6), (-.6, .6), (-3.4, -.6), .040)
    v.add(v.meet(v.plate(CLAW, v.map(lambda x, z: np.interp(x, [2, 4, 6.5, 8.2], [.54, .44, .20, .03])), r=.12) + .030, np.broadcast_to(v.X - 5.7 + .22 * np.sin(v.Z * 7 + v.Y * 3) + .12 * np.sin(v.Z * 17), v.F.shape), .03))
    v.add(v.worm([(6.6, 0, -2.45), (6.62, 0, -3.0)], [.07, .10]), .05).add(v.worm([(7.7, 0, -2.6), (7.7, 0, -2.9)], [.05, .08]), .04)
    return v.mesh()


def strong_arm(vox=.044):
    """The pink one's arm as a stock: it still has hold of the gun, by a bar, and the stump goes in your shoulder."""
    v = Clay((-15.0, -.6), (-2.6, 2.4), (-4.4, 2.6), vox)
    hand(v, (-3.35, .25, -.20), (1, 0, -.02), (0, 1, 0), 1.45, 1.05, 5)
    v.add(v.worm(C3((-3.2, .22, -.20), (-5.2, .05, -.35), (-7.6, 0, -1.55)), np.interp(L(0, 1, 15), [0, .25, .6, 1], [.62, .78, 1.28, 1.12])), .25)
    v.add(v.worm(C3((-7.5, 0, -1.5), (-9.6, 0, -.95), (-14.2, 0, -.55)), np.interp(L(0, 1, 15), [0, .30, .62, 1], [1.12, 1.45, 1.90, 1.55])), .30)
    v.add(v.egg((-7.9, .05, -2.55), (.80, .62, .62)), .35).add(v.egg((-11.0, -.9, .15), (2.0, 1.0, 1.05)), .30).add(v.egg((-5.9, .70, -.45), (1.4, .75, .8)), .25)
    for t in (0, .35, .70):
        v.cut(v.worm(C3((-7.1 - t, -1.30, .10), (-7.5 - t * .6, -1.36, -1.0), (-7.2 - t, -1.0, -2.2)), .05), .07)
    v.cut(np.broadcast_to(np.float32(-13.6) - v.X, v.F.shape), .22)
    return v.mesh()


def arm_clamp(vox=.036):
    """What it has hold of: a plate, two arms, an upright bar with a collar at each end."""
    v = Vol((-2.6, .1), (-1.45, 1.45), (-1.95, 1.75), vox)
    v.add(v.box((-.55, 0), (-1.20, 1.20), (-1.55, 1.35), .12))
    for z in (-1.42, 1.18):
        v.add(v.box((-2.15, -.3), (-.72, -.18), (z - .20, z + .20), .08), .06)
    v.add(v.capsule((-1.86, -.45, -1.55), (-1.86, -.45, 1.32), .27))
    for z in (-1.42, 1.18):
        v.add(v.meet(np.broadcast_to(np.float32(.44) - np.hypot(v.X + 1.86, v.Y + .45), v.F.shape), np.broadcast_to(.24 - np.abs(v.Z - np.float32(z)), v.F.shape), .05), .03)
    for y in (-.8, .8):
        for z in (-1.15, .95):
            v.add(v.rodx(y, z, .18, -.68, -.5, .05), .02)
    return v.mesh()


def arm_stump():
    v = Clay((-.6, 2.4), (-2.3, 2.3), (-2.6, 2.3), .046)
    rag(v, 0, 1.42, seed=14, long=1.7, n=17, fat=.36)
    return at(v.mesh(), (-13.65, 0, -.60), turn=(0, 0, 180))


def arm_knob():
    v = Clay((-.4, 2.8), (-1.2, 1.2), (-1.2, 1.2), .040)
    v.add(v.worm([(-.3, 0, 0), (1.7, 0, 0)], [.52, .50])).add(v.egg((1.9, -.42, .1), (.58, .52, .60)), .10).add(v.egg((1.9, .42, -.05), (.55, .52, .56)), .10).cut(v.egg((2.45, 0, .02), (.34, .14, .5)), .06)
    return at(v.mesh(), (-13.6, 0, -.5), turn=(0, 0, 180))


def hung_hand(vox=.030):
    """A hand on a hook: palm open, fingers up, as it hangs."""
    v = Clay((-1.5, 1.5), (-1.0, 1.0), (-4.6, -1.2), vox)
    v.add(v.worm([(0, .05, -4.2), (0, 0, -3.35)], [.40, .34]))
    hand(v, (0, 0, -3.35), (0, 0, 1), (0, 1, 0), .92, .30, 7)
    return at(v.mesh(), (0, 0, .0))


def hung_stump(vox=.030):
    v = Clay((-.4, 1.5), (-.8, .8), (-.8, .8), vox)
    rag(v, 0, .44, seed=17, long=1.0, n=11, fat=.13)
    return at(v.mesh(), (0, .05, -4.15), turn=(0, 90, 0))


def hung_hook():
    P = C3((0, 0, -1.35), (.02, .02, -1.9), (.05, .10, -2.35), (.02, -.25, -2.75), (0, -.72, -2.62), (0, -.80, -2.20))
    return join([chain([(0, 0, 0), (0, 0, -1.15)], .46, .060), at(tube([(.20 * math.cos(a), 0, .20 * math.sin(a)) for a in L(0, 2 * math.pi, 32, endpoint=False)], .055, 10, close=True), (0, 0, -1.22)), tube(P, np.interp(L(0, 1, len(P)), [0, .8, 1], [.085, .085, .012]), 14)])


_at = lambda f, *t: (lambda: at(f(), turn=t))
_A = (0, 0, 0)
SHEET = dict(tin_box=(tin_box, 'box_olive', 0), rocket_crate=(crate_frame, 'box_olive', 0), cell_pack=(cell_pack, 'graft_steel', 0), goggles=(goggles, 'box_olive', 0), handset=(handset, 'box_olive', 0), petrol_can=(petrol_can, 'band_red', 0),
             drum=(drum, 'graft_steel', 0), chest_plate=(chest_plate, 'box_olive', .35), torn_cannon=(_at(torn_cannon, 0, 0, 8), 'graft_steel', .35), claw_leg=(claw_leg, 'cannon_blue', 0), brain=(brain_seat, 'cannon_blue', .25), severed_arm=(severed_arm, 'pink_hide', .30),
             gut_pile=(gut_pile, 'gut_pale', 0), gibbet=(gibbet, 'graft_steel', .30), goblet=(goblet, 'stake_bone', 0), stake=(stake_skull, 'stake_bone', .35), hound_head=(_at(hound_head, 0, 0, -22), 'pink_hide', .30))
WITH = dict(rocket_crate=[('crate_irons', crate_irons, 'graft_steel'), ('crate_rockets', crate_rockets, 'rocket_tan'), ('crate_bands', crate_bands, 'band_red')], cell_pack=[('cell_glass', cell_glass, 'sight_green')], goggles=[('goggle_glass', goggle_glass, 'night_violet')],
            handset=[('handset_cheeks', handset_cheeks, 'cannon_blue'), ('handset_lights', handset_lights, 'cell_blue'), ('antenna', antenna, 'cannon_blue')], petrol_can=[('petrol_spout', petrol_spout, 'cannon_blue')], drum=[('drum_slime', drum_slime, 'pool_green')],
            torn_cannon=[('cannon_meat', _at(cannon_meat, 0, 0, 8), 'torn_meat'), ('cannon_bone', _at(cannon_bone, 0, 0, 8), 'stake_bone')], claw_leg=[('claw_blood', claw_blood, 'pool_red')], brain=[('brain_top', brain, 'gut_pale'), ('brain_eyes', brain_eyes, 'charge_red')],
            severed_arm=[('arm_meat', arm_meat, 'torn_meat'), ('arm_bone', arm_bone, 'stake_bone')], gut_pile=[('gut_blood', gut_blood, 'pool_red')], gibbet=[('gibbet_chain', gibbet_chain, 'graft_steel'), ('gibbet_meat', gibbet_meat, 'torn_meat'), ('gibbet_bone', gibbet_bone, 'stake_bone')],
            goblet=[('goblet_fill', goblet_fill, 'pool_red')], stake=[('stake_pole', stake, 'graft_steel'), ('stake_meat', stake_meat, 'torn_meat')], hound_head=[('hound_eyes', _at(hound_eyes, 0, 0, -22), 'charge_red'), ('hound_neck', _at(hound_neck, 0, 0, -22), 'torn_meat')])

ATTACH = dict(
    cannon=dict(tag='Torn Cannon', place='muzzle', size=3, does=dict(hurt=1.2, kick=1.25, long=8.9), parts=[('steel', mouth_cannon, 'graft_steel', .3), ('meat', mouth_meat, 'torn_meat', 0)]),
    night=dict(tag='Night Glass', place='top', size=2, does=dict(sight=(0, 0, NIGHT)), parts=[('tube', night_tube, 'box_olive', 0), ('ring', night_ring, 'night_violet', 0)]),
    stick=dict(tag='Stick Grenade Cup', place='under', size=2, does=dict(fires='64StickGrenadePlayer', ammo='RocketAmmo', use=1, wait=40), parts=[('cup', stick_cup, 'cannon_blue', 0), ('wood', stick_wood, 'rocket_tan', 0), ('head', stick_head, 'box_olive', 0), ('band', stick_band, 'band_red', 0)]),
    skull=dict(tag='Burning Skull', place='side', size=2, does=dict(light=1), parts=[('skull', lambda: _on_side(flame_skull()), 'stake_bone', 0), ('fire', lambda: _on_side(flame_fire()), 'skull_fire', 0), ('eyes', lambda: _on_side(flame_eyes()), 'charge_red', 0), ('strap', skull_strap, 'graft_steel', 0)]),
    claw=dict(tag='Spider Claw', place='under', size=3, does=dict(blade=75), parts=[('claw', under_claw, 'cannon_blue', 0), ('blood', under_blood, 'pool_red', 0)]),
    arm=dict(tag='Strong Arm', place='stock', size=3, does=dict(kick=.55), parts=[('arm', strong_arm, 'pink_hide', .25), ('clamp', arm_clamp, 'graft_steel', 0), ('stump', arm_stump, 'torn_meat', 0), ('knob', arm_knob, 'stake_bone', 0)]),
    hook=dict(tag='Hand on a Hook', place='charm', size=1, does={}, parts=[('hand', hung_hand, 'pink_hide', .35), ('stump', hung_stump, 'torn_meat', 0), ('hook', hung_hook, 'graft_steel', 0)]))
