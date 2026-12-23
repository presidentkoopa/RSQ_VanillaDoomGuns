"""Eviternity's own fittings: six worlds, one maker, everything bolted down twice. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np
from scipy import ndimage as nd

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


def rough(v, seed, by=.022, s=(2.0, 5.0)):
    g = np.random.default_rng(seed).normal(0, 1, v.F.shape).astype(np.float32)
    v.F = v.F + sum(q / q.std() for q in (nd.gaussian_filter(g, k) for k in s)) / len(s) * by
    return v


def _slab(x, y, z, r=.03, vox=.026):
    v = Mud((x[0] - .1, x[1] + .1), (y[0] - .1, y[1] + .1), (z[0] - .1, z[1] + .1), vox)
    return v.add(v.box(x, y, z, r)).mesh()


def _flame(c, r, tall, n=26, lean=.26):
    v, f, b = turned([(z * tall, q * r) for z, q in spline(np.array([(0, 0), (.06, .60), (.20, 1.0), (.38, .82), (.58, .44), (.80, .16), (1.0, .012)]), 5)], (0, 0, 0), 'z', n)
    v = v.copy()
    k = v[:, 2] / tall
    v[:, 0] += lean * r * np.sin(k * 5.2) * k
    return v + np.array(c, np.float32), f, b


# ================================================================ lights
def rib_torch(vox=.032):
    """SMRTA0: every one of them has a backbone (torch_fire, torch_ember)."""
    v = Mud((-.95, .95), (-.95, .95), (-2.45, .85), vox)
    v.add(v.lathe([(-2.35, .78), (-2.2, .82), (-2.1, .60), (-1.95, .44)])).add(v.worm([(0, 0, -2.1), (0, 0, .2)], .15), .03)
    for k in range(7):
        z, r = -.92 + .20 * k, .30 + .02 * k
        v.add(v.lathe([(z - .075, .16), (z - .03, r), (z + .03, r), (z + .075, .16)]), .01).add(v.worm(C3((0, .2, z), (0, .40, z - .02), (0, .52, z - .16)), (.09, .02)), .03)
    for s in range(4):
        a = TAU * (s + .5) / 4
        v.add(v.worm(C3((.34 * math.cos(a), .34 * math.sin(a), -2.0), (.42 * math.cos(a), .42 * math.sin(a), -1.55), (.20 * math.cos(a), .20 * math.sin(a), -1.05)), (.10, .06)), .04)
        v.add(v.worm(C3((.25 * math.cos(a), .25 * math.sin(a), .42), (.58 * math.cos(a), .58 * math.sin(a), .52), (.60 * math.cos(a), .60 * math.sin(a), .80)), (.10, .015)), .04)
    v.add(v.lathe([(.35, .20), (.50, .44), (.70, .50), (.74, .44)]), .04).cut(v.egg((0, 0, .85), (.38, .38, .30)), .03)
    return v.mesh()


def torch_fire():
    return join([_flame((0, 0, .60), .36, 1.55), _flame((.17, -.10, .60), .20, .95), _flame((-.17, -.06, .60), .20, 1.10), ball((.20, 0, 2.05), .05, 8), ball((-.12, .05, 2.28), .035, 8)])


def torch_ember():
    return turned([(-1.98, 0), (-1.98, .28), (-1.2, .22), (-1.2, 0)], (0, 0, 0), 'z', 18)


def globe_lamp(vox=.034):
    """OLGHTN (globe_light)."""
    v = Mud((-1.75, 1.75), (-1.0, .8), (-1.75, 1.75), vox)
    v.add(v.box((-1.6, 1.6), (-.15, .62), (-1.6, 1.6), .07)).cut(v.rody(0, 0, 1.26, -9, .35), .05)
    v.add(v.meet(v.hoop((0, -.15, 0), 1.33, .13, 'y'), v.F * 0 + 9), .03)
    for k in range(4):
        a = TAU / 8 + TAU * k / 4
        c, s = math.cos(a), math.sin(a)
        p = lambda r, w, y: (r * c - w * s, y, r * s + w * c)
        v.add(v.hull([p(r, w, y) for r, w, y in ((1.98, .42, -.1), (1.98, -.42, -.1), (1.98, .42, -.42), (1.98, -.42, -.42), (1.30, .30, -.62), (1.30, -.30, -.62), (.92, .12, -.80), (.92, -.12, -.80), (.98, .12, -.55), (.98, -.12, -.55), (1.3, .3, -.1), (1.3, -.3, -.1))]), .04)
        for w in (-.16, .16):
            v.cut(v.worm([p(1.28, w, -.68), p(1.85, w, -.46)], .055), .02)
        v.add(v.egg(p(1.92, 0, -.42), (.10, .08, .10)), .01)
    v.F = np.minimum(v.F, np.minimum(np.minimum(1.62 - np.abs(v.X), 1.62 - np.abs(v.Z)), 9)).astype(np.float32)
    return v.mesh()


def globe_light():
    v, f, b = ball((0, 0, 0), 1, 36)
    return v * np.array((1.16, .82, 1.16), np.float32), f, b


def chain_lamp(vox=.030):
    """PLS1A0: four candles, and enough chain to hang a horse (lamp_wax, lamp_fire)."""
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-1.95, .55), vox)
    v.add(v.lathe([(-1.85, .02), (-1.62, .20), (-1.42, .30), (-1.15, .16), (-.5, .11), (-.2, .24), (.05, .24), (.3, .12), (.45, .10)]))
    for k in range(4):
        a = TAU * (k + .3) / 4
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.12 * c, .12 * s, -1.30), (.70 * c, .70 * s, -1.62), (1.25 * c, 1.25 * s, -1.42), (1.40 * c, 1.40 * s, -.98)), (.12, .085)), .05)
        v.add(v.worm(C3((.12 * c, .12 * s, -.10), (.55 * c, .55 * s, -.42), (.92 * c, .92 * s, -1.05), (1.10 * c, 1.10 * s, -1.42)), (.075, .055)), .03)
        v.add(v.lathe([(-1.02, .08), (-.94, .28), (-.84, .30), (-.84, .22)], c=(1.40 * c, 1.40 * s)), .02)
    return join([v.mesh(), chain([(0, 0, .42), (0, 0, 2.2)], .46, .07)])


_CL = [(1.40 * math.cos(TAU * (k + .3) / 4), 1.40 * math.sin(TAU * (k + .3) / 4)) for k in range(4)]


def lamp_wax():
    return join([turned([(-.90, 0), (-.90, .15), (h, .14), (h + .04, .08), (h, 0)], (x, y, 0), 'z', 16) for (x, y), h in zip(_CL, (-.42, -.30, -.50, -.36))])


def lamp_fire():
    return join([_flame((x, y, h), .10, .46) for (x, y), h in zip(_CL, (-.40, -.28, -.48, -.34))])


# ================================================================ doors, pads, ways out
def truss_gate(vox=.036):
    """ODOORA (gate_net, gate_iron)."""
    def cut(b, m):
        K._poly(b, m, B((-1.72, 1.72), (-1.95, 1.95)))
        for P in ([(-1.42, 1.66), (-.12, 1.66), (-1.42, .90)], [(.12, 1.66), (1.42, 1.66), (1.42, .90)], [(-1.18, .78), (0, 1.48), (1.18, .78)], [(-1.42, .54), (1.42, .54), (1.42, .16), (-1.42, .16)], [(-1.42, -.10), (-1.42, -1.46), (-.98, -.80), (-.98, -.32), (-1.20, -.10)], [(1.42, -.10), (1.42, -1.46), (.98, -.80), (.98, -.32), (1.20, -.10)], [(-.90, -.10), (.90, -.10), (.68, -.52), (-.68, -.52)], [(-.72, -.80), (.72, -.80), (1.26, -1.66), (-1.26, -1.66)]):
            K._poly(b, m, P, 0)
    return fret(cut, 1.95, .17, vox=vox, edge=.05, tall=2.15)


def gate_net():
    def net(b, m):
        for q in L(-4.0, 4.0, 27):
            K._line(b, m, [(q - 2.0, -2.0), (q + 2.0, 2.0)], .085), K._line(b, m, [(q - 2.0, 2.0), (q + 2.0, -2.0)], .085)
        k = K._new(b)
        K._poly(b, k, B((-1.62, 1.62), (-1.85, 1.85)))
        m[:] = np.minimum(m, k)
    return at(fret(net, 1.75, .03, vox=.034, edge=.0, tall=2.0), (0, .08, 0))


def gate_iron():
    out = [_slab((-1.95, 1.95), (-.30, .34), (s * 2.08 - .16, s * 2.08 + .16), .04, .034) for s in (1, -1)]
    return join(out + [ball((x, -.17, z), .075, 10) for x in (-1.57, 1.57) for z in L(-1.75, 1.75, 6)])


def star_pad(vox=.036):
    """OTLPTA1: stand on it (pad_light, pad_star)."""
    v = Mud((-2.1, 2.1), (-.6, .55), (-2.1, 2.1), vox)
    O = lambda k, c: [(x, z) for x, z in K.cham(-k, k, -k, k, c)]
    v.add(v.plate(O(1.95, .42), .28, .06, y=.16)).add(v.plate(O(1.80, .40), .12, .05, y=-.18), .02).cut(v.plate(O(1.46, .52), .5, .04, y=-.5), .03)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.egg((s * 1.55, -.30, t * 1.55), (.12, .08, .12)), .02)
        for q in (-.6, 0, .6):
            v.cut(v.box((q - .20, q + .20), (-9, -.24), sorted((s * 1.58, s * 1.68)), .02), .01).cut(v.box(sorted((s * 1.58, s * 1.68)), (-9, -.24), (q - .20, q + .20), .02), .01)
    return v.mesh()


def pad_light():
    v = Mud((-1.55, 1.55), (-.12, .1), (-1.55, 1.55), .034)
    return v.add(v.plate(K.cham(-1.42, 1.42, -1.42, 1.42, .50), .06, .02, y=0)).mesh()


def pad_star():
    v = Mud((-1.4, 1.4), (-.5, .0), (-1.4, 1.4), .030)
    for k in range(7):
        a = math.pi / 2 + TAU * k / 7 + .12
        p = lambda r, t, y: (r * math.cos(a + t), y, r * math.sin(a + t))
        v.add(v.hull([p(1.30, 0, -.10), p(.50, TAU / 15.5, -.10), p(.50, -TAU / 15.5, -.10), p(.18, 0, -.10), p(1.26, 0, -.14), p(.48, 0, -.34), p(.22, 0, -.32)]))
    v.add(v.rody(0, 0, .17, -.36, -.08, .03))
    return v.mesh()


def star_wheel():
    """OTLPTD (wheel_rods, wheel_balls)."""
    return join([tube([(r * math.cos(a), y, r * math.sin(a)) for a in L(0, TAU, 72, endpoint=False)], w, 12, close=True) for r, w, y in ((1.85, .085, 0), (1.62, .05, -.05))] + [tube([(.42 * math.cos(a), -.1, .42 * math.sin(a)) for a in L(0, TAU, 32, endpoint=False)], .055, 10, close=True)])


_WP = [np.array((1.85 * math.cos(TAU * k / 12 + .1), 0, 1.85 * math.sin(TAU * k / 12 + .1))) for k in range(12)]


def wheel_rods():
    out = []
    for k in range(12):
        a, c = _WP[k], _WP[(k + 5) % 12]
        y = -.20 if k % 2 else .16
        out.append(tube([a, (a + c) / 2 + (0, y, 0), c], .032, 8))
    return join(out)


def wheel_balls():
    return join([ball(tuple(p + (0, -.02, 0)), .19 if k % 3 == 0 else .125, 16) for k, p in enumerate(_WP)] + [ball((0, -.08, 0), .26, 22)])


def white_gate(vox=.036):
    """The way into the last world. It is very clean. Think about that (gate_gold, gate_glow)."""
    v = Mud((-1.85, 1.85), (-.85, .85), (-2.2, 2.25), vox)
    v.add(v.box((-1.55, 1.55), (-.42, .42), (-2.0, 1.55), .04))
    A = [(-.72, -9), (-.72, .45)] + [(.72 * math.cos(a), .45 + .80 * math.sin(a)) for a in L(math.pi, 0, 26)] + [(.72, -9)]
    v.cut(v.plate([(x, max(z, -2.4)) for x, z in A], 9, .02), .02)
    for s in (1, -1):
        v.add(v.lathe([(-1.72, .26), (-1.60, .24), (1.05, .20), (1.15, .28)], c=(s * 1.14, -.42)), .02).add(v.box(sorted((s * .80, s * 1.48)), (-.76, .5), (-2.05, -1.70), .04), .02)
        for k in range(8):
            a = -math.pi / 2 + (k - 3.5) * .36
            v.cut(v.worm([(s * 1.14 + .235 * math.cos(a), -.42 + .235 * math.sin(a), -1.5), (s * 1.14 + .205 * math.cos(a), -.42 + .205 * math.sin(a), 1.0)], .028), .01)
    v.add(v.box((-1.62, 1.62), (-.72, .55), (1.18, 1.50), .04), .02).add(v.hull([(x, y, z) for y in (-.60, .48) for x, z in ((-1.66, 1.62), (1.66, 1.62), (0, 2.12), (-1.66, 1.50), (1.66, 1.50))]), .02).cut(v.hull([(x, y, z) for y in (-9, -.50) for x, z in ((-1.12, 1.66), (1.12, 1.66), (0, 1.98))]), .02)
    return v.mesh()


def gate_gold():
    out = [_slab((-1.66, 1.66), (-.77, -.6), (z - .045, z + .045), .02) for z in (1.27, 1.42)]
    out += [bush([(z - .05, .19), (z - .05, r), (z + .05, r), (z + .05, .19)], 'z', (s * 1.14, -.42, 0), 28) for s in (1, -1) for z, r in ((-1.62, .30), (1.08, .28))]
    A = [(-.76, -.44, -1.98), (-.76, -.44, .45)] + [(.76 * math.cos(a), -.44, .45 + .84 * math.sin(a)) for a in L(math.pi, 0, 30)[1:-1]] + [(.76, -.44, .45), (.76, -.44, -1.98)]
    return join(out + [tube(A, .055, 8)])


def gate_glow():
    v = Mud((-.85, .85), (-.05, .4), (-2.1, 1.4), .034)
    return v.add(v.plate([(-.70, -2.0), (-.70, .45)] + [(.70 * math.cos(a), .45 + .78 * math.sin(a)) for a in L(math.pi, 0, 26)] + [(.70, -2.0)], .06, .02, y=.22)).mesh()


# ================================================================ what is lying about
def hurt_skull(vox=.030):
    """BSKUA0: hit in the same place as all the others (skull_inside)."""
    v = Mud((-1.35, 1.35), (-1.35, 1.25), (-1.65, 1.6), vox)
    v.add(v.egg((0, .05, .42), (1.12, 1.10, 1.0))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.62, -.88, -.1), (.58, .1, -.1), (.50, -.82, -.86), (.45, 0, -.80))]), .16)
    for x in L(-.40, .40, 5):
        v.add(v.box((x - .088, x + .088), (-.90 + .3 * x * x, -.45), (-1.08, -.72), .04), .02)
    for s in (1, -1):
        v.add(v.worm(C3((s * .08, -1.04, .34), (s * .48, -1.10, .48), (s * .98, -.60, .34)), .13), .08).add(v.worm(C3((s * .40, -.92, -.30), (s * .78, -.68, -.22), (s * 1.0, -.1, .02)), .13), .08)
        v.cut(v.egg((s * .43, -1.02, .10), (.31, .44, .25), turn=-s * 10), .05)
    v.cut(v.hull([(0, -1.4, .02), (.13, -1.4, -.30), (-.13, -1.4, -.30), (0, -.7, .02), (.13, -.7, -.30), (-.13, -.7, -.30)]), .02)
    v.cut(v.hull([(x + q * .25, y, z + q * .3) for q, y in ((0, -.95), (1, -.2)) for x, z in [(.20, .92), (.55, .74), (1.02, .86), (1.2, 1.3), (.70, 1.55), (.30, 1.45)]]), .02)
    for Q in (((.22, -1.02, 1.05), (.02, -1.04, .92), (.06, -1.12, .70)), ((.55, -1.0, .82), (.50, -1.10, .62)), ((.95, -.75, .95), (1.02, -.55, .62), (1.08, -.35, .55))):
        v.cut(v.worm(C3(*Q) if len(Q) > 2 else Q, .028), .02)
    v.cut(v.egg((.15, .1, .62), (.80, .76, .66)), .03)
    return v.mesh()


def skull_inside():
    return ball((.12, .06, .52), .66, 26)


def edge_key(vox=.028):
    """BKEYA0 (key_teeth, key_line)."""
    v = Mud((-1.25, 1.35), (-.35, .35), (-1.75, 1.75), vox)
    O = [(-1.02, -1.58), (1.18, -1.58), (1.18, .82), (.88, .82), (.58, 1.58), (-1.02, 1.58)]
    v.add(v.plate(O, .17, .04)).cut(v.plate([(-.82, -1.38), (.98, -1.38), (.98, .66), (.72, .66), (.44, 1.38), (-.82, 1.38)], .05, .02, y=-.17), .02)
    v.add(v.box((-.18, -.04), (-.18, 0), (-.5, 1.22), .02)).add(v.box((.14, .26), (-.18, 0), (.55, 1.22), .02)).add(v.egg((.70, -.14, -.05), (.13, .08, .13)))
    return v.mesh()


def key_teeth():
    return join([_slab((-1.20, -.98), (-.14, .14), (-1.46 + .33 * k, -1.24 + .33 * k), .02) for k in range(9)])


def key_line():
    P = [(-.50, 1.12), (-.50, -1.05), (.72, -1.05), (.72, -.35), (.36, -.35), (.36, -.72)]
    return join([_slab(sorted((a[0] - .085, c[0] + .085)) if c[0] >= a[0] else sorted((c[0] - .085, a[0] + .085)), (-.21, -.1), sorted((min(a[1], c[1]) - .085, max(a[1], c[1]) + .085)), .02) for a, c in zip(P, P[1:])])


def snow_fir(vox=.040):
    """COL1A0 (fir_snow, fir_trunk)."""
    v, rng = Mud((-1.7, 1.7), (-1.7, 1.7), (-1.8, 2.3), vox), np.random.default_rng(8)
    for k in range(9):
        t = k / 8
        z, r, n = -1.35 + 3.0 * t, 1.42 * (1 - t) ** .85 + .16, int(13 - 7 * t)
        for j in range(n):
            a = TAU * (j + .5 * (k % 2)) / n + rng.normal(0, .08)
            q = r * rng.uniform(.86, 1.08)
            v.add(v.worm(C3((.05 * math.cos(a), .05 * math.sin(a), z + .42), (.55 * q * math.cos(a), .55 * q * math.sin(a), z + .18), (q * math.cos(a), q * math.sin(a), z - .14)), (.17, .20, .03)), .05)
    v.add(v.worm([(0, 0, 1.6), (0, 0, 2.15)], (.18, .02)), .05)
    return rough(v, 9, .035, (1.0, 2.2)).mesh()


def fir_snow():
    v, rng = Mud((-1.7, 1.7), (-1.7, 1.7), (-1.7, 2.35), .040), np.random.default_rng(8)
    for k in range(9):
        t = k / 8
        z, r, n = -1.35 + 3.0 * t, 1.42 * (1 - t) ** .85 + .16, int(13 - 7 * t)
        for j in range(n):
            a = TAU * (j + .5 * (k % 2)) / n + rng.normal(0, .08)
            q = r * rng.uniform(.86, 1.08)
            v.add(v.worm(C3((.35 * q * math.cos(a), .35 * q * math.sin(a), z + .42), (.62 * q * math.cos(a), .62 * q * math.sin(a), z + .29), (.92 * q * math.cos(a), .92 * q * math.sin(a), z + .03)), (.10, .15, .05)), .04)
    v.add(v.egg((0, 0, 2.02), (.10, .10, .16)))
    return rough(v, 10, .025, (1.2, 2.5)).mesh()


def fir_trunk():
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (-2.4, -1.0), .036)
    v.add(v.worm([(0, 0, -2.2), (0, 0, -1.0)], (.24, .16)))
    return rough(v, 11, .03).mesh()


def snow_foot():
    v = Mud((-1.4, 1.4), (-1.2, 1.2), (-2.5, -1.9), .036)
    v.add(v.meet(v.egg((0, 0, -2.36), (1.15, 1.0, .34)), v.Z + 2.40))
    return rough(v, 12, .04).mesh()


def cold_block(vox=.036):
    """The third world: there is a hand in this one (ice_hand)."""
    v = Mud((-1.65, 1.65), (-1.3, 1.3), (-1.8, 1.8), vox)
    v.add(v.hull([(x, y, z) for x, y, z in ((-1.3, -.85, -1.55), (1.25, -.95, -1.55), (1.35, .85, -1.5), (-1.2, .95, -1.5), (-1.15, -.75, 1.05), (.95, -.85, 1.42), (1.1, .7, 1.25), (-.95, .85, 1.35))]))
    for c, r in (((-.55, -1.15, .55), (.62, .42, .66)), ((.62, -1.22, -.55), (.60, .44, .70)), ((1.55, .1, .4), (.5, .6, .6)), ((-1.5, .2, -.5), (.45, .6, .7))):
        v.cut(v.egg(c, r), .02)
    rng = np.random.default_rng(3)
    for _ in range(7):
        x = rng.uniform(-1.1, 1.1)
        v.add(v.worm([(x, -.72, 1.0), (x, -.86, rng.uniform(.1, .7))], (.12, .01)), .05)
    return rough(v, 13, .016).mesh()


def ice_hand():
    v = Mud((-.9, .95), (-1.75, -.3), (-.65, .95), .028)
    v.add(v.worm(C3((-.05, -.5, -.35), (0, -.95, -.15), (.05, -1.25, .05)), (.24, .20)), .05).add(v.egg((.06, -1.32, .16), (.26, .20, .24)), .08)
    for k, (dx, dz) in enumerate(((-.42, .34), (-.16, .56), (.12, .60), (.38, .46))):
        v.add(v.worm(C3((.06 + dx * .35, -1.36, .28), (.06 + dx * .8, -1.52, .30 + dz * .55), (.06 + dx, -1.38, .28 + dz)), (.085, .05)), .04)
    v.add(v.worm(C3((-.12, -1.30, .10), (-.42, -1.42, .06), (-.52, -1.38, .26)), (.10, .06)), .04)
    return v.mesh()


# ================================================================ on a gun
def chrome_brake():
    """Muzzle: six sides, polished across."""
    v = Mud((-.05, 4.2), (-1.0, 1.0), (-1.0, 1.0), .030)
    O = lambda x, r: [(x, r * math.cos(TAU * (k + .5) / 6), r * math.sin(TAU * (k + .5) / 6)) for k in range(6)]
    v.add(v.hull(O(.1, .84) + O(.95, .84))).add(v.hull(O(.9, .70) + O(3.2, .70))).add(v.hull(O(3.1, .92) + O(3.9, .92))).add(v.hull(O(3.85, .92) + O(4.05, .76)))
    v.cut(v.rodx(0, 0, .48, -9, 9), .02)
    for k in range(6):
        a = TAU * k / 6
        for x in (1.35, 1.95, 2.55):
            v.cut(v.hull([(x + p, q * math.cos(a) - w * math.sin(a), q * math.sin(a) + w * math.cos(a)) for q in (.4, 1.4) for p, w in ((-.20, 0), (-.10, .17), (.10, .17), (.20, 0), (.10, -.17), (-.10, -.17))]), .02)
    return v.mesh()


def brake_glow():
    return bush([(1.05, .50), (1.05, .585), (2.90, .585), (2.90, .50)], n=40)


def wheel_sight():
    """Top: the map wheel. Put the dot on it and it is already there."""
    v = Mud((-.85, .85), (-.95, .95), (-.05, .85), .028)
    v.add(v.box((-.75, .75), (-.50, .50), (0, .34), .05)).add(v.hull([(x, y, z) for x in (-.18, .18) for y, z in ((-.42, .3), (.42, .3), (.26, .62), (-.26, .62))]), .04)
    for x in (-.5, .5):
        v.add(v.egg((x, 0, .34), (.12, .12, .07)))
    return v.mesh()


_SW = [np.array((0, .92 * math.cos(TAU * k / 9), 1.56 + .92 * math.sin(TAU * k / 9))) for k in range(9)]


def sight_wheel():
    out = [tube([(0, .92 * math.cos(a), 1.56 + .92 * math.sin(a)) for a in L(0, TAU, 54, endpoint=False)], .065, 10, close=True), tube([(0, .16 * math.cos(a), 1.56 + .16 * math.sin(a)) for a in L(0, TAU, 24, endpoint=False)], .022, 8, close=True)]
    return join(out + [tube([_SW[k], _SW[(k + 3) % 9]], .018, 6) for k in range(9)])


def sight_dots():
    return join([ball(tuple(p), .115, 12) for p in _SW] + [ball((0, 0, 1.56), .04, 10)])


_GL = dict(to=(0, .40, 0), turn=(0, 0, 180), scale=.56)


def side_globe():
    """Side: one lamp, four fingers."""
    return at(globe_lamp(), **_GL)


def side_light():
    return at(globe_light(), **_GL)


def star_blade():
    """Under: one point off the seven. There are six more."""
    v = Mud((2.9, 7.4), (-.55, .55), (-1.75, -.15), .028)
    v.add(v.hull([(7.2, 0, -.95), (4.3, 0, -.36), (4.3, 0, -1.54), (3.1, 0, -.62), (3.1, 0, -1.28), (4.2, .20, -.95), (4.2, -.20, -.95), (3.1, .16, -.95), (3.1, -.16, -.95), (7.0, .015, -.95), (7.0, -.015, -.95)]))
    v.cut(v.hull([(x, y, -.95 + w) for y in (-1, 1) for x, w in ((3.6, 0), (3.95, .13), (5.2, 0), (3.95, -.13))]), .02)
    return v.mesh()


def blade_shoe():
    v = Mud((-.05, 3.7), (-.65, .65), (-1.7, .08), .032)
    v.add(v.box((.2, 3.2), (-.38, .38), (-.34, 0), .05)).add(v.hull([(x, .50 * math.cos(TAU * (k + .5) / 6), -.95 + .62 * math.sin(TAU * (k + .5) / 6)) for x in (.45, 3.4) for k in range(6)]), .05)
    for x in (.95, 1.9, 2.85):
        v.cut(v.hoop((x, 0, -.95), .60, .05, 'x'), .02)
        for s in (1, -1):
            v.add(v.egg((x + .45 if x < 2.8 else 3.2, s * .44, -.95), (.10, .07, .10)))
    return v.mesh()


def goop_mag():
    """Magazine: a can of what is in the pits. Do not open the window."""
    v = Mud((-1.15, 1.15), (-.8, .8), (-4.05, .1), .034)
    v.add(v.box((-.72, .72), (-.44, .44), (-.7, 0), .05))
    O = lambda z, r: [(r * math.cos(TAU * k / 6) * 1.0, r * .68 * math.sin(TAU * k / 6), z) for k in range(6)]
    v.add(v.hull(O(-.5, 1.0) + O(-.95, 1.0))).add(v.hull(O(-3.95, 1.0) + O(-3.5, 1.0))).add(v.hull(O(-.9, .80) + O(-3.6, .80)))
    for k in range(6):
        a = TAU * k / 6
        v.add(v.worm([(.90 * math.cos(a), .61 * math.sin(a), -.8), (.90 * math.cos(a), .61 * math.sin(a), -3.7)], .10), .02)
    v.cut(v.box((-.36, .36), (-9, 9), (-3.35, -1.12), .08), .03)
    return v.mesh()


def mag_goop():
    v = Mud((-.6, .6), (-.6, .6), (-3.5, -1.0), .032)
    return v.add(v.box((-.42, .42), (-.47, .47), (-3.38, -1.08), .10)).mesh()


_hang = lambda p: at(p, (.05, 0, -1.92), (0, 6, 180), scale=.46)


def tiny_skull():
    """You can put your finger in it. Do not."""
    return _hang(hurt_skull())


def tiny_inside():
    return _hang(skull_inside())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.03, 0, -1.30)], .26, .035)])


SHEET = dict(rib_torch=(rib_torch, 'under_iron', 0), globe_lamp=(globe_lamp, 'under_iron', 0), chain_lamp=(chain_lamp, 'under_iron', 0), truss_gate=(truss_gate, 'dust_teal', 0), star_pad=(star_pad, 'hex_iron', 0), star_wheel=(star_wheel, 'plain_gold', 0), white_gate=(white_gate, 'white_place', 0), hurt_skull=(hurt_skull, 'slant_chrome', 0), edge_key=(edge_key, 'under_iron', 0), snow_fir=(snow_fir, 'fir_needle', 0), cold_block=(cold_block, 'deep_ice', 0))
WITH = dict(rib_torch=[('torch_fire', torch_fire, 'globe_red'), ('torch_ember', torch_ember, 'globe_red')], globe_lamp=[('globe_light', globe_light, 'globe_gold')], chain_lamp=[('lamp_wax', lamp_wax, 'white_place'), ('lamp_fire', lamp_fire, 'globe_gold')], truss_gate=[('gate_net', gate_net, 'under_iron'), ('gate_iron', gate_iron, 'under_iron')], star_pad=[('pad_light', pad_light, 'globe_blue'), ('pad_star', pad_star, 'under_iron')],
            star_wheel=[('wheel_rods', wheel_rods, 'globe_gold'), ('wheel_balls', wheel_balls, 'globe_gold')], white_gate=[('gate_gold', gate_gold, 'plain_gold'), ('gate_glow', gate_glow, 'globe_white')], hurt_skull=[('skull_inside', skull_inside, 'globe_blue')], edge_key=[('key_teeth', key_teeth, 'plain_gold'), ('key_line', key_line, 'globe_blue')], snow_fir=[('fir_snow', fir_snow, 'packed_snow'), ('fir_trunk', fir_trunk, 'under_iron'), ('snow_foot', snow_foot, 'packed_snow')], cold_block=[('ice_hand', ice_hand, 'hex_moss')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    ChromeBrake=dict(tag='Six Sides', place='muzzle', size=2, does=dict(hurt=1.1, kick=.75, long=4.0), parts=[('box', chrome_brake, 'slant_chrome', 0.0), ('glow', brake_glow, 'globe_gold', 0.0)]),
    WheelSight=dict(tag='Map of Somewhere', place='top', size=2, does=dict(sight=(0, 0, 1.56)), parts=[('foot', wheel_sight, 'under_iron', 0.0), ('wheel', sight_wheel, 'plain_gold', 0.0), ('dots', sight_dots, 'globe_gold', 0.0)]),
    GlobeLamp=dict(tag='Four Fingers', place='side', size=2, does=dict(light=1), parts=[('hands', side_globe, 'under_iron', 0.0), ('globe', side_light, 'globe_green', 0.0)]),
    StarBlade=dict(tag='One of Seven', place='under', size=3, does=dict(blade=105), parts=[('blade', star_blade, 'slant_chrome', 0.0), ('shoe', blade_shoe, 'hex_iron', 0.0)]),
    GoopMag=dict(tag='From the Pit', place='magazine', size=2, does=dict(more=45), parts=[('can', goop_mag, 'dust_teal', 0.0), ('goop', mag_goop, 'goop_magenta', 0.0)]),
    TinySkull=dict(tag='Hit in the Same Place', place='charm', size=1, does={}, parts=[('skull', tiny_skull, 'slant_chrome', 0.0), ('inside', tiny_inside, 'globe_red', 0.0), ('chain', tiny_ring, 'under_iron', 0.0)]))
