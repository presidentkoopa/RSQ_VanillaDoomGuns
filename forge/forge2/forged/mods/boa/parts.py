"""Blade of Agony's own fittings: what lies about in its bunkers, its lagers, its tombs and on its moon. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, strap, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..knack import C3, arc, ball, balls, bush, circle, coil
from ..relief import relief

FWD = (0, 0, -90)                                                                                   # made along x: now it faces -y
pi, cos, sin = math.pi, math.cos, math.sin


def rod(v, a, b, r, e=.03):
    """A round bar from a to b with flat ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    u = (b - a) / L
    X, Y, Z = v.X - np.float32(a[0]), v.Y - np.float32(a[1]), v.Z - np.float32(a[2])
    t = X * np.float32(u[0]) + Y * np.float32(u[1]) + Z * np.float32(u[2])
    d = np.sqrt(np.maximum(X ** 2 + Y ** 2 + Z ** 2 - t ** 2, 0))
    return v.meet(np.broadcast_to(np.float32(r) - d, v.F.shape), np.broadcast_to(np.minimum(t, np.float32(L) - t), v.F.shape), e)


def aim(part, o, d):
    """A part made along x, stood at o looking along d."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    return at(part, o, (0, -math.degrees(math.asin(d[2])), math.degrees(math.atan2(d[1], d[0]))))


def rope(P, r=.13, twist=2.6, strands=3):
    """Real rope: strands laid round each other along a line."""
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(20, int(L[-1] / (r * .55)))
    s = np.linspace(0, L[-1], n)
    Q = np.c_[[np.interp(s, L, P[:, k]) for k in range(3)]].T
    T = np.gradient(Q, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], (0, 0, 1.0) if abs(T[0][2]) < .9 else (1.0, 0, 0))
    U = []
    for t in T:
        u = u - t * (u @ t)
        u /= np.linalg.norm(u)
        U.append(u)
    U = np.array(U)
    V = np.cross(T, U)
    out = []
    for k in range(strands):
        a = s / r / twist + 2 * pi * k / strands
        out.append(tube(Q + (U * np.cos(a)[:, None] + V * np.sin(a)[:, None]) * r * .52, r * .54, 8))
    return join(out)


# ================================================================ the field
MASK_CAN = np.array((-.30, -.80, -.62)) / np.linalg.norm((-.30, -.80, -.62))
_can0 = np.array((-.10, -1.10, -.70))


def gas_mask(vox=.028):
    """The face everybody wears in the second half of the war: rubber, two round windows, a can."""
    v = Clay((-1.75, 1.75), (-1.75, 1.0), (-1.85, 1.85), vox)
    v.add(v.egg((0, .30, .42), (1.22, 1.12, 1.30))), v.add(v.egg((0, -.05, -.52), (.92, .92, .98)), .25)
    v.add(v.egg((0, -.82, -.52), (.50, .50, .52)), .16)
    for s in (1, -1):                                                                                # cheeks, brow folds, window seats
        v.add(v.worm(C3((s * .16, -.92, 1.28), (s * .62, -.80, 1.36), (s * 1.06, -.42, 1.10)), .085), .06)
        v.add(rod(v, (s * .52, -.40, .62), (s * .60, -1.02, .64), .545, .05), .07)
        v.cut(rod(v, (s * .585, -.93, .635), (s * .62, -1.4, .645), .40, .02), .02)
        v.add(v.worm(C3((s * .95, -.45, -.10), (s * .80, -.72, -.62), (s * .42, -.80, -1.18)), .07), .06)
        for z in (.95, .10, -.62):
            v.add(v.box((min(s * 1.05, s * 1.36), max(s * 1.05, s * 1.36)), (-.02, .30), (z - .13, z + .13), .05), .05)
    v.add(v.worm([(0, -.93, 1.62), (0, -1.02, .95)], .06), .06)
    v.cut(np.broadcast_to(v.Y - .52, v.F.shape), .04)
    v.add(rod(v, _can0 - MASK_CAN * .3, _can0 + MASK_CAN * .10, .40, .04), .06)
    return v.mesh()


def mask_can():
    P = [(0, 0), (0, .46), (.08, .50), (.14, .50), (.20, .60), (.26, .66), (.34, .66), (.38, .62), (.46, .62), (.50, .66), (.58, .66), (.62, .62), (.70, .62), (.74, .66), (.82, .66), (.90, .60), (.92, .50), (.86, .48), (.86, 0)]
    holes = [ball((.88, .30 * cos(a), .30 * sin(a)), .055, 8) for a in np.arange(8) * pi / 4] + [ball((.88, 0, 0), .07, 8)]
    return aim(turned(P, n=60), _can0 + MASK_CAN * .02, MASK_CAN), aim(join(holes), _can0 + MASK_CAN * .02, MASK_CAN)


def mask_glass():
    g = turned([(-.05, 0), (-.05, .41), (0, .41), (.03, .33), (.05, .18), (.055, 0)], n=44)
    r = bush([(-.03, .40), (-.03, .54), (.05, .56), (.10, .50), (.08, .40)], n=52)
    return [join([aim(q, (s * .592, -.985, .638), (s * .13, -1, .03)) for s in (1, -1)]) for q in (g, r)]


def mask_straps():
    out = []
    for z in (.95, .10, -.62):
        for s in (1, -1):
            out.append(strap([(s * 1.22, .10, z), (s * 1.42, .30, z + .02), (s * 1.38, .62, z + .05), (s * 1.02, .86, z + .10)], .22, .06, (0, 0, 1), False)[0])
    return join(out)


def lantern_frame(vox=None):
    """A storm lantern: tank, burner, two pipes up its sides, a hood, a wire round the glass, a bail."""
    tank = turned([(-1.80, 0), (-1.80, .86), (-1.72, .95), (-1.60, .97), (-1.22, .92), (-1.08, .78), (-1.00, .50), (-.98, .30), (-.86, .30), (-.84, .46), (-.74, .50), (-.68, .44), (-.68, 0)], axis='z', n=64)
    hood = turned([(.72, 0), (.72, .46), (.78, .52), (.90, .52), (1.02, .40), (1.10, .40), (1.14, .60), (1.20, .62), (1.32, .36), (1.44, .30), (1.52, .30), (1.56, .44), (1.62, .44), (1.70, .20), (1.72, 0)], axis='z', n=64)
    out = [tank, hood, at(turned([(0, 0), (0, .16), (.10, .18), (.16, .16), (.17, 0)], axis='z', n=28), (.48, -.42, -1.05))]
    for s in (1, -1):
        out.append(tube(C3((s * .86, 0, -1.35), (s * 1.10, 0, -1.10), (s * 1.12, 0, -.40), (s * 1.10, 0, .50), (s * .90, 0, 1.00), (s * .42, 0, 1.12)), .095, 12))
        out.append(ball((s * 1.10, 0, .62), .13, 12))
        out.append(tube([(s * 1.06, 0, .10), (s * .60, 0, .10)], .035, 8))
    for z, r in ((-.42, .665), (.10, .74), (.46, .60)):
        t = np.linspace(0, 2 * pi, 48, endpoint=False)
        out.append(tube(np.c_[r * np.cos(t), r * np.sin(t), 0 * t + z], .032, 8, close=True))
    for k in range(4):
        a = pi / 4 + k * pi / 2
        out.append(tube(C3((.50 * cos(a), .50 * sin(a), -.70), (.68 * cos(a), .68 * sin(a), -.38), (.765 * cos(a), .765 * sin(a), .10), (.60 * cos(a), .60 * sin(a), .52), (.48 * cos(a), .48 * sin(a), .76)), .030, 8))
    out.append(tube(C3((1.12, 0, .62), (1.20, -.10, 1.30), (.72, -.20, 2.05), (0, -.24, 2.25), (-.72, -.20, 2.05), (-1.20, -.10, 1.30), (-1.12, 0, .62)), .048, 10))
    return join(out)


def lantern_light():
    return turned([(-.72, 0), (-.72, .42), (-.55, .56), (-.20, .66), (.10, .68), (.35, .60), (.60, .46), (.74, .42), (.74, 0)], axis='z', n=48)


def _hex(k, r=.86):
    return r * cos(pi / 3 * k + pi / 6), r * sin(pi / 3 * k + pi / 6)


def _six(L=3.4, r=.40):
    """Six launching tubes in a ring, along x, open at both ends."""
    P = [(-L / 2, r - .075), (-L / 2, r + .03), (-L / 2 + .16, r + .03), (-L / 2 + .20, r), (L / 2 - .22, r), (L / 2 - .18, r + .045), (L / 2, r + .045), (L / 2, r - .06), (L / 2 - .10, r - .075)]
    return join([bush(P, to=(0,) + _hex(k), n=44) for k in range(6)])


def rocket_ring():
    return at(_six(), turn=FWD)


def _clamps(vox=.028, xs=(-1.05, .95), spin=.42):
    v = Clay((-1.75, 1.75), (-1.50, 1.50), (-1.50, 1.50), vox)
    for x in xs:
        out = None
        for k in range(6):
            y, z = _hex(k)
            d = np.broadcast_to(.50 - np.hypot(v.Y - y, v.Z - z), v.F.shape)
            out = d if out is None else np.maximum(out, d)
        out = np.maximum(out, np.broadcast_to(.98 - np.hypot(v.Y, v.Z), v.F.shape))
        v.add(v.meet(out, np.broadcast_to(.13 - np.abs(v.X - x), v.F.shape), .03))
    v.add(v.rodx(0, 0, spin, -1.62, 1.45, .06), .03)
    for k in range(6):
        v.cut(v.rodx(*_hex(k), .37, -9, 9))
        a = pi / 3 * k
        for x in xs:
            v.add(v.rodx(1.13 * cos(a), 1.13 * sin(a), .085, x - .19, x + .19, .02), .01)
    return v.mesh()


def rocket_clamps():
    return at(_clamps(), turn=FWD)


def _noses(L=3.4, empty=(4,)):
    P = [(L / 2 - 1.2, 0), (L / 2 - 1.2, .30), (L / 2 - .06, .305), (L / 2 + .12, .285), (L / 2 + .34, .21), (L / 2 + .50, .11), (L / 2 + .55, .10), (L / 2 + .62, .07), (L / 2 + .63, 0)]
    return join([turned(P, (0,) + _hex(k), n=36) for k in range(6) if k not in empty])


def rocket_noses():
    return at(_noses(), turn=FWD)


def dive_tanks():
    """The bottles from under the harbour. Nothing on them but paint."""
    P = [(-1.62, 0), (-1.60, .40), (-1.50, .58), (-1.36, .66), (.86, .66), (1.05, .60), (1.20, .44), (1.28, .22), (1.30, 0)]
    return join([turned(P, (s * .72, 0, 0), 'z', 60) for s in (1, -1)])


def dive_straps(vox=.028):
    v = Clay((-1.6, 1.6), (-1.05, .85), (-1.70, 2.0), vox)
    for z in (-.95, .45):
        d = np.maximum(.735 - np.hypot(v.X - .72, v.Y), .735 - np.hypot(v.X + .72, v.Y))
        d = np.maximum(d, np.minimum(.72 - np.abs(v.X), .735 - np.abs(v.Y)))
        v.add(v.meet(np.broadcast_to(d, v.F.shape), np.broadcast_to(.17 - np.abs(v.Z - z), v.F.shape), .03))
        for s in (1, -1):
            v.cut(np.broadcast_to(.655 - np.hypot(v.X - s * .72, v.Y), v.F.shape))
        v.add(v.box((-.20, .20), (-.92, -.60), (z - .13, z + .13), .04), .02), v.add(v.rody(0, z, .085, -1.0, -.80, .02))
    for s in (1, -1):
        v.add(v.worm([(s * .72, 0, 1.18), (s * .72, 0, 1.55)], .13)), v.add(v.box((s * .72 - .19, s * .72 + .19), (-.19, .19), (1.36, 1.62), .05), .02)
        v.add(rod(v, (s * .72, -.12, 1.49), (s * .72, -.44, 1.49), .06, .01)), v.add(rod(v, (s * .72, -.40, 1.49), (s * .72, -.52, 1.49), .22, .03))
        for k in range(6):
            a = k * pi / 3
            v.cut(v.rody(s * .72 + .245 * cos(a), 1.49 + .245 * sin(a), .055, -.6, -.38), .01)
    v.add(v.worm([(-.72, 0, 1.49), (.72, 0, 1.49)], .075), .02), v.add(v.egg((0, 0, 1.49), (.26, .22, .22)), .04)
    return v.mesh()


def dive_hose():
    return tube(C3((0, -.05, 1.62), (.05, -.10, 1.98), (.72, -.22, 2.12), (1.38, -.45, 1.55), (1.52, -.72, .55), (1.30, -.98, -.35), (.95, -1.05, -.62)), .11, 14)


def grapnel(vox=None):
    """Three hooks on an eye."""
    out = [tube([(-.15, 0, -1.15), (-.15, 0, .95)], [.13, .16], 16), at(bush([(-.06, .13), (-.06, .26), (.06, .26), (.06, .13)], 'y', n=32), (-.15, 0, -1.32)), ball((-.15, 0, .98), .22, 18)]
    for k in range(4):
        a = pi / 2 * k + .5
        c, s = cos(a), sin(a)
        P = C3((0, 0, .95), (.34 * c, .34 * s, 1.26), (.86 * c, .86 * s, 1.26), (1.24 * c, 1.24 * s, .86), (1.34 * c, 1.34 * s, .30), (1.30 * c, 1.30 * s, .02))
        out.append(tube(P + (-.15, 0, 0), np.interp(np.linspace(0, 1, len(P)), [0, .7, .88, 1], [.14, .10, .13, .012]), 14))
    return join(out)


def grapnel_rope():
    t = np.linspace(0, 1, 420)
    a = 2 * pi * 5.4 * t
    rr = .98 + .10 * np.sin(a * .37 + 1)
    P = np.c_[.10 + rr * np.cos(a), .62 * rr * np.sin(a), -1.28 - .46 * t + .09 * np.sin(a * 1.3)]
    P = np.vstack([P, C3(P[-1], (1.42, -.40, -1.30), (1.25, -.55, -.62), (.52, -.42, -.80), (-.05, -.22, -1.20), (-.15, .02, -1.36))[4:]])
    return rope(P, .115)


def flak_shell():
    """One of the twenty-four in the box."""
    return turned([(-1.95, 0), (-1.95, .50), (-1.90, .53), (-1.82, .53), (-1.79, .455), (-1.74, .455), (-1.70, .50), (.42, .465), (.60, .40), (.72, .37), (.92, .365), (.94, .33), (.94, 0)], axis='z', n=72)


def flak_head():
    return turned([(.90, 0), (.90, .33), (1.02, .345), (1.50, .345), (1.56, .33), (1.95, .235), (1.97, .17), (1.97, 0)], axis='z', n=60)


def flak_marks():
    band = lambda z, r, w: at(bush([(-w, r - .03), (-w, r + .022), (w, r + .022), (w, r - .03)], 'z', n=60), (0, 0, z))
    return join([band(1.10, .345, .055), band(1.44, .345, .035)])


def flak_fuse():
    return turned([(1.90, 0), (1.90, .235), (1.98, .245), (2.04, .225), (2.10, .235), (2.16, .205), (2.44, .07), (2.47, 0)], axis='z', n=48)


def taped_charge(vox=.026):
    """What they put on the generator: eight sticks sewn in canvas, strapped both ways (charge_straps, charge_light)."""
    v = Clay((-1.75, 1.75), (-.72, .52), (-1.45, 1.45), vox)
    for z in (-.99, -.33, .33, .99):
        v.add(v.meet(v.egg((-.80, 0, z), (.86, .46, .375)), np.broadcast_to(9 - v.X, v.F.shape), 0), .03), v.add(v.egg((.80, 0, z), (.86, .46, .375)), .03)
    v.add(v.box((-1.3, 1.3), (-.20, .30), (-1.15, 1.15), .10), .06)
    for s in (1, -1):
        for z in np.arange(-1.2, 1.25, .24):
            v.cut(v.worm([(s * 1.52, -.12, z), (s * 1.52, -.12, z + .13)], .022), .008)
    return v.mesh()


def charge_straps():
    out = []
    for x in (-.86, .86):
        out.append(strap([(x, .34, 1.30), (x, .02, 1.45), (x, -.38, 1.10), (x, -.485, .4), (x, -.485, -.4), (x, -.38, -1.10), (x, .02, -1.45), (x, .34, -1.30)], .30, .07, (1, 0, 0), False)[0])
    out.append(strap([(1.62, .28, 0), (1.76, 0, 0), (1.45, -.42, 0), (.7, -.545, 0), (-.7, -.545, 0), (-1.45, -.42, 0), (-1.76, 0, 0), (-1.62, .28, 0)], .34, .07, (0, 0, 1), False)[0])
    return join(out)


def charge_clock(vox=.022):
    v = Clay((-.70, .70), (-.98, -.45), (-.70, .70), vox)
    v.add(v.box((-.52, .52), (-.80, -.48), (-.44, .44), .07)), v.add(v.rody(-.16, 0, .30, -.88, -.6, .03), .02), v.cut(v.rody(-.16, 0, .25, -9, -.84), .01)
    v.add(v.rody(.32, .20, .11, -.92, -.6, .02), .02), v.add(v.rody(.32, -.18, .07, -.94, -.6, .02), .02)
    for x in (-.46, .46):
        for z in (-.38, .38):
            v.add(v.egg((x, -.80, z), (.045, .03, .045)))
    return v.mesh()


def charge_face():
    return turned([(0, 0), (0, .255), (.02, .255), (.02, 0)], axis='x', n=40)


def charge_wires():
    return join([tube(C3((.32, -.90, -.18), (.62, -1.02, -.42), (.92, -.80, -.82), (1.10, -.50, -.98)), .034, 8), tube(C3((-.44, -.70, .30), (-.72, -.86, .62), (-1.02, -.66, .80), (-1.16, -.42, .98)), .034, 8)])


# ================================================================ machines
def arc_window(vox=.026):
    """The Tesla gun's breech from behind: a ribbed hood, an arched window, a lug and a bolt each side, a rough belly."""
    v = Clay((-1.95, 1.95), (-.80, .62), (-1.75, 1.85), vox)
    v.add(v.box((-1.20, 1.20), (-.42, .50), (-1.55, .55), .14)), v.add(v.meet(np.broadcast_to(1.20 - np.hypot(v.X, v.Z - .42), v.F.shape), np.broadcast_to(np.minimum(v.Y + .42, .50 - v.Y), v.F.shape), .10), .04)
    for k in range(5):                                                                                # the hood's ribs
        a = math.radians(38 + 26 * k)
        v.add(v.worm([(1.16 * cos(a), -.44, .42 + 1.16 * sin(a)), (1.30 * cos(a), .40, .42 + 1.30 * sin(a))], .11), .04)
    rim = np.maximum(.86 - np.hypot(v.X, v.Z - .42), np.minimum(.86 - np.abs(v.X), np.minimum(.44 - v.Z, v.Z + .62)))
    v.add(v.meet(np.broadcast_to(rim, v.F.shape), np.broadcast_to(np.minimum(v.Y + .62, -v.Y), v.F.shape), .06), .03)
    hole = np.maximum(.66 - np.hypot(v.X, v.Z - .42), np.minimum(.66 - np.abs(v.X), np.minimum(.44 - v.Z, v.Z + .42)))
    v.cut(v.meet(np.broadcast_to(hole, v.F.shape), np.broadcast_to(.10 - v.Y, v.F.shape), .03), .04)
    for s in (1, -1):
        v.add(v.box((min(s * 1.08, s * 1.66), max(s * 1.08, s * 1.66)), (-.30, .36), (-.92, .18), .13), .07), v.add(v.rody(s * 1.38, -.36, .22, -.46, .1, .04), .03)
        v.cut(v.box((s * 1.38 - .17, s * 1.38 + .17), (-9, -.41), (-.385, -.335)), .01)
        v.add(v.worm([(s * .98, -.34, .62), (s * 1.30, -.30, .20)], .09), .03)
    for i in range(11):
        for j in range(3):
            x, z = -1.0 + .20 * i + (.10 if j % 2 else 0), -.84 - .165 * j
            if abs(x) < 1.08:
                v.add(v.egg((x, -.43, z), (.085, .075, .070)))
    v.add(v.box((-.34, .34), (-.56, -.3), (-1.52, -1.33), .04), .02)
    return v.mesh()


def arc_pane(vox=.028):
    v = Clay((-.75, .75), (-.55, .20), (-.55, 1.20), vox)
    a = np.maximum(.655 - np.hypot(v.X, v.Z - .42), np.minimum(.655 - np.abs(v.X), np.minimum(.44 - v.Z, v.Z + .415)))
    v.add(v.meet(np.broadcast_to(a, v.F.shape), np.broadcast_to(np.minimum(.12 - v.Y, v.Y + .36), v.F.shape), .28))
    return v.mesh()


def pyro_can():
    """The flamer's bottle (pyro_neck, pyro_ring)."""
    return turned([(-1.62, 0), (-1.62, .66), (-1.52, .80), (-1.40, .84), (.62, .84), (.70, .82), (.70, 0)], axis='z', n=72)


def pyro_neck():
    P = [(.66, 0), (.66, .86), (.78, .86), (.90, .72), (.98, .52)]
    for k in range(4):
        z = 1.02 + k * .17
        P += [(z, .40), (z + .04, .50), (z + .11, .50), (z + .15, .40)]
    P += [(1.74, .34), (1.76, .30), (1.90, .30), (1.92, .22), (1.92, 0)]
    foot = bush([(-1.74, .60), (-1.74, .78), (-1.66, .88), (-1.36, .88), (-1.32, .82), (-1.34, .60)], 'z', n=72)
    lugs = [at(turned([(0, 0), (0, .10), (.10, .10), (.12, .07), (.12, 0)], n=6), (.80 * cos(a), .80 * sin(a), -1.51), (0, 0, math.degrees(a))) for a in np.arange(12) * pi / 6]
    return join([turned(P, axis='z', n=64), foot] + lugs)


def shock_tongs(vox=.024):
    """The Elektroschocker's nose, along x: a wedge, its two jaws open (shock_jaws, shock_arc). It ends in a stub that fits in anything."""
    v = Clay((-1.95, .95), (-.75, .75), (-.95, .95), vox)
    v.add(v.plate([(-1.85, -.62), (-1.62, -.78), (.10, -.62), (.70, -.30), (.70, .34), (.20, .66), (-1.30, .82), (-1.85, .60)], .52, r=.12))
    v.add(v.rody(.28, .02, .42, -.62, .62, .05), .02)
    for s in (1, -1):
        v.cut(v.rody(.28, .02, .28, .55 if s > 0 else -9, 9 if s > 0 else -.55), .02), v.add(v.rody(.28, .02, .13, -.66, .66, .03))
    for k in range(7):
        v.add(v.egg((-1.35 + k * .20, 0, .80 - .012 * k), (.055, .20, .07)), .01)
    return v.mesh()


def shock_jaws(vox=.022):
    v = Clay((.10, 2.35), (-.45, .45), (-.95, 1.05), vox)
    for s in (1, -1):
        P = [(.25, s * .05), (.72, s * .34), (1.18, s * .62), (1.62, s * .66), (2.22, s * .30)]
        v.add(v.plate(np.array(spline(P, 8)), .15, r=.05, width=np.interp(np.linspace(0, 1, 33), [0, .5, .8, 1], [.40, .34, .24, .04])[:33]))
        v.add(v.rody(.86, s * .42, .13, -.24, .24, .03), .01)
        for k in range(3):
            v.cut(v.box((1.22 + k * .16, 1.27 + k * .16), (-9, 9), (min(s * .38, s * .56), max(s * .38, s * .56))), .01)
    return v.mesh()


def shock_arc():
    rng = np.random.default_rng(6)
    out = []
    for x0, w in ((2.18, .040), (1.98, .030), (1.70, .024)):
        z = np.linspace(-.34 - (2.2 - x0) * .4, .34 + (2.2 - x0) * .4, 9)
        x = x0 + rng.uniform(-.15, .19, 9)
        x[[0, -1]] = x0
        out.append(tube(np.c_[x, rng.uniform(-.10, .10, 9), z], [w * .7] + [w] * 7 + [w * .7], 7))
    return join(out + [balls([(2.20, 0, .30), (2.20, 0, -.30)], .075, 10)])


def field_radio(vox=.026):
    """The set in the cellar: a big tuning wheel, a scale behind glass, a voice behind slots, three things to turn."""
    v = Clay((-2.0, 2.0), (-.95, .75), (-1.40, 1.55), vox)
    v.add(v.box((-1.80, 1.80), (-.45, .60), (-1.20, 1.10), .12))
    v.cut(v.box((-1.64, 1.64), (-9, -.38), (-1.06, .96), .06), .03)
    v.cut(v.box((-.42, 1.48), (-9, -.26), (.30, .82), .04), .02)                                         # the scale (radio_scale)
    v.add(v.rody(-1.05, .34, .50, -.62, -.3, .05), .03), v.add(v.rody(-1.05, .34, .30, -.80, -.3, .04), .02)
    for k in range(22):
        a = 2 * pi * k / 22
        v.cut(v.worm([(-1.05 + .52 * cos(a), -.8, .34 + .52 * sin(a)), (-1.05 + .52 * cos(a), -.45, .34 + .52 * sin(a))], .045), .01)
    v.add(v.rody(-1.05 + .17, .34 + .08, .05, -.98, -.7, .02), .01)
    for k in range(9):
        v.cut(v.box((.38 + k * .125, .435 + k * .125), (-9, -.20), (-.88, -.06), .02), .015)
    for x, r in ((-1.32, .16), (-.82, .16), (-.32, .16)):
        v.add(v.rody(x, -.62, r + .05, -.44, -.3, .02), .01), v.add(v.rody(x, -.62, r, -.62, -.3, .03), .01), v.cut(v.box((x - .02, x + .02), (-9, -.58), (-.62, -.46)), .005)
    for x in (-1.72, 1.72):
        for z in (-1.13, 1.02):
            v.add(v.egg((x, -.46, z), (.07, .04, .07)))
    for x in (-1.0, 1.0):
        v.add(v.box((x - .12, x + .12), (-.10, .14), (1.05, 1.20), .03), .02)
    v.add(v.worm(C3((-1.0, .02, 1.16), (-.92, .02, 1.36), (0, .02, 1.42), (.92, .02, 1.36), (1.0, .02, 1.16)), .075), .02)
    return v.mesh()


def radio_scale():
    v = Vol((-.45, 1.51), (-.34, -.20), (.27, .85), .02)
    v.add(v.box((-.41, 1.47), (-.29, -.23), (.31, .81), .01))
    return v.mesh()


def radio_ticks():
    v = Vol((-.45, 1.51), (-.36, -.20), (.27, .85), .014)
    for k in range(25):
        x = -.32 + k * .0708
        v.add(v.box((x - .009, x + .009), (-.31, -.25), (.62 if k % 4 else .52, .74)))
    v.add(v.box((-.34, 1.40), (-.31, -.25), (.735, .752)))
    return v.mesh()


def radio_lamps():
    v = Vol((-.45, 1.51), (-.38, -.20), (.27, .85), .014)
    v.add(v.box((.70, .73), (-.325, -.25), (.34, .78)))
    return join([v.mesh(), ball((.02, -.42, -.30), .085, 12)])


def radio_mast():
    return join([tube([(1.45, .30, 1.0), (1.45, .30, 1.5)], .085, 12), tube([(1.45, .30, 1.4), (1.50, .28, 2.35)], .045, 10), ball((1.50, .28, 2.38), .075, 10)])


def moon_saucer():
    """The thing that patrols the corridors on the moon: a plate, a dome, a box of eyes hung underneath."""
    disc = turned([(-.32, 0), (-.32, .62), (-.24, .86), (-.02, 1.92), (.06, 1.98), (.14, 1.92), (.34, 1.20), (.40, .86), (.46, .82), (.46, 0)], axis='z', n=96)
    box = turned([(-1.16, 0), (-1.16, .26), (-1.08, .42), (-.62, .46), (-.54, .34), (-.46, .30), (-.40, .46), (-.28, .50), (-.28, 0)], axis='z', n=10)
    out = [disc, box]
    for k in range(16):
        a = 2 * pi * k / 16
        out.append(tube([(.90 * cos(a), .90 * sin(a), .41), (1.82 * cos(a), 1.82 * sin(a), .165)], .035, 8))
    for k in range(3):
        a = 2 * pi * k / 3 - pi / 2
        c, s = cos(a), sin(a)
        out.append(tube(C3((.62 * c, .62 * s, -.25), (1.02 * c, 1.02 * s, -.62), (1.06 * c, 1.06 * s, -1.05), (.92 * c, .92 * s, -1.48)), .070, 10)), out.append(ball((.92 * c, .92 * s, -1.50), .13, 12))
    out.append(tube([(0, 0, .9), (0, 0, 1.52)], .035, 8))
    return join(out)


def saucer_dome():
    return turned([(.42, 0), (.42, .70), (.52, .68), (.72, .56), (.88, .36), (.96, .14), (.97, 0)], axis='z', n=56)


def saucer_lamps():
    return join([balls([(1.965 * cos(a), 1.965 * sin(a), .06) for a in np.arange(18) * 2 * pi / 18], .085, 10), balls([(.40 * cos(a), .40 * sin(a), -.86) for a in (-1.95, -1.19)], .13, 12), ball((0, 0, 1.55), .08, 10)])


def _scorpion(vox=.028):
    """The thing they built out of a tank and a nightmare: eight legs, two hammers, a gun for a sting. Faces -y."""
    v = Clay((-2.35, 2.35), (-2.05, 1.75), (-1.05, 2.25), vox)
    v.add(v.egg((0, -.55, -.10), (.62, .60, .36))), v.add(v.egg((0, .10, .02), (.74, .62, .44)), .06), v.add(v.egg((0, .70, .02), (.60, .46, .38)), .05)
    v.add(v.box((-.40, .40), (-1.12, -.70), (-.24, .10), .08), .05)
    for y in (-.22, .42):
        v.cut(v.box((-.9, .9), (y - .03, y + .03), (.18, 9)), .02)
    tail = C3((0, 1.02, .06), (0, 1.42, .42), (0, 1.50, .98), (0, 1.16, 1.52), (0, .56, 1.78), (0, -.02, 1.66))
    n = 9
    for k in range(n):                                                                                  # drums on a chain, smaller and smaller
        i = int(k * (len(tail) - 6) / (n - 1))
        a, b = tail[i], tail[min(i + 4, len(tail) - 1)]
        d = (b - a) / np.linalg.norm(b - a)
        r = .31 - .017 * k
        v.add(rod(v, a - d * .135, a + d * .135, r, .05), .02), v.add(rod(v, a - d * .30, a + d * .30, r * .55, 0))
    e = tail[-1]
    v.add(rod(v, e + (0, .20, .02), e + (0, -.32, -.09), .27, .05), .02), v.add(rod(v, e + (0, -.2, -.05), e + (0, -.98, -.30), .115, .02)), v.add(rod(v, e + (0, -.84, -.25), e + (0, -1.06, -.32), .165, .02)), v.cut(rod(v, e + (0, -.80, -.235), e + (0, -1.6, -.49), .075, 0), .01)
    for s in (1, -1):
        for k in range(4):
            y, q = -.42 + k * .33, (-.42 + .30 * k)
            v.add(v.worm([(s * .52, y, -.05), (s * 1.16, y + q * .6, .42)], [.12, .10]), .03), v.add(v.egg((s * 1.16, y + q * .6, .42), (.13, .13, .13)), .02)
            v.add(v.worm([(s * 1.16, y + q * .6, .42), (s * 1.62, y + q * 1.35, -.30), (s * 1.72, y + q * 1.5, -.92)], [.085, .070, .022]), .02)
        v.add(v.worm([(s * .42, -.80, -.06), (s * 1.06, -1.02, .10), (s * 1.16, -1.36, .02)], [.15, .13, .14]), .03), v.add(v.egg((s * 1.06, -1.02, .10), (.18, .18, .18)), .02)
        v.add(v.egg((s * 1.10, -1.52, .0), (.36, .34, .26)), .03)                                          # the claws: two jaws each
        v.add(v.worm(C3((s * 1.34, -1.62, 0), (s * 1.42, -1.84, 0), (s * 1.24, -2.0, 0)), np.linspace(.15, .03, 15)), .02)
        v.add(v.worm(C3((s * .92, -1.66, 0), (s * .84, -1.86, 0), (s * .98, -2.0, 0)), np.linspace(.13, .03, 15)), .02)
    for s in (1, -1):
        v.cut(v.egg((s * .20, -1.12, -.02), (.10, .10, .08)), .01)
    return v.mesh()


def scorpion_eyes():
    return balls([(s * .20, -1.09, -.02) for s in (1, -1)] + [(s * .10, -1.10, .075) for s in (1, -1)], .070, 10)


def moon_cell():
    """A magazine for the guns up there (cell_window, cell_ends)."""
    v = Clay((-1.30, 1.30), (-.95, .95), (-1.75, 1.75), .026)
    v.add(v.meet(np.broadcast_to(.84 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(1.50 - np.abs(v.Z), v.F.shape), .16))
    for z in (-1.02, 1.02):
        v.add(v.meet(np.broadcast_to(.92 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(.20 - np.abs(v.Z - z), v.F.shape), .05), .02)
    a = np.degrees(np.arctan2(v.Y, v.X))
    for c in (-90, 90):
        w = np.minimum(40 - np.abs((a - c + 180) % 360 - 180), 99) * pi / 180 * .84
        v.cut(v.meet(np.broadcast_to(w, v.F.shape), np.broadcast_to(np.minimum(.66 - np.abs(v.Z), np.hypot(v.X, v.Y) - .62), v.F.shape), .05), .03)
    v.add(v.box((-.18, .18), (-.30, .30), (1.4, 1.66), .05), .02), v.add(v.meet(np.broadcast_to(.36 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(np.minimum(-1.4 - v.Z, v.Z + 1.68), v.F.shape), .04), .02)
    return v.mesh()


def cell_window():
    return turned([(-.68, 0), (-.68, .70), (.68, .70), (.68, 0)], axis='z', n=48)


# ================================================================ tombs
def padlock(vox=.024):
    """The lock on the camp's gate, as big as a hand."""
    v = Clay((-1.45, 1.45), (-.55, .42), (-1.75, .75), vox)
    P = np.vstack([spline([(0, -1.60), (.62, -1.30), (1.16, -.66), (1.26, .06), (1.00, .54), (.50, .64)], 8), spline([(-.50, .64), (-1.00, .54), (-1.26, .06), (-1.16, -.66), (-.62, -1.30), (0, -1.60)], 8)])
    v.add(v.plate(P, .34, r=.10))
    b = v.side(P)
    v.cut(v.meet(np.broadcast_to((.045 - np.abs(b - .17))[:, None, :], v.F.shape), np.broadcast_to(-.30 - v.Y, v.F.shape), 0), .01)
    v.add(v.rody(0, -.30, .40, -.44, -.2, .04), .02)
    v.cut(v.rody(0, -.18, .115, -9, .1), .02), v.cut(v.plate([(-.055, -.20), (.055, -.20), (.085, -.52), (-.085, -.52)], .32, y=-.32), .015)
    for x, z in ((.72, .30), (-.72, .30), (.82, -.62), (-.82, -.62), (0, -1.24)):
        v.add(v.egg((x, -.34, z), (.10, .07, .10)), .01)
    for x in (-.74, .74):
        v.add(rod(v, (x, 0, .40), (x, 0, .70), .235, .03), .02), v.cut(rod(v, (x, 0, .2), (x, 0, 1.2), .165, 0))
    return v.mesh()


def padlock_bow():
    return tube(C3((-.74, 0, .30), (-.74, 0, 1.05), (-.52, 0, 1.50), (0, 0, 1.70), (.52, 0, 1.50), (.74, 0, 1.05), (.74, 0, .30)), .150, 18)


def padlock_flap(vox=.022):
    v = Clay((-.30, .30), (-.56, -.38), (-.60, .30), vox)
    v.add(v.plate(spline([(0, .20), (.17, .08), (.15, -.28), (0, -.50), (-.15, -.28), (-.17, .08)], 6, closed=True), .035, r=.02, y=-.47)), v.add(v.egg((0, -.50, .08), (.075, .05, .075)))
    return at(at(v.mesh(), (0, 0, -.08)), (0, 0, .08), (0, -58, 0))


def _spade(vox=.026):
    """The Shovel! Its blade ahead (+x), flat, edges beaten sharp."""
    v = Clay((-1.75, 2.45), (-1.35, 1.35), (-.55, .55), vox)
    X, Y = v.X, v.Y
    bow = .30 * (Y / 1.1) ** 2 - .10 * np.clip((X - 0) / 2.2, 0, 1) ** 2
    out = np.minimum(np.minimum(1.10 - .05 * np.clip(X, 0, 9) - np.abs(Y), X - .02 - .10 * np.abs(Y)), 2.25 - .16 * Y ** 2 * .6 - X)
    v.add(v.meet(np.broadcast_to(.070 - .45 * np.clip(.13 - out, 0, .13) - np.abs(v.Z - bow), v.F.shape), np.broadcast_to(out, v.F.shape), .02))
    v.add(v.worm([(-.60, 0, .04), (.20, 0, .10), (.95, 0, .02), (1.55, 0, -.05)], [.27, .24, .13, .02]), .10)
    v.add(v.rodx(0, .04, .28, -1.55, -.2, .04), .05), v.add(v.rodx(0, .04, .32, -1.62, -1.40, .04), .02)
    for s in (1, -1):
        v.add(v.worm([(.06, s * .25, .06), (.10, s * .98, .28)], .085), .05)                               # where a boot goes
    v.add(rod(v, (-1.05, -.36, .04), (-1.05, .36, .04), .09, .03), .01)
    return v.mesh()


def spade_head():
    return at(_spade(), turn=(90, -72, 0))


def spade_haft():
    return at(turned([(-2.55, 0), (-2.55, .20), (-2.48, .25), (-1.45, .235), (-1.2, .20), (-1.2, 0)], (0, 0, .04), n=36), turn=(90, -72, 0))


def wailer(vox=.026):
    """What comes out of them when they fall the second time: a long face, a longer mouth, and then nothing."""
    v = Clay((-1.30, 1.30), (-1.05, .75), (-2.45, 1.75), vox)
    v.add(v.egg((0, 0, .72), (.92, .70, .92))), v.add(v.egg((0, -.05, -.10), (.70, .56, 1.05)), .25), v.add(v.worm(C3((0, 0, -.80), (.12, .06, -1.40), (-.06, .10, -1.95), (.16, .14, -2.36)), np.linspace(.46, .02, 22)), .22)
    for s in (1, -1):
        v.add(v.worm(C3((s * .10, -.66, 1.12), (s * .42, -.68, 1.22), (s * .76, -.42, .98)), .10), .12), v.add(v.egg((s * .52, -.42, .32), (.22, .22, .28)), .15)
        v.cut(v.egg((s * .37, -.66, .72), (.205, .36, .30), s * 20), .05)
        v.add(v.worm(C3((s * .78, .05, .55), (s * 1.02, .12, -.20), (s * .84, .16, -.95), (s * 1.06, .20, -1.62)), np.linspace(.20, .02, 22)), .12)
        v.add(v.worm(C3((s * .45, .05, -.55), (s * .52, .0, -1.15), (s * .40, .02, -1.60), (s * .56, .05, -2.05)), np.linspace(.18, .015, 22)), .10)
    v.cut(v.egg((0, -.60, -.38), (.265, .46, .66)), .06), v.cut(v.eggs((.07, -.72, .28), (.045, .16, .08), 15), .02)
    for x, y, z in ((-.35, .25, 1.45), (.30, .30, 1.50), (0, .35, 1.58)):
        v.add(v.worm(C3((x, y * .5, 1.2), (x * 1.3, y, z), (x * 2.0 + .1, y + .15, z + .22)), np.linspace(.24, .015, 15)), .12)
    return v.mesh()


def wailer_dark():
    v = Clay((-.75, .75), (-.55, .10), (-1.10, 1.10), .03)
    for s in (1, -1):
        v.add(v.egg((s * .37, -.34, .72), (.22, .17, .30), s * 20))
    v.add(v.egg((0, -.24, -.38), (.29, .20, .66)))
    return v.mesh()


_wave = lambda x: .055 * np.sin(np.clip(x - .3, 0, 9) * 5.2) * np.clip(1.6 - x * .35, .3, 1)


def _agony(vox=.024):
    """The blade, point ahead (+x): it winds, it is hollow down the middle, and it is not quite out."""
    v = Clay((-.75, 3.45), (-.30, .30), (-.85, .85), vox)
    x = np.linspace(-.1, 3.25, 90)
    w = np.interp(x, [-.1, .15, .5, 2.2, 2.9, 3.25], [.46, .42, .40, .33, .20, .0])
    up, dn = np.c_[x, w + _wave(x)], np.c_[x, -w + _wave(x)]
    d = v.side(np.vstack([up, dn[::-1]]))
    v.add(np.broadcast_to(np.minimum(np.minimum(.155, .62 * d + .004)[:, None, :] - np.abs(v.Y), 9), v.F.shape))
    c = np.abs(v.z[None, :] - _wave(v.x)[:, None])
    v.cut(np.broadcast_to(np.minimum(.075 - np.hypot(c[:, None, :], (np.abs(v.Y) - .16)), (2.35 - v.X)), v.F.shape), .02)
    v.add(v.plate([(-.55, -.34), (-.10, -.60), (.16, -.62), (.34, -.40), (.34, .40), (.16, .62), (-.10, .60), (-.55, .34)], .23, r=.09), .02)
    for s in (1, -1):
        v.cut(v.rody(-.02, s * .36, .10, -9, 9), .02), v.add(v.worm([(.30, 0, s * .40), (.62, 0, s * .56), (.78, 0, s * .52)], [.10, .06, .012]), .03)
    return v.mesh()


def _quillons():
    out = []
    for s in (1, -1):
        P = C3((-.20, 0, s * .45), (-.24, 0, s * .95), (-.16, 0, s * 1.45), (.06, 0, s * 1.80))
        out.append(rope(P, .16, 2.0, 3))
    return join(out)


def _horns():
    out = []
    for s in (1, -1):
        out.append(tube(C3((-.06, 0, s * 1.62), (.12, 0, s * 1.90), (.46, 0, s * 2.02), (.78, 0, s * 1.86)), np.linspace(.21, .012, 22), 16)), out.append(ball((-.02, 0, s * 1.66), .22, 14))
    return join(out + [tube([(-.45, 0, 0), (-1.55, 0, 0)], [.20, .17], 16), ball((-1.66, 0, 0), .27, 18)])


_up = lambda f: (lambda: at(f(), turn=(0, -64, 0)))


def agony_fire():
    """Tongues off both its edges."""
    v = Clay((.2, 3.75), (-.22, .22), (-1.15, 1.15), .026)
    rng = np.random.default_rng(3)
    for s in (1, -1):                                                                                 # it streams back from the point's way: few, long, no two alike
        x = .62 if s > 0 else .80
        while x < 3.0:
            w = np.interp(x, [.5, 2.2, 2.9, 3.25], [.40, .33, .20, .02])
            z, h, L = s * w + _wave(x), rng.uniform(.10, .42), rng.uniform(.45, .85)
            v.add(v.worm(C3((x - .22, 0, z - s * .06), (x + .10, rng.uniform(-.05, .05), z + s * h * .35), (x + L * .55, rng.uniform(-.08, .08), z + s * h * .72), (x + L, rng.uniform(-.08, .08), z + s * h * 1.15)), np.linspace(.12, .006, 22)), .09)
            x += rng.uniform(.26, .62)
    v.add(v.worm(C3((3.15, 0, 0), (3.40, .03, .10), (3.66, 0, .02)), np.linspace(.07, .006, 15)), .04)
    return v.mesh()


def field_compass(vox=.022):
    """A soldier's compass with its lid blown off: case, ring to hang it by (compass_card, compass_needle)."""
    case = at(turned([(-.05, 0), (-.05, 1.20), (.02, 1.42), (.18, 1.52), (.36, 1.52), (.44, 1.46), (.46, 1.32), (.40, 1.26), (.26, 1.24), (.26, 0)], n=96), turn=FWD)
    out = [case, at(turned([(1.46, 0), (1.46, .17), (1.60, .19), (1.74, .15), (1.76, 0)], axis='z', n=28), (0, -.18, 0)), at(bush([(-.05, .20), (-.05, .30), (.05, .30), (.05, .20)], 'y', n=36), (0, -.18, 2.0))]
    for a in np.arange(0, 360, 15):
        r = math.radians(a)
        out.append(tube([(1.525 * cos(r), -.21, 1.525 * sin(r)), (1.525 * cos(r), -.37, 1.525 * sin(r))], .035, 6))
    return join(out)


def compass_card():
    b = Board((-1.3, 1.3), (-1.3, 1.3), 110)
    for k in range(72):
        a = math.radians(5 * k)
        r = 1.06 if k % 6 else 1.0
        b.put('raised', b.stroke([(r * cos(a), r * sin(a)), (1.16 * cos(a), 1.16 * sin(a))], .025).astype(np.float32) / 255)
    return at(relief(b, circle(1.235, 80), .04, .05, .05, vox=.018, round_=.01), (0, -.24, 0))


def compass_star(vox=.018):
    """The wind rose: long points and short ones, each folded down its middle."""
    v = Clay((-1.0, 1.0), (-.40, -.24), (-1.0, 1.0), vox)
    for k in range(8):
        a, L, w = pi / 4 * k, .90 if k % 2 == 0 else .60, .17 if k % 2 == 0 else .13
        u, n = v.X * cos(a) + v.Z * sin(a), -v.X * sin(a) + v.Z * cos(a)
        d = np.minimum((L - u) * w / (L - w * .7) - np.abs(n), u + .02)
        v.add(v.meet(np.broadcast_to(np.minimum(.012 + .35 * d, .055) + (v.Y + .285), v.F.shape) * 1.0, np.broadcast_to(np.minimum(d, -.27 - v.Y), v.F.shape), 0))
    return v.mesh()


def compass_needle(vox=.018):
    v = Clay((-.95, .95), (-.44, -.30), (-.95, .95), vox)
    a = math.radians(62)
    c, s = cos(a), sin(a)
    v.add(v.plate([(.86 * c, .86 * s), (-.085 * s, .085 * c), (.085 * s, -.085 * c)], .020, y=-.37)), v.add(v.rody(0, 0, .10, -.42, -.32, .02))
    return v.mesh()


def compass_tail(vox=.018):
    v = Clay((-.95, .95), (-.44, -.30), (-.95, .95), vox)
    a = math.radians(242)
    c, s = cos(a), sin(a)
    v.add(v.plate([(.80 * c, .80 * s), (-.085 * s, .085 * c), (.085 * s, -.085 * c)], .018, y=-.365))
    return v.mesh()


# ================================================================ what goes on a gun: x ahead, y left, z up
def filter_can():
    """Three filters off three masks, screwed together with holes through them. Whatever comes out of the end has been breathed already."""
    P = [(0, .44), (0, .78), (.10, .84), (.62, .84), (.70, .78)]
    x = .70
    for _ in range(3):
        P += [(x + .06, .78), (x + .12, 1.06), (x + .22, 1.14), (x + .44, 1.14), (x + .48, 1.07), (x + .64, 1.07), (x + .68, 1.14), (x + .90, 1.14), (x + .96, 1.07), (x + 1.12, 1.07), (x + 1.16, 1.14), (x + 1.36, 1.14), (x + 1.46, 1.04), (x + 1.50, .78)]
        x += 1.56
    P += [(x + .02, .74), (x + .02, .44)]
    return bush(P, n=80)


def filter_hose():
    out = [bush([(5.36, .44), (5.36, .92), (5.42, .98), (5.56, .98), (5.62, .92), (5.62, .44)], n=72)]
    return join(out + [bush([(.70 + 1.56 * k + d, .60), (.70 + 1.56 * k + d, .88), (.70 + 1.56 * k + d + .05, .88), (.70 + 1.56 * k + d + .05, .60)], n=60) for k in range(3) for d in (-.02,)])


def filter_studs():
    out = [balls([(5.62, .70 * cos(a), .70 * sin(a)) for a in np.arange(12) * pi / 6], .065, 8)]
    for k in range(10):                                                                              # the collar's knurls
        a = 2 * pi * k / 10
        out.append(tube([(.14, .85 * cos(a), .85 * sin(a)), (.58, .85 * cos(a), .85 * sin(a))], .045, 8))
    return join(out)


FLAK_Z = 2.15


def flak_sight(vox=None):
    """The spider's web off a flak gun: lay the plane on the right ring and pull. Its middle is empty; the bead is on the front post."""
    out = []
    for r, w in ((1.42, .068), (.92, .042), (.42, .042)):
        t = np.linspace(0, 2 * pi, 72, endpoint=False)
        out.append(tube(np.c_[0 * t + .9, r * np.cos(t), FLAK_Z + r * np.sin(t)], w, 10, close=True))
    for k in range(8):
        a = pi / 4 * k
        out.append(tube([(.9, r * cos(a), FLAK_Z + r * sin(a)) for r in (.42, 1.42)], .030, 8))
    v = Clay((-1.75, 1.45), (-.60, .60), (-.05, 1.0), .024)
    v.add(v.box((-1.60, 1.30), (-.42, .42), (0, .22), .05)), v.add(v.worm([(.9, 0, .15), (.9, 0, .74)], [.17, .10]), .06), v.add(v.worm([(-1.3, 0, .15), (-1.3, 0, .60)], [.14, .08]), .05)
    for x in (-.75, 0, .42):
        v.cut(v.rody(x, .11, .055, -9, 9), .01), v.cut(v.box((x - .17, x + .17), (-.25, .25), (.16, 9), .03), .02)
    out.append(v.mesh())
    t = np.linspace(0, 2 * pi, 40, endpoint=False)
    out.append(tube(np.c_[0 * t - 1.3, .185 * np.cos(t), FLAK_Z + .185 * np.sin(t)], .050, 10, close=True)), out.append(tube([(-1.3, 0, .5), (-1.3, 0, FLAK_Z - .19)], .050, 10))
    return join(out)


def flak_bead():
    return join([ball((.9, 0, FLAK_Z), .070, 12), tube([(.9, 0, FLAK_Z - .42), (.9, 0, FLAK_Z - .05)], .022, 8)])


_LAMP = dict(to=(.1, 1.72, -.35), scale=.86)


def side_lantern():
    return at(lantern_frame(), **_LAMP)


def side_light():
    return at(lantern_light(), **_LAMP)


def side_bracket(vox=.026):
    v = Clay((-.95, 1.15), (-.05, 2.15), (.55, 2.05), vox)
    v.add(v.box((-.72, .92), (0, .26), (.70, 1.36), .07))
    v.add(v.worm(C3((.1, .15, 1.05), (.1, .75, 1.22), (.1, 1.32, 1.62), (.1, 1.66, 1.78), (.1, 1.90, 1.70), (.1, 1.98, 1.48)), .105), .05)
    v.add(v.worm(C3((.1, .18, .78), (.1, .52, .92), (.1, .86, 1.24)), .07), .04)
    for x in (-.50, .70):
        v.add(v.egg((x, .27, 1.03), (.13, .08, .13)), .01), v.cut(v.box((x - .11, x + .11), (.32, 9), (1.01, 1.05)), .005)
    return at(v.mesh(), (0, 0, -.12))


def moon_pointer(vox=.024):
    """The Protonenflinte's aiming tube: ribs in front, a green eye, a green thread."""
    v = Clay((-1.95, 2.35), (-.05, 1.85), (-.95, .95), vox)
    y = 1.05
    v.add(v.rodx(y, 0, .60, -1.80, .75, .10)), v.add(v.rodx(y, 0, .40, .6, 2.20, .04))
    for k in range(6):
        v.add(v.rodx(y, 0, .53, .88 + k * .20, .98 + k * .20, .02), .01)
    v.add(v.rodx(y, 0, .54, 2.08, 2.26, .03)), v.cut(v.rodx(y, 0, .32, 1.92, 9), .02), v.cut(v.rodx(y, 0, .34, -9, -1.70), .02)
    v.add(v.box((-1.30, .30), (0, .75), (-.32, .32), .06), .05), v.add(v.box((-1.45, .50), (0, .20), (-.52, .52), .05), .04)
    v.cut(v.box((-1.20, -.20), (y + .50, 9), (-.17, .17), .03), .02)
    v.add(v.box((-1.0, -.4), (y - .16, y + .16), (.55, .72), .04), .02)
    for s in (1, -1):
        v.cut(v.box((.02, .52), (y + .38, 9), (s * .17 - .035, s * .17 + .035), .01), .01)
    return v.mesh()


def pointer_glow():
    v = Vol((-1.25, .1), (1.4, 1.7), (-.2, .2), .02)
    for k in range(6):
        v.add(v.box((-1.13 + k * .152, -1.03 + k * .152), (1.50, 1.60), (-.12, .12), .01))
    return join([v.mesh(), turned([(1.95, 0), (1.95, .31), (2.02, .26), (2.07, .12), (2.08, 0)], (0, 1.05, 0), n=36), ball((-1.72, 1.05, 0), .20, 14)])


_NEB = dict(to=(1.2, 0, -1.72), scale=1.0)


def little_neb():
    return at(at(_six(5.2), turn=(0, 0, 0)), **_NEB)


def neb_hull(vox=.030):
    a = at(_clamps(xs=(-1.30, 1.10)), **_NEB)
    v = Clay((-1.2, 3.4), (-.75, .75), (-1.3, .05), vox)
    v.add(v.box((-.85, 3.10), (-.46, .46), (-.30, 0), .06))
    for x in (-.10, 2.30):
        v.add(v.box((x - .32, x + .32), (-.36, .36), (-.75, -.1), .08), .06)
    for x in (.62, 1.10, 1.58):
        v.cut(v.rody(x, -.15, .09, -9, 9), .02)
    return join([a, v.mesh()])


def neb_noses():
    return at(_noses(5.2, ()), **_NEB)


def under_spade():
    return at(_spade(), (2.65, 0, -.98), (0, 0, 0))


def under_haft():
    return at(turned([(-3.05, 0), (-3.05, .22), (-2.98, .27), (-1.45, .235), (-1.2, .20), (-1.2, 0)], (0, 0, .04), n=36), (2.65, 0, -.98))


def under_clamp(vox=.026):
    v = Clay((-.95, 2.0), (-.65, .65), (-1.45, .05), vox)
    v.add(v.box((-.75, 1.75), (-.44, .44), (-.24, 0), .06))
    for x in (-.15, 1.15):
        v.add(v.rodx(0, -.94, .42, x - .25, x + .25, .05), .05), v.add(v.box((x - .22, x + .22), (-.28, .28), (-.80, -.1), .06), .06)
        v.cut(v.rodx(0, -.94, .245 if x < 1 else .285, -9, 9))
        v.add(rod(v, (x, -.52, -.55), (x, .52, -.55), .085, .02), .01)
    return v.mesh()


_CELL = dict(to=(0, 0, -1.30), turn=(0, 90, 0), scale=1.05)


def mag_cell():
    v = Vol((-1.05, 1.05), (-.75, .75), (-.80, .30), .028)
    v.add(v.box((-.90, .90), (-.60, .60), (-.50, .22), .08)), v.cut(v.box((-.74, .74), (-.44, .44), (.02, 9), .04), .03)
    return join([at(moon_cell(), **_CELL), v.mesh()])


def mag_glow():
    return at(cell_window(), **_CELL)


_HANG = dict(to=(0, .20, -3.15), turn=(0, 0, 90), scale=.62)


def charm_scorpion():
    return at(_scorpion(), **_HANG)


def charm_eyes():
    return at(scorpion_eyes(), **_HANG)


def charm_chain():
    return join([chain([(0, .20, .0), (.05, .20, -1.95)], .34, .046)])


# name: (its solid, its material on the sheet, how dirty 0..1)
SHEET = dict(gas_mask=(gas_mask, 'mask_rubber', 0), lantern=(lantern_frame, 'lantern_copper', 0), rocket_ring=(rocket_ring, 'rocket_bronze', 0), dive_tanks=(dive_tanks, 'diver_orange', 0), grapnel=(grapnel, 'works_grey', 0), flak_shell=(flak_shell, 'shell_brass', 0),
             taped_charge=(taped_charge, 'pack_canvas', 0), arc_window=(arc_window, 'works_grey', 0), pyro_can=(pyro_can, 'hazard_steel', 0), shock_tongs=(lambda: at(shock_tongs(), turn=(0, 0, 0)), 'hazard_steel', 0), field_radio=(field_radio, 'ambush_paint', 0), moon_saucer=(moon_saucer, 'moon_hull', 0),
             scorpion=(_scorpion, 'works_grey', 0), moon_cell=(moon_cell, 'moon_hull', 0), padlock=(padlock, 'bunker_rust', 0), spade=(spade_head, 'bunker_rust', 0), wailer=(wailer, 'soul_fire', 0), agony_blade=(_up(_agony), 'agony_steel', 0),
             field_compass=(field_compass, 'lantern_copper', 0))
WITH = dict(gas_mask=[('mask_can', lambda: mask_can()[0], 'ambush_paint'), ('mask_holes', lambda: mask_can()[1], 'xray_film'), ('mask_glass', lambda: mask_glass()[0], 'xray_film'), ('mask_rims', lambda: mask_glass()[1], 'works_grey'), ('mask_straps', mask_straps, 'pack_canvas')],
            lantern=[('lantern_light', lantern_light, 'oil_light')], rocket_ring=[('rocket_clamps', rocket_clamps, 'works_grey'), ('rocket_noses', rocket_noses, 'minen_red')], dive_tanks=[('dive_straps', dive_straps, 'works_grey'), ('dive_hose', dive_hose, 'mask_rubber')],
            grapnel=[('grapnel_rope', grapnel_rope, 'rope_hemp')], flak_shell=[('flak_head', flak_head, 'works_grey'), ('flak_marks', flak_marks, 'minen_red'), ('flak_fuse', flak_fuse, 'lantern_copper')],
            taped_charge=[('charge_straps', charge_straps, 'mask_rubber'), ('charge_clock', charge_clock, 'works_grey'), ('charge_face', lambda: at(charge_face(), (-.16, -.85, 0), FWD), 'moon_lamp'), ('charge_wires', charge_wires, 'minen_red')],
            arc_window=[('arc_pane', arc_pane, 'arc_glass')], pyro_can=[('pyro_neck', pyro_neck, 'works_grey')], shock_tongs=[('shock_jaws', shock_jaws, 'works_grey'), ('shock_arc', shock_arc, 'moon_lamp')],
            field_radio=[('radio_scale', radio_scale, 'news_paper'), ('radio_ticks', radio_ticks, 'xray_film'), ('radio_lamps', radio_lamps, 'alarm_lamp'), ('radio_mast', radio_mast, 'works_grey')], moon_saucer=[('saucer_dome', saucer_dome, 'moon_lamp'), ('saucer_lamps', saucer_lamps, 'alarm_lamp')],
            scorpion=[('scorpion_eyes', scorpion_eyes, 'alarm_lamp')], moon_cell=[('cell_window', cell_window, 'moon_lamp')], padlock=[('padlock_bow', padlock_bow, 'works_grey'), ('padlock_flap', padlock_flap, 'works_grey')], spade=[('spade_haft', spade_haft, 'beech_ply')],
            wailer=[('wailer_dark', wailer_dark, 'xray_film')], agony_blade=[('agony_quillons', _up(_quillons), 'lantern_copper'), ('agony_horns', _up(_horns), 'works_grey'), ('agony_fire', _up(agony_fire), 'soul_fire')],
            field_compass=[('compass_card', compass_card, 'news_paper'), ('compass_star', compass_star, 'xray_film'), ('compass_needle', compass_needle, 'minen_red'), ('compass_tail', compass_tail, 'works_grey')])

# what this mod puts on a gun. fires: its own Nebelwerfer's rocket, so its set needs the mod under it
ATTACH = dict(
    FilterCan=dict(tag='Gas Mask Filters', place='muzzle', size=2, does=dict(quiet=.75, kick=.92, long=5.6), parts=[('cans', filter_can, 'ambush_paint', 0.0), ('hose', filter_hose, 'mask_rubber', 0.0), ('studs', filter_studs, 'works_grey', 0.0)]),
    FlakSight=dict(tag='Flak Ring Sight', place='top', size=2, does=dict(sight=(0, 0, FLAK_Z), spread=.85), parts=[('web', flak_sight, 'works_grey', 0.0), ('bead', flak_bead, 'alarm_lamp', 0.0)]),
    StormLantern=dict(tag='Storm Lantern', place='side', size=2, does=dict(light=1), parts=[('frame', side_lantern, 'lantern_copper', 0.0), ('glass', side_light, 'oil_light', 0.0), ('bracket', side_bracket, 'works_grey', 0.0)]),
    MoonPointer=dict(tag='Moon Base Pointer', place='side', size=1, does=dict(laser=1), parts=[('tube', moon_pointer, 'moon_hull', 0.0), ('glow', pointer_glow, 'moon_lamp', 0.0)]),
    LittleNebel=dict(tag='Little Nebelwerfer', place='under', size=3, does=dict(fires='NebRocket', ammo='NebAmmo', use=1, wait=45), parts=[('tubes', little_neb, 'rocket_bronze', 0.0), ('frame', neb_hull, 'works_grey', 0.0), ('rockets', neb_noses, 'minen_red', 0.0)]),
    TheShovel=dict(tag='The Shovel!', place='under', size=2, does=dict(blade=95), parts=[('head', under_spade, 'bunker_rust', 0.0), ('haft', under_haft, 'beech_ply', 0.0), ('clamp', under_clamp, 'works_grey', 0.0)]),
    MoonCell=dict(tag='Moon Base Cell', place='magazine', size=2, does=dict(more=25), parts=[('cell', mag_cell, 'moon_hull', 0.0), ('glow', mag_glow, 'moon_lamp', 0.0)]),
    Scorpion=dict(tag='Clockwork Scorpion', place='charm', size=1, does={}, parts=[('body', charm_scorpion, 'works_grey', 0.0), ('eyes', charm_eyes, 'alarm_lamp', 0.0), ('chain', charm_chain, 'lantern_copper', 0.0)]))
