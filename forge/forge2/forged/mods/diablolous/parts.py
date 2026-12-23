"""Diablolous Ex's own fittings: what is bolted to, plugged into and sold out of one company's tower. Only this level's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


def slab(*S, vox=.030, pad=.12):
    """Boxes: ((x0,x1),(y0,y1),(z0,z1)[, round])."""
    lo = [min(s[i][0] for s in S) - pad for i in range(3)]
    hi = [max(s[i][1] for s in S) + pad for i in range(3)]
    v = Mud(*zip(lo, hi), vox)
    for s in S:
        v.add(v.box(*s[:3], s[3] if len(s) > 3 else .03), .0)
    return v


def text(t, size, half, y, thick=.03, down=False, at_=(0, 0), dots=110, vox=.022, tall=None):
    return fret(lambda b, m: K.kanji(b, m, t, at_, size, down), half, thick, y=y, vox=vox, edge=.0, tall=tall, dots=dots)


# ================================================================ sold, played, stored
def vendor(vox=.034):
    """VENDNA: gold front, one word down it, a black mouth (vendor_gold, vendor_word, vendor_lights)."""
    v = Mud((-1.5, 1.5), (-1.15, 1.15), (-2.35, 2.35), vox)
    v.add(v.box((-1.32, 1.32), (-.85, .95), (-2.2, 2.2), .06)).cut(v.box((-1.16, .70), (-9, -.74), (-1.92, 2.04), .04), .02).cut(v.box((.84, 1.18), (-9, -.74), (-1.92, 2.04), .04), .02)
    for k in range(4):
        v.cut(v.box((-1.0 + .5 * k, -.72 + .5 * k), (-9, -.80), (-2.10, -2.02), .02), .01)
    return v.mesh()


def vendor_gold():
    v = slab(((-1.13, .67), (-.86, -.70), (-1.89, 2.01), .05))
    v.cut(v.box((-.62, .16), (-9, -.74), (-1.62, -1.08), .05), .03)
    return v.mesh()


def _frets(b, m):
    for s in (1, -1):
        for t in (1, -1):
            x, z = -.23 + s * .74, .06 + t * 1.78
            K._line(b, m, [(x - s * .52, z), (x, z), (x, z - t * .52)], .055), K._line(b, m, [(x - s * .36, z - t * .15), (x - s * .15, z - t * .15), (x - s * .15, z - t * .36), (x - s * .30, z - t * .36)], .045)


def vendor_word():
    return join([text('ジュース', .62, 1.2, -.875, down=True, at_=(-.23, .52), tall=2.2), fret(_frets, 1.2, .03, y=-.87, vox=.022, edge=.0, tall=2.2, dots=110)])


def vendor_lights():
    return join([slab(((.90, 1.12), (-.84, -.72), (z - .06, z + .06), .02), vox=.026).mesh() for z in L(.4, 1.5, 6)])


def vendor_mouth():
    v = slab(((-.70, .24), (-.90, -.70), (-1.70, -1.02), .06))
    v.cut(v.box((-.60, .14), (-9, -.76), (-1.60, -1.12), .04), .02)
    return v.mesh()


def cabinet(vox=.036):
    """ARCDD: a black cabinet with one game in it (cabinet_screen, cabinet_wave, cabinet_keys)."""
    v = Mud((-1.45, 1.45), (-1.75, 1.25), (-2.4, 2.35), vox)
    S = [(-1.0, -2.25), (1.05, -2.25), (1.05, 2.2), (-.45, 2.2), (-.95, 1.75), (-.62, 1.45), (-.12, .28), (-1.45, -.10), (-1.45, -.45), (-.92, -.62)]
    side = v.hull([(0, 0, 0), (0, .1, 0), (.1, 0, 0), (0, 0, .1)]) * 0 - 9
    w = Mud((-1.75, 1.25), (-1.4, 1.4), (-2.4, 2.35), vox)
    w.add(w.plate(S, 1.28, .04)).cut(w.plate([(-3, 1.45), (-.52, 1.45), (-.02, .28), (-3, -.6)], 1.08, .02), .02)
    m, f, b = w.mesh()
    return np.c_[m[:, 1], m[:, 0], m[:, 2]].astype(np.float32), np.ascontiguousarray(f[:, ::-1]), b


_TILT = dict(to=(0, -.34, .88), turn=(23, 0, 0))


def cabinet_screen():
    return at(slab(((-1.02, 1.02), (.02, .14), (-.66, .66), .03)).mesh(), **_TILT)


def cabinet_wave():
    def draw(b, m):
        A = ['.######.', '#..##..#', '#..##..#', '###..###', '.#.##.#.', '##....##']
        s = .046
        for r in range(2):
            for c in range(4):
                if (r, c) != (1, 2):
                    for j, row in enumerate(A):
                        for i, ch in enumerate(row):
                            if ch == '#':
                                x, z = -.86 + .46 * c + s * i, .52 - .42 * r - s * j
                                K._poly(b, m, B((x, x + s * 1.05), (z - s * 1.05, z)))
    return at(fret(draw, 1.05, .02, y=.01, vox=.018, edge=.0, tall=.72, dots=160), **_TILT)


def cabinet_ship():
    return at(join([slab(((.20, .56), (-.01, .03), (-.56, -.47), .0), ((.33, .43), (-.01, .03), (-.50, -.38), .0), ((.365, .395), (-.01, .03), (-.28, -.02), .0), vox=.018).mesh()]), **_TILT)


def cabinet_keys():
    out = [tube([(-.55, -1.05, .05), (-.55, -1.10, .42)], .05, 10), ball((-.55, -1.11, .50), .15, 16)]
    for x, y in ((.15, -1.0), (.48, -.92), (.81, -.98), (.25, -1.22), (.58, -1.16)):
        out.append(at(turned([(0, 0), (0, .13), (.07, .13), (.11, .09), (.11, 0)], (0, 0, 0), 'z', 20), (x, y, .16 + (y + 1.1) * .28), (-15, 0, 0)))
    return join(out)


def cabinet_sign():
    v = at(text('ゲーム', .52, 1.0, 0, thick=.03, tall=.4), (0, -.72, 1.99), (-42, 0, 0))
    return v


def server(vox=.034):
    """SRVRA: it hums. Five drawers, two of them warm (server_racks, server_leds)."""
    v = Mud((-1.25, 1.25), (-1.0, 1.0), (-2.4, 2.4), vox)
    v.add(v.box((-1.1, 1.1), (-.72, .85), (-2.25, 2.25), .06)).cut(v.box((-.84, .84), (-9, .4), (-1.30, 1.96), .06), .03)
    v.add(v.box((-1.02, 1.02), (-.82, -.6), (-2.12, -1.52), .05), .02)
    for k in range(3):
        v.cut(v.box((-.84 + .17 * k, -.76 + .17 * k), (-9, -.78), (-1.98, -1.70), .02), .01)
    v.add(v.box((.90, 1.0), (-.92, -.7), (.0, .7), .04), .02)
    return v.mesh()


def server_racks():
    v = Mud((-.95, .95), (-.65, .6), (-1.4, 2.05), .030)
    for k in range(8):
        z = -1.10 + .405 * k
        v.add(v.box((-.80, .80), (-.44, .5), (z - .16, z + .16), .03))
        for s in (1, -1):
            v.add(v.box(sorted((s * .62, s * .74)), (-.54, -.4), (z - .11, z + .11), .02), .01)
        for i in range(5):
            v.cut(v.box((-.42 + .14 * i, -.34 + .14 * i), (-9, -.38), (z - .08, z + .08), .01))
    return v.mesh()


def server_leds():
    return join([slab(((x, x + w), (-.47, -.42), (-1.10 + .405 * k - .035, -1.10 + .405 * k + .035), .01), vox=.018).mesh() for k, x, w in ((1, .30, .10), (2, .30, .24), (3, .30, .10), (4, .42, .10), (5, .30, .24), (5, .15, .07), (7, .30, .10))])


def container(vox=.040):
    """CRATFD: off a boat. What is in it is written on the side (container_bars, container_word)."""
    v = Mud((-2.35, 2.35), (-1.2, 1.5), (-1.75, 1.75), vox)
    v.add(v.box((-2.2, 2.2), (-.85, 1.35), (-1.6, 1.6), .05)).cut(v.box((-1.98, 1.98), (-9, -.72), (-1.38, 1.38), .04), .02)
    for x in L(-1.80, 1.80, 13):
        v.add(v.box((x - .07, x + .07), (-.80, -.6), (-1.36, 1.36), .03), .02)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box(sorted((s * 1.90, s * 2.26)), (-.92, 1.40), sorted((t * 1.32, t * 1.66)), .04), .01).cut(v.rody(s * 2.06, t * 1.49, .09, -9, -.7), .02)
    v.cut(v.box((-.03, .03), (-9, -.5), (-1.38, 1.38)), .01)
    return v.mesh()


def container_bars():
    out = []
    for x in (-1.12, -.42, .42, 1.12):
        out += [tube([(x, -.90, -1.52), (x, -.90, 1.52)], .065, 12)] + [slab(((x - .13, x + .13), (-.96, -.76), (z - .08, z + .08), .02)).mesh() for z in (-1.30, 1.30)]
    for x in (-.42, .42):
        s = 1 if x > 0 else -1
        out += [tube([(x, -.92, -.35), (x + s * .52, -1.0, -.42)], .055, 10)]
    return join(out)


def container_word():
    return text('毒性', .62, .9, -.85, thick=.025, at_=(0, 0), tall=.5) if False else at(text('毒', .62, .5, 0, thick=.03, tall=.5), (-1.62, -.83, .72))


def cartons():
    """CRATD: nobody has unpacked. It has been two years (carton_tape)."""
    v = Mud((-1.9, 1.8), (-1.2, 1.2), (-1.7, 1.75), .034)
    v.add(v.box((-1.72, .30), (-.90, .95), (-1.55, .10), .05)).add(v.box((.42, 1.62), (-.75, .60), (-1.55, -.42), .05)).add(v.box((-1.22, .42), (-.72, .72), (.14, 1.42), .05))
    for x0, x1, y, z in ((-1.72, .30, -.90, -.725), (-1.22, .42, -.72, .78)):
        v.cut(v.box(((x0 + x1) / 2 - .30, (x0 + x1) / 2 + .30), (y - 1, y + .03), (z + .22, z + .40), .06), .02)
    return v.mesh()


def carton_tape():
    return join([slab(((-.81, -.61), (-.92, .97), (.09, .125), .01), vox=.024).mesh(), slab(((-.81, -.61), (-.925, -.89), (-.38, .12), .01), vox=.024).mesh(), slab(((.92, 1.10), (-.77, .62), (-.43, -.395), .01), vox=.024).mesh(), slab(((-.50, -.30), (-.74, .74), (1.41, 1.445), .01), vox=.024).mesh(), slab(((-.50, -.30), (-.745, -.71), (1.02, 1.44), .01), vox=.024).mesh()])


# ================================================================ doors, buttons, lamps
def vault_door(vox=.036):
    """DORA: two leaves, a crooked seam, and somewhere to pull (vault_grips, vault_lamps)."""
    v = Mud((-2.15, 2.15), (-.6, .5), (-2.15, 2.15), vox)
    v.add(v.box((-2.0, 2.0), (-.12, .38), (-2.0, 2.0), .06))
    for s in (1, -1):
        P = [(s * .42, 1.84), (s * 1.50, 1.84), (s * 1.84, 1.50), (s * 1.84, -1.50), (s * 1.50, -1.84), (s * .42, -1.84), (s * .42, -.62), (s * .58, -.46), (s * .58, .46), (s * .42, .62)]
        v.add(v.plate(P, .20, .06, y=-.14), .02)
        v.cut(v.plate([(s * .82, 1.42), (s * 1.28, 1.42), (s * 1.50, 1.20), (s * 1.50, -1.20), (s * 1.28, -1.42), (s * .82, -1.42)], .10, .03, y=-.36), .03)
    P = [(0, 2.2), (0, .72), (.16, .56), (.16, -.40), (-.08, -.64), (-.08, -2.2)]
    v.cut(v.plate(P, 9, .0, width=.05), .02)
    for s in (1, -1):
        for z in (1.62, 0, -1.62):
            v.add(v.egg((s * .24, -.14, z), (.075, .07, .075)), .02)
    return v.mesh()


def vault_grips():
    return join([tube(C3((s * 1.16, -.22, 1.02), (s * 1.10, -.60, .92), (s * 1.10, -.62, .0), (s * 1.10, -.60, -.92), (s * 1.16, -.22, -1.02)), .105, 14) for s in (1, -1)])


def vault_lamps():
    return join([slab(((s * 1.70 - .07, s * 1.70 + .07), (-.38, -.30), (z - .20, z + .20), .02), vox=.024).mesh() for s in (1, -1) for z in (.75, -.75)])


def push_box(vox=.032):
    """SWTCHC: on a pipe on a wall, and it says PUSH (push_lit, push_word, push_pipe)."""
    v = Mud((-1.45, 1.45), (-.85, .7), (-1.75, 1.35), vox)
    v.add(v.box((-1.10, 1.10), (-.35, .52), (-1.60, 1.20), .10)).add(v.box((-1.25, 1.25), (.2, .56), (-1.72, 1.32), .08), .03).cut(v.box((-.80, .80), (-9, -.18), (-.92, .92), .06), .04)
    for x in (-.45, -.15, .15, .45):
        v.cut(v.box((x - .08, x + .08), (-9, -.28), (-1.42, -1.16), .02), .01)
    for s in (1, -1):
        for z in (-1.42, 1.02):
            v.add(v.egg((s * .94, -.35, z), (.07, .06, .07)), .02)
    return v.mesh()


def push_lit():
    v = slab(((-.72, .72), (-.52, -.05), (-.84, .84), .10))
    return v.mesh()


def push_word():
    return text('押す', .70, .7, -.525, thick=.022, down=True, at_=(0, 0), tall=.8)


def push_pipe():
    return join([tube(C3((1.1, .1, -.6), (1.62, .1, -.6), (1.75, .1, -.45), (1.75, .1, .6), (1.75, .1, 2.0)), .13, 14)] + [bush([(z - .10, .12), (z - .10, .19), (z + .10, .19), (z + .10, .12)], 'z', (1.75, .1, 0)) for z in (.3, 1.5)] + [turned([(-.12, 0), (-.12, .22), (.08, .22), (.08, 0)], (1.22, .1, -.6), 'x', 6)])


def lift_sign():
    """HOLOE, HOLOH: hangs off a wall over the street. It has two people in it (sign_people, sign_frame)."""
    v = slab(((-.92, .92), (-.05, .10), (-1.72, 1.72), .02))
    v.F = np.minimum(v.F, v.plate(K.C((-.92, -1.40), (-.92, 1.40), (-.72, 1.70), (.72, 1.70), (.92, 1.40), (.92, -1.40), (.72, -1.70), (-.72, -1.70)), .2, .0))
    return v.mesh()


def sign_people():
    def draw(b, m):
        K._line(b, m, K.C((-.86, -1.35), (-.86, 1.35), (-.68, 1.63), (.68, 1.63), (.86, 1.35), (.86, -1.35), (.68, -1.63), (-.68, -1.63)), .09)
        K._poly(b, m, B((-.62, .62), (-.20, 1.12))), K._poly(b, m, B((-.54, .54), (-.12, 1.04)), 0), K._poly(b, m, B((-.40, .40), (-.02, .05)))
        for x in (-.21, .21):
            K._dot(b, m, (x, .86), .09), K._poly(b, m, B((x - .13, x + .13), (.44, .74))), K._poly(b, m, B((x - .09, x - .015), (.12, .46))), K._poly(b, m, B((x + .015, x + .09), (.12, .46)))
        for k in range(4):
            K._poly(b, m, B((-.58, .58), (-1.18 + .22 * k, -1.18 + .22 * k + .07 + .02 * k)))
    return fret(draw, 1.0, .03, y=-.09, vox=.022, edge=.0, tall=1.8, dots=110)


def sign_frame():
    v = slab(((-1.02, 1.02), (.10, .36), (-1.90, -1.62), .05), ((-1.02, 1.02), (.10, .36), (1.62, 1.90), .05), ((-.14, .14), (.14, .34), (-1.8, 1.8), .03), ((-.5, .5), (.3, .62), (-.6, .6), .06))
    return v.mesh()


def street_lamp(vox=.030):
    """LIGHTD: three cells behind bars, on at six (lamp_cells)."""
    v = Mud((-1.95, 1.95), (-.85, .7), (-1.0, 1.0), vox)
    v.add(v.box((-1.8, 1.8), (-.10, .55), (-.82, .82), .10))
    for x in (-1.62, -.60, .60, 1.62):
        v.add(v.box((x - .15, x + .15), (-.62, .1), (-.82, .82), .07), .03)
    for s in (1, -1):
        v.add(v.box((-1.8, 1.8), (-.40, .1), sorted((s * .62, s * .84)), .05), .02)
        for t in (1, -1):
            v.add(v.egg((s * 1.62, -.62, t * .55), (.07, .05, .07)), .02)
    return v.mesh()


def lamp_cells():
    return join([slab(((x0, x1), (-.48, .0), (-.58, .58), .12)).mesh() for x0, x1 in ((-1.44, -.78), (-.42, .42), (.78, 1.44))])


def beam_gate(vox=.032):
    """LASA: three lines across a doorway. You can see them. That is the point (gate_beams)."""
    v = Mud((-2.35, 2.35), (-.6, .6), (-1.75, 1.75), vox)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.72, s * 2.2)), (-.38, .42), (-1.62, 1.62), .08))
        for z in (-1.02, 0, 1.02):
            v.add(v.rodx(0, z, .30, *sorted((s * 1.48, s * 1.80)), .05), .04).add(v.rodx(0, z, .20, *sorted((s * 1.34, s * 1.6)), .04), .02)
            v.cut(v.rodx(0, z, .10, *sorted((s * 1.0, s * 1.5))), .02)
        for z in (-.5, .5):
            v.cut(v.box(sorted((s * 1.84, s * 2.08)), (-9, -.32), (z - .16, z + .16), .03), .02)
    return v.mesh()


def gate_beams():
    return join([tube([(-1.46, 0, z), (1.46, 0, z)], .045, 10) for z in (-1.02, 0, 1.02)] + [slab(((s * 1.96 - .06, s * 1.96 + .06), (-.36, -.30), (z - .11, z + .11), .01), vox=.02).mesh() for s in (1, -1) for z in (-.5, .5)])


def tower(vox=.036):
    """STOREB: a small one of the building over the road (tower_cap, tower_word). It was on somebody's desk."""
    v = Mud((-1.25, 1.55), (-1.1, 1.1), (-2.2, 2.4), vox)
    v.add(v.box((-.95, .45), (-.72, .72), (-2.0, 1.75), .02)).add(v.box((.40, 1.25), (-.55, .60), (-2.0, .62), .02))
    return v.mesh()


def tower_cap():
    v = slab(((-1.05, .55), (-.82, .82), (1.72, 1.92), .03), ((.36, 1.35), (-.65, .70), (.58, .74), .03), ((-1.35, 1.65), (-1.05, 1.05), (-2.25, -1.98), .05), ((-.72, .10), (-.5, .5), (1.9, 2.14), .03), ((.62, 1.02), (-.3, .3), (.7, .92), .02), ((-1.0, -.93), (-.77, -.70), (-2, 1.8), .01), ((.43, .50), (-.77, -.70), (-2, 1.8), .01))
    return join([v.mesh(), tube([(-.32, 0, 2.1), (-.32, 0, 2.9)], [.05, .02], 8), tube([(-.02, .2, 2.1), (-.02, .2, 2.5)], [.035, .015], 8)])


def tower_word():
    return join([at(text('鬼', .72, .6, 0, thick=.04, tall=.6), (-.25, -.77, 1.20)), ball((-.32, 0, 2.92), .055, 10)])


# ================================================================ on a gun
def lift_brake():
    """Muzzle: a grey box with a seam round it and a warm line in the seam."""
    v = Mud((-.05, 4.2), (-1.2, 1.2), (-1.25, 1.25), .030)
    v.add(v.rodx(0, 0, .92, 0, .8, .05)).add(v.hull([(x, y, z) for x in (.5, 4.0) for y, z in ((1.02, .62), (1.02, -.62), (.66, -1.05), (-.66, -1.05), (-1.02, -.62), (-1.02, .62), (-.66, 1.05), (.66, 1.05))]), .02)
    v.cut(v.hull([(x, y * 1.2, z * 1.2) for x in (2.05, 2.35) for y, z in ((1.02, .62), (1.02, -.62), (.66, -1.05), (-.66, -1.05), (-1.02, -.62), (-1.02, .62), (-.66, 1.05), (.66, 1.05))]), .02)
    v.add(v.rodx(0, 0, .82, .5, 3.9)).cut(v.rodx(0, 0, .50, -9, 9), .05)
    for k in range(4):
        for s in (1, -1):
            v.cut(v.box((2.62 + .30 * k, 2.77 + .30 * k), sorted((s * .92, s * 9)), (-.42, .42), .03), .02)
    v.cut(v.box((.8, 1.7), (-.42, .42), (.98, 9), .03), .02)
    return v.mesh()


def brake_line():
    v = Mud((2.0, 2.4), (-1.05, 1.05), (-1.05, 1.05), .026)
    v.add(v.hull([(x, y * .90, z * .90) for x in (2.09, 2.31) for y, z in ((1.02, .62), (1.02, -.62), (.66, -1.05), (-.66, -1.05), (-1.02, -.62), (-1.02, .62), (-.66, 1.05), (.66, 1.05))])).cut(v.rodx(0, 0, .80, -9, 9))
    return v.mesh()


def holo_sight():
    """Top: a window with a mark standing in it."""
    v = Mud((-1.2, 1.3), (-1.35, 1.35), (-.05, 2.95), .028)
    v.add(v.box((-1.05, 1.1), (-.60, .60), (0, .42), .05)).add(v.hull([(x, y, z) for x0, x1, y, z in ((-.28, .42, 1.18, .45), (-.28, .42, -1.18, .45), (-.12, .50, 1.18, 2.45), (-.12, .50, -1.18, 2.45), (-.05, .46, .86, 2.80), (-.05, .46, -.86, 2.80)) for x in (x0, x1)]), .04)
    v.cut(v.hull([(x, y, z) for x in (-3, 3) for y, z in ((.98, .66), (-.98, .66), (.98, 2.36), (-.98, 2.36), (.76, 2.62), (-.76, 2.62))]), .04)
    for y in (-.32, .32):
        v.cut(v.box((-.9, -.42), (y - .12, y + .12), (.38, 9), .02), .02)
    return v.mesh()


def holo_mark():
    def draw(b, m):
        for k in range(4):
            c, s = (1, 1, -1, -1)[k], (1, -1, -1, 1)[k]
            K._line(b, m, [(c * .78, s * .46), (c * .78, s * .78), (c * .46, s * .78)], .055)
        for k in range(4):
            a = TAU * k / 4
            K._line(b, m, [K.pol((0, 0), .16, a), K.pol((0, 0), .42, a)], .045)
        K._dot(b, m, (0, 0), .045)
    return at(fret(draw, .95, .015, vox=.016, edge=.0, dots=140), (.12, 0, 1.60), FWD)


def side_cells():
    return at(at(lamp_cells(), (0, 0, 0), (0, 0, 180)), (.35, .42, .10), scale=.80)


def side_case():
    v = slab(((-.7, 1.4), (0, .3), (-.45, .65), .05))
    return join([at(at(street_lamp(), (0, 0, 0), (0, 0, 180)), (.35, .42, .10), scale=.80), v.mesh()])


def beam_fork():
    """Under: the doorway off the vault, sawn in half. It is still plugged in."""
    v = Mud((-.05, 6.4), (-.75, .75), (-2.25, .05), .032)
    v.add(v.box((.1, 3.0), (-.38, .38), (-.45, 0), .05)).add(v.box((.3, 2.2), (-.58, .58), (-1.85, -.3), .10), .03)
    for z in (-.72, -1.50):
        v.add(v.hull([(x, y, q) for x, h in ((2.0, .22), (5.6, .12)) for y in (-.16, .16) for q in (z - h, z + h)]), .04).add(v.box((5.2, 5.75), (-.26, .26), (z - .22, z + .22), .06), .03)
    for k in range(4):
        for s in (1, -1):
            v.cut(v.box((.62 + .30 * k, .78 + .30 * k), sorted((s * .5, s * 9)), (-1.5, -.8), .03), .02)
    return v.mesh()


def fork_beams():
    return join([tube([(x, 0, -.86), (x, 0, -1.36)], .040, 10) for x in L(2.7, 5.4, 7)])


def blade_mag():
    """Magazine: a drawer out of the server. Somebody's mail is on it."""
    v = Mud((-1.35, 1.35), (-1.0, 1.0), (-4.2, .1), .032)
    v.add(v.box((-1.08, 1.08), (-.70, .70), (-4.0, 0), .06)).cut(v.box((-.84, .84), (-.46, .46), (-.6, 9), .03), .02)
    v.add(v.box((-1.20, 1.20), (-.82, .82), (-4.08, -3.62), .06), .02).add(v.box((-1.20, 1.20), (-.82, .82), (-1.0, -.72), .05), .02)
    for k in range(6):
        z = -1.42 - .36 * k
        for s in (1, -1):
            v.cut(v.box((-.82, .30), sorted((s * .62, s * 9)), (z - .10, z + .10), .03), .02)
    for s in (1, -1):
        v.cut(v.box((.52, .84), sorted((s * .64, s * 9)), (-3.36, -1.28), .03), .02)
    return v.mesh()


def mag_leds():
    return join([slab(((.58, .78), sorted((s * .60, s * .70)), (z - .05, z + .05), .01), vox=.02).mesh() for s in (1, -1) for z in L(-3.2, -1.44, 8)])


def _tiny(p):
    return at(p, (.05, 0, -2.45), (0, 5, 180), scale=.50)


def tiny_vendor():
    """Exact change only."""
    return _tiny(vendor(.052))


def tiny_gold():
    return _tiny(vendor_gold())


def tiny_word():
    return _tiny(join([vendor_word(), vendor_mouth()]))


def tiny_lights():
    return _tiny(vendor_lights())


def tiny_chain():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.05, 0, -1.36)], .26, .035)])


SHEET = dict(vendor=(vendor, 'corp_dark', 0), cabinet=(cabinet, 'corp_dark', 0), server=(server, 'corp_dark', 0), container=(container, 'box_rib', 0), cartons=(cartons, 'carton_brown', 0), vault_door=(vault_door, 'corp_dark', 0),
             push_box=(push_box, 'corp_grey', 0), lift_sign=(lift_sign, 'screen_black', 0), street_lamp=(street_lamp, 'corp_grey', 0), beam_gate=(beam_gate, 'corp_grey', 0), tower=(tower, 'tower_glass', 0))
WITH = dict(vendor=[('vendor_gold', vendor_gold, 'gold_leaf'), ('vendor_word', vendor_word, 'corp_white'), ('vendor_lights', vendor_lights, 'beam_cyan'), ('vendor_mouth', vendor_mouth, 'corp_dark')], cabinet=[('cabinet_screen', cabinet_screen, 'screen_black'), ('cabinet_wave', cabinet_wave, 'alarm_red'), ('cabinet_ship', cabinet_ship, 'beam_cyan'), ('cabinet_keys', cabinet_keys, 'lane_amber'), ('cabinet_sign', cabinet_sign, 'panel_amber')],
            server=[('server_racks', server_racks, 'corp_grey'), ('server_leds', server_leds, 'beam_cyan')], container=[('container_bars', container_bars, 'lane_amber'), ('container_word', container_word, 'lane_amber')], cartons=[('carton_tape', carton_tape, 'site_canvas')], vault_door=[('vault_grips', vault_grips, 'gold_leaf'), ('vault_lamps', vault_lamps, 'panel_amber')],
            push_box=[('push_lit', push_lit, 'panel_amber'), ('push_word', push_word, 'corp_dark'), ('push_pipe', push_pipe, 'corp_dark')], lift_sign=[('sign_people', sign_people, 'panel_amber'), ('sign_frame', sign_frame, 'corp_grey')], street_lamp=[('lamp_cells', lamp_cells, 'panel_amber')], beam_gate=[('gate_beams', gate_beams, 'beam_cyan')],
            tower=[('tower_cap', tower_cap, 'corp_dark'), ('tower_word', tower_word, 'alarm_red')])

# what this level puts on a gun. It has no guns and no shots of its own, so nothing here fires
ATTACH = dict(
    LiftBrake=dict(tag='Company Issue', place='muzzle', size=2, does=dict(hurt=1.1, kick=.8, long=4.0), parts=[('box', lift_brake, 'corp_grey', 0.0), ('line', brake_line, 'panel_amber', 0.0)]),
    HoloSight=dict(tag='Floating Mark', place='top', size=2, does=dict(sight=(.12, 0, 1.60)), parts=[('frame', holo_sight, 'corp_dark', 0.0), ('mark', holo_mark, 'panel_amber', 0.0)]),
    StairLamp=dict(tag='Emergency Stairs', place='side', size=2, does=dict(light=1), parts=[('case', side_case, 'corp_grey', 0.0), ('cells', side_cells, 'panel_amber', 0.0)]),
    BeamFork=dict(tag='Vault Beams', place='under', size=3, does=dict(blade=95), parts=[('fork', beam_fork, 'corp_dark', 0.0), ('beams', fork_beams, 'beam_cyan', 0.0)]),
    ServerMag=dict(tag='Rack Drawer', place='magazine', size=2, does=dict(more=35), parts=[('drawer', blade_mag, 'corp_grey', 0.0), ('lights', mag_leds, 'beam_cyan', 0.0)]),
    TinyVendor=dict(tag='Exact Change Only', place='charm', size=1, does={}, parts=[('case', tiny_vendor, 'corp_dark', 0.0), ('gold', tiny_gold, 'gold_leaf', 0.0), ('word', tiny_word, 'corp_white', 0.0), ('lights', tiny_lights, 'beam_cyan', 0.0), ('chain', tiny_chain, 'corp_grey', 0.0)]))
