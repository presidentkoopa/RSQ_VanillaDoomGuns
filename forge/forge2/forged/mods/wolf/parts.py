"""Castle Wolfenstein's fittings, sculpted: what stands in its niches, hangs in its cellars, opens its doors and lies in its treasury. Only its own.
In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.wolf import parts as P
    P.wolf()  P.gatling()  ...              each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)

ATTACH is what the castle would hang on a gun: x ahead, y left, z up, standing on (0, 0, 0) as forge2/mounts.py says."""
import math

import numpy as np

from ...kit.bin import at, chain, tube
from ...kit.solids import join, spline
from ..mud import TAU, Mud, ball
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
ring = lambda n, r, turn=0.0: [(r * math.sin(TAU * k / n + turn), r * math.cos(TAU * k / n + turn)) for k in range(n)]


# ================================================================ the hall
def eagle(vox=.030):
    """Come down on a stone with its wings still up, looking to one side."""
    v = Mud((-2.35, 2.35), (-1.25, 1.35), (-2.15, 2.45), vox)
    e, w = v.eggs, v.worms
    v.add(v.box((-1.05, 1.05), (-.75, .85), (-2.1, -1.28), .10))                                       # the stone
    for z in (-1.70,):
        v.cut(v.box((-9, 9), (-9, 9), (z - .025, z + .025)), .02)
    for x in (-.35, .45):
        v.cut(v.box((x - .02, x + .02), (-9, 9), (-1.70, -1)), .02)
    v.cut(v.box((.02, .06), (-9, 9), (-3, -1.70)), .02)
    v.add(v.egg((0, .02, -.02), (.58, .56, .98), tip=-8), .05)                                         # body
    v.add(v.worm(C3((0, -.05, .55), (0, -.14, 1.0), (-.04, -.12, 1.30)), np.linspace(.42, .33, 15)), .15)
    v.add(v.egg((-.05, -.14, 1.42), (.33, .36, .30)), .08)
    v.add(v.worm(C3((-.22, -.24, 1.46), (-.48, -.34, 1.47), (-.68, -.40, 1.32), (-.66, -.38, 1.12)), np.linspace(.18, .025, 22)), .06)      # beak, to its right
    v.cut(v.worm(C3((-.60, -.52, 1.30), (-.45, -.50, 1.33), (-.30, -.48, 1.33)), .02), .01)
    for c in ((-.24, -.43, 1.52), (-.33, .02, 1.52)):
        v.cut(v.egg(c, (.075, .07, .06)), .015), v.add(v.egg((c[0] + .02, c[1] + .035, c[2]), (.055, .055, .05)))
    v.add(v.worm(C3((-.40, -.42, 1.60), (-.22, -.46, 1.64), (.0, -.40, 1.56)), .055), .03)
    rng = np.random.default_rng(4)
    for z in np.arange(-.70, 1.18, .19):                                                               # its breast, in small feathers
        h = np.interp(z, [-.8, .0, .6, 1.2], [.42, .60, .50, .36])
        for k in range(-3, 4):
            a = k * .36 + (.18 if int(round(z / .19)) % 2 else 0)
            y0 = np.interp(z, [-.8, 0, .6, 1.2], [.04, .02, -.06, -.13])
            v.add(v.egg((h * math.sin(a), y0 - h * .97 * math.cos(a), z), (.105, .055, .145), tip=-14, yaw=math.degrees(a) * .7), .012)
    for s in (1, -1):
        root = np.array([s * .42, .12, .55])
        elbow, wrist = np.array([s * 1.05, .30, .90]), np.array([s * 1.35, .18, 1.62])
        v.add(v.worm(C3(root, elbow, wrist), np.linspace(.30, .17, 15)), .10)
        for row, (n, L0, L1, r, y) in enumerate(((9, 1.05, 1.62, .15, .32), (8, .62, .95, .145, .20), (7, .36, .52, .13, .08))):
            for k in range(n):
                t = k / (n - 1)
                o = root * (1 - t) * (1 - t) + 2 * elbow * t * (1 - t) + wrist * t * t
                a = math.radians(-62 + 128 * t ** 1.15)                                                # from hanging at the shoulder to straight up at the tip
                d = np.array([s * math.cos(a) * .92, .10, math.sin(a)])
                L = L0 + (L1 - L0) * math.sin(math.pi * (.15 + .75 * t))
                p = o + np.array([0, y - .1, 0])
                v.add(v.worm([p, p + d * L * .5, p + d * L * .86, p + d * L], [r * .8, r, r * .85, r * .30]), .012)
                v.cut(v.worm([p + d * L * .35 + (0, -r * .98, 0), p + d * L * .93 + (0, -r * .72, 0)], .018), .01)
        v.add(v.worm(C3((s * .28, -.05, -.62), (s * .42, -.18, -.95), (s * .40, -.30, -1.20)), np.linspace(.30, .12, 15)), .10)      # legs in breeches, talons over the edge
        for q in (-.55, 0, .55):
            v.add(v.worm(C3((s * .40, -.32, -1.18), (s * .40 + .22 * math.sin(q), -.62, -1.14), (s * .40 + .30 * math.sin(q), -.84, -1.36)), np.linspace(.085, .025, 15)), .03)
    for k in range(-2, 3):                                                                            # tail, behind the stone
        v.add(v.worm([(k * .10, .55, -.70), (k * .22, .98, -1.40), (k * .28, 1.10, -2.0)], [.13, .15, .05]), .02)
    return v.mesh()


def wolf(vox=.030):
    """The gatepost's: ears back, mouth open, a ruff round its neck (wolf_teeth)."""
    v = Mud((-2.0, 2.0), (-2.45, 1.45), (-2.15, 2.15), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .35), (.92, .98, .82)))
    v.add(v.egg((0, -.45, .78), (.62, .62, .42), tip=-14), .15)                                        # brow
    v.add(v.worm(C3((0, -.60, .52), (0, -1.25, .36), (0, -1.88, .26)), [.52] * 5 + list(np.linspace(.50, .33, 10))), .16)      # muzzle
    v.add(v.egg((0, -2.02, .36), (.30, .26, .20)), .08)
    v.cut(e((.17, -2.22, .34), (.08, .14, .055), turn=14), .02)
    v.cut(v.worm([(0, -2.32, .40), (0, -2.24, .06)], .03), .02)
    v.add(v.worm(C3((0, -.20, -.52), (0, -.95, -.78), (0, -1.52, -.72)), np.linspace(.50, .29, 15)), .14)      # jaw
    v.cut(v.egg((0, -1.45, -.28), (.40, 1.05, .30), tip=10), .05)
    v.add(v.worm(C3((0, -.55, -.42), (0, -1.15, -.54), (0, -1.62, -.44), (0, -1.86, -.24)), [.24] * 10 + list(np.linspace(.23, .06, 12))), .03)      # tongue
    v.cut(e((.44, -.88, .62), (.24, .22, .125), turn=-24), .04)
    v.add(e((.45, -.74, .61), (.15, .13, .10)))
    v.cut(e((.46, -.89, .61), (.04, .05, .085)), .01)
    v.add(w(C3((.14, -1.10, .72), (.46, -.94, .88), (.84, -.55, .92)), np.linspace(.13, .08, 15)), .06)
    for k in range(4):                                                                                # its lip drawn up in folds
        v.cut(w(C3((.16, -1.86 + .20 * k, .50 + .06 * k), (.36, -1.80 + .20 * k, .30 + .04 * k), (.44, -1.72 + .20 * k, .10)), .032), .02)
    for s in (1, -1):                                                                                 # ears
        v.add(v.hull([(s * .38, -.22, .95), (s * .98, .02, .82), (s * .50, .42, .98), (s * .96, .42, .90), (s * 1.02, .30, 2.02), (s * .92, .22, 1.95)]), .10)
        v.cut(v.hull([(s * .50, -.34, 1.02), (s * .92, -.16, .95), (s * .72, .16, 1.05), (s * .98, .16, 1.75), (s * 1.0, .02, 1.60)]), .04)
    rng = np.random.default_rng(7)
    for row in range(3):                                                                              # the ruff: locks lying back
        n = 13 - row
        for k in range(n):
            a = -math.pi * .80 + math.pi * 1.60 * k / (n - 1) + math.pi
            c, s = math.sin(a), math.cos(a)
            r0, y0 = .82 + .16 * row, .05 + .34 * row
            L = .85 + rng.uniform(-.12, .16)
            p = np.array([c * r0, y0, s * r0 * .95 + .10])
            v.add(v.worm(C3(p, p + (c * L * .45, .16, s * L * .45 - .05), p + (c * L * .86, .30, s * L * .82 - .16)), np.linspace(.23, .035, 15)), .05)
    return v.mesh()


def wolf_teeth(bore=0.0, vox=.024):
    v = Mud((-.62, .62), (-2.25, -.65), (-.80, .35), vox)
    for x, y, z, h, r in ((.30, -1.86, .02, .46, .095), (.12, -1.98, .04, .17, .06), (.36, -1.55, -.02, .22, .07), (.38, -1.28, -.04, .24, .08), (.40, -1.02, -.06, .20, .08)):
        v.add(v.worms([(x, y, z + .12), (x, y - .02, z - h * .5), (x * .96, y + .05, z - h)], [r, r * .72, .012]))
    for x, y, z, h, r in ((.24, -1.66, -.62, .38, .085), (.10, -1.72, -.62, .14, .055), (.31, -1.38, -.66, .20, .07), (.35, -1.10, -.68, .20, .075)):
        v.add(v.worms([(x, y, z - .06), (x * 1.02, y - .02, z + h)], [r, .012]))
    if bore:
        v.cut(v.rody(0, -.28, bore, -5, 5), .01)
    return v.mesh()


def visor(vox=.030):
    """Off the armour that stands in every corridor. Nobody is in it, they say."""
    v = Mud((-1.35, 1.35), (-1.75, 1.35), (-1.95, 1.9), vox)
    shell = v.egg((0, .08, .45), (1.05, 1.18, 1.22))
    v.add(shell)
    v.add(v.worm(C3((0, -1.10, .55), (0, -.55, 1.40), (0, .30, 1.70), (0, 1.0, 1.15), (0, 1.22, .40)), .095), .06)      # comb
    v.add(v.egg((0, -.30, -.02), (.98, 1.18, .72)), .05)
    v.add(v.hull([(-.92, -.35, .52), (.92, -.35, .52), (-.92, -.30, -.72), (.92, -.30, -.72), (0, -1.62, .02), (0, -1.36, .42), (0, -1.20, -.72), (-.8, .5, .4), (.8, .5, .4), (-.8, .5, -.6), (.8, .5, -.6)]), .05)       # the visor comes to a snout
    v.cut(v.hull([(-.86, -9, .56), (-.05, -9, .50), (-.86, -9, .68), (-.05, -9, .62), (-.86, -.4, .56), (-.05, -.4, .50), (-.86, -.4, .68), (-.05, -.4, .62)]), .02), v.cut(v.hull([(.86, -9, .56), (.05, -9, .50), (.86, -9, .68), (.05, -9, .62), (.86, -.4, .56), (.05, -.4, .50), (.86, -.4, .68), (.05, -.4, .62)]), .02)
    for s in (1, -1):
        for k in range(4):                                                                            # breaths, on both sides of the snout
            for j in range(3):
                x, z = s * (.24 + .15 * k), .16 - .17 * j - .04 * k
                v.cut(v.capsule((x, -2.2, z), (x + s * .3, -.6, z), .042), .012)
        v.add(v.rodx(-.05, .42, .19, .92, 1.16, .04) if s > 0 else v.rodx(-.05, .42, .19, -1.16, -.92, .04), .03)
        v.cut(v.rodx(-.05, .42, .06, 1.10, 2) if s > 0 else v.rodx(-.05, .42, .06, -2, -1.10), .01)
    v.add(v.lathe([(-1.85, 1.16), (-1.72, 1.12), (-1.30, .86), (-.75, .88), (-.5, .96)], (0, .12), squash=1.08), .06)      # gorget, in plates
    for z in (-.98, -1.26, -1.54):
        v.cut(v.hoop((0, .12, z), np.interp(-z, [.75, 1.30, 1.72], [.90, .88, 1.05]), .028, 'z', 1.08), .02)
    for x, y in ring(14, 1.10):
        v.add(v.egg((x, .12 + y * 1.08, -1.72), (.055, .055, .055)), .01)
    v.cut(v.egg((0, .08, .40), (.90, 1.02, 1.06))), v.cut(v.lathe([(-9, .98), (-1.7, .98), (-1.30, .74), (-.3, .78)], (0, .12), squash=1.08), .02), v.cut(v.egg((0, -.55, .02), (.70, .62, .44)))
    return v.mesh()


# ================================================================ the prison
def niche(vox=.034):
    """Blue stones, an arch, and who is in it."""
    rng = np.random.default_rng(3)
    v = Mud((-2.15, 2.15), (-1.05, .75), (-2.15, 2.25), vox)
    n = 7
    for k in range(n):
        a0, a1 = math.pi * k / n + .035, math.pi * (k + 1) / n - .035
        q = 2.0 if k != n // 2 else 2.18
        y = -.62 + rng.uniform(-.06, .06) - (.12 if k == n // 2 else 0)
        P = [(-r * math.cos(a), yy, .10 + r * math.sin(a)) for r in (1.20, q) for a in (a0, a1) for yy in (y, .6)]
        v.add(v.hull(P), .0)
    for s in (1, -1):
        for j in range(3):
            z1 = .04 - .60 * j
            x = 1.98 if j % 2 else 1.80
            y = -.62 + rng.uniform(-.06, .06)
            v.add(v.box(sorted((s * 1.20, s * x)), (y, .6), (z1 - .54, z1), .06))
    v.add(v.box((-2.08, 2.08), (-.86, .6), (-2.08, -1.80), .07))
    v.add(v.box((-1.4, 1.4), (.30, .68), (-1.9, 1.5), .02))                                           # the back of it
    k = .82                                                                                          # a head like the walls': square, all brow and jaw
    c = np.array([0, -.10, -.52])
    E = lambda p, r, s=0.0, **o: v.add(v.eggs(c + np.array(p) * k, np.array(r) * k, **o), s)
    X = lambda p, r, s=.04, **o: v.cut(v.eggs(c + np.array(p) * k, np.array(r) * k, **o), s)
    v.add(v.egg(c + np.array((0, .15, .55)) * k, np.array((1.02, 1.0, .92)) * k)), v.add(v.box((c[0] - .60 * k, c[0] + .60 * k), (c[1] - .72 * k, c[1] + .3 * k), (c[2] - .95 * k, c[2] + .35 * k), .16), .14)
    v.add(v.box((c[0] - .52 * k, c[0] + .52 * k), (c[1] - .80 * k, c[1] + .2 * k), (c[2] - 1.36 * k, c[2] - .86 * k), .14), .06)
    E((.78, -.42, .02), (.26, .30, .22), .12)
    v.add(v.worms([c + np.array(p) * k for p in ((.08, -.86, .42), (.42, -.90, .52), (.86, -.55, .40))], .15 * k), .08)
    X((.40, -.92, .10), (.29, .42, .25), turn=-8)
    v.cut(v.hull([c + np.array(p) * k for p in ((0, -1.3, .02), (-.16, -1.3, -.38), (.16, -1.3, -.38), (0, -.5, .02), (-.16, -.5, -.38), (.16, -.5, -.38))]), .03)
    v.cut(v.worm([c + np.array(p) * k for p in ((-.50, -.86, -.80), (0, -.90, -.83), (.50, -.86, -.80))], .055), .02)
    for x in np.linspace(-.40, .40, 6):
        v.cut(v.worm([c + np.array(p) * k for p in ((x, -.86, -.56), (x, -.88, -1.06))], .032), .015)
    return v.mesh()


def cell_door(vox=.030):
    """Bars in a frame (cell_lock: the box that keeps it)."""
    v = Mud((-1.6, 1.6), (-.45, .45), (-2.15, 2.15), vox)
    v.add(v.box((-1.5, 1.5), (-.22, .22), (-2.05, 2.05), .05)), v.cut(v.box((-1.22, 1.22), (-9, 9), (-1.78, 1.78)), .04)
    for k in range(5):
        x = -.88 + .44 * k
        v.add(v.worm([(x, 0, -1.9), (x, 0, 1.9)], .115))
    for z in (-1.05, 1.15):
        v.add(v.box((-1.35, 1.35), (-.085, .085), (z - .13, z + .13), .03))
        for k in range(5):
            v.add(v.egg((-.88 + .44 * k, 0, z), (.17, .20, .13)), .03), v.add(v.egg((-.66 + .44 * k if k < 4 else 1.10, -.09, z), (.05, .05, .05)), .01)
    for z in (-1.2, 1.2):                                                                              # hinges
        v.add(v.worm([(-1.50, -.16, z - .24), (-1.50, -.16, z + .24)], .13), .02), v.add(v.box((-1.45, -.95), (-.26, -.14), (z - .11, z + .11), .03), .02)
        for q in (-.10, .10):
            v.cut(v.hoop((-1.50, -.16, z + q), .135, .018, 'z'), .008)
    return v.mesh()


def cell_lock(vox=.024):
    v = Mud((.55, 1.75), (-.62, .5), (-.85, .85), vox)
    v.add(v.box((.68, 1.60), (-.46, .36), (-.66, .66), .06)), v.add(v.box((.76, 1.52), (-.52, -.4), (-.58, .58), .03), .01)
    v.cut(v.rody(1.14, .16, .125, -9, -.18), .02), v.cut(v.hull([(1.085, -9, .16), (1.195, -9, .16), (1.04, -9, -.26), (1.24, -9, -.26), (1.085, -.18, .16), (1.195, -.18, .16), (1.04, -.18, -.26), (1.24, -.18, -.26)]), .015)
    v.add(v.hoop((1.14, -.52, .04), .30, .030, squash=1.35), .015)
    for x in (.84, 1.44):
        for z in (-.48, .48):
            v.add(v.egg((x, -.52, z), (.065, .05, .065)), .01)
    return v.mesh()


def cage(vox=.030):
    """Hung over the well. What is left of the last ones (cage_bones)."""
    v = Mud((-1.35, 1.35), (-1.35, 1.35), (-2.2, 2.45), vox)
    n = 10
    for x, y in ring(n, 1.12):
        v.add(v.worm(C3((x, y, -1.75), (x * 1.02, y * 1.02, -.6), (x, y, .85), (x * .72, y * .72, 1.45), (x * .22, y * .22, 1.78)), .062), .02)
    for z, r in ((-1.75, 1.14), (-.45, 1.16), (.85, 1.14)):
        v.add(v.meet(v.lathe([(z - .12, r), (z + .12, r)]), -v.lathe([(z - .2, r - .09), (z + .2, r - .09)]), .02), .02)
        for x, y in ring(n, r):
            v.add(v.egg((x, y, z), (.055, .055, .055)), .01)
    v.add(v.lathe([(-1.95, .9), (-1.86, 1.16), (-1.74, 1.16)]), .02)
    v.add(v.lathe([(1.66, .30), (1.84, .34), (1.95, .14), (2.02, .10)]), .03), v.add(v.hoop((0, 0, 2.18), .17, .055), .02)
    return v.mesh()


def _head(v, c, k, turn):
    """A small skull, for heaps."""
    a = math.radians(turn)
    f = lambda x, y, z: np.asarray(c, float) + k * np.array([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z])
    g = lambda p, r: v.egg(f(*p), np.array(r) * k, yaw=turn)
    v.add(g((0, .18, .30), (.86, 1.0, .82))), v.add(g((0, -.42, -.30), (.52, .50, .55)), .12 * k)
    for s in (1, -1):
        v.cut(g((s * .38, -.98, .06), (.30, .52, .29)), .02), v.add(g((s * .60, -.52, -.18), (.18, .22, .14)), .06 * k)
    v.cut(g((0, -1.0, -.28), (.15, .36, .20)), .015)
    for x in (-.24, -.08, .08, .24):
        v.cut(v.worm([f(x, -.86, -.58), f(x, -.86, -.92)], .028 * k), .008)


def cage_bones(vox=.030):
    v = Mud((-1.08, 1.08), (-1.08, 1.08), (-1.85, .55), vox)
    for c, k, t in (((-.42, -.38, -1.18), .50, 20), ((.48, -.30, -1.20), .47, -28), ((0, .48, -1.18), .50, 170), ((-.52, .32, -1.22), .42, 80), ((.55, .36, -1.25), .42, -95), ((.04, -.28, -.46), .52, 8), ((-.10, .38, -.40), .44, 150), ((.02, .02, .16), .46, -20)):
        _head(v, c, k, t)
    for a, b in (((-.9, -.2, -1.62), (.7, .3, -1.55)), ((-.3, .8, -1.60), (.6, -.7, -1.62)), ((.3, -.75, -1.3), (.8, .1, -.55))):
        v.add(v.worm(np.linspace(a, b, 5), [.15, .085, .08, .085, .15]), .02)
    return v.mesh()


# ================================================================ keys and gold
def key(vox=.024):
    """The gold key: three rings for a bow, a bit cut like a castle's battlements."""
    v = Mud((-.85, 1.25), (-.35, .35), (-2.35, 2.25), vox)
    for a in range(3):
        x, z = .44 * math.sin(TAU * a / 3), 1.42 + .44 * math.cos(TAU * a / 3)
        v.add(v.hoop((x, 0, z), .34, .125), .05)
    v.add(v.egg((0, 0, 1.42), (.17, .20, .17)), .03)
    v.add(v.lathe([(-2.15, .10), (-2.10, .17), (-1.98, .17), (-1.92, .145), (.52, .145), (.56, .25), (.66, .25), (.70, .18), (.76, .18), (.80, .28), (.92, .28), (.98, .15)]), .03)
    v.add(v.box((0, .98), (-.085, .085), (-1.86, -.92), .02), .02)
    for x0, x1, z0, z1 in ((.62, 2, -1.66, -1.50), (.62, 2, -1.28, -1.12), (.30, .46, -1.45, -1.33)):
        v.cut(v.box((x0, x1), (-9, 9), (z0, z1)), .015)
    v.cut(v.box((.22, .70), (-9, -.06), (-1.78, -1.68)), .01)
    for z in np.arange(-.70, .48, .14):
        v.cut(v.hoop((0, 0, z), .155, .025, 'z'), .012)
    return v.mesh()


def cup(vox=.026):
    """The chalice (cup_stones round it)."""
    v = Mud((-1.35, 1.35), (-1.35, 1.35), (-1.95, 1.85), vox)
    v.add(v.lathe([(-1.85, 1.02), (-1.76, 1.06), (-1.66, .98), (-1.40, .52), (-1.10, .24), (-.80, .19), (-.62, .36), (-.42, .38), (-.26, .20), (-.10, .24), (.20, .78), (.62, 1.06), (1.10, 1.16), (1.60, 1.18), (1.70, 1.25), (1.78, 1.22)]), .02)
    v.cut(v.lathe([(.08, .10), (.30, .66), (.66, .93), (1.10, 1.03), (1.62, 1.06), (2, 1.14)]), .03)
    for x, y in ring(12, .30):
        v.cut(v.capsule((x * 1.32, y * 1.32, -.66), (x * 1.32, y * 1.32, -.38), .035), .015)
    for x, y in ring(10, 1.0):                                                                         # lobes up its bowl
        v.add(v.worm(C3((x * .34, y * .34, -.04), (x * .84, y * .84, .24), (x * 1.06, y * 1.06, .62)), np.linspace(.055, .10, 15)), .05)
    for z, r in ((.92, 1.13), (1.42, 1.175)):
        v.add(v.hoop((0, 0, z), r, .036, 'z'), .02)
    for x, y in ring(20, 1.04):
        v.add(v.egg((x, y, -1.72), (.062, .062, .062)), .01)
    return v.mesh()


def cup_stones():
    return join([ball((x, y, 1.17), .135, 12) for x, y in ring(12, 1.12, TAU / 24)])


def crown(vox=.028):
    """Four bands, a ball on top (crown_velvet, crown_stones)."""
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-1.25, 1.75), vox)
    v.add(v.meet(v.lathe([(-1.15, 1.32), (-1.08, 1.38), (-.52, 1.40), (-.45, 1.34)]), -v.lathe([(-2, 1.16), (0, 1.20)]), .03))
    for z in (-1.06, -.54):
        v.add(v.hoop((0, 0, z), 1.37, .065, 'z'), .02)
    for x, y in ring(8, 1.32):                                                                         # leaves standing up
        f = lambda a, z, q=1.02: (x * q + y / 1.32 * a, y * q - x / 1.32 * a, z)
        v.add(v.worm([f(0, -.48), f(0, -.10), f(0, .26, 1.08)], [.10, .15, .03]), .02), v.add(v.worm([f(-.17, -.02), f(.17, -.02)], .055), .02)
        for q in (1, -1):
            v.add(v.worm(C3(f(0, -.30), f(q * .20, -.16, 1.05), f(q * .30, .06, 1.10), f(q * .20, .14, 1.12)), np.linspace(.085, .045, 22)), .02)
    for k in range(4):
        a = TAU * k / 4
        c, s = math.sin(a), math.cos(a)
        P = C3((c * 1.30, s * 1.30, -.45), (c * 1.55, s * 1.55, .28), (c * 1.12, s * 1.12, .98), (c * .40, s * .40, .82), (0, 0, .70))
        n = np.array([s, -c, 0]) * .105
        v.add(v.worm(P + n, .062), .0), v.add(v.worm(P - n, .062), .0), v.add(v.worm(P, .075), .04)
        for q in range(3, 24, 3):
            v.add(v.egg(P[q] * 1.02 + (0, 0, .03), (.068, .068, .068)), .01)
    v.add(v.egg((0, 0, 1.06), (.30, .30, .30)), .03), v.add(v.hoop((0, 0, 1.06), .30, .045, 'z'), .02), v.add(v.egg((0, 0, 1.48), (.12, .12, .17)), .04)
    return v.mesh()


def crown_velvet(vox=.034):
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-1.1, .95), vox)
    for k in range(4):
        a = TAU * (k + .5) / 4
        v.add(v.egg((.52 * math.sin(a), .52 * math.cos(a), -.02), (.72, .72, .74)), .05)
    v.add(v.lathe([(-1.05, 1.12), (-.3, 1.10)]))
    return v.mesh()


def crown_stones():
    return join([ball((x, y, -.80), .125 if k % 2 else .165, 12) for k, (x, y) in enumerate(ring(16, 1.36, TAU / 32))])


def chest(vox=.030):
    """A strongbox that will not shut (chest_panels; chest_stones)."""
    rng = np.random.default_rng(12)
    v = Mud((-1.95, 1.95), (-1.5, 1.3), (-1.75, 1.35), vox)
    v.add(v.box((-1.55, 1.55), (-1.05, 1.05), (-1.6, .22), .07)), v.cut(v.box((-1.34, 1.34), (-.85, .85), (-1.4, 9)), .03)
    for x0, x1 in ((-1.36, -.10), (.10, 1.36)):
        v.cut(v.box((x0, x1), (-9, -1.0), (-1.38, -.02)), .03)
    for x in (-1.46, 0, 1.46):
        for z in (-1.48, -.70, .10):
            v.add(v.egg((x, -1.05, z), (.085, .075, .085)), .01)
    v.add(v.box((-.24, .24), (-1.18, -1.0), (-.42, .20), .04), .02), v.cut(v.rody(0, -.06, .06, -9, -1.05), .01), v.cut(v.box((-.028, .028), (-9, -1.05), (-.26, -.06)), .01)
    for s in (1, -1):
        v.add(v.worm(C3((s * 1.55, -.30, -.42), (s * 1.80, -.22, -.62), (s * 1.80, .22, -.62), (s * 1.55, .30, -.42)), .085), .03)
    for k in range(66):                                                                               # coin, heaped
        x, y = rng.uniform(-1.12, 1.12), rng.uniform(-.70, .70)
        z = .05 + .62 * (1 - (x / 1.5) ** 2) * (1 - (y / 1.1) ** 2) * rng.uniform(.65, 1.08)
        v.add(v.egg((x, y, z), (.27, .27, .050), turn=rng.uniform(-38, 38), tip=rng.uniform(-48, 25)), .0)
    for x, y in ((-1.62, -1.12), (1.30, -1.30), (1.62, -1.12)):
        v.add(v.lathe([(-1.62, .25), (-1.54, .25)], (x, y)))
    v.add(v.egg((0, 0, -.1), (1.2, .75, .45)))
    return v.mesh()


def chest_panels(vox=.030):
    v = Mud((-1.45, 1.45), (-1.05, -.8), (-1.45, .05), vox)
    for x0, x1 in ((-1.34, -.12), (.12, 1.34)):
        v.add(v.box((x0, x1), (-1.02, -.86), (-1.37, -.03), .02))
    return v.mesh()


def chest_stones():
    rng = np.random.default_rng(3)
    v = Mud((-1.2, 1.2), (-.95, .85), (.2, 1.15), .024)
    for x, y, z, r in ((-.55, -.42, .60, .22), (.40, -.55, .52, .19), (.05, -.05, .86, .27), (.75, .05, .55, .20), (-.85, .10, .46, .18)):
        d = rng.normal(size=(1, 3))
        P = [np.array([x, y, z]) + r * np.array([math.cos(t) * q, math.sin(t) * q, h]) for q, h in ((1.0, .05), (.62, .52), (.35, -.85)) for t in np.linspace(0, TAU, 8, endpoint=False)]
        v.add(v.hull(P))
    return v.mesh()


def medal(vox=.024):
    """The star, on its ribbon (medal_ribbon)."""
    v = Mud((-1.45, 1.45), (-.45, .2), (-2.05, 1.15), vox)
    c = np.array([0, 0, -.60])
    for k in range(8):
        a = TAU * k / 8
        L = 1.36 if k % 2 == 0 else .98
        d, n = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
        v.add(v.hull([c + d * L + (0, -.02, 0), c + d * .30 + n * .30 + (0, -.02, 0), c + d * .30 - n * .30 + (0, -.02, 0), c + d * .30 + (0, -.24, 0), c + (0, -.24, 0), c + d * L + (0, .06, 0), c + d * .25 + n * .30 + (0, .06, 0), c + d * .25 - n * .30 + (0, .06, 0)]))
    for k in range(16):                                                                               # oak leaves in a ring
        a = TAU * k / 16
        p = c + np.array([.70 * math.sin(a), -.16, .70 * math.cos(a)])
        for q, r in ((-.12, .085), (0, .12), (.12, .085)):
            v.add(v.egg(p + np.array([math.cos(a), 0, -math.sin(a)]) * q, (r, .055, r)), .02)
    v.add(v.rody(0, c[2], .44, -.34, 0, .03), .01), v.cut(v.rody(0, c[2], .36, -9, -.28), .02)
    for P in (((-.15, .15), (.10, .22), (.16, .05), (-.16, -.22), (.18, -.18)),):                      # a 2, with a flat pen
        P = np.array(P) + (0, c[2])
        for a_, b_ in zip(P, P[1:]):
            v.add(v.worm([(a_[0], -.29, a_[1]), (b_[0], -.29, b_[1])], .042), .01)
    v.add(v.hoop((0, 0, .92), .15, .045), .02)
    return v.mesh()


def medal_ribbon(vox=.026):
    v = Mud((-1.0, 1.0), (-.35, .30), (.75, 2.35), vox)
    P = [(-.78, 2.25), (.78, 2.25), (.78, 1.55), (.14, .98), (-.14, .98), (-.78, 1.55)]
    d = v.side(P)
    y0 = np.float32(.05 * np.sin(v.x[:, None] * 9))
    v.add(v.meet(np.broadcast_to(.055 - np.abs(v.Y - np.broadcast_to(y0, d.shape)[:, None, :]), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .02))
    v.add(v.box((-.88, .88), (-.12, .12), (2.14, 2.32), .04), .02)
    for x in (-.42, .42):
        v.cut(v.worm([(x, -.06 + .05 * math.sin(x * 9), 2.1), (x * .85, -.04, 1.4)], .025), .012)
    return v.mesh()


def spear(vox=.026):
    """The gold head (spear_shaft: what it is bound to)."""
    v = Mud((-1.05, 1.05), (-.55, .55), (-.35, 2.65), vox)
    for s in (1, -1):
        v.add(v.hull([(0, -.24, .55), (0, .24, .55), (0, 0, 2.55), (s * .82, 0, .72), (s * .52, 0, .42), (0, -.20, .30), (0, .20, .30)]))
    v.add(v.hull([(-.16, -.16, .1), (.16, -.16, .1), (-.16, .16, .1), (.16, .16, .1), (0, -.27, 1.2), (0, .27, 1.2), (0, 0, 2.30)]), .02)
    v.add(v.lathe([(-.30, .34), (-.20, .37), (.0, .33), (.24, .22), (.5, .16)]), .04)
    for s in (1, -1):                                                                                 # barbs
        v.add(v.worm(C3((s * .22, 0, .18), (s * .52, 0, .06), (s * .62, 0, -.20)), np.linspace(.10, .02, 15)), .03)
        for y in (1, -1):
            v.cut(v.worm([(s * .10, y * .27, .75), (s * .30, y * .15, 1.05), (s * .06, y * .16, 1.95)], .022), .012)
    return v.mesh()


def spear_shaft(vox=.028):
    v = Mud((-.55, .55), (-.55, .55), (-2.6, -.05), vox)
    z = v.Z
    a = np.arctan2(v.X, v.Y)
    grain = .018 * np.sin(a * 7 + z * 1.5) + .014 * np.sin(a * 13 - z * 2.3)
    v.add(np.broadcast_to(np.minimum(np.float32(.295) + grain - np.hypot(v.X, v.Y), np.minimum(z + 2.5, -.1 - z)), v.F.shape).astype(np.float32))
    for q in (-.52, -.66, -.80, -.94):
        t = np.linspace(0, TAU, 30)
        v.add(v.worm(np.c_[.33 * np.sin(t), .33 * np.cos(t), q + .05 * np.sin(t + q * 9)], .072), .01)
    return v.mesh()


# ================================================================ the workshop
def gatling(n=6, long=3.2, r=.40, vox=.030):
    """The end of the big gun: barrels round an axle, held by two collars (gatling_bands). Bored right through. Along y, its mouths at -y."""
    R = max(r * 1.16 / math.sin(math.pi / n), .1)
    v = Mud((-R - r - .25, R + r + .25), (-long / 2 - .15, long / 2 + .15), (-R - r - .25, R + r + .25), vox)
    v.add(v.rody(0, 0, R * .52, -long / 2 + .30, long / 2, .05))
    for x, z in ring(n, R):
        v.add(v.rody(x, z, r, -long / 2, long / 2, .05)), v.add(v.rody(x, z, r * 1.14, -long / 2 + .10, -long / 2 + .34, .04), .01)
        v.cut(v.rody(x, z, r * .58, -9, 9), .04)
    v.cut(v.rody(0, 0, R * .20, -9, 9), .03)
    return v.mesh()


def gatling_bands(n=6, long=3.2, r=.40, vox=.030):
    R = max(r * 1.16 / math.sin(math.pi / n), .1)
    Q = R + r + .10
    v = Mud((-Q - .15, Q + .15), (-long / 2 + .3, long / 2 + .1), (-Q - .15, Q + .15), vox)
    for y in (-long / 2 + .85, long / 2 - .55):
        v.add(v.rody(0, 0, Q, y - .17, y + .17, .05))
        for d in (-.10, .10):
            v.add(v.hoop((0, y + d, 0), Q, .035), .015)
        for x, z in ring(n, Q - .02, TAU / 2 / n):
            v.add(v.egg((x, y, z), (.09, .10, .09)), .015)
    for x, z in ring(n, R):
        v.cut(v.rody(x, z, r + .012, -9, 9), .01)
    v.cut(v.rody(0, 0, R * .20, -9, 9), .02)
    return v.mesh()


def lamp(vox=.030):
    """The green shade from every corridor, on its chain (lamp_bulb; lamp_brass)."""
    v = Mud((-1.85, 1.85), (-1.85, 1.85), (-.75, .95), vox)
    P = [(-.62, 1.72), (-.55, 1.74), (-.38, 1.62), (0, 1.34), (.34, .92), (.58, .48), (.72, .30), (.80, .30)]
    v.add(v.lathe(P)), v.cut(v.lathe([(-9, 1.60), (-.56, 1.62), (-.40, 1.50), (-.03, 1.22), (.30, .80), (.50, .40), (.60, .16)]), .03)
    v.add(v.hoop((0, 0, -.60), 1.71, .055, 'z'), .02)
    return v.mesh()


def lamp_bulb(vox=.030):
    v = Mud((-.75, .75), (-.75, .75), (-1.0, .45), vox)
    v.add(v.egg((0, 0, -.34), (.56, .56, .54))), v.add(v.lathe([(-.2, .34), (.40, .24)]), .10)
    return v.mesh()


def lamp_brass():
    v = Mud((-.5, .5), (-.5, .5), (.2, 1.6), .024)
    v.add(v.lathe([(.28, .27), (.62, .27), (.70, .37), (.92, .37), (1.0, .26), (1.10, .17), (1.20, .17)]), .02), v.add(v.hoop((0, 0, 1.33), .13, .045), .02)
    for z in (.76, .85):
        v.cut(v.hoop((0, 0, z), .375, .018, 'z'), .008)
    return join([v.mesh(), chain(np.array([(0, 0, 1.36), (0, 0, 2.5)]), .34, .042)])


def dials(vox=.026):
    """The box off the laboratory's wall (dials_glass; dials_lamps; dials_face)."""
    v = Mud((-1.95, 1.95), (-.95, .35), (-1.05, 1.55), vox)
    v.add(v.box((-1.8, 1.8), (-.50, .25), (-.90, .90), .06)), v.add(v.box((-1.70, 1.70), (-.56, 0), (-.80, .80), .03), .01)
    v.cut(v.box((-1.52, -.38), (-9, -.40), (.02, .66)), .03), v.cut(v.box((.62, 1.52), (-9, -.36), (-.60, .66)), .05)
    for x in (-1.30, -.95, -.60):                                                                       # knobs
        v.add(v.rody(x, -.36, .145, -.80, -.4, .03), .01)
        for a in range(10):
            v.cut(v.capsule((x + .155 * math.cos(TAU * a / 10), -9, -.36 + .155 * math.sin(TAU * a / 10)), (x + .155 * math.cos(TAU * a / 10), -.62, -.36 + .155 * math.sin(TAU * a / 10)), .022), .008)
        v.cut(v.worm([(x, -.81, -.36), (x + .08, -.81, -.26)], .022), .008)
    for x in (-.10, .28):
        v.add(v.rody(x, .42, .17, -.66, -.4, .03), .01), v.cut(v.rody(x, .42, .115, -9, -.5), .015)
    for j in range(5):
        for k in range(6):
            x = -.26 + .12 * k + (.06 if j % 2 else 0)
            v.cut(v.rody(x, .02 - .12 * j, .036, -9, -.35), .008)
    for x in (-1.62, 1.62):
        for z in (-.72, .72):
            v.add(v.egg((x, -.56, z), (.07, .05, .07)), .01)
    for k, x in enumerate((.72, 1.02, 1.32)):                                                           # what feeds it
        v.add(v.worm([(x, -.12, .85), (x, -.12, 1.50)], .10), .02), v.add(v.lathe([(.86, .15), (1.02, .15)], (x, -.12)), .01)
    return v.mesh()


def dials_glass(vox=.026):
    v = Mud((.5, 1.65), (-.6, -.2), (-.75, .8), vox)
    v.add(np.minimum(v.egg((1.07, .55, .03), (1.05, 1.06, 1.30)), v.box((.64, 1.50), (-.55, -.25), (-.58, .64), .04)))
    return v.mesh()


def dials_face():
    v = Mud((-1.6, -.3), (-.56, -.3), (-.1, .75), .022)
    v.add(v.box((-1.54, -.36), (-.43, -.33), (.0, .68), .01))
    c = np.array([-.95, -.43, .06])
    for k in range(9):
        a = math.radians(150 - 15 * k)
        d = np.array([math.cos(a), 0, math.sin(a)])
        v.cut(v.worm([c + d * .40, c + d * (.52 if k % 2 == 0 else .47)], .022), .005)
    v.add(v.worm([c, c + (.17, -.03, .42)], [.030, .014]), .01), v.add(v.egg(c, (.07, .05, .07)), .01)
    return v.mesh()


def dials_lamps():
    return join([ball((x, -.60, .42), .115, 14) for x in (-.10, .28)])


def pipe(vox=.030):
    """Two teal pipes that come down the wall and turn (pipe_straps). Open at both ends."""
    v = Mud((-1.8, 1.55), (-.55, .55), (-2.0, 2.2), vox)
    A = C3((.95, 0, 2.05), (.95, 0, .10), (.95, 0, -.55), (.55, 0, -1.10), (-.10, 0, -1.25), (-1.65, 0, -1.25))
    B = C3((.05, 0, 2.05), (.05, 0, .90), (.05, 0, .35), (-.30, 0, -.12), (-.75, 0, -.25), (-1.65, 0, -.25))
    for P in (A, B):
        v.add(v.worm(P, .34), .02)
    for P in (A, B):
        v.cut(v.worm(np.vstack([P[0] + (0, 0, .3), P, P[-1] + (-.3, 0, 0)]), .25), .02)
        for q, s in ((P[0], 'z'), (P[-1], 'x')):
            d = {'z': (0, 0, -.13), 'x': (.13, 0, 0)}[s]
            v.add(v.meet(v.worm([q, q + d], .44), -v.worm([q - np.array(d) * 4, q + np.array(d) * 4], .25), .02), .02)
    v.cut(v.box((-9, 9), (-9, 9), (2.04, 9)), .02), v.cut(v.box((-9, -1.64), (-9, 9), (-9, 9)), .02)
    for P in (A, B):
        v.cut(v.worm(np.vstack([P[0] + (0, 0, .5), P[0], P[1]]), .25), .02), v.cut(v.worm(np.vstack([P[-2], P[-1], P[-1] - (.5, 0, 0)]), .25), .02)
    return v.mesh()


def pipe_straps(vox=.028):
    v = Mud((-1.4, 1.6), (-.62, .6), (-1.85, 1.65), vox)
    for z in (1.25,):
        v.add(v.box((-.42, 1.42), (.30, .48), (z - .16, z + .16), .03))
        for x in (.05, .95):
            v.add(v.meet(v.lathe([(z - .13, .44), (z + .13, .44)], (x, 0)), -v.lathe([(z - 1, .345), (z + 1, .345)], (x, 0)), .02), .02)
        for x in (-.36, .50, 1.36):
            v.add(v.egg((x, .28, z), (.08, .06, .08)), .01)
    v.add(v.box((-1.16, -.84), (.30, .48), (-1.72, .22), .03))
    for z in (-1.25, -.25):
        q = v.lathe([(-1.13, .44), (-.87, .44)], (0, z), 'x')
        v.add(v.meet(q, -v.lathe([(-2, .345), (0, .345)], (0, z), 'x'), .02), .02)
    return v.mesh()


def switch(vox=.026):
    """The lift's lever, thrown down (switch_arrows)."""
    v = Mud((-1.45, 1.45), (-1.55, .3), (-2.0, 2.0), vox)
    v.add(v.box((-1.3, 1.3), (-.12, .2), (-1.9, 1.9), .06)), v.add(v.box((-1.12, 1.12), (-.20, 0), (-1.72, 1.72), .04), .01)
    for x in (-1.21, 1.21):
        for z in (-1.8, -.6, .6, 1.8):
            v.add(v.egg((x, -.12, z), (.07, .06, .07)), .01)
    v.cut(v.box((-.98, -.22), (-9, -.12), (-1.1, 1.1)), .03)
    v.add(v.box((.10, .92), (-.42, 0), (-1.35, 1.35), .05), .02), v.cut(v.box((.38, .64), (-9, -.1), (-1.15, 1.15)), .03)
    v.add(v.rodx(-.30, 0, .30, .14, .88, .03), .02)
    v.add(v.worm([(.51, -.28, 0), (.51, -.85, -.48), (.51, -1.18, -.76)], .085), .02), v.add(v.worm([(.51, -1.10, -.69), (.51, -1.36, -.90)], .165), .03)
    for k in range(3):
        c = np.array([.51, -1.13 - .08 * k, -.715 - .065 * k])
        d = np.array([0, -.78, -.63])
        u, w_ = np.array([1, 0, 0]), np.array([0, .63, -.78])
        t = np.linspace(0, TAU, 24)
        v.cut(v.worm(c + .17 * (np.outer(np.cos(t), u) + np.outer(np.sin(t), w_)), .018), .008)
    return v.mesh()


def switch_arrows(vox=.024):
    v = Mud((-.95, -.25), (-.35, -.05), (-1.1, 1.1), vox)
    for s in (1, -1):
        v.add(v.hull([(-.90, -.24, s * .28), (-.30, -.24, s * .28), (-.60, -.24, s * .92), (-.94, -.10, s * .22), (-.26, -.10, s * .22), (-.60, -.10, s * 1.0)]))
    return v.mesh()


def keg(vox=.030):
    """A barrel from the cellar (keg_hoops)."""
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-1.95, 1.95), vox)
    v.add(v.lathe([(-1.8, 1.12), (-1.3, 1.27), (-.6, 1.40), (0, 1.44), (.6, 1.40), (1.3, 1.27), (1.8, 1.12)]))
    for s in (1, -1):
        v.cut(v.lathe([(1.62, .98), (3, .98)] if s > 0 else [(-3, .98), (-1.62, .98)]), .03)
    n = 16
    for k in range(n):
        a = TAU * k / n
        v.cut(v.worm(C3(*[(r * math.sin(a), r * math.cos(a), z) for z, r in ((-1.85, 1.14), (-.6, 1.41), (.6, 1.41), (1.85, 1.14))]), .030), .015)
    for x in np.linspace(-.72, .72, 5):
        v.cut(v.worm([(x, -.95, 1.62), (x, .95, 1.62)], .022), .012), v.cut(v.worm([(x, -.95, -1.62), (x, .95, -1.62)], .022), .012)
    v.add(v.rody(0, .10, .15, -1.56, -1.3, .03), .01)
    return v.mesh()


def keg_hoops(vox=.030):
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-1.75, 1.75), vox)
    for z, r, d in ((-1.42, 1.245, -.02), (-.72, 1.40, -.012), (.72, 1.40, .012), (1.42, 1.245, .02)):
        z0, z1 = z - .15, z + .15
        r0, r1 = r + (.05 if z > 0 else -.04) + .03, r + (-.04 if z > 0 else .05) + .03
        v.add(v.meet(v.lathe([(z0, r0), (z1, r1)]), -v.lathe([(z0 - .1, r0 - .10), (z1 + .1, r1 - .10)]), .02))
        for a in (-.10, .10):
            v.add(v.egg(((r + .03) * math.sin(math.pi + a), (r + .03) * math.cos(math.pi + a), z), (.055, .045, .055)), .01)
    return v.mesh()


# ================================================================ what the castle hangs on a gun: x ahead, y left, z up
AHEAD = (0, 0, 90)
BORE = .60


def _muffler(vox=.030):
    """A length of the wall's teal pipe, stuffed and strapped to the muzzle."""
    v = Mud((-.1, 9.6), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(v.lathe([(0, .92), (.06, 1.0), (.9, 1.0), (1.0, 1.10), (8.4, 1.10), (8.5, 1.0), (8.62, 1.0), (8.70, 1.22), (9.22, 1.22), (9.30, 1.12)], axis='x'))
    for x, y in ring(8, 1.02):
        v.add(v.egg((9.26, x, y), (.07, .10, .10)), .01)
    v.cut(v.rodx(0, 0, BORE, -1, 11), .04), v.cut(v.rodx(0, 0, .80, 9.12, 11), .03)
    return v.mesh()


def _muffler_bands(vox=.028):
    v = Mud((.9, 8.5), (-1.45, 1.45), (-1.45, 1.75), vox)
    for x in (1.75, 4.7, 7.65):
        v.add(v.meet(v.lathe([(x - .24, 1.22), (x + .24, 1.22)], axis='x'), -v.rodx(0, 0, 1.095, x - 1, x + 1), .03))
        v.add(v.box((x - .20, x + .20), (-.20, .20), (1.12, 1.62), .04), .03), v.cut(v.box((x - 1, x + 1), (-.035, .035), (1.05, 2)), .01)
        v.add(v.rody(x, 1.40, .10, -.36, .36, .02), .01), v.cut(v.box((x - .02, x + .02), (-.5, -.30), (1.2, 1.6)), .005)
    return v.mesh()


KEYHOLE = 2.05


def _keyhole(vox=.022):
    """A lock with its door gone. The eye goes where the key did."""
    v = Mud((-.62, .62), (-1.25, 1.25), (-.02, 3.25), vox)
    v.add(v.box((-.24, .24), (-1.05, 1.05), (.45, 3.1), .05)), v.add(v.box((-.32, .32), (-.92, .92), (.60, 2.96), .03), .01)
    v.cut(v.rodx(0, KEYHOLE, .46, -3, 3), .04)
    d = [(-.17, KEYHOLE), (.17, KEYHOLE), (.34, .92), (-.34, .92)]
    P = [(x, y, z) for y, z in d for x in (-3, 3)]
    v.cut(v.hull(P), .03)
    for s in (1, -1):
        v.add(v.hoop((s * .32, 0, KEYHOLE), .56, .045, 'x', part=(.10, .90)), .02)
        for y in (-.76, .76):
            for z in (.76, 2.80):
                v.add(v.egg((s * .32, y, z), (.06, .085, .085)), .01)
    v.add(v.box((-1.15, 1.15), (-.62, .62), (0, .34), .05), .02), v.add(v.box((-.5, .5), (-.80, .80), (.2, .62), .06), .08)
    for x in (-.88, .88):
        v.add(v.lathe([(.30, .17), (.42, .17), (.46, .13)], (x, 0)), .01), v.cut(v.box((x - .15, x + .15), (-.025, .025), (.42, 1)), .005)
    return v.mesh()


def _keyhole_wire():
    z = KEYHOLE
    return join([tube(np.array([(0, .50, z), (0, .10, z)]), .020, 8), tube(np.array([(0, -.50, z), (0, -.10, z)]), .020, 8), tube(np.array([(0, 0, z + .50), (0, 0, z + .10)]), .020, 8), ball((0, 0, z), .038, 10)])


def _shade(vox=.028):
    """The corridor's lamp, turned to look ahead."""
    v = Mud((-1.35, 1.35), (.45, 3.35), (-1.5, 1.5), vox)
    c = (1.92, 0)
    v.add(v.lathe([(-1.05, .30), (-.95, .30), (-.80, .42), (-.45, .86), (.10, 1.18), (.62, 1.36), (.72, 1.36)], c, 'x')), v.cut(v.lathe([(-.62, .20), (-.40, .70), (.12, 1.05), (.64, 1.24), (3, 1.24)], c, 'x'), .03)
    v.add(v.hoop((.67, c[0], 0), 1.34, .05, 'x'), .02)
    return v.mesh()


def _shade_bulb(vox=.028):
    v = Mud((-.75, .75), (1.2, 2.65), (-.72, .72), vox)
    v.add(v.egg((.08, 1.92, 0), (.52, .52, .52))), v.add(v.lathe([(-.6, .22), (-.1, .34)], (1.92, 0), 'x'), .08)
    return v.mesh()


def _shade_arm(vox=.026):
    v = Mud((-1.75, 1.35), (-.05, 2.5), (-1.0, 1.0), vox)
    v.add(v.box((-.75, .75), (0, .20), (-.70, .70), .05))
    for x in (-.54, .54):
        for z in (-.49, .49):
            v.add(v.egg((x, .20, z), (.09, .06, .09)), .01)
    v.add(v.worm(C3((0, .15, 0), (-.25, .60, 0), (-.95, .95, 0), (-1.35, 1.45, 0), (-1.25, 1.92, 0)), .135), .06)
    v.add(v.lathe([(-1.38, .20), (-1.30, .30), (-1.02, .30), (-.98, .38), (-.92, .38)], (1.92, 0), 'x'), .04)
    v.add(v.egg((-1.05, 1.92, .36), (.07, .07, .10)), .01)
    v.add(v.rody(0, 0, .30, .1, .34, .03), .03)
    return v.mesh()


def _point(vox=.024):
    """The gold spearhead, bound under the barrel."""
    return at(spear(vox), (3.4, 0, -.82), (0, 90, 0))


def _point_shaft(vox=.028):
    v = Mud((-2.6, 3.35), (-.6, .6), (-1.35, .05), vox)
    c = -.82
    a = np.arctan2(v.Y, v.Z - np.float32(c))
    v.add(np.broadcast_to(np.minimum(np.float32(.30) + .016 * np.sin(a * 7 + v.X * 1.5) + .012 * np.sin(a * 13 - v.X * 2.3) - np.hypot(v.Y, v.Z - np.float32(c)), np.minimum(v.X + 2.4, 3.2 - v.X)), v.F.shape).astype(np.float32))
    v.add(v.egg((-2.4, 0, c), (.20, .30, .30)), .03)
    return v.mesh()


def _point_straps(vox=.026):
    v = Mud((-2.0, 3.3), (-.75, .75), (-1.4, .02), vox)
    c = -.82
    for x in (-1.2, 1.2):
        v.add(v.box((x - .34, x + .34), (-.46, .46), (-.62, 0), .05)), v.add(v.rodx(0, c, .46, x - .34, x + .34, .04), .04)
        for s in (1, -1):
            v.add(v.egg((x, s * .46, -.34), (.10, .06, .10)), .01)
    for x in (2.55, 2.70, 2.85, 3.0):
        t = np.linspace(0, TAU, 30)
        v.add(v.worm(np.c_[x + .04 * np.sin(t + x * 9), .335 * np.sin(t), c + .335 * np.cos(t)], .07), .01)
    v.cut(v.rodx(0, c, .285, -9, 9))
    return v.mesh()


def _tin(vox=.032):
    """A drum that takes the magazine's foot in, with a belt's worth coiled inside; a slot to count them through (tin_rounds)."""
    v = Mud((-3.1, 3.1), (-1.95, 1.95), (-4.0, 1.75), vox)
    c = (0, -1.25)
    v.add(v.rody(c[0], c[1], 2.55, -1.60, 1.60, .12))
    for s in (1, -1):
        v.add(v.rody(0, c[1], 2.72, s * 1.42 - .14, s * 1.42 + .14, .05), .02)
        for k in range(6):                                                                            # pressed ribs, like the lift door's wedges
            a = TAU * (k + .5) / 6
            d, n = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
            P = [np.array(c) + p for p in (d * .85, d * 2.15 + n * .62, d * 2.15 - n * .62)]
            v.cut(v.hull([(x, s * y, z) for x, z in P for y in (1.50, 3)]), .04)
        v.add(v.rody(0, c[1], .46, *(sorted((s * 1.5, s * 1.78))), .05), .02), v.cut(v.box((-.32, .32), (sorted((s * 1.70, s * 3))), (c[1] - .05, c[1] + .05)), .01)
    v.add(v.box((-1.35, 1.35), (-1.10, 1.10), (.2, 1.62), .08), .06), v.cut(v.box((-1.02, 1.02), (-.74, .74), (-.4, 9)), .03)     # the collar the magazine sits in
    a0 = np.arctan2(v.X, v.Z - np.float32(c[1]))
    r = np.hypot(v.X, v.Z - np.float32(c[1]))
    slot = np.minimum(np.minimum(.42 - np.abs(v.Y), r - 2.05), (np.float32(.62) - np.abs(a0 - 1.95)) * 2.4)
    v.cut(np.broadcast_to(slot, v.F.shape).astype(np.float32), .04)
    return v.mesh()


def _tin_rounds(vox=.028):
    v = Mud((.9, 2.75), (-.62, .62), (-3.3, .1), vox)
    for k in range(9):
        a = 1.95 + (k - 4) * .158
        x, z = 2.28 * math.sin(a), -1.25 + 2.28 * math.cos(a)
        v.add(v.rody(x, z, .165, -.36, .10, .02)), v.add(v.worm([(x, .08, z), (x, .22, z), (x, .38, z)], [.13, .115, .02]), .01), v.add(v.rody(x, z, .172, -.38, -.33, .01))
    return v.mesh()


def _keyring():
    """Two keys and a cell's number on a ring."""
    t = np.linspace(0, TAU, 50, endpoint=False)
    v = Mud((-1.0, 1.0), (-.22, .22), (-3.0, -1.35), .024)
    v.add(v.rody(0, -2.18, .74, -.055, .055, .02)), v.cut(v.rody(0, -1.58, .09, -1, 1), .01)
    for s in (1, -1):
        v.add(v.hoop((0, s * .055, -2.18), .66, .025), .01)
    return join([tube(np.c_[.55 * np.sin(t), 0 * t, -.62 + .55 * np.cos(t)], .050, 10, close=True), tube(np.c_[.12 * np.sin(t), 0 * t, -.02 + .12 * np.cos(t)], .035, 8, close=True), at(v.mesh(), (0, 0, .42))])


def _tag_number(vox=.020):
    v = Mud((-.62, .62), (-.12, .12), (-2.45, -1.1), vox)
    P = np.array([[float(q) for q in p.split(',')] for p in K.FIGURES['7'].split('|')[0].split(' ')])
    for s in (1, -1):
        Q = [(s * -(.06 - x * .62), z * .74 - 2.02) for x, z in P]
        for d in np.linspace(-.075, .075, 7):
            v.add(v.worm([(x + d * .79 * s - .36 * s, s * .058 * -1, z + d * .62) for x, z in Q], .026))
    return v.mesh()


def _gold_key():
    return at(at(key(.030), scale=.62), (1.18, .06, -1.77), (0, -52, 0))


def _silver_key():
    return at(at(key(.030), scale=.56), (-1.14, -.06, -1.65), (0, 56, 0))


def _rocket_tube(vox=.030):
    """The olive tube, sawn short: one rocket, and then it is a club."""
    v = Mud((-3.7, 4.2), (-1.45, 1.45), (-2.75, .05), vox)
    c = -1.38
    v.add(v.lathe([(-3.5, 1.10), (-3.36, 1.16), (-3.1, 1.02), (-2.9, .94), (1.8, .94), (1.95, 1.16), (3.70, 1.16), (3.80, 1.08)], (0, c), 'x'))
    for x in (2.25, 2.5, 2.75):
        v.cut(v.hoop((x, 0, c), 1.17, .045, 'x'), .02)
    for x in (-2.3, 1.1):
        v.add(v.lathe([(x - .22, 1.03), (x + .22, 1.03)], (0, c), 'x'), .02)
    for x, y in ring(6, 1.02):
        v.cut(v.capsule((3.3, y * 1.2, c + x * 1.2), (3.3, y * .7, c + x * .7), .13), .02)
    v.add(v.box((-1.9, .9), (-.36, .36), (-.72, 0), .05), .06)
    v.cut(v.rodx(0, c, .80, -9, 9), .04)
    return v.mesh()


def _rocket(vox=.028):
    v = Mud((-2.6, 3.6), (-.95, .95), (-2.35, -.45), vox)
    c = -1.38
    v.add(v.lathe([(-2.2, .28), (-1.2, .30), (.6, .32), (.9, .70), (1.9, .74), (2.3, .70), (2.95, .40), (3.25, .14), (3.35, .05)], (0, c), 'x'))
    for a in range(4):
        d = np.array([0, math.cos(TAU * a / 4 + .78), math.sin(TAU * a / 4 + .78)])
        p = np.array([0, 0, c])
        v.add(v.hull([p + d * .2 + (-2.2, 0, 0), p + d * .2 + (-1.2, 0, 0), p + d * .76 + (-2.35, 0, 0), p + d * .76 + (-1.75, 0, 0), p + d * .2 + (-2.2, .05, .05), p + d * .2 + (-1.2, .05, .05)]), .02)
    v.cut(v.lathe([(-3, .18), (-2.0, .14)], (0, c), 'x'), .02)
    for x in (1.15, 1.75):
        v.cut(v.hoop((x, 0, c), .73, .022, 'x'), .01)
    return v.mesh()


# name: (its solid, its material on the sheet, blood on it)
SHEET = dict(eagle=(eagle, 'hoard', 0), wolf=(wolf, 'castle_stone', 0), visor=(visor, 'lift_steel', 0), niche=(niche, 'prison_stone', 0), cell_door=(cell_door, 'cell_steel', 0), cage=(cage, 'rusty_iron', 0),
             key=(key, 'hoard', 0), cup=(cup, 'hoard', 0), crown=(crown, 'hoard', 0), chest=(chest, 'hoard', 0), medal=(medal, 'old_silver', 0), spear=(spear, 'hoard', 0),
             gatling=(gatling, 'teal_steel', 0), lamp=(lamp, 'lamp_green', 0), dials=(dials, 'lift_steel', 0), pipe=(pipe, 'teal_steel', 0), switch=(switch, 'cell_steel', 0), keg=(keg, 'hall_panel', 0))
WITH = dict(wolf=[('wolf_teeth', wolf_teeth, 'bone')], cell_door=[('cell_lock', cell_lock, 'lift_steel')], cage=[('cage_bones', cage_bones, 'bone')], cup=[('cup_stones', cup_stones, 'crown_ruby')], crown=[('crown_velvet', crown_velvet, 'silk'), ('crown_stones', crown_stones, 'crown_sapphire')],
            chest=[('chest_panels', chest_panels, 'sign_red'), ('chest_stones', chest_stones, 'crown_sapphire')], medal=[('medal_ribbon', medal_ribbon, 'standard')], spear=[('spear_shaft', spear_shaft, 'stick')], gatling=[('gatling_bands', gatling_bands, 'cell_steel')], lamp=[('lamp_bulb', lamp_bulb, 'bulb'), ('lamp_brass', lamp_brass, 'old_brass')],
            dials=[('dials_glass', dials_glass, 'scope_glass'), ('dials_face', dials_face, 'lab_white'), ('dials_lamps', dials_lamps, 'crown_ruby')], pipe=[('pipe_straps', pipe_straps, 'cell_steel')], switch=[('switch_arrows', switch_arrows, 'sign_red')], keg=[('keg_hoops', keg_hoops, 'cell_steel')])

ATTACH = dict(PipeMuffler=dict(tag='Pipe Muffler', place='muzzle', size=2, does=dict(quiet=.75, kick=.9, long=8.8), parts=[('pipe', _muffler, 'teal_steel', 0.0), ('bands', _muffler_bands, 'cell_steel', 0.0)]),
              KeyholeSight=dict(tag='Keyhole Sight', place='top', size=1, does=dict(sight=(0, 0, KEYHOLE), spread=.8), parts=[('lock', _keyhole, 'lift_steel', 0.0), ('wire', _keyhole_wire, 'crown_ruby', 0.0)]),
              CorridorLamp=dict(tag='Corridor Lamp', place='side', size=1, does=dict(light=1), parts=[('shade', _shade, 'lamp_green', 0.0), ('bulb', _shade_bulb, 'bulb', 0.0), ('arm', _shade_arm, 'cell_steel', 0.0)]),
              SpearPoint=dict(tag='Golden Point', place='under', size=2, does=dict(blade=90), parts=[('head', _point, 'hoard', 0.0), ('shaft', _point_shaft, 'stick', 0.0), ('straps', _point_straps, 'cell_steel', 0.0)]),
              RocketTube=dict(tag='Sawn Rocket Tube', place='under', size=3, does=dict(fires='WRocket', ammo='WRocketAmmo', use=1, wait=50), parts=[('tube', _rocket_tube, 'olive_paint', 0.0), ('rocket', _rocket, 'cell_steel', 0.0)]),
              BeltTin=dict(tag='Belt Tin', place='magazine', size=2, does=dict(more=30), parts=[('tin', _tin, 'teal_steel', 0.0), ('rounds', _tin_rounds, 'hoard', 0.0)]),
              CellKeys=dict(tag='Cell Keys', place='charm', size=1, does={}, parts=[('ring', _keyring, 'cell_steel', 0.0), ('gold', _gold_key, 'hoard', 0.0), ('silver', _silver_key, 'old_silver', 0.0), ('number', _tag_number, 'sign_red', 0.0)]))
