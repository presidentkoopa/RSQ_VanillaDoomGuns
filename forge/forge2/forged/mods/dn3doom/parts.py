"""Duke Nukem 3D's own fittings, sculpted, and what it would hang on a gun. Only Duke Nukem 3D's. In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.dn3doom import parts as P
    P.pig()  P.shrink_core()  ...           each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)

Everything in ATTACH stands on its own (0, 0, 0) as forge2/mounts.py says: x ahead, y left, z up."""
import math

import cv2
import numpy as np
from scipy import ndimage as nd

from ...kit.bin import at, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
TAU = 2 * math.pi


def _ball(c, r, n=20):
    t = np.linspace(0, math.pi, n)
    return turned([(c[0] - r * math.cos(a), r * math.sin(a)) for a in t], at=(0, c[1], c[2]), n=n * 2)


def _loop(r, c=(0, 0, 0), ax='x', n=48):
    t = np.linspace(0, TAU, n, endpoint=False)
    a, b, o = r * np.cos(t), r * np.sin(t), 0 * t
    return np.array(c, float) + {'x': np.c_[o, a, b], 'y': np.c_[a, o, b], 'z': np.c_[a, b, o]}[ax]


def _grain(v, cm, seed=1):
    """A soft random field over a Vol, about 0, its lumps `cm` across."""
    s = cm / v.vox / 2.6
    q = np.random.default_rng(seed).standard_normal([max(4, int(n / s) + 4) for n in v.F.shape]).astype(np.float32)
    n = nd.zoom(q, [a / (b - 3) for a, b in zip(v.F.shape, q.shape)], order=3, mode='nearest')[:v.F.shape[0], :v.F.shape[1], :v.F.shape[2]]
    n = np.pad(n, [(0, a - b) for a, b in zip(v.F.shape, n.shape)], mode='edge')
    return n / max(1e-6, n.std())


def _shut(v):
    """Whatever touches the wall of its box is closed off."""
    v.F[[0, -1]] = v.F[:, [0, -1]] = v.F[:, :, [0, -1]] = -.1
    return v


def _flat(a, b, vox, P):
    """How far inside an outline each point of a flat view is; a, b: the two axes it is drawn on."""
    up, k = 4, 4 / vox
    m = np.zeros((len(a) * up, len(b) * up), np.uint8)
    P = np.asarray(P, float)
    q = np.c_[(P[:, 1] - b[0] + vox / 2) * k - .5, (P[:, 0] - a[0] + vox / 2) * k - .5]
    cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)
    return nd.gaussian_filter(cv2.resize(d, (len(b), len(a)), interpolation=cv2.INTER_AREA) / k, .6).astype(np.float32)


_face = lambda v, P: _flat(v.y, v.z, v.vox, P)         # [(y, z)], seen end on
_plan = lambda v, P: _flat(v.x, v.y, v.vox, P)         # [(x, y)], seen from above


def _stamped(b, y0, y1, vox=.018):
    """What is raised on a board, as a solid of its own between y0 and y1: letters and marks in another colour than what they are on."""
    q = (nd.distance_transform_edt(b.raised > .5) - nd.distance_transform_edt(b.raised <= .5)) / b.k
    v = Clay((b.x0, b.x1), (y0 - .04, y1 + .04), (b.z0, b.z1), vox)
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    d = nd.map_coordinates(q, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1).astype(np.float32)
    return v.add(v.plate(d, (y1 - y0) / 2, .0, y=(y0 + y1) / 2)).mesh()


# ================================================================ creatures
def pig(vox=.032):
    """One of the police: all snout and jaw. Its tusks, eyes and the brush down the middle of its head are pig_tusks, pig_eyes, pig_brush."""
    v = Clay((-2.1, 2.1), (-2.3, 1.7), (-2.0, 1.9), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .25, .35), (1.18, 1.25, 1.15)))
    v.add(e((.62, -.35, -.55), (.62, .75, .62)), .30)                                                  # jowls
    v.add(v.egg((0, -.50, -1.05), (.95, .95, .52)), .25)                                               # the jaw, out in front
    v.add(v.worm([(0, -.30, .02), (0, -1.15, -.02), (0, -1.72, .06)], [.78, .60, .56]), .25)              # the snout
    v.add(v.meet(np.broadcast_to(.66 - np.hypot(v.X, (v.Z - .06) * 1.12), v.F.shape), np.minimum(v.Y + 2.02, -1.72 - v.Y), .09), .10)      # its flat disc
    for s in (1, -1):
        v.cut(v.egg((s * .235, -2.05, .06), (.135, .26, .19), turn=s * -14), .05)
    for k in range(4):
        v.cut(v.worm(C3((-.50, -1.10 + .20 * k, .40), (0, -1.10 + .20 * k, .66 - .02 * k), (.50, -1.10 + .20 * k, .40)), .035), .04)       # wrinkled up
    v.add(w(C3((.12, -.86, .82), (.46, -.98, .88), (.88, -.72, .72), (1.08, -.30, .50)), np.linspace(.22, .17, 22)), .14)      # a scowl
    v.cut(e((.50, -.98, .52), (.25, .30, .13), turn=-14), .05)
    v.cut(v.worm(C3((-1.02, -.72, -.62), (-.60, -1.28, -.72), (0, -1.44, -.74), (.60, -1.28, -.72), (1.02, -.72, -.62)), .17), .06)          # mouth
    v.add(w(C3((.02, -1.44, -.98), (.55, -1.28, -.98), (.98, -.78, -.84)), .12), .08)
    P = C3((.78, .05, 1.10), (1.22, -.10, 1.62), (1.62, -.35, 1.52))                                      # ears: up, then over
    v.add(w(P, np.interp(np.linspace(0, 1, len(P)), [0, .45, 1], [.38, .34, .05])), .16)
    v.cut(w(C3((.92, -.32, 1.18), (1.26, -.44, 1.52), (1.52, -.58, 1.46)), [.17] * 8 + [.05] * 7), .06)
    v.cut(w(C3((.90, -.96, -.16), (1.02, -.72, -.36), (1.02, -.44, -.70)), .035), .04)
    v.cut(v.worm([(1.30, -.90, 1.30), (1.75, .10, 1.72)], .10), .04)                                      # somebody bit a piece out of one
    v.cut(v.box((-9, 9), (-9, 9), (-9, -1.62)), .05)
    return v.mesh()


def pig_tusks():
    out = []
    for s in (1, -1):
        P = C3((s * .72, -1.18, -.92), (s * .86, -1.46, -.58), (s * .82, -1.46, -.10))
        out.append(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .25, 1], [.15, .145, .018]), 12))
        P = C3((s * .54, -1.36, -.52), (s * .60, -1.54, -.70), (s * .58, -1.50, -1.00))
        out.append(tube(P, np.linspace(.10, .014, len(P)), 10))
        for x in (.10, .27, .43):
            out.append(tube([(s * x, -1.44 + x * .18, -.94), (s * x, -1.49 + x * .18, -.82), (s * x, -1.48 + x * .18, -.68 + .05 * (x < .2))], [.085, .080, .035], 8))
            out.append(tube([(s * x, -1.42 + x * .20, -.54), (s * x, -1.47 + x * .20, -.66), (s * x, -1.46 + x * .20, -.80)], [.075, .070, .03], 8))
    return join(out)


def pig_eyes():
    return join([_ball((s * .50, -.79, .53), .175) for s in (1, -1)])


def pig_brush(seed=4):
    """Stiff bristles, front to back over the top of its head."""
    rng, out = np.random.default_rng(seed), []
    for i in range(120):
        t = rng.random()
        a = -1.05 + 2.4 * t
        o = np.array([rng.uniform(-.16, .16), .25 + 1.18 * math.sin(a), .35 + 1.10 * math.cos(a)])
        d = np.array([rng.uniform(-.25, .25), math.sin(a) * .75 + .28, math.cos(a)])
        d /= np.linalg.norm(d)
        L = rng.uniform(.42, .75) * (1.1 - .5 * abs(t - .4))
        out.append(tube([o - d * .12, o + d * L * .55, o + d * L + (0, .10, 0)], [.050, .042, .008], 6))
    return join(out)


def trooper(vox=.032):
    """A lizard trooper: brow plates swept back over a low skull, a mouth wider than its head. Teeth and eyes: trooper_teeth, trooper_eyes."""
    v = Clay((-2.0, 2.0), (-2.0, 1.9), (-1.9, 1.8), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .35, .30), (1.20, 1.40, .95)))
    v.add(v.egg((0, -.55, -.30), (1.02, 1.0, .68)), .30)
    v.add(v.egg((0, -.62, -1.05), (.98, .98, .42)), .20)                                                 # lower jaw
    for s, x in ((0, 0), (1, .42), (-1, .42), (1, .84), (-1, .84)):                                        # plates over its skull, front to back
        P = C3((s * x * .72, -1.10 + x * .35, .55), (s * x * .92, -.72 + x * .25, 1.05 - x * .22), (s * x * 1.10, .20, 1.34 - x * .30), (s * x * 1.05, 1.15, 1.02 - x * .22))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.16, .24, .10])), .09)
    v.add(w(C3((.10, -1.32, .42), (.52, -1.34, .40), (.98, -.92, .36), (1.22, -.30, .30)), np.linspace(.17, .15, 22)), .10)     # brow
    v.cut(e((.56, -1.36, .16), (.27, .36, .13), turn=-12), .05)
    v.add(v.egg((0, -1.36, -.05), (.30, .26, .20)), .14)
    v.cut(e((.13, -1.60, -.06), (.07, .16, .055), turn=30), .03)
    v.add(w(C3((.03, -1.46, -.36), (.55, -1.38, -.34), (1.02, -.92, -.40), (1.22, -.30, -.62)), .14), .09)      # lips
    v.add(w(C3((.03, -1.46, -.98), (.55, -1.38, -.98), (1.02, -.92, -.92), (1.22, -.30, -.70)), .14), .09)
    v.cut(v.worm(C3((-.98, -.90, -.64), (-.62, -1.40, -.66), (0, -1.58, -.67), (.62, -1.40, -.66), (.98, -.90, -.64)), [.10, .20] + [.235] * 25 + [.20, .10]), .07)       # open
    v.cut(v.egg((0, -.80, -.66), (.86, .72, .22)), .08)
    for k in range(3):
        v.cut(w(C3((1.02 + .05 * k, -.18 + .28 * k, -.20), (1.14 + .02 * k, -.10 + .28 * k, -.48), (1.02, -.02 + .28 * k, -.78)), .040), .04)          # gills
    P = C3((.95, .25, .40), (1.45, .42, .62), (1.88, .85, .88))
    v.add(w(P, np.linspace(.20, .02, len(P))), .10)
    v.cut(v.box((-9, 9), (-9, 9), (-9, -1.50)), .05)
    return v.mesh()


def trooper_teeth():
    out = []
    for s in (1, -1):
        for x, L, r in ((.10, .20, .070), (.30, .40, .095), (.50, .22, .070), (.70, .34, .085), (.88, .20, .065)):
            y = -1.50 + .42 * x ** 1.8
            out.append(tube([(s * x, y + .06, -.42), (s * x, y - .02, -.56), (s * x * 1.02, y + .04, -.44 - L)], [r, r * .9, .010], 8))
        for x, L, r in ((.20, .26, .075), (.40, .20, .065), (.60, .34, .085), (.80, .20, .065)):
            y = -1.48 + .42 * x ** 1.8
            out.append(tube([(s * x, y + .06, -.92), (s * x, y - .02, -.80), (s * x * 1.02, y + .04, -.92 + L)], [r, r * .9, .010], 8))
    return join(out)


def trooper_eyes():
    return join([_ball((s * .55, -1.20, .15), .19) for s in (1, -1)])


def trooper_slits():
    v, f, b = _ball((0, 0, 0), 1, 14)
    return join([(v * np.array([.035, .05, .135], np.float32) + np.array([s * .55, -1.36, .15], np.float32), f, b) for s in (1, -1)])


def octa(vox=.032):
    """The floating brain: two swollen halves folded all over, three eyes, a cage of teeth, and arms that hang. octa_eyes, octa_teeth."""
    v = Clay((-2.2, 2.2), (-1.7, 1.5), (-2.7, 1.9), vox)
    e, w = v.eggs, v.worms
    v.add(e((.72, .15, .75), (1.08, 1.12, .95), turn=10))
    v.cut(v.worm([(0, -1.4, 1.2), (0, -.2, 1.75), (0, 1.3, 1.1)], .20), .22)                                 # the split between them
    g = np.abs(_grain(v, .62, 5))
    v.F = v.F - (.17 * np.exp(-(g / .26) ** 2) * np.clip((v.Z - .20) / .35, 0, 1)).astype(np.float32)          # its folds
    v.add(v.egg((0, -.35, -.15), (.98, .92, .80)), .16)                                                 # a face under it
    v.add(w(C3((.05, -1.22, .22), (.45, -1.18, .34), (.86, -.82, .26)), np.linspace(.16, .13, 15)), .10)
    v.cut(e((.46, -1.18, .06), (.24, .30, .12), turn=-16), .04)
    v.cut(v.egg((0, -1.28, .48), (.15, .28, .17)), .04)
    v.add(w(C3((.02, -1.20, -.30), (.46, -1.10, -.28), (.80, -.76, -.42)), .11), .07)
    v.cut(v.egg((0, -1.16, -.58), (.62, .60, .24)), .06)
    v.add(w(C3((.02, -1.14, -.84), (.42, -1.06, -.86), (.78, -.74, -.66)), .12), .07)
    rng = np.random.default_rng(3)
    for k in range(9):                                                                                     # arms
        a = -1.25 + 2.5 * k / 8
        x, y = .62 * math.sin(a), -.42 * math.cos(a) + .05
        P = C3((x, y, -.70), (x * 1.25, y * 1.15, -1.25), (x * 1.15 + rng.uniform(-.15, .15), y + rng.uniform(-.2, .2), -1.80), (x * 1.4 + rng.uniform(-.2, .2), y + rng.uniform(-.25, .25), -2.20 - rng.uniform(0, .32)))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [.21, .15, .035])), .08)
    return _shut(v).mesh()


def octa_eyes():
    return join([_ball((s * .45, -.98, .07), .16) for s in (1, -1)] + [_ball((0, -1.27, .47), .15)])


def octa_teeth():
    out = [tube([(x, -1.12 + .34 * x * x, z0), (x, -1.19 + .34 * x * x, z0 + (z1 - z0) * .5), (x * .97, -1.13 + .34 * x * x, z1)], [.062, .055, .010], 8) for x in np.linspace(-.56, .56, 9) for z0, z1 in ((-.38, -.66), (-.80, -.56))]
    for s in (1, -1):                                                                                     # the pincers beside its mouth
        P = C3((s * .95, -.55, -.42), (s * 1.45, -.85, -.55), (s * 1.42, -1.30, -.50), (s * .98, -1.52, -.46))
        out.append(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.20, .17, .015]), 12))
    return join(out)


def slimer_mouth(r=.95, vox=.034):
    """A slimer with its mouth open, for the end of a barrel: the bore goes straight down its throat. Its ring of teeth is slimer_teeth. r: the hole."""
    v = Clay((-2.9, 2.9), (-1.2, 1.7), (-2.6, 2.8), vox)
    v.add(v.rody(0, 0, r + .40, -.45, 1.6, .15))
    n = _grain(v, .9, 7)
    q = np.hypot(v.X, v.Z)
    th = np.arctan2(v.Z, v.X)
    R = 1.62 + .16 * np.sin(3 * th + 1) + .10 * np.sin(7 * th)
    v.add(np.broadcast_to((.62 - np.hypot(q - R * .92, v.Y - .10)).astype(np.float32), v.F.shape), .35)            # a fat ring of it
    v.F = v.F + (.085 * n * np.clip((q - r - .15) / .4, 0, 1)).astype(np.float32)
    rng = np.random.default_rng(11)
    for k in range(9):                                                                                      # feelers, wherever they like
        a = TAU * (k + rng.uniform(-.25, .25)) / 9
        c, s = math.cos(a), math.sin(a)
        L, b = rng.uniform(.65, 1.15), rng.choice([-1, 1])
        f = lambda t, o: ((1.75 + L * t) * c - o * s, .10 - .30 * t, (1.75 + L * t) * s + o * c)
        P = C3(f(0, 0), f(.35, .12 * b), f(.72, -.10 * b), f(1.0, .30 * b))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .4, 1], [.30, .14, .035])), .16)
    lip = _loop(r + .20, (0, -.52, 0), 'y', 60)
    v.add(v.worm(np.vstack([lip, lip[:1]]), .20), .12)
    v.cut(v.rody(0, 0, r, -9, 9), .08)
    return _shut(v).mesh()


def slimer_teeth(r=.95, n=16):
    out = []
    for k in range(n):
        a = TAU * (k + .5) / n
        c, s = math.cos(a), math.sin(a)
        L = r * (.42 if k % 2 else .30)
        out.append(tube([((r + .16) * c, -.46, (r + .16) * s), ((r + .02) * c, -.66, (r + .02) * s), ((r - L) * c, -.64, (r - L) * s)], [.155, .125, .012], 8))
    return join(out)


def egg(vox=.034):
    """One of theirs, about to open: split from the bottom, and what is in it shows (egg_core)."""
    v = Clay((-2.0, 2.0), (-2.0, 2.0), (-1.75, 2.1), vox)
    prof = 1.0 - .13 * np.clip(v.Z / 1.9, -.6, 1)
    d = 1.45 - np.sqrt((v.X / prof) ** 2 + (v.Y / prof) ** 2 + ((v.Z - .05) / 1.30) ** 2)
    n, m = _grain(v, .42, 21), _grain(v, 1.05, 9)
    v.F = (d + .020 * n - .038 * np.exp(-(np.abs(n) / .16) ** 2)).astype(np.float32)
    low = np.clip((.10 - v.Z) / 1.1, 0, 1)                                                                     # cracks, wider the lower they are
    v.F = np.minimum(v.F, (np.abs(m) * .55 - .34 * low + .04 + np.where(low > 0, 0, 9)).astype(np.float32))
    v.cut(v.egg((0, 0, .05), (1.22, 1.22, 1.62)), .02)
    th = np.arctan2(v.Y, v.X)
    R = 1.28 + .10 * np.sin(5 * th + 1) + .07 * np.sin(11 * th)                                                 # and what it sits in
    v.add(np.broadcast_to((.30 + .05 * np.sin(8 * th + 2) - np.hypot((np.hypot(v.X, v.Y) - R) * .8, v.Z + 1.45) + .03 * n).astype(np.float32), v.F.shape), .12)
    return _shut(v).mesh()


def egg_core():
    v, f, b = _ball((0, 0, 0), 1.27, 26)
    return v * np.array([1, 1, 1.30], np.float32) + np.array([0, 0, .05], np.float32), f, b


# ================================================================ what is on its guns
def shrink_core(long=3.6, r=.92, vox=.030, seed=2):
    """The rock that does the work, as it is broken out: long, flat-faced. In a cage (core_cage) on top of a gun. Along x."""
    v = Clay((-long / 2 - .3, long / 2 + .3), (-r - .2, r + .2), (-r - .2, r + .2), vox)
    rng = np.random.default_rng(seed)
    F = np.full(v.F.shape, 9.0, np.float32)
    for k in range(34):
        n = rng.standard_normal(3)
        n /= np.linalg.norm(n)
        d = r * rng.uniform(.74, .92) * math.sqrt((n[0] * long / (2 * r)) ** 2 + n[1] ** 2 + n[2] ** 2)
        F = np.minimum(F, np.float32(d) - (np.float32(n[0]) * v.X + np.float32(n[1]) * v.Y + np.float32(n[2]) * v.Z))
    v.F = F
    return _shut(v).mesh()


def core_cage(long=4.9, vox=.034):
    """Mauve bars over it, a rail each side with a lamp row, bolted ends."""
    v = Clay((-long / 2 - .2, long / 2 + .2), (-1.85, 1.85), (-1.45, 1.5), vox)
    L = long / 2
    for s in (1, -1):
        v.add(v.box((-L, L), sorted((s * 1.12, s * 1.58)), (-.62, .02), .12))
        v.cut(v.box((-L + .45, L - .45), sorted((s * 1.46, s * 9)), (-.46, -.14), .03), .02)
        v.add(v.rodx(s * 1.35, .10, .20, -L + .1, L - .1, .08), .05)
        for x in np.linspace(-L + .75, L - .75, 4):
            v.add(v.rodx(s * 1.35, .10, .27, x - .16, x + .16, .05), .02)
    for x in (-L + .35, L - .35):
        v.add(v.box((x - .35, x + .35), (-1.45, 1.45), (-1.25, -.20), .16), .06)
    v.add(v.box((-L + .2, L - .2), (-1.25, 1.25), (-1.35, -1.12), .08), .04)
    for x in np.linspace(-1.42, 1.42, 4):                                                                      # the bars, a flat strap each
        P = np.array([(x, 1.35 * math.cos(a), -.05 + 1.22 * math.sin(a)) for a in np.linspace(0, math.pi, 26)])
        for o in (-.09, 0, .09):
            v.add(v.worm(P + (o, 0, 0), .085), .03)
    for x in (-L + .35, L - .35):
        for s in (1, -1):
            v.add(v.egg((x, s * .95, -.18), (.15, .15, .10)), .02)
    return v.mesh()


def cage_lamps(long=4.9):
    out = []
    for s in (1, -1):
        for x in np.linspace(-long / 2 + .75, long / 2 - .75, 9):
            y = sorted((s * 1.42, s * 1.54))
            v = Vol((x - .15, x + .15), (y[0] - .03, y[1] + .03), (-.45, -.15), .02)
            out.append(v.add(v.box((x - .12, x + .12), y, (-.42, -.18), .03)).mesh())
    return join(out)


def dish(r=1.75):
    """The expander's: a shallow bowl, its rim rolled. Looks to -y. dish_arm holds the horn in front and the yoke behind."""
    t = np.linspace(0, 1, 22)
    p = [(.32 - .62 * q * q, r * q) for q in t] + [(-.36, r * 1.02), (-.40, r * 1.045), (-.34, r * 1.06), (-.24, r * 1.04)] + [(.43 - .62 * q * q, r * q) for q in t[::-1]]
    return turned(p, axis='y', n=84)


def dish_arm(r=1.75, vox=.030):
    v = Clay((-1.4, 1.4), (-1.6, 1.5), (-2.75, 1.4), vox)
    v.add(v.worm([(0, -1.18, 0), (0, -.86, 0)], [.10, .21]))
    v.add(v.worm([(0, -1.36, 0), (0, -1.16, 0)], [.05, .12]), .03)
    for a in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 - TAU / 3):
        v.add(v.worm([(0, -1.0, 0), (1.25 * math.cos(a), .06, 1.25 * math.sin(a))], .050), .04)
    v.add(v.rody(0, 0, .48, .38, .92, .08))
    for s in (1, -1):
        v.add(v.worm(C3((s * .50, .78, 0), (s * .62, .84, -.75), (s * .42, .84, -1.55)), .17), .08)
    v.add(v.worm([(-.55, .78, 0), (.55, .78, 0)], .20), .06)
    v.add(v.box((-.60, .60), (.52, 1.16), (-2.05, -1.45), .12), .10)
    v.add(v.box((-.82, .82), (.30, 1.38), (-2.62, -2.0), .12), .05)
    for z in (-2.15, -2.45):
        v.cut(v.box((-9, 9), (-9, .36), (z - .05, z + .05)), .01)
    return v.mesh()


def tri_barrel(long=5.6, vox=.032):
    """The chaingun's front: three barrels side by side in one shroud, drilled down their sides, open from end to end. Along x, muzzles at +x."""
    v = Vol((-long / 2 - .1, long / 2 + .1), (-2.45, 2.45), (-1.35, 1.0), vox)
    L = long / 2
    v.add(v.box((-L, L * .30), (-1.95, 1.95), (-1.05, .10), .18))
    for y in (-1.42, 0, 1.42):
        v.add(v.rodx(y, 0, .78, -L, L * .92, .08), .12)
        v.add(v.rodx(y, 0, .58, L * .85, L, .07))
        for x in np.linspace(-L * .28, L * .74, 5):
            for a in ((0, 40, -40) if y == 0 else (0, 45, -45, 90 * np.sign(y))):
                s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
                v.cut(v.capsule((x, y + .55 * s, .55 * c), (x, y + 1.1 * s, 1.1 * c), .165), .03)
    for x in (-L * .52, -L * .84):
        v.add(v.box((x - .16, x + .16), (-2.25, 2.25), (-1.15, .55), .14), .05)
    for y in (-1.42, 0, 1.42):
        v.cut(v.rodx(y, 0, .54, -L * .40, L * .80, .02)), v.add(v.rodx(y, 0, .42, -L, L, .03)), v.cut(v.rodx(y, 0, .30, -9, 9), .03)
    return v.mesh()


def rocket_nest(vox=.036):
    """The devastator's mouth: tubes packed in an arch, thick walls, and the two bars that cross in front of them. Along x, looking to +x; every tube is open."""
    v = Clay((-1.9, 1.6), (-2.45, 2.45), (-1.35, 2.15), vox)
    d = _face(v, [(-2.15, -1.15), (2.15, -1.15), (2.20, -.35), (1.72, .95), (1.05, 1.85), (-1.05, 1.85), (-1.72, .95), (-2.20, -.35)])
    X = lambda x0, x1: np.broadcast_to(np.minimum(v.X - x0, x1 - v.X), v.F.shape)
    D = np.broadcast_to(d[None], v.F.shape)
    v.add(v.meet(D, X(-1.75, 1.35), .10))
    v.cut(v.meet(D - .30, X(.75, 9), .02), .04)
    for x in (-1.35, -.55, .25):                                                                                 # grooves round it
        v.cut(v.meet(.07 - D, X(x - .07, x + .07)), .02)
    for y, z in [(y, z) for z, ys in ((-.68, (-1.40, -.70, 0, .70, 1.40)), (.06, (-1.05, -.35, .35, 1.05)), (.80, (-.70, 0, .70)), (1.38, (0,))) for y in ys]:
        v.add(v.rodx(y, z, .335, -1.6, 1.02, .03), .02)
        v.cut(v.rodx(y, z, .255, -9, 9), .02)
    for s in (1, -1):                                                                                          # the crossed bars
        v.add(v.worm([(1.28, s * 1.95, -1.05), (1.28, -s * .85, 1.80)], .125), .04)
        v.add(v.box((-1.2, .6), sorted((s * 1.62, s * 2.32)), (-.72, -.30), .10), .06)
        for x in (-1.0, -.3, .4):
            v.cut(v.capsule((x, s * 2.36, -.50), (x + .02, s * 2.36, -.50), .10), .02)
    return v.mesh()


def beacon():
    """The freezer's warning lamp: ribbed glass. beacon_base is what it screws into."""
    p = [(-.75, 0), (-.75, .78)]
    for k in range(5):
        p += [(-.70 + .26 * k, .86), (-.58 + .26 * k, .86), (-.52 + .26 * k, .76)]
    return turned(p + [(.75, .72), (.95, .58), (1.08, .34), (1.12, 0)], axis='z', n=48)


def beacon_base(vox=.028):
    v = Clay((-1.5, 1.5), (-1.5, 1.5), (-1.6, 1.5), vox)
    rz = lambda r, z0, z1, e: v.meet(np.broadcast_to(r - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(np.minimum(v.Z - z0, z1 - v.Z), v.F.shape), e)
    v.add(rz(1.18, -1.05, -.68, .08)), v.add(rz(1.38, -1.5, -1.0, .10), .04)
    for k in range(6):
        a = TAU * k / 6
        v.add(v.egg((1.24 * math.cos(a), 1.24 * math.sin(a), -1.0), (.13, .13, .11)), .02)
        if k % 2 == 0:
            c, s = math.cos(a + .5), math.sin(a + .5)
            v.add(v.worm(C3((1.10 * c, 1.10 * s, -.75), (1.12 * c, 1.12 * s, .3), (.82 * c, .82 * s, 1.05), (0, 0, 1.32)), .070), .05)
    return v.mesh()


def gauge(vox=.024):
    """The burner's dial: a black bowl screwed on, pointing at you. Its card is gauge_card, its needle gauge_needle."""
    v = Clay((-1.85, 1.85), (-.75, .95), (-1.85, 1.85), vox)
    v.add(v.rody(0, 0, 1.55, -.55, .55, .12))
    v.add(v.rody(0, 0, 1.68, -.62, -.30, .08), .03)
    v.cut(v.rody(0, 0, 1.36, -9, -.22), .05)
    for k in range(24):
        a = TAU * k / 24
        v.cut(v.capsule((1.74 * math.cos(a), -.60, 1.74 * math.sin(a)), (1.74 * math.cos(a), -.32, 1.74 * math.sin(a)), .075), .02)
    v.add(v.rody(0, 0, .55, .4, .88, .06), .06)
    for a in (.8, 2.34, 3.94, 5.48):
        v.add(v.egg((1.46 * math.cos(a), .20, 1.46 * math.sin(a)), (.17, .30, .17)), .06)
    return v.mesh()


def gauge_card():
    """Its white card, plain. gauge_marks is what is printed on it."""
    return turned([(-.24, 0), (-.24, 1.34), (-.18, 1.36), (-.15, 1.36), (-.15, 0)], axis='y', n=72)


def gauge_marks():
    b = Board((-1.42, 1.42), (-1.42, 1.42), 110)
    m = K._new(b)
    for k in range(21):
        a = math.radians(225 - 13.5 * k)
        q = .86 if k % 5 == 0 else .98
        K._line(b, m, [(1.16 * math.cos(a), 1.16 * math.sin(a)), (q * math.cos(a), q * math.sin(a))], .070 if k % 5 == 0 else .040)
    b.put('raised', m.astype(np.float32) / 255)
    b.words('PSI', (0, -.62), .28, 'raised', kind='plain')
    return _stamped(b, -.262, -.232)


def gauge_needle():
    a = math.radians(28)
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    v = Clay((-.6, 1.25), (-.46, -.22), (-.5, .9), .018)
    v.add(v.plate([d * 1.05, -d * .30 + n * .085, -d * .30 - n * .085], .022, .008, y=-.36))
    v.add(v.rody(0, 0, .15, -.42, -.24, .03))
    w = Clay((.70, 1.35), (-.36, -.22), (-1.0, .75), .020)                                                       # and the red end of the scale
    w.add(w.plate(K._wedge((0, 0), 1.19, 1.28, math.radians(-45), math.radians(14)), .022, .0, y=-.285))
    return join([v.mesh(), w.mesh()])


def pipe_bomb(vox=.030):
    """A length of pipe with a cap on each end and a plate that tells you not to. pipe_caps, pipe_rings, pipe_plate. Along x."""
    v = Vol((-2.6, 2.6), (-1.0, 1.0), (-1.0, 1.0), vox)
    v.add(v.rodx(0, 0, .86, -2.5, 2.5, .05))
    for x in (-1.02, 1.02):
        v.cut(v.meet(np.broadcast_to(np.hypot(v.Y, v.Z) - .83, v.F.shape), np.minimum(v.X - x + .04, x + .04 - v.X)), .01)
    return v.mesh()


def pipe_caps(vox=.030):
    v = Clay((-3.4, 3.4), (-1.2, 1.2), (-1.2, 1.2), vox)
    for s in (1, -1):
        v.add(v.rodx(0, 0, 1.04, *sorted((s * 2.15, s * 3.15)), .14))
        for k in range(16):
            a = TAU * k / 16
            v.cut(v.capsule((s * 2.35, 1.09 * math.sin(a), 1.09 * math.cos(a)), (s * 2.95, 1.09 * math.sin(a), 1.09 * math.cos(a)), .080), .02)
        v.cut(v.rodx(0, 0, .55, *sorted((s * 3.02, s * 9)), .04))
        v.add(v.rodx(0, 0, .20, *sorted((s * 2.9, s * 3.20)), .04))
    return v.mesh()


def pipe_rings():
    return join([turned([(x - .36, .85), (x - .36, .90), (x + .36, .90), (x + .36, .85), (x - .36, .85)], n=64) for x in (-1.52, 1.52)])


def _rolled(m, r0):
    """A flat thing facing -y, bent round the pipe."""
    v, f, c = m
    a, r = v[:, 2] / .88, r0 - v[:, 1]
    return np.c_[v[:, 0], -r * np.cos(a), r * np.sin(a)].astype(np.float32), f, c


def pipe_plate():
    v = Clay((-1.0, 1.0), (-.10, .04), (-.56, .56), .020)
    return _rolled(v.add(v.box((-.90, .90), (-.055, .0), (-.46, .46), .02)).mesh(), .855)


def pipe_words():
    b = Board((-.95, .95), (-.5, .5), 130)
    for i, t in enumerate(('DO NOT', 'DROP')):
        b.words(t, (0, .19 - .38 * i), .225, 'raised', kind='plain')
    return _rolled(_stamped(b, -.080, -.045, .016), .855)


def ice_star(seed=5, vox=.034):
    """What the freezer leaves in a wall: a burst of ice, flat-sided spikes out of one place."""
    v = Clay((-2.5, 2.5), (-2.4, 1.2), (-2.5, 2.5), vox)
    rng = np.random.default_rng(seed)
    v.add(v.egg((0, 0, 0), (.55, .50, .55)))
    D = [(math.cos(a), -.10 - .25 * (k % 2), math.sin(a)) for k, a in enumerate(np.linspace(0, TAU, 9, endpoint=False) + rng.uniform(-.16, .16, 9))]          # the long ones, all round
    D += [(.72 * math.cos(a), -.72, .72 * math.sin(a)) for a in np.linspace(.3, TAU + .3, 7, endpoint=False) + rng.uniform(-.2, .2, 7)] + [(.1, -1, .15)]
    for i, d in enumerate(D):
        d = np.array(d) / np.linalg.norm(d)
        L, w = (rng.uniform(1.7, 2.35) if i % 2 == 0 else rng.uniform(1.05, 1.5)) if i < 9 else rng.uniform(.85, 1.35), rng.uniform(.20, .32)
        u = np.cross(d, rng.standard_normal(3))
        u /= np.linalg.norm(u)
        n = np.cross(d, u)
        t = v.X * np.float32(d[0]) + v.Y * np.float32(d[1]) + v.Z * np.float32(d[2])
        F, half = np.full(v.F.shape, 9, np.float32), w * np.minimum(1, (L - t) / (L * .72))
        for a in range(5):
            e = u * math.cos(TAU * a / 5) + n * math.sin(TAU * a / 5)
            F = np.minimum(F, half - (v.X * np.float32(e[0]) + v.Y * np.float32(e[1]) + v.Z * np.float32(e[2])))
        v.add(np.minimum(F, t + .1) * np.float32(.9), .015)
    return _shut(v).mesh()


def _sole(k=1.0):
    """The outline of a foot from above, (x ahead, y); k: how much bigger."""
    P = [(3.05, .25), (2.75, .98), (1.70, 1.22), (.40, .92), (-1.2, .80), (-2.35, .86), (-2.95, .40), (-2.95, -.40), (-2.35, -.86), (-1.2, -.86), (.40, -1.02), (1.70, -1.20), (2.72, -.82), (3.05, -.20)]
    return spline(np.array(P) * (1 + (k - 1) * .45, k), 8, closed=True)


def boot(vox=.044):
    """The Boot. Toe to +x, sole down: black leather, a cap over the toes, cut off above the ankle where the leg went in. boot_sole and boot_laces go with it."""
    v = Clay((-3.4, 3.5), (-1.6, 1.6), (-2.1, 4.0), vox)
    e = v.egg
    v.add(e((1.70, 0, -.70), (1.40, 1.16, .80)))                                                              # toes
    v.add(v.meet(np.broadcast_to(_plan(v, _sole(1.0))[:, :, None], v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.35, -.62 - v.Z), v.F.shape), .30), .30)
    v.add(v.worm(C3((1.7, 0, -.62), (.6, 0, -.05), (-.5, 0, .66), (-1.2, 0, 1.4)), np.linspace(.86, 1.02, 22)), .35)     # over the instep
    v.add(e((-1.85, 0, -.55), (1.10, .92, 1.15)), .30)                                                        # heel
    v.add(v.worm([(-1.45, 0, .2), (-1.42, 0, 1.6), (-1.55, 0, 3.7)], [1.02, 1.02, 1.12]), .30)
    v.cut(v.box((-9, 9), (-9, 9), (-9, -1.28)), .10)
    v.add(v.meet(e((1.78, 0, -.70), (1.42, 1.23, .88)), np.broadcast_to(np.minimum(v.X - 1.62, v.Z + 1.28), v.F.shape), .05), .02)       # the cap, stitched on
    v.add(v.worm(C3((-2.62, -.55, .4), (-2.60, 0, .55), (-2.62, .55, .4)), .10), .05)
    v.add(v.meet(np.broadcast_to(1.16 - np.hypot(v.X + 1.55, v.Y * 1.02), v.F.shape), np.broadcast_to(np.minimum(v.Z - 2.75, 3.25 - v.Z), v.F.shape), .12), .05)          # a padded collar
    v.cut(v.worm([(-1.55, 0, 1.9), (-1.62, 0, 4.4)], [.55, .98]), .10)                                             # hollow
    v.cut(v.box((-9, 9), (-9, 9), (3.35, 9)), .08)
    T = _lacing()
    v.cut(v.worm(T + (.10, 0, .10), .17), .05)                                                                 # open down the front, a tongue in it
    v.add(v.worm(T - (.10, 0, .12), .22), .05)
    for s in (1, -1):
        for i in range(2, 21, 3):
            v.add(e((T[i][0] - .02, s * .44, T[i][2] - .10), (.13, .10, .13)), .02)
    return _shut(v).mesh()


def _lacing():
    return C3((1.02, 0, .56), (.35, 0, 1.02), (-.22, 0, 1.62), (-.36, 0, 2.55))


def boot_laces():
    Q, out = _lacing()[2:21:3], []
    for i, p in enumerate(Q[:-1]):
        n = Q[i + 1]
        for s in (1, -1):
            out.append(tube(C3((p[0], s * .46, p[2] - .04), (p[0] * .65 + n[0] * .35 + .14, s * .14, p[2] * .65 + n[2] * .35 + .12), (p[0] * .35 + n[0] * .65 + .14, -s * .14, p[2] * .35 + n[2] * .65 + .12), (n[0], -s * .46, n[2] - .04)), .070, 8))
    p = Q[-1] + (.16, 0, .05)
    for s in (1, -1):                                                                                             # a bow
        out.append(tube(C3(p, p + (.18, s * .45, .32), p + (.10, s * .92, .05), p + (.12, s * .45, -.12), p), .068, 8))
        out.append(tube(C3(p, p + (.22, s * .25, -.32), p + (.30, s * .52, -.85)), .068, 8))
    return join(out + [_ball(p, .15, 12)])


def boot_sole(vox=.044):
    v = Clay((-3.5, 3.6), (-1.7, 1.7), (-2.0, -.9), vox)
    d = _plan(v, _sole(1.10))[:, :, None]
    D = np.broadcast_to(d, v.F.shape)
    v.add(v.meet(D, np.broadcast_to(np.minimum(v.Z + 1.52, -1.12 - v.Z), v.F.shape), .05))
    for x in np.linspace(-2.8, 2.9, 15):                                                                          # lugs, back to back
        for s in (1, -1):
            a = np.minimum(.13 - np.abs((v.X - x) + .42 * (np.abs(v.Y) - .5)), s * v.Y - .10)
            v.add(v.meet(v.meet(np.broadcast_to(a.astype(np.float32), v.F.shape), D - .03), np.broadcast_to(np.minimum(v.Z + 1.85, -1.45 - v.Z), v.F.shape), .03))
    v.cut(v.meet(np.broadcast_to(np.minimum(v.X + 1.25, -.55 - v.X), v.F.shape), np.broadcast_to(-1.40 - v.Z, v.F.shape)), .06)                          # the step before the heel
    return v.mesh()


def _lens(s):
    return spline([(s * x, z) for x, z in ((.24, .22), (.95, .34), (1.72, .32), (2.00, .08), (1.80, -.38), (1.15, -.62), (.52, -.48), (.24, -.12))], 8, closed=True)


_bow = lambda x: -1.55 + .40 * (np.abs(x) / 1.9) ** 2.4 * 1.9                                                       # the front of the glasses is bent


def shades(vox=.028):
    """Dark glasses, the kind that wrap round. The frame; shades_lens is what is in it."""
    v = Clay((-2.5, 2.5), (-1.9, 1.9), (-1.0, .9), vox)
    F = np.float32(_bow(v.x))[:, None, None]
    rim = np.maximum(*[.13 - np.abs(v.side(_lens(s)) + .02) for s in (1, -1)])
    v.add(v.meet(np.broadcast_to(.12 - np.abs(v.Y - F), v.F.shape), np.broadcast_to(rim[:, None, :], v.F.shape), .06))
    v.add(v.worm([(x, _bow(x), .30 + .10 * math.cos(x * .8)) for x in np.linspace(-2.02, 2.02, 40)], .125), .05)            # one bar right across the top
    v.add(v.worms(C3((.24, -1.52, .05), (.30, -1.30, -.20), (.42, -1.18, -.42)), .070), .04)                              # what sits on his nose
    y0 = float(_bow(2.05))
    for s in (1, -1):
        P = C3((s * 2.02, y0, .36), (s * 2.18, y0 + .55, .36), (s * 2.12, .75, .28), (s * 1.98, 1.35, .02), (s * 1.90, 1.68, -.50))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .2, .7, 1], [.15, .13, .10, .12])), .05)
        v.add(v.egg((s * 2.08, y0 + .04, .37), (.14, .12, .10)), .02)
    return v.mesh()


def shades_lens(vox=.028):
    v = Clay((-2.3, 2.3), (-1.8, -.4), (-.8, .5), vox)
    d = np.maximum(v.side(_lens(1)), v.side(_lens(-1)))
    v.add(v.meet(np.broadcast_to(.045 - np.abs(v.Y - np.float32(_bow(v.x))[:, None, None]), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .01))
    return v.mesh()


def badge(vox=.026):
    """The plain warning sign off the side of the shotguns, big enough to screw on: a ring, three blades sunk in it, six rivets. badge_blades: the blades."""
    v = Clay((-2.0, 2.0), (-.5, .3), (-2.0, 2.0), vox)
    v.add(v.rody(0, 0, 1.85, -.20, .20, .06)), v.cut(v.rody(0, 0, 1.52, -9, -.06), .05)
    q = _loop(1.68, (0, -.20, 0), 'y', 60)
    v.add(v.worm(np.vstack([q, q[:1]]), .15), .03)
    v.add(v.rody(0, 0, .30, -.30, .1, .06), .03)
    for k in range(6):
        a = math.radians(60 * k + 30)
        v.add(v.egg((1.68 * math.cos(a), -.32, 1.68 * math.sin(a)), (.12, .10, .12)), .02)
    return v.mesh()


def badge_blades(vox=.024):
    v = Clay((-1.6, 1.6), (-.32, .04), (-1.6, 1.6), vox)
    d = np.maximum.reduce([v.side(K._wedge((0, 0), .44, 1.42, math.radians(61 + 120 * k), math.radians(119 + 120 * k))) for k in range(3)])
    v.add(v.plate(d, .13 + np.clip(d, 0, .10).astype(np.float32) * .5, .03, y=-.08))
    return v.mesh()


# ================================================================ what it hangs on guns. x ahead, y left, z up; (0, 0, 0) as forge2/mounts.py says
def can(vox=.040):
    """A soft drink can with its ends punched through, jammed on the barrel. It works for a while."""
    v = Clay((-.2, 9.0), (-2.2, 2.2), (-2.2, 2.2), vox)
    prof = lambda x: np.interp(x, [0, .10, .22, .55, 1.0, 7.6, 8.1, 8.45, 8.55, 8.70], [1.55, 1.66, 1.62, 1.74, 1.92, 1.92, 1.72, 1.60, 1.70, 1.66]).astype(np.float32)
    v.add(v.rodx(0, 0, prof, 0, 8.7, .06))
    n = _grain(v, 2.6, 4)
    v.F = v.F - (.10 * np.clip(n - .2, 0, 2) * np.clip((v.X - 1.0) / 1.0, 0, 1) * np.clip((7.8 - v.X) / 1.0, 0, 1)).astype(np.float32)        # it has been squeezed
    v.cut(v.rodx(0, 0, 1.38, 8.42, 9.5), .03)                                                                          # the lid sits down in its rim
    v.cut(v.rodx(0, 0, 1.52, .5, 7.9, .3))
    v.cut(v.rodx(0, 0, .62, -9, 9), .04)
    th = np.arctan2(v.Z, v.Y)
    rag = (.80 * (1 + .22 * np.sin(5 * th) * np.sin(3 * th + 1)) - np.hypot(v.Y, v.Z)).astype(np.float32)
    v.cut(v.meet(np.broadcast_to(rag, v.F.shape), np.broadcast_to(v.X - 7.9, v.F.shape)), .05)                              # the way out is ragged
    rng = np.random.default_rng(3)
    for k in range(11):                                                                                               # nail holes
        a, x = rng.uniform(0, TAU), rng.uniform(1.6, 7.2)
        v.cut(v.capsule((x, 1.3 * math.cos(a), 1.3 * math.sin(a)), (x, 2.3 * math.cos(a), 2.3 * math.sin(a)), rng.uniform(.10, .16)), .04)
    return v.mesh()


def can_tape():
    """Cloth tape, three turns, not straight."""
    out = []
    for x, a, r in ((.35, .06, 1.80), (.72, -.05, 1.97), (1.05, .03, 2.02)):
        v, f, b = turned([(x - .30, r - .10), (x - .30, r), (x + .30, r + .02), (x + .30, r - .10), (x - .30, r - .10)], n=60)
        out.append((np.c_[np.maximum(v[:, 0] + a * v[:, 1] * 2, .01), v[:, 1:]].astype(np.float32), f, b))
    return join(out)


def scanner(vox=.036):
    """The map scanner, stood on a rail: an olive frame you look through, bars down both sides of the glass that close in on what you point at (scanner_bars)."""
    v = Clay((-1.15, 1.15), (-2.1, 2.1), (-.05, 4.6), vox)
    X = lambda a, b: np.broadcast_to(np.minimum(v.X - a, b - v.X), v.F.shape)
    d = np.broadcast_to(_face(v, [(-1.72, .85), (1.72, .85), (1.86, 1.35), (1.86, 3.75), (1.40, 4.30), (-1.40, 4.30), (-1.86, 3.75), (-1.86, 1.35)])[None], v.F.shape)
    v.add(v.meet(d, X(-.62, .62), .12))
    v.cut(v.meet(d - .44, X(-9, 9), .08), .05)
    v.add(v.meet(np.minimum(d, .30 - d), X(-1.02, .80), .05), .02)                                                           # a hood behind and before
    v.add(v.box((-.95, .95), (-.80, .80), (0, 1.05), .12), .08)
    v.cut(v.box((-9, 9), (-.42, .42), (.22, .58), .05), .03)
    for s in (1, -1):
        for z in (1.7, 2.3, 2.9, 3.5):
            v.cut(v.capsule((-.35, s * 1.90, z), (.35, s * 1.90, z), .11), .03)
        for x in (-.55, .55):
            v.add(v.rody(x, .42, .17, *sorted((s * .7, s * .98)), .04), .02)
    for y in (-.75, 0, .75):
        v.add(v.egg((-.30, y, 4.30), (.20, .22, .12)), .03)
    return v.mesh()


def scanner_bars():
    """They get shorter towards the middle: the short ones are where the shot goes. Nothing stands in the middle."""
    out = []
    for z in np.linspace(1.42, 3.68, 11):
        w = .20 + .52 * abs(z - 2.55) / 1.13
        for s in (1, -1):
            a = 1.38 if abs(z - 2.55) < .9 else 1.12
            y = sorted((s * (a - w), s * a))
            v = Vol((-.08, .08), (y[0] - .04, y[1] + .04), (z - .09, z + .09), .018)
            out.append(v.add(v.box((-.045, .045), y, (z - .045, z + .045), .02)).mesh())
    return join(out)


def trip(vox=.036):
    """A laser trip bomb, not armed, on the side of a gun: it does the one thing it is good at. Keys, eye and screen: trip_keys, trip_eye, trip_screen."""
    v = Clay((-3.5, 3.6), (-.1, 2.0), (-1.3, 1.25), vox)
    v.add(v.box((-3.0, 3.0), (.42, 1.45), (-1.02, .98), .16))
    v.add(v.box((-1.3, 1.3), (0, .55), (-.62, .62), .12), .08)
    for s in (1, -1):
        v.add(v.box(sorted((s * 2.72, s * 3.22)), (.52, 1.30), (-.80, .76), .14), .04)
    v.cut(v.box((-2.78, 2.78), (1.36, 9), (-.86, .82), .05), .03)                                                          # its face, let in
    v.add(v.plate([(-.72, .98), (.72, .98), (.42, .34), (.30, -.34), (-.30, -.34), (-.42, .34)], .22, .05, y=1.34), .04)
    v.add(v.rody(0, .36, .50, 1.2, 1.66, .05), .03), v.cut(v.rody(0, .36, .36, 1.42, 9), .03)
    v.cut(v.box((1.12, 2.56), (1.26, 9), (.02, .74), .05), .02)                                                            # a hole for the screen
    for z in (-.26, -.46, -.66):
        v.cut(v.capsule((1.25, 1.42, z), (2.35, 1.42, z), .065), .02)
    v.add(v.rody(0, -.62, .20, 1.3, 1.52, .04), .02), v.add(v.box((-.045, .045), (1.4, 1.74), (-.80, -.44), .02))
    for x in (-2.66, 2.66):
        for z in (-.90, .86):
            v.add(v.egg((x, 1.44, z), (.10, .07, .10)), .01)
    v.add(v.rodx(1.0, .36, .36, 3.0, 3.42, .06), .03), v.cut(v.rodx(1.0, .36, .24, 3.15, 9), .03)                            # where the beam comes out, ahead
    return v.mesh()


def trip_keys(vox=.028):
    v = Clay((-2.75, -.85), (1.2, 1.72), (-.92, .88), vox)
    for i in range(3):
        for j in range(4):
            x, z = -2.42 + .58 * i, .62 - .43 * j
            v.add(v.box((x - .20, x + .20), (1.25, 1.55), (z - .145, z + .145), .055))
    return v.mesh()


def trip_eye():
    return join([at(_ball((0, 0, 0), .34, 16), (0, 1.36, .36)), at(_ball((0, 0, 0), .225, 14), (3.18, 1.0, .36))])


def trip_screen(vox=.024):
    v = Vol((1.1, 2.6), (1.2, 1.42), (0, .8), vox)
    v.add(v.box((1.18, 2.50), (1.24, 1.32), (.08, .68), .02))
    for k, h in enumerate((.16, .30, .12, .40, .24, .34, .10)):
        v.add(v.box((1.30 + .16 * k, 1.40 + .16 * k), (1.30, 1.37), (.14, .14 + h), .0))
    return v.mesh()


def tube_gun(vox=.044):
    """A drainpipe with a trigger: it throws a pipe bomb, end on. The bomb is in it."""
    v = Clay((-4.9, 3.6), (-1.95, 1.95), (-4.3, .05), vox)
    zc = -2.05
    v.add(v.rodx(0, zc, 1.50, -4.3, 3.2, .10))
    for x0, x1, q in ((2.75, 3.35, 1.70), (-4.5, -3.85, 1.72), (-1.0, -.55, 1.62), (1.15, 1.6, 1.62)):
        v.add(v.rodx(0, zc, q, x0, x1, .10), .03)
    v.cut(v.rodx(0, zc, 1.26, -3.4, 9), .05), v.cut(v.rodx(0, zc, .40, -9, 0), .04)
    for a, b in ((-.30, .90), (1.85, 2.55), (-3.1, -1.25)):                                                               # windows: see what is in it
        v.cut(v.box((a, b), (.6, 9), (zc - .45, zc + .45), .18), .06)
    v.add(v.box((-3.2, 2.2), (-.72, .72), (-.95, 0), .12), .10)
    v.cut(v.rodx(0, zc, 1.26, -3.4, 9), .02)
    for x in np.linspace(-2.7, 1.7, 4):
        v.add(v.rody(x, -.36, .17, -.92, .92, .05), .02)
    v.add(v.box((-3.9, -3.1), (-.42, .42), (zc - 1.95, zc - 1.35), .10), .10)
    v.add(v.worm(C3((-3.75, 0, zc - 1.75), (-3.2, 0, zc - 2.05), (-2.6, 0, zc - 1.95), (-2.35, 0, zc - 1.45)), .13), .05)
    return v.mesh()


def _load(p):
    return at(p, (.10, 0, -2.05), (0, 0, 180), scale=1.13)


def goggles(vox=.036):
    """Half of his night goggles, on a clamp: two fat tubes that throw green light. goggles_glass."""
    v = Clay((-2.3, 3.0), (-.1, 3.3), (-1.75, 1.75), vox)
    v.add(v.box((-1.35, 1.05), (0, .55), (-.75, .75), .12))
    v.add(v.box((-.9, .6), (.45, 1.25), (-.36, .36), .10), .10)
    y = 2.05
    for z in (.82, -.82):
        v.add(v.rodx(y, z, .66, -1.7, 1.6, .10), .10), v.add(v.rodx(y, z, .80, 1.25, 2.75, .08), .06)
        v.add(v.rodx(y, z, .74, -1.95, -1.25, .10), .03)
        for k in range(16):
            a = TAU * k / 16
            v.cut(v.capsule((1.55, y + .83 * math.sin(a), z + .83 * math.cos(a)), (2.35, y + .83 * math.sin(a), z + .83 * math.cos(a)), .065), .02)
        v.cut(v.rodx(y, z, .60, 2.25, 9), .04), v.cut(v.rodx(y, z, .50, -9, -1.75), .04)
    v.add(v.box((-1.0, 1.0), (1.55, 2.55), (-.45, .45), .14), .14)
    v.add(v.rody(-.1, 0, .30, 2.4, 2.95, .06), .04)
    v.add(v.worm(C3((-1.0, 2.6, .0), (-1.6, 2.95, .1), (-1.9, 2.4, .1), (-1.7, 1.6, 0), (-1.0, .9, 0)), .12), .05)
    return v.mesh()


def goggles_glass():
    out = []
    for z in (.82, -.82):
        out.append(turned([(2.20, 0), (2.20, .585), (2.34, .585), (2.44, .42), (2.49, .22), (2.50, 0)], at=(0, 2.05, z), n=40))
        out.append(turned([(-1.80, 0), (-1.84, .30), (-1.80, .48), (-1.70, .48), (-1.70, 0)], at=(0, 2.05, z), n=32))
    return join(out)


def _kick(p):
    return at(p, (3.4, 0, -3.95), (0, 8, 0), scale=.80)


def boot_iron(vox=.044):
    """What holds a boot under a gun: a scrap of angle iron and two bolts a side through its collar."""
    v = Clay((-1.6, 4.0), (-1.6, 1.6), (-2.2, .05), vox)
    v.add(v.box((-1.3, 3.6), (-.70, .70), (-.62, 0), .10))
    for s in (1, -1):
        v.add(v.box((.75, 3.45), sorted((s * .92, s * 1.22)), (-2.0, -.25), .08), .06)
        v.add(v.box((.75, 3.45), sorted((s * .55, s * 1.10)), (-.55, -.18), .08), .06)
        for x in (1.25, 2.95):
            v.add(v.rody(x, -1.45, .27, *sorted((s * 1.15, s * 1.45)), .05), .02)
            v.cut(v.box((x - .30, x + .30), sorted((s * 1.38, s * 9)), (-1.49, -1.41)))
    for x in (-.9, .1):
        v.add(v.rody(x, -.32, .20, -.90, .90, .05), .02)
    return v.mesh()


def _dangle(p):
    return at(p, (0, 0, -2.90), (0, 0, 180), scale=.62)                                                # looking out to the left, where they are seen


def bead_chain():
    """A bath plug's chain: beads on a wire, a ring at the top, the bottom of it round the bridge of the glasses."""
    P = C3((0, 0, -.55), (.10, .04, -.95), (-.02, -.03, -1.55), (.02, .40, -2.15), (0, .96, -2.62))
    out = [tube(_loop(.28, (0, 0, -.28), 'y', 30), .055, 10, close=True), tube(P, .030, 6)]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for q in np.arange(0, L[-1], .185):
        out.append(at(_ball((0, 0, 0), .085, 10), tuple(np.interp(q, L, P[:, k]) for k in range(3))))
    return join(out + [tube(_loop(.24, (0, .96, -2.74), 'x', 24), .045, 8, close=True)])


# name: (its solid, its material on the sheet, blood on it: none here, that is Blood's)
SHEET = dict(pig=(pig, 'pig', 0), trooper=(trooper, 'lizard', 0), octa=(octa, 'brain', 0), slimer_mouth=(slimer_mouth, 'slime', 0), egg=(egg, 'egg_shell', 0), badge=(badge, 'duke_black', 0),
             shrink_core=(shrink_core, 'shrink_crystal', 0), dish=(dish, 'dish_white', 0), tri_barrel=(lambda: at(tri_barrel(), turn=(0, 0, -48)), 'duke_black', 0), rocket_nest=(lambda: at(rocket_nest(), turn=(0, 0, -62)), 'alien_mauve', 0), beacon=(beacon, 'lamp_red', 0), gauge=(gauge, 'duke_black', 0),
             pipe_bomb=(pipe_bomb, 'tube_steel', 0), ice_star=(ice_star, 'frost', 0), boot=(boot, 'boot_leather', 0), shades=(shades, 'rubber', 0))
WITH = dict(pig=[('pig_tusks', pig_tusks, 'fang'), ('pig_eyes', pig_eyes, 'eye_red'), ('pig_brush', pig_brush, 'rubber')], trooper=[('trooper_teeth', trooper_teeth, 'fang'), ('trooper_eyes', trooper_eyes, 'lamp_amber'), ('trooper_slits', trooper_slits, 'shades_glass')],
            octa=[('octa_eyes', octa_eyes, 'eye_red'), ('octa_teeth', octa_teeth, 'fang')], slimer_mouth=[('slimer_teeth', slimer_teeth, 'fang')], egg=[('egg_core', egg_core, 'egg_fire')], badge=[('badge_blades', badge_blades, 'freezer_yellow')],
            shrink_core=[('core_cage', core_cage, 'alien_mauve'), ('cage_lamps', cage_lamps, 'lamp_amber')], dish=[('dish_arm', dish_arm, 'alien_mauve')], beacon=[('beacon_base', beacon_base, 'freezer_yellow')],
            gauge=[('gauge_card', gauge_card, 'dish_white'), ('gauge_marks', gauge_marks, 'shades_glass'), ('gauge_needle', gauge_needle, 'eye_red')], pipe_bomb=[('pipe_caps', pipe_caps, 'rubber'), ('pipe_rings', pipe_rings, 'hazard'), ('pipe_plate', pipe_plate, 'dish_white'), ('pipe_words', pipe_words, 'eye_red')],
            boot=[('boot_sole', boot_sole, 'rubber'), ('boot_laces', boot_laces, 'denim')], shades=[('shades_lens', shades_lens, 'shades_glass')])
_on = lambda put, f: (lambda: put(f()))
ATTACH = dict(
    can=dict(tag='Soda Can', place='muzzle', size=2, does=dict(quiet=.65, long=8.7, spread=1.05), parts=[('can', can, 'soda', 0), ('tape', can_tape, 'dish_white', 0)]),
    scanner=dict(tag='Map Scanner Sight', place='top', size=2, does=dict(sight=(-.62, 0, 2.55)), glass=dict(at=(0, 0, 2.55), half=1.42, tall=1.40, colour=(255, 40, 20)), parts=[('frame', scanner, 'burner_olive', 0), ('bars', scanner_bars, 'lamp_red', 0)]),
    trip=dict(tag='Trip Laser', place='side', size=2, does=dict(laser=1), parts=[('box', trip, 'duke_black', 0), ('keys', trip_keys, 'dish_white', 0), ('eye', trip_eye, 'lamp_red', 0), ('screen', trip_screen, 'lamp_green', 0)]),
    goggles=dict(tag='Night Goggles', place='side', size=1, does=dict(light=1), parts=[('tubes', goggles, 'duke_black', 0), ('glass', goggles_glass, 'lamp_green', 0)]),
    tube_gun=dict(tag='Pipe Bomb Tube', place='under', size=3, does=dict(fires='ThrownPipebomb', ammo='PipebombAmmo', use=1, wait=35), parts=[('tube', tube_gun, 'alien_mauve', 0), ('bomb', _on(_load, pipe_bomb), 'tube_steel', 0), ('caps', _on(_load, pipe_caps), 'rubber', 0), ('rings', _on(_load, pipe_rings), 'hazard', 0), ('plate', _on(_load, pipe_plate), 'dish_white', 0), ('words', _on(_load, pipe_words), 'eye_red', 0)]),
    boot=dict(tag='The Boot', place='under', size=3, does=dict(blade=50), parts=[('boot', _on(_kick, boot), 'boot_leather', 0), ('sole', _on(_kick, boot_sole), 'rubber', 0), ('laces', _on(_kick, boot_laces), 'denim', 0), ('iron', boot_iron, 'tube_steel', 0)]),
    shades=dict(tag='Dark Glasses', place='charm', size=1, does={}, parts=[('frame', _on(_dangle, shades), 'rubber', 0), ('glass', _on(_dangle, shades_lens), 'shades_glass', 0), ('chain', bead_chain, 'tube_steel', 0)]))
