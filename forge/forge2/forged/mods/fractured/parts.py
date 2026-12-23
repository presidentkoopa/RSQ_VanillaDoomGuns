"""Fractured Worlds: its own fittings: broken stone, what grew in it, and the lamp to look at it by. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _spar(v, a, b2, r, n=6, tip=.35, seed=0):
    """A crystal in clay from a to b2, r thick."""
    a, b2 = np.asarray(a, float), np.asarray(b2, float)
    d = b2 - a
    l = np.linalg.norm(d)
    d = d / l
    u = np.cross(d, (.3, .2, .9) if abs(d[2]) < .9 else (1, 0, 0))
    u = u / np.linalg.norm(u)
    w = np.cross(d, u)
    rng = np.random.default_rng(seed)
    P = []
    for k in range(n):
        t = TAU * k / n + .3
        q = u * math.cos(t) + w * math.sin(t)
        P += [tuple(a + q * r * .85), tuple(a + d * l * (1 - tip) * rng.uniform(.9, 1.0) + q * r)]
    P.append(tuple(b2 + (u * rng.uniform(-.2, .2) + w * rng.uniform(-.2, .2)) * r))
    return v.add(v.hull(P), .003)


def _halves(v, R, s, seed, n=5, amp=.16):
    """What is left of clay when a jagged plane takes one side of it: s which side."""
    rng = np.random.default_rng(seed)
    Y = L(-R, R, n + 1)
    Z = L(-R, R, n + 1)
    X = rng.uniform(-amp, amp, (n + 1, n + 1))
    from scipy.interpolate import RegularGridInterpolator
    f = RegularGridInterpolator((Y, Z), X, bounds_error=False, fill_value=0.0)
    yy, zz = np.broadcast_arrays(v.Y, v.Z)
    yy, zz = np.asarray(yy).squeeze(), np.asarray(zz).squeeze()
    y1, z1 = np.unique(yy), np.unique(zz)
    g = f(np.stack(np.meshgrid(y1, z1, indexing='ij'), -1)).astype(np.float32)
    v.F = np.minimum(v.F, s * (v.X - g[None, :, :])).astype(np.float32)
    return v


def split_world(vox=.032):
    """The model in the first hall. It was in one piece in the catalogue (world_far, world_core)."""
    v = Mud((-1.9, .5), (-1.7, 1.7), (-1.7, 1.7), vox)
    v.add(v.egg((0, 0, 0), (1.42, 1.42, 1.42)))
    _halves(rough(v, 4, .055, (3, 9)), 1.7, -1, 3)
    return at(v.mesh(), (-.36, 0, .12), (0, 9, 0))


def world_far():
    v = Mud((-.5, 1.9), (-1.7, 1.7), (-1.7, 1.7), .032)
    v.add(v.egg((0, 0, 0), (1.42, 1.42, 1.42)))
    _halves(rough(v, 4, .055, (3, 9)), 1.7, 1, 3)
    w = Mud((-1.0, 1.6), (-1.7, 1.2), (-2.1, 2.1), .028)
    rng = np.random.default_rng(5)
    for k in range(7):
        c = np.array((rng.uniform(-.3, .4), rng.uniform(-1.3, .2), rng.choice((-1, 1)) * rng.uniform(1.45, 1.95)))
        P = c + rng.normal(0, .10, (9, 3))
        w.add(w.hull([tuple(p) for p in P]))
    return join([at(v.mesh(), (.38, 0, -.10), (0, -9, 0)), w.mesh()])


def world_core():
    v = Mud((-1.2, 1.2), (-1.4, 1.4), (-1.4, 1.4), .030)
    v.add(v.egg((0, 0, 0), (.72, .95, .95)))
    rng = np.random.default_rng(7)
    for k in range(15):
        a = rng.uniform(0, TAU)
        q = rng.uniform(.75, 1.22)
        _spar(v, (rng.uniform(-.1, .1), .4 * math.cos(a), .4 * math.sin(a)), (rng.uniform(-.24, .30), q * math.cos(a), q * math.sin(a)), rng.uniform(.10, .19), seed=k)
    return v.mesh()


def fault_stone(vox=.034):
    """PPOCK5 (stone_spars)."""
    v = Mud((-1.9, 1.9), (-1.5, 1.5), (-1.5, 1.5), vox)
    rng = np.random.default_rng(12)
    for s, c, a in ((-1, (-.86, 0, -.05), 14), (1, (.88, .05, -.10), -17)):
        P = []
        for _ in range(26):
            q = rng.normal(0, 1, 3)
            q = q / np.linalg.norm(q) * (.78, 1.12, 1.22)
            P.append((c[0] + q[0] + math.radians(a) * q[2] * -.55, c[1] + q[1], max(-1.12, c[2] + q[2])))
        v.add(v.hull(P), .01)
    v.cut(v.hull([(x, y, z) for y in (-2, 2) for x, z in ((-.06, -.95), (.06, -.95), (-.46, 2), (.46, 2))]), .0)
    return rough(v, 7, .055, (3, 9)).mesh()


def stone_spars():
    v = Mud((-1.4, 1.4), (-1.6, 1.4), (-1.3, 2.1), .028)
    rng = np.random.default_rng(3)
    for k in range(40):
        y, z = rng.uniform(-1.0, .8), rng.uniform(-.85, .45)
        a = rng.uniform(-.75, .75)
        l = rng.uniform(.55, 1.45) * (1.0 if z > -.3 else .6)
        _spar(v, (0, y, z), (l * math.sin(a) * .75, y - rng.uniform(.0, .45), z + l * math.cos(a)), rng.uniform(.10, .21), seed=k)
    return v.mesh()


def teal_spring(vox=.034):
    """TGRNA0: it was a fountain. It went up, and it has not come down (spring_spars)."""
    v = Mud((-1.8, 1.8), (-1.8, 1.8), (-1.9, -.1), vox)
    O = lambda z, r: [(r * math.cos(TAU * (k + .5) / 8), r * math.sin(TAU * (k + .5) / 8), z) for k in range(8)]
    v.add(v.hull(O(-1.8, 1.55) + O(-1.45, 1.55))).add(v.hull(O(-1.5, 1.30) + O(-.75, 1.42))).add(v.hull(O(-.80, 1.55) + O(-.50, 1.55)), .02).cut(v.hull(O(-1.0, 1.10) + O(.5, 1.28)), .02)
    v.cut(v.hull([(x, y, z) for x, y in ((.35, -1.0), (.62, -1.0), (.45, -2), (.80, -2)) for z in (-1.4, .5)]), .02)
    for k in range(8):
        a = TAU * k / 8
        v.cut(v.egg((1.42 * math.cos(a), 1.42 * math.sin(a), -1.12), (.20, .20, .20)), .03)
    return rough(v, 9, .030).mesh()


def spring_spars():
    v = Mud((-1.9, 1.9), (-1.9, 1.9), (-1.1, 2.3), .032)
    v.add(v.lathe([(-1.0, 1.05), (-.78, 1.20), (-.70, .6), (-.5, .3)]))
    rng = np.random.default_rng(6)
    _spar(v, (0, 0, -.9), (.06, -.04, 2.15), .30, 7, .22, 1)
    for k in range(15):
        a = TAU * k / 15 * 2 + rng.uniform(-.2, .2)
        t = .16 + .055 * k + rng.uniform(-.05, .05)
        l = 2.5 - .11 * k
        _spar(v, (.12 * math.cos(a), .12 * math.sin(a), -.8), (l * math.sin(t) * math.cos(a) * .72, l * math.sin(t) * math.sin(a) * .72, -.8 + l * math.cos(t)), .20 - .005 * k, 6, .3, k)
    for k in range(9):
        a = rng.uniform(0, TAU)
        c = np.array((1.25 * math.cos(a), 1.25 * math.sin(a), rng.uniform(.5, 1.6)))
        _spar(v, c - (0, 0, .12), c + (.02, 0, .14), .055, 5, .5, k)
    return v.mesh()


def cell_chest(vox=.032):
    """CELPA0 (chest_cells, chest_lid)."""
    v = Mud((-1.8, 1.8), (-1.1, 1.1), (-1.3, 1.3), vox)
    v.add(v.box((-1.6, 1.6), (-.85, .85), (-1.1, .62), .08)).cut(v.box((-1.36, 1.36), (-9, -.36), (-.74, .40), .05), .02)
    for k in range(5):
        x = -1.36 + .68 * k
        v.add(v.box((x - .055, x + .055), (-.86, -.3), (-.78, .44), .01))
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.50, s * 1.70)), (-.40, .40), (-.30, .10), .05), .03)
    return rough(v, 5, .008).mesh()


def chest_lid():
    v = Mud((-1.9, 1.9), (-1.2, 1.2), (.4, 1.4), .032)
    v.add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((1.70, .95, .58), (1.70, .95, .80), (1.42, .68, 1.12))]), .02)
    for x in (-.7, 0, .7):
        v.add(v.lathe([(1.0, .22), (1.20, .22), (1.26, .16)], (x, 0)), .02)
    v.add(v.box((-.22, .22), (-1.08, -.8), (.46, .80), .04), .02)
    return v.mesh()


def chest_cells():
    return join([turned([(z0, 0), (z0, .20), (z1, .20), (z1, 0)], (x, -.52, 0), 'z', 22) for x, z0, z1 in ((-1.02, -.70, .34), (-.34, -.70, .08), (.34, -.70, .34), (1.02, -.70, -.34))])


def drop_lamp(vox=.028):
    """TLMPA0: follow the chain up. It is long. It is longer than the room (lamp_glow, lamp_chain)."""
    v = Mud((-1.0, 1.0), (-1.0, 1.0), (-2.0, .5), vox)
    O = lambda z, r, n=6: [(r * math.cos(TAU * (k + .5) / n), r * math.sin(TAU * (k + .5) / n), z) for k in range(n)]
    v.add(v.hull(O(-.42, .82) + O(-.30, .86) + O(.05, .40))).add(v.hull(O(.0, .34) + O(.20, .20))).add(v.hull(O(-1.72, .56) + O(-1.58, .80) + O(-1.46, .80)))
    for k in range(6):
        a = TAU * (k + .5) / 6
        v.add(v.worm([(.72 * math.cos(a), .72 * math.sin(a), -1.5), (.76 * math.cos(a), .76 * math.sin(a), -.36)], .055), .01)
    for z in (-1.14, -.72):
        for k in range(6):
            a, c = TAU * (k + .5) / 6, TAU * (k + 1.5) / 6
            v.add(v.worm([(.74 * math.cos(a), .74 * math.sin(a), z), (.74 * math.cos(c), .74 * math.sin(c), z)], .032), .01)
    return v.mesh()


def lamp_glow():
    v = Mud((-.8, .8), (-.8, .8), (-1.6, -.3), .030)
    return v.add(v.hull([(.60 * math.cos(TAU * (k + .5) / 6), .60 * math.sin(TAU * (k + .5) / 6), z) for k in range(6) for z in (-1.5, -.40)])).mesh()


def lamp_chain():
    return join([at(ring(.17, .05), (0, 0, .32)), chain([(0, 0, .45), (0, 0, 2.3)], .34, .050)])


def pull_gate(vox=.030):
    """FFIELDG6: it is on both sides of itself (gate_field, gate_lights)."""
    v = Mud((-1.9, 1.9), (-.65, .65), (-1.95, 1.95), vox)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.18, s * 1.70)), (-.40, .40), (-1.75, 1.75), .05)).cut(v.box(sorted((s * .9, s * 1.32)), (-.20, .20), (-1.42, 1.42), .02), .01)
        for z in (-1.75, 1.75):
            v.add(v.box(sorted((s * 1.05, s * 1.82)), (-.50, .50), sorted((z - .18, z + .12) if z > 0 else (z - .12, z + .18)), .05), .02)
        for k in range(4):
            v.cut(v.box(sorted((s * 1.36, s * 1.56)), (-9, -.32), (-1.22 + .70 * k, -.86 + .70 * k), .03), .01)
    v.add(v.box((-1.3, 1.3), (-.30, .30), (1.50, 1.78), .04), .02).add(v.box((-1.3, 1.3), (-.30, .30), (-1.78, -1.50), .04), .02)
    return rough(v, 6, .012).mesh()


def gate_field():
    out = []
    for k in range(8):
        z = -1.26 + .36 * k
        out.append(tube([(x, .05 * math.sin(6 * x + k), z + .025 * math.sin(9 * x + 2 * k)) for x in L(-1.30, 1.30, 30)], .060, 8))
    return join(out)


def gate_lights():
    return join([at(slab((-.08, .08), (-.03, .03), (-.15, .15), .02), (s * 1.46, -.33, -1.04 + .70 * k)) for s in (1, -1) for k in range(4)])


def still_mind(vox=.026):
    """PINVA0: it thinks it is asleep. So did we (mind_eyes, mind_stand)."""
    v = Mud((-1.3, 1.3), (-1.45, 1.35), (-1.0, 1.65), vox)
    v.add(v.egg((0, .10, .50), (1.05, 1.14, 1.04))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.66, -.98, .10), (.44, -1.12, -.10), (.40, -1.06, -.78), (.60, -.30, -.70), (.80, -.10, .0))]), .10)
    for s in (1, -1):
        v.add(v.egg((s * .72, -.72, .02), (.26, .28, .18)), .10)
        v.cut(v.egg((s * .40, -1.04, .34), (.30, .34, .25), turn=-14 * s), .05)
        v.cut(v.hull([(s * .02, y, z) for y, z in ((-1.5, .06), (-1.5, -.14), (-.9, .06))] + [(s * .16, -1.5, -.14), (s * .05, -1.5, .10), (s * .16, -.9, -.14)]), .02)
        v.cut(v.egg((s * 1.08, -.18, .12), (.22, .42, .34)), .10)
    v.cut(v.box((-.42, .42), (-1.6, -.94), (-.54, -.49), .01), .015)
    for x in L(-.36, .36, 6):
        v.cut(v.box((x - .014, x + .014), (-1.6, -1.0), (-.74, -.30), .005), .015)
    return v.mesh()


def mind_eyes():
    return balls([(s * .39, -.90, .33) for s in (1, -1)], .13, 14)


def mind_stand():
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-2.1, .7), .032)
    v.add(v.lathe([(-1.95, .95), (-1.75, 1.0), (-1.62, .60), (-1.40, .30), (-1.15, .34), (-1.0, .62), (-.92, .60)]))
    for k in range(4):
        a = TAU * (k + .5) / 4
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.42 * c, .42 * s, -1.05), (1.05 * c, 1.05 * s, -.78), (1.32 * c, 1.32 * s, -.10), (1.12 * c, 1.12 * s, .48)), (.16, .15, .11, .03)), .05)
    return rough(v, 3, .016).mesh()


# ================================================================ on a gun
def grown_brake(vox=.028):
    """Muzzle: it was a plain one. It was left by the window."""
    v = Mud((-.1, 3.9), (-1.1, 1.1), (-1.1, 1.1), vox)
    v.add(v.lathe([(0, .74), (.34, .74), (.40, .62), (1.5, .62), (1.56, .70), (3.1, .70), (3.2, .64), (3.45, .60)], axis='x')).cut(v.lathe([(-9, .47), (9, .47)], axis='x'), .01)
    rng = np.random.default_rng(3)
    P = [(1.0 + .24 * k + rng.uniform(-.05, .05), .70 * math.cos(1.1 + .55 * k), .70 * math.sin(1.1 + .55 * k)) for k in range(10)]
    v.cut(v.worm(np.array(P), .06), .01)
    return rough(v, 4, .008).mesh()


def brake_spars():
    v = Mud((.4, 4.2), (-1.5, 1.5), (-1.5, 1.5), .026)
    rng = np.random.default_rng(8)
    for k in range(16):
        a = 1.1 + .36 * k
        x = 1.0 + .15 * k
        l = rng.uniform(.45, .85)
        r0 = np.array((x, .60 * math.cos(a), .60 * math.sin(a)))
        d = np.array((rng.uniform(.5, 1.0), math.cos(a), math.sin(a)))
        _spar(v, r0, r0 + d / np.linalg.norm(d) * l, rng.uniform(.10, .17), 6, .35, k)
    return v.cut(v.lathe([(-9, .52), (9, .52)], axis='x')).mesh()


def halved_sight():
    """Top: two halves of a ring. They are not from the same ring."""
    v = Mud((-.95, .95), (-1.3, 1.3), (-.05, 2.7), .028)
    v.add(v.box((-.85, .85), (-.50, .50), (0, .30), .05)).add(v.box((-.16, .16), (-.34, .34), (.2, .52), .04), .03)
    for s, x0, dz in ((1, -.05, .10), (-1, .05, -.06)):
        A = L(-math.pi * .46, math.pi * .42, 26)
        P = np.array([(x0, s * (.12 + .92 * math.cos(a)), 1.50 + dz + .98 * math.sin(a)) for a in A])
        v.add(v.worm(P, (.14, .15, .13, .15, .10)), .01)
        v.add(v.worm([(0, s * .28, .42), tuple(P[1])], .10), .02)
    return rough(v, 7, .022).mesh()


def halved_bits():
    v = Mud((-.4, .4), (-1.4, 1.4), (.4, 2.9), .024)
    rng = np.random.default_rng(9)
    for s, dz in ((1, .10), (-1, -.06)):
        for a in (math.pi * .42, math.pi * .30, -math.pi * .05):
            c = np.array((0, s * (.12 + .92 * math.cos(a)), 1.50 + dz + .98 * math.sin(a)))
            d = np.array((rng.uniform(-.4, .4), s * -math.sin(a) * .9 + s * .15, math.cos(a) + .2))
            _spar(v, c, c + d / np.linalg.norm(d) * rng.uniform(.26, .42), .075, 6, .4, int(a * 9) + 3)
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .020, 6)
    return join([v.mesh(), P((-.70, 1.46), (-.16, 1.46)), P((.16, 1.54), (.70, 1.54)), P((-.03, .80), (-.03, 1.30)), ball((0, 0, 1.50), .038, 9)])


_L = dict(to=(0, .82, .62), turn=(0, 0, 0), scale=.52)


def side_chain():
    """Side: the lamp, on what is left of the chain."""
    v = Mud((-1.0, 1.0), (-.05, 1.2), (-.45, 1.3), .028)
    v.add(v.box((-.80, .80), (0, .20), (-.30, .30), .04)).add(v.worm(C3((0, .12, .10), (0, .28, .75), (0, .62, 1.08), (0, .84, 1.02)), .075), .03).add(v.egg((0, .84, .98), (.10, .10, .10)), .02)
    return join([v.mesh(), at(drop_lamp(), **_L), at(ring(.12, .034), (0, .82, .84))])


def side_glow():
    return at(lamp_glow(), **_L)


def grown_blade(vox=.026):
    """Under: nobody fitted it. It grew there."""
    v = Mud((.5, 5.4), (-.6, .6), (-1.8, .1), vox)
    _spar(v, (.9, 0, -.72), (5.1, .04, -.92), .33, 6, .55, 2)
    for k, (x, l, r, z) in enumerate(((1.5, 1.7, .17, -.98), (2.2, 1.6, .15, -.52), (1.8, 1.2, .13, -1.12), (2.7, 1.1, .11, -1.0), (1.1, 1.0, .14, -.46))):
        _spar(v, (x, .05 * (-1) ** k, z), (x + l, .16 * (-1) ** k, z + (-.30 if z < -.7 else .12)), r, 6, .45, k)
    return v.mesh()


def grown_root():
    v = Mud((-.1, 2.0), (-.65, .65), (-1.45, .1), .030)
    v.add(v.box((0, 1.5), (-.36, .36), (-.30, 0), .05)).add(v.hull([(x, s * y, z) for s in (1, -1) for x, y, z in ((.05, .34, -.2), (1.45, .34, -.2), (.15, .40, -1.05), (1.30, .42, -1.10), (.55, .30, -1.32), (1.65, .20, -.72))]), .03)
    return rough(v, 5, .050, (3, 8)).mesh()


def cell_mag():
    """Magazine: still charged. The place that charged it is not there now."""
    v = Mud((-1.2, 1.2), (-.8, .8), (-3.9, .1), .030)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05)).add(v.hull([(s * x, t * y, z) for s in (1, -1) for t in (1, -1) for x, y, z in ((.80, .48, -.60), (1.0, .60, -.85), (1.0, .60, -3.45), (.82, .48, -3.68))]), .02)
    for s in (1, -1):
        v.cut(v.box((-.78, .78), sorted((s * .42, s * 9)), (-3.25, -1.05), .04), .02)
        for k in range(4):
            v.add(v.box((-.80 + .53 * k - .04, -.80 + .53 * k + .04), sorted((s * .36, s * .60)), (-3.3, -1.0), .01))
        v.add(v.box((-.82, .82), sorted((s * .36, s * .60)), (-2.20, -2.08), .01))
    return rough(v, 4, .006).mesh()


def mag_cells():
    return join([turned([(z0, 0), (z0, .17), (z1, .17), (z1, 0)], (-.535 + .53 * k, s * .40, 0), 'z', 20) for s in (1, -1) for k, (z0, z1) in enumerate(((-3.20, -1.10), (-3.20, -1.62), (-3.20, -2.50)))])


_hang = lambda p: at(p, (0, 0, -2.1), (0, 8, 180), scale=.50)


def tiny_world():
    """Handle with care. Too late."""
    return _hang(split_world())


def tiny_far():
    return _hang(world_far())


def tiny_core():
    return _hang(world_core())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.42)], .26, .035)])


_yaw = lambda fn, a, k=1.0: lambda: at(fn(), (0, 0, 0), (0, 0, a), scale=k)
SHEET = dict(split_world=(_yaw(split_world, 34, .9), 'fault_teal', 0), fault_stone=(fault_stone, 'fault_rose', 0), teal_spring=(teal_spring, 'world_tan', 0), cell_chest=(cell_chest, 'cell_grey', 0), drop_lamp=(drop_lamp, 'world_iron', 0), pull_gate=(pull_gate, 'world_iron', 0), still_mind=(_yaw(still_mind, 30), 'prism_teal', 0))
WITH = dict(split_world=[('world_far', _yaw(world_far, 34, .9), 'fault_teal'), ('world_core', _yaw(world_core, 34, .9), 'prism_teal')], fault_stone=[('stone_spars', stone_spars, 'prism_rose')], teal_spring=[('spring_spars', spring_spars, 'prism_blue')], cell_chest=[('chest_cells', chest_cells, 'pull_field'), ('chest_lid', chest_lid, 'world_iron')], drop_lamp=[('lamp_glow', lamp_glow, 'lamp_bone'), ('lamp_chain', lamp_chain, 'world_iron')],
            pull_gate=[('gate_field', gate_field, 'pull_field'), ('gate_lights', gate_lights, 'prism_rose')], still_mind=[('mind_eyes', _yaw(mind_eyes, 30), 'fault_red'), ('mind_stand', _yaw(mind_stand, 30), 'world_iron')])

# what this mod puts on a gun. Its own guns: docs/mods/fractured/KIT.md. Nothing here fires
ATTACH = dict(
    GrownBrake=dict(tag='Left by the Window', place='muzzle', size=2, does=dict(hurt=1.12, kick=.86, long=3.45), parts=[('tube', grown_brake, 'world_iron', 0.0), ('spars', brake_spars, 'prism_rose', 0.0)]),
    HalvedSight=dict(tag='Not the Same Ring', place='top', size=2, does=dict(sight=(0, 0, 1.50)), parts=[('halves', halved_sight, 'world_tan', 0.0), ('bits', halved_bits, 'prism_teal', 0.0)]),
    ChainLamp=dict(tag='What Is Left of the Chain', place='side', size=2, does=dict(light=1), parts=[('iron', side_chain, 'world_iron', 0.0), ('glow', side_glow, 'lamp_bone', 0.0)]),
    GrownBlade=dict(tag='Nobody Fitted It', place='under', size=3, does=dict(blade=105), parts=[('spar', grown_blade, 'prism_blue', 0.0), ('root', grown_root, 'fault_blue', 0.0)]),
    CellMag=dict(tag='Still Charged', place='magazine', size=2, does=dict(more=60), parts=[('case', cell_mag, 'cell_grey', 0.0), ('cells', mag_cells, 'pull_field', 0.0)]),
    TinyWorld=dict(tag='Too Late', place='charm', size=1, does={}, parts=[('near', tiny_world, 'fault_rose', 0.0), ('far', tiny_far, 'fault_rose', 0.0), ('core', tiny_core, 'prism_rose', 0.0), ('chain', tiny_ring, 'world_iron', 0.0)]))
