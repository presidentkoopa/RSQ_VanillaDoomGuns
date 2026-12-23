"""Project Slipgate: its own fittings: a door, what came through it, and the lamps on both sides. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _nail(v, a, b, r=.085):
    """A big square cut nail in clay from its head a to its point b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
    u = u / np.linalg.norm(u)
    w = np.cross(d, u)
    q = [s * u + t * w for s in (1, -1) for t in (1, -1)]
    v.add(v.hull([tuple(a + p * r) for p in q] + [tuple(b - d * r * 4 + p * r * .85) for p in q] + [tuple(b)]))
    return v.add(v.hull([tuple(a + p * r * 1.9 + d * r * .5) for p in q] + [tuple(a + p * r * 1.4 - d * r * .7) for p in q]))


def black_gate(vox=.032):
    """QTELEPT: mind the step. There are nine hundred miles of it (gate_night, gate_lamps, gate_nails)."""
    v = Mud((-1.8, 1.8), (-1.0, .9), (-2.0, 2.0), vox)
    A = lambda r, t, z0: [(-r, z0), (-r, t - r * .55), (-r * .55, t), (r * .55, t), (r, t - r * .55), (r, z0)]
    v.add(v.hull([(x, y, z) for x, z in A(1.42, 1.82, -1.80) for y in (-.42, .42)])).cut(v.hull([(x, y, z) for x, z in A(.94, 1.36, -1.52) for y in (-3, 3)]), .02)
    v.add(v.box((-1.66, 1.66), (-.80, .62), (-1.90, -1.56), .05), .02)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.02, s * 1.62)), (-.55, .50), (-1.60, -1.10), .05), .02).add(v.box(sorted((s * 1.05, s * 1.56)), (-.52, .48), (.38, .72), .05), .02)
    v.add(v.box((-.34, .34), (-.56, .48), (1.34, 1.92), .06), .02)
    return rough(v, 5, .030).mesh()


def gate_night():
    v = Mud((-1.1, 1.1), (-.3, .3), (-1.7, 1.5), .030)
    v.add(v.box((-1.0, 1.0), (-.06, .10), (-1.58, 1.42), .02))
    v.F = np.minimum(v.F, (v.Y + .06 + .05 * np.sin(9 * np.sqrt((v.X - .15) ** 2 + (v.Z + .1) ** 2))).astype(np.float32) + 0 * v.F)
    return v.mesh()


def gate_lamps():
    return join([ball((0, -.56, 1.64), .17, 16)] + [ball((s * 1.31, -.52, .55), .115, 14) for s in (1, -1)])


def gate_nails():
    v = Mud((-1.8, 1.8), (-.9, .2), (-1.6, 1.8), .022)
    for s in (1, -1):
        for z in (-.70, -.25, .10, 1.05):
            v.add(v.egg((s * (1.18 if z < 1 else 1.0), -.42, z), (.10, .10, .10)))
        for z in (-1.35,):
            v.add(v.egg((s * 1.18, -.55, z), (.10, .10, .10))).add(v.egg((s * 1.46, -.55, z), (.10, .10, .10)))
    return v.mesh()


def nail_case(vox=.030):
    """IKTCR04: a hundred. Ninety-nine (case_nails, case_straps)."""
    v = Mud((-1.8, 1.8), (-1.2, 1.2), (-1.4, .8), vox)
    v.add(v.box((-1.55, 1.55), (-.95, .95), (-1.20, .40), .02)).cut(v.box((-1.36, 1.36), (-.76, .76), (-1.0, 9), .02), .01)
    for z in (-.80, -.40, .0):
        v.cut(v.box((-9, 9), (-9, -.91), (z - .022, z + .022))).cut(v.box((-9, -1.51), (-9, 9), (z - .022, z + .022))).cut(v.box((1.51, 9), (-9, 9), (z - .022, z + .022)))
    for x in (-1.36, 1.36):
        for y in (-.95, .95):
            v.add(v.box((x - .20, x + .20), (y - .09, y + .09), (-1.26, .46), .02))
    return rough(v, 4, .018).mesh()


def case_nails():
    v = Mud((-1.5, 1.5), (-1.0, 1.0), (-1.0, 1.7), .022)
    rng = np.random.default_rng(4)
    for k in range(26):
        x, y = rng.uniform(-1.15, 1.15), rng.uniform(-.55, .60)
        t, s = rng.uniform(-.35, .35), rng.uniform(-.25, .25)
        l = rng.uniform(1.4, 1.75)
        b = np.array((x * .9, y * .9, -.85))
        a = b + np.array((math.sin(t), math.sin(s), 1.0)) * l
        _nail(v, *((a, b) if k % 4 else (b + (0, 0, .15), a)), r=.075)
    return v.mesh()


def case_straps():
    S = lambda x0, x1, y, z0, z1: slab((x0, x1), tuple(sorted((y, y - .05))), (z0, z1), .015)
    return join([S(-1.12, 1.12, -.95, -.30, -.12), S(-1.12, 1.12, -.95, -1.0, -.82)] + [ball((x, -1.01, z), .05, 8) for x in (-.9, 0, .9) for z in (-.21, -.91)])


def ring_lights(vox=.028):
    """GOR1A0: they were lit when it came through. They have not dripped (light_wax, light_wick, light_hang)."""
    v = Mud((-1.9, 1.9), (-1.9, 1.9), (-1.7, .4), vox)
    v.add(v.worm(np.array([(1.28 * math.cos(a), 1.28 * math.sin(a), -.95) for a in L(0, TAU, 60)]), .10))
    for k in range(6):
        a = TAU * k / 6 + .25
        c, s = math.cos(a), math.sin(a)
        if k % 2 == 0:
            v.add(v.worm([(0, 0, -.95), (1.28 * c, 1.28 * s, -.95)], .07), .03)
        v.add(v.worm(C3((1.28 * c, 1.28 * s, -.95), (1.44 * c, 1.44 * s, -1.05), (1.52 * c, 1.52 * s, -.82)), .065), .02)
        v.add(v.lathe([(-.84, .10), (-.72, .26), (-.66, .27)], (1.52 * c, 1.52 * s)), .02).add(v.hull([(1.28 * c + .09 * i, 1.28 * s + .09 * j, -1.0) for i in (1, -1) for j in (1, -1)] + [(1.28 * c, 1.28 * s, -1.42)]))
    v.add(v.lathe([(-1.50, .02), (-1.30, .14), (-1.10, .12), (-.95, .30), (-.80, .12), (-.60, .10)]))
    return rough(v, 5, .010).mesh()


_WAX = [(1.52 * math.cos(TAU * k / 6 + .25), 1.52 * math.sin(TAU * k / 6 + .25), (.34, .52, .20, .44, .56, .28)[k]) for k in range(6)]


def light_wax():
    return join([turned([(-.70, 0), (-.70, .115), (-.70 + h, .10), (-.67 + h, .05), (-.66 + h, 0)], (x, y, 0), 'z', 16) for x, y, h in _WAX])


def light_wick():
    return join([turned([(-.63 + h, 0), (-.57 + h, .075), (-.46 + h, .085), (-.33 + h, .045), (-.16 + h, 0)], (x, y, 0), 'z', 14) for x, y, h in _WAX])


def light_hang():
    T = (0, 0, .95)
    out = [chain([(1.28 * math.cos(a), 1.28 * math.sin(a), -.84), T], .24, .034) for a in (.25, .25 + TAU / 3, .25 + 2 * TAU / 3)]
    return join(out + [at(ring(.16, .05), (0, 0, 1.06)), chain([(0, 0, 1.2), (0, 0, 2.1)], .28, .042)])


def sun_grate(vox=.030):
    """LITEF05: there is nothing behind it. We have looked behind it (grate_yolk)."""
    v = Mud((-1.8, 1.8), (-.7, .7), (-1.8, 1.8), vox)
    v.add(v.box((-1.62, 1.62), (-.10, .52), (-1.62, 1.62), .06)).add(v.lathe([(-.34, 1.40), (0, 1.48)], axis='y')).cut(v.lathe([(-9, 1.16), (.20, 1.16)], axis='y'), .02)
    for k in range(8):
        a = TAU * (k + .5) / 8
        v.add(v.worm([(.40 * math.cos(a), -.26, .40 * math.sin(a)), (1.24 * math.cos(a), -.26, 1.24 * math.sin(a))], (.11, .15)), .03)
    v.add(v.lathe([(-.42, .40), (-.10, .46)], axis='y'), .03).cut(v.lathe([(-9, .25), (9, .25)], axis='y'), .01)
    for x in (1.36, -1.36):
        for z in (1.36, -1.36):
            v.add(v.egg((x, -.12, z), (.14, .12, .14)))
    return rough(v, 5, .022).mesh()


def grate_yolk():
    v = Mud((-1.3, 1.3), (-.4, .3), (-1.3, 1.3), .034)
    return v.add(v.egg((0, .16, 0), (1.18, .42, 1.18))).cut(v.box((-9, 9), (.18, 9), (-9, 9))).mesh()


def heat_bars(vox=.030):
    """QSLIP7: it is summer there (bars_lit, bars_back)."""
    v = Mud((-1.7, 1.7), (-.8, .8), (-1.8, 1.8), vox)
    v.add(v.box((-1.50, 1.50), (-.45, .55), (-1.65, 1.65), .22)).cut(v.box((-1.12, 1.12), (-9, .36), (-1.26, 1.26), .10), .04)
    for z in (.55, -.55):
        v.add(v.box((-1.25, 1.25), (-.42, -.16), (z - .10, z + .10), .02), .01)
    for x in (1.30, -1.30):
        for z in (-1.05, -.35, .35, 1.05):
            v.add(v.egg((x, -.45, z), (.10, .08, .10)))
    return rough(v, 5, .024).mesh()


def bars_lit():
    return join([tube([(-.84 + .42 * k, .02, -1.30), (-.84 + .42 * k + (.05 if k == 3 else 0), .02, 0), (-.84 + .42 * k, .02, 1.30)], .115, 14) for k in range(5)])


def bars_back():
    return slab((-1.2, 1.2), (.30, .42), (-1.32, 1.32), .01)


def lead_window(vox=.026):
    """QWIZWIN1: it faces out. On both sides (window_glass)."""
    v = Mud((-1.8, 1.8), (-.6, .6), (-1.8, 1.8), vox)
    v.add(v.lathe([(-.30, 1.70), (.30, 1.70)], axis='y')).cut(v.lathe([(-9, 1.40), (9, 1.40)], axis='y'), .03)
    B = lambda P, w=.055: v.add(v.worm(P, w), .02)
    for r in (.36, .88):
        B(np.array([(r * math.cos(a), 0, r * math.sin(a)) for a in L(0, TAU, 40)]))
    for k in range(12):
        a = TAU * k / 12
        B([(.88 * math.cos(a), 0, .88 * math.sin(a)), (1.45 * math.cos(a), 0, 1.45 * math.sin(a))], .045)
        if k % 2:
            for d in (.30, -.30):
                B(C3((.36 * math.cos(a), 0, .36 * math.sin(a)), (.64 * math.cos(a + d), 0, .64 * math.sin(a + d)), (.88 * math.cos(a), 0, .88 * math.sin(a))), .042)
        v.add(v.egg((1.55 * math.cos(a + .26), -.30, 1.55 * math.sin(a + .26)), (.09, .07, .09)))
    return rough(v, 6, .014).mesh()


def window_glass():
    return turned([(-.02, 0), (-.02, 1.44), (.04, 1.44), (.04, 0)], (0, 0, 0), 'y', 60)


def press_plate(vox=.030):
    """QSTAR3: it says do not. In fairness it says it in the other language (plate_top)."""
    v = Mud((-1.8, 1.8), (-1.8, 1.8), (-1.0, .4), vox)
    v.add(v.box((-1.6, 1.6), (-1.6, 1.6), (-.85, -.05), .05)).cut(v.lathe([(-.35, 1.16), (9, 1.16)]), .02).cut(v.box((-9, -1.52), (-9, 9), (-.52, -.40)), .02)
    for k in range(8):
        a = TAU * k / 8 + TAU / 16
        v.add(v.egg((1.36 * math.cos(a), 1.36 * math.sin(a), -.05), (.11, .11, .09)))
    for x in (1.4, -1.4):
        for y in (1.4, -1.4):
            v.cut(v.lathe([(-.4, .08), (9, .08)], (x, y)))
    return at(rough(v, 5, .026).mesh(), (0, 0, .3), (42, 0, 0))


def plate_top():
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (-.5, .5), .026)
    v.add(v.lathe([(-.42, 1.08), (.12, 1.08), (.22, .98)]))
    for k in range(6):
        a = TAU * k / 6
        v.cut(v.hull([(q * math.cos(a + d), q * math.sin(a + d), z) for z in (.10, .9) for q, d in ((.30, 0), (.74, -.26), (.86, 0), (.74, .26))]), .01)
    v.cut(v.lathe([(.10, .15), (9, .15)]), .01)
    return at(rough(v, 5, .016).mesh(), (0, 0, .3), (42, 0, 0))


# ================================================================ on a gun
def nail_brake(vox=.026):
    """Muzzle: everything it ever fired is still about."""
    v = Mud((-.1, 3.8), (-1.1, 1.1), (-1.1, 1.1), vox)
    v.add(v.lathe([(0, .76), (.50, .76), (.56, .60), (2.2, .60), (2.3, .82), (2.85, .82), (2.92, .60), (3.1, .56)], axis='x')).cut(v.lathe([(-9, .43), (9, .43)], axis='x'), .01)
    for k in range(4):
        a = TAU * (k + .5) / 4
        v.cut(v.box((.95, 1.95), (.6 * math.cos(a) - .13, .6 * math.cos(a) + .13), (.6 * math.sin(a) - .13, .6 * math.sin(a) + .13), .04), .01)
    return rough(v, 5, .014).mesh()


def brake_nails():
    v = Mud((.6, 4.0), (-1.1, 1.1), (-1.1, 1.1), .020)
    for k in range(8):
        a = TAU * k / 8
        c, s = .74 * math.cos(a), .74 * math.sin(a)
        _nail(v, (.95 + .12 * (k % 3), c, s), (3.65 - .22 * (k % 2), c, s), .072)
    return v.cut(v.lathe([(-9, .45), (9, .45)], axis='x')).mesh()


def gate_sight():
    """Top: aim at where it is going to have been."""
    v = Mud((-.8, .8), (-1.4, 1.4), (-.05, 2.9), .028)
    v.add(v.box((-.75, .75), (-.50, .50), (0, .30), .04))
    A = lambda r, t, z0: [(-r, z0), (-r, t - r * .55), (-r * .55, t), (r * .55, t), (r, t - r * .55), (r, z0)]
    v.add(v.hull([(x, y, z) for y, z in A(1.12, 2.62, .24) for x in (-.20, .20)])).cut(v.hull([(x, y, z) for y, z in A(.80, 2.30, .56) for x in (-3, 3)]), .01)
    for s in (1, -1):
        for z in (.75, 1.40):
            v.add(v.egg((-.20, s * .96, z), (.05, .075, .075)))
    return rough(v, 5, .014).mesh()


def gate_dots():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .020, 6)
    return join([ball((0, 0, 1.45), .045, 10), P((0, .58), (0, 1.22)), P((-.80, 1.45), (-.26, 1.45)), P((.26, 1.45), (.80, 1.45))] + [ball((0, y, z), .022, 6) for y, z in ((-.5, 1.95), (.42, 2.05), (.55, .95), (-.42, .85), (-.12, 2.15), (.22, 1.78))])


_L = dict(to=(0, .36, .06), turn=(0, 0, 180), scale=.50)


def side_sun():
    """Side: it is on. It has always been on. Do not ask about always."""
    v = Mud((-1.2, 1.2), (-.05, .4), (-.9, .9), .030)
    v.add(v.box((-1.0, 1.0), (0, .18), (-.55, .65), .04))
    return join([v.mesh(), at(sun_grate(), **_L)])


def side_yolk():
    return at(grate_yolk(), **_L)


def nail_point(vox=.024):
    """Under: the hundredth."""
    v = Mud((.5, 5.4), (-.5, .5), (-1.4, -.1), vox)
    _nail(v, (.75, 0, -.72), (5.2, 0, -.72), .20)
    for k in range(5):
        v.cut(v.box((1.7 + .16 * k, 1.75 + .16 * k), (-9, -.17), (-9, 9))).cut(v.box((1.7 + .16 * k, 1.75 + .16 * k), (.17, 9), (-9, 9)))
    return rough(v, 6, .010).mesh()


def point_strap():
    v = Mud((-.1, 1.8), (-.6, .6), (-1.3, .1), .028)
    v.add(v.box((0, 1.6), (-.36, .36), (-.30, 0), .05))
    for x in (.30, 1.20):
        v.add(v.box((x - .14, x + .14), (-.40, .40), (-1.14, -.2), .06), .02)
    v.cut(v.box((-9, 9), (-.18, .18), (-.90, -.54), .01))
    for x in (.30, 1.20):
        for s in (1, -1):
            v.add(v.egg((x, s * .40, -.42), (.07, .06, .07)))
    return rough(v, 5, .012).mesh()


def nail_mag(vox=.028):
    """Magazine: a hundred. It says so on it. It is lying."""
    v = Mud((-1.2, 1.2), (-.8, .8), (-3.9, .1), vox)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05)).add(v.box((-.98, .98), (-.56, .56), (-3.72, -.55), .05), .02)
    for s in (1, -1):
        v.cut(v.box((-.76, .76), sorted((s * .20, s * 9)), (-3.48, -.82), .04), .02)
        for z in (-1.60, -2.70):
            v.add(v.box((-.98, .98), sorted((s * .44, s * .62)), (z - .11, z + .11), .02), .01)
        for x in (.87, -.87):
            for z in (-.75, -3.55):
                v.add(v.egg((x, s * .56, z), (.06, .05, .06)))
    return rough(v, 5, .012).mesh()


def mag_nails():
    v = Mud((-.9, .9), (-.6, .6), (-3.5, -.8), .020)
    for s in (1, -1):
        for k in range(4):
            x = -.57 + .38 * k
            _nail(v, (x, s * .33, -.98 - (.55 if k == 2 else 0)), (x, s * .33, -3.40), .082)
    return v.mesh()


_hang = lambda p: at(p, (0, 0, -2.40), (0, 8, 180), scale=.48)


def tiny_gate():
    """It goes to your other pocket."""
    return _hang(black_gate())


def tiny_night():
    return _hang(gate_night())


def tiny_lamps():
    return _hang(gate_lamps())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.48)], .26, .035)])


_tip = lambda fn, a, k=1.0: lambda: at(fn(), (0, 0, 0), (a, 0, 0), scale=k)
SHEET = dict(black_gate=(black_gate, 'slip_umber', 0), nail_case=(_tip(nail_case, 26, 0.86), 'slip_crate', 0), ring_lights=(ring_lights, 'slip_grey', 0), sun_grate=(sun_grate, 'slip_tan', 0), heat_bars=(heat_bars, 'slip_grey', 0), lead_window=(lead_window, 'slip_keep', 0), press_plate=(_tip(press_plate, 0, .66), 'slip_city', 0))
WITH = dict(black_gate=[('gate_night', gate_night, 'slip_night'), ('gate_lamps', gate_lamps, 'slip_ember'), ('gate_nails', gate_nails, 'slip_nail')], nail_case=[('case_nails', _tip(case_nails, 26, 0.86), 'slip_nail'), ('case_straps', _tip(case_straps, 26, 0.86), 'slip_grey')], ring_lights=[('light_wax', light_wax, 'slip_chalk'), ('light_wick', light_wick, 'slip_yolk'), ('light_hang', light_hang, 'slip_grey')], sun_grate=[('grate_yolk', grate_yolk, 'slip_yolk')],
            heat_bars=[('bars_lit', bars_lit, 'slip_ember'), ('bars_back', bars_back, 'slip_magma')], lead_window=[('window_glass', window_glass, 'slip_leaded')], press_plate=[('plate_top', _tip(plate_top, 0, .66), 'slip_ruin')])

# what this mod puts on a gun. It has none of its own: docs/mods/slipgate/KIT.md. Nothing here fires
ATTACH = dict(
    NailBrake=dict(tag='Still About', place='muzzle', size=2, does=dict(hurt=1.16, kick=.90, long=3.7), parts=[('tube', nail_brake, 'slip_umber', 0.0), ('nails', brake_nails, 'slip_nail', 0.0)]),
    GateSight=dict(tag='Where It Will Have Been', place='top', size=2, does=dict(sight=(0, 0, 1.45)), parts=[('gate', gate_sight, 'slip_umber', 0.0), ('dots', gate_dots, 'slip_ember', 0.0)]),
    SideSun=dict(tag='It Has Always Been On', place='side', size=2, does=dict(light=1), parts=[('grate', side_sun, 'slip_tan', 0.0), ('yolk', side_yolk, 'slip_yolk', 0.0)]),
    NailPoint=dict(tag='The Hundredth', place='under', size=3, does=dict(blade=115), parts=[('nail', nail_point, 'slip_nail', 0.0), ('strap', point_strap, 'slip_umber', 0.0)]),
    NailMag=dict(tag='It Is Lying', place='magazine', size=2, does=dict(more=99), parts=[('case', nail_mag, 'slip_tan', 0.0), ('nails', mag_nails, 'slip_nail', 0.0)]),
    TinyGate=dict(tag='To Your Other Pocket', place='charm', size=1, does={}, parts=[('gate', tiny_gate, 'slip_tan', 0.0), ('night', tiny_night, 'slip_night', 0.0), ('lamps', tiny_lamps, 'slip_ember', 0.0), ('chain', tiny_ring, 'slip_grey', 0.0)]))
