"""Trailblazer's own fittings: what is in his pockets, what the tinker bolts to his guns, and who is under the floor. Only this mod's. In cm, facing -y, up +z."""
import math

import numpy as np

from ...kit.bin import at, cartridge, chain, shell, tube
from ...kit.solids import join, spline, turned
from ..clay import Clay
from ..knack import C3, ball, balls, bush, drawn, stone
from . import carving as K

_up = lambda p, to=(0, 0, 0), k=1.0: at(p, to, (0, -90, 0), scale=k)                                       # along +x: now stands up
_box = lambda v, xr, yr, zr, r=.05: v.box(xr, yr, zr, r)


def _hex(v, c, r, along, half, e=.03):
    """A nut or a bolt's head: c its middle, along 'x', 'y' or 'z'."""
    X, Y, Z = v.X - c[0], v.Y - c[1], v.Z - c[2]
    p, q, w = dict(x=(Y, Z, X), y=(X, Z, Y), z=(X, Y, Z))[along]
    return v.meet(np.broadcast_to(np.minimum.reduce([r - np.abs(p * math.cos(t) + q * math.sin(t)) for t in np.radians([0, 60, 120])]), v.F.shape), np.broadcast_to(half - np.abs(w), v.F.shape), e)


# ---- his pockets
def lighter(vox=.024):
    """The lighter, open: case, lid thrown back, chimney with its holes, a wheel (lighter_mark on its front, lighter_fire)."""
    v = Clay((-1.15, 2.35), (-.62, .62), (-1.75, 1.85), vox)
    v.add(_box(v, (-.95, .95), (-.42, .42), (-1.6, .35), .12))
    lid = v.meet(_box(v, (1.02, 2.15), (-.42, .42), (.30, 1.72), .12), -_box(v, (.9, 2.03), (-.32, .32), (.42, 1.60), .08), .02)          # swung over on its hinge
    v.add(lid), v.add(v.meet(np.broadcast_to(.11 - np.hypot(v.X - 1.0, v.Z - .36), v.F.shape), np.broadcast_to(.36 - np.abs(v.Y), v.F.shape), .02), .02)
    ch = v.meet(_box(v, (-.62, .58), (-.34, .34), (.2, 1.15), .10), -_box(v, (-.52, .48), (-.25, .25), (.45, 9), .06), .02)
    v.add(ch)
    for z in (.62, .92):
        for x in (-.36, -.02, .32):
            v.cut(v.rody(x, z, .085, -9, 9), .01)
    v.add(v.meet(np.broadcast_to(.24 - np.hypot(v.X - .74, v.Z - .98), v.F.shape), np.broadcast_to(.15 - np.abs(v.Y), v.F.shape), .02))
    for k in range(18):
        a = 2 * math.pi * k / 18
        v.cut(v.worm([(.74 + .245 * math.cos(a), -.2, .98 + .245 * math.sin(a)), (.74 + .245 * math.cos(a), .2, .98 + .245 * math.sin(a))], .024), .0)
    v.add(_box(v, (.60, .90), (-.24, -.17), (.3, 1.02), .03)), v.add(_box(v, (.60, .90), (.17, .24), (.3, 1.02), .03))
    v.cut(v.meet(np.broadcast_to(.022 - np.abs(v.Z - .30), v.F.shape), np.broadcast_to(1.0 - v.X, v.F.shape)) + np.minimum(0, -_box(v, (-.93, .93), (-.40, .40), (-9, 9))), .01)
    return v.mesh()


def lighter_mark(vox=.018):
    return at(drawn(lambda b: K.old_sinner(b, (-.03, 0), .66), .82, None, .05, .09, .07, vox=vox, dots=150, round_=.02), (0, -.42, -.68))


def _fire(v, c, r, h, seed=0):
    rng = np.random.default_rng(seed)
    x, y, z = c
    v.add(v.worm(C3((x, y, z), (x + r * .25, y, z + h * .35), (x - r * .20, y, z + h * .70), (x + r * .25, y, z + h)), np.interp(np.linspace(0, 1, 22), [0, .3, .7, 1], [r * .55, r, r * .42, .008])))
    for k in range(4):
        a = rng.uniform(0, 6.3)
        v.add(v.worm(C3((x + r * .4 * math.cos(a), y + r * .3 * math.sin(a), z + h * .12), (x + r * .95 * math.cos(a), y + r * .5 * math.sin(a), z + h * .30), (x + r * .7 * math.cos(a + .4), y + r * .4 * math.sin(a), z + h * rng.uniform(.5, .75))), np.linspace(r * .42, .008, 15)), r * .3)


def lighter_fire(vox=.022):
    v = Clay((-.6, .6), (-.4, .4), (.8, 2.75), vox)
    _fire(v, (-.02, 0, 1.0), .27, 1.65)
    return v.mesh()


def last_smoke():
    """A cigarette, two thirds gone, a finger of ash still on it (smoke_filter, smoke_ash, smoke_coal). Along x."""
    x = np.linspace(-1.0, 1.55, 40)
    return turned([(x[0], 0)] + [(q, .40 + .006 * math.sin(9 * q)) for q in x] + [(x[-1], 0)], n=48)


def smoke_filter():
    return join([turned([(-2.75, 0), (-2.75, .36), (-2.70, .40), (-.96, .412), (-.94, .40), (-.94, 0)], n=48)] + [bush([(-1.08, .40), (-1.08, .418), (-1.02, .418), (-1.02, .40)])])


def smoke_ash(vox=.022):
    v = Clay((1.5, 3.05), (-.6, .6), (-.75, .5), vox)
    P = np.array([(1.62, 0, 0), (2.1, .0, -.02), (2.55, .02, -.10), (2.9, .03, -.22)])
    v.add(v.worm(P, [.385, .36, .33, .20]))
    rng = np.random.default_rng(7)
    for _ in range(46):
        p = P[0] + (P[-1] - P[0]) * rng.random()
        n = rng.normal(0, 1, 3) * (.3, 1, 1)
        n /= np.linalg.norm(n)
        v.cut(v.egg(p + n * .40, (.16, .075, .075), yaw=rng.uniform(0, 180)), .03)
    return v.mesh()


def smoke_coal():
    return turned([(1.5, 0), (1.5, .405), (1.60, .415), (1.72, .37), (1.74, 0)], n=48)


def smoke_curl():
    t = np.linspace(0, 1, 120)
    P = np.c_[2.7 + .45 * np.sin(5 * t) * t, .02 + .25 * np.sin(7 * t + 1) * t, .05 + 2.3 * t]
    return tube(P, np.interp(t, [0, .3, .8, 1], [.02, .07, .05, .004]), 10)


def flask_of_whiskey():
    """The bottle: shoulders, neck, a wax collar; glass above, whiskey below (bottle_drink, bottle_label, bottle_wax)."""
    g = [(-.42, .98), (.42, .98), (.70, .86), (.92, .52), (1.10, .34), (1.65, .31), (1.70, .38), (1.86, .38), (1.88, .30), (1.88, .22), (1.1, .24), (.88, .42), (.64, .76), (.40, .88), (-.42, .88)]
    return join([bush(g, 'z', n=64), turned([(-2.05, 0), (-2.05, .90), (-1.98, 1.0), (-1.80, 1.0), (-1.76, .96), (-1.76, 0)], axis='z', n=64)])


def bottle_drink():
    return turned([(-1.78, 0), (-1.78, .975), (-.42, .975), (-.42, 0)], axis='z', n=64)


def bottle_label(vox=.02):
    from ...kit.ornament import Board
    v = Clay((-1.1, 1.1), (-1.15, -.1), (-1.6, -.4), vox)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(np.minimum(1.015 - r, r - .96), v.F.shape), np.broadcast_to(np.minimum(np.minimum(v.Z + 1.52, -.50 - v.Z), 1.05 - np.abs(np.arctan2(v.X, -v.Y))), v.F.shape), .01))
    b = Board((-1.1, 1.1), (-1.6, -.4), 100)
    b.words('SEAM', (0, -.82), .26, 'raised', kind='roman')
    b.words('90 PROOF', (0, -1.16), .13, 'raised', kind='plain')
    b.lines([(-.85, -1.36), (.85, -1.36)], .035, 'raised'), b.lines([(-.85, -.60), (.85, -.60)], .035, 'raised')
    a = np.arctan2(v.X, -v.Y)[:, :, 0]
    from scipy import ndimage as nd
    i, j = np.clip((a + 1.1) * b.k, 0, b.w - 1), np.clip((v.z + 1.6) * b.k, 0, b.h - 1)
    H = nd.map_coordinates(b.raised, [np.broadcast_to(j[None, None], v.F.shape), np.broadcast_to(i[:, :, None], v.F.shape)], order=1)
    v.cut((H - .5) * .08 + np.minimum(0, r - .99), .0)
    return v.mesh()


def bottle_wax():
    v = Clay((-.62, .62), (-.62, .62), (1.05, 2.3), .022)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(.42 - r, v.F.shape), np.broadcast_to(np.minimum(v.Z - 1.62, 2.18 - v.Z), v.F.shape), .10))
    for k, L in enumerate((.30, .12, .42, .20, .08, .35, .16, .26)):
        a = 2 * math.pi * k / 8
        v.add(v.worm([(.36 * math.cos(a), .36 * math.sin(a), 1.75), (.36 * math.cos(a), .36 * math.sin(a), 1.62 - L)], [.10, .085]), .06)
    return v.mesh()


# ---- what he loads and throws
def spike_pipe(vox=.028):
    """The pipe bomb with a temper: capped iron pipe, both caps full of nails (pipe_wire). Along x."""
    v = Clay((-3.05, 3.05), (-1.65, 1.65), (-1.65, 1.65), vox)
    v.add(v.rodx(0, 0, .80, -2.0, 2.0, .04))
    for s in (1, -1):
        v.add(v.rodx(0, 0, 1.02, *sorted((s * 1.35, s * 2.25)), .10), .02), v.add(_hex(v, (s * 1.45, 0, 0), .98, 'x', .10), .02)
        for k in range(9):
            a = 2 * math.pi * k / 9
            v.add(v.worm([(s * 1.95, .9 * math.cos(a), .9 * math.sin(a)), (s * 2.05, 1.58 * math.cos(a), 1.58 * math.sin(a))], [.13, .008]), .02)
        for k in range(6):
            a = 2 * math.pi * k / 6 + .3
            v.add(v.worm([(s * 2.15, .55 * math.cos(a), .55 * math.sin(a)), (s * 2.85, .72 * math.cos(a), .72 * math.sin(a))], [.13, .008]), .02)
        v.add(v.worm([(s * 2.15, 0, 0), (s * 3.0, 0, 0)], [.14, .008]), .02)
    for k in range(14):
        v.cut(v.worm(C3((-.9 + .14 * k, -.82, .3), (-.85 + .14 * k, -.86, 0), (-.9 + .14 * k, -.82, -.3)), .022), .01)
    return v.mesh()


def pipe_wire():
    b = [bush([(x - .16, .80), (x - .16, .88), (x + .16, .88), (x + .16, .80)]) for x in (-.55, .55)]
    v = Clay((-.55, .55), (-1.35, -.6), (-.4, .4), .022)
    v.add(_box(v, (-.40, .40), (-1.18, -.72), (-.26, .26), .06))
    return join(b + [v.mesh(), tube(C3((-1.4, -.72, .60), (-.9, -1.05, .45), (-.4, -1.0, .15)), .045, 8), tube(C3((1.4, -.72, -.55), (.95, -1.08, -.35), (.4, -1.0, -.12)), .045, 8)])


def pipe_lamp():
    return ball((.0, -1.19, 0), .12, 14)


def drum_mag(vox=.032):
    """The grenade drum: a ribbed olive barrel with a target on its end and a throat on top (drum_rounds: what is in the throat)."""
    v = Clay((-2.2, 2.2), (-1.6, 1.6), (-1.75, 2.3), vox)
    v.add(v.rodx(0, 0, 1.42, -1.95, 1.95, .16))
    for k in range(4):
        v.cut(v.meet(np.broadcast_to(np.hypot(v.Y, v.Z) - 1.30, v.F.shape), np.broadcast_to(.09 - np.abs(v.X - (-1.05 + .70 * k)), v.F.shape), .03), .05)
    for s in (1, -1):
        v.add(v.rodx(0, 0, .95, *sorted((s * 1.8, s * 2.08)), .06), .02), v.cut(v.meet(np.broadcast_to(np.abs(np.hypot(v.Y, v.Z) - .62) * -1 + .06, v.F.shape), np.broadcast_to(s * v.X - 1.98, v.F.shape)), .02), v.add(v.rodx(0, 0, .25, *sorted((s * 1.8, s * 2.18)), .04), .02)
    v.add(_box(v, (-1.1, 1.1), (-.82, .82), (.9, 2.15), .12), .12), v.cut(_box(v, (-.86, .86), (-.58, .58), (1.55, 9), .08), .04)
    v.add(_box(v, (-.25, .25), (-1.02, -.7), (1.2, 1.9), .05), .04)
    return at(v.mesh(), turn=(0, 0, -32))


def drum_rounds():
    b, l = cartridge(.40, .40, .36, 1.05, .60, nose='round', at=(-.78, 0, 1.78))
    return at(join([b, l]), turn=(0, 0, -32))


def big_wheel(vox=.026):
    """The magnum's cylinder: six holes that really go through, a star behind them, one round standing out (wheel_rounds). Seen from behind."""
    v = Clay((-1.7, 1.7), (-1.65, 1.55), (-1.7, 1.7), vox)
    v.add(v.rody(0, 0, 1.52, -1.4, 1.4, .06))
    for k in range(6):
        a = math.pi / 3 * k
        c, s = math.cos(a), math.sin(a)
        v.cut(v.worm([(1.70 * c, -.5, 1.70 * s), (1.70 * c, 2.0, 1.70 * s)], .40), .04)
        a += math.pi / 6
        v.cut(v.rody(.98 * math.cos(a), .98 * math.sin(a), .37, -9, 9), .02), v.cut(v.rody(.98 * math.cos(a), .98 * math.sin(a), .43, -9, -1.28), .01)
        v.cut(v.egg((1.52 * math.cos(a), -1.15, 1.52 * math.sin(a)), (.13, .2, .13)), .02)
    v.cut(v.rody(0, 0, .15, -9, 9), .02)
    m = np.hypot(v.X, v.Z)
    v.add(v.meet(np.broadcast_to(.42 + .20 * np.cos(6 * np.arctan2(v.Z, v.X) ) - m, v.F.shape), np.broadcast_to(.10 - np.abs(v.Y + 1.44), v.F.shape), .02)), v.cut(v.rody(0, 0, .15, -9, 9), .01)
    return v.mesh()


def wheel_rounds():
    out = []
    for k in range(6):
        a = math.pi / 3 * k + math.pi / 6
        if k == 4:
            continue
        b, l = cartridge(.36, .36, .33, 1.9, .5, rim=.42, nose='flat')
        back = -1.46 if k != 1 else -2.1
        out += [at(p, (.98 * math.cos(a), back, .98 * math.sin(a)), (0, 0, 90)) for p in (b, l)]
    return join(out)


def third_barrel(vox=.028):
    """The short gun, broken open, with the extra barrel the tinker put on top: three bores with light in them (third_gold; third_shells)."""
    v = Clay((-1.75, 1.75), (-2.3, 2.3), (-1.35, 1.85), vox)
    C_ = ((-.66, -.42), (.66, -.42), (0, .70))
    for x, z in C_:
        v.add(v.rody(x, z, .78, -1.4, 2.2, .04), .08), v.add(v.rody(x, z, .86, -1.75, -1.25, .05), .03)
    v.add(_box(v, (-.5, .5), (-1.3, 1.9), (-1.25, -.6), .08), .08), v.add(v.plate([(-.9, -.4), (.9, -.4), (.5, 1.0), (-.5, 1.0)], .22, .05, y=-1.2), .05)
    for x, z in C_:
        v.cut(v.rody(x, z, .56, -9, 9), .03), v.cut(v.rody(x, z, .66, -9, -1.58), .01)
    v.add(_box(v, (-.10, .10), (-1.3, 2.2), (1.4, 1.56), .03), .03), v.add(v.egg((0, 2.0, 1.62), (.11, .11, .13)), .02)
    return at(v.mesh(), turn=(0, 0, 24))


def third_gold():
    r = [at(bush([(q - .05, .775), (q - .05, .805), (q + .05, .805), (q + .05, .775)], 'y', n=48), (x, 0, z)) for x, z in ((-.66, -.42), (.66, -.42), (0, .70)) for q in (-.95, 1.95)]
    return at(join(r), turn=(0, 0, 24))


def third_shells():
    out = []
    for x, z, y in ((.66, -.42, -2.25), (0, .70, -1.68)):
        out.append(at(shell(.52, 2.6, .62)[0], (x, y, z), (0, 0, 90)))
    return at(join(out), turn=(0, 0, 24))


def third_hulls():
    out = []
    for x, z, y in ((.66, -.42, -2.25), (0, .70, -1.68)):
        out.append(at(shell(.52, 2.6, .62)[1], (x, y, z), (0, 0, 90)))
    return at(join(out), turn=(0, 0, 24))


def rail_bank(vox=.028):
    """The railgun's charge: two tubes of blue in a clamp, brass at the ends, a cable between (bank_blue, bank_brass)."""
    v = Clay((-1.75, 1.75), (-.95, .95), (-2.1, 2.1), vox)
    for s in (1, -1):
        r = np.hypot(v.X - s * .82, v.Y)
        for z, h in ((-1.62, .30), (0, .22), (1.62, .30)):
            v.add(v.meet(np.broadcast_to(.78 - r, v.F.shape), np.broadcast_to(h - np.abs(v.Z - z), v.F.shape), .06), .02)
        for k in range(3):
            a = 2 * math.pi * k / 3 + (.5 if s > 0 else math.pi - .5)
            v.add(v.worm([(s * .82 + .70 * math.cos(a), .70 * math.sin(a), -1.6), (s * .82 + .70 * math.cos(a), .70 * math.sin(a), 1.6)], .075), .02)
    v.add(_box(v, (-.5, .5), (-.40, .40), (-1.8, 1.8), .06), .04)
    for z in (-1.1, -.75, .75, 1.1):
        v.cut(_box(v, (-.28, .28), (-9, -.32), (z - .06, z + .06), .02), .01)
    v.cut(_box(v, (-.30, .30), (-9, -.34), (-.22, .22), .04), .02)
    return v.mesh()


def bank_blue():
    v = Clay((-.35, .35), (-.5, -.2), (-.3, .3), .02)
    v.add(_box(v, (-.26, .26), (-.385, -.25), (-.18, .18), .03))
    return join([turned([(-1.55, 0), (-1.55, .56), (1.55, .56), (1.55, 0)], at=(s * .82, 0, 0), axis='z', n=48) for s in (1, -1)] + [v.mesh()])


def bank_brass():
    out = []
    for s in (1, -1):
        for q in (1, -1):
            P = [(q * 1.88, 0), (q * 1.88, .46), (q * 2.02, .46), (q * 2.06, .30), (q * 2.24, .30), (q * 2.27, .20), (q * 2.27, 0)]
            out.append(turned(P if q > 0 else P[::-1], at=(s * .82, 0, 0), axis='z', n=36))
    return join(out + [tube(C3((-.82, -.1, 2.2), (-.5, -.35, 2.72), (.5, -.35, 2.72), (.82, -.1, 2.2)), .10, 10)])


def side_saddle(vox=.028):
    """Six loops of leather on a steel plate, for the side of a shotgun (saddle_shells brass, saddle_hulls red)."""
    v = Clay((-3.0, 3.0), (-1.25, .25), (-1.3, 1.3), vox)
    v.add(_box(v, (-2.9, 2.9), (0, .16), (-1.12, 1.12), .06))
    v.add(_box(v, (-2.8, 2.8), (-.10, .05), (-.52, .56), .05))
    for k in range(6):
        x = -2.30 + .92 * k
        v.add(v.meet(np.broadcast_to(.50 - np.hypot(v.X - x, (v.Y + .42)), v.F.shape), np.broadcast_to(.52 - np.abs(v.Z), v.F.shape), .05), .06)
    for k in range(6):
        v.cut(np.broadcast_to(.405 - np.hypot(v.X + 2.30 - .92 * k, v.Y + .42), v.F.shape), .02)
    for x in (-2.72, 2.72):
        for z in (-.92, .92):
            v.add(_hex(v, (x, -.04, z), .12, 'y', .08, .02), .0)
    return v.mesh()


def _saddle(which):
    out = []
    for k in range(6):
        if k == 3 and which is not None:
            continue
        b, h = shell(.40, 2.35, .62)
        p = at(b if which == 'brass' else h, turn=(0, 90 if k % 2 else -90, 0))
        z = 1.18 if k % 2 else -1.18
        out.append(at(p, (-2.30 + .92 * k, -.42, z)))
    return join(out)


def belt_run():
    """A bend of machine-gun belt: links and rounds (belt_brass, belt_lead)."""
    return _belt('link')


def _belt(what):
    out = []
    n = 9
    for k in range(n):
        t = k / (n - 1)
        p = np.array([-2.6 + 5.2 * t, 0, .55 * math.sin(2.6 * t * math.pi * .8 + .4)])
        t2 = t + .02
        q = np.array([-2.6 + 5.2 * t2, 0, .55 * math.sin(2.6 * t2 * math.pi * .8 + .4)])
        a = math.degrees(math.atan2(*(q - p)[[2, 0]]))
        if what == 'link':
            o = [bush([(y - .16, .245), (y - .16, .285), (y + .16, .285), (y + .16, .245)], 'y', (0, 0, 0), 28) for y in (-.45, .55)]
            if k < n - 1:
                o.append(at(bush([(-.05, .235), (-.05, .28), (.33, .28), (.33, .235)], 'y', (0, 0, 0), 28), (.62, 0, 0)))
                v = Clay((-.1, .75), (-.7, .75), (-.1, .1), .03)
                v.add(_box(v, (.15, .5), (-.25, .35), (-.045, .045), .02))
                o.append(v.mesh())
            g = join(o)
        else:
            b, l = cartridge(.235, .175, .15, 2.1, .72, .28, rim=.245, nose='sharp')
            g = at(b if what == 'brass' else l, (0, 1.25, 0), (0, 0, -90))
        out.append(at(at(g, turn=(0, -a, 0)), p))
    return at(join(out), turn=(38, 0, 0))


def goggles(vox=.028):
    """Night eyes: three lenses in a rubber mask, a switch box, a strap going round (goggle_eyes, goggle_strap)."""
    v = Clay((-2.3, 2.3), (-1.6, .7), (-1.25, 1.35), vox)
    v.add(v.plate(spline(np.array([(-1.95, -.45), (-1.9, .45), (-.9, .78), (.9, .78), (1.9, .45), (1.95, -.45), (1.0, -.85), (.35, -.45), (-.35, -.45), (-1.0, -.85)]), 6, closed=True), .42, .16))
    for x, z, r, L in ((-.92, -.08, .56, 1.05), (.92, -.08, .56, 1.05), (0, .62, .38, .85)):
        v.add(v.rody(x, z, r, -L, .1, .05), .06), v.add(v.rody(x, z, r + .09, -L - .12, -L + .14, .05), .02)
        for k in range(16):
            a = 2 * math.pi * k / 16
            v.cut(v.worm([(x + (r + .10) * math.cos(a), -L - .2, z + (r + .10) * math.sin(a)), (x + (r + .10) * math.cos(a), -L + .3, z + (r + .10) * math.sin(a))], .035), .01)
        v.cut(v.rody(x, z, r - .11, -9, -L + .22), .03)
    v.add(_box(v, (1.45, 2.05), (-.62, .1), (-.15, .35), .06), .04), v.add(v.rody(1.75, .10, .13, -.78, -.5, .03))
    for s in (1, -1):
        v.add(_box(v, (s * 2.0 - .14, s * 2.0 + .14), (-.25, .35), (-.36, .36), .06), .05)
    return v.mesh()


def goggle_eyes():
    out = []
    for x, z, r, L in ((-.92, -.08, .56, 1.05), (.92, -.08, .56, 1.05), (0, .62, .38, .85)):
        q = r - .12
        out.append(turned([(-L + .26, 0), (-L + .26, q), (-L + .20, q), (-L + .10, q * .75), (-L + .04, q * .4), (-L + .03, 0)], at=(x, 0, z), axis='y', n=44))
    return join(out)


def goggle_strap():
    from ...kit.bin import strap
    return join([strap([(s * 2.05, .1, 0), (s * 2.25, .7, .02), (s * 1.6, 1.6, .06), (0, 1.95, .08)], .55, .12, (0, 0, 1), stitch=False)[0] for s in (1, -1)])


def salvathar(vox=.030):
    """The one under the floor. All facets: a long face, a brow like a shelf, horns that go up out of the picture (sal_eyes)."""
    v = Clay((-2.3, 2.3), (-1.6, 1.3), (-2.0, 2.9), vox)
    v.add(stone(v, [((0, 0, 1), .95), ((0, 0, -1), 1.75), ((0, -1, 0), .85), ((0, 1, 0), .8)] + [((s, 0, .15), .95) for s in (1, -1)] + [((s, 0, -.62), 1.05) for s in (1, -1)] + [((s * .8, -1, .1), 1.02) for s in (1, -1)] + [((s * .7, -1, -.75), 1.18) for s in (1, -1)] + [((s * .6, -.3, 1), 1.0) for s in (1, -1)] + [((0, -1, .9), 1.05), ((0, -1, -.35), 1.12), ((0, 1, .6), .9)], (0, .15, 0), .02))
    for s in (1, -1):
        v.add(v.meet(v.plate([(s * .03, .20), (s * .30, .30), (s * 1.10, .72), (s * 1.12, .42), (s * .62, .10), (s * .05, .0)], .42, .02, y=-.72), v.F * 0 + 9), .03)                       # brow
        v.cut(v.plate([(s * .16, .02), (s * .72, .20), (s * .66, -.10), (s * .30, -.18)], .5, .0, y=-1.0), .02)
        v.add(v.plate([(s * .42, -.20), (s * .92, .02), (s * .82, -.42), (s * .50, -.66)], .34, .03, y=-.62), .05)
        P = spline(np.array([(s * .62, -.05, .75), (s * 1.10, .0, 1.05), (s * 1.62, -.10, 1.35), (s * 1.80, -.30, 1.95), (s * 1.52, -.42, 2.75)], float), 5)                                           # horns, cut square
        for a, b, r0, r1 in zip(P, P[1:], np.linspace(.40, .05, len(P)), np.linspace(.40, .05, len(P))[1:]):
            v.add(v.worm([a, b], [r0, r1]), .0)
        for q in (.30, .55, .78):
            k = int(q * (len(P) - 1))
            d = (P[k + 1] - P[k]) / np.linalg.norm(P[k + 1] - P[k])
            v.cut(np.broadcast_to(.035 - np.abs((v.X - P[k][0]) * d[0] + (v.Y - P[k][1]) * d[1] + (v.Z - P[k][2]) * d[2]), v.F.shape) + np.minimum(0, .62 - np.sqrt((v.X - P[k][0]) ** 2 + (v.Y - P[k][1]) ** 2 + (v.Z - P[k][2]) ** 2)) + np.minimum(0, np.abs(v.X) - .95), .02)
        v.add(v.plate([(s * .10, -1.45), (s * .34, -1.35), (s * .26, -1.95)], .16, .02, y=-.80), .02)
        for k in range(3):
            v.cut(v.worm([(s * (.40 + .17 * k), -.99 + .08 * k, .55 + .08 * k), (s * (.52 + .20 * k), -.85 + .10 * k, .92 + .04 * k)], .028), .02)
    v.add(v.plate([(0, .10), (.17, -.45), (.13, -.62), (-.13, -.62), (-.17, -.45)], .30, .03, y=-.90), .02)
    v.cut(v.plate([(-.52, -.86), (0, -.78), (.52, -.86), (.34, -1.12), (0, -1.06), (-.34, -1.12)], .5, .0, y=-1.05), .02)
    for x in (-.30, -.10, .10, .30):
        v.add(v.worm([(x, -.88, -.80), (x, -.96, -1.02)], [.08, .02]), .0)
    return v.mesh()


def sal_eyes():
    v = Clay((-.9, .9), (-.85, -.35), (-.35, .4), .022)
    for s in (1, -1):
        v.add(v.plate([(s * .20, .0), (s * .66, .15), (s * .60, -.06), (s * .34, -.14)], .12, .04, y=-.62))
    return v.mesh()


def road_flare():
    """A flare, struck: red paper, a cap's rubble, fire that spits (flare_cap, flare_fire). Along x."""
    x = [(-2.6, 0), (-2.6, .40), (-2.52, .44), (1.5, .44), (1.56, .40), (1.56, 0)]
    return join([turned(x, n=48)] + [bush([(q - .03, .435), (q - .03, .452), (q + .03, .452), (q + .03, .435)]) for q in (-2.0, -1.85, 1.0)])


def flare_cap():
    return join([turned([(-2.95, 0), (-2.95, .34), (-2.90, .42), (-2.72, .42), (-2.68, .47), (-2.45, .47), (-2.45, 0)], n=40), bush([(1.42, .44), (1.42, .50), (1.62, .50), (1.66, .36), (1.66, .20), (1.50, .20)])])


def flare_fire(vox=.026):
    """A ball of light with needles out of it, and the bits it throws."""
    v = Clay((1.3, 4.1), (-1.5, 1.5), (-1.45, 1.75), vox)
    rng = np.random.default_rng(6)
    c = np.array([1.95, 0, .02])
    v.add(v.egg(c, (.50, .44, .44)))
    for k in range(46):
        z = 1 - 2 * (k + .5) / 46
        a = 2.4 * k
        d = np.array([z * .9 + .35, math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a)])
        d /= np.linalg.norm(d)
        L = rng.uniform(.75, 1.10) if k % 3 else rng.uniform(1.15, 1.65)
        v.add(v.worm([c + d * .3, c + d * L], [.10, .006]), .03)
        if k % 4 == 0:
            q = c + d * (L + rng.uniform(.10, .3))
            v.add(v.egg(np.clip(q, (1.4, -1.4, -1.35), (4.0, 1.4, 1.65)), (.045, .045, .045)))
    return v.mesh()


def cane_blade(vox=.026):
    """The machete he throws: a wide clipped blade, a hole in it, cord round its grip (cane_cord). Along x."""
    v = Clay((-3.4, 3.6), (-.35, .35), (-1.0, 1.0), vox)
    P = [(-1.05, -.34), (.6, -.52), (2.2, -.80), (2.95, -.66), (3.35, -.05), (3.40, .40), (2.70, .30), (.8, .30), (-1.05, .32)]
    d = v.side(np.array(P))
    e = np.clip((v.z[None] + .80) / .5, 0, 1)
    v.add(v.plate(d, np.minimum(np.minimum(.085, .010 + d * .5), .012 + .09 * np.broadcast_to(e, d.shape) + d * .22).astype(np.float32), .01))
    v.cut(v.rody(2.72, .02, .13, -9, 9), .01), v.cut(v.capsule((-.7, -.10, .16), (2.2, -.10, .14), .045), .01), v.cut(v.capsule((-.7, .10, .16), (2.2, .10, .14), .045), .01)
    v.add(v.plate([(-3.1, -.28), (-2.9, -.34), (-1.0, -.30), (-1.0, .30), (-2.6, .30), (-3.1, .22), (-3.25, -.05)], .10, .02))
    v.add(_box(v, (-1.18, -.98), (-.22, .22), (-.55, .46), .05), .02)
    return v.mesh()


def cane_cord():
    out = []
    for o in (0, math.pi):
        t = np.linspace(0, 1, 420)
        a = 2 * math.pi * 9 * t + o
        for s in (1, -1):
            out.append(tube(np.c_[-3.0 + 1.75 * t, .235 * np.cos(s * a) * (1 + .15 * (s > 0)), .355 * np.sin(s * a) * (1 + .08 * (s > 0)) - .01], .062, 7))
    out.append(tube(C3((-3.05, 0, .0), (-3.6, -.1, -.25), (-3.75, -.15, -.95), (-3.45, -.1, -1.5)), .055, 7))
    return join(out)


# ================================================================ what goes on a gun
def hush_tube(vox=.030):
    """Muzzle: the silencer off the Sidekick: plain, black, knurled where you turn it, longer than it needs to be (hush_ring)."""
    v = Clay((-.95, 9.2), (-1.35, 1.35), (-1.35, 1.35), vox)
    r = np.hypot(v.Y, v.Z)
    v.add(v.rodx(0, 0, .95, -.8, 1.0, .05)), v.add(v.rodx(0, 0, 1.18, .5, 9.0, .10), .04)
    a = np.arctan2(v.Z, v.Y)
    for s in (1, -1):
        v.cut(v.meet(np.broadcast_to(np.minimum(r - 1.13, .06 - np.abs(((a + s * v.X * .9) * 16 / (2 * math.pi)) % 1 - .5) * .32), v.F.shape), np.broadcast_to(.75 - np.abs(v.X - 1.75), v.F.shape), .0), .01)
    for x in (3.0, 3.18, 8.2, 8.38):
        v.cut(v.meet(np.broadcast_to(r - 1.12, v.F.shape), np.broadcast_to(.045 - np.abs(v.X - x), v.F.shape)), .02)
    v.cut(v.rodx(0, 0, .48, -9, 99), .05), v.cut(v.rodx(0, 0, .74, -9, -.05), .03), v.cut(v.rodx(0, 0, .82, 8.82, 99), .06)
    for k in range(4):
        q = math.pi / 2 * k + .4
        v.cut(v.rodx(.65 * math.cos(q), .65 * math.sin(q), .07, 8.6, 99), .01)
    return v.mesh()


def hush_ring():
    return bush([(2.62, 1.15), (2.62, 1.21), (2.88, 1.21), (2.88, 1.15)])


def pain_brake(vox=.028):
    """Muzzle: the brake off the big olive one: two square chambers, vents like gills, a crown to break doors with."""
    v = Clay((-.95, 5.2), (-1.65, 1.65), (-1.4, 1.45), vox)
    v.add(v.rodx(0, 0, .96, -.8, .8, .05))
    v.add(_box(v, (.45, 4.7), (-1.32, 1.32), (-1.08, 1.08), .18), .04), v.add(v.rodx(0, 0, .86, 4.4, 5.0, .06), .04)
    for x0 in (.85, 2.75):
        for s in (1, -1):
            y = (.62, 9) if s > 0 else (-9, -.62)
            v.cut(_box(v, (x0, x0 + 1.45), y, (-.66, .66), .12), .05)
            for k in range(2):
                v.add(v.meet(_box(v, (x0 + .42 + .50 * k, x0 + .53 + .50 * k), (s * .9 - .36, s * .9 + .36), (-.70, .70), .02), v.F * 0 + 9), .02)
    for k in range(5):
        v.cut(_box(v, (.95 + .72 * k, 1.35 + .72 * k), (-.16, .16), (.95, 9), .05), .02)
    for x in (.62, 2.52, 4.52):
        for s in (1, -1):
            v.cut(v.rody(x, 0, .10, 1.24 if s > 0 else -9, 9 if s > 0 else -1.24), .02)
    for k in range(8):
        a = math.pi / 4 * k
        v.cut(v.worm([(5.05, .60 * math.cos(a), .60 * math.sin(a)), (5.05, 1.1 * math.cos(a), 1.1 * math.sin(a))], .13), .02)
    v.cut(v.rodx(0, 0, .50, -9, 9), .05), v.cut(v.rodx(0, 0, .74, -9, -.05), .03)
    return v.mesh()


def ring_peep(vox=.024):
    """Top: the big ring off the FMG: a hooded circle you look through, a post with a red tip in the middle (peep_tip)."""
    v = Clay((-1.75, 1.75), (-1.45, 1.45), (-.02, 3.15), vox)
    c = 1.75
    r = np.hypot(v.Y, v.Z - c)
    v.add(_box(v, (-1.6, 1.6), (-.60, .60), (0, .30), .06)), v.add(v.meet(np.broadcast_to(np.minimum(1.24 - r, r - .98), v.F.shape), np.broadcast_to(.62 - np.abs(v.X + .25), v.F.shape), .05))
    v.add(v.meet(np.broadcast_to(np.minimum(1.33 - r, r - .98), v.F.shape), np.broadcast_to(.10 - np.abs(v.X + .80), v.F.shape), .04), .02), v.add(v.meet(np.broadcast_to(np.minimum(1.33 - r, r - .98), v.F.shape), np.broadcast_to(.10 - np.abs(v.X - .32), v.F.shape), .04), .02)
    v.add(_box(v, (-.72, .22), (-.42, .42), (.2, .85), .06), .10), v.cut(v.meet(np.broadcast_to(.985 - r, v.F.shape), np.broadcast_to(.72 - np.abs(v.X + .25), v.F.shape)), .01)
    v.add(_box(v, (-.30, -.10), (-.13, .13), (.7, c - .32), .03), .03), v.add(_box(v, (-.26, -.14), (-.055, .055), (c - .4, c - .10), .02), .01)
    for x in (-1.25, 1.10):
        v.add(v.rody(x, .16, .15, -.72, .72, .03)), v.cut(v.box((x - .12, x + .12), (-9, -.68), (.14, .18)), .0)
    v.add(v.rody(1.10, .16, .27, .55, .85, .04), .01)
    v.F = np.minimum(v.F, np.broadcast_to(v.Z, v.F.shape)).astype(np.float32)
    return v.mesh()


def peep_tip():
    return ball((-.20, 0, 1.70), .062, 12)


def red_line(vox=.026):
    """Side: the laser off the Sidekick and a torch beside it, screwed on with whatever was in the box (line_lens, line_lamp, line_tape)."""
    v = Clay((-2.3, 2.6), (-.02, 2.3), (-1.5, 1.4), vox)
    v.add(_box(v, (-1.2, 1.2), (0, .26), (-1.2, 1.1), .06))
    v.add(v.rodx(1.15, .42, .62, -1.9, 1.5, .08)), v.add(v.rodx(1.15, .42, .80, 1.3, 2.35, .08), .05), v.cut(v.rodx(1.15, .42, .64, 2.05, 9), .04)
    for k in range(9):
        a = 2 * math.pi * k / 9
        v.cut(v.rodx(1.15 + .82 * math.cos(a), .42 + .82 * math.sin(a), .11, 1.42, 2.15), .03)
    v.add(v.rodx(1.15, .42, .48, -2.12, -1.8, .06), .02)
    v.add(_box(v, (-1.3, 1.1), (.75, 1.45), (-1.05, -.42), .08), .02), v.add(v.rodx(1.10, -.74, .26, 1.0, 1.42, .04), .02), v.cut(v.rodx(1.10, -.74, .16, 1.25, 9), .02)
    for x in (-.75, .55):
        v.add(v.meet(np.broadcast_to(np.minimum(.72 - np.hypot(v.Y - 1.15, v.Z - .42), 9), v.F.shape), np.broadcast_to(.17 - np.abs(v.X - x), v.F.shape), .03), .02), v.add(_box(v, (x - .17, x + .17), (.1, 1.0), (-.35, .5), .04), .04)
    for x in (-.95, .95):
        for z in (-.98, .90):
            v.add(_hex(v, (x, .30, z), .13, 'y', .07, .02), .0)
    return v.mesh()


def line_lens():
    return join([ball((1.30, 1.10, -.74), .15, 14)])


def line_lamp():
    return turned([(2.02, 0), (2.02, .62), (2.10, .60), (2.16, .35), (2.18, 0)], at=(0, 1.15, .42), n=44)


def line_wire():
    return tube(C3((-1.25, 1.10, -.74), (-1.9, 1.2, -.6), (-2.35, 1.2, -.1), (-2.1, 1.15, .42)), .075, 8)


def lil_patriarch(vox=.034):
    """Under the barrel: the Patriarch's little boy: a stubby olive tube with its own drum. Same grenades (patriarch_drum)."""
    c = -1.85
    v = Clay((-3.6, 4.2), (-1.75, 1.75), (-3.6, .02), vox)
    v.add(v.rodx(0, c, 1.22, -.4, 3.9, .08)), v.add(v.rodx(0, c, 1.40, 3.2, 3.95, .08), .05), v.add(_box(v, (-3.2, .2), (-1.05, 1.05), (c - .85, -.55), .16), .08)
    for k in range(5):
        v.cut(v.meet(np.broadcast_to(np.hypot(v.Y, v.Z - c) - 1.12, v.F.shape), np.broadcast_to(.10 - np.abs(v.X - .55 - .45 * k), v.F.shape), .02), .04)
    for x in (-2.0, 1.4):
        v.add(_box(v, (x - .5, x + .5), (-.48, .48), (-.9, 0), .06), .08)
    v.cut(v.rodx(0, c, .92, -2.4, 9), .06)
    for s in (1, -1):
        v.cut(_box(v, (-2.7, -.5), (.95, 9) if s > 0 else (-9, -.95), (c + .35, c + .55), .06), .02), v.add(_hex(v, (-2.85, s * 1.05, c + .1), .20, 'y', .12, .03), .01)
    v.cut(_box(v, (-3.0, -.9), (-.72, .72), (-9, c - .5), .06), .03)
    return v.mesh()


def patriarch_drum(vox=.036):
    v = Clay((-3.3, -.6), (-1.75, 1.75), (-4.8, -2.3), vox)
    c = (-1.95, -3.55)
    r = np.hypot(v.X - c[0], v.Z - c[1])
    v.add(v.rody(c[0], c[1], 1.15, -1.45, 1.45, .14))
    for y in (-.75, 0, .75):
        v.cut(v.meet(np.broadcast_to(r - 1.05, v.F.shape), np.broadcast_to(.09 - np.abs(v.Y - y), v.F.shape), .02), .04)
    for s in (1, -1):
        v.cut(v.meet(np.broadcast_to(.05 - np.abs(r - .68), v.F.shape), np.broadcast_to(s * v.Y - 1.38, v.F.shape)), .02), v.add(v.rody(c[0], c[1], .28, *sorted((s * 1.3, s * 1.56)), .04), .02)
    v.add(_box(v, (-2.75, -1.15), (-.66, .66), (-3.0, -2.38), .08), .08)
    return v.mesh()


def cane_mount(vox=.028):
    """Under the barrel: the machete, bolted by two clamps. Nobody has ever asked for more (its blade: cane_steel; cane_cord2)."""
    c = -1.15
    v = Clay((-3.2, 2.4), (-.85, .85), (-1.9, .02), vox)
    for x in (-2.2, .4):
        v.add(_box(v, (x - .42, x + .42), (-.50, .50), (-.62, 0), .06)), v.add(_box(v, (x - .34, x + .34), (-.30, .30), (-1.65, -.4), .05), .04)
        for z in (-.85, -1.40):
            for s in (1, -1):
                v.add(_hex(v, (x, s * .34, z), .17, 'y', .10, .02), .0)
        v.add(v.rody(x, -.85, .09, -.55, .55, .02), .0)
    return v.mesh()


def cane_steel():
    return at(cane_blade(), (1.7, 0, -1.15), scale=1.15)


def cane_cord2():
    return at(cane_cord(), (1.7, 0, -1.15), scale=1.15)


def saddle_stock(which):
    """Stock: the shells he keeps where his cheek goes. Six more, five of them there."""
    f = dict(plate=side_saddle, brass=lambda: _saddle('brass'), hull=lambda: _saddle('hull'))[which]
    p = at(f(), (-3.1, 1.0, 0), (0, 0, 180))
    if which != 'plate':
        return p
    v = Clay((-6.2, .05), (-1.35, 1.15), (-1.35, 1.35), .034)
    v.add(v.meet(_box(v, (-5.4, 0), (-1.05, .98), (-1.12, 1.12), .25), -_box(v, (-9, 9), (-.88, .80), (-.95, .95), .20), .04))
    for x in (-4.6, -.9):
        v.add(v.meet(_box(v, (x - .28, x + .28), (-1.14, 1.0), (-1.20, 1.20), .22), -_box(v, (-9, 9), (-.9, .82), (-.97, .97), .20), .03), .02), v.add(_box(v, (x - .34, x + .34), (-1.24, -1.0), (-.35, .35), .06), .02)
    return join([p, v.mesh()])


def lucky_charm(which):
    """Charm: his spare lighter. It is always lit; nobody knows on what."""
    if which == 'chain':
        return join([chain([(0, 0, 0), (0, 0, -.62)], .26, .036), at(bush([(-.03, .09), (-.03, .15), (.03, .15), (.03, .09)], 'y', n=24), (0, 0, -.66))])                  # through a hole in the lid's corner
    p = dict(case=lighter, mark=lighter_mark, fire=lighter_fire)[which]()
    return at(p, (.73, 0, -1.53), (0, 0, 180), scale=.46)


SHEET = dict(lighter=(lighter, 'big_chrome', 0), last_smoke=(last_smoke, 'smoke_paper', 0), whiskey_bottle=(flask_of_whiskey, 'bottle_glass', 0), spike_pipe=(lambda: at(spike_pipe(), turn=(0, 0, -20)), 'pipe_iron', 0), drum_mag=(drum_mag, 'issue_olive', 0), big_wheel=(big_wheel, 'big_chrome', 0),
             third_barrel=(third_barrel, 'gambler_blue', 0), rail_bank=(rail_bank, 'gambler_blue', 0), side_saddle=(side_saddle, 'jacket', 0), belt_run=(belt_run, 'big_chrome', 0), goggles=(goggles, 'jacket', 0), salvathar=(salvathar, 'sal_obsidian', 0), road_flare=(lambda: at(road_flare(), turn=(0, -28, 0)), 'red_hull', 0),
             cane_blade=(lambda: at(cane_blade(), turn=(0, -18, 0)), 'big_chrome', 0))
WITH = dict(lighter=[('lighter_mark', lighter_mark, 'pipe_iron'), ('lighter_fire', lighter_fire, 'cherry_red')], last_smoke=[('smoke_filter', smoke_filter, 'filter_cork'), ('smoke_ash', smoke_ash, 'grey_ash'), ('smoke_coal', smoke_coal, 'cherry_red'), ('smoke_curl', smoke_curl, 'smoke_paper')],
            whiskey_bottle=[('bottle_drink', bottle_drink, 'whiskey'), ('bottle_label', bottle_label, 'smoke_paper'), ('bottle_wax', bottle_wax, 'red_hull')], spike_pipe=[('pipe_wire', lambda: at(pipe_wire(), turn=(0, 0, -20)), 'issue_olive'), ('pipe_lamp', lambda: at(pipe_lamp(), turn=(0, 0, -20)), 'cherry_red')],
            drum_mag=[('drum_rounds', drum_rounds, 'fired_brass')], big_wheel=[('wheel_rounds', wheel_rounds, 'fired_brass')], third_barrel=[('third_gold', third_gold, 'fired_brass'), ('third_shells', third_shells, 'fired_brass'), ('third_hulls', third_hulls, 'red_hull')],
            rail_bank=[('bank_blue', bank_blue, 'rail_blue'), ('bank_brass', bank_brass, 'fired_brass')], side_saddle=[('saddle_brass', lambda: _saddle('brass'), 'fired_brass'), ('saddle_hulls', lambda: _saddle('hull'), 'red_hull')], belt_run=[('belt_brass', lambda: _belt('brass'), 'fired_brass'), ('belt_lead', lambda: _belt('lead'), 'pipe_iron')],
            goggles=[('goggle_eyes', goggle_eyes, 'goggle_green'), ('goggle_strap', goggle_strap, 'issue_olive')], salvathar=[('sal_eyes', sal_eyes, 'cherry_red')], road_flare=[('flare_cap', lambda: at(flare_cap(), turn=(0, -28, 0)), 'fired_brass'), ('flare_fire', lambda: at(flare_fire(), turn=(0, -28, 0)), 'cherry_red')],
            cane_blade=[('cane_cord', lambda: at(cane_cord(), turn=(0, -18, 0)), 'issue_olive')])
ATTACH = dict(
    HushTube=dict(tag='Quiet Word', place='muzzle', size=2, does=dict(quiet=.85, spread=.80, long=9.0), parts=[('tube', hush_tube, 'pipe_iron', 0.0), ('ring', hush_ring, 'fired_brass', 0.0)]),
    PainBrake=dict(tag='Patriarch Brake', place='muzzle', size=3, does=dict(kick=.55, spread=.85, long=5.0), parts=[('brake', pain_brake, 'issue_olive', 0.0)]),
    RingPeep=dict(tag='Ring Peep', place='top', size=2, does=dict(sight=(-.20, 0, 1.76)), parts=[('ring', ring_peep, 'pipe_iron', 0.0), ('tip', peep_tip, 'cherry_red', 0.0)]),
    RedLine=dict(tag='Red Line', place='side', size=1, does=dict(laser=1, light=1), parts=[('body', red_line, 'pipe_iron', 0.0), ('lens', line_lens, 'cherry_red', 0.0), ('lamp', line_lamp, 'lamp_white', 0.0), ('wire', line_wire, 'red_hull', 0.0)]),
    LilPatriarch=dict(tag='Little Patriarch', place='under', size=3, does=dict(fires='PatriarchProjectile', ammo='GrenadeAmmo', use=1, wait=35), parts=[('tube', lil_patriarch, 'issue_olive', 0.0), ('drum', patriarch_drum, 'pipe_iron', 0.0)]),
    CaneMount=dict(tag='Machete Mount', place='under', size=2, does=dict(blade=80), parts=[('clamps', cane_mount, 'pipe_iron', 0.0), ('steel', cane_steel, 'big_chrome', 0.0), ('cord', cane_cord2, 'issue_olive', 0.0)]),
    SaddleStock=dict(tag='Side Saddle', place='stock', size=2, does=dict(more=6), parts=[(n, (lambda n=n: saddle_stock(n)), m, 0.0) for n, m in (('plate', 'jacket'), ('brass', 'fired_brass'), ('hull', 'red_hull'))]),
    LuckyLighter=dict(tag='Lucky Lighter', place='charm', size=1, does={}, parts=[(n, (lambda n=n: lucky_charm(n)), m, 0.0) for n, m in (('chain', 'big_chrome'), ('case', 'big_chrome'), ('mark', 'pipe_iron'), ('fire', 'cherry_red'))]))
