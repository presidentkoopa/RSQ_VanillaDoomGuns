"""GMOTA's own fittings: treasure, trophies and the ends of its big guns. Bright, chunky, readable from across a room. Only this mod's. In cm, facing -y, up +z."""
import math

import numpy as np

from ...kit.bin import at, chain, tube
from ...kit.solids import join, spline, turned
from ..clay import Clay
from ..knack import C3, ball, balls, bush, stone
from . import carving as K

_out = lambda p, to=(0, 0, 0), k=1.0: at(p, to, (0, 0, 90), scale=k)                                      # faces -y: now faces ahead
sq = lambda x0, x1, z0, z1, k=.0: [(x0 + k, z0), (x1 - k, z0), (x1, z0 + k), (x1, z1 - k), (x1 - k, z1), (x0 + k, z1), (x0, z1 - k), (x0, z0 + k)]


def _cut_gem(v, c, r, tall, sides=8, deep=None, turn=0.0):
    """A cut stone lying on its back, its table to -y: a crown of facets, a flat, sides, a point behind."""
    P = [((0, -1, 0), tall)]
    for k in range(sides):
        a = 2 * math.pi * k / sides + turn
        P += [((math.cos(a), 0, math.sin(a)), r), ((math.cos(a), -1.05, math.sin(a)), (r + tall * .78) / math.sqrt(1 + 1.05 ** 2) * 1.02)]
        a += math.pi / sides
        P += [((math.cos(a), -.50, math.sin(a)), (r * 1.03 + tall * .20) / math.sqrt(1.25)), ((math.cos(a), 1.1, math.sin(a)), (r + (deep or tall) * .35) / math.sqrt(1 + 1.21))]
    return stone(v, P, c, .012)


# ---- what you find
def hero_hilt(vox=.026):
    """The hero's sword, from the grip to a hand of blade: gold guard with swept arms (hilt_steel: the blade; hilt_gems; hilt_grip)."""
    v = Clay((-2.4, 2.4), (-.75, .75), (-2.6, 1.25), vox)
    for s in (1, -1):
        P = [(0, -.38), (s * .7, -.34), (s * 1.55, -.10), (s * 2.12, .42), (s * 2.25, .62), (s * 1.85, .66), (s * 1.45, .42), (s * .75, .24), (0, .30)]
        d = v.side(spline(np.array(P), 5, closed=True))
        v.add(v.plate(d, np.minimum(.30, .06 + d * .8), .03), .04)
    v.add(v.plate([(-.52, -.45), (.52, -.45), (.62, .20), (.38, .95), (0, 1.18), (-.38, .95), (-.62, .20)], .40, .10), .05)
    v.cut(np.broadcast_to(.05 - np.abs(np.hypot(v.X, v.Z - .15) - .50), v.F.shape) + np.minimum(0, np.abs(v.Y) - .36), .02)
    v.add(v.egg((0, 0, -2.18), (.36, .36, .36))), v.add(v.meet(np.broadcast_to(.30 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(.10 - np.abs(v.Z + 1.86), v.F.shape), .03), .03)
    v.cut(np.broadcast_to(.38 - np.hypot(v.X, v.Z - .15), v.F.shape) + np.minimum(0, np.abs(v.Y) - .28), .02)
    return v.mesh()


def hilt_steel(vox=.024):
    v = Clay((-.75, .75), (-.3, .3), (.4, 3.35), vox)
    P = [(-.44, .5), (.44, .5), (.40, 2.6), (0, 3.25), (-.40, 2.6)]
    d = v.side(P)
    v.add(v.plate(d, np.minimum(.17, .012 + d * .62), .01))
    v.cut(v.capsule((0, -.24, .5), (0, -.24, 2.35), .12), .01), v.cut(v.capsule((0, .24, .5), (0, .24, 2.35), .12), .01)
    return v.mesh()


def hilt_gems(vox=.02):
    out = []
    for s in (1, -1):
        v = Clay((-.45, .45), (-.35, .30), (-.45, .45), vox)
        v.add(_cut_gem(v, (0, 0, 0), .34, .20))
        out.append(at(v.mesh(), (0, -.30 if s > 0 else .30, .15), (0, 0, 0 if s > 0 else 180)))
    return join(out)


def hilt_grip():
    x = np.linspace(-1.85, -.40, 90)
    return turned([(x[0], 0)] + [(q, .225 + .035 * abs(math.sin(q * 11)) + .03 * math.cos((q + 1.1) * 2)) for q in x] + [(x[-1], 0)], axis='z', n=36)


def power_gem():
    """The big stone that makes you stronger: a long six-sided gem in a ring of four claws (gem_stone)."""
    v = Clay((-1.75, 1.75), (-.65, .75), (-2.35, 2.35), .028)
    H = lambda k: [(0, 2.15 * k), (1.32 * k, 1.05 * k), (1.32 * k, -1.05 * k), (0, -2.15 * k), (-1.32 * k, -1.05 * k), (-1.32 * k, 1.05 * k)]
    a, b = v.side(H(1.0)), v.side(H(.80))
    v.add(v.plate(np.minimum(a, -b + .02), .30, .06, y=.12), .0)
    for x, z in H(.90):
        n = np.array([x, z]) / math.hypot(x, z)
        v.add(v.egg((x, -.08, z), (.27, .30, .27)), .04)
        v.add(v.worm(C3((x, -.22, z), (x * .90, -.44, z * .92), (x * .74, -.42, z * .78)), np.linspace(.16, .05, 15)), .04)
    return v.mesh()


def gem_stone(vox=.026):
    v = Clay((-1.4, 1.4), (-.75, .75), (-2.0, 2.0), vox)
    P = [((0, -1, 0), .42), ((0, 1, 0), .42)]
    H = [(0, 1.78), (1.09, .87), (1.09, -.87), (0, -1.78), (-1.09, -.87), (-1.09, .87)]
    for p, q in zip(H, H[1:] + H[:1]):
        n = np.array([-(q[1] - p[1]), q[0] - p[0]]) * -1.0
        n = n / np.linalg.norm(n)
        d = abs(n @ np.array(p))
        n = n * np.sign(n @ np.array(p))
        P += [((n[0], 0, n[1]), d), ((n[0], -.85, n[1]), (d + .85 * .18) / math.hypot(1, .85)), ((n[0], -2.4, n[1]), (d * .62 + 2.4 * .36) / math.hypot(1, 2.4)), ((n[0], .85, n[1]), (d + .85 * .18) / math.hypot(1, .85))]
    v.add(stone(v, P, (0, 0, 0), .012))
    return v.mesh()


def treasure_chest(vox=.030):
    """The chest: its iron-gold straps and lock (chest_boards: the red panels)."""
    v = Clay((-1.9, 1.9), (-1.35, 1.35), (-1.6, 1.75), vox)
    out, inn = _chest_shape(v, 0), _chest_shape(v, .11)
    keep = np.full(v.F.shape, -9, np.float32)
    for x in (-1.58, -.0, 1.58):                                                                            # straps round it
        keep = np.maximum(keep, np.broadcast_to(.24 - np.abs(v.X - x), v.F.shape))
    for z in (-1.38, -.06, .20):
        keep = np.maximum(keep, np.broadcast_to(.17 - np.abs(v.Z - z), v.F.shape))
    keep = np.maximum(keep, np.broadcast_to(np.where(v.Z > .1, .13 - np.abs(np.hypot(v.Y, 0) - 1.13), -9), v.F.shape))
    v.add(v.meet(v.meet(out, -_chest_shape(v, .26)), keep, .03))
    for x in (-1.58, 0, 1.58):
        for z in (-1.38, -.06, .20):
            for s in (1, -1):
                v.add(v.egg((x, s * 1.20, z), (.10, .08, .10)), .01)
    v.cut(v.meet(np.broadcast_to(.035 - np.abs(v.Z - .07), v.F.shape), out + .2), .01)
    v.add(v.plate(sq(-.40, .40, -.62, .34, .10), .12, .04, y=-1.24), .02), v.cut(v.rody(0, -.10, .12, -9, -1.2), .02), v.cut(v.plate([(-.05, -.12), (.05, -.12), (.11, -.42), (-.11, -.42)], .3, .0, y=-1.4), .01)
    v.add(v.worm(C3((-.24, -1.30, .30), (0, -1.46, .52), (.24, -1.30, .30)), .075), .02)
    return v.mesh()


def _chest_shape(v, k):
    y = 1.20 - k
    lower = v.meet(np.broadcast_to(y - np.abs(v.Y), v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.5 - k, .10 - v.Z + .02), v.F.shape), .03)
    r = np.where(v.Z > .1, y - np.hypot(v.Y, (v.Z - .1) * 1.0 * 1.2 / 1.35), -9)
    return v.meet(np.maximum(lower, np.broadcast_to(r, v.F.shape)), np.broadcast_to(1.72 - k - np.abs(v.X), v.F.shape), .04)


def chest_boards(vox=.032):
    v = Clay((-1.9, 1.9), (-1.35, 1.35), (-1.6, 1.75), vox)
    v.add(_chest_shape(v, .13))
    for x in (-.80, .80):
        for q in (-.27, .0, .27):
            v.cut(np.broadcast_to(.022 - np.abs(v.X - x - q), v.F.shape) + np.minimum(0, -_chest_shape(v, .20)), .01)
    return v.mesh()


def mimic_legs():
    out = []
    for s in (1, -1):
        for k in range(4):
            a = math.radians(-34 + 24 * k)
            x, y = s * 1.45, .75 * math.sin(a) * 1.2
            q = C3((x, y, -.75), (x + s * .75, y * 1.6, .55 + .12 * k), (x + s * 1.45, y * 2.1, .35), (x + s * 1.75, y * 2.4, -1.05), (x + s * 1.62, y * 2.5, -1.95))
            out.append(tube(q, np.interp(np.linspace(0, 1, len(q)), [0, .35, .8, 1], [.20, .16, .11, .03]), 14))
            out += [ball(q[int(len(q) * .30)], .185, 12), ball(q[int(len(q) * .60)], .145, 12)]
    return join(out)


def mimic_teeth():
    v = Clay((-1.7, 1.7), (-1.55, -.6), (-.45, .65), .026)
    for k in range(9):
        x = -1.36 + .34 * k
        v.add(v.worm([(x, -1.16, .30), (x, -1.26, -.02 if k % 2 else -.14)], [.125, .012])), v.add(v.worm([(x + .17, -1.16, -.20), (x + .17, -1.26, .16 if k % 2 else .06)], [.115, .012]))
    return v.mesh()


def mimic_eyes():
    return balls([(-.52, -1.02, .78), (.52, -1.02, .78)], .24, 18)


def magic_candle(vox=.026):
    """The candle that holds a spell: wax and drips in a dish with three feet (candle_dish, candle_flame)."""
    v = Clay((-.75, .75), (-.75, .75), (-1.15, 1.05), vox)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(.50 + .02 * np.sin(5 * v.Z) - r, v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.05, .82 - v.Z), v.F.shape), .10))
    v.cut(v.egg((0, 0, .98), (.36, .36, .24)), .08)
    for a, L, w in ((20, .5, .13), (75, 1.1, .12), (140, .7, .15), (200, 1.35, .12), (255, .55, .14), (300, .95, .13), (340, 1.5, .11)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        v.add(v.worm([(.44 * c, .44 * s, .74), (.51 * c, .51 * s, .60), (.52 * c, .52 * s, .70 - L), (.52 * c, .52 * s, .66 - L)], [w * .8, w, w * .72, w * 1.05]), .06)
    return v.mesh()


def candle_dish(vox=.026):
    v = Clay((-1.65, 1.65), (-1.65, 1.65), (-1.95, -.35), vox)
    r = np.hypot(v.X, v.Y)
    z0 = -1.10 + .42 * np.clip((r - .55) / .85, 0, 1) ** 2
    v.add(v.meet(np.broadcast_to(.075 - np.abs(v.Z - z0), v.F.shape), np.broadcast_to(1.34 - r, v.F.shape), .03)), v.add(np.broadcast_to(.10 - np.hypot(r - 1.34, v.Z + .75), v.F.shape), .03)
    v.add(v.meet(np.broadcast_to(.64 - r, v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.2, -.78 - v.Z), v.F.shape), .04), .05), v.cut(v.meet(np.broadcast_to(.50 - r, v.F.shape), np.broadcast_to(v.Z + 1.0, v.F.shape)), .02)
    for a in np.radians([90 + 60, 210 + 60, 330 + 60]):
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.55 * c, .55 * s, -1.12), (1.05 * c, 1.05 * s, -1.32), (1.12 * c, 1.12 * s, -1.68), (1.36 * c, 1.36 * s, -1.78)), np.linspace(.17, .11, 22)), .08)
    for k in range(12):
        a = 2 * math.pi * k / 12
        v.add(v.egg((1.34 * math.cos(a), 1.34 * math.sin(a), -.68), (.11, .11, .11)), .02)
    return v.mesh()


def _flame(v, c, r, h):
    """A flame as a comic draws it: one fat drop with a hook, two small ones."""
    x, y, z = c
    v.add(v.worm(C3((x, y, z + r * .9), (x + r * .15, y, z + h * .45), (x - r * .35, y, z + h * .75), (x + r * .30, y, z + h)), np.interp(np.linspace(0, 1, 22), [0, .25, .7, 1], [r * .85, r, r * .38, .012])))
    v.add(v.worm(C3((x + r * .5, y - r * .3, z + r * .7), (x + r * 1.0, y - r * .3, z + h * .36), (x + r * .75, y - r * .2, z + h * .62)), np.linspace(r * .45, .012, 15)), .06)
    v.add(v.worm(C3((x - r * .5, y - r * .2, z + r * .7), (x - r * .95, y - r * .2, z + h * .26), (x - r * .85, y - r * .1, z + h * .46)), np.linspace(r * .42, .012, 15)), .06)


def candle_flame(vox=.024):
    v = Clay((-.6, .6), (-.6, .6), (.72, 2.5), vox)
    _flame(v, (0, 0, .82), .34, 1.55)
    return v.mesh()


def round_bomb():
    """The bomb everybody knows: a black ball, a gold neck, a fuse with a spark on it (bomb_neck, bomb_fuse, bomb_spark)."""
    return ball((0, 0, -.35), 1.38, 40)


def bomb_neck():
    b = bush([(.80, .36), (.80, .62), (.95, .66), (1.22, .60), (1.38, .60), (1.44, .54), (1.44, .36)], 'z')
    v = Clay((-1.6, 1.6), (-1.6, 1.6), (-.60, -.10), .034)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(np.minimum(1.45 - r, r - 1.30), v.F.shape), np.broadcast_to(.13 - np.abs(v.Z + .35), v.F.shape), .03))
    for k in range(10):
        a = 2 * math.pi * k / 10
        v.add(v.egg((1.43 * math.cos(a), 1.43 * math.sin(a), -.35), (.09, .09, .09)), .01)
    return join([b, v.mesh()])


def bomb_fuse():
    s = np.linspace(0, 1, 90)
    P = np.c_[.62 * np.sin(s * 2.2) * s, -.15 * np.sin(s * 3), 1.2 + 1.05 * s - .25 * s ** 3]
    return join([tube(np.array([p + .055 * np.array([math.cos(26 * q + o), math.sin(26 * q + o), 0]) for p, q in zip(P, s)]), .062, 7) for o in (0, 2.1, 4.2)])


def bomb_spark():
    v = Clay((-.1, 1.25), (-.75, .55), (1.45, 2.65), .022)
    c = np.array([.50, -.03, 2.02])
    v.add(v.egg(c, (.15, .15, .15)))
    rng = np.random.default_rng(3)
    for k in range(14):
        z = 1 - 2 * (k + .5) / 14
        a = 2.4 * k
        n = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
        v.add(v.worm([c, c + n * (.50 if k % 2 else .30)], [.085, .006]), .02)
    return v.mesh()


def buckler(vox=.028):
    """The warding shield: small, round, gold, eight bands to a boss (buckler_field: the wood between, buckler_gem)."""
    v = Clay((-1.95, 1.95), (-.95, .3), (-1.95, 1.95), vox)
    r = np.hypot(v.X, v.Z)
    top = -.12 - .30 * np.clip(1 - (r / 1.8) ** 2, 0, 1)
    v.add(np.broadcast_to(.19 - np.hypot(r - 1.68, v.Y + .08), v.F.shape))
    a = np.arctan2(v.Z, v.X)
    k = np.abs(((a / (math.pi / 4)) % 1) - .5) * (math.pi / 4) * r
    band = .5 * (math.pi / 4) * r - k
    v.add(v.meet(np.broadcast_to(np.minimum(.075 - np.abs(v.Y - top), 1.70 - r), v.F.shape), np.broadcast_to(.14 - band, v.F.shape), .03), .02)
    v.add(np.broadcast_to(.13 - np.hypot(r - .98, v.Y - top), v.F.shape), .03)
    v.add(v.rody(0, 0, .58, -.62, .0, .08), .05), v.cut(v.rody(0, 0, .38, -9, -.50), .03)
    for q in range(8):
        t = math.pi / 4 * q
        for R in (1.34, 1.68):
            y = -.12 - .30 * max(0, 1 - (R / 1.8) ** 2)
            v.add(v.egg((R * math.cos(t), y - .10 - (.10 if R > 1.5 else 0), R * math.sin(t)), (.115, .10, .115)), .02)
    return v.mesh()


def buckler_field():
    P = [(.10, 0), (.10, 1.62)] + [(-.10 - .30 * max(0, 1 - (q / 1.8) ** 2) + .02, q) for q in np.linspace(1.62, .02, 20)] + [(-.40, 0)]
    return turned(P, axis='y', n=72)


def buckler_gem(vox=.02):
    v = Clay((-.5, .5), (-.95, -.2), (-.5, .5), vox)
    v.add(_cut_gem(v, (0, -.52, 0), .36, .26))
    return v.mesh()


def boomerang(vox=.026):
    """White, red bands, a blue stone at the bend (boomerang_bands, boomerang_gem)."""
    v = Clay((-2.35, 2.35), (-.4, .4), (-1.6, 1.4), vox)
    Q = _boom()
    d = v.side(Q, np.interp(np.linspace(0, 1, len(Q)), [0, .08, .5, .92, 1], [.62, .80, 1.02, .80, .62]))
    v.add(v.plate(d, np.minimum(.24, .03 + d * .8), .02))
    return v.mesh()


def _boom():
    return spline(np.array([(-1.95, -1.15), (-1.15, .20), (0, .88), (1.15, .20), (1.95, -1.15)], float), 14)


def boomerang_bands(vox=.024):
    v = Clay((-2.35, 2.35), (-.45, .45), (-1.6, 1.4), vox)
    Q = _boom()
    d = v.side(Q, np.interp(np.linspace(0, 1, len(Q)), [0, .08, .5, .92, 1], [.66, .84, 1.06, .84, .66]))
    body = v.plate(d, np.minimum(.265, .05 + d * .8), .02)
    n = len(Q)
    for t in (.09, .17, .25, .75, .83, .91):
        k = int(t * (n - 1))
        u = (Q[k + 1] - Q[k - 1]) / np.linalg.norm(Q[k + 1] - Q[k - 1])
        v.add(v.meet(body, np.broadcast_to((.075 if t in (.17, .83) else .05) - np.abs((v.X - Q[k][0]) * u[0] + (v.Z - Q[k][1]) * u[1]), v.F.shape), .01))
    v.add(v.meet(np.broadcast_to(np.minimum(.42 - np.hypot(v.X, v.Z - .80), np.hypot(v.X, v.Z - .80) - .27), v.F.shape), np.broadcast_to(.32 - np.abs(v.Y), v.F.shape), .03), .0)
    return v.mesh()


def boomerang_gem():
    out = []
    for s in (1, -1):
        v = Clay((-.4, .4), (-.35, .25), (-.4, .4), .018)
        v.add(_cut_gem(v, (0, 0, 0), .28, .18))
        out.append(at(v.mesh(), (0, -s * .24, .80), (0, 0, 0 if s > 0 else 180)))
    return join(out)


def grin_key(vox=.026):
    """A key to a door that would rather stay shut: a gold skull for a bow, two square teeth (key_eyes)."""
    v = Clay((-1.15, 1.15), (-.62, .62), (-2.45, 1.75), vox)
    v.add(v.egg((0, 0, .75), (.88, .50, .80))), v.add(v.box((-.48, .48), (-.36, .36), (-.42, .35), .12), .12)
    for s in (1, -1):
        v.cut(v.egg((s * .36, -.50, .68), (.25, .38, .27), turn=s * -12), .03), v.cut(v.egg((s * .36, .50, .68), (.25, .38, .27), turn=s * -12), .03)
        v.cut(v.plate([(-.10, .28), (.10, .28), (0, .48)], .4, .0, y=-s * .55), .02)
        for x in (-.24, 0, .24):
            v.cut(v.box((x - .025, x + .025), (-.6, -.27) if s > 0 else (.27, .6), (-.45, .02)), .01)
    v.cut(v.rody(0, 1.32, .13, -9, 9), .02), v.add(np.broadcast_to(.10 - np.hypot(np.hypot(v.X, v.Z - 1.42) - .22, v.Y), v.F.shape), .05)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(.20 - r, v.F.shape), np.broadcast_to(np.minimum(v.Z + 2.35, -.3 - v.Z), v.F.shape), .05), .03)
    for z in (-.55, -.82):
        v.add(v.meet(np.broadcast_to(.30 - r, v.F.shape), np.broadcast_to(.07 - np.abs(v.Z - z), v.F.shape), .03), .02)
    v.add(v.plate(sq(.0, .88, -2.25, -1.95, .04), .13, .03)), v.add(v.plate(sq(.0, .66, -1.68, -1.38, .04), .13, .03)), v.add(v.plate(sq(.68, .88, -2.25, -1.72, .04), .13, .03)), v.add(v.plate(sq(-.62, .0, -2.10, -1.86, .04), .13, .03))
    return v.mesh()


def key_eyes():
    return balls([(s * .36, y, .68) for s in (1, -1) for y in (-.27, .27)], .13, 14)


def life_heart(vox=.026):
    """One more life: a fat heart in a gold rim with little wings (heart_jewel)."""
    f = lambda k: K.C((0, .46 * k), (.40 * k, 1.0 * k), (.95 * k, 1.02 * k), (1.30 * k, .52 * k), (1.08 * k, -.22 * k), (.55 * k, -.84 * k), (0, -1.36 * k), (-.55 * k, -.84 * k), (-1.08 * k, -.22 * k), (-1.30 * k, .52 * k), (-.95 * k, 1.02 * k), (-.40 * k, 1.0 * k))
    v = Clay((-2.75, 2.75), (-.65, .55), (-1.65, 1.6), vox)
    a = v.side(f(1.05))
    v.add(v.plate(np.minimum(a, .17 - np.abs(a - .17) + .02), .30, .10))
    v.add(v.plate(a, .10, .03, y=.18))
    for s in (1, -1):
        for k, (dx, dz, L) in enumerate(((1.35, .55, 1.0), (1.28, .28, .88), (1.18, .02, .66))):
            P = C3((s * dx, .10, dz), (s * (dx + L * .55), .02, dz + .30 - .10 * k), (s * (dx + L), .0, dz + .55 - .30 * k))
            v.add(v.worm(P, np.interp(np.linspace(0, 1, 15), [0, .5, 1], [.15, .17, .03])), .03)
    return v.mesh()


def heart_jewel(vox=.026):
    v = Clay((-1.4, 1.4), (-.85, .35), (-1.5, 1.2), vox)
    f = lambda k: K.C((0, .46 * k), (.40 * k, 1.0 * k), (.95 * k, 1.02 * k), (1.30 * k, .52 * k), (1.08 * k, -.22 * k), (.55 * k, -.84 * k), (0, -1.36 * k), (-.55 * k, -.84 * k), (-1.08 * k, -.22 * k), (-1.30 * k, .52 * k), (-.95 * k, 1.02 * k), (-.40 * k, 1.0 * k))
    d = v.side(f(.86))
    h = .62 * np.sqrt(np.clip(1 - (1 - np.clip(d / .62, 0, 1)) ** 2, 0, 1))
    v.add(v.meet(np.broadcast_to(v.Y + np.float32(h)[:, None, :], v.F.shape), np.broadcast_to(np.minimum(.15 - v.Y, d[:, None, :]), v.F.shape)))
    return v.mesh()


def round_flask():
    """The potion: a round bottle. Its glass above the brew, and the lip (flask_brew: the brew, right out to the glass; flask_cork)."""
    q = spline(np.array([(-.02, 1.20), (.42, .78), (.72, .46), (1.02, .38), (1.32, .38)]), 7)
    out = [tuple(p) for p in q] + [(1.34, .56), (1.52, .58), (1.56, .50), (1.56, .32), (1.30, .29), (1.0, .29), (.72, .36), (.42, .66), (-.02, 1.08)]
    ring = lambda r, z, w: tube(np.array([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]), w, 8, close=True)
    return join([bush(out, 'z'), ring(.74, .48, .055), ring(1.215, -.03, .035), turned([(-1.46, 0), (-1.46, .60), (-1.36, .70), (-1.30, .66), (-1.30, 0)], axis='z', n=48)])


def flask_brew():
    q = spline(np.array([(-1.42, .0), (-1.40, .62), (-1.26, 1.02), (-.72, 1.30), (-.12, 1.20), (-.04, 1.17)]), 7)
    return join([turned([tuple(p) for p in q] + [(-.02, 0)], axis='z', n=64)] + [balls([(.3, -.4, .02), (-.35, .1, .03), (.1, .5, .01), (.05, -.75, .0)], .10, 12)])


def flask_cork():
    return turned([(1.10, 0), (1.10, .27), (1.55, .30), (1.95, .36), (2.02, .30), (2.02, 0)], axis='z', n=36)


def war_hammer(vox=.030):
    """The hammer that shakes the floor: a slab at each end, a gold collar, a hand of haft (hammer_gold, hammer_haft)."""
    v = Clay((-2.1, 2.1), (-1.15, 1.15), (-1.15, 1.15), vox)
    for s in (1, -1):
        a = np.interp(v.x * s, [.35, .55, 1.05, 1.15, 1.85, 2.0], [.62, .60, .72, 1.02, 1.02, .90]).astype(np.float32)[:, None, None]
        v.add(v.meet(v.meet(np.broadcast_to(a - np.abs(v.Y), v.F.shape), np.broadcast_to(a - np.abs(v.Z), v.F.shape), .10), np.broadcast_to(np.minimum(s * v.X - .30, 2.0 - s * v.X), v.F.shape), .05))
        for q in (1.32, 1.68):
            v.cut(v.meet(np.broadcast_to(.045 - np.abs(s * v.X - q), v.F.shape), -v.box((-3, 3), (-.96, .96), (-.96, .96))), .015)
    v.add(v.box((-.4, .4), (-.62, .62), (-.62, .62), .08), .0)
    return at(v.mesh(), (0, 0, .9))


def hammer_gold(vox=.026):
    v = Clay((-.55, .55), (-.85, .85), (-.95, 1.0), vox)
    v.add(v.box((-.36, .36), (-.72, .72), (-.72, .72), .10)), v.cut(v.box((-.14, .14), (-9, -.64), (-.45, .45), .05), .02), v.cut(v.box((-.14, .14), (.64, 9), (-.45, .45), .05), .02)
    v.add(v.meet(np.broadcast_to(.40 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(.16 - np.abs(v.Z + .76), v.F.shape), .04), .03), v.add(v.egg((0, 0, .78), (.22, .22, .16)), .04)
    return join([at(v.mesh(), (0, 0, .9)), at(turned([(-.1, 0), (-.1, .30), (.10, .36), (.32, .30), (.42, .12), (.44, 0)], axis='z', n=32), (0, 0, -2.52), (180, 0, 0))])


def hammer_haft():
    x = np.linspace(-2.45, .1, 120)
    return turned([(x[0], 0)] + [(q, .215 + .022 * abs(math.sin(q * 12))) for q in x] + [(x[-1], 0)], axis='z', n=36)


def topaz_claw(vox=.028):
    """The end of the hunter's whip: horns set in gold, closing on a lump of topaz (claw_topaz, claw_ivory, claw_handle). Up."""
    v = Clay((-1.3, 1.3), (-1.3, 1.3), (-1.0, .75), vox)
    r = np.hypot(v.X, v.Y)
    R = np.interp(v.z, [-.9, -.7, -.55, -.35, .0, .30, .55], [.46, .52, .40, .42, .74, 1.0, .92]).astype(np.float32)[None, None]
    v.add(v.meet(np.broadcast_to(R - r, v.F.shape), np.broadcast_to(np.minimum(v.Z + .9, .5 - v.Z), v.F.shape), .05))
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        v.add(v.egg((.86 * c, .86 * s, .30), (.34, .34, .34)), .08)
        v.add(v.worm(C3((.42 * c, .42 * s, -.5), (.62 * c, .62 * s, -.1), (.80 * c, .80 * s, .25)), .09), .05)
    v.cut(v.egg((0, 0, .95), (.78, .78, .80)), .04)
    return v.mesh()


def claw_topaz(vox=.028):
    v = Clay((-1.0, 1.0), (-1.0, 1.0), (.1, 1.95), vox)
    rng = np.random.default_rng(12)
    v.add(stone(v, [(n, .74 + .05 * rng.random()) for n in rng.normal(0, 1, (22, 3))], (0, 0, 1.0), .012))
    return v.mesh()


def claw_ivory():
    out = []
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        q = C3((.92 * c, .92 * s, .36), (1.38 * c, 1.38 * s, .92), (1.24 * c, 1.24 * s, 1.62), (.62 * c, .62 * s, 2.12))
        out.append(tube(q, np.linspace(.23, .015, len(q)), 16))
    return join(out)


def claw_handle():
    x = np.linspace(-2.4, -.85, 100)
    return join([turned([(x[0], 0)] + [(q, .33 + .012 * math.sin(q * 40)) for q in x] + [(x[-1], 0)], axis='z', n=36)])


def watcher(vox=.028):
    """The black slime with one eye that has learned to fly (watcher_eye, watcher_wings)."""
    v = Clay((-1.45, 1.45), (-1.35, 1.25), (-1.35, 1.25), vox)
    v.add(v.egg((0, .05, 0), (1.18, 1.10, 1.10)))
    v.add(v.eggs((0, -.72, .40), (.72, .42, .30), tip=12), .10)
    v.cut(v.egg((0, -1.02, -.02), (.50, .42, .44)), .06)
    for x, L, w in ((-.72, .55, .17), (-.28, .35, .15), (.18, .62, .19), (.62, .40, .16), (.0, .30, .13)):
        v.add(v.worm([(x, .1, -.75), (x * 1.05, .1, -.95 - L * .4)], [w * 1.7, w * .7]), .16)
        v.add(v.egg((x * 1.05, .1, -.98 - L * .5), (w, w, w * 1.15)), .05)
    return v.mesh()


def watcher_eye():
    return ball((0, -.80, .0), .43, 28)


def watcher_pupil():
    v, f, b = ball((0, 0, 0), .17, 18)
    return at((v * (1, .45, 1.25), f, b), (0, -1.20, 0))


def watcher_wings(vox=.026):
    v = Clay((-3.0, 3.0), (-.15, .75), (-1.05, 1.95), vox)
    for s in (1, -1):
        P = [(s * .85, .1), (s * 1.35, 1.55), (s * 1.62, 1.78)] + K.S((s * 1.62, 1.78), (s * 2.25, 1.35), (s * 2.85, .35)).tolist() + K.S((s * 2.85, .35), (s * 2.42, .30), (s * 2.20, -.25)).tolist() + K.S((s * 2.20, -.25), (s * 1.85, -.0), (s * 1.55, -.62)).tolist() + K.S((s * 1.55, -.62), (s * 1.28, -.25), (s * .85, -.35)).tolist()
        d = v.side(P)
        v.add(v.plate(d, .05, .02, y=.32))
        for q in ((2.85, .35), (2.20, -.25), (1.55, -.62)):
            v.add(v.worm(C3((s * 1.55, .30, 1.62), (s * (1.55 + (q[0] - 1.55) * .62), .24, (1.62 + q[1]) / 2 + .10), (s * q[0], .30, q[1])), np.linspace(.105, .035, 15)), .04)
        v.add(v.worm(C3((s * .85, .25, .15), (s * 1.12, .24, 1.0), (s * 1.55, .28, 1.64)), np.linspace(.20, .13, 15)), .05), v.add(v.worm([(s * 1.55, .28, 1.64), (s * 1.66, .24, 1.90)], [.11, .015]), .03)
    return v.mesh()


def feast(part):
    """The burger, a layer at a time."""
    if part == 'bun':
        t = spline(np.array([(.42, 1.36), (.62, 1.42), (1.0, 1.18), (1.28, .62), (1.36, .02)]), 6)
        a = turned([(.40, 0)] + [tuple(p) for p in t] + [(1.36, 0)], axis='z', n=64)
        b = turned([(-1.05, 0), (-1.05, 1.18), (-.98, 1.34), (-.72, 1.40), (-.60, 1.34), (-.60, 0)], axis='z', n=64)
        rng = np.random.default_rng(9)
        seeds = []
        for k in range(38):
            r, q = 1.12 * math.sqrt((k + .5) / 38), 2.4 * k
            z = float(np.interp(r, t[::-1][:, 1], t[::-1][:, 0]))
            v, f, c = ball((0, 0, 0), .05, 8)
            seeds.append(at((v * (1.7, 1, .7), f, c), (r * math.cos(q), r * math.sin(q), z + .01), (0, 0, rng.uniform(0, 180))))
        return join([a, b] + seeds)
    if part == 'patty':
        rng = np.random.default_rng(2)
        v = Clay((-1.6, 1.6), (-1.6, 1.6), (-.65, -.05), .034)
        r = np.hypot(v.X, v.Y)
        a = np.arctan2(v.Y, v.X)
        v.add(v.meet(np.broadcast_to(1.44 + .035 * np.sin(9 * a) + .025 * np.sin(17 * a + 1) - r, v.F.shape), np.broadcast_to(.20 - np.abs(v.Z + .38), v.F.shape), .10))
        return v.mesh()
    v = Clay((-1.85, 1.85), (-1.85, 1.85), (-.75, .60), .034)
    r, a = np.hypot(v.X, v.Y), np.arctan2(v.Y, v.X)
    if part == 'greens':
        z0 = .22 + np.clip(r - .9, 0, 1) * (.20 * np.sin(11 * a) + .12 * np.sin(19 * a + 1)) - .15 * np.clip(r - 1.2, 0, 1)
        v.add(v.meet(np.broadcast_to(.055 - np.abs(v.Z - z0), v.F.shape), np.broadcast_to(1.60 + .06 * np.sin(23 * a) - r, v.F.shape), .02))
    else:
        s = np.maximum(np.abs(v.X * .8 + v.Y * .6), np.abs(-v.X * .6 + v.Y * .8))
        z0 = -.12 - .55 * np.clip(r - 1.42, 0, 1)
        v.add(v.meet(np.broadcast_to(.05 - np.abs(v.Z - z0), v.F.shape), np.broadcast_to(1.26 - s, v.F.shape), .03))
    return v.mesh()


# ---- the ends of its guns
def _crown(v, x0, x1, r, rows=2, n=8, L=.62):
    """The spiked drum off the shotgun, along x."""
    v.add(v.rodx(0, 0, r, x0, x1, .08))
    for x in (x0 + .16, x1 - .16):
        v.add(v.rodx(0, 0, r + .12, x - .13, x + .13, .05), .02)
    for q in range(rows):
        x = x0 + (x1 - x0) * (q + 1) / (rows + 1)
        for k in range(n):
            a = 2 * math.pi * (k + .5 * (q % 2)) / n
            c, s = math.cos(a), math.sin(a)
            v.add(v.worm([(x, (r - .05) * c, (r - .05) * s), (x, (r + .14) * c, (r + .14) * s)], .20), .03)
            v.add(v.worm([(x, (r + .10) * c, (r + .10) * s), (x, (r + L) * c, (r + L) * s)], [.155, .008]), .02)


def spiked_crown(vox=.028):
    v = Clay((-1.6, 1.9), (-1.95, 1.95), (-1.95, 1.95), vox)
    _crown(v, -1.4, 1.5, 1.05), v.add(v.rodx(0, 0, .78, 1.3, 1.75, .06), .03)
    v.cut(v.rodx(0, 0, .52, -9, 9), .05)
    return at(v.mesh(), turn=(0, 0, -62))


def _wyvern(v, o=(0, 0, 0), k=1.0):
    """The head on the fire gun, mouth open, looking along +x; the bore is its throat."""
    f = lambda x, y, z: (o[0] + x * k, o[1] + y * k, o[2] + z * k)
    w = lambda P, r, s=.10: [v.add(v.worm(C3(*[f(x, y * q, z) for x, y, z in P]), np.asarray(r) * k), s * k) for q in (1, -1)]
    v.add(v.egg(f(-.35, 0, .28), (1.25 * k, 1.08 * k, 1.02 * k)), .1)
    v.add(v.worm(C3(f(.2, 0, .66), f(1.2, 0, .52), f(2.05, 0, .42)), np.linspace(.74, .40, 15) * k), .18)
    v.add(v.worm(C3(f(1.55, 0, .80), f(1.90, 0, 1.05), f(1.95, 0, 1.45)), np.linspace(.24, .015, 15) * k), .10)          # a horn on its nose
    for q in (1, -1):
        v.add(v.worm(C3(f(-.1, q * .55, .98), f(.8, q * .42, .98), f(1.6, q * .22, .82)), np.linspace(.13, .07, 15) * k), .06)
        for j in range(3):
            v.add(v.worm([f(.35 + .5 * j, q * (.38 - .06 * j), -1.10 + .02 * j), f(.20 + .5 * j, q * (.46 - .06 * j), -1.48 + .06 * j)], [.12 * k, .012 * k]), .05 * k)               # upper jaw
    v.add(v.worm(C3(f(-.2, 0, -.55), f(.85, 0, -.92), f(1.75, 0, -.86)), np.linspace(.60, .27, 15) * k), .20)            # lower jaw
    v.cut(v.worm([f(.5, 0, -.18), f(2.7, 0, -.26)], [.42 * k, .62 * k]), .08)
    w([(-.25, .62, .92), (.45, .62, 1.02), (1.0, .40, .90)], np.linspace(.15, .10, 15), .08)                              # brows
    for q in (1, -1):
        v.cut(v.egg(f(.34, q * .74, .72), (.26 * k, .20 * k, .13 * k), turn=8), .03)
        v.cut(v.egg(f(2.28, q * .20, .78), (.13 * k, .08 * k, .08 * k)), .03)
    w([(-.55, .55, .85), (-1.15, .78, 1.42), (-1.85, .82, 1.62)], np.linspace(.24, .025, 15), .08)                         # horns
    w([(-.45, .92, .20), (-1.05, 1.25, .42), (-1.60, 1.45, .28)], np.linspace(.20, .025, 15), .08)
    w([(-.45, .78, -.45), (-.95, 1.05, -.70), (-1.40, 1.15, -1.02)], np.linspace(.18, .025, 15), .08)
    for j, x in enumerate((.95, .35, -.30, -.95)):                                                                        # a crest
        v.add(v.worm([f(x, 0, 1.12 - .06 * j), f(x - .38, 0, 1.58 - .04 * j)], [.17 * k, .015 * k]), .05 * k)
    for q in (1, -1):
        for j in range(4):
            v.cut(v.worm(C3(f(-.2 - .28 * j, q * 1.02, -.10), f(-.12 - .28 * j, q * 1.10, .25), f(-.22 - .28 * j, q * .92, .62)), .045 * k), .02)


def _wyvern_teeth(v, o=(0, 0, 0), k=1.0):
    f = lambda x, y, z: (o[0] + x * k, o[1] + y * k, o[2] + z * k)
    for q in (1, -1):
        for j in range(5):
            x = .72 + .34 * j
            y = .50 - .055 * j
            v.add(v.worm([f(x, q * (y - .02), .52 - .05 * j), f(x + .04, q * (y - .06), -.02 if j in (4, 1) else .14)], [.105 * k, .010 * k])), v.add(v.worm([f(x + .10, q * (y - .18), -.72), f(x + .14, q * (y - .20), -.36 if j != 3 else -.22)], [.095 * k, .010 * k]))


def wyvern_head(vox=.030):
    v = Clay((-2.4, 2.8), (-1.75, 1.75), (-1.75, 2.05), vox)
    _wyvern(v)
    v.cut(v.rodx(0, -.22, .30, -9, 9), .03)
    return at(v.mesh(), turn=(0, 0, -42))


def wyvern_teeth(vox=.026):
    v = Clay((.5, 2.4), (-.7, .7), (-.9, .55), vox)
    _wyvern_teeth(v)
    return at(v.mesh(), turn=(0, 0, -42))


def wyvern_eyes():
    return at(balls([(.36, s * .74, .72) for s in (1, -1)], .15, 14), turn=(0, 0, -42))


# ================================================================ what goes on a gun
def crown_muzzle(vox=.028):
    """Muzzle: the spiked drum. What the shot does not finish, the end of the gun does."""
    v = Clay((-1.0, 3.3), (-1.95, 1.95), (-1.95, 1.95), vox)
    v.add(v.rodx(0, 0, .95, -.85, .4, .05)), _crown(v, .15, 2.55, 1.10, 2, 8, .66), v.add(v.rodx(0, 0, .80, 2.4, 3.05, .07), .04)
    v.cut(v.rodx(0, 0, .50, -9, 9), .05), v.cut(v.rodx(0, 0, .74, -9, -.05), .03)
    for k in range(6):
        a = math.pi / 3 * k
        v.cut(v.worm([(2.80, .6 * math.cos(a), .6 * math.sin(a)), (2.80, 1.2 * math.cos(a), 1.2 * math.sin(a))], .09), .02)
    return v.mesh()


def crown_gold():
    return join([bush([(-.62, .93), (-.62, 1.06), (-.30, 1.06), (-.30, .93)]), bush([(3.02, .56), (3.02, .82), (3.16, .78), (3.16, .56)])])


def wyvern_muzzle(vox=.030):
    """Muzzle: the wyvern's head. The shot is its breath."""
    v = Clay((-1.0, 4.6), (-1.75, 1.75), (-1.85, 2.1), vox)
    v.add(v.rodx(0, 0, .96, -.85, 1.2, .05)), _wyvern(v, (1.65, 0, .18), 1.0)
    v.cut(v.rodx(0, 0, .50, -9, 9), .05), v.cut(v.rodx(0, 0, .74, -9, -.05), .03)
    return v.mesh()


def wyvern_muzzle_teeth(vox=.026):
    v = Clay((2.1, 4.2), (-.8, .8), (-.8, .8), vox)
    _wyvern_teeth(v, (1.65, 0, .18), 1.0)
    v.cut(v.rodx(0, 0, .33, -9, 9))
    return v.mesh()


def wyvern_muzzle_eyes():
    return balls([(2.01, s * .74, .90) for s in (1, -1)], .15, 14)


def lock_sight(vox=.024):
    """Top: the lock-on frame, made of gold: four thick corners on a stem, darts pointing in, a bead of ruby on the lowest (lock_bead)."""
    v = Clay((-1.45, 1.45), (-1.35, 1.35), (-.02, 3.05), vox)
    c = 1.72
    v.add(v.box((-1.3, 1.3), (-.56, .56), (0, .26), .06)), v.add(v.box((-.24, .24), (-.30, .30), (.15, .72), .06), .10)
    for sy in (1, -1):
        for sz in (1, -1):
            P = [(1.10, 1.10), (.44, 1.10), (.44, .88), (.88, .88), (.88, .44), (1.10, .44)]
            q = np.array([(sy * a, c + sz * b) for a, b in P])
            m = _inside_yz(v, q)
            v.add(v.meet(np.broadcast_to(m[None], v.F.shape), np.broadcast_to(.17 - np.abs(v.X), v.F.shape), .04))
    v.add(v.worm([(0, -.99, c - 1.0), (0, .99, c - 1.0)], .10), .03)                                            # what carries the upper ones
    for s in (1, -1):
        v.add(v.worm([(0, s * .99, c - .6), (0, s * .99, c + .6)], .075), .02)
        v.add(v.worm([(0, s * .92, c), (0, s * .42, c)], [.15, .02]), .02)
    v.add(v.worm([(0, 0, c - 1.0), (0, 0, c - .46)], [.17, .05]), .03)
    for x in (-.95, .95):
        v.add(v.egg((x, 0, .26), (.16, .16, .11)), .02), v.cut(v.box((x - .2, x + .2), (-.03, .03), (.32, .6)), .01)
    v.F = np.minimum(v.F, np.broadcast_to(v.Z, v.F.shape)).astype(np.float32)
    return v.mesh()


def _inside_yz(v, P):
    """How far inside an outline in the y-z plane."""
    import cv2
    k = 1 / v.vox
    m = np.zeros((len(v.y) * 4, len(v.z) * 4), np.uint8)
    q = np.c_[(P[:, 1] - v.z[0] + v.vox / 2) * k * 4, (P[:, 0] - v.y[0] + v.vox / 2) * k * 4]
    cv2.fillPoly(m, [np.round(q).astype(np.int32)], 255)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)
    return (cv2.resize(d, (len(v.z), len(v.y)), interpolation=cv2.INTER_AREA) / (4 * k)).astype(np.float32)


def lock_bead():
    return ball((0, 0, 1.30), .085, 14)


def side_candle(part):
    """Side: the magic candle, on a bracket. It burns blue and does not go out."""
    p = dict(wax=magic_candle, dish=candle_dish, flame=candle_flame)[part]()
    p = at(p, (0, 1.75, .35), scale=.95)
    if part != 'dish':
        return p
    v = Clay((-.75, .75), (-.02, 1.9), (-1.75, .15), .028)
    v.add(v.meet(np.broadcast_to(v.side(sq(-.56, .56, -1.55, -.05, .14))[:, None, :], v.F.shape), np.broadcast_to(np.minimum(v.Y, .24 - v.Y), v.F.shape), .05))
    v.add(v.worm(C3((0, .15, -.45), (0, .70, -.30), (0, 1.20, -.62), (0, 1.72, -.72)), .15), .06), v.add(v.worm(C3((0, .15, -1.25), (0, .75, -1.38), (0, 1.02, -.98), (0, .70, -.80)), np.linspace(.13, .06, 22)), .05)
    for z in (-1.35, -.25):
        v.add(v.egg((0, .26, z), (.11, .08, .11)), .01)
    return join([p, v.mesh()])


def bomb_caster(vox=.032):
    """Under the barrel: the wrist bomb-thrower, hung upside down: a green shell, one bomb in its mouth, a window that shows three charges (caster_iron, caster_bomb, caster_cells)."""
    c = -1.70
    v = Clay((-3.4, 3.4), (-1.75, 1.75), (-3.45, .02), vox)
    P = [(-3.0, -.75), (-2.6, -.42), (1.9, -.42), (2.35, -.80), (2.35, -2.7), (1.9, -3.05), (-1.4, -3.05), (-2.9, -2.35)]
    d = v.side(spline(np.array(P), 5, closed=True))
    v.add(v.plate(d, np.minimum(1.42, .72 + .75 * np.clip(d, 0, 1.2)), .14))
    for x in (-1.7, .9):
        v.add(v.box((x - .42, x + .42), (-.46, .46), (-.7, 0), .06), .06)
    v.cut(v.rodx(0, c, 1.05, .2, 9), .08)
    for s in (1, -1):
        y = (1.18, 9) if s > 0 else (-9, -1.18)
        v.cut(v.box((-1.95, -.65), y, (-2.35, -1.55), .08), .03)
        for k in range(3):
            v.cut(v.box((-2.2 + .1 * k, -.7), y, (-1.18 + .22 * k, -1.08 + .22 * k), .03), .02)
    return v.mesh()


def caster_iron(vox=.030):
    c = -1.70
    v = Clay((-3.5, 3.4), (-1.75, 1.75), (-3.3, -.1), vox)
    r = np.hypot(v.Y, v.Z - c)
    v.add(v.meet(np.broadcast_to(np.minimum(1.40 - r, r - 1.02), v.F.shape), np.broadcast_to(np.minimum(v.X - 1.75, 2.95 - v.X), v.F.shape), .06))
    v.add(np.broadcast_to(.13 - np.hypot(r - 1.32, v.X - 2.85), v.F.shape), .02)
    for s in (1, -1):
        v.add(v.meet(np.broadcast_to(np.minimum.reduce([.36 - np.abs((v.X - .35) * math.cos(t) + (v.Z + 1.70) * math.sin(t)) for t in np.radians([0, 60, 120])]), v.F.shape), np.broadcast_to(np.minimum(s * v.Y - 1.1, 1.60 - s * v.Y), v.F.shape), .04))
        v.cut(v.rody(.35, -1.70, .16, 1.5 if s > 0 else -9, 9 if s > 0 else -1.5), .03)
    return v.mesh()


def caster_bomb():
    return ball((1.55, 0, -1.70), .92, 30)


def caster_cells():
    v = Clay((-2.0, -.6), (-1.5, 1.5), (-2.45, -1.45), .03)
    for s in (1, -1):
        for k in range(3):
            v.add(v.capsule((-1.72 + .42 * k, s * 1.20, -2.18), (-1.72 + .42 * k, s * 1.20, -1.74), .165))
    return v.mesh()


def chest_mag(part):
    """Magazine: the mimic, holding on to the magazine with everything it has. It gives rounds back if it likes you."""
    if part == 'gold':
        return at(treasure_chest(.034), (0, 0, -1.55), (0, 0, 180), scale=1.0)
    if part == 'red':
        return at(chest_boards(.036), (0, 0, -1.55), (0, 0, 180))
    if part == 'teeth':
        return at(mimic_teeth(), (0, 0, -1.45), (0, 0, 180))
    if part == 'eyes':
        return at(mimic_eyes(), (0, 0, -1.55), (0, 0, 180))
    out = []
    for s in (1, -1):
        for q in (1, -1):
            for k, (x, up) in enumerate(((1.42, 1.15), (.98, 1.55))):
                P = C3((s * x, q * .9, -.9), (s * (x + .35), q * 1.55, -.10), (s * (x + .15), q * 1.45, .65), (s * (x - .15), q * 1.02, up))
                out += [tube(P, np.linspace(.19, .05, len(P)), 14), ball(P[int(len(P) * .36)], .19, 12), ball(P[int(len(P) * .66)], .15, 12)]
    return join(out)


def feast_charm(part):
    """Charm: lunch. It hangs by a cocktail stick."""
    if part == 'pin':
        return join([chain([(0, 0, 0), (0, 0, -.55)], .24, .032), tube([(0, 0, -.52), (0, 0, -2.0)], .03, 8), tube(np.array([(.08 * math.cos(a), 0, -.52 + .08 * math.sin(a)) for a in np.linspace(0, 6.28, 20, endpoint=False)]), .025, 6, close=True)])
    return at(feast(part), (0, 0, -1.32), scale=.46)


SHEET = dict(hero_hilt=(hero_hilt, 'treasure_gold', 0), power_gem=(power_gem, 'treasure_gold', 0), treasure_chest=(treasure_chest, 'treasure_gold', 0), mimic=(treasure_chest, 'treasure_gold', 0), magic_candle=(magic_candle, 'candle_white', 0), round_bomb=(round_bomb, 'bomb_black', 0),
             buckler=(buckler, 'treasure_gold', 0), boomerang=(boomerang, 'hero_silver', 0), grin_key=(grin_key, 'treasure_gold', 0), life_heart=(life_heart, 'treasure_gold', 0), round_flask=(round_flask, 'arcane_glass', 0), war_hammer=(war_hammer, 'wyrm_iron', 0),
             topaz_claw=(topaz_claw, 'treasure_gold', 0), watcher=(watcher, 'bomb_black', 0), spiked_crown=(spiked_crown, 'wyrm_iron', 0), wyvern_head=(wyvern_head, 'wyrm_iron', 0), feast=(lambda: feast('bun'), 'bun', 0))
WITH = dict(hero_hilt=[('hilt_steel', hilt_steel, 'hero_silver'), ('hilt_gems', hilt_gems, 'hero_ruby'), ('hilt_grip', hilt_grip, 'saddle_tan')], power_gem=[('gem_stone', gem_stone, 'hero_sapphire')], treasure_chest=[('chest_boards', chest_boards, 'chest_red')],
            mimic=[('mimic_boards', chest_boards, 'chest_red'), ('mimic_legs', mimic_legs, 'mimic_fur'), ('mimic_teeth', mimic_teeth, 'hero_silver'), ('mimic_eyes', mimic_eyes, 'hero_topaz')], magic_candle=[('candle_dish', candle_dish, 'arcane_blue'), ('candle_flame', candle_flame, 'spirit_flame')],
            round_bomb=[('bomb_neck', bomb_neck, 'treasure_gold'), ('bomb_fuse', bomb_fuse, 'saddle_tan'), ('bomb_spark', bomb_spark, 'magma')], buckler=[('buckler_field', buckler_field, 'saddle_tan'), ('buckler_gem', buckler_gem, 'hero_sapphire')], boomerang=[('boomerang_bands', boomerang_bands, 'chest_red'), ('boomerang_gem', boomerang_gem, 'hero_sapphire')],
            grin_key=[('key_eyes', key_eyes, 'hero_ruby')], life_heart=[('heart_jewel', heart_jewel, 'hero_ruby')], round_flask=[('flask_brew', flask_brew, 'hero_ruby'), ('flask_cork', flask_cork, 'saddle_tan')], war_hammer=[('hammer_gold', hammer_gold, 'treasure_gold'), ('hammer_haft', hammer_haft, 'saddle_tan')],
            topaz_claw=[('claw_topaz', claw_topaz, 'hero_topaz'), ('claw_ivory', claw_ivory, 'hero_silver'), ('claw_handle', claw_handle, 'chest_red')], watcher=[('watcher_eye', watcher_eye, 'hero_ruby'), ('watcher_pupil', watcher_pupil, 'bomb_black'), ('watcher_wings', watcher_wings, 'knight_purple')],
            wyvern_head=[('wyvern_teeth', wyvern_teeth, 'hero_silver'), ('wyvern_eyes', wyvern_eyes, 'magma')], feast=[('feast_patty', lambda: feast('patty'), 'patty'), ('feast_greens', lambda: feast('greens'), 'greens'), ('feast_cheese', lambda: feast('cheese'), 'cheese')])
ATTACH = dict(
    SpikedCrown=dict(tag='Mourning Crown', place='muzzle', size=2, does=dict(blade=45, kick=.85, long=3.1), parts=[('drum', crown_muzzle, 'wyrm_iron', 0.0), ('gold', crown_gold, 'treasure_gold', 0.0)]),
    WyvernMouth=dict(tag='Wyvern Mouth', place='muzzle', size=3, does=dict(hurt=1.15, spread=1.10, long=4.2), parts=[('head', wyvern_muzzle, 'wyrm_iron', 0.0), ('teeth', wyvern_muzzle_teeth, 'hero_silver', 0.0), ('eyes', wyvern_muzzle_eyes, 'magma', 0.0)]),
    LockFrame=dict(tag='Lock-On Frame', place='top', size=1, does=dict(sight=(0, 0, 1.385)), parts=[('frame', lock_sight, 'treasure_gold', 0.0), ('bead', lock_bead, 'hero_ruby', 0.0)]),
    SpellCandle=dict(tag='Spell Candle', place='side', size=1, does=dict(light=1), parts=[(n, (lambda n=n: side_candle(n)), m, 0.0) for n, m in (('wax', 'candle_white'), ('dish', 'arcane_blue'), ('flame', 'spirit_flame'))]),
    BombCaster=dict(tag='Bomb Caster', place='under', size=2, does=dict(fires='SlayerBomb', ammo='BombCasterAmmo', use=1, wait=35), parts=[('shell', bomb_caster, 'slayer_green', 0.0), ('iron', caster_iron, 'wyrm_iron', 0.0), ('bomb', caster_bomb, 'bomb_black', 0.0), ('cells', caster_cells, 'hero_sapphire', 0.0)]),
    Mimic=dict(tag='Friendly Mimic', place='magazine', size=2, does=dict(more=20), parts=[(n, (lambda n=n: chest_mag(n)), m, 0.0) for n, m in (('gold', 'treasure_gold'), ('red', 'chest_red'), ('legs', 'mimic_fur'), ('teeth', 'hero_silver'), ('eyes', 'hero_topaz'))]),
    Lunch=dict(tag='Lucky Lunch', place='charm', size=1, does={}, parts=[(n, (lambda n=n: feast_charm(n)), m, 0.0) for n, m in (('pin', 'hero_silver'), ('bun', 'bun'), ('patty', 'patty'), ('greens', 'greens'), ('cheese', 'cheese'))]))
