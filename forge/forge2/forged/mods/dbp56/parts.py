"""DBP 56, Augustland Barrens: its own fittings: the last inn, its cellar, and the ground outside. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, turned
from ..knack import C3, ball, balls, bush, coil, flame, fret, rough, slab
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


_tip = lambda fn, a, k=1.0: lambda: at(fn(), (0, 0, 0), (a, 0, 0), scale=k)


def _keg(l, r, r2, n=18, gap=.035, axis='y', y0=0.0):
    """Staves round a middle: l long, r at the belly, r2 at the ends."""
    out, k = [], 9
    for i in range(n):
        a0, a1 = TAU * (i + gap) / n, TAU * (i + 1 - gap) / n
        V, Fc = [], []
        for q in range(k):
            t = -1 + 2 * q / (k - 1)
            R = r2 + (r - r2) * (1 - t * t)
            for a, d in ((a0, 0), (a1, 0), (a1, .14), (a0, .14)):
                p = (R - d) * math.cos(a), (R - d) * math.sin(a), l / 2 * t
                V.append((p[0], p[2] + y0, p[1]) if axis == 'y' else (p[0], p[1], p[2] + y0) if axis == 'z' else (p[2] + y0, p[0], p[1]))
        for q in range(k - 1):
            for e in range(4):
                a, b2 = 4 * q + e, 4 * q + (e + 1) % 4
                Fc += [(a, b2, a + 4), (b2, b2 + 4, a + 4)]
        Fc += [(0, 2, 1), (0, 3, 2), (4 * k - 4, 4 * k - 3, 4 * k - 2), (4 * k - 4, 4 * k - 2, 4 * k - 1)]
        Fc = np.array(Fc, np.int32)
        if axis == 'y':
            Fc = Fc[:, ::-1]
        out.append((np.array(V, np.float32), Fc))
    return out


def _solid(v, parts):
    """Staves into the clay, as hulls."""
    for V, _ in parts:
        n = len(V) // 4
        for q in range(n - 1):
            v.add(v.hull([tuple(p) for p in V[4 * q:4 * q + 8]]))
    return v


def tapped_keg(vox=.036):
    """BLUD0055 (keg_hoops, keg_tap, keg_cradle)."""
    v = Mud((-1.6, 1.6), (-1.8, 1.8), (-1.6, 1.6), vox)
    _solid(v, _keg(3.1, 1.40, 1.10, 14))
    return v.add(v.rody(0, 0, 1.06, -1.36, 1.36, .02)).cut(v.box((-.36, -.33), (-9, -1.32), (-9, 9)), .01).cut(v.box((.33, .36), (-9, -1.32), (-9, 9)), .01).mesh()


def keg_hoops():
    r = lambda y: 1.10 + .30 * (1 - (y / 1.55) ** 2) + .015
    return join([turned([(y - .11, r(y - .11) - .06), (y - .11, r(y - .11) + .05), (y + .11, r(y + .11) + .05), (y + .11, r(y + .11) - .06), (y - .11, r(y - .11) - .06)][:4], (0, 0, 0), 'y', 72) for y in (-1.38, -.72, .72, 1.38)])


def keg_tap():
    v = Mud((-.5, .5), (-2.4, -1.2), (-1.1, .1), .026)
    v.add(v.rody(0, -.62, .15, -2.05, -1.3, .02)).add(v.rody(0, -.62, .20, -1.46, -1.34, .02), .02).add(v.worm([(0, -1.95, -.62), (0, -1.97, -.98)], (.13, .10)), .03).add(v.worm([(0, -1.72, -.62), (0, -1.72, -.28)], .07), .02).add(v.box((-.26, .26), (-1.79, -1.65), (-.30, -.18), .05), .02)
    return v.mesh()


def keg_cradle():
    v = Mud((-1.8, 1.8), (-1.4, 1.4), (-1.9, -.4), .034)
    for y in (-.95, .95):
        v.add(v.box((-1.35, 1.35), (y - .16, y + .16), (-1.75, -.85), .03))
    v.cut(v.rody(0, 0, 1.42, -9, 9))
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.0, s * 1.26)), (-1.25, 1.25), (-1.72, -1.50), .03))
    return v.mesh()


def full_mug(vox=.030):
    """MIDBEER3 (mug_foam, mug_ale)."""
    v = Mud((-1.3, 2.0), (-1.3, 1.3), (-1.6, 1.4), vox)
    v.add(v.lathe([(-1.50, 1.14), (-1.36, 1.14), (-1.26, 1.02), (1.05, .94), (1.14, 1.02), (1.24, 1.0)])).cut(v.lathe([(-1.2, .78), (9, .78)]), .02)
    for k in range(12):
        a = TAU * k / 12
        v.cut(v.hull([(q * math.cos(a + d), q * math.sin(a + d), z) for q in (.94, 1.2) for d, z in ((-.17, -1.05), (.17, -1.05), (-.16, .80), (.16, .80))]), .03)
    v.add(v.worm(C3((.92, 0, .74), (1.52, 0, .72), (1.72, 0, -.10), (1.36, 0, -.80), (.98, 0, -.88)), (.15, .16, .15, .13)), .05).add(v.worm(C3((1.10, 0, .84), (1.26, 0, 1.12), (1.44, 0, 1.10)), (.09, .06)), .03)
    return rough(v, 5, .012).mesh()


def mug_foam():
    rng = np.random.default_rng(12)
    v = Mud((-1.3, 1.3), (-1.4, 1.3), (-.6, 2.1), .032)
    for _ in range(26):
        a, r = rng.uniform(0, TAU), .72 * math.sqrt(rng.uniform())
        v.add(v.egg((r * math.cos(a), r * math.sin(a), 1.28 + .30 * (1 - r)), (.34, .34, .30)), .06)
    for a, l in ((-1.9, 1.1), (-1.3, .7), (-2.5, .55)):
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.8 * c, .8 * s, 1.30), (1.08 * c, 1.08 * s, 1.24), (1.09 * c, 1.09 * s, 1.24 - l)), (.18, .15, .12)), .08)
    return v.mesh()


def mug_ale():
    return turned([(-1.15, 0), (-1.15, .76), (1.0, .76), (1.0, 0)], (0, 0, 0), 'z', 48)


def goods_shelf(vox=.034):
    """SSHELF12: self service. Please do not (shelf_glass, shelf_things)."""
    v = Mud((-1.7, 1.7), (-.8, .8), (-1.9, 1.9), vox)
    v.add(v.box((-1.55, 1.55), (-.56, .62), (-1.75, 1.75), .04)).cut(v.box((-1.38, 1.38), (-9, .46), (-1.58, -.10), .02), .01).cut(v.box((-1.38, 1.38), (-9, .46), (.08, 1.58), .02), .01)
    v.add(v.box((-1.64, 1.64), (-.64, .66), (1.68, 1.86), .04), .02)
    return rough(v, 3, .010).mesh()


def _bottle(x, y, z, r, h):
    return turned([(z, 0), (z, r), (z + h * .52, r), (z + h * .70, r * .40), (z + h * .94, r * .36), (z + h * .95, r * .50), (z + h, r * .50), (z + h + .001, 0)], (x, y, 0), 'z', 26)


def shelf_glass():
    return join([_bottle(-1.05, -.10, .08, .22, 1.20), _bottle(-.55, .08, .08, .19, .96), _bottle(-.14, -.16, .08, .20, 1.30), _bottle(.90, .02, -1.58, .24, 1.22)])


def shelf_things():
    v = Mud((-1.4, 1.4), (-.7, .5), (-1.7, 1.5), .030)
    v.add(v.egg((.72, -.05, .62), (.46, .40, .44))).add(v.hull([(.72 + s * x, y, z) for s in (1, -1) for x, y, z in ((.26, -.40, .42), (.24, .0, .42), (.18, -.40, .10), (.20, .05, .10))]), .08)
    for s in (1, -1):
        v.cut(v.egg((.72 + s * .17, -.46, .54), (.12, .18, .11)), .03)
    v.cut(v.egg((.72, -.48, .34), (.045, .12, .06)), .01)
    for x, r, h in ((-.92, .34, .74), (-.12, .40, .92)):
        v.add(v.lathe([(-1.57, r * .7), (-1.4, r * .95), (-1.57 + h * .55, r), (-1.57 + h * .85, r * .55), (-1.57 + h, r * .72)], (x, -.05)), .02)
    return v.mesh()


def fat_tallow(vox=.030):
    """FIREBLU1 (tallow_dish, tallow_fire)."""
    v = Mud((-1.1, 1.1), (-1.1, 1.1), (-1.6, 1.4), vox)
    v.add(v.lathe([(-1.45, .74), (-1.0, .62), (1.05, .54), (1.14, .60)])).cut(v.lathe([(.86, .30), (1.05, .46), (9, .5)]), .04)
    rng = np.random.default_rng(6)
    for k in range(12):
        a, l = TAU * k / 12 + rng.uniform(-.15, .15), rng.uniform(.5, 2.2)
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.48 * c, .48 * s, 1.12), (.62 * c, .62 * s, 1.0), (.64 * c, .64 * s, 1.0 - l * .5), (.68 * c, .68 * s, 1.0 - l)), (.09, .10, .095, .13)), .05)
    return v.mesh()


def tallow_dish():
    v = Mud((-1.4, 1.9), (-1.4, 1.4), (-1.8, -.9), .030)
    v.add(v.lathe([(-1.66, .90), (-1.54, 1.12), (-1.30, 1.26), (-1.24, 1.26)])).cut(v.lathe([(-1.50, .95), (-1.30, 1.14), (9, 1.14)]), .02).add(v.meet(v.hoop((1.48, 0, -1.34), .27, .07, 'y'), v.F * 0 + 9), .03)
    return v.mesh()


def tallow_fire():
    return join([flame((0, 0, .94), .20, .98, lean=.12)])


def honey_pot(vox=.030):
    """DBX_0094: the bees are extra (pot_honey, pot_lid)."""
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (-1.4, 1.1), vox)
    v.add(v.lathe([(-1.25, .72), (-1.10, .92), (-.4, 1.12), (.35, 1.02), (.62, .80), (.74, .88), (.86, .88)])).cut(v.lathe([(-1.0, .6), (-.3, .96), (.4, .84), (.6, .66), (9, .72)]), .02)
    for z in (-.72, -.40, -.08):
        v.add(v.meet(v.hoop((0, 0, z), 1.07 + .03 * (z > -.5), .055, 'z'), v.F * 0 + 9), .02)
    return rough(v, 9, .010).mesh()


def pot_honey():
    v = Mud((-1.3, 1.3), (-1.5, 1.2), (-1.3, 1.1), .030)
    v.add(v.lathe([(-.6, .8), (.66, .70), (.80, .70)]))
    for a, l in ((-1.75, 1.5), (-1.25, .8), (-2.3, .55)):
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.66 * c, .66 * s, .84), (.94 * c, .94 * s, .86), (1.08 * c, 1.08 * s, .30), (1.20 * c, 1.20 * s, .84 - l)), (.13, .13, .11, .13)), .08)
    return v.mesh()


def pot_lid():
    v = Mud((-.8, 1.5), (-.8, .8), (.4, 2.7), .028)
    d = np.array((.42, -.05, .90))
    d = d / np.linalg.norm(d)
    p0 = np.array((.05, 0, .55))
    v.add(v.worm([p0, p0 + d * 2.0], .085)).add(v.egg(tuple(p0 + d * 2.0), (.14, .14, .14)), .02)
    return v.mesh()


def self_broom(vox=.032):
    """MID_BUCK (broom_stick)."""
    v = Mud((-1.2, 1.2), (-.7, .7), (-2.2, .3), vox)
    rng = np.random.default_rng(7)
    v.add(v.lathe([(-.45, .28), (-.1, .24), (.05, .18)], squash=.75)).add(v.lathe([(-2.0, .60), (-1.2, .58), (-.6, .36), (-.4, .28)], squash=.55), .04)
    for k in range(58):
        x, y = rng.uniform(-1, 1), rng.uniform(-1, 1)
        v.add(v.worm(C3((.22 * x, .16 * y, -.35), (.52 * x, .30 * y, -1.0), (.82 * x + rng.normal(0, .04), .42 * y, -2.08 + rng.uniform(0, .22))), (.050, .045, .022)))
    return v.mesh()


def broom_stick():
    out = [tube(C3((0, 0, -.5), (.04, 0, .8), (-.03, 0, 2.2)), .115, 14), ball((-.03, 0, 2.2), .115, 12)]
    for z, r in ((-.12, .27), (-.20, .285), (-.28, .295), (-.52, .33), (-.60, .35)):
        out.append(tube([(r * math.cos(a), r * .72 * math.sin(a), z) for a in L(0, TAU, 30, endpoint=False)], .045, 7, close=True))
    return join(out)


def lit_clod(vox=.036):
    """DBX_0053: a piece of the ground, brought in to have a look at. It has been looking back (clod_light)."""
    v = Mud((-1.8, 1.8), (-1.5, 1.5), (-1.4, 1.2), vox)
    from scipy.spatial import Voronoi
    rng = np.random.default_rng(3)
    P = np.array([(-1.9 + .95 * i + rng.uniform(-.24, .24), -1.5 + .95 * j + rng.uniform(-.24, .24)) for i in range(5) for j in range(4)])
    V = Voronoi(np.r_[P, [(-9, 0), (9, 0), (0, 9), (0, -9)]])
    for k in range(len(P)):
        R = V.vertices[V.regions[V.point_region[k]]]
        c = R.mean(0)
        if np.hypot(c[0] / 1.55, c[1] / 1.25) > 1.05:
            continue
        q = c + (R - c) * .88
        h = .30 + rng.uniform(-.14, .22) - .35 * np.hypot(c[0] / 1.6, c[1] / 1.3) ** 2
        v.add(v.hull([(*np.clip(p, -1.75, 1.75), z) for p in q for z in (h,)] + [(*(c + (p - c) * .7) * .8, -1.05 + .3 * np.hypot(*c)) for p in q]), .02)
    return rough(v, 5, .040).mesh()


def clod_light():
    v = Mud((-1.7, 1.7), (-1.4, 1.4), (-1.1, .5), .034)
    return v.add(v.egg((0, 0, -.16), (1.16, .92, .30))).mesh()


# ================================================================ on a gun
def stave_brake(vox=.028):
    """Muzzle: a very small keg with no ends."""
    v = Mud((-.1, 3.4), (-1.2, 1.2), (-1.2, 1.2), vox)
    _solid(v, _keg(2.9, 1.02, .82, 12, .04, 'x', 1.75))
    return v.add(v.rodx(0, 0, .74, 0, 3.15, .02)).cut(v.lathe([(-9, .48), (9, .48)], axis='x'), .01).mesh()


def brake_hoops():
    r = lambda x: .82 + .20 * (1 - ((x - 1.75) / 1.45) ** 2) + .01
    return join([turned([(x - .09, r(x - .09) - .05), (x - .09, r(x - .09) + .045), (x + .09, r(x + .09) + .045), (x + .09, r(x + .09) - .05)], (0, 0, 0), 'x', 64) for x in (.48, 1.12, 2.38, 3.02)])


def glass_sight():
    """Top: the bottom of one. Things look better through it."""
    v = Mud((-.95, .95), (-1.2, 1.2), (-.05, 2.65), .028)
    v.add(v.box((-.80, .80), (-.50, .50), (0, .28), .05)).add(v.hull([(x, y, z) for x in (-.16, .16) for y, z in ((-.42, .26), (.42, .26), (-.28, .68), (.28, .68))]), .03)
    v.add(v.rodx(0, 1.52, 1.04, -.30, .30, .05), .02).cut(v.rodx(0, 1.52, .84, -9, 9), .02)
    for k in range(14):
        a = TAU * k / 14
        v.cut(v.worm([(-.5, 1.10 * math.cos(a), 1.52 + 1.10 * math.sin(a)), (.5, 1.10 * math.cos(a), 1.52 + 1.10 * math.sin(a))], .10), .03)
    return v.mesh()


def glass_mark():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .020, 6)
    return join([at(ring(.50, .020), (0, 0, 1.52), (0, 0, 90)), ball((0, 0, 1.52), .040, 9)] + [P((s * .56, 1.52), (s * .84, 1.52)) for s in (1, -1)] + [P((0, .68), (0, .96))])


def jar_light():
    """Side: a jar, a candle end, a bit of wire."""
    v = Mud((-.95, .95), (-.05, 1.6), (-1.0, 1.2), .028)
    v.add(v.box((-.75, .75), (0, .20), (-.30, .30), .04)).add(v.worm(C3((0, .16, .1), (0, .5, .72), (0, .86, 1.02), (0, .86, .92)), .07), .03)
    for z in (-.80, -.72, .52, .60):
        v.add(v.meet(v.hoop((0, .86, z), .50 if z < 0 else .42, .045, 'z'), v.F * 0 + 9), .01)
    for k in range(4):
        a = TAU * (k + .5) / 4
        v.add(v.worm(C3((.50 * math.cos(a), .86 + .50 * math.sin(a), -.78), (.53 * math.cos(a), .86 + .53 * math.sin(a), 0), (.42 * math.cos(a), .86 + .42 * math.sin(a), .58)), .035), .01)
    for s in (1, -1):
        v.add(v.worm(C3((s * .42, .86, .58), (s * .30, .86, .88), (0, .86, .98)), .035), .01)
    return v.mesh()


def jar_glow():
    return turned([(-.78, 0), (-.78, .42), (-.70, .48), (.30, .48), (.46, .38), (.66, .38), (.66, 0)], (0, .86, 0), 'z', 40)


def bread_knife(vox=.028):
    """Under: there has not been bread since July."""
    v = Mud((.9, 5.2), (-.25, .25), (-1.6, .0), vox)
    v.add(v.hull([(x, s * .07, z) for s in (1, -1) for x, z in ((1.2, -.34), (4.4, -.34), (5.0, -.66), (1.2, -.70), (4.9, -.80))])).add(v.hull([(x, s * t, z) for s in (1, -1) for x, z, t in ((1.3, -.66, .07), (4.9, -.74, .06), (1.3, -1.16, .012), (4.7, -1.10, .012), (5.0, -.80, .02))]), .02)
    for k in range(14):
        v.cut(v.egg((1.55 + .235 * k, 0, -1.24), (.115, .4, .17)), .005)
    return v.mesh()


def bread_grip():
    v = Mud((-.1, 1.7), (-.5, .5), (-1.4, .1), .030)
    v.add(v.box((0, 1.2), (-.36, .36), (-.28, 0), .05)).add(v.hull([(x, s * .24, z) for s in (1, -1) for x, z in ((.0, -.20), (1.45, -.24), (1.45, -1.16), (.10, -1.24))]), .06)
    for x in (.35, .75, 1.15):
        for s in (1, -1):
            v.add(v.egg((x, s * .25, -.72), (.08, .05, .08)), .01)
    return v.mesh()


def keg_mag(vox=.030):
    """Magazine: on draught."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-3.9, .1), vox)
    _solid(v, _keg(2.7, 1.02, .82, 12, .04, 'z', -2.32))
    return v.add(v.lathe([(-3.55, .78), (-1.05, .78)])).mesh()


def kmag_iron():
    r = lambda z: .82 + .20 * (1 - ((z + 2.32) / 1.35) ** 2) + .01
    v = Mud((-1.1, 1.1), (-.9, .9), (-1.2, .1), .030)
    v.add(v.box((-.72, .72), (-.44, .44), (-.85, 0), .05)).add(v.lathe([(-1.10, .78), (-.80, .70)]), .03)
    out = [v.mesh()] + [turned([(z - .09, r(z - .09) - .05), (z - .09, r(z - .09) + .045), (z + .09, r(z + .09) + .045), (z + .09, r(z + .09) - .05)], (0, 0, 0), 'z', 64) for z in (-1.18, -1.78, -2.86, -3.46)]
    w = Mud((-.4, .4), (.9, 1.7), (-2.8, -1.9), .024)
    w.add(w.rody(0, -2.32, .12, .95, 1.42, .02)).add(w.rody(0, -2.32, .17, 1.0, 1.10, .02), .01).add(w.worm([(0, 1.36, -2.32), (0, 1.38, -2.60)], (.10, .08)), .02).add(w.box((-.20, .20), (1.20, 1.30), (-2.12, -2.03), .03), .01).add(w.worm([(0, 1.25, -2.3), (0, 1.25, -2.06)], .05), .01)
    return join(out + [w.mesh()])


_hang = lambda p: at(p, (.0, 0, -2.0), (0, 6, 180), scale=.50)


def tiny_mug():
    """One more."""
    return _hang(full_mug())


def tiny_foam():
    return _hang(mug_foam())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.12)], .24, .035)])


SHEET = dict(tapped_keg=(tapped_keg, 'keg_oak', 0), full_mug=(full_mug, 'inn_pewter', 0), goods_shelf=(goods_shelf, 'pantry_board', 0), fat_tallow=(fat_tallow, 'inn_tallow', 0), honey_pot=(honey_pot, 'barren_gold', 0), self_broom=(self_broom, 'broom_straw', 0), lit_clod=(_tip(lit_clod, 36, .95), 'barren_brown', 0))
WITH = dict(tapped_keg=[('keg_hoops', keg_hoops, 'hoop_iron'), ('keg_tap', keg_tap, 'inn_pewter'), ('keg_cradle', keg_cradle, 'barn_grey')], full_mug=[('mug_foam', mug_foam, 'ale_foam'), ('mug_ale', mug_ale, 'inn_ale')], goods_shelf=[('shelf_glass', shelf_glass, 'inn_glass'), ('shelf_things', shelf_things, 'inn_tallow')], fat_tallow=[('tallow_dish', tallow_dish, 'hoop_iron'), ('tallow_fire', tallow_fire, 'inn_flame')],
            honey_pot=[('pot_honey', pot_honey, 'inn_honey'), ('pot_lid', pot_lid, 'keg_oak')], self_broom=[('broom_stick', broom_stick, 'barn_grey')], lit_clod=[('clod_light', _tip(clod_light, 36, .95), 'dusk_gold')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    StaveBrake=dict(tag='No Ends', place='muzzle', size=2, does=dict(kick=.80, long=3.2), parts=[('staves', stave_brake, 'keg_oak', 0.0), ('hoops', brake_hoops, 'hoop_iron', 0.0)]),
    GlassSight=dict(tag='Bottom of the Glass', place='top', size=2, does=dict(sight=(0, 0, 1.52)), parts=[('ring', glass_sight, 'inn_pewter', 0.0), ('mark', glass_mark, 'dusk_gold', 0.0)]),
    JarLight=dict(tag='A Bit of Wire', place='side', size=2, does=dict(light=1), parts=[('wire', jar_light, 'hoop_iron', 0.0), ('glow', jar_glow, 'inn_flame', 0.0)]),
    BreadKnife=dict(tag='No Bread Since July', place='under', size=2, does=dict(blade=85), parts=[('blade', bread_knife, 'inn_pewter', 0.0), ('grip', bread_grip, 'pantry_board', 0.0)]),
    KegMag=dict(tag='On Draught', place='magazine', size=3, does=dict(more=75), parts=[('staves', keg_mag, 'keg_oak', 0.0), ('iron', kmag_iron, 'hoop_iron', 0.0)]),
    TinyMug=dict(tag='One More', place='charm', size=1, does={}, parts=[('mug', tiny_mug, 'inn_pewter', 0.0), ('foam', tiny_foam, 'ale_foam', 0.0), ('chain', tiny_ring, 'hoop_iron', 0.0)]))
