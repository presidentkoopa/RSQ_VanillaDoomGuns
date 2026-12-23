"""Castlevania: Simon's Destiny's own fittings: what hangs, turns, burns and waits in its castle. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)                                       # made facing -y; now it faces -x, where the eye is


def candle(c, r=.20, tall=1.0, seed=0):
    """Tallow, burnt down crooked, with what ran off it."""
    g = np.random.default_rng(seed)
    out = [turned([(0, 0), (0, r * 1.15), (.06, r * 1.1), (tall * .5, r), (tall - .05, r * 1.02), (tall, r * .85), (tall - .07, r * .35), (tall - .07, 0)], c, 'z', 28)]
    for k in range(4):
        a, d = g.uniform(0, TAU), g.uniform(.25, .75) * tall
        p = np.array(c) + (r * 1.0 * math.cos(a), r * 1.0 * math.sin(a), tall - .04)
        out += [tube([p, p - (0, 0, d * .6), p - (0, 0, d)], [r * .16, r * .20, r * .27], 10), ball(p - (0, 0, d), r * .29, 10)]
    return join(out)


def flame(c, r=.20, tall=.62):
    P = np.array([(0, 0), (.12, .55), (.30, .95), (.48, .92), (.68, .58), (.86, .24), (1.0, .02)])
    v, f, b = turned([(z * tall, q * r) for z, q in spline(P, 5)], (0, 0, 0), 'z', 24)
    v = v.copy()
    v[:, 0] += .30 * r * np.sin(v[:, 2] / tall * 2.6) * (v[:, 2] / tall)                # it leans
    return (v + np.array(c, np.float32), f, b)


# ================================================================ the bell tower and the works
def bell(vox=.034):
    """The cathedral's: a flared lip, a waist, bands of dog-teeth, blind panels, three loops to hang it by. Hollow (bell_clapper)."""
    v = Mud((-2.1, 2.1), (-2.1, 2.1), (-2.15, 2.35), vox)
    out = spline([(-1.95, 1.90), (-1.80, 1.92), (-1.55, 1.70), (-1.0, 1.42), (-.2, 1.24), (.65, 1.12), (1.10, .98), (1.38, .66), (1.50, .20)], 6)
    v.add(v.lathe(np.vstack([out, [(1.52, 0)]])))
    for z, r, w in ((-1.62, 1.79, .07), (-1.30, 1.60, .05), (-.02, 1.23, .06), (.52, 1.17, .06), (1.06, 1.02, .05)):
        v.add(v.hoop((0, 0, z), r, w, 'z'), .03)
    for k in range(16):                                                                       # teeth between the bands
        a = TAU * k / 16
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.19 * c, 1.19 * s, .10), (1.15 * c, 1.15 * s, .42)], [.115, .03]), .03)
    for k in range(8):                                                                        # and tall panels under them
        a = TAU * (k + .5) / 8
        c, s = math.cos(a), math.sin(a)
        q = lambda z, d=0: (np.interp(z, out[:, 0], out[:, 1]) + .01) * np.array([math.cos(a + d), math.sin(a + d)])
        P = [(*q(z, d), z) for z, d in ((-1.12, -.27), (-.45, -.27), (-.22, 0), (-.45, .27), (-1.12, .27), (-1.12, -.27))]
        v.add(v.worm(P, .040), .03)
        v.add(v.egg((*q(-.72), -.72), (.13, .13, .20)), .04)
    for a in (0, 60, 120):
        t = L(0, math.pi, 14)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        v.add(v.worm(np.c_[.42 * np.cos(t) * c, .42 * np.cos(t) * s, 1.45 + .62 * np.sin(t)], .115), .05)
    v.cut(v.lathe([(-2.4, 1.86), (-1.95, 1.76), (-1.55, 1.52), (-1.0, 1.24), (.6, .93), (1.15, .66), (1.30, .1)]), .03)
    return v.mesh()


def bell_clapper():
    return join([tube([(0, 0, 1.2), (.05, -.08, -1.5)], .09, 12), turned([(-.42, 0), (-.40, .16), (-.22, .33), (.0, .37), (.22, .28), (.42, .10), (.5, 0)], (.05, -.08, -1.86), 'z', 32)])


def tower_clock():
    """The open dial: two rings, twelve numbers sawn out, the works seen through it."""
    def draw(b, m):
        K.dial(b, m, (0, 0), 1.30, 2.06, .13)
        K.cog(b, m, (0, 0), .60, 14, spokes=5)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            K._line(b, m, [(.58 * math.cos(a), .58 * math.sin(a)), (1.32 * math.cos(a), 1.32 * math.sin(a))], .10)
    return fret(draw, 2.25, .13)


def tower_hands():
    def draw(b, m):
        K.hand(b, m, (0, 0), math.radians(118), 1.72, .125), K.hand(b, m, (0, 0), math.radians(24), 1.18, .145)
    return fret(draw, 2.0, .06, y=-.30, more=lambda v: v.add(v.rody(0, 0, .19, -.62, .1, .05), .04))


def cog_wheel():
    """The one that carries you up: a heavy rim, studs in its teeth, slots cut in its web, bored for its shaft."""
    def draw(b, m):
        K.cog(b, m, (0, 0), 1.80, 14, .16)
        for k in range(5):
            a = TAU * k / 5 + .3
            K._line(b, m, [(1.08 * math.cos(t), 1.08 * math.sin(t)) for t in a + L(0, .85, 16)], .24, on=0)
        K._dot(b, m, (0, 0), .26, 0)

    def more(v):
        v.add(v.meet(v.hoop((0, -.26, 0), 1.58, .20), v.F * 0 + 9), .05), v.add(v.hoop((0, -.26, 0), .56, .13), .05)
        for k in range(14):
            a = TAU * k / 14
            v.add(v.egg((1.92 * math.cos(a), -.26, 1.92 * math.sin(a)), (.085, .08, .085)), .02)
        v.cut(v.rody(0, 0, .26, -9, 9), .03)
    return fret(draw, 2.25, .24, more=more)


def cog_brass():
    return bush([(-.40, .66), (-.40, .84), (-.30, .87), (-.27, .87), (-.27, .66)], 'y')


# ================================================================ the way in, and what sits over it
def skull_gate(vox=.036):
    """You walk in through its mouth: a stone arch with a skull laid along the top, its upper teeth the lintel. Open right through."""
    v = Mud((-2.35, 2.35), (-1.55, .75), (-2.35, 2.35), vox)
    v.add(v.plate([(-1.95, -2.25), (1.95, -2.25), (1.95, .35), *[(1.95 * math.cos(t), .35 + 1.75 * math.sin(t)) for t in L(0, math.pi, 26)], (-1.95, .35)], .45, .08))
    for k in range(-3, 4):                                                                   # the stones it is made of
        z = -1.9 + (k + 3) * .56
        if k < 2:
            for s in (1, -1):
                v.cut(v.box(sorted((s * 1.25, s * 2.2)), (-9, 9), (z - .025, z + .025)), .02)
    v.add(v.egg((0, -.30, 1.10), (1.62, .86, 1.12)), .10)
    v.add(v.worms(C3((.05, -1.02, 1.42), (.55, -1.12, 1.62), (1.20, -.78, 1.38), (1.58, -.32, .95)), L(.17, .22, 22)), .12)
    v.add(v.worms(C3((.42, -.98, .40), (.95, -.90, .32), (1.45, -.55, .55), (1.72, -.30, .95)), L(.20, .15, 22)), .12)
    v.cut(v.eggs((.70, -1.12, .93), (.46, .52, .32), turn=16), .07)
    for s in (1, -1):
        v.cut(v.egg((s * .13, -1.12, .52), (.10, .40, .24), turn=-14 * s), .04)
    v.add(v.worm(C3((-1.0, -.72, .12), (0, -1.02, .16), (1.0, -.72, .12)), .21), .10)
    v.cut(v.plate([(-1.08, -9), (1.08, -9), (1.08, -.30), (.80, -.02), (0, .05), (-.80, -.02), (-1.08, -.30)], 9, .0), .05)
    v.cut(v.worm(C3((-.1, -1.15, 2.05), (.12, -1.2, 1.80), (-.02, -1.2, 1.55)), .035), .03)
    return v.mesh()


def gate_teeth():
    out = []
    for k in range(-4, 5):
        x = k * .215
        z, y, n = .02 - .10 * (abs(k) / 4) ** 2, -.92 + .15 * (abs(k) / 4) ** 2, (.52 if abs(k) == 3 else .34)
        out.append(tube([(x, y, z + .12), (x, y - .02, z - n * .5), (x, y + .03, z - n)], [.10, .095, .035], 14))
        if abs(k) < 4:
            out.append(tube([(x * 1.18, -.42, -2.28), (x * 1.18, -.44, -2.0), (x * 1.16, -.40, -1.78 + .06 * (k % 2))], [.115, .09, .02], 14))
    return join(out)


def gate_trim():
    """Yellow metal let in round the mouth."""
    P = [(1.24, -.50, -2.2), (1.24, -.50, -.28), *[(1.24 * math.cos(t), -.50, -.28 + .02 * math.sin(t)) for t in ()]]
    return join([tube([(s * 1.24, -.48, -2.2), (s * 1.24, -.48, -.35)], .075, 12) for s in (1, -1)] + [ball((s * 1.24, -.50, z), .125, 14) for s in (1, -1) for z in (-2.12, -1.24, -.35)])


def gargoyle(vox=.034):
    """It has sat on that ledge through every night so far: a cat's skull of a face, horns back, wings half open, all its claws over the edge."""
    v = Mud((-2.5, 2.5), (-1.5, 1.3), (-2.2, 2.3), vox)
    v.add(v.box((-1.35, 1.35), (-.75, 1.0), (-2.05, -1.55), .08)).add(v.box((-1.5, 1.5), (-.90, 1.1), (-1.68, -1.45), .07), .03)
    v.add(v.egg((0, .25, -.55), (.78, .70, 1.05)), .1).add(v.eggs((.72, .05, -1.02), (.40, .62, .55)), .15)                     # back, haunches
    v.add(v.worms(C3((.58, .0, .10), (.86, -.35, -.55), (.62, -.80, -1.32)), L(.27, .17, 15)), .14)
    for k in (-1, 0, 1):
        v.add(v.worms(C3((.62 + k * .15, -.80, -1.36), (.63 + k * .19, -1.05, -1.42), (.63 + k * .20, -1.06, -1.74)), L(.105, .03, 15)), .04)
    v.add(v.egg((0, -.25, .62), (.62, .66, .60)), .16).add(v.egg((0, -.80, .38), (.36, .42, .28)), .16)                           # head, muzzle
    v.add(v.worms(C3((.05, -.98, .72), (.30, -.92, .88), (.58, -.55, .98)), L(.10, .13, 15)), .08)
    v.cut(v.eggs((.28, -.92, .66), (.17, .26, .10), turn=20), .04)
    v.cut(v.worm(C3((-.34, -1.0, .30), (0, -1.28, .22), (.34, -1.0, .30)), .05), .04)
    for x, s in ((.14, .20), (.26, .15)):
        v.add(v.worms([(x, -1.12 + x * .4, .28), (x, -1.14 + x * .4, .28 - s)], [.05, .012]), .015)
    v.cut(v.eggs((.09, -1.22, .46), (.045, .08, .035)), .02)
    v.add(v.worms(C3((.34, .02, 1.05), (.52, .35, 1.45), (.45, .75, 1.62)), L(.15, .03, 15)), .07)
    v.add(v.worms(C3((.55, -.05, .78), (.88, .10, .98), (1.05, .20, 1.26)), L(.17, .02, 15)), .07)
    for s in (1, -1):                                                                      # wings
        arm = C3((s * .40, .55, -.05), (s * 1.15, .72, .85), (s * 1.62, .62, 1.98))
        tips = [C3(arm[-1], (s * 2.12, .45, 1.10), (s * 2.32, .40, .0)), C3(arm[-1], (s * 1.78, .50, .95), (s * 1.78, .48, -.55)), C3(arm[11], (s * 1.32, .58, .10), (s * 1.22, .55, -.85))]
        e = [tips[0][-1], (tips[0][-1] + tips[1][-1]) / 2 + (0, 0, .42), tips[1][-1], (tips[1][-1] + tips[2][-1]) / 2 + (0, 0, .40), tips[2][-1], np.array((s * .55, .55, -.45))]
        d = v.side(np.vstack([arm[:, [0, 2]], tips[0][:, [0, 2]], spline(np.array(e)[:, [0, 2]], 6)]))
        v.add(v.plate(d, .055, .02, y=.58), .03), v.add(v.worm(arm, L(.17, .12, len(arm))), .06)
        for q in tips:
            v.add(v.worm(q, L(.095, .035, len(q))), .05)
        v.add(v.worm([arm[-1], arm[-1] + (s * .02, -.10, .26)], [.09, .012]), .03)
    return v.mesh()


def gargoyle_eyes():
    return balls([(s * .27, -.74, .665) for s in (1, -1)], .085, 12)


def horned_skull(vox=.032):
    """Over the caves: a wide low skull, heavy teeth, ram's horns going down past its jaw (ram_horns)."""
    v = Mud((-1.6, 1.6), (-1.35, 1.2), (-1.45, 1.35), vox)
    v.add(v.egg((0, .10, .42), (1.30, 1.0, .80))).add(v.egg((0, -.45, -.30), (.92, .62, .62)), .22)
    v.add(v.worms(C3((.05, -.92, .40), (.55, -.95, .62), (1.15, -.45, .50)), L(.15, .20, 15)), .12)
    v.add(v.worms(C3((.30, -.98, -.38), (.85, -.75, -.26), (1.22, -.15, .05)), L(.13, .13, 15)), .12)
    v.cut(v.eggs((.55, -1.0, .15), (.36, .52, .27), turn=-14), .06)
    for s in (1, -1):
        v.cut(v.egg((s * .11, -1.05, -.22), (.085, .36, .20), turn=-16 * s), .03)
    for k in range(-3, 4):
        v.add(v.worm([(k * .20, -.98 + .05 * k * k * .5, -.62), (k * .205, -.98 + .05 * k * k * .5, -.98 - (.20 if abs(k) == 2 else 0))], [.115, .05]), .03)
    v.cut(v.worm(C3((.35, -.75, 1.05), (.22, -.90, .80), (.40, -.95, .62)), .03), .02)
    return v.mesh()


def ram_horns():
    out = []
    for s in (1, -1):
        Q = C3((s * 1.05, .15, .62), (s * 1.75, .30, .85), (s * 2.25, .20, .25), (s * 2.10, -.10, -.70), (s * 1.55, -.45, -1.15), (s * 1.15, -.70, -1.02))
        t = L(0, 1, len(Q))
        out.append(tube(Q, (.40 * (1 - t) ** .75 + .03) * (1 + .10 * np.abs(np.sin(t * 46))), 26))
    return join(out)


# ================================================================ lights
def _candles(P, r, tall):
    return join([candle(p, r, tall * (.75 + .5 * ((k * 7) % 5) / 5), k) for k, p in enumerate(P)]), join([flame((p[0], p[1], p[2] + tall * (.75 + .5 * ((k * 7) % 5) / 5) - .03), r * .95, r * 3.4) for k, p in enumerate(P)])


_hall = [(2.0 * math.cos(TAU * k / 10), 2.0 * math.sin(TAU * k / 10), -.62) for k in range(10)] + [(.92 * math.cos(TAU * k / 5 + .3), .92 * math.sin(TAU * k / 5 + .3), -1.62) for k in range(5)]


def chandelier():
    """The hall's: two iron rings, one under the other, on chains, a dish under every candle."""
    t = L(0, TAU, 72, endpoint=False)
    out = [tube(np.c_[2.0 * np.cos(t), 2.0 * np.sin(t), 0 * t - .72], .10, 12, close=True), tube(np.c_[2.0 * np.cos(t), 2.0 * np.sin(t), 0 * t - .92], .055, 10, close=True), tube(np.c_[.92 * np.cos(t), .92 * np.sin(t), 0 * t - 1.72], .085, 12, close=True)]
    out += [turned([(0, 0), (0, .10), (.05, .24), (.10, .30), (.12, .30), (.07, .20), (.07, 0)], (x, y, z - .10), 'z', 24) for x, y, z in _hall]
    for k in range(4):
        a = TAU * k / 4 + .4
        c, s = math.cos(a), math.sin(a)
        out += [chain([(.12 * c, .12 * s, 1.72), (2.0 * c, 2.0 * s, -.68)], .34, .045), chain([(1.95 * c, 1.95 * s, -.86), (.92 * c, .92 * s, -1.66)], .30, .040)]
    return join(out + [turned([(1.60, 0), (1.62, .16), (1.72, .24), (1.82, .16), (1.86, 0)], (0, 0, 0), 'z', 28), at(ring(.17, .05), (0, 0, 2.03))])


def chandelier_wax():
    return _candles(_hall, .13, .55)[0]


def chandelier_fire():
    return _candles(_hall, .13, .55)[1]


_pair = [(-1.05, -.55, .10), (1.05, -.55, .10)]


def sconce():
    """On every wall: two candles on one bent arm, and you hit them for hearts."""
    out = [tube(C3((-1.05, -.55, .0), (-1.0, -.55, -.75), (-.45, -.45, -1.20), (0, -.35, -1.28), (.45, -.45, -1.20), (1.0, -.55, -.75), (1.05, -.55, .0)), .115, 16)]
    for x, y, z in _pair:
        out += [turned([(-.14, 0), (-.14, .13), (-.05, .30), (.03, .46), (.09, .50), (.09, .45), (.02, .30), (.02, 0)], (x, y, z), 'z', 36), turned([(-.02, .22), (.16, .25), (.18, .22), (-.02, .20)], (x, y, z), 'z', 28)]
    out += [tube([(0, -.35, -1.28), (0, .10, -1.10)], .12, 14), turned([(0, 0), (0, .62), (.08, .66), (.16, .60), (.22, .34), (.30, .20), (.30, 0)], (0, .22, -1.05), 'y', 40)]
    v, f, b = out[-1]
    out[-1] = (v * (1, -1, 1) + np.array((0, .44, 0), np.float32), f[:, ::-1], b)
    return join(out + balls_at([(0, -.40, -1.42)], .16))


def balls_at(P, r):
    return [ball(p, r, 16) for p in P]


def sconce_wax():
    return join([candle(p, .23, h, k + 3) for k, (p, h) in enumerate(zip(_pair, (1.25, .95)))])


def sconce_fire():
    return join([flame((p[0], p[1], p[2] + h - .04), .21, .82) for p, h in zip(_pair, (1.25, .95))])


def street_lamp(vox=.030):
    """Hung in the fog outside the gate: a hood, four posts, four panes, a chain that goes up a long way (street_panes, street_chain)."""
    v = Mud((-1.0, 1.0), (-1.0, 1.0), (-2.1, 1.0), vox)
    v.add(v.box((-.80, .80), (-.80, .80), (-1.85, -1.62), .05)).add(v.box((-.62, .62), (-.62, .62), (-2.0, -1.8), .05), .03)
    v.add(v.hull([(x, y, z) for x, y, z in [(s * .92, t * .92, .05) for s in (1, -1) for t in (1, -1)] + [(s * .92, t * .92, .16) for s in (1, -1) for t in (1, -1)] + [(s * .30, t * .30, .62) for s in (1, -1) for t in (1, -1)]]), .02)
    v.add(v.box((-.34, .34), (-.34, .34), (.58, .74), .05), .03).add(v.egg((0, 0, .82), (.18, .18, .16)), .04)
    for x in (.66, -.66):
        for y in (.66, -.66):
            v.add(v.box((x - .09, x + .09), (y - .09, y + .09), (-1.7, .1), .03), .03)
    for x in (.66, -.66):
        v.add(v.box((x - .045, x + .045), (-.66, .66), (-.42, -.34), .02), .02), v.add(v.box((-.66, .66), (x - .045, x + .045), (-.42, -.34), .02), .02)
        v.add(v.box((x - .045, x + .045), (-.045, .045), (-1.7, .1), .02), .02), v.add(v.box((-.045, .045), (x - .045, x + .045), (-1.7, .1), .02), .02)
    return v.mesh()


def street_panes():
    v = Mud((-.75, .75), (-.75, .75), (-1.75, .15), .035)
    v.add(v.box((-.60, .60), (-.60, .60), (-1.66, .08), .04))
    return v.mesh()


def street_chain():
    return chain([(0, 0, .86), (0, 0, 2.6)], .42, .060)


# ================================================================ the chapel
def _arch(e=0.0, z0=-2.05):
    a, z = 1.55 - e, .25
    return [(-a, z0 + e), *[(-a + 2 * a * (1 - math.cos(t)) * .98, z + 1.9 * a * math.sin(t) * .62) for t in L(0, math.pi / 3, 14)], *[(a - 2 * a * (1 - math.cos(t)) * .98, z + 1.9 * a * math.sin(t) * .62) for t in L(math.pi / 3, 0, 14)], (a, z0 + e)]


_mid = np.array((0, .42))
_gone = [(.22, .10), (.62, .30), (.80, -.10), (1.30, -.20), (1.12, -.62), (1.34, -1.05), (.88, -1.0), (.62, -1.42), (.36, -1.02), (.26, -.55)]


def _leads(b, m, w=.075):
    for k in range(12):
        a = TAU * (k + .5) / 12
        d = np.array([math.cos(a), math.sin(a)])
        K._line(b, m, [_mid + d * .25, _mid + d * 4], w)
    K._line(b, m, [_mid + (1.02 + .10 * (-1) ** k) * np.array([math.cos(TAU * (k + .5) / 12), math.sin(TAU * (k + .5) / 12)]) for k in range(13)], w)


def _crossed(b, m, g, on=255):
    K._poly(b, m, box2(-g, g, -1.78, 1.40), on), K._poly(b, m, box2(-1.02 - g * .2, 1.02 + g * .2, .42 - g, .42 + g), on)


box2 = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def chapel_window():
    """One pane in five is gone: stone round it, lead between, a cross in the middle (window_a, _b, _c)."""
    def lead(b, m):
        q = K._new(b)
        _leads(b, q), _crossed(b, q, .30), _crossed(b, q, .215, 0)
        keep = K._new(b)
        K._poly(b, keep, _arch(.12)), K._poly(b, keep, _gone, 0)
        m[:] = np.minimum(q, keep)
        K._line(b, m, _arch(.13) + [_arch(.13)[0]], .07)
    return fret(lead, 1.75, .085, y=-.02, tall=2.25)


def window_stone():
    def draw(b, m):
        K._poly(b, m, _arch(-.20, -2.0)), K._poly(b, m, _arch(.10), 0)
    return fret(draw, 1.85, .34, tall=2.35, edge=.09, vox=.032, more=lambda v: v.add(v.box((-1.80, 1.80), (-.52, .36), (-2.32, -2.02), .06), .04))


def _panes(which):
    def draw(b, m):
        q, k = K._new(b), K._new(b)
        X, Z = np.meshgrid((np.arange(b.w) + .5) / b.k + b.x0 - _mid[0], (np.arange(b.h) + .5) / b.k + b.z0 - _mid[1])
        n = np.floor((np.arctan2(Z, X) / TAU - .5 / 12) * 12).astype(int) + (np.hypot(X, Z) > 1.02)
        _crossed(b, k, .235)
        if which == 'c':
            q[:] = k
        else:
            q[(n % 2 == (which == 'a'))] = 255
            q[k > 127] = 0
        keep = K._new(b)
        K._poly(b, keep, _arch(.10))
        hole = [(x + (.5 - x) * .06, z) for x, z in _gone]
        K._poly(b, keep, hole, 0)
        m[:] = np.minimum(q, keep)
    return fret(draw, 1.75, .032, tall=2.25, edge=.01, vox=.024)


def window_a():
    return _panes('a')


def window_b():
    return _panes('b')


def window_c():
    return _panes('c')


def coffin(vox=.034):
    """Green marble, six sides, a lid a hand's width thick. It has been moved: look at the gap (coffin_trim)."""
    P = np.array([(-.72, 2.15), (.72, 2.15), (1.30, 1.05), (.70, -2.15), (-.70, -2.15), (-1.30, 1.05)])
    v = Mud((-1.65, 1.75), (-.95, .75), (-2.35, 2.35), vox)
    v.add(v.plate(P, .45, .06, y=.18)).cut(v.plate(P * .86, .45, .03, y=-.10), .02)
    a = math.radians(4)
    Q = P * 1.05 @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + (.14, .02)
    v.add(v.plate(Q, .16, .05, y=-.50)).add(v.plate((Q - (.14, .02)) * .84 + (.14, .02), .10, .06, y=-.68), .02)
    return v.mesh()


def coffin_trim():
    a = math.radians(4)
    R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    P = np.array([(-.72, 2.15), (.72, 2.15), (1.30, 1.05), (.70, -2.15), (-.70, -2.15), (-1.30, 1.05)]) * .95 @ R + (.14, .02)
    q = lambda x, z: np.array([*(np.array([(x, z)]) @ R)[0] + (.14, .02)])
    out = [tube([(*p, 0) for p in ()] or [(x, -.66, z) for x, z in np.vstack([P, P[:1]])], .055, 10)]
    for A, B in (((0, -1.45), (0, 1.55)), ((-.56, .85), (.56, .85))):
        A, B = q(*A), q(*B)
        out += [tube([(A[0], -.80, A[1]), (B[0], -.80, B[1])], .10, 12)] + [ball((p[0], -.80, p[1]), .165, 14) for p in (A, B)]
    return join(out + [ball((*q(0, .85)[:1], -.86, q(0, .85)[1]), .16, 16)])


# ================================================================ glass, and what is in it
def blood_vial():
    """Alchemy: a red column, full. Its brass foot is vial_foot."""
    P = spline([(-.95, .30), (-.90, .62), (-.6, .72), (.5, .72), (1.5, .72), (2.0, .52), (2.22, .20)], 6)
    return turned(np.vstack([[(-.95, 0)], P, [(2.25, 0)]]), (0, 0, 0), 'z', 64)


def vial_foot():
    out = [turned([(-1.12, 0), (-1.12, .60), (-1.02, .80), (-.88, .84), (-.78, .80), (-.78, .72), (-.92, .70), (-1.0, .5), (-1.0, 0)], (0, 0, 0), 'z', 48)]
    for k in range(5):
        a = TAU * k / 5 + .25
        f = lambda r, z: (r * math.cos(a), r * math.sin(a), z)
        out += [tube(C3(f(.70, -1.02), f(1.12, -1.15), f(1.20, -1.60), f(.92, -1.90), f(1.10, -2.12), f(1.34, -2.02)), L(.13, .055, 36), 14), ball(f(1.36, -1.98), .10, 12)]
        out += [tube([f(.79, -.84), f(.80, -.50), f(.76, -.22)], [.10, .08, .015], 12)]
    return join(out)


def water_flask():
    """Holy water: a squat bottle, two thirds full, a cross for a stopper (flask_metal)."""
    P = spline([(-1.70, .75), (-1.60, 1.12), (-1.15, 1.30), (-.50, 1.22), (-.02, .80), (.22, .42), (.62, .36)], 6)
    return turned(np.vstack([[(-1.72, 0)], P, [(.64, 0)]]), (0, 0, 0), 'z', 64)


def flask_metal():
    out = [turned([(.50, .36), (.50, .50), (.60, .54), (.72, .54), (.80, .46), (.84, .30), (.84, 0)], (0, 0, 0), 'z', 40), turned([(-1.80, 0), (-1.80, .80), (-1.70, .92), (-1.58, .96), (-1.62, .80), (-1.66, 0)], (0, 0, 0), 'z', 48)]
    out += [tube([(0, 0, .80), (0, 0, 2.05)], .105, 12), tube([(-.46, 0, 1.58), (.46, 0, 1.58)], .105, 12)] + [ball(p, .155, 14) for p in ((0, 0, 2.08), (.48, 0, 1.58), (-.48, 0, 1.58))]
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        f = lambda r, z: (r * math.cos(a), r * math.sin(a), z)
        out.append(tube(C3(f(.92, -1.66), f(1.31, -1.35), f(1.33, -.95), f(1.24, -.46), f(.82, -.0), f(.48, .52)), .055, 10))
    return join(out)


def ewer(vox=.030):
    """Off the high table: a ribbed body, a neck like a swan's, one long handle."""
    v = Mud((-1.5, 1.7), (-1.15, 1.15), (-2.3, 2.45), vox)
    z = L(-2.2, 2.25, 180)
    r = np.interp(z, *spline([(-2.2, .72), (-2.05, .74), (-1.88, .34), (-1.70, .30), (-1.45, .62), (-.95, .98), (-.30, .98), (.25, .66), (.65, .34), (1.35, .28), (1.75, .42), (2.05, .36), (2.25, .10)], 8).T)
    r = r + np.where((z > -1.4) & (z < .3), .055 * np.abs(np.sin((z + 1.4) * 8.5)), 0) + np.where((z > .55) & (z < 1.45), .035 * np.abs(np.sin(z * 14)), 0)
    v.add(v.lathe(np.c_[z, r]))
    v.add(v.worm(C3((-.30, 0, 1.55), (-.72, 0, 1.70), (-1.10, 0, 2.02)), L(.22, .12, 15)), .08)
    v.cut(v.worm(C3((-.40, 0, 1.62), (-.80, 0, 1.80), (-1.25, 0, 2.16)), L(.09, .07, 15)), .03)
    v.add(v.worm(C3((.36, 0, 1.75), (1.05, 0, 1.92), (1.36, 0, 1.10), (1.05, 0, .10), (.90, 0, -.35)), L(.115, .085, 29)), .06)
    v.add(v.egg((0, 0, 2.30), (.13, .13, .14)), .04).add(v.egg((.98, 0, 1.98), (.15, .13, .13)), .04)
    return v.mesh()


def gorgon(vox=.032):
    """The second stage's: a calm face, and nothing calm above it (gorgon_eyes)."""
    v = Mud((-2.35, 2.35), (-1.45, 1.1), (-1.9, 2.35), vox)
    v.add(v.egg((0, .05, .10), (.95, .90, 1.10))).add(v.egg((0, -.28, -.70), (.60, .58, .62)), .22)
    v.add(v.worms(C3((.05, -.92, .32), (.34, -.95, .44), (.72, -.62, .36)), L(.10, .10, 15)), .09)
    v.add(v.worm([(0, -.93, .28), (0, -1.10, -.22)], [.09, .15]), .10)
    v.add(v.eggs((.48, -.70, -.22), (.27, .24, .20)), .14)
    v.cut(v.eggs((.36, -.98, .14), (.23, .30, .11), turn=8), .04)
    v.add(v.worm(C3((-.26, -.86, -.62), (0, -.97, -.56), (.26, -.86, -.62)), .075), .05).add(v.worm(C3((-.22, -.85, -.76), (0, -.94, -.80), (.22, -.85, -.76)), .085), .05)
    v.cut(v.worm(C3((-.32, -.93, -.68), (0, -1.05, -.67), (.32, -.93, -.68)), .028), .02)
    S = [((.10, .0, .9), (.35, -.35, 1.45), (-.05, -.55, 1.80), (.30, -.85, 2.05)), ((-.35, .1, .9), (-.70, -.2, 1.35), (-.55, -.45, 1.75), (-.95, -.80, 1.92)), ((.60, .1, .70), (1.05, -.1, 1.15), (.95, -.40, 1.55), (1.45, -.72, 1.72)),
         ((-.75, .1, .55), (-1.25, .0, .95), (-1.30, -.35, 1.30), (-1.80, -.68, 1.32)), ((.85, .1, .30), (1.40, .0, .50), (1.55, -.30, .85), (2.02, -.62, .78)), ((-.90, .1, .10), (-1.45, -.05, .15), (-1.62, -.35, .50), (-2.05, -.68, .30)),
         ((.88, .1, -.10), (1.35, -.05, -.20), (1.25, -.30, -.65), (1.72, -.62, -.62)), ((-.85, .1, -.25), (-1.25, -.05, -.45), (-1.10, -.32, -.90), (-1.55, -.62, -1.05)), ((.70, .1, -.55), (1.05, -.05, -.90), (.85, -.30, -1.25), (1.18, -.55, -1.55))]
    for P in S:
        Q = C3(*P)
        v.add(v.worm(Q, L(.23, .125, len(Q))), .07)
        d = Q[-1] - Q[-4]
        d /= np.linalg.norm(d)
        v.add(v.worm([Q[-1] - d * .05, Q[-1] + d * .14, Q[-1] + d * .34], [.15, .19, .085]), .04)
        v.cut(v.worm([Q[-1] + d * .16 - (0, .0, .06), Q[-1] + d * .52 - (0, .02, .07)], .022), .02)
    return v.mesh()


def gorgon_eyes():
    return balls([(s * .355, -.70, .13) for s in (1, -1)], .155, 16)


# ================================================================ the railings
def rail_spear(long=4.3):
    """One spear: hammered bar, a collar, a leaf of a head, barbs that point back. Along z, its point up."""
    v = Mud((-.62, .62), (-.32, .32), (-long / 2 - .1, long / 2 + .1), .026)
    t = long / 2
    v.add(v.worm([(0, 0, z) for z in L(-t + .1, t - 1.0, 9)], .125 + .012 * np.array([0, 1, -1, 1, 0, -1, 1, -1, 0])))
    v.add(v.hull([(0, 0, t), (.36, 0, t - .92), (-.36, 0, t - .92), (0, .16, t - .80), (0, -.16, t - .80), (0, 0, t - 1.30), (.10, .1, t - 1.2), (-.10, -.1, t - 1.2)]), .03)
    for z in (t - 1.32, t - 1.52):
        v.add(v.hoop((0, 0, z), .115, .075, 'z'), .03)
    for z, s in ((t - 2.1, 1), (t - 2.9, -1)):
        v.add(v.worm(C3((-s * .05, 0, z), (s * .26, 0, z - .06), (s * .48, 0, z - .30)), L(.09, .015, 15)), .04)
    return v.mesh()


def gate_spears():
    """A piece of the gate, bent by something that wanted out."""
    out = [at(rail_spear(), (x, 0, z), (0, t, 0)) for x, z, t in ((-1.65, 0, 0), (-.55, .02, 1), (.55, .02, 9), (1.65, 0, 0))]
    for z in (1.0 - .42, -1.35):
        out += [tube([(-2.15, .0, z), (2.15, .0, z)], .105, 12)] + [ball((s * 2.17, 0, z), .155, 14) for s in (1, -1)] + [turned([(-.17, 0), (-.17, .16), (.17, .16), (.17, 0)], (x, 0, z), 'z', 6) for x in (-1.65, -.55, 1.65)]
    return join(out)


# ================================================================ on a gun
def bell_mouth():
    """Muzzle: the bell itself, laid on its side and bored. Everybody hears it."""
    return bush([(0, .52), (0, .86), (.25, .98), (.80, 1.02), (1.9, 1.16), (2.7, 1.38), (3.25, 1.78), (3.45, 1.98), (3.58, 1.96), (3.56, 1.84), (3.20, 1.50), (2.6, 1.14), (1.8, .86), (1.0, .62), (.6, .50)])


def bell_bands():
    out = [bush([(x - .07, r - .04), (x - .07, r + .05), (x + .07, r + .06), (x + .07, r - .03)]) for x, r in ((.30, .99), (1.15, 1.06), (1.85, 1.16), (2.95, 1.55))]
    for k in range(12):
        a = TAU * k / 12
        f = lambda r, x: (x, r * math.cos(a), r * math.sin(a))
        out.append(tube([f(1.07, 1.24), f(1.17, 1.74)], [.10, .025], 10))
    return join(out)


def clock_sight():
    """Top: a small open dial to look through; its hand stands at twelve and the bead is on the end of it."""
    def draw(b, m):
        for q, w in ((1.42, .12), (1.06, .075)):
            K._dot(b, m, (0, .45), q, line=w)
        for k in range(12):
            a = TAU * k / 12
            K._line(b, m, [(q * math.cos(a), .45 + q * math.sin(a)) for q in (1.06, 1.42)], .10 if k % 3 == 0 else .055)
        K._poly(b, m, [(-.42, -1.45), (.42, -1.45), (.24, -.95), (-.24, -.95)])
    return at(fret(draw, 1.62, .12, tall=2.0, vox=.022), (0, 0, 1.62), FWD)


def clock_foot(vox=.028):
    v = Mud((-1.5, 1.5), (-.75, .75), (-.05, .95), vox)
    v.add(v.box((-1.3, 1.3), (-.55, .55), (0, .34), .07)).add(v.box((-.34, .34), (-.50, .50), (.2, .80), .10), .10)
    for x in (-.95, .95):
        v.add(v.rody(x, .17, .13, -.68, .68, .04), .02)
    return v.mesh()


def clock_post():
    return tube([(0, 0, .75), (0, 0, 1.6), (0, 0, 1.98)], [.075, .055, .04], 14)


def clock_bead():
    return ball((0, 0, 2.07), .105, 18)


_LAMP = dict(to=(0, 1.72, .15), scale=.62)


def side_lamp():
    return at(street_lamp(), **_LAMP)


def side_panes():
    return at(street_panes(), **_LAMP)


def side_arm():
    """The bracket: a plate, an arm, a hook, three links."""
    v = Mud((-.6, .6), (-.05, .4), (.15, 1.95), .026)
    v.add(v.box((-.42, .42), (0, .20), (.35, 1.75), .05))
    for z in (.55, 1.55):
        v.add(v.egg((0, .20, z), (.12, .09, .12)), .02)
    return join([v.mesh(), tube(C3((0, .15, 1.25), (0, .75, 1.52), (0, 1.40, 1.62), (0, 1.74, 1.42)), L(.115, .075, 22), 14), tube([(0, .15, .60), (0, .72, 1.44)], .06, 10), chain([(0, 1.72, 1.42), (0, 1.72, .66)], .30, .042)])


def under_spear():
    return at(rail_spear(7.4), (3.9, 0, -1.05), (0, 90, 0), scale=1.25)


def under_spear_clamps(vox=.030):
    v = Mud((-.7, 3.6), (-.62, .62), (-1.55, .05), vox)
    for x in (.15, 2.6):
        v.add(v.box((x - .30, x + .30), (-.40, .40), (-1.05, 0), .07)), v.add(v.rodx(0, -1.05, .38, x - .30, x + .30, .05), .05)
        v.add(v.rody(x, -.62, .13, -.52, .52, .04), .02)
    v.add(v.box((-.35, 3.1), (-.30, .30), (-.24, 0), .05), .04)
    return v.mesh()


def sling_flask():
    return at(water_flask(), (1.05, 0, -1.62), (0, 90, 0), scale=.86)


def sling_metal():
    return at(flask_metal(), (1.05, 0, -1.62), (0, 90, 0), scale=.86)


def sling_cradle(vox=.032):
    """Under: an iron cradle, open in front. The bottle goes in stopper first and leaves the same way."""
    v = Mud((-1.3, 2.4), (-1.5, 1.5), (-3.15, .05), vox)
    c = -1.62
    for x in (-.72, .45):
        v.add(v.meet(v.rodx(0, c, 1.36, x - .17, x + .17, .04), 0 * v.F + 9))
    for a in (-90, -40, 40, 90, 180):
        t = math.radians(a - 90)
        v.add(v.worm([(-.85, 1.27 * math.cos(t), c + 1.27 * math.sin(t)), (.60, 1.27 * math.cos(t), c + 1.27 * math.sin(t))], .085), .04)
    v.add(v.rodx(0, c, 1.30, -1.05, -.80, .06), .04)
    v.cut(v.rodx(0, c, 1.17, -.82, 9), .03)
    v.add(v.box((-.95, 1.1), (-.34, .34), (-.42, 0), .06), .05)
    return v.mesh()


_MAG = dict(to=(0, 0, -2.05), scale=.92)


def mag_vial():
    v, f, b = blood_vial()
    return at((v * (1.0, 1.0, .82), f, b), (0, 0, -1.95), (180, 0, 0), scale=.95)


def mag_cap(vox=.030):
    """Magazine: brass jaws round the end of it, and a red column of what you took."""
    v = Mud((-1.45, 1.45), (-1.15, 1.15), (-1.45, .55), vox)
    v.add(v.box((-1.25, 1.25), (-.90, .90), (-.55, .45), .12)).add(v.lathe([(-1.35, .86), (-1.2, .92), (-.9, .92), (-.5, .98), (-.3, .9)]), .10)
    v.cut(v.box((-1.0, 1.0), (-.62, .62), (-.25, 9), .05), .02).cut(v.lathe([(-9, .72), (-1.0, .72), (-.8, .5)]), .02)
    for k in range(6):
        a = TAU * k / 6
        v.add(v.worm(C3((.86 * math.cos(a), .86 * math.sin(a), -1.0), (.84 * math.cos(a), .84 * math.sin(a), -1.25), (.74 * math.cos(a), .74 * math.sin(a), -1.42)), L(.11, .03, 15)), .03)
    return v.mesh()


def meat(vox=.030):
    """Out of the wall, still hot, on a bone, for no reason anybody has ever given. Along x: a fat joint, one end sliced (meat_cut), crackling scored across its back."""
    v = Mud((-1.45, 1.35), (-1.0, 1.0), (-1.05, 1.05), vox)
    v.add(v.egg((.10, 0, 0), (1.18, .80, .82))).add(v.egg((-.45, 0, -.05), (.80, .86, .86)), .20)
    v.add(v.lathe([(.7, .60), (1.0, .42), (1.22, .24)], axis='x'), .10)
    for k in range(5):                                                       # scored, and opened in the oven
        x = -.62 + .36 * k
        v.cut(v.worm(C3((x - .20, -.62, .52), (x, 0, 1.04), (x + .20, .62, .52)), .055), .05)
    v.cut(v.box((-9, -.98), (-9, 9), (-9, 9)), .06)
    return v.mesh()


def _hang(p):
    return at(p, (0, 0, -1.75), (0, -10, 28), scale=.80)


def charm_meat():
    return _hang(meat())


def charm_cut():
    """Where the first slice came off: pale fat round it."""
    return _hang(bush([(-1.06, .46), (-1.06, .70), (-.96, .74), (-.90, .60), (-.90, .46)]))


def charm_bone():
    return _hang(join([tube([(-1.42, 0, 0), (0, 0, 0), (1.72, 0, .0)], [.16, .13, .14], 14)] + [ball((x, 0, s * .13), .18, 14) for x in (-1.50, 1.80) for s in (1, -1)]))


def charm_ring():
    """Butcher's string, twice round, and a ring to hang it by."""
    t = L(0, TAU, 40, endpoint=False)
    out = [_hang(tube(np.c_[0 * t + x, .87 * np.cos(t), .88 * np.sin(t)], .040, 10, close=True)) for x in (.05, .17)]
    return join(out + [tube(C3((0, .0, -.50), (.02, 0, -.80), (.08, .0, -1.05)), .045, 10), at(ring(.26, .055), (0, 0, -.27))])


SHEET = dict(skull_gate=(skull_gate, 'castle_stone', 0), bell=(bell, 'bell_teal', 0), tower_clock=(tower_clock, 'clock_brass', 0), cog_wheel=(cog_wheel, 'cog_steel', 0), chapel_window=(chapel_window, 'spear_iron', 0), coffin=(coffin, 'coffin_marble', 0),
             gargoyle=(gargoyle, 'gargoyle_slate', 0), horned_skull=(horned_skull, 'crypt_bone', 0), gorgon=(gorgon, 'gorgon_green', 0), chandelier=(chandelier, 'spear_iron', 0), sconce=(sconce, 'clock_brass', 0), street_lamp=(street_lamp, 'spear_iron', 0),
             blood_vial=(blood_vial, 'blood_glass', 0), water_flask=(water_flask, 'holy_water', 0), ewer=(ewer, 'clock_brass', 0), gate_spears=(gate_spears, 'spear_iron', 0))
WITH = dict(skull_gate=[('gate_teeth', gate_teeth, 'crypt_bone'), ('gate_trim', gate_trim, 'clock_brass')], bell=[('bell_clapper', bell_clapper, 'spear_iron')], tower_clock=[('tower_hands', tower_hands, 'cog_steel')], cog_wheel=[('cog_brass', cog_brass, 'clock_brass')],
            chapel_window=[('window_stone', window_stone, 'castle_stone'), ('window_a', window_a, 'chapel_amber'), ('window_b', window_b, 'chapel_ember'), ('window_c', window_c, 'chapel_rose')], coffin=[('coffin_trim', coffin_trim, 'clock_brass')],
            gargoyle=[('gargoyle_eyes', gargoyle_eyes, 'candle_fire')], horned_skull=[('ram_horns', ram_horns, 'gargoyle_slate')], gorgon=[('gorgon_eyes', gorgon_eyes, 'chapel_amber')], chandelier=[('chandelier_wax', chandelier_wax, 'tallow'), ('chandelier_fire', chandelier_fire, 'candle_fire')],
            sconce=[('sconce_wax', sconce_wax, 'tallow'), ('sconce_fire', sconce_fire, 'candle_fire')], street_lamp=[('street_panes', street_panes, 'lamp_pane'), ('street_chain', street_chain, 'spear_iron')],
            blood_vial=[('vial_foot', vial_foot, 'clock_brass')], water_flask=[('flask_metal', flask_metal, 'clock_brass')])

# what this mod puts on a gun. fires: its own holy water, for its own hearts, so its set needs the mod under it
ATTACH = dict(
    BellMouth=dict(tag='Cathedral Bell', place='muzzle', size=3, does=dict(hurt=1.2, kick=1.1, long=3.5), parts=[('bell', bell_mouth, 'bell_teal', 0.0), ('bands', bell_bands, 'clock_brass', 0.0)]),
    ClockSight=dict(tag='Clock Tower Sight', place='top', size=2, does=dict(sight=(0, 0, 2.07)), parts=[('dial', clock_sight, 'clock_brass', 0.0), ('foot', clock_foot, 'cog_steel', 0.0), ('hand', clock_post, 'cog_steel', 0.0), ('bead', clock_bead, 'blood_glass', 0.0)]),
    FogLamp=dict(tag='Street Lamp', place='side', size=2, does=dict(light=1), parts=[('cage', side_lamp, 'spear_iron', 0.0), ('panes', side_panes, 'lamp_pane', 0.0), ('arm', side_arm, 'spear_iron', 0.0)]),
    GateSpear=dict(tag='Gate Spear', place='under', size=2, does=dict(blade=80), parts=[('spear', under_spear, 'spear_iron', 0.0), ('clamps', under_spear_clamps, 'cog_steel', 0.0)]),
    HolySling=dict(tag='Holy Water Sling', place='under', size=3, does=dict(fires='HWatProj', ammo='SmallHeart', use=1, wait=20), parts=[('cradle', sling_cradle, 'spear_iron', 0.0), ('flask', sling_flask, 'holy_water', 0.0), ('metal', sling_metal, 'clock_brass', 0.0)]),
    BloodColumn=dict(tag='Blood Column', place='magazine', size=2, does=dict(more=25), parts=[('cap', mag_cap, 'clock_brass', 0.0), ('glass', mag_vial, 'blood_glass', 0.0)]),
    WallMeat=dict(tag='Wall Meat', place='charm', size=1, does={}, parts=[('meat', charm_meat, 'wall_roast', 0.0), ('cut', charm_cut, 'tallow', 0.0), ('bone', charm_bone, 'crypt_bone', 0.0), ('string', charm_ring, 'tallow', 0.0)]))
