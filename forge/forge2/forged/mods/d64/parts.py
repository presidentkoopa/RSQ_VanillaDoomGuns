"""Doom 64's own fittings: half of them bolted, half of them grown. Only Doom 64's. In cm, facing -y, up +z, middle at 0; long ones along +x.

    from forge2.forged.mods.d64 import parts as P
    P.wall_face()  P.ribcage()  ...          each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)
ATTACH: what this mod puts on a gun, each standing as forge2/mounts.py says its place stands."""
import math

import numpy as np

from ...kit.bin import at, chain, knurl, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
L = np.linspace


def ball(c, r, n=26, flat=1.0):
    t = L(0, math.pi, n)
    v, f, b = turned([(-r * math.cos(a), r * math.sin(a)) for a in t], n=n * 2)
    return (v * (1, flat, 1) + np.asarray(c, float)).astype(np.float32), f, b


def bar(a, b, r, n=20):
    """A rod with round ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    t = L(0, math.pi / 2, 8)
    P = [a - d * r * math.cos(q) for q in t] + [b + d * r * math.sin(q) for q in t]
    R = [max(.004, r * math.sin(q)) for q in t] + [max(.004, r * math.cos(q)) for q in t]
    return tube(P, R, n)


def ringx(v, x, R, r, y=0.0, z=0.0):
    """A hoop round the x axis."""
    q = np.hypot(v.Y - np.float32(y), v.Z - np.float32(z)) - np.float32(R)
    return np.broadcast_to(np.float32(r) - np.hypot(q, v.X - np.float32(x)), v.F.shape)


# ================================================================ what is in its walls
def wall_face(vox=.034):
    """The heavy face its doors and switches wear: a shelf of brow, horns laid along it, a jaw of tusks that shut over the lip (wall_eyes)."""
    v = Clay((-2.25, 2.25), (-1.75, .45), (-2.25, 2.3), vox)
    e, w = v.eggs, v.worms
    v.add(v.box((-2.0, 2.0), (-.12, .40), (-2.0, 2.0), .12))
    v.cut(v.box((-1.72, 1.72), (-3, .06), (-1.72, 1.72)), .10)
    v.add(v.egg((0, .0, .15), (1.45, .95, 1.55)), .10)
    v.add(v.egg((0, -.55, -.95), (1.05, .62, .78)), .22)                                             # muzzle
    v.add(w(C3((.10, -1.10, .52), (.55, -1.20, .74), (1.10, -.86, .92), (1.55, -.35, .70)), L(.30, .20, 22)), .16)       # brow
    v.add(v.worm(C3((0, -.80, 1.55), (0, -1.12, 1.0), (0, -1.22, .55), (0, -1.36, .02)), L(.16, .24, 22)), .14)           # the ridge down into the nose
    v.add(v.egg((0, -1.22, -.10), (.36, .34, .26)), .12)
    v.cut(e((.17, -1.52, -.16), (.10, .22, .09), turn=20), .03)
    v.cut(e((.60, -1.05, .27), (.36, .42, .19), turn=22), .06)                                        # eyes, sunk and slanted
    v.add(w(C3((.42, -.95, -.02), (.95, -.86, .02), (1.42, -.40, .30)), L(.24, .16, 15)), .14)       # cheeks
    v.add(w(C3((.42, -.70, 1.30), (.95, -.82, 1.62), (1.55, -.62, 1.62), (1.92, -.40, 1.12), (1.74, -.50, .80)), L(.30, .05, 29)), .10)   # horns
    v.add(w(C3((.16, -.72, 1.48), (.26, -.95, 1.86), (.20, -.98, 2.16)), L(.17, .035, 15)), .08)
    v.cut(v.worm(C3((-.90, -1.12, -.78), (-.45, -1.42, -.62), (0, -1.50, -.58), (.45, -1.42, -.62), (.90, -1.12, -.78)), .13), .05)         # the mouth
    v.add(w(C3((.78, -1.06, -1.12), (.92, -1.36, -.70), (.86, -1.40, -.22)), L(.20, .035, 15)), .06)                                        # tusks, up
    for x, l in ((.14, .34), (.38, .42), (.60, .34)):
        v.add(w([(x, -1.44 + x * .22, -.54), (x * 1.02, -1.52 + x * .22, -.54 - l)], [.115, .025]), .03)                                       # and teeth, down
    for x in (.26, .50):
        v.add(w([(x, -1.34 + x * .2, -.98), (x, -1.46 + x * .2, -.70)], [.10, .03]), .03)
    v.add(w(C3((.35, -1.02, -1.42), (.80, -.80, -1.40), (1.25, -.35, -1.10)), .17), .12)
    for s in (.30, .62, .92):
        v.cut(w(C3((.14, -1.30, 1.02 + s * .3), (.45, -1.22, .98 + s * .42), (.85, -1.00, 1.05 + s * .3)), .030), .02)                          # frowning
    return v.mesh()


def wall_eyes():
    return join([ball((s * .60, -.90, .26), .19) for s in (1, -1)])


def backbone(n=6, long=5.6, vox=.034):
    """Its favourite wall, taken off and laid along a thing: knuckles in a row, ribs hooked back over both sides, a lip of scale along each edge."""
    s = long / n
    v = Clay((-long / 2 - .7, long / 2 + .7), (-1.25, .45), (-1.75, 1.75), vox)
    v.add(v.meet(v.plate([(-long / 2 - .1, -1.45), (long / 2 + .1, -1.45), (long / 2 + .1, 1.45), (-long / 2 - .1, 1.45)], 9, .05), np.broadcast_to(np.minimum(v.Y + .42 - .16 * v.Z ** 2, .32 - v.Y), v.F.shape), .05))
    for k in range(n):
        x = -long / 2 + (k + .5) * s
        v.add(v.egg((x - .02, -.62, 0), (s * .50, .40, .30)), .06)
        v.add(v.worm([(x - s * .22, -.86, 0), (x + s * .34, -1.02, 0)], [.17, .06]), .06)              # a spur on each
        for q in (1, -1):
            v.add(v.worm(C3((x + s * .05, -.60, q * .24), (x + s * .52, -.80, q * .60), (x + s * .45, -.62, q * 1.05), (x - s * .10, -.30, q * 1.42)), L(.20, .085, 22)), .06)
            v.add(v.worm(C3((x - s * .10, -.44, q * .30), (x + s * .20, -.44, q * .72), (x + s * .05, -.30, q * 1.10)), L(.12, .05, 15)), .05)
            v.add(v.egg((x, -.10, q * 1.50), (s * .46, .24, .17), turn=-q * 14), .03)
    return v.mesh()


def horned_key(vox=.026):
    """A skull that opens doors: horns and a crown for its bow, a backbone for its shank, its bit cut square."""
    v = Clay((-1.25, 1.25), (-.80, .70), (-2.75, 1.75), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .05, .62), (.74, .58, .72)))
    v.add(v.egg((0, -.18, .02), (.46, .40, .52)), .14)
    v.add(w(C3((.08, -.52, .52), (.36, -.52, .66), (.66, -.20, .56)), .10), .08)
    v.cut(e((.30, -.52, .38), (.19, .30, .16), turn=-16), .04)
    v.cut(e((.06, -.52, .06), (.055, .20, .12), turn=16), .02)
    for x in (.08, .22):
        v.add(w([(x, -.46 + x * .3, -.26), (x, -.46 + x * .3, -.50)], [.075, .05]), .02)
    v.add(w(C3((.55, -.02, .95), (.92, -.05, 1.12), (1.10, -.12, 1.42), (.94, -.16, 1.66)), L(.20, .04, 22)), .08)
    v.add(v.worm([(0, -.05, 1.20), (0, -.08, 1.60)], [.13, .03]), .06)
    v.add(v.worm([(0, .02, -.30), (0, .02, -2.45)], .155), .05)
    for k in range(5):
        v.add(v.egg((0, .02, -.72 - .20 * k), (.29, .24, .085)), .03)
    for z, x in ((-1.78, .74), (-2.10, .52), (-2.42, .74)):
        v.add(v.box((0, x), (-.10, .14), (z - .11, z + .11), .03), .02)
        v.add(v.box((-x * .55, 0), (-.10, .14), (z - .11, z + .11), .03), .02)
    v.cut(v.rody(0, 1.02, .001, -2, 2))
    return v.mesh()


def bone_torch(vox=.030):
    """The stand its coloured fires burn on: three claws for a foot, a neck of vertebrae, a cup of horns (torch_fire)."""
    v = Clay((-1.05, 1.05), (-1.05, 1.05), (-3.0, 2.0), vox)
    for k in range(3):
        a = 2 * math.pi * k / 3 - math.pi / 2
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.06 * c, .06 * s, -1.60), (.34 * c, .34 * s, -2.05), (.32 * c, .32 * s, -2.50), (.80 * c, .80 * s, -2.86)), L(.15, .10, 22)), .06)
        v.add(v.egg((.36 * c, .36 * s, -2.22), (.17, .17, .22)), .05)
        v.add(v.worm(C3((.24 * c, .24 * s, .62), (.72 * c, .72 * s, .92), (.82 * c, .82 * s, 1.42), (.56 * c, .56 * s, 1.90)), L(.19, .035, 22)), .08)      # horns that hold the cup
        a += math.pi / 3
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.20 * c, .20 * s, .66), (.52 * c, .52 * s, 1.0), (.50 * c, .50 * s, 1.36)), L(.15, .05, 15)), .06)
        v.cut(v.egg((.46 * c, .46 * s, .98), (.10, .10, .13)), .03)
    v.add(v.worm([(0, 0, -1.75), (0, 0, .75)], .115))
    for k in range(8):
        z = -1.45 + k * .25
        v.add(v.egg((0, 0, z), (.215, .215, .10)), .04)
        v.add(v.worm([(0, -.18, z), (0, -.34, z - .08)], [.07, .025]), .03)
    v.add(v.egg((0, 0, .82), (.46, .46, .36)), .10)
    v.cut(v.egg((0, 0, 1.25), (.40, .40, .46)), .05)
    return v.mesh()


def torch_fire(vox=.030):
    v = Clay((-.65, .65), (-.6, .6), (.7, 3.0), vox)
    v.add(v.egg((0, 0, 1.22), (.36, .36, .48)))
    v.add(v.worm(C3((0, 0, 1.2), (.12, 0, 1.75), (-.06, .02, 2.25), (.06, 0, 2.82)), L(.34, .02, 22)), .12)
    v.add(v.worm(C3((-.14, -.06, 1.2), (-.32, -.06, 1.65), (-.22, 0, 2.05)), L(.22, .02, 15)), .10)
    v.add(v.worm(C3((.16, .08, 1.2), (.36, .04, 1.55), (.30, .0, 1.92)), L(.20, .02, 15)), .10)
    return v.mesh()


def cage_lamp():
    """The lamp that hangs in its corridors: a hook, two wire shoulders, petals of iron shut round a hot bulb (lamp_bulb)."""
    out = [turned([(2.55, .0), (2.55, .10), (1.35, .10), (1.35, .19), (1.15, .22), (1.0, .10), (.45, .11), (.42, .26), (.25, .42), (.05, .50), (-.08, .44), (-.08, 0)], axis='z', n=40)]
    out.append(at(tube([(.30 * math.sin(a), 0, .30 - .30 * math.cos(a)) for a in L(0, math.radians(300), 26)], .075, 10), (0, 0, 2.55)))
    for k in range(2):
        a = math.pi * k
        c, s = math.cos(a), math.sin(a)
        P = C3((.10, 0, 1.25), (.62, 0, 1.22), (.68, 0, .62), (1.02, 0, -.10), (.98, 0, -.80), (.60, 0, -1.10))
        out.append(tube(np.c_[P[:, 0] * c, P[:, 0] * s, P[:, 2]], .062, 10))
    for k in range(6):                                                 # the petals
        a = math.pi * (k + .5) / 3
        c, s = math.cos(a), math.sin(a)
        P = C3((.40, 0, -.02), (.66, 0, -.42), (.62, 0, -.95), (.32, 0, -1.42), (.05, 0, -1.62))
        out.append(tube(np.c_[P[:, 0] * c, P[:, 0] * s, P[:, 2]], np.interp(L(0, 1, len(P)), [0, .3, .7, 1], [.11, .085, .10, .06]), 10))
    t = L(0, 2 * math.pi, 50, endpoint=False)
    out += [tube(np.c_[.665 * np.cos(t), .665 * np.sin(t), 0 * t - .62], .055, 8, close=True), ball((0, 0, -1.62), .12)]
    return join(out)


def lamp_bulb():
    return turned([(-1.48, 0), (-1.40, .14), (-1.15, .36), (-.80, .52), (-.40, .52), (-.10, .36), (-.08, 0)], axis='z', n=48)


def heart_claw(vox=.030):
    """Hung from its ceilings: a jointed iron claw shut on something's heart (claw_heart)."""
    v = Clay((-1.75, 1.75), (-.60, .60), (-1.65, 1.9), vox)
    v.add(v.rody(0, 1.10, .48, -.24, .24, .06)).add(v.rody(0, 1.10, .20, -.36, .36, .05))
    v.add(v.box((-.16, .16), (-.14, .14), (1.4, 1.82), .05), .05)
    v.cut(v.rody(0, 1.70, .055, -2, 2), .02)
    for s in (1, -1):
        for P, r in ((((.30, 0, .92), (1.34, 0, .10)), .13), (((1.34, 0, .10), (.86, 0, -.95)), .115)):
            v.add(v.worm(np.array(P) * (s, 1, 1), r), .04)
            v.cut(v.worm((np.array(P) * .8 + np.mean(P, 0) * .2) * (s, 1, 1) + (0, -.17, 0), .05), .02)
        v.add(v.rody(s * 1.34, .10, .21, -.19, .19, .05), .03)
        v.add(v.worm(C3((s * .86, 0, -.95), (s * .70, 0, -1.30), (s * .30, -.02, -1.46)), L(.12, .025, 15)), .04)
        v.add(v.worm(C3((s * .86, 0, -.95), (s * .74, -.32, -1.0), (s * .44, -.50, -1.06)), L(.11, .025, 15)), .04)
    return v.mesh()


def claw_heart(vox=.030):
    v = Clay((-.80, .80), (-.70, .62), (-1.75, .45), vox)
    v.add(v.egg((.02, 0, -.72), (.58, .46, .66), turn=-14))
    v.add(v.egg((-.26, -.02, -.42), (.38, .36, .36)), .12)
    v.add(v.worm(C3((.10, 0, -.30), (.16, -.04, .10), (.36, 0, .30)), L(.18, .12, 15)), .08).add(v.worm(C3((-.20, 0, -.20), (-.22, 0, .12), (-.42, .02, .24)), L(.14, .09, 15)), .07)
    v.cut(v.worm([(.36, 0, .30), (.52, .02, .40)], .07), .02)
    for P in (((-.05, -.46, -.25), (.05, -.50, -.62), (-.02, -.42, -1.10)), ((.05, -.50, -.62), (.30, -.42, -.80), (.40, -.30, -1.05))):
        v.add(v.worm(C3(*P), .045), .04)
    v.add(v.worm(C3((.05, -.10, -1.30), (.06, -.12, -1.50), (.05, -.12, -1.70)), L(.09, .02, 15)), .05)         # it is not done bleeding
    return v.mesh()


# ================================================================ what is bolted on
def mine(vox=.030):
    """The stick-anywhere mine: four fat arms of black steel, a red button (mine_button)."""
    v = Clay((-2.35, 2.35), (-.70, .30), (-2.35, 2.35), vox)
    for k in range(4):
        a = math.pi * (k / 2 + .18)
        c, s = math.cos(a), math.sin(a)
        f = lambda r, d: (r * c - d * s, r * s + d * c)
        d = v.side([f(.05, -.05), f(.70, -.86), f(1.90, -.72), f(2.16, -.42), f(2.16, .42), f(1.90, .72), f(.70, .86), f(.05, .05)])
        r = np.hypot(v.x[:, None], v.z[None])
        h = np.float32(.46 - .13 * r)                                 # it slopes away to its ends
        v.add(v.meet(v.meet(np.broadcast_to(d[:, None, :] - .012, v.F.shape), np.broadcast_to(v.Y + h[:, None, :], v.F.shape), .14), np.broadcast_to(.20 - v.Y, v.F.shape), .04))
        q = np.array([f(1.95, -.34), f(1.95, .34)])
        v.cut(v.worm([(q[0][0], -.24, q[0][1]), (q[1][0], -.24, q[1][1])], .045), .02)
    v.cut(v.rody(0, 0, .40, -3, -.36), .05).add(v.rody(0, 0, .33, -.50, .1, .04))
    v.cut(v.rody(0, 0, .23, -3, -.40), .03)
    return v.mesh()


def mine_button():
    return ball((0, -.44, 0), .215, flat=.75)


def port_boss(vox=.026):
    """A teleport pad the size of a coin: rings in rings, sockets for its lights (port_lights)."""
    b = Board((-2.0, 2.0), (-2.0, 2.0), 80)
    t = L(0, 2 * math.pi, 120, endpoint=False)
    disc = lambda r: [(r * math.cos(a), r * math.sin(a)) for a in t]
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k - 2.0
    r = np.hypot(x, y)
    step = lambda a, e, h: np.where((r > a) & (r < e), h, 0)
    h = step(1.60, 1.85, .16) + step(1.02, 1.50, .06) + step(.62, .92, .20) + step(.34, .56, .10)
    for k in range(8):
        a = math.pi * k / 4
        q = np.hypot(x - 1.26 * math.cos(a), y - 1.26 * math.sin(a))
        h = np.where(q < .19, .16 if k % 2 == 0 else h, h)
        h = np.where(q < (.13 if k % 2 == 0 else .0), -.05, h)
        if k % 2:
            h = np.maximum(h, np.where(q < .10, .06 + np.sqrt(np.clip(.01 - q ** 2, 0, 1)) * 1.1, 0))
    for k in range(16):
        a = 2 * math.pi * k / 16
        q = np.hypot(x - 1.725 * math.cos(a), y - 1.725 * math.sin(a))
        h = np.maximum(h, np.where(q < .065, .16 + np.sqrt(np.clip(.0042 - q ** 2, 0, 1)), 0))
    h = np.where(r < .27, -.06, h)
    return relief(b, disc(1.85), .30, .2, extra=h, vox=vox, round_=.04)


def port_lights():
    return join([ball((0, -.30, 0), .27, flat=.62)] + [ball((1.26 * math.cos(a), -.30, 1.26 * math.sin(a)), .12) for a in np.radians([0, 90, 180, 270])])


def lamp_strip(n=2, long=5.6, w=.95, vox=.026):
    """The strip round a locked door: long light, round light, in links of bolted plate (strip_lights: red, blue or yellow, as the key)."""
    s = long / n
    v = Vol((-long / 2 - .15, long / 2 + .15), (-.55, .30), (-w * .75, w * .75), vox)
    v.add(v.box((-long / 2, long / 2), (-.10, .24), (-w * .62, w * .62), .05))
    for k in range(n):
        o = -long / 2 + k * s
        for a, e in ((.03, .64), (.70, .97)):
            x0, x1, c = o + a * s, o + e * s, .17
            v.add(v.plate([(x0 + c, -w * .5), (x1 - c, -w * .5), (x1, -w * .5 + c), (x1, w * .5 - c), (x1 - c, w * .5), (x0 + c, w * .5), (x0, w * .5 - c), (x0, -w * .5 + c)], .38, r=.07))
        v.cut(v.capsule((o + .17 * s, -.34, 0), (o + .50 * s, -.34, 0), .27), r=.05)
        v.cut(v.capsule((o + .835 * s, -.34, 0), (o + .836 * s, -.34, 0), .22), r=.05)
        for x in (.670,):
            v.cut(v.box((o + x * s - .05, o + x * s + .05), (-9, .0), (-w * .3, w * .3)), r=.02)
    return v.mesh()


def strip_lights(n=2, long=5.6):
    s = long / n
    return join([bar((-long / 2 + (k + .18) * s, -.30, 0), (-long / 2 + (k + .49) * s, -.30, 0), .19) for k in range(n)] + [ball((-long / 2 + (k + .835) * s, -.30, 0), .155) for k in range(n)])


def ribcage(long=5.4, n=5, r=1.15, vox=.034):
    """What grew round the laser weapon's barrel: black bone hoops on a ridge, each split at the bottom, thorned where they meet (cage_core)."""
    v = Clay((-.55, long + .75), (-r * 1.45, r * 1.45), (-r * 1.4, r * 1.65), vox)
    s = long / n
    v.add(v.worm(C3((-.2, 0, r * 1.02), (long * .33, 0, r * 1.16), (long * .66, 0, r * 1.10), (long + .15, 0, r * .96)), .20))
    for y in (1, -1):
        v.add(v.worm(C3((-.1, y * r * .98, -.18), (long * .4, y * r * 1.10, -.28), (long + .1, y * r * .92, -.22)), .115), .05)
    for k in range(n + 1):
        x = k * s
        R = r * (1.0 - .10 * (k / n) ** 2)
        for y in (1, -1):
            a = L(math.radians(90), math.radians(-66), 24)
            P = np.c_[x + .30 * np.sin(L(0, math.pi, 24)), y * R * 1.06 * np.cos(a), R * 1.04 * np.sin(a)]
            v.add(v.worm(P, np.interp(L(0, 1, 24), [0, .45, .85, 1], [.19, .155, .12, .04])), .08)
        v.add(v.egg((x + .04, 0, r * 1.20), (.26, .22, .20)), .07)
        v.add(v.worm([(x, 0, r * 1.25), (x + .34, 0, r * 1.46)], [.12, .025]), .06)
    return v.mesh()


def cage_core(long=5.4, r=1.15):
    v, f, b = turned([(-.25, 0), (-.25, r * .55), (0, r * .74)] + [(long * t, r * (.74 + .035 * math.sin(t * 40))) for t in L(.03, .97, 60)] + [(long, r * .70), (long + .25, r * .55), (long + .25, r * .34), (long - .9, r * .30), (long - .9, 0)], n=64)
    return v, f, b


def clamp_pipe(long=5.2, tall=3.0, vox=.034):
    """A length of the lower decks: bolted plate, a pipe along the top held by a collar, three slots that breathe."""
    v = Clay((-long / 2 - .1, long / 2 + .1), (-1.0, .35), (-tall / 2 - .1, tall / 2 + .1), vox)
    X, Z = long / 2, tall / 2
    v.add(v.box((-X, X), (-.14, .25), (-Z, Z), .06))
    v.add(v.box((-X, X), (-.26, .0), (-Z, -Z + .42), .05)).add(v.box((-X, -X + .42), (-.26, .0), (-Z, Z), .05))
    v.add(v.rodx(-.46, Z - .55, .42, -X, X, .04), .03).cut(v.rodx(-.46, Z - .55, .29, -9, 9), .04)
    for x in (-X + .22, X - .22):
        v.add(v.rodx(-.46, Z - .55, .50, x - .13, x + .13, .04))
    v.add(v.rodx(-.46, Z - .55, .57, -.42, .42, .07)).add(v.box((-.30, .30), (-.62, .0), (Z - 1.42, Z - .8), .07), .05)
    v.cut(v.rodx(-.46, Z - .55, .29, -9, 9), .04)
    for x in (-.15, .55, 1.25):
        v.cut(v.worm([(x + .25, -.10, -.72), (x + .25, -.10, -.28)], .125), .03)
        v.cut(v.box((x + .19, x + .31), (-2, 2), (-.70, -.30)), .02)
    for x in L(-X + .85, X - .25, 5):
        v.add(v.egg((x, -.27, -Z + .21), (.105, .09, .105)), .015)
    for z in (-.35, .15):
        v.add(v.egg((-X + .21, -.27, z), (.105, .09, .105)), .015)
    v.add(v.rody(0, Z - 1.18, .13, -.72, 0, .03)).cut(v.box((-.10, .10), (-9, -.66), (Z - 1.20, Z - 1.16)), .01)
    return v.mesh()


def twin_shroud(long=5.0, r=.92, vox=.036):
    """Two barrels in their pierced jackets, side by side (NLGN): big round holes, and nothing in the way of the bores (twin_bores)."""
    y0 = r * .98
    v = Vol((-.1, long + .1), (-y0 - r - .1, y0 + r + .1), (-r - .35, r + .1), vox)
    for y in (y0, -y0):
        v.add(v.rodx(y, 0, r, 0, long, .10))
    v.add(v.box((0, long * .30), (-y0 - r * .7, y0 + r * .7), (-r - .28, 0), .08), r=.05)
    for y in (y0, -y0):
        v.cut(v.rodx(y, 0, r - .15, .5, long + 1), r=.05).cut(v.rodx(y, 0, .40, -1, 2))
        for k in range(8):
            a = 2 * math.pi * k / 8
            for i in range(4):
                x = long * .38 + (i + (.5 if k % 2 else 0)) * .86
                if x > long - .35:
                    continue
                h = np.minimum(.30 - np.hypot(v.X - np.float32(x), (v.Y - np.float32(y)) * math.cos(a) - v.Z * math.sin(a)), (v.Y - np.float32(y)) * math.sin(a) + v.Z * math.cos(a))
                v.cut(np.broadcast_to(h, v.F.shape), r=.03)
    for x in (long * .10, long * .22):
        v.cut(v.box((x - .06, x + .06), (-9, 9), (-9, -r - .12)), r=.02)
    return v.mesh()


def twin_bores(long=5.0, r=.92):
    out = []
    for y in (r * .98, -r * .98):
        v = Vol((.2, long + .25), (y - .56, y + .56), (-.56, .56), .036)
        v.add(v.rodx(y, 0, .46, .3, long + .12, .05)).cut(v.rodx(y, 0, .31, -1, 99), r=.04)
        out.append(v.mesh())
    return join(out)


def saw_bar(long=5.0, tall=1.5, half=.12, vox=.026, n=9):
    """One side of its saw: a tapering bar, a chain of raker and cutter all round its edge."""
    v = Vol((-.35, long + .45), (-half * 3.2, half * 3.2), (-tall / 2 - .35, tall / 2 + .35), vox)
    z = lambda x: tall / 2 * (1 - .30 * (x / long) ** 1.5)
    P = [(0, -z(0))] + [(long * .9 * t, -z(long * .9 * t)) for t in L(.1, 1, 8)] + [(long * .985, -z(long) * .55), (long, 0), (long * .985, z(long) * .55)] + [(long * .9 * t, z(long * .9 * t)) for t in L(1, .1, 8)] + [(0, z(0))]
    v.add(v.plate(P, half, r=.04))
    for q in (.24, .50, .74):
        v.cut(v.plate([(long * q - .28, 0), (long * q + .28, 0)], 9, r=0, width=tall * .30), r=.03)
    E = np.array(P[1:-1])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
    N = max(8, int(d[-1] / (long / n)))
    for k in range(N):                                                # the chain: a link, a hook leaning into the cut
        a, e = [np.array([np.interp(t, d, E[:, j]) for j in (0, 1)]) for t in ((k + .08) / N * d[-1], (k + .86) / N * d[-1])]
        t = (e - a) / np.linalg.norm(e - a)
        o = np.array([t[1], -t[0]])
        w = np.linalg.norm(e - a)
        v.add(v.plate([a - o * .10, e - o * .10, e + o * .07, a + o * .07], half * 1.9, r=.025))
        v.add(v.plate([a + t * w * .10, a + t * w * .55, a + t * w * .72 + o * .27, a + t * w * .50 + o * .25], half * 1.25, r=.02))
    return v.mesh()


def twin_saw(long=5.0):
    """Both sides of it, and the box between."""
    v = Vol((-1.35, 1.0), (-1.05, 1.05), (-.95, .95), .034)
    v.add(v.box((-1.25, .80), (-.80, .80), (-.72, .72), .12))
    for z in (-.40, -.13, .13, .40):
        v.cut(v.box((-.90, .45), (-2, -.62), (z - .065, z + .065)), r=.02).cut(v.box((-.90, .45), (.62, 2), (z - .065, z + .065)), r=.02)
    for x in L(-.80, .35, 6):
        v.cut(v.box((x - .06, x + .06), (-.5, .5), (.58, 2)), r=.02)
    return join([v.mesh()] + [at(saw_bar(long), (0, y, 0)) for y in (.62, -.62)])


def idol(vox=.030):
    """The thing that makes the laser weapon worse: a long hooded head with four horns, three spokes and a hoop behind it (idol_eyes)."""
    v = Clay((-2.25, 2.25), (-.95, .42), (-2.3, 2.3), vox)
    e, w = v.eggs, v.worms
    t = L(0, 2 * math.pi, 60)
    v.add(v.worm(np.c_[1.62 * np.cos(t), 0 * t + .12, 1.62 * np.sin(t)], .135))
    v.add(v.worm(np.c_[1.62 * np.cos(t), 0 * t + .02, 1.62 * np.sin(t)], .07), .02)
    for a in (-90, 18, 162):                                          # spokes that run through it to points
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        v.add(v.worm([(0, .14, 0), (1.62 * c, .10, 1.62 * s), (2.16 * c, .10, 2.16 * s)], [.24, .20, .02]), .06)
    v.add(v.egg((0, .02, .42), (.78, .46, .74)), .08)
    v.add(v.worm(C3((0, -.10, .30), (0, -.30, -.45), (0, -.32, -1.20)), L(.50, .22, 15)), .14)
    v.add(w(C3((.02, -.42, .52), (.36, -.52, .62), (.78, -.30, .94)), L(.15, .10, 15)), .08)
    v.add(w(C3((.42, -.12, .88), (.92, -.12, 1.10), (1.22, -.10, 1.60), (.98, -.10, 2.16)), L(.23, .035, 22)), .09)
    v.add(w(C3((.62, -.10, .40), (1.10, -.12, .36), (1.38, -.14, .02), (1.22, -.16, -.40)), L(.17, .03, 22)), .07)
    v.add(v.worm(C3((0, -.35, .66), (0, -.40, 1.05), (0, -.14, 1.36)), L(.10, .16, 15)), .05)
    v.cut(e((.33, -.52, .27), (.21, .26, .11), turn=26), .04)
    v.cut(e((.10, -.62, -.72), (.05, .20, .13), turn=-14), .02)
    for x, z in ((.10, -1.02), (.24, -.92)):
        v.add(w([(x, -.44, z), (x * 1.25, -.48, z - .40)], [.075, .015]), .02)
    v.add(w(C3((.30, -.40, -.06), (.42, -.34, -.40), (.30, -.36, -.80)), .09), .06)
    for z in (-.10, -.32, -.54):
        v.cut(w([(.04, -.70, z), (.20, -.66, z + .07)], .024), .01)
    return v.mesh()


def idol_eyes():
    return join([ball((s * .33, -.32, .27), .115) for s in (1, -1)])


def mace(vox=.030):
    """A spiked ball, for the end of a chain."""
    v = Clay((-1.75, 1.75), (-1.75, 1.75), (-1.75, 1.9), vox)
    v.add(v.egg((0, 0, 0), (1.02,) * 3))
    v.add(v.worm(np.c_[1.0 * np.cos(L(0, 6.2832, 40)), 1.0 * np.sin(L(0, 6.2832, 40)), 0 * L(0, 1, 40)], .09), .04)
    g = (1 + 5 ** .5) / 2
    for a in ((0, 1, g), (1, g, 0), (g, 0, 1)):
        for s in range(4):
            q = np.array([a[0] * (1 if s & 1 else -1) if a[0] else 0, a[1] * (1 if (s & 1 if not a[0] else s & 2) else -1) if a[1] else 0, a[2] * (1 if s & 2 else -1) if a[2] else 0], float)
            if a[0] and a[2]:
                q = np.array([a[0] * (1 if s & 1 else -1), 0, a[2] * (1 if s & 2 else -1)], float)
            q /= np.linalg.norm(q)
            v.add(v.worm([q * .92, q * 1.62], [.25, .015]), .07)
    v.add(v.rodx(0, 1.12, .30, -.11, .11, .04), .04).cut(v.rodx(0, 1.18, .15, -1, 1), .03)
    return v.mesh()


def mace_chain():
    return chain([(0, 0, 1.12), (0, 0, 3.6)], .66, .09)


def storm_tube(long=5.2, r=.80):
    """The plasma gun's heart: a glass tube with hoops of black steel over the top half, clipped to a tray (tube_glass)."""
    v = Vol((-.1, long + .1), (-r - .45, r + .45), (-r - .55, r + .35), .034)
    v.add(v.box((0, long), (-r - .30, r + .30), (-r - .45, -r * .30), .08)).cut(v.rodx(0, 0, r + .03, -1, long + 1), r=.03)
    for k, x in enumerate(L(.45, long - .45, 5)):
        v.add(v.meet(ringx(v, x, r + .14, .16), np.broadcast_to(v.Z + r * .6, v.F.shape)))
    for x in (0, long):
        a, e = (0, .28) if x == 0 else (long - .28, long)
        v.add(v.rodx(0, 0, r + .22, a, e, .06))
    v.cut(v.rodx(0, 0, r + .03, .24, long - .24), r=.02).cut(v.rodx(0, 0, r * .72, -1, long + 1), r=.04)
    for y in (1, -1):
        for x in L(.7, long - .7, 7):
            v.cut(v.box((x - .09, x + .09), *(((r + .22, 9),) if y > 0 else ((-9, -r - .22),)), (-r * .30 - .55, -r * .30 - .15)), r=.02)
    return v.mesh()


def tube_glass(long=5.2, r=.80):
    v = Vol((0, long), (-r - .05, r + .05), (-r - .05, r + .05), .04)
    v.add(v.rodx(0, 0, r, .12, long - .12, .10))
    return v.mesh()


# ================================================================ on a gun
def silencer(long=13.0):
    """The can its pistol wears (P1SI): a stepped collar, a long plain body, a grooved mouth. The bore goes right through."""
    v = Vol((-.1, long + .1), (-1.75, 1.75), (-1.75, 1.75), .05)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [0, .9, 1.0, 2.0, 2.4, 11.0, 11.2, 11.5, 11.7, long], [1.02, 1.02, 1.24, 1.24, 1.56, 1.56, 1.40, 1.40, 1.56, 1.46]), 0, long, .08))
    knurl(v, 2.7, 4.3, 1.56, n=26, deep=.045)
    for k in range(8):
        a = 2 * math.pi * k / 8
        v.cut(v.capsule((11.95, 1.60 * math.cos(a), 1.60 * math.sin(a)), (long + 1, 1.55 * math.cos(a), 1.55 * math.sin(a)), .15), r=.04)
    for x in (5.0, 10.4):
        v.cut(v.meet(v.rodx(0, 0, 9, x - .06, x + .06), np.broadcast_to(np.hypot(v.Y, v.Z) - 1.50, v.F.shape)), r=.02)
    v.cut(v.rodx(0, 0, .56, -1, long + 1), r=.05).cut(v.rodx(0, 0, .95, long - .5, long + 1), r=.06)
    return v.mesh()


def gauss_scope():
    """The long gun's scope, from its fans: a low hood, a round vent each side, the glass set back in a square mouth. You look through it."""
    long = 9.0
    v = Vol((-long / 2 - .1, long / 2 + .1), (-1.95, 1.95), (-.1, 4.15), .055)
    c = 2.45
    P = [(-4.4, 1.35), (-3.9, 3.35), (-2.6, 3.85), (2.2, 3.85), (4.4, 3.45), (4.0, 1.30), (2.0, 1.05), (-3.0, 1.05)]
    v.add(v.plate(P, 1.35, r=.22))
    v.add(v.plate([(-2.4, 0), (2.4, 0), (2.0, 1.25), (-2.0, 1.25)], .82, r=.08), r=.10)
    v.cut(v.box((-9, 9), (-.98, .98), (c - .82, c + .82), .15), r=.08)
    for s in (1, -1):                                                 # the fans
        v.add(v.rody(-.2, c, 1.12, *((1.25, 1.62) if s > 0 else (-1.62, -1.25)), .06))
        v.cut(v.rody(-.2, c, .95, *((1.44, 9) if s > 0 else (-9, -1.44))), r=.04)
        for k in range(9):
            a = 2 * math.pi * k / 9
            f = lambda r, d: (-.2 + r * math.cos(a + d), c + r * math.sin(a + d))
            v.add(v.plate([f(.24, 0), f(.90, .35), f(.92, .60), f(.24, .45)], .06, r=.02, y=s * 1.50))
        v.add(v.rody(-.2, c, .24, *((1.3, 1.64) if s > 0 else (-1.64, -1.3)), .04))
        v.cut(v.capsule((2.2, s * 1.42, 3.0), (3.6, s * 1.42, 2.85), .11), r=.03).cut(v.capsule((2.2, s * 1.42, 2.5), (3.6, s * 1.42, 2.4), .11), r=.03)
    for x in (-1.6, 1.6):
        v.cut(v.box((x - .22, x + .22), (-9, 9), (-9, .30)), r=.04)
    return v.mesh()


def scope_glass():
    """Only the lit edge of the lenses: a pane here would be a wall in front of the eye. (An Attachment's glass= is the real one.)"""
    out = []
    for x in (-3.55, 3.45):
        v = Vol((x - .15, x + .15), (-1.1, 1.1), (1.5, 3.4), .05)
        v.add(v.box((x - .06, x + .06), (-1.0, 1.0), (1.62, 3.28), .03)).cut(v.box((-99, 99), (-.80, .80), (1.80, 3.10), .10))
        out.append(v.mesh())
    return join(out)


def rocket_guide():
    """The box on the side of the launcher (RLTL): a slanted hood round a green screen that faces you, a tube with the beam in it in front."""
    v = Vol((-3.4, 4.7), (-.1, 3.3), (-1.75, 1.75), .05)
    v.add(v.box((-1.7, 2.0), (0, .60), (-.75, .75), .10))                                             # its foot
    v.add(v.box((-2.6, 1.6), (.45, 2.95), (-1.35, 1.35), .20), r=.10)
    v.cut(np.broadcast_to(np.minimum(-2.15 - v.X - .42 * v.Z, 9), v.F.shape))                              # its face leans back
    v.cut(v.box((-9, -1.55), (.75, 2.65), (-1.02, 1.02), .10), r=.05)
    v.add(v.rodx(2.0, .55, .60, 1.2, 4.4, .08), r=.10).cut(v.rodx(2.0, .55, .38, 2.6, 9), r=.04)
    v.add(v.rodx(2.0, -.62, .36, 1.2, 2.8, .06), r=.06).cut(v.rodx(2.0, -.62, .20, 2.0, 9), r=.03)
    for x in (3.0, 3.5, 4.0):
        v.cut(v.meet(v.rodx(2.0, .55, 9, x - .09, x + .09), np.broadcast_to(np.hypot(v.Y - 2.0, v.Z - .55) - .52, v.F.shape)), r=.02)
    for z in L(-.8, .8, 5):
        v.cut(v.box((-.9, 1.0), (2.80, 9), (z - .09, z + .09)), r=.03)
    return v.mesh()


def guide_screen():
    v = Vol((-1.95, -1.35), (.65, 2.75), (-1.15, 1.15), .035)
    v.add(v.box((-1.72, -1.45), (.72, 2.68), (-1.05, 1.05), .03))
    draw = [v.capsule((-1.74, 1.7, -.10), (-1.74, 1.7, .55), .10)]                                    # what it is about to send
    for s in (1, -1):
        draw += [v.capsule((-1.74, 1.7 + s * .28, -.05), (-1.74, 1.7 + s * .28, .35), .045), v.capsule((-1.74, 1.7 + s * .28, .35), (-1.74, 1.7, .82), .045), v.capsule((-1.74, 1.7 + s * .28, -.05), (-1.74, 1.7 + s * .52, -.45), .045)]
    for s in draw:
        v.add(s)
    return v.mesh()


def guide_beam():
    return ball((2.95, 2.0, .55), .33)


def under_saw():
    """The saw, folded up to go under a barrel."""
    v = Vol((-3.6, 2.4), (-1.35, 1.35), (-2.9, .1), .05)
    v.add(v.box((-3.2, 1.6), (-.62, .62), (-.95, 0), .10)).add(v.box((-3.4, 1.9), (-1.02, 1.02), (-2.75, -.75), .16), r=.10)
    for x in L(-2.8, .2, 7):
        v.cut(v.box((x - .11, x + .11), (-2, -.86), (-2.35, -1.25)), r=.03).cut(v.box((x - .11, x + .11), (.86, 2), (-2.35, -1.25)), r=.03)
    for x in (-2.6, 1.0):
        v.add(v.rody(x, -.48, .22, -.80, .80, .05))
    return v.mesh()


def under_bars():
    return join([at(saw_bar(9.5, 1.9, .16, .045, 11), (1.2, y, -1.75)) for y in (.62, -.62)])


def mine_thrower():
    """A short fat mortar for the four-armed mines: they sit folded in its mouth."""
    v = Vol((-4.6, 4.3), (-1.95, 1.95), (-4.3, .1), .055)
    c = -2.25
    v.add(v.rodx(0, c, lambda x: np.interp(x, [-4.4, -3.9, -1.5, -1.3, 3.4, 3.5, 4.1], [1.10, 1.35, 1.35, 1.62, 1.62, 1.82, 1.82]), -4.4, 4.1, .10))
    for k in range(6):
        a = math.pi * (k + .5) / 3
        v.cut(v.capsule((-.4, 1.72 * math.cos(a), c + 1.72 * math.sin(a)), (2.4, 1.72 * math.cos(a), c + 1.72 * math.sin(a)), .24), r=.04)
    for x in (-3.4, -3.0, -2.6):
        v.cut(v.meet(v.rodx(0, c, 9, x - .08, x + .08), np.broadcast_to(np.hypot(v.Y, v.Z - c) - 1.26, v.F.shape)), r=.02)
    v.add(v.box((-3.3, 2.6), (-.62, .62), (-1.2, 0), .10), r=.10)
    v.cut(v.rodx(0, c, 1.38, -1.0, 9), r=.06)
    v.add(v.box((-3.9, -3.5), (1.2, 1.75), (c - .25, c + .25), .06))
    return v.mesh()


def loaded_mine():
    return at(mine(.036), (3.75, 0, -2.25), turn=(0, 0, 90), scale=.62)


def loaded_button():
    return at(mine_button(), (3.75, 0, -2.25), turn=(0, 0, 90), scale=.62)


def hung_key():
    return at(horned_key(.03), (0, 0, -4.35), turn=(0, 0, 180))


def key_chain():
    return join([chain([(0, 0, 0), (0, 0, -2.5)], .60, .075), at(tube([(.34 * math.sin(a), 0, .34 * math.cos(a)) for a in L(0, 2 * math.pi, 40, endpoint=False)], .065, 10, close=True), (0, 0, -2.75))])


def side_idol():
    """The idol on a bolted block, looking out to the left."""
    return at(idol(.034), (0, .95, 0), turn=(0, 0, 180))


def side_idol_eyes():
    return at(idol_eyes(), (0, .95, 0), turn=(0, 0, 180))


def side_block():
    v = Vol((-1.3, 1.3), (-.1, 1.0), (-1.0, 1.0), .04)
    v.add(v.box((-1.1, 1.1), (0, .55), (-.8, .8), .10)).add(v.rody(0, 0, .55, .4, .9, .05), r=.08)
    for x in (-.85, .85):
        for z in (-.55, .55):
            v.add(v.rody(x, z, .14, .4, .64, .04))
    return v.mesh()


# name: (its solid, its material on the sheet, blood on it 0..1: this mod has no bloodied(), so 0)
SHEET = dict(wall_face=(wall_face, 'face_bronze', 0), backbone=(backbone, 'rib_bronze', 0), horned_key=(horned_key, 'key_blue', 0), idol=(idol, 'rib_bronze', 0), ribcage=((lambda: at(ribcage(), turn=(0, 0, 0))), 'face_bronze', 0), heart_claw=(heart_claw, 'violet_steel', 0),
             bone_torch=(bone_torch, 'face_bronze', 0), cage_lamp=(cage_lamp, 'drab_plate', 0), mace=(mace, 'violet_steel', 0), port_boss=(port_boss, 'lilac_plate', 0), lamp_strip=(lamp_strip, 'lilac_plate', 0), mine=(mine, 'violet_steel', 0),
             clamp_pipe=(clamp_pipe, 'drab_plate', 0), twin_shroud=((lambda: at(twin_shroud(), turn=(24, 0, -46))), 'lilac_plate', 0), twin_saw=((lambda: at(twin_saw(), turn=(22, 0, -18))), 'lilac_plate', 0), storm_tube=((lambda: at(storm_tube(), turn=(22, 0, 0))), 'violet_steel', 0))
WITH = dict(wall_face=[('wall_eyes', wall_eyes, 'track_red')], idol=[('idol_eyes', idol_eyes, 'lamp_amber')], ribcage=[('cage_core', cage_core, 'flayed')], heart_claw=[('claw_heart', claw_heart, 'flayed')], bone_torch=[('torch_fire', torch_fire, 'lamp_amber')], cage_lamp=[('lamp_bulb', lamp_bulb, 'lamp_amber')],
            mace=[('mace_chain', mace_chain, 'orange_rust')], port_boss=[('port_lights', port_lights, 'track_blue')], lamp_strip=[('strip_lights', strip_lights, 'track_red')], mine=[('mine_button', mine_button, 'track_red')], twin_shroud=[('twin_bores', lambda: at(twin_bores(), turn=(24, 0, -46)), 'violet_steel')],
            storm_tube=[('tube_glass', lambda: at(tube_glass(), turn=(22, 0, 0)), 'storm_glass')])

ATTACH = dict(
    can=dict(tag='Marine Silencer', place='muzzle', size=1, does=dict(quiet=.85, long=13.0, spread=.9), parts=[('can', silencer, 'violet_steel', 0)]),
    scope=dict(tag='Gauss Scope', place='top', size=2, does=dict(sight=(0, 0, 2.45)), parts=[('hood', gauss_scope, 'violet_steel', 0), ('glass', scope_glass, 'storm_glass', 0)]),
    guide=dict(tag='Rocket Guide', place='side', size=2, does=dict(laser=1, spread=.8), parts=[('box', rocket_guide, 'drab_plate', 0), ('screen', guide_screen, 'track_green', 0), ('beam', guide_beam, 'track_green', 0)]),
    saw=dict(tag='Twin Saw Bayonet', place='under', size=3, does=dict(blade=60), parts=[('box', under_saw, 'orange_rust', 0), ('bars', under_bars, 'lilac_plate', 0)]),
    mines=dict(tag='Mine Thrower', place='under', size=2, does=dict(fires='64ThrownActiveProxMine', ammo='64MineAmmo', use=1, wait=35), parts=[('tube', mine_thrower, 'drab_plate', 0), ('mine', loaded_mine, 'violet_steel', 0), ('button', loaded_button, 'track_red', 0)]),
    idol=dict(tag='Demon Idol', place='side', size=1, does=dict(hurt=1.25), parts=[('idol', side_idol, 'rib_bronze', 0), ('eyes', side_idol_eyes, 'lamp_amber', 0), ('block', side_block, 'orange_rust', 0)]),
    key=dict(tag='Blue Skull Key', place='charm', size=1, does={}, parts=[('key', hung_key, 'key_blue', 0), ('chain', key_chain, 'violet_steel', 0)]))
