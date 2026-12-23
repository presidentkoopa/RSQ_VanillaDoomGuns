"""Paranoidiac's own fittings: what is screwed to the walls of a laboratory, and what came in through the hole it made. In cm, facing -y, up +z, middle at 0; long ones along +x.

    from forge2.forged.mods.paranoidiac import parts as P
ATTACH: what this mod puts on a gun, each standing as forge2/mounts.py says its place stands."""
import math

import numpy as np

from ...kit.bin import at, chain, knurl, tube
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay

C3 = lambda *P: spline(np.asarray(P, float), 7)
L = np.linspace
cs = lambda a: (math.cos(a), math.sin(a))


def ball(c, r, n=24, flat=1.0):
    t = L(0, math.pi, n)
    v, f, b = turned([(-r * math.cos(a), r * math.sin(a)) for a in t], n=n * 2)
    return (v * (1, flat, 1) + np.asarray(c, float)).astype(np.float32), f, b


def ring(c, R, r, axis='y', n=50):
    t = L(0, 2 * math.pi, n, endpoint=False)
    P = {'y': np.c_[R * np.cos(t), 0 * t, R * np.sin(t)], 'x': np.c_[0 * t, R * np.cos(t), R * np.sin(t)], 'z': np.c_[R * np.cos(t), R * np.sin(t), 0 * t]}[axis]
    return tube(P + np.asarray(c, float), r, 12, close=True)


def upright(v, prof, r=.05):
    """A turned body standing up: prof [(z, radius)]."""
    p = np.array(prof, float)
    rr = np.interp(v.z, p[:, 0], p[:, 1]).astype(np.float32)[None, None]
    return v.meet(np.broadcast_to(rr - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(np.minimum(v.Z - p[0, 0], p[-1, 0] - v.Z), v.F.shape), r)


# ================================================================ off its walls
def charge_cell(vox=.032):
    """A charge for the suit: eight sides in a steel frame, a carrying loop, bumpers top and bottom (cell_light in the windows)."""
    v = Vol((-1.5, 1.5), (-1.5, 1.5), (-2.1, 2.35), vox)
    d8 = np.max([v.X * math.cos(math.pi * k / 4 + math.pi / 8) + v.Y * math.sin(math.pi * k / 4 + math.pi / 8) for k in range(8)], 0)
    bar = lambda r, a, e, o=.07: v.meet(np.broadcast_to(r - d8, v.F.shape), np.broadcast_to(np.minimum(v.Z - a, e - v.Z), v.F.shape), o)
    v.add(bar(1.12, -1.75, 1.35)).add(bar(1.30, -1.85, -1.12)).add(bar(1.30, 1.0, 1.40)).add(bar(.86, 1.30, 1.72))
    v.cut(bar(.98, -1.0, .92, .02))
    for k in range(4):                                                 # windows on four faces, ribs between
        c, s = cs(math.pi / 2 * k + math.pi / 8 + math.pi / 8)
        u = v.X * c + v.Y * s
        w = np.maximum(np.abs(-v.X * s + v.Y * c) - .33, 0)
        v.cut(np.broadcast_to(np.minimum(np.minimum(.02 - w, u - .5), np.minimum(v.Z + .98, .86 - v.Z)), v.F.shape), .03)
    for k in range(8):
        c, s = cs(math.pi / 4 * k + math.pi / 8)
        v.add(v.rodx(0, 0, .001, 0, .01))
        v.cut(v.capsule((1.33 * c, 1.33 * s, -1.70), (1.33 * c, 1.33 * s, -1.28), .07), r=.02)
    return join([v.mesh(), tube(C3((-.72, 0, 1.6), (-.74, 0, 2.05), (-.45, 0, 2.24), (.45, 0, 2.24), (.74, 0, 2.05), (.72, 0, 1.6)), .115, 14)])


def cell_light():
    return turned([(-1.0, 0), (-1.0, .90), (.92, .90), (.92, 0)], axis='z', n=48)


def valve_wheel(vox=.030):
    """A red hand wheel on a flanged neck (wheel_neck)."""
    out = [ring((0, -.75, 0), 1.75, .20)]
    for k in range(5):
        c, s = cs(2 * math.pi * k / 5 + math.pi / 2)
        out.append(tube(C3((.30 * c, -.95, .30 * s), (1.0 * c, -.78, 1.0 * s), (1.72 * c, -.75, 1.72 * s)), [.17] * 7 + [.13] * 8, 12))
        for d in (-.22, 0, .22):                                       # knuckles where a hand goes
            q = 2 * math.pi * (k + .5) / 5 + math.pi / 2 + d
            out.append(ball((1.75 * math.cos(q), -.75, 1.75 * math.sin(q)), .245, 14))
    out.append(turned([(-1.25, 0), (-1.25, .20), (-1.12, .36), (-.72, .40), (-.62, .30), (-.62, 0)], axis='y', n=6))
    return join(out)


def wheel_neck(vox=.032):
    v = Vol((-1.35, 1.35), (-.95, 1.55), (-1.35, 1.35), vox)
    v.add(v.rody(0, 0, .24, -.9, .3, .02)).add(v.rody(0, 0, .52, -.25, .8, .08)).add(v.rody(0, 0, 1.18, .70, 1.0, .05)).add(v.rody(0, 0, 1.18, 1.08, 1.38, .05)).add(v.rody(0, 0, .95, .9, 1.2))
    for k in range(6):
        c, s = cs(2 * math.pi * k / 6)
        v.add(v.rody(.92 * c, .92 * s, .13, .56, 1.5, .03), .02)
    for y in (-.05, .12):
        v.cut(v.meet(np.broadcast_to(np.hypot(v.X, v.Z) - .46, v.F.shape), np.broadcast_to(.035 - np.abs(v.Y - y), v.F.shape)), .01)
    return v.mesh()


def ceiling_claw(vox=.032):
    """The handling arm over the waste pits: three jointed fingers with toothed pads, half shut (claw_rams)."""
    v = Clay((-1.75, 1.75), (-1.75, 1.75), (-2.45, 2.4), vox)
    v.add(upright(v, [(1.55, .42), (2.25, .42)])).add(upright(v, [(.75, .95), (.95, 1.05), (1.35, 1.0), (1.62, .60)], .08))
    v.cut(v.box((-.16, .16), (-9, 9), (1.85, 2.10), .05), .03)
    for k in range(3):
        c, s = cs(2 * math.pi * k / 3 - math.pi / 2 + .35)
        p = lambda r, z, o=0.0: (r * c - o * s, r * s + o * c, z)
        for o in (-.17, .17):
            v.add(v.worm([p(.78, .92, o), p(1.42, -.05, o)], [.15, .17]), .03)
        v.add(v.worm([p(1.42, -.05, -.30), p(1.42, -.05, .30)], .17), .03)
        v.add(v.worm(C3(p(1.42, -.05), p(1.45, -.75), p(1.10, -1.55), p(.42, -2.15)), L(.20, .11, 22)), .05)
        for j in range(4):                                             # teeth on the inside
            q = L(.0, 1, 4)[j]
            r, z = np.interp(q, [0, 1], [1.12, .44]), np.interp(q, [0, 1], [-1.15, -1.98])
            v.add(v.worm([p(r + .10, z), p(r - .16, z + .03)], [.12, .03]), .03)
    return v.mesh()


def claw_rams():
    out = []
    for k in range(3):
        c, s = cs(2 * math.pi * k / 3 - math.pi / 2 + .35)
        a, e = np.array([.38 * c, .38 * s, .85]), np.array([1.30 * c, 1.30 * s, -.72])
        m = a + (e - a) * .52
        out += [tube([a, m], .125, 14), tube([m, e], .070, 12), ball(e, .13, 14)]
    return join(out)


def fan_door(vox=.030):
    """A round pressure door: eight glazed leaves about a wheel (door_glass)."""
    v = Vol((-2.2, 2.2), (-.65, .35), (-2.2, 2.2), vox)
    q = np.hypot(v.X, v.Z)
    v.add(v.rody(0, 0, 2.08, -.20, .26, .06)).cut(v.rody(0, 0, 1.86, -9, -.06), .04)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        f = lambda r, d: (r * math.cos(a + d), r * math.sin(a + d))
        v.add(v.plate([f(1.80, d) for d in L(-.33, .33, 14)] + [f(.98, d) for d in L(.27, -.27, 8)], .17, r=.06, y=-.08))
        v.cut(v.plate([f(1.66, d) for d in L(-.24, .24, 12)] + [f(1.12, d) for d in L(.18, -.18, 6)], .30, r=0, y=-.38), .04)
        c, s = cs(math.pi * k / 4)
        v.add(v.rody(1.97 * c, 1.97 * s, .08, -.27, 0, .025))
    v.add(v.rody(0, 0, .90, -.36, .1, .07)).cut(v.rody(0, 0, .76, -9, -.27), .03).add(v.rody(0, 0, .66, -.44, .1, .06))
    for k in range(5):
        c, s = cs(2 * math.pi * k / 5 + math.pi / 2)
        v.cut(v.rody(.40 * c, .40 * s, .15, -9, -.30), .04)
    v.add(v.rody(0, 0, .18, -.60, 0, .05))
    return v.mesh()


def door_glass():
    out = []
    v = Vol((-1.75, 1.75), (-.17, .02), (-1.75, 1.75), .035)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        f = lambda r, d: (r * math.cos(a + d), r * math.sin(a + d))
        v.add(v.plate([f(1.67, d) for d in L(-.25, .25, 12)] + [f(1.11, d) for d in L(.19, -.19, 6)], .05, r=.02, y=-.10))
    return v.mesh()


def eye_reader(vox=.028):
    """It looks you in the eye before it lets you in: a rubber visor, two lamps, a screen (reader_visor, reader_screen, reader_lamps)."""
    v = Vol((-1.45, 1.45), (-.75, .35), (-2.0, 2.0), vox)
    v.add(v.box((-1.32, 1.32), (-.18, .28), (-1.88, 1.88), .08)).add(v.box((-1.12, 1.12), (-.34, 0), (-1.68, .38), .07), .03)
    v.cut(v.box((-.88, .88), (-9, -.16), (-1.44, .14), .06), .04)
    for x in (-1.12, 1.12):
        for z in (-1.70, 1.70):
            v.add(v.rody(x, z, .10, -.25, 0, .03)).cut(v.box((x - .08, x + .08), (-.4, -.21), (z - .018, z + .018)))
    for x in (-.55, .55):
        v.add(v.rody(x, .72, .21, -.28, 0, .03)).cut(v.rody(x, .72, .15, -9, -.20), .02)
    for z in (-1.3, -1.0, -.7, -.4, -.1):
        v.cut(v.box((1.17, 1.27), (-9, -.12), (z - .05, z + .05)), .015)
    return v.mesh()


def reader_visor(vox=.026):
    v = Clay((-1.2, 1.2), (-.85, 0), (.95, 1.85), vox)
    lens = v.side(spline([(-1.0, 1.40), (-.75, 1.68), (-.30, 1.66), (0, 1.55), (.30, 1.66), (.75, 1.68), (1.0, 1.40), (.72, 1.12), (.25, 1.14), (0, 1.26), (-.25, 1.14), (-.72, 1.12)], 8, closed=True))
    depth = -.62 + .16 * np.abs(v.x[:, None]) ** 2
    v.add(v.meet(np.broadcast_to(lens[:, None, :], v.F.shape), np.broadcast_to(np.minimum(v.Y - np.float32(depth)[:, None, :] * np.ones((1, 1, len(v.z)), np.float32), -.1 - v.Y), v.F.shape), .06))
    v.cut(v.meet(np.broadcast_to(lens[:, None, :] - .11, v.F.shape), np.broadcast_to(-.22 - v.Y, v.F.shape)), .03)
    return v.mesh()


def reader_screen():
    v = Vol((-.95, .95), (-.26, -.10), (-1.5, .2), .03)
    v.add(v.box((-.87, .87), (-.20, -.14), (-1.43, .13), .02))
    t = L(0, 2 * math.pi, 40)
    for r in (.62, .40, .19):                                          # what it saw last
        for a, e in zip(t, t[1:]):
            v.add(v.capsule((r * math.cos(a), -.205, -.65 + r * math.sin(a)), (r * math.cos(e), -.205, -.65 + r * math.sin(e)), .032))
    return v.mesh()


def reader_lamps():
    return join([ball((x, -.21, .72), .145, 16, .6) for x in (-.55, .55)])


def alarm(vox=.028):
    """The button you were told about: a fat red dome in a collar, under a cage somebody has bent up out of the way (alarm_dome, alarm_cage)."""
    v = Vol((-1.65, 1.65), (-.65, .35), (-1.65, 1.65), vox)
    v.add(v.box((-1.5, 1.5), (-.12, .28), (-1.5, 1.5), .08)).add(v.rody(0, -.10, 1.12, -.42, 0, .07), .04).cut(v.rody(0, -.10, .92, -9, -.18), .04)
    for x in (-1.22, 1.22):
        for z in (-1.22, 1.22):
            v.add(v.rody(x, z, .12, -.20, 0, .03)).cut(v.box((x - .10, x + .10), (-.4, -.16), (z - .02, z + .02)))
    for x in (-.55, .55):
        v.add(v.box((x - .16, x + .16), (-.30, 0), (1.12, 1.42), .05), .02)
    return v.mesh()


def alarm_dome():
    v, f, b = turned([(-.62, 0), (-.61, .22), (-.54, .52), (-.40, .74), (-.24, .82), (-.10, .82), (-.10, 0)], axis='y', n=60)
    return v + np.array((0, 0, -.10), np.float32), f, b


def alarm_cage():
    out = [tube([(-.85, -.22, 1.27), (.85, -.22, 1.27)], .075, 10)]
    for x in (-.72, -.24, .24, .72):
        out.append(tube(C3((x, -.22, 1.27), (x * 1.02, -.75, 1.55), (x * 1.0, -1.15, 2.05), (x * .82, -1.10, 2.62)), .055, 10))
    for q in (.42, .80):
        p = C3((0, -.22, 1.27), (0, -.75, 1.55), (0, -1.15, 2.05), (0, -1.10, 2.62))[int(q * 21)]
        out.append(tube([(-.76, p[1], p[2]), (.76, p[1], p[2])], .05, 10))
    return join(out)


def armored_hose(long=5.6, r=.62):
    """Steel-ribbed cable along x with a brass collar clamped round it; hollow, so a gun's own pipe can run in it (hose_collar)."""
    n = 15
    s = long / n
    P = [(-long / 2, r * .62)]
    for k in range(n):
        x = -long / 2 + k * s
        P += [(x + s * .08, r * .84), (x + s * .24, r), (x + s * .62, r), (x + s * .80, r * .84)]
    P += [(long / 2, r * .62), (-long / 2, r * .62)]
    return turned(P, n=56)


def hose_collar(r=.62, vox=.028):
    v = Vol((-.95, .95), (-1.05, 1.05), (-1.05, 1.25), vox)
    v.add(v.rodx(0, 0, r + .24, -.80, .80, .06)).add(v.box((-.62, .62), (-.24, .24), (.6, 1.12), .05), .04).cut(v.rodx(0, 0, r + .01, -9, 9)).cut(v.box((-9, 9), (-.035, .035), (.4, 9)))
    for x in (-.55, 0, .55):
        v.cut(v.meet(np.broadcast_to(np.hypot(v.Y, v.Z) - r - .16, v.F.shape), np.broadcast_to(np.minimum(.07 - np.abs(v.X - np.float32(x)), .55 - v.Z), v.F.shape)), .02)
    for x in (-.34, .34):
        v.add(v.rody(x, .93, .10, -.40, .40, .03))
    return v.mesh()


def twin_tanks(vox=.034):
    """Two bottles strapped side by side, valves down (tank_straps)."""
    out = []
    for x, z in ((-.68, 0), (.68, .22)):
        out.append(at(turned([(-2.35, 0), (-2.35, .42), (-2.20, .46), (-2.10, .46), (-2.05, .20), (-1.55, .18), (-1.45, .34), (-1.20, .56), (-1.0, .62), (1.35, .62), (1.62, .56), (1.88, .34), (1.98, .10), (1.98, 0)], axis='z', n=52), (x, 0, z)))
    return join(out)


def tank_straps(vox=.032):
    v = Vol((-1.75, 1.75), (-.95, 1.0), (-1.1, 1.5), vox)
    for z0 in (-.62, .92):
        g = np.minimum(np.minimum(v.Z - z0 + .15, z0 + .15 - v.Z), 9)
        o = np.maximum(.74 - np.hypot(v.X + .68, v.Y), .74 - np.hypot(v.X - .68, v.Y))
        i = np.maximum(.615 - np.hypot(v.X + .68, v.Y), .615 - np.hypot(v.X - .68, v.Y))
        v.add(v.meet(np.broadcast_to(np.minimum(o, -i), v.F.shape), np.broadcast_to(g, v.F.shape), .03))
        v.add(v.box((-.16, .16), (-.85, -.40), (z0 - .15, z0 + .15), .04), .02).add(v.box((-1.6, 1.6), (.62, .82), (z0 - .15, z0 + .15), .03), .02)
        v.add(v.meet(np.broadcast_to(.11 - np.hypot(v.X, v.Z - np.float32(z0)), v.F.shape), np.broadcast_to(np.minimum(v.Y + .95, -.5 - v.Y), v.F.shape), .02))
    return v.mesh()


def bulkhead(vox=.030):
    """A lamp for a wet corridor: a cast ring, a fat lens, two bars across it (bulkhead_lens)."""
    v = Vol((-1.75, 1.75), (-1.15, .40), (-1.75, 1.75), vox)
    v.add(v.box((-1.6, 1.6), (.0, .34), (-1.6, 1.6), .12)).add(v.rody(0, 0, 1.45, -.36, .1, .10), .06).cut(v.rody(0, 0, 1.18, -9, -.05), .06)
    for a in (0, math.pi / 2):
        c, s = cs(a + math.pi / 4)
        P = [(1.33 * c * q, -.30 - .74 * math.sqrt(max(0, 1 - q * q)), 1.33 * s * q) for q in L(-1, 1, 24)]
        for p, q in zip(P, P[1:]):
            v.add(v.capsule(p, q, .085), .02)
    for k in range(8):
        c, s = cs(2 * math.pi * k / 8 + math.pi / 8)
        v.add(v.rody(1.315 * c, 1.315 * s, .09, -.44, 0, .03))
    return v.mesh()


def bulkhead_lens():
    return turned([(-.82, 0), (-.80, .28), (-.70, .62), (-.52, .92), (-.30, 1.10), (-.06, 1.15), (-.06, 0)], axis='y', n=56)


def fuel_can(vox=.032):
    """Pressed steel, a cross stamped in its side, three handles, a cap on a chain."""
    v = Vol((-1.65, 1.75), (-.85, .85), (-2.1, 2.3), vox)
    v.add(v.box((-1.45, 1.45), (-.62, .62), (-1.95, 1.45), .20))
    v.add(v.plate([(-1.45, 1.2), (1.45, 1.2), (1.30, 1.72), (.95, 1.78), (-1.1, 1.62)], .58, r=.12), .05)
    v.add(v.box((-9, 9), (-.05, .05), (-9, 9)) * 0 - 9)
    for s in (1, -1):
        for P in (((-.95, -1.45), (.95, 1.0)), ((-.95, 1.0), (.95, -1.45))):
            v.cut(v.capsule((P[0][0], s * .66, P[0][1]), (P[1][0], s * .66, P[1][1]), .115), .05)
        f = v.box((-1.18, 1.18), *(((.0, 9),) if s > 0 else ((-9, .0),)), (-1.70, 1.24))
        rim = v.box((-1.04, 1.04), *(((.0, 9),) if s > 0 else ((-9, .0),)), (-1.56, 1.10))
        v.cut(v.meet(v.meet(f, -rim), np.broadcast_to(s * v.Y - .585, v.F.shape)), .02)
    for y in (-.36, 0, .36):
        P = [(-.95, y, 1.55), (-.86, y, 2.06), (.42, y, 2.10), (.52, y, 1.65)]
        for a, e in zip(P, P[1:]):
            v.add(v.capsule(a, e, .105), .03)
    v.add(v.capsule((1.02, 0, 1.55), (1.30, 0, 2.0), .30), .06).add(v.capsule((1.24, 0, 1.90), (1.38, 0, 2.12), .36), .02)
    return v.mesh()


def wall_phone(vox=.030):
    """The handset nobody answers (phone_cord)."""
    v = Clay((-2.4, 2.4), (-1.0, .75), (-.95, .95), vox)
    v.add(v.worm(C3((-1.55, .12, 0), (-.8, -.28, 0), (.8, -.28, 0), (1.55, .12, 0)), [.34] * 22))
    v.F = v.meet(v.F, np.broadcast_to(.40 - np.abs(v.Z), v.F.shape), .10).astype(np.float32)
    for s in (1, -1):
        v.add(v.rody(s * 1.62, 0, .66, -.10, .45, .14), .12)
        v.cut(v.rody(s * 1.62, 0, .50, .36, 9), .05)
        for k in range(7):
            c, q = (0, 0) if k == 0 else (.27 * math.cos(k * math.pi / 3), .27 * math.sin(k * math.pi / 3))
            v.cut(v.rody(s * 1.62 + c, q, .055, .2, 9), .01)
    v.cut(v.worm([(-.7, -.63, .22), (.7, -.63, .22)], .035), .02).cut(v.worm([(-.7, -.63, -.22), (.7, -.63, -.22)], .035), .02)
    return v.mesh()


# ================================================================ from the other side
def bone_sleeve(long=5.2, r=1.12, vox=.034, seed=5):
    """Bone with more hole than bone, bent round a bar: a grip, a shroud. The holes go through; so does the bore. Along x."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    v = Vol((-long / 2 - .3, long / 2 + .3), (-r - .45, r + .45), (-r - .45, r + .45), vox)
    P = []
    for _ in range(5000):                                              # points on the drum, none too near another
        a, x = rng.uniform(0, 2 * math.pi), rng.uniform(-long / 2 - .3, long / 2 + .3)
        q = np.array([x * .74, r * math.cos(a), r * math.sin(a)])
        if all(np.linalg.norm(q - p) > .58 for p in P):
            P.append(q)
    X, Y, Z = np.broadcast_arrays(v.X, v.Y, v.Z)
    rho = np.maximum(np.hypot(Y, Z), .05)
    near = np.abs(rho - r) < .42
    d = np.full(v.F.shape, -9, np.float32)
    Q = np.c_[X[near] * .74, Y[near] * r / rho[near], Z[near] * r / rho[near]]
    e = cKDTree(np.array(P)).query(Q, k=2)[0]
    web = .145 - (e[:, 1] - e[:, 0]) * .5                              # how far inside a strut
    off = np.abs(rho[near] - r)
    d[near] = np.where(web > -.2, .24 - np.hypot(np.maximum(.20 - web, 0) * 1.05, off), -.3)
    v.add(np.where(np.abs(X) < long / 2 + .1, d, -9).astype(np.float32))
    v.F = np.clip(v.F, -.5, .5)
    from scipy import ndimage as nd
    v.F = nd.gaussian_filter(v.F, 1.0).astype(np.float32)
    for x in (-long / 2, long / 2):
        q = np.hypot(np.hypot(v.Y, v.Z) - r, v.X - np.float32(x))
        v.add(np.broadcast_to(.24 - q, v.F.shape), .12)
    return v.mesh()


def sinew_wrap(long=5.4, r=.80, vox=.034):
    """A cartilage bar with a cord grown along the top, fingers off it all the way down, shut round underneath. Hollow. Along x."""
    v = Clay((-long / 2 - .4, long / 2 + .4), (-1.35, 1.35), (-1.25, 1.75), vox)
    prof = r * .90 + .07 * np.cos(v.x * 2 * math.pi / .60)
    v.add(v.meet(np.broadcast_to(np.float32(prof)[:, None, None] - np.hypot(v.Y, v.Z), v.F.shape), np.broadcast_to(long / 2 - np.abs(v.X), v.F.shape), .06))
    v.add(v.worm(C3((-long / 2, .05, r + .10), (-long / 4, -.08, r + .22), (0, .08, r + .16), (long / 4, -.06, r + .22), (long / 2, .04, r + .10)), L(.24, .24, 29)), .06)
    n = 9
    for k in range(n):
        x = -long / 2 + long * (k + .5) / n
        for s in (1, -1):
            t = L(math.pi / 2, -math.pi / 2 * .92, 16)
            R = r + .06
            P = np.c_[x + .10 * np.sin(t * 2 + k), s * R * np.cos(t), R * np.sin(t)]
            v.add(v.worm(P, np.interp(L(0, 1, 16), [0, .25, 1], [.20, .125, .05])), .07)
        v.add(v.egg((x, 0, r + .30), (.17, .16, .12)), .05)
    v.cut(v.rodx(0, 0, r * .55, -9, 9), .04)
    return v.mesh()


def boils(vox=.030):
    """Blisters on a plate, one of them open."""
    rng = np.random.default_rng(3)
    v = Clay((-2.0, 2.0), (-1.35, .35), (-1.65, 1.65), vox)
    v.add(v.box((-1.8, 1.8), (-.05, .28), (-1.45, 1.45), .10))
    B = [(-.55, .30, .72), (.72, .55, .52), (.62, -.62, .66), (-1.18, -.72, .44), (-.35, -.92, .40), (-1.35, .72, .38), (1.42, -.05, .34), (.05, 1.12, .32), (1.38, -1.12, .30), (-.62, 1.20, .22), (1.45, 1.05, .28), (-1.55, .05, .24), (.12, -.10, .26)]
    for x, z, r in B:
        v.add(v.egg((x, -.10, z), (r, r * 1.12, r)), .10)
    x, z, r = B[2]
    v.cut(v.egg((x - .02, -.95, z + .05), (.34, .46, .30)), .05)
    v.add(v.egg((x, -.42, z), (.22, .20, .20)), .05)
    for _ in range(22):
        x, z = rng.uniform(-1.7, 1.7), rng.uniform(-1.35, 1.35)
        v.add(v.egg((x, -.06, z), (.10, .10, .10)), .05)
    return v.mesh()


def root_knot(vox=.032):
    """Four limbs that met: an X of them, fluted, drawn together into a navel."""
    v = Clay((-2.3, 2.3), (-1.0, .35), (-2.3, 2.3), vox)
    v.add(v.box((-1.9, 1.9), (.05, .28), (-1.9, 1.9), .08))
    for k in range(4):
        a0 = math.pi / 4 + math.pi / 2 * k
        for j in range(5):
            o = (j - 2) * .15
            c, s = cs(a0)
            P = C3((.16 * math.cos(a0 + o * 4), -.62, .16 * math.sin(a0 + o * 4)), (.62 * c - o * 1.3 * s, -.55, .62 * s + o * 1.3 * c), (1.40 * c - o * 1.6 * s, -.26, 1.40 * s + o * 1.6 * c), (2.35 * c - o * 2.9 * s, .10, 2.35 * s + o * 2.9 * c))
            v.add(v.worm(P, np.interp(L(0, 1, 22), [0, .3, .8, 1], [.06, .15, .17, .13])), .05)
        for q in (.9, 1.3, 1.7):
            c, s = cs(a0 + .14 * (1 if k % 2 else -1))
            v.cut(v.egg((q * c, -.50 + .24 * (q - .9), q * s), (.07, .12, .07)), .02)
    v.cut(v.egg((0, -.78, 0), (.17, .42, .17)), .06)
    return v.mesh()


def stinger(vox=.028):
    """The thing its living gun spits: a barbed dart with a face at one end and folded wings (stinger_eyes). Along x, going that way."""
    v = Clay((-2.4, 2.3), (-1.15, 1.15), (-.95, .95), vox)
    v.add(v.worm(C3((1.3, 0, 0), (.5, 0, .08), (-.4, 0, .04), (-1.3, 0, -.10), (-2.25, 0, -.42)), np.interp(L(0, 1, 29), [0, .2, .5, .8, 1], [.40, .56, .46, .26, .02])))
    for x, r in ((.15, .53), (-.25, .49), (-.62, .43), (-.95, .36), (-1.25, .29)):
        v.add(v.meet(np.broadcast_to(.055 - np.abs(np.hypot(v.Y, v.Z - .02) - r - .01), v.F.shape), np.broadcast_to(.09 - np.abs(v.X - np.float32(x)), v.F.shape), .03), .04)
    v.add(v.egg((1.35, 0, .04), (.52, .46, .42)), .12)
    for s in (1, -1):
        v.add(v.worm(C3((1.55, s * .26, -.12), (1.95, s * .36, -.22), (2.18, s * .12, -.34)), L(.14, .02, 15)), .05)      # jaws
        v.cut(v.egg((1.55, s * .38, .14), (.17, .13, .13)), .03)
        for q, z in ((0, .30), (1, .05)):                              # wings
            P = C3((.55, s * .30, .42), (-.2, s * (.72 - .1 * q), .62 - z), (-1.2, s * (.98 - .15 * q), .52 - z), (-1.9 + .3 * q, s * (.80 - .1 * q), .36 - z))
            v.add(v.worm(P, np.interp(L(0, 1, 22), [0, .4, .8, 1], [.08, .13, .12, .02])), .05)
        v.add(v.worm(C3((.3, s * .30, -.38), (-.1, s * .55, -.68), (-.6, s * .42, -.80)), L(.09, .02, 15)), .04)
    v.add(v.worm([(1.0, 0, .40), (.75, 0, .78)], [.11, .015]), .06).cut(v.egg((1.95, 0, -.08), (.22, .13, .08)), .02)
    return v.mesh()


def stinger_eyes():
    return join([ball((1.55, s * .33, .14), .135, 16) for s in (1, -1)])


# ================================================================ on a gun
def bone_brake():
    """The sleeve on a barrel's end, with a throat of its own: gas goes out through the holes, the shot out of the middle."""
    a = at(bone_sleeve(5.2, 1.22, .040, 8), (4.1, 0, 0))
    v = Vol((-.1, 7.2), (-1.35, 1.35), (-1.35, 1.35), .045)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [0, .9, 1.3, 1.6, 6.7], [1.05, 1.05, 1.22, .82, .80]), 0, 6.85, .08)).cut(v.rodx(0, 0, .56, -1, 9), .05)
    return join([a, v.mesh()])


def bow_scope():
    """The crossbow's scope: a fat tube hung low between two rings, drums on it. Open at both ends."""
    v = Vol((-5.6, 5.8), (-1.75, 1.75), (-.1, 4.4), .055)
    z = 2.55
    R = lambda x: np.interp(x, [-5.4, -4.9, -3.6, -3.2, 2.2, 3.0, 5.0, 5.6], [1.16, 1.24, 1.24, .92, .92, 1.36, 1.36, 1.28])
    v.add(v.rodx(0, z, R, -5.4, 5.6, .08))
    for x in (-1.9, 1.5):
        v.add(v.rodx(0, z, 1.16, x - .38, x + .38, .06)).add(v.box((x - .38, x + .38), (-.55, .55), (.3, 1.7), .06), .06)
    v.add(v.box((-2.6, 2.2), (-.75, .75), (0, .50), .08))
    v.add(v.meet(np.broadcast_to(.50 - np.hypot(v.X + .2, v.Y), v.F.shape), np.broadcast_to(np.minimum(v.Z - z, 4.2 - v.Z), v.F.shape), .06)).add(v.meet(np.broadcast_to(.46 - np.hypot(v.X + .2, v.Z - z), v.F.shape), np.broadcast_to(np.minimum(v.Y, 1.62 - v.Y), v.F.shape), .06))
    for k in range(12):
        c, s = cs(2 * math.pi * k / 12)
        v.cut(v.capsule((-.2 + .53 * c, .53 * s, 3.7), (-.2 + .53 * c, .53 * s, 4.3), .06), .01)
    v.cut(v.rodx(0, z, lambda x: R(x) - .22, -9, 9), .05)
    for x in (-2.2, 1.8):
        v.cut(v.box((x - .22, x + .22), (-9, 9), (-9, .20)), .03)
    return v.mesh()


def bow_glass():
    """Only the lit edge of the lenses: a pane here would be a wall in front of the eye. (An Attachment's glass= is the real one.)"""
    return join([turned([(x - .05, r - .17), (x - .05, r), (x + .05, r), (x + .05, r - .17), (x - .05, r - .17)], at=(0, 0, 2.55), n=48) for x, r in ((-4.9, 1.04), (5.0, 1.16))])


def launcher():
    """The rifle's second barrel: a fat short tube, ribbed, its own trigger behind it. A round sits in the mouth."""
    v = Vol((-6.2, 6.6), (-1.75, 1.75), (-4.3, .1), .06)
    z = -2.0
    v.add(v.rodx(0, z, lambda x: np.interp(x, [-3.2, -2.9, 5.6, 5.8, 6.4], [1.30, 1.44, 1.44, 1.60, 1.60]), -3.2, 6.4, .08)).add(v.box((-5.6, 3.6), (-.62, .62), (-1.05, 0), .10), .10)
    for k in range(10):
        c, s = cs(2 * math.pi * k / 10 + .3)
        v.cut(v.capsule((-1.4, 1.52 * c, z + 1.52 * s), (3.4, 1.52 * c, z + 1.52 * s), .13), .03)
    v.add(v.box((-5.8, -2.9), (-.62, .62), (-2.3, -.6), .14), .06)
    for a, e in zip(((-5.4, -2.2), (-5.4, -3.7), (-3.4, -3.7)), ((-5.4, -3.7), (-3.4, -3.7), (-3.4, -2.2))):
        v.add(v.capsule((a[0], 0, a[1]), (e[0], 0, e[1]), .15), .04)
    v.add(v.plate(spline([(-4.2, -2.2), (-4.35, -2.8), (-4.05, -3.35)], 8), .20, r=.05, width=.26))
    v.cut(v.rodx(0, z, 1.18, -1.8, 9), .06)
    return v.mesh()


def launcher_round():
    return at(turned([(.4, 0), (.4, 1.10), (3.6, 1.10), (3.7, 1.02), (4.3, 1.0), (4.9, .78), (5.3, .45), (5.45, 0)], n=48), (0, 0, -2.0))


def side_lamp():
    """The corridor lamp on a clamp, turned to look ahead."""
    v = Vol((-1.9, 1.3), (-.1, 3.7), (-1.5, 1.5), .05)
    v.add(v.box((-1.3, 1.0), (0, .55), (-.9, .9), .10)).add(v.box((-1.0, .5), (.4, 1.3), (-.45, .45), .10), .06).add(v.rodx(2.15, 0, 1.20, -1.5, .5, .25), .08)
    for x in (-1.1, -.75, -.4):
        v.cut(v.meet(np.broadcast_to(np.hypot(v.Y - 2.15, v.Z) - 1.04, v.F.shape), np.broadcast_to(np.minimum(.09 - np.abs(v.X - np.float32(x)), v.Y - 1.1), v.F.shape)), .02)
    return v.mesh()


def _lamp(p):
    return at(p, (.62, 2.15, 0), turn=(0, 0, 90), scale=.86)


def lamp_ring():
    """The cast ring by itself, round, for the lamp's front."""
    v = Vol((-1.6, 1.6), (-1.15, .15), (-1.6, 1.6), .036)
    v.add(v.rody(0, 0, 1.45, -.36, .10, .10)).cut(v.rody(0, 0, 1.18, -9, -.05), .06)
    for a in (math.pi / 4, 3 * math.pi / 4):
        c, s = cs(a)
        P = [(1.33 * c * q, -.30 - .74 * math.sqrt(max(0, 1 - q * q)), 1.33 * s * q) for q in L(-1, 1, 24)]
        for p, q in zip(P, P[1:]):
            v.add(v.capsule(p, q, .085), .02)
    for k in range(8):
        c, s = cs(2 * math.pi * k / 8 + math.pi / 8)
        v.add(v.rody(1.315 * c, 1.315 * s, .09, -.44, 0, .03))
    return v.mesh()


def pry():
    """A pry bar for a bayonet: eight sides, a flat split end that hooks down. It opens doors as well."""
    v = Vol((-2.6, 13.2), (-1.0, 1.0), (-3.4, -.2), .055)
    z = -1.45
    d8 = np.max([v.Y * math.sin(math.pi * k / 4) + (v.Z - z) * math.cos(math.pi * k / 4) for k in range(8)], 0)
    v.add(v.meet(np.broadcast_to(.36 - d8, v.F.shape), np.broadcast_to(np.minimum(v.X + 2.3, 9.6 - v.X), v.F.shape), .06))
    P = spline([(9.2, z), (10.4, z + .05), (11.6, z - .35), (12.9, z - 1.25)], 10)
    n = len(P)
    for (a, e, t0) in zip(P, P[1:], L(0, 1, n - 1)):                   # it widens as it thins
        h, w = .34 - .27 * t0, .36 + .42 * t0
        for y in L(-1, 1, 7):
            v.add(v.capsule((a[0], y * (w - h), a[1]), (e[0], y * (w - h), e[1]), h))
    v.cut(v.plate([(11.6, z - 3), (13.3, z - 3), (13.3, z + 1), (11.6, z + 1)], np.broadcast_to(np.clip((v.x[:, None] - 11.7) * .17, 0, .3).astype(np.float32), (len(v.x), len(v.z))), r=.0), .02)
    return v.mesh()


def pry_clamp():
    v = Vol((-1.9, 5.4), (-.95, .95), (-2.4, .1), .05)
    v.add(v.box((-1.6, 5.0), (-.62, .62), (-.62, 0), .10))
    for x in (-.6, 3.9):
        v.add(v.rodx(0, -1.45, .74, x - .55, x + .55, .08)).add(v.box((x - .5, x + .5), (-.45, .45), (-1.2, -.3), .06), .05).add(v.rody(x, -.88, .16, -.85, .85, .04))
    v.cut(v.rodx(0, -1.45, .37, -9, 9), .02)
    return v.mesh()


def laser_box():
    """The hand cannon's laser, off its slide: a squared pod on a side plate, two adjusting screws, a hooded eye (laser_eye)."""
    v = Vol((-3.3, 3.5), (-.1, 2.5), (-1.25, 1.25), .042)
    v.add(v.box((-2.4, 2.0), (0, .42), (-.85, .85), .08)).add(v.box((-3.0, 2.6), (.75, 2.10), (-.66, .66), .20)).add(v.box((-1.7, 1.2), (.3, 1.0), (-.34, .34), .06), .08)
    v.add(v.rodx(1.42, 0, .58, 2.3, 3.3, .08), .05).cut(v.rodx(1.42, 0, .40, 2.75, 9), .03)
    for x in (-2.3, -1.9, -1.5, -1.1):                                 # fingers go here
        v.cut(v.capsule((x, 2.16, -.45), (x, 2.16, .45), .12), .03)
    v.add(v.rody(1.5, 0, .27, 1.9, 2.24, .03)).cut(v.box((1.27, 1.73), (2.16, 9), (-.04, .04)))
    v.add(v.meet(np.broadcast_to(.27 - np.hypot(v.X - .8, v.Y - 1.42), v.F.shape), np.broadcast_to(np.minimum(v.Z, .82 - v.Z), v.F.shape), .03)).cut(v.box((.57, 1.03), (1.38, 1.46), (.74, 9)))
    for x in (-1.9, 1.5):
        v.add(v.rody(x, .58, .15, .3, .52, .03)).add(v.rody(x, -.58, .15, .3, .52, .03))
    v.add(v.rodx(1.42, 0, .30, -3.22, -2.8, .04))
    return v.mesh()


def laser_eye():
    return ball((2.95, 1.42, 0), .36, 20)


def pass_card(vox=.028):
    """A cut-out key card on a clip: a bite out of one corner, a row of gold fingers (pass_gold, pass_print)."""
    v = Vol((-1.2, 1.2), (-.2, .2), (-4.6, -1.0), vox)
    v.add(v.plate([(-1.0, -4.4), (1.0, -4.4), (1.0, -1.95), (.55, -1.45), (-.30, -1.45), (-.30, -1.70), (-1.0, -1.70)], .10, r=.05)).cut(v.rody(.12, -1.72, .15, -9, 9), .02)
    for s in (1, -1):
        v.cut(v.box((-.82, .82), *(((.075, 9),) if s > 0 else ((-9, -.075),)), (-3.05, -2.15), .03), .01)
    return v.mesh()


def pass_print():
    v = Vol((-.9, .9), (-.15, .15), (-3.1, -2.1), .022)
    v.add(v.box((-.79, .79), (-.092, .092), (-3.02, -2.18), .01))
    for x0, x1, z in ((-.62, .62, -2.36), (-.62, .30, -2.58), (-.62, .45, -2.80)):
        v.add(v.box((x0, x1), (-.115, .115), (z - .045, z + .045), .01))
    return v.mesh()


def pass_gold():
    v = Vol((-1.0, 1.0), (-.16, .16), (-4.5, -3.4), .022)
    for k in range(6):
        x = -.75 + k * .30
        v.add(v.box((x - .09, x + .09), (-.120, .120), (-4.35, -3.60 - .12 * (k % 2)), .02))
    return v.mesh()


def pass_clip():
    return join([chain([(0, 0, 0), (.06, 0, -1.1)], .36, .045), at(ring((0, 0, 0), .26, .05), (.12, 0, -1.50))])


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(charge_cell=(charge_cell, 'lab_steel', 0), valve_wheel=(valve_wheel, 'safety_orange', 0), ceiling_claw=(ceiling_claw, 'lab_steel', 0), fan_door=(fan_door, 'lab_green', 0), eye_reader=(eye_reader, 'lab_cream', 0), alarm=(alarm, 'lab_green', 0),
             armored_hose=((lambda: at(armored_hose(), turn=(0, 0, 12))), 'lab_steel', 0), twin_tanks=(twin_tanks, 'lab_cream', 0), bulkhead=(bulkhead, 'lab_steel', 0), fuel_can=(fuel_can, 'lab_green', 0), wall_phone=(lambda: at(wall_phone(), turn=(148, 0, 0)), 'lab_cream', 0),
             bone_sleeve=((lambda: at(bone_sleeve(), turn=(0, 0, -34))), 'alien_bone', 0), sinew_wrap=((lambda: at(sinew_wrap(), turn=(28, 0, -20))), 'ember_sinew', 0), boils=(boils, 'boil_skin', 0), root_knot=(root_knot, 'alien_bone', 0), stinger=((lambda: at(stinger(), turn=(18, 0, -18))), 'carapace', 0))
WITH = dict(charge_cell=[('cell_light', cell_light, 'charge_teal')], valve_wheel=[('wheel_neck', wheel_neck, 'lab_steel')], ceiling_claw=[('claw_rams', claw_rams, 'safety_orange')], fan_door=[('door_glass', door_glass, 'charge_teal')], eye_reader=[('reader_visor', reader_visor, 'black_rubber'), ('reader_screen', reader_screen, 'beam_blue'), ('reader_lamps', reader_lamps, 'charge_teal')],
            alarm=[('alarm_dome', alarm_dome, 'alarm_red'), ('alarm_cage', alarm_cage, 'lab_steel')], armored_hose=[('hose_collar', lambda: at(hose_collar(), turn=(0, 0, 12)), 'sign_yellow')], twin_tanks=[('tank_straps', tank_straps, 'black_rubber')], bulkhead=[('bulkhead_lens', bulkhead_lens, 'bulb_warm')],
            stinger=[('stinger_eyes', lambda: at(stinger_eyes(), turn=(18, 0, -18)), 'charge_teal')])

ATTACH = dict(
    brake=dict(tag='Bone Brake', place='muzzle', size=2, does=dict(kick=.75, long=6.8), parts=[('bone', bone_brake, 'alien_bone', 0)]),
    scope=dict(tag='Crossbow Scope', place='top', size=2, does=dict(sight=(0, 0, 2.55)), parts=[('tube', bow_scope, 'issue_black', 0), ('glass', bow_glass, 'beam_blue', 0)]),
    launcher=dict(tag='Grenade Launcher', place='under', size=2, does=dict(fires='M16Grenade', ammo='HLGrenadeLauncherAmmo', use=1, wait=35), parts=[('tube', launcher, 'issue_black', 0), ('round', launcher_round, 'sign_yellow', 0)]),
    lamp=dict(tag='Corridor Lamp', place='side', size=1, does=dict(light=1), parts=[('box', side_lamp, 'lab_green', 0), ('ring', lambda: _lamp(lamp_ring()), 'lab_steel', 0), ('lens', lambda: _lamp(bulkhead_lens()), 'bulb_warm', 0)]),
    pry=dict(tag='Pry Bar', place='under', size=2, does=dict(blade=35), parts=[('bar', pry, 'safety_orange', 0), ('clamp', pry_clamp, 'lab_steel', 0)]),
    laser=dict(tag='Pistol Laser', place='side', size=1, does=dict(laser=1, spread=.85), parts=[('box', laser_box, 'issue_black', 0), ('eye', laser_eye, 'alarm_red', 0)]),
    card=dict(tag='Key Card', place='charm', size=1, does={}, parts=[('card', pass_card, 'lab_cream', 0), ('print', pass_print, 'beam_blue', 0), ('gold', pass_gold, 'sign_yellow', 0), ('clip', pass_clip, 'lab_steel', 0)]))
