"""Star Wars Doom's own fittings, sculpted: what is clamped on its blasters, bolted on its walls and hung from its belts. Only this mod's. In cm.
A thing with a barrel's way to it lies along x (ahead is +x); the rest face -y, up +z. Middle at 0.

    from forge2.forged.mods.starwars import parts as P
    P.cooler()  P.ion_bell() ...            each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)"""
import math

import numpy as np

from ...kit.bin import _tube, at, chain, ring, screw, strap, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
ON = lambda n, r, t=0.0: [(r * math.cos(2 * math.pi * k / n + t), r * math.sin(2 * math.pi * k / n + t)) for k in range(n)]


def _around(v, a, y=0.0, z=0.0):
    """For things set round an axis along x: (across, out) for the direction a (radians)."""
    Y, Z = v.Y - np.float32(y), v.Z - np.float32(z)
    return Y * math.cos(a) - Z * math.sin(a), Y * math.sin(a) + Z * math.cos(a)


def _bar(v, a, half, r0, r1, x0, x1, e=.0, y=0.0, z=0.0):
    """A bar along x set round the axis at a, half wide each way, from r0 to r1 out."""
    t, o = _around(v, a, y, z)
    q = np.minimum(half - np.abs(t), np.minimum(o - np.float32(r0), np.float32(r1) - o))
    return v.meet(np.broadcast_to(q, v.F.shape), np.minimum(v.X - np.float32(x0), np.float32(x1) - v.X), e)


def _ball(v, c, r):
    return np.broadcast_to(np.float32(r) - np.sqrt((v.X - np.float32(c[0])) ** 2 + (v.Y - np.float32(c[1])) ** 2 + (v.Z - np.float32(c[2])) ** 2), v.F.shape)


def _knurled(v, x0, x1, r, n=30, deep=.03, y=0.0, z=0.0):
    for k in range(n):
        v.cut(_bar(v, 2 * math.pi * k / n, .022, r - deep, r + 1, x0, x1, 0, y, z))


# ================================================================ on a blaster
def scope(long=9.0, bell=1.12, vox=.026):
    """A fighter's scope: a long black tube with a great eyepiece that flares to the back (-x), knobs, two split rings on a foot. Clear through; its foot stands on z = -2.05."""
    v = Vol((-long / 2 - .1, long / 2 + .1), (-1.45, 1.35), (-2.1, 1.75), vox)
    L = long / 2
    prof = lambda x: np.interp(x, [-L, -L + .35, -L + .55, -L + 2.6, -L + 3.0, L - 2.4, L - 2.0, L - .4, L - .3, L], [bell, bell, bell * .96, .66, .56, .56, .80, .84, .90, .90])
    v.add(v.rodx(0, 0, prof, -L, L, .06))
    v.add(v.box((-1.0, .75), (-.72, .72), (-.70, .70), .12), .06)                                      # the turret
    v.add(v.capsule((-.12, 0, .5), (-.12, 0, .74), .50)).add(v.box((-.55, .31), (-.43, .43), (.60, .80), .05))
    for k, (r, z0, z1) in enumerate(((.46, .78, .92), (.40, .92, 1.32))):
        t = np.hypot(v.X + np.float32(.12), v.Y)
        v.add(v.meet(np.broadcast_to(r - t, v.F.shape), np.minimum(v.Z - z0, z1 - v.Z), .04))
    for a in range(20):
        c, s = math.cos(a * math.pi / 10), math.sin(a * math.pi / 10)
        v.cut(v.capsule((-.12 + .42 * c, .42 * s, 1.0), (-.12 + .42 * c, .42 * s, 1.5), .035))
    v.cut(v.box((-.42, .18), (-.05, .05), (1.24, 9)), .01)
    v.add(v.rody(-.12, 0, .42, -1.18, -.5, .05)).cut(v.rody(-.12, 0, .22, -9, -1.10), .03)
    for x in (-L + .75, -L + .95, -L + 1.15):                                                          # grooves for wet fingers
        v.cut(_tube(v, float(prof(x)) - .07, 9, x - .045, x + .045), .015)
    _knurled(v, L - 1.55, L - .85, .83)
    for x in (-1.75, 1.55):                                                                             # rings
        v.add(v.rodx(0, 0, .80, x - .34, x + .34, .06)).add(v.box((x - .30, x + .30), (-.36, .36), (-1.75, -.5), .05), .08)
        for s in (1, -1):
            v.add(v.box((x - .24, x + .24), sorted((s * .70, s * 1.02)), (-.20, .20), .05)).cut(v.box((x - .5, x + .5), sorted((s * .82, s * 1.2)), (-.03, .03)), .01)
            v.cut(v.capsule((x, s * .86, .13), (x, s * .86, .5), .07), .02)
    v.add(v.box((-2.5, 2.3), (-.55, .55), (-2.05, -1.68), .06), .05)
    for x in (-.9, 0, .9):
        v.cut(v.meet(v.box((x - .28, x + .28), (-.22, .22), (-9, 9)), np.broadcast_to(-1.4 - v.Z, v.F.shape)), .03)
    v.cut(v.rodx(0, 0, lambda x: np.interp(x, [-L, -L + .5, -L + 2.6, L - 2.2, L - 1.9, L], [bell - .14, bell - .16, .44, .44, .68, .74]), -L - 1, L + 1), .03)
    return v.mesh()


def scope_glass(long=9.0, bell=1.12, eye=True):
    L = long / 2
    q = lambda r, x, d: turned([(x - d * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 14)] + [(x + (.08 if d > 0 else -.08), r), (x + (.08 if d > 0 else -.08), 0)], n=56)
    return join([q(bell - .15, -L + .42, .20)] * eye + [q(.72, L - .34, -.16)])                  # eye=False: the game puts its picture there


def scope_rim(long=9.0, bell=1.12, vox=.024):
    """The copper rim round the eye."""
    L = long / 2
    v = Vol((-L - .15, -L + .4), (-bell - .2, bell + .2), (-bell - .2, bell + .2), vox)
    v.add(_tube(v, bell - .15, bell + .07, -L - .06, -L + .26, .04))
    _knurled(v, -L + .0, -L + .22, bell + .07, 56, .03)
    return v.mesh()


def cooler(long=8.0, r=1.05, bore=.40, tracks=6, vox=.024):
    """A blaster's cooling sleeve: folded tracks pushed onto a pierced barrel, standing off it, a collar behind and a nut in front."""
    v = Vol((-long / 2 - .1, long / 2 + .1), (-r - .15, r + .15), (-r - .15, r + .15), vox)
    L, c = long / 2, r * .62
    v.add(v.rodx(0, 0, c, -L, L, .04)).add(v.rodx(0, 0, r * .90, -L, -L + .9, .08)).add(v.rodx(0, 0, r * .86, L - .95, L, .08))
    for k in range(tracks):
        a = 2 * math.pi * k / tracks + math.pi / 2
        x0, x1 = -L + 1.05, L - 1.15
        v.add(_bar(v, a, r * .20, c - .05, r * .80, x0, x1, .02))                                       # the web, hollow
        v.add(_bar(v, a, r * .30, r * .80, r * .90, x0, x1, .02)).add(_bar(v, a, r * .13, r * .88, r, x0, x1, .03))
        v.cut(_bar(v, a, r * .11, c + .03, r * .78, x0 - 1, x1 + 1), .015)
        a += math.pi / tracks
        for x in np.arange(x0 + .35, x1 - .1, .62):                                                      # holes between
            t, o = _around(v, a)
            v.cut(np.broadcast_to(np.minimum(.155 - np.hypot(t, v.X - np.float32(x)), o), v.F.shape), .02)
    for x in (-L + .28, -L + .62):
        v.cut(_tube(v, r * .84, 9, x - .05, x + .05), .015)
    _knurled(v, L - .80, L - .15, r * .86, 34, .035)
    for y, z in ON(3, r * .90, .4):
        v.cut(v.capsule((-L + .45, y, z), (-L + .45, y * 1.2, z * 1.2), .085), .02)
    v.cut(v.rodx(0, 0, bore, -L - 1, L + 1), .04).cut(_tube(v, bore, bore + .17, L - .10, L + 1), .02)
    return v.mesh()


def flash_cone(r=.95, bore=.34, long=3.6, vox=.021):
    """The flash guard off its pistol: a neck, four long lobes with deep slots between, all pulled in to a ring at the end. x = 0 is the back."""
    v = Vol((-.1, long + .1), (-r - .1, r + .1), (-r - .1, r + .1), vox)
    prof = lambda x: np.interp(x, [0, .5, .52, .85, .90, 1.3, long * .58, long * .90, long], [r * .74, r * .74, r * .60, r * .60, r * .78, r * .82, r, r * .92, r * .80])
    v.add(v.rodx(0, 0, prof, 0, long, .06))
    for k in range(4):
        a = .45 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        R = r * 1.02
        v.cut(v.capsule((1.45, R * c, R * s), (long * .82, R * c, R * s), r * .36), .03)
        for q in (.4, .6, .8):                                                                          # and right through to the bore
            v.cut(v.capsule((1.70, q * r * c, q * r * s), (long * .76, q * r * c, q * r * s), r * .17), .015)
        a += math.pi / 4
        for o in (-.10, .10):
            c, s = math.cos(a + o), math.sin(a + o)
            v.cut(v.capsule((1.5, r * c, r * s), (long * .74, r * 1.03 * c, r * 1.03 * s), .032), .012)
    for x in (.14, .28):
        v.cut(_tube(v, r * .68, 9, x - .03, x + .03), .012)
    v.cut(v.rodx(0, 0, lambda x: np.interp(x, [0, long * .70, long], [bore, bore, r * .60]), -1, long + 1), .03)
    return v.mesh()


def ion_bell(r=1.9, vox=.034):
    """The head of the ion gun: a deep spun bowl with its lip turned in, rings where it is screwed on, hollow, an electrode standing in it (ion_core)."""
    L = r * 1.9
    v = Vol((-L * .62, L * .62), (-r - .15, r + .15), (-r - .15, r + .15), vox)
    a, b = -L * .55, L * .55
    prof = lambda x: np.interp(x, np.linspace(a + 1.0, b, 15), r * np.array([.40, .56, .69, .79, .865, .92, .96, .985, 1, 1, .99, .965, .925, .87, .80]))
    v.add(v.rodx(0, 0, lambda x: np.where(x < a + 1.0, r * .40, prof(x)), a, b, .05))
    for x, q in ((a + .18, .50), (a + .50, .56), (a + .82, .50)):
        v.add(v.rodx(0, 0, r * q, x - .11, x + .11, .05), .03)
    for x in np.linspace(a + 1.75, b - .9, 3):
        v.cut(_tube(v, float(prof(x)) - .05, 9, x - .035, x + .035), .02)
    v.cut(v.rodx(0, 0, lambda x: np.maximum(prof(x) - .20, .30), a + 1.15, b - .22), .03).cut(v.rodx(0, 0, r * .66, b - .4, b + 1), .06).cut(v.rodx(0, 0, .30, a - 1, b), .03)
    for y, z in ON(8, r * .74):
        v.cut(v.capsule((b - .3, y, z), (b + .3, y, z), .055), .015)
    for k in range(3):                                                                                  # what holds the electrode
        c, s = math.cos(k * 2 * math.pi / 3 + .5), math.sin(k * 2 * math.pi / 3 + .5)
        v.add(v.capsule((.15, .25 * c, .25 * s), (.35, r * .90 * c, r * .90 * s), .07), .06)
    return v.mesh()


def ion_core(r=1.9):
    b = r * 1.9 * .55
    P = [(-b * .5, 0), (-b * .5, .22), (.0, .22), (.1, .40)]
    for k in range(3):
        P += [(.25 + k * .30, .42), (.28 + k * .30, .20), (.42 + k * .30, .20), (.45 + k * .30, .42)]
    P += [(1.25, .30), (b - .35, .06), (b - .30, 0)]
    return join([turned(P, n=48)])


def gauge(vox=.022):
    """The counter on its side: a box with cut corners, a deep window with five bars rising in it (gauge_lit), a knob, a plug, a serial cut in its face."""
    v = Vol((-1.75, 1.75), (-.62, .5), (-1.05, 1.05), vox)
    P = [(-1.6, -.62), (-1.25, -.92), (1.35, -.92), (1.6, -.70), (1.6, .55), (1.25, .92), (-1.35, .92), (-1.6, .66)]
    v.add(v.plate(P, .38, .07)).add(v.plate([(p[0] * .90, p[1] * .84) for p in P], .47, .05))
    v.cut(v.meet(v.plate([(-1.22, -.30), (.42, -.30), (.42, .55), (.22, .68), (-1.22, .68)], 2), np.broadcast_to(-.16 - v.Y, v.F.shape)), .03)
    v.add(v.rody(1.0, .28, .30, -.60, 0, .05)).cut(v.box((.95, 1.05), (-9, -.50), (.0, .56)), .012)
    for k in range(18):
        c, s = math.cos(k * math.pi / 9), math.sin(k * math.pi / 9)
        v.cut(v.capsule((1.0 + .31 * c, -.9, .28 + .31 * s), (1.0 + .31 * c, -.50, .28 + .31 * s), .028))
    for x in (.78, 1.22):
        v.cut(v.rody(x, -.40, .13, -9, -.22), .02).add(v.rody(x, -.40, .06, -.40, 0, .02))
    for x in np.arange(-1.15, .35, .17):
        v.cut(v.box((x, x + .07), (-9, -.40), (-.62, -.44)), .01)
    for s in (1, -1):
        for x in (-1.45, 1.45):
            v.cut(v.rody(x, s * (.62 if x * s < 0 else .52) * .9, .085, -9, -.30), .015)
    return v.mesh()


def gauge_lit():
    out = []
    for k in range(5):
        h = .22 + .14 * k
        out.append(_brick((-1.08 + k * .29, -.92 + k * .29 + .04), (-.21, -.05), (-.20, -.20 + h)))
    return join(out)


def _brick(xr, yr, zr, e=.03, vox=.018):
    v = Vol((xr[0] - .05, xr[1] + .05), (yr[0] - .05, yr[1] + .05), (zr[0] - .05, zr[1] + .05), vox)
    return v.add(v.box(xr, yr, zr, e)).mesh()


def cell(vox=.024):
    """A power pack: three ribbed tubes and a flat, bound with a strap (cell_strap), a slot on its face that shows what is left (cell_slot), contacts on top."""
    v = Vol((-1.45, 1.45), (-.75, .75), (-1.75, 1.75), vox)
    v.add(v.box((-1.3, -.35), (-.52, .52), (-1.5, 1.35), .10))
    v.cut(v.box((-1.06, -.62), (-9, -.36), (.34, 1.15)), .03)
    for z in (-1.28, -1.10, -.92):
        v.cut(v.box((-1.2, -.45), (-9, -.45), (z - .045, z + .045)), .015)
    rz = lambda x, y, r, z0, z1, e=.04: v.meet(np.broadcast_to(np.float32(r) - np.hypot(v.X - np.float32(x), v.Y - np.float32(y)), v.F.shape), np.minimum(v.Z - np.float32(z0), np.float32(z1) - v.Z), e)
    for x in (.0, .98):
        v.add(rz(x, 0, .46, -1.5, 1.35, .08), .03)
        for z in np.arange(-1.2, 1.15, .22):
            v.cut(v.meet(np.broadcast_to(np.hypot(v.X - np.float32(x), v.Y) - .40, v.F.shape), np.broadcast_to(np.minimum(.055 - np.abs(v.Z - np.float32(z)), .56 - np.abs(v.X - np.float32(x)) + 0 * v.Z), v.F.shape)), .02)
        v.add(rz(x, 0, .22, 1.3, 1.58, .04)).cut(rz(x, 0, .10, 1.4, 2), .015)
    v.add(v.box((-1.38, 1.40), (-.58, .58), (-1.68, -1.42), .07), .03).add(v.box((-1.38, 1.40), (-.58, .58), (1.22, 1.40), .06), .03)
    for x in (-1.05, -.60):
        v.add(v.box((x - .11, x + .11), (-.30, .30), (1.3, 1.56), .03))
    return v.mesh()


def cell_slot():
    return join([_brick((-1.02, -.66), (-.42, -.30), (.38 + k * .245, .38 + k * .245 + .19)) for k in range(3)])


def cell_strap(vox=.024):
    v = Vol((-1.7, 1.75), (-.9, .9), (-.35, .35), vox)
    d = v.map(lambda x, z: .27 - np.abs(z))
    q = np.maximum(np.abs(v.X - np.float32(.03)) - .92, 0)
    rr = np.sqrt(q ** 2 + np.maximum(np.abs(v.Y) - .06, 0) ** 2)
    v.add(v.meet(np.broadcast_to(np.minimum(.565 - rr, rr - .485), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .02))
    v.add(v.box((-.20, .30), (-.74, -.52), (-.20, .20), .05)).cut(v.box((-.10, .20), (-9, -.62), (-.09, .09)), .02)
    return v.mesh()


def detonator(vox=.026):
    """A ball nobody wants to hold: banded, a slide under the thumb, three lights (det_lights), plates cut round it, a screwed plug on top."""
    v = Clay((-1.75, 1.75), (-1.95, 1.75), (-1.8, 1.95), vox)
    R = 1.55
    v.add(_ball(v, (0, 0, 0), R))
    d = np.broadcast_to(np.sqrt(v.X ** 2 + v.Y ** 2 + v.Z ** 2), v.F.shape)
    v.cut(np.minimum(np.broadcast_to(.15 - np.abs(v.Z - np.float32(.12)), v.F.shape), d - (R - .13)), .02)
    v.add(np.minimum(np.broadcast_to(.055 - np.abs(v.Z - np.float32(.12)), v.F.shape), R - .01 - d))
    for z in (.62, -.55):
        v.cut(np.minimum(np.broadcast_to(.025 - np.abs(v.Z - np.float32(z)), v.F.shape), d - (R - .05)), .01)
    for k in range(6):                                                                                  # seams of the lower plates
        a = 2 * math.pi * k / 6 + .3
        t = np.abs(v.X * math.sin(a) - v.Y * math.cos(a))
        side = v.X * math.cos(a) + v.Y * math.sin(a)
        v.cut(np.minimum(np.minimum(np.broadcast_to(.025 - t, v.F.shape), np.broadcast_to(np.minimum(side, -.55 - v.Z), v.F.shape)), d - (R - .05)), .01)
    rz = lambda r, z0, z1, e: v.meet(np.broadcast_to(np.float32(r) - np.hypot(v.X, v.Y), v.F.shape), np.minimum(v.Z - np.float32(z0), np.float32(z1) - v.Z), e)
    v.add(rz(.62, 1.2, 1.62, .06), .04).add(rz(.40, 1.5, 1.78, .05)).cut(v.box((-.32, .32), (-.055, .055), (1.68, 9)), .012)
    for x in (-.62, .0, .62):                                                                           # wells for the lights
        y = -math.sqrt(R * R - x * x - .85 ** 2)
        v.cut(v.capsule((x * .8, y * .8, .72), (x * 1.3, y * 1.3, 1.12), .17), .03)
    v.cut(v.box((-.50, .50), (-9, -1.28), (-.44, -.12)), .03).add(v.box((-.42, -.06), (-1.62, -1.2), (-.38, -.18), .05))
    for x in (-.33, -.24, -.15):
        v.cut(v.capsule((x, -1.63, -.5), (x, -1.63, 0), .022))
    return v.mesh()


def det_lights(R=1.55):
    out = []
    for x in (-.62, .0, .62):
        y = -math.sqrt(R * R - x * x - .85 ** 2)
        out.append(_bead((x * .97, y * .97, .85 * .985), .145))
    return join(out)


def _bead(c, r, n=20):
    return turned([(c[0] - r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=(0, c[1], c[2]), n=n * 2)


def rotary(n=6, r=1.45, bore=.24, long=7.2, vox=.028):
    """Six barrels that turn, two plates that hold them, a drum behind with its cooling (rotary_coil)."""
    L = long / 2
    v = Vol((-L - .1, L + .1), (-r - .15, r + .15), (-r - .15, r + .15), vox)
    v.add(v.rodx(0, 0, r, -L, -L + .55, .08)).add(v.rodx(0, 0, r * .74, -L + .5, -L + 2.6, .05)).add(v.rodx(0, 0, r, -L + 2.3, -L + 2.85, .08)).add(v.rodx(0, 0, .30, -L, L - .5, .05))
    for y, z in ON(n, r * .68):
        v.add(v.rodx(y, z, .37, -L + 2.6, L, .04)).add(v.rodx(y, z, .43, L - .62, L - .12, .04))
    for x in (L - 1.35, L - 3.1):
        w = v.rodx(0, 0, r * .98, x - .16, x + .16, .05)
        for y, z in ON(n, r * 1.06, math.pi / n):
            w = v.meet(w, -v.rodx(y, z, .30, -9, 9), .04)
        v.add(w)
    for y, z in ON(n, r * .68):
        v.cut(v.rodx(y, z, bore, -9, L + 1), .04)                                                     # right through the drum: looked into from behind
    for y, z in ON(8, r * .86, .2):
        v.cut(v.capsule((-L + 2.75, y, z), (-L + 3.2, y, z), .07), .015)
    for k in range(10):
        v.cut(_bar(v, 2 * math.pi * k / 10, .10, r - .14, r + 1, -L + .1, -L + .45), .02)
    v.cut(v.rodx(0, 0, .14, -L - 1, L + 1), .03)
    return v.mesh()


def rotary_coil(r=1.45, long=7.2):
    L = long / 2
    return join([tube(np.c_[0 * t - L + .72 + k * .20, (r * .80) * np.cos(t), (r * .80) * np.sin(t)], .105, 10, close=True) for k in range(8) for t in (np.linspace(0, 2 * math.pi, 56, endpoint=False),)])


def frame_stock(vox=.026):
    """The wire stock off the bowcaster: bent bar, a hinge block with its pin, a plate where the shoulder goes. Its front is x = 0 and it goes back."""
    bar = [tube(C3((-.4, 0, .20), (-3.2, 0, .55), (-5.4, 0, .90), (-6.55, 0, .95), (-6.95, 0, .55), (-7.0, 0, -1.2), (-6.95, 0, -3.0), (-6.5, 0, -3.35), (-5.4, 0, -2.95), (-2.4, 0, -1.15), (-.4, 0, -.45)), .20, 14)]
    v = Vol((-7.45, .15), (-.75, .75), (-3.8, 1.35), vox)
    v.add(v.plate([(0, .72), (-.85, .72), (-1.15, .42), (-1.15, -.62), (-.8, -.9), (0, -.9)], .42, .07)).cut(v.rody(-.62, -.10, .20, -9, 9), .03).add(v.rody(-.62, -.10, .17, -.56, .56, .04))
    v.cut(v.box((-.36, -.22), (-9, -.32), (-.62, .5)), .02)
    v.add(v.plate(spline([(-7.02, 1.0), (-7.12, 0), (-7.12, -1.4), (-7.02, -3.4)], 10), v.map(lambda x, z: .62 - .16 * np.abs((z + 1.2) / 2.2) ** 3), .06, width=.32))
    for z in np.arange(-3.0, .75, .30):
        v.cut(v.capsule((-7.30, -1, z), (-7.30, 1, z), .055), .02)
    v.add(v.rody(-3.8, -.62, .30, -.26, .26, .05))
    brace = tube([(-3.9, 0, .62), (-3.8, 0, -.60), (-3.7, 0, -1.95)], .13, 12)
    return join(bar + [brace, v.mesh()])


def hilt(vox=.024):
    """The handle of the sword of light: three claws round a well, a ringed neck, a box with a stud (hilt_stud), rubber tracks to hold, a pommel with a ring."""
    v = Vol((-4.4, 4.4), (-1.05, 1.0), (-1.05, 1.0), vox)
    prof = lambda x: np.interp(x, [-4.2, -3.95, -3.5, -3.45, -3.2, -3.15, 1.0, 1.05, 1.25, 1.30, 1.9, 2.0, 2.5, 2.7, 3.0], [.55, .72, .72, .60, .60, .70, .70, .60, .60, .74, .74, .52, .50, .66, .72])
    v.add(v.rodx(0, 0, prof, -4.2, 3.0, .05))
    for k in range(3):                                                                                  # the mouth: three claws round a well
        a = 2 * math.pi * k / 3 + math.pi / 2
        t, o = _around(v, a)
        w = np.interp(v.x, [2.6, 3.2, 4.15], [.62, .42, .10]).astype(np.float32)[:, None, None]
        c = np.interp(v.x, [2.6, 3.3, 4.15], [.60, .74, .62]).astype(np.float32)[:, None, None]
        v.add(np.broadcast_to(np.minimum(np.minimum(w - np.abs(t), .13 - np.abs(np.hypot(v.Y, v.Z) - c)), np.minimum(np.minimum(o, v.X - 2.6), 4.2 - v.X)).astype(np.float32), v.F.shape), .04)
    v.cut(v.rodx(0, 0, .46, 2.85, 9), .04).cut(v.rodx(0, 0, .22, 1.6, 9), .03).add(_tube(v, .22, .34, 2.6, 3.05, .03))
    for k in range(3):
        v.cut(_bar(v, k * 2 * math.pi / 3 - math.pi / 2, .11, .4, 2, 2.72, 3.4, .02), .02)
    for x in (2.08, 2.26, 2.44):
        v.add(v.rodx(0, 0, .60, x - .055, x + .055, .025))
    for k in range(7):                                                                                  # tracks
        a = 2 * math.pi * k / 7 + math.pi / 2 + math.pi / 7
        v.add(_bar(v, a, .13, .55, .86, -2.95, -.35, .04))
        for x in np.arange(-2.75, -.45, .30):
            t, o = _around(v, a)
            v.cut(np.broadcast_to(np.minimum(np.minimum(.035 - np.abs(v.X - np.float32(x)), o - .80), .2 - np.abs(t)), v.F.shape), .01)
    v.add(v.box((-.05, 1.0), (-.98, 0), (-.30, .30), .06), .03).cut(v.rody(.62, 0, .17, -9, -.86), .02)
    for x in (.10, .22, .34):
        v.cut(v.box((x - .03, x + .03), (-9, -.90), (-.20, .20)), .01)
    v.cut(v.rodx(0, 0, .30, -9, -4.0), .04).add(v.box((-4.35, -4.05), (-.08, .08), (-.26, .26), .03))
    return join([v.mesh(), at(ring(.42, .07), (-4.28, 0, -.42))])


def hilt_stud():
    return _bead((.62, -.88, 0), .145)


# ================================================================ off its walls, belts and droids
def flask(vox=.026):
    """A dose of blue: a glass in two clamps with a handle down one side (flask_glass, flask_clamps)."""
    v = Vol((-1.05, 1.55), (-1.05, 1.05), (-2.05, 2.05), vox)
    rz = lambda r, z0, z1, e=.05, x=0.0: v.meet(np.broadcast_to(np.float32(r) - np.hypot(v.X - np.float32(x), v.Y), v.F.shape), np.minimum(v.Z - np.float32(z0), np.float32(z1) - v.Z), e)
    for s in (1, -1):
        q = lambda a, b: sorted((s * a, s * b))
        v.add(rz(.95, *q(1.15, 1.72), .09)).add(rz(.70, *q(1.6, 1.95), .07), .04).cut(rz(.80, *q(0, 1.42)), .02)
        for z in (1.30, 1.44):
            v.cut(v.meet(np.broadcast_to(np.hypot(v.X, v.Y) - .89, v.F.shape), np.broadcast_to(.03 - np.abs(v.Z - np.float32(s * z)), v.F.shape)), .01)
        for a in np.linspace(0, 2 * math.pi, 6, endpoint=False):
            v.cut(v.box((.55 * math.cos(a) - .06, .55 * math.cos(a) + .06), (.55 * math.sin(a) - .06, .55 * math.sin(a) + .06), q(1.86, 9)), .015)
    v.add(v.box((.88, 1.28), (-.24, .24), (-1.62, 1.62), .10), .05)
    for z in np.arange(-1.0, 1.1, .25):
        v.cut(v.box((1.20, 9), (-1, 1), (z - .05, z + .05)), .02)
    for a in (2.3, 3.9, -.75 + math.pi * 1.5):                                                          # three rods round the glass
        v.add(v.capsule((.86 * math.cos(a), .86 * math.sin(a), -1.4), (.86 * math.cos(a), .86 * math.sin(a), 1.4), .075), .03)
    return v.mesh()


def flask_glass():
    v, f, b = turned([(-1.40, 0), (-1.40, .72), (-1.2, .76), (1.2, .76), (1.40, .72), (1.40, 0)], n=56)
    return at((v, f, b), turn=(0, 90, 0))


def ring_lamp(vox=.030):
    """The round light in every ceiling: a square casting with its corners bolted, four arcs of light and one in the middle (ring_lit)."""
    v = Vol((-2.0, 2.0), (-.55, .40), (-2.0, 2.0), vox)
    v.add(v.box((-1.9, 1.9), (-.26, .30), (-1.9, 1.9), .12)).add(v.rody(0, 0, 1.72, -.44, 0, .08))
    q = np.broadcast_to(np.hypot(v.X, v.Z), v.F.shape)
    gap = np.broadcast_to(np.minimum(np.abs(v.X), np.abs(v.Z)) - .13, v.F.shape)
    v.cut(np.minimum(np.minimum(np.minimum(q - .82, 1.44 - q), gap), np.broadcast_to(-.12 - v.Y, v.F.shape)), .04)
    v.cut(v.rody(0, 0, .56, -9, -.12), .04).cut(np.minimum(np.minimum(np.abs(q - .69) * -1 + .03, 9), np.broadcast_to(-.36 - v.Y, v.F.shape)), .01)
    for x in (1.58, -1.58):
        for z in (1.58, -1.58):
            v.add(v.rody(x, z, .19, -.40, 0, .05)).cut(v.box((x - .11, x + .11), (-9, -.34), (z - .03, z + .03)), .01)
    for s in (1, -1):
        for k in (-1, 0, 1):
            v.cut(v.box((k * .22 - .06, k * .22 + .06), (-9, -.16), sorted((s * 1.76, s * 9))), .02)
    return v.mesh()


def ring_lit(vox=.030):
    v = Vol((-1.6, 1.6), (-.36, .0), (-1.6, 1.6), vox)
    q = np.broadcast_to(np.hypot(v.X, v.Z), v.F.shape)
    gap = np.broadcast_to(np.minimum(np.abs(v.X), np.abs(v.Z)) - .16, v.F.shape)
    y = np.broadcast_to(np.minimum(v.Y + .30, -.05 - v.Y), v.F.shape)
    v.add(v.meet(np.maximum(np.minimum(np.minimum(q - .85, 1.41 - q), gap), .53 - q), y, .08))
    return v.mesh()


def hatch(vox=.030):
    """A vent out of the engine deck: a studded ring, bent blades with dark behind them, a hub, a bar across to stop you reaching in."""
    v = Vol((-2.1, 2.1), (-.65, .45), (-2.1, 2.1), vox)
    q = np.broadcast_to(np.hypot(v.X, v.Z), v.F.shape)
    v.add(v.rody(0, 0, 1.95, -.30, .35, .08)).cut(v.rody(0, 0, 1.48, -9, .22), .05).add(np.minimum(np.minimum(q - 1.52, 1.66 - q), np.broadcast_to(v.Y + .40, v.F.shape)), .02)
    th = np.arctan2(v.Z, v.X)
    for k in range(9):                                                                                  # each blade leans: far side deep, near side proud
        a = (th - 2 * math.pi * k / 9 - .55 * np.hypot(v.X, v.Z) / 1.5 + math.pi) % (2 * math.pi) - math.pi
        s = np.broadcast_to(a * np.hypot(v.X, v.Z), v.F.shape)
        v.add(np.minimum(np.minimum(.055 - np.abs(np.broadcast_to(v.Y, v.F.shape) - s * .55), .42 - np.abs(s)), np.minimum(1.52 - q, q - .3)))
    v.add(v.rody(0, 0, .46, -.40, .30, .08)).cut(v.rody(0, 0, .30, -9, -.32), .03).add(v.rody(0, 0, .20, -.42, 0, .04)).cut(v.box((-.13, .13), (-9, -.36), (-.03, .03)), .01)
    for k in range(3):
        c, s = math.cos(k * 2 * math.pi / 3 + math.pi / 2), math.sin(k * 2 * math.pi / 3 + math.pi / 2)
        v.add(v.capsule((.4 * c, -.34, .4 * s), (1.6 * c, -.34, 1.6 * s), .085), .05)
    for x, z in ON(9, 1.80, .2):
        v.add(v.rody(x, z, .10, -.38, 0, .03))
    return v.mesh()


def junk(w=4.0, h=2.9, seed=7, vox=.024):
    """A piece of a ship's skin: boxes on boxes, ribs, pipes going round them. Cut to any size it dresses any flat side."""
    b = Board((-w / 2 - .1, w / 2 + .1), (-h / 2 - .1, h / 2 + .1), 80)
    K.greebles(b, (-w / 2 + .08, w / 2 - .08), (-h / 2 + .08, h / 2 - .08), seed, 80, 4)
    H = b.raised.copy() * .62 - np.clip(b.cut, 0, 1) * .02
    b.raised[:], b.cut[:], b.ground[:] = 0, 0, 0
    c = .32
    o = [(-w / 2 + c, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2 + c)]
    d = b.inside(o)
    return relief(b, o, .16, .0, extra=np.where(d < .10, .30, H).astype(np.float32), vox=vox, round_=.03)


def watcher(vox=.028):
    """The hooded one from the tomb, whole: no face in the hood, both hands on a sword that stands on its point. On a foot."""
    v = Clay((-1.65, 1.65), (-1.35, 1.15), (-2.65, 2.45), vox)
    z = v.z
    W = np.interp(z, [-2.4, -2.2, -1.0, -.2, .45, .85, 1.05], [1.22, 1.20, .98, .86, 1.04, .86, .40]).astype(np.float32)[None, None, :]
    D = np.interp(z, [-2.4, -2.2, -1.0, -.2, .45, .85, 1.05], [.86, .84, .66, .56, .60, .50, .30]).astype(np.float32)[None, None, :]
    th = np.arctan2(v.X / W, -v.Y / D)
    k = np.sqrt((v.X / W) ** 2 + (v.Y / D) ** 2)
    deep = np.interp(z, [-2.4, -.6, .1, .3], [.105, .075, .02, .0]).astype(np.float32)[None, None, :]
    fold = np.sin(11 * th + 1.4 * np.sin(2 * th) + .5 * v.Z) + .45 * np.sin(17 * th - .7 * v.Z)
    v.add(np.broadcast_to(np.minimum((1 + deep * fold - k) * D, np.minimum(v.Z + 2.35, 1.05 - v.Z)).astype(np.float32), v.F.shape))
    v.add(v.egg((0, .02, 1.42), (.62, .66, .78)), .18).add(v.egg((0, .10, 2.02), (.26, .34, .24)), .25)      # the hood
    v.cut(v.egg((0, -.62, 1.36), (.37, .56, .50)), .06)
    v.add(v.egg((0, -.05, 1.22), (.25, .24, .33)), .05)                                                  # something in there
    v.add(v.worms(C3((.03, -.60, 1.92), (.34, -.52, 1.78), (.47, -.38, 1.36), (.36, -.42, .92), (.05, -.60, .68)), .085), .07)   # its edge
    v.add(v.worms(C3((.78, -.02, .74), (1.02, -.18, .28), (.92, -.52, -.12), (.52, -.82, -.02), (.24, -.92, .06)), np.linspace(.30, .27, 29)), .14)    # sleeves
    v.add(v.worms(C3((.62, -.62, -.15), (.70, -.52, -.55), (.60, -.42, -.95)), np.linspace(.20, .05, 15)), .12)            # they hang
    v.cut(v.worms([(.38, -.88, .02), (.10, -1.05, .05)], .15), .03)
    for s in (1, -1):
        for i in range(4):
            v.cut(v.worm(C3((s * (.98 - .1 * i), -.22 - .05 * i, .44 - .14 * i), (s * (1.10 - .12 * i), -.40, .12 - .10 * i), (s * (.80 - .1 * i), -.74, -.02 - .07 * i)), .024), .02)
    for i, zz in enumerate((.20, -.04)):                                                                 # hands, one over the other
        v.add(v.egg((0, -.98, zz), (.21, .17, .135)), .03)
        for f in range(4):
            v.add(v.worm([(-.15 + .1 * f, -1.02, zz + .08), (-.14 + .095 * f, -1.15, zz - .02), (-.13 + .09 * f, -1.08, zz - .12)], .052), .015)
    v.add(v.worm([(0, -1.0, .52), (0, -1.0, -.4)], .085)).add(v.egg((0, -1.0, .52), (.14, .14, .14)), .02)
    v.add(v.box((-.46, .46), (-1.10, -.90), (-.44, -.29), .05), .03)
    e = np.minimum((.155 - np.abs(v.X)) * .5, .085 - np.abs(v.Y + 1.0) - np.abs(v.X) * .35)
    v.add(np.broadcast_to(np.minimum(np.minimum(e, -.35 - v.Z), v.Z + 2.36 - np.abs(v.X) * .8).astype(np.float32), v.F.shape), .015)
    v.add(v.box((-1.45, 1.45), (-1.25, 1.0), (-2.6, -2.3), .07)).cut(v.box((-1.2, 1.2), (-9, -1.19), (-2.52, -2.40)), .015)
    return v.mesh()


EYES = ((-.52, .24, .50, -1.42), (.40, .46, .30, -1.30), (.72, -.10, .20, -1.22))                      # x, z, how wide, how far out


def triclops(vox=.024):
    """A scrap droid's head, made of what was left over: a wedge of a skull with a brow, three eyes of three sizes where three fitted (triclops_eyes), a grille for a mouth, discs for ears, a neck on two rams."""
    v = Clay((-1.95, 1.95), (-1.65, 1.15), (-1.95, 1.85), vox)
    v.add(v.meet(v.plate([(-1.35, .30), (-1.0, .95), (1.0, .95), (1.35, .30), (.92, -.82), (-.92, -.82)], 1.0, .12), np.broadcast_to(1.55 + v.Z * .55 + v.Y * 1.0, v.F.shape), .10))
    v.add(v.plate([(-1.42, .30), (-1.02, 1.05), (-.30, 1.05), (-.10, .92), (1.02, .92), (1.42, .30), (1.22, .30), (.94, .74), (-.14, .74), (-.36, .86), (-.94, .86), (-1.22, .30)], .30, .06, y=-.86), .04)      # brow
    v.cut(v.box((-.62, .62), (-9, -.74), (-.70, -.34)), .03)
    for x in np.linspace(-.48, .48, 7):
        v.add(v.capsule((x, -.84, -.72), (x, -.98, -.32), .040))
    for s in (1, -1):
        v.add(v.rodx(.05, .22, .46, *sorted((s * 1.0, s * 1.46)), .06), .03).cut(_tube(v, .24, .32, *sorted((s * 1.38, s * 9)), 0, .05, .22), .02)
        for k in range(8):
            c, q = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
            v.cut(v.capsule((s * 1.34, .05 + .47 * c, .22 + .47 * q), (s * 1.6, .05 + .47 * c, .22 + .47 * q), .05), .012)
        v.add(v.capsule((s * .52, .25, -.8), (s * .40, .10, -1.7), .13), .03).add(v.capsule((s * .47, .18, -1.2), (s * .38, .08, -1.75), .19), .02)
    rz = lambda R, z0, z1, e=.04: v.meet(np.broadcast_to(np.float32(R) - np.hypot(v.X, v.Y - np.float32(.12)), v.F.shape), np.minimum(v.Z - np.float32(z0), np.float32(z1) - v.Z), e)
    v.add(rz(.30, -1.9, -.7))
    for z in np.arange(-1.58, -.85, .17):
        v.add(rz(.38, z - .045, z + .045, .03))
    v.add(rz(.92, -1.92, -1.66, .07))
    for x, z, R, y in EYES:
        v.add(v.rody(x, z, R, y, -.4, .05), .04).add(v.rody(x, z, R * 1.16, -1.02, -.4, .05), .02).cut(v.rody(x, z, R * .78, -9, y + .28), .03)
        for t in np.linspace(0, 2 * math.pi, 3, endpoint=False):
            v.cut(v.capsule((x + R * 1.02 * math.cos(t), y - .1, z + R * 1.02 * math.sin(t)), (x + R * 1.02 * math.cos(t), y + .12, z + R * 1.02 * math.sin(t)), .045), .01)
    for x in np.linspace(-.75, .75, 6):                                                                 # it runs hot
        v.cut(v.capsule((x, -.55, 1.02), (x, .55, 1.02), .055), .015)
    v.add(v.worm(C3((.95, .35, .8), (1.02, .42, 1.25), (1.25, .45, 1.45), (1.22, .42, 1.70)), .045), .04).add(v.egg((1.22, .42, 1.72), (.09, .09, .09)))
    v.add(v.rody(-.98, .66, .07, -1.22, -1.0, .02)).cut(v.box((-9, -.2), (-1.3, -1.1), (.985, 1.02)))
    v.cut(v.worm([(1.1, -1.02, .52), (.98, -1.05, .22), (1.04, -1.02, .05)], .025), .012)                    # somebody hit it
    return v.mesh()


def triclops_eyes():
    return join([_bead((x, y + .30, z), R * .76) for x, z, R, y in EYES])


def bandolier(vox=0):
    """The belt the thermal detonators hang on: a hide strap in a curve, a steel ring at one end, a clip at the other (belt_metal), four of them small in loops."""
    s, st = strap([(-3.6, 0, .95), (-2.9, 0, -.25), (-1.4, 0, -1.15), (.4, 0, -1.20), (1.9, 0, -.45), (2.9, 0, .75), (3.2, 0, 1.75)], 1.5, .20, (0, 1, 0))
    out = [s]
    for x, z, a in _belt():
        t = np.linspace(-1.75, 1.75, 24)
        c, q = math.cos(a), math.sin(a)
        P = np.c_[0 * t, .74 * np.sin(t) - .02, -.60 * np.cos(t) + .32]
        out.append(at(strap([(p[0], p[1], p[2]) for p in P[::4]], .34, .10, (1, 0, 0), False)[0], (x, 0, z), (0, -math.degrees(a), 0)))
    return join(out)


def _belt():
    return [(-2.25, -.86, -.72), (-.62, -1.38, -.14), (1.05, -1.12, .40), (2.42, -.10, .88)]


def belt_metal():
    d = detonator(.05)
    out = [at(d, (x, 0, z - .22), (0, -math.degrees(a), 12), scale=.40) for x, z, a in _belt()]
    return join(out + [at(ring(.62, .11, .80), (-3.72, 0, 1.55)), at(ring(.32, .08, .55), (3.28, 0, 2.05)), _brick((2.95, 3.55), (-.55, .55), (1.45, 1.72), .06, .024)])


def belt_lights():
    return join([at(det_lights(), (x, 0, z - .22), (0, -math.degrees(a), 12), scale=.40) for x, z, a in _belt()])


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(scope=(scope, 'deck_black', 0), cooler=(cooler, 'deck_black', 0), flash_cone=(flash_cone, 'greeble_ash', 0), ion_bell=(ion_bell, 'deck_black', 0), rotary=(rotary, 'deck_black', 0), frame_stock=(frame_stock, 'deck_black', 0),
             gauge=(gauge, 'greeble_ash', 0), cell=(cell, 'greeble_ash', 0), detonator=(detonator, 'steel', 0), hilt=(hilt, 'steel', 0), flask=(flask, 'greeble_ash', 0), bandolier=(bandolier, 'spacer_hide', 0),
             ring_lamp=(ring_lamp, 'greeble_ash', 0), hatch=(hatch, 'flight_red', 0), junk=(junk, 'hull_white', 0), watcher=(watcher, 'greeble_ash', 0), triclops=(triclops, 'droid_copper', 0))
WITH = dict(scope=[('scope_glass_', scope_glass, 'scope_glass'), ('scope_rim', scope_rim, 'droid_copper')], ion_bell=[('ion_core', ion_core, 'ion_light')], rotary=[('rotary_coil', rotary_coil, 'droid_copper')], gauge=[('gauge_lit', gauge_lit, 'warn_light')], cell=[('cell_slot', cell_slot, 'ion_light'), ('cell_strap', cell_strap, 'spacer_hide')],
            detonator=[('det_lights', det_lights, 'warn_light')], hilt=[('hilt_stud', hilt_stud, 'warn_light')], flask=[('flask_glass', flask_glass, 'bacta')], ring_lamp=[('ring_lit', ring_lit, 'deck_light')], triclops=[('triclops_eyes', triclops_eyes, 'droid_eye')], bandolier=[('belt_metal', belt_metal, 'steel'), ('belt_lights', belt_lights, 'warn_light')])


# ================================================================ what this mod would put on a gun. Each stands on its own (0, 0, 0): forge2/mounts.py, PLACES
def pilot_scope():
    return at(scope(), (0, 0, 2.05))


def pilot_glass():
    return at(scope_glass(eye=False), (0, 0, 2.05))


def pilot_rim():
    return at(scope_rim(), (0, 0, 2.05))


def hush(r=1.25, bore=.42, long=9.5, vox=.026):
    """A smuggler's can: a fat sleeve full of baffles seen through its slots, a mesh nose, a clamp with a lever at the back."""
    v = Vol((-.9, long + .1), (-r - .35, r + .35), (-r - .35, r + .35), vox)
    v.add(v.rodx(0, 0, r * .72, -.8, 1.0, .05)).add(v.rodx(0, 0, r, .6, long - .9, .10)).add(v.rodx(0, 0, lambda x: np.interp(x, [long - .95, long - .5, long], [r * .93, r * .93, r * .70]), long - 1.0, long, .06))
    v.cut(v.rodx(0, 0, r - .16, 1.0, long - 1.1), .03)
    for k in range(5):                                                                                  # baffles
        x = 1.7 + k * (long - 3.6) / 4.6
        v.add(v.rodx(0, 0, r - .10, x - .08, x + .08)).add(v.rodx(0, 0, lambda q: np.interp(q, [x, x + .7], [r * .9, bore + .10]), x, x + .7))
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        for x in np.linspace(2.2, long - 2.2, 4):
            t, o = _around(v, a)
            v.cut(np.broadcast_to(np.minimum(.24 - np.hypot(t, np.maximum(np.abs(v.X - np.float32(x)) - .42, 0)), np.minimum(o, np.hypot(v.Y, v.Z) - (r - .2))), v.F.shape), .03)
    for k in range(8):
        v.add(_bar(v, k * math.pi / 4, .09, r - .05, r + .09, 1.2, long - 1.4, .03), .02)
    for x in (.85, long - 1.12):
        v.add(v.rodx(0, 0, r + .10, x - .16, x + .16, .05))
    v.add(v.box((-.55, .35), (-r * .72 - .32, -r * .5), (-.26, .26), .05), .04).cut(v.box((-.7, .5), (-9, -r * .72 - .02), (-.035, .035)), .01).add(v.capsule((-.1, -r * .72 - .22, .1), (.9, -r * .9 - .22, .42), .10), .03)
    v.cut(v.rodx(0, 0, bore, -9, long + 1), .05)
    return v.mesh()


def bow(vox=.030):
    """A bolt thrower to hang under a barrel: a ribbed tube with a mouth, two spring arms out to the sides with a ball on the end of each, a latch, wire from ball to ball. Its top is z = 0."""
    z = -1.45
    v = Vol((-3.6, 4.4), (-1.05, 1.05), (-2.6, .05), vox)
    v.add(v.rodx(0, z, .80, -3.3, 3.2, .08)).add(v.rodx(0, z, .95, 2.4, 4.1, .08)).add(v.rodx(0, z, .92, -3.4, -2.6, .08))
    for x in np.linspace(-2.1, 1.5, 9):
        v.cut(_tube(v, .70, 9, x - .09, x + .09, 0, 0, z), .02)
    for x in (-1.6, 1.5):
        v.add(v.box((x - .55, x + .55), (-.42, .42), (z, -.02), .06), .06).cut(v.rody(x, -.38, .13, -9, 9), .02)
    v.add(v.box((2.55, 3.65), (-1.04, 1.04), (z - .34, z + .34), .07), .04)
    v.cut(v.rodx(0, z, .52, -2.2, 9), .06)
    for y, q in ON(6, .74):
        v.cut(v.capsule((3.9, y, z + q), (4.3, y, z + q), .06), .015)
    v.add(v.box((-2.5, -1.2), (.70, .98), (z - .16, z + .16), .05), .03).add(v.capsule((-1.4, .95, z), (-1.05, 1.0, z + .28), .10), .03)
    return v.mesh()


def bow_arms():
    z, out = -1.45, []
    for s in (1, -1):
        P = C3((3.1, s * .9, z), (2.95, s * 2.4, z), (2.35, s * 4.2, z - .04), (1.5, s * 5.6, z))
        out.append(tube(P, np.linspace(.27, .15, len(P)), 14))
        out.append(at(_orb(), (1.45, s * 5.95, z), (0, 0, 90)))
    return join(out)


def _orb(r=.62, vox=.026):
    v = Vol((-r - .15, r + .15), (-r - .1, r + .1), (-r - .1, r + .1), vox)
    v.add(_ball(v, (0, 0, 0), r)).cut(np.minimum(np.broadcast_to(.035 - np.abs(v.X), v.F.shape), np.broadcast_to(np.sqrt(v.X ** 2 + v.Y ** 2 + v.Z ** 2), v.F.shape) - (r - .06)), .015)
    return v.add(v.rodx(0, 0, .22, -r - .1, r + .1, .04), .03).mesh()


def bow_bolt():
    """The bolt that waits in it, and the wire."""
    z = -1.45
    a = turned([(-1.9, 0), (-1.9, .24), (1.9, .24), (2.7, .06), (2.75, 0)], (0, 0, z), n=28)
    return join([a, tube([(1.45, -5.95, z), (-2.0, -.75, z)], .035, 8), tube([(1.45, 5.95, z), (-2.0, .75, z)], .035, 8)])


def deck_lamp(vox=.024):
    """A piece of the wall that somebody took: five light slots in a pressed frame, on a swivel. Its foot is y = 0, it stands out to +y and shines ahead."""
    v = Vol((-2.0, 2.3), (-.05, 2.6), (-1.25, 1.25), vox)
    v.add(v.box((-.75, .75), (0, .28), (-.55, .55), .07)).add(v.capsule((0, .1, 0), (0, .9, 0), .28), .10)
    for x, z in ((-.52, -.33), (.52, -.33), (-.52, .33), (.52, .33)):
        v.cut(v.rody(x, z, .09, .20, 9), .02)
    v.add(v.box((-1.7, 1.75), (.72, 2.45), (-.95, .95), .16))
    for x in np.linspace(-1.45, .7, 8):                                                                 # cooling, right round
        v.cut(v.meet(v.box((x - .07, x + .07), (.4, 3), (-2, 2)), -v.box((-3, 3), (.90, 2.27), (-.77, .77)), 0), .02)
    v.add(v.box((1.45, 2.05), (.62, 2.55), (-1.05, 1.05), .12), .03).cut(v.box((1.80, 9), (.80, 2.37), (-.86, .86), .1), .03)
    v.add(v.rody(-1.0, .0, .30, 2.4, 2.58, .04)).cut(v.box((-1.22, -.78), (2.52, 9), (-.04, .04)), .012)
    return v.mesh()


def deck_lit(vox=.024):
    v = Vol((1.6, 2.02), (.75, 2.45), (-.9, .9), vox)
    for k, (a, b) in enumerate((((-.70, -.18), (.12, .70)), ((-.70, .12), (.40, .70)), ((-.70, -.18), (.12, .70)), ((-.70, .12), (.40, .70)))):
        y = .98 + k * .40
        for z0, z1 in (a, b):
            v.add(v.capsule((1.86, y, z0 + .08), (1.86, y, z1 - .08), .125))
    return v.mesh()


def deck_guard(vox=.024):
    """The bars between."""
    v = Vol((1.75, 2.12), (.7, 2.5), (-.95, .95), vox)
    for k in range(5):
        v.add(v.box((1.86, 2.02), (.78 + k * .40 - .035, .78 + k * .40 + .035), (-.88, .88), .02))
    return v.mesh()


def big_cell():
    """Twice the pack: goes on the floor of the one there is. (0, 0, 0) is the middle of that floor."""
    return at(cell(), (0, 0, -1.45), (0, 0, 180), scale=1.12)


def big_slot():
    return at(cell_slot(), (0, 0, -1.45), (0, 0, 180), scale=1.12)


def big_strap():
    return at(cell_strap(), (0, 0, -1.45), (0, 0, 180), scale=1.12)


def lucky():
    """The droid's head on a bit of chain: it looks where the gun looks. Hangs from (0, 0, 0)."""
    return at(triclops(.030), (0, 0, -2.55), (0, 0, 90), scale=.62)


def lucky_eyes():
    return at(triclops_eyes(), (0, 0, -2.55), (0, 0, 90), scale=.62)


def lucky_chain():
    return join([chain([(0, 0, 0), (0, 0, -1.72)], .46, .060), at(ring(.20, .05), (0, 0, -1.86))])


ATTACH = dict(
    pilot_scope=dict(tag='Pilot\'s Scope', place='top', size=2, does=dict(sight=(-4.1, 0, 2.05), spread=.6), scope=dict(at=(-4.1, 0, 2.05), half=.95, power=3), parts=[('body', pilot_scope, 'deck_black', 0), ('glass', pilot_glass, 'scope_glass', 0), ('rim', pilot_rim, 'droid_copper', 0)]),
    smugglers_can=dict(tag='Smuggler\'s Can', place='muzzle', size=2, does=dict(quiet=.75, long=9.5, hurt=.95), parts=[('body', hush, 'greeble_ash', 0)]),
    flash_guard=dict(tag='Flash Guard', place='muzzle', size=1, does=dict(kick=.8, spread=.85, long=3.6), parts=[('body', flash_cone, 'steel', 0)]),
    bolt_bow=dict(tag='Bolt Bow', place='under', size=2, does=dict(fires='Rocket', ammo='RocketAmmo', use=1, wait=35), parts=[('body', bow, 'deck_black', 0), ('arms', bow_arms, 'steel', 0), ('bolt', bow_bolt, 'droid_copper', 0)]),
    deck_lamp=dict(tag='Deck Light', place='side', size=1, does=dict(light=1), parts=[('body', deck_lamp, 'hull_white', 0), ('guard', deck_guard, 'deck_black', 0), ('lit', deck_lit, 'deck_light', 0)]),
    wire_stock=dict(tag='Wire Stock', place='stock', size=2, does=dict(kick=.6), parts=[('body', frame_stock, 'deck_black', 0)]),
    strapped_cell=dict(tag='Strapped Cell', place='magazine', size=1, does=dict(more=20), parts=[('body', big_cell, 'greeble_ash', 0), ('slot', big_slot, 'ion_light', 0), ('strap', big_strap, 'spacer_hide', 0)]),
    scrap_friend=dict(tag='Scrap Friend', place='charm', size=1, does=dict(), parts=[('body', lucky, 'droid_copper', 0), ('eyes', lucky_eyes, 'droid_eye', 0), ('chain', lucky_chain, 'steel', 0)]))
