"""DBP 54, Steamy Bathhouse: its own fittings: what is on the walls, in the water and under the towels. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


_tip = lambda fn, a, k=1.0: lambda: at(fn(), (0, 0, 0), (a, 0, 0), scale=k)


def hot_tap(vox=.030):
    """Hot. Not on, but hot (tap_wheel, tap_drop, tap_wall)."""
    v = Mud((-1.3, 1.3), (-1.7, .9), (-1.3, 1.7), vox)
    v.add(v.worm(C3((0, .5, .20), (0, -.55, .20), (0, -1.10, .05), (0, -1.18, -.55)), (.34, .32, .31, .32)), .03)
    v.add(v.lathe([(-.72, .42), (-.52, .42), (-.46, .34)], (0, -1.18)), .02).cut(v.lathe([(-9, .24), (-.55, .24), (-.2, .15)], (0, -1.18)), .02)
    v.add(v.lathe([(.2, .36), (.62, .30), (.70, .40), (.84, .40), (.90, .20), (1.2, .14)], (0, -.30)), .03)
    for y in (.30, .02):
        v.add(v.rody(0, .20, .46, y - .07, y + .07, .03), .02)
    return v.mesh()


def tap_wheel():
    v = Mud((-1.0, 1.0), (-1.3, .7), (.9, 1.6), .028)
    v.add(v.meet(v.hoop((0, -.30, 1.22), .66, .10, 'z'), v.F * 0 + 9)).add(v.lathe([(1.08, .20), (1.36, .20), (1.44, .12)], (0, -.30)), .02)
    for k in range(5):
        a = TAU * k / 5
        v.add(v.worm([(0, -.30, 1.22), (.64 * math.cos(a), -.30 + .64 * math.sin(a), 1.22)], .07), .03)
    return v.mesh()


def tap_drop():
    return at(turned([(-.50, 0), (-.46, .10), (-.36, .13), (-.24, .10), (-.10, .035), (.02, .012)], (0, 0, 0), 'z', 24), (0, -1.18, -.78))


def tap_wall():
    v = Mud((-1.5, 1.5), (.3, 1.0), (-1.3, 1.6), .034)
    return v.add(v.box((-1.35, 1.35), (.44, .86), (-1.12, 1.42), .04)).mesh()


def oil_lamp(vox=.028):
    """CBRAA0 (lamp_chain, lamp_oil)."""
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-1.7, .3), vox)
    v.add(v.lathe([(-1.55, .10), (-1.40, .22), (-1.28, .16), (-1.10, .42), (-.70, 1.0), (-.36, 1.16), (-.22, 1.18), (-.14, 1.08)])).cut(v.lathe([(-.90, .50), (-.50, .92), (9, .98)]), .02)
    for k in range(9):
        a = TAU * k / 9
        v.cut(v.egg((1.02 * math.cos(a), 1.02 * math.sin(a), -.60), (.17, .17, .11)), .01)
    for k in range(3):
        a = TAU * k / 3 + .5
        v.add(v.worm([(1.10 * math.cos(a), 1.10 * math.sin(a), -.26), (1.14 * math.cos(a), 1.14 * math.sin(a), .02)], .06), .02)
    return v.mesh()


def lamp_chain():
    out = []
    for k in range(3):
        a = TAU * k / 3 + .5
        out.append(chain([(1.14 * math.cos(a), 1.14 * math.sin(a), .05), (.22 * math.cos(a), .22 * math.sin(a), 2.05)], .22, .036))
    out += [turned([(1.98, 0), (1.98, .30), (2.06, .34), (2.16, .20), (2.22, 0)], (0, 0, 0), 'z', 32), at(ring(.16, .045), (0, 0, 2.36))]
    return join(out)


def lamp_oil():
    return join([turned([(-.56, 0), (-.56, .88), (-.48, .88), (-.47, 0)], (0, 0, 0), 'z', 40)] + [flame((.42 * math.cos(a), .42 * math.sin(a), -.40), .24, 1.30, lean=.08) for a in (.4, 2.5, 4.6)])


def big_pot(vox=.034):
    """POL2A0: somebody hid in it. It did not work (pot_dark)."""
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-2.1, 1.9), vox)
    v.add(v.lathe([(-1.95, .62), (-1.70, .60), (-1.2, .80), (-.2, 1.22), (.65, 1.34), (1.10, 1.16), (1.42, .82), (1.60, .88), (1.76, .92)]))
    for z, r in ((.98, 1.24), (.22, 1.32), (-.90, .92)):
        v.add(v.meet(v.hoop((0, 0, z), r - .01, .05, 'z'), v.F * 0 + 9), .02)
    for k in range(16):
        a = TAU * k / 16
        c, s = math.cos(a), math.sin(a)
        c2, s2 = math.cos(a + TAU / 32), math.sin(a + TAU / 32)
        v.cut(v.worm([(1.34 * c, 1.34 * s, .36), (1.35 * c2, 1.35 * s2, .82)], .035), .01).cut(v.worm([(1.35 * c2, 1.35 * s2, .82), (1.34 * math.cos(a + TAU / 16), 1.34 * math.sin(a + TAU / 16), .36)], .035), .01)
        v.cut(v.worm([(1.17 * c, 1.17 * s, -.25), (1.0 * c2, 1.0 * s2, -.72)], .035), .01)
    v.cut(v.lathe([(-1.7, .3), (-.2, 1.08), (.65, 1.20), (1.10, 1.02), (1.42, .68), (9, .76)]), .02)
    v.cut(v.hull([(-.9, -1.9, 1.95), (.2, -1.9, 1.95), (-.5, -1.9, .85), (-.15, -1.9, 1.05), (-.9, -.2, 1.95), (.2, -.2, 1.95), (-.5, -.2, .85), (-.15, -.2, 1.05)]), .01)
    v.cut(v.worm([(-.45, -1.4, .95), (-.60, -1.5, .5), (-.42, -1.5, .1), (-.55, -1.4, -.3)], .022), .005)
    return v.mesh()


def pot_dark():
    v = Mud((-1.3, 1.3), (-1.4, 1.3), (-.5, 1.4), .034)
    v.add(v.lathe([(-.3, .90), (.55, 1.12)]))
    out = [v.mesh()]
    w = Mud((-1.4, 1.0), (-1.7, .2), (.2, 1.7), .028)
    for x, l in ((-.62, .30), (-.44, .38), (-.26, .34), (-.08, .24)):
        w.add(w.worm(C3((x, -.70, .75), (x, -1.0, 1.02 + (x + .4) * .12), (x - .02, -1.30, .92), (x - .02, -1.36, .92 - l)), (.10, .095, .085, .06)), .02)
    return join(out + [w.mesh()])


def soak_tub(vox=.034):
    """DLITE25's pool, one metre of it (tub_water, tub_step)."""
    v = Mud((-1.95, 1.95), (-1.6, 1.6), (-1.1, .75), vox)
    P = [(1.75 * math.cos(TAU * (k + .5) / 8) * 1.0, 1.42 * math.sin(TAU * (k + .5) / 8)) for k in range(8)]
    v.add(v.hull([(x, y, z) for x, y in P for z in (-.95, .40)])).add(v.hull([(x * 1.06, y * 1.06, z) for x, y in P for z in (.36, .58)]), .02).cut(v.hull([(x * .80, y * .78, z) for x, y in P for z in (-.6, 2)]), .02)
    v.add(v.hull([(x * 1.05, y * 1.05, z) for x, y in P for z in (-1.0, -.80)]), .02)
    return v.mesh()


def tub_water():
    v = Mud((-1.5, 1.5), (-1.3, 1.3), (-.2, .5), .034)
    P = [(1.75 * math.cos(TAU * (k + .5) / 8) * .79, 1.42 * math.sin(TAU * (k + .5) / 8) * .77) for k in range(8)]
    v.add(v.hull([(x, y, z) for x, y in P for z in (-.05, .24)]))
    v.F = (v.F + .05 * np.sin(7 * np.hypot(v.X - .4, v.Y + .1)) * (v.Z > .1)).astype(np.float32)
    return v.mesh()


def tub_step():
    v = Mud((-1.9, 1.9), (-1.7, 1.6), (-.2, 1.3), .030)
    v.add(v.worm(C3((-1.45, .5, .55), (-1.45, .5, 1.05), (-1.15, .35, 1.12), (-.95, .28, .90)), .10), .02).add(v.lathe([(.55, .20), (.66, .20)], (-1.45, .5)), .02)
    return v.mesh()


def key_screen(vox=.030):
    """ARCHWE3 (screen_glow, screen_frame)."""
    v = Mud((-1.5, 1.5), (-.25, .35), (-2.0, 1.9), vox)
    H = [(-1.0, -1.85), (-1.0, .22)] + [(1.24 * math.cos(a), .60 + 1.10 * math.sin(a)) for a in L(math.pi * 1.12, -math.pi * .12, 36)] + [(1.0, .22), (1.0, -1.85)]
    v.add(v.plate(H, .09, .01))
    s = .46
    for i in range(-4, 5):
        for j in range(-6, 6):
            c = (i * s + (s / 2 if j % 2 else 0), j * s * .87)
            v.cut(v.hull([(c[0] + .19 * math.cos(TAU * (k + .5) / 6), y, c[1] + .19 * math.sin(TAU * (k + .5) / 6)) for k in range(6) for y in (-1, 1)]), .01)
    return v.mesh()


def screen_frame():
    v = Mud((-1.8, 1.8), (-.45, .55), (-2.1, 2.1), .032)
    H = lambda q: [(-1.0 * q, -2.2), (-1.0 * q, .22)] + [(1.24 * q * math.cos(a), .60 + 1.10 * q * math.sin(a)) for a in L(math.pi * 1.12, -math.pi * .12, 36)] + [(1.0 * q, .22), (1.0 * q, -2.2)]
    v.add(v.box((-1.62, 1.62), (-.26, .40), (-1.95, 1.98), .04)).cut(v.plate(H(.97), 9, .02), .02)
    return v.mesh()


def screen_glow():
    v = Mud((-1.4, 1.4), (.1, .5), (-2.0, 1.9), .034)
    return v.add(v.box((-1.3, 1.3), (.20, .36), (-1.88, 1.85), .02)).mesh()


def folded_stack(vox=.034):
    """Eight towels. Seven baths are booked (stack_shelf, stack_bottles)."""
    v = Mud((-1.8, 1.0), (-1.1, 1.1), (-.8, 1.7), vox)
    rng = np.random.default_rng(8)
    for k in range(5):
        z = -.42 + .40 * k
        a = rng.uniform(-.07, .07, 3)
        for q in (0, 1):
            v.add(v.box((-1.55 + a[0], .52 + a[1]), (-.85 + a[2], .80), (z - .10 + .17 * q - .06, z + .10 + .17 * q - .06), .09), .02)
        v.add(v.worm([(-1.45 + a[0], -.84 + a[2], z + .02), (.42 + a[1], -.84 + a[2], z + .02)], .15), .02)
    return rough(v, 5, .020).mesh()


def stack_shelf():
    v = Mud((-2.0, 2.0), (-1.2, 1.2), (-1.6, -.5), .034)
    v.add(v.box((-1.85, 1.85), (-1.0, 1.0), (-.86, -.64), .03))
    for s in (1, -1):
        v.add(v.hull([(s * 1.35 + q, y, z) for q in (-.1, .1) for y, z in ((-.7, -.8), (.95, -.8), (.95, -1.5), (.75, -1.5))]), .03)
    return v.mesh()


def stack_bottles():
    return join([turned([(-.62, 0), (-.62, r), (-.55, r * 1.08), (h * .5 - .62, r * 1.05), (h * .66 - .62, r * .42), (h * .92 - .62, r * .36), (h * .93 - .62, r * .48), (h - .62, r * .48), (h - .61, 0)], (x, y, 0), 'z', 28) for x, y, r, h in ((.92, -.15, .25, 1.45), (1.48, .10, .22, 1.10), (1.28, -.62, .19, .82))])


def pipe_wheel(vox=.030):
    """Behind the wall (wheel_red, wheel_gauge)."""
    v = Mud((-1.9, 1.9), (-1.2, .9), (-1.8, 1.8), vox)
    v.add(v.rodx(.15, -.55, .30, -1.75, 1.75, .02)).add(v.worm(C3((.55, .15, -.55), (.55, .15, .60), (.60, .15, 1.05), (1.1, .15, 1.25), (1.75, .15, 1.25)), .24), .04)
    for x in (-1.45, -.55, 1.35):
        v.add(v.rodx(.15, -.55, .46, x - .10, x + .10, .02), .02)
        for k in range(6):
            a = TAU * k / 6
            v.add(v.rodx(.15 + .38 * math.cos(a), -.55 + .38 * math.sin(a), .06, x - .16, x + .16, .02))
    v.add(v.rody(-1.0, -.55, .24, -.52, .1, .02), .03).add(v.rody(-1.0, -.55, .10, -.86, -.4, .02), .02).add(v.rody(.55, .35, .52, -.40, .1, .04), .04).add(v.rody(.55, .35, .56, -.52, -.36, .04), .02).cut(v.rody(.55, .35, .44, -9, -.44), .01)
    return v.mesh()


def wheel_red():
    v = Mud((-1.9, 0), (-1.1, -.6), (-1.5, .4), .028)
    v.add(v.meet(v.hoop((-1.0, -.84, -.55), .60, .09, 'y'), v.F * 0 + 9)).add(v.rody(-1.0, -.55, .18, -.96, -.72, .03), .02)
    for k in range(4):
        a = TAU * k / 4 + .5
        v.add(v.worm([(-1.0, -.84, -.55), (-1.0 + .6 * math.cos(a), -.84, -.55 + .6 * math.sin(a))], .06), .03)
    return v.mesh()


def wheel_gauge():
    out = [turned([(-.45, 0), (-.45, .43), (-.42, .43), (-.42, 0)], (.55, 0, .35), 'y', 40)]
    return join(out)


# ================================================================ on a gun
def rose_brake(vox=.028):
    """Muzzle: off the shower. Nineteen holes and one more."""
    v = Mud((-.1, 3.1), (-1.25, 1.25), (-1.25, 1.25), vox)
    v.add(v.lathe([(0, .72), (.30, .72), (.36, .62), (1.10, .62), (1.25, .70), (1.9, 1.05), (2.35, 1.14), (2.60, 1.14), (2.68, 1.06)], axis='x')).cut(v.lathe([(-9, .47), (9, .47)], axis='x'), .01)
    for n, r in ((10, .68), (14, .92)):
        for k in range(n):
            a = TAU * (k + .5 * (n == 14)) / n
            v.cut(v.worm([(2.1, r * math.cos(a), r * math.sin(a)), (3.0, r * math.cos(a), r * math.sin(a))], .068), .01)
    for x in (.62, .82):
        v.add(v.meet(v.hoop((x, 0, 0), .64, .06, 'x'), v.F * 0 + 9), .01)
    for k in range(12):
        a = TAU * k / 12
        v.cut(v.worm([(2.28, 1.17 * math.cos(a), 1.17 * math.sin(a)), (2.62, 1.17 * math.cos(a), 1.17 * math.sin(a))], .055), .02)
    return v.mesh()


def key_sight():
    """Top: an arch off the ladies' side."""
    v = Mud((-.95, .95), (-1.3, 1.3), (-.05, 2.75), .028)
    v.add(v.box((-.80, .80), (-.50, .50), (0, .30), .05)).add(v.box((-.22, .22), (-1.16, 1.16), (.26, 2.62), .05), .02)
    v.cut(v.hull([(x, .92 * math.cos(a), 1.48 + .86 * math.sin(a)) for a in L(0, TAU, 30) for x in (-1, 1)]), .02).cut(v.box((-9, 9), (-.70, .70), (.50, 1.4), .02), .03)
    for s in (1, -1):
        for q in (1, -1):
            v.cut(v.egg((q * .24, s * .98, 2.42), (.06, .10, .10)), .01)
    return v.mesh()


def key_mark():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .018, 6)
    E8 = [(.26 * (1 if k % 2 == 0 else .765) * math.cos(TAU * k / 16), 1.48 + .26 * (1 if k % 2 == 0 else .765) * math.sin(TAU * k / 16)) for k in range(16)]
    return join([tube([(0, y, z) for y, z in E8], .018, 6, close=True), ball((0, 0, 1.48), .036, 9)] + [P((s * .34, 1.48), (s * .74, 1.48)) for s in (1, -1)] + [P((0, .66), (0, 1.14))])


def side_arm():
    """Side: a small one, off the stairs. Mind your sleeve."""
    v = Mud((-1.2, 1.2), (-.05, 1.5), (-.5, 1.0), .028)
    v.add(v.box((-.80, .80), (0, .20), (-.30, .30), .04)).add(v.worm(C3((0, .15, 0), (0, .50, .55), (0, .86, .80), (0, 1.0, .62)), .075), .03)
    return v.add(v.egg((0, .16, 0), (.26, .16, .22)), .03).mesh()


_O = dict(to=(0, 1.0, -.14), turn=(0, 0, 0), scale=.38)


def arm_lamp():
    return join([at(oil_lamp(), **_O), at(lamp_chain(), **_O)])


def arm_fire():
    return at(lamp_oil(), **_O)


def shave_blade(vox=.026):
    """Under: the barber is still downstairs. Do not sit."""
    v = Mud((.8, 5.0), (-.25, .25), (-1.7, .0), vox)
    v.add(v.hull([(x, s * t, z) for s in (1, -1) for x, z, t in ((1.15, -.38, .10), (4.55, -.30, .10), (4.75, -.50, .08), (1.15, -.60, .055), (4.75, -.70, .055))]), .01).add(v.hull([(x, s * t, z) for s in (1, -1) for x, z, t in ((1.6, -.55, .055), (4.75, -.60, .055), (1.75, -1.28, .010), (4.70, -1.34, .010), (1.6, -1.05, .02))]), .02)
    v.cut(v.egg((4.80, 0, -.42), (.20, .4, .13)), .01)
    return v.cut(v.worm([(1.7, .06, -.62), (4.5, .06, -.62)], .02), .005).mesh()


def shave_scales():
    v = Mud((-.1, 2.0), (-.55, .55), (-1.0, .1), .030)
    v.add(v.box((0, 1.3), (-.36, .36), (-.28, 0), .05)).add(v.hull([(x, s * .22, z) for s in (1, -1) for x, z in ((.05, -.22), (1.72, -.30), (1.72, -.72), (.05, -.86))]), .05)
    for x in (.35, 1.45):
        for s in (1, -1):
            v.add(v.egg((x, s * .23, -.52), (.10, .06, .10)), .01)
    return v.mesh()


def oil_mag():
    """Magazine: attar of something. Do not get it on your hands."""
    return turned([(-3.85, 0), (-3.85, .74), (-3.74, .84), (-3.0, .86), (-1.7, .82), (-1.25, .58), (-.95, .46), (-.72, .46), (-.72, 0)], (0, 0, 0), 'z', 64)


def oil_cage():
    v = Mud((-1.15, 1.15), (-1.15, 1.15), (-4.1, .1), .030)
    v.add(v.box((-.72, .72), (-.44, .44), (-.72, 0), .05)).add(v.lathe([(-1.02, .56), (-.68, .56)]), .02)
    for z, r in ((-1.72, .88), (-2.80, .91), (-3.80, .91)):
        v.add(v.meet(v.hoop((0, 0, z), r, .055, 'z'), v.F * 0 + 9), .01)
    for k in range(6):
        a = TAU * (k + .5) / 6
        v.add(v.worm(C3((.54 * math.cos(a), .54 * math.sin(a), -.9), (.72 * math.cos(a), .72 * math.sin(a), -1.4), (.89 * math.cos(a), .89 * math.sin(a), -2.0), (.92 * math.cos(a), .92 * math.sin(a), -3.80)), .050), .01)
    return v.mesh()


def bath_duck(vox=.024):
    """He floats. Not in there."""
    v = Mud((-1.1, 1.1), (-.8, .8), (-3.0, -1.0), vox)
    v.add(v.egg((-.05, 0, -2.38), (.78, .55, .46))).add(v.egg((.42, 0, -1.72), (.40, .38, .38)), .10).add(v.worm(C3((-.55, 0, -2.30), (-.86, 0, -2.10), (-.98, 0, -1.92)), (.26, .16, .05)), .10)
    for s in (1, -1):
        v.add(v.egg((-.12, s * .50, -2.34), (.42, .11, .24), turn=-12), .03)
    v.F = np.minimum(v.F, v.Z + 2.74).astype(np.float32)
    return v.mesh()


def duck_beak():
    v = Mud((.6, 1.2), (-.35, .35), (-2.0, -1.5), .020)
    v.add(v.egg((.86, 0, -1.72), (.22, .17, .055))).add(v.egg((.82, 0, -1.82), (.17, .14, .05)), .01)
    return v.mesh()


def duck_eyes():
    return join([ball((.62, s * .27, -1.60), .062, 12) for s in (1, -1)] + [at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.36, 0, -1.32)], .24, .035)])


SHEET = dict(hot_tap=(hot_tap, 'tap_brass', 0), oil_lamp=(oil_lamp, 'tap_brass', 0), big_pot=(big_pot, 'pot_clay', 0), soak_tub=(_tip(soak_tub, 38, .92), 'tile_blue', 0), key_screen=(key_screen, 'cedar_warm', 0), folded_stack=(_tip(folded_stack, 0, .82), 'bath_towel', 0), pipe_wheel=(pipe_wheel, 'pan_copper', 0))
WITH = dict(hot_tap=[('tap_wheel', tap_wheel, 'pan_copper'), ('tap_drop', tap_drop, 'bath_water'), ('tap_wall', tap_wall, 'tile_mixed')], oil_lamp=[('lamp_chain', lamp_chain, 'pan_copper'), ('lamp_oil', lamp_oil, 'oil_flame')], big_pot=[('pot_dark', pot_dark, 'bottle_dark')], soak_tub=[('tub_water', _tip(tub_water, 38, .92), 'bath_water'), ('tub_step', _tip(tub_step, 38, .92), 'tap_brass')],
            key_screen=[('screen_frame', screen_frame, 'tile_blue'), ('screen_glow', screen_glow, 'coal_red')], folded_stack=[('stack_shelf', _tip(stack_shelf, 0, .82), 'cedar_warm'), ('stack_bottles', _tip(stack_bottles, 0, .82), 'bottle_dark')], pipe_wheel=[('wheel_red', wheel_red, 'sign_red'), ('wheel_gauge', wheel_gauge, 'wet_marble')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    RoseBrake=dict(tag='Off the Shower', place='muzzle', size=2, does=dict(spread=1.25, kick=.80, long=2.7), parts=[('rose', rose_brake, 'tap_brass', 0.0)]),
    KeySight=dict(tag='Ladies Only', place='top', size=2, does=dict(sight=(0, 0, 1.48)), parts=[('arch', key_sight, 'tile_blue', 0.0), ('mark', key_mark, 'oil_flame', 0.0)]),
    StairLamp=dict(tag='Mind Your Sleeve', place='side', size=2, does=dict(light=1), parts=[('arm', side_arm, 'pan_copper', 0.0), ('lamp', arm_lamp, 'tap_brass', 0.0), ('fire', arm_fire, 'oil_flame', 0.0)]),
    CloseShave=dict(tag='Do Not Sit', place='under', size=3, does=dict(blade=100), parts=[('blade', shave_blade, 'razor_steel', 0.0), ('scales', shave_scales, 'cedar_warm', 0.0)]),
    OilMag=dict(tag='Attar of Something', place='magazine', size=2, does=dict(more=50), parts=[('bottle', oil_mag, 'bottle_dark', 0.0), ('cage', oil_cage, 'tap_brass', 0.0)]),
    BathDuck=dict(tag='He Floats', place='charm', size=1, does={}, parts=[('duck', bath_duck, 'duck_yellow', 0.0), ('beak', duck_beak, 'pot_clay', 0.0), ('eyes', duck_eyes, 'tap_brass', 0.0)]))
