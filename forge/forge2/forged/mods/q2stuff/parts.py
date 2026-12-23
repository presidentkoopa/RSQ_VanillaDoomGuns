"""Q2Stuff L.D.'s own fittings: Strogg issue: boxes with corners cut off, a lid that never fits, and what is behind it. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, turned
from ..knack import C3, ball, balls, bush, coil, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


def ngon(n, r, z0, z1, turn=0.0, sq=1.0, c=(0, 0)):
    """Corners of a prism standing up."""
    return [(c[0] + r * math.cos(TAU * (k + turn) / n), c[1] + sq * r * math.sin(TAU * (k + turn) / n), z) for k in range(n) for z in (z0, z1)]


def cut_box(x, y, z0, z1, c):
    """A box with its four upright corners off."""
    return [(p, q, z) for z in (z0, z1) for p, q in ((-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c))]


# ================================================================ boxes
def _sh(r0=.16, tall=.4, n=14):
    return [(0, 0), (0, r0), (tall * .55, r0), (tall * .75, r0 * .62), (tall, r0 * .1)]


def bullet_box(vox=.034):
    """Ammo/Bullets: a hundred, points up (bullet_tips)."""
    v = Mud((-1.65, 1.65), (-1.15, 1.15), (-1.6, 1.45), vox)
    v.add(v.box((-1.45, 1.45), (-.92, .92), (-1.42, 1.20), .05))
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.36, s * 1.56)), (-1.02, 1.02), (-1.5, 1.28), .06), .03)
    v.add(v.box((-1.5, 1.5), (-1.02, 1.02), (.98, 1.28), .06), .03).add(v.box((-1.5, 1.5), (-1.02, 1.02), (-1.5, -1.22), .06), .03)
    v.cut(v.box((-1.30, 1.30), (-.80, .80), (.95, 9), .05), .02)
    for s in (1, -1):
        v.cut(v.hull([(x, s * y, z) for y in (.80, 1.4) for x, z in ((-.50, .52), (-.36, .70), (.36, .70), (.50, .52), (.32, .34), (-.32, .34))]), .04)
    for x in (-1.02, 1.02):
        for z in (-.98, .60):
            v.add(v.egg((x, -.93, z), (.075, .06, .075)))
    v.cut(v.box((-.9, .9), (-9, -.88), (-.62, -.54), .01)).cut(v.box((-.9, .9), (-9, -.88), (-.44, -.36), .01))
    return v.mesh()


def bullet_tips():
    out = []
    for j in range(5):
        for i in range(8 - j % 2):
            out.append(turned([(0, 0), (0, .145), (.18, .145), (.30, .095), (.42, .012)], (-1.12 + .32 * i + (j % 2) * .16, -.60 + .30 * j, .90), 'z', 14))
    return join(out)


def cell_pack(vox=.034):
    """Ammo/Cells: three sides of glass and a handle cut in the lid. Do not drop it (cell_glass)."""
    v = Mud((-1.65, 1.65), (-1.5, 1.45), (-1.75, 1.7), vox)
    T = [(1.42, .82), (.92, 1.18), (-.92, 1.18), (-1.42, .82), (-.26, -1.22), (.26, -1.22)]
    for z0, z1 in ((-1.6, -1.18), (1.10, 1.5)):
        v.add(v.hull([(x, y, z) for x, y in T for z in (z0, z1)]))
    v.add(v.hull([(x * .80, y * .80 + .05, z) for x, y in T for z in (-1.4, 1.3)]))
    for a, b in zip(T, T[1:] + T[:1]):
        a, b = np.array(a), np.array(b)
        if np.hypot(*(b - a)) < .8:
            m = (a + b) / 2
            v.add(v.hull([(p[0] * k, p[1] * k, z) for p in (a, b) for k in (.78, 1.0) for z in (-1.5, 1.4)]))
        else:
            m = (a + b) / 2
            t = (b - a) / np.hypot(*(b - a)) * .10
            v.add(v.hull([(p[0] * k, p[1] * k, z) for p in (m - t, m + t) for k in (.7, .985) for z in (-1.5, 1.4)]))
    v.cut(v.egg((0, .15, 1.62), (.78, .44, .34)), .04).add(v.hull([(x, y, z) for x in (-.15, .15) for y in (-.35, .65) for z in (1.1, 1.46)]), .03)
    for z in L(-1.05, .95, 6):
        for a, b in ((T[3], T[4]), (T[5], T[0])):
            m = (np.array(a) + b) / 2
            v.add(v.egg((*(m * 1.0), z), (.06, .06, .06)))
    return v.mesh()


def cell_glass():
    v = Mud((-1.6, 1.6), (-1.5, 1.4), (-1.4, 1.35), .034)
    T = [(1.42, .82), (.92, 1.18), (-.92, 1.18), (-1.42, .82), (-.26, -1.22), (.26, -1.22)]
    v.add(v.hull([(x * .905, y * .905, z) for x, y in T for z in (-1.25, 1.18)]))
    return v.mesh()


def rocket_pack(vox=.034):
    """Ammo/Rockets: six to a frame, strapped, and a lid (rocket_six, rocket_straps)."""
    v = Mud((-1.35, 1.35), (-1.35, 1.35), (-1.8, 1.8), vox)
    for z0, z1, r in ((-1.65, -1.30, 1.22), (1.22, 1.65, 1.22)):
        v.add(v.hull(ngon(6, r, z0, z1, .5)))
    v.add(v.hull(ngon(6, .55, -1.5, 1.4, .5)))
    for k in range(6):
        a = TAU * (k + .5) / 6
        v.add(v.worm([(1.06 * math.cos(a), 1.06 * math.sin(a), -1.5), (1.06 * math.cos(a), 1.06 * math.sin(a), 1.4)], .115), .03)
    v.cut(v.box((-.55, .55), (-.13, .13), (1.42, 9), .05), .03)
    for s in (1, -1):
        v.cut(v.egg((s * .80, 0, 1.66), (.15, .15, .10)), .02)
    return v.mesh()


def rocket_six():
    out = []
    for k in range(6):
        a = TAU * k / 6
        out.append(turned([(-1.32, 0), (-1.32, .30), (-1.0, .34), (.62, .34), (.82, .30), (1.12, .15), (1.20, .05), (1.21, 0)], (.78 * math.cos(a), .78 * math.sin(a), 0), 'z', 20))
    return join(out)


def rocket_straps():
    v = Mud((-1.35, 1.35), (-1.35, 1.35), (-1.1, 1.0), .032)
    for z in (-.78, .02, .74):
        v.add(v.hull(ngon(6, 1.24, z - .10, z + .10, .5)), 0)
    v.cut(v.hull(ngon(6, 1.10, -9, 9, .5)))
    return v.mesh()


def shell_tray(vox=.036):
    """Ammo/Shells: open, full, and warm (shell_heads)."""
    v = Mud((-1.9, 1.9), (-1.25, 1.25), (-1.3, 1.0), vox)
    v.add(v.hull(cut_box(1.7, 1.05, -1.0, .80, .16))).add(v.hull(cut_box(1.8, 1.14, .48, .82, .18))).add(v.hull(cut_box(1.8, 1.14, -1.12, -.80, .18)))
    v.cut(v.box((-1.52, 1.52), (-.88, .88), (.35, 9), .05), .02).cut(v.box((-.86, .86), (-9, -.70), (-.52, .30), .06), .03)
    for s in (1, -1):
        for z in (-.6, .2):
            v.add(v.egg((s * 1.28, -1.04, z), (.085, .06, .085)))
        v.cut(v.box(sorted((s * 1.55, s * 9)), (-.42, .42), (-.2, .12), .06), .03)
    return v.mesh()


def shell_heads():
    out = [turned([(0, 0), (0, .22), (.52, .22), (.58, .19), (.58, .10), (.54, .08), (.54, 0)], (-1.26 + .505 * i, -.62 + .415 * j, .34), 'z', 18) for i in range(6) for j in range(4)]
    out += [turned([(-.46, 0), (-.46, .15), (.24, .15), (.24, 0)], (-.60 + .40 * k, -.84, 0), 'z', 16) for k in range(4)]
    return join(out)


def slug_box(vox=.034):
    """Ammo/Slugs: two trays, one on the other, windows down the side (slug_rods)."""
    v = Mud((-1.65, 1.65), (-1.3, 1.3), (-1.55, 1.45), vox)
    for z in (-.72, .68):
        v.add(v.hull(cut_box(1.42, 1.08, z - .60, z + .60, .22))).add(v.hull(cut_box(1.50, 1.16, z + .40, z + .62, .24))).add(v.hull(cut_box(1.50, 1.16, z - .62, z - .44, .24)))
        for s in (1, -1):
            v.cut(v.hull([(x, s * y, z + q) for y in (.86, 9) for x, q in ((-.98, -.12), (-.82, -.30), (.82, -.30), (.98, -.12), (.98, .10), (.82, .26), (-.82, .26), (-.98, .10))]), .03)
    v.cut(v.box((-1.22, 1.22), (-.88, .88), (1.02, 9), .05), .02)
    return v.mesh()


def slug_rods():
    P = [(0, 0), (0, .17), (.30, .17), (.36, .11), (.50, .10), (.52, 0)]
    return join([turned(P, (-.98 + .39 * i + (j % 2) * .195, -.62 + .41 * j, .92), 'z', 16) for j in range(4) for i in range(6 - j % 2)] + [turned([(-.34, 0), (-.34, .15), (.30, .15), (.30, 0)], (-.68 + .34 * k, -.92, z), 'z', 14) for z in (-.72, .66) for k in range(5)])


# ================================================================ things that go off
def field_grenade(vox=.032):
    """Ammo/Grenades: heavier than it looks (grenade_cap)."""
    v = Mud((-1.65, 1.65), (-1.65, 1.65), (-1.6, 1.6), vox)
    v.add(v.egg((0, 0, 0), (1.42, 1.42, 1.38)))
    for a in L(0, TAU, 9)[:-1]:
        v.cut(v.worm([(1.44 * math.cos(a), 1.44 * math.sin(a), -.30), (1.44 * math.cos(a + .30), 1.44 * math.sin(a + .30), -.30), (1.38 * math.cos(a + .38), 1.38 * math.sin(a + .38), -.52), (1.38 * math.cos(a + TAU / 8), 1.38 * math.sin(a + TAU / 8), -.52)], .11), .03)
    v.cut(v.hoop((0, 0, .72), 1.22, .11, 'z'), .03)
    v.cut(v.lathe([(1.02, 1.0), (9, 1.0)]), .02)
    for a in L(0, TAU, 5)[:-1] + .4:
        v.cut(v.egg((1.40 * math.cos(a), 1.40 * math.sin(a), .22), (.10, .10, .10)), .02)
    return v.mesh()


def grenade_cap():
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (.7, 1.75), .028)
    v.add(v.hull(ngon(6, .98, .85, 1.22) + ngon(6, .72, 1.3, 1.46))).cut(v.lathe([(1.30, .44), (9, .50)]), .03).add(v.lathe([(1.0, .30), (1.40, .30), (1.46, .22)]), .02)
    v.cut(v.box((-.22, .22), (-.05, .05), (1.38, 9)))
    return v.mesh()


def pop_grenade(vox=.030):
    """HandGrenade/Grenade: a quarter turn, and it opens. Then you count (pop_heart, pop_ring)."""
    v = Mud((-1.5, 1.5), (-1.5, 1.5), (-1.5, 1.65), vox)
    v.add(v.meet(v.egg((0, 0, .32), (1.22, 1.22, 1.18)), v.Z - .42)).add(v.lathe([(1.40, .30), (1.55, .26)]), .04)
    v.add(v.meet(v.egg((0, 0, -.18), (1.16, 1.16, 1.12)), -.36 - v.Z)).add(v.lathe([(-1.42, .5), (-1.2, .6)]), .04)
    for a in L(0, TAU, 7)[:-1]:
        c, s = math.cos(a), math.sin(a)
        v.cut(v.worm([(1.30 * c, 1.30 * s, .50), (1.06 * c, 1.06 * s, 1.02), (.55 * c, .55 * s, 1.52)], .075), .02)
        v.add(v.worm([(.80 * c, .80 * s, -.5), (.80 * c, .80 * s, .55)], .095))
    return v.mesh()


def pop_heart():
    v = Mud((-1, 1), (-1, 1), (-.6, .65), .028)
    v.add(v.hull(ngon(8, .68, -.5, .52)))
    for z in (-.18, .08, .34):
        v.cut(v.hoop((0, 0, z), .68, .055, 'z'), .01)
    return v.mesh()


def pop_ring():
    v = Mud((-1.55, 1.55), (-1.55, 1.55), (-.55, -.05), .030)
    v.add(v.hull(ngon(6, 1.44, -.34, -.22))).cut(v.lathe([(-9, .74), (9, .74)]))
    return v.mesh()


def blast_drum(vox=.038):
    """Misc/Barrel: the lid says what is in it, in a language you do not want to learn (drum_window, drum_lid)."""
    v = Mud((-1.55, 1.55), (-1.55, 1.55), (-2.1, 2.05), vox)
    v.add(v.hull(ngon(8, 1.24, -1.95, -.62, .5))).add(v.hull(ngon(8, 1.36, -.70, 1.52, .5))).add(v.hull(ngon(8, 1.24, 1.45, 1.75, .5)))
    n = 26
    for k in range(n):
        a, b = TAU * k / n, TAU * (k + 1.25) / n
        v.add(v.worm([(1.24 * math.cos(a), 1.24 * math.sin(a), -.78), (1.27 * math.cos(b), 1.27 * math.sin(b), -.58)], .10), .02)
    for k in range(8):
        a = TAU * k / 8
        c, s = math.cos(a), math.sin(a)
        v.cut(v.worm([(1.31 * c, 1.31 * s, -.35), (1.31 * c, 1.31 * s, 1.30)], .045), .02)
        for z in (-.22, 1.24):
            v.add(v.egg((1.29 * math.cos(a + .2), 1.29 * math.sin(a + .2), z), (.075, .075, .075)))
    v.add(v.box((-.38, .38), (-1.46, -1.0), (.55, 1.72), .07), .03).cut(v.box((-.22, .22), (-9, -1.36), (.72, 1.42), .04), .02)
    v.cut(v.hull([(x, y, z) for y in (-9, -1.0) for x, z in ((-.30, -1.9), (-.22, -1.42), (.22, -1.42), (.30, -1.9))]), .03)
    return v.mesh()


def drum_window():
    return _slab((-.19, .19), (-1.42, -1.1), (.75, 1.39))


def _slab(x, y, z, r=.03, vox=.024):
    v = Mud((x[0] - .1, x[1] + .1), (y[0] - .1, y[1] + .1), (z[0] - .1, z[1] + .1), vox)
    return v.add(v.box(x, y, z, r)).mesh()


def drum_lid():
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (1.6, 2.1), .032)
    v.add(v.hull(ngon(8, 1.16, 1.66, 1.84, .5)))
    for k in range(4):
        a = TAU * (k + .5) / 4
        v.add(v.worm([(.3 * math.cos(a), .3 * math.sin(a), 1.86), (.92 * math.cos(a), .92 * math.sin(a), 1.86)], .08), .03)
    v.add(v.lathe([(1.7, .34), (1.98, .30)]), .03)
    return v.mesh()


# ================================================================ things that keep you up
def stim(vox=.028):
    """Items/Health/StimPack: stand on it. That is the instruction (stim_cap, stim_lamp)."""
    v = Mud((-1.3, 1.3), (-1.3, 1.3), (-1.8, 1.3), vox)
    v.add(v.hull(ngon(8, 1.08, -1.62, -1.28, .5))).add(v.hull(ngon(8, 1.02, -1.3, -1.2, .5) + ngon(8, .52, -.52, -.46, .5)), .02).add(v.hull(ngon(8, .52, -.55, -.2, .5) + ngon(8, .84, .24, .30, .5)), .03).add(v.hull(ngon(8, .84, .28, .98, .5)), .02)
    v.cut(v.box((-.36, .36), (-9, -.62), (.36, .90), .05), .02)
    for k in range(8):
        a = TAU * k / 8
        v.cut(v.worm([(1.03 * math.cos(a), 1.03 * math.sin(a), -1.16), (.60 * math.cos(a), .60 * math.sin(a), -.62)], .05), .02)
    return v.mesh()


def stim_cap():
    v = Mud((-1.1, 1.1), (-1.1, 1.1), (.8, 1.75), .028)
    v.add(v.hull(ngon(8, .92, .94, 1.30, .5) + ngon(8, .76, 1.40, 1.54, .5))).cut(v.hoop((0, 0, 1.18), .90, .05, 'z'), .02)
    return v.mesh()


def stim_lamp():
    return _slab((-.31, .31), (-.74, -.5), (.41, .85), .04)


def med_case(vox=.036):
    """Items/Health: camouflage outside, and the good stuff in the lid (case_needles, case_glass, case_clips)."""
    v = Mud((-2.0, 2.0), (-1.7, 1.55), (-1.25, 1.2), vox)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.75, -1.35, -1.05), (1.75, 1.3, -1.05), (1.35, -.98, .85), (1.35, .95, .85))]))
    v.cut(v.box((-1.14, 1.14), (-.78, .74), (.52, 9), .06), .03)
    P = lambda s: v.hull([(s * x, y, z) for x, y, z in ((1.82, -1.42, -1.1), (1.82, -1.05, -1.1), (1.42, -1.42, -1.1), (1.42, -1.04, .92), (1.42, -.70, .92), (1.06, -1.04, .92))])
    v.add(P(1), .02).add(P(-1), .02)
    v.cut(v.box((-.52, .52), (-9, -1.02), (-.70, -.58), .02))
    return v.mesh()


def case_needles():
    out = []
    for y in (-.38, .06):
        out.append(turned([(-.95, 0), (-.93, .02), (-.55, .03), (-.52, .12), (.52, .13), (.54, .06), (.82, .06), (.82, .17), (.90, .17), (.90, 0)], (0, y, .70), 'x', 14))
    return join(out + [_slab((-.95, .95), (.36, .60), (.52, .70))])


def case_glass():
    return join([turned([(x - .07, 0), (x - .07, .155), (x + .07, .155), (x + .07, 0)], (0, y, .70), 'x', 16) for y, n in ((-.38, 5), (.06, 2)) for x in (-.40 + .20 * np.arange(n))])


def case_clips():
    v = Mud((-2.0, 2.0), (-1.75, 1.6), (.5, 1.1), .034)
    for x, y in ((-.7, -1.02), (.7, -1.02), (-.7, .98), (.7, .98)):
        v.add(v.box((x - .24, x + .24), (y - .10, y + .10), (.62, .98), .04))
    return v.mesh()


def breather(vox=.034):
    """Items/Rebreather: two pipes and a jaw of rubber. It fits a face that was a different shape (breather_hose, breather_eye)."""
    v = Mud((-1.55, 1.55), (-1.35, 1.0), (-1.5, 1.7), vox)
    v.add(v.egg((0, .10, .50), (1.12, .92, 1.05))).cut(v.box((-9, 9), (.45, 9), (-9, 9)), .03).cut(v.egg((0, .5, .45), (.92, 1.0, .86)), .02)
    v.add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.62, -.90, -.05), (.50, -1.10, -.45), (.58, -.55, -.92), (.80, .1, -.05), (.62, .1, -.82))]), .08)
    v.cut(v.eggs((.43, -.80, .62), (.33, .5, .27), turn=-10), .03)
    for s in (1, -1):
        v.add(v.hoop((s * .43, -.72, .62), .36, .075, 'y'), .03)
        v.add(v.hull([(s * .62 + p, q, z) for p in (-.22, .22) for q in (-1.02, -.4) for z in (-.98, -.5)]), .04)
    for k in range(4):
        v.cut(v.box((-.30, .30), (-9, -.92), (-.34 - .13 * k, -.28 - .13 * k), .01))
    v.add(v.worm(C3((0, -.86, .78), (0, -.72, 1.2), (0, -.2, 1.58), (0, .4, 1.6)), .13), .05)
    return v.mesh()


def breather_hose():
    out = []
    for s in (1, -1):
        P = C3((s * .62, -.80, -.86), (s * .85, -1.0, -1.22), (s * 1.30, -.6, -1.30), (s * 1.42, .2, -1.0), (s * 1.38, .85, -.70))
        out += [tube(P, .15, 12)] + [at(turned([(-.05, 0), (-.05, .24), (.05, .24), (.05, 0)], (0, 0, 0), 'x', 14), P[i], (0, -math.degrees(math.asin(np.clip(d[2], -1, 1))), math.degrees(math.atan2(d[1], d[0])))) for i in range(3, len(P) - 2, 3) for d in [(P[i + 1] - P[i - 1]) / np.linalg.norm(P[i + 1] - P[i - 1])]]
    return join(out)


def breather_eye():
    v = Mud((-.9, .9), (-1.2, -.2), (.2, 1.05), .026)
    v.add(v.eggs((.43, -.55, .62), (.32, .28, .28)))
    return v.mesh()


# ================================================================ things that open doors, and what they cut off
def data_key(vox=.030):
    """Items/Keys: half radio, half circuit, and the plug end is bare (key_glass, key_plug, key_knob)."""
    v = Mud((-1.55, 1.55), (-.55, .55), (-2.0, 1.95), vox)
    v.add(v.hull([(x, y, z) for y in (-.26, .26) for x, z in ((-1.08, .10), (1.08, .10), (1.08, 1.78), (-1.08, 1.78))]))
    for s in (1, -1):
        v.add(v.hull([(s * x, y, z) for y in (-.36, .36) for x, z in ((1.02, .22), (1.36, .48), (1.36, 1.42), (1.02, 1.72))]), .02)
        for z in (.55, .85, 1.15):
            v.cut(v.box(sorted((s * 1.28, s * 9)), (-9, 9), (z, z + .10), .01))
    v.cut(v.box((-.86, .86), (-9, -.17), (1.12, 1.60), .04), .02).cut(v.box((-.90, .90), (-9, -.19), (.26, .94), .06), .02)
    v.add(v.box((-.70, .70), (-.17, .17), (-1.25, .2), .03)).cut(v.box((-.54, .54), (-9, -.09), (-1.05, -.10), .03), .02)
    for x in (-.52, .52):
        v.add(v.box((x - .12, x + .12), (-.34, 0), (.36, .60), .03), .02)
    return v.mesh()


def key_glass():
    out = [_slab((-.80, .80), (-.20, -.12), (1.17, 1.55), .02)]
    rng = np.random.default_rng(2)
    for x, z, w, h in ((-.36, -.32, .13, .13), (.02, -.28, .16, .09), (.36, -.34, .10, .16), (-.30, -.66, .18, .08), (.10, -.62, .10, .14), (.38, -.72, .09, .10), (-.05, -.90, .30, .05)):
        out.append(_slab((x - w, x + w), (-.17, -.06), (z - h, z + h), .02))
    return join(out)


def key_plug():
    v = Mud((-.95, .95), (-.3, .3), (-1.95, -1.05), .026)
    v.add(v.box((-.80, .80), (-.12, .12), (-1.82, -1.18), .03))
    for x in L(-.66, .66, 7):
        v.add(v.box((x - .065, x + .065), (-.17, .17), (-1.78, -1.36), .02))
    return v.mesh()


def key_knob():
    return join([turned([(-.44, 0), (-.42, .12), (-.34, .23), (-.24, .27), (-.10, .27), (-.10, 0)], (0, 0, .60), 'y', 24)])


def field_pack(vox=.038):
    """Items/Enviro: the air you came with (pack_hoses, pack_plate)."""
    v = Mud((-1.55, 1.55), (-.85, .95), (-2.0, 1.75), vox)
    T = [(-.95, 1.45), (.95, 1.45), (1.25, 1.0), (1.05, -1.35), (.60, -1.75), (-.60, -1.75), (-1.05, -1.35), (-1.25, 1.0)]
    v.add(v.hull([(x, y, z) for y in (-.35, .55) for x, z in T])).cut(v.hull([(x * .82, y, z * .82 - .05) for y in (-9, -.18) for x, z in T]), .04)
    for k in range(4):
        z = .72 - .56 * k
        for s in (1, -1):
            v.add(v.box(sorted((s * .92, s * 1.30)), (-.42, .3), (z - .16, z + .16), .05), .03)
    v.add(v.box((-.5, .5), (-.3, .3), (1.35, 1.66), .06), .03)
    return v.mesh()


def pack_plate():
    v = Mud((-1.0, 1.0), (-.65, .1), (-1.4, 1.1), .030)
    v.add(v.hull([(x, y, z) for y in (-.40, 0) for x, z in ((-.60, .92), (.60, .92), (.78, .5), (.66, -.9), (.34, -1.24), (-.34, -1.24), (-.66, -.9), (-.78, .5))]))
    v.add(v.hoop((0, -.42, .18), .40, .08, 'y'), .03).cut(v.rody(0, .18, .30, -9, -.30), .02).add(v.box((-.055, .055), (-.40, -.2), (.18, .42), .01)).add(v.rody(0, .18, .09, -.42, -.2), .01)
    for k in range(3):
        v.cut(v.box((-.36, .36), (-9, -.33), (-.55 - .19 * k, -.46 - .19 * k), .02), .01)
    return v.mesh()


def pack_hoses():
    out = []
    for s in (1, -1):
        P = C3((s * .34, -.05, 1.60), (s * .52, -.15, 1.98), (s * 1.10, -.25, 1.85), (s * 1.42, -.30, 1.15), (s * 1.44, -.30, .2), (s * 1.18, -.25, -.45))
        out += [tube(P, .13, 12)] + [ball(tuple(p), .19, 10) for p in P[2:-1:3]]
    return join(out)


def tank_arm(vox=.038):
    """Tank/Blaster: where the hand was (arm_vent, arm_bore, arm_meat)."""
    v = Mud((-2.2, 2.2), (-1.15, 1.1), (-1.1, 1.15), vox)
    H = lambda x0, x1, r0, r1: v.hull([(x, r * math.cos(TAU * (k + .5) / 6) * .92, r * math.sin(TAU * (k + .5) / 6)) for x, r in ((x0, r0), (x1, r1)) for k in range(6)])
    v.add(H(-2.0, .45, 1.0, 1.0)).add(H(.40, 1.0, 1.0, .62)).add(H(-2.05, -1.55, .94, 1.06))
    v.cut(v.rodx(0, 0, .58, -9, -.6), .03).add(v.box((-1.55, .1), (-.40, .40), (.72, 1.04), .06), .03)
    v.cut(v.hull([(x, y, z) for y in (-9, -.72) for x, z in ((-1.18, -.36), (.10, -.36), (.26, -.18), (.26, .40), (-1.02, .40), (-1.18, .22))]), .03)
    for k in range(3):
        v.cut(v.box((-1.2 + .42 * k, -1.0 + .42 * k), (-.24, .24), (.94, 9), .02), .01)
    for x in (.62, 1.0):
        v.add(v.hoop((x, 0, 0), .74 - .12 * (x - .62) / .38, .09, 'x'), .03)
    return v.mesh()


def arm_vent():
    return join([_slab((-1.06 + .31 * k, -.88 + .31 * k), (-.80, -.55), (-.28, .32), .03) for k in range(4)])


def arm_bore():
    return bush([(-2.02, .40), (-2.02, .60), (-1.9, .62), (-.55, .62), (-.55, 0.02), (-.62, .02), (-.70, .40)], 'x', n=40)


def arm_meat():
    """What is left at the other end: hoses, pulled out."""
    out = []
    for k, (a, l) in enumerate(((.2, 1.95), (1.3, 1.75), (2.3, 2.12), (3.4, 1.70), (4.4, 2.0), (5.4, 1.85))):
        c, q = math.cos(a), math.sin(a)
        P = C3((.75, .26 * c, .26 * q), (1.25, .34 * c, .34 * q), (l - .15, .55 * c, .55 * q - .10), (l, .72 * c, .72 * q - .24))
        r = .13 if k % 2 else .10
        out += [tube(P, r, 12)] + [ball(tuple(p), r * 1.3, 10) for p in P[3:-1:3]]
    return join(out)


def six_tubes(vox=.034):
    """Chaingun: eight of them, two clamps (tube_clamps)."""
    out = [bush([(-2.0, .16), (-2.0, .27), (1.9, .27), (1.9, .16)], 'x', (0, .62 * math.cos(TAU * k / 8), .62 * math.sin(TAU * k / 8)), 22) for k in range(8)]
    return join(out + [turned([(-1.7, 0), (-1.7, .30), (1.95, .30), (1.95, 0)], (0, 0, 0), 'x', 24)])


def tube_clamps():
    v = Mud((-2.2, 2.3), (-1.25, 1.25), (-1.25, 1.35), .034)
    O = lambda x0, x1, r: v.hull([(x, r * math.cos(TAU * (k + .5) / 8), r * math.sin(TAU * (k + .5) / 8)) for x in (x0, x1) for k in range(8)])
    v.add(O(-1.45, -1.05, 1.06)).add(O(.05, .45, 1.06)).add(O(1.55, 2.12, 1.12))
    for x in (-1.25, .25):
        v.add(v.box((x - .16, x + .16), (-.26, .26), (.9, 1.24), .05), .03)
    for k in range(8):
        v.cut(v.rodx(.62 * math.cos(TAU * k / 8), .62 * math.sin(TAU * k / 8), .245, -9, 9))
    return v.mesh()


# ================================================================ on a gun
def strogg_brake(vox=.030):
    """Muzzle: the thing they screw on when they want you not to hear it."""
    v = Mud((-.05, 4.35), (-1.0, 1.0), (-1.1, 1.05), vox)
    H = lambda x0, x1, r: v.hull([(x, r * .86 * y, r * z) for x in (x0, x1) for y, z in ((-1, -.45), (-.55, -1), (.55, -1), (1, -.45), (1, .55), (.55, 1), (-.55, 1), (-1, .55))])
    v.add(H(.1, 1.35, .84)).add(H(1.55, 4.0, .92)).add(H(1.2, 1.7, .74)).add(H(3.9, 4.2, .80))
    for s in (1, -1):
        for k in range(3):
            v.cut(v.hull([(1.95 + .60 * k + x, s * y, z) for y in (.66, 9) for x, z in ((0, -.42), (.22, -.42), (.52, .42), (.30, .42))]), .02)
    v.cut(v.rodx(0, 0, .50, -9, 9), .02)
    for x in (.45, .80):
        v.cut(v.box((x, x + .10), (-9, 9), (.70, 9), .01), .01)
    return v.mesh()


def brake_heat():
    return bush([(1.8, .52), (1.8, .60), (3.75, .60), (3.75, .52)], n=32)


def strogg_sight(vox=.028):
    """Top: g_machinegun's. A hood, a post, two arms you fold up."""
    v = Mud((-1.95, 1.9), (-.85, .85), (-.05, 2.0), vox)
    v.add(v.hull([(x, y, z) for y in (-.50, .50) for x, z in ((-1.75, 0), (1.7, 0), (1.55, .42), (-1.5, .42))]))
    for x0, x1, t in ((-1.45, -1.05, 1.86), (.85, 1.30, 1.78)):
        v.add(v.hull([(x + q, y, z) for x in (x0, x1) for y, z, q in ((-.64, .35, 0), (.64, .35, 0), (-.64, t - .3, .12), (.64, t - .3, .12), (-.40, t, .12), (.40, t, .12))]), .03)
        v.cut(v.hull([(x, y, z) for x in (x0 - .5, x1 + .5) for y, z in ((-.46, .62), (.46, .62), (.46, t - .38), (.30, t - .18), (-.30, t - .18), (-.46, t - .38))]), .02)
    v.add(v.box((1.0, 1.16), (-.06, .06), (.5, 1.16), .02), .02)
    for k in range(4):
        v.cut(v.box((-.75 + .36 * k, -.57 + .36 * k), (-9, 9), (.32, 9), .01), .02)
    for s in (1, -1):
        v.add(v.rody(-1.25, .24, .18, *sorted((s * .45, s * .66))), .02)
    return v.mesh()


def sight_dots():
    return join([ball((1.02, 0, 1.18), .085, 14)] + [ball((-1.36, s * .47, 1.18), .06, 12) for s in (1, -1)])


def side_lamp(vox=.030):
    """Side: the barrel's little window, sawn out with the wall it was in."""
    v = Mud((-1.45, 1.45), (-.05, 1.05), (-.95, .95), vox)
    v.add(v.hull([(x, y, z) for x, z in ((-1.05, -.75), (1.05, -.75), (1.3, -.45), (1.3, .45), (1.05, .75), (-1.05, .75), (-1.3, .45), (-1.3, -.45)) for y in (0, .62)]))
    v.add(v.box((-.95, .95), (.4, .88), (-.46, .46), .08), .04).cut(v.box((-.78, .78), (.78, 9), (-.30, .30), .05), .02)
    for x in (-1.08, 1.08):
        for z in (-.36, .36):
            v.add(v.egg((x, .62, z), (.085, .07, .085)))
    return v.mesh()


def side_glass():
    return join([_slab((-.74 + .38 * k, -.42 + .38 * k), (.70, .85), (-.26, .26), .03) for k in range(4)])


def berserk_spike(vox=.034):
    """Under: off the one who runs at you. He did not need it any more."""
    v = Mud((-.1, 7.2), (-.75, .75), (-1.85, .1), vox)
    v.add(v.box((.2, 3.3), (-.40, .40), (-.40, 0), .06))
    v.add(v.hull([(x, .56 * math.cos(TAU * (k + .5) / 6), -.98 + .56 * math.sin(TAU * (k + .5) / 6)) for x in (.4, 3.0) for k in range(6)]), .04).add(v.rodx(0, -.98, .40, 2.9, 3.5), .03)
    for k in range(4):
        v.cut(v.hoop((1.0 + .42 * k, 0, -.98), .60, .07, 'x'), .02)
    v.add(v.box((.3, .8), (-.62, .62), (-1.5, -.5), .08), .04)
    return v.mesh()


def spike_steel():
    v = Mud((3.2, 7.3), (-.45, .45), (-1.5, -.45), .028)
    v.add(v.hull([(3.35, .24, -.98), (3.35, -.24, -.98), (3.35, 0, -.60), (3.35, 0, -1.36), (5.9, .13, -1.0), (5.9, -.13, -1.0), (5.9, 0, -.78), (5.9, 0, -1.22), (7.1, 0, -1.02)]))
    for k in range(3):
        v.cut(v.egg((4.0 + .55 * k, 0, -1.40), (.20, 9, .17)), .02)
    return v.mesh()


def spike_blood():
    return join([turned([(1.17 + .42 * k, 0), (1.17 + .42 * k, .50), (1.25 + .42 * k, .50), (1.25 + .42 * k, 0)], (0, 0, -.98), 'x', 24) for k in range(4)])


_MG = dict(to=(0, 0, -2.05), turn=(0, 0, 90), scale=1.0)


def _slim(p):
    v, f, b = p
    return v * np.array((.78, .62, .98), np.float32), f, b


def cell_mag():
    v = Mud((-1.0, 1.0), (-.8, .8), (-.75, .1), .032)
    v.add(v.box((-.78, .78), (-.52, .52), (-.6, 0), .06))
    return join([at(_slim(cell_pack()), **_MG), v.mesh()])


def mag_glass():
    return at(_slim(cell_glass()), **_MG)


_hang = lambda p, s=.46, z=-2.05: at(p, (.05, 0, z), (0, 6, 180), scale=s)


def tiny_stim():
    """Out of date by thirty years. Still works."""
    return _hang(stim())


def tiny_cap():
    return _hang(stim_cap())


def tiny_lamp():
    return _hang(stim_lamp())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.03, 0, -1.34)], .26, .035)])


tip = lambda fn, a=48: (lambda: at(fn(), (0, 0, 0), (a, 0, 0)))                          # shown leaning forward: the best of it is in the lid
SHEET = dict(bullet_box=(tip(bullet_box), 'case_rust', 0), cell_pack=(cell_pack, 'gun_violet', 0), rocket_pack=(rocket_pack, 'rocket_olive', 0), shell_tray=(shell_tray, 'rocket_olive', 0), slug_box=(slug_box, 'gren_red', 0), field_grenade=(field_grenade, 'rocket_olive', 0), pop_grenade=(pop_grenade, 'bfg_black', 0), blast_drum=(blast_drum, 'drum_grey', 0),
             stim=(stim, 'drum_grey', 0), med_case=(tip(med_case), 'med_grey', 0), breather=(breather, 'gun_violet', 0), data_key=(data_key, 'card_blue', 0), field_pack=(field_pack, 'hyper_ochre', 0), tank_arm=(tank_arm, 'bfg_black', 0), six_tubes=(six_tubes, 'tube_steel', 0))
WITH = dict(bullet_box=[('bullet_tips', tip(bullet_tips), 'plate_gold')], cell_pack=[('cell_glass', cell_glass, 'cell_green')], rocket_pack=[('rocket_six', rocket_six, 'tube_steel'), ('rocket_straps', rocket_straps, 'gren_red')], shell_tray=[('shell_heads', shell_heads, 'shell_fire')], slug_box=[('slug_rods', slug_rods, 'tube_steel')], field_grenade=[('grenade_cap', grenade_cap, 'hyper_ochre')],
            pop_grenade=[('pop_heart', pop_heart, 'eye_red'), ('pop_ring', pop_ring, 'gren_red')], blast_drum=[('drum_window', drum_window, 'lamp_violet'), ('drum_lid', drum_lid, 'case_rust')], stim=[('stim_cap', stim_cap, 'rocket_olive'), ('stim_lamp', stim_lamp, 'eye_red')], med_case=[('case_needles', tip(case_needles), 'tube_steel'), ('case_glass', tip(case_glass), 'vent_hot'), ('case_clips', tip(case_clips), 'gren_red')],
            breather=[('breather_hose', breather_hose, 'hose_bone'), ('breather_eye', breather_eye, 'bfg_black')], data_key=[('key_glass', key_glass, 'bore_blue'), ('key_plug', key_plug, 'plate_gold'), ('key_knob', key_knob, 'eye_red')], field_pack=[('pack_hoses', pack_hoses, 'hose_bone'), ('pack_plate', pack_plate, 'case_rust')], tank_arm=[('arm_vent', arm_vent, 'vent_hot'), ('arm_bore', arm_bore, 'tube_steel'), ('arm_meat', arm_meat, 'hose_bone')], six_tubes=[('tube_clamps', tube_clamps, 'case_rust')])

# what this mod puts on a gun. Nothing here fires
ATTACH = dict(
    StroggBrake=dict(tag='Three Cuts', place='muzzle', size=2, does=dict(hurt=.95, kick=.6, long=4.2), parts=[('box', strogg_brake, 'gun_violet', 0.0), ('heat', brake_heat, 'vent_hot', 0.0)]),
    HoodSight=dict(tag='Hood Sight', place='top', size=2, does=dict(sight=(0, 0, 1.18)), parts=[('iron', strogg_sight, 'rocket_olive', 0.0), ('dots', sight_dots, 'eye_red', 0.0)]),
    DrumLamp=dict(tag='Drum Window', place='side', size=2, does=dict(light=1), parts=[('case', side_lamp, 'drum_grey', 0.0), ('glass', side_glass, 'lamp_violet', 0.0)]),
    BerserkSpike=dict(tag='His Other Arm', place='under', size=3, does=dict(blade=110), parts=[('arm', berserk_spike, 'gren_red', 0.0), ('spike', spike_steel, 'tube_steel', 0.0), ('rings', spike_blood, 'bfg_black', 0.0)]),
    CellMag=dict(tag='Do Not Drop', place='magazine', size=3, does=dict(more=50), parts=[('frame', cell_mag, 'gun_violet', 0.0), ('glass', mag_glass, 'cell_green', 0.0)]),
    TinyStim=dict(tag='Best Before 1997', place='charm', size=1, does={}, parts=[('case', tiny_stim, 'drum_grey', 0.0), ('cap', tiny_cap, 'rocket_olive', 0.0), ('lamp', tiny_lamp, 'eye_red', 0.0), ('chain', tiny_ring, 'tube_steel', 0.0)]))
