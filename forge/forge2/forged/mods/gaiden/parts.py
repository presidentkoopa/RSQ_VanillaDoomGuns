"""Combined Arms Gaiden's own fittings: two mercenaries' kit, off an eight-bit machine that never was. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)


def pix(rows, on='#', size=.25, thick=.3, y=0.0, mirror=False, edge=.03, vox=.028):
    """A picture out of letters, cut out of plate."""
    n = max(len(r) for r in rows) * (2 if mirror else 1)
    h, t = n * size / 2 + .1, len(rows) * size / 2 + .1
    return fret(lambda b, m: K.cells(b, m, rows, on, size=size, mirror=mirror), h, thick, y=y, vox=vox, edge=edge, tall=t, dots=100)


# ================================================================ what they wear
def dome():
    """RT1ST: Arti's: one blue bubble (dome_collar, dome_crack)."""
    return turned([(-.62, 0), (-.62, 1.60)] + [(-.62 + 2.35 * math.sin(t), 1.78 * math.cos(t) ** .9) for t in L(.0, math.pi / 2 - .001, 40)] + [(1.74, 0)], (0, 0, 0), 'z', 72)


def dome_collar(vox=.036):
    v = Mud((-2.3, 2.3), (-2.3, 2.3), (-1.75, .05), vox)
    v.add(v.lathe([(-1.62, 1.35), (-1.35, 1.75), (-.95, 2.05), (-.55, 2.12), (-.30, 1.95), (-.22, 1.80)]))
    v.cut(v.lathe([(-9, 1.15), (-1.3, 1.3), (-.6, 1.70), (0, 1.72)]), .02)
    v.add(v.box((-.52, .52), (-2.22, -1.55), (-1.62, -.22), .10), .03)
    for z in (-1.28, -.92, -.56):
        v.cut(v.box((-9, 9), (-9, -2.10), (z - .05, z + .05)), .02) if False else v.cut(v.box((-.42, .42), (-9, -2.12), (z - .07, z + .07), .02), .02)
    for s in (1, -1):
        v.cut(v.worm(C3((s * .75, -1.95, -.75), (s * 1.55, -1.42, -.72), (s * 2.05, -.4, -.68)), .06), .03)
        v.add(v.rodx(0, -.85, .42, *sorted((s * 1.85, s * 2.22)), .08), .04)
    return v.mesh()


def dome_crack():
    """It has been a long day."""
    out = []
    P = lambda u, v: np.array([1.80 * math.sin(u) * math.cos(v), -1.80 * math.cos(u) * math.cos(v), -.62 + 2.37 * math.sin(v)])
    for Q in ([(.1, 1.35), (.22, 1.1), (.08, .92), (.28, .70), (.18, .48)], [(.28, .70), (.55, .78), (.72, .62), (.95, .68)], [(.08, .92), (-.22, .85), (-.35, 1.0)], [(.18, .48), (-.05, .36), (-.12, .20)], [(.72, .62), (.78, .42), (.98, .30)]):
        out.append(tube([P(*q) for q in Q], .034, 6))
    return join(out)


def helm(vox=.036):
    """TLSST: Telos's: a crest down the middle, a slot, a jaw (helm_jaw, helm_slot, helm_wave)."""
    v = Mud((-2.1, 2.1), (-1.95, 1.95), (-1.55, 2.0), vox)
    v.add(v.egg((0, .05, .15), (1.70, 1.72, 1.65)))
    v.cut(v.box((-9, 9), (-9, 9), (-9, -1.25)), .04)
    v.cut(v.hull([(x, y, z) for y, k in ((-2.4, 1.0), (-1.05, .92)) for x, z in ((-1.42 * k, .42), (-1.18 * k, .66), (1.18 * k, .66), (1.42 * k, .42), (1.36 * k, -.20), (.95 * k, -.55), (-.95 * k, -.55), (-1.36 * k, -.20))]), .06)
    for s in (1, -1):
        v.add(v.rodx(.1, .10, .62, *sorted((s * 1.45, s * 1.92)), .12), .05), v.cut(v.rodx(.1, .10, .30, *sorted((s * 1.78, s * 9))), .04)
        v.cut(v.worm(C3((s * .52, -1.45, .95), (s * .62, -.85, 1.50), (s * .60, .3, 1.75)), .07), .03)
    v.add(v.worm(C3((0, -1.52, .82), (0, -1.12, 1.42), (0, -.2, 1.86), (0, .9, 1.62)), L(.20, .16, 22)), .05)
    return v.mesh()


def helm_jaw():
    v = Mud((-1.85, 1.85), (-1.95, .4), (-1.75, -.25), .034)
    for s in (1, -1):
        v.add(v.worm(C3((s * 1.52, -.55, -.42), (s * 1.42, -1.15, -.88), (s * .82, -1.58, -1.18)), L(.32, .26, 15)), .05)
        v.cut(v.worm(C3((s * 1.55, -.95, -.55), (s * 1.38, -1.45, -.92), (s * .85, -1.88, -1.16)), .05), .03)
    v.add(v.box((-.62, .62), (-1.78, -.9), (-1.48, -.72), .10), .06)
    for z in (-1.30, -1.08, -.86):
        v.cut(v.box((-.46, .46), (-9, -1.68), (z - .055, z + .055), .02), .02)
    return v.mesh()


def helm_slot():
    v = Mud((-1.5, 1.5), (-1.6, -.2), (-.75, .8), .036)
    v.add(v.meet(v.egg((0, .05, .15), (1.48, 1.44, 1.45)), v.box((-1.42, 1.42), (-9, -.3), (-.60, .70)), .03))
    return v.mesh()


def helm_wave():
    H, s = [0, 0, 1, -1, 0, 0, 2, -2, 1, 0, 0, 1, -1, 0, 0], .125
    P = []
    for i, h in enumerate(H):
        x = (i - 7) * s * 1.25
        P += [(x - s * .6, h * s * .8), (x + s * .6, h * s * .8)]
    return tube([(x, .05 - 1.44 * math.sqrt(max(.05, 1 - (x / 1.48) ** 2)) - .03, .08 + z) for x, z in P], .048, 8)


def boot(vox=.036):
    """RDBTA0: walk on anything (boot_strip, boot_sole)."""
    v = Mud((-2.1, 1.7), (-1.1, 1.1), (-1.65, 1.95), vox)
    v.add(v.lathe([(-.9, .78), (.4, .80), (.62, .86)], c=(.55, 0), squash=.92))
    for z in (.78, 1.18, 1.58):
        v.add(v.lathe([(z - .24, .72), (z - .14, .98), (z + .14, .98), (z + .24, .74)], c=(.55, 0), squash=.92), .03)
    v.add(v.egg((-.65, 0, -.92), (1.22, .82, .62)), .16).add(v.box((-.1, 1.38), (-.76, .76), (-1.42, -.35), .22), .10)
    v.cut(v.box((-9, 9), (-9, 9), (-9, -1.36)), .02)
    for x in (-1.15, -.72, -.30):
        v.cut(v.worm(C3((x - .15, -.95, -1.1), (x + .1, -.5, -.48), (x + .12, .5, -.48), (x - .15, .95, -1.1)), .055), .04)
    v.cut(v.lathe([(1.3, .3), (1.5, .66), (9, .70)], c=(.55, 0), squash=.92), .03)
    return v.mesh()


def boot_sole():
    v = Mud((-2.15, 1.75), (-1.15, 1.15), (-1.75, -1.2), .034)
    P = spline([(-1.95, .0), (-1.62, .82), (-.4, .96), (1.2, .90), (1.52, .45), (1.52, -.45), (1.2, -.90), (-.4, -.96), (-1.62, -.82)], 6, closed=True)
    w = Mud((-2.15, 1.75), (-.3, .3), (-1.15, 1.15), .034)
    w.add(w.plate(P, .17, .05))
    v, f, b = w.mesh()
    return at((v, f, b), (0, 0, -1.50), (90, 0, 0))


def boot_strip():
    """The hem, lit in squares, on and off."""
    out = []
    P = spline([(-1.95, .0), (-1.62, .82), (-.4, .96), (1.2, .90), (1.52, .45), (1.52, -.45), (1.2, -.90), (-.4, -.96), (-1.62, -.82)], 40, closed=True)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for k, s in enumerate(np.arange(0, d[-1] - .1, .21)):
        q = np.array([np.interp(s, d, P[:, j]) for j in (0, 1)])
        q2 = np.array([np.interp(s + .05, d, P[:, j]) for j in (0, 1)])
        a = math.degrees(math.atan2(*(q2 - q)[::-1]))
        out.append(at(_block(.085, .035, .06), (*q, -1.50 + (.065 if k % 2 else -.065)), (0, 0, a)))
    for a in L(0, TAU, 22, endpoint=False):
        j = int(round(a / TAU * 22))
        out.append(at(_block(.10, .04, .065), (.55 + .80 * math.cos(a), .74 * math.sin(a), .16 + (.07 if j % 2 else -.07)), (0, 0, math.degrees(a) + 90)))
    return join(out)


def _block(x, y, z):
    v = np.array([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], np.float32)
    f = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)], np.int32)
    return v[f.ravel()], np.arange(36, dtype=np.int32).reshape(-1, 3), np.zeros(36, np.float32)


def shoulder(vox=.036):
    """HVPLA0: the shoulder off the yellow suit: a ball of plate, a rim, two plates down the arm (shoulder_rim)."""
    v = Mud((-1.9, 1.9), (-1.6, 1.3), (-2.0, 1.6), vox)
    v.add(v.meet(v.egg((0, .1, .30), (1.62, 1.45, 1.20)), v.box((-9, 9), (-9, 9), (-.35, 9)), .05))
    for z, r in ((-.62, 1.32), (-1.22, 1.14)):
        v.add(v.meet(v.lathe([(z - .34, r - .10), (z + .34, r + .06)], c=(0, .1), squash=.90), v.F * 0 + 9), .0)
    v.cut(v.egg((0, .25, .1), (1.30, 1.15, .92))).cut(v.lathe([(-9, .98), (.1, 1.08)], c=(0, .22), squash=.90)).cut(v.box((-9, 9), (.72, 9), (-9, 9)), .03)
    for x in (-.62, .62):                                                                 # two ribs over the top
        v.add(v.worm(C3((x, -1.22, .10), (x * 1.05, -.92, 1.0), (x, .1, 1.46), (x, .7, 1.28)), .10), .05)
    return v.mesh()


def shoulder_rim():
    t = np.radians(L(-205, 25, 44))
    out = [tube(np.c_[r * np.cos(t), .1 + s * np.sin(t), 0 * t + z], .115, 12) for z, r, s in ((-.34, 1.42, 1.30), (-.92, 1.26, 1.13), (-1.56, 1.04, .94))]
    return join(out + [ball((1.42 * math.cos(q), .1 + 1.30 * math.sin(q), -.34), .19, 14) for q in (-2.62, -1.571, -.52)])


# ================================================================ what they carry
def wreck_head(vox=.036):
    """WCRW10: a mallet the size of a barrel, one end beaten flat (wreck_band, wreck_haft)."""
    v = Mud((-2.1, 2.1), (-1.25, 1.25), (-.35, 2.15), vox)
    v.add(v.lathe([(-1.95, .88), (-1.80, 1.0), (-1.25, 1.06), (0, 1.12), (1.25, 1.06), (1.80, 1.0), (1.95, .88)], c=(0, .90), axis='x'))
    rng = np.random.default_rng(3)
    for _ in range(9):
        a, r = rng.uniform(0, TAU), rng.uniform(.1, .75)
        v.cut(v.egg((-2.02, r * math.cos(a), .90 + r * math.sin(a)), (.13, .22, .10), turn=rng.uniform(-50, 50)), .03)
    for x in (-1.45, 1.45):
        v.cut(v.hoop((x, 0, .90), 1.05, .035, 'x'), .02)
    return at(v.mesh(), (0, 0, 0), (0, 0, 24))


def wreck_band():
    return at(join([bush([(x - .13, 1.04), (x - .13, 1.17), (x + .13, 1.17), (x + .13, 1.04)], 'x', (0, 0, .90)) for x in (-.88, .88)]), (0, 0, 0), (0, 0, 24))


def wreck_haft():
    return at(join([tube([(0, 0, 2.15), (0, 0, -2.2)], .27, 6), turned([(-.30, 0), (-.30, .34), (-.05, .38), (.10, .30), (.10, 0)], (0, 0, -2.1), 'z', 6), turned([(-.16, 0), (-.16, .44), (.14, .40), (.14, 0)], (0, 0, -.28), 'z', 6)]), (0, 0, 0), (0, 0, 24))


def _tilt(p):
    return at(p, (0, 0, 0), (0, 38, 0))


def square_flask():
    """HWT1A0: square, for once, so it does not roll away (flask_frame)."""
    v = Mud((-1.2, 1.2), (-.85, .85), (-1.85, 1.35), .034)
    v.add(v.hull([(x, y, z) for x in (-1.0, 1.0) for y in (-.62, .62) for z in (-1.65, .55)] + [(x, y, 1.05) for x in (-.48, .48) for y in (-.40, .40)]))
    return _tilt(v.mesh())


def flask_frame():
    out = []
    E = [((s * 1.02, t * .64, -1.67), (s * 1.02, t * .64, .56), (s * .48, t * .41, 1.08)) for s in (1, -1) for t in (1, -1)]
    out += [tube(e, .07, 8) for e in E]
    for z, x, y in ((-1.67, 1.02, .64), (.56, 1.02, .64)):
        out.append(tube([(x, y, z), (x, -y, z), (-x, -y, z), (-x, y, z)], .07, 8, close=True))
    out += [tube([(0, 0, 1.0), (0, 0, 2.25)], .12, 6), tube([(-.52, 0, 1.72), (.52, 0, 1.72)], .12, 6), turned([(1.0, 0), (1.0, .50), (1.16, .50), (1.24, .30), (1.24, 0)], (0, 0, 0), 'z', 8)] + [ball(p, .07, 8) for e in E for p in e]
    return _tilt(join(out))


def _knife(long=2.9):
    """KNFTS1: one flat, one edge, a clipped end."""
    v = Mud((-.42, .42), (-.16, .16), (-.05, long + .1), .024)
    d = v.side([(-.26, 0), (.26, 0), (.26, long - .62), (-.26, long)])
    v.add(v.plate(d, np.clip((v.x[:, None] + .30) * .32, .012, .10) + 0 * v.z[None, :], .0))
    return v.mesh()


def _hilt():
    return join([tube([(-.52, 0, -.06), (.52, 0, -.06)], .10, 8)] + [turned([(z - .11, 0), (z - .11, .15), (z - .06, .20), (z + .06, .20), (z + .11, .15), (z + .11, 0)], (0, 0, 0), 'z', 12) for z in (-.30, -.52, -.74, -.96, -1.18)])


_PAIR = (dict(to=(-.95, -.16, -1.15), turn=(0, 24, 0)), dict(to=(.95, .16, -1.15), turn=(0, -24, 0)))


def twin_knives():
    return join([at(_knife(), **k) for k in _PAIR])


def hilt_blue():
    return at(_hilt(), **_PAIR[0])


def hilt_red():
    return at(_hilt(), **_PAIR[1])


def spring_shell():
    """SJG1A0: a grenade with a waist: it bounces, and then it does not (spring_core, spring_eye)."""
    return join([turned([(0, 0), (0, .62), (.22, .78), (.42, 1.18), (.62, 1.24), (1.32, 1.24), (1.46, 1.12), (1.46, 0)], (0, 0, .42), 'z', 8), at(turned([(0, 0), (0, .62), (.22, .78), (.42, 1.18), (.62, 1.24), (1.32, 1.24), (1.46, 1.12), (1.46, 0)], (0, 0, .42), 'z', 8), (0, 0, 0), (180, 0, 0))])


def spring_core():
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-.95, .95), .034)
    v.add(v.lathe([(-.62, .60), (-.3, .82), (.3, .82), (.62, .60)]))
    for k in range(4):
        a = TAU * k / 4
        x, y = .82 * math.cos(a), .82 * math.sin(a)
        v.add(v.hull([(x + dx - y * w, y + dy + x * w, z) for dx, dy in ((0, 0), (.22 * math.cos(a), .22 * math.sin(a))) for w, z in ((.42, 0), (-.42, 0), (0, .78), (0, -.78))]), .03)
        v.cut(v.egg((1.08 * math.cos(a), 1.08 * math.sin(a), 0), (.30, .30, .20)), .03)
    return at(v.mesh(), (0, 0, 0), (0, 0, 0))


def spring_eye():
    return join([_egg((.86 * math.cos(TAU * k / 4), .86 * math.sin(TAU * k / 4), 0), (.20, .20, .15)) for k in range(4)])


def _egg(c, r):
    v, f, b = ball((0, 0, 0), 1.0, 18)
    return v * np.array(r, np.float32) + np.array(c, np.float32), f, b


def big_cell():
    """SJC1A0: a green one. It says nothing on it because nobody asked (cell_ends)."""
    return turned([(-1.55, 0), (-1.55, .80), (1.45, .80), (1.45, 0)], (0, 0, 0), 'z', 8)


def cell_ends():
    v = Mud((-1.1, 1.1), (-1.1, 1.1), (-2.1, 2.1), .034)
    for z0, z1 in ((-1.95, -1.42), (1.30, 1.95)):
        v.add(v.hull([(1.0 * math.cos(TAU * (k + .5) / 8), 1.0 * math.sin(TAU * (k + .5) / 8), z) for k in range(8) for z in (z0, z1)]), .0)
    for a in (0, 90, 180, 270):
        t = math.radians(a + 45)
        v.add(v.worm([(.90 * math.cos(t), .90 * math.sin(t), -1.5), (.90 * math.cos(t), .90 * math.sin(t), 1.5)], .11), .03)
    for k in range(4):
        v.cut(v.box((-.36 + .20 * k, -.24 + .20 * k), (-9, -.84), (1.50, 1.74), .02), .02)
    return v.mesh()


def power_ball():
    """WPWRA0: hangs in the air with four hooks round it (ball_hooks)."""
    return ball((0, 0, 0), 1.08, 40)


def ball_hooks():
    v = Mud((-2.15, 2.15), (-.62, .62), (-2.15, 2.15), .034)
    for k in range(4):
        a = TAU * k / 4
        d, n = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        v.add(v.egg(d * 1.72, (.24, .30, .24)), .04)
        for s in (1, -1):
            v.add(v.worm(C3(d * 1.72, d * 1.82 + n * s * .42, d * 1.62 + n * s * .82, d * 1.30 + n * s * .92), L(.17, .06, 22)), .05)
        v.add(v.worm([d * 1.62, d * 1.30], [.14, .04]), .04)
    return v.mesh()


def moon_globe():
    """ASPCT1: a glass ball with a night in it: a moon and two stars (globe_moon, globe_stand). Whoever lives in there is out."""
    return ball((0, 0, .42), 1.52, 40)


def globe_moon():
    def draw(b, m):
        K.cells(b, m, ['...####...', '..###.....', '.###......', '####......', '####......', '####......', '####......', '.###......', '..###.....', '...####...'], size=.20)
        for x, z in ((.55, .52), (.32, -.42)):
            for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                K._poly(b, m, K.box((x + i * .13 - .065, x + i * .13 + .065), (z + j * .13 - .065, z + j * .13 + .065)))
    v, f, b = fret(draw, 1.25, .09, y=0, vox=.026, edge=.02)
    v = v.copy()
    r = np.hypot(v[:, 0], v[:, 2])
    v[:, 1] += -np.sqrt(np.maximum(1.52 ** 2 - r ** 2, 0)) + .02
    return at((v, f, b), (0, 0, .42))


def globe_stand():
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-2.1, .2), .036)
    v.add(v.lathe([(-1.98, 1.30), (-1.80, 1.36), (-1.55, 1.05), (-1.30, .86), (-1.05, 1.02), (-.62, 1.28), (-.50, 1.24)])).cut(v.egg((0, 0, .42), (1.53, 1.53, 1.53)), .02)
    for k in range(8):
        a = TAU * k / 8
        v.cut(v.box(*[(q - .13, q + .13) for q in (1.24 * math.cos(a), 1.24 * math.sin(a))], (-1.90, -1.66), .02), .02)
    return v.mesh()


def saucer(vox=.034):
    """IQBSA0: a very small one (saucer_glass)."""
    v = Mud((-2.25, 2.25), (-2.25, 2.25), (-1.15, .7), vox)
    v.add(v.lathe([(-.62, .62), (-.45, 1.05), (-.12, 1.95), (.05, 2.10), (.20, 1.92), (.48, 1.05), (.55, .92)]))
    v.cut(v.hoop((0, 0, .04), 2.10, .05, 'z'), .02)
    for k in range(8):
        a = TAU * k / 8
        v.cut(v.egg((1.48 * math.cos(a), 1.48 * math.sin(a), .40), (.17, .17, .12)), .03)
    for k in range(3):
        a = TAU * k / 3 + .5
        v.add(v.rodx(0, 0, .0, 0, 0) if False else v.lathe([(-1.0, .20), (-.80, .26), (-.4, .22)], c=(.80 * math.cos(a), .80 * math.sin(a))), .05)
    return at(v.mesh(), (0, 0, 0), (24, 0, 0))


def saucer_glass():
    out = [turned([(.48, 0), (.48, .84)] + [(.48 + .70 * math.sin(t), .84 * math.cos(t)) for t in L(.05, math.pi / 2, 14)], (0, 0, 0), 'z', 32)]
    out += [ball((1.48 * math.cos(TAU * k / 8), 1.48 * math.sin(TAU * k / 8), .33), .13, 10) for k in range(8)]
    return at(join(out), (0, 0, 0), (24, 0, 0))


def pix_skull():
    """YSKUA0: the yellow key. Made of nothing but corners."""
    return pix(K.SKULL, size=.27, thick=.42, mirror=True, edge=.03)


def pix_teeth():
    return pix(['.######'] * 1 + ['#######'] * 6, size=.22, thick=.30, y=.10, mirror=True)


def pix_star():
    """HKL2A0: collect enough and let go."""
    return pix(K.STAR, size=.27, thick=.30, mirror=True, edge=.04)


def wave_frames():
    """SQV4A0: the shot itself, three squares deep, each one bigger."""
    out = []
    for r, w, y in ((.72, .16, -.75), (1.22, .18, .0), (1.80, .20, .75)):
        def draw(b, m, r=r, w=w):
            K._poly(b, m, K.box((-r, r), (-r, r))), K._poly(b, m, K.box((-r + w, r - w), (-r + w, r - w)), 0)
            for k in range(4):
                c, s = round(math.cos(TAU * k / 4)), round(math.sin(TAU * k / 4))
                K._poly(b, m, K.box((c * (r - w / 2) - w * .95, c * (r - w / 2) + w * .95), (s * (r - w / 2) - w * .95, s * (r - w / 2) + w * .95)))
        out.append(fret(draw, r + .25, .085, y=y, vox=.028, edge=.02))
    return at(join(out), (0, 0, 0), (10, 0, 22))


def merc_pack(vox=.036):
    """CABPA0: pink, two straps, one big button (pack_white)."""
    v = Mud((-1.75, 1.75), (-1.1, .95), (-1.75, 2.2), vox)
    v.add(v.box((-1.25, 1.25), (-.55, .72), (-1.5, .85), .14))
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.15, s * 1.60)), (-.45, .62), (-1.35, -.10), .10), .03)
        v.add(v.worm(C3((s * .92, .1, .7), (s * 1.05, .0, 1.35), (s * 1.02, .1, 2.0)), L(.24, .17, 15)), .05)
    v.cut(v.box((-1.0, 1.0), (-9, -.46), (.28, .62), .04), .03)
    v.add(v.box((-.72, .72), (-.72, -.5), (-1.02, .02), .10), .02).cut(v.box((-.42, .42), (-9, -.62), (-.78, -.22), .06), .03)
    return v.mesh()


def pack_white():
    v = Mud((-1.4, 1.4), (-.95, .1), (-1.7, 2.15), .034)
    v.add(v.box((-.35, .35), (-.80, -.55), (-.71, -.29), .06)).add(v.box((-.94, .94), (-.56, -.40), (.34, .56), .03)).add(v.box((-1.0, 1.0), (-.64, -.45), (-1.42, -1.22), .04))
    return join([v.mesh()] + [turned([(1.93, 0), (1.93, .24), (2.08, .26), (2.16, .16), (2.16, 0)], (s * 1.02, .1, 0), 'z', 8) for s in (1, -1)])


# ================================================================ on a gun
def snout():
    """BKSQS1: the lilac gun's nose: three hoods, each shorter than the last, and a hole right down it."""
    return bush([(0, .55), (0, 1.18), (.12, 1.26), (1.0, 1.26), (1.08, 1.10), (1.22, 1.10), (1.28, 1.20), (2.0, 1.14), (2.08, .98), (2.22, .98), (2.28, 1.08), (3.0, .98), (3.5, .84), (3.72, .74), (3.72, .56), (3.6, .52), (.3, .50)], n=12)


def snout_scoop():
    v = Mud((-.05, 2.9), (-1.0, 1.0), (.75, 1.75), .030)
    v.add(v.hull([(x, y, z) for x, w, z1 in ((.10, .74, 1.60), (1.05, .74, 1.60), (2.5, .42, 1.12)) for y in (w, -w) for z in (.85, z1)]))
    v.cut(v.hull([(x, y, z) for x, w, z0, z1 in ((-.3, .54, 1.22, 1.46), (1.0, .50, 1.22, 1.44)) for y in (w, -w) for z in (z0, z1)]), .02)
    for k in range(3):
        v.cut(v.box((1.22 + .32 * k, 1.36 + .32 * k), (-.30, .30), (1.30 - .10 * k, 9), .02), .02)
    return v.mesh()


def snout_ring():
    return bush([(3.42, .70), (3.42, .94), (3.62, .96), (3.80, .88), (3.80, .56), (3.62, .55)], n=12)


def wave_sight():
    """Top: the square the gun draws round what it is about to hit: four corners, four ticks, nothing in the way."""
    def draw(b, m):
        r = 1.30
        K._poly(b, m, K.box((-r, r), (-r, r))), K._poly(b, m, K.box((-r + .17, r - .17), (-r + .17, r - .17)), 0)
        for k in range(4):
            c, s = round(math.cos(TAU * k / 4)), round(math.sin(TAU * k / 4))
            K._poly(b, m, K.box((c * 1.14 - .22, c * 1.14 + .22), (s * 1.14 - .22, s * 1.14 + .22)))
            q = [c * .90 - abs(s) * .05, c * .90 + abs(s) * .05] if s else sorted((c * .95, c * .55))
            p = [s * .90 - abs(c) * .05, s * .90 + abs(c) * .05] if c else sorted((s * .95, s * .55))
            K._poly(b, m, K.box(q, p))
    return at(fret(draw, 1.45, .10, vox=.024, edge=.02), (0, 0, 1.95), FWD)


def wave_foot():
    v = Mud((-1.3, 1.3), (-.95, .95), (-.05, .95), .030)
    v.add(v.box((-1.15, 1.15), (-.58, .58), (0, .36), .05)).add(v.box((-.30, .30), (-.86, .86), (.28, .72), .05), .04)
    for x in (-.80, .80):
        v.add(v.rody(x, .18, .14, -.70, .70, .03), .02)
    for y in (-.40, 0, .40):
        v.cut(v.box((-9, 9), (y - .10, y + .10), (.44, .58), .02), .01)
    return v.mesh()


def wave_dot():
    return _at_block((0, 0, 1.95), .055)


def _at_block(c, r):
    return at(_block(r, r, r), c)


def option():
    """Side: it follows you about and does what you do."""
    return _egg((.35, 1.35, .12), (.78, .55, .55))


def option_hooks():
    v = Mud((-1.15, 1.95), (-.05, 2.25), (-1.15, 1.35), .030)
    v.add(v.box((-.70, 1.40), (0, .24), (-.55, .78), .05)).add(v.box((-.05, .75), (.15, .62), (-.24, .48), .05), .05)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        q = lambda r, y: (.35 + 1.25 * r * math.cos(a), y, .12 + r * math.sin(a))
        v.add(v.worm(C3(q(.25, .55), q(.72, .85), q(.80, 1.40), q(.42, 1.98)), L(.13, .05, 22)), .04)
    return v.mesh()


def _under(p):
    return at(p, (0, 0, 0))


_UK = [dict(to=(3.3, s * .34, -.86), turn=(0, 90, 0), scale=1.18) for s in (1, -1)]


def under_knives():
    return join([at(at(_knife(3.4), (0, 0, 0), (0, 0, 180)), **k) for k in _UK])


def under_hilts():
    return join([at(_hilt(), **k) for k in _UK])


def under_rack():
    v = Mud((.4, 3.8), (-.85, .85), (-1.45, .05), .032)
    v.add(v.box((.6, 3.2), (-.36, .36), (-.35, 0), .05))
    for x in (1.95, 2.95):
        v.add(v.box((x - .20, x + .20), (-.74, .74), (-1.25, -.10), .08), .03)
        for s in (1, -1):
            v.cut(v.rodx(s * .34, -.86, .25, x - 9, x + 9), .02)
    return v.mesh()


def lob_tube():
    """Under: a square blue box that throws the grenades with the waist (lob_mouth, lob_nade)."""
    v = Mud((-.1, 4.7), (-1.15, 1.15), (-2.45, .05), .034)
    v.add(v.hull([(x, y, z) for x, k in ((.35, .90), (.6, 1.0), (3.4, 1.0), (3.8, .92)) for y, z in ((-.95 * k, -.72), (.95 * k, -.72), (.95 * k, -1.9), (-.95 * k, -1.9), (.55 * k, -.30), (-.55 * k, -.30), (.55 * k, -2.32), (-.55 * k, -2.32))]))
    v.add(v.box((.4, 3.2), (-.36, .36), (-.5, 0), .05), .03).cut(v.rodx(0, -1.31, .72, 1.4, 9), .03)
    for k in range(4):
        for s in (1, -1):
            v.cut(v.box((1.0 + .36 * k, 1.18 + .36 * k), sorted((s * .88, s * 9)), (-1.65, -.95), .03), .02)
    return v.mesh()


def lob_mouth():
    return bush([(3.62, .70), (3.62, 1.02), (3.80, 1.08), (4.35, 1.08), (4.48, .98), (4.48, .74)], to=(0, 0, -1.31), n=8)


def lob_nade():
    return at(join([spring_shell()]), (2.9, 0, -1.31), (0, 90, 0), scale=.54)


def lob_eye():
    return at(spring_core(), (2.9, 0, -1.31), (0, 90, 0), scale=.54)


_CELL = dict(to=(0, 0, -2.35), scale=.98)


def mag_cell():
    return at(big_cell(), **_CELL)


def mag_ends():
    v = Mud((-1.25, 1.25), (-1.0, 1.0), (-.9, .1), .032)
    v.add(v.box((-1.1, 1.1), (-.74, .74), (-.62, 0), .07)).cut(v.box((-.88, .88), (-.48, .48), (-.4, 9), .03), .02)
    return join([v.mesh(), at(cell_ends(), **_CELL)])


def _hang(p):
    return at(p, (.0, 0, -2.25), (0, 5, 180))


def charm_star():
    """It never fills all the way."""
    return _hang(pix(K.STAR, size=.175, thick=.17, mirror=True, edge=.03, vox=.022))


def charm_back():
    return _hang(pix(['.......#', '......##', '.....###', '....####', '########', '########', '.#######', '..######', '..######', '.#######', '.#######', '.####...', '.###....'], size=.205, thick=.11, mirror=True, edge=.02, vox=.024))


def charm_chain():
    return join([at(ring(.24, .05), (0, 0, -.25)), tube([(0, 0, -.45), (.01, 0, -.95)], .045, 8)] + [_at_block((.0, 0, z), .085) for z in (-.60, -.84)])


SHEET = dict(dome=(dome, 'arti_dome', 0), helm=(helm, 'telos_blue', 0), boot=(boot, 'moon_boot', 0), shoulder=(shoulder, 'plate_gold', 0), merc_pack=(merc_pack, 'pack_magenta', 0), wreck_head=(wreck_head, 'hammer_navy', 0), square_flask=(square_flask, 'holy_blue', 0), twin_knives=(twin_knives, 'knife_dawn', 0),
             spring_shell=(spring_shell, 'lance_blue', 0), big_cell=(big_cell, 'cell_green', 0), power_ball=(power_ball, 'arti_dome', 0), moon_globe=(moon_globe, 'band_red', 0), saucer=(saucer, 'moon_boot', 0), pix_skull=(pix_skull, 'plate_gold', 0), pix_star=(pix_star, 'wave_amber', 0), wave_frames=(wave_frames, 'wave_amber', 0))
WITH = dict(dome=[('dome_collar', dome_collar, 'moon_boot'), ('dome_crack', dome_crack, 'chip_black')], helm=[('helm_jaw', helm_jaw, 'jaw_mauve'), ('helm_slot', helm_slot, 'chip_black'), ('helm_wave', helm_wave, 'zap_violet')], boot=[('boot_sole', boot_sole, 'chip_black'), ('boot_strip', boot_strip, 'cell_green')], shoulder=[('shoulder_rim', shoulder_rim, 'cowl_teal')],
            merc_pack=[('pack_white', pack_white, 'solar_white')], wreck_head=[('wreck_band', wreck_band, 'band_red'), ('wreck_haft', wreck_haft, 'lance_blue')], square_flask=[('flask_frame', flask_frame, 'solar_white')], twin_knives=[('hilt_blue', hilt_blue, 'lance_blue'), ('hilt_red', hilt_red, 'rizer_red')],
            spring_shell=[('spring_core', spring_core, 'cowl_teal'), ('spring_eye', spring_eye, 'option_fire')], big_cell=[('cell_ends', cell_ends, 'chip_black')], power_ball=[('ball_hooks', ball_hooks, 'moon_boot')], moon_globe=[('globe_moon', globe_moon, 'solar_white'), ('globe_stand', globe_stand, 'chip_black')],
            saucer=[('saucer_glass', saucer_glass, 'meta_sky')], pix_skull=[('pix_teeth', pix_teeth, 'chip_black')])

# what this mod puts on a gun. fires: its own bouncing grenade, so its set needs the mod under it
ATTACH = dict(
    LilacSnout=dict(tag='Lilac Snout', place='muzzle', size=2, does=dict(hurt=1.2, kick=.95, long=3.7), parts=[('nose', snout, 'halken_lilac', 0.0), ('scoop', snout_scoop, 'lance_blue', 0.0), ('ring', snout_ring, 'solar_white', 0.0)]),
    WaveSight=dict(tag='Square Wave Sight', place='top', size=2, does=dict(sight=(0, 0, 1.95)), parts=[('frame', wave_sight, 'wave_amber', 0.0), ('foot', wave_foot, 'chip_black', 0.0)]),
    Option=dict(tag='Option', place='side', size=2, does=dict(light=1), parts=[('ball', option, 'option_fire', 0.0), ('hooks', option_hooks, 'moon_boot', 0.0)]),
    HunterPair=dict(tag="Hunter's Pair", place='under', size=2, does=dict(blade=85), parts=[('blades', under_knives, 'knife_dawn', 0.0), ('hilts', under_hilts, 'rizer_red', 0.0), ('rack', under_rack, 'chip_black', 0.0)]),
    WaistLobber=dict(tag='Waist Lobber', place='under', size=3, does=dict(fires='GibsonGrenade', ammo='RocketAmmo', use=1, wait=24), parts=[('box', lob_tube, 'lance_blue', 0.0), ('mouth', lob_mouth, 'cowl_teal', 0.0), ('nade', lob_nade, 'band_red', 0.0), ('core', lob_eye, 'cowl_teal', 0.0)]),
    GreenCell=dict(tag='Green Cell', place='magazine', size=2, does=dict(more=40), parts=[('cell', mag_cell, 'cell_green', 0.0), ('ends', mag_ends, 'chip_black', 0.0)]),
    StarMeter=dict(tag='Special, Not Ready', place='charm', size=1, does={}, parts=[('star', charm_star, 'wave_amber', 0.0), ('back', charm_back, 'chip_black', 0.0), ('chain', charm_chain, 'solar_white', 0.0)]))
