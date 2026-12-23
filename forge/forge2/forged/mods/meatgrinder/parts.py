"""Meatgrinder's own fittings, sculpted: the machine it is named after, the butcher's tools that go with it, and what comes out.
In cm, facing -y, up +z, middle at 0. ATTACH: what it would put on a gun, standing as forge2/mounts.py says (x ahead, y left, z up)."""
import math

import numpy as np

from ...kit import bin as B
from ...kit.bin import at, tube
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay

C3 = lambda *P: spline(np.asarray(P, float), 7)
TAU = 2 * math.pi


def ball(c, r, n=22):
    return turned([(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=c, n=n * 2)


def helix(x0, x1, turns, r, n=26, y=0.0, z=0.0, ph=0.0):
    t = np.linspace(0, 1, int(turns * n))
    a = TAU * turns * t + ph
    return np.c_[x0 + (x1 - x0) * t, y + r(t) * np.cos(a) if callable(r) else y + r * np.cos(a), z + (r(t) if callable(r) else r) * np.sin(a)]


# ---------------------------------------------------------------- the machine
def mincer(vox=.034):
    """The mincer: a hopper, a barrel, a ring that holds the plate on, a foot to clamp it to something. Its throat is open all the way down."""
    v = Clay((-2.6, 2.6), (-1.55, 1.55), (-2.3, 2.75), vox)
    v.add(v.rodx(0, -.15, 1.02, -2.1, 1.75, .10))
    v.add(v.rodx(0, -.15, 1.34, 1.35, 2.15, .08), .03)
    B.knurl(v, 1.42, 2.08, 1.34, 22, .05, .6, 0, -.15)
    q = np.hypot(v.X + .35, v.Y)
    rr = np.interp(v.z, [0, 1.1, 1.75, 2.45, 2.6], [.68, .72, 1.05, 1.62, 1.66]).astype(np.float32)[None, None, :]
    v.add(v.meet(np.broadcast_to(rr - q, v.F.shape), np.broadcast_to(np.minimum(v.Z - .1, 2.6 - v.Z), v.F.shape), .05), .12)
    v.add(v.worm(C3((-.4, 0, -1.0), (-.6, 0, -1.55), (-1.3, 0, -1.95)), np.linspace(.42, .30, 15)), .15)      # its foot
    v.add(v.box((-1.9, .5), (-.55, .55), (-2.2, -1.85), .08), .08)
    v.add(v.rody(-1.35, -2.02, .20, -.62, .62, .04), .02)
    v.cut(v.meet(np.broadcast_to(rr - .20 - q, v.F.shape), np.broadcast_to(v.Z - .2, v.F.shape)), .05)
    v.cut(v.rodx(0, -.15, .84, -1.85, 9), .04)
    v.cut(v.rodx(0, -.15, .24, -9, 0))
    return v.mesh()


def mincer_plate(vox=.024):
    """The plate with the holes. The middle one is the bore."""
    v = Vol((1.72, 2.08), (-1.15, 1.15), (-1.3, 1.0), vox)
    v.add(v.rodx(0, -.15, 1.10, 1.78, 2.02, .03))
    for n, r in ((6, .40), (12, .78)):
        for y, z in B.RING(n, r):
            v.cut(v.rodx(y, z - .15, .125 if n == 12 else .13, -9, 9), .015)
    v.cut(v.rodx(0, -.15, .16, -9, 9), .015)
    return v.mesh()


def mincer_worm():
    """And the worm behind it."""
    P = helix(-1.7, 1.65, 4.2, .52, z=-.15)
    return join([tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .06, .9, 1], [.05, .22, .19, .10]), 10), tube([(-2.45, 0, -.15), (1.72, 0, -.15)], .20, 14)])


def mincer_crank():
    return join([tube(C3((-2.35, 0, -.15), (-2.52, -.05, -.1), (-2.55, -.7, .35), (-2.55, -1.5, .95)), .13, 12), at(turned([(0, 0), (0, .16), (.12, .22), (.9, .26), (1.05, .20), (1.08, 0)], n=28), (-2.55, -1.52, .97), (0, 0, 180))])


def cleaver(vox=.026):
    v = Vol((-2.9, 2.35), (-.35, .35), (-1.35, 1.0), vox)
    d = v.side([(-.55, .62), (1.95, .82), (2.18, .60), (2.12, -.98), (1.9, -1.15), (-.50, -.92), (-.62, -.20)])
    t = np.clip((v.z + 1.12) / .42, .08, 1).astype(np.float32)[None, None, :] * .105                          # ground to an edge along its bottom
    v.add(v.meet(np.broadcast_to(t - np.abs(v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .012))
    v.cut(v.rody(1.78, .42, .17, -9, 9), .02)
    v.add(v.plate([(-.62, .30), (-.62, -.22), (-1.0, -.12), (-2.7, -.12), (-2.7, .30)], .07, .03), .02)
    for x, z in ((1.2, -1.02), (.35, -.94)):                                                                 # chips
        v.cut(v.rody(x, z - .10, .15, -9, 9))
    return v.mesh()


def cleaver_grip(vox=.026):
    v = Vol((-2.95, -.8), (-.4, .4), (-.45, .6), vox)
    P = spline([(-.95, .36), (-1.8, .32), (-2.55, .42), (-2.82, .20), (-2.70, -.22), (-1.8, -.18), (-.95, -.20)], 7, closed=True)
    v.add(v.plate(P, .24, .12))
    v.cut(v.box((-9, 9), (-.075, .075), (-9, 9)))
    return v.mesh()


def cleaver_pins():
    return join([turned([(-.28, 0), (-.28, .075), (-.25, .09), (.25, .09), (.28, .075), (.28, 0)], at=(x, 0, .09), axis='y', n=20) for x in (-1.2, -1.8, -2.4)])


def gambrel(vox=.026):
    """The hook, on its swivel. It has a job in every version of this mod."""
    v = Clay((-1.45, 1.55), (-.5, .5), (-2.35, 2.35), vox)
    P = C3((0, 0, 1.15), (.02, 0, .10), (.10, 0, -.85), (-.18, 0, -1.72), (-.82, 0, -1.82), (-1.12, 0, -1.20), (-.92, 0, -.62))
    v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .15, .75, 1], [.16, .19, .17, .010])))
    v.add(v.capsule((0, 0, 1.0), (0, 0, 1.38), .26), .04)
    t = np.linspace(0, TAU, 36)
    v.add(v.worm(np.c_[.42 * np.cos(t), 0 * t, 1.80 + .42 * np.sin(t)], .115), .04)
    v.cut(v.worm([(.26 * math.cos(a), .26 * math.sin(a), 1.20) for a in np.linspace(0, TAU, 24)], .03), .01)
    return v.mesh()


def sawbar(vox=.026):
    """A length of its bar, chain on, some of the chain blunt."""
    v = Vol((-2.75, 2.75), (-.35, .35), (-1.15, 1.15), vox)
    e = lambda q: np.where(v.X > 1.9, q - np.hypot(v.X - 1.9, v.Z), q - np.abs(v.Z))
    v.add(v.meet(np.broadcast_to(np.minimum(e(.72), v.X + 2.65), v.F.shape), np.broadcast_to(.08 - np.abs(v.Y), v.F.shape), .02))
    for x in (-1.9, -.7, .5):
        v.cut(v.plate([(x, 0), (x + .62, 0)], 9, 0, width=.34), .02)
    v.add(v.rody(2.0, 0, .30, -.12, .12, .03), .01)
    return v.mesh()


def sawbar_chain():
    out = []
    P = [(x, .76, 0) for x in np.arange(-2.5, 1.9, .42)] + [(1.9 + .76 * math.sin(a), .76 * math.cos(a), a) for a in np.linspace(.18, math.pi - .18, 5)] + [(x, -.76, math.pi) for x in np.arange(1.7, -2.6, -.42)]
    for i, (x, z, a) in enumerate(P):
        v = Vol((-.26, .26), (-.18, .18), (-.14, .34), .022)
        v.add(v.box((-.20, .20), (-.13, .13), (-.09, .07), .03))
        if i % 2 == 0:
            v.add(v.plate([(-.17, .02), (-.15, .28), (.10, .24), (.19, .02)], .09, .02), .01)
            v.cut(v.rody(-.02, .11, .055, -9, 9), .01)
        else:
            for q in (-.10, .10):
                v.add(v.rody(q, -.01, .05, -.16, .16, .015))
        out.append(at(v.mesh(), (x, 0, z), (0, math.degrees(a), 0)))
    return join(out)


# ---------------------------------------------------------------- what comes out
def cannon(vox=.034):
    """An arm that was a gun: three steel sleeves and a mouth, off at the elbow."""
    v = Clay((-2.6, 2.7), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [-1.7, -.5, 1.5, 2.5], [.86, .98, 1.0, 1.06]), -1.7, 2.5, .08))
    for x, w in ((-1.2, .22), (-.15, .26), (.95, .22), (2.15, .30)):
        v.add(v.rodx(0, 0, 1.18, x - w, x + w, .07), .03)
    for k in range(3):
        a = TAU * k / 3 + .5
        v.add(v.capsule((-1.3, 1.08 * math.cos(a), 1.08 * math.sin(a)), (2.0, 1.08 * math.cos(a), 1.08 * math.sin(a)), .13), .04)
    v.cut(v.rodx(0, 0, .62, -.4, 9), .06)
    rng = np.random.default_rng(3)                                                                           # its back is ripped, not cut
    for k in range(11):
        a = TAU * k / 11
        L = rng.uniform(.25, .75)
        v.cut(v.worm([(-1.9, 1.0 * math.cos(a), 1.0 * math.sin(a)), (-1.7 + L, .98 * math.cos(a + .1), .98 * math.sin(a + .1))], [.24, .02]), .02)
    return v.mesh()


def cannon_meat(vox=.034):
    v = Clay((-3.4, -.8), (-1.2, 1.2), (-1.2, 1.2), vox)
    v.add(v.egg((-1.55, 0, 0), (.95, .80, .80)))
    rng = np.random.default_rng(5)
    for k in range(15):                                                                                      # strings of it, and lumps
        a, r = rng.uniform(0, TAU), rng.uniform(.15, .66)
        p = np.array([-1.9, r * math.cos(a), r * math.sin(a)])
        v.add(v.worm(C3(p, p + (-rng.uniform(.3, .6), rng.normal(0, .12), rng.normal(0, .12)), p + (-rng.uniform(.6, 1.3), rng.normal(0, .25), rng.normal(-.15, .22))), np.linspace(rng.uniform(.17, .28), .035, 15)), .10)
    return v.mesh()


def snapped_bone(to=(-1.6, 0, .05), L=1.65, r=.27, seed=2, vox=.026):
    """The end of a long bone, broken off: a tube with a ragged lip. It runs along -x."""
    rng = np.random.default_rng(seed)
    v = Clay((to[0] - L - .1, to[0] + .4), (to[1] - r - .1, to[1] + r + .1), (to[2] - r - .1, to[2] + r + .1), vox)
    a = np.arctan2(v.Z - to[2], v.Y - to[1])
    lip = .0
    for k, w in enumerate(rng.uniform(.10, .24, 4)):
        lip = lip + w * np.sin((k + 1) * a + rng.uniform(0, 6))
    q = np.hypot(v.Y - to[1], v.Z - to[2])
    v.add(v.meet(np.broadcast_to(np.minimum(r - q, q - r * .46), v.F.shape), np.broadcast_to(np.minimum(v.X - (to[0] - L + .42 + lip), to[0] + .3 - v.X), v.F.shape), .02))
    return v.mesh()


def hand(vox=.030):
    """A hand, still pointing at something."""
    v = Clay((-2.5, 2.7), (-1.05, .95), (-1.25, 1.35), vox)
    w = v.worm
    v.add(w(C3((-2.2, .0, -.05), (-1.2, .02, .0), (-.35, .05, .02)), np.linspace(.66, .50, 15)))                # forearm and wrist
    v.add(v.egg((.42, .02, .05), (.78, .36, .66)), .16)
    F = (((.95, -.05, .50), (1.55, -.10, .62), (2.05, -.08, .62), (2.48, -.02, .56), .215), ((1.05, -.02, .18), (1.62, -.28, .26), (1.72, -.72, .22), (1.35, -.84, .20), .22),
         ((1.02, .0, -.14), (1.50, -.34, -.12), (1.52, -.76, -.14), (1.18, -.82, -.14), .21), ((.90, .02, -.44), (1.28, -.30, -.50), (1.30, -.66, -.48), (1.00, -.72, -.46), .185))
    for a, b, c, d, r in F:
        v.add(w([a, b], [r * 1.05, r]), .10), v.add(w([b, c], [r * 1.02, r * .92]), .05), v.add(w([c, d], [r * .92, r * .80]), .04)
    v.add(w([(.10, -.18, .55), (.62, -.55, .92), (1.02, -.72, .98)], [.27, .22, .18]), .12)
    for z in (-.42, -.14, .16, .46):
        v.cut(w([(1.02, .32, z), (.25, .36, z * .7)], .022), .03)
    v.cut(v.egg((2.44, .16, .57), (.13, .075, .10)), .02)                                                     # a nail
    return v.mesh()


def hand_meat(vox=.030):
    v = Clay((-3.05, -1.5), (-.85, .85), (-.95, .75), vox)
    v.add(v.egg((-2.05, .0, -.05), (.42, .62, .62)))
    rng = np.random.default_rng(9)
    for k in range(9):
        a = rng.uniform(0, TAU)
        p = np.array([-2.2, .36 * math.cos(a), .36 * math.sin(a)])
        v.add(v.worm(C3(p, p + (-.28, rng.normal(0, .08), rng.normal(0, .08)), p + (-rng.uniform(.4, .75), rng.normal(0, .16), rng.normal(-.14, .12))), np.linspace(rng.uniform(.14, .22), .03, 15)), .08)
    return v.mesh()


def jaw(vox=.026):
    """A lower jaw with most of its teeth."""
    v = Clay((-1.65, 1.65), (-1.65, 1.25), (-.95, 1.25), vox)
    w = v.worms
    v.add(w(C3((.0, -1.32, -.42), (.55, -1.20, -.42), (1.02, -.45, -.36), (1.24, .55, -.18)), np.linspace(.32, .24, 22)))
    v.add(v.egg((0, -1.38, -.52), (.42, .24, .30)), .12)
    v.add(w([(1.24, .50, -.18), (1.32, .82, .38), (1.32, .92, .95)], [.25, .20, .13]), .10)
    v.add(w([(1.30, .72, .30), (1.26, .42, .80)], [.17, .06]), .08)
    v.add(w(C3((.0, -1.30, -.18), (.52, -1.16, -.18), (.98, -.42, -.14), (1.16, .32, -.02)), .20), .08)
    T = C3((.10, -1.36, .0), (.50, -1.16, .0), (.92, -.48, .02), (1.12, .22, .08))
    for i, k in enumerate(np.linspace(0, len(T) - 1, 7).astype(int)):
        p = T[k]
        for s in (1, -1):
            if (i, s) in ((2, 1), (5, -1)):                                                                  # two are gone
                v.cut(v.egg((s * p[0], p[1], p[2]), (.10, .10, .12)), .02)
                continue
            r = .095 if i < 3 else .145
            v.add(v.worm([(s * p[0], p[1], p[2] - .1), (s * p[0] * 1.01, p[1] - .02, p[2] + (.26 if i != 2 else .36))], [r, r * (.62 if i < 3 else .92)]), .015)
    return v.mesh()


def ribs(vox=.032):
    """A rack: five ribs and the piece of back they grow from."""
    v = Clay((-2.2, 2.45), (-1.05, .95), (-1.85, 1.75), vox)
    for k in range(5):
        x = -1.5 + k * .72
        L = 1 - .07 * abs(k - 2)
        P = C3((x, .35, 1.15), (x + .16, -.45, .95), (x + .34, -.78, .0), (x + .50, -.55, -1.35 * L))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .4, 1], [.20, .17, .15])), .03)
        v.cut(v.egg((x + .52, -.55, -1.46 * L), (.09, .09, .16)), .02)
        v.add(v.egg((x, .45, 1.28), (.31, .34, .33)), .10)
        v.add(v.worm([(x, .55, 1.35), (x - .05, .78, 1.62)], [.17, .08]), .06)
    return v.mesh()


def ribs_meat(vox=.034):
    v = Clay((-2.1, 2.3), (-1.0, .75), (-1.3, 1.5), vox)
    for k in range(4):
        x = -1.14 + k * .72
        P = C3((x, .30, 1.05), (x + .16, -.40, .86), (x + .34, -.68, .0), (x + .46, -.55, -.92 + .22 * (k % 2)))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [.34, .27, .16])), .10)
    v.add(v.worm(C3((-1.75, .30, 1.02), (0, .28, 1.05), (1.75, .32, 1.02)), .30), .12)
    return v.mesh()


def half_skull(vox=.030):
    """Something horned, from the nose up, the rest elsewhere."""
    v = Clay((-2.35, 2.35), (-1.45, 1.45), (-1.35, 1.85), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .15, .40), (1.10, 1.18, 1.0)))
    v.add(v.egg((0, -.58, .0), (.78, .66, .66)), .20)
    v.add(w(C3((.08, -1.12, .28), (.50, -1.06, .52), (.98, -.55, .48)), .18), .12)
    v.add(w(C3((.42, -1.0, -.36), (.80, -.78, -.30), (1.02, -.20, -.12)), .16), .10)
    v.cut(e((.46, -1.08, .06), (.29, .50, .22), turn=22), .05)
    v.cut(np.maximum(e((.10, -1.18, -.42), (.09, .36, .16), turn=14), v.egg((0, -1.18, -.30), (.06, .34, .16))), .03)
    H = C3((.80, .10, .85), (1.35, .0, 1.05), (1.85, -.25, .95), (2.15, -.62, .52))
    v.add(w(H, np.linspace(.32, .03, len(H))), .10)
    for i in range(3, 14, 2):
        r = np.interp(i / (len(H) - 1), [0, 1], [.32, .03]) + .02
        t = H[i + 1] - H[i - 1]
        t /= np.linalg.norm(t)
        a = np.cross(t, (0, 0, 1))
        a /= np.linalg.norm(a)
        c = np.cross(t, a)
        v.cut(w(np.array([H[i] + r * (math.cos(q) * a + math.sin(q) * c) for q in np.linspace(0, TAU, 12)]), .028), .02)
    rng = np.random.default_rng(4)                                                                           # where the rest came away
    x = np.linspace(-1.4, 1.4, 15)
    edge = np.interp(v.x, x, -.72 + rng.uniform(-.17, .20, 15)).astype(np.float32)[:, None, None]
    v.cut(np.broadcast_to(edge - v.Z, v.F.shape), .02)
    v.cut(v.egg((.42, -.15, 1.42), (.30, .34, .28)), .03)                                                     # and one more, from above
    v.cut(v.egg((0, .15, .20), (.88, .95, .80)))
    for P in (((.62, -.30, 1.32), (.88, -.55, .98), (.70, -.82, .72)), ((.18, -.32, 1.38), (-.12, -.62, 1.10), (-.05, -.90, .82))):
        v.cut(v.worm(P, .028), .02)
    return v.mesh()


def boot(vox=.032):
    """There is still a foot in it. Its boot."""
    v = Clay((-2.25, 1.35), (-.95, .95), (-1.75, 1.35), vox)
    v.add(v.worm(C3((.35, 0, 1.05), (.32, 0, .20), (.25, 0, -.75)), np.linspace(.68, .62, 15)))
    v.add(v.worm(C3((.40, 0, -1.0), (-.6, 0, -1.02), (-1.45, 0, -1.12)), np.interp(np.linspace(0, 1, 15), [0, .6, 1], [.60, .54, .50])), .20)
    v.cut(v.box((-9, 9), (-9, 9), (-9, -1.42)))
    v.add(v.meet(v.box((-1.98, .98), (-.62, .62), (-1.66, -1.38), .08), np.broadcast_to(np.where(v.X < -1.35, .62 - np.hypot(v.X + 1.35, v.Y), 1.0), v.F.shape), .04), .02)
    v.cut(v.box((-.42, .20), (-9, 9), (-9, -1.56), .03), .02)
    for x in np.arange(-1.7, .9, .30):
        v.cut(v.box((x, x + .12), (-9, 9), (-9, -1.60)), .01)
    v.add(v.worm([(.35 + .74 * math.cos(t), .74 * math.sin(t), .98) for t in np.linspace(0, TAU, 40)], .10), .05)
    v.cut(v.capsule((.36, 0, .9), (.36, 0, 2), .56), .04)
    for k in range(5):                                                                                       # laces
        z, x = .55 - k * .26, -.30 - .02 * k - .10 * max(0, k - 3)
        v.add(v.worm(C3((x + .16, -.40, z), (x - .10, 0, z + .05), (x + .16, .40, z)), .055), .02)
    return v.mesh()


def boot_meat(vox=.030):
    v = Clay((-.5, 1.2), (-.75, .75), (.3, 1.75), vox)
    v.add(v.egg((.36, 0, .85), (.56, .56, .36)))
    rng = np.random.default_rng(6)
    for k in range(9):
        a = rng.uniform(0, TAU)
        p = np.array([.36 + .34 * math.cos(a), .34 * math.sin(a), .95])
        v.add(v.worm(C3(p, p + (rng.normal(0, .06), rng.normal(0, .06), .25), p + (rng.normal(0, .16), rng.normal(0, .16), rng.uniform(.2, .6))), np.linspace(rng.uniform(.13, .2), .03, 15)), .08)
    return v.mesh()


def boot_bone():
    return at(snapped_bone((0, 0, 0), 1.35, .20, 7), (.36, .0, .75), (0, 90, 0))


def spill(n=13):
    """What the floor is made of after ten seconds."""
    rng, out = np.random.default_rng(8), []
    for k in range(n):
        a, r = TAU * k / n * 2.4, .35 + 1.55 * (k / n) ** .7
        case = turned([(-.75, 0), (-.75, .16), (-.71, .18), (-.75, .22), (-.75, .29), (-.68, .30), (-.64, .24), (-.58, .27), (.72, .26), (.75, .25), (.75, .205), (-.50, .205), (-.50, 0)], n=26)
        out.append(at(case, (r * math.cos(a), .22 - .32 * (1 - k / n) * 2, r * math.sin(a) * .82), (rng.uniform(-24, 24), rng.uniform(0, 360), rng.uniform(-28, 28))))
    return join(out)


def shells():
    return join([turned([(-.98, 0), (-.98, .30), (-.90, .36), (-.86, .345), (1.0, .345), (1.02, .33), (1.02, .29), (-.5, .29), (-.5, 0)], at=(0, 0, 0), n=30)])


def spill_red():
    rng, out = np.random.default_rng(12), []
    for x, z, a in ((-1.55, -1.05, 25), (1.35, .95, -40), (.35, -1.45, 80)):
        v, f, b = shells()
        out.append(at((v, f, b), (x, -.45, z), (0, a, rng.uniform(-20, 20)), scale=.92))
    return join(out)


def knuckles(vox=.026):
    """Four holes and four opinions."""
    v = Clay((-2.0, 2.0), (-.85, .45), (-1.25, 1.0), vox)
    for x in (-1.17, -.39, .39, 1.17):
        v.add(v.rody(x, .05 + .10 * (abs(x) < 1), .56, -.24, .24, .10), .04)
    v.add(v.plate(spline([(-1.35, -.35), (-.6, -.62), (0, -.72), (.6, -.62), (1.35, -.35)], 8), .24, .10, width=.52), .12)
    for x in (-1.17, -.39, .39, 1.17):
        z = .05 + .10 * (abs(x) < 1)
        v.cut(v.rody(x, z, .34, -9, 9), .05)
        v.add(v.worm([(x, 0, z + .48), (x, 0, z + .66), (x, 0, z + .95)], [.22, .16, .012]), .04)
    return v.mesh()


# name: (its solid, its material on the sheet, speckle on it 0..1)
SHEET = dict(mincer=(mincer, 'tinned', .45), cleaver=(cleaver, 'tinned', .5), gambrel=(gambrel, 'grinder_black', 0), sawbar=(sawbar, 'tinned', .4), knuckles=(knuckles, 'grinder_black', 0), spill=(spill, 'fresh_brass', 0), cannon=(cannon, 'torn_steel', .3),
             hand=(hand, 'dead_skin', .4), jaw=((lambda: at(jaw(), turn=(30, 0, 18))), 'sawn_bone', .35), ribs=(ribs, 'sawn_bone', 0), half_skull=(half_skull, 'sawn_bone', .35), boot=(boot, 'grinder_black', 0))
WITH = dict(mincer=[('mincer_plate', mincer_plate, 'fresh_brass'), ('mincer_worm', mincer_worm, 'grinder_black'), ('mincer_crank', mincer_crank, 'grinder_black')], cleaver=[('cleaver_grip', cleaver_grip, 'grinder_black'), ('cleaver_pins', cleaver_pins, 'fresh_brass')], sawbar=[('sawbar_chain', sawbar_chain, 'grinder_black')],
            spill=[('spill_red', spill_red, 'hull_plastic')], cannon=[('cannon_meat', cannon_meat, 'raw_meat'), ('cannon_bone', lambda: snapped_bone((-1.9, .05, .1), 1.75, .26), 'sawn_bone')], hand=[('hand_meat', hand_meat, 'raw_meat'), ('hand_bone', lambda: join([snapped_bone((-2.1, .1, .14), .95, .15, 3), snapped_bone((-2.1, -.12, -.18), .75, .12, 4)]), 'sawn_bone')],
            ribs=[('ribs_meat', ribs_meat, 'raw_meat')], boot=[('boot_meat', boot_meat, 'raw_meat'), ('boot_bone', boot_bone, 'sawn_bone')])


# ================================================================ what goes on a gun
def throat(which):
    """The front of the mincer on the end of a barrel: plate, ring, blades behind it. The shot goes through the middle hole; whoever is close goes through the rest."""
    if which == 'plate':
        v = Vol((2.62, 3.18), (-1.45, 1.45), (-1.45, 1.45), .026)
        v.add(v.rodx(0, 0, 1.36, 2.72, 3.05, .04))
        for n, r in ((9, .98), (5, .0)):
            if r:
                for y, z in B.RING(n, r):
                    v.cut(v.rodx(y, z, .20, -9, 9), .02)
        v.cut(v.rodx(0, 0, .60, -9, 9), .04)
        return v.mesh()
    if which == 'blades':
        v = Vol((3.0, 3.6), (-1.5, 1.5), (-1.5, 1.5), .028)
        for k in range(4):
            a = TAU * k / 4 + .4
            f = lambda q, d: (q * math.cos(a) - d * math.sin(a), q * math.sin(a) + d * math.cos(a))
            y, z = v.Y, v.Z
            u, t = y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
            d = np.minimum(np.minimum(u - .62, 1.34 - u), np.minimum(t + .24 + .1 * u, .20 - .22 * (u - .6) - t))
            h = np.clip((t + .30) / .42, .06, 1) * .17
            v.add(v.meet(np.broadcast_to(np.minimum(v.X - 3.06, 3.06 + 2 * h - v.X), v.F.shape), np.broadcast_to(d, v.F.shape), .012))
        v.add(B._tube(v, .60, .80, 3.04, 3.44, .03))
        return v.mesh()
    v = Clay((-1.4, 3.4), (-1.85, 1.85), (-1.85, 1.85), .034)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [-1.3, .4, 1.4, 3.0], [1.12, 1.12, 1.42, 1.50]), -1.3, 2.7, .08))
    v.add(v.rodx(0, 0, 1.70, 2.0, 3.0, .08), .04)
    B.knurl(v, 2.08, 2.92, 1.70, 26, .055, .6)
    for y, z in B.RING(3, 1.45, 30):                                                                         # three wings to turn it off with
        v.add(v.capsule((1.2, y * .9, z * .9), (1.9, y * 1.06, z * 1.06), .20), .06)
    v.cut(v.rodx(0, 0, .82, -9, 9), .05)
    v.cut(v.rodx(0, 0, 1.38, 2.70, 9), .03)
    return v.mesh()


def three_tubes(which):
    """The rocket launcher's trick for anybody: three tubes, one pull."""
    T = [(-.66, -1.25), (.66, -1.25), (0, -2.35)]
    if which == 'rockets':
        return join([turned([(2.0, 0), (2.0, .40), (3.3, .40), (3.6, .44), (3.9, .38), (4.35, .20), (4.6, .04), (4.62, 0)], at=(0, y, z), n=30) for y, z in T])
    v = Clay((-3.2, 4.0), (-1.5, 1.5), (-3.2, .06), .038)
    v.add(v.box((-2.5, 2.5), (-.55, .55), (-.55, 0), .07))
    for y, z in T:
        v.add(v.rodx(y, z, .64, -2.9, 3.7, .06), .05)
        v.add(v.rodx(y, z, .76, 3.1, 3.7, .05), .02)
    for x in (-2.0, .1, 2.1):
        d = v.F * 0 - 9
        for y, z in T:
            d = np.maximum(d, .80 - np.hypot(v.Y - y, v.Z - z))
        v.add(v.meet(d.astype(np.float32), np.broadcast_to(.20 - np.abs(v.X - x), v.F.shape), .05), .02)
    v.add(v.plate([(-2.6, -.4), (2.4, -.4), (1.9, -1.3), (-2.3, -1.3)], .34, .06), .08)
    for y, z in T:
        v.cut(v.rodx(y, z, .47, -9, 9), .04)
    return v.mesh()


def auger_drum(which):
    """A drum with an auger in it. It does not feed. It pushes."""
    if which == 'worm':
        P = helix(-1.55, 1.55, 3.2, 1.55, z=-2.5)
        return join([tube(P, .30, 10), tube([(-1.8, 0, -2.5), (1.8, 0, -2.5)], .55, 20)])
    if which == 'rounds':
        out = []
        for k in range(11):
            a = math.radians(-92 + k * 18.4)
            out += [at(q, (-1.0, 2.35 * math.sin(a), -2.5 - 2.35 * math.cos(a))) for q in B.cartridge(case=.27, neck=.27, bullet=.21, long=1.5, tip=.65, rim=.29)]
        return join(out)
    v = Vol((-2.1, 2.1), (-3.1, 3.1), (-5.6, 1.25), .048)
    v.add(v.rodx(0, -2.5, 2.92, -1.85, 1.85, .16))
    v.add(v.box((-1.5, 1.5), (-1.15, 1.15), (-.6, 1.1), .10), .15)
    v.cut(v.rodx(0, -2.5, 2.66, -1.55, 1.55, .05))
    v.cut(v.box((-1.18, 1.18), (-.9, .9), (-.05, 9), .05), .04)
    for s in (1, -1):                                                                                        # windows in both faces, bars left
        for y, z in B.RING(6, 1.0, 30):
            v.cut(v.capsule((s * 1.7, y * 1.35, -2.5 + z * 1.35), (s * 1.7, y * 1.95, -2.5 + z * 1.95), .52), .05)
    A = np.arctan2(v.Y, -(v.Z + 2.5))
    v.cut(v.meet(np.broadcast_to(np.minimum(np.hypot(v.Y, v.Z + 2.5) - 2.4, (1.75 - np.abs(A)) * 2.4), v.F.shape), np.broadcast_to(.95 - np.abs(v.X), v.F.shape), .06), .04)
    for k in range(5):
        a = math.radians(-76 + k * 38)
        v.add(v.capsule((-1.6, 2.80 * math.sin(a), -2.5 - 2.80 * math.cos(a)), (1.6, 2.80 * math.sin(a), -2.5 - 2.80 * math.cos(a)), .13), .03)
    return v.mesh()


def work_lamp(which):
    """The bulb over the block, in its cage, on an arm."""
    c = np.array([1.0, 1.75, -.1])
    if which == 'bulb':
        return at(turned([(-.9, 0), (-.9, .28), (-.6, .32), (-.2, .56), (.25, .62), (.62, .45), (.80, .18), (.84, 0)], n=36), tuple(c))
    v = Clay((-1.9, 2.4), (-.04, 2.75), (-1.15, 1.0), .034)
    v.add(v.box((-1.7, .5), (0, .40), (-.8, .8), .08))
    v.add(v.worm(C3((-1.1, .3, -.1), (-1.45, 1.1, -.1), (-1.1, 1.72, -.1), (-.3, 1.75, -.1)), .20), .08)
    v.add(v.rodx(c[1], c[2], .52, -.6, .30, .08), .05)
    v.add(v.rodx(c[1], c[2], .86, .22, .42, .05), .04)
    v.cut(v.rodx(c[1], c[2], .40, -.2, 9), .03)
    for k in range(6):
        a = TAU * k / 6
        v.add(v.worm(C3((.35, c[1] + .80 * math.cos(a), c[2] + .80 * math.sin(a)), (1.35, c[1] + .84 * math.cos(a), c[2] + .84 * math.sin(a)), (2.1, c[1] + .42 * math.cos(a), c[2] + .42 * math.sin(a)), (2.25, c[1], c[2])), .065), .02)
    t = np.linspace(0, TAU, 40)
    v.add(v.worm(np.c_[0 * t + 1.25, c[1] + .84 * np.cos(t), c[2] + .84 * np.sin(t)], .06), .02)
    return v.mesh()


def tooth_sight(which):
    """Iron sights, except they were his. A back tooth with a notch in it, and an eye tooth in front."""
    if which == 'dot':
        return ball((2.35, 0, 1.52), .085, 14)
    if which == 'teeth':
        v = Clay((-2.4, 2.8), (-.8, .8), (.2, 1.75), .024)
        v.add(v.box((-2.05, -1.25), (-.58, .58), (.35, 1.28), .22))
        for x in (-1.92, -1.38):
            for y in (-.40, .40):
                v.add(v.egg((x, y, 1.26), (.22, .22, .30)), .08)
        v.cut(v.box((-9, 0), (-.16, .16), (1.16, 9), .04), .03)
        v.cut(v.worm([(-1.65, -.6, 1.30), (-1.65, .6, 1.30)], .08), .05)
        v.add(v.worm(C3((2.35, 0, .3), (2.40, 0, .95), (2.35, 0, 1.46)), np.linspace(.30, .07, 15)))
        return v.mesh()
    v = Vol((-2.6, 2.9), (-.85, .85), (-.02, .62), .030)
    v.add(v.box((-2.4, 2.75), (-.62, .62), (0, .34), .06))
    for x in (-1.65, 2.35):
        v.add(v.box((x - .52, x + .52), (-.70, .70), (.2, .54), .08), .03)
    for x in (-.5, .35, 1.2):
        v.cut(v.box((x - .22, x + .22), (-9, 9), (.18, 9), .03), .02)
    return v.mesh()


def finger(which):
    if which == 'hook':
        return join([B.chain([(0, 0, .05), (0, 0, -.95)], .38, .052), at(gambrel(.032), (.12, 0, -1.75), (0, 0, 90), scale=.38)])
    if which == 'bone':
        return at(snapped_bone((0, 0, 0), .55, .115, 5, .018), (0, .0, -2.10), (0, 90, 0))
    v = Clay((-.45, .45), (-.6, .35), (-4.05, -2.0), .020)
    v.add(v.worm(C3((0, 0, -2.25), (0, .02, -2.75), (0, -.06, -3.30), (0, -.22, -3.78)), np.interp(np.linspace(0, 1, 22), [0, .25, .5, .8, 1], [.25, .27, .235, .235, .19])))
    for z in (-2.80, -3.32):
        for o in (-.05, .05):
            v.cut(v.worm([(-.2, .20, z + o), (.2, .20, z + o)], .025), .03)
    v.cut(v.egg((0, -.0, -3.80), (.13, .10, .20)), .02)
    return v.mesh()


P = lambda f, *a: (lambda: f(*a))
ATTACH = dict(
    throat=dict(tag='The Grinder', place='muzzle', size=3, does=dict(blade=65, long=3.4, kick=1.1), parts=[('body', P(throat, 'body'), 'tinned', .4), ('plate', P(throat, 'plate'), 'fresh_brass', 0), ('blades', P(throat, 'blades'), 'grinder_black', 0)]),
    three_tubes=dict(tag='Three Tubes', place='under', size=3, does=dict(fires='Rocket2', ammo='RocketAmmo', use=3, wait=30), parts=[('tubes', P(three_tubes, 'tubes'), 'grinder_black', 0), ('rockets', P(three_tubes, 'rockets'), 'torn_steel', 0)]),
    auger=dict(tag='Auger Drum', place='magazine', size=2, does=dict(more=60), parts=[('drum', P(auger_drum, 'drum'), 'grinder_black', 0), ('worm', P(auger_drum, 'worm'), 'tinned', 0), ('rounds', P(auger_drum, 'rounds'), 'fresh_brass', 0)]),
    work_lamp=dict(tag='The Lamp over the Block', place='side', size=1, does=dict(light=1), parts=[('cage', P(work_lamp, 'cage'), 'tinned', 0), ('bulb', P(work_lamp, 'bulb'), 'muzzle_hot', 0)]),
    teeth=dict(tag='His Teeth', place='top', size=1, does=dict(sight=(-2.3, 0, 1.52), spread=.7), parts=[('rail', P(tooth_sight, 'rail'), 'grinder_black', 0), ('teeth', P(tooth_sight, 'teeth'), 'sawn_bone', 0), ('dot', P(tooth_sight, 'dot'), 'muzzle_hot', 0)]),
    finger=dict(tag='A Finger', place='charm', size=1, does=dict(), parts=[('hook', P(finger, 'hook'), 'tinned', 0), ('finger', P(finger, 'finger'), 'dead_skin', 0), ('bone', P(finger, 'bone'), 'sawn_bone', 0)]))
