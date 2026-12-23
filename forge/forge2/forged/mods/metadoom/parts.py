"""MetaDoom's own fittings, sculpted: one of everything out of every Doom, the way its codex shows them. Only its own.
In cm, facing -y, up +z, middle at 0. ATTACH: what it would put on a gun, standing as forge2/mounts.py says (x ahead, y left, z up)."""
import math

import numpy as np

from ...kit import bin as B
from ...kit.bin import at, tube
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay

C3 = lambda *P: spline(np.asarray(P, float), 7)
TAU = 2 * math.pi


def ball(c, r, n=26):
    return turned([(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=c, n=n * 2)


def ring(r, n=56, y=0.0):
    return np.array([(r * math.cos(t), y, r * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)])


# ---------------------------------------------------------------- hell's shelf
def heart(vox=.030):
    """The heart they keep time in: the stumps of its vessels, and three faces that were in it already."""
    v = Clay((-1.75, 1.75), (-1.5, 1.45), (-1.95, 2.35), vox)
    e, w = v.egg, v.worm
    v.add(e((-.22, 0, .35), (1.28, 1.15, 1.12), turn=18))
    v.add(e((.12, -.05, -.65), (.98, .95, 1.12), turn=-20), .35)
    v.add(e((.62, .05, .75), (.74, .80, .66)), .30)
    for P, r in ((((-.55, .1, 1.1), (-.70, .1, 1.65), (-.55, .1, 2.10)), .34), (((.15, .15, 1.1), (.25, .1, 1.7), (.62, .0, 2.12)), .30), (((.9, .1, .9), (1.25, .15, 1.30), (1.45, .1, 1.62)), .22), (((-1.0, .3, .5), (-1.40, .35, .85), (-1.55, .3, 1.2)), .19)):
        q = C3(*P)
        v.add(w(q, np.linspace(r * 1.25, r, len(q))), .14)
        d = q[-1] - q[-3]
        v.cut(w([q[-1] - d * 2.2, q[-1] + d * 4], r * .62), .05)
    for (x, y, z), s, t in (((-.42, -1.0, .42), .62, 12), ((.42, -.88, -.62), .52, -16), ((.95, -.55, .62), .34, -30)):          # faces, screaming quietly
        c, k = math.cos(math.radians(t)), math.sin(math.radians(t))
        p = lambda a, b, q=0.0: (x + s * (a * c - b * k), y + q * s, z + s * (a * k + b * c))
        v.add(e(p(0, 0, .28), (s * .78, s * .55, s * .98), turn=t), .14)
        for h in (1, -1):
            v.cut(e(p(h * .30, .18, -.30), (s * .20, s * .34, s * .17), turn=t - h * 14), .06)
            v.add(w([p(h * .08, .32, -.26), p(h * .34, .46, -.22), p(h * .62, .28, -.02)], s * .085), .06)
        v.add(w([p(0, .30, -.26), p(0, -.02, -.42)], [s * .06, s * .10]), .06)
        v.cut(e(p(0, -.46, -.26), (s * .22, s * .42, s * .30), turn=t), .07)
    for P in (((-1.2, -.35, -.10), (-.75, -.88, -.30), (-.35, -1.0, -.85), (-.10, -.95, -1.45)), ((.20, -1.0, .15), (.55, -.95, .10), (1.05, -.55, -.10), (1.15, -.2, -.6)), ((-.9, -.6, 1.05), (-.2, -1.0, 1.15), (.25, -.85, 1.0))):
        q = C3(*P)
        v.add(w(q, np.linspace(.085, .04, len(q))), .06)
    return v.mesh()


def soul_box(vox=.030):
    """Not a box: something shut. Plates and rivets, and one of the ones inside has got its face halfway out."""
    v = Clay((-1.75, 1.75), (-2.25, 1.75), (-1.75, 1.75), vox)
    e, w = v.eggs, v.worms
    v.add(v.box((-1.5, 1.5), (-1.5, 1.5), (-1.5, 1.5), .10))
    for ax in range(3):                                                                                     # its seams, one round each way
        d = [v.X, v.Y, v.Z]
        a, b_ = [d[i] for i in range(3) if i != ax]
        rim = np.maximum(np.abs(a), np.abs(b_)) - np.float32(1.24)
        face = np.abs(d[ax]) - np.float32(1.40)
        v.cut(np.broadcast_to(np.minimum(np.minimum(.035 - np.abs(rim), face), 9), v.F.shape), .02)
    for x in (-1.36, 1.36):
        for z in (-1.36, 1.36):
            v.add(v.egg((x, -1.5, z), (.13, .10, .13)), .02)
            v.add(v.egg((x, 1.5, z), (.13, .10, .13)), .02)
            v.add(np.maximum(v.egg((1.5, x, z), (.10, .13, .13)), v.egg((-1.5, x, z), (.10, .13, .13))), .02)
            v.add(np.maximum(v.egg((x, z, 1.5), (.13, .13, .10)), v.egg((x, z, -1.5), (.13, .13, .10))), .02)
    v.cut(v.egg((0, -1.55, .08), (1.12, .28, 1.24)), .08)
    v.add(v.egg((.05, -1.42, .42), (.82, .62, .76)), .10)                                                   # brow
    v.add(v.egg((-.02, -1.50, -.36), (.50, .50, .62)), .16)
    v.add(w(C3((.10, -2.02, .16), (.40, -1.98, .24), (.72, -1.66, .10)), .10), .10)
    v.add(w(C3((.34, -1.86, -.30), (.62, -1.66, -.26), (.80, -1.45, -.05)), .12), .10)
    v.cut(e((.34, -2.02, -.06), (.23, .40, .20), turn=-12), .06)
    v.cut(np.maximum(e((.07, -2.06, -.46), (.07, .30, .13), turn=14), v.egg((0, -2.06, -.38), (.05, .3, .12))), .03)
    for i in range(4):
        x = .07 + .125 * i
        v.add(w([(x, -1.94 + .30 * x, -.72), (x, -1.92 + .32 * x, -.98)], [.066, .050]), .02)
    v.cut(v.worm(C3((.10, -2.05, 1.05), (.22, -2.06, .72), (.10, -2.04, .52), (.18, -2.1, .36)), .028), .02)
    return v.mesh()


def soul_blades(vox=.030):
    """The same cube awake: eleven hooked blades have come out of its corners and it is spinning."""
    v = Clay((-3.1, 3.1), (-.5, .5), (-3.1, 3.1), vox)
    r3 = 1.02
    for k in range(10):
        a = TAU * (k + .5) / 10
        c, s = math.cos(a), math.sin(a)
        f = lambda q, d: (q * c - d * s, q * s + d * c)
        P = [f(r3 * 1.0, -.26), f(1.6, -.10), f(2.05, .16), f(2.30, .52), f(3.0, .18), f(2.72, -.30), f(2.2, -.44), f(1.7, -.42), f(r3 * 1.0, -.46)]
        P = spline(P[:3], 6).tolist() + spline([P[2], P[3]], 4).tolist() + spline(P[4:], 6).tolist()
        d = v.side(P)
        v.add(v.plate(d, np.minimum(.15, .015 + d * .50), .01))
        for q in (1.75, 2.1, 2.42):
            v.cut(v.rody(*f(q, -.26 if q < 2.4 else -.02), .055, -9, 9), .01)
    v.add(v.box((-1.0, 1.0), (-.42, .42), (-1.0, 1.0), .08), .05)
    for q in (.62, -.62):
        for t in (.62, -.62):
            v.cut(v.box((q - .22, q + .22), (-9, -.34), (t - .22, t + .22), .04), .02)
    v.cut(v.rody(0, 0, .36, -9, 9), .03)
    return v.mesh()


def soul_fire():
    return join([ball((0, 0, 0), .40)])


def idol(vox=.030):
    """An old man cut out of rock by something with horns. The stone in his forehead was in the rock."""
    v = Clay((-2.55, 2.55), (-1.4, .75), (-1.85, 1.75), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .15), (1.42, .95, 1.42)))
    v.add(v.box((-1.05, 1.05), (-.55, .55), (-1.35, .3), .45), .4)
    v.add(w(C3((.10, -.98, .42), (.52, -.98, .62), (1.05, -.60, .78), (1.32, -.20, .55)), np.linspace(.23, .16, 22)), .12)        # a scowl
    v.add(w(C3((.12, -1.05, .28), (.55, -.98, .40), (1.0, -.62, .42)), .10), .05)
    v.cut(e((.55, -1.0, .08), (.30, .34, .13), turn=16), .06)
    v.add(e((.54, -.72, .06), (.24, .20, .12), turn=16), .03)
    v.add(v.worm([(0, -1.0, .30), (0, -1.22, -.22)], [.17, .26]), .12)
    v.add(e((.20, -1.05, -.26), (.17, .17, .13)), .06)
    v.cut(e((.13, -1.22, -.36), (.07, .12, .05)), .02)
    v.add(w(C3((.30, -.98, -.02), (.62, -.86, -.45), (.60, -.78, -.95)), np.linspace(.16, .08, 15)), .08)
    v.cut(v.worm(C3((-.62, -.86, -.72), (0, -1.12, -.56), (.62, -.86, -.72)), .085), .05)
    for k in range(9):                                                                                       # a beard of roots
        s = (k - 4) / 4
        P = C3((.55 * s, -.82 + .18 * abs(s), -.78), (.82 * s, -.62 + .2 * abs(s), -1.20), (.70 * s + .10 * math.sin(5 * k), -.42, -1.72 + .25 * abs(s)))
        v.add(v.worm(P, np.linspace(.20, .05, len(P))), .05)
    for q in (.95, 1.18, 1.38):
        v.cut(v.worm(C3((-.7, -.85 + .25 * (q - .9), q - .12), (-.2, -.98 + .4 * (q - .9), q + .03), (.2, -.98 + .4 * (q - .9), q - .02), (.7, -.85 + .25 * (q - .9), q - .10)), .035), .03)
    v.cut(v.egg((0, -1.02, .68), (.27, .30, .24)), .04)
    P = C3((1.10, .10, 1.0), (1.75, .05, 1.28), (2.25, -.10, 1.02), (2.28, -.30, .52), (1.95, -.48, .38))
    v.add(w(P, np.linspace(.36, .04, len(P))), .12)
    for i in range(3, len(P) - 7, 3):
        t = P[i + 1] - P[i - 1]
        t /= np.linalg.norm(t)
        r = np.interp(i / len(P), [0, 1], [.36, .04]) + .02
        u = np.cross(t, (0, 1, 0))
        u /= np.linalg.norm(u)
        q = np.array([P[i] + r * (math.cos(a) * u + math.sin(a) * np.cross(t, u)) for a in np.linspace(0, TAU, 14)])
        v.cut(w(q, .032), .02)
    return v.mesh()


def idol_eye():
    return ball((0, -.86, .68), .20)


def bent_eye():
    """An eye in wires, over a candle that lights when you look away. The wire."""
    out = []
    R = lambda q, j: q + np.random.default_rng(j).normal(0, .018, q.shape)
    A, D, E = (-1.0, 0, 1.15), (1.65, -.05, .1), (-.85, .05, -1.45)
    for j, P in enumerate((((-1.62, .05, 1.52), A, (.45, -.12, .78), D), (D, (.4, .14, -.60), (-.3, .06, -1.05), E), ((-.62, .0, -1.62), (-1.02, -.10, -.4), (-1.18, .1, .5), (-.95, 0, 1.50)))):
        q = R(C3(*P), j)
        out.append(tube(spline(q, 3), .095, 10))
    t = np.linspace(0, TAU, 60, endpoint=False)
    out.append(tube(np.c_[-.05 + 1.22 * np.cos(t) * (1 + .06 * np.sin(3 * t)), .13 * np.sin(4 * t + 1), -.05 + 1.22 * np.sin(t)], .075, 10, close=True))
    return join(out)


def bent_eye_ball(vox=.026):
    v = Clay((-1.05, 1.05), (-.75, .6), (-.75, .75), vox)
    v.add(v.egg((0, .05, 0), (.86, .46, .50)))
    v.add(v.worm(C3((-.86, -.12, 0), (-.35, -.36, .36), (.35, -.36, .36), (.86, -.12, .0)), .11), .06)
    v.add(v.worm(C3((-.86, -.12, 0), (-.35, -.36, -.32), (.35, -.36, -.32), (.86, -.12, .0)), .10), .06)
    v.cut(v.egg((0, -.42, .01), (.52, .22, .24)), .03)
    return v.mesh()


def bent_eye_iris(vox=.022):
    v = Clay((-.55, .55), (-.55, .1), (-.35, .35), vox)
    v.add(v.egg((0, -.18, .01), (.48, .22, .26)))
    v.cut(v.egg((0, -.42, .01), (.055, .20, .20)), .02)
    for k in range(18):
        a = TAU * k / 18
        v.cut(v.worm([(.10 * math.cos(a), -.42, .08 * math.sin(a)), (.30 * math.cos(a), -.34, .18 * math.sin(a))], .012), .005)
    return v.mesh()


def branch():
    """The candlestick: three arms on one twisted stem, on a foot like a heap of coins."""
    out = []
    s = np.linspace(-1.55, .85, 120)
    for k in range(2):
        a = s * 4.6 + math.pi * k
        out.append(tube(np.c_[.115 * np.cos(a), .115 * np.sin(a), s], .135, 12))
    for x in (-1, 1):
        out.append(tube(C3((0, 0, .75), (x * .45, 0, .62), (x * .95, 0, .82), (x * 1.05, 0, 1.28)), np.linspace(.15, .11, 22), 14))
        out.append(ball((x * .52, -.02, .64), .17, 14))
    out.append(ball((0, 0, .80), .28, 18))
    cup = lambda x, z: turned([(z, 0), (z, .10), (z + .08, .14), (z + .16, .33), (z + .30, .36), (z + .30, .28), (z + .20, .24), (z + .20, 0)], at=(x, 0, 0), axis='z', n=36)
    out += [cup(-1.05, 1.24), cup(1.05, 1.24), tube([(0, 0, .8), (0, 0, 1.62)], .12, 12), cup(0, 1.55)]
    for k in range(8):
        a = TAU * k / 8
        out.append(at(ball((0, 0, 0), .34, 14), (.52 * math.cos(a), .52 * math.sin(a), -1.78), scale=1))
    out.append(turned([(-2.02, 0), (-2.02, .84), (-1.92, .86), (-1.80, .60), (-1.60, .30), (-1.5, .22), (-1.5, 0)], axis='z', n=48))
    return join(out)


def branch_wax(vox=.024):
    out = []
    for x, z, h in ((-1.05, 1.44, .55), (0, 1.75, .70), (1.05, 1.44, .42)):
        v = Clay((-.32, .32), (-.32, .32), (-.05, h + .22), vox)
        v.add(v.capsule((0, 0, .12), (0, 0, h - .12), .20))
        v.cut(v.egg((0, 0, h + .10), (.15, .15, .12)), .03)
        v.add(v.worm([(.16, -.08, h - .02), (.21, -.11, h * .5)], [.05, .06]), .03)
        out.append(at(v.mesh(), (x, 0, z)))
    return join(out)


def branch_flames():
    out = []
    for x, z in ((-1.05, 2.12), (0, 2.58), (1.05, 1.99)):
        P = C3((x, 0, z - .15), (x - .02, 0, z + .08), (x + .06, 0, z + .42))
        out.append(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.03, .11, .004]), 14))
    return join(out)


def shrine(vox=.026):
    """The gilt case a child's water pistol is kept in, because somebody found out what it does."""
    v = Clay((-1.35, 1.35), (-.75, .62), (-2.15, 2.4), vox)
    arch = lambda w, z0, z1, tip: [(-w, z0), (-w, z1)] + spline([(-w, z1), (-w * .66, z1 + (tip - z1) * .62), (0, tip)], 8).tolist() + spline([(0, tip), (w * .66, z1 + (tip - z1) * .62), (w, z1)], 8).tolist() + [(w, z0)]
    v.add(v.plate(arch(1.08, -1.9, .75, 1.78), .48, .06))
    v.cut(v.meet(np.broadcast_to(v.side(arch(.72, -1.55, .62, 1.38))[:, None, :], v.F.shape), np.broadcast_to(.26 - v.Y, v.F.shape)), .04)
    v.add(v.box((-1.25, 1.25), (-.66, .55), (-2.08, -1.82), .06), .03)
    v.add(v.box((-1.16, 1.16), (-.58, .5), (-1.80, -1.62), .05), .02)
    for s in (1, -1):
        z = np.linspace(-1.6, .72, 80)
        for k in range(2):
            a = z * 6.5 + math.pi * k
            v.add(v.worm(np.c_[s * .92 + .055 * np.cos(a), -.50 + .055 * np.sin(a), z], .085), .02)
        for q in (-1.60, .74):
            v.add(v.egg((s * .92, -.50, q), (.19, .19, .10)), .03)
        P = spline([(s * 1.20, .82), (s * .76, 1.40), (0, 1.95)], 8)
        v.add(v.worm(np.c_[P[:, 0], 0 * P[:, 0] - .46, P[:, 1]], .10), .03)
        for k in (4, 8, 12):
            v.add(v.egg((P[k][0] + s * .09, -.46, P[k][1] + .09), (.10, .12, .10)), .03)
    v.add(v.worm([(0, 0, 1.75), (0, 0, 2.32)], .055), .04)
    v.add(v.worm([(-.17, 0, 2.14), (.17, 0, 2.14)], .05), .02)
    return v.mesh()


def shrine_pistol(vox=.024):
    v = Clay((-.65, .65), (-.40, .30), (-1.35, .95), vox)
    P = [(-.17, .88), (.0, .88), (.02, .42), (.17, .30), (.17, -.42), (.42, -1.02), (.12, -1.20), (-.15, -.62), (-.20, -.30), (-.20, .32)]
    v.add(v.plate(P, .16, .07, y=-.02))
    v.add(v.egg((.0, -.08, .02), (.12, .16, .28)), .03)
    v.add(v.worm(C3((-.20, 0, -.28), (-.40, 0, -.38), (-.36, 0, -.62), (-.16, 0, -.62)), .035), .02)
    return v.mesh()


# ---------------------------------------------------------------- the base's shelf
def reel(vox=.030):
    """The super shotgun's hook: a drum of chain, a spring that takes it back, and the thing on the end."""
    v = Clay((-2.4, .9), (-1.0, 1.0), (-1.15, 1.15), vox)
    v.add(v.rody(-1.1, 0, 1.02, -.62, .62, .08))
    v.cut(v.meet(np.broadcast_to(np.minimum(np.hypot(v.X + 1.1, v.Z) - .62, 9), v.F.shape), np.broadcast_to(.40 - np.abs(v.Y), v.F.shape)), .03)
    for k in range(5):
        a = TAU * k / 5
        for s in (1, -1):
            v.cut(v.rody(-1.1 + .64 * math.cos(a), .64 * math.sin(a), .17, *sorted((s * .45, s * 2))), .03)
    v.add(v.rody(-1.1, 0, .24, -.86, .86, .06), .04)
    v.add(v.rodx(0, 0, .40, -.35, .75, .06), .06)
    v.cut(v.rodx(0, 0, .25, -.1, 9), .03)
    return v.mesh()


def reel_chain():
    t = np.linspace(0, 5 * TAU, 260)
    q = np.c_[-1.1 + .74 * np.cos(t), np.linspace(-.30, .30, 260), .74 * np.sin(t)]
    return join([B.chain(q, .36, .055), B.chain([(.5, 0, 0), (1.55, 0, 0)], .38, .058)])


def reel_hook(vox=.024):
    v = Clay((1.2, 3.5), (-1.0, 1.0), (-1.15, 1.15), vox)
    v.add(v.capsule((1.55, 0, 0), (2.15, 0, 0), .20))
    v.add(v.rodx(0, 0, .30, 1.62, 1.92, .05), .03)
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        P = C3((2.05, 0, 0), (2.85, .18 * c, .18 * s), (3.15, .62 * c, .62 * s), (2.65, .90 * c, .90 * s), (2.32, .84 * c, .84 * s))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [.17, .14, .012])), .06)
    return v.mesh()


def siphon(vox=.028):
    """A red orb held by six grey claws. It is thirsty."""
    v = Clay((-1.7, 1.7), (-1.55, 1.55), (-1.75, 1.75), vox)
    for k in range(6):
        a = TAU * k / 6
        c, s = math.cos(a), math.sin(a)
        for z in (1, -1):
            if (k + (z > 0)) % 2:
                P = C3((.25 * c, .25 * s, z * 1.45), (.95 * c, .95 * s, z * 1.12), (1.40 * c, 1.40 * s, z * .35), (1.34 * c, 1.34 * s, -z * .32), (1.24 * c, 1.24 * s, -z * .55))
                v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .4, 1], [.24, .21, .02])), .06)
    for z in (1, -1):
        v.add(v.meet(np.broadcast_to(.62 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(.17 - np.abs(v.Z - z * 1.42), v.F.shape), .06), .06)
        v.cut(v.meet(np.broadcast_to(np.minimum(.42 - np.hypot(v.X, v.Y), np.hypot(v.X, v.Y) - .24), v.F.shape), np.broadcast_to(z * v.Z - 1.50, v.F.shape)), .02)
    return v.mesh()


def siphon_orb():
    return ball((0, 0, 0), 1.17, 40)


def claw_mine(vox=.028):
    """The kinetic mine: it lands on four feet, opens one eye and picks who."""
    v = Clay((-2.2, 2.2), (-.85, .75), (-2.2, 2.2), vox)
    v.add(v.rody(0, 0, 1.18, -.34, .32, .16))
    v.cut(v.rody(0, 0, .84, -9, -.22), .04)
    for k in range(4):
        a = k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        f = lambda q, d: (q * c - d * s, q * s + d * c)
        v.add(v.plate([f(.95, -.42), f(1.55, -.30), f(1.98, -.24), f(1.98, .24), f(1.55, .30), f(.95, .42)], .30, .08), .05)
        v.cut(v.plate([f(1.25, -.10), f(1.80, -.08), f(1.80, .08), f(1.25, .10)], .20, 0, y=-.38), .03)
        q = f(1.86, 0)
        P = C3((q[0], .12, q[1]), (*np.array(f(2.08, 0))[[0]], .38, f(2.08, 0)[1]), (f(1.90, 0)[0], .70, f(1.90, 0)[1]))
        v.add(v.worm(P, np.linspace(.15, .012, len(P))), .04)
        b = a + math.pi / 4
        v.cut(v.worm([(1.0 * math.cos(b), -.40, 1.0 * math.sin(b)), (1.25 * math.cos(b), -.36, 1.25 * math.sin(b))], .07), .02)
    return v.mesh()


def claw_mine_eye(vox=.024):
    v = Clay((-.9, .9), (-.62, .1), (-.9, .9), vox)
    v.add(v.meet(v.egg((0, .02, 0), (.84, .52, .84)), np.broadcast_to(.05 - v.Y, v.F.shape)))
    v.cut(v.egg((0, -.52, 0), (.62, .16, .13)), .03)
    return v.mesh()


def claw_mine_slit():
    v = Clay((-.65, .65), (-.52, -.1), (-.16, .16), .022)
    return v.add(v.egg((0, -.34, 0), (.58, .10, .105))).mesh()


def goggles(vox=.030, through=False):
    """The light amp visor: two lamps for eyes in a welded frame, and one more in the middle for no reason."""
    v = Clay((-2.35, 2.35), (-1.05, .95), (-1.0, 1.15), vox)
    y = (-.62 + .20 * (np.abs(v.x) / 1.8) ** 2 * 1.6).astype(np.float32)[:, None, None]
    d = v.side(spline([(-1.95, -.30), (-1.95, .55), (-1.2, .72), (0, .60), (1.2, .72), (1.95, .55), (1.95, -.30), (1.3, -.72), (.55, -.66), (.0, -.12), (-.55, -.66), (-1.3, -.72)], 5, closed=True))
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y, .45 - v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .10))
    for s in (1, -1):
        v.cut(v.box(sorted((s * .42, s * 1.58)), (-9, 9 if through else -.12), (-.42, .34), .10), .04)
        v.add(v.box(sorted((s * .95, s * 1.45)), (-.40, .30), (.62, .98), .10), .06)
        v.add(v.box(sorted((s * 1.85, s * 2.22)), (-.25, .82), (-.24, .40), .08), .05)
        v.cut(v.box(sorted((s * 1.98, s * 2.10)), (.45, .70), (-9, 9), .02), .02)
        for z in (-.42, .52):
            v.add(v.rody(s * 1.76, z, .09, -.52, 0, .03), .02)
    v.cut(v.box((-.26, .26), (-9, -.40), (.28, .48), .04), .02)
    return v.mesh()


def goggles_glass(eyes=(1, -1)):
    out = []
    for s in eyes:
        v = Vol(tuple(sorted((s * .30, s * 1.70))), (-.52, .05), (-.55, .48), .026)
        y = (-.32 + .12 * ((v.x - s * 1.0) / .6) ** 2).astype(np.float32)[:, None, None]
        v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y, -.02 - v.Y), v.F.shape), v.box(tuple(sorted((s * .44, s * 1.56))), (-9, 9), (-.40, .32), .10), .03))
        out.append(v.mesh())
    return join(out)


def goggles_lamp():
    v = Vol((-.32, .32), (-.62, -.2), (.22, .54), .022)
    return v.add(v.box((-.22, .22), (-.50, -.3), (.31, .45), .04)).mesh()


def bottle(vox=.032):
    """The fire extinguisher: the only thing here that was made to save anybody. Its red."""
    v = Clay((-.95, .95), (-.95, .95), (-2.35, 1.45), vox)
    q = np.hypot(v.X, v.Y)
    rr = np.interp(v.z, [-2.25, -2.1, -2.0, .55, .85, 1.12, 1.22, 1.36], [.70, .82, .84, .84, .74, .42, .30, .30]).astype(np.float32)[None, None, :]
    v.add(v.meet(np.broadcast_to(rr - q, v.F.shape), np.broadcast_to(np.minimum(v.Z + 2.25, 1.36 - v.Z), v.F.shape), .05))
    v.cut(v.meet(np.broadcast_to(q - .815, v.F.shape), np.broadcast_to(.62 - np.abs(v.Z + .70), v.F.shape)), .01)                     # where the label goes
    v.cut(v.worm([(.82 * math.cos(t), .82 * math.sin(t), -1.98) for t in np.linspace(0, TAU, 50)], .03), .01)
    return v.mesh()


def bottle_label():
    return turned([(-1.29, .78), (-1.29, .822), (-.11, .822), (-.11, .78)], axis='z', n=72)


def bottle_valve(vox=.026):
    v = Clay((-1.75, 1.35), (-.95, .5), (-1.2, 2.4), vox)
    v.add(v.capsule((0, 0, 1.2), (0, 0, 1.62), .25))
    v.add(v.box((-.42, .36), (-.20, .20), (1.42, 1.74), .05), .04)
    v.add(v.plate(spline([(-.35, 1.66), (.3, 1.72), (1.15, 1.58)], 8), .17, .05, width=.15), .03)
    v.add(v.plate(spline([(-.38, 1.80), (.2, 2.12), (1.05, 2.18)], 8), .18, .05, width=.15), .05)
    v.add(v.rody(-.02, 1.55, .23, -.46, 0, .04), .03)
    v.cut(v.rody(-.02, 1.55, .17, -9, -.40), .02)
    P = C3((-.38, 0, 1.56), (-1.05, 0, 1.42), (-1.32, -.05, .6), (-1.22, -.10, -.35))
    v.add(v.worm(P, .115), .03)
    v.add(v.worm([(-1.22, -.10, -.30), (-1.18, -.10, -1.02)], [.13, .30]), .04)
    v.cut(v.worm([(-1.20, -.10, -.75), (-1.16, -.10, -1.4)], [.05, .27]), .02)
    v.add(v.worm(ring(.17, 24, -.02) * (1, 1, 1) + (.62, 0, 1.93), .03), .01)
    return v.mesh()


def leash(vox=.026):
    """A dog collar with a bell-ring and a tag. What it is for has three heads."""
    v = Clay((-1.85, 1.95), (-1.65, 1.65), (-.42, .42), vox)
    q = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(.085 - np.abs(q - 1.42), v.F.shape), np.broadcast_to(.31 - np.abs(v.Z), v.F.shape), .05))
    for z in (.21, -.21):
        for k in range(44):
            a = TAU * k / 44
            v.cut(v.worm([(1.52 * math.cos(a), 1.52 * math.sin(a), z), (1.52 * math.cos(a + .08), 1.52 * math.sin(a + .08), z)], .024), .01)
    for k in range(9):                                                                                       # studs
        a = -math.pi / 2 + (k - 4) * .36
        if k != 4:
            v.add(v.capsule((1.46 * math.cos(a), 1.46 * math.sin(a), 0), (1.60 * math.cos(a), 1.60 * math.sin(a), 0), .10), .02)
    return v.mesh()


def leash_metal():
    r = at(B.ring(.30, .065), (0, -1.58, -.40), (0, 0, 20))
    v = Clay((-.75, .75), (-.2, .2), (-1.0, .55), .024)
    v.add(v.plate(spline([(-.40, .12), (-.52, .32), (-.26, .42), (0, .18), (.26, .42), (.52, .32), (.40, .12), (.22, -.02), (.22, -.42), (.40, -.55), (.52, -.76), (.26, -.86), (0, -.62), (-.26, -.86), (-.52, -.76), (-.40, -.55), (-.22, -.42), (-.22, -.02)], 5, closed=True), .07, .04))
    v.cut(v.rody(0, .02, .07, -9, 9), .01)
    return join([r, at(B.ring(.16, .045), (0, -1.60, -.72), (0, 0, 80)), at(v.mesh(), (0, -1.62, -1.10), (0, 0, 8), scale=.95)])


def ribs(vox=.034):
    """The front of the gun nobody made: a spine, five pairs of ribs shut round where the light comes out, all of it still attached."""
    v = Clay((-2.5, 2.6), (-1.55, 1.55), (-1.35, 1.75), vox)
    w = v.worm
    S_ = C3((-2.3, 0, .95), (-1.2, .06, 1.28), (.4, -.05, 1.34), (2.2, 0, 1.05))
    v.add(w(S_, np.linspace(.34, .20, len(S_))))
    for k in range(7):
        x = -2.0 + k * .62
        z = np.interp(x, S_[:, 0], S_[:, 2])
        v.add(v.egg((x, 0, z + .16), (.20, .16, .26)), .08)                                                    # knuckles of it
        v.cut(w([(x + .31, -.5, z + .2), (x + .31, .5, z + .2)], .07), .05)
    for k in range(5):
        x, s = -1.75 + k * .82, 1 - .07 * abs(k - 1.5)
        for q in (1, -1):
            P = C3((x, q * .15, 1.22), (x + .10, q * 1.02 * s, .95), (x + .26, q * 1.32 * s, .05), (x + .42, q * .98 * s, -.80), (x + .62, q * .22, -1.05 + .05 * k))
            v.add(w(P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [.21, .17, .055])), .09)
    for a, r, j in ((.6, .30, 0), (2.2, .26, 1), (3.7, .33, 2), (5.3, .28, 3)):                                  # what runs down the middle
        x = np.linspace(-2.35, 1.9, 40)
        q = .34 + .10 * np.sin(2.1 * x + j)
        v.add(w(np.c_[x, q * np.cos(a + .9 * x), .05 + q * np.sin(a + .9 * x)], r * (.62 + .2 * np.sin(1.8 * x + j))), .07)
    v.cut(v.rodx(0, .05, .20, .6, 9), .05)
    return v.mesh()


def deck(vox=.034):
    """A skateboard. The marine was in another game once; it had these."""
    v = Clay((-3.0, 3.0), (-.95, .95), (-.75, .70), vox)
    z = np.interp(np.abs(v.x), [0, 2.0, 2.4, 2.9], [0, .0, .10, .45]).astype(np.float32)[:, None, None] + .08 * (v.Y / .75) ** 2
    e = np.where(np.abs(v.X) > 2.1, .76 - np.hypot(np.abs(v.X) - 2.1, v.Y), .76 - np.abs(v.Y))
    v.add(v.meet(np.broadcast_to(e, v.F.shape), np.broadcast_to(.075 - np.abs(v.Z - z), v.F.shape), .035))
    for x in (1.55, 1.85, -1.55, -1.85):
        for y in (.22, -.22):
            v.cut(v.capsule((x, y, .10), (x, y, .6), .055), .01)
    return at(v.mesh(), turn=(-52, 0, 0))


def deck_trucks():
    out = []
    for x in (1.7, -1.7):
        v = Clay((x - .6, x + .6), (-.75, .75), (-.72, .05), .028)
        v.add(v.box((x - .36, x + .36), (-.34, .34), (-.16, -.02), .04))
        v.add(v.capsule((x, 0, -.10), (x, 0, -.34), .18), .08)
        v.add(v.capsule((x, -.62, -.42), (x, .62, -.42), .11), .10)
        out.append(at(v.mesh(), turn=(-52, 0, 0)))
    return join(out)


def deck_wheels():
    out = []
    for x in (1.7, -1.7):
        for s in (1, -1):
            w = turned([(-.17, 0), (-.17, .10), (-.13, .12), (-.17, .20), (-.12, .28), (.12, .28), (.17, .20), (.13, .12), (.17, .10), (.17, 0)], at=(x, s * .60, -.42), axis='y', n=36)
            out.append(at(w, turn=(-52, 0, 0)))
    return join(out)


def foot(vox=.024):
    """The rabbit's foot he still carries. It is not for luck."""
    v = Clay((-.75, .75), (-.95, .75), (-1.75, 1.45), vox)
    P = C3((0, .10, 1.15), (0, .16, .45), (0, .05, -.35), (0, -.18, -.95), (0, -.34, -1.20))
    v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .3, .7, 1], [.36, .42, .52, .42])))
    for x in (-.30, -.10, .10, .30):
        v.add(v.worm([(x, -.32, -1.05), (x * 1.15, -.46, -1.40)], [.20, .17]), .05)
    rng = np.random.default_rng(8)
    for _ in range(420):                                                                                      # fur, combed down
        i = rng.uniform(0, 1)
        k = int(i * (len(P) - 1))
        r = np.interp(i, [0, .3, .7, 1], [.36, .42, .52, .42])
        a = rng.uniform(0, TAU)
        p = P[k] + r * np.array([math.cos(a), math.sin(a), 0]) * .97
        v.add(v.worm([p, p + (.05 * math.cos(a), .05 * math.sin(a) - .04, -rng.uniform(.16, .30))], [.040, .010]), .035)
    return v.mesh()


def foot_cap():
    return join([turned([(.98, 0), (.98, .43), (1.05, .46), (1.12, .43), (1.42, .40), (1.52, .30), (1.60, .10), (1.62, 0)], at=(0, .12, 0), axis='z', n=48), at(B.ring(.17, .05), (0, .12, 1.74))])


def rack(vox=.030):
    """The rifle's micro-missiles, six to a side rack, with a lid that has gone missing."""
    v = Vol((-1.9, 1.9), (-1.05, 1.05), (-1.35, 1.35), vox)
    v.add(v.plate([(-1.65, -1.15), (1.35, -1.15), (1.70, -.80), (1.70, .80), (1.35, 1.15), (-1.65, 1.15), (-1.80, .7), (-1.80, -.7)], .85, .10))
    for y in (-.40, .40):
        for z in (-.72, 0, .72):
            v.cut(v.rodx(y, z, .30, -.2, 9), .03)
            v.cut(v.rodx(y, z, .18, -9, 9), .02)
    for x in (-1.25, -.65, -.05):
        for s in (1, -1):
            v.cut(v.plate([(x, -.70), (x + .30, .70)], .10, 0, width=.16, y=s * .85), .03)
    v.add(v.box((-1.5, .9), (-.40, .40), (1.05, 1.30), .06), .03)
    return v.mesh()


def rack_rockets():
    out = []
    for y in (-.40, .40):
        for z in (-.72, 0, .72):
            if (y, z) != (.40, .72):                                                                         # one of them has been used
                out.append(turned([(-.1, 0), (-.1, .23), (1.55, .23), (1.60, .26), (1.75, .26), (1.95, .19), (2.12, .07), (2.16, 0)], at=(0, y, z), n=30))
    return join(out)


# name: (its solid, its material on the sheet, blood 0)
SHEET = dict(heart=(heart, 'withered', 0), soul_box=(soul_box, 'soul_plate', 0), soul_blades=(soul_blades, 'soul_plate', 0), idol=(idol, 'idol_stone', 0), bent_eye=(bent_eye, 'wire_green', 0), branch=(branch, 'altar_gold', 0),
             shrine=(shrine, 'altar_gold', 0), ribs=(ribs, 'sinew', 0), reel=(reel, 'mars_steel', 0), siphon=(siphon, 'mars_steel', 0), claw_mine=(claw_mine, 'rail_chrome', 0), goggles=(goggles, 'base_olive', 0),
             bottle=(bottle, 'red_cylinder', 0), leash=(leash, 'red_cylinder', 0), rack=(rack, 'base_olive', 0), deck=(deck, 'mars_steel', 0), foot=(foot, 'fur', 0))
WITH = dict(soul_blades=[('soul_fire', soul_fire, 'soul_light')], idol=[('idol_eye', idol_eye, 'argent')], bent_eye=[('eye_ball', bent_eye_ball, 'sinew'), ('eye_iris', bent_eye_iris, 'soul_light')], branch=[('branch_wax', branch_wax, 'black_wax'), ('branch_flames', branch_flames, 'wick_gold')],
            shrine=[('shrine_pistol', shrine_pistol, 'toy_plastic')], reel=[('reel_chain', reel_chain, 'rail_chrome'), ('reel_hook', reel_hook, 'rail_chrome')], siphon=[('siphon_orb', siphon_orb, 'argent')],
            claw_mine=[('mine_eye', claw_mine_eye, 'plasma_blue'), ('mine_slit', claw_mine_slit, 'holy_water')], goggles=[('goggles_glass', goggles_glass, 'night_green'), ('goggles_lamp', goggles_lamp, 'argent')], bottle=[('bottle_label', bottle_label, 'old_label'), ('bottle_valve', bottle_valve, 'mars_steel')],
            leash=[('leash_metal', leash_metal, 'rail_chrome')], rack=[('rack_rockets', rack_rockets, 'red_cylinder')], deck=[('deck_trucks', deck_trucks, 'rail_chrome'), ('deck_wheels', deck_wheels, 'old_label')], foot=[('foot_cap', foot_cap, 'altar_gold')])


# ================================================================ what goes on a gun
def launcher(which):
    """The one the combat shotgun is issued with, if you are not disposable."""
    if which == 'shell':
        return turned([(-1.0, 0), (-1.0, .92), (3.2, .92), (3.7, .74), (4.05, .36), (4.12, 0)], at=(0, 0, -1.72), n=48)
    v = Clay((-4.4, 6.2), (-1.55, 1.55), (-3.6, .08), .036)
    v.add(v.box((-3.0, 3.0), (-.58, .58), (-.62, 0), .07))
    v.add(v.rodx(0, -1.72, 1.34, -1.6, 5.8, .10), .08)
    v.add(v.rodx(0, -1.72, 1.46, 5.1, 6.0, .10), .04)
    for i in range(6):
        v.cut(B._tube(v, 1.18, 9, .2 + i * .55, .46 + i * .55, 0, 0, -1.72), .03)
    v.add(v.plate([(-4.1, -.55), (-1.4, -.40), (-1.4, -2.95), (-2.6, -3.05), (-4.1, -2.1)], 1.05, .22), .10)
    v.add(v.plate(spline([(-3.1, -2.6), (-3.2, -3.15), (-2.7, -3.42), (-2.0, -3.40), (-1.55, -2.95)], 8), .20, .06, width=.20), .05)
    v.add(v.plate(spline([(-2.55, -2.9), (-2.42, -3.22)], 6), .13, .05, width=.20), .03)
    v.cut(v.rodx(0, -1.72, 1.02, -1.2, 9), .06)
    for s in (1, -1):
        v.cut(v.plate([(-3.7, -1.2), (-1.9, -1.2)], .12, 0, width=.34, y=s * 1.05), .04)
    return v.mesh()


def side_rack(which):
    f = lambda p: at(p, (.4, 1.25, 0), scale=1.15)
    if which == 'rockets':
        return f(rack_rockets())
    v = Vol((-1.7, 1.7), (-.02, .55), (-.75, .75), .034)
    v.add(v.box((-1.5, 1.5), (0, .5), (-.6, .6), .08))
    return join([f(rack()), v.mesh()])


def horn(vox=.032):
    """The cone off the extinguisher, on a collar: it puts the flash out, which is all it ever wanted to do."""
    v = Clay((-1.4, 5.4), (-1.85, 1.85), (-1.85, 1.85), vox)
    v.add(v.rodx(0, 0, 1.12, -1.2, .8, .10))
    for k in range(10):
        a = TAU * k / 10
        v.cut(v.capsule((-1.0, 1.18 * math.cos(a), 1.18 * math.sin(a)), (.4, 1.18 * math.cos(a), 1.18 * math.sin(a)), .13), .03)
    r = lambda x: np.interp(x, [.4, 1.2, 4.6, 5.1, 5.2], [.95, .86, 1.62, 1.74, 1.70])
    v.add(v.rodx(0, 0, r, .5, 5.2, .06), .10)
    for x in (1.6, 2.5, 3.4):
        q = r(x) + .02
        v.add(B._tube(v, q - .2, q + .07, x - .07, x + .07, .03), .04)
    v.cut(v.rodx(0, 0, .85, -9, 1.0), .05)
    v.cut(v.rodx(0, 0, lambda x: r(x) - .16, .9, 9), .04)
    return v.mesh()


def visor(which):
    """Half the night visor, snapped off at the nose and stood on a rail: one square eye to aim through, its wires still hanging out of the break."""
    Z = 1.78
    if which == 'glass':                                                                                     # what is left of the pane, all round the hole, and it still works
        v = Vol((.55, 1.0), (-1.0, 1.0), (.95, 2.6), .024)
        v.add(v.box((.68, .82), (-.80, .80), (Z - .60, Z + .60), .05))
        v.cut(v.box((-9, 9), (-.60, .60), (Z - .42, Z + .42), .10), .02)
        return v.mesh()
    if which == 'lamp':
        return join([tube([(.75, 0, Z - .62), (.75, 0, Z - .10)], [.075, .035], 10), turned([(-.07 * math.cos(a), .07 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], at=(.75, 0, Z), n=20),
                     turned([(.44, 0), (.44, .18), (.54, .18), (.64, .10), (.67, 0)], at=(0, 0, 2.72), n=24)])
    if which == 'wires':
        out = []
        for k, (z, L) in enumerate(((1.45, .9), (1.72, .55), (1.98, .75))):
            out.append(tube(C3((.25, -.95, z), (.20 - .1 * k, -1.45, z + .12), (-.05 - .15 * k, -1.62, z - .30), (-.25 + .3 * k, -1.50, z - .30 - L)), .062, 8))
        return join(out)
    v = Clay((-2.1, 1.75), (-1.55, 1.75), (-.02, 3.05), .032)
    v.add(v.box((-1.45, 1.25), (-.62, .62), (0, .36), .07))                                                  # its foot, and the hinge it tips on
    v.add(v.box((-.50, .50), (-.36, .36), (.2, 1.05), .10), .10)
    v.add(v.rody(0, .62, .30, -.52, .52, .05), .04)
    v.add(v.rody(0, .62, .15, -.74, .74, .04), .02)
    v.add(v.box((-.75, .95), (-1.0, 1.0), (Z - .80, Z + .80), .22), .05)                                     # the eye
    v.add(v.box((.70, 1.30), (-1.12, 1.12), (Z - .92, Z + .92), .20), .05)                                   # its welded front frame
    v.add(v.box((-1.75, -.60), (-.88, .88), (Z - .68, Z + .68), .28), .06)                                   # the rubber cup you put your eye to
    for x in (-1.55, -1.25, -.95):
        v.cut(v.meet(v.box((x - .06, x + .06), (-9, 9), (.8, 9)), -v.box((-9, 9), (-.80, .80), (Z - .60, Z + .60), .24)), .02)
    v.cut(v.box((-9, 9), (-.64, .64), (Z - .46, Z + .46), .14), .04)
    v.cut(v.box((.62, 9), (-.86, .86), (Z - .66, Z + .66), .12), .03)
    for y in (-.98, .98):
        for z in (Z - .78, Z + .78):
            v.add(v.rodx(y, z, .10, 1.2, 1.38, .03), .02)
    v.add(v.box((-.35, .62), (-.34, .34), (Z + .72, Z + 1.16), .10), .06)                                    # the lamp's house on top
    v.cut(v.rodx(0, 2.72, .22, .46, 9), .02)
    v.add(v.box((-.20, .50), (.9, 1.45), (Z - .36, Z + .36), .10), .05)                                      # where the strap went
    v.cut(v.box((-.02, .32), (1.12, 1.30), (-9, 9), .03), .02)
    v.add(v.box((-.30, .75), (-1.30, -.9), (Z - .55, Z + .45), .10), .06)                                    # the nose, and the break
    rng = np.random.default_rng(6)
    for k in range(9):
        x, z = rng.uniform(-.35, .8), rng.uniform(Z - .6, Z + .5)
        v.cut(v.egg((x, -1.36, z), (rng.uniform(.10, .2), rng.uniform(.10, .30), rng.uniform(.10, .2))), .03)
    v.cut(v.box((-.10, .52), (-9, -1.02), (Z - .38, Z + .28), .05), .03)
    return v.mesh()


def big_hook(which):
    """The hook, under the barrel, for whoever comes close enough."""
    f = lambda p: at(p, (1.0, 0, -1.62), scale=1.05)
    if which == 'chain':
        return f(reel_chain())
    if which == 'hook':
        return f(reel_hook())
    v = Vol((-1.9, 1.9), (-.7, .7), (-.72, .05), .034)
    v.add(v.box((-1.7, 1.7), (-.55, .55), (-.66, 0), .08))
    return join([f(reel()), v.mesh()])


def cell_mag(which):
    """An argent cell in a cage, sleeved over the bottom of the magazine."""
    f = lambda p: at(p, (0, 0, -1.55), scale=.98)
    if which == 'orb':
        return f(siphon_orb())
    v = Vol((-2.1, 2.1), (-1.45, 1.45), (-.75, 1.3), .034)
    v.add(v.box((-1.95, 1.95), (-1.32, 1.32), (-.28, 1.15), .12))
    v.cut(v.box((-1.62, 1.62), (-1.05, 1.05), (.0, 9), .06), .04)
    for x in (-1.2, 0, 1.2):
        v.cut(v.box((x - .26, x + .26), (-9, 9), (.35, .85), .06), .03)
    return join([f(siphon()), v.mesh()])


def lucky(which):
    if which == 'chain':
        return B.chain([(0, 0, .05), (0, 0, -1.55)], .42, .055)
    return at(dict(foot=foot, cap=foot_cap)[which](), (0, -.06, -2.95), (0, 0, 60), scale=.75)


P = lambda f, *a: (lambda: f(*a))
ATTACH = dict(
    launcher=dict(tag='Underslung Launcher', place='under', size=2, does=dict(fires='MetaShotgunGrenade', ammo='Shell', use=3, wait=30), parts=[('body', P(launcher, 'body'), 'mars_steel', 0), ('shell', P(launcher, 'shell'), 'base_olive', 0)]),
    micro=dict(tag='Micro-Missile Rack', place='side', size=2, does=dict(fires='MicroRocket', ammo='Clip', use=5, wait=10), parts=[('rack', P(side_rack, 'rack'), 'base_olive', 0), ('rockets', P(side_rack, 'rockets'), 'red_cylinder', 0)]),
    horn=dict(tag='Extinguisher Horn', place='muzzle', size=2, does=dict(quiet=.6, long=5, spread=.9), parts=[('horn', horn, 'mars_steel', 0)]),
    visor=dict(tag='Light Amp Sight', place='top', size=2, does=dict(sight=(.75, 0, 1.78), light=1), parts=[('frame', P(visor, 'frame'), 'base_olive', 0), ('glass', P(visor, 'glass'), 'night_green', 0), ('lamp', P(visor, 'lamp'), 'argent', 0), ('wires', P(visor, 'wires'), 'red_cylinder', 0)]),
    hook=dict(tag='Meat Hook', place='under', size=2, does=dict(blade=45), parts=[('reel', P(big_hook, 'reel'), 'mars_steel', 0), ('chain', P(big_hook, 'chain'), 'rail_chrome', 0), ('hook', P(big_hook, 'hook'), 'rail_chrome', 0)]),
    argent=dict(tag='Argent Cell', place='magazine', size=2, does=dict(more=20, hurt=1.1), parts=[('cage', P(cell_mag, 'cage'), 'mars_steel', 0), ('orb', P(cell_mag, 'orb'), 'argent', 0)]),
    lucky=dict(tag='Not for Luck', place='charm', size=1, does=dict(), parts=[('chain', P(lucky, 'chain'), 'altar_gold', 0), ('cap', P(lucky, 'cap'), 'altar_gold', 0), ('foot', P(lucky, 'foot'), 'fur', 0)]))
