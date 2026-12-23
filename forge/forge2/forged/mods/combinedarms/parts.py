"""Combined Arms' own fittings, sculpted: helmets, sleeves, barrels that swap, and things that fold out of other things. Only its own.
In cm, facing -y, up +z, middle at 0. ATTACH: what it would put on a gun, standing as forge2/mounts.py says (x ahead, y left, z up)."""
import math

import numpy as np

from ...kit import bin as B
from ...kit.bin import at, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
TAU = 2 * math.pi
ring = lambda r, n=48, y=0.0, ph=0.0: np.array([(r * math.cos(t + ph), y, r * math.sin(t + ph)) for t in np.linspace(0, TAU, n, endpoint=False)])


def ball(c, r, n=22):
    return turned([(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=c, n=n * 2)


# ---------------------------------------------------------------- heads: one for each of them, none of them with a face
def pilot(vox=.030):
    """A flier's shell: a hood with a stripe over its crown, open in front for the visor, and two breathing hoses."""
    v = Clay((-1.75, 1.75), (-1.75, 1.75), (-1.75, 1.55), vox)
    v.add(v.egg((0, .10, .10), (1.42, 1.45, 1.38)))
    v.add(v.box((-1.02, 1.02), (-.9, 1.0), (-1.30, -.55), .35), .30)
    v.cut(v.meet(v.box((-.98, .98), (-3, -.35), (-.98, .52), .30), v.F * 0 + 9), .06)
    v.cut(v.egg((0, .05, .02), (1.20, 1.25, 1.16)))
    t = np.linspace(.42, 2.6, 26)
    v.add(v.worm(np.c_[0 * t, .10 - 1.42 * np.cos(t), .12 + 1.36 * np.sin(t)], .13), .10)                    # the seam under the stripe
    v.add(v.worm(C3((-1.0, -1.06, -.95), (-1.05, -1.02, .20), (-.80, -1.16, .56), (0, -1.36, .60), (.80, -1.16, .56), (1.05, -1.02, .20), (1.0, -1.06, -.95)), .10), .05)
    for s in (1, -1):
        v.add(v.rodx(.10, -.05, .46, *sorted((s * 1.25, s * 1.58)), .08), .05)
        v.cut(v.rodx(.10, -.05, .22, *sorted((s * 1.50, s * 1.9))), .03)
    return v.mesh()


def pilot_visor(vox=.030):
    v = Clay((-1.15, 1.15), (-1.45, .3), (-1.10, .70), vox)
    v.add(v.meet(v.egg((0, .10, -.10), (1.16, 1.36, 1.35)), v.box((-1.02, 1.02), (-2, .0), (-1.02, .56), .25), .05))
    return v.mesh()


def pilot_stripe():
    t = np.linspace(.50, 2.5, 30)
    P = np.c_[0 * t, .10 - 1.60 * np.cos(t), .12 + 1.54 * np.sin(t)]
    return B.strap(P, wide=.62, thick=.10, across=(1, 0, 0), stitch=False)[0]


def pilot_hoses():
    out = []
    for s in (1, -1):
        P = C3((s * .30, -1.10, -1.15), (s * .75, -1.25, -1.42), (s * 1.25, -.80, -1.45), (s * 1.45, -.10, -1.05))
        q = np.linspace(0, 1, len(P))
        L = spline(P, 6)
        out.append(tube(L, .17 + .035 * np.sign(np.sin(np.linspace(0, 60, len(L)))), 16))
    v = Clay((-.55, .55), (-1.65, -.6), (-1.55, -.75), .028)
    v.add(v.box((-.42, .42), (-1.50, -.7), (-1.38, -.92), .16))
    for k in range(3):
        v.cut(v.box((-.28, .28), (-2, -1.42), (-1.30 + k * .13, -1.235 + k * .13), .02), .01)
    return join(out + [v.mesh()])


def monk(vox=.028):
    """The monk's: a wide low bowl with one great opening, a grille for a mouth, and an ear each side that stands up like a tuning fork."""
    v = Clay((-1.95, 1.95), (-1.55, 1.4), (-1.30, 1.45), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .02), (1.50, 1.32, 1.14)))
    d = v.side(spline([(-1.24, .10), (-1.02, -.42), (-.40, -.72), (.40, -.72), (1.02, -.42), (1.24, .10), (.80, .74), (0, .94), (-.80, .74)], 8, closed=True))
    v.cut(v.meet(np.broadcast_to(d[:, None, :], v.F.shape), np.broadcast_to(-.10 - v.Y, v.F.shape)), .05)
    v.cut(v.egg((0, .12, .05), (1.30, 1.12, .94)))
    v.add(w(C3((.05, -1.18, -.84), (.62, -1.04, -.76), (1.16, -.60, -.46), (1.44, .0, -.12)), np.linspace(.20, .16, 22)), .08)   # the rim under it
    v.add(v.box((-.27, .27), (-1.46, -.9), (-1.06, -.60), .08), .04)
    for z in (-.97, -.83, -.69):
        v.cut(v.box((-.17, .17), (-3, -1.36), (z - .036, z + .036), .01), .01)
    v.add(w(C3((1.42, .10, -.38), (1.66, .08, .20), (1.60, .10, .92)), np.linspace(.27, .15, 15)), .08)
    for z in (.08, .50):
        v.cut(v.meet(np.broadcast_to(np.abs(v.X) - 1.36, v.F.shape), np.broadcast_to(.032 - np.abs(v.Z - np.float32(z)), v.F.shape)), .015)
    return v.mesh()


def _prow(lines, out, vox=.026):
    """A pane creased down its middle, pushed out like the bow of a boat."""
    v = Clay((-1.35, 1.35), (-1.75, .2), (-.85, 1.05), vox)
    d = v.side(lines)
    y = (np.interp(np.abs(v.x), [0, .6, 1.3], [-1.30 - out, -1.02 - out * .5, -.34]).astype(np.float32)[:, None] + .16 * np.abs(v.z - .1).astype(np.float32)[None])[:, None, :]
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y, y + .22 - v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .03))
    return v.mesh()


def monk_visor():
    """The pink half: it comes down to a point between the eyes."""
    return _prow([(-1.16, .06), (0, -.34), (1.16, .06), (.98, .44), (.62, .74), (0, .88), (-.62, .74), (-.98, .44)], .16)


def monk_eyes():
    """And the blue under it, in a V."""
    return _prow([(-1.20, .02), (0, -.40), (1.20, .02), (1.02, -.42), (.44, -.70), (.26, -.52), (-.26, -.52), (-.44, -.70), (-1.02, -.42)], .02)


def monk_tips():
    return join([at(turned([(0, 0), (0, .17), (.10, .175), (.26, .12), (.36, .03), (.37, 0)], axis='z', n=28), (s * 1.60, .10, .98)) for s in (1, -1)])


# ---------------------------------------------------------------- the monk's sleeve: he changes its bands and it is another weapon
def sleeve(vox=.032):
    """A white bell of a sleeve in rings, and a fist at the end of it. +z is where it hits."""
    v = Clay((-1.35, 1.35), (-1.35, 1.35), (-2.9, 2.35), vox)
    rr = np.interp(v.z, [-2.75, -2.3, -1.2, 0, .55, .75], [.35, .80, 1.12, 1.05, .86, .60]).astype(np.float32)[None, None, :]
    v.add(v.meet(np.broadcast_to(rr - np.hypot(v.X, v.Y), v.F.shape), np.minimum(v.Z + 2.75, .75 - v.Z), .12))
    for z in (-2.02, -1.35, -.70, -.05, .42):                                                              # its rings
        v.cut(v.meet(np.broadcast_to(np.hypot(v.X, v.Y) - rr + .10, v.F.shape), np.broadcast_to(.045 - np.abs(v.Z - np.float32(z)), v.F.shape)), .02)
    v.add(v.egg((0, .02, 1.28), (.88, .62, .72)), .10)                                                     # the back of the hand
    for i in range(4):
        x = -.60 + i * .40
        v.add(v.worm([(x, .20, 1.55), (x, -.22, 1.92), (x, -.66, 1.72), (x, -.70, 1.30)], [.24, .25, .22, .19]), .03)
    v.add(v.worm([(-.80, -.10, .82), (-.82, -.62, 1.02), (-.30, -.92, 1.22)], [.25, .24, .20]), .05)        # the thumb across
    for i in range(3):
        x = -.40 + i * .40
        v.cut(v.worm([(x, .30, 1.98), (x, -.45, 2.16), (x, -1.0, 1.75), (x, -1.0, 1.2)], .045), .03)
    v.cut(v.worm(C3((-.55, .55, 1.0), (0, .66, 1.12), (.55, .55, 1.0)), .035), .02)
    return v.mesh()


def sleeve_bands():
    f = lambda z: np.interp(z, [-2.75, -2.3, -1.2, 0, .55, .75], [.35, .80, 1.12, 1.05, .86, .60])
    out = []
    for a, e in ((-1.94, -1.43), (-.62, -.13)):
        P = [(z, f(z) + .035) for z in np.linspace(a, e, 7)]
        out.append(turned([(a, f(a) - .08)] + P + [(e, f(e) - .08)], axis='z', n=72))
    return join(out)


# ---------------------------------------------------------------- the big gun's barrels, and the socket they all go into
def socket(vox=.032):
    """The mouth of the big gun with nothing in it: a tan collar, black lugs, a bolt each side to let the barrel go. The hole is a hole."""
    v = Vol((-2.35, 2.35), (-1.2, 1.2), (-1.7, 1.75), vox)
    v.add(v.plate(K.cut_box((0, 0), 1.72, 1.45, .55), 1.0, .14))
    v.cut(v.rody(0, .10, .92, -3, 3), .10)
    v.cut(v.rody(0, .10, 1.10, -3, -.55), .05)
    for k in range(6):                                                                                       # what a barrel turns behind
        a = TAU * k / 6
        v.add(v.meet(v.plate([(q * math.cos(a + d), .10 + q * math.sin(a + d)) for q, d in ((1.20, -.20), (.80, -.26), (.80, .26), (1.20, .20))], .16, .03, y=-.42), v.F * 0 + 9), .02)
    v.cut(v.box((-.42, .42), (-3, -.72), (1.02, 3), .05), .03)                                               # sight groove
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.6, s * 1.95)), (-.42, .42), (-.35, .55), .08), .05)
        v.cut(v.box((s * 1.18 - .05, s * 1.18 + .05), (-3, -.9), (-.95, 1.05)), .02)
        for z in (-1.0, 1.08):
            v.cut(v.rody(s * 1.35, z, .11, -3, -.86), .03)
    return v.mesh()


def socket_bolts():
    out = []
    for s in (1, -1):
        p = B.barrel(.62, .34, bore=.10, sides=6, rifling=0, vox=.02)
        out.append(at(p, (s * 1.90, 0, .10), (0, 0, 0 if s > 0 else 180)))
    return join(out)


def tooth_barrel(vox=.028):
    """The quicksilver's: a barrel under a spine of shingled plates that open as it gets hot."""
    v = Vol((-2.5, 2.5), (-1.0, 1.0), (-1.0, 1.25), vox)
    v.add(v.rodx(0, 0, .62, -2.4, 2.4, .05))
    for i in range(6):
        x = -2.25 + i * .74
        v.add(v.plate([(x, -.55), (x + .60, -.70), (x + .74, .20), (x + .62, .98), (x + .30, 1.05), (x, .62)], v.map(lambda X, Z: np.clip(.92 - .42 * np.clip(Z - .1, 0, 9), .2, 1)), .05))
        v.cut(v.box((x + .12, x + .34), (-3, 3), (-.18, .10), .03), .02)
    v.cut(v.rodx(0, 0, .40, -9, 9), .04)
    v.cut(v.rodx(0, 0, .52, 2.15, 9), .03)
    return v.mesh()


def ram(vox=.030):
    """One of the mantis's two rams: an orange housing with toothed edges, open behind the piston."""
    v = Vol((-2.3, 1.55), (-1.15, 1.15), (-1.15, 1.25), vox)
    v.add(v.plate([(-2.1, -.75), (-2.25, .20), (-1.75, .92), (1.05, 1.02), (1.45, .55), (1.45, -.62), (1.0, -.95), (-1.6, -.98)], .86, .16))
    v.cut(v.rodx(0, 0, .55, .1, 9), .06)
    for i in range(5):
        x = -1.55 + i * .58
        v.add(v.box((x, x + .28), (-.98, .98), (.86, 1.14), .06), .02)
        v.cut(v.box((x + .02, x + .26), (-3, -.74), (-.62, -.40), .04), .02)
    v.cut(v.plate([(-1.85, .10), (.80, .30)], .16, 0, y=-.95, width=.30), .03)
    v.cut(v.plate([(-1.85, .10), (.80, .30)], .16, 0, y=.95, width=.30), .03)
    v.cut(v.rodx(0, 0, .30, -9, -1.9), .04)
    return v.mesh()


def ram_piston(vox=.026):
    v = Clay((.0, 3.6), (-.95, .95), (-.95, .95), vox)
    v.add(v.rodx(0, 0, .42, .1, 2.0, .04))
    for x in (1.62, 1.80, 1.98):
        v.add(B._tube(v, .1, .56, x - .05, x + .05, .02))
    v.add(v.box((2.05, 2.72), (-.72, .72), (-.72, .72), .12), .05)
    for y, z in ((-.42, .42), (.42, .42), (-.42, -.42), (.42, -.42)):                                            # four blunt teeth
        v.add(v.meet(np.broadcast_to(.31 - np.maximum(np.abs(v.Y - y), np.abs(v.Z - z)) - .30 * np.clip(v.X - 2.75, 0, 9), v.F.shape), np.minimum(v.X - 2.5, 3.25 - v.X), .05), .03)
    return v.mesh()


def flame_cowl(vox=.030):
    """The firebrand's: a red hood over two bores, with a grille where the heat goes."""
    v = Clay((-1.55, 1.55), (-1.6, 1.4), (-1.25, 1.35), vox)
    d = v.side(spline([(-1.35, -.70), (-1.42, .25), (-.95, .95), (-.35, 1.18), (.35, 1.18), (.95, .95), (1.42, .25), (1.35, -.70), (.8, -1.05), (-.8, -1.05)], 8, closed=True))
    y = (-1.25 + .28 * np.abs(v.x)[:, None] + .10 * np.abs(v.z)[None]).astype(np.float32)[:, None, :]
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y, 1.2 - v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .14))
    for s in (1, -1):
        v.add(v.rody(s * .60, -.22, .52, -1.42, 0, .06), .04)
        v.cut(v.rody(s * .60, -.22, .37, -9, 9), .05)
        v.cut(v.worm([(s * 1.12, -.95, .20), (s * .74, -1.1, .72)], .075), .03)
        v.cut(v.worm([(s * .92, -1.0, .10), (s * .58, -1.15, .58)], .075), .03)
    for k in range(3):
        v.cut(v.box((-.24 + .05 * k, .24 - .05 * k), (-9, -.70), (.36 + k * .24, .47 + k * .24), .03), .02)
    v.add(v.capsule((0, -1.05, 1.18), (0, .9, 1.22), .09), .05)
    return v.mesh()


def cog(vox=.026):
    """The white plate on the shotgun's flank: eight scallops, and a window shaped like a clover onto the shells."""
    v = Vol((-1.7, 1.7), (-.55, .45), (-1.7, 1.7), vox)
    d = v.map(lambda x, z: 1.42 + .12 * np.cos(8 * np.arctan2(z, x)) - np.hypot(x, z))
    v.add(v.plate(np.array(d), .24, .08))
    v.cut(np.broadcast_to(np.minimum((d - .16)[:, None, :], -.16 - v.Y), v.F.shape), .03)
    v.add(v.rody(0, 0, .98, -.30, 0, .06), .04)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        v.cut(v.rody(.50 * math.cos(a), .50 * math.sin(a), .36, -9, 9), .05)
        v.cut(v.rody(1.16 * math.cos(a + math.pi / 4), 1.16 * math.sin(a + math.pi / 4), .10, -9, 9), .02)
    v.add(v.rody(0, 0, .24, -.42, .24, .05), .05)
    v.cut(v.box((-.18, .18), (-9, -.36), (-.035, .035)), .01)
    return v.mesh()


def cog_shells():
    out = []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        P = [(-.02, 0), (-.02, .10), (.02, .12), (-.04, .16), (-.04, .31), (.02, .34), (.35, .34), (.35, 0)]
        out.append(turned([(y, r) for y, r in P], at=(.50 * math.cos(a), .02, .50 * math.sin(a)), axis='y', n=36))
    return join(out)


def wings(vox=.026):
    """The Icarus launcher's: feathers cut out of sheet, layer over layer, to bolt along a barrel."""
    v = Clay((-.35, 3.5), (-.42, .32), (-1.30, 2.25), vox)
    for i in range(5):
        a = math.radians(24 - i * 15)
        L = 3.15 - i * .40
        u, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        o = np.array([.05, .55 - i * .22])
        P = [o - n * .17, o + n * .17, o + u * (L - .35) + n * .20, o + u * L + n * .02, o + u * (L - .22) - n * .20]
        y = -.02 - .075 * (4 - i) * .5
        v.add(v.plate(P, .055, .02, y=y))
        v.cut(v.plate([o + u * .5, o + u * (L - .55)], .05, 0, y=y - .06, width=.045), .01)
    v.add(v.plate([(-.25, -.95), (.40, -.75), (.55, .75), (-.10, 1.05)], .16, .06, y=-.02), .04)
    for z in (-.55, .0, .60):
        v.add(v.rody(.13, z, .13, -.28, .1, .04), .02)
        v.cut(v.box((.04, .22), (-9, -.235), (z - .02, z + .02)), .005)
    return v.mesh()


def caltrop():
    """The rivet after it has landed: four hooked legs snap out of a brass hub, and it waits."""
    out = []
    D = np.array([(0, 0, 1.0), (.94, 0, -.33), (-.47, .816, -.33), (-.47, -.816, -.33)])
    for d in D:
        u = np.cross(d, (0.3, 1, .2))
        u /= np.linalg.norm(u)
        t = np.linspace(0, 1, 14)
        P = np.outer(.25 + 1.75 * t, d) + np.outer(.16 * np.sin(t * math.pi), u)
        out.append(tube(P, np.interp(t, [0, .10, .16, .7, 1], [.20, .20, .13, .12, .008]), 14))
    return join(out)


def caltrop_hub(vox=.022):
    v = Clay((-.62, .62), (-.62, .62), (-.62, .62), vox)
    v.add(v.egg((0, 0, 0), (.42, .42, .42)))
    for d in np.array([(0, 0, 1.0), (.94, 0, -.33), (-.47, .816, -.33), (-.47, -.816, -.33)]):
        v.add(v.capsule(d * .30, d * .44, .20), .06)
    v.cut(v.worm(ring(.43, 40), .03), .02)
    return v.mesh()


def mine(vox=.028):
    """The stone the monk throws: a white cross holding four green cells and a fifth. It holds on to whatever it lands on."""
    v = Clay((-1.95, 1.95), (-.75, .60), (-1.95, 1.95), vox)
    v.add(v.plate([(0, 1.414), (1.414, 0), (0, -1.414), (-1.414, 0)], .26, .10))
    for k in range(4):
        a = k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        v.add(v.box(sorted((c * 1.45 - .30, c * 1.45 + .30)), (-.46, .36), sorted((s * 1.45 - .30, s * 1.45 + .30)), .08), .04)
        v.cut(v.rody(1.45 * c, 1.45 * s, .15, -9, -.34), .03)
        b = a + math.pi / 4
        v.cut(v.egg((.72 * math.cos(b), -.34, .72 * math.sin(b)), (.46, .34, .46)), .05)
        v.add(v.worm([(.35 * c, -.30, .35 * s), (1.2 * c, -.34, 1.2 * s)], .11), .05)
        v.add(v.worm(C3((1.45 * c, .20, 1.45 * s), (1.72 * c, .38, 1.72 * s), (1.62 * c, .55, 1.62 * s)), [.12] * 7 + [.09] * 7 + [.02]), .03)     # its claws
    v.add(v.rody(0, 0, .46, -.46, 0, .06), .05)
    v.cut(v.egg((0, -.50, 0), (.34, .30, .34)), .04)
    return v.mesh()


def mine_cells():
    out = [ball((0, -.40, 0), .30)]
    for k in range(4):
        b = k * math.pi / 2 + math.pi / 4
        out.append(ball((.72 * math.cos(b), -.22, .72 * math.sin(b)), .37))
        out.append(ball((1.45 * math.cos(b - math.pi / 4), -.36, 1.45 * math.sin(b - math.pi / 4)), .12))
    return join(out)


def gauge(vox=.026):
    """The heat gauge off its dial and onto the gun: a white back plate, the glass standing in it, a pip for each time you were warned."""
    v = Clay((-1.05, 1.25), (-.5, .35), (-2.25, 2.15), vox)
    v.add(v.plate(spline([(-.42, 1.75), (0, 1.98), (.42, 1.75), (.46, .2), (.50, -.85), (.88, -1.35), (.62, -1.95), (0, -2.12), (-.62, -1.95), (-.88, -1.35), (-.50, -.85), (-.46, .2)], 7, closed=True), .20, .08))
    v.cut(v.worm([(0, -.26, -1.35), (0, -.26, 1.55)], .30), .03)
    v.cut(v.egg((0, -.24, -1.38), (.56, .34, .56)), .03)
    for i in range(9):
        z = -.60 + i * .27
        v.add(v.box((.42, 1.05 if i % 4 == 0 else .80), (-.17, .05), (z - .05, z + .05), .02), .02)
    for z in (1.35, .25):
        v.add(v.rody(-.68, z, .20, -.24, .10, .05), .03)
        v.cut(v.rody(-.68, z, .10, -9, -.12), .02)
    for z in (1.72, -1.0):
        v.add(v.worm([(-.40, -.10, z), (-.30, -.42, z), (.30, -.42, z), (.40, -.10, z)], .07), .03)
    return v.mesh()


def gauge_red():
    a = turned([(-.75, .0), (-.75, .135), (.55, .135), (.62, 0)], at=(0, -.24, 0), axis='z', n=28)
    return join([a, ball((0, -.24, -1.38), .42)])


def gauge_glass():
    t = np.linspace(0, math.pi / 2, 9)
    return turned([(.63, .235)] + [(1.45 + .235 * math.sin(a), max(0, .235 * math.cos(a))) for a in t], at=(0, -.24, 0), axis='z', n=36)


def lever(vox=.024):
    """The carbine's crank: throw it over and the tank lights up again. A ball on it, polished by a palm."""
    v = Clay((-1.25, 2.35), (-.95, .45), (-.95, .95), vox)
    v.add(v.rody(-.35, 0, .72, -.22, .30, .08))
    v.cut(v.meet(np.broadcast_to(np.minimum(v.rody(-.35, 0, .60, -9, 9), .0 - v.rody(-.35, 0, .44, -9, 9)), v.F.shape), np.broadcast_to(-.10 - v.Y, v.F.shape)), .02)
    v.add(v.rody(-.35, 0, .34, -.40, .1, .06), .04)
    for k in range(12):
        a = TAU * k / 12
        v.cut(v.rody(-.35 + .74 * math.cos(a), .74 * math.sin(a), .085, -9, 9), .02)
    v.add(v.worm(C3((-.35, -.35, 0), (.35, -.52, .10), (1.05, -.50, .24), (1.70, -.42, .30)), np.linspace(.24, .15, 22)), .08)
    v.add(v.egg((1.86, -.40, .32), (.36, .36, .36)), .04)
    return v.mesh()


def cell(vox=.028):
    """A tank with lightning kept in it, between two black collars with fins."""
    v = Vol((-2.3, 2.3), (-1.05, 1.05), (-1.05, 1.05), vox)
    for s in (1, -1):
        v.add(v.rodx(0, 0, .88, *sorted((s * 1.15, s * 2.10)), .10))
        for i in range(3):
            v.cut(B._tube(v, .70, 2, *sorted((s * (1.32 + i * .24), s * (1.42 + i * .24)))), .02)
        v.add(v.rodx(0, 0, .30, *sorted((s * 2.0, s * 2.25)), .05), .04)
        v.cut(v.rodx(0, 0, .60, *sorted((s * 1.0, s * 1.30))), .02)
    for y, z in B.RING(3, .78, 60):
        v.add(v.capsule((-1.3, y, z), (1.3, y, z), .10), .03)
    return v.mesh()


def cell_glass():
    P = [(-1.20, 0), (-1.20, .55), (1.20, .55), (1.20, 0)]
    return turned(P, n=48)


def cell_bolt():
    """Three bolts crawling over the glass, the brightest one in front."""
    rng, out = np.random.default_rng(5), []
    for a, r in ((math.pi, .085), (math.pi + .95, .055), (math.pi + 3.0, .075)):
        x = np.linspace(-1.25, 1.25, 12)
        t = a + rng.uniform(.18, .62, 12) * np.where(np.arange(12) % 2, 1, -1)
        out.append(tube(np.c_[x + rng.uniform(-.07, .07, 12), .62 * np.cos(t), .62 * np.sin(t)], r, 8))
    return join(out)


def candle(vox=.024):
    """The candle on its dish. It is not much, but hold it long enough and the whole room burns."""
    v = Clay((-1.35, 1.75), (-1.35, 1.35), (-1.75, .95), vox)
    q = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(1.18 - q, v.F.shape), np.broadcast_to(.10 - np.abs(v.Z + 1.58 - .32 * np.clip((q - .72) / .46, 0, 1) ** 2), v.F.shape), .05))
    v.add(v.worm(C3((1.05, 0, -1.40), (1.50, 0, -1.10), (1.58, 0, -.70), (1.25, 0, -.62), (1.12, 0, -.95)), .085), .05)
    v.add(v.capsule((0, 0, -1.55), (0, 0, -1.25), .52), .08)
    return v.mesh()


def candle_wax(vox=.024):
    v = Clay((-.75, .75), (-.75, .75), (-1.45, 1.0), vox)
    v.add(v.capsule((0, 0, -1.2), (0, 0, .55), .42))
    v.cut(v.egg((.05, -.02, .98), (.30, .30, .26)), .05)
    for a, L, w in ((.4, .9, .11), (1.7, .5, .09), (2.9, 1.3, .12), (4.2, .75, .10), (5.3, 1.1, .11)):
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(.34 * c, .34 * s, .72), (.42 * c, .42 * s, .30), (.44 * c, .44 * s, .72 - L)], [w * .6, w * .8, w * 1.2]), .05)
    v.add(v.capsule((.04, 0, .70), (.06, 0, .98), .035), .01)
    return v.mesh()


def candle_flame(vox=.024):
    v = Clay((-.45, .55), (-.4, .4), (.70, 2.2), vox)
    v.add(v.worm(C3((.06, 0, 1.0), (.02, 0, 1.22), (.08, 0, 1.55), (.16, 0, 2.02)), np.interp(np.linspace(0, 1, 22), [0, .35, 1], [.14, .27, .01])))
    return v.mesh()


def tiny_box(vox=.032):
    """The box the small skeletons live in: black tread plate, a lid that is shut, and a slot for them to look out of."""
    v = Vol((-1.95, 1.95), (-1.20, 1.20), (-1.40, 1.05), vox)
    v.add(v.box((-1.75, 1.75), (-1.0, 1.0), (-1.30, .95), .06))
    v.cut(v.box((-1.52, 1.52), (-.82, .82), (-1.10, .80), .05))
    v.cut(v.box((-1.50, 1.50), (-9, -.5), (.18, .74), .08), .04)                                             # the slot
    v.add(v.box((-1.84, 1.84), (-1.08, 1.08), (.80, 1.0), .06), .02)
    for i in range(9):                                                                                       # tread
        for k in range(3):
            x, z, t = -1.28 + i * .32, -.86 + k * .32, 1 if (i + k) % 2 else -1
            v.add(v.capsule((x - .08, -1.0, z - .08 * t), (x + .08, -1.0, z + .08 * t), .045), .01)
    return v.mesh()


def tiny_stripes(vox=.028):
    """Yellow in slants round its front: what is inside is dangerous, or thinks so."""
    v = Vol((-1.9, 1.9), (-1.12, -.94), (-1.42, .25), vox)
    u = v.map(lambda x, z: .5 - np.abs(((x + z) / .34) % 1 - .5) * 2)
    frame = v.map(lambda x, z: np.maximum(np.minimum(.13 - np.abs(z + 1.17), 1.72 - np.abs(x)), np.maximum(np.minimum(.11 - np.abs(z - .06), 1.72 - np.abs(x)), np.minimum(np.minimum(.12 - np.abs(np.abs(x) - 1.60), z + 1.30), .17 - z))))
    d = np.minimum(np.array(u) * .17, np.array(frame)).astype(np.float32)
    v.add(v.meet(np.broadcast_to(d[:, None, :], v.F.shape), np.broadcast_to(np.minimum(v.Y + 1.045, -.96 - v.Y), v.F.shape), .012))
    return v.mesh()


def tiny_bones(vox=.022):
    """Four of them looking out."""
    out = []
    for x, tip, up in ((-1.08, 7, .0), (-.36, -9, .03), (.37, 5, .0), (1.09, -7, .02)):
        v = Clay((-.40, .40), (-.55, .48), (-.45, .42), vox)
        v.add(v.egg((0, .02, .05), (.31, .36, .27)))
        v.add(v.box((-.17, .17), (-.36, .0), (-.38, -.05), .07), .07)
        v.cut(v.eggs((.135, -.36, .02), (.105, .24, .095)), .012)
        v.cut(v.egg((0, -.40, -.10), (.040, .14, .060)), .008)
        for k in range(4):
            v.cut(v.worm([(-.105 + .07 * k, -.42, -.20), (-.105 + .07 * k, -.38, -.42)], .016), .004)
        out.append(at(v.mesh(), (x, -.62, .48 + up), (0, tip, tip * 1.2), scale=.98))
    return join(out)


def milk(vox=.028):
    """What the small skeletons take instead of ammunition: a carton of milk."""
    v = Vol((-1.0, 1.0), (-1.0, 1.0), (-1.7, 1.75), vox)
    v.add(v.box((-.85, .85), (-.85, .85), (-1.6, .72), .06))
    h = np.clip((v.Z - .68) / .72, 0, 1)
    v.add(v.meet(np.broadcast_to(.86 - np.abs(v.X), v.F.shape), v.meet(np.broadcast_to(.86 - .80 * h - np.abs(v.Y), v.F.shape), np.minimum(v.Z - .5, 1.42 - v.Z), .03), .04))
    v.add(v.box((-.86, .86), (-.065, .065), (1.30, 1.66), .03), .02)
    v.cut(np.broadcast_to(np.minimum(np.minimum(np.abs(v.X) - .70, .62 - np.abs(v.Y) - .75 * np.clip(v.Z - .78, 0, 9)), np.minimum(v.Z - .78, 1.35 - v.Z)), v.F.shape), .04)      # the ends tuck in
    return v.mesh()


def milk_label():
    """Its band, and the drip."""
    b = Board((-.88, .88), (-1.62, .72), 100)
    P = [(-.86, -1.58), (.86, -1.58), (.86, -.62)] + [(x, -.62 + .20 * math.sin(x * 7.5) + (.14 if abs(x + .25) < .18 else 0)) for x in np.linspace(.80, -.80, 26)] + [(-.86, -.62)]
    m = b.fill(P)
    b.put('raised', m)
    a = relief(b, P, .02, .035, full=.05, vox=.022, round_=.01)
    front = at(a, (0, -.835, 0))
    return join([front] + [at(at(a, (0, -.835, 0)), turn=(0, 0, q)) for q in (90, 180, 270)])


def milk_words():
    v = Vol((-.9, .9), (-.07, .07), (-.15, .5), .016)
    h = np.zeros((len(v.x), len(v.z)), np.float32) - 9
    rows = [''] * 6
    for ch in 'MILK':
        rows = [r + q + '0' for r, q in zip(rows, K.FONT[ch].split())]
    W_ = len(rows[0]) - 1
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == '1':
                x, z = (i - W_ / 2) * .064, .18 + (3 - j - 1) * .064
                h = np.maximum(h, np.minimum(np.minimum(v.x - x, x + .064 - v.x)[:, None], np.minimum(v.z - z, z + .064 - v.z)[None]) + .004)
    v.add(v.meet(np.broadcast_to(h[:, None, :], v.F.shape), np.broadcast_to(.035 - np.abs(v.Y), v.F.shape)))
    a = v.mesh()
    return join([at(a, (0, -.86, 0)), at(at(a, (0, -.86, 0)), turn=(0, 0, 180))])


# name: (its solid, its material on the sheet, blood 0)
SHEET = dict(pilot=(pilot, 'monk_white', 0), monk=(monk, 'monk_white', 0), sleeve=(sleeve, 'monk_white', 0), socket=(socket, 'blast_tan', 0), tooth_barrel=(tooth_barrel, 'monk_white', 0), ram=(ram, 'module_orange', 0),
             flame_cowl=(flame_cowl, 'module_orange', 0), cog=(cog, 'monk_white', 0), wings=(wings, 'gunmetal', 0), caltrop=(caltrop, 'gunmetal', 0), mine=(mine, 'monk_white', 0), gauge=(gauge, 'arti_blue', 0),
             lever=(lever, 'arti_blue', 0), cell=(cell, 'gunmetal', 0), candle=(candle, 'arti_blue', 0), tiny_box=(tiny_box, 'gunmetal', 0), milk=(milk, 'monk_white', 0))
WITH = dict(pilot=[('pilot_visor', pilot_visor, 'visor_blue'), ('pilot_stripe', pilot_stripe, 'module_orange'), ('pilot_hoses', pilot_hoses, 'gunmetal')], monk=[('monk_visor', monk_visor, 'visor_pink'), ('monk_eyes', monk_eyes, 'visor_blue'), ('monk_tips', monk_tips, 'visor_pink')],
            sleeve=[('sleeve_bands', sleeve_bands, 'visor_pink')], socket=[('socket_bolts', socket_bolts, 'gunmetal')], ram=[('ram_piston', ram_piston, 'gunmetal')], cog=[('cog_shells', cog_shells, 'module_orange')],
            caltrop=[('caltrop_hub', caltrop_hub, 'brass')], mine=[('mine_cells', mine_cells, 'cell_green')], gauge=[('gauge_red', gauge_red, 'hot_red'), ('gauge_glass', gauge_glass, 'hud_glass')],
            cell=[('cell_glass', cell_glass, 'hud_glass'), ('cell_bolt', cell_bolt, 'spark')], candle=[('candle_wax', candle_wax, 'monk_white'), ('candle_flame', candle_flame, 'wick_flame')], tiny_box=[('tiny_bones', tiny_bones, 'monk_white'), ('tiny_stripes', tiny_stripes, 'warn_yellow')],
            milk=[('milk_label', milk_label, 'visor_blue'), ('milk_words', milk_words, 'visor_blue')])


# ================================================================ what goes on a gun
def _x(part, to=(0, 0, 0), scale=1.0):
    """A thing that faces -y, turned to face ahead (+x)."""
    return at(part, to, (0, 0, 90), scale=scale)


def vent(vox=.030):
    """Vent nozzle: let the heat out of the front."""
    v = Clay((-1.6, 5.4), (-1.8, 1.8), (-1.75, 1.95), vox)
    v.add(v.rodx(0, 0, 1.25, -1.4, .6, .10))
    B.knurl(v, -1.2, -.2, 1.25, 26, .05)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [.4, 1.2, 3.8, 5.0], [1.15, 1.45, 1.45, 1.70]), .4, 5.0, .10), .05)
    for i in range(5):                                                                                       # petals, turned back a little more each time
        x = 1.25 + i * .56
        v.cut(B._tube(v, 1.12, 9, x, x + .24), .03)
    for k in range(4):
        a = TAU * (k + .5) / 4
        v.add(v.capsule((.6, 1.32 * math.cos(a), 1.32 * math.sin(a)), (4.2, 1.32 * math.cos(a), 1.32 * math.sin(a)), .20), .04)
    v.cut(v.rodx(0, 0, .85, -9, 9), .06)
    v.cut(v.rodx(0, 0, lambda x: np.interp(x, [3.4, 5.0], [.85, 1.45]), 3.4, 9), .04)
    v.cut(v.rodx(0, 0, 1.0, -9, -.2), .04)
    return v.mesh()


def vent_core(vox=.030):
    """Red hot, and seen between the petals."""
    v = Vol((.9, 4.4), (-1.25, 1.25), (-1.25, 1.25), vox)
    v.add(B._tube(v, .90, 1.10, 1.0, 4.2, .02))
    v.cut(v.rodx(0, 0, .90, -9, 9))
    return v.mesh()


def scope(vox=.034):
    """The cannon's one eye: a wide window with a red edge you look through with both of yours."""
    v = Clay((-3.0, 3.2), (-2.1, 2.1), (-.12, 3.3), vox)
    v.add(v.box((-2.2, 2.2), (-.85, .85), (0, .42), .08))
    for x in (-1.5, 1.5):
        v.cut(v.box((x - .16, x + .16), (-9, 9), (-9, .14)), .02)
    v.add(v.box((-1.1, 1.1), (-.55, .55), (.3, 1.0), .12), .12)
    h = v.map(lambda x, z: np.interp(x, [-2.8, -1.6, 1.2, 3.0], [1.55, 1.75, 1.95, 1.85]))
    v.add(v.plate(np.array([(-2.75, .95), (-2.55, 2.75), (-1.6, 3.0), (1.4, 3.15), (2.95, 2.85), (2.95, .85), (1.2, .70), (-1.6, .75)]), h, .22), .10)
    for i in range(4):
        v.cut(v.box((-1.2 + i * .62, -.92 + i * .62), (-9, -1.55), (1.3, 2.5), .05), .03)
        v.cut(v.box((-1.2 + i * .62, -.92 + i * .62), (1.55, 9), (1.3, 2.5), .05), .03)
    v.cut(v.meet(np.broadcast_to(1.32 - np.abs(v.Y), v.F.shape), np.broadcast_to(.72 - np.abs(v.Z - 1.88), v.F.shape), .22), .06)
    return v.mesh()


def scope_ring(vox=.030):
    v = Vol((-3.0, -2.2), (-1.6, 1.6), (.9, 2.9), vox)
    a = v.meet(np.broadcast_to(1.42 - np.abs(v.Y), v.F.shape), np.broadcast_to(.82 - np.abs(v.Z - 1.88), v.F.shape), .28)
    b = v.meet(np.broadcast_to(1.27 - np.abs(v.Y), v.F.shape), np.broadcast_to(.67 - np.abs(v.Z - 1.88), v.F.shape), .20)
    v.add(v.meet(np.minimum(a, -b), np.minimum(v.X + 2.92, -2.35 - v.X), .04))
    return v.mesh()


def scope_eye(vox=.030):
    """Four brackets and a dot, hung in the window."""
    out = []
    for s in (1, -1):
        for t in (1, -1):
            p = lambda y, z: (1.6, s * y, 1.88 + t * z)
            out.append(tube([p(.16, .34), p(.34, .34), p(.34, .16)], .030, 8))
    out.append(ball((1.6, 0, 1.88), .055, 12))
    out += [tube([(1.6, s * .40, 1.88), (1.6, s * 1.30, 1.88)], .014, 6) for s in (1, -1)]
    return join(out)


def small_gun(vox=.034):
    """Your gun's own, smaller gun: a blaster hung nose first under the barrel, with a grip too small for you."""
    v = Clay((-3.4, 6.1), (-1.25, 1.25), (-5.0, .10), vox)
    v.add(v.box((-1.8, 2.6), (-.55, .55), (-.55, 0), .06))
    v.add(v.plate(spline([(-2.9, -.95), (-2.6, -.50), (0, -.42), (3.0, -.50), (4.9, -.92), (5.6, -1.35), (5.6, -1.75), (4.6, -2.05), (1.4, -2.15), (-2.2, -2.15), (-3.0, -1.6)], 7, closed=True), v.map(lambda x, z: np.interp(x, [-3, -1, 3, 5.6], [.70, 1.0, .95, .55])), .26), .08)
    v.add(v.plate([(-2.4, -1.95), (-.9, -1.95), (-1.35, -4.55), (-1.75, -4.80), (-2.85, -4.60), (-3.05, -4.2)], .52, .18), .10)
    v.add(v.plate(spline([(-.95, -2.0), (-.95, -3.05), (-.35, -3.40), (.45, -3.15), (.75, -2.0)], 9), .22, .08, width=.24), .05)
    v.cut(v.rodx(0, -1.52, .34, 2.4, 9), .05)
    v.cut(v.rodx(0, -1.52, .24, .4, 9))
    for i in range(5):
        v.cut(v.plate([(-2.05 + i * .34, -.62), (-2.25 + i * .34, -1.35)], .12, 0, width=.13, y=-.98), .02)
        v.cut(v.plate([(-2.05 + i * .34, -.62), (-2.25 + i * .34, -1.35)], .12, 0, width=.13, y=.98), .02)
    for s in (1, -1):
        for i in range(6):
            v.cut(v.plate([(-1.35 - i * .055 - .95, -2.55 - i * .32), (-1.35 - i * .055 - .10, -2.55 - i * .32)], .07, 0, width=.09, y=s * .52), .02)
        v.add(v.rody(1.55, -1.42, .50, *sorted((s * .80, s * 1.12)), .06), .04)
    v.add(v.plate(spline([(-.35, -2.05), (-.45, -2.45), (-.28, -2.85)], 8), .14, .05, width=.20), .03)
    return v.mesh()


def small_gun_white(vox=.030):
    v = Clay((-2.0, 5.2), (-1.35, 1.35), (-2.15, -.45), vox)
    v.add(v.plate(spline([(2.4, -.75), (3.9, -.85), (4.6, -1.30), (4.2, -1.75), (2.7, -1.80), (2.35, -1.3)], 7, closed=True), v.map(lambda x, z: np.interp(x, [2.3, 4.6], [1.03, .84])), .06))
    v.cut(v.box((-9, 9), (-.62, .62), (-9, 9)))
    v.cut(v.rodx(0, -1.52, .45, -9, 9))
    for i in range(3):
        v.cut(v.box((2.95 + i * .42, 3.12 + i * .42), (-9, 9), (-1.62, -1.02), .03), .02)
    return v.mesh()


def small_gun_lamps():
    return join([ball((1.55, s * 1.05, -1.42), .30) for s in (1, -1)] + [turned([(5.2, 0), (5.2, .22), (5.3, .22), (5.36, 0)], at=(0, 0, -1.52), n=28)])


def side_candle(which):
    """The candle, on an arm that keeps it upright: your free hand can take it off and hold it up."""
    s = 1.55
    up = lambda p: at(p, (0, 4.1, 1.2), (0, 0, 90), scale=s)
    if which == 'arm':
        v = Clay((-.9, .9), (-.12, 4.6), (-2.3, .9), .034)
        v.add(v.box((-.75, .75), (0, .32), (-.75, .75), .08))
        for x in (-.48, .48):
            for z in (-.48, .48):
                v.add(v.rody(x, z, .15, .1, .45, .05), .02)
        v.add(v.worm(C3((0, .25, 0), (0, 1.1, -.25), (0, 2.1, -1.2), (0, 3.2, -1.72), (0, 4.1, -1.62)), np.linspace(.26, .20, 29)), .10)
        v.add(v.capsule((0, 4.1, -1.75), (0, 4.1, -1.5), .42), .08)
        return v.mesh()
    return up(dict(dish=candle, wax=candle_wax, flame=candle_flame)[which]())


def fist(which):
    """One of the mantis's rams, under a barrel."""
    f = lambda p: at(p, (.6, 0, -1.72), scale=1.15)
    if which == 'ram':
        v = Vol((-1.7, 1.7), (-.7, .7), (-.75, .05), .034)
        v.add(v.box((-1.5, 1.5), (-.52, .52), (-.7, 0), .08))
        for x in (-.9, .9):
            v.cut(v.rody(x, -.26, .13, -9, 9), .02)
        return join([f(ram()), v.mesh()])
    return f(ram_piston())


def third_barrel(which, vox=.030):
    """A barrel that was not there a moment ago: it springs out of the side when the trigger is held down. Blue sleeve on two arms, black barrel in it, and the springs that threw it."""
    if which == 'springs':
        out = []
        for x in (-1.5, 1.5):
            t = np.linspace(0, 1, 110)
            a = TAU * 6 * t
            out.append(tube(np.c_[x + .30 * t + .36 * np.cos(a), .42 + .62 * t, .36 * np.sin(a)], .075, 8))
        return join(out)
    v = Clay((-3.4, 5.9), (-.12, 2.6), (-1.25, 1.25), vox)
    if which == 'barrel':
        v.add(v.rodx(1.45, 0, .56, -3.0, 5.3, .05))
        for i in range(5):                                                                                   # rings to shed the heat
            v.add(v.rodx(1.45, 0, .72, 2.35 + i * .34, 2.50 + i * .34, .04), .02)
        v.add(v.rodx(1.45, 0, .80, 4.45, 5.60, .08), .04)
        v.cut(v.rodx(1.45, 0, .32, -9, 9), .04)
        v.cut(v.rodx(1.45, 0, .56, 5.35, 9), .08)
        for x in (4.72, 5.06):                                                                               # the brake's slots, right through
            v.cut(v.box((x, x + .17), (1.45 - .42, 1.45 + .42), (-9, 9), .04), .02)
        return v.mesh()
    v.add(v.box((-2.4, 2.3), (0, .42), (-.70, .70), .12))
    for x in (-1.5, 1.5):                                                                                    # the arms it swings on
        v.add(v.worm([(x, .3, 0), (x + .32, 1.2, 0)], .21), .05)
        v.cut(v.rody(x - .52 if x < 0 else x + .52, 0, .12, .22, 9), .02)
    v.add(v.rodx(1.45, 0, .98, -2.6, 2.0, .16), .05)
    v.add(v.rodx(1.45, 0, 1.08, -2.75, -1.95, .06), .03)
    for k in range(4):                                                                                       # its sleeve has windows, longest at the back
        x = -1.65 + k * .92
        v.cut(v.box((x, x + .56), (1.45, 9), (-.24, .24), .10), .04)
        v.cut(v.box((x, x + .56), (1.45 - .24, 1.45 + .24), (0, 9), .10), .04)
    v.cut(v.rodx(1.45, 0, .60, -9, 9), .05)
    return v.mesh()


def tag_of(which):
    """The carton on its chain: the top of the chain is 0."""
    if which == 'chain':
        return B.chain([(0, 0, .05), (0, 0, -1.7)], .52, .07)
    if which == 'cap':
        return B.at(B.ring(.24, .07), (0, 0, -1.78))
    return at(dict(box=milk, label=milk_label, words=milk_words)[which](), (0, 0, -3.35), (0, 0, 78), scale=.92)


P = lambda f, *a: (lambda: f(*a))
ATTACH = dict(
    vent=dict(tag='Vent Nozzle', place='muzzle', size=2, does=dict(kick=.75, hurt=1.15, long=5), parts=[('body', vent, 'module_orange', 0), ('core', vent_core, 'hot_red', 0)]),
    cyclops=dict(tag='Cyclops Scope', place='top', size=2, does=dict(sight=(-2.6, 0, 1.88)), parts=[('body', scope, 'arti_blue', 0), ('edge', scope_ring, 'hot_red', 0), ('eye', scope_eye, 'spark', 0)]),
    smaller_gun=dict(tag='Its Own, Smaller Gun', place='under', size=2, does=dict(fires='SecondWindLaser', ammo='Clip', use=1, wait=8), parts=[('body', small_gun, 'arti_blue', 0), ('cheeks', small_gun_white, 'monk_white', 0), ('lamps', small_gun_lamps, 'spark', 0)]),
    mantis=dict(tag='Mantis Ram', place='under', size=3, does=dict(blade=70, kick=.9), parts=[('ram', P(fist, 'ram'), 'module_orange', 0), ('piston', P(fist, 'piston'), 'gunmetal', 0)]),
    candle=dict(tag='Candle in a Dish', place='side', size=1, does=dict(light=1), parts=[('arm', P(side_candle, 'arm'), 'gunmetal', 0), ('dish', P(side_candle, 'dish'), 'visor_blue', 0), ('wax', P(side_candle, 'wax'), 'monk_white', 0), ('flame', P(side_candle, 'flame'), 'wick_flame', 0)]),
    third_barrel=dict(tag='The Third Barrel', place='side', size=2, does=dict(spread=1.3, hurt=1.35, kick=1.2), parts=[('sleeve', P(third_barrel, 'sleeve'), 'arti_blue', 0), ('barrel', P(third_barrel, 'barrel'), 'gunmetal', 0), ('springs', P(third_barrel, 'springs'), 'module_orange', 0)]),
    milk=dict(tag='Milk', place='charm', size=1, does=dict(), parts=[('chain', P(tag_of, 'chain'), 'gunmetal', 0), ('ring', P(tag_of, 'cap'), 'gunmetal', 0), ('box', P(tag_of, 'box'), 'monk_white', 0), ('label', P(tag_of, 'label'), 'visor_blue', 0), ('words', P(tag_of, 'words'), 'visor_blue', 0)]))
