"""Shadow Warrior's own fittings, sculpted, and what it would hang on a gun. Only Shadow Warrior's. In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.shadow import parts as P
    P.guardian()  P.riot_nose()  ...        each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)

Everything in ATTACH stands on its own (0, 0, 0) as forge2/mounts.py says: x ahead, y left, z up."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.ornament import Board
from ...kit.solids import join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
RING = lambda r, n=60, c=(0, 0, 0), ax='y': np.array([{'y': (c[0] + r * math.cos(a), c[1], c[2] + r * math.sin(a)), 'x': (c[0], c[1] + r * math.cos(a), c[2] + r * math.sin(a)), 'z': (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2])}[ax] for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])


def _ball(c, r, n=22):
    t = np.linspace(0, math.pi, n)
    v, f, b = turned([(c[0] - r * math.cos(a), r * math.sin(a)) for a in t], at=(0, c[1], c[2]), n=n * 2)
    return v, f, b


# ================================================================ creatures
def guardian(vox=.032):
    """A guardian's head, as he carries it: the brow in one lump, a jaw that comes out further than the nose. Teeth, eyes, gold and hair are guardian_teeth, _eyes, _band, _tail."""
    v = Clay((-2.1, 2.1), (-2.1, 1.9), (-2.1, 2.0), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .35, .65), (1.22, 1.35, 1.05)))
    v.add(v.egg((0, -.35, -.45), (1.05, 1.0, .95)), .35)
    v.add(v.egg((0, -.72, -1.18), (.92, .86, .52)), .22)                                              # the jaw
    v.add(w(C3((.03, -1.12, .30), (.42, -1.20, .50), (.88, -.86, .52), (1.12, -.36, .30)), np.linspace(.27, .20, 22)), .16)      # brow
    v.add(v.worm([(0, -1.10, .32), (0, -.95, 1.05), (0, -.40, 1.55)], [.16, .12, .05]), .20)
    v.add(v.egg((0, -1.22, -.20), (.36, .34, .28)), .16)                                               # nose: flat, two holes
    v.add(e((.25, -1.22, -.28), (.19, .20, .15)), .08)
    v.cut(e((.17, -1.48, -.30), (.085, .18, .075), turn=20), .03)
    v.add(w(C3((.50, -1.02, -.10), (.88, -.80, -.28), (1.06, -.36, -.62)), .24), .20)                   # cheeks
    v.cut(e((.50, -1.22, .10), (.27, .34, .135), turn=16), .05)                                        # eyes, small
    v.cut(v.worm(C3((-.80, -1.10, -.66), (-.42, -1.45, -.80), (0, -1.52, -.76), (.42, -1.45, -.80), (.80, -1.10, -.66)), .19), .07)      # mouth
    v.add(w(C3((.03, -1.50, -1.02), (.48, -1.42, -1.04), (.88, -1.00, -.88)), .13), .08)                # lip
    P = C3((1.05, -.05, .15), (1.42, .12, .42), (1.86, .28, .98))
    v.add(w(P, np.linspace(.34, .05, len(P))), .14)                                                    # ears
    v.cut(w(C3((1.20, -.22, .22), (1.45, -.10, .46), (1.70, .06, .80)), [.13] * 8 + [.03] * 7), .05)
    for k in range(3):
        v.cut(v.worm(C3((-.40, -1.22 + .16 * k, .82 + .22 * k), (0, -1.16 + .17 * k, .92 + .20 * k), (.40, -1.22 + .16 * k, .82 + .22 * k)), .032), .03)   # its forehead folds
    for s, z in ((.62, -.42), (.80, -.52)):
        v.cut(w(C3((s - .22, -1.35, z + .16), (s, -1.12, z), (s + .06, -.95, z - .30)), .030), .03)
    v.add(v.rodz(0, .62, .36, 1.35, 1.72, .06) if hasattr(v, 'rodz') else v.worm([(0, .62, 1.35), (0, .66, 1.66)], .34), .12)
    rng = np.random.default_rng(5)
    for _ in range(16):
        a, h = rng.uniform(-2.4, 2.4), rng.uniform(-.1, 1.1)
        q = 1 - ((h - .65) / 1.05) ** 2
        if q > .1:
            v.add(v.egg((1.22 * math.sqrt(q) * math.sin(a), .35 - 1.35 * math.sqrt(q) * math.cos(a) * -1 if abs(a) > 1.5 else .35 - 1.35 * math.sqrt(q) * math.cos(a), h), (rng.uniform(.05, .10),) * 3), .06)
    v.cut(v.box((-3, 3), (-3, 3), (-3, -1.72)), .04)
    return v.mesh()


def guardian_teeth():
    out = []
    for s in (1, -1):
        P = C3((s * .60, -1.36, -.98), (s * .70, -1.62, -.72), (s * .66, -1.60, -.30))
        out.append(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.12, .115, .015]), 12))
        P = C3((s * .36, -1.42, -.98), (s * .39, -1.60, -.80), (s * .37, -1.58, -.56))
        out.append(tube(P, np.linspace(.085, .012, len(P)), 10))
        for x, L in ((.10, .20), (.22, .17)):
            out.append(tube([(s * x, -1.44, -.98), (s * x, -1.52, -.86), (s * x, -1.52, -.98 + L + .05)], [.075, .065, .02], 10))
        for x, L in ((.12, .17), (.29, .20), (.47, .24)):
            out.append(tube([(s * x, -1.36 + x * .2, -.58), (s * x, -1.46 + x * .25, -.70), (s * x, -1.44 + x * .25, -.62 - L)], [.075, .065, .015], 10))
    return join(out)


def guardian_eyes():
    return join([_ball((s * .50, -.98, .10), .17) for s in (1, -1)])


def guardian_band():
    return join([tube(np.array([(.40 * math.cos(a), .66 + .40 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]), .085, 10, close=True) for z in (1.56, 1.71, 1.86)])


def hair(root=(0, .66, 1.55), long=3.6, r=.30, n=26, seed=2):
    """A tail of it, tied: rises, falls, and comes to a brush. For the guardian, for a pommel, for a charm."""
    rng, out = np.random.default_rng(seed), []
    root = np.asarray(root, float)
    for _ in range(n):
        a, q = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.random())
        o = root + (q * math.cos(a), q * math.sin(a), 0)
        d, L = np.array([rng.uniform(-.30, .30), rng.uniform(-.2, .2)]), long * rng.uniform(.78, 1.05)
        P = C3(o, o + (0, .05, .45), o + (d[0] * .5, .62 + d[1] * .5, .62), o + (d[0], 1.02 + d[1], .05), o + (d[0] * 1.3, 1.10 + d[1] * 1.3, -L * .55), o + (d[0] * .7 + .16 * math.sin(a * 2), .98 + d[1], -L + .3))
        out.append(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .5, .9, 1], [.10, .105, .07, .012]), 8))
    return join(out)


def dragon_mouth(r=.95, vox=.032):
    """A dragon for the end of a barrel: the bore comes out of its throat, straight through. r: the hole."""
    v = Clay((-2.3, 2.3), (-2.5, 1.7), (-2.2, 2.8), vox)
    e, w = v.eggs, v.worms
    v.add(v.rody(0, 0, r + .42, -.35, 1.6, .10))
    v.add(v.egg((0, .10, .95), (1.42, 1.20, .92)), .30)                                               # its skull, over the bore
    v.add(v.worm(C3((0, -.30, 1.18), (0, -1.10, 1.22), (0, -1.85, 1.10)), [.62] * 7 + [.60] * 4 + [.52] * 4), .25)       # the snout
    v.add(e((.36, -1.95, 1.28), (.30, .34, .25)), .12)                                                 # nostrils that flare
    v.cut(e((.40, -2.24, 1.30), (.12, .22, .11), turn=25), .04)
    v.add(w(C3((.52, -1.95, .92), (.95, -1.30, .84), (1.28, -.55, .66), (1.42, .10, .30)), .22), .16)   # upper lip, back to the hinge
    v.add(w(C3((.02, -1.95, -1.18), (.60, -1.62, -1.20), (1.12, -.75, -1.02), (1.42, .10, -.20)), np.linspace(.26, .30, 22)), .20)          # the jaw, open
    v.add(v.egg((0, -.55, -1.28), (.95, 1.15, .30)), .20)
    v.add(w(C3((.20, -.98, 1.62), (.66, -.92, 1.84), (1.18, -.40, 1.78), (1.45, .15, 1.45)), np.linspace(.18, .26, 22)), .14)       # brows, to a point behind
    v.cut(e((.78, -.88, 1.45), (.34, .34, .20), turn=18), .05)
    for z, L in ((1.75, 1.0), (1.10, .8), (.45, .65)):                                                    # the mane, flames
        P = C3((1.20, .20, z), (1.60, .75, z + .35), (1.70, 1.35, z + .25 + L * .3), (2.05, 1.62, z + .55 + L * .4))
        v.add(w(P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [.26, .20, .03])), .12)
    P = C3((.52, .10, 1.72), (.66, .72, 2.10), (.88, 1.20, 2.08), (1.02, 1.55, 2.55))
    v.add(w(P, np.interp(np.linspace(0, 1, len(P)), [0, .6, 1], [.24, .15, .03])), .10)                  # horns
    for k in range(5):
        v.add(v.egg((0, -.10 + .36 * k, 1.86 - .05 * k * k + .04), (.10, .20, .24)), .06)                  # a crest
    v.add(w(C3((.25, -1.55, -1.42), (.40, -1.45, -1.85), (.28, -1.75, -2.10)), np.linspace(.17, .03, 15)), .10)
    v.cut(v.rody(0, 0, r, -4, 4), .06)
    for x, y, z, L, q in ((.50, -1.98, .86, .62, .13), (.84, -1.45, .74, .40, .105), (1.08, -.92, .62, .36, .10)):
        v.add(w([(x, y, z), (x * .98, y - .05, z - L * .6), (x * .90, y + .02, z - L)], [q, q * .72, .018]), .03)
    for x, y, z, L, q in ((.42, -1.84, -1.02, .55, .12), (.78, -1.38, -.98, .38, .10), (1.02, -.88, -.88, .34, .095)):
        v.add(w([(x, y, z), (x * .98, y - .06, z + L * .6), (x * .90, y, z + L)], [q, q * .72, .018]), .03)
    v.cut(v.rody(0, 0, r * .98, -4, 4), .02)                                                             # nothing left in the bore
    return v.mesh()


def dragon_eyes():
    return join([_ball((s * .80, -.86, 1.45), .20) for s in (1, -1)])


def whiskers():
    out = []
    for s in (1, -1):
        P = C3((s * .62, -2.02, 1.10), (s * 1.30, -2.25, 1.20), (s * 1.85, -1.75, .70), (s * 2.25, -1.10, .95), (s * 2.55, -.70, .55))
        out.append(tube(P, np.linspace(.075, .018, len(P)), 10))
    return join(out)


def koi(vox=.032):
    """A koi, curling: for a grip's end, a trigger guard's front, a charm. Its fins are thin and rayed."""
    v = Clay((-3.0, 2.3), (-1.2, 1.2), (-1.8, 1.7), vox)
    P = C3((-2.15, 0, .50), (-1.30, 0, -.02), (-.35, 0, -.22), (.70, 0, -.05), (1.55, 0, .30), (2.15, 0, .52))
    t = np.linspace(0, 1, len(P))
    R = np.interp(t, [0, .15, .45, .62, .80, .92, 1], [.12, .22, .54, .66, .56, .36, .15])
    v.add(v.worm(P, R))
    thin = lambda Q, k=.055: v.meet(v.plate(Q, k, .02), v.F * 0 + 9)
    v.add(thin(spline([(-2.05, .52), (-2.45, 1.10), (-2.90, 1.45), (-2.72, .85), (-2.78, .45), (-2.88, .02), (-2.70, -.42), (-2.35, .10)], 8, closed=True)), .07)           # tail
    v.add(thin(spline([(-1.05, .10), (-.95, .75), (-.55, 1.30), (.10, 1.42), (.45, 1.02), (.95, .52), (.2, .2)], 8, closed=True)), .10)                       # back fin
    for s in (1, -1):
        for a, L in (((.95, s * .52, -.42), 1.05), ((-.55, s * .38, -.50), .70)):
            a = np.array(a)
            for k in range(6):
                d = np.array([-.72 - .10 * k, s * (.62 - .06 * k), -.78 + .20 * k])
                v.add(v.worm([a, a + d * L * .55, a + d * L], [.085, .070, .025]), .10)
    for y in (1, -1):                                                                                  # the plate over its gill, standing off its neck
        v.add(v.egg((1.18, y * .30, .16), (.46, .34, .44), yaw=y * 8), .03)
        P = np.array([(.98 - .16 * math.sin(math.pi * q), y * (.62 - .16 * abs(2 * q - 1) ** 2), -.26 + .86 * q) for q in np.linspace(0, 1, 14)])
        v.cut(v.worm(P, .045), .03)
    v.cut(v.worm([(2.45, 0, .50), (2.12, 0, .50)], .085), .05)                                          # mouth
    for y in (1, -1):
        v.add(v.egg((1.60, y * .33, .56), (.17, .14, .17)), .05)
        for a in ((2.12, .12, .42), (1.98, .20, .30)):
            q = C3((a[0], y * a[1], a[2]), (a[0] + .10, y * (a[1] + .18), a[2] - .22), (a[0] - .06, y * (a[1] + .28), a[2] - .48))
            v.add(v.worm(q, np.linspace(.052, .020, len(q))), .02)
    for x0, x1, n, f in ((-2.70, -2.15, 5, lambda k: ((-2.18, .48), (-2.72, -.20 + .32 * k))), (-.8, .9, 7, lambda k: ((-.60 + .20 * k, .42), (-.86 + .21 * k, 1.22 - .035 * (k - 3.4) ** 2)))):
        for k in range(n):
            a, b = f(k)
            for y in (-.055, .055):
                v.cut(v.worm([(a[0], y, a[1]), (b[0], y, b[1])], .022), .01)
    return v.mesh()


def koi_eyes():
    return join([_ball((1.63, s * .425, .60), .105, 16) for s in (1, -1)])


def heart(vox=.030):
    """A ripper's, still going: the big vessel and its branches cut open, the small ones lying across it."""
    v = Clay((-1.9, 2.0), (-1.4, 1.3), (-2.1, 2.3), vox)
    v.add(v.egg((-.10, 0, -.30), (1.15, .95, 1.45), turn=24))
    v.add(v.egg((.50, -.12, .25), (.88, .80, .80)), .22)
    v.add(v.egg((-.70, -.10, .62), (.62, .60, .52)), .18)
    P = C3((.05, .0, .60), (.10, -.05, 1.35), (.55, -.02, 1.78), (1.05, .05, 1.40))
    v.add(v.worm(P, .37), .14)
    V = [([(.35, 0, 1.55), (.30, .0, 2.12)], .19), ([(.72, .0, 1.62), (.88, 0, 2.10)], .16), ([(-.55, 0, .85), (-.95, -.05, 1.45), (-1.02, -.05, 1.75)], .24), ([(.95, -.05, .55), (1.45, -.15, .70), (1.75, -.20, .62)], .21), ([(1.00, .0, .15), (1.55, .05, .12)], .18), ([(-1.05, 0, .55), (-1.55, .0, .72)], .17)]
    for Q, r in V:
        v.add(v.worm(C3(*Q) if len(Q) > 2 else Q, r), .10)
    for Q, r in V + [([(1.02, .05, 1.42), (1.25, .07, 1.12)], .37)]:                                          # every one of them ends in a hole
        a, b = np.array(Q[-2], float), np.array(Q[-1], float)
        d = (b - a) / np.linalg.norm(b - a)
        v.cut(v.worm([b - d * .45, b + d * .6], r * .62), .03)
    def on(x, z):                                                                                         # where the front of it is
        i, k = int(np.argmin(abs(v.x - x))), int(np.argmin(abs(v.z - z)))
        q = np.nonzero(v.F[i, :, k] > 0)[0]
        return float(v.y[q[0]]) if len(q) else None
    rng = np.random.default_rng(3)
    for Q in (((.12, .62), (-.05, .05), (-.40, -.65), (-.62, -1.35)), ((.02, .25), (.40, -.15), (.62, -.65)), ((-.15, -.10), (.10, -.55), (.05, -1.10)), ((-.30, .25), (-.72, -.05), (-1.00, -.60)), ((.45, .55), (.85, .30), (1.12, -.05)), ((-.45, -.30), (-.80, -.70), (-.92, -1.05))):
        L = [(x, on(x, z), z) for x, z in spline(np.array(Q), 8)]
        L = [p for p in L if p[1] is not None]
        if len(L) > 3:
            v.add(v.worm(L, np.linspace(.085, .030, len(L))), .035)
    return v.mesh()


# ================================================================ what its people make
def door_mask(vox=.026):
    """The bronze face on the lacquered door: every feature a scroll."""
    b = Board((-2.2, 2.2), (-1.7, 1.7), 80)
    m, l = K._new(b), K._new(b)
    P = lambda *p: spline(np.array(p, float), 8, closed=True)
    half = [(0, 1.55), (.32, 1.12), (.72, .98), (1.10, 1.22), (1.75, 1.32), (2.02, .92), (1.72, .30), (2.02, -.10), (1.92, -.78), (1.42, -1.00), (.98, -.72), (.62, -.95), (.30, -1.32), (0, -1.42)]
    out = spline(np.array(half + [(-x, z) for x, z in half[-2:0:-1]]), 6, closed=True)
    K._poly(b, m, out)
    for s in (1, -1):
        u = lambda x, z: (s * x, z)
        for c, r0, turns, a0 in (((1.48, .82), .42, 1.7, .4), ((1.45, -.42), .42, 1.7, -.5), ((.62, -.62), .25, 1.4, 2.4)):                 # ears, cheeks and jowls that curl up
            t = np.linspace(0, 1, 60)
            K._line(b, l, [u(c[0] + r0 * (1 - .9 * q) * math.cos(a0 + turns * 2 * math.pi * q), c[1] + r0 * (1 - .9 * q) * math.sin(a0 + turns * 2 * math.pi * q)) for q in t], .085)
        K._line(b, l, spline(np.array([u(.10, .62), u(.42, .60), u(.78, .34), u(1.05, .42)]), 8), .10), K._line(b, l, spline(np.array([u(.08, .90), u(.34, .84), u(.72, .60), u(1.02, .72)]), 8), .07)
        K._poly(b, l, P(u(.30, .24), u(.58, .30), u(.88, .10), u(.56, .02))), K._line(b, l, spline(np.array([u(.12, .20), u(.20, -.18), u(.44, -.24), u(.90, -.14)]), 8), .08)
        K._line(b, l, spline(np.array([u(.05, -.55), u(.24, -.52), u(.36, -.80), u(.20, -1.05), u(.05, -1.10)]), 8), .07)
        K._line(b, l, spline(np.array([u(.0, 1.30), u(.14, 1.12), u(.0, .96)]), 8), .06)
    b.put('raised', np.clip(m.astype(np.float32) - l, 0, 255) / 255)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    x, y = x - 2.2, y - 1.7
    dome = .42 * np.clip(1 - (x / 2.3) ** 2 - ((y - .05) / 1.75) ** 2, 0, 1) + .34 * np.clip(1 - (x / .24) ** 2, 0, 1) ** .5 * np.clip(1 - ((y - .08) / .42) ** 2, 0, 1)
    p = relief(b, out, .16, .20, full=.13, extra=dome * (m > 0), vox=vox, round_=.05)
    return p


def tsuba(rx=1.75, rz=1.55, vox=.024):
    """A sword's guard: iron, oval, cut right through with leaves, bars and the slot its blade goes in. Round a barrel or behind a muzzle it is still what it is."""
    v = Clay((-rx - .1, rx + .1), (-.35, .35), (-rz - .1, rz + .1), vox)
    o = [(rx * math.cos(a), rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 80, endpoint=False)]
    d = v.side(o)
    v.add(v.plate(d, (.12 + .09 * np.clip(1 - np.abs(d - .10) / .10, 0, 1)).astype(np.float32), .04))
    v.add(v.plate(spline([(-.42, -.92), (-.50, 0), (-.42, .92), (0, 1.02), (.42, .92), (.50, 0), (.42, -.92), (0, -1.02)], 8, closed=True), .16, .05), .02)
    hole = lambda Q, w=None: v.cut(v.plate(Q, 9, 0, width=w), .025)
    hole([(-.13, -.62), (-.19, .10), (-.13, .66), (.13, .66), (.19, .10), (.13, -.62)])
    for z in (.62, .30, -.02, -.34, -.66):                                                                  # bars, as rain or as a harrow
        hole([(-1.42 + .35 * abs(z), z), (-.72, z)], .11)
    hole([(-1.08, -.52), (-1.08, .48)], .10)
    for a, L in ((.95, .92), (.25, .80), (-.55, .86)):                                                       # three leaves from one stem
        c, s = math.cos(a), math.sin(a)
        f = lambda t, q: (.62 + (L * t) * c - q * s, -.12 + (L * t) * s + q * c)
        hole(spline([f(.18, 0), f(.45, .13), f(1.0, .0), f(.45, -.13)], 8, closed=True))
    for x, z in ((-1.18, .92), (-.92, -1.02)):
        v.cut(v.rody(x, z, .09, -9, 9), .02)
    return v.mesh()


def hilt(long=6.6, vox=.030):
    """A sword's handle for a gun's: ray skin under, cap and collar of black iron. Along x, the collar at +x. Its cord is hilt_cord."""
    v = Clay((-long / 2 - .5, long / 2 + .5), (-1.0, 1.0), (-1.3, 1.3), vox)
    L = long / 2
    v.add(v.meet(np.broadcast_to(1 - np.sqrt((v.Y / np.float32(.66)) ** 2 + (v.Z / (np.float32(.98) - .10 * np.cos(v.X / L * 1.5))) ** 2), v.F.shape) * np.float32(.66), np.minimum(v.X + L, L - v.X), .1))
    return v.mesh()


def hilt_cord(long=6.6, n=11):
    """The black cord: two of them, crossing over each other all the way down, a diamond of skin left between."""
    out, L = [], long / 2 - .45
    P = lambda x, a, o=0.0: (x, (.68 + o) * math.sin(a), ((.98 - .10 * math.cos(x / (long / 2) * 1.5)) + o) * math.cos(a))
    for s in (1, -1):
        for w in (-.13, 0, .13):                                                                             # flat braid: three strands abreast
            t = np.linspace(0, 1, n * 40)
            q = []
            for v in t:
                a = s * math.pi * v * n + math.pi / 2                                                     # they cross on its flat sides
                up = .055 + .13 * (1 if (round(v * n) % 2 == 0) == (s > 0) else 0) * abs(math.cos(math.pi * v * n)) ** 10
                q.append(P(-L + 2 * L * v + w, a, up))
            out.append(tube(q, .105, 8))
    return join(out)


def hilt_iron(long=6.6, vox=.028):
    v = Clay((-long / 2 - .6, long / 2 + .6), (-1.2, 1.2), (-1.4, 1.4), vox)
    L = long / 2
    q = lambda k: np.broadcast_to((1 - np.sqrt((v.Y / np.float32(.70 * k)) ** 2 + (v.Z / np.float32(.98 * k)) ** 2)) * np.float32(.70 * k), v.F.shape)
    v.add(v.meet(q(1.18), np.minimum(v.X + L + .45, -L + .55 - v.X), .22))
    v.add(v.meet(q(1.20), np.minimum(v.X - L + .55, L + .35 - v.X), .06))
    for x in (L - .38, L + .18):
        v.cut(v.meet(np.broadcast_to(q(9) * 0 + 9, v.F.shape), v.meet(np.broadcast_to(np.minimum(v.X - x + .04, x + .04 - v.X), v.F.shape), -q(1.13), 0), 0), .01)
    for s in (1, -1):                                                                                         # a cord's eye through the cap
        v.cut(v.rody(-L + .02, 0, .20, -9, 9), .04)
    return v.mesh()


def lantern(r=1.45, tall=2.9, vox=0):
    """Its paper: pleated over hoops. Caps, handle and tassel are lantern_iron. Hollow, open at the top and the bottom."""
    p, n = [], 13
    for k in range(n * 6 + 1):
        t = k / (n * 6)
        z = -tall / 2 + tall * t
        q = r * (1 - abs(2 * t - 1) ** 3.2 * .52)
        p.append((z, q + .055 * abs(math.sin(math.pi * n * t)) - .03))
    p += [(z, q - .07) for z, q in p[::-1]] + [p[0]]
    v, f, b = turned(p, axis='z', n=96)
    return v, f, b


def lantern_iron(r=1.45, tall=2.9):
    h, k, out = tall / 2, r * .50, []
    for s in (1, -1):
        out.append(turned([(s * (h - .10), k * .72), (s * (h - .10), k * 1.13), (s * h, k * 1.16), (s * (h + .30), k * 1.05), (s * (h + .30), k * .72), (s * (h - .10), k * .72)], axis='z', n=48))
    out.append(tube(C3((k * .95, 0, h + .22), (k * .80, 0, h + .85), (0, 0, h + 1.12), (-k * .80, 0, h + .85), (-k * .95, 0, h + .22)), .085, 12))
    out.append(tube(C3((0, 0, -h - .20), (.0, 0, -h - .55)), .055, 10))
    out.append(turned([(-h - .25, 0), (-h - .25, .16), (-h - .52, .16), (-h - .60, .10), (-h - .60, 0)], axis='z', n=24))
    return join(out)


def riot_nose(n=6, vox=.030):
    """The riot gun's front: six barrels in a ring, open all the way through, and the heavy collar with a port over each that the flame comes out of. Along x, the muzzles at +x."""
    from ...kit.solids import Vol
    v = Vol((-2.2, 3.2), (-1.95, 1.95), (-1.95, 1.95), vox)
    v.add(v.rodx(0, 0, .55, -2.1, 2.5, .08))
    B = [(1.02 * math.sin(2 * math.pi * (k + .5) / n), 1.02 * math.cos(2 * math.pi * (k + .5) / n)) for k in range(n)]
    for y, z in B:
        v.add(v.rodx(y, z, .47, -2.1, 2.95, .05)).add(v.rodx(y, z, .54, 2.40, 3.0, .07), .03)
    hollow = np.broadcast_to(np.hypot(v.Y, v.Z), v.F.shape)
    ring_ = lambda r, x0, x1, e: v.rodx(0, 0, r, x0, x1, e)
    v.add(ring_(1.72, -.95, .55, .16)), v.add(ring_(1.58, -1.75, -1.15, .10)), v.add(ring_(1.60, 1.30, 1.75, .10))
    for x in (-1.30, .85):
        v.cut(v.meet(np.broadcast_to(hollow - 1.42, v.F.shape), np.minimum(v.X - x + .03, x + .03 - v.X)), .01)
    for k in range(n):                                                                                       # the ports, between the bolts
        a = 2 * math.pi * (k + .5) / n
        s, c = math.sin(a), math.cos(a)
        v.cut(v.capsule((-.45, 1.75 * s, 1.75 * c), (.05, 1.75 * s, 1.75 * c), .24), .05)
        a += math.pi / n
        s, c = math.sin(a), math.cos(a)
        v.add(v.capsule((-.20, 1.66 * s, 1.66 * c), (-.20, 1.80 * s, 1.80 * c), .15), .03)
    for y, z in B:
        v.cut(v.rodx(y, z, .335, -9, 9), .03)
    v.cut(v.rodx(0, 0, .16, 1.9, 9), .03)
    return v.mesh()


def cuff(long=3.6, r=1.35, vox=.034):
    """His forearm guard, for a barrel or a grip: rolled steel in three bands, and claws that curl back out of it. Along x, open right through."""
    from ...kit.solids import Vol
    v = Clay((-long / 2 - .3, long / 2 + .3), (-r - 1.25, r + 1.25), (-r - 1.25, r + 1.25), vox)
    rr = lambda x: np.asarray(r + .10 * (x / long), np.float32)
    v.add(v.rodx(0, 0, lambda x: rr(x) + .10, -long / 2, long / 2, .06))
    for x0, x1, k in ((-long / 2, -long / 2 + .28, .20), (.28, .52, .17), (long / 2 - .28, long / 2, .20)):
        v.add(v.rodx(0, 0, r + k, x0, x1, .08), .04)
    for a in np.linspace(0, 2 * math.pi, 5, endpoint=False) + .32:                                              # five claws, hollow-backed
        s, c = math.sin(a), math.cos(a)
        f = lambda x, q: (x, (r + q) * s, (r + q) * c)
        P = C3(f(1.05, .0), f(1.12, .48), f(.70, .88), f(.10, .84), f(-.18, .58))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.33, .22, .018])), .12)
        v.add(v.rodx(0, 0, .01, 0, .1), 0) if False else None
    for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
        v.add(v.egg((-.55, (r + .10) * math.sin(a), (r + .10) * math.cos(a)), (.11, .11, .11)), .02)
    v.cut(v.rodx(0, 0, r - .10, -9, 9), .03)
    return v.mesh()


def star(r=2.0, vox=.024):
    """His throwing star: four leaf blades, each with a ridge up it, round a drilled hub."""
    v = Clay((-r - .1, r + .1), (-.40, .40), (-r - .1, r + .1), vox)
    x, z = v.x[:, None], v.z[None]
    H = np.full((len(v.x), len(v.z)), -9, np.float32)
    for k in range(4):
        a = math.pi * k / 2
        u, w = x * math.cos(a) + z * math.sin(a), np.abs(-x * math.sin(a) + z * math.cos(a))
        half = np.interp(u, [r * .22, r * .34, r * .60, r], [.16, .20, .56, 0]).astype(np.float32)
        H = np.maximum(H, np.where((u > r * .2) & (u < r), .30 * (half - w) / .56 + .012 - .10 * np.clip(.35 - u / r, 0, 1), -9))
    v.add(v.meet(np.broadcast_to(np.float32(H)[:, None, :] - np.abs(v.Y), v.F.shape) * np.float32(.8), v.F * 0 + 9))
    v.add(v.rody(0, 0, .56, -.17, .17, .05), .04)
    v.add(v.rody(0, 0, .40, -.23, .23, .04), .02)
    v.cut(v.rody(0, 0, .20, -9, 9), .03)
    for k in range(4):
        a = math.pi * (k + .5) / 2
        v.cut(v.rody(.80 * math.cos(a) * .62, .80 * math.sin(a) * .62, .07, -9, 9), .01)
    return v.mesh()


def caltrop(vox=.024):
    """Four points: whichever way it lands, one is up."""
    v = Clay((-1.7, 1.7), (-1.6, 1.6), (-.85, 1.9), vox)
    v.add(v.egg((0, 0, 0), (.27, .27, .27)))
    for a in (None, 0, 1, 2):
        d = np.array([0, 0, 1.0]) if a is None else np.array([math.cos(.5 + a * 2.0944) * .943, math.sin(.5 + a * 2.0944) * .943, -.333])
        v.add(v.worm([d * .1, d * .75, d * 1.7], [.20, .155, .012]), .10)
        n = np.cross(d, (0.3, .2, .9) if a is not None else (1, 0, 0))
        n /= np.linalg.norm(n)
        v.add(v.worm([d * 1.02 + n * .10, d * .74 + n * .34], [.09, .014]), .04)                                 # a barb
    return v.mesh()


def sticky(out=1.0, vox=.030):
    """The bomb that stays where it is thrown, its spikes out (out=0: in). Steel shells; sticky_band is the copper round it."""
    v = Clay((-2.4, 2.4), (-2.4, 2.4), (-2.4, 2.4), vox)
    v.add(v.egg((0, 0, 0), (1.25, 1.25, 1.18)))
    for z in (.72, -.72):
        v.cut(v.worm(RING(1.02, 60, (0, 0, z), 'z').tolist() + [RING(1.02, 60, (0, 0, z), 'z')[0]], .045), .02)
    D = [(0, 0, 1), (0, 0, -1)] + [(math.cos(a) * .80, math.sin(a) * .80, s * .60) for s in (1, -1) for a in np.linspace(0, 2 * math.pi, 5, endpoint=False) + (.3 if s > 0 else .3 + math.pi / 5)]
    for d in D:
        d = np.array(d) / np.linalg.norm(d)
        v.add(v.worm([d * 1.05, d * 1.24], [.27, .235]), .05)
        v.cut(v.worm([d * 1.20, d * 1.9], .16), .02)
        if out:
            v.add(v.worm([d * .9, d * (1.25 + .20 * out), d * (1.25 + .95 * out)], [.135, .13, .012]), 0)
    return v.mesh()


def sticky_band(vox=.028):
    v = Clay((-1.5, 1.5), (-1.5, 1.5), (-.5, .5), vox)
    v.add(v.meet(np.broadcast_to(1.33 - np.hypot(v.X, v.Y), v.F.shape), .24 - np.abs(v.Z), .06))
    v.cut(v.meet(np.broadcast_to(1.16 - np.hypot(v.X, v.Y), v.F.shape), 9 - np.abs(v.Z)))
    for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
        c, s = math.cos(a), math.sin(a)
        v.add(v.egg((1.32 * c, 1.32 * s, 0), (.10, .10, .10)), .02)
    return v.mesh()


def fan(vox=.024):
    """An iron war fan, open: every fold stands. The sun on it is fan_sun."""
    v = Clay((-2.6, 2.6), (-.35, .35), (-.55, 2.5), vox)
    x, z = v.x[:, None], v.z[None]
    q, a = np.hypot(x, z), np.arctan2(x, z)
    n, A = 14, math.radians(66)
    k = (a + A) / (2 * A) * n
    fold = (np.abs((k % 1) - .5) * 2 - .5) * .15 * np.clip(q / 2.4, 0, 1)
    d = np.minimum(np.minimum(q - 1.02, 2.40 - q), (A - np.abs(a)) * q)
    v.add(v.meet(np.broadcast_to(.045 - np.abs(v.Y - np.float32(fold)[:, None, :]), v.F.shape), np.broadcast_to(np.float32(d)[:, None, :], v.F.shape), .01))
    for i in range(n + 1):
        t = -A + 2 * A * i / n
        s, c = math.sin(t), math.cos(t)
        edge = i in (0, n)
        v.add(v.worm([(-.30 * s, 0, -.30 * c), (1.0 * s, 0, 1.0 * c), ((2.42 if edge else 2.30) * s, .075 * (1 if i % 1 == 0 else -1) * 0, (2.42 if edge else 2.30) * c)], [.085, .075, .10 if edge else .045]), .01)
    v.add(v.rody(0, 0, .20, -.24, .24, .06), .02)
    return v.mesh()


def fan_sun(vox=.022):
    v = Clay((-.95, .95), (-.35, .30), (.75, 2.45), vox)
    x, z = v.x[:, None], v.z[None]
    q, a = np.hypot(x, z), np.arctan2(x, z)
    n, A = 14, math.radians(66)
    fold = (np.abs(((a + A) / (2 * A) * n % 1) - .5) * 2 - .5) * .15 * np.clip(q / 2.4, 0, 1)
    v.add(v.meet(np.broadcast_to(.062 - np.abs(v.Y - np.float32(fold)[:, None, :]), v.F.shape), np.broadcast_to(np.float32(.62 - np.hypot(x, z - 1.70))[:, None, :], v.F.shape), .01))
    return v.mesh()


def canes(long=6.4, r=.46, ring=6, vox=.034):
    """Bamboo for a handguard: canes side by side round a barrel, cut square, hollow, their joints not in line. Along x."""
    from ...kit.solids import Vol
    q = r / math.sin(math.pi / ring) * .985
    v = Vol((-long / 2 - .1, long / 2 + .1), (-q - r - .2, q + r + .2), (-q - r - .2, q + r + .2), vox)
    rng = np.random.default_rng(8)
    for k in range(ring):
        a = 2 * math.pi * (k + .5) / ring
        y, z, e = q * math.sin(a), q * math.cos(a), rng.uniform(-.12, .12)
        J = [-long * .30 + rng.uniform(-.5, .5), long * .22 + rng.uniform(-.6, .5)]
        rr = lambda x, J=J: np.asarray(r * .97 + sum(.085 * np.exp(-((x - j) / .07) ** 2) + .035 * np.exp(-((x - j) / .30) ** 2) - .05 * np.exp(-((x - j - .15) / .05) ** 2) for j in J), np.float32)
        v.add(v.rodx(y, z, rr, -long / 2 + e, long / 2 + e, .03))
        v.cut(v.rodx(y, z, r * .60, -long, J[0] - .12)), v.cut(v.rodx(y, z, r * .60, J[1] + .12, long))
    v.cut(v.rodx(0, 0, q - r * .93, -9, 9), .02)                                                                 # the barrel goes up the middle
    return v.mesh()


def canes_cord(long=6.4, r=.46, ring=6):
    """What ties them: black cord, five turns at each end and a knot."""
    q, out = r / math.sin(math.pi / ring) * .985, []
    n = 240
    for x0 in (-long * .42, long * .02, long * .40):
        P = []
        for i in range(n):
            t = i / (n - 1)
            a = 2 * math.pi * 4 * t
            c = (a / (2 * math.pi / ring)) % 1 - .5                                                             # over each cane, into each gap
            R = q * math.cos(c * 2 * math.pi / ring) + math.sqrt(max(0, (r * 1.02) ** 2 - (q * math.sin(c * 2 * math.pi / ring)) ** 2)) + .05
            P.append((x0 + .60 * (t - .5), R * math.sin(a), R * math.cos(a)))
        out.append(tube(P, .080, 8))
        k = np.array([x0, -(q + r) * math.sin(.0) - 0, -(q + r + .10)])
        out.append(_ball((x0, 0, -(q + r + .02)), .17, 12))
        for s in (1, -1):
            out.append(tube(C3(k, k + (s * .22, .12, -.10), k + (s * .34, .18, -.55), k + (s * .28, .10, -.95)), .070, 8))
    return join(out)


def horned_axe(vox=.026):
    """The head of the crossed halberds: a black blade with a white edge, a horn over and a horn under it. Its edge to +x, on a stub of haft."""
    v = Clay((-1.4, 2.6), (-.55, .55), (-2.3, 2.7), vox)
    out = spline([(-.28, 1.05), (.30, 1.25), (.85, 1.85), (1.15, 2.55), (1.42, 1.95), (1.72, 1.35), (2.05, .70), (2.12, .05), (1.95, -.60), (1.52, -1.20), (1.00, -1.72), (.55, -2.05), (.82, -1.45), (.92, -.95), (.72, -.62), (.20, -.48), (-.28, -.45)], 8, closed=True)
    d = v.side(out)
    v.add(v.plate(d, np.minimum(.20, .010 + d * .42).astype(np.float32), .01))
    v.add(v.worm(C3((-.10, 0, .55), (-.72, 0, .95), (-1.05, 0, 1.62), (-.98, 0, 2.20)), np.linspace(.26, .015, 22)), .06)          # the spike behind
    v.add(v.box((-.34, .34), (-.36, .36), (-.70, 1.30), .10), .05)
    for z in (-.52, 1.10):
        v.add(v.box((-.42, .42), (-.44, .44), (z - .13, z + .13), .07), .02)
    v.add(v.worm([(0, 0, -2.2), (0, 0, -.6)], .24), .02)
    v.cut(v.worm([(0, 0, -3), (0, 0, -2.12)], .5), .03)
    for x, z in ((.78, .62), (1.02, .05), (.72, -.05)):                                                             # cut through for lightness: three commas
        v.cut(v.rody(x, z, .13, -9, 9), .02)
        v.cut(v.plate(spline([(x + .10, z + .02), (x + .20, z - .16), (x + .10, z - .34)], 6), 9, 0, width=np.linspace(.12, .03, 13)), .01)
    return v.mesh()


# ================================================================ what it hangs on guns. x ahead, y left, z up; (0, 0, 0) as forge2/mounts.py says
def _bar(P, r, n=12):
    return tube(np.asarray(P, float), r, n)


def hush(long=10.5, r=1.30, vox=.036):
    """A length of bamboo with its joints knocked out, pushed over the barrel. It eats the noise."""
    from ...kit.solids import Vol
    v = Vol((-.2, long + .2), (-r - .3, r + .3), (-r - .3, r + .3), vox)
    J = (2.6, 6.1, 9.1)
    rr = lambda x: np.asarray(r * .90 + sum(.17 * np.exp(-((x - j) / .10) ** 2) + .09 * np.exp(-((x - j) / .55) ** 2) - .10 * np.exp(-((x - j - .21) / .06) ** 2) for j in J) + .05 * np.exp(-(x / .5) ** 2), np.float32)
    v.add(v.rodx(0, 0, rr, 0, long, .06)).cut(v.rodx(0, 0, r * .52, -1, long + 1), .05).cut(v.rodx(0, 0, lambda x: np.asarray(r * .52 + .30 * np.clip((x - long + .8) / .8, 0, 1), np.float32), long - .8, long + 1), .03)
    for k in range(3):                                                                                       # slits for the gas, along it, between the joints
        for j in range(5):
            a = 2 * math.pi * (j + .5 * (k % 2)) / 5
            x = (4.35, 7.6)[k % 2] if k < 2 else 9.85
            if k < 2:
                v.cut(v.capsule((x - .75, r * .84 * math.sin(a), r * .84 * math.cos(a)), (x + .75, r * .84 * math.sin(a), r * .84 * math.cos(a)), .20), .03)
    return v.mesh()


def hush_cord(r=1.30):
    out = []
    for x0, n in ((1.15, 7), (5.0, 0), (9.75, 0)):
        if n:
            t = np.linspace(0, 1, n * 40)
            out.append(tube(np.c_[x0 - .60 + 1.25 * t, (r * .92 + .10) * np.sin(2 * math.pi * n * t), (r * .92 + .10) * np.cos(2 * math.pi * n * t)], .095, 8))
    k = np.array([1.15, r + .10, 0])
    out.append(_ball(k, .20, 12))
    for s in (1, -1):
        out.append(tube(C3(k, k + (s * .32, .16, .20), k + (s * .62, .10, -.05), k + (s * .28, .10, -.14), k), .070, 8))
        out.append(tube(C3(k, k + (s * .16, .14, -.45), k + (s * .30, .06, -1.05), k + (s * .22, .10, -1.75)), .070, 8))
    return join(out)


def scope(vox=.040):
    """The rail gun's: too big for anything it is on. Hollow from end to end: the kit puts a live picture and a cross in its eyepiece (scope= in ATTACH)."""
    zc, v = 2.55, Clay((-6.4, 6.6), (-2.0, 1.9), (-.1, 4.4), .046)
    prof = lambda x: np.interp(x, [-6.2, -4.3, -3.9, -2.9, -2.6, 2.0, 2.6, 3.6, 6.4], [1.42, 1.42, 1.20, 1.20, .92, .92, 1.10, 1.62, 1.62]).astype(np.float32)
    v.add(v.rodx(0, zc, prof, -6.2, 6.4, .10))
    for x0, x1, q in ((-6.2, -5.95, 1.52), (-4.75, -4.45, 1.50), (6.05, 6.4, 1.75), (3.45, 3.8, 1.72)):
        v.add(v.rodx(0, zc, q, x0, x1, .07), .02)
    for k in range(22):                                                                                      # the focus ring's teeth
        a = 2 * math.pi * k / 22
        v.cut(v.capsule((-3.75, 1.24 * math.sin(a), zc + 1.24 * math.cos(a)), (-3.05, 1.24 * math.sin(a), zc + 1.24 * math.cos(a)), .075), .02)
        v.cut(v.capsule((4.2, 1.66 * math.sin(a), zc + 1.66 * math.cos(a)), (5.6, 1.66 * math.sin(a), zc + 1.66 * math.cos(a)), .075), .03) if k % 2 else None
    v.add(v.box((-1.0, 1.0), (-.95, .95), (zc - .95, zc + .95), .22), .05)
    for a, b in (((0, 0, zc + .8), (0, 0, zc + 1.62)), ((0, -.8, zc), (0, -1.75, zc))):
        a, b = np.array(a), np.array(b)
        d = (b - a) / np.linalg.norm(b - a)
        v.add(v.worm([a, b - d * .42], .52), .04)
        v.cut(v.worm([b + d * .55, b + d * 2], .75), .03)
    for x in (-1.75, 1.55):                                                                                  # two feet and a bar
        v.add(v.rodx(0, zc, 1.16, x - .42, x + .42, .07), .02)
        v.add(v.box((x - .42, x + .42), (-.62, .62), (.30, zc - .5), .10), .10)
        for y in (.80, -.80):
            v.add(v.rody(x, zc - .85, .16, -1.05, 1.05, .04))
    v.add(v.box((-2.6, 2.4), (-.85, .85), (0, .52), .10), .04)
    inner = lambda x: np.interp(x, [-6.5, -5.6, -4.6, -2.6, 2.0, 3.6, 7], [1.22, 1.12, 1.0, .74, .74, 1.42, 1.46]).astype(np.float32)
    v.cut(v.rodx(0, zc, inner, -9, 9), .03)
    return v.mesh()


def scope_line():
    """The striped cable that feeds it, amber on black: down the left side and back."""
    P = C3((2.0, .85, .26), (2.7, 1.45, .55), (2.4, 1.75, 1.75), (1.2, 1.55, 2.5), (.2, 1.30, 2.5), (-.1, .90, 2.55))
    return tube(P, .15 + .03 * np.sign(np.sin(np.arange(len(P)) * 1.6)), 12)


def _card():
    b = Board((-2.4, 2.4), (-1.75, 1.75), 90)
    out = [(-2.25, -1.25), (-1.95, -1.25), (-1.95, -1.55), (1.95, -1.55), (1.95, -1.25), (2.25, -1.25), (2.25, 1.25), (1.95, 1.55), (-1.95, 1.55), (-2.25, 1.25)]
    return b, out


def card():
    b, out = _card()
    return at(relief(b, out, .20, .02, vox=.028, round_=.02), (0, 1.02, 1.75), (0, 0, 180))


def card_gold():
    """Its gold: letters, tracks, and the row of teeth it goes in by."""
    b, out = _card()
    b.words('HEAT', (.55, 1.02), .62, 'raised', kind='plain')
    L = lambda *P: b.lines(P, .085, 'raised')
    L((-2.0, 1.25), (-1.25, 1.25), (-1.25, .45), (-.55, .45)), L((-2.0, .95), (-1.55, .95), (-1.55, -.30), (-.75, -.30), (-.75, -1.2)), L((-1.0, .15), (.10, .15), (.40, -.15), (.40, -1.2)), L((2.0, .45), (1.55, .45), (1.55, -.35), (1.0, -.35), (1.0, -1.2)), L((2.0, .15), (1.80, .15), (1.80, -.75), (1.30, -.75), (1.30, -1.2)), L((-1.9, -.62), (-1.2, -.62), (-1.2, -1.2))
    for x, z in ((-2.0, 1.25), (-2.0, .95), (-.55, .45), (-1.0, .15), (2.0, .45), (2.0, .15), (-1.9, -.62)):
        m = K._new(b)
        K._dot(b, m, (x, z), .13), K._dot(b, m, (x, z), .055, 0)
        b.put('raised', m.astype(np.float32) / 255)
    m = K._new(b)
    for k in range(13):
        K._poly(b, m, [(-1.86 + .287 * k, -1.52), (-1.68 + .287 * k, -1.52), (-1.68 + .287 * k, -1.16), (-1.86 + .287 * k, -1.16)])
    b.put('raised', m.astype(np.float32) / 255)
    keep = b.raised.copy()
    v = Clay((-2.4, 2.4), (-.10, .10), (-1.75, 1.75), .024)
    d = np.minimum((keep > .5).astype(np.float32) * 2 - 1, 1)
    from scipy import ndimage as nd
    dist = (nd.distance_transform_edt(keep > .5) - nd.distance_transform_edt(keep <= .5)) / b.k
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    D = nd.map_coordinates(dist, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1).astype(np.float32)
    v.add(v.plate(D, .045, .02))
    return at(v.mesh(), (0, 1.24, 1.75), (0, 0, 180))


def card_chips(vox=.026):
    v = Clay((-2.4, 2.4), (-.35, .10), (-1.75, 1.75), vox)
    for x, z, w, h in ((-.35, .28, .62, .22), (.95, .22, .34, .30), (-1.0, -.62, .22, .30), (.02, -.58, .22, .34)):
        v.add(v.box((x - w, x + w), (-.24, .05), (z - h, z + h), .04))
        n = int(w / .11)
        for k in range(n):
            for s in (1, -1):
                v.add(v.box((x - w + .11 + .21 * k - .04, x - w + .11 + .21 * k + .04), (-.10, .05), (z + s * (h + .07) - .08, z + s * (h + .07) + .08), .015))
        v.cut(v.egg((x - w + .12, -.25, z + h - .10), (.055, .05, .055)))
    for x in (1.70, 1.45):
        v.add(v.worm([(x, 0, -1.02), (x, -.30, -1.02)], .10), .01)
    return at(v.mesh(), (0, 1.24, 1.75), (0, 0, 180))


def card_slot(vox=.036):
    """What it slides into: a black shoe with a lip each side and a lamp that is on while it looks for somebody (card_lamp)."""
    v = Clay((-2.9, 2.9), (-.1, 1.75), (-.25, 3.6), vox)
    v.add(v.box((-2.6, 2.6), (.55, 1.55), (.0, .62), .10))
    v.add(v.box((-2.6, 2.6), (.42, .86), (.0, 3.15), .10), .03)
    for s in (1, -1):
        v.add(v.box(sorted((s * 2.02, s * 2.62)), (.45, 1.42), (.0, 3.0), .10), .03)
        v.cut(v.box(sorted((s * 1.0, s * 2.32)), (.94, 1.30), (.22, 9), .02))
        v.add(v.egg((s * 2.32, 1.40, .32), (.15, .10, .15)), .02)
    v.cut(v.box((-2.05, 2.05), (.90, 9), (.24, 9), .04), .02)
    v.add(v.box((-1.2, 1.2), (0, .60), (.55, 2.1), .10), .10)                                                  # its foot, on the gun
    for x in np.linspace(-1.6, 1.6, 7):
        v.cut(v.box((x - .13, x + .13), (1.35, 9), (.12, .50), .02), .02)
    for x in (-1.9, 1.9):
        v.cut(v.rody(x, 2.75, .16, -9, 9), .02)
    return v.mesh()


def card_lamp():
    return join([_ball((2.32, 1.42, z), .13, 14) for z in (2.55, 2.10, 1.65)])


def _hang(p):
    """The lantern where it hangs: out on its arm, clear of the gun."""
    return at(p, (.4, 3.32, -.94), scale=.86)                                              # its handle over the hook


def lamp_arm(vox=0):
    out = [_bar(C3((-.6, .1, 1.15), (-.35, 1.2, 2.05), (.1, 2.4, 2.30), (.4, 3.25, 1.85), (.4, 3.55, 1.42), (.4, 3.30, 1.10), (.4, 3.02, 1.28)), np.interp(np.linspace(0, 1, 43), [0, .5, 1], [.20, .17, .075])),
           _bar(C3((-.6, .1, -.75), (-.45, .75, -.20), (-.35, 1.0, .75), (-.25, 1.35, 2.02)), np.linspace(.15, .09, 22))]
    t = np.linspace(0, 1, 60)                                                                                    # a scroll in the crook of it
    out.append(_bar(np.c_[-.3 + 0 * t, 1.02 + .42 * (1 - .82 * t) * np.cos(1.2 + 9 * t) * -1 + .10, 1.28 + .42 * (1 - .82 * t) * np.sin(1.2 + 9 * t)], np.linspace(.085, .05, 60)))
    v = Clay((-1.4, .3), (-.05, .55), (-1.4, 1.8), .034)
    v.add(v.plate(spline([(-.6, 1.65), (-.95, 1.20), (-1.18, .20), (-.95, -.80), (-.6, -1.25), (-.25, -.80), (-.02, .20), (-.25, 1.20)], 8, closed=True), .22, .06, y=.22 * 0 + .20))
    for z in (1.15, -.75, .20):
        v.add(v.egg((-.6, .42, z), (.21, .13, .21)), .02)
    return join(out + [v.mesh()])


def pot(vox=.040):
    """A short fat barrel under the long one, for a bomb that sticks. Clamp, trigger bar and all; the bomb sits in its mouth."""
    v = Clay((-4.2, 3.4), (-2.05, 2.05), (-4.35, .05), vox)
    zc = -2.25
    v.add(v.rodx(0, zc, lambda x: np.interp(x, [-3.6, -3.2, -2.2, 3.0], [1.30, 1.62, 1.72, 1.72]).astype(np.float32), -3.6, 3.0, .14))
    for x0, x1, q in ((2.45, 3.1, 1.95), (-.35, .05, 1.88), (-2.35, -1.95, 1.88)):
        v.add(v.rodx(0, zc, q, x0, x1, .09), .02)
    v.cut(v.rodx(0, zc, 1.40, -2.1, 9), .06)
    v.cut(v.rodx(0, zc, .55, -3.0, 9), .05)
    for k in range(6):
        a = 2 * math.pi * (k + .5) / 6
        v.cut(v.capsule((.55, 1.75 * math.sin(a), zc + 1.75 * math.cos(a)), (1.85, 1.75 * math.sin(a), zc + 1.75 * math.cos(a)), .24), .05)
    v.add(v.box((-2.6, 1.6), (-.80, .80), (-.95, 0), .12), .12)
    for x in (-2.0, 1.0):
        v.add(v.rody(x, -.32, .20, -1.0, 1.0, .05), .02)
    v.add(v.worm(C3((-3.4, 0, -3.0), (-3.75, 0, -3.45), (-3.45, 0, -4.05), (-2.85, 0, -4.10)), np.linspace(.30, .17, 22)), .10)                      # the lever it is let off by
    return v.mesh()


def _bomb(p):
    return at(p, (2.55, 0, -2.25), (0, 90, 0), scale=1.0)


def bayonet(vox=.036):
    """His sword, cut short, under the barrel: the same teeth on its back by the guard. The blade."""
    v = Clay((1.2, 17.6), (-.5, .5), (-2.6, .3), vox)
    f = lambda x: -1.15 + .0060 * (x - 1.6) ** 2                                                                  # it curves up to its point
    back = [(x, f(x) + .52 * (1 - .28 * (x - 1.6) / 15.6)) for x in np.linspace(1.6, 15.4, 24)]
    edge = [(x, f(x) - .52 * (1 - .20 * (x - 1.6) / 15.6)) for x in np.linspace(15.0, 1.6, 24)]
    tip = [(17.2, f(17.2) + .44)]
    P = np.array(back + tip + spline([tip[0], (16.7, f(16.7) - .10), (15.9, f(15.9) - .35), edge[0]], 5).tolist()[1:] + edge[1:])
    d = v.side(P)
    zc = np.float32(f(v.x))[:, None]
    q = np.clip((v.z[None] - (zc - .52)) / 1.0, 0, 1)                                                              # thickness: nothing at the edge, most at the ridge, less at the back
    H = np.interp(q, [0, .62, 1], [.010, .165, .095]).astype(np.float32)
    v.add(v.plate(d, np.minimum(H, .010 + np.maximum(d, 0) * .55).astype(np.float32), .008))
    for k in range(4):                                                                                             # teeth: hooked back, each smaller than the last
        x = 2.5 + 1.05 * k
        z = f(x) + .50
        s = 1 - .13 * k
        v.cut(v.plate([(x + .62 * s, z + .2), (x + .52 * s, z - .30 * s), (x - .10, z + .06), (x - .10, z + .3)], 9, 0), .01)
    return v.mesh()


def bayonet_iron(vox=.034):
    v = Clay((-3.6, 2.0), (-1.05, 1.05), (-2.35, .05), vox)
    v.add(v.box((-3.2, 1.1), (-.62, .62), (-1.75, -.0), .14))
    v.add(v.meet(np.broadcast_to((1 - np.sqrt((v.Y / np.float32(.98)) ** 2 + ((v.Z + np.float32(1.13)) / np.float32(1.12)) ** 2)) * np.float32(.98), v.F.shape), np.minimum(v.X - .98, 1.32 - v.X), .06), .02)      # the guard
    for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
        v.cut(v.rodx(.74 * math.sin(a), -1.13 + .86 * math.cos(a), .10, .5, 9), .02) if abs(math.cos(a)) < .9 else None
    v.add(v.box((1.25, 1.75), (-.26, .26), (-1.66, -.66), .06), .02)
    for x in (-2.5, .2):
        v.add(v.rody(x, -.38, .24, -.80, .80, .05), .02)
        v.cut(v.box((x - .04, x + .04), (-2, -.72), (-.7, -.05)))
    for x in np.linspace(-2.1, -.3, 5):
        for s in (1, -1):
            v.cut(v.plate([(x - .12, -1.6), (x + .12, -.75)], .12, 0, y=s * .66, width=.13), .02)
    return v.mesh()


def cookie(vox=.028):
    """A fortune cookie: a round of dough folded over, then bent back across the fold, so its open lips go all the way round the outside. It hangs by the lips."""
    v = Clay((-1.75, 1.75), (-.85, .85), (-3.6, -.65), vox)
    half = [(0, -.80), (.80, -.96), (1.38, -1.55), (1.55, -2.30), (1.32, -3.02), (.92, -3.42), (.58, -3.28), (.42, -2.86), (.24, -2.34), (0, -2.08)]
    d = v.side(spline(half + [(-x, z) for x, z in half[-2:0:-1]], 8, closed=True))
    q = spline(half[:6], 60)
    q = np.vstack([q, q * (-1, 1)])
    o = np.full(d.shape, 9.0, np.float32)
    for x, z in q:                                                                                                # how far in from the lips
        o = np.minimum(o, np.hypot(v.x[:, None] - x, v.z[None] - z))
    t = np.clip(o / 1.05, 0, 1)
    H = (.075 + .60 * t ** .75) * np.sqrt(np.clip(1 - (1 - np.clip(np.maximum(d, 0) / np.minimum(.42, .06 + o), 0, 1)) ** 2, 0, 1))
    v.add(v.meet(np.broadcast_to(np.float32(H)[:, None, :] - np.abs(v.Y), v.F.shape) * np.float32(.75), v.F * 0 + 9))
    v.cut(v.plate(np.where(o < .30, np.minimum(.30 - o, d + .2), -9).astype(np.float32), .026, 0))                       # the lips stand apart
    for s in (1, -1):                                                                                             # where the bend dented it
        v.cut(v.egg((0, s * .72, -1.92), (.22, .26, .42)), .12)
    return v.mesh()


def cookie_slip():
    """The paper in it, and what it says: nothing you can read from here."""
    n = 26
    t = np.linspace(0, 1, n)
    P = np.c_[1.05 + 1.25 * t, .10 * np.sin(5 * t) * t, -1.62 - .10 * np.sin(4 * t) + .32 * t]
    w = np.c_[-.12 * np.ones(n), 0 * t, .20 * np.ones(n)]
    v = np.vstack([np.vstack([P + w + (0, s, 0), P - w + (0, s, 0)]) for s in (.012, -.012)])
    f = []
    for k in range(n - 1):
        a, b, c, d = k, k + 1, n + k, n + k + 1
        f += [(a, b, c), (b, d, c), (a + 2 * n, c + 2 * n, b + 2 * n), (b + 2 * n, c + 2 * n, d + 2 * n)]
        for p, q in ((a, b), (d, c)):
            f += [(p, p + 2 * n, q), (q, p + 2 * n, q + 2 * n)]
    for p, q in ((0, n), (2 * n - 1, n - 1)):
        f += [(p, q, p + 2 * n), (q, q + 2 * n, p + 2 * n)]
    return v.astype(np.float32), np.array(f, np.int32), np.zeros(len(v), np.float32)


def cookie_cord():
    out = [tube(RING(.30, 36, (0, 0, -.30)), .065, 10, close=True)]
    out.append(tube(C3((0, 0, -.58), (.06, .03, -.85), (0, 0, -1.10), (-.02, 0, -1.0)), .070, 8))
    k = np.array([0, 0, -.80])
    out.append(_ball(k, .15, 12))
    for s in (1, -1):                                                                                             # tied in a plum knot
        out.append(tube(C3(k, k + (s * .30, .02, .22), k + (s * .55, 0, .02), k + (s * .28, -.02, -.14), k), .060, 8))
    return join(out)


# name: (its solid, its material on the sheet, blood on it 0..1: none here, that is Blood's)
SHEET = dict(guardian=(guardian, 'guardian_hide', 0), dragon_mouth=(dragon_mouth, 'dragon_scale', 0), door_mask=(door_mask, 'temple_bronze', 0), koi=(koi, 'koi', 0), heart=(heart, 'ripper_heart', 0), lantern=(lantern, 'red_lantern', 0),
             riot_nose=(lambda: at(riot_nose(), turn=(0, 0, -62)), 'riot_steel', 0), cuff=(lambda: at(cuff(), turn=(0, 0, -30)), 'riot_steel', 0), tsuba=(tsuba, 'riot_steel', 0), hilt=(hilt, 'ray_skin', 0), star=(star, 'riot_steel', 0), caltrop=(caltrop, 'riot_steel', 0),
             sticky=(sticky, 'riot_steel', 0), fan=(fan, 'fan_paper', 0), canes=(lambda: at(canes(), turn=(0, 0, -28)), 'cane', 0), horned_axe=(horned_axe, 'riot_steel', 0))
WITH = dict(guardian=[('guardian_teeth', guardian_teeth, 'tusk'), ('guardian_eyes', guardian_eyes, 'demon_eye'), ('guardian_band', guardian_band, 'dragon_scale'), ('guardian_tail', hair, 'black_cord')],
            dragon_mouth=[('dragon_eyes', dragon_eyes, 'demon_eye'), ('whiskers', whiskers, 'dragon_scale')], koi=[('koi_eyes', koi_eyes, 'black_cord')], lantern=[('lantern_iron', lantern_iron, 'riot_steel')],
            hilt=[('hilt_cord', hilt_cord, 'black_cord'), ('hilt_iron', hilt_iron, 'riot_steel')], sticky=[('sticky_band', sticky_band, 'copper_band')], fan=[('fan_sun', fan_sun, 'shrine_boards')], canes=[('canes_cord', lambda: at(canes_cord(), turn=(0, 0, -28)), 'black_cord')])

_v = lambda f, *a: (lambda: f(*a))
ATTACH = dict(
    hush=dict(tag='Bamboo Hush', place='muzzle', size=2, does=dict(quiet=.8, long=10.5, spread=.9), parts=[('cane', hush, 'cane', 0), ('cord', hush_cord, 'shrine_cord', 0)]),
    scope=dict(tag='Rail Scope', place='top', size=2, does=dict(sight=(-6.2, 0, 2.55)), scope=dict(at=(-4.9, 0, 2.55), half=1.0, power=4, colour=(30, 70, 10)), parts=[('body', scope, 'riot_steel', 0), ('line', scope_line, 'amber_line', 0)]),
    seeker=dict(tag='Seeker Card', place='side', size=2, does=dict(laser=1, spread=.6), parts=[('card', card, 'seeker_board', 0), ('gold', card_gold, 'dragon_scale', 0), ('chips', card_chips, 'black_cord', 0), ('slot', card_slot, 'riot_steel', 0), ('lamp', card_lamp, 'demon_eye', 0)]),
    lantern=dict(tag='Paper Lantern', place='side', size=1, does=dict(light=1), parts=[('paper', _v(lambda: _hang(lantern())), 'red_lantern', 0), ('iron', _v(lambda: _hang(lantern_iron())), 'riot_steel', 0), ('arm', lamp_arm, 'temple_bronze', 0)]),
    pot=dict(tag='Sticky Bomb Pot', place='under', size=3, does=dict(fires='StyckyBombProjectile', ammo='StickyBombs', use=1, wait=35), parts=[('barrel', pot, 'riot_steel', 0), ('bomb', _v(lambda: _bomb(sticky(.25))), 'riot_steel', 0), ('band', _v(lambda: _bomb(sticky_band())), 'copper_band', 0)]),
    bayonet=dict(tag='Short Sword', place='under', size=2, does=dict(blade=60), parts=[('blade', bayonet, 'sword_steel', 0), ('iron', bayonet_iron, 'riot_steel', 0)]),
    cookie=dict(tag='Fortune Cookie', place='charm', size=1, does={}, parts=[('biscuit', cookie, 'cookie', 0), ('slip', cookie_slip, 'slip_paper', 0), ('cord', cookie_cord, 'shrine_cord', 0)]))
