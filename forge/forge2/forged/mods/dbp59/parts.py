"""DBP 59, Zeppelin Armada: its own fittings: off the bridge, out of the boiler room, and one from under the sea. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _cog3(v, c, r, t, n, axis='y', spokes=5, a0=0.0, hole=.12):
    """A toothed wheel in clay: middle c, radius r, half thickness t."""
    i, j, k = dict(y=(0, 2, 1), x=(1, 2, 0), z=(0, 1, 2))[axis]
    c = np.asarray(c, float)

    def pt(q, a, h):
        p = c.copy()
        p[i] += q * math.cos(a)
        p[j] += q * math.sin(a)
        p[k] += h
        return tuple(p)
    w = v.hull([pt(r, TAU * q / 40, h) for q in range(40) for h in (-t, t)])
    w = np.minimum(w, -v.hull([pt(r * .78, TAU * q / 40, h) for q in range(40) for h in (-9, 9)]))
    v.add(w, .01)
    for q in range(n):
        a = a0 + TAU * q / n
        v.add(v.hull([pt(r * .94, a + d, h) for d in (-1.0 / n, 1.0 / n) for h in (-t, t)] + [pt(r * 1.16, a + d, h * .92) for d in (-.62 / n, .62 / n) for h in (-t, t)]), .008)
    for q in range(spokes):
        a = a0 + TAU * q / spokes
        v.add(v.worm([tuple(c), pt(r * .84, a, 0)], (r * .11, r * .08)), .03)
    v.add(v.hull([pt(r * .28, TAU * q / 20, h) for q in range(20) for h in (-t * 1.5, t * 1.5)]), .03)
    return v.cut(v.hull([pt(r * hole, TAU * q / 14, h) for q in range(14) for h in (-9, 9)]), .01)


def air_ship(vox=.032):
    """DBX_0235: from the shop on the promenade deck (ship_ribs, ship_car)."""
    v = Mud((-2.2, 2.2), (-1.1, 1.1), (-1.1, 1.1), vox)
    v.add(v.lathe([(-1.95, .0), (-1.88, .22), (-1.6, .50), (-1.0, .80), (-.2, .92), (.6, .82), (1.3, .52), (1.85, .16), (1.95, .0)], (0, .12), 'x'))
    return v.mesh()


def ship_ribs():
    r = lambda x: np.interp(x, [-1.95, -1.88, -1.6, -1.0, -.2, .6, 1.3, 1.85, 1.95], [0, .22, .50, .80, .92, .82, .52, .16, 0]) + .012
    X = np.r_[L(-1.94, -1.6, 7), L(-1.5, 1.92, 26)]
    out = [tube(np.array([(x, r(x) * math.cos(a), .12 + r(x) * math.sin(a)) for x in X]), .026, 6) for a in L(0, TAU, 10, endpoint=False)]
    out += [tube([(x, r(x) * math.cos(a), .12 + r(x) * math.sin(a)) for a in L(0, TAU, 44, endpoint=False)], .030, 6, close=True) for x in (-1.45, -.75, 0, .75, 1.35)]
    out.append(ball((-1.97, 0, .12), .075, 10))
    v = Mud((.9, 2.4), (-1.2, 1.2), (-1.2, 1.3), .030)
    for a in (0, math.pi / 2, math.pi, 1.5 * math.pi):
        c, s = math.cos(a), math.sin(a)
        v.add(v.hull([(x, q * c - t * s, .12 + q * s + t * c) for x, q in ((1.10, .55), (1.62, 1.02), (2.05, 1.02), (1.90, .12)) for t in (-.026, .026)]), .01)
    return join(out + [v.mesh()])


def ship_car():
    v = Mud((-1.2, 1.2), (-.6, .6), (-1.6, -.5), .026)
    v.add(v.hull([(x, s * y, z) for s in (1, -1) for x, y, z in ((-.80, .10, -1.02), (-.58, .27, -1.02), (.58, .27, -1.02), (.70, .20, -1.02), (-.60, .10, -1.40), (.50, .17, -1.40))]), .02)
    for k in range(5):
        x = -.44 + .22 * k
        v.cut(v.egg((x, -.28, -1.16), (.065, .10, .080)), .01).cut(v.egg((x, .28, -1.16), (.065, .10, .080)), .01)
    for x in (-.5, .45):
        for s in (1, -1):
            v.add(v.worm([(x, s * .20, -1.05), (x * 1.05, s * .38, -.62)], .032), .01)
    for s in (1, -1):
        v.add(v.worm([(.05, s * .2, -1.1), (.05, s * .52, -1.05)], .035), .01).add(v.rodx(s * .52, -1.05, .10, -.12, .22, .03), .01).add(v.hull([(.24, s * .52 + t * .03, -1.05 + q) for t in (1, -1) for q in (-.26, .26)] + [(.27, s * .52 + t * .03, -1.05 + q) for t in (1, -1) for q in (-.26, .26)]))
    return v.mesh()


def sea_head(vox=.032):
    """DBX_0295: nobody aboard ordered a diving suit. It came up the anchor rope (head_ports, head_glow)."""
    v = Mud((-1.6, 1.6), (-1.7, 1.4), (-1.9, 1.7), vox)
    v.add(v.egg((0, 0, .25), (1.12, 1.14, 1.20))).add(v.lathe([(-1.05, .86), (-.70, .86)]), .05).add(v.lathe([(-1.72, 1.30), (-1.60, 1.40), (-1.36, 1.30), (-1.06, .96)], squash=.86), .04)
    v.cut(v.rody(0, .28, .52, -9, -.75), .03).cut(v.rodx(0, .28, .36, .85, 9), .03).cut(v.rodx(0, .28, .36, -9, -.85), .03)
    for k in range(10):
        a = TAU * k / 10
        v.add(v.egg((1.18 * math.cos(a), 1.02 * math.sin(a), -1.42), (.09, .09, .09)), .02)
    for z in (-.98, -.80):
        v.add(v.meet(v.hoop((0, 0, z), .90, .05, 'z'), v.F * 0 + 9), .01)
    v.add(v.worm(C3((.55, .75, .95), (.85, 1.0, 1.25), (.80, 1.10, 1.55)), .15), .04)
    return rough(v, 3, .012).mesh()


def head_ports():
    v = Mud((-1.6, 1.6), (-1.7, .8), (-.6, 1.2), .028)
    v.add(v.rody(0, .28, .66, -1.30, -.90, .05)).cut(v.rody(0, .28, .48, -9, 9), .02)
    for s in (1, -1):
        w = np.minimum(v.rodx(0, .28, .48, *sorted((s * .98, s * 1.24)), .04), -v.rodx(0, .28, .33, -9, 9))
        v.add(w)
    for k in range(8):
        a = TAU * (k + .5) / 8
        v.add(v.egg((.57 * math.cos(a), -1.32, .28 + .57 * math.sin(a)), (.065, .06, .065)), .01)
    for x in (-.24, 0, .24):
        v.add(v.worm([(x, -1.24, .28 - .50), (x, -1.24, .28 + .50)], .035), .01)
    v.add(v.worm([(-.5, -1.24, .28), (.5, -1.24, .28)], .035), .01)
    return v.mesh()


def head_glow():
    return join([turned([(-1.0, 0), (-1.0, .50), (-.90, .50), (-.90, 0)], (0, 0, .28), 'y', 36)] + [turned([(min(s * 1.02, s * .92), 0), (min(s * 1.02, s * .92), .345), (max(s * 1.02, s * .92), .345), (max(s * 1.02, s * .92), 0)], (0, 0, .28), 'x', 30) for s in (1, -1)])


def helm_wheel(vox=.030):
    """DBX_0274: hands off. It knows where it is going, and it is not where the tickets say (helm_brass)."""
    v = Mud((-2.0, 2.0), (-.5, .5), (-2.0, 2.0), vox)
    v.add(v.meet(v.hoop((0, 0, 0), 1.22, .17, 'y'), v.box((-9, 9), (-.13, .13), (-9, 9), .03)), .02)
    for k in range(8):
        a = TAU * k / 8
        c, s = math.cos(a), math.sin(a)
        R = (.14, .10, .085, .075, .12, .14, .07)
        v.add(v.worm(np.array([(q * c, 0, q * s) for q in (.2, .5, .8, 1.35, 1.52, 1.70, 1.86)]), R), .02)
    v.add(v.rody(0, 0, .42, -.20, .20, .05), .03).cut(v.rody(0, 0, .11, -9, 9), .01)
    return v.mesh()


def helm_brass():
    out = [bush([(-.24, .11), (-.24, .30), (-.19, .33), (.19, .33), (.24, .30), (.24, .11)], axis='y', n=44)]
    for s in (1, -1):
        out.append(tube([(1.22 * math.cos(a), s * .15, 1.22 * math.sin(a)) for a in L(0, TAU, 72, endpoint=False)], .032, 7, close=True))
    for k in range(16):
        a = TAU * (k + .5) / 16
        out.append(ball((1.22 * math.cos(a), -.17, 1.22 * math.sin(a)), .045, 8))
    out.append(bush([(1.30, .11), (1.30, .175), (1.40, .175), (1.40, .11)], axis='z', to=(0, 0, 0), n=20))
    return join(out)


def clock_works(vox=.028):
    """DBX_0307 (works_steel, works_face)."""
    v = Mud((-2.0, 2.0), (-.8, .8), (-1.9, 1.9), vox)
    _cog3(v, (-.55, .10, .45), .98, .12, 24), _cog3(v, (.95, -.08, -.35), .62, .11, 15, spokes=4, a0=.1), _cog3(v, (-.40, -.18, -1.10), .46, .10, 11, spokes=3, a0=.2)
    return v.mesh()


def works_steel():
    v = Mud((-2.0, 2.0), (-.9, .9), (-1.9, 1.9), .030)
    _cog3(v, (1.10, .14, .95), .50, .10, 12, spokes=4)
    for x, z in ((-.55, .45), (.95, -.35), (-.40, -1.10), (1.10, .95)):
        v.add(v.rody(x, z, .075, -.42, .62, .02))
    v.add(v.hull([(x, y, z) for y in (.48, .62) for x, z in ((-1.7, 1.6), (1.7, 1.6), (1.7, 1.3), (-1.7, 1.3))])).add(v.hull([(x, y, z) for y in (.48, .62) for x, z in ((-1.7, -1.3), (1.7, -1.3), (1.7, -1.6), (-1.7, -1.6))]))
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.45, s * 1.72)), (.48, .62), (-1.5, 1.5), .02))
    v.add(v.hull([(x, y, z) for y in (.48, .62) for x, z in ((-.75, 1.4), (-.35, 1.4), (-.20, -1.4), (-.60, -1.4))])).add(v.hull([(x, y, z) for y in (.48, .62) for x, z in ((.95, 1.4), (1.25, 1.4), (1.10, -1.4), (.80, -1.4))]))
    return v.mesh()


def works_face():
    return join([ball((x, -.44, z), .11, 12) for x, z in ((-.55, .45), (.95, -.35), (-.40, -1.10), (1.10, .95))])


def street_gas(vox=.028):
    """DBX_0144: they light themselves at six. Nobody has asked who lights the ones over the side (gas_glass, gas_mantle)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-2.2, 2.1), vox)
    O = lambda z, r, n=6: [(r * math.cos(TAU * (k + .5) / n), r * math.sin(TAU * (k + .5) / n), z) for k in range(n)]
    v.add(v.hull(O(1.10, .92) + O(1.18, .96) + O(1.62, .34))).add(v.lathe([(1.58, .24), (1.78, .26), (1.86, .14), (1.98, .05)]), .02).add(v.hull(O(-.12, .60) + O(.02, .66) + O(-.24, .30)))
    for k in range(6):
        a = TAU * (k + .5) / 6
        v.add(v.worm([(.60 * math.cos(a), .60 * math.sin(a), -.05), (.86 * math.cos(a), .86 * math.sin(a), 1.14)], .055), .01)
    v.add(v.lathe([(-2.1, .52), (-1.92, .52), (-1.84, .26), (-1.66, .17), (-.60, .13), (-.52, .22), (-.42, .22), (-.34, .14), (-.18, .24)]), .02).add(v.worm([(-.52, 0, -.62), (.52, 0, -.62)], .055), .02)
    for s in (1, -1):
        v.add(v.egg((s * .54, 0, -.62), (.08, .08, .08)), .01)
    return v.mesh()


def gas_mantle():
    return join([turned([(.02, 0), (.05, .16), (.30, .30), (.62, .27), (.92, .10), (.98, 0)], (0, 0, 0), 'z', 30)])


def press_board(vox=.030):
    """By the furnace: three of them agree, so it is the fourth one we look at (board_dials, board_pipes)."""
    v = Mud((-1.9, 1.9), (-.7, .6), (-1.6, 1.6), vox)
    v.add(v.box((-1.65, 1.65), (-.16, .30), (-1.35, 1.35), .04))
    for x, z, r in ((-.72, .44, .66), (.80, .66, .46), (.86, -.52, .46), (-.60, -.82, .32)):
        w = np.minimum(v.rody(x, z, r, -.44, .0, .05), -v.rody(x, z, r * .80, -9, -.24))
        v.add(w, .02)
    for x in (-1.5, 1.5):
        for z in (-1.2, 1.2):
            v.add(v.egg((x, -.18, z), (.08, .06, .08)))
    return v.mesh()


def board_dials():
    out = []
    for x, z, r, t in ((-.72, .44, .66, .93), (.80, .66, .46, .50), (.86, -.52, .46, .52), (-.60, -.82, .32, .48)):
        out.append(turned([(-.26, 0), (-.26, r * .81), (-.20, r * .81), (-.20, 0)], (x, 0, z), 'y', 36))
    return join(out)


def board_pipes():
    out = []
    for x, z, r, t in ((-.72, .44, .66, .93), (.80, .66, .46, .50), (.86, -.52, .46, .52), (-.60, -.82, .32, .48)):
        A = lambda q: math.radians(225 - 270 * q)
        a = A(t)
        out.append(tube([(x - .2 * r * math.cos(a), -.30, z - .2 * r * math.sin(a)), (x + .62 * r * math.cos(a), -.30, z + .62 * r * math.sin(a))], [.035, .010], 6))
        out.append(ball((x, -.30, z), .05, 10))
        for k in range(11):
            q = A(k / 10)
            out.append(tube([(x + .62 * r * math.cos(q), -.275, z + .62 * r * math.sin(q)), (x + .75 * r * math.cos(q), -.275, z + .75 * r * math.sin(q))], .014, 5))
    out += [tube(C3((-.60, -.05, -1.10), (-.60, -.30, -1.30), (-.2, -.34, -1.42), (.4, -.30, -1.30), (.86, -.05, -.95)), .075, 10), tube(C3((.80, -.05, 1.08), (.80, -.30, 1.30), (.2, -.34, 1.42), (-.4, -.30, 1.32), (-.72, -.05, 1.05)), .075, 10)]
    return join(out)


def sand_hours(vox=.028):
    """DBX_0201: turned at every change of watch. There are thirteen (hours_glass, hours_sand)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-1.8, 1.8), vox)
    for s in (1, -1):
        v.add(v.lathe(sorted([(s * 1.28, .98), (s * 1.38, 1.06), (s * 1.56, 1.06), (s * 1.64, .90)])))
    for k in range(4):
        a = TAU * (k + .5) / 4
        c = (.84 * math.cos(a), .84 * math.sin(a))
        v.add(v.lathe([(-1.35, .10), (-.9, .06), (-.55, .10), (-.1, .06), (0, .12), (.1, .06), (.55, .10), (.9, .06), (1.35, .10)], c), .01)
    return v.mesh()


def hours_sand():
    return join([turned([(-1.27, 0), (-1.27, .62), (-1.0, .58), (-.72, .20), (-.60, 0)], (0, 0, 0), 'z', 36), turned([(.10, 0), (.10, .07), (.55, .44), (.62, .44), (.66, 0)], (0, 0, 0), 'z', 36), tube([(0, 0, .1), (0, 0, -.65)], .022, 6)])


def hours_glass():
    """Two bells of it. The game draws glass solid, so the sides are left open and the rims are what you see."""
    out = []
    for s in (1, -1):
        for q in range(6):
            a = TAU * q / 6
            P = [(.66, 1.26), (.68, .95), (.56, .55), (.28, .24), (.085, 0)]
            out.append(tube(C3(*[(r * math.cos(a), r * math.sin(a), s * z) for r, z in P]), .020, 6))
        for r, z in ((.66, 1.24), (.665, .80), (.40, .36)):
            out.append(tube([(r * math.cos(a), r * math.sin(a), s * z) for a in L(0, TAU, 36, endpoint=False)], .022, 6, close=True))
    out.append(bush([(-.05, .07), (-.05, .13), (.05, .13), (.05, .07)], axis='z', n=24))
    return join(out)


# ================================================================ on a gun
def whistle_brake(vox=.028):
    """Muzzle: the lunch whistle."""
    v = Mud((-.1, 3.8), (-1.2, 1.2), (-1.2, 1.2), vox)
    v.add(v.lathe([(0, .74), (.24, .74), (.30, .60), (.70, .60), (.78, .92), (1.02, .98), (1.10, .80), (1.12, .60)], axis='x')).add(v.lathe([(1.0, .62), (3.4, .62)], axis='x')).add(v.lathe([(1.62, .84), (1.66, .92), (3.15, .92), (3.28, .80), (3.34, .62)], axis='x'))
    v.cut(v.lathe([(-9, .47), (9, .47)], axis='x'), .01)
    for k in range(4):
        a = TAU * (k + .5) / 4
        c, s = math.cos(a), math.sin(a)
        v.cut(v.hull([(x, q * c - w * s, q * s + w * c) for q, x0 in ((.70, 2.05), (1.2, 2.05)) for x, w in ((1.60, -.26), (1.60, .26), (x0, -.22), (x0, .22))]), .01)
    for x in (2.35, 2.95):
        v.add(v.meet(v.hoop((x, 0, 0), .93, .045, 'x'), v.F * 0 + 9), .01)
    v.add(v.lathe([(3.30, .60), (3.62, .56)], axis='x')).cut(v.lathe([(-9, .47), (9, .47)], axis='x'), .01)
    for k in range(8):
        a = TAU * k / 8
        v.add(v.egg((.90, .97 * math.cos(a), .97 * math.sin(a)), (.05, .05, .05)))
    return v.mesh()


def lens_sight():
    """Top: a glass for each eye, and he had three."""
    v = Mud((-1.2, 1.2), (-1.3, 1.9), (-.05, 2.75), .028)
    v.add(v.box((-.85, .85), (-.50, .50), (0, .28), .05)).add(v.lathe([(.2, .26), (.34, .18), (.52, .14), (.62, .22)]), .02)
    w = np.minimum(v.rodx(0, 1.52, 1.0, -.22, .22, .05), -v.rodx(0, 1.52, .82, -9, 9))
    v.add(w, .02)
    for x in (-.18, .18):
        v.add(v.meet(v.hoop((x, 0, 1.52), .98, .055, 'x'), v.F * 0 + 9), .01)
    v.add(v.rodx(1.12, 1.98, .11, -.36, .36, .02), .02).add(v.worm([(0, .85, 1.95), (0, 1.12, 1.98)], .09), .02)
    w = np.minimum(v.rodx(1.36, 1.28, .46, .20, .36, .03), -v.rodx(1.36, 1.28, .35, -9, 9))
    v.add(w).add(v.worm([(.28, 1.12, 1.98), (.28, 1.30, 1.72)], .06), .02)
    for k in range(18):
        a = TAU * k / 18
        v.cut(v.worm([(-.12, 1.03 * math.cos(a), 1.52 + 1.03 * math.sin(a)), (.12, 1.03 * math.cos(a), 1.52 + 1.03 * math.sin(a))], .04), .01)
    return v.mesh()


def lens_mark():
    P = lambda *Q: tube([(0, y, z) for y, z in Q], .018, 6)
    return join([P((s * .16, 1.52), (s * .80, 1.52)) for s in (1, -1)] + [P((0, .72), (0, 1.36)), P((0, 1.68), (0, 2.32)), at(ring(.16, .018), (0, 0, 1.52), (0, 0, 90)), ball((0, 0, 1.52), .032, 9)] + [P((-w, 1.52 - z), (w, 1.52 - z)) for z, w in ((.28, .11), (.46, .08), (.62, .05))])


def side_carbide():
    """Side: a lamp you feed. It prefers biscuits."""
    v = Mud((-1.3, 1.4), (-.05, 1.75), (-.95, 1.05), .028)
    v.add(v.box((-.80, .80), (0, .20), (-.30, .30), .04)).add(v.box((-.25, .10), (.1, .4), (-.14, .14), .04), .03)
    v.add(v.lathe([(-.80, .40), (-.72, .48), (-.02, .48), (.06, .40), (.10, .28), (.42, .28), (.50, .20)], (-.18, .82)), .02)
    w = np.minimum(v.lathe([(.05, .22), (.30, .34), (.62, .66), (.86, .74), (.92, .74)], (.82, .12), 'x'), -v.lathe([(.40, .0), (.48, .30), (.66, .60), (.90, .68), (9, .68)], (.82, .12), 'x'))
    v.add(w, .02).add(v.rodx(.82, .12, .14, -.2, .3, .02), .03)
    for z in (-.60, -.18):
        v.add(v.meet(v.hoop((-.18, .82, z), .49, .035, 'z'), v.F * 0 + 9), .01)
    v.add(v.lathe([(.48, .16), (.62, .16), (.66, .06)], (-.18, .82)), .01).add(v.worm(C3((-.62, .82, .35), (-.60, .82, .92), (.24, .82, .92), (.26, .82, .4)), .045), .01)
    return v.mesh()


def carbide_glow():
    return join([turned([(.44, 0), (.52, .26), (.70, .56), (.76, .60), (.80, .30), (.82, 0)], (0, .82, .12), 'x', 36)])


def board_sabre(vox=.028):
    """Under: for the boarding party. Bring a bottle."""
    v = Mud((.9, 5.4), (-.25, .25), (-1.6, .2), vox)
    c = lambda x: -.74 + .055 * (x - 1.3) ** 2 - .10 * (x - 1.3)
    X = L(1.3, 5.2, 34)
    for a, b2 in zip(X, X[1:]):
        P = []
        for x in (a, b2):
            w = .27 * (1 - max(0, (x - 4.2)) ** 1.6 * .72)
            P += [(x, s * .070, c(x) + w * .9) for s in (1, -1)] + [(x, s * .060, c(x) - w * .1) for s in (1, -1)] + [(x, s * .008, c(x) - w) for s in (1, -1)]
        v.add(v.hull(P), .01)
    for s in (1, -1):
        v.cut(v.worm(np.array([(x, s * .115, c(x) + .10) for x in L(1.5, 4.2, 12)]), .055), .01)
    return v.mesh()


def sabre_guard():
    v = Mud((-.2, 2.0), (-.7, .7), (-2.0, .1), .028)
    v.add(v.box((0, 1.2), (-.36, .36), (-.30, 0), .05)).add(v.box((.05, 1.05), (-.20, .20), (-1.05, -.2), .08), .03)
    v.add(v.hull([(1.24 + .10 * math.cos(q), .46 * math.cos(a), -.74 + .56 * math.sin(a)) for a in L(0, TAU, 24) for q in (0, math.pi)]), .03)
    for k in range(3):
        y = (k - 1) * .30
        v.add(v.worm(C3((1.24, y, -1.16), (1.02, y * 1.2, -1.56), (.45, y * .8, -1.66), (.06, y * .2, -1.40), (.05, 0, -1.02)), (.07, .065, .06, .06)), .02)
    return v.mesh()


def boiler_mag():
    """Magazine: do not exceed. It is already more than that."""
    v = Mud((-1.2, 1.2), (-1.2, 1.4), (-4.1, .1), .030)
    v.add(v.box((-.74, .74), (-.44, .44), (-.75, 0), .05)).add(v.lathe([(-3.80, .30), (-3.72, .62), (-3.52, .88), (-3.40, .92), (-1.20, .92), (-1.05, .86), (-.86, .60), (-.66, .50)]), .03)
    for z in (-1.35, -2.30, -3.25):
        v.add(v.meet(v.box((-9, 9), (-9, 9), (z - .09, z + .09), .02), v.lathe([(-9, .97), (9, .97)])), .01)
        for k in range(14):
            a = TAU * k / 14
            v.add(v.egg((.97 * math.cos(a), .97 * math.sin(a), z), (.045, .045, .045)))
    w = np.minimum(v.rody(0, -1.82, .40, .7, 1.14, .04), -v.rody(0, -1.82, .32, 1.04, 9))
    v.cut(v.rody(0, -1.82, .33, 1.04, 9)).add(w, .02)
    v.add(v.box((-.36, .36), (.7, 1.02), (-3.10, -2.50), .05), .02).cut(v.box((-.25, .25), (.9, 9), (-2.98, -2.62), .03), .01)
    return v.mesh()


def boiler_dial():
    return turned([(.95, 0), (.95, .325), (1.06, .325), (1.06, 0)], (0, 0, -1.82), 'y', 32)


def boiler_fire():
    a = math.radians(225 - 270 * .95)
    return join([at(slab((-.24, .24), (-.04, .04), (-.17, .17), .02), (0, .92, -2.80)), tube([(.05 * math.cos(a), 1.09, -1.82 - .05 * math.sin(a)), (-.24 * math.cos(a), 1.09, -1.82 + .24 * math.sin(a))], [.03, .012], 6)])


_hang = lambda p: at(p, (.0, 0, -1.85), (0, 4, 18), scale=.50)


def tiny_ship():
    """No smoking."""
    return _hang(air_ship())


def tiny_ribs():
    return _hang(ship_ribs())


def tiny_car():
    return _hang(ship_car())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.30)], .24, .035)])


SHEET = dict(air_ship=(air_ship, 'gas_silk', 0), sea_head=(sea_head, 'pipe_copper', 0), helm_wheel=(helm_wheel, 'cabin_walnut', 0), clock_works=(clock_works, 'gear_bronze', 0), street_gas=(street_gas, 'rivet_blue', 0), press_board=(press_board, 'ship_brass', 0), sand_hours=(sand_hours, 'cabin_walnut', 0))
WITH = dict(air_ship=[('ship_ribs', ship_ribs, 'ship_brass'), ('ship_car', ship_car, 'cabin_walnut')], sea_head=[('head_ports', head_ports, 'ship_brass'), ('head_glow', head_glow, 'gas_amber')], helm_wheel=[('helm_brass', helm_brass, 'ship_brass')], clock_works=[('works_steel', works_steel, 'rivet_blue'), ('works_face', works_face, 'fire_door')], street_gas=[('gas_mantle', gas_mantle, 'gas_white')],
            press_board=[('board_dials', board_dials, 'dial_enamel'), ('board_pipes', board_pipes, 'pipe_copper')], sand_hours=[('hours_glass', hours_glass, 'ship_brass'), ('hours_sand', hours_sand, 'gas_amber')])

# what this mod puts on a gun. It has four guns of its own, seen only from behind: docs/mods/dbp59/KIT.md. Nothing here fires
ATTACH = dict(
    WhistleBrake=dict(tag='Lunch', place='muzzle', size=2, does=dict(kick=.78, long=3.6), parts=[('whistle', whistle_brake, 'ship_brass', 0.0)]),
    LensSight=dict(tag='He Had Three Eyes', place='top', size=2, does=dict(sight=(0, 0, 1.52)), parts=[('frame', lens_sight, 'ship_brass', 0.0), ('mark', lens_mark, 'gas_amber', 0.0)]),
    BiscuitLamp=dict(tag='Prefers Biscuits', place='side', size=2, does=dict(light=1), parts=[('lamp', side_carbide, 'pipe_copper', 0.0), ('glow', carbide_glow, 'gas_white', 0.0)]),
    BoardSabre=dict(tag='Bring a Bottle', place='under', size=3, does=dict(blade=105), parts=[('blade', board_sabre, 'sabre_steel', 0.0), ('guard', sabre_guard, 'ship_brass', 0.0)]),
    BoilerMag=dict(tag='Do Not Exceed', place='magazine', size=3, does=dict(more=80), parts=[('boiler', boiler_mag, 'pipe_copper', 0.0), ('dial', boiler_dial, 'dial_enamel', 0.0), ('fire', boiler_fire, 'fire_door', 0.0)]),
    TinyShip=dict(tag='No Smoking', place='charm', size=1, does={}, parts=[('silk', tiny_ship, 'gas_silk', 0.0), ('ribs', tiny_ribs, 'ship_brass', 0.0), ('car', tiny_car, 'cabin_walnut', 0.0), ('chain', tiny_ring, 'ship_brass', 0.0)]))
