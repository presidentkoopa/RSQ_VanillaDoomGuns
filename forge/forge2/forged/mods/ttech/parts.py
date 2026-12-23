"""Treasure Tech's own fittings, sculpted: what its guns are made out of (cars, mostly), what its chests hold, what stings. Only this mod's. In cm.
A thing with a barrel's way to it lies along x (ahead is +x); the rest face -y, up +z. Middle at 0.

    from forge2.forged.mods.ttech import parts as P
    P.chest()  P.windskull() ...            each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)"""
import math

import numpy as np

from ...kit.bin import _tube, at, ring, spring, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
ON = lambda n, r, t=0.0: [(r * math.cos(2 * math.pi * k / n + t), r * math.sin(2 * math.pi * k / n + t)) for k in range(n)]
HEX = lambda c, r, t=0.0: [(c[0] + r * math.cos(math.pi * k / 3 + t), c[1] + r * math.sin(math.pi * k / 3 + t)) for k in range(6)]


def _brick(xr, yr, zr, e=.03, vox=.020):
    v = Vol((xr[0] - .05, xr[1] + .05), (yr[0] - .05, yr[1] + .05), (zr[0] - .05, zr[1] + .05), vox)
    return v.add(v.box(xr, yr, zr, e)).mesh()


def _bead(c, r, n=20):
    return turned([(c[0] - r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=(0, c[1], c[2]), n=n * 2)


def _around(v, a, y=0.0, z=0.0):
    Y, Z = v.Y - np.float32(y), v.Z - np.float32(z)
    return Y * math.cos(a) - Z * math.sin(a), Y * math.sin(a) + Z * math.cos(a)


def _coin(c, r=.36, turn=(0, 0, 0)):
    a = turned([(-.06, 0), (-.06, r * .72), (-.035, r * .76), (-.035, r * .84), (-.07, r * .88), (-.07, r * .98), (-.045, r), (.045, r), (.07, r * .98), (.07, r * .88), (.035, r * .84), (.035, r * .76), (.06, r * .72), (.06, 0)], n=30)
    return at(at(a, turn=(0, 90, 0)), c, turn)


# ================================================================ treasure
LID = math.radians(38)


def _lid(v):
    """Space turned with the lid, which is hinged along the back: (y, z) as if it were shut."""
    y, z = v.Y - 1.15, v.Z - .15
    return y * math.cos(LID) - z * math.sin(LID) + 1.15, y * math.sin(LID) + z * math.cos(LID) + .15


def _chest(v, grow, xs):
    """The shape of box and lid, `grow` fatter, only in the slices xs of its length."""
    q = np.max([np.broadcast_to(np.minimum(v.X - a, b - v.X), v.F.shape) for a, b in xs], 0)
    lean = v.Z * .06
    box_ = np.broadcast_to(np.minimum(np.minimum(1.20 + grow + lean - np.abs(v.Y), .10 - v.Z), v.Z + 1.45 + grow), v.F.shape)
    y, z = _lid(v)
    r = np.hypot(y, (z - .15) * 1.08)
    lid = np.broadcast_to(np.minimum(1.20 + grow - r, z - .20), v.F.shape)
    return q, box_, lid


def chest(vox=.030):
    """A chest with its lid up: red planks (this), gold bands and a skull for a lock (chest_gold), and what everybody came for (chest_coins)."""
    v = Vol((-2.1, 2.1), (-1.5, 2.4), (-1.7, 2.6), vox)
    q, a, b = _chest(v, 0.0, [(-1.85, 1.85)])
    y, z = _lid(v)
    v.add(v.meet(a, q, .05)).cut(v.box((-1.65, 1.65), (-.98, .98), (-1.0, 9)), .03)
    w = v.meet(b, q, .05)
    w = v.meet(w, -v.meet(np.broadcast_to(np.minimum(1.0 - np.hypot(y, (z - .15) * 1.08), 1.65 - np.abs(v.X)), v.F.shape), np.broadcast_to(.98 - np.abs(y), v.F.shape)), .02)
    v.add(w)
    return v.mesh()


def chest_gold(vox=.028):
    v = Vol((-2.2, 2.2), (-1.6, 2.5), (-1.75, 2.7), vox)
    q, a, b = _chest(v, .10, [(-1.95, -1.50), (1.50, 1.95)])
    _, a0, b0 = _chest(v, -.03, [(-9, 9)])
    y, z = _lid(v)
    band = np.maximum(v.meet(v.meet(a, q, .06), -a0), v.meet(v.meet(b, q, .06), -b0))
    v.add(band)
    q2, a2, b2 = _chest(v, .08, [(-1.90, 1.90)])
    rim = np.maximum(np.minimum(a2, np.broadcast_to(np.minimum(v.Z + .22, .12 - v.Z), v.F.shape)), np.minimum(b2, np.broadcast_to(np.minimum(z - .18, .52 - z), v.F.shape)))
    v.add(v.meet(np.minimum(rim, q2), -np.maximum(a0, b0), .02))
    v.add(v.meet(np.minimum(np.minimum(a2, np.broadcast_to(-1.18 - v.Z, v.F.shape)), q2), -a0, .02))
    for x in (-1.72, 1.72):
        for zz in (-1.32, -.72, -.05):
            v.add(np.broadcast_to(.10 - np.sqrt((v.X - x) ** 2 + (v.Y + 1.31 + zz * .06) ** 2 + (v.Z - zz) ** 2), v.F.shape), .02)
    out = [v.mesh()]
    b_ = Board((-.75, .75), (-.80, .80), 90)
    K.keyskull(b_, (0, -.02), .62)
    m = [(.70 * math.cos(t) * .92, .74 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)]
    out.append(at(relief(b_, m, .16, .16, full=.18, vox=.018), (0, -1.16, -.45)))
    for s in (1, -1):                                                                                   # a ring each end
        t = np.linspace(.2, math.pi - .2, 24)
        out.append(tube(np.c_[s * (1.95 + .28 * np.sin(t)), .62 * np.cos(t), -.55 - .10 * np.sin(t)], .085, 10))
    return join(out)


def chest_coins(seed=3):
    rng = np.random.default_rng(seed)
    v = Clay((-1.75, 1.75), (-1.1, 1.1), (-1.1, .85), .035)
    v.add(v.meet(v.egg((0, .1, -.62), (1.75, 1.15, 1.10)), v.box((-1.64, 1.64), (-.97, .97), (-1, 9))))
    out = [v.mesh()]
    for _ in range(80):
        x, y = rng.uniform(-1.45, 1.45), rng.uniform(-.85, .85)
        t = 1 - (x / 1.75) ** 2 - ((y - .1) / 1.15) ** 2
        if t < .06:
            continue
        out.append(_coin((x, y, -.62 + 1.10 * math.sqrt(t) + .02), rng.uniform(.27, .36), (rng.uniform(-38, 38) - 8, rng.uniform(-38, 38), rng.uniform(0, 90))))
    return join(out)


def chest_gems():
    return join([at(_gem(.36), (-.72, -.45, .48), (-18, 14, 10)), at(_gem(.26), (.95, -.30, .34), (24, -16, 40))])


def _gem(r=1.0, n=8):
    """A brilliant: flat on top, facets down to a point. Up is +z."""
    R = [[(r * .56 * math.cos(a), r * .56 * math.sin(a), r * .42) for a in np.arange(n) * 2 * math.pi / n], [(r * .92 * math.cos(a), r * .92 * math.sin(a), r * .20) for a in (np.arange(n) + .5) * 2 * math.pi / n],
         [(r * math.cos(a), r * math.sin(a), 0) for a in np.arange(n) * 2 * math.pi / n], [(r * .55 * math.cos(a), r * .55 * math.sin(a), -r * .50) for a in (np.arange(n) + .5) * 2 * math.pi / n]]
    V, T = [], []
    tri = lambda a, b, c: (T.append(len(V)), V.extend((a, b, c)))
    for k in range(n):
        k1 = (k + 1) % n
        tri((0, 0, r * .42), R[0][k], R[0][k1])
        for A, B in ((R[0], R[1]), (R[2], R[3])):
            tri(A[k], B[k], A[k1]), tri(A[k1], B[k], B[k1])
        tri(R[1][k], R[2][k], R[2][k1]), tri(R[1][k], R[2][k1], R[1][k1])
        tri(R[3][k], (0, 0, -r * 1.02), R[3][k1])
    v = np.array(V, np.float32)
    f = np.arange(len(v)).reshape(-1, 3).astype(np.int32)
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    out = np.einsum('ij,ij->i', c, v[f].mean(1))
    f[out < 0] = f[out < 0][:, ::-1]
    return v, f, np.zeros(len(v), np.float32)


def big_gem():
    """The big one, tipped so that it looks at you. (gem_claw holds it.)"""
    return at(_gem(1.55), (0, 0, .15), (52, 0, 11))


def gem_claw(vox=.028):
    """Four gold claws and a foot, off the end of somebody's stick."""
    out = []
    v = Clay((-1.5, 1.5), (-1.5, 1.5), (-2.4, .5), vox)
    rz = lambda R, z0, z1, e=.05: v.meet(np.broadcast_to(np.float32(R) - np.hypot(v.X, v.Y), v.F.shape), np.minimum(v.Z - np.float32(z0), np.float32(z1) - v.Z), e)
    v.add(rz(.95, -2.3, -2.02, .08)).add(rz(.42, -2.1, -1.2)).add(v.egg((0, 0, -1.62), (.62, .62, .20)), .05).add(rz(.52, -1.35, -1.05), .05)
    out.append(v.mesh())
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        q = C3((.25 * c, .25 * s, -1.25), (1.0 * c, 1.0 * s, -1.05), (1.62 * c, 1.62 * s, -.30), (1.66 * c, 1.66 * s, .45), (1.28 * c, 1.28 * s, .98))
        out.append(tube(q, np.interp(np.linspace(0, 1, len(q)), [0, .6, 1], [.24, .19, .045]), 14))
    return join(out)


def _toon(v, o=(0, 0, 0), k=1.0):
    """A skull drawn by somebody cheerful: all forehead, eyes like saucers, four teeth."""
    g = lambda c, r, **q: v.egg(np.array(c) * k + o, np.array(r) * k, **q)
    v.add(g((0, .10, .32), (1.0, 1.02, .92))).add(g((0, -.32, -.10), (.86, .66, .58)), .20 * k).add(v.box((o[0] - .52 * k, o[0] + .52 * k), (o[1] - .86 * k, o[1] + .1 * k), (o[2] - 1.02 * k, o[2] - .3 * k), .12 * k), .14 * k)
    for s in (1, -1):
        v.cut(g((s * .40, -.96, .10), (.30, .42, .33), turn=s * -14), .05 * k)
        v.add(g((s * .72, -.55, -.26), (.24, .26, .17)), .10 * k)
        v.cut(g((s * .95, -.20, -.02), (.16, .30, .30)), .10 * k)
    v.cut(g((0, -1.02, -.30), (.11, .30, .15)), .03 * k)
    for x in (-.26, 0, .26):
        v.cut(v.box((o[0] + (x - .022) * k, o[0] + (x + .022) * k), (o[1] - 9, o[1] - .70 * k), (o[2] - 9, o[2] - .58 * k)), .03 * k)
    v.cut(v.worm(np.array([(.30, -.80, .98), (.42, -.78, .72), (.30, -.92, .62), (.44, -.90, .44)]) * k + o, .028 * k), .015)


def windskull(vox=.028):
    """The red key of the game: a skull you wind up, in a cage (wind_dome), on a turned base with a jewel (wind_base, wind_jewel), the winder out of its side."""
    v = Clay((-1.15, 1.15), (-1.15, 1.25), (-1.05, 1.35), vox)
    _toon(v, k=.95)
    return at(v.mesh(), (0, 0, .75), scale=.92)


def wind_base(vox=.030):
    v = Clay((-1.75, 3.1), (-1.75, 1.75), (-1.85, .1), vox)
    rz = lambda R, z0, z1, e=.05: v.meet(np.broadcast_to(np.float32(R) - np.hypot(v.X, v.Y), v.F.shape), np.minimum(v.Z - np.float32(z0), np.float32(z1) - v.Z), e)
    v.add(rz(1.55, -1.75, -1.48, .08)).add(rz(1.28, -1.6, -.45, .06), .04).add(rz(1.46, -.52, -.24, .08), .04).add(rz(.52, -.3, -.08, .05))
    for x, y in ON(16, 1.30, .1):
        v.add(v.capsule((x, y, -1.42), (x, y, -.56), .085), .02)
    v.cut(v.rody(0, -1.02, .40, -9, -1.12), .03).add(np.broadcast_to(np.minimum(np.minimum(.46 - np.hypot(v.X, v.Z + 1.02), np.hypot(v.X, v.Z + 1.02) - .34), np.minimum(v.Y + 1.48, -1.0 - v.Y)), v.F.shape), .02)
    v.add(v.rodx(0, -1.02, .13, 1.0, 2.35, .03)).add(v.rodx(0, -1.02, .24, 1.18, 1.42, .05))
    for s in (1, -1):                                                                                   # the winder: two ears with holes
        v.add(v.meet(np.broadcast_to(.44 - np.hypot(v.X - 2.35, v.Z + 1.02 - s * .42), v.F.shape), np.broadcast_to(.11 - np.abs(v.Y), v.F.shape), .05), .06)
        v.cut(v.rody(2.35, -1.02 + s * .46, .19, -9, 9), .03)
    return v.mesh()


def wind_jewel():
    return at(_gem(.34), (0, -1.20, -1.02), (90, 0, 0))


def wind_dome(vox=0):
    """A cage in the shape of the dome: six gold ribs, two hoops, a knob. (The toy's is glass, but a part's picture is baked on and cannot be seen through.)"""
    out = []
    for k in range(6):
        a = math.pi * k / 3 + math.pi / 6
        P = [(1.14, -.26), (1.16, .3), (1.16, .95)] + [(1.16 * math.cos(t), .95 + 1.20 * math.sin(t)) for t in np.linspace(.2, math.pi / 2 - .06, 9)]
        q = spline(np.array([(r * math.cos(a), r * math.sin(a), z) for r, z in P]), 5)
        out.append(tube(q, .062, 10))
    t = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    for z, r, w in ((-.20, 1.15, .085), (.95, 1.16, .070)):
        out.append(tube(np.c_[r * np.cos(t), r * np.sin(t), 0 * t + z], w, 10, close=True))
    return join(out + [_bead((0, 0, 2.20), .17), _bead((0, 0, 2.43), .10)])


def bonekey(vox=.026):
    """The key to everything: a cheerful skull for a bow, a thick pitted shank, two square teeth."""
    v = Clay((-4.1, 1.75), (-.95, 1.0), (-1.95, 1.35), vox)
    _toon(v, k=.98)
    v.add(v.rodx(.05, .05, lambda x: .36 + .05 * np.sin(x * 4.1), -3.85, -.7, .10), .10).add(v.rodx(.05, .05, .50, -1.45, -1.12, .07), .04).add(v.egg((-3.85, .05, .05), (.22, .42, .42)), .08)
    for x in (-3.45, -2.55):
        v.add(v.box((x - .26, x + .26), (-.17, .27), (-1.05, .0), .07), .05)
    v.cut(v.box((-3.55, -3.35), (-1, 1), (-1.2, -.78)), .03).cut(v.box((-2.9, -2.62), (-1, 1), (-.72, -.52)), .03)
    rng = np.random.default_rng(2)
    for _ in range(16):
        x, a, r = rng.uniform(-3.7, -1.5), rng.uniform(0, 6.28), rng.uniform(.05, .10)
        v.cut(v.egg((x, .05 + .40 * math.cos(a), .05 + .40 * math.sin(a)), (r * 1.4, r, r)), .02)
    return v.mesh()


# ================================================================ what its guns are made of
def twin(long=8.0, vox=.028):
    """The buster's barrels: two fat red tubes, a rib with holes between, slots along the top where the heat shows (twin_heat)."""
    L = long / 2
    v = Vol((-L - .1, L + .1), (-1.85, 1.85), (-1.25, 1.35), vox)
    for y in (.80, -.80):
        v.add(v.rodx(y, 0, .92, -L, L, .10)).add(v.rodx(y, 0, .99, L - .62, L - .16, .08), .02).add(v.rodx(y, 0, .99, -L + .1, -L + .7, .08), .02)
    v.add(v.box((-L + .3, L - .1), (-.26, .26), (.35, .98), .06), .06)
    for x in np.arange(-L + .9, L - .5, .62):
        v.cut(v.box((x, x + .34), (-9, 9), (.76, .87)), .02)
    for y in (.80, -.80):
        for k in range(5):
            x = -L + 1.5 + k * 1.05
            v.cut(v.meet(v.box((x, x + .62), (y - .27, y + .27), (.5, 9), .10), np.broadcast_to(v.X * 0 + 9, v.F.shape)), .03)
        v.cut(v.rodx(y, 0, .60, -9, 9), .05)
    for s in (1, -1):                                                                                   # a flash down each side
        v.cut(v.meet(v.plate([(-L + 1.0, -.16), (L - 1.3, -.02), (L - .95, .10), (-L + 1.0, .18)], 9, 0), np.broadcast_to(s * v.Y - 1.66, v.F.shape)), .02)
    return v.mesh()


def twin_heat(long=8.0, vox=.03):
    """A hot liner: seen through the slots and down the bore, and open right through."""
    L = long / 2 - .25
    v = Vol((-L - .1, L + .1), (-1.6, 1.6), (-.8, .8), vox)
    for y in (.80, -.80):
        v.add(_tube(v, .62, .70, -L, L, .01, y, 0))
    return v.mesh()


def grapnel(vox=.026):
    """The hunter's harpoon: a gold shaft in collars, four barbs folded back, a point that means it."""
    v = Clay((-3.8, 4.2), (-1.9, 1.9), (-1.9, 1.9), vox)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [-3.6, -3.0, -2.98, .4, 1.2, 1.9, 3.9], [.42, .42, .27, .27, .30, .46, .02]), -3.6, 3.95, .03))
    for x, r in ((-2.4, .40), (-1.9, .34), (-.9, .40), (.3, .44)):
        v.add(v.rodx(0, 0, r, x - .13, x + .13, .05), .03)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        q = C3((1.55, .32 * c, .32 * s), (1.30, .92 * c, .92 * s), (.55, 1.48 * c, 1.48 * s), (-.35, 1.62 * c, 1.62 * s))
        v.add(v.worm(q, np.interp(np.linspace(0, 1, len(q)), [0, .5, 1], [.22, .20, .10])), .10)
        q = C3((-.35, 1.62 * c, 1.62 * s), (-.05, 1.78 * c, 1.78 * s), (.55, 1.72 * c, 1.72 * s))
        v.add(v.worm(q, np.linspace(.13, .015, len(q))), .05)
        for t in (0, 1):                                                                                # edges ground on the head
            b = a + t * math.pi / 4
            v.cut(np.broadcast_to((v.Y * math.cos(b) + v.Z * math.sin(b)) - np.interp(v.x, [1.85, 2.1, 3.9], [.47, .37, .012]).astype(np.float32)[:, None, None] - 9 * (v.X < 1.8), v.F.shape), .0)
    return v.cut(v.rodx(0, 0, .16, -9, -3.1), .03).mesh()


def stake(vox=.030):
    """The pile bunker: a steel stake as long as your arm, in a stack of green cushions that drive it (stake_pads)."""
    v = Vol((-4.4, 4.6), (-1.3, 1.3), (-1.3, 1.3), vox)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [-4.3, -3.9, -3.2, -3.18, .8, 1.5, 4.4], [.90, 1.0, 1.0, .62, .62, .52, .03]), -4.3, 4.45, .05)).add(v.rodx(0, 0, .98, .55, 1.15, .10))
    for k in range(6):
        a = k * math.pi / 3
        t, o = _around(v, a)
        v.cut(np.broadcast_to(np.minimum(np.minimum(.10 - np.abs(t), o - .90), np.minimum(v.X + 4.1, -3.4 - v.X)), v.F.shape), .02)
        r = np.interp(v.x, [1.5, 4.4], [.52, .03]).astype(np.float32)[:, None, None]
        v.cut(np.broadcast_to(np.minimum(np.minimum(r * .30 - np.abs(t), o - r * .80), v.X - 1.75), v.F.shape), .02)
    for x in (-3.72, -3.5):
        v.cut(_tube(v, .94, 9, x - .035, x + .035), .01)
    v.cut(v.rodx(0, 0, .35, -9, -4.05), .04)
    return v.mesh()


def stake_pads():
    out = []
    for k in range(4):
        x = -3.05 + k * .92
        out.append(turned([(x, .60), (x + .04, .92), (x + .14, 1.10), (x + .32, 1.18), (x + .52, 1.18), (x + .70, 1.10), (x + .80, .92), (x + .84, .60), (x, .60)], n=52))
    return join(out)


def bcell(vox=.028):
    """What a bee gun eats: a lozenge of honey in a yellow frame (cell_honey), six cells to look in at, a clip on one corner."""
    v = Vol((-1.9, 1.9), (-.75, .75), (-1.9, 1.9), vox)
    P = K.C(*[(1.75 * math.copysign(abs(math.cos(a)) ** 1.25, math.cos(a)), 1.75 * math.copysign(abs(math.sin(a)) ** 1.25, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)])
    v.add(v.plate(P, .46, .12)).add(v.plate([(p[0] * .74, p[1] * .74) for p in P], .56, .06))
    for c in [(0, 0)] + ON(6, .72, math.pi / 6):
        v.cut(v.plate(HEX(c, .345, 0), 9, 0), .035)
    v.add(v.box((-.42, .42), (-.30, .30), (1.42, 1.85), .07), .05).cut(v.box((-.24, .24), (-.18, .18), (1.62, 9)), .02).add(v.box((-.62, .62), (-.60, .60), (1.12, 1.34), .06), .04)
    for x in (-.16, 0, .16):
        v.add(v.box((x - .04, x + .04), (-.12, .12), (1.6, 1.80), .01))
    return v.mesh()


def cell_honey():
    v = Vol((-1.75, 1.75), (-.4, .4), (-1.75, 1.75), .035)
    P = K.C(*[(1.55 * math.copysign(abs(math.cos(a)) ** 1.25, math.cos(a)), 1.55 * math.copysign(abs(math.sin(a)) ** 1.25, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)])
    return v.add(v.plate(P, .33, .10)).mesh()


def snail(vox=.032):
    """A turbocharger: the housing winds up on itself to a flanged mouth, a wheel of blades in the middle (snail_wheel)."""
    v = Clay((-2.5, 2.6), (-1.15, 1.0), (-2.3, 2.6), vox)
    t = np.linspace(0, 1, 60)
    th = -math.pi / 2 - t * 2 * math.pi * .97
    R, r = 1.18 + .42 * t, .34 + .38 * t
    P = np.c_[R * np.cos(th), 0 * t + .05, R * np.sin(th)]
    v.add(v.worm(P, r))
    e = P[-1]
    v.add(v.worm([e, (-1.6, .05, e[2] - .03), (-2.15, .05, e[2] - .03)], [.72, .70, .68]), .08)
    v.add(v.rodx(.05, e[2] - .03, .98, -2.35, -2.08, .06)).cut(v.rodx(.05, e[2] - .03, .50, -9, -1.0), .04)
    for y, z in ON(4, .82, math.pi / 4):
        v.cut(v.rodx(.05 + y, e[2] - .03 + z, .10, -9, -1.9), .015)
    v.add(v.rody(0, 0, 1.12, -.95, .55, .10), .12).cut(v.rody(0, 0, .88, -9, .10), .05).add(v.rody(0, 0, .72, .4, .92, .08), .05)
    for x, z in ON(6, 1.30, .3):
        v.add(v.rody(x, z, .13, -.86 + .24, -.2, .03), .02)
    return v.mesh()


def snail_wheel(vox=.026):
    v = Clay((-.95, .95), (-.95, .3), (-.95, .95), vox)
    q = np.broadcast_to(np.hypot(v.X, v.Z), v.F.shape)
    v.add(v.egg((0, -.18, 0), (.30, .62, .30))).add(v.rody(0, 0, .84, .0, .12, .02))
    th = np.arctan2(v.Z, v.X)
    for k in range(9):
        a = (th - 2 * math.pi * k / 9 - 1.1 * (v.Y + .35) + math.pi) % (2 * math.pi) - math.pi
        s = np.broadcast_to(a * np.hypot(v.X, v.Z), v.F.shape)
        v.add(np.minimum(np.minimum(.035 - np.abs(s), .84 - q), np.minimum(np.broadcast_to(v.Y + .62 - .25 * np.hypot(v.X, v.Z), v.F.shape), np.broadcast_to(.08 - v.Y, v.F.shape))), .02)
    return v.mesh()


def pipes(vox=0):
    """Four pipes that become one: headers off a rally car, a flange with its bolts at one end, a trumpet at the other."""
    out = []
    v = Vol((-3.6, -3.0), (-2.1, 2.1), (-.75, .75), .030)
    v.add(v.box((-3.5, -3.2), (-2.0, 2.0), (-.62, .62), .10))
    Y = (-1.38, -.46, .46, 1.38)
    for y in Y:
        v.cut(v.rodx(y, 0, .27, -9, 9), .03)
    for y in (-1.84, -.92, 0, .92, 1.84):
        for z in (.46, -.46):
            v.add(v.rodx(y, z, .10, -3.28, -3.12, .02))
    out.append(v.mesh())
    for y in Y:
        q = C3((-3.25, y, 0), (-2.5, y, .02), (-1.5, y * .80, .28 * (1 if abs(y) < 1 else -.5)), (-.3, y * .28, .34 * (1 if abs(y) < 1 else -1)), (.45, y * .16, .24 * (1 if abs(y) < 1 else -1)))
        out.append(_pipe(q, .36, .27))
    out.append(turned([(.15, .60), (.30, .74), (.62, .76), (1.3, .56), (1.5, .52), (2.2, .52), (2.25, .60), (2.4, .60), (2.45, .52), (3.0, .58), (3.35, .78), (3.42, .80), (3.42, .72), (2.95, .46), (1.4, .42), (.62, .62), (.35, .60), (.15, .60)], n=48))
    return join(out)


def _pipe(q, r, bore, m=18):
    """A tube with a hole down it: wall out and wall in, joined at the ends."""
    a, b = tube(q, r, m), tube(q, bore, m)
    n = len(q) * m
    va, vb = a[0][:n], b[0][:n]
    k = lambda f: f[(f < n).all(1)]
    fa, fb = k(a[1]), k(b[1])[:, ::-1] + n
    e, e1 = np.arange(m), (np.arange(m) + 1) % m
    o = (len(q) - 1) * m
    c0 = np.vstack([np.c_[e, n + e1, e1], np.c_[e, n + e, n + e1]])
    c1 = np.vstack([np.c_[o + e, o + e1, n + o + e1], np.c_[o + e, n + o + e1, n + o + e]])
    v, f = np.vstack([va, vb]), np.vstack([fa, fb, c0, c1]).astype(np.int32)
    x = v[f].astype(float)
    if np.einsum('ij,ij->i', x[:, 0], np.cross(x[:, 1], x[:, 2])).sum() < 0:
        f = f[:, ::-1]
    return v, np.ascontiguousarray(f), np.zeros(len(v), np.float32)


def dial(vox=.026):
    """The speed meter: a chrome cup, a dark face with marks (dial_marks), a needle on its way round (dial_needle)."""
    v = Vol((-1.7, 1.7), (-.85, .75), (-1.7, 1.7), vox)
    v.add(v.rody(0, 0, 1.45, -.55, .55, .20)).add(v.rody(0, 0, 1.58, -.62, -.30, .12), .04).cut(v.rody(0, 0, 1.26, -9, -.28), .05)
    v.add(v.rody(0, 0, .95, .4, .70, .08))
    for x, z in ON(3, 1.42, .5):
        v.add(v.rody(x, z, .16, -.70, -.4, .04)).cut(v.box((x - .10, x + .10), (-9, -.65), (z - .025, z + .025)), .01)
    return v.mesh()


def dial_face():
    return turned([(-.36, 0), (-.36, 1.30), (-.24, 1.30), (-.24, 0)], axis='y', n=60)


def dial_marks():
    out = []
    for k in range(13):
        a = math.radians(225 - k * 22.5)
        big = k % 3 == 0
        w, r0 = (.055, .84) if big else (.028, .98)
        out.append(at(_brick((r0, 1.16), (-.030, .0), (-w, w), .008, .014), (0, -.355, 0), (0, -math.degrees(a), 0)))
    return join(out)


def dial_needle(vox=.018):
    v = Vol((-.35, 1.15), (-.13, .03), (-.22, .22), vox)
    v.add(v.plate([(-.28, -.07), (1.05, -.012), (1.05, .012), (-.28, .07)], .035, .01, y=-.05)).add(v.rody(0, 0, .17, -.11, .03, .03))
    return at(v.mesh(), (0, -.40, 0), (0, -28, 0))


def lantern(vox=.030):
    """A headlight off the front: a chrome bowl, a ribbed glass (lantern_glass), an eyebrow over it."""
    v = Clay((-2.0, 1.95), (-1.65, 1.65), (-1.65, 1.75), vox)
    v.add(v.meet(v.egg((.35, 0, 0), (2.2, 1.45, 1.45)), np.broadcast_to(1.0 - v.X, v.F.shape), .05)).add(v.rodx(0, 0, 1.55, .72, 1.18, .12), .03).cut(v.rodx(0, 0, 1.26, .8, 9), .05).cut(v.egg((.9, 0, 0), (1.6, 1.22, 1.22)), .02)
    v.add(v.meet(v.meet(v.rodx(0, 0, 1.68, .55, 1.80, .06), -v.rodx(0, 0, 1.55, -9, 9)), np.broadcast_to(v.Z - .62, v.F.shape), .04))
    v.add(v.rodx(0, 0, .34, -2.0, -1.3, .08), .08).cut(v.rodx(0, 0, .16, -9, -1.8), .02)
    for s in (1, -1):
        v.add(v.box((.80, 1.24), sorted((s * 1.44, s * 1.64)), (-.20, .20), .04)).cut(v.rody(1.02, 0, .08, *sorted((s * 1.55, s * 9))), .01)
    return v.mesh()


def lantern_glass(vox=.030):
    v = Clay((.6, 1.6), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(v.meet(v.egg((.1, 0, 0), (1.32, 1.9, 1.9)), v.rodx(0, 0, 1.25, .82, 9)))
    v.cut(np.broadcast_to(np.minimum(.030 - np.abs(((v.Y / .30 + .5) % 1 - .5) * .30), v.X - np.interp(np.hypot(v.Y, v.Z), [0, 1.25], [1.36, 1.02]).astype(np.float32)), v.F.shape), .012)
    return v.mesh()


# ================================================================ what stings, bites and goes off
def bomb(vox=.030):
    """The BOMBA: round, black, a brass neck and a fuse that is lit (bomb_neck, bomb_fuse, bomb_spark). Its star is on it so that you know whose it is."""
    v = Clay((-1.75, 1.75), (-1.80, 1.75), (-1.75, 1.75), vox)
    R = 1.6
    d = np.broadcast_to(np.sqrt(v.X ** 2 + v.Y ** 2 + v.Z ** 2), v.F.shape)
    v.add(R - d)
    s = v.side(K.star5((0, -.10), .92, .52))
    v.add(np.minimum(np.broadcast_to(s[:, None, :], v.F.shape), np.minimum(np.broadcast_to(-v.Y, v.F.shape), R + .10 - d)), .03)
    w = v.side(K.star5((0, -.10), .62, .52))
    v.cut(np.minimum(np.broadcast_to(w[:, None, :], v.F.shape), np.minimum(np.broadcast_to(-v.Y, v.F.shape), d - (R + .02))), .02)
    v.cut(np.minimum(np.broadcast_to(.028 - np.abs(v.X * .83 - v.Z * .55), v.F.shape), np.minimum(d - (R - .05), np.broadcast_to(v.Y - .1, v.F.shape))), .01)
    return v.mesh()


_neck = lambda p: at(p, turn=(0, 34, 0))


def bomb_neck(vox=.026):
    v = Vol((-.85, .85), (-.85, .85), (1.3, 2.2), vox)
    rz = lambda R, z0, z1, e=.05: v.meet(np.broadcast_to(np.float32(R) - np.hypot(v.X, v.Y), v.F.shape), np.minimum(v.Z - np.float32(z0), np.float32(z1) - v.Z), e)
    v.add(rz(.72, 1.35, 1.72, .06)).add(rz(.52, 1.6, 2.08, .06), .04).cut(rz(.30, 1.8, 9), .03)
    for x, y in ON(10, .75):
        v.cut(v.capsule((x, y, 1.3), (x, y, 1.8), .07), .02)
    return _neck(v.mesh())


def _fuse():
    return C3((0, 0, 1.8), (.02, 0, 2.3), (.30, -.05, 2.75), (.10, .05, 3.15), (.35, 0, 3.45))


def bomb_fuse():
    q = _fuse()
    s = np.linspace(0, 1, 160)
    c = np.c_[[np.interp(s, np.linspace(0, 1, len(q)), q[:, k]) for k in range(3)]].T
    return _neck(join([tube(c + .075 * np.c_[np.cos(s * 60 + p), np.sin(s * 60 + p), 0 * s], .085, 8) for p in (0, 2.09, 4.19)]))


def bomb_spark(seed=2):
    rng, c = np.random.default_rng(seed), _fuse()[-1]
    out = [_bead(c, .19)]
    for k in range(13):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        L = rng.uniform(.35, .68)
        out.append(tube([c + d * .1, c + d * L * .6, c + d * L], [.075, .045, .008], 7))
    return _neck(join(out))


def hornet(vox=.028):
    """The bee they make inside the gun: fat, striped (hornet_dark), two pairs of wings (hornet_wings), a sting like a drill bit. Flies along -x, seen from its side."""
    v = Clay((-2.4, 3.1), (-1.25, 1.25), (-1.45, 1.35), vox)
    v.add(v.egg((-1.35, 0, .12), (.72, .74, .70))).add(v.egg((-.35, 0, .22), (.82, .78, .76)), .10)
    for k, (x, r) in enumerate(((.62, .82), (1.10, .86), (1.56, .74), (1.98, .54))):
        v.add(v.egg((x, 0, .02 - .10 * k), (.36, r, r * .96), turn=12), .04)
    v.add(v.egg((2.3, 0, -.40), (.36, .30, .30)), .06)
    for s in (1, -1):
        v.cut(v.egg((-1.68, s * .52, .26), (.34, .26, .36), tip=0), .04)
        v.add(v.worm(C3((-1.95, s * .20, -.22), (-2.22, s * .16, -.42), (-2.10, s * .03, -.62)), np.linspace(.11, .04, 15)), .03)
    return v.mesh()


def hornet_dark(vox=.026):
    v = Clay((-2.9, 3.75), (-1.4, 1.4), (-1.75, 1.75), vox)
    for k, (x, r) in enumerate(((.86, .885), (1.33, .865), (1.77, .715))):
        v.add(v.egg((x, 0, -.03 - .10 * k), (.17, r, r * .96), turn=12))
    for s in (1, -1):
        v.add(v.egg((-1.62, s * .47, .27), (.33, .26, .34)))
        v.add(v.worm(C3((-1.75, s * .22, .70), (-2.05, s * .34, 1.22), (-2.60, s * .46, 1.42)), .065)).add(v.egg((-2.66, s * .47, 1.43), (.14, .13, .12)), .03)
        for x, L in ((-.85, -.30), (-.35, .15), (.10, .55)):
            v.add(v.worm(C3((x, s * .45, -.35), (x + L * .4, s * 1.02, -.72), (x + L, s * .85, -1.30), (x + L - .12, s * .92, -1.55)), np.linspace(.095, .045, 22)))
    t = np.linspace(0, 1, 40)
    v.add(v.worm(np.c_[2.45 + 1.15 * t, 0 * t, -.44 - .40 * t], .21 * (1 - t) + .012))
    th = t * 22
    v.add(v.worm(np.c_[2.45 + 1.0 * t, (.20 * (1 - t) + .01) * np.cos(th), -.44 - .35 * t + (.20 * (1 - t) + .01) * np.sin(th)], .05 * (1 - .7 * t)))
    return v.mesh()


def hornet_wings():
    out = []
    for s in (1, -1):
        for (L, w, t, x) in ((2.9, .92, 34, -.45), (2.0, .66, 14, .05)):
            v = Vol((-.1, L + .1), (-.08, .08), (-w, w), .024)
            P = spline([(0, .05), (L * .45, w * .74), (L * .88, w * .66), (L, .05), (L * .80, -w * .52), (L * .35, -w * .42), (0, -.10)], 8, closed=True)
            d = v.side(P)
            v.add(v.plate(d, np.where(d < .055, .050, .020).astype(np.float32), .008))
            for q in (((0, 0), (L * .5, .10), (L * .92, .18)), ((0, 0), (L * .45, -.12), (L * .78, -w * .30)), ((L * .30, .06), (L * .42, w * .40), (L * .62, w * .66)), ((L * .55, .11), (L * .62, -.10), (L * .60, -w * .40))):
                S = spline(q, 8)
                v.add(v.plate(S, .042, .008, width=.05))
            out.append(at(at(v.mesh(), turn=(s * -52, 0, 0)), (x, s * .22, .80), (0, -t, s * 16)))
    return join(out)


def bear(vox=.030):
    """Heavy Kuma: a bear's head with its mouth open, to go on the front of something. The hole in its throat goes right through."""
    v = Clay((-2.2, 2.2), (-2.3, 1.75), (-1.95, 2.2), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .30, .35), (1.55, 1.35, 1.40))).add(v.egg((0, -.55, .25), (.82, 1.05, .56)), .30)       # skull, muzzle
    v.add(v.egg((0, -1.0, .30), (.58, .66, .40)), .18).add(v.egg((0, -1.55, .50), (.34, .22, .24)), .05)    # nose
    v.cut(e((.15, -1.76, .47), (.09, .14, .07), yaw=20), .02)
    v.add(e((1.10, .45, 1.45), (.50, .28, .50), turn=22), .14).cut(e((1.10, .18, 1.45), (.30, .20, .31), turn=22), .06)       # ears
    v.add(w(C3((.12, -.78, .98), (.45, -.92, 1.14), (.86, -.66, 1.06), (1.18, -.30, .80)), np.linspace(.19, .13, 22)), .12)   # brows, angry
    v.cut(e((.58, -.92, .84), (.20, .20, .13), turn=-26), .05)
    v.add(e((1.02, -.15, -.35), (.60, .72, .62)), .28)                                                  # cheeks
    v.add(v.egg((0, -.45, -1.18), (.80, .98, .34)), .22).add(v.egg((0, -1.08, -1.22), (.50, .42, .26)), .12)   # jaw
    v.cut(v.egg((0, -1.05, -.48), (.62, 1.45, .50)), .08).cut(v.rody(0, -.45, .52, -9, 9), .08)          # mouth, and right through
    for s in (1, -1):
        for k in range(3):                                                                              # wrinkles up the nose
            v.cut(v.worm(C3((s * .10, -1.36 + .22 * k, .72 + .05 * k), (s * .30, -1.26 + .22 * k, .74 + .06 * k), (s * .46, -1.10 + .22 * k, .60 + .06 * k)), .030), .025)
    th = np.linspace(-2.7, -.44, 13)                                                                    # a ruff, in points
    for k, a in enumerate(th):
        c, s = math.cos(a), math.sin(a)
        L = 1.98 if k % 2 else 1.80
        v.add(v.worm([(1.15 * c, .62, .25 + 1.2 * s), (1.50 * c, .55, .25 + 1.55 * s), (L * c, .42, .20 + L * s)], [.42, .30, .03]), .12)
    v.cut(np.broadcast_to(v.Y - 1.35, v.F.shape), .05)
    return v.mesh()


def bear_teeth(vox=.024):
    """His own, all of them."""
    v = Clay((-.9, .9), (-1.85, -.3), (-1.2, .15), vox)
    for s in (1, -1):
        for a, b, r in (((.44, -1.30, -.02), (.46, -1.38, -.62), .15), ((.40, -1.22, -.98), (.43, -1.32, -.42), .13), ((.20, -1.50, -.02), (.20, -1.53, -.24), .07), ((.0, -1.54, -.02), (.0, -1.56, -.22), .06), ((.17, -1.30, -1.0), (.17, -1.33, -.80), .06),
                       ((.56, -.92, -.05), (.57, -.95, -.32), .10), ((.60, -.55, -.08), (.60, -.57, -.32), .10), ((.54, -.85, -.88), (.55, -.87, -.62), .09)):
            v.add(v.worm([(s * a[0], a[1], a[2]), (s * b[0], b[1], b[2])], [r, r * .18]), .03)
    return v.mesh()


def bear_eyes():
    return join([_bead((s * .58, -.86, .815), .135) for s in (1, -1)])


# name: (its solid, its material on the sheet, blood on it 0..1)
_open = lambda f: (lambda: at(f(), turn=(24, 0, 0)))            # tipped so that you see into it / the slots / the fan
_tip = lambda f, a: (lambda: at(f(), turn=(a, 0, 0)))
SHEET = dict(chest=(_open(chest), 'chest_wood', 0), windskull=(windskull, 'buster_red', 0), bonekey=(bonekey, 'chrome_trim', 0), big_gem=(big_gem, 'sky_cut', 0), bear=(bear, 'kuma_teal', 0), hornet=(hornet, 'hornet_amber', 0),
             twin=(_tip(twin, 38), 'buster_red', 0), grapnel=(grapnel, 'treasure_gold', 0), stake=(stake, 'chrome_trim', 0), bcell=(bcell, 'hornet_amber', 0), snail=(snail, 'rally_white', 0), pipes=(_tip(pipes, 62), 'chrome_trim', 0),
             dial=(dial, 'chrome_trim', 0), lantern=(lantern, 'rally_white', 0), bomb=(bomb, 'ink_steel', 0))
WITH = dict(bear=[('bear_teeth', bear_teeth, 'tooth'), ('bear_eyes', bear_eyes, 'heat')], chest=[('chest_gold', _open(chest_gold), 'treasure_gold'), ('chest_coins', _open(chest_coins), 'treasure_gold'), ('chest_gems', _open(chest_gems), 'ruby_cut')], windskull=[('wind_base', wind_base, 'treasure_gold'), ('wind_jewel', wind_jewel, 'ruby_cut'), ('wind_dome', wind_dome, 'treasure_gold')], big_gem=[('gem_claw', gem_claw, 'treasure_gold')],
            hornet=[('hornet_dark', hornet_dark, 'ink_steel'), ('hornet_wings', hornet_wings, 'chrome_trim')], twin=[('twin_heat', _tip(twin_heat, 38), 'heat')], stake=[('stake_pads', stake_pads, 'kuma_teal')], bcell=[('cell_honey', cell_honey, 'honey')], snail=[('snail_wheel', snail_wheel, 'chrome_trim')],
            dial=[('dial_face', dial_face, 'ink_steel'), ('dial_marks', dial_marks, 'headlamp'), ('dial_needle', dial_needle, 'heat')], lantern=[('lantern_glass', lantern_glass, 'headlamp')], bomb=[('bomb_neck', bomb_neck, 'treasure_gold'), ('bomb_fuse', bomb_fuse, 'cord'), ('bomb_spark', bomb_spark, 'heat')])


# ================================================================ what this mod would put on a gun. Each stands on its own (0, 0, 0): forge2/mounts.py, PLACES
def side_pipes(vox=.030):
    """A race car's exhaust on the end of a barrel: a chrome collar, two pipes a side that sweep back and out. The bore goes straight on."""
    v = Vol((-.1, 4.3), (-1.2, 1.2), (-1.2, 1.2), vox)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [0, .4, .7, 2.8, 3.3, 4.2], [.82, .82, 1.0, 1.0, .74, .92]), 0, 4.2, .07))
    for x in (.18, .38, 3.35):
        v.cut(_tube(v, .72, 9, x - .035, x + .035), .012)
    for k in range(2):
        for s in (1, -1):
            v.cut(v.capsule((1.45 + k * .95, 0, 0), (1.10 + k * .95, s * 1.4, 0), .30), .03)
    v.cut(v.rodx(0, 0, lambda x: np.interp(x, [0, 3.3, 4.2], [.46, .46, .78]), -1, 9), .04)
    out = [v.mesh()]
    for k in range(2):
        for s in (1, -1):
            q = C3((1.30 + k * .95, s * .82, 0), (1.12 + k * .95, s * 1.45, .02), (.55 + k * .95, s * 1.86, .10), (-.50 + k * .95, s * 2.02, .22), (-1.15 + k * .95, s * 2.12, .42))
            r = np.interp(np.linspace(0, 1, len(q)), [0, .8, 1], [.40, .40, .47])
            out.append(_pipe(q, r, r - .085))
    return join(out)


def speedo(vox=.026):
    """The speed meter with its middle knocked out: a chrome ring on a stalk, you aim through it. Foot z = 0, middle z = 2.0."""
    v = Vol((-1.5, 1.3), (-1.55, 1.55), (-.05, 3.6), vox)
    v.add(v.box((-1.3, 1.1), (-.62, .62), (0, .34), .08)).add(v.box((-.35, .45), (-.30, .30), (.2, .9), .08), .08)
    v.add(v.rodx(0, 2.0, 1.36, -.45, .55, .14)).add(v.rodx(0, 2.0, 1.46, -.52, -.22, .10), .04).cut(v.rodx(0, 2.0, .74, -9, 9), .05).cut(_tube(v, .84, 1.24, -9, -.30, .02, 0, 2.0), .03)
    for x in (-1.0, .82):
        v.cut(v.rody(x, .17, .09, -9, 9), .015)
    v.add(v.rodx(0, .52, .16, -.62, -.2, .04)).cut(v.box((-9, -.55), (-.10, .10), (.50, .54)), .008)
    return v.mesh()


def speedo_marks():
    out = []
    for k in range(17):
        a = math.radians(235 - k * 18.1)
        big = k % 4 == 0
        out.append(at(_brick((-.325, -.285), (.88, 1.20) if big else (1.02, 1.20), (-.050, .050) if big else (-.024, .024), .008, .014), (0, 0, 2.0), (math.degrees(a), 0, 0)))
    return join(out)


def speedo_aim():
    """Three needles that nearly meet, and a red bead they point at."""
    out = [_bead((0, 0, 2.0), .062)]
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        if a != 90:
            out.append(tube([(0, .80 * c, 2 + .80 * s), (0, .20 * c, 2 + .20 * s)], [.060, .018], 8))
    return join(out)


def rally_lamp():
    """One headlight, on a bracket. Foot y = 0, stands out to +y, shines ahead."""
    v = Vol((-1.1, 1.1), (-.05, 1.25), (-.75, .75), .026)
    v.add(v.box((-.95, .95), (0, .28), (-.62, .62), .07)).add(v.box((-.30, .30), (.1, 1.2), (-.30, .30), .08), .10).cut(v.rodx(.62, 0, .13, -9, 9), .02)
    for x in (-.68, .68):
        v.add(v.rody(x, 0, .17, .2, .38, .04)).cut(v.box((x - .12, x + .12), (.34, 9), (-.025, .025)), .008)
    return join([v.mesh(), at(lantern(.036), (0, 2.05, 0), scale=.72)])


def rally_glass():
    return at(lantern_glass(.034), (0, 2.05, 0), scale=.72)


def hive(vox=.032):
    """A straw skep under the barrel, wound in coils, a brass door at the front where they come out. Its top is z = 0."""
    v = Clay((-3.4, 3.9), (-1.65, 1.65), (-3.5, .05), vox)
    z = -1.78
    for k in range(13):
        x = -2.7 + k * .42
        r = 1.30 * math.sqrt(max(.10, 1 - ((x - .9) / 4.1) ** 2)) if x < .9 else 1.30
        t = np.hypot(v.X - x, np.hypot(v.Y, v.Z - z) - (r - .17))
        v.add(np.broadcast_to(.26 - t, v.F.shape), .03)
    v.add(v.rodx(0, z, lambda x: np.where(x < .9, 1.12 * np.sqrt(np.clip(1 - ((x - .9) / 4.0) ** 2, .05, 1)), 1.12), -2.8, 2.4))
    for k in range(26):                                                                                 # it is straw: bindings slant across every coil
        a = 2 * math.pi * k / 26
        t, o = _around(v, a, 0, z)
        v.cut(np.broadcast_to(np.minimum(.035 - np.abs(t - (v.X % .42 - .21) * .5), np.minimum(o - .4, np.hypot(v.Y, v.Z - z) - 1.10)), v.F.shape), .02)
    v.cut(v.rodx(0, z, .62, 1.0, 9), .04)
    return v.mesh()


def hive_brass(vox=.028):
    z = -1.78
    v = Vol((-2.4, 3.95), (-1.5, 1.5), (-3.3, .02), vox)
    v.add(v.rodx(0, z, 1.22, 2.35, 2.75, .08)).add(v.rodx(0, z, .82, 2.6, 3.75, .06)).add(v.rodx(0, z, .94, 3.45, 3.80, .06)).cut(v.rodx(0, z, .60, -9, 9), .03)
    for y, q in ON(8, 1.04):
        v.add(v.rodx(y, z + q, .10, 2.7, 2.84, .03))
    for x in (-1.5, 1.3):
        v.add(v.box((x - .32, x + .32), (-.44, .44), (-.62, -.02), .06)).cut(v.rody(x, -.26, .11, -9, 9), .015)
    for k in range(3):                                                                                  # bars, so that they come out one at a time
        v.add(v.box((3.40, 3.52), (-.66, .66), (z - .42 + .42 * k - .045, z - .42 + .42 * k + .045), .02))
    return v.mesh()


def hive_glow():
    return turned([(1.05, 0), (1.05, .50), (2.9, .50), (3.1, 0)], (0, 0, -1.78), n=40)


def more_honey():
    """A second cell, clipped on under the first."""
    return at(bcell(), (0, 0, -1.90))


def more_glow():
    return at(cell_honey(), (0, 0, -1.90))


def bumper(vox=.032):
    """The back end of a car to lean on: a chrome bumper with its overriders, on two springs (bumper_springs), a plate where it bolts on. Its front is x = 0 and it goes back."""
    v = Vol((-7.2, .1), (-1.15, 1.15), (-4.2, 1.7), vox)
    v.add(v.box((-.75, 0), (-.55, .55), (-1.0, .95), .08))
    for z in (.40, -.55):
        v.add(v.rodx(0, z, .24, -5.7, -.5, .03)).add(v.rodx(0, z, .46, -1.15, -.7, .05)).add(v.rodx(0, z, .46, -5.6, -5.05, .05))
    P = spline([(-5.95, 1.55), (-6.12, .8), (-6.18, -.9), (-6.05, -2.4), (-5.55, -3.7)], 10)
    v.add(v.plate(P, v.map(lambda x, z: .98 - .10 * np.abs((z + 1.1) / 2.6) ** 4), .16, width=.62))
    for s in (1, -1):
        v.cut(v.meet(v.plate(P[5:-5], .05, .0, y=s * .36, width=1.4), np.broadcast_to(-6.24 - v.X + np.interp(v.z, [-3.7, -2.4, -.9, .8, 1.55], [.58, .10, .0, .06, .22]).astype(np.float32)[None, None, :], v.F.shape)), .03)
    for z in (.75, -1.75):                                                                              # overriders
        v.add(v.box((-6.75 + (.12 if z < 0 else 0), -5.8), (-.20, .20), (z - .34, z + .34), .13), .08)
    v.add(v.plate([(-5.7, -.4), (-5.2, -.4), (-5.0, -2.2), (-5.4, -2.9), (-5.75, -2.6)], .26, .06), .05)
    for z in (-.05,):
        for y in (.34, -.34):
            v.add(v.rody(-.38, z, .14, *sorted((math.copysign(.5, y), math.copysign(.66, y))), .04))
    return v.mesh()


def bumper_springs():
    return join([at(spring(.36, .085, 9, 3.85), (-5.02, 0, z)) for z in (.40, -.55)])


def _hang(p):
    return at(p, (0, 0, -2.15), (0, 0, 90), scale=.52)


def wind_ring():
    """What it hangs by."""
    return join([at(ring(.26, .055), (0, 0, -.28), (0, 0, 0)), at(ring(.20, .05, .26), (0, 0, -.74), (0, 0, 90)), _bead((0, 0, -.98), .08)])


ATTACH = dict(
    side_pipes=dict(tag='Side Pipes', place='muzzle', size=2, does=dict(kick=.6, spread=.9, long=4.2), parts=[('body', side_pipes, 'chrome_trim', 0)]),
    grapnel=dict(tag='Hunter\'s Hook', place='muzzle', size=2, does=dict(blade=50, long=1), parts=[('body', lambda: hook(), 'treasure_gold', 0), ('ring', lambda: hook_ring(), 'grip_maroon', 0)]),
    speed_sight=dict(tag='Speed Sight', place='top', size=1, does=dict(sight=(0, 0, 2.0), spread=.8), parts=[('body', speedo, 'chrome_trim', 0), ('marks', speedo_marks, 'headlamp', 0), ('aim', speedo_aim, 'heat', 0)]),
    rally_lamp=dict(tag='Rally Lamp', place='side', size=1, does=dict(light=1), parts=[('body', rally_lamp, 'rally_white', 0), ('glass', rally_glass, 'headlamp', 0)]),
    beehive=dict(tag='Beehive', place='under', size=2, alive='pulse', does=dict(fires='PlasmaBall', ammo='Cell', use=3, wait=10), parts=[('body', hive, 'hornet_amber', 0), ('brass', hive_brass, 'treasure_gold', 0), ('glow', hive_glow, 'honey', 0)]),
    more_honey=dict(tag='More Honey', place='magazine', size=1, does=dict(more=25), parts=[('body', more_honey, 'hornet_amber', 0), ('glow', more_glow, 'honey', 0)]),
    bumper=dict(tag='Bumper', place='stock', size=2, does=dict(kick=.45), parts=[('body', bumper, 'chrome_trim', 0), ('springs', bumper_springs, 'buster_red', 0)]),
    windup=dict(tag='Wind-up Friend', place='charm', size=1, does=dict(), parts=[('body', lambda: _hang(windskull()), 'buster_red', 0), ('base', lambda: _hang(wind_base()), 'treasure_gold', 0), ('jewel', lambda: _hang(wind_jewel()), 'ruby_cut', 0), ('dome', lambda: _hang(wind_dome()), 'treasure_gold', 0), ('ring', wind_ring, 'treasure_gold', 0)]))


def hook(vox=.026):
    """The harpoon's head, cut open: four gold hooks folded forward round a bore that stays free. x = 0 is the end of the barrel."""
    v = Clay((-1.2, 4.6), (-2.0, 2.0), (-2.0, 2.0), vox)
    v.add(v.rodx(0, 0, .98, .55, 1.35, .08)).add(v.rodx(0, 0, .84, -1.0, 1.1, .06))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        q = C3((.9, .90 * c, .90 * s), (1.6, 1.34 * c, 1.34 * s), (2.7, 1.40 * c, 1.40 * s), (3.7, 1.05 * c, 1.05 * s), (4.45, .72 * c, .72 * s))
        v.add(v.worm(q, np.interp(np.linspace(0, 1, len(q)), [0, .5, 1], [.27, .24, .02])), .10)
        q = C3((3.55, 1.12 * c, 1.12 * s), (3.15, 1.52 * c, 1.52 * s), (2.65, 1.78 * c, 1.78 * s))
        v.add(v.worm(q, np.linspace(.17, .015, len(q))), .06)
    return v.cut(v.rodx(0, 0, .50, -9, 9), .05).mesh()


def hook_ring(vox=.024):
    v = Vol((-.95, .55), (-1.15, 1.15), (-1.15, 1.15), vox)
    v.add(_tube(v, .80, 1.04, -.85, .48, .06))
    for x in np.arange(-.62, .35, .22):
        v.cut(_tube(v, .97, 9, x - .045, x + .045), .02)
    return v.mesh()
