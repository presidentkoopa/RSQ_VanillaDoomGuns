"""DMAX 2021: its own fittings: what was left in the break room. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _reel(v, c, y0, y1, R, ribs=3, turn=.5):
    """A tape reel's cheek in clay, between y0 and y1."""
    v.add(v.lathe([(y0, R), (y1, R)], c, axis='y'))
    for k in range(ribs):
        a = TAU * (k + .5) / ribs + turn
        p = lambda q, t: (c[0] + q * math.cos(t), c[1] + q * math.sin(t))
        O = [p(R * .30, a - .55), p(R * .82, a - .66), p(R * .88, a - .33), p(R * .90, a), p(R * .88, a + .33), p(R * .82, a + .66), p(R * .30, a + .55)]
        v.cut(v.hull([(x, y, z) for x, z in O for y in (y0 - 1, y1 + 1)]), .02)
    return v


def tape_deck(vox=.028):
    """ALP_REE1: it is still going (deck_reels, deck_tape, deck_lamps)."""
    v = Mud((-1.8, 1.8), (-.9, .9), (-1.8, 1.8), vox)
    v.add(v.box((-1.62, 1.62), (-.10, .75), (-1.62, 1.62), .08)).add(v.box((-1.50, 1.50), (-.22, 0), (-1.50, 1.50), .04), .02)
    v.cut(v.box((-1.35, 1.35), (-9, -.12), (1.10, 1.38), .03), .01)
    for k in range(5):
        v.add(v.box((-1.30 + .32 * k, -1.06 + .32 * k), (-.42, -.1), (-1.40, -1.22), .03), .01)
    v.add(v.box((-.32, .32), (-.62, -.1), (-1.02, -.68), .06), .02)
    for x in (.62, -.62):
        v.add(v.lathe([(-.56, .09), (-.1, .09)], (x, -.80), axis='y'))
    for x in (.74, 1.16):
        v.add(v.lathe([(-.46, .15), (-.1, .17)], (x, -1.31), axis='y'), .01)
    return v.mesh()


def deck_reels():
    v = Mud((-1.7, 1.7), (-.75, -.15), (-.75, 1.1), .024)
    for x, t in ((-.76, .3), (.76, 1.2)):
        _reel(v, (x, .28), -.62, -.57, .70, 3, t), _reel(v, (x, .28), -.32, -.27, .70, 3, t)
        v.add(v.lathe([(-.68, .10), (-.2, .12)], (x, .28), axis='y'))
    return v.mesh()


def deck_tape():
    out = [turned([(-.55, .22), (-.55, r), (-.34, r), (-.34, .22)], (x, 0, .28), 'y', 60) for x, r in ((-.76, .60), (.76, .36))]
    P = [(-1.30, .02), (-.70, -.88), (.70, -.88), (1.09, .14)]
    for p, q in zip(P, P[1:]):
        d = np.array(q) - np.array(p)
        out.append(at(slab((-np.hypot(*d) / 2, np.hypot(*d) / 2), (-.10, .10), (-.012, .012), .004), ((p[0] + q[0]) / 2, -.46, (p[1] + q[1]) / 2), (0, -math.degrees(math.atan2(d[1], d[0])), 0)))
    return join(out)


def deck_lamps():
    return join([slab((-1.28 + .36 * k, -1.02 + .36 * k), (-.17, -.11), (1.16, 1.32), .02) for k in range(5)] + [ball((1.18, -.16, 1.24), .08, 10)])


def his_chair(vox=.030):
    """CHA1A1: he is coming back for it (chair_frame)."""
    v = Mud((-1.5, 1.5), (-1.5, 1.5), (-.6, 2.2), vox)
    v.add(v.box((-1.0, 1.0), (-1.0, .85), (-.28, .14), .20)).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.72, .92, .58), (.72, .70, .58), (.96, .98, 1.10), (.92, .74, 1.10), (.78, 1.16, 1.98), (.78, .96, 1.98))]), .16)
    for z in (.90, 1.24, 1.58):
        v.cut(v.worm([(-.78, .62 + .25 * (z - .58) * .72, z), (.78, .62 + .25 * (z - .58) * .72, z)], .028), .03)
    for x in (-.40, .40):
        v.cut(v.worm([(x, -.90, .15), (x, .70, .15)], .028), .03)
    return rough(v, 3, .012).mesh()


def chair_frame():
    v = Mud((-1.5, 1.5), (-1.5, 1.5), (-2.0, 1.4), .030)
    for s in (1, -1):
        v.add(v.worm(C3((s * .85, .82, .95), (s * 1.24, .40, .92), (s * 1.26, -.30, .84), (s * 1.24, -.72, .74), (s * 1.18, -.62, .10), (s * .80, -.30, -.22)), .075))
        v.add(v.box(sorted((s * 1.12, s * 1.38)), (-.62, .34), (.84, 1.0), .06), .03)
    v.add(v.lathe([(-1.5, .13), (-.2, .13)])).add(v.lathe([(-1.05, .20), (-.45, .22)])).add(v.worm([(0, .5, -.24), (0, .95, .1), (0, .98, .7)], .10), .03)
    for k in range(5):
        a = TAU * k / 5 + .35
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(0, 0, -1.36), (1.02 * c, 1.02 * s, -1.56)], (.13, .085)), .03).add(v.worm([(1.02 * c, 1.02 * s, -1.5), (1.02 * c, 1.02 * s, -1.66)], .055))
        v.add(v.egg((1.02 * c, 1.02 * s, -1.76), (.15, .15, .15)))
    return v.mesh()


def last_sundae(vox=.026):
    """ICCRA0: happy birthday to all of us (sundae_cup, sundae_pink, sundae_blue, sundae_wick)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-.4, 1.4), vox)
    v.add(v.egg((-.38, -.30, .42), (.55, .55, .52)))
    rough(v, 5, .06)
    v.add(v.worm(np.array([(.66 * math.cos(a), .66 * math.sin(a), .10 + .03 * math.sin(5 * a)) for a in L(0, TAU, 40)]), .16), .06)
    return v.mesh()


def sundae_pink():
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-.4, 1.4), .026)
    return rough(v.add(v.egg((.44, -.22, .44), (.52, .52, .50))), 5, .06, (1, 2)).mesh()


def sundae_blue():
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-.4, 1.7), .026)
    return rough(v.add(v.egg((0, .30, .78), (.55, .52, .52))), 5, .06, (3, 1)).mesh()


def sundae_cup():
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-2.0, .4), .026)
    v.add(v.lathe([(-1.88, .72), (-1.80, .72), (-1.66, .34), (-1.40, .13), (-1.15, .17), (-1.05, .13), (-.92, .20), (-.70, .58), (-.35, .88), (.08, 1.0), (.14, .98)]))
    for k in range(12):
        a = TAU * k / 12
        v.cut(v.worm(C3((.36 * math.cos(a), .36 * math.sin(a), -.95), (.80 * math.cos(a), .80 * math.sin(a), -.62), (1.10 * math.cos(a), 1.10 * math.sin(a), .0)), .075), .05)
    return v.cut(v.egg((0, 0, .30), (.88, .88, .62))).mesh()


def sundae_wick():
    S = [tube([(.02 + .085 * math.cos(4.2 * t + q), .28 + .085 * math.sin(4.2 * t + q), 1.15 + .62 * t) for t in L(0, 1.0, 26)], .055, 8) for q in (0, math.pi)]
    return join(S + [turned([(1.15, 0), (1.15, .085), (1.80, .085), (1.80, 0)], (.02, .28, 0), 'z', 14)])


def sundae_flame():
    return turned([(1.86, 0), (1.93, .09), (2.02, .11), (2.14, .065), (2.30, 0)], (.02, .28, 0), 'z', 14)


def one_song(vox=.030):
    """JTM_JUKE (song_outer, song_inner, song_face, song_trim)."""
    v = Mud((-1.4, 1.4), (-1.0, 1.0), (-2.1, 2.1), vox)
    arch = lambda r, z0, y0, y1, zc=.75: v.hull([(x, y, z) for y in (y0, y1) for x, z in [(-r, z0), (r, z0)] + [(r * math.cos(a), zc + r * math.sin(a)) for a in L(0, math.pi, 18)]])
    v.add(arch(1.22, -1.75, -.40, .70)).add(v.box((-1.30, 1.30), (-.55, .80), (-1.95, -1.60), .06), .02)
    v.cut(arch(.62, .10, -9, -.18), .02)
    v.cut(v.box((-.72, .72), (-9, -.22), (-1.45, -.35), .05), .02)
    return rough(v, 4, .010).mesh()


def _arch_tube(r, z0, w, y=-.46):
    return tube([(-r, y, z0), (-r, y, .2)] + [(r * math.cos(a), y, .75 + r * math.sin(a)) for a in L(math.pi, 0, 30)] + [(r, y, .2), (r, y, z0)], w, 12)


def song_outer():
    return _arch_tube(1.06, -1.50, .125)


def song_inner():
    return _arch_tube(.80, .0, .085)


def song_face():
    """The grille and the records."""
    out = [tube([(-.60 + .20 * k, -.30, -1.42), (-.60 + .20 * k, -.30, -.38)], .035, 8) for k in range(7)] + [tube([(-.70, -.33, z), (.70, -.33, z)], .035, 8) for z in (-1.15, -.90, -.65)]
    out += [turned([(-.02, 0), (-.02, .36), (.02, .36), (.02, 0)], (-.27 + .18 * k, -.28, .55), 'x', 30) for k in range(4)]
    return join(out)


def song_trim():
    return join([slab((-.80, .80), (-.62, -.38), (-.24, -.02), .04)] + [slab((-.70 + .235 * k, -.54 + .235 * k), (-.68, -.6), (-.19, -.07), .02) for k in range(6)])


def tool_tin(vox=.028):
    """SUPPA: somebody's. It says whose, under the paint (tin_tools, tin_catch)."""
    v = Mud((-1.8, 1.8), (-1.1, 1.3), (-1.2, 1.7), vox)
    v.add(v.box((-1.60, 1.60), (-.72, .72), (-1.05, .30), .06)).cut(v.box((-1.48, 1.48), (-.60, .60), (-.90, 9), .03), .01)
    for z in (-.72, -.02):
        v.add(v.box((-1.64, 1.64), (-.76, .76), (z - .05, z + .05), .02), .02)
    v.cut(v.box((-1.48, 1.48), (-.60, .60), (-.90, 9), .03), .01)
    v.add(v.hull([(x, y, z) for x in (-1.60, 1.60) for y, z in ((.72, .30), (.62, .32), (1.02, 1.42), (1.12, 1.38), (1.16, .95))]), .01)
    v.add(v.worm(C3((-.45, 1.10, 1.18), (-.42, 1.28, 1.22), (.42, 1.28, 1.22), (.45, 1.10, 1.18)), .06))
    return rough(v, 4, .010).mesh()


def tin_tools():
    """A spanner, a hammer, and the fifty-eighth thing."""
    v = Mud((-1.7, 1.7), (-.8, .6), (-.9, 1.5), .024)
    v.add(v.worm([(-1.0, -.10, -.7), (-.72, .05, .78)], .10)).add(v.egg((-.68, .07, .94), (.30, .10, .27)), .04).cut(v.hull([(x, y, z) for y in (-1, 1) for x, z in ((-.78, .88), (-.60, .84), (-.52, 1.5), (-.80, 1.5))]), .01)
    v.add(v.worm([(.15, -.05, -.7), (.40, .0, .92)], .085)).add(v.box((.02, .88), (-.13, .13), (.84, 1.10), .05), .02).add(v.hull([(.0, y, z) for y in (-.13, .13) for z in (.86, 1.08)] + [(-.34, y, .90) for y in (-.13, .13)]), .02)
    v.add(v.worm([(1.0, -.1, -.7), (1.18, -.05, .55)], .055)).add(v.worm([(1.12, -.07, .22), (1.22, -.03, .78)], .13), .02)
    return v.mesh()


def tin_catch():
    return join([slab((x - .16, x + .16), (-.84, -.74), (-.16, .22), .03) for x in (-.95, .95)] + [slab((-1.2, 1.2), (-.42, -.34), (.05, .18), .01)])


def hall_fan(vox=.028):
    """FAN1A0: it goes round. It is the only thing here that finishes (fan_blades)."""
    v = Mud((-1.8, 1.8), (-.8, .8), (-1.8, 1.8), vox)
    v.add(v.box((-1.65, 1.65), (-.40, .40), (-1.65, 1.65), .10)).cut(v.lathe([(-9, 1.45), (9, 1.45)], axis='y'), .02)
    for x in (1.48, -1.48):
        for z in (1.48, -1.48):
            v.cut(v.lathe([(-9, .08), (9, .08)], (x, z), axis='y'))
    for k in range(4):
        a = TAU * k / 4 + .4
        v.add(v.worm([(.3 * math.cos(a), .32, .3 * math.sin(a)), (1.55 * math.cos(a), .32, 1.55 * math.sin(a))], .075), .03)
    v.add(v.lathe([(.05, .40), (.40, .40), (.46, .30)], axis='y'), .03)
    return rough(v, 5, .012).mesh()


def fan_blades():
    v = Mud((-1.5, 1.5), (-.5, .4), (-1.5, 1.5), .024)
    v.add(v.lathe([(-.40, .16), (-.30, .30), (.08, .32)], axis='y'))
    for k in range(3):
        a = TAU * k / 3 + .5
        d, n = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        Y = np.array((0, 1, 0))
        P = [(d * .22 - n * .12, -.06), (d * .22 + n * .14, .10), (d * .75 - n * .30, -.20), (d * .75 + n * .26, .16), (d * 1.26 - n * .34, -.17), (d * 1.26 + n * .20, .12), (d * 1.36 - n * .08, -.03)]
        v.add(v.hull([tuple(p + Y * (y + t - .12)) for p, y in P for t in (-.025, .025)]), .02)
    return v.mesh()


# ================================================================ on a gun
def fan_brake(vox=.028):
    """Muzzle: it is off a very small aeroplane, or a very large desk."""
    v = Mud((-.1, 3.4), (-1.2, 1.2), (-1.2, 1.2), vox)
    v.add(v.lathe([(0, .74), (.4, .74), (.5, .58), (3.0, .58), (3.1, .66), (3.25, .66)], axis='x')).add(v.lathe([(.72, 1.10), (2.55, 1.10)], axis='x')).cut(v.lathe([(.90, .97), (2.75, .97)], axis='x'), .01)
    v.add(v.lathe([(.5, .58), (3.0, .58)], axis='x'))
    for k in range(10):
        a = TAU * k / 10
        v.cut(v.box((1.12, 2.32), (1.03 * math.cos(a) - .17, 1.03 * math.cos(a) + .17), (1.03 * math.sin(a) - .17, 1.03 * math.sin(a) + .17), .05), .01)
    v.add(v.lathe([(.5, .58), (3.0, .58)], axis='x')).cut(v.lathe([(-9, .44), (9, .44)], axis='x'), .01)
    return rough(v, 3, .006).mesh()


def brake_fan():
    v = Mud((.8, 2.6), (-1.1, 1.1), (-1.1, 1.1), .024)
    for k in range(6):
        P = np.array([(1.0 + 1.35 * t, .76 * math.cos(TAU * k / 6 + 1.5 * t), .76 * math.sin(TAU * k / 6 + 1.5 * t)) for t in L(0, 1, 16)])
        v.add(v.worm(P, .12), .01)
    return v.cut(v.lathe([(-9, .56), (9, .56)], axis='x')).mesh()


def reel_sight():
    """Top: an empty reel. You look through the part that was said."""
    v = Mud((-.8, .8), (-1.3, 1.3), (-.05, 2.8), .026)
    v.add(v.box((-.72, .72), (-.46, .46), (0, .28), .05)).add(v.box((-.18, .18), (-.26, .26), (.2, .56), .04), .03)
    v.add(v.lathe([(-.16, 1.10), (.16, 1.10)], (0, 1.58), axis='x')).cut(v.lathe([(-9, .82), (9, .82)], (0, 1.58), axis='x'), .01)
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        v.add(v.worm([(0, .20 * math.cos(a), 1.58 + .20 * math.sin(a)), (0, .95 * math.cos(a), 1.58 + .95 * math.sin(a))], (.028, .07)), .02)
    return v.mesh()


def sight_ring():
    return join([at(ring(.20, .022), (0, 0, 1.58), (0, 0, 90)), ball((0, 0, 1.58), .042, 10)])


def side_song():
    """Side: off the front of the machine. It knows the tune."""
    v = Mud((-1.9, 1.9), (-.05, .8), (-.75, .75), .028)
    v.add(v.box((-1.0, 1.0), (0, .22), (-.42, .42), .05)).add(v.box((-1.50, 1.50), (.18, .36), (-.52, .52), .06), .03)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.36, s * 1.66)), (.18, .74), (-.60, .60), .06), .02)
    return v.mesh()


def _tubes(z):
    return tube([(-1.45, .52, z), (1.45, .52, z)], .15, 16)


def under_slice(vox=.024):
    """Under: for the cake. It is a big cake."""
    v = Mud((.6, 5.4), (-.4, .4), (-1.9, .0), vox)
    v.add(v.worm(C3((.7, 0, -.68), (1.8, 0, -.66), (2.35, 0, -.92)), (.13, .12, .10)))
    O = np.array([(2.05, -.72), (2.35, -.50), (4.35, -.62), (5.20, -1.06), (4.40, -1.46), (2.35, -1.52), (2.05, -1.28)])
    v.add(v.hull([(x, t * (.05 if 0 < i < 5 else .03), z) for i, (x, z) in enumerate(O) for t in (1, -1)]), .02)
    for k in range(4):
        x = 2.55 + .44 * k
        v.cut(v.hull([(x + dx, y, z) for y in (-1, 1) for dx, z in ((0, -1.24), (.12, -1.24), (.22, -.84), (.10, -.84))]), .01)
    for k in range(9):
        x = 2.42 + .24 * k
        v.cut(v.hull([(x + dx, y, z) for y in (-1, 1) for dx, z in ((-.09, -1.62), (.09, -1.62), (0, -1.38))]))
    return v.mesh()


def slice_grip():
    v = Mud((-.1, 1.8), (-.6, .6), (-1.2, .1), .028)
    v.add(v.box((0, 1.5), (-.36, .36), (-.30, 0), .05)).add(v.hull([(x, s * y, z) for s in (1, -1) for x, y, z in ((.05, .32, -.2), (1.45, .32, -.2), (.15, .32, -1.0), (1.55, .28, -.96))]), .12)
    for x in (.45, 1.10):
        v.add(v.egg((x, .33, -.62), (.12, .08, .12))).add(v.egg((x, -.33, -.62), (.12, .08, .12)))
    return v.mesh()


def reel_mag(vox=.028):
    """Magazine: it is all on here. All of it."""
    v = Mud((-1.3, 1.3), (-.85, .85), (-3.9, .1), vox)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05)).add(v.box((-1.08, 1.08), (-.46, .46), (-3.70, -.55), .14), .02)
    for s in (1, -1):
        for z in (-1.42, -2.86):
            v.cut(v.lathe([(-9, .66), (-.30, .66)] if s < 0 else [(.30, .66), (9, .66)], (0, z), axis='y'), .02)
    return rough(v, 3, .006).mesh()


def mag_reels():
    v = Mud((-.8, .8), (-.7, .7), (-3.6, -.7), .022)
    for s in (1, -1):
        for z, t in ((-1.42, .4), (-2.86, 1.3)):
            _reel(v, (0, z), *sorted((s * .46, s * .52)), .60, 3, t)
            v.add(v.lathe(sorted([(s * .28, .12), (s * .58, .10)]), (0, z), axis='y'))
    return v.mesh()


def mag_tape():
    return join([turned([(y0, 0), (y0, r), (y1, r), (y1, 0)], (0, 0, z), 'y', 50) for s in (1, -1) for z, r in ((-1.42, .54), (-2.86, .34)) for y0, y1 in (sorted((s * .29, s * .44)),)])


_hang = lambda p: at(p, (0, 0, -2.55), (0, 8, 180), scale=.50)
tiny_white, tiny_pink, tiny_blue, tiny_cup, tiny_wick, tiny_flame = [(lambda f=f: _hang(f())) for f in (last_sundae, sundae_pink, sundae_blue, sundae_cup, sundae_wick, sundae_flame)]


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.40)], .26, .035)])


SHEET = dict(tape_deck=(tape_deck, 'deck_black', 0), his_chair=(his_chair, 'chair_cloth', 0), last_sundae=(last_sundae, 'cake_white', 0), one_song=(one_song, 'floor_block', 0), tool_tin=(tool_tin, 'door_red', 0), hall_fan=(hall_fan, 'door_plain', 0), last_cake=(lambda: last_cake(), 'cookie_bake', 0))
WITH = dict(tape_deck=[('deck_reels', deck_reels, 'door_plain'), ('deck_tape', deck_tape, 'tape_brown'), ('deck_lamps', deck_lamps, 'juke_amber')], his_chair=[('chair_frame', chair_frame, 'door_plain')], last_sundae=[('sundae_pink', sundae_pink, 'break_goop'), ('sundae_blue', sundae_blue, 'cookie_bake'), ('sundae_cup', sundae_cup, 'door_plain'), ('sundae_wick', sundae_wick, 'door_red'), ('sundae_flame', sundae_flame, 'juke_amber')], one_song=[('song_outer', song_outer, 'juke_amber'), ('song_inner', song_inner, 'juke_rose'), ('song_face', song_face, 'door_plain'), ('song_trim', song_trim, 'juke_aqua')],
            tool_tin=[('tin_tools', tin_tools, 'door_plain'), ('tin_catch', tin_catch, 'door_plain')], hall_fan=[('fan_blades', fan_blades, 'deck_black')], last_cake=[('cake_ice', lambda: cake_ice(), 'cake_white'), ('cake_plate', lambda: cake_plate(), 'door_blue')])


def last_cake():
    """CAKEA0: one piece gone already, and it is only the morning (cake_ice, cake_plate)."""
    v = Mud((-1.5, 1.5), (-1.5, 1.5), (-1.0, .7), .028)
    v.add(v.lathe([(-.85, 1.20), (-.28, 1.22)])).add(v.lathe([(-.20, 1.22), (.36, 1.20)])).add(v.lathe([(-.4, 1.12), (0, 1.12)]))
    v.cut(v.hull([(x, y, z) for z in (-2, 2) for x, y in ((.10, -.10), (-.55, -2.2), (1.35, -2.0))]), .01)
    return rough(v, 9, .035).mesh()


def cake_ice():
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-.6, 1.1), .028)
    v.add(v.lathe([(.32, 1.30), (.52, 1.32), (.62, 1.22)]))
    for k in range(20):
        a = TAU * k / 20
        d = (.52, .22, .40, .60, .28)[k % 5]
        v.add(v.worm([(1.24 * math.cos(a), 1.24 * math.sin(a), .48), (1.27 * math.cos(a), 1.27 * math.sin(a), .42 - d)], (.15, .11)), .07)
    for k in range(9):
        a = TAU * k / 9
        v.add(v.egg((.92 * math.cos(a), .92 * math.sin(a), .72), (.19, .19, .15)), .04).add(v.egg((.92 * math.cos(a), .92 * math.sin(a), .86), (.09, .09, .10)), .04)
    v.add(v.lathe([(-.27, 1.16), (-.20, 1.16)]))
    return v.cut(v.hull([(x, y, z) for z in (-2, 2) for x, y in ((.10, -.10), (-.55, -2.2), (1.35, -2.0))]), .01).mesh()


def cake_plate():
    return turned([(-1.12, 0), (-1.12, .70), (-1.02, 1.0), (-.92, 1.62), (-.86, 1.62), (-.90, 1.0), (-.90, 0)], (0, 0, 0), 'z', 64)


# what this mod puts on a gun. It has none of its own: docs/mods/dmax/KIT.md. Nothing here fires
ATTACH = dict(
    DeskFan=dict(tag='Off a Very Large Desk', place='muzzle', size=2, does=dict(hurt=1.06, kick=.76, long=3.25), parts=[('cage', fan_brake, 'door_plain', 0.0), ('blades', brake_fan, 'door_orange', 0.0)]),
    ReelSight=dict(tag='The Part That Was Said', place='top', size=2, does=dict(sight=(0, 0, 1.58)), parts=[('reel', reel_sight, 'door_plain', 0.0), ('ring', sight_ring, 'juke_rose', 0.0)]),
    SideSong=dict(tag='Knows the Tune', place='side', size=2, does=dict(light=1), parts=[('case', side_song, 'door_plain', 0.0), ('one', lambda: _tubes(.32), 'juke_rose', 0.0), ('two', lambda: _tubes(0), 'juke_amber', 0.0), ('three', lambda: _tubes(-.32), 'juke_aqua', 0.0)]),
    CakeSlice=dict(tag='It Is a Big Cake', place='under', size=2, does=dict(blade=90), parts=[('slice', under_slice, 'door_plain', 0.0), ('grip', slice_grip, 'floor_block', 0.0)]),
    ReelMag=dict(tag='It Is All on Here', place='magazine', size=3, does=dict(more=58), parts=[('case', reel_mag, 'deck_black', 0.0), ('reels', mag_reels, 'door_plain', 0.0), ('tape', mag_tape, 'tape_brown', 0.0)]),
    TinySundae=dict(tag='Make Fifty-Eight Wishes', place='charm', size=1, does={}, parts=[('white', tiny_white, 'cake_white', 0.0), ('pink', tiny_pink, 'break_goop', 0.0), ('brown', tiny_blue, 'cookie_bake', 0.0), ('cup', tiny_cup, 'door_plain', 0.0), ('wick', tiny_wick, 'door_red', 0.0), ('flame', tiny_flame, 'juke_amber', 0.0), ('chain', tiny_ring, 'door_plain', 0.0)]))
