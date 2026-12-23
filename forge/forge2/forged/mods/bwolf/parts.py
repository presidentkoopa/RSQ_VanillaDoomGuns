"""Brutal Wolfenstein II's own fittings: what its guns, cells, warheads and trophies would be made of and hung with. Only this mod's: the classic castle's are in wolf/. In cm, facing -y, up +z,
middle at 0; the ATTACH ones stand the way mounts.py says, x to the muzzle.

    from forge2.forged.mods.bwolf import parts as P
    P.axe()  P.cell()  ...                each gives (v, f, bends) for solids.save"""
import math

import numpy as np

from ...kit.bin import at, shell, tube
from ...kit.ornament import Board
from ...kit.solids import join, spline
from ..clay import Clay
from ..relief import relief
from ..turning import Lathe, ball, rope
from . import carving as K

C3 = lambda *P, n=7: spline(np.asarray(P, float), n)
LIN = np.linspace


# ================================================================ the axe a suit of armour lets go of
_EDGE = K.S((2.05, 2.35), (2.55, 1.10), (2.62, 0), (2.45, -1.25), (1.80, -2.55))


def axe(vox=.030):
    """Its head: a long bearded blade one side, a broken-off beak the other, a socket for the haft right through it, steps ground down to the edge."""
    v = Clay((-2.6, 2.9), (-.75, .75), (-2.8, 2.7), vox)
    out = [*_EDGE, *K.S((1.80, -2.55), (1.05, -1.55), (.62, -.78)), (-.45, -.70), *K.S((-.70, -.62), (-1.60, -.55), (-2.35, -1.10)), *K.S((-2.35, -1.10), (-2.0, -.10), (-1.45, .42)), (-1.10, .62), (-.45, .72), *K.S((.55, .78), (1.20, 1.50), (2.05, 2.35))]
    x = v.x[:, None, None]
    t = np.interp(v.x, [-2.4, -1.2, -.6, .6, 1.1, 1.6, 2.1, 2.6], [.05, .20, .34, .34, .24, .17, .10, .015]).astype(np.float32)
    d = v.side(out)
    v.add(v.meet(np.broadcast_to(t[:, None, None] - np.abs(v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .03))
    v.add(v.capsule((0, 0, -1.15), (0, 0, 1.15), .56), .10)
    v.cut(v.box((-9, 9), (-9, 9), (1.05, 9))), v.cut(v.box((-9, 9), (-9, 9), (-9, -1.05)))
    v.cut(v.capsule((0, 0, -9), (0, 0, 9), .36))
    for s in (1, -1):                                                                        # the grinds, and a bar with three rivets
        v.cut(v.worm(np.c_[_EDGE[:, 0] - .62, np.full(len(_EDGE), s * .19), _EDGE[:, 1] * .84], .045), .02)
        for z in (-.62, 0, .62):
            v.add(v.egg((0, s * .55, z), (.15, .10, .15)), .03)
        for a, b in (((1.0, .55), (1.75, 1.20)), ((1.0, .05), (1.85, .15)), ((.95, -.45), (1.65, -1.05))):
            v.cut(v.worm([(a[0], s * .27, a[1]), (b[0], s * .17, b[1])], [.06, .03]), .02)
    for z, r in ((1.62, .17), (-.55, .13), (-1.72, .20)):                                         # nicks: it has met helmets
        i = np.argmin(np.abs(_EDGE[:, 1] - z))
        v.cut(v.egg((_EDGE[i, 0] + .02, 0, z), (r, .4, r * .8)), .01)
    return v.mesh()


def axe_haft(vox=.030):
    v = Lathe((-.6, .6), (-.6, .6), (-3.4, 1.7), vox)
    v.add(v.spin([(-3.3, 0), (-3.3, .30), (-3.1, .36), (-2.9, .30), (-1.0, .33), (1.15, .345), (1.45, .31), (1.5, 0)], 'z'))
    for z in LIN(-2.75, -1.35, 8):
        v.add(v.worm(np.c_[.31 * np.cos(LIN(0, 6.3, 26)), .31 * np.sin(LIN(0, 6.3, 26)), z + .07 * LIN(0, 1, 26)], .055), .02)
    return v.mesh()


# ================================================================ Tesla cells
def _cage(x0=-1.9, x1=1.9, r=.86, vox=.028, z=0.0):
    v = Lathe((x0 - .7, x1 + .7), (-r * 1.75, r * 1.55), (z - r * 1.5, z + r * 1.6), vox)
    for a, b, s in ((x0 - .55, x0 + .28, 1), (x1 - .28, x1 + .55, -1)):                              # caps, stepped, with cooling rings
        P = [(a, 0), (a, r * .72), (a + .12, r * .84)] if s > 0 else [(a, 0), (a, r * 1.05)]
        P += [(b, r * 1.05), (b, 0)] if s > 0 else [(b - .12, r * .84), (b, r * .72), (b, 0)]
        v.add(v.spin(P, at=(0, 0, z)))
    for x in (x0 - .30, x0 - .05, x1 + .05, x1 + .30):
        v.add(v.spin([(x - .06, 0), (x - .06, r * 1.20), (x + .06, r * 1.20), (x + .06, 0)], at=(0, 0, z)))
    for a in (30, 150, 270):
        q = math.radians(a)
        y, w = r * 1.05 * math.cos(q), r * 1.05 * math.sin(q)
        v.add(v.capsule((x0, y, z + w), (x1, y, z + w), .105), .04)
    v.add(v.box((x0 + .2, x1 - .2), (-r * 1.45, -r * .95), (z - .42, z - .10), .05), .04)               # the bar its three prongs come off
    return v


def cell():
    v = _cage()
    v.cut(v.rodx(0, 0, .70, -1.86, 1.86))
    return v.mesh()


def cell_glass(x0=-1.86, x1=1.86, r=.69, z=0.0):
    v = Lathe((x0 - .1, x1 + .1), (-.8, .8), (z - .8, z + .8), .026)
    v.add(v.spin([(x0, 0), (x0, r), (x1, r), (x1, 0)], at=(0, 0, z)))
    return v.mesh()


def cell_prongs(z=-.26, y=-1.62):
    """Three flat contacts, as on the counter's picture: they light before the tube does."""
    v = Clay((-1.7, 1.7), (y - .3, -.9), (z - .3, z + .3), .022)
    for x in (-1.05, 0, 1.05):
        v.add(v.box((x - .22, x + .22), (y - .08, -1.15), (z - .10, z + .10), .04))
    return v.mesh()


# ================================================================ warheads and rockets
_HEAD = [(-2.4, 0), (-2.4, 1.28), (-2.25, 1.44), (-1.95, 1.44), (-1.85, 1.34), (-1.35, 1.34), (-1.25, 1.46), (-.95, 1.46), (-.85, 1.38), (.35, 1.38), (.45, 1.46), (.62, 1.46), (.74, 1.36), (1.30, 1.10), (1.75, .70), (1.98, .34), (2.02, 0)]


def _warhead():
    """A Panzerfaust's head: blunt nose, a leather band round its waist, a row of vents low down with the fire showing."""
    v = Lathe((-1.65, 1.65), (-1.65, 1.65), (-2.6, 2.2), .032)
    v.add(v.spin(_HEAD, 'z'))
    for i in range(14):
        a = i * 2 * math.pi / 14
        v.cut(v.capsule((1.20 * math.cos(a), 1.20 * math.sin(a), -1.60), (1.8 * math.cos(a), 1.8 * math.sin(a), -1.60), .145), .02)
    v.cut(v.worm([(-1.1, -.95, 1.05), (-.4, -1.18, 1.22), (.4, -1.15, 1.02)], .03))
    return v.mesh()


def warhead_band():
    v = Lathe((-1.65, 1.65), (-1.65, 1.65), (-1.2, .7), .03)
    v.add(v.spin([(-.78, 1.30), (-.78, 1.47), (.30, 1.47), (.30, 1.30)], 'z'))
    v.add(v.box((.04, .92), (-1.64, -1.28), (-.60, .12), .08), .02).cut(v.box((.20, .76), (-9, -1.47), (-.44, -.04), .04), .02)          # a frame buckle with its tongue: two crossed bars read as a medal
    v.add(v.capsule((.10, -1.60, -.24), (.86, -1.60, -.24), .055), .02)
    return v.mesh()


def warhead_fire():
    v = Lathe((-1.4, 1.4), (-1.4, 1.4), (-2.0, -1.2), .035)
    v.add(v.spin([(-1.80, 1.02), (-1.80, 1.24), (-1.40, 1.24), (-1.40, 1.02)], 'z'))
    return v.mesh()


def rocket():
    """The one that comes at you: black canisters clamped nose to tail, fins on the second. Along x."""
    v = Lathe((-2.4, 2.6), (-1.2, 1.2), (-1.2, 1.2), .028)
    v.add(v.spin([(-2.2, 0), (-2.2, .50), (-1.95, .62), (-1.7, .62), (-1.6, .74), (-.9, .74), (-.8, .64), (-.3, .64), (-.2, .74), (.7, .74), (.8, .64), (1.0, .64), (1.1, .72), (1.5, .72), (1.75, .42), (1.80, .30), (2.2, .26), (2.36, .12), (2.38, 0)]))
    v.cut(v.spin([(-2.4, 0), (-2.4, .46), (-1.95, .26), (-1.9, 0)]))
    for a in (45, 135, 225, 315):
        q = math.radians(a)
        for r0, r1 in ((.62, 1.12),):
            v.add(v.capsule((-1.62, r0 * math.cos(q), r0 * math.sin(q)), (-1.95, r1 * math.cos(q), r1 * math.sin(q)), .075), .03).add(v.capsule((-1.95, r1 * math.cos(q), r1 * math.sin(q)), (-1.35, r1 * math.cos(q), r1 * math.sin(q)), .065), .03).add(v.capsule((-1.35, r1 * math.cos(q), r1 * math.sin(q)), (-.95, r0 * math.cos(q), r0 * math.sin(q)), .065), .03)
    return v.mesh()


def rocket_clamps():
    v = Lathe((-1.5, 1.2), (-1.0, 1.0), (-1.0, 1.2), .026)
    for x in (-.55, .90):
        v.add(v.spin([(x - .15, .60), (x - .15, .82), (x + .15, .82), (x + .15, .60)]))
        v.add(v.box((x - .11, x + .11), (-.20, .20), (.74, 1.02), .03), .03)
    return v.mesh()


def rocket_fire():
    v = Lathe((-2.6, -1.8), (-.6, .6), (-.6, .6), .024)
    v.add(v.spin([(-2.16, 0), (-2.14, .40), (-1.96, .25), (-1.94, 0)]))
    return v.mesh()


# ================================================================ grips, boxes, clips
_GRIP = [*K.S((-1.05, 1.75), (-.2, 1.95), (1.00, 1.80)), *K.S((1.12, 1.55), (.62, .10), (.28, -1.75)), *K.S((.10, -1.95), (-.9, -2.0), (-1.75, -1.80)), *K.S((-1.85, -1.55), (-1.55, .10), (-1.22, 1.35))]


def grip():
    """The P38's: ribs rolled into red bakelite, a hollow for the screw. A left cheek; mirror it for the right."""
    b = Board((-2.1, 1.4), (-2.2, 2.15), 110)
    m = K._new(b)
    for i in range(12):
        z = -1.72 + i * .275
        K._line(b, m, K.S((-2.0, z - .10), (-.4, z + .03), (1.3, z + .16)), .185)
    K._dot(b, m, (-.42, .12), .36, 0)
    b.raised = m.astype(np.float32) / 255 * b.fill(_GRIP)
    v, f, k = relief(b, _GRIP, .30, .11, full=.09, rim=.14, vox=.022, round_=.10)
    return v, f, k


def grip_screw():
    v = Lathe((-.4, .4), (-.6, .1), (-.4, .4), .014)
    v.add(v.spin([(-.42, 0), (-.42, .20), (-.38, .25), (-.1, .25), (-.1, 0)], 'y')).cut(v.box((-.32, .32), (-9, -.36), (-.03, .03)))
    return at(v.mesh(), (-.42, 0, .12), (0, 25, 0))


def beltbox(vox=.034):
    """The machine gun's box: pressed sides, a hinged lid left a finger open, a wire catch."""
    v = Clay((-2.5, 2.5), (-1.3, 1.3), (-1.9, 2.1), vox)
    v.add(v.box((-2.2, 2.2), (-1.0, 1.0), (-1.7, 1.25), .16)).cut(v.box((-2.05, 2.05), (-.86, .86), (-1.5, 2), .08))
    for s in (1, -1):
        for x0, x1 in ((-1.85, -.15), (.15, 1.85)):
            v.cut(v.meet(v.box((x0, x1), tuple(sorted((s * .93, s * 2))), (-1.35, .80), .12), v.F * 0 + 9), .06)
            v.add(v.box((x0 + .22, x1 - .22), tuple(sorted((s * .85, s * 1.0))), (-1.10, .55), .10), .05)
    for z in (-1.7,):
        v.add(v.box((-2.28, 2.28), (-1.08, 1.08), (z - .02, z + .16), .05), .03)
    v.add(v.box((2.15, 2.36), (-.35, .35), (.2, .95), .05), .03)
    return v.mesh()


def beltbox_lid():
    v = Clay((-2.5, 2.5), (-1.3, 1.3), (-.4, .6), .032)
    v.add(v.box((-2.28, 2.28), (-1.08, 1.08), (-.12, .22), .08)).add(v.box((-1.7, 1.7), (-.6, .6), (.1, .30), .10), .06).cut(v.box((-2.1, 2.1), (-.92, .92), (-1, .05), .03))
    v.add(v.capsule((-2.25, -.8, 0), (-2.25, .8, 0), .13), .03)
    return at(v.mesh(), (0, 0, 1.52), (0, -7, 0))


def beltbox_rounds():
    """The belt coming out of it, over the lip."""
    P = C3((-1.6, 0, .75), (-.6, 0, 1.18), (.5, 0, 1.30), (1.6, 0, 1.36), (2.35, 0, 1.45), (2.75, 0, 1.15), (2.80, 0, .55), n=5)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    out = []
    for q in np.arange(.05, s[-1], .36):
        c = np.array([np.interp(q, s, P[:, i]) for i in range(3)])
        out.append(tube([c + (0, .62, 0), c + (0, -.30, 0), c + (0, -.42, 0)], [.15, .15, .11], m=12))
        out.append(tube([c + (0, -.42, 0), c + (0, -.62, 0), c + (0, -.80, 0)], [.105, .085, .02], m=12))
    return join(out)


def shells():
    """Five red ones, brass down, as the counter shows them."""
    out = []
    for i in range(5):
        out.append(tube([((i - 2) * .92, 0, -.95), ((i - 2) * .92, 0, 1.28), ((i - 2) * .92, 0, 1.42)], [.42, .42, .34], m=28))
    return join(out)


def shells_brass():
    out = []
    for i in range(5):
        x = (i - 2) * .92
        out.append(tube([(x, 0, -1.55), (x, 0, -1.47)], [.50, .50], m=28)), out.append(tube([(x, 0, -1.47), (x, 0, -.80)], [.435, .435], m=28))
    return join(out)


def shells_card():
    v = Clay((-2.7, 2.7), (-.75, .75), (-.7, .75), .028)
    v.add(v.box((-2.42, 2.42), (-.58, .58), (-.45, .42), .07))
    for i in range(5):
        v.cut(v.capsule(((i - 2) * .92, 0, -3), ((i - 2) * .92, 0, 3), .40))
    v.cut(v.box((-9, 9), (.46, 9), (-9, 9)))
    for x in (-1.38, -.46, .46, 1.38):
        v.cut(v.capsule((x, -.70, -1), (x, -.70, 1), .10), .02)
    return v.mesh()


# ================================================================ what is thrown, worn and carried
def potato(vox=.030):
    """The stick grenade: a tin head with a clip on its side, turned handle, cap hanging by its cord."""
    v = Lathe((-.95, .95), (-.95, .95), (.75, 2.75), vox)
    v.add(v.spin([(.95, 0), (.95, .34), (1.05, .74), (1.15, .80), (2.35, .80), (2.47, .74), (2.52, .66), (2.52, 0)], 'z'))
    for z in (1.22, 2.28):
        v.add(v.spin([(z - .05, .7), (z - .05, .85), (z + .05, .85), (z + .05, .7)], 'z'), .02)
    v.add(v.box((-.18, .18), (-.96, -.75), (1.30, 2.05), .04), .03)
    return v.mesh()


def potato_stick():
    v = Lathe((-.6, .6), (-.6, .6), (-2.7, 1.1), .028)
    v.add(v.spin([(-2.35, 0), (-2.35, .34), (-2.2, .40), (-1.95, .36), (-1.6, .30), (.3, .28), (.8, .33), (1.0, .33), (1.0, 0)], 'z')).cut(v.spin([(-2.6, 0), (-2.6, .22), (-2.0, .22), (-2.0, 0)], 'z'))
    return v.mesh()


def potato_cord():
    P = C3((0, 0, -2.0), (0, -.02, -2.55), (.35, -.12, -2.70), (.72, -.22, -2.25), (.70, -.30, -1.65))
    return join([rope(P, .075, m=7), ball((.70, -.32, -1.55), .20, 14)])


def helmet(vox=.036):
    """The one with the flared rim, off a man who does not need it: a hole in it, front to back."""
    v = Clay((-2.3, 2.3), (-2.6, 2.5), (-1.7, 1.9), vox)
    a = np.arctan2(v.X, -v.Y)
    flare = np.interp(np.abs(a), [0, .5, 1.2, 2.0, 3.15], [.42, .34, .30, .62, .80]).astype(np.float32)
    low = np.interp(np.abs(a), [0, .7, 1.25, 2.0, 3.15], [-.10, -.12, -.72, -1.02, -1.05]).astype(np.float32)
    k = np.clip((low + .62 - v.Z) / .62, 0, 1) ** 2                                               # the rim turns out along its own edge, visor and all
    grow = np.broadcast_to(flare * k, v.F.shape)
    dome = v.egg((0, 0, -.05), (1.62, 1.92, 1.72))
    v.add(np.minimum(dome + grow, 9))
    v.cut(np.minimum(v.egg((0, 0, -.12), (1.50, 1.80, 1.60)) + grow, 9))
    v.cut(np.broadcast_to(low - v.Z, v.F.shape), .02)
    P = np.c_[np.sin(LIN(-math.pi, math.pi, 90)), -np.cos(LIN(-math.pi, math.pi, 90))]
    for s in (1, -1):
        v.add(v.egg((s * 1.60, -.05, .28), (.13, .16, .16)), .04)
    v.cut(v.capsule((.55, -3, .62), (.35, 0, .55), .16), .02).cut(v.capsule((.30, 0, .55), (-.2, 3, .30), .26), .04)
    return v.mesh()


def key(vox=.024):
    """The gold one: a bow like a clover with a face on it, a long stem, teeth like a street plan."""
    v = Clay((-1.4, 1.4), (-.45, .45), (-2.5, 2.5), vox)
    for x, z in ((0, 1.85), (-.58, 1.25), (.58, 1.25)):
        v.add(v.rody(x, z, .56, -.16, .16, .08), .06)
    for x, z in ((0, 1.85), (-.58, 1.25), (.58, 1.25)):
        v.cut(v.rody(x, z, .27, -1, 1, 0), .03)
    v.add(v.capsule((0, 0, .9), (0, 0, -2.15), .20), .05)
    for z in (.62, .40, -1.05):
        v.add(v.egg((0, 0, z), (.30, .30, .10)), .03)
    v.add(v.box((0, 1.05), (-.10, .10), (-2.15, -1.25), .02), .02)
    for x0, x1, z0, z1 in ((.45, .62, -1.72, -1.0), (.80, 1.3, -1.52, -1.38), (.30, .75, -2.3, -2.02), (.80, 1.3, -1.90, -1.76)):
        v.cut(v.box((x0, x1), (-1, 1), (z0, z1)))
    return v.mesh()


def scream(vox=.030):
    """The hell guard: bald, brown, jaw off its hinge. The red is behind the eyes."""
    v = Clay((-1.8, 1.8), (-1.7, 1.5), (-2.25, 2.1), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .75), (1.20, 1.22, 1.15)))
    v.add(v.egg((0, -.35, -.15), (1.00, .85, .85)), .25)
    v.add(v.egg((0, -.42, -1.10), (.80, .72, .80)), .25)
    v.add(w(C3((.08, -1.18, .42), (.45, -1.22, .62), (.92, -.85, .46)), LIN(.17, .13, 15)), .12)
    v.add(w(C3((.30, -1.05, -.10), (.78, -.90, -.02), (1.12, -.30, .10)), LIN(.17, .10, 15)), .12)
    v.add(e((1.20, .15, .10), (.16, .26, .34)), .06)
    v.cut(e((.46, -1.18, .22), (.29, .40, .21), turn=-14), .05)
    v.add(v.egg((0, -1.18, .02), (.17, .24, .32)), .10)
    v.cut(e((.09, -1.36, -.18), (.07, .20, .08)), .02)
    v.cut(v.egg((0, -1.05, -.98), (.50, .75, .66)), .06)
    for i in range(5):
        a = (i - 2) * .38
        v.add(v.capsule((.42 * math.sin(a), -.62 - .42 * math.cos(a), -.40), (.40 * math.sin(a), -.62 - .43 * math.cos(a), -.64), .085), .02)
        v.add(v.capsule((.38 * math.sin(a), -.62 - .42 * math.cos(a), -1.60), (.36 * math.sin(a), -.62 - .43 * math.cos(a), -1.38), .075), .02)
    for s in (1, -1):
        v.cut(v.worm(C3((s * .52, -1.05, -.38), (s * .74, -.86, -.80), (s * .66, -.80, -1.35)), .045), .04)
    for z in (1.10, 1.32):
        v.cut(v.worm(C3((-.55, -.95, z), (0, -1.10, z + .06), (.55, -.95, z)), .035), .03)
    return v.mesh()


def scream_eyes():
    return join([ball((s * .46, -.96, .22), .20, 18) for s in (1, -1)])


def scream_throat():
    v = Clay((-.6, .6), (-1.2, .2), (-1.75, -.3), .03)
    v.add(v.egg((0, -.42, -1.0), (.50, .32, .62))).add(v.worm(C3((0, -.55, -1.30), (0, -.92, -1.36), (.04, -1.12, -1.50)), [.26] * 8 + [.20] * 7), .08)
    return v.mesh()


def spearhead(vox=.028):
    """What it is all about: a leaf blade, a slot down it with a nail bound in by wire, two wings at its foot."""
    v = Clay((-1.3, 1.3), (-.5, .5), (-2.5, 2.7), vox)
    leaf = [*K.S((0, 2.55), (.42, 1.45), (.60, .45), (.34, -.65)), (.34, -.9), (-.34, -.9), *K.S((-.34, -.65), (-.60, .45), (-.42, 1.45), (0, 2.55))]
    d = v.side(leaf)
    v.add(v.meet(np.broadcast_to(np.minimum(.24, .03 + np.maximum(d, 0) * .52)[:, None, :] - np.abs(v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .02))
    v.cut(v.box((-.11, .11), (-1, 1), (-.35, 1.25), .08), .02)
    for s in (1, -1):
        v.add(v.plate([(s * .28, -.85), (s * .95, -.55), (s * 1.12, -1.15), (s * .30, -1.45)][::s], .10, .04), .04)
    v.add(v.capsule((0, 0, -.9), (0, 0, -2.3), .32), .06).cut(v.capsule((0, 0, -1.6), (0, 0, -9), .22))
    for z in (-1.55, -2.18):
        v.add(v.worm(np.c_[.33 * np.cos(LIN(0, 6.3, 26)), .33 * np.sin(LIN(0, 6.3, 26)), np.full(26, z)], .07), .02)
    return v.mesh()


def spear_nail():
    out = [tube([(0, 0, -.75), (0, 0, 1.18), (0, 0, 1.38)], [.085, .075, .01], m=10)]
    for z0 in (-.55, .05, .80):
        out += [rope(np.c_[.42 * np.cos(LIN(0, 6.3, 34)), .22 * np.sin(LIN(0, 6.3, 34)), z0 + .085 * i + .02 * LIN(0, 1, 34)], .038, m=6) for i in range(4)]
    return join(out)


# ================================================================ on a gun
def capacitor(vox=.034):
    """Tesla Muffler's cage: a cell bored through, so the shot goes down the middle of the light."""
    v = Lathe((-.8, 6.6), (-1.6, 1.6), (-1.6, 1.6), vox)
    v.add(v.spin([(-.6, 0), (-.6, 1.02), (-.3, 1.16), (.9, 1.16), (1.0, 1.05), (1.0, 0)])).add(v.spin([(5.3, 0), (5.3, 1.05), (5.4, 1.16), (6.1, 1.16), (6.35, .92), (6.35, 0)]))
    for x in (.15, .45, .75, 5.6, 5.9):
        v.add(v.spin([(x - .06, 0), (x - .06, 1.34), (x + .06, 1.34), (x + .06, 0)]))
    for i in range(6):
        q = math.radians(30 + i * 60)
        v.add(v.capsule((.9, 1.06 * math.cos(q), 1.06 * math.sin(q)), (5.4, 1.06 * math.cos(q), 1.06 * math.sin(q)), .095), .04)
    v.cut(v.spin([(1.0, .40), (1.0, .82), (5.3, .82), (5.3, .40)]))
    v.cut(v.rodx(0, 0, .42, -9, 9))
    return v.mesh()


def capacitor_glow():
    v = Lathe((.9, 5.4), (-1, 1), (-1, 1), .032)
    v.add(v.spin([(1.02, .44), (1.02, .80), (5.28, .80), (5.28, .44)]))
    return v.mesh()


def visor(vox=.030):
    """A knight's visor cut down to a sight: the pane stands in what was the eye slit."""
    v = Clay((-1.7, 1.9), (-1.75, 1.75), (-.05, 4.1), vox)
    v.add(v.box((-1.4, 1.4), (-.95, .95), (0, .42), .08)).add(v.box((-.8, .8), (-.62, .62), (.3, 1.0), .10), .08)
    r = np.hypot(v.Y, (v.Z - 2.35) * .95)
    x = v.X
    v.add(v.meet(np.broadcast_to(1.52 - r, v.F.shape), np.broadcast_to(np.minimum(x + .85, .85 + .55 * np.clip(1 - r / 1.6, 0, 1) - x), v.F.shape), .08), .06)
    v.cut(v.capsule((-9, 0, 2.35), (9, 0, 2.35), 1.12), .04)
    for s in (1, -1):
        v.add(v.rody(0, 2.35, .34, *sorted((s * 1.35, s * 1.72)), .06), .04)
        v.cut(v.box((-.24, .24), tuple(sorted((s * 1.62, s * 2))), (2.31, 2.39)))
    for i in range(7):                                                                       # its breathing holes, round the brow
        a = math.radians(30 + i * 20)
        v.cut(v.rodx(1.33 * math.cos(a), 2.35 + 1.38 * math.sin(a), .075, -9, 9), .01)
    v.add(v.plate([(-.6, 3.65), (.75, 3.70), (.20, 4.05), (-.75, 3.95)], .12, .04), .05)
    return v.mesh()


def faust(vox=.036):
    """A Panzerfaust sawn off and slung under: tube, two hangers, its leaf sight folded flat, the back end open."""
    v = Lathe((-7.2, 5.0), (-1.3, 1.3), (-3.1, .1), vox)
    c = (0, 0, -1.35)
    v.add(v.spin([(-6.9, .84), (-6.9, 1.02), (-6.5, 1.02), (-6.4, .84), (2.4, .84), (2.5, .98), (3.0, .98), (3.0, .66), (-6.9, .66)], at=c))
    for x in (-4.6, .9):
        v.add(v.spin([(x - .28, .70), (x - .28, .98), (x + .28, .98), (x + .28, .70)], at=c)).add(v.box((x - .28, x + .28), (-.42, .42), (-.72, 0), .05), .05)
    v.add(v.box((-3.4, -1.4), (-.30, .30), (-2.42, -2.05), .06), .04).add(v.capsule((-2.4, 0, -2.3), (-3.0, 0, -2.85), .13), .04)
    return v.mesh()


def under_axe():
    return at(axe(), (3.4, 0, -2.55), (0, 90, 0), scale=.95)


def under_axe_mount(vox=.032):
    v = Clay((-2.4, 4.6), (-.8, .8), (-3.0, .1), vox)
    v.add(v.capsule((-2.0, 0, -2.55), (4.2, 0, -2.55), .325))
    for x in (-1.3, 1.1):
        v.add(v.box((x - .30, x + .30), (-.40, .40), (-2.7, 0), .08), .08)
        v.add(v.rody(x, -2.0, .16, -.54, .54, .04), .03)
    v.add(v.box((-1.7, 1.5), (-.55, .55), (-.34, 0), .08), .06)
    return v.mesh()


def drum_box():
    v, f, k = beltbox()
    return at((v, f, k), (.2, 0, -1.55), (0, 0, 0), scale=1.0)


def drum_lid():
    return at(beltbox_lid(), (.2, 0, -1.55))


def drum_rounds():
    return at(beltbox_rounds(), (.2, 0, -1.55))


def side_cell():
    """A cell on a bracket: it lights where you look, and buzzes."""
    return at(cell(), (0, 1.75, .1), (180, 0, 0))


def side_cell_glass():
    return at(cell_glass(), (0, 1.75, .1), (180, 0, 0))


def side_cell_prongs():
    return at(cell_prongs(), (0, 1.75, .1), (180, 0, 0))


def side_cell_arm():
    v = Clay((-1.2, 1.2), (-.05, 1.4), (-.9, .9), .028)
    v.add(v.box((-.9, .9), (0, .32), (-.62, .62), .06)).add(v.box((-.32, .32), (.2, 1.0), (-.30, .30), .06), .06)
    for x in (-.62, .62):
        v.add(v.egg((x, .34, .36), (.12, .09, .12)), .02), v.add(v.egg((x, .34, -.36), (.12, .09, .12)), .02)
    return v.mesh()


_HANG = dict(to=(0, 0, -2.55), scale=.62)


def charm_head():
    return at(scream(), **_HANG)


def charm_eyes():
    return at(scream_eyes(), **_HANG)


def charm_throat():
    return at(scream_throat(), **_HANG)


def charm_ring():
    t = LIN(0, 2 * math.pi, 40)
    out = [tube(np.c_[.30 * np.cos(t), 0 * t, -.32 + .30 * np.sin(t)], .055, m=8, close=False)]
    out.append(rope(C3((0, 0, -.58), (.03, 0, -.95), (0, 0, -1.32)), .06, m=7))
    return join(out)


# ================================================================ read off its own guns, once the whole mod was here
def _insulator(v, a, r0, r1, x=0.0):
    """A stack of glazed skirts on a pin, standing out from the axis at angle a."""
    q = math.radians(a)
    u = np.array((0, math.sin(q), math.cos(q)))
    P = lambda r: (np.array((x, 0, 0)) + u * r)
    n = 4
    for i in range(n):
        r = r0 + (r1 - r0) * (i + .4) / n
        w = .33 - .035 * i
        al = v.X - np.float32(x)
        ra = v.Y * np.float32(u[1]) + v.Z * np.float32(u[2])
        si = np.sqrt(al ** 2 + (v.Y * np.float32(u[2]) - v.Z * np.float32(u[1])) ** 2)
        v.add(np.minimum((w - (ra - np.float32(r)) * .7) - si, .10 - np.abs(ra - np.float32(r))), .03)
    return P


def crown(vox=.034, r=1.18):
    """The Tesla gun's muzzle: six insulators round a hoop, open down the middle. Rings of it alone; pins, hoops and glow are crown_iron and crown_glow."""
    v = Lathe((-.9, .9), (-2.7, 2.7), (-2.7, 2.7), vox)
    for a in range(0, 360, 60):
        _insulator(v, a, r + .15, r + 1.10)
    return v.mesh()


def crown_iron(vox=.034, r=1.18):
    v = Lathe((-1.3, 1.3), (-2.8, 2.8), (-2.8, 2.8), vox)
    v.add(v.spin([(-.55, r - .22), (-.55, r + .02), (-.40, r + .16), (.40, r + .16), (.55, r + .02), (.55, r - .22)]))
    for x in (-.85, .85):
        v.add(v.spin([(x - .10, r - .28), (x - .10, r + .02), (x + .10, r + .02), (x + .10, r - .28)]))
    for i in range(6):
        q = math.radians(i * 60)
        y, z = math.sin(q), math.cos(q)
        v.add(v.capsule((0, y * r, z * r), (0, y * (r + 1.28), z * (r + 1.28)), .085), .03)
        v.add(v.egg((0, y * (r + 1.32), z * (r + 1.32)), (.17, .17, .17)), .03)
        q += math.radians(30)
        v.add(v.capsule((-.85, math.sin(q) * (r - .10), math.cos(q) * (r - .10)), (.85, math.sin(q) * (r - .10), math.cos(q) * (r - .10)), .10), .04)
        for x in (-.30, .30):
            v.add(v.egg((x, math.sin(q) * (r + .16), math.cos(q) * (r + .16)), (.085, .085, .085)), .02)
    return v.mesh()


def crown_glow(r=1.18):
    v = Lathe((-.9, .9), (-1.3, 1.3), (-1.3, 1.3), .032)
    for x in (-.60, 0, .60):                                                                      # three thin hoops: a lining of light would shut the hole
        v.add(v.spin([(x - .055, r - .27), (x - .055, r - .15), (x + .055, r - .15), (x + .055, r - .27)]))
    return v.mesh()


_five = [(0, 0)] + [(.92 * math.sin(math.radians(a)), .92 * math.cos(math.radians(a))) for a in range(0, 360, 72)]


def cluster(vox=.032):
    """The Leichenfaust's front end: six tubes held in two collars, each with a black mouth. Glowing glass between them (cluster_glow). Along x."""
    v = Lathe((-2.5, 2.7), (-1.7, 1.7), (-1.7, 1.7), vox)
    v.add(v.spin([(-2.35, 0), (-2.35, 1.30), (-2.15, 1.45), (-1.35, 1.45), (-1.20, 1.36), (-1.20, 0)])).add(v.spin([(-1.35, 1.2), (-1.35, 1.54), (-1.05, 1.54), (-1.05, 1.2)]))
    for y, z in _five:
        v.add(v.rodx(y, z, .34, 1.35, 2.45, .05)).add(v.rodx(y, z, .40, 2.10, 2.55, .06), .03).add(v.rodx(y, z, .37, -1.3, -.75, .04), .03)
        v.cut(v.rodx(y, z, .225, -.80, 9, 0))
    for i in range(5):
        q = math.radians(36 + i * 72)
        v.add(v.capsule((-1.2, 1.12 * math.sin(q), 1.12 * math.cos(q)), (1.7, 1.12 * math.sin(q), 1.12 * math.cos(q)), .10), .03)
    v.add(v.spin([(1.45, .98), (1.45, 1.24), (1.75, 1.24), (1.75, .98)]), .03)
    return v.mesh()


def cluster_glow():
    v = Lathe((-.9, 1.5), (-1.4, 1.4), (-1.4, 1.4), .030)
    for y, z in _five:
        v.add(v.rodx(y, z, .30, -.78, 1.38, .03)), v.cut(v.rodx(y, z, .19, -9, 9, 0))
    return v.mesh()


def nebel(vox=.034):
    """The Nebelwerfer's six barrels: brown, bored, the ends knocked bright. Its drum plate is nebel_plate. Along x."""
    v = Lathe((-2.0, 2.6), (-1.7, 1.7), (-1.7, 1.7), vox)
    for i in range(6):
        q = math.radians(i * 60)
        y, z = .98 * math.sin(q), .98 * math.cos(q)
        v.add(v.rodx(y, z, .45, -1.7, 2.35, .04)).cut(v.rodx(y, z, .32, -1.2, 9, 0), .02)
    return v.mesh()


def nebel_plate(vox=.032):
    v = Lathe((-2.4, 2.7), (-1.9, 1.9), (-2.1, 1.9), vox)
    v.add(v.spin([(-2.2, 0), (-2.2, 1.55), (-2.05, 1.68), (-1.05, 1.68), (-.95, 1.55), (-.95, 0)]))
    for x in (.45, 1.75):
        v.add(v.spin([(x - .12, .9), (x - .12, 1.52), (x + .12, 1.52), (x + .12, .9)]))
    for i in range(6):
        q = math.radians(i * 60)
        y, z = .98 * math.sin(q), .98 * math.cos(q)
        v.cut(v.rodx(y, z, .46, -1.0, 9, 0)), v.add(v.spin([(2.15, .33), (2.15, .50), (2.42, .50), (2.42, .33)], at=(0, y, z)))
        q += math.radians(30)
        v.cut(v.capsule((-1.5, 1.5 * math.sin(q), 1.5 * math.cos(q)), (-1.5, 2 * math.sin(q), 2 * math.cos(q)), .20), .03)
        v.add(v.egg((-1.5, 1.52 * math.sin(q), 1.52 * math.cos(q)), (.12, .12, .12)), .02)
    v.cut(v.rodx(0, 0, .30, -.9, 9, 0))
    return v.mesh()


def bat(vox=.026):
    """The golden bat off the treasure table: ears up, wings out in four ribs, hanging on to two rings."""
    v = Clay((-3.3, 3.3), (-.9, .6), (-1.9, 1.75), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, 0, -.10), (.46, .36, .74))).add(v.egg((0, -.20, .68), (.40, .38, .38)), .10).add(v.egg((0, -.50, .56), (.16, .20, .14)), .06)
    v.add(w(C3((.18, -.10, .92), (.36, -.06, 1.25), (.40, -.02, 1.60)), LIN(.20, .03, 15)), .05)
    v.cut(e((.15, -.55, .76), (.08, .14, .06), turn=-18), .02)
    skin = [(.30, .42), (1.0, 1.05), (1.9, 1.18), (3.05, 1.30), *K.S((3.05, 1.30), (2.70, .85), (2.62, .22)), *K.S((2.62, .22), (2.25, .42), (1.95, -.18)), *K.S((1.95, -.18), (1.55, .10), (1.18, -.48)), *K.S((1.18, -.48), (.80, -.20), (.30, -.62))]
    for s in (1, -1):
        d = v.side([(s * x, z) for x, z in skin][::s])
        y0 = np.broadcast_to((.10 - .12 * np.abs(v.X) + .035 * np.cos(np.abs(v.X) * 5)).astype(np.float32), v.F.shape)
        v.add(v.meet(np.broadcast_to(.055 - np.abs(v.Y - y0), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .02), .04)
        Y = lambda x: .10 - .12 * x - .05
        for P in (((.30, .42), (1.0, 1.05), (1.9, 1.18), (3.05, 1.30)), ((1.0, 1.05), (1.9, .80), (2.62, .22)), ((1.0, 1.05), (1.55, .50), (1.95, -.18)), ((1.0, 1.05), (1.10, .30), (1.18, -.48))):
            v.add(v.worm(C3(*[(s * x, Y(x), z) for x, z in P]), LIN(.12, .045, (len(P) - 1) * 7 + 1)), .04)
        v.add(v.worm(C3((s * .22, -.05, -.60), (s * .42, -.22, -.95), (s * .50, -.22, -1.10)), .10), .05)
        t = LIN(0, 2 * math.pi, 40)
        v.add(v.worm(np.c_[s * .52 + .27 * np.cos(t), np.full(40, -.22), -1.38 + .27 * np.sin(t)], .085), .03)
    return v.mesh()


def egg_head(vox=.030):
    """The real Panzerfaust's: a brown egg with a flat nose, a waist, and a collar that slides in the tube. Along x."""
    v = Lathe((-2.4, 2.4), (-1.5, 1.5), (-1.5, 1.5), vox)
    v.add(v.spin([(-2.2, 0), (-2.2, .52), (-1.7, .56), (-1.55, .62), (-1.35, .60), *[(x, r) for x, r in K.S((-1.35, .60), (-.55, 1.20), (.10, 1.34), (.90, 1.16), (1.70, .62))], (1.80, .50), (1.98, .48), (2.02, .40), (2.02, 0)]))
    v.cut(v.spin([(.05, 1.30), (.05, 1.6), (.13, 1.6), (.13, 1.30)])).cut(v.spin([(-1.62, .56), (-1.62, 1), (-1.55, 1), (-1.55, .56)]))
    return v.mesh()


def gauge(vox=.022):
    """The yellow dial on the Tesla gun's flank, its needle well past where it should be."""
    v = Lathe((-1.1, 1.1), (-.7, .3), (-1.5, 1.1), vox)
    v.add(v.spin([(.10, 0), (.10, .92), (-.10, .98), (-.42, .98), (-.48, .92), (-.48, .80), (-.30, .78), (-.30, 0)], 'y'))
    v.add(v.capsule((0, -.05, -.9), (0, -.05, -1.35), .22), .06)
    return v.mesh()


def gauge_dial():
    v = Lathe((-.9, .9), (-.4, -.2), (-.9, .9), .018)
    v.add(v.spin([(-.27, 0), (-.27, .77), (-.325, .77), (-.325, 0)], 'y'))
    return v.mesh()


def gauge_needle():
    v = Clay((-.9, .9), (-.5, -.3), (-.9, .9), .014)
    for i in range(9):
        a = math.radians(-130 + i * 32.5)
        v.add(v.capsule((.54 * math.sin(a), -.33, .54 * math.cos(a)), (.68 * math.sin(a), -.33, .68 * math.cos(a)), .028))
    a = math.radians(116)
    v.add(v.capsule((-.14 * math.sin(a), -.36, -.14 * math.cos(a)), (.52 * math.sin(a), -.36, .52 * math.cos(a)), .035)).add(v.egg((0, -.36, 0), (.11, .06, .11)), .02)
    return v.mesh()


# on a gun
_AHEAD = dict(to=(.95, 0, 0), scale=.86)


def muzzle_crown():
    return at(crown(), **_AHEAD)


def muzzle_crown_iron():
    """The hoop, and a socket behind it that goes over the barrel, bored through."""
    v = Lathe((-1.1, .6), (-1.1, 1.1), (-1.1, 1.1), .03)
    v.add(v.spin([(-.9, .50), (-.9, .80), (-.7, .92), (.1, .98), (.3, .96), (.3, .50)]))
    v.cut(v.rodx(0, 0, .46, -9, 9))
    return join([at(crown_iron(), **_AHEAD), v.mesh()])


def muzzle_crown_glow():
    return at(crown_glow(), **_AHEAD)


def under_nebel():
    return at(nebel(), (3.0, 0, -2.15), scale=.95)


def under_nebel_plate(vox=.034):
    v = Clay((-.6, 4.2), (-.7, .7), (-1.0, .05), vox)
    for x in (1.35, 3.6):
        v.add(v.box((x - .26, x + .26), (-.44, .44), (-.82, 0), .06))
    return join([at(nebel_plate(), (3.0, 0, -2.15), scale=.95), v.mesh()])


def faust_egg():
    return at(egg_head(), (4.28, 0, -1.35), scale=1.05)                                          # its collar well down the tube


def charm_bat():
    return at(bat(), (0, 0, -2.05), (0, 0, 90), scale=.62)


def charm_bat_ring():
    t = LIN(0, 2 * math.pi, 40)
    return join([tube(np.c_[.30 * np.cos(t), 0 * t, -.32 + .30 * np.sin(t)], .055, m=8), rope(C3((0, 0, -.58), (.02, 0, -.95), (0, 0, -1.50)), .055, m=7)])


SHEET = dict(axe=(axe, 'knight_turquoise', 0), cell=(cell, 'war_black', 0), warhead=(_warhead, 'warhead_grey', 0), rocket=(rocket, 'war_black', 0), grip=(grip, 'oxblood_bakelite', 0), beltbox=(beltbox, 'ammo_olive', 0),
             shells=(shells, 'hull_red', 0), potato=(potato, 'ammo_olive', 0), helmet=(helmet, 'warhead_grey', 0), key=(key, 'loot_gold', 0), scream=(scream, 'hell_hide', 0), spearhead=(spearhead, 'loot_gold', 0), crown=(crown, 'rust_ceramic', 0), cluster=(cluster, 'death_blue', 0), nebel=(nebel, 'nebel_brown', 0), bat=(bat, 'loot_gold', 0), egg_head=(egg_head, 'nebel_brown', 0), gauge=(gauge, 'war_black', 0))
WITH = dict(axe=[('axe_haft', axe_haft, 'lid_leather')], cell=[('cell_glass', cell_glass, 'cell_cyan'), ('cell_prongs', cell_prongs, 'cell_cyan')], warhead=[('warhead_band', warhead_band, 'lid_leather'), ('warhead_fire', warhead_fire, 'ember')],
            rocket=[('rocket_clamps', rocket_clamps, 'gore_wall'), ('rocket_fire', rocket_fire, 'ember')], grip=[('grip_screw', grip_screw, 'war_black')], beltbox=[('beltbox_lid', beltbox_lid, 'ammo_olive'), ('beltbox_rounds', beltbox_rounds, 'brass')],
            shells=[('shells_brass', shells_brass, 'brass'), ('shells_card', shells_card, 'plain_card')], potato=[('potato_stick', potato_stick, 'walnut'), ('potato_cord', potato_cord, 'file_card')], scream=[('scream_eyes', scream_eyes, 'ember'), ('scream_throat', scream_throat, 'gore_wall')],
            spearhead=[('spear_nail', spear_nail, 'war_black')], crown=[('crown_iron', crown_iron, 'war_black'), ('crown_glow', crown_glow, 'cell_cyan')], cluster=[('cluster_glow', cluster_glow, 'cell_cyan')], nebel=[('nebel_plate', nebel_plate, 'war_black')], gauge=[('gauge_dial', gauge_dial, 'plain_card'), ('gauge_needle', gauge_needle, 'hull_red')])

# what this mod puts on a gun. fires: its own Panzerfaust grenade, so its set needs the mod under it
ATTACH = dict(
    muffler=dict(tag='Tesla Muffler', place='muzzle', size=2, alive='crawl', does=dict(quiet=.6, spread=.8, long=6.3), parts=[('cage', capacitor, 'war_black', 0), ('glow', capacitor_glow, 'cell_violet', 0)]),
    visor=dict(tag='Knight\'s Visor', place='top', size=2, does=dict(sight=(0, 0, 2.35)), glass=dict(at=(0, 0, 2.35), half=1.10, tall=2.20, colour=(60, 235, 235)), parts=[('body', visor, 'knight_turquoise', 0)]),
    lamp=dict(tag='Tesla Cell', place='side', size=1, alive='crawl', does=dict(light=1), parts=[('arm', side_cell_arm, 'war_black', 0), ('cage', side_cell, 'war_black', 0), ('glow', side_cell_glass, 'cell_cyan', 0), ('prongs', side_cell_prongs, 'cell_cyan', 0)]),
    faust=dict(tag='Sawn-Off Panzerfaust', place='under', size=3, does=dict(fires='PanzerFaustGrenade', ammo='FaustAmmo', use=1, wait=45), parts=[('tube', faust, 'nebel_brown', 0), ('head', faust_egg, 'nebel_brown', 0)]),
    crown=dict(tag='Tesla Crown', place='muzzle', size=3, alive='crawl', does=dict(hurt=1.35, long=2.0), parts=[('stacks', muzzle_crown, 'rust_ceramic', 0), ('iron', muzzle_crown_iron, 'war_black', 0), ('glow', muzzle_crown_glow, 'cell_cyan', 0)]),
    nebel=dict(tag='Little Nebelwerfer', place='under', size=3, does=dict(fires='NebRocket', ammo='NebelReserve', use=1, wait=30), parts=[('tubes', under_nebel, 'nebel_brown', 0), ('plate', under_nebel_plate, 'war_black', 0)]),
    bat=dict(tag='Golden Bat', place='charm', size=1, does=dict(), parts=[('bat', charm_bat, 'loot_gold', 0), ('cord', charm_bat_ring, 'lid_leather', 0)]),
    axe=dict(tag='Throwing Axe', place='under', size=2, does=dict(blade=70), parts=[('head', under_axe, 'knight_turquoise', 0), ('mount', under_axe_mount, 'war_black', 0)]),
    beltbox=dict(tag='Belt Box', place='magazine', size=2, does=dict(more=50), parts=[('box', drum_box, 'ammo_olive', 0), ('lid', drum_lid, 'ammo_olive', 0), ('rounds', drum_rounds, 'brass', 0)]),
    head=dict(tag='Shrunken Hell Guard', place='charm', size=1, does=dict(), parts=[('head', charm_head, 'hell_hide', 0), ('eyes', charm_eyes, 'ember', 0), ('throat', charm_throat, 'gore_wall', 0), ('cord', charm_ring, 'lid_leather', 0)]))
