"""QStuff Ultra's own fittings: out of a castle with a power cable run into it. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np
from scipy import ndimage as nd

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, turned
from ..knack import C3, ball, balls, bush, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box
tip = lambda fn, a=40, z=0: (lambda: at(fn(), (0, 0, 0), (a, 0, z)))                # shown leaning forward


def beaten(v, seed, by=.030):
    """Hammer marks over everything there so far."""
    g = np.random.default_rng(seed).normal(0, 1, v.F.shape).astype(np.float32)
    n = sum(q / q.std() for q in (nd.gaussian_filter(g, 3.2), nd.gaussian_filter(g, 6.0))) / 2
    v.F = v.F + n * by
    return v


def _slab(x, y, z, r=.03, vox=.026):
    v = Mud((x[0] - .1, x[1] + .1), (y[0] - .1, y[1] + .1), (z[0] - .1, z[1] + .1), vox)
    return v.add(v.box(x, y, z, r)).mesh()


def nail(p, l=1.2, r=.075, turn=(0, 0, 0)):
    return at(turned([(0, 0), (0, r * 2.1), (.07, r * 2.1), (.09, r), (l * .78, r), (l, .008)], (0, 0, 0), 'z', 10), p, turn)


# ================================================================ boxes
def _riveted(x, y, z, band=.24, vox=.036, seed=1):
    """A box out of plates, an angle iron on every edge, rivets along them."""
    v = Mud((-x - .3, x + .3), (-y - .3, y + .3), (-z - .3, z + .3), vox)
    v.add(v.box((-x, x), (-y, y), (-z, z), .04))
    e = v.F * 0 - 9
    o = .10
    for a, b, c in ((x, y, z),):
        for s in (1, -1):
            for t in (1, -1):
                np.maximum(e, v.box((-x - o, x + o), sorted((s * (y - band), s * (y + o))), sorted((t * (z - band), t * (z + o))), .03), out=e)
                np.maximum(e, v.box(sorted((s * (x - band), s * (x + o))), (-y - o, y + o), sorted((t * (z - band), t * (z + o))), .03), out=e)
                np.maximum(e, v.box(sorted((s * (x - band), s * (x + o))), sorted((t * (y - band), t * (y + o))), (-z - o, z + o), .03), out=e)
    v.add(e, .02)
    beaten(v, seed, .014)
    q = band / 2 - o / 2
    for s in (1, -1):
        for u in np.linspace(-x + .05, x - .05, max(3, int(x * 4.4))):
            for t in (1, -1):
                v.add(v.egg((u, s * (y + o), t * (z - q)), (.065, .055, .065)))
                v.add(v.egg((u, s * (y - q), t * (z + o)), (.065, .065, .055)))
        for w in np.linspace(-z + .4, z - .4, max(2, int(z * 3.6))):
            for t in (1, -1):
                v.add(v.egg((t * (x - q), s * (y + o), w), (.065, .055, .065)))
                v.add(v.egg((t * (x + o), s * (y - q), w), (.055, .065, .065)))
    return v


def nail_box():
    """NailLarge: four hundred. They are not for wood (nail_load)."""
    v = _riveted(1.45, 1.10, .85, seed=3)
    v.cut(v.box((-1.14, 1.14), (-.80, .80), (.30, 9), .03), .02)
    for x in (-.62, .62):
        v.cut(v.box((x - .40, x + .40), (-9, -.90), (-.42, .34), .04), .02)
    return v.mesh()


def nail_load():
    rng = np.random.default_rng(5)
    out = [nail((-1.0 + .222 * i + .05 * (j % 2), -.62 + .31 * j, 1.06 + rng.uniform(-.06, .06)), 1.3, .062, (180 + rng.uniform(-6, 6), rng.uniform(-6, 6), 0)) for i in range(10) for j in range(5)]
    out += [nail((x - .27 + .135 * k, -.93, .28), .72, .05, (180, 0, 0)) for x in (-.62, .62) for k in range(5)]
    return join(out)


def shell_box():
    """ShellLarge: red paper, and one drawer that is always open (shell_load, shell_lid)."""
    v = _riveted(1.25, 1.15, 1.05, seed=7)
    for x in (-.56, .56):
        v.cut(v.box((x - .38, x + .38), (-9, -.62), (.12, .74), .04), .02)
    for k in range(5):
        v.cut(v.box((-.82 + .36 * k, -.66 + .36 * k), (-9, -1.05), (-.72, -.18), .03), .01)
    return v.mesh()


def shell_load():
    return join([turned([(.16, 0), (.16, .115), (.60, .115), (.60, 0)], (x - .25 + .25 * k, -.98, 0), 'z', 14) for x in (-.56, .56) for k in range(3)])


def shell_lid():
    return join([turned([(.12, 0), (.12, .135), (.26, .135), (.26, 0)], (x - .25 + .25 * k, -.98, 0), 'z', 14) for x in (-.56, .56) for k in range(3)])


def plasma_box():
    """Plasmalarge: one side is white and one is red, and it hums at both (plasma_fire, plasma_glass, plasma_ends)."""
    v = _riveted(1.50, .95, .95, .20, seed=11)
    v.cut(v.box((-1.02, 1.02), (-9, -.62), (.10, .62), .06), .02).cut(v.box((-1.12, 1.12), (-9, -.62), (-.66, -.12), .06), .02)
    for x in (-.75, -.25, .25, .75):
        v.cut(v.box((x - .15, x + .15), (-.62, .62), (.70, 9), .04), .02)
    return v.mesh()


def plasma_fire():
    rng = np.random.default_rng(3)
    P = np.c_[L(-1.05, 1.05, 22), -.84 + rng.normal(0, .035, 22), .36 + rng.normal(0, .06, 22)]
    return join([tube(P, .055, 8)] + [turned([(x - .13, .01), (x, .20), (x + .13, .01)], (0, -.84, .36), 'x', 6) for x in L(-.8, .8, 5)])


def plasma_glass():
    return join([turned([(-.80, 0), (-.80, .13), (-.02, .13), (-.02, 0)], (x, -.82, 0), 'z', 16) for x in L(-.88, .88, 5)] + [turned([(-.6, 0), (-.6, .115), (.6, .115), (.6, 0)], (x, 0, .84), 'y', 14) for x in (-.75, -.25, .25, .75)])


def plasma_ends():
    out = []
    for x in L(-.88, .88, 5):
        out += [bush([(z - .05, .10), (z - .05, .175), (z + .05, .175), (z + .05, .10)], 'z', (x, -.82, 0), 16) for z in (-.60, -.18)]
    return join(out + [bush([(y - .06, .10), (y - .06, .15), (y + .06, .15), (y + .06, .10)], 'y', (x, 0, .84), 14) for x in (-.75, -.25, .25, .75) for y in (-.4, 0, .4)])


def mega_box():
    """MEGAhealth: it beats. You can hear it from the next room (mega_heart, mega_lamp)."""
    v = _riveted(1.25, 1.20, 1.30, .28, seed=15)
    v.cut(v.box((-.98, .98), (-.94, .94), (-.2, 9), .04), .02)
    for s in (-1,):
        v.add(v.box((-.80, .80), (-1.34, -1.1), (-.44, .86), .04), .02).cut(v.box((-.60, .60), (-9, -1.12), (-.26, .68), .04), .02)
        v.cut(v.box((-.62, .62), (-9, -1.12), (-.92, -.66), .04), .02)
    return v.mesh()


def mega_heart():
    v = Mud((-.95, .95), (-.95, .95), (-.7, 1.95), .032)
    v.add(v.egg((.05, 0, .55), (.66, .60, .72))).add(v.egg((-.18, -.05, .15), (.46, .44, .50)), .15).add(v.egg((.30, .05, .92), (.42, .40, .36)), .12)
    v.add(v.worm(C3((.15, .0, 1.0), (.10, 0, 1.4), (.42, 0, 1.75)), L(.20, .15, 15)), .08).add(v.worm(C3((-.15, .05, .9), (-.35, .05, 1.3), (-.30, .1, 1.6)), L(.15, .11, 15)), .07)
    v.cut(v.egg((.45, 0, 1.80), (.10, .13, .10)), .03)
    for P in (C3((-.40, -.42, .55), (-.05, -.60, .45), (.35, -.52, .20)), C3((.1, -.55, 1.0), (.25, -.62, .6), (.55, -.35, .35))):
        v.add(v.worm(P, L(.055, .025, 15)), .03)
    return v.mesh()


def mega_lamp():
    v = Mud((-.7, .7), (-1.4, -.9), (-1.0, .75), .026)
    v.add(v.meet(v.plate(K.C((0, .56), (.14, .32), (.32, .08), (.25, -.14), (0, -.20), (-.25, -.14), (-.32, .08), (-.14, .32)), .10, .03, y=-1.20), v.F * 0 + 9))
    for x in (-.40, 0, .40):
        v.add(v.box((x - .16, x + .16), (-1.24, -1.0), (-.88, -.70), .02))
    return v.mesh()


# ================================================================ what it hits you with
def wet_axe(vox=.034):
    """Axethrow: a square of iron on a stick (axe_shaft)."""
    v = Mud((-1.75, 1.75), (-.45, .45), (.3, 2.15), vox)
    t = lambda x: .30 * (1 - np.clip(np.abs(x) / 1.6, 0, 1) ** 1.4) + .012
    v.add(v.plate([(-1.55, 2.0), (-.45, 1.86), (.45, 1.86), (1.55, 2.0), (1.66, 1.25), (1.52, .50), (.50, .78), (-.50, .78), (-1.52, .50), (-1.66, 1.25)], t(v.x)[:, None].astype(np.float32), .02))
    beaten(v, 19, .022)
    rng = np.random.default_rng(6)
    for s in (1, -1):
        for _ in range(4):
            v.cut(v.egg((s * 1.66, 0, rng.uniform(.65, 1.9)), (rng.uniform(.05, .12), .3, .05)), .01)
    v.add(v.box((-.34, .34), (-.36, .36), (.70, 1.92), .05), .04)
    return v.mesh()


def axe_shaft():
    v = Mud((-.5, .5), (-.5, .5), (-2.4, 2.15), .032)
    v.add(v.lathe([(-2.25, .20), (-2.1, .25), (-1.95, .19), (.75, .165), (1.9, .165), (2.02, .12)]))
    for k in range(9):
        v.add(v.meet(v.hoop((0, 0, -1.72 + .165 * k), .19, .06, 'z'), v.F * 0 + 9), .01)
    v.add(v.lathe([(.48, .24), (.70, .26)]), .02)
    return v.mesh()


def bone_hammer(vox=.036):
    """g_hammer: somebody's leg (hammer_head, hammer_cord)."""
    v = Mud((-.9, .9), (-.7, .7), (-.6, 2.4), vox)
    z = L(-.5, 1.95, 40)
    v.add(v.worm(np.c_[.05 * np.sin(z * 1.4), 0 * z, z], np.interp(z, (-.5, .3, 1.3, 1.95), (.30, .22, .23, .34))))
    for s in (1, -1):
        v.add(v.egg((s * .30, 0, 2.08), (.30, .33, .25)), .12)
    v.cut(v.egg((0, 0, 2.38), (.14, .5, .14)), .06).cut(v.rody(0, 1.72, .08, -9, 9), .03)
    return v.mesh()


def hammer_head():
    v = Mud((-1.75, 1.75), (-1.15, 1.15), (-2.0, .25), .036)
    O = lambda x, r: [(x, r * math.cos(TAU * (k + .5) / 8), -.85 + r * math.sin(TAU * (k + .5) / 8)) for k in range(8)]
    for s in (1, -1):
        v.add(v.hull(O(s * .30, .62) + O(s * .55, .92))).add(v.hull(O(s * .52, .94) + O(s * 1.25, .94))).add(v.hull(O(s * 1.22, .94) + O(s * 1.55, .66)))
    v.add(v.hull(O(-.4, .60) + O(.4, .60))).add(v.lathe([(-.4, .40), (-.05, .36)]), .04)
    for s in (1, -1):
        v.cut(v.hoop((s * .90, 0, -.85), .93, .05, 'x'), .02)
    return beaten(v, 23, .022).mesh()


def hammer_cord():
    out = [tube([(x + .0 * a, .69 * math.cos(a), -.85 + .69 * math.sin(a)) for a in L(0, TAU, 40, endpoint=False)], .085, 10, close=True) for x in L(-.30, .30, 5)]
    return join(out + [tube([(.38 * math.cos(a), .38 * math.sin(a), z) for a in L(0, TAU, 26, endpoint=False)], .07, 8, close=True) for z in (-.02, .11, .24)])


def rust_sword(vox=.030):
    """sword: a knight's. He is not using it (sword_hilt, sword_grip)."""
    v = Mud((-.55, .55), (-.2, .2), (-.8, 2.75), vox)
    v.add(v.hull([(s * .24, 0, -.7) for s in (1, -1)] + [(0, q * .10, -.7) for q in (1, -1)] + [(s * .19, 0, 2.05) for s in (1, -1)] + [(0, q * .07, 2.05) for q in (1, -1)] + [(0, 0, 2.62)]))
    rng = np.random.default_rng(8)
    for _ in range(9):
        s = rng.choice([1, -1])
        v.cut(v.egg((s * .25, 0, rng.uniform(-.4, 2.0)), (rng.uniform(.03, .07), .3, rng.uniform(.04, .09))), .01)
    return v.mesh()


def sword_hilt():
    v = Mud((-1.1, 1.1), (-.4, .4), (-2.4, -.35), .030)
    v.add(v.worm(C3((-.95, 0, -.62), (-.4, 0, -.80), (0, 0, -.82), (.4, 0, -.80), (.95, 0, -.62)), .11), .02).add(v.hull([(x, y, z) for x, z in ((-.30, -.98), (.30, -.98), (.36, -.72), (.0, -.42), (-.36, -.72)) for y in (-.20, .20)]), .04)
    for s in (1, -1):
        v.add(v.egg((s * .98, 0, -.60), (.15, .14, .15)), .03)
    v.add(v.egg((0, 0, -2.18), (.24, .20, .20)), .02)
    return beaten(v, 29, .012).mesh()


def sword_grip():
    return join([turned([(-2.05, 0), (-2.05, .13), (-1.5, .16), (-.95, .13), (-.95, 0)], (0, 0, 0), 'z', 16)] + [tube([(.15 * math.cos(a), .15 * math.sin(a), z + .0) for a in L(0, TAU, 20, endpoint=False)], .045, 8, close=True) for z in L(-1.98, -1.02, 9)])


# ================================================================ what it leaves on the floor
def sewn_mine(vox=.034):
    """spikemine: it follows you (mine_spikes, mine_thread)."""
    v = Mud((-1.35, 1.35), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(v.egg((0, 0, 0), (1.18, 1.14, 1.15)))
    beaten(v, 31, .055)
    for P in _seams():
        v.cut(v.worm(P * 1.17, .075), .05)
    return v.mesh()


def _arc3(a, b, n=26):
    a, b = (np.array(q, float) / np.linalg.norm(q) for q in (a, b))
    P = np.array([a * (1 - t) + b * t for t in L(0, 1, n)])
    return P / np.linalg.norm(P, axis=1)[:, None]


_V = [(.1, -1, .55), (-.9, -.6, -.15), (.55, -.9, -.45), (1, -.1, .5), (-.4, .1, 1), (-.2, -.5, -1), (-1, .5, .2), (.9, .5, -.6), (0, 1, .2)]


def _seams():
    return [_arc3(_V[a], _V[b]) for a, b in ((0, 1), (0, 2), (0, 4), (1, 5), (2, 5), (2, 3), (3, 4), (1, 6), (4, 6), (5, 7), (3, 7), (6, 8), (7, 8))]


def mine_thread():
    out = []
    for P in _seams():
        for i in range(2, len(P) - 2, 3):
            n = P[i]
            t = P[i + 1] - P[i - 1]
            q = np.cross(n, t)
            q /= np.linalg.norm(q)
            t = t / np.linalg.norm(t) * .03
            out.append(tube([(n - q * .13 - t) * 1.12, (n - q * .09 - t * .6) * 1.21, (n + q * .09 + t * .6) * 1.21, (n + q * .13 + t) * 1.12], .032, 7))
    return join(out)


def mine_spikes():
    out = []
    for d in ((-.75, -.55, .75), (.85, -.55, .10), (-.25, -.95, -.35), (.45, -.25, 1), (-1, -.05, -.5), (.35, -.55, -.95), (.2, .9, .5), (-.6, .8, .1)):
        d = np.array(d) / np.linalg.norm(d)
        out.append(tube([d * .9, d * 1.25, d * 1.95], [.17, .13, .008], 10))
    return join(out)


def prox_bomb(vox=.034):
    """proxbomb: stick it on a wall, and then do not be next to that wall (bomb_band)."""
    v = Mud((-1.55, 1.55), (-1.55, 1.55), (-1.4, 1.4), vox)
    P = [(-1.24, .62), (-.95, 1.05), (-.38, 1.32), (.38, 1.32), (.95, 1.05), (1.24, .62)]
    v.add(v.hull([(r * math.cos(TAU * k / 10), r * math.sin(TAU * k / 10), z) for z, r in P for k in range(10)]))
    for z in (-.34, .34):
        v.add(v.hull([(1.40 * math.cos(TAU * k / 10), 1.40 * math.sin(TAU * k / 10), z + q) for q in (-.08, .08) for k in range(10)]))
    v.cut(v.meet(v.hull([(9 * c, 9 * s, z) for c in (1, -1) for s in (1, -1) for z in (-.22, .22)]), -v.hull([(1.18 * math.cos(TAU * k / 10), 1.18 * math.sin(TAU * k / 10), z) for k in range(10) for z in (-1, 1)])), .02)
    for k in range(5):
        a = TAU * (k + .25) / 5
        for s in (1, -1):
            v.cut(v.worm([(1.30 * math.cos(a), 1.30 * math.sin(a), s * .46), (1.02 * math.cos(a), 1.02 * math.sin(a), s * .98), (.62 * math.cos(a), .62 * math.sin(a), s * 1.26)], .05), .02)
    return beaten(v, 37, .012).mesh()


def bomb_band():
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-.35, .35), .030)
    v.add(v.hull([(1.27 * math.cos(TAU * k / 10), 1.27 * math.sin(TAU * k / 10), z) for z in (-.225, .225) for k in range(10)]))
    v.cut(v.hoop((0, 0, 0), 1.26, .05, 'z'), .02)
    return v.mesh()


def spike_star(vox=.034):
    """SpikeBall: thrown by something with three legs. It goes round corners."""
    v = Mud((-2.1, 2.1), (-1.9, 1.9), (-2.0, 2.0), vox)
    v.add(v.egg((0, 0, 0), (.80, .78, .78)))
    for d, l in (((-1, -.2, .75), 2.15), ((1, -.25, .8), 2.1), ((-.95, -.3, -.7), 2.1), ((1, -.2, -.75), 2.15), ((.05, -.4, 1), 1.75), ((-.1, -.35, -1), 1.7), ((.0, -1, .05), 1.65), ((-1, .3, .0), 1.55), ((1, .35, .0), 1.55), ((.1, 1, .3), 1.6)):
        d = np.array(d) / np.linalg.norm(d)
        n = np.cross(d, (.3, .5, .9))
        n /= np.linalg.norm(n)
        v.add(v.worm([d * .4, d * .95, d * l], [.46, .30, .012]), .12)
        for q in (1, -1):
            v.cut(v.worm([d * .75 + n * q * .34, d * l + n * q * .10], [.07, .02]), .05)
    return v.mesh()


# ================================================================ what opens, what shuts
def board_shield(vox=.036):
    """empathy: whatever you do to him, he gets half and so do you (shield_iron, shield_wet)."""
    v = Mud((-2.05, 2.05), (-.45, .45), (-2.05, 2.05), vox)
    v.add(v.rody(0, 0, 1.86, -.14, .14, .03))
    for x in L(-1.5, 1.5, 9):
        v.cut(v.box((x - .03, x + .03), (-9, -.06), (-9, 9)), .02)
    rng = np.random.default_rng(12)
    for _ in range(8):
        x, z = rng.uniform(-1.2, 1.2, 2)
        v.cut(v.worm([(x, -.17, z), (x + rng.uniform(-.4, .4), -.17, z - rng.uniform(.3, .7))], .04), .02)
    return beaten(v, 41, .012).mesh()


def shield_iron():
    v = Mud((-2.15, 2.15), (-.95, .35), (-2.15, 2.15), .036)
    v.add(v.meet(v.rody(0, 0, 2.0, -.24, .22, .03), -v.rody(0, 0, 1.72, -9, 9)))
    for z in (.78, -.78):
        w = math.sqrt(1.9 ** 2 - z * z)
        v.add(v.box((-w, w), (-.25, -.1), (z - .15, z + .15), .03))
        for x in L(-w + .3, w - .3, 6):
            v.add(v.egg((x, -.26, z), (.085, .07, .085)))
    v.add(v.meet(v.egg((0, -.1, 0), (.62, .62, .62)), -.12 - v.Y), .05).add(v.rody(0, 0, .74, -.24, -.1, .02))
    for k in range(18):
        a = TAU * k / 18
        v.add(v.egg((1.86 * math.cos(a), -.25, 1.86 * math.sin(a)), (.07, .06, .07)))
    return beaten(v, 43, .016).mesh()


def shield_wet():
    v = Mud((-1.4, 1.1), (-.3, 0), (-1.75, 1.1), .030)
    P = [(-.95, .35), (-.62, .55), (-.72, .15), (-.95, -.15)]
    v.add(v.egg((-.95, -.15, .25), (.34, .05, .36)), 0)
    for x, z0, z1 in ((-1.10, .1, -.42), (-.92, .1, -.60), (-.78, .1, -.30)):
        v.add(v.worm([(x, -.155, z0), (x, -.155, z1)], [.055, .075]), .04)
    for x, z, r in ((-.45, .42, .07), (-.55, .02, .05), (-1.25, .55, .05), (.62, -.25, .06), (.80, -.02, .04)):
        v.add(v.egg((x, -.15, z), (r, .04, r * 1.4)))
    return v.mesh()


def crumb_key(vox=.032):
    """SKULLKEY1: too big for any lock you have ever seen. There is one."""
    v = Mud((-1.0, 1.0), (-.75, .75), (-2.2, 2.1), vox)
    v.add(v.hull([(x, y, z) for y in (-.40, .40) for x, z in ((-.52, 1.0), (.52, 1.0), (.62, 1.35), (.52, 1.92), (-.52, 1.92), (-.62, 1.35))]))
    v.cut(v.eggs((.24, -.44, 1.52), (.16, .24, .15), turn=14), .02).cut(v.egg((0, -.44, 1.24), (.07, .2, .09)), .02).cut(v.eggs((.24, .44, 1.52), (.16, .24, .15), turn=14), .02)
    v.add(v.hull([(.86, 0, .92), (-.86, 0, .92), (0, .62, .92), (0, -.62, .92), (.4, 0, 1.12), (-.4, 0, 1.12), (0, 0, .62)]), .02)
    v.add(v.lathe([(-2.0, .22), (-1.0, .20), (.2, .20), (.8, .30)]), .04)
    for z, w in ((-1.88, .78), (-1.36, .56), (-1.02, .70)):
        v.add(v.box((.05, w), (-.13, .13), (z - .11, z + .11), .02), .02)
    v.add(v.box((.52, .78), (-.13, .13), (-1.98, -1.62), .02))
    for z in (.42, .10):
        v.add(v.meet(v.hoop((0, 0, z), .22, .08, 'z'), v.F * 0 + 9), .02)
    return beaten(v, 47, .026).mesh()


def iron_helm(vox=.034):
    """KnightHead: there is somebody in it. There was (helm_dark)."""
    v = Mud((-1.25, 1.25), (-1.35, 1.3), (-1.6, 1.6), vox)
    v.add(v.hull([(r * math.cos(TAU * (k + .5) / 10), r * 1.06 * math.sin(TAU * (k + .5) / 10), z) for z, r in ((-1.2, .98), (.55, 1.0), (1.10, .78), (1.42, .30)) for k in range(10)]))
    v.cut(v.hull([(r * math.cos(TAU * (k + .5) / 10), r * 1.06 * math.sin(TAU * (k + .5) / 10), z) for z, r in ((-9, .86), (.50, .88), (1.02, .66), (1.28, .22)) for k in range(10)]), .02)
    for s in (1, -1):
        v.cut(v.hull([(s * x, y, z) for y in (-2, -.5) for x, z in ((.14, .42), (.72, .54), (.68, .22), (.16, .16))]), .03)
        for k in range(3):
            v.cut(v.box(sorted((s * (.16 + .17 * k), s * (.25 + .17 * k))), (-2, -.5), (-.95, -.30 + .06 * k), .02), .01)
    v.add(v.hull([(-.10, -1.10, .75), (.10, -1.10, .75), (0, -1.24, .75), (0, -1.26, -.10), (-.10, -1.10, -.15), (.10, -1.10, -.15), (0, -.9, .8)]), .03)
    v.add(v.meet(v.hoop((0, 0, .72), 1.0, .09, 'z', squash=1.06), v.F * 0 + 9), .03).add(v.meet(v.hoop((0, 0, -1.18), 1.0, .11, 'z', squash=1.06), v.F * 0 + 9), .03)
    for k in range(12):
        a = TAU * k / 12 + .13
        v.add(v.egg((1.07 * math.cos(a), 1.13 * math.sin(a), .72), (.075, .075, .075)))
    return beaten(v, 53, .026).mesh()


def helm_dark():
    v = Mud((-1, 1), (-1, 1), (-1.4, 1.2), .036)
    v.add(v.egg((0, .05, .20), (.72, .76, .85))).add(v.egg((0, -.1, -.65), (.60, .66, .60)), .2)
    for k in range(9):
        a = TAU * k / 9
        v.add(v.worm([(.45 * math.cos(a), .45 * math.sin(a), -.9), (.55 * math.cos(a + .3), .55 * math.sin(a + .3), -1.15 - .15 * (k % 3))], .15), .08)
    return v.mesh()


def scorpion_tail(vox=.036):
    """Centroid: off the biggest one. Still has the poison in (tail_poison)."""
    v = Mud((-2.0, 1.9), (-.95, .95), (-2.2, 2.25), vox)
    P = C3((1.35, 0, -1.9), (.15, 0, -1.55), (-.95, 0, -.65), (-1.05, 0, .55), (-.25, 0, 1.40), (.60, 0, 1.25))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = 9
    for k in range(n):
        s = d[-1] * (k + .5) / n
        f = lambda q: np.array([np.interp(q, d, P[:, j]) for j in range(3)])
        c, t = f(s), f(s + .1) - f(s - .1)
        t /= np.linalg.norm(t)
        r = .62 - .30 * k / n
        q = np.array([-t[2], 0, t[0]])
        v.add(v.worm([c - t * .17, c + t * .17], [r, r * .80]), .02)
        v.add(v.worm([c - t * .12 + q * r * .8, c + t * .05 + q * (r + .16)], [.13, .02]), .05)
        for u in (1, -1):
            v.add(v.worm([c + np.array([0, u * r * .85, 0]) - t * .1, c + np.array([0, u * (r + .14), 0]) + t * .1], [.12, .02]), .05)
        v.cut(v.hoop(tuple(c - t * .24), r * .95, .05, 'x') if abs(t[0]) > .8 else v.worm([c - t * .26 + np.array([0, -r, 0]), c - t * .26 - q * r, c - t * .26 + np.array([0, r, 0])], .05), .02)
    v.add(v.egg((.85, 0, 1.08), (.46, .36, .38), turn=30), .06)
    v.add(v.worm(C3((1.05, 0, .95), (1.42, 0, .55), (1.30, 0, -.10)), L(.22, .012, 15)), .08)
    return v.mesh()


def tail_poison():
    return join([ball((.86, -.18, 1.08), .27, 16), ball((.86, .18, 1.08), .27, 16), ball((1.29, 0, -.16), .06, 10)])


# ================================================================ on a gun
def nail_crown():
    """Muzzle: eight nails round the hole, to give the shot company."""
    v = Mud((-.05, 3.3), (-1.15, 1.15), (-1.15, 1.15), .030)
    O = lambda x, r: [(x, r * math.cos(TAU * (k + .5) / 8), r * math.sin(TAU * (k + .5) / 8)) for k in range(8)]
    v.add(v.hull(O(.1, .84) + O(1.0, .84))).add(v.hull(O(.95, .72) + O(2.0, .72))).add(v.hull(O(1.9, .92) + O(2.6, .92))).add(v.hull(O(2.55, .92) + O(2.85, .72)))
    v.cut(v.rodx(0, 0, .48, -9, 9), .02)
    for k in range(3):
        v.cut(v.hoop((.30 + .24 * k, 0, 0), .84, .05, 'x'), .02)
    for k in range(4):
        a = TAU * k / 4
        v.cut(v.box((1.12, 1.80), (-.12, .12), (.3, 9) if k == 0 else (-9, -.3), .03) if k in (0, 2) else v.box((1.12, 1.80), (.3, 9) if k == 1 else (-9, -.3), (-.12, .12), .03), .02)
    return beaten(v, 61, .012).mesh()


def crown_nails():
    out = []
    for k in range(8):
        a = TAU * k / 8
        out.append(nail((2.25, .73 * math.cos(a), .73 * math.sin(a)), 1.35, .075, (0, 90, 0)))
    return join(out)


def ring_sight():
    """Top: the ring, on a post. You see him. He does not see you."""
    v = Mud((-1.3, 1.3), (-.85, .85), (-.05, 1.15), .030)
    v.add(v.box((-1.1, 1.1), (-.50, .50), (0, .38), .05)).add(v.hull([(x, y, z) for x in (-.24, .24) for y, z in ((-.42, .3), (.42, .3), (.20, .95), (-.20, .95))]), .05)
    for x in (-.75, .75):
        v.add(v.egg((x, 0, .38), (.14, .14, .08)))
        for s in (1, -1):
            v.add(v.egg((x, s * .50, .19), (.08, .06, .08)))
    return beaten(v, 67, .014).mesh()


def sight_ring():
    n = 48
    P = [(0, .74 * math.cos(a), 1.62 + .74 * math.sin(a)) for a in L(0, TAU, n, endpoint=False)]
    return join([tube(P, .13, 14, close=True)])


def sight_bead():
    return join([tube([(0, 0, .90), (0, 0, 1.52)], [.05, .028], 8), ball((0, 0, 1.62), .075, 14)])


_PB = dict(to=(0, .56, 0), turn=(0, 0, 180), scale=.62)


def side_plasma():
    """Side: a small one. It still hums."""
    v = Mud((-.8, .8), (-.05, .35), (-.5, .5), .030)
    v.add(v.box((-.62, .62), (0, .26), (-.36, .36), .04))
    return join([v.mesh(), at(plasma_box(), **_PB)])


def side_fire():
    return at(plasma_fire(), **_PB)


def side_glass():
    return at(plasma_glass(), **_PB)


def side_ends():
    return at(plasma_ends(), **_PB)


def knight_blade():
    """Under: his sword, less the half he was holding."""
    v, f, b = rust_sword()
    return at((v, f, b), (3.55, 0, -.92), (0, 90, 0), scale=1.35)


def blade_shoe():
    v = Mud((-.05, 3.6), (-.65, .65), (-1.5, .08), .032)
    v.add(v.box((.2, 3.1), (-.38, .38), (-.36, 0), .05)).add(v.box((.35, 2.9), (-.44, .44), (-1.28, -.30), .08), .04)
    v.cut(v.box((2.5, 9), (-.16, .16), (-1.22, -.60)), .01)
    for x in (.75, 1.6, 2.45):
        for s in (1, -1):
            v.add(v.egg((x, s * .45, -.80), (.10, .08, .10)))
    return beaten(v, 71, .016).mesh()


def shoe_cord():
    return join([tube([(x, .49 * math.cos(a) * (1.02 if abs(math.cos(a)) > .7 else 1.0), -.78 + .56 * math.sin(a)) for a in L(0, TAU, 40, endpoint=False)], .055, 8, close=True) for x in (1.05, 1.17, 1.29, 1.93, 2.05, 2.17)])


def nail_mag(vox=.036):
    """Magazine: a slab of nails with the side cut out, so you can worry."""
    v = Mud((-1.15, 1.15), (-.75, .75), (-4.1, .1), vox)
    v.add(v.box((-.72, .72), (-.44, .44), (-.7, 0), .05)).add(v.box((-.92, .92), (-.56, .56), (-3.9, -.45), .05), .03)
    for z in (-.62, -2.15, -3.72):
        v.add(v.box((-1.0, 1.0), (-.64, .64), (z - .15, z + .15), .03))
        for x in L(-.8, .8, 5):
            for s in (1, -1):
                v.add(v.egg((x, s * .64, z), (.065, .055, .065)))
    for z0, z1 in ((-3.45, -2.42), (-1.88, -.90)):
        v.cut(v.box((-.68, .68), (-9, 9), (z0, z1), .05), .02)
    return beaten(v, 73, .012).mesh()


def mag_nails():
    return join([nail((-.64, y, z), 1.28, .055, (0, 90, 0)) for y in (-.36, -.12, .12, .36) for z in list(L(-3.36, -2.52, 6)) + list(L(-1.80, -.98, 6))] + [_slab((-.74, -.60), (-.45, .45), (-3.5, -.85))])


_hang = lambda p: at(p, (.05, 0, -2.0), (0, 6, 180), scale=.56)


def tiny_mine():
    """It only wants to come along."""
    return _hang(sewn_mine())


def tiny_thread():
    return _hang(mine_thread())


def tiny_spikes():
    return _hang(mine_spikes())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.03, 0, -1.30)], .26, .035)])


SHEET = dict(nail_box=(tip(nail_box), 'box_olive', 0), shell_box=(shell_box, 'box_olive', 0), plasma_box=(plasma_box, 'cellar_iron', 0), mega_box=(tip(mega_box, 30), 'cellar_iron', 0), wet_axe=(wet_axe, 'axe_gore', 0), bone_hammer=(bone_hammer, 'shaft_bone', 0), rust_sword=(rust_sword, 'axe_gore', 0), sewn_mine=(sewn_mine, 'sewn_hide', 0), prox_bomb=(prox_bomb, 'dark_bronze', 0),
             spike_star=(spike_star, 'vore_skin', 0), board_shield=(board_shield, 'shield_wood', 0), crumb_key=(crumb_key, 'struck_red', 0), iron_helm=(iron_helm, 'dark_bronze', 0), scorpion_tail=(scorpion_tail, 'sting_shell', 0))
WITH = dict(nail_box=[('nail_load', tip(nail_load), 'nail_blue')], shell_box=[('shell_load', shell_load, 'struck_red'), ('shell_lid', shell_lid, 'dark_bronze')], plasma_box=[('plasma_fire', plasma_fire, 'bolt_ice'), ('plasma_glass', plasma_glass, 'prox_red'), ('plasma_ends', plasma_ends, 'nail_blue')], mega_box=[('mega_heart', tip(mega_heart, 30), 'axe_gore'), ('mega_lamp', tip(mega_lamp, 30), 'prox_red')],
            wet_axe=[('axe_shaft', axe_shaft, 'cellar_iron')], bone_hammer=[('hammer_head', hammer_head, 'dark_bronze'), ('hammer_cord', hammer_cord, 'box_tan')], rust_sword=[('sword_hilt', sword_hilt, 'dark_bronze'), ('sword_grip', sword_grip, 'grip_plait')], sewn_mine=[('mine_spikes', mine_spikes, 'axe_gore'), ('mine_thread', mine_thread, 'cellar_iron')], prox_bomb=[('bomb_band', bomb_band, 'prox_red')],
            board_shield=[('shield_iron', shield_iron, 'cellar_iron'), ('shield_wet', shield_wet, 'axe_gore')], iron_helm=[('helm_dark', helm_dark, 'tar_scale')], scorpion_tail=[('tail_poison', tail_poison, 'lava_core')])

# what this mod puts on a gun. Nothing here fires
ATTACH = dict(
    NailCrown=dict(tag='Eight Friends', place='muzzle', size=3, does=dict(hurt=1.15, kick=.8, long=3.6), parts=[('iron', nail_crown, 'nail_blue', 0.0), ('nails', crown_nails, 'cellar_iron', 0.0)]),
    RingSight=dict(tag='He Cannot See You', place='top', size=1, does=dict(sight=(0, 0, 1.62)), parts=[('foot', ring_sight, 'cellar_iron', 0.0), ('ring', sight_ring, 'ring_gold', 0.0), ('bead', sight_bead, 'dark_bronze', 0.0)]),
    HumBox=dict(tag='It Hums', place='side', size=2, does=dict(light=1), parts=[('box', side_plasma, 'cellar_iron', 0.0), ('fire', side_fire, 'bolt_ice', 0.0), ('glass', side_glass, 'prox_red', 0.0), ('ends', side_ends, 'nail_blue', 0.0)]),
    KnightBlade=dict(tag='His Sword', place='under', size=3, does=dict(blade=100), parts=[('blade', knight_blade, 'axe_gore', 0.0), ('shoe', blade_shoe, 'dark_bronze', 0.0), ('cord', shoe_cord, 'box_tan', 0.0)]),
    NailMag=dict(tag='Four Hundred', place='magazine', size=2, does=dict(more=50), parts=[('frame', nail_mag, 'box_olive', 0.0), ('nails', mag_nails, 'nail_blue', 0.0)]),
    TinyMine=dict(tag='It Followed Me Home', place='charm', size=1, does={}, parts=[('hide', tiny_mine, 'sewn_hide', 0.0), ('thread', tiny_thread, 'cellar_iron', 0.0), ('spikes', tiny_spikes, 'axe_gore', 0.0), ('chain', tiny_ring, 'cellar_iron', 0.0)]))
