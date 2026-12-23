"""HacX's own fittings, sculpted: what bites, folds, plugs in and glows on its guns. Only this mod's. In cm.
A thing with a barrel's way to it lies along x (ahead is +x); the rest face -y, up +z. Middle at 0.

    from forge2.forged.mods.hacx import parts as P
    P.jaws()  P.prongs() ...                each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)"""
import math

import numpy as np

from ...kit.bin import _tube, at, ring, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
ON = lambda n, r, t=0.0: [(r * math.cos(2 * math.pi * k / n + t), r * math.sin(2 * math.pi * k / n + t)) for k in range(n)]


def _brick(xr, yr, zr, e=.03, vox=.020):
    v = Vol((xr[0] - .05, xr[1] + .05), (yr[0] - .05, yr[1] + .05), (zr[0] - .05, zr[1] + .05), vox)
    return v.add(v.box(xr, yr, zr, e)).mesh()


def _bead(c, r, n=20):
    return turned([(c[0] - r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=(0, c[1], c[2]), n=n * 2)


def _hexx(v, r, x0, x1, e=.05, n=6, turn=0.0, y=0.0, z=0.0):
    """An n-sided bar along x, r from its middle to its flats."""
    Y, Z = v.Y - np.float32(y), v.Z - np.float32(z)
    d = np.full(np.broadcast_shapes(Y.shape, Z.shape), -9, np.float32)
    for k in range(n):
        a = 2 * math.pi * k / n + math.radians(turn)
        d = np.maximum(d, Y * math.sin(a) + Z * math.cos(a))
    return v.meet(np.broadcast_to(np.float32(r) - d, v.F.shape), np.minimum(v.X - np.float32(x0), np.float32(x1) - v.X), e)


def _shoulder(P, c):
    """Every corner of an outline cut off, c long."""
    P, out = [np.asarray(p, float) for p in P], []
    for k, p in enumerate(P):
        for q in (P[k - 1], P[(k + 1) % len(P)]):
            d = q - p
            out.append(p + d / np.linalg.norm(d) * min(c, np.linalg.norm(d) * .4))
    return out


# ================================================================ what bites
def prongs(vox=.024):
    """The reznator's teeth: two hooked blades of mapped steel, bolted in insulators (prong_seat), a spark standing between them (spark)."""
    out = []
    for y in (.62, -.62):
        v = Vol((-2.7, 3.2), (-.28, .28), (-1.25, 1.15), vox)
        P = spline([(-2.5, .62), (-.6, .78), (1.2, .55), (2.4, -.15), (3.05, -1.05), (1.9, -.62), (1.1, -.55), (.4, -.62), (-1.0, -.62), (-2.5, -.62)], 8, closed=True)
        d = v.side(P)
        v.add(v.plate(d, np.minimum(.16, .015 + d * .55), .015))
        for x, z, r in ((.15, -.62, .16), (.62, -.62, .13), (1.02, -.62, .11)):
            v.cut(v.rody(x, z, r, -1, 1), .015)
        v.cut(v.box((-1.0, .5), (-1, 1), (.10, .22)), .03)
        out.append(at(v.mesh(), (0, y, 0), mirror=False))
    return join(out)


def prong_seat(vox=.028):
    v = Vol((-3.5, -.8), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(v.box((-3.4, -2.2), (-1.25, 1.25), (-1.2, 1.2), .22))
    for y in (.62, -.62):
        for k in range(3):
            v.add(v.box((-2.35 + k * .36, -2.13 + k * .36), (y - .44 + .04 * k, y + .44 - .04 * k), (-.95 + .05 * k, .95 - .05 * k), .08), .03)
        v.add(v.box((-2.4, -1.2), (y - .30, y + .30), (-.74, .74), .06))
        for z in (.42, -.36):
            v.cut(v.rody(-1.55, z, .10, -9, 9), .02)
    v.cut(v.box((-9, -3.0), (-.8, .8), (-.7, .7), .1), .04)
    return v.mesh()


def spark(seed=4):
    rng, out = np.random.default_rng(seed), []
    for x, z, w in ((1.9, .05, .055), (2.75, -.72, .045), (1.15, .38, .035)):
        n = 13
        t = np.linspace(-1, 1, n)
        P = np.c_[x + rng.uniform(-.16, .16, n) * (1 - t ** 4) * 1.3, .60 * t, z + rng.uniform(-.20, .20, n) * (1 - t ** 4)]
        out.append(tube(P, w * (1 - .35 * np.abs(np.sin(t * 9))), 7))
    return join(out)


def tanto(vox=.022):
    """The bayonet off the uzi: a square-shouldered blade, a groove, holes to make it light, a clamp that goes round the barrel (tanto_clamp)."""
    v = Vol((-1.6, 6.4), (-.22, .22), (-.85, .85), vox)
    P = [(-1.4, .52), (4.9, .52), (6.2, .02), (5.1, -.55), (.6, -.55), (.35, -.38), (-1.4, -.38)]
    d = v.side(P)
    low = v.map(lambda x, z: np.minimum(z + .55, 9) * .30 + .01)
    tip = v.map(lambda x, z: (6.2 - x) * .13 + .012)
    h = np.minimum(np.minimum(.13, d * .9 + .012), np.where(v.map(lambda x, z: x) > .45, np.minimum(low, tip), .13))
    v.add(v.plate(d, h.astype(np.float32), .006))
    for s in (1, -1):
        v.cut(v.capsule((.4, s * .165, .22), (4.3, s * .165, .22), .085), .015)
    for x in (.9, 1.7, 2.5):
        v.cut(v.capsule((x, -1, -.10), (x, 1, -.10), .13), .015)
    for x in (-1.0, -.35):
        v.cut(v.rody(x, .06, .11, -9, 9), .01)
    return v.mesh()


def tanto_clamp(vox=.026):
    v = Vol((-1.7, .5), (-.75, .75), (-.65, 2.15), vox)
    v.add(v.box((-1.5, .20), (-.34, .34), (-.50, .70), .08))
    for x in (-1.2, -.15):
        v.add(v.rodx(0, 1.38, .70, x - .20, x + .20, .05)).add(v.box((x - .20, x + .20), (-.30, .30), (.4, 1.0), .05), .06).add(v.box((x - .16, x + .16), (.42, .74), (1.24, 1.52), .04))
        v.cut(v.rody(x, 1.38, .06, .7, 9))
    v.cut(v.rodx(0, 1.38, .46, -9, 9), .03).cut(v.box((-9, 9), (-.135, .135), (-9, .54)), .01)
    for x in (-1.0, -.35):
        v.add(v.rody(x, .06, .16, -.42, .42, .04)).cut(v.box((x - .11, x + .11), (-9, -.37), (.035, .085)), .008)
    return v.mesh()


def jaws(gape=7.0, vox=.030):
    """The nuker's muzzle: an upper and a lower jaw in enamel, open a little on a rack of teeth (jaw_rack) with the bore between. gape: degrees each."""
    out = []
    for s in (1, -1):
        v = Vol((-2.6, 2.7), (-1.45, 1.45), (-.1, 1.75), vox)
        P = _shoulder([(-2.4, .28), (2.45, .28), (2.45, .75), (1.5, 1.45), (-1.3, 1.60), (-2.4, 1.05)], .16)
        half = v.map(lambda x, z: np.interp(x, [-2.4, -1.4, 1.2, 2.5], [1.0, 1.32, 1.22, .86]) - .42 * np.clip(z - .85, 0, 9))
        v.add(v.plate(P, half, .10))
        v.cut(v.rodx(0, .10, .60, -9, 9), .04).cut(v.box((-1.9, 1.7), (-.92, .92), (-1, .52), .05), .03)
        v.cut(v.box((-1.15, .25), (-9, -1.12), (.62, .96), .04), .03).cut(v.box((-1.15, .25), (1.12, 9), (.62, .96), .04), .03)
        for k in range(3):
            for q in (1, -1):
                v.cut(v.capsule((.75 + .34 * k, q * 1.3, .55), (1.05 + .34 * k, q * 1.15, 1.05), .055), .015)
        v.cut(v.box((-1.6, 1.0), (-.10, .10), (1.42, 9)), .03)
        for x in (-1.9, .9):
            v.cut(v.rody(x, .62, .10, -9, -.95), .015).cut(v.rody(x, .62, .10, .95, 9), .015)
        p, f, b = v.mesh()
        a = math.radians(gape)
        q = np.c_[(p[:, 0] + 2.4) * math.cos(a) - (p[:, 2]) * math.sin(a) - 2.4, p[:, 1], (p[:, 0] + 2.4) * math.sin(a) + p[:, 2] * math.cos(a)].astype(np.float32)
        out.append((q, f, b) if s > 0 else (q * np.float32((1, 1, -1)), f[:, ::-1], b))
    return join(out)


def jaw_rack(vox=.026):
    """What they shut on: a steel heart with the bore through it, teeth down both sides, a hinge at the back."""
    v = Vol((-3.3, 1.9), (-1.35, 1.35), (-.95, .95), vox)
    v.add(v.rodx(0, 0, .58, -2.9, 1.7, .05)).add(v.rody(-2.4, 0, .62, -1.25, 1.25, .08)).cut(v.rody(-2.4, 0, .22, -9, -1.05), .03)
    for s in (1, -1):
        v.add(v.box((-1.7, 1.45), sorted((s * .50, s * .80)), (-.16, .16), .04))
        for x in np.arange(-1.55, 1.4, .30):
            v.add(v.plate([(x - .10, -.34), (x + .10, -.22), (x + .10, .34), (x - .10, .22)], .16, .03, y=s * .72))
    for k in range(6):
        v.cut(_tube(v, .50, 9, -1.55 + k * .5 - .05, -1.55 + k * .5 + .05), .02)
    v.cut(v.rodx(0, 0, .36, -9, 9), .04)
    return v.mesh()


# ================================================================ what goes on a barrel
def longtube(long=9.5, r=.95, bore=.36, vox=.026):
    """The x-pistol's silencer: long, plain, its mouth cut in six blunt teeth, wrench flats and a threaded neck behind. x = 0 is the back."""
    v = Vol((-.1, long + .1), (-r - .1, r + .1), (-r - .1, r + .1), vox)
    v.add(v.rodx(0, 0, r * .60, 0, 1.0, .04)).add(v.rodx(0, 0, r, .75, long, .09))
    for x in np.arange(.10, .70, .13):
        v.cut(_tube(v, r * .54, 9, x, x + .055), .01)
    for k in range(3):
        a = 2 * math.pi * k / 3
        d = v.Y * math.sin(a) + v.Z * math.cos(a)
        v.cut(v.meet(np.broadcast_to(np.abs(d) - r * .88, v.F.shape), np.broadcast_to(np.minimum(v.X - 1.0, 1.75 - v.X), v.F.shape)), .02)
    for x in (2.05, long - 1.05):
        v.cut(_tube(v, r - .05, 9, x - .05, x + .05), .015)
    for k in range(6):
        a = 2 * math.pi * k / 6
        t = v.Y * math.cos(a) - v.Z * math.sin(a)
        o = v.Y * math.sin(a) + v.Z * math.cos(a)
        v.cut(np.broadcast_to(np.minimum(np.minimum(.17 - np.abs(t), o), v.X - np.float32(long - .42)), v.F.shape), .03)
    v.cut(v.rodx(0, 0, lambda x: np.interp(x, [0, long - .8, long - .45, long], [bore, bore, r * .62, r * .70]), -1, long + 1), .03)
    return v.mesh()


def cold_shroud(long=8.0, vox=.030):
    """The cryogun's fore-end: an eight-sided laminate shell in two halves, slots through it, the black tube seen inside (shroud_core)."""
    L = long / 2
    v = Vol((-L - .1, L + .1), (-1.5, 1.5), (-1.5, 1.5), vox)
    v.add(_hexx(v, 1.28, -L, L, .10, 8, 22.5))
    v.cut(v.box((-L + .5, L - .5), (-9, 9), (-.10, .10)), .03).cut(_hexx(v, 1.02, -L + .35, L - .35, .05, 8, 22.5), .03)
    for s in (1, -1):
        for k in range(4):
            x = -L + 1.35 + k * (long - 2.7) / 3
            for z in (.62, -.62):
                P = [(x - .62, z - .20), (x + .42, z - .20), (x + .62, z + .20), (x - .42, z + .20)]
                v.cut(v.meet(v.plate(P, 9, 0), np.broadcast_to(s * v.Y - .4, v.F.shape)), .035)
        v.cut(v.box((-L + .9, L - 1.9), (-.16, .16), sorted((s * 1.18, s * 9)), .05), .02)
        for x in (-L + .28, L - .28):
            v.cut(v.rody(x, .42, .09, *sorted((s * 1.2, s * 9))), .015).cut(v.rody(x, -.42, .09, *sorted((s * 1.2, s * 9))), .015)
    v.cut(v.rodx(0, 0, .72, -9, 9), .05)
    return v.mesh()


def shroud_core(long=8.0, vox=.026):
    L = long / 2 + .35
    v = Vol((-L - .1, L + .1), (-.75, .75), (-.75, .75), vox)
    v.add(v.rodx(0, 0, .56, -L, L, .05))
    for x in np.arange(-L + .9, L - .8, .46):
        v.add(v.rodx(0, 0, .69, x - .10, x + .10, .03))
    return v.cut(v.rodx(0, 0, .34, -9, 9), .04).mesh()


def cage(vox=.024):
    """The working end of the anti-gun: three long claws and two collars round a rod of stopped fire (core_rod)."""
    v = Vol((-3.6, 3.7), (-1.05, 1.05), (-1.05, 1.05), vox)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [-3.5, -2.9, -2.4, -1.7, -1.3], [.62, .62, .80, .84, .74]), -3.5, -1.3, .06)).add(v.rodx(0, 0, .72, 1.0, 1.35, .06))
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        f = lambda x, r: (x, r * c, r * s)
        for P, w in (([f(-1.9, .72), f(-.6, .88), f(1.2, .80), f(2.6, .74), f(3.35, .40)], (.20, .19, .17, .13, .04)),):
            q = spline(np.array(P), 8)
            W = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, 5), w)
            for p, e, u, t in zip(q, q[1:], W, W[1:]):
                v.add(v.capsule(p, e, (u + t) / 2))
        v.cut(v.capsule(f(-3.2, .74), f(-2.2, .92), .09), .03)
    for x in (-3.1, -2.75):
        v.cut(_tube(v, .56, 9, x - .04, x + .04), .015)
    v.cut(v.rodx(0, 0, .44, -1.6, 9), .03).cut(v.rodx(0, 0, .30, -9, -2.9), .03)
    return v.mesh()


def core_rod():
    v, f, b = turned([(-1.62, 0), (-1.62, .40), (1.9, .40), (2.5, .33), (2.85, .16), (2.92, 0)], n=48)
    return v, f, b


# ================================================================ what is plugged in
def coil_cord():
    """The tazer's cord: wound tight, hanging in a bow between two plugs (cord_plugs)."""
    a = np.linspace(0, math.pi, 200)
    c = np.c_[-2.0 * np.cos(a), 0 * a, .9 - 2.3 * np.sin(a)]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    q = np.linspace(0, s[-1], 1500)
    P = np.c_[np.interp(q, s, c[:, 0]), 0 * q, np.interp(q, s, c[:, 2])]
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.c_[-T[:, 2], 0 * q, T[:, 0]]
    turns = 24
    e = np.clip(np.minimum(q, s[-1] - q) / .35, 0, 1)
    th = q / s[-1] * turns * 2 * math.pi
    return tube(P + N * (.36 * e * np.cos(th))[:, None] + np.array([0, 1, 0]) * (.36 * e * np.sin(th))[:, None], .098, 8)


def cord_plugs(vox=.022):
    out = []
    for s in (1, -1):
        v = Vol((-.55, .55), (-.50, .50), (-.2, 1.75), vox)
        for k in range(4):
            v.add(v.box((-.22 - .03 * k, .22 + .03 * k), (-.20 - .03 * k, .20 + .03 * k), (-.1 + k * .17, .02 + k * .17), .04)).add(v.box((-.15, .15), (-.15, .15), (-.1, .7)))
        v.add(v.box((-.45, .45), (-.36, .36), (.62, 1.38), .09))
        for z in (.82, .96, 1.10):
            v.cut(v.box((-.30, .30), (-9, -.32), (z - .03, z + .03)), .01)
        v.add(v.box((-.32, .32), (-.24, .24), (1.3, 1.62), .03)).cut(v.box((-.24, .24), (-.16, .16), (1.45, 9)), .02)
        for x in (-.12, .0, .12):
            v.add(v.box((x - .03, x + .03), (-.10, .10), (1.4, 1.6), .01))
        out.append(at(v.mesh(), (s * 2.0, 0, .85)))
    return join(out)


def port(vox=.024):
    """A socket in somebody's skull, or in a gun: a six-sided flange, a bayonet ring, nine pins down a well (port_pins)."""
    v = Vol((-1.9, 1.9), (-.95, .45), (-1.75, 1.75), vox)
    v.add(v.plate(K.H6((0, 0), 1.75), .20, .07)).add(v.rody(0, 0, 1.16, -.80, 0, .07), .05).cut(v.rody(0, 0, .86, -9, .02), .04)
    for x, z in ON(6, 1.45, math.pi / 6):
        v.add(v.rody(x, z, .15, -.30, 0, .03)).cut(v.rody(x, z, .075, -9, -.24), .01)
    for k in range(3):
        a = 2 * math.pi * k / 3 + .4
        for t in np.linspace(0, .55, 9):
            x, z = 1.16 * math.cos(a + t), 1.16 * math.sin(a + t)
            v.cut(v.capsule((x, -.42 - (.12 if t < .5 else .0), z), (x, -.40, z), .075), .01)
        v.cut(v.capsule((1.17 * math.cos(a), -.95, 1.17 * math.sin(a)), (1.17 * math.cos(a), -.40, 1.17 * math.sin(a)), .075), .01)
    v.add(v.box((-.09, .09), (-.62, .1), (.68, .90), .03))
    return v.mesh()


def port_pins():
    out = []
    for x, z in [(0, 0)] + ON(8, .54, math.pi / 8):
        a = turned([(0, 0), (0, .085), (.42, .085), (.50, .045), (.52, 0)], n=18)
        out.append(at(at(a, turn=(0, 0, -90)), (x, .02, z)))
    return join(out)


def bank(n=5, vox=.026):
    """A row of capacitors on a rack, straps over their heads, wired one to the next (bank_cans, bank_wire)."""
    L = n * .92
    v = Vol((-L / 2 - .3, L / 2 + .3), (-.80, .75), (-1.6, 1.45), vox)
    v.add(v.box((-L / 2 - .15, L / 2 + .15), (-.62, .62), (-1.45, -1.05), .08)).add(v.box((-L / 2 - .15, L / 2 + .15), (.42, .62), (-1.2, .8), .05))
    v.add(v.box((-L / 2 - .15, L / 2 + .15), (-.56, .62), (-.05, .12), .04))
    for k in range(n):
        x = -L / 2 + .46 + k * .92
        v.cut(v.meet(np.broadcast_to(.44 - np.hypot(v.X - np.float32(x), v.Y + .02), v.F.shape), np.broadcast_to(v.Z + 1.2, v.F.shape)), .02)
        v.cut(v.box((x - .22, x + .22), (-9, -.55), (-1.33, -1.17)), .015)
    for x in (-L / 2 + .0, L / 2 - .0):
        v.cut(v.rody(x, .55, .09, -9, 9), .01)
    return v.mesh()


def bank_cans(n=5):
    L, out = n * .92, []
    for k in range(n):
        a = turned([(-1.18, 0), (-1.18, .38), (-1.12, .415), (.78, .415), (.84, .37), (.90, .37), (.96, .415), (1.08, .415), (1.14, .36), (1.12, .30), (1.12, 0)], n=36)
        out.append(at(at(a, turn=(0, -90, 0)), (-L / 2 + .46 + k * .92, -.02, 0)))
    return join(out)


def bank_wire(n=5):
    L, out = n * .92, []
    X = [-L / 2 + .46 + k * .92 for k in range(n)]
    for k, x in enumerate(X):
        for s in (1, -1):
            out.append(_brick((x + s * .17 - .05, x + s * .17 + .05), (-.09, .05), (1.08, 1.27), .02, .018))
        if k < n - 1:
            out.append(tube(C3((x + .17, -.02, 1.24), (x + .30, -.05, 1.46), (X[k + 1] - .30, -.05, 1.46), (X[k + 1] - .17, -.02, 1.24)), .050, 8))
    out.append(tube(C3((X[0] - .17, -.02, 1.24), (X[0] - .45, -.05, 1.42), (X[0] - .62, .1, .9), (X[0] - .60, .3, -.4), (X[0] - .58, .3, -1.2)), .06, 8))
    return join(out)


# ================================================================ what they shoot, and what shows it
def nuke_can(vox=.026):
    """The nuker's round: a drum with chamfered ends, two windows on what is inside (can_fire), a cage round it, a handle on one end."""
    v = Vol((-2.4, 2.4), (-1.5, 1.5), (-1.5, 1.5), vox)
    v.add(_hexx(v, 1.22, -1.75, 1.75, .30, 8, 22.5)).cut(v.rodx(0, 0, .86, -.95, .95), .02)
    for s in (1, -1):
        v.add(_hexx(v, 1.34, *sorted((s * 1.02, s * 1.42)), .08, 8, 22.5)).add(v.rodx(0, 0, .62, *sorted((s * 1.6, s * 2.05)), .07))
        for k in range(8):
            a = 2 * math.pi * (k + .5) / 8 + math.radians(22.5)
            v.cut(v.capsule((s * 1.22, 1.44 * math.sin(a), 1.44 * math.cos(a)), (s * 1.22, 1.2 * math.sin(a), 1.2 * math.cos(a)), .09), .015)
    for k in range(8):                                                                                  # windows on six of its flats, a plate on the front one
        a = 2 * math.pi * k / 8 + math.radians(22.5)
        t, o = v.Y * math.cos(a) - v.Z * math.sin(a), v.Y * math.sin(a) + v.Z * math.cos(a)
        if k in (5, 6):
            continue
        v.cut(v.meet(np.broadcast_to(.34 - np.abs(t), v.F.shape), np.broadcast_to(np.minimum(np.minimum(o - .5, v.X + .74), .74 - v.X), v.F.shape), .10), .03)
    v.add(v.box((-.72, .72), (-1.36, -1.0), (-.62, .62), .06), .02).cut(v.box((-.60, .60), (-9, -1.30), (-.50, .50), .03), .015)
    v.cut(v.box((-9, -1.85), (-.09, .09), (-.4, .4)), .02).cut(v.box((1.85, 9), (-.09, .09), (-.4, .4)), .02)
    return v.mesh()


def can_fire():
    return turned([(-.93, 0), (-.93, .82), (.93, .82), (.93, 0)], n=48)


def can_mark(vox=.018):
    b = Board((-.62, .62), (-.52, .52), 160)
    K.trefoil(b, (0, 0), .46)
    m = b.inlay.copy()
    b.inlay[:] = 0
    v = Vol((-.65, .65), (-1.40, -1.25), (-.55, .55), vox)
    from scipy import ndimage as nd
    d = nd.distance_transform_edt(m > .5) - nd.distance_transform_edt(m <= .5)
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    H = nd.map_coordinates(d / b.k, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1).astype(np.float32)
    v.add(v.meet(np.broadcast_to(H[:, None, :], v.F.shape), np.broadcast_to(np.minimum(v.Y + 1.345, -1.285 - v.Y), v.F.shape), .01))
    return v.mesh()


def quarrel():
    """The 'zooka's bolt: a black shaft with collars."""
    return turned([(-4.3, 0), (-4.3, .14), (-4.15, .19), (-3.9, .19), (-3.85, .13), (1.6, .13), (1.62, .24), (1.8, .24), (1.82, .16), (2.1, .16), (2.12, .26), (2.3, .26), (2.3, 0)], n=36)


def quarrel_head(vox=.024):
    """Its head, a facetted green drop in eight petals; and three vanes, light showing through."""
    v = Vol((2.1, 4.75), (-.85, .85), (-.85, .85), vox)
    r = lambda x: np.interp(x, [2.2, 2.45, 2.75, 3.6, 4.6], [.30, .42, .74, .60, .06])
    d = None
    for k in range(8):
        a = 2 * math.pi * k / 8
        q = v.Y * math.sin(a) + v.Z * math.cos(a)
        d = q if d is None else np.maximum(d, q)
    v.add(np.broadcast_to(np.minimum((r(v.x)[:, None, None] - d) * .9, np.minimum(v.X - 2.2, 4.62 - v.X)).astype(np.float32), v.F.shape))
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8
        c, s = math.sin(a), math.cos(a)
        v.cut(v.capsule((2.55, .80 * c, .80 * s), (3.5, .70 * c, .70 * s), .055), .02)
    out = [v.mesh()]
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        w = Vol((-4.2, -2.0), (-.08, .08), (.0, 1.05), .020)
        w.add(w.plate(spline([(-4.05, .12), (-4.1, .62), (-3.8, .92), (-3.2, .80), (-2.4, .30), (-2.1, .12)], 8).tolist(), .040, .02))
        for z in (.36, .56):
            w.cut(w.box((-3.75, -3.1 + .2 * (z < .5)), (-1, 1), (z - .035, z + .035)), .01)
        out.append(at(w.mesh(), turn=(math.degrees(a) - 90, 0, 0)))
    return join(out)


_lean = lambda p: at(p, turn=(30, 0, 0))                    # stood so that its keys are seen


def deck(vox=.026):
    """What they came in with: a folding computer the size of a hand, thick, scuffed, screen up (deck_screen), keys (deck_keys), a cord out of its back."""
    v = Vol((-2.3, 2.3), (-2.2, 1.3), (-1.6, 2.3), vox)
    v.add(v.box((-2.1, 2.1), (-2.05, .55), (-1.35, -.72), .12))
    v.cut(v.box((-1.85, 1.85), (-1.85, -.35), (-.80, 9), .05), .03).cut(v.box((-1.4, 1.4), (-9, -1.98), (-1.12, -.98)), .02)
    c, s = math.cos(math.radians(14)), math.sin(math.radians(14))
    Y, Z = (v.Y - .22) * c + (v.Z + .8) * -s, (v.Y - .22) * s + (v.Z + .8) * c                         # the lid leans back
    lid = lambda xr, yr, zr, e: v.meet(v.meet(np.broadcast_to(np.minimum(v.X - xr[0], xr[1] - v.X), v.F.shape), np.broadcast_to(np.minimum(Y - yr[0], yr[1] - Y), v.F.shape), e), np.broadcast_to(np.minimum(Z - zr[0], zr[1] - Z), v.F.shape), e)
    v.add(lid((-2.1, 2.1), (-.02, .40), (.10, 2.85), .11)).cut(lid((-1.72, 1.72), (-9, .12), (.42, 2.50), .05), .03)
    for x in (-1.5, 1.5):
        v.add(v.rodx(.24, -.72, .24, x - .42, x + .42, .05), .04)
        for q in (-.2, 0, .2):
            v.cut(_tube(v, .19, 9, x + q - .025, x + q + .025, 0, .24, -.72), .01)
    for x in (-2.1, 2.1):
        for zz in (.35, 2.6):
            v.add(lid((x - .13, x + .13), (-.09, .46), (zz - .28, zz + .28), .08), .02)
        v.add(v.box((x - .12, x + .12), (-2.14, -1.55), (-1.42, -.66), .08), .02)
    for x in np.arange(-1.2, 1.3, .24):
        v.cut(lid((x - .05, x + .05), (.32, 9), (1.2, 2.2), .02), .01)
    return _lean(v.mesh())


def deck_screen(vox=.022):
    v = Vol((-1.75, 1.75), (.0, .95), (-.45, 1.85), vox)
    c, s = math.cos(math.radians(14)), math.sin(math.radians(14))
    Y, Z = (v.Y - .22) * c + (v.Z + .8) * -s, (v.Y - .22) * s + (v.Z + .8) * c
    v.add(v.meet(np.broadcast_to(np.minimum(1.70 - np.abs(v.X), np.minimum(Y - .09, .15 - Y)), v.F.shape), np.broadcast_to(np.minimum(Z - .44, 2.48 - Z), v.F.shape), .02))
    return _lean(v.mesh())


def deck_text(seed=11):
    """What is on it: somebody's lines, most of them short, one answer that is not, and a cursor waiting."""
    rng, out = np.random.default_rng(seed), []
    a = math.radians(14)
    for k in range(9):
        zz = 2.30 - k * .205
        x, end = -1.52 + (0, 0, .22, .44, .44, .22, 0, 0, 0)[k], (1.1, .2, .9, 1.3, .1, .6, 1.4, -.5, -1.2)[k]
        while x < end:
            w = min(rng.uniform(.10, .42), end - x + .06)
            c = _brick((x, x + w), (.055, .085), (zz - .055, zz + .055), .008, .016)
            out.append(c)
            x += w + .075
    v, f, b = join(out)
    Y, Z = v[:, 1], v[:, 2]                                   # from the lid's own space to where the lid leans
    v = np.c_[v[:, 0], Y * math.cos(a) + Z * math.sin(a) + .22, -Y * math.sin(a) + Z * math.cos(a) - .8].astype(np.float32)
    return _lean((v, f, b))


def deck_keys(vox=.020):
    v = Vol((-1.9, 1.9), (-1.9, -.3), (-.95, -.55), vox)
    for j, n in enumerate((11, 11, 10, 7)):
        y = -1.68 + (3 - j) * .37
        for k in range(n):
            w = 3.5 / n
            x = -1.75 + (k + .5) * w
            v.add(v.box((x - w / 2 + .035, x + w / 2 - .035), (y - .145, y + .145), (-.90, -.66 + .02 * ((k * 7 + j) % 3 == 0)), .05))
    return _lean(v.mesh())


def watcher_eye(vox=.024):
    """The lens that turns to look at you: a ball in a fork, a hood over it, three ring lights off (eye_lens), a cable in its neck."""
    v = Clay((-1.55, 1.55), (-1.75, 1.45), (-2.05, 1.45), vox)
    v.add(v.egg((0, 0, 0), (1.08, 1.08, 1.08)))
    v.add(v.rody(0, 0, .80, -1.35, 0, .07), .04).cut(v.rody(0, 0, .60, -9, -1.0), .04)
    v.add(v.meet(v.meet(v.rody(0, 0, 1.0, -1.62, -.4, .05), -v.rody(0, 0, .86, -9, 9)), np.broadcast_to(v.Z - .20, v.F.shape), .03))
    for s in (1, -1):
        v.add(v.rodx(0, 0, .52, *sorted((s * 1.02, s * 1.40)), .08)).cut(v.rodx(0, 0, .17, *sorted((s * 1.30, s * 9))), .02)
        v.add(v.box(sorted((s * 1.12, s * 1.38)), (-.40, .40), (-1.55, .0), .08), .05)
    v.add(v.box((-1.38, 1.38), (-.52, .52), (-1.72, -1.38), .10), .04).add(v.box((-.5, .5), (-.5, .5), (-1.95, -1.6), .06))
    for a in (.7, 1.57, 2.44):
        v.cut(np.minimum(np.broadcast_to(.022 - np.abs(v.X * math.cos(a) + v.Y * 0 + v.Z * math.sin(a) - .55), v.F.shape), np.broadcast_to(.055 - np.abs(np.sqrt(v.X ** 2 + v.Y ** 2 + v.Z ** 2) - 1.09), v.F.shape)), .008)
    v.add(v.worm(C3((0, 1.0, .1), (0, 1.32, -.2), (.1, 1.30, -.9), (.1, .8, -1.5)), .15), .04)
    return v.mesh()


def eye_lens():
    a = turned([(-.18 * math.cos(t) - 1.02, .58 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 14)] + [(-.95, .58), (-.95, 0)], n=48)
    return at(a, turn=(0, 0, 90))


def eye_dot():
    t = np.linspace(0, 2 * math.pi, 44, endpoint=False)
    iris = [tube(np.c_[q * np.cos(t), 0 * t - 1.06 - .13 * (q < .3), q * np.sin(t)], w, 8, close=True) for q, w in ((.24, .030), (.42, .018))]
    return join(iris + [_bead((0, -1.20, 0), .075)] + [_bead((x * .70, -1.36, z * .70), .055) for x, z in ON(3, 1.0, -math.pi / 2)])


def wirehead(vox=.030):
    """Somebody who stayed in too long: a bald head, eyes shut under a visor (wire_visor), a jaw in a frame, sockets down the skull with cords in them (wire_cords)."""
    v = Clay((-1.5, 1.5), (-1.75, 1.6), (-2.2, 1.85), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .22, .62), (1.05, 1.28, 1.08))).add(v.egg((0, -.38, .15), (.88, .92, 1.05)), .25)
    v.add(v.egg((0, -.62, -.72), (.60, .62, .62)), .28)                                                # chin
    v.add(w(C3((.04, -1.25, .50), (.40, -1.20, .58), (.78, -.90, .44)), .13), .16)                     # brow
    v.add(v.worm(C3((0, -1.22, .40), (0, -1.40, .02), (0, -1.52, -.20)), [.13] * 7 + [.15] * 8), .12).add(e((.14, -1.32, -.22), (.12, .14, .10)), .08)
    v.cut(e((.09, -1.40, -.31), (.05, .10, .05)), .02)
    v.cut(e((.40, -1.24, .24), (.27, .22, .17)), .12).add(e((.40, -1.02, .22), (.22, .16, .15)), .03)      # eyes, shut
    v.cut(w(C3((.20, -1.19, .17), (.40, -1.215, .12), (.60, -1.10, .17)), .018), .012)
    v.add(w(C3((.46, -.98, -.16), (.76, -.66, -.12), (.88, -.30, .10)), .20), .20)                     # cheekbones
    v.cut(e((.62, -.92, -.50), (.22, .24, .26)), .18)
    v.add(w(C3((.0, -1.24, -.58), (.18, -1.22, -.55), (.36, -1.06, -.62)), .075), .06).add(w(C3((.0, -1.22, -.74), (.16, -1.19, -.75), (.34, -1.05, -.66)), .085), .06)
    v.cut(w(C3((0, -1.33, -.645), (.18, -1.29, -.63), (.38, -1.10, -.64)), .022), .015)
    v.add(v.egg((0, -1.02, -1.08), (.26, .22, .18)), .12)
    v.add(e((1.02, .12, .10), (.13, .30, .42), yaw=-18), .06).cut(e((1.12, .02, .12), (.08, .16, .24), yaw=-18), .04)     # ears
    v.add(v.capsule((0, .30, -.6), (0, .42, -2.1), .62), .25)
    for s in (1, -1):
        v.add(v.worm(C3((s * .80, .15, -.55), (s * .50, .0, -1.3), (s * .22, -.18, -2.0)), .14), .14)      # neck cords
        v.add(v.egg((s * 1.03, .10, .02), (.12, .26, .30)), .03)                                          # what holds his jaw
        v.add(v.worm(C3((s * 1.12, .05, -.05), (s * 1.10, -.35, -.62), (s * .78, -1.05, -.98), (s * .0, -1.42, -1.10)), .075), .03)
        v.add(v.egg((s * .80, -1.02, -.98), (.13, .13, .13)), .02)
    for y, z in ((-.35, 1.62), (.35, 1.72), (1.0, 1.32), (1.38, .70)):                                   # sockets over the crown
        n = np.array([0, y - .22, (z - .55) * 1.05])
        n /= np.linalg.norm(n)
        c = np.array([0, y, z]) * (1, .98, .985)
        v.add(v.capsule(c - n * .25, c + n * .06, .20), .03).cut(v.capsule(c, c + n * .5, .11), .02)
    v.cut(np.broadcast_to(-2.05 - v.Z, v.F.shape), .03)
    return v.mesh()


def wire_visor(vox=.024):
    v = Clay((-1.35, 1.35), (-1.75, .35), (-.15, .85), vox)
    k = np.broadcast_to(np.sqrt((v.X / 1.10) ** 2 + ((v.Y + .28) / 1.18) ** 2), v.F.shape)
    band = np.broadcast_to(np.minimum(v.Z - .10, .60 - v.Z) - .12 * np.clip(1 - np.abs(v.X) / .25, 0, 1) * (v.Z < .3), v.F.shape)
    v.add(v.meet(np.minimum((1.10 - k) * 1.1, (k - .98) * 1.1), np.minimum(band, np.broadcast_to(.10 - v.Y, v.F.shape)), .04))
    for s in (1, -1):
        v.add(v.box(sorted((s * .98, s * 1.24)), (-.30, .25), (.02, .68), .07))
    return v.mesh()


def wire_light():
    a = np.linspace(-1.15, 1.15, 24)
    return tube(np.c_[1.235 * np.sin(a), -.28 - 1.32 * np.cos(a), 0 * a + .40], .035, 8)


def wire_cords():
    out = []
    for i, (y, z) in enumerate(((-.35, 1.62), (.35, 1.72), (1.0, 1.32), (1.38, .70))):
        n = np.array([0, y - .22, (z - .55) * 1.05])
        n /= np.linalg.norm(n)
        c = np.array([0, y, z]) * (1, .98, .985)
        s = 1 if i % 2 else -1
        out.append(tube([c - n * .05, c + n * .18], .15, 14))
        out.append(tube(C3(c + n * .1, c + n * .38, (s * .34, 1.42 + .05 * i, z * .55 + .55), (s * (.50 + .05 * i), 1.42, -.40), (s * (.30 + .1 * i), 1.15, -1.45), (s * (.18 + .08 * i), 1.02, -2.05)), .085, 10))
    return join(out)


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(prongs=(prongs, 'contour', 0), jaws=(jaws, 'hazard_yellow', 0), tanto=(tanto, 'steel', 0), longtube=(longtube, 'rez_drab', 0), cold_shroud=(cold_shroud, 'cryo_print', 0), cage=(cage, 'trigrid', 0),
             coil_cord=(coil_cord, 'polymer', 0), port=(port, 'steel', 0), bank=(bank, 'speckle', 0), nuke_can=(nuke_can, 'nuke_orange', 0), quarrel=(quarrel, 'carbon', 0), deck=(deck, 'flaked_black', 0),
             watcher_eye=(watcher_eye, 'cryo_print', 0), wirehead=(wirehead, 'cryo_shell', 0))
WITH = dict(prongs=[('prong_seat', prong_seat, 'speckle'), ('spark', spark, 'cold_light')], jaws=[('jaw_rack', jaw_rack, 'trigrid')], tanto=[('tanto_clamp', tanto_clamp, 'rez_drab')], cold_shroud=[('shroud_core', shroud_core, 'carbon')], cage=[('core_rod', core_rod, 'frozen_fire')],
            coil_cord=[('cord_plugs', cord_plugs, 'trigrid')], port=[('port_pins', port_pins, 'gilt')], bank=[('bank_cans', bank_cans, 'contour'), ('bank_wire', bank_wire, 'rez_drab')], nuke_can=[('can_fire', can_fire, 'frozen_fire'), ('can_mark', can_mark, 'jet')], quarrel=[('quarrel_head', quarrel_head, 'photon')],
            deck=[('deck_screen', deck_screen, 'trace'), ('deck_text', deck_text, 'photon'), ('deck_keys', deck_keys, 'rez_drab')], watcher_eye=[('eye_lens', eye_lens, 'dead_glass'), ('eye_dot', eye_dot, 'rez_red')], wirehead=[('wire_visor', wire_visor, 'dead_glass'), ('wire_light', wire_light, 'rez_red'), ('wire_cords', wire_cords, 'carbon')])


# ================================================================ what this mod would put on a gun. Each stands on its own (0, 0, 0): forge2/mounts.py, PLACES
def bite(vox=.026):
    """A collar for the end of a barrel, two of the reznator's teeth on it, short. The bore goes through."""
    v = Vol((-1.3, 2.2), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(_hexx(v, 1.05, -1.2, 1.0, .10, 8, 22.5)).add(v.rodx(0, 0, .72, .8, 1.5, .05))
    for x in (-.85, .62):
        v.cut(_tube(v, .98, 9, x - .05, x + .05), .02)
    for s in (1, -1):
        v.add(v.box((-.55, 1.9), (-.36, .36), sorted((s * .75, s * 1.30)), .07), .04)
        for k in range(3):
            v.cut(v.box((-.35 + k * .30, -.22 + k * .30), (-9, 9), sorted((s * 1.18, s * 9))), .02)
    return v.cut(v.rodx(0, 0, .46, -9, 9), .05).mesh()


def bite_teeth(vox=.022):
    out = []
    for s in (1, -1):
        v = Vol((.9, 5.6), (-.2, .2), (-1.0, 1.0), vox)
        d = v.side(spline([(1.0, .30), (2.8, .42), (4.4, .10), (5.5, -.62), (4.3, -.40), (3.0, -.30), (1.0, -.30)], 8, closed=True))
        v.add(v.plate(d, np.minimum(.13, .012 + d * .55), .01))
        for x in (3.1, 3.55):
            v.cut(v.rody(x, -.36, .11, -1, 1), .01)
        p, f, b = v.mesh()
        p = p + np.float32((0, 0, 1.02))
        out.append((p, f, b) if s > 0 else (p * np.float32((1, 1, -1)), f[:, ::-1], b))
    return join(out)


def bite_spark(seed=6):
    rng, out = np.random.default_rng(seed), []
    for x, h, w in ((4.9, .58, .05), (3.4, .78, .035)):
        t = np.linspace(-1, 1, 13)
        out.append(tube(np.c_[x + rng.uniform(-.2, .2, 13) * (1 - t ** 4), rng.uniform(-.16, .16, 13) * (1 - t ** 4), h * t], w, 7))
    return join(out)


def hush():
    return longtube()


def ghost_sight(vox=.024):
    """A folding box to look through; the game puts its lit pane in it, and a red mark hangs there (sight_mark). Its foot is z = 0, the eye goes through z = 1.75."""
    v = Vol((-2.1, 2.1), (-1.35, 1.35), (-.1, 3.05), vox)
    v.add(v.box((-1.95, 1.95), (-.80, .80), (0, .42), .07)).add(v.box((-1.8, .15), (-.92, .92), (.30, .78), .10), .03)
    v.add(v.plate(_shoulder([(.35, .3), (1.55, .3), (1.55, 2.85), (.75, 2.85)], .14), 1.22, .08), .04)
    v.cut(v.box((-9, 9), (-.98, .98), (.86, 2.62), .12), .04)
    v.cut(v.plate(_shoulder([(.82, 1.0), (1.28, 1.0), (1.28, 2.3), (.98, 2.3)], .08), 9, 0), .03)
    for s in (1, -1):
        v.add(v.rody(-1.15, .54, .20, *sorted((s * .8, s * 1.10)), .04))
        for k in range(8):
            a = k * math.pi / 4
            v.cut(v.capsule((-1.15 + .21 * math.cos(a), s * .97, .54 + .21 * math.sin(a)), (-1.15 + .21 * math.cos(a), s * 1.3, .54 + .21 * math.sin(a)), .04), .008)
    for x in (-1.5, -1.3, -.1):
        v.cut(v.box((x - .035, x + .035), (-.6, .6), (.72, 9)), .01)
    v.cut(v.box((-1.0, -.35), (-.34, .34), (.70, 9), .04), .02).add(v.box((-.94, -.41), (-.28, .28), (.6, .81), .05))
    return v.mesh()


def sight_mark():
    """Four corners and a dot."""
    out = [_bead((.93, 0, 1.75), .045)]
    for s in (1, -1):
        for t in (1, -1):
            out += [_brick((.92, .95), sorted((s * .30, s * .52)), sorted((1.75 + t * .47, 1.75 + t * .52)), .008, .012), _brick((.92, .95), sorted((s * .47, s * .52)), sorted((1.75 + t * .30, 1.75 + t * .52)), .008, .012)]
    return join(out)


def molecule_drive(vox=.030):
    """A second gun to hang under the first: a white shell with a window down its side on the stopped fire inside (drive_fire), a mouth of three claws. Its top is z = 0."""
    z = -1.55
    v = Vol((-4.1, 5.0), (-1.4, 1.4), (-3.1, .05), vox)
    v.add(_hexx(v, 1.18, -3.8, 2.7, .12, 8, 22.5, 0, z)).add(v.rodx(0, z, 1.02, 2.4, 3.3, .08))
    v.cut(v.rodx(0, z, .84, -3.3, 2.5), .02)
    for s in (1, -1):
        v.cut(v.meet(v.plate(_shoulder([(-2.7, z - .42), (1.5, z - .42), (1.9, z + .42), (-2.7, z + .42)], .18), 9, 0), np.broadcast_to(s * v.Y - .5, v.F.shape)), .04)
        for k in range(4):
            x = -2.0 + k * 1.15
            v.add(v.box((x - .07, x + .07), sorted((s * .95, s * 1.16)), (z - .5, z + .5), .03))
    v.add(v.box((-2.8, 1.8), (-.46, .46), (z + 1.0, -.02), .07), .05)
    for x in (-2.0, 1.0):
        v.cut(v.rody(x, -.24, .11, -9, 9), .015)
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        v.add(v.capsule((2.9, .86 * c, z + .86 * s), (4.2, .84 * c, z + .84 * s), .19), .05).add(v.capsule((4.2, .84 * c, z + .84 * s), (4.85, .50 * c, z + .50 * s), .10), .05)
    v.cut(v.rodx(0, z, .50, 1.0, 9), .04)
    for k in range(3):
        v.cut(v.meet(v.box((-3.62 + .24 * k, -3.52 + .24 * k), (-9, 9), (-9, 9)), -_hexx(v, 1.10, -9, 9, 0, 8, 22.5, 0, z)), .015)
    return v.mesh()


def drive_fire():
    return turned([(-3.2, 0), (-3.2, .74), (2.0, .74), (2.6, .42), (3.6, .34), (4.0, .0)], (0, 0, -1.55), n=44)


def scan_eye(vox=.022):
    """The lens, small, on a clamp: a lamp and a thin red line. Foot at y = 0, stands out to +y, looks ahead."""
    v = Clay((-1.5, 1.95), (-.05, 2.35), (-1.1, 1.1), vox)
    v.add(v.box((-1.1, 1.1), (0, .34), (-.50, .50), .06)).add(v.box((-.7, .5), (.2, .8), (-.30, .30), .06), .05)
    v.add(v.egg((0, 1.42, 0), (.88, .84, .84))).add(v.rodx(1.42, 0, .62, 0, 1.20, .06), .04).cut(v.rodx(1.42, 0, .47, .92, 9), .03)
    v.add(v.meet(v.meet(v.rodx(1.42, 0, .80, .2, 1.72, .05), -v.rodx(1.42, 0, .68, -9, 9)), np.broadcast_to(v.Z - .10, v.F.shape), .03))
    v.add(v.rodx(1.42, -.74, .23, -.9, 1.45, .05), .04).cut(v.rodx(1.42, -.74, .12, 1.15, 9), .02)
    for x in (-.8, -.66, -.52):
        v.cut(_tube(v, .19, .5, x - .035, x + .035, 0, 1.42, -.74), .01)
    for x in (-.85, .85):
        v.cut(v.rody(x, 0, .10, .24, 9), .012)
    return v.mesh()


def scan_lamp():
    return at(turned([(-.16 * math.cos(t) - .0, .45 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 12)] + [(.06, .45), (.06, 0)], n=40), (.98, 1.42, 0), (0, 0, 180))


def scan_line():
    return at(_bead((0, 0, 0), .11), (1.18, 1.42, -.74))


def spare_bank():
    return at(bank(4), (0, 0, -1.58), (0, 0, 180), scale=.98)


def spare_cans():
    return at(bank_cans(4), (0, 0, -1.58), (0, 0, 180), scale=.98)


def spare_wire():
    return at(bank_wire(4), (0, 0, -1.58), (0, 0, 180), scale=.98)


def _hung(p):
    return at(p, (0, 0, -2.75), (0, 0, 78), scale=.60)


def dead_friend():
    """The one who stayed in: hung by his own cord."""
    return _hung(wirehead(.036))


def friend_cord():
    return tube(C3((.0, 0, 0), (.06, .05, -.5), (-.05, .0, -1.0), (.0, .0, -1.62)), .075, 10)


def open_stock(vox=.028):
    """Cast bones and nothing between them. Its front is x = 0 and it goes back."""
    v = Vol((-9.2, .1), (-.95, .95), (-5.3, 1.5), vox)
    out = _shoulder([(0, .95), (-6.6, 1.25), (-8.7, 1.05), (-8.9, -.4), (-8.7, -4.9), (-7.4, -5.0), (-6.2, -3.5), (-2.4, -1.35), (0, -1.15)], .30)
    a = _shoulder([(-1.3, .30), (-3.6, .42), (-3.3, -1.0), (-2.2, -.85), (-1.3, -.55)], .22)
    b = _shoulder([(-4.4, .46), (-7.6, .52), (-7.8, -3.9), (-7.2, -3.7), (-6.1, -2.6), (-4.1, -1.45)], .30)
    d = v.side(out)
    h = v.map(lambda x, z: np.interp(x, [-9, -8.0, -4, 0], [.80, .72, .46, .52]))
    v.add(v.plate(d, h, .10)).cut(v.plate(a, 9, 0), .07).cut(v.plate(b, 9, 0), .07)
    for z in np.arange(-4.3, .8, .42):
        v.cut(v.capsule((-8.98, -1, z), (-8.98, 1, z), .09), .03)
    for s in (1, -1):
        v.cut(v.capsule((-1.0, s * .56, .72), (-6.6, s * .66, .92), .09), .03)
        for x, z in ((-.62, .0), (-3.98, -.35), (-8.3, .6), (-8.25, -4.3)):
            v.cut(v.rody(x, z, .15, *sorted((s * .38, s * 9))), .02)
    return v.mesh()


ATTACH = dict(
    arc_teeth=dict(tag='Arc Teeth', place='muzzle', size=2, does=dict(blade=45, long=1), parts=[('body', bite, 'speckle', 0), ('teeth', bite_teeth, 'contour', 0), ('spark', bite_spark, 'cold_light', 0)]),
    long_silencer=dict(tag='Long Silencer', place='muzzle', size=1, does=dict(quiet=.85, long=9.5, spread=.9), parts=[('body', hush, 'rez_drab', 0)]),
    ghost_sight=dict(tag='Ghost Sight', place='top', size=1, does=dict(sight=(1.0, 0, 1.75), spread=.8), glass=dict(at=(1.02, 0, 1.75), half=.98, tall=1.76), parts=[('body', ghost_sight, 'trigrid', 0), ('mark', sight_mark, 'rez_red', 0)]),      # the pane is the game's (mounts.Attachment.glass): a solid one could not be seen through
    molecule_drive=dict(tag='Molecule Drive', place='under', size=2, alive='flow', does=dict(fires='PlasmaBall', ammo='Cell', use=4, wait=12), parts=[('body', molecule_drive, 'cryo_print', 0), ('fire', drive_fire, 'frozen_fire', 0)]),
    scan_eye=dict(tag='Scan Eye', place='side', size=1, does=dict(light=1, laser=1), parts=[('body', scan_eye, 'cryo_print', 0), ('lamp', scan_lamp, 'cold_light', 0), ('line', scan_line, 'rez_red', 0)]),
    open_stock=dict(tag='Open Stock', place='stock', size=2, does=dict(kick=.55), parts=[('body', open_stock, 'nuke_orange', 0)]),
    spare_bank=dict(tag='Spare Bank', place='magazine', size=1, does=dict(more=16), parts=[('body', spare_bank, 'speckle', 0), ('cans', spare_cans, 'contour', 0), ('wire', spare_wire, 'rez_drab', 0)]),
    dead_friend=dict(tag='Still Online', place='charm', size=1, does=dict(), parts=[('body', dead_friend, 'cryo_shell', 0), ('visor', lambda: _hung(wire_visor(.030)), 'dead_glass', 0), ('light', lambda: _hung(wire_light()), 'rez_red', 0), ('cords', lambda: _hung(wire_cords()), 'carbon', 0), ('cord', friend_cord, 'carbon', 0)]))
