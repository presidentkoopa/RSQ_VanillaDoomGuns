"""DBP 9, Legend of the Hidden Tech: its own fittings: the temple, the studio in it, and the thing under both. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _block(x, y, z, r):
    return slab((-x / 2, x / 2), (-y / 2, y / 2), (-z / 2, z / 2), r)


_tipped = lambda fn: lambda: at(fn(), (0, 0, 0), (38, 0, 0), scale=.80)
_faced = lambda fn: lambda: at(fn(), (0, 0, 0), (0, 0, 180))


def stone_host(vox=.036):
    """OLMEC's wall, our own head: square, cross, and it does the questions (host_eyes, host_mouth)."""
    v = Mud((-1.85, 1.85), (-1.45, .95), (-2.0, 2.1), vox)
    v.add(v.box((-1.45, 1.45), (-.75, .8), (-1.75, 1.35), .22)).add(v.box((-1.62, 1.62), (-.92, .85), (1.05, 1.62), .08), .04).add(v.box((-1.30, 1.30), (-.80, .75), (1.55, 1.92), .06), .04)
    for k in range(7):
        x = -1.32 + .44 * k
        v.cut(v.box((x - .09, x + .09), (-9, -.84), (1.20, 1.46), .02), .02)
    for s in (1, -1):
        v.add(v.hull([(s * .10, -1.12, .50), (s * .10, -.7, .50), (s * 1.30, -.98, .92), (s * 1.30, -.6, .92), (s * .12, -1.12, .78), (s * 1.26, -.94, 1.10), (s * .12, -.6, .80), (s * 1.26, -.6, 1.10)]), .06)
        v.cut(v.box(sorted((s * .32, s * 1.06)), (-9, -.56), (.16, .52), .04), .04)
        v.add(v.box(sorted((s * 1.40, s * 1.72)), (-.30, .35), (-.55, .70), .08), .05).cut(v.rodx(0, .05, .17, -9, 9), .03)
        v.cut(v.worm([(s * .50, -.86, .02), (s * 1.16, -.86, -.62)], .06), .04)
    v.add(v.hull([(-.16, -.7, .66), (.16, -.7, .66), (-.40, -1.30, -.18), (.40, -1.30, -.18), (-.40, -.7, -.30), (.40, -.7, -.30)]), .05)
    v.cut(v.box((-.86, .86), (-9, -.38), (-1.34, -.58), .04), .04).add(v.box((-.96, .96), (-.95, -.6), (-.62, -.46), .04), .03).add(v.box((-.90, .90), (-.92, -.55), (-1.50, -1.28), .04), .03)
    v.cut(v.box((-.98, -.955), (-9, 9), (-9, -.55), .005), .01).cut(v.box((.955, .98), (-9, 9), (-9, -.55), .005), .01)
    return rough(v, 3, .022).mesh()


def host_eyes():
    return join([at(turned([(-.42, 0), (-.42, .10), (-.50, .22), (-.62, .24), (-.68, .14), (-.70, 0)], (0, 0, 0), 'x', 40), (s * .69, 0, .34), (0, 0, 90)) for s in (1, -1)])


def host_mouth():
    """A loudspeaker. Of course it is."""
    v = Mud((-1.0, 1.0), (-.72, -.2), (-1.4, -.5), .026)
    v.add(v.box((-.86, .86), (-.44, -.30), (-1.34, -.58), .02))
    for k in range(5):
        z = -1.24 + .14 * k
        v.add(v.box((-.84, .84), (-.60, -.38), (z - .035, z + .035), .02), .01)
    for x in (-.42, 0, .42):
        v.add(v.box((x - .03, x + .03), (-.56, -.38), (-1.32, -.60), .01), .01)
    return v.mesh()


def air_sign():
    """ONAIR, off the wall (sign_glow, sign_hang)."""
    v = Mud((-2.0, 2.0), (-.55, .5), (-.85, .85), .030)
    return v.add(v.box((-1.85, 1.85), (-.36, .36), (-.70, .70), .10)).cut(v.box((-1.64, 1.64), (-9, -.22), (-.50, .50), .05), .02).cut(v.box((-.03, .03), (.2, 9), (-9, 9)), .01).mesh()


def sign_glow():
    def draw(b, m):
        b.words('ON AIR', (0, 0), .60, 'inlay', kind='plain', track=.05)
        m |= (b.inlay * 255).astype(np.uint8)
    return at(fret(draw, 1.62, thick=.10, y=0, tall=.55, vox=.020), (0, -.25, 0))


def sign_hang():
    out = [chain([(s * 1.4, 0, .74), (s * 1.4, 0, 1.75)], .30, .045) for s in (1, -1)]
    v = Mud((-1.65, 1.65), (-.12, .12), (.55, .95), .024)
    for s in (1, -1):
        v.add(v.rodx(0, .78, .05, *sorted((s * 1.28, s * 1.52)))).add(v.box(sorted((s * 1.27, s * 1.33)), (-.08, .08), (.66, .84), .01)).add(v.box(sorted((s * 1.47, s * 1.53)), (-.08, .08), (.66, .84), .01))
    return join(out + [v.mesh()])


def answer_box(vox=.034):
    """Where you stand (box_button, box_score, box_stone)."""
    v = Mud((-1.5, 1.5), (-1.2, 1.1), (-2.0, 1.25), vox)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.05, -.72, -1.55), (1.05, .75, -1.55), (1.28, -1.0, .55), (1.28, .95, .55), (1.28, -1.0, .72), (1.28, .95, 1.05))]))
    v.cut(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.86, -1.4, -.12), (.86, -1.4, .42), (.86, -.80, .42), (.80, -.72, -.12))]), .03)
    for k in range(5):
        v.cut(v.box((-.7, .7), (-9, -.55), (-1.34 + .20 * k, -1.24 + .20 * k), .02), .01)
    return v.add(v.lathe([(.7, .62), (.98, .58)], (0, 0)), .03).mesh()


def box_button():
    return turned([(.86, 0), (.86, .46), (1.08, .46), (1.20, .40), (1.26, .24), (1.27, 0)], (0, 0, 0), 'z', 56)


def box_score():
    def draw(b, m):
        b.words('000', (0, 0), .46, 'inlay', kind='plain', track=.10)
        m |= (b.inlay * 255).astype(np.uint8)
    return at(fret(draw, .84, thick=.10, tall=.32, vox=.018), (0, -.84, .16), (0, 0, 0))


def box_stone():
    v = Mud((-1.6, 1.6), (-1.2, 1.2), (-2.15, -1.4), .036)
    return rough(v.add(v.box((-1.42, 1.42), (-1.0, 1.0), (-2.0, -1.50), .07)), 5, .024).mesh()


def hot_lamp(vox=.032):
    """Eleven of these, and it is still dark (lamp_bulb, lamp_yoke)."""
    v = Mud((-1.4, 1.4), (-1.5, 1.6), (-1.4, 1.4), vox)
    v.add(v.rody(0, 0, 1.02, -.95, .55, .06)).add(v.rody(0, 0, .74, .5, 1.25, .16), .05).cut(v.rody(0, 0, .86, -9, -.10), .02)
    for k in range(4):
        v.add(v.rody(0, 0, .84, .72 + .14 * k, .77 + .14 * k, .01))
    for k in range(4):
        a = TAU * (k + .5) / 4
        v.add(v.egg((1.0 * math.cos(a), -.96, 1.0 * math.sin(a)), (.10, .10, .10)))
    return v.mesh()


def lamp_bulb():
    return join([turned([(-.52, 0), (-.50, .34), (-.36, .60), (-.12, .82), (-.06, .84), (-.06, 0)], (0, 0, 0), 'y', 56)])


def lamp_yoke():
    out = [at(_block(.26, .05, 1.6, .02), (s * 1.24, .05, .55)) for s in (1, -1)] + [at(_block(2.62, .30, .07, .02), (0, .05, 1.36))]
    out += [turned([(s * 1.02, 0), (s * 1.02, .11), (s * 1.30, .11), (s * 1.31, .20), (s * 1.42, .20), (s * 1.43, 0)][::s], (0, .05, 0), 'x', 24) for s in (1, -1)]
    out += [turned([(1.36, 0), (1.36, .13), (1.75, .13), (1.76, 0)], (0, .05, 0), 'z', 24)]
    w = Mud((-1.45, 1.45), (-1.75, -.85), (-1.0, 1.0), .034)
    for s in (1, -1):
        w.add(w.hull([(s * 1.0, -.98, -.70), (s * 1.07, -.98, -.70), (s * 1.33, -1.60, -.84), (s * 1.26, -1.60, -.84), (s * 1.0, -.98, .70), (s * 1.07, -.98, .70), (s * 1.33, -1.60, .84), (s * 1.26, -1.60, .84)]))
    return join(out + [w.mesh()])


def tech_block(vox=.034):
    """INCTEKF: a corner off the wall, with the stone gone from the middle of it (block_core)."""
    v = Mud((-1.8, 1.8), (-1.2, 1.1), (-1.9, 1.9), vox)
    for j, z in enumerate((-1.42, -.47, .48, 1.42)):
        for q in range(2):
            x = -.86 + 1.72 * q + (.30 if j % 2 else -.30) * (1 if q == 0 else 1)
            v.add(v.box((max(-1.62, x - .83), min(1.62, x + .83)), (-.86, .86), (z - .44, z + .44), .07))
        if j % 2 == 0:
            v.add(v.box((1.45, 1.62), (-.86, .86), (z - .44, z + .44), .05))
        else:
            v.add(v.box((-1.62, -1.45), (-.86, .86), (z - .44, z + .44), .05))
    v.cut(v.hull([(x, y, z) for y in (-1.5, -.30) for x, z in ((-.95, .35), (-.60, 1.05), (.35, 1.22), (1.0, .55), (.85, -.55), (.10, -1.10), (-.75, -.80))]), .06)
    return rough(v, 7, .030).mesh()


def block_core():
    v = Mud((-1.2, 1.2), (-.95, .1), (-1.3, 1.4), .030)
    v.add(v.box((-1.1, 1.1), (-.40, 0), (-1.2, 1.3), .02))
    for x, z, w, t, d in ((-.35, .35, .30, .22, .72), (.42, .10, .22, .40, .62), (-.10, -.45, .42, .18, .78), (.20, .75, .26, .14, .60)):
        v.add(v.box((x - w, x + w), (-d, -.3), (z - t, z + t), .02), .01)
    return v.mesh()


def sun_switch(vox=.032):
    """SW1STARG: put your hand flat on it (switch_sun)."""
    v = Mud((-1.7, 1.7), (-.7, .6), (-1.7, 1.7), vox)
    v.add(v.box((-1.5, 1.5), (-.20, .45), (-1.5, 1.5), .06)).add(v.box((-1.5, 1.5), (-.36, .2), (-1.5, 1.5), .05)).cut(v.box((-1.16, 1.16), (-9, -.16), (-1.16, 1.16), .04), .02)
    for s in (1, -1):
        for t in (1, -1):
            v.cut(v.box(sorted((s * 1.24, s * 1.42)), (-9, -.28), sorted((t * 1.24, t * 1.42)), .02), .01)
    v.cut(v.rody(0, 0, .98, -9, 0), .02)
    return rough(v, 9, .016).mesh()


def switch_sun():
    def draw(b, m):
        for k in range(12):
            a = TAU * k / 12
            K._poly(b, m, [K.pol(.50, a - .20), K.pol(.88 if k % 2 == 0 else .72, a), K.pol(.50, a + .20)])
        K._dot(b, m, (0, 0), .58)
    return join([at(fret(draw, .95, thick=.20, vox=.022), (0, -.12, 0)), at(ball((0, 0, 0), .42, 24), (0, -.18, 0))])


def prize_crate(vox=.034):
    """HBOX02 (crate_straps, crate_prize)."""
    v = Mud((-1.8, 1.8), (-1.4, 1.4), (-1.5, 1.3), vox)
    v.add(v.box((-1.5, 1.5), (-1.1, 1.1), (-1.3, .70), .03)).cut(v.box((-1.34, 1.34), (-.94, .94), (-1.1, 9), .02), .02)
    for k in range(5):
        x = -1.2 + .6 * k
        v.cut(v.box((x + .29, x + .31), (-9, -1.06), (-1.2, .62)), .01)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.24, s * 1.62)), (-1.24, -1.0), (-1.38, .78), .03)).add(v.box((-1.62, 1.62), (-1.22, -1.0), sorted((s * .98 - .30, s * .98 - .60)), .02))
    v.add(v.worm([(-1.2, -1.14, -1.1), (1.2, -1.14, .45)], .11))
    return rough(v, 11, .008).mesh()


def crate_straps():
    out = [at(_block(.42, .05, .42, .02), (s * 1.44, -1.28, z)) for s in (1, -1) for z in (-1.18, .56)]
    out += [at(ball((0, 0, 0), .045, 8), (s * 1.44 + a, -1.32, z + c)) for s in (1, -1) for z in (-1.18, .56) for a in (-.12, .12) for c in (-.12, .12)]
    return join(out)


def crate_prize():
    v = Mud((-1.4, 1.4), (-1.0, 1.0), (-.2, 1.3), .034)
    rng = np.random.default_rng(2)
    v.add(v.egg((0, 0, .1), (1.3, .9, .72)))
    for _ in range(16):
        a, r = rng.uniform(0, TAU), rng.uniform(0, 1)
        v.add(v.egg((1.0 * r * math.cos(a), .68 * r * math.sin(a), .62 - .30 * r * r), (.26, .22, .20)), .08)
    return v.mesh()


def cue_camera(vox=.032):
    """Number two. Always number two (cam_glass, cam_tally)."""
    v = Mud((-1.35, 1.35), (-2.0, 1.9), (-1.2, 1.7), vox)
    v.add(v.box((-.72, .72), (-.80, 1.45), (-.70, .72), .08)).add(v.rody(0, 0, .56, -1.30, -.7, .04), .02).add(v.rody(0, 0, .66, -1.62, -1.22, .04), .02).cut(v.rody(0, 0, .50, -9, -1.10), .02)
    for k in range(18):
        a = TAU * k / 18
        v.cut(v.box((.64 * math.cos(a) - .03, .64 * math.cos(a) + .03), (-1.58, -1.26), (.64 * math.sin(a) - .03, .64 * math.sin(a) + .03)), .01)
    for y, r in ((-.10, .54), (1.0, .54)):
        v.add(v.rodx(y, 1.10, r, -.24, .24, .04), .02).cut(v.rodx(y, 1.10, .14, -9, 9), .01)
        for k in range(5):
            a = TAU * k / 5
            v.cut(v.rodx(y + .32 * math.cos(a), 1.10 + .32 * math.sin(a), .10, .18, 9), .01).cut(v.rodx(y + .32 * math.cos(a), 1.10 + .32 * math.sin(a), .10, -9, -.18), .01)
    v.add(v.box((.70, 1.10), (.50, 1.35), (.0, .50), .06), .02).add(v.box((-.24, .24), (-.45, .75), (-1.05, -.6), .04), .02)
    return v.mesh()


def cam_glass():
    return turned([(-1.30, 0), (-1.27, .20), (-1.18, .38), (-1.08, .48), (-1.02, .48), (-1.02, 0)], (0, 0, 0), 'y', 44)


def cam_tally():
    v = Mud((-.4, .4), (-1.1, -.6), (.55, 1.05), .020)
    return v.add(v.box((-.20, .20), (-.92, -.70), (.66, .90), .05)).mesh()


def vine_rope():
    """JSVINE (vine_leaves)."""
    out = []
    for k in range(3):
        t = L(0, 1, 70)
        out.append(tube(np.c_[-1.9 + 3.8 * t, .22 * np.cos(13 * t + TAU * k / 3), .55 * np.sin(5 * t + .4) * .6 + .22 * np.sin(13 * t + TAU * k / 3)], .10 - .02 * k, 9))
    return join(out)


def vine_leaves():
    rng, out = np.random.default_rng(8), []
    v = Mud((-2.6, 2.6), (-1.0, .9), (-1.3, 1.3), .028)
    for k in range(24):
        t = (k + .5) / 24
        c = np.array((-1.9 + 3.8 * t, rng.uniform(-.30, 0), .33 * math.sin(5 * t + .4)))
        a = rng.uniform(0, TAU)
        d = np.array((math.cos(a), 0, math.sin(a)))
        v.add(v.egg(tuple(c + d * .42), (.30, .045, .17), turn=-math.degrees(a), tip=rng.uniform(-25, 25)), .01).add(v.worm([tuple(c), tuple(c + d * .2)], .03), .01)
        v.cut(v.worm([tuple(c + d * .16 - (0, .06, 0)), tuple(c + d * .66 - (0, .06, 0))], .016), .01)
    return v.mesh()


# ================================================================ on a gun
def boom_sock():
    """Muzzle: say it here."""
    return bush([(.35, .50), (.35, .80), (.55, 1.02), (1.0, 1.12), (2.6, 1.12), (3.05, 1.02), (3.25, .80), (3.27, .50)], n=64)


def boom_tube():
    return join([bush([(.0, .47), (0, .66), (.30, .66), (.34, .55), (3.4, .55), (3.4, .47)], n=48)] + [bush([(x, .5), (x, .74), (x + .10, .74), (x + .10, .5)], n=48) for x in (.06, .22)])


def cue_sight():
    """Top: it tells you what to say next. It is always the same word."""
    v = Mud((-.95, .95), (-1.25, 1.25), (-.05, 2.6), .030)
    v.add(v.box((-.80, .80), (-.50, .50), (0, .30), .05)).add(v.box((-.14, .14), (-.20, .20), (.2, .6), .03), .03)
    v.add(v.box((-.16, .16), (-1.10, 1.10), (.55, 2.40), .08), .02).cut(v.box((-9, 9), (-.92, .92), (.74, 2.22), .05), .02)
    for s in (1, -1):
        v.add(v.hull([(-.55, s * 1.06, .62), (-.55, s * 1.12, .62), (-.12, s * 1.02, .56), (-.12, s * 1.10, .56), (-.55, s * 1.06, 2.30), (-.55, s * 1.12, 2.30), (-.12, s * 1.02, 2.38), (-.12, s * 1.10, 2.38)]))
    v.add(v.hull([(-.55, s * y, 2.32 + t) for s in (1, -1) for y in (1.08,) for t in (0, .05)] + [(-.12, s * 1.08, 2.36 + t) for s in (1, -1) for t in (0, .05)]))
    return v.mesh()


def cue_mark():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .022, 7)
    return join([P((-.86, 1.48), (-.22, 1.48)), P((.22, 1.48), (.86, 1.48)), P((0, .80), (0, 1.26)), P((-.14, 1.36), (0, 1.48), (.14, 1.36)), ball((0, 0, 1.48), .038, 9)] + [P((s * .80, 1.95), (s * .80, 2.12), (s * .62, 2.12)) for s in (1, -1)])


_H = dict(to=(1.0, .92, 0), turn=(0, 0, 90), scale=.46)


def side_lamp():
    v = Mud((-1.05, 1.05), (-.05, .7), (-.42, .42), .030)
    v.add(v.box((-.85, .85), (0, .20), (-.30, .30), .04)).add(v.box((-.30, .30), (.1, .52), (-.16, .16), .04), .03)
    return join([v.mesh(), at(hot_lamp(), **_H)])


def side_bulb():
    return at(lamp_bulb(), **_H)


def side_yoke():
    return at(lamp_yoke(), **_H)


def last_round(vox=.028):
    """Under: chipped out of one piece, long before."""
    v = Mud((.6, 4.5), (-.35, .35), (-1.75, .1), vox)
    Z = lambda x: -.62 - .10 * math.sin((x - .9) * 1.0)
    P = [(1.0, -.20), (2.4, -.14), (3.5, -.32), (4.35, -.86), (3.5, -1.24), (2.3, -1.40), (1.0, -1.18)]
    v.add(v.hull([(x, 0, z) for x, z in P] + [(x, s * .17, z) for s in (1, -1) for x, z in ((1.0, -.45), (1.0, -.95), (2.4, -.60), (3.3, -.75), (2.4, -.90))]))
    rng = np.random.default_rng(12)
    for k in range(13):
        x = 1.25 + .24 * k
        for s in (1, -1):
            zt = np.interp(x, [1.0, 2.4, 3.5, 4.35], [-.20, -.14, -.32, -.86])
            zb = np.interp(x, [1.0, 2.3, 3.5, 4.35], [-1.18, -1.40, -1.24, -.86])
            v.cut(v.egg((x + rng.uniform(-.05, .05), s * .19, zb + .10), (.16, .155, .26)), .008).cut(v.egg((x + rng.uniform(-.05, .05), s * .19, zt - .10), (.15, .155, .24)), .008)
    return v.mesh()


def round_grip():
    v = Mud((-.1, 1.7), (-.55, .55), (-1.55, .1), .032)
    v.add(v.box((.0, 1.45), (-.36, .36), (-.30, 0), .05)).add(v.box((.15, 1.35), (-.30, .30), (-1.35, -.2), .10), .04)
    for k in range(3):
        v.add(v.box((.28 + .36 * k, .52 + .36 * k), (-.36, .36), (-1.40, -.24), .05), .01)
    return rough(v, 5, .014).mesh()


def button_mag():
    """Magazine: hit it if you know."""
    v = Mud((-1.0, 1.0), (-.75, .75), (-3.75, .1), .032)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05)).add(v.box((-.86, .86), (-.56, .56), (-3.5, -.62), .10), .03)
    v.cut(v.box((-.62, .62), (-9, -.44), (-1.55, -.95), .03), .01)
    for k in range(4):
        v.cut(v.box((-9, -.80), (-.36, .36), (-1.3 - .55 * k, -1.18 - .55 * k), .02), .01).cut(v.box((.80, 9), (-.36, .36), (-1.3 - .55 * k, -1.18 - .55 * k), .02), .01)
    return v.add(v.rody(0, -2.52, .70, -.70, -.4, .05), .02).mesh()


def mag_button():
    return turned([(-.62, 0), (-.62, .54), (-.80, .54), (-.93, .46), (-.99, .27), (-1.0, 0)][::-1], (0, 0, -2.52), 'y', 52)


def mag_score():
    def draw(b, m):
        b.words('045', (0, 0), .42, 'inlay', kind='plain', track=.06)
        m |= (b.inlay * 255).astype(np.uint8)
    return at(fret(draw, .60, thick=.07, tall=.28, vox=.016), (0, -.46, -1.25))


_hang = lambda p: at(p, (.05, 0, -1.95), (0, 6, 180), scale=.44)


def tiny_host():
    """Pull the string. He has four things he says."""
    return _hang(stone_host())


def tiny_heyes():
    return _hang(host_eyes())


def tiny_hmouth():
    return _hang(host_mouth())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.02, 0, -1.15)], .26, .035)])


SHEET = dict(stone_host=(stone_host, 'temple_brown', 0), air_sign=(air_sign, 'stage_black', 0), answer_box=(answer_box, 'show_steel', 0), hot_lamp=(hot_lamp, 'stage_black', 0), tech_block=(tech_block, 'temple_moss', 0), sun_switch=(sun_switch, 'temple_grey', 0), prize_crate=(_tipped(prize_crate), 'set_wood', 0), cue_camera=(cue_camera, 'show_steel', 0), vine_rope=(vine_rope, 'vine_green', 0))
WITH = dict(stone_host=[('host_eyes', host_eyes, 'led_green'), ('host_mouth', host_mouth, 'stage_black')], air_sign=[('sign_glow', sign_glow, 'led_red'), ('sign_hang', sign_hang, 'show_steel')], answer_box=[('box_button', box_button, 'led_red'), ('box_score', box_score, 'led_green'), ('box_stone', box_stone, 'temple_red')], hot_lamp=[('lamp_bulb', lamp_bulb, 'studio_white'), ('lamp_yoke', lamp_yoke, 'show_steel')], tech_block=[('block_core', block_core, 'hidden_tech')],
            sun_switch=[('switch_sun', switch_sun, 'sun_yellow')], prize_crate=[('crate_straps', _tipped(crate_straps), 'show_steel'), ('crate_prize', _tipped(crate_prize), 'prize_gold')], cue_camera=[('cam_glass', cam_glass, 'black_glass'), ('cam_tally', cam_tally, 'led_red')], vine_rope=[('vine_leaves', vine_leaves, 'vine_green')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    BoomSock=dict(tag='Say It Here', place='muzzle', size=2, does=dict(hurt=.95, quiet=.7, long=3.4), parts=[('sock', boom_sock, 'fur_sock', 0.0), ('tube', boom_tube, 'show_steel', 0.0)]),
    CueSight=dict(tag='Next Line', place='top', size=2, does=dict(sight=(0, 0, 1.48)), parts=[('frame', cue_sight, 'stage_black', 0.0), ('mark', cue_mark, 'led_green', 0.0)]),
    HotLamp=dict(tag='Number Eleven', place='side', size=2, does=dict(light=1), parts=[('can', side_lamp, 'stage_black', 0.0), ('bulb', side_bulb, 'studio_white', 0.0), ('yoke', side_yoke, 'show_steel', 0.0)]),
    LastRound=dict(tag='The Final Round', place='under', size=2, does=dict(blade=95), parts=[('blade', last_round, 'black_glass', 0.0), ('grip', round_grip, 'temple_red', 0.0)]),
    ButtonMag=dict(tag='Hit It If You Know', place='magazine', size=2, does=dict(more=45), parts=[('box', _faced(button_mag), 'show_steel', 0.0), ('button', _faced(mag_button), 'led_red', 0.0), ('score', _faced(mag_score), 'led_green', 0.0)]),
    TinyHost=dict(tag='Four Things He Says', place='charm', size=1, does={}, parts=[('stone', tiny_host, 'temple_brown', 0.0), ('eyes', tiny_heyes, 'led_green', 0.0), ('mouth', tiny_hmouth, 'stage_black', 0.0), ('chain', tiny_ring, 'show_steel', 0.0)]))
