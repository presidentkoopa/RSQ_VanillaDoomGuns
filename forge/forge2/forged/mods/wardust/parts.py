"""Rogue Rebel's own fittings: what its guns, droids, ships and dead soldiers are made of. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import _tube, at, tube
from ...kit.ornament import Board
from ...kit.solids import join, spline, turned
from ..clay import Clay
from ..knack import C3, ball, balls, bush, circle, coil, crystal, stone
from ..relief import relief
from . import carving as K

RIM = lambda x, r, w, n=48: tube(np.c_[0 * np.linspace(0, 1, n) + x, r * np.cos(np.linspace(0, 2 * math.pi, n, endpoint=False)), r * np.sin(np.linspace(0, 2 * math.pi, n, endpoint=False))], w, 10, close=True)      # a ring round x
_out = lambda p, to=(0, 0, 0), k=1.0: at(p, to, (0, 0, 90), scale=k)                                                            # faces -y: now faces ahead
_left = lambda p, to=(0, 0, 0), k=1.0: at(p, to, (0, 0, 180), scale=k)                                                          # faces -y: now faces left


def hull_plate(vox=.026):
    """A piece of a ship's skin."""
    b = Board((-1.9, 1.9), (-1.6, 1.6), 100)
    K.hull(b, (-1.85, 1.85), (-1.55, 1.55), .40, 11)
    h = b.raised * .34 - np.clip(b.cut, 0, 1) * .10
    b.raised[:] = 0
    b.cut[:] = 0
    c = .35
    return relief(b, [(-1.8 + c, -1.5), (1.8, -1.5), (1.8, 1.5 - c), (1.8 - c, 1.5), (-1.8, 1.5), (-1.8, -1.5 + c)], .20, 0, extra=h, vox=vox, round_=.03)


def ribbed_shroud(vox=.024):
    """The cooling shroud its rifles wear: six rails standing off a drilled barrel. Hollow."""
    v = Clay((-2.6, 2.6), (-1.0, 1.0), (-1.0, 1.0), vox)
    v.add(v.rodx(0, 0, .58, -2.5, 2.5, .05))
    for x in (-2.32, 2.32):
        v.add(v.rodx(0, 0, .78, x - .20, x + .20, .05), .02)
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        c, s = math.cos(a), math.sin(a)
        d = np.minimum(.085 - np.abs(-v.Y * s + v.Z * c), np.minimum(.88 - (v.Y * c + v.Z * s), (v.Y * c + v.Z * s) - .40))
        v.add(v.meet(np.broadcast_to(d, v.F.shape), np.broadcast_to(2.18 - np.abs(v.X), v.F.shape), .03), .015)
        for i in range(8):
            a2 = a + math.pi / 6
            v.cut(v.worm([(-1.85 + i * .53, .4 * math.cos(a2), .4 * math.sin(a2)), (-1.85 + i * .53, 1.2 * math.cos(a2), 1.2 * math.sin(a2))], .115), .02)
    v.cut(v.rodx(0, 0, .40, -9, 9), .03)
    return v.mesh()


def ribbed_core():
    return bush([(-2.55, .20), (-2.55, .30), (2.62, .30), (2.62, .20)], n=40)


def _scope(L=5.2):
    """Along x, its middle at 0: a long tube, a fat front, a hooded back, two turrets. Hollow all the way."""
    P = [(-L / 2, .52), (-L / 2, .66), (-L / 2 + .12, .70), (-L / 2 + .55, .70), (-L / 2 + .62, .62), (-L / 2 + .95, .60), (-L / 2 + 1.1, .44), (L / 2 - 1.55, .44), (L / 2 - 1.05, .72), (L / 2 - .30, .76), (L / 2 - .25, .82), (L / 2 - .05, .82), (L / 2, .78), (L / 2, .66), (L / 2 - 1.05, .60), (L / 2 - 1.5, .34), (-L / 2 + 1.1, .34), (-L / 2 + .9, .52)]
    return bush(P, n=72)


def _turrets(vox=.022):
    v = Clay((-.55, .55), (-1.05, .75), (-.65, 1.05), vox)
    v.add(v.box((-.46, .46), (-.52, .52), (-.52, .52), .08))
    v.add(np.minimum(.34 - np.hypot(v.X, v.Y), np.minimum(v.Z, .92 - v.Z)) + 0 * v.F, .03)
    v.add(v.meet(np.broadcast_to(.34 - np.hypot(v.X, v.Z), v.F.shape), np.broadcast_to(np.minimum(-v.Y, .92 + v.Y), v.F.shape), .03), .03)
    for k in range(14):
        a = 2 * math.pi * k / 14
        v.cut(v.worm([(.36 * math.cos(a), .36 * math.sin(a), .62), (.36 * math.cos(a), .36 * math.sin(a), 1.2)], .04), .01)
        v.cut(v.worm([(.36 * math.cos(a), -.62, .36 * math.sin(a)), (.36 * math.cos(a), -1.2, .36 * math.sin(a))], .04), .01)
    v.cut(v.rodx(0, 0, .40, -9, 9), .01)
    return v.mesh()


def war_scope():
    return join([_scope(), _turrets(), RIM(-1.0, .47, .06), RIM(.85, .47, .06)])


def war_lens():
    lens = lambda x, r, o: at(turned([(-.10, 0), (-.08, r * .5), (-.02, r * .85), (.03, r), (.06, r), (.06, 0)], n=56), (x, 0, 0), scale=1.0) if o < 0 else turned([(x - .06, 0), (x - .06, r), (x - .03, r), (x + .05, r * .85), (x + .11, r * .5), (x + .13, 0)], n=56)
    return join([lens(2.32, .69, 1), lens(-2.40, .545, -1)])


def thermal_ball(vox=.026):
    """The grenade: two halves of a dull ball, a slot round its waist, a thumb slide and a cap (thermal_lights in the slot)."""
    v = Clay((-1.65, 1.65), (-1.65, 1.65), (-1.65, 1.95), vox)
    r = np.sqrt(v.X ** 2 + v.Y ** 2 + v.Z ** 2)
    v.add(1.42 - r)
    v.cut(v.meet(np.broadcast_to(.17 - np.abs(v.Z), v.F.shape), np.broadcast_to(r - 1.24, v.F.shape), .02), .03)
    for k in range(10):                                                                                # panels in both halves
        a = 2 * math.pi * k / 10
        for s in (1, -1):
            t = np.radians(np.linspace(18, 62, 12))
            v.cut(v.worm(np.c_[1.44 * np.cos(t) * math.cos(a), 1.44 * np.cos(t) * math.sin(a), s * 1.44 * np.sin(t)], .035), .02)
    v.cut(np.broadcast_to(.04 - np.sqrt((np.hypot(v.X, v.Y) - .66) ** 2 + (np.abs(v.Z) - 1.27) ** 2), v.F.shape), .02)
    v.add(v.meet(np.broadcast_to(.42 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(np.minimum(v.Z, 1.66 - v.Z), v.F.shape), .06), .05)
    v.add(v.box((-.30, .30), (-1.62, -1.2), (.24, .92), .08), .03)                                      # the slide
    for k in range(4):
        v.cut(v.box((-.5, .5), (-9, -1.56), (.36 + k * .13, .41 + k * .13)), .01)
    return v.mesh()


def thermal_lights():
    return join([ball((1.30 * math.cos(a), 1.30 * math.sin(a), 0), .125, 14) for a in np.radians(np.arange(6) * 28 - 160)] + [turned([(1.60, 0), (1.60, .26), (1.78, .24), (1.84, .16), (1.86, 0)], axis='z', n=32)])


def thermal_waist():
    return bush([(-.13, 1.10), (-.13, 1.27), (.13, 1.27), (.13, 1.10)], 'z')


def press_mine(vox=.026):
    """The disc mine: a pressed steel lid, its plate and its spokes (mine_straps over it, mine_lamp)."""
    v = Clay((-2.25, 2.25), (-.85, .40), (-2.25, 2.25), vox)
    r = np.hypot(v.X, v.Z)
    top = -.16 - .34 * np.clip(1 - (r / 2.05) ** 2, 0, 1)
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y - top, .25 - v.Y), v.F.shape), np.broadcast_to(2.08 - r, v.F.shape), .06))
    v.add(np.broadcast_to(.13 - np.hypot(r - 2.04, v.Y + .04), v.F.shape), .03)
    v.cut(np.broadcast_to(.05 - np.hypot(r - 1.42, v.Y - top), v.F.shape), .02)
    v.cut(np.broadcast_to(.05 - np.hypot(r - .80, v.Y - top), v.F.shape), .02)
    for k in range(30):
        a = 2 * math.pi * k / 30
        if min((a - math.pi / 2 - 2 * math.pi * j / 3) % (2 * math.pi) if (a - math.pi / 2 - 2 * math.pi * j / 3) % (2 * math.pi) < math.pi else 2 * math.pi - (a - math.pi / 2 - 2 * math.pi * j / 3) % (2 * math.pi) for j in range(3)) > .16:
            v.cut(v.worm([(1.56 * math.cos(a), -.40, 1.56 * math.sin(a)), (1.86 * math.cos(a), -.27, 1.86 * math.sin(a))], .055), .02)
    v.add(v.rody(0, 0, .46, -.66, .1, .06), .03)
    v.cut(v.rody(0, 0, .30, -9, -.56), .03)
    return v.mesh()


def mine_straps(vox=.026):
    v = Clay((-2.35, 2.35), (-.95, .45), (-2.35, 2.35), vox)
    r = np.hypot(v.X, v.Z)
    top = -.16 - .34 * np.clip(1 - (r / 2.05) ** 2, 0, 1)
    skin = np.minimum(v.Y - top + .075, np.maximum(.03 - (v.Y - top), .0 * r - 9))
    skin = np.maximum(np.broadcast_to(np.where(r < 2.1, .05 - np.abs(v.Y - top + .035), -9), v.F.shape), np.broadcast_to(np.minimum(.055 - np.abs(r - 2.20), .28 - np.abs(v.Y)), v.F.shape))
    for k in range(3):
        a = math.pi / 2 + 2 * math.pi * k / 3
        c, s = math.cos(a), math.sin(a)
        along, across = v.X * c + v.Z * s, -v.X * s + v.Z * c
        v.add(v.meet(skin, np.broadcast_to(np.minimum(.17 + .035 * along - np.abs(across), along - .44), v.F.shape), .03))
    return v.mesh()


def mine_lamp():
    return ball((0, -.53, 0), .27, 18)


def spy_eye(vox=.028):
    """The head of a scouting droid: a lid, a belt, eyes of all sizes looking everywhere, whips on top. Its own make, not a copy (spy_eyes)."""
    v = Clay((-2.1, 2.1), (-1.9, 1.7), (-1.6, 1.35), vox)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(1.0 - np.sqrt((r / 1.55) ** 2 + ((v.Z - .12) / 1.05) ** 2), v.F.shape) * 1.05, np.broadcast_to(v.Z - .10, v.F.shape), .05))
    v.add(v.meet(np.broadcast_to(1.0 - np.sqrt((r / 1.42) ** 2 + ((v.Z + .10) / .95) ** 2), v.F.shape) * .95, np.broadcast_to(-.10 - v.Z, v.F.shape), .05))
    v.add(v.meet(np.broadcast_to(1.30 - r, v.F.shape), np.broadcast_to(.2 - np.abs(v.Z), v.F.shape)))
    v.add(np.broadcast_to(.10 - np.hypot(r - 1.60, v.Z - .16), v.F.shape), .02)
    v.cut(np.broadcast_to(.035 - np.abs(np.sqrt((r / 1.55) ** 2 + ((v.Z - .12) / 1.05) ** 2) * 0 + v.Z - .62), v.F.shape) + np.minimum(0, r * 0 + 0), .015)
    for x, y, z, q in EYES:                                                                             # sockets
        n = np.array([x, y, z * 1.6])
        n = n / np.linalg.norm(n)
        p = np.array([x, y, z])
        v.add(v.worm([p - n * .3, p + n * .10], q * 1.22), .04)
        v.cut(v.worm([p + n * .02, p + n * .8], q * .92), .02)
    for a in np.arange(16) * math.pi / 8:
        v.cut(v.worm([(1.36 * math.cos(a), 1.36 * math.sin(a), 0), (1.20 * math.cos(a), 1.20 * math.sin(a), 0)], .07), .01)
    v.add(v.meet(np.broadcast_to(.62 - r, v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.45, -.6 - v.Z), v.F.shape), .07), .05)
    for a in np.arange(5) * 2 * math.pi / 5:
        v.cut(v.worm([(.62 * math.cos(a), .62 * math.sin(a), -1.05), (.62 * math.cos(a), .62 * math.sin(a), -1.6)], .11), .02)
    v.add(v.box((.45, .85), (.1, .5), (.8, 1.2), .05), .03)
    return v.mesh()


EYES = [(-.28, -1.36, .44, .30), (.62, -1.20, .46, .20), (-1.10, -.92, .42, .17), (1.24, -.70, .40, .13), (.20, -1.46, .20, .10), (.35, -1.15, -.42, .15), (-.62, -1.02, -.45, .11), (-1.42, .30, .45, .2)]


def spy_eyes():
    out = []
    for x, y, z, q in EYES:
        n = np.array([x, y, z * 1.6])
        n = n / np.linalg.norm(n)
        out.append(ball(np.array([x, y, z]) - n * q * .18, q * .86, 16))
    return join(out)


def spy_whips():
    return join([tube([(.60, .30, 1.1), (.60, .30, 2.6)], [.05, .025], 8), ball((.60, .30, 2.62), .06, 10), tube([(.74, .22, 1.1), (.74, .22, 1.95)], [.04, .02], 8), tube([(-.55, .55, .85), (-.68, .62, 2.05)], [.05, .02], 8), ball((-.68, .62, 2.07), .055, 10)])


def droid_claw(vox=.026):
    """One leg of a walking droid: a ribbed knee, a blade of a shin, a hooked foot."""
    v = Clay((-2.4, 2.4), (-.75, .75), (-2.0, 1.75), vox)
    P = [(-2.0, .30), (-1.35, .95), (-.15, 1.35), (.45, 1.22), (.40, .70), (-.25, .72), (-1.15, .38), (-1.62, -.15)]
    v.add(v.plate(spline(np.array(P), 6, closed=True), .32, .10))
    v.add(v.rody(.32, .92, .56, -.52, .52, .07), .03)
    v.cut(v.rody(.32, .92, .26, -9, -.38), .03), v.cut(v.rody(.32, .92, .26, .38, 9), .03)
    v.add(v.rody(.32, .92, .13, -.55, .55, .03))
    Q = [(.35, 1.20), (.95, .95), (1.55, .10), (1.80, -.80), (1.62, -1.60), (1.42, -1.88), (1.32, -.95), (1.02, -.10), (.45, .55)]
    d = v.side(spline(np.array(Q), 6, closed=True))
    v.add(v.plate(d, np.minimum(.25, .03 + d * .85), .02), .05)
    v.cut(v.worm(C3((.85, -.25, .62), (1.30, -.27, .02), (1.52, -.26, -.72)), .06), .03), v.cut(v.worm(C3((.85, .25, .62), (1.30, .27, .02), (1.52, .26, -.72)), .06), .03)
    for k in range(4):                                                                                  # a ram along the thigh
        v.add(v.worm([(-1.45 + k * .22, 0, 1.06 + k * .10), (-1.37 + k * .22, 0, 1.10 + k * .10)], .19), .01)
    v.add(v.worm([(-1.5, 0, 1.02), (.1, 0, 1.62)], .10), .01)
    v.add(v.rody(-1.72, .25, .30, -.42, .42, .06), .04)
    v.cut(v.rody(-1.72, .25, .13, -9, 9), .02)
    return v.mesh()


def kyber(vox=.026):
    """A cluster of crystal, broken out of a wall."""
    v = Clay((-1.9, 1.9), (-1.3, 1.3), (-1.4, 2.45), vox)
    for a, b, r, t in (((0, 0, -.9), (.10, -.05, 2.35), .56, .2), ((-.35, -.1, -.9), (-1.15, -.35, 1.15), .36, .7), ((.4, 0, -.9), (1.15, .15, 1.30), .38, .1), ((.15, -.35, -.9), (.55, -.95, .75), .30, .5), ((-.2, .3, -.9), (-.55, .90, 1.0), .30, .9), ((-.5, .1, -.9), (-1.65, .2, .15), .24, .3), ((.5, -.1, -.9), (1.70, -.25, .25), .24, .6), ((-.1, -.4, -.9), (-.45, -1.05, .15), .20, .2)):
        v.add(crystal(v, a, b, r, 6, .30, t, .2, .012), .02)
    return v.mesh()


def kyber_rock(vox=.034):
    v = Clay((-1.7, 1.7), (-1.4, 1.4), (-1.75, -.25), vox)
    rng = np.random.default_rng(4)
    for k in range(9):
        a = 2 * math.pi * k / 9
        q = .75 if k % 2 else .55
        v.add(stone(v, [(rng.normal(0, 1, 3) * (1, 1, .7), rng.uniform(.34, .48)) for _ in range(16)], (q * math.cos(a) * 1.2, q * math.sin(a), -.98 - .1 * (k % 3)), .02), .03)
    v.add(v.box((-.9, .9), (-.75, .75), (-1.45, -.75), .2), .05)
    return v.mesh()


def tonic_tube():
    """The healing canister: caps, ribs, a valve (tonic). Upright."""
    cap = [(0, .0), (0, .62), (.10, .72), (.30, .72), (.34, .64), (.42, .64), (.46, .76), (.62, .76), (.66, .60), (.66, 0)]
    out = []
    for s in (1, -1):
        v, f, b = turned([(s * (1.0 + (.66 - x)), r) for x, r in cap], axis='z', n=8)                      # eight-sided
        out.append((v, f, np.full(len(v), .0, np.float32)))
        out.append(turned([(s * 1.0, .56), (s * 1.0, .66), (s * 1.10, .66), (s * 1.10, .56)][::1] + [(s * 1.0, .56)], axis='z', n=56) if False else bush([(min(s * .94, s * 1.08), .50), (min(s * .94, s * 1.08), .64), (max(s * .94, s * 1.08), .64), (max(s * .94, s * 1.08), .50)], 'z'))
    out += [tube([(.62 * math.cos(a), .62 * math.sin(a), -1.05), (.62 * math.cos(a), .62 * math.sin(a), 1.05)], .055, 8) for a in np.radians([-20, 100, 220])]
    out += [turned([(1.6, 0), (1.6, .22), (1.78, .22), (1.80, .30), (1.94, .30), (1.96, 0)], axis='z', n=24)]
    return join(out)


def tonic():
    return turned([(-1.04, 0), (-1.04, .52), (1.04, .52), (1.04, 0)], axis='z', n=56)


def power_cell(vox=.028):
    """The supercharge pack: two ribbed flasks in one casing, slots in them to see how full (cell_bars)."""
    v = Clay((-1.65, 1.65), (-1.0, .75), (-1.75, 1.85), vox)
    for s in (1, -1):
        r = np.hypot(v.X - s * .74, v.Y)
        v.add(v.meet(np.broadcast_to(.70 - r, v.F.shape), np.broadcast_to(1.52 - np.abs(v.Z), v.F.shape), .10), .03)
        for z in (-1.36, -1.10, 1.10, 1.36):
            v.add(v.meet(np.broadcast_to(.80 - r, v.F.shape), np.broadcast_to(.075 - np.abs(v.Z - z), v.F.shape), .03), .02)
        for k in range(5):
            v.cut(v.box((s * .74 - .36, s * .74 + .36), (-9, -.42), (-.88 + k * .37, -.62 + k * .37), .03), .02)
        v.add(v.meet(np.broadcast_to(.30 - r, v.F.shape), np.broadcast_to(np.minimum(v.Z - 1.3, 1.72 - v.Z), v.F.shape), .04), .03)
        v.cut(v.meet(np.broadcast_to(.16 - r, v.F.shape), np.broadcast_to(v.Z - 1.5, v.F.shape)), .02)
    v.add(v.box((-.30, .30), (-.52, .52), (-1.2, 1.2), .06), .05)
    v.add(v.box((-1.3, 1.3), (.2, .62), (-.9, .9), .08), .05)
    v.add(v.worm(C3((-.74, 0, 1.66), (0, -.1, 1.95 - .2), (.74, 0, 1.66)), .09), .03)
    return v.mesh()


def cell_bars():
    v = Clay((-1.4, 1.4), (-.62, -.2), (-1.0, 1.1), .024)
    for s in (1, -1):
        for k in range(5):
            v.add(v.box((s * .74 - .33, s * .74 + .33), (-.53, -.3), (-.86 + k * .37, -.64 + k * .37), .04))
    return v.mesh()


def desk(vox=.026):
    """A corner of a console: sloped, buttons, sliders, two levers, a round dial (desk_lights)."""
    v = Clay((-2.0, 2.0), (-1.5, .9), (-1.45, 1.6), vox)
    P = [(-1.8, -1.3), (1.8, -1.3), (1.8, 1.25), (1.45, 1.4), (-1.45, 1.4), (-1.8, 1.25)]
    face = v.Y + .12 + .30 * (1 - v.Z / 1.3)                                                             # leans back
    v.add(v.meet(np.broadcast_to(np.minimum(face, .75 - v.Y), v.F.shape), np.broadcast_to(v.side(P)[:, None, :], v.F.shape), .06))
    f = lambda z: -.12 - .30 * (1 - z / 1.3)
    v.cut(v.meet(np.broadcast_to(.09 - np.abs(face), v.F.shape), v.box((-1.55, .35), (-9, 9), (-.05, 1.12), .03), .01), .02)
    for (x, z), w in KEYS:
        v.add(v.box((x - w, x + w), (f(z) - .10, f(z) + .1), (z - .09, z + .09), .03), .0)
    for x in (.68, 1.02, 1.36):
        v.cut(v.worm([(x, f(.2), .2), (x, f(1.05), 1.05)], .05), .01)
    for x, z in ((.68, .42), (1.02, .86), (1.36, .62)):
        v.add(v.box((x - .13, x + .13), (f(z) - .16, f(z) + .05), (z - .06, z + .06), .02))
    for x in (-1.25, -.65):                                                                              # levers
        v.cut(v.box((x - .06, x + .06), (f(-.6) - .3, f(-.6) + .12), (-1.0, -.25)), .02)
        v.add(v.worm([(x, f(-.6) + .05, -.72), (x, -1.18, -.40 if x < -1 else -.85)], .055), .01)
        v.add(v.egg((x, -1.24, -.39 if x < -1 else -.87), (.14, .14, .14)), .02)
    v.add(v.rody(.62, -.65, .46, f(-.65) - .10, .1, .04), .02)
    v.cut(v.rody(.62, -.65, .36, -9, f(-.65) - .04), .02)
    for k in range(9):
        a = math.radians(210 - k * 30)
        v.add(v.worm([(.62 + .30 * math.cos(a), f(-.65) - .05, -.65 + .30 * math.sin(a)), (.62 + .23 * math.cos(a), f(-.65) - .05, -.65 + .23 * math.sin(a))], .022), .0)
    v.add(v.worm([(.62, f(-.65) - .07, -.65), (.80, f(-.65) - .08, -.45)], [.045, .015]), .0)
    v.add(v.rody(1.42, -.65, .20, f(-.65) - .22, .1, .04), .02)
    return v.mesh()


KEYS = [((-1.35 + .29 * i, .95 - .26 * j), .10) for i in range(6) for j in range(4) if (i * 7 + j * 3) % 5 not in (2,)]


def desk_lights():
    f = lambda z: -.12 - .30 * (1 - z / 1.3)
    v = Clay((-1.7, 1.7), (-1.0, .2), (-1.0, 1.2), .022)
    for i in range(6):
        for j in range(4):
            if (i * 7 + j * 3) % 5 == 2:
                x, z = -1.35 + .29 * i, .95 - .26 * j
                v.add(v.box((x - .10, x + .10), (f(z) - .10, f(z) + .1), (z - .09, z + .09), .03))
    v.add(v.rody(1.42, -.65, .14, f(-.65) - .28, f(-.65) - .1, .04))
    return v.mesh()


def light_bar():
    """The light its corridors are hung with: two caps and a foot (bar_glow)."""
    out = [bush([(s * 1.90 - .30, .30), (s * 1.90 - .30, .44), (s * 1.90 - .22, .48), (s * 1.90 + .22, .48), (s * 1.90 + .30, .44), (s * 1.90 + .30, .0001)], 'z') if False else turned([(s * 1.55, 0), (s * 1.55, .42), (s * 1.62, .46), (s * 1.95, .46), (s * 2.0, .38), (s * 2.12, .36), (s * 2.12, 0)], axis='z', n=8) for s in (1, -1)]
    v = Clay((-.55, .55), (.0, .85), (-2.1, 2.1), .034)
    v.add(v.box((-.26, .26), (.44, .72), (-2.0, 2.0), .05))
    for z in (-1.75, 0, 1.75):
        v.add(v.box((-.34, .34), (.25, .66), (z - .14, z + .14), .05), .03)
    return join(out + [v.mesh()])


def bar_glow():
    return turned([(-1.6, 0), (-1.6, .30), (1.6, .30), (1.6, 0)], axis='z', n=40)


def shoulder_bell(vox=.028):
    """A shoulder piece: a moulded bell with a rolled lip and a ridge, straps' slots, somebody's rank (bell_rank)."""
    v = Clay((-2.0, 2.0), (-1.75, .3), (-1.75, 1.75), vox)
    q = lambda k: 1.0 - np.sqrt((v.X / (1.70 * k)) ** 2 + (v.Y / (1.45 * k)) ** 2 + ((v.Z + .15) / (1.62 * k)) ** 2)
    cut = v.meet(np.broadcast_to(.02 - v.Y, v.F.shape), np.broadcast_to(v.Z + 1.15, v.F.shape), .03)
    v.add(v.meet(np.broadcast_to(q(1.0) * 1.5, v.F.shape), cut, .05))
    v.add(v.meet(np.broadcast_to(.10 - np.hypot(np.sqrt((v.X / 1.70) ** 2 + (v.Y / 1.45) ** 2) * 1.55 - 1.24, v.Z + 1.12), v.F.shape), np.broadcast_to(.02 - v.Y, v.F.shape), .03), .05)
    v.cut(np.broadcast_to(q(.90) * 1.5, v.F.shape), .02)
    t = np.radians(np.linspace(0, 180, 30))
    v.add(v.worm(np.c_[1.62 * np.cos(t), -.36 - .10 * np.sin(t), -.15 + 1.50 * np.sin(t)], .09), .10)
    v.cut(v.worms([(.95, -1.6, -.72), (1.25, -1.2, -.60)], .07), .02)
    return v.mesh()


def bell_rank(vox=.026):
    v = Clay((-1.2, 1.2), (-1.75, -.9), (-.85, .75), vox)
    s = 1.0 - np.sqrt((v.X / 1.70) ** 2 + (v.Y / 1.45) ** 2 + ((v.Z + .15) / 1.62) ** 2)
    skin = np.broadcast_to(.045 - np.abs(s * 1.45 + .012), v.F.shape)
    for z, w in ((.22, .86), (-.10, .86), (-.42, .50)):
        v.add(v.meet(skin, v.box((-w, w), (-9, 9), (z - .10, z + .10), .02), .01))
    return v.mesh()


def listening_mast(vox=.03):
    """The mast off its towers: a dish, bands, whips, a fan of plates."""
    v = Clay((-1.45, 1.45), (-1.45, 1.45), (-2.6, 2.6), vox)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(np.interp(v.z, [-2.5, -1.2, -1.19, .4, .41, 2.5], [.42, .30, .24, .20, .13, .07]).astype(np.float32)[None, None] - r, v.F.shape), np.broadcast_to(2.5 - np.abs(v.Z), v.F.shape), .03))
    for z in (-2.2, -1.95, -1.70):
        v.add(v.meet(np.broadcast_to(.62 - r, v.F.shape), np.broadcast_to(.07 - np.abs(v.Z - z), v.F.shape), .03), .02)
    for k in range(4):
        a = math.pi * k / 2 + .4
        c, s = math.cos(a), math.sin(a)
        v.add(v.meet(np.broadcast_to(np.minimum(.035 - np.abs(-v.X * s + v.Y * c), np.minimum(v.X * c + v.Y * s, .82 + .10 * (v.Z + .5) - (v.X * c + v.Y * s))), v.F.shape), np.broadcast_to(.55 - np.abs(v.Z + .55), v.F.shape), .02), .02)
    c = np.array([.0, -.85, 1.05])                                                                         # the dish
    n = np.array([0, -.80, .60])
    p = [v.X - c[0], v.Y - c[1], v.Z - c[2]]
    al = p[1] * n[1] + p[2] * n[2]
    ra = np.sqrt(np.maximum(p[0] ** 2 + p[1] ** 2 + p[2] ** 2 - al ** 2, 0))
    v.add(v.meet(np.broadcast_to(.055 - np.abs(al - .38 * ra ** 2), v.F.shape).astype(np.float32), np.broadcast_to(1.05 - ra, v.F.shape).astype(np.float32), .02))
    v.add(v.worm([(0, 0, 1.05), tuple(c)], .09), .04), v.add(v.worm([tuple(c), tuple(c + n * .85)], [.06, .03]), .02), v.add(v.egg(tuple(c + n * .88), (.09, .09, .09)), .01)
    for x, y, h in ((.35, .2, 1.8), (-.30, .28, 1.35)):
        v.add(v.worm([(0, 0, .35), (x, y, .45), (x, y, h)], .045), .02)
    return v.mesh()


def breather(vox=.026):
    """The filter off a mask: a drum with a grille in its face, a collar, a hose going away (breather_hose)."""
    v = Clay((-1.75, 1.75), (-1.35, 1.0), (-1.75, 1.75), vox)
    r = np.hypot(v.X, v.Z)
    v.add(v.rody(0, 0, 1.45, -1.0, .55, .12))
    v.add(v.rody(0, 0, 1.62, -.40, -.05, .06), .03)
    for k in range(28):
        a = 2 * math.pi * k / 28
        v.cut(v.worm([(1.64 * math.cos(a), -.45, 1.64 * math.sin(a)), (1.64 * math.cos(a), 0, 1.64 * math.sin(a))], .055), .02)
    v.cut(v.rody(0, 0, 1.18, -9, -.72), .05)
    for z in np.arange(-3, 4) * .31:
        v.add(v.meet(v.box((-9, 9), (-.96, -.6), (z - .085, z + .085), .04), np.broadcast_to(1.24 - r, v.F.shape)), .0)
    v.add(v.box((-.13, .13), (-1.02, -.6), (-1.15, 1.15), .04), .01)
    v.cut(v.rody(0, 0, .8, .2, 9), .05)
    return v.mesh()


def breather_hose():
    q = C3((0, .25, 0), (0, .95, 0), (.05, 1.45, -.55), (.10, 1.40, -1.35))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    s = np.linspace(0, d[-1], 170)
    q = np.c_[tuple(np.interp(s, d, q[:, k]) for k in range(3))]
    return tube(q, .56 + .07 * np.sin(np.linspace(0, 13 * 2 * math.pi, 170)), 28)


def rotary_mouth(vox=.026):
    """The front of the six-barrelled gun: six real barrels in two plates, a hub with a crank's nose. Faces ahead (+x)."""
    v = Clay((-2.2, 2.4), (-1.55, 1.55), (-1.55, 1.55), vox)
    v.add(v.rodx(0, 0, .30, -2.1, 2.05, .08))
    for x, w, R in ((1.35, .17, 1.38), (-.55, .20, 1.42), (-1.75, .28, 1.48)):
        v.add(v.rodx(0, 0, R, x - w, x + w, .06), .02)
    for k in range(6):
        a = math.pi * k / 3
        y, z = .92 * math.cos(a), .92 * math.sin(a)
        v.add(v.rodx(y, z, .30, -2.1, 2.05, .04), .02), v.add(v.rodx(y, z, .36, 1.75, 2.22, .05), .02)
        c, s = 1.42 * math.cos(a + math.pi / 6), 1.42 * math.sin(a + math.pi / 6)
        for x in (1.35, -.55):
            v.cut(v.rodx(c, s, .26, x - 1, x + 1), .04) if x > 0 else None
    for k in range(6):
        a = math.pi * k / 3
        v.cut(v.rodx(.92 * math.cos(a), .92 * math.sin(a), .19, -9, 9), .02)
    v.cut(v.rodx(0, 0, .12, 1.2, 9), .02)
    return at(v.mesh(), turn=(0, 0, -62))


# ================================================================ what goes on a gun
def flash_cone(vox=.026):
    """Muzzle: a cone that opens in four fingers with holes along them, for the big repeaters."""
    v = Clay((-.9, 3.7), (-1.55, 1.55), (-1.55, 1.55), vox)
    v.add(v.rodx(0, 0, .95, -.8, .9, .06))
    R = np.interp(v.x, [.5, 1.0, 3.4, 3.7], [.88, .78, 1.38, 1.44]).astype(np.float32)[:, None, None]
    r = np.hypot(v.Y, v.Z)
    v.add(v.meet(np.broadcast_to(R - r, v.F.shape), np.broadcast_to(np.minimum(v.X - .5, 3.45 - v.X), v.F.shape), .04), .02)
    v.add(np.broadcast_to(.11 - np.hypot(r - 1.38, v.X - 3.38), v.F.shape), .02)
    q = np.interp(v.x, [-9, .95, .96, 1.2, 3.45, 9], [.50, .50, .50, .56, 1.20, 1.6]).astype(np.float32)[:, None, None]
    v.cut(np.broadcast_to(q - r, v.F.shape), .02)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        v.cut(v.meet(np.broadcast_to(np.minimum(.17 - np.abs(-v.Y * s + v.Z * c), v.Y * c + v.Z * s), v.F.shape), np.broadcast_to(np.minimum(v.X - 1.5, 3.05 - v.X), v.F.shape), .10), .03)
        a += math.pi / 4
        c, s = math.cos(a), math.sin(a)
        for i in range(3):
            v.cut(v.worm([(1.62 + .55 * i, .3 * c, .3 * s), (1.62 + .55 * i, 2 * c, 2 * s)], .115 + .03 * i), .02)
        v.cut(v.worm([(-.55, 1.0 * c, 1.0 * s), (.55, 1.0 * c, 1.0 * s)], .11), .03)
    v.cut(v.rodx(0, 0, .74, -9, -.05), .03)
    return v.mesh()


def hush_can(vox=.030):
    """Muzzle: a fat ribbed can that drinks the bolt's noise; louvres down it, a hazard band (can_band), a light that says it is hot (can_lamp)."""
    v = Clay((-.9, 6.3), (-1.75, 1.75), (-1.75, 1.75), vox)
    v.add(v.rodx(0, 0, .95, -.8, .6, .05)), v.add(v.rodx(0, 0, 1.36, .4, 6.0, .12), .04), v.add(v.rodx(0, 0, 1.52, .55, .95, .05), .02), v.add(v.rodx(0, 0, 1.52, 5.30, 5.70, .05), .02)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        c, s = math.cos(a), math.sin(a)
        for i in range(7):
            v.cut(v.worm([(1.35 + i * .36, 1.42 * math.cos(a - .20), 1.42 * math.sin(a - .20)), (1.52 + i * .36, 1.42 * math.cos(a + .20), 1.42 * math.sin(a + .20))], .085), .02)
    v.add(v.box((1.2, 3.9), (-.24, .24), (1.2, 1.62), .06), .04)
    v.cut(v.rodx(0, 0, .50, -9, 9), .05), v.cut(v.rodx(0, 0, .74, -9, -.05), .03), v.cut(v.rodx(0, 0, .95, 5.72, 9), .06)
    return v.mesh()


def can_band():
    return bush([(4.35, 1.30), (4.35, 1.42), (5.05, 1.42), (5.05, 1.30)])


def can_lamp():
    return join([ball((1.55 + .50 * i, 0, 1.58), .13, 12) for i in range(5)])


def scope_foot(vox=.026):
    """Top: the long scope on its two claws."""
    v = Clay((-1.9, 1.9), (-.95, .95), (-.02, 1.95), vox)
    v.add(v.box((-1.75, 1.75), (-.55, .55), (0, .30), .06))
    for x in (-1.0, .85):
        v.add(v.box((x - .22, x + .22), (-.30, .30), (.2, 1.0), .06), .10)
        v.add(v.rodx(0, 1.45, .66, x - .22, x + .22, .05), .04)
        v.cut(v.rodx(0, 1.45, .45, -9, 9), .01)
        v.add(v.meet(v.box((x - .16, x + .16), (.35, .85), (.05, .32), .05), v.F * 0 + 9), .03)
    v.F = np.minimum(v.F, np.broadcast_to(v.Z, v.F.shape)).astype(np.float32)
    return v.mesh()


def det_tube(vox=.030):
    """Under the barrel: a short tube for one grenade, opened by a slide; the ball is seen in it (det_ball)."""
    v = Clay((-3.0, 3.6), (-1.95, 1.95), (-3.95, .02), vox)
    c = -2.05
    v.add(v.rodx(0, c, 1.62, -1.6, 3.3, .08)), v.add(v.rodx(0, c, 1.78, 2.85, 3.35, .06), .03), v.add(v.rodx(0, c, 1.74, -1.7, -1.2, .06), .03)
    v.add(v.egg((-1.6, 0, c), (1.05, 1.45, 1.45)), .06)
    for x in (-.7, 1.7):
        v.add(v.box((x - .45, x + .45), (-.48, .48), (-.9, 0), .06), .08)
    v.add(v.box((-2.9, -.4), (-.5, .5), (-1.0, -.35), .08), .06)
    for k in range(6):
        a = 2 * math.pi * k / 6
        v.add(v.worm([(-.9, 1.62 * math.cos(a), c + 1.62 * math.sin(a)), (2.7, 1.62 * math.cos(a), c + 1.62 * math.sin(a))], .11), .04)
    v.cut(v.rodx(0, c, 1.40, -.9, 9), .06)
    for s in (1, -1):                                                                                    # windows: is there one in it?
        v.cut(v.box((.1, 1.9), (s * 1.0, s * 3) if s > 0 else (-3, -1.0), (c - .42, c + .42), .15), .04)
    v.add(v.box((-2.2, -1.9), (-.2, .2), (c - 1.6, c - .9), .06), .06)
    return v.mesh()


def det_ball():
    return at(thermal_ball(.032), (.95, 0, -2.05), (0, 90, 0), scale=.92)


def det_lights():
    return at(join([thermal_lights(), thermal_waist()]), (.95, 0, -2.05), (0, 90, 0), scale=.92)


def drone_lamp(vox=.028):
    """Side: a small round watcher that has clamped itself on, one big lamp and one red eye (drone_glow, drone_eye)."""
    v = Clay((-1.9, 1.9), (0, 3.2), (-1.65, 1.65), vox)
    o = (0, 1.75, 0)
    r = np.sqrt((v.X - o[0]) ** 2 + (v.Y - o[1]) ** 2 + (v.Z - o[2]) ** 2)
    v.add(1.28 - r)
    v.cut(np.broadcast_to(np.minimum(.05 - np.abs(v.Z - .18), r - 1.16), v.F.shape), .02), v.cut(np.broadcast_to(np.minimum(.03 - np.abs(v.X + .35), r - 1.20), v.F.shape), .02)
    v.add(v.rodx(o[1], -.12, .82, .6, 1.62, .06), .04), v.cut(v.rodx(o[1], -.12, .64, 1.22, 9), .04)
    v.add(v.rodx(o[1] + .55, .72, .33, .4, 1.28, .04), .03), v.cut(v.rodx(o[1] + .55, .72, .22, 1.08, 9), .02)
    v.add(v.box((-.75, .75), (0, .26), (-.95, .95), .06)), v.add(v.box((-.32, .32), (.1, 1.0), (-.35, .35), .08), .08)
    for s in (1, -1):                                                                                    # its claws hold the edges of the plate
        v.add(v.worm(C3((-.1, 1.25, s * 1.10), (-.1, .72, s * 1.42), (-.1, .18, s * 1.12)), [.17] * 8 + [.10] * 7), .04)
    for k in range(3):
        v.cut(v.worm([(-1.30, 1.45 + .3 * k, .45), (-1.30, 1.45 + .3 * k, -.45)], .07), .03)
    v.add(v.worm([(-.4, 1.9, 1.1), (-.55, 1.95, 1.62)], [.06, .035]), .02)
    return v.mesh()


def drone_glow():
    return at(turned([(-.05, 0), (-.05, .62), (.02, .62), (.10, .45), (.15, .2), (.16, 0)], n=48), (1.30, 1.75, -.12))


def drone_eye():
    return join([ball((1.10, 2.30, .72), .20, 16), ball((-.02, 3.03, -.35), .09, 10)])


def plasma_knife(vox=.024):
    """Under the barrel: the stump of a laser sword wired to the gun, lit. Its hilt is a pilot's repair job (knife_blade)."""
    c = -.95
    v = Clay((-4.1, 1.5), (-1.0, 1.0), (-1.95, .02), vox)
    v.add(v.rodx(0, c, .52, -3.6, .9, .06))
    for i in range(6):
        v.add(v.rodx(0, c, .60, -3.3 + i * .30, -3.14 + i * .30, .03), .01)
    v.add(v.rodx(0, c, .66, -1.15, -.55, .06), .03)
    v.add(v.box((-1.05, -.65), (-.84, -.5), (c - .16, c + .16), .04), .02)
    v.add(v.rodx(0, c, .70, .5, 1.25, .05), .05)
    v.cut(np.broadcast_to(np.minimum(v.X - .55 - .55 * (v.Z - c + .7) / 1.4 - .15, v.X - .6), v.F.shape) * .9, .03)                 # the lip is cut on a slant
    v.cut(v.rodx(0, c, .36, .1, 9), .03)
    v.add(v.rodx(0, c, .42, -3.95, -3.5, .10), .04)
    for x in (-2.75, -.2):
        v.add(v.box((x - .34, x + .34), (-.40, .40), (-.55, 0), .05), .08)
        v.add(v.rodx(0, c, .67, x - .22, x + .22, .04), .02)
    return v.mesh()


def knife_blade():
    P = [(.0, 0), (.0, .20), (.4, .24), (6.2, .22), (6.8, .16), (7.05, .07), (7.1, 0)]
    return turned(P, at=(.15, 0, -.95), n=36)


def knife_wire():
    return join([tube(C3((-3.7, .30, -.70), (-2.2, .74, -.60), (-1.3, .68, -1.2), (-.6, .60, -.70), (.4, .55, -.45)), .065, 8), tube(C3((-3.7, .22, -1.2), (-2.4, .66, -1.35), (-1.2, .72, -.85), (-.2, .70, -1.2)), .055, 8)])


def spare_drum(vox=.034):
    """Magazine: the supercharge pack, clipped round the magazine's foot."""
    a = at(power_cell(.034), (0, 0, -1.55), (0, 0, 180), scale=1.0)
    v = Clay((-1.95, 1.95), (-1.15, 1.15), (-.55, 1.0), vox)
    v.add(v.box((-1.8, 1.8), (-1.0, 1.0), (-.4, .85), .12))
    v.cut(v.box((-1.48, 1.48), (-.74, .74), (-.12, 9), .06), .04)
    for x in (-1.2, 1.2):
        v.cut(v.box((x - .22, x + .22), (.8, 9), (.1, .55), .05), .03), v.cut(v.box((x - .22, x + .22), (-9, -.8), (.1, .55), .05), .03)
    return join([a, v.mesh()])


def spare_bars():
    return at(cell_bars(), (0, 0, -1.55), (0, 0, 180))


def errand_droid(vox=.020):
    """Charm: an errand droid no bigger than a thumb: one wheel, one eye, two arms with nothing to carry (errand_lamp)."""
    v = Clay((-.75, .75), (-.75, .75), (-2.35, -.30), vox)
    v.add(v.box((-.46, .46), (-.40, .40), (-1.55, -.78), .16))
    v.add(v.box((-.52, .52), (-.46, .46), (-1.24, -1.12), .04), .02)
    v.add(v.egg((0, 0, -.76), (.40, .36, .24)), .05)
    v.add(v.rodx(0, -.92, .27, .2, .60, .04), .03), v.cut(v.rodx(0, -.92, .19, .50, 9), .02)
    for k in range(3):
        v.cut(v.box((.42, 9), (-.24, .24), (-1.46 + k * .075, -1.42 + k * .075)), .005)
    v.add(v.rody(0, -1.86, .34, -.13, .13, .05)), v.cut(v.rody(0, -1.86, .14, -9, -.07), .02), v.cut(v.rody(0, -1.86, .14, .07, 9), .02)
    for a in np.arange(12) * math.pi / 6:
        v.cut(v.worm([(.35 * math.cos(a), -.2, -1.86 + .35 * math.sin(a)), (.35 * math.cos(a), .2, -1.86 + .35 * math.sin(a))], .04), .01)
    for s in (1, -1):
        v.add(v.box((-.09, .09), (s * .20 - .045, s * .20 + .045), (-1.90, -1.5), .02), .02)
        v.add(v.rody(.02, -1.0, .13, min(s * .38, s * .54), max(s * .38, s * .54), .03), .02)
        v.add(v.worm([(.02, s * .52, -1.0), (.22, s * .56, -1.34), (.48, s * .50, -1.42)], [.06, .05, .045]), .02)
        for q in (.07, -.07):
            v.add(v.worm([(.48, s * .50, -1.42), (.60, s * .50 + q, -1.42), (.68, s * .50 + q * .4, -1.42)], .028), .01)
    v.add(v.worm([(-.22, .16, -.70), (-.26, .17, -.38)], [.03, .018]), .02)
    v.add(v.worm([(0, 0, -.60), (0, 0, -.50)], .09), .02)
    return v.mesh()


def errand_lamp():
    return join([ball((.50, 0, -.92), .17, 16), ball((-.26, .17, -.36), .045, 10)])


def errand_chain():
    from ...kit.bin import chain
    return join([chain([(0, 0, 0), (-.03, 0, -.52)], .24, .032), at(bush([(-.02, .06), (-.02, .11), (.02, .11), (.02, .06)], 'y', n=20), (0, 0, -.04))])


# name: (its solid, its material on the sheet, how burnt it is 0..1)
SHEET = dict(hull_plate=(hull_plate, 'ship_grey', .3), ribbed_shroud=(ribbed_shroud, 'crinkle_black', 0), war_scope=(lambda: at(war_scope(), turn=(0, 0, -8)), 'crinkle_black', 0), rotary_mouth=(rotary_mouth, 'crinkle_black', 0), thermal_ball=(thermal_ball, 'droid_dark', 0), press_mine=(press_mine, 'mine_steel', 0),
             spy_eye=(spy_eye, 'droid_dark', 0), droid_claw=(droid_claw, 'assassin_red', 0), kyber=(kyber, 'kyber_fire', 0), tonic_tube=(tonic_tube, 'ship_grey', 0), power_cell=(power_cell, 'sand_shell', .2), desk=(desk, 'ship_grey', 0),
             light_bar=(light_bar, 'console_black', 0), shoulder_bell=(shoulder_bell, 'shell_white', .55), listening_mast=(listening_mast, 'ship_grey', 0), breather=(breather, 'crinkle_black', 0))
WITH = dict(ribbed_shroud=[('ribbed_core', ribbed_core, 'mine_steel')], war_scope=[('war_lens', lambda: at(war_lens(), turn=(0, 0, -8)), 'scope_glass')], thermal_ball=[('thermal_lights', thermal_lights, 'signal_red'), ('thermal_waist', thermal_waist, 'console_black')],
            press_mine=[('mine_straps', mine_straps, 'hazard_orange'), ('mine_lamp', mine_lamp, 'signal_red')], spy_eye=[('spy_eyes', spy_eyes, 'scope_glass'), ('spy_whips', spy_whips, 'crinkle_black')], kyber=[('kyber_rock', kyber_rock, 'console_black')], tonic_tube=[('tonic', tonic, 'bacta')],
            power_cell=[('cell_bars', cell_bars, 'strip_light')], desk=[('desk_lights', desk_lights, 'signal_red')], light_bar=[('bar_glow', bar_glow, 'strip_light')], shoulder_bell=[('bell_rank', bell_rank, 'hazard_orange')], breather=[('breather_hose', breather_hose, 'field_glove')])
ATTACH = dict(
    FlashCone=dict(tag='Repeater Cone', place='muzzle', size=3, does=dict(kick=.70, spread=.90, long=3.4), parts=[('cone', flash_cone, 'crinkle_black', 0.0)]),
    HushCan=dict(tag='Bolt Damper', place='muzzle', size=2, does=dict(quiet=.70, long=6.0), parts=[('can', hush_can, 'crinkle_black', 0.0), ('band', can_band, 'hazard_orange', 0.0), ('lamp', can_lamp, 'signal_red', 0.0)]),
    LongScope=dict(tag='Marksman Scope', place='top', size=2, does=dict(sight=(-2.6, 0, 1.45), spread=.85), parts=[('foot', scope_foot, 'crinkle_black', 0.0), ('tube', lambda: at(war_scope(), (0, 0, 1.45)), 'crinkle_black', 0.0), ('lens', lambda: at(war_lens(), (0, 0, 1.45)), 'scope_glass', 0.0)]),
    DroneLamp=dict(tag='Watcher Lamp', place='side', size=1, does=dict(light=1, laser=1), parts=[('body', drone_lamp, 'droid_dark', 0.0), ('glow', drone_glow, 'strip_light', 0.0), ('eye', drone_eye, 'signal_red', 0.0)]),
    DetTube=dict(tag='Detonator Tube', place='under', size=2, does=dict(fires='ThermalDetonator', ammo='Detonators', use=1, wait=40), parts=[('tube', det_tube, 'crinkle_black', 0.0), ('ball', det_ball, 'droid_dark', 0.0), ('lights', det_lights, 'signal_red', 0.0)]),
    PlasmaKnife=dict(tag='Plasma Bayonet', place='under', size=2, does=dict(blade=60, light=1), parts=[('hilt', plasma_knife, 'mine_steel', 0.0), ('blade', knife_blade, 'plasma_red', 0.0), ('wire', knife_wire, 'assassin_red', 0.0)]),
    SpareCell=dict(tag='Supercharge Pack', place='magazine', size=2, does=dict(more=30), parts=[('pack', spare_drum, 'sand_shell', 0.0), ('bars', spare_bars, 'strip_light', 0.0)]),
    ErrandDroid=dict(tag='Errand Droid', place='charm', size=1, does={}, parts=[('body', errand_droid, 'sand_shell', 0.0), ('lamp', errand_lamp, 'strip_light', 0.0), ('chain', errand_chain, 'mine_steel', 0.0)]))
