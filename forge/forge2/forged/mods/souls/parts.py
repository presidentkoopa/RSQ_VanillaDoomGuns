"""The Golden Souls' own fittings, both games: toys, fairground, sweets, brass band. Only the Golden Souls'. In cm, facing -y, up +z, middle at 0;
the ATTACH ones stand the way mounts.py says, x to the muzzle. Everything is round-cornered and a size too thick."""
import math

import numpy as np
from scipy import ndimage as nd

from ...kit.bin import at, tube
from ...kit.ornament import Board
from ...kit.solids import join, spline
from ..relief import relief
from ..turning import LIN, Lathe, ball
from . import carving as K

C3 = lambda *P, n=7: spline(np.asarray(P, float), n)
TAU = 2 * math.pi


class Toy(Lathe):
    def puff(self, outline, thick, full, y=0.0, r=.06):
        """A shape cut out and blown up: `thick` either way at its fattest, reached `full` cm in from its edge."""
        d = self.side(outline)
        h = thick * np.sqrt(np.clip(1 - (1 - np.clip(d / full, 0, 1)) ** 2, 0, 1))
        return self.meet(np.broadcast_to(h[:, None, :] - np.abs(self.Y - np.float32(y)), self.F.shape), np.broadcast_to(d[:, None, :] + .02, self.F.shape), r)

    def ring(self, c, R, r, axis='y'):
        q = [self.X - np.float32(c[0]), self.Y - np.float32(c[1]), self.Z - np.float32(c[2])]
        a = q.pop('xyz'.index(axis))
        return np.broadcast_to((r - np.hypot(np.hypot(*q) - np.float32(R), a)).astype(np.float32), self.F.shape)

    def on(self, a, b, r=0.0):
        """Inside both, whatever shape each came in."""
        return self.meet(np.broadcast_to(np.float32(a), self.F.shape), np.broadcast_to(np.float32(b), self.F.shape), r)


def bulbs(P, r):
    return join([ball(p, r, 11) for p in P])


def _along(p):
    """A thing that faced you, turned to face the muzzle: its x becomes left and right."""
    v, f, b = p
    return np.c_[-v[:, 1], v[:, 0], v[:, 2]].astype(np.float32), np.ascontiguousarray(f), b


# ================================================================ what you came for
def soul(vox=.030):
    """A golden soul. It is a skull and it is pleased; it will not keep its edges still. (soul_eyes: what looks out)"""
    v = Toy((-2.15, 2.15), (-1.15, .85), (-2.15, 2.15), vox)
    A = [(95, .98), (112, .76), (128, .97), (146, .77), (163, .92), (182, .76), (201, .95), (219, .76), (238, .94), (257, .78), (273, .92), (291, .78), (310, .97), (329, .77), (347, .93), (5, .76), (24, .97), (44, .78), (62, 1.0), (79, .78)]
    v.add(v.puff(K.C(*[(2.05 * q * math.cos(math.radians(a)), 2.05 * q * math.sin(math.radians(a))) for a, q in A]), .62, .95))
    v.add(v.egg((0, -.12, .12), (1.42, .86, 1.36)), .30)                                               # the skull inside the shine
    v.add(v.egg((0, -.45, -.62), (.86, .52, .52)), .22)
    v.add(v.eggs((.92, -.40, -.26), (.36, .30, .30)), .20)                                             # cheeks
    v.add(v.worms(C3((.16, -.92, .66), (.55, -.92, .86), (1.02, -.62, .66)), .15), .12)
    v.cut(v.eggs((.52, -.98, .26), (.36, .52, .40), turn=-10), .08)
    v.cut(v.egg((0, -1.05, -.22), (.12, .36, .14)), .05)
    M = C3((-.92, -.62, -.52), (-.45, -.92, -.74), (0, -1.00, -.80), (.45, -.92, -.74), (.92, -.62, -.52))
    v.cut(v.worm(M, np.interp(LIN(0, 1, len(M)), [0, .15, .5, .85, 1], [.06, .20, .27, .20, .06])), .05)
    for x, w in ((-.50, .115), (-.24, .135), (.05, .135), (.56, .115)):                                # its teeth, and the gap
        z = -.60 + .13 * x * x
        v.add(v.worm([(x, -.72 + .24 * x * x, z + .06), (x, -.74 + .24 * x * x, z - .13)], w), .03)
    return v.mesh()


def soul_eyes():
    return join([ball((s * .50, -.62, .24), .15) for s in (1, -1)])


def star(vox=.028):
    """A big one: five fat points, a ridge up each, a groove round inside its edge, a button in the middle."""
    v = Toy((-2.1, 2.1), (-.8, .8), (-1.9, 2.1), vox)
    d = v.side(K.points((0, 0), 2.08, deep=.56))
    h = .10 + np.clip(d, 0, 9) * .44 - .075 * np.exp(-((d - .30) / .045) ** 2)
    v.add(v.on(h[:, None, :] - np.abs(v.Y), d[:, None, :], .13))
    v.add(v.egg((0, 0, 0), (.42, .66, .42)), .06)
    return v.mesh()


def coin(vox=.018):
    """What it all costs. A soul on it."""
    b = Board((-1.8, 1.8), (-1.8, 1.8), 110)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k - 1.8
    r, a = np.hypot(x, y), np.arctan2(y, x)
    K.soul(b, (0, 0), 1.18)
    b.ground *= 0
    b.raised = np.maximum(b.raised, ((r > 1.38) & (r < 1.70)).astype(np.float32))
    b.cut = np.maximum(b.cut, ((np.abs(((a / TAU * 30) % 1) - .5) > .40) & (r > 1.46)).astype(np.float32))
    return relief(b, [(1.7 * math.cos(q), 1.7 * math.sin(q)) for q in LIN(0, TAU, 90, endpoint=False)], .24, .20, full=.20, vox=vox, round_=.09)


# ================================================================ the band
def horn(vox=.032):
    """A trumpet's front end: the bell, open right through, the tube bent back under it, three valves up through both. Along x."""
    v = Toy((-3.4, 3.4), (-1.75, 1.75), (-2.3, 2.5), vox)
    v.add(v.worm(C3((-1.6, 0, -.95), (.4, 0, -.95), (1.35, 0, -.85), (1.85, 0, -.10), (1.45, 0, .55)), .28))
    v.add(v.worm(C3((-2.35, 0, .75), (-2.95, 0, .40), (-2.95, 0, -.55), (-2.35, 0, -.95), (-1.5, 0, -.95)), .30), .04)
    v.add(v.spin([(3.2, 1.62), (3.12, 1.70), (3.0, 1.62), (2.5, 1.10), (1.9, .78), (1.0, .58), (0, .50), (-2.4, .46), (-2.4, .30), (0, .34), (1.0, .42), (1.9, .62), (2.5, .94), (2.95, 1.42), (3.12, 1.58)], 'x', (0, 0, .75)), .04)
    for k in range(3):
        x = -1.35 + k * .95
        v.add(v.spin([(-1.75, 0), (-1.75, .30), (-1.62, .43), (1.25, .43), (1.40, .37), (1.40, 0)], 'z', (x, 0, 0)), .04)
        v.add(v.spin([(1.35, 0), (1.35, .13), (1.72, .13), (1.72, .30), (1.80, .33), (1.80, 0)], 'z', (x, 0, 0)))
        for z in (-1.45, 1.05):
            v.add(v.spin([(z - .10, .3), (z - .10, .48), (z + .10, .48), (z + .10, .3)], 'z', (x, 0, 0)), .02)
        if k < 2:
            for z in (.35, -.25):
                v.add(v.capsule((x, 0, z), (x + .95, 0, z + .25), .20), .04)
    v.cut(v.on(v.rodx(0, .75, .36, 1.05, 4), .8 + v.X * 0))
    return v.mesh()


def horn_buttons():
    out = []
    for k in range(3):
        v = Toy((-1.8 + k * .95, -.9 + k * .95), (-.5, .5), (1.7, 2.2), .022)
        v.add(v.spin([(1.78, 0), (1.78, .30), (1.90, .33), (2.0, .27), (1.95, 0)], 'z', (-1.35 + k * .95, 0, 0)))
        out.append(v.mesh())
    return join(out)


def key(vox=.028):
    """A wind-up key: two round ears with holes, a turned shank, a square end. It goes round."""
    v = Toy((-2.0, 2.0), (-.55, .55), (-2.7, 1.7), vox)
    out = K.S((0, 1.12), (.42, 1.30), (1.06, 1.46), (1.74, 1.06), (1.80, .30), (1.36, -.22), (.72, -.24), (.40, -.50), (.30, -.72))
    v.add(v.puff(np.vstack([out, (out * (-1, 1))[::-1]]), .30, .20))
    for s in (1, -1):
        v.cut(v.rody(s * 1.08, .58, .40, -9, 9), .12)
    v.add(v.spin([(-2.55, 0), (-2.55, .24), (-.62, .24), (-.60, .42), (-.42, .46), (-.30, .34), (-.2, 0)], 'z'), .06)
    v.add(v.spin([(-1.14, .1), (-1.14, .34), (-1.0, .36), (-.88, .34), (-.88, .1)], 'z'), .02)
    v.cut(v.on(np.maximum(np.abs(v.X), np.abs(v.Y)) - .185, -1.65 - v.Z))
    return v.mesh()


def musicbox(vox=.034):
    """A box of notes: a timber case, a speaker's cloth in a brass window (box_cloth, box_note), lamps up both sides that jump (box_lamps), and a key on top."""
    v = Toy((-1.9, 1.9), (-1.3, 1.3), (-1.8, 1.3), vox)
    v.add(v.box((-1.7, 1.7), (-1.05, 1.05), (-1.6, 1.05), .20))
    v.cut(v.box((-1.02, 1.02), (-9, -.82), (-1.05, .62), .10), .05)
    for s in (1, -1):
        v.cut(v.box(sorted((s * 1.18, s * 1.50)), (-9, -.90), (-1.15, .70), .06), .03)
        v.add(v.egg((s * 1.35, -.6, -1.62), (.24, .24, .16)), .03)
    for z in (-1.36, .84):
        v.cut(v.capsule((-3, -1.05, z), (3, -1.05, z), .045), .03)
    return v.mesh()


def box_brass(vox=.030):
    v = Toy((-1.4, 1.4), (-1.25, -.6), (-1.35, .95), vox)
    v.add(v.box((-1.14, 1.14), (-1.16, -.86), (-1.17, .74), .10)).cut(v.box((-.94, .94), (-9, 9), (-.97, .54), .08), .06)
    for x in (-1.02, 1.02):
        for z in (-1.05, .62):
            v.add(v.egg((x, -1.17, z), (.085, .07, .085)), .01)
    u = Toy((-.6, .6), (-.6, .6), (.9, 1.4), .03)
    u.add(u.spin([(1.0, 0), (1.0, .48), (1.14, .46), (1.2, .30), (1.32, .28), (1.32, 0)], 'z'))
    return join([v.mesh(), at(key(.032), (0, 0, 2.35), (0, 0, 24), scale=.60), u.mesh()])


def box_cloth():
    b = Board((-1.05, 1.05), (-1.1, .7), 120)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    b.cut = (.55 * (np.maximum(np.sin(x * 60), np.sin(y * 60)) > .55)).astype(np.float32)
    return at(relief(b, K.box((-1.0, 1.0), (-1.02, .60)), .08, .14, full=.08, vox=.02), (0, -.78, 0))


def box_note():
    n = Board((-1.05, 1.05), (-1.1, .7), 120)
    K.note(n, (-.05, -.18), .74)
    v = Toy((-.9, .9), (-1.06, -.80), (-1.0, .6), .020)
    i, j = np.clip((v.x - n.x0) * n.k, 0, n.w - 1), np.clip((v.z - n.z0) * n.k, 0, n.h - 1)
    H = nd.map_coordinates(nd.gaussian_filter(n.raised, 1.5), [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)
    v.add(v.on(.09 - np.abs(v.Y + .92), (H[:, None, :] - .5) * .10, .02))
    return v.mesh()


def box_lamps():
    return bulbs([(s * 1.34, -.96, -.98 + k * .30) for s in (1, -1) for k in range(6)], .115)


# ================================================================ the fair
def _gores(odd, vox=.034):
    v = Toy((-1.75, 1.75), (-1.75, 1.75), (-1.45, 2.05), vox)
    a = np.arctan2(v.X, v.Y) / TAU * 16
    k = np.abs((a % 1) - .5) * 2                                                                        # 1 at a seam, 0 in the middle of a gore
    q = spline(np.array([(-1.30, .46), (-1.18, .50), (-.95, .66), (-.40, 1.10), (.20, 1.45), (.75, 1.58), (1.20, 1.44), (1.62, 1.02), (1.88, .46), (1.95, 0)]), 6)
    s = v.spin([(-1.30, .34), *q, (1.80, 0), (1.70, .5), (1.1, 1.28), (.7, 1.42), (.2, 1.30), (-.4, .96), (-1.0, .52)], 'z')
    own = (np.floor(a).astype(int) % 2) == odd
    edge = np.where(own, 1 - k, k - 1) / 2 / 16 * TAU * np.maximum(np.hypot(v.X, v.Y), .05)
    out = np.hypot(v.X, v.Y) - np.interp(v.z, q[:, 0], q[:, 1]) * .95 + .08 > 0                       # puffed on its outside only
    s = s + np.where(out, np.float32(.060 * np.cos(k * math.pi / 2) - .03), 0)
    v.add(v.on(s, edge + .006))
    return v.mesh()


def balloon():
    """The hot-air balloon between the worlds: sixteen gores, a wicker basket on ropes. Yellow; its other stripes are red (balloon_stripe, balloon_ropes, balloon_basket)."""
    return _gores(0)


def balloon_stripe():
    return _gores(1)


def balloon_ropes():
    t = LIN(0, TAU, 40, endpoint=False)
    return join([tube([(.48 * math.cos(q), .48 * math.sin(q), -1.24), (.44 * math.cos(q), .44 * math.sin(q), -1.98)], .035, 7) for q in LIN(.4, .4 + TAU, 8, endpoint=False)] + [tube(np.c_[.44 * np.cos(t), .44 * np.sin(t), 0 * t - 1.29], .07, 8, close=True)])


def balloon_basket(vox=.024):
    v = Toy((-.7, .7), (-.7, .7), (-2.85, -1.85), vox)
    v.add(v.spin([(-2.75, 0), (-2.75, .38), (-2.68, .43), (-2.05, .50), (-2.0, .56), (-1.94, .50), (-1.94, .40), (-2.6, .32), (-2.6, 0)], 'z'))
    a, z = np.arctan2(v.X, v.Y) * 14, v.Z * 30
    v.F = (v.F + np.where(np.hypot(v.X, v.Y) > .37, .022 * np.sin(a + math.pi * (np.floor(z / TAU) % 2)) * np.abs(np.sin(z / 2)), 0)).astype(np.float32)
    return v.mesh()


def sign(vox=.032):
    """A fairground arrow in enamel, for something you should not miss (sign_bulbs)."""
    v = Toy((-2.4, 2.5), (-.5, .45), (-1.75, 1.75), vox)
    d = v.side([(-2.2, .72), (.15, .72), (.15, 1.55), (2.3, 0), (.15, -1.55), (.15, -.72), (-2.2, -.72)])
    v.add(v.on(np.where(d < .42, .34, .17)[:, None, :] - np.abs(v.Y), d[:, None, :], .10))
    return v.mesh()


def sign_bulbs():
    P = np.array([(-1.99, .51), (.36, .51), (.36, 1.12), (1.94, 0), (.36, -1.12), (.36, -.51), (-1.99, -.51), (-1.99, .51)])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = int(L[-1] / .40)
    return bulbs([(np.interp(L[-1] * k / n, L, P[:, 0]), -.36, np.interp(L[-1] * k / n, L, P[:, 1])) for k in range(n)], .125)


def fan(vox=.032):
    """The big red fan: five paddles you can get between if you count."""
    v = Toy((-2.3, 2.3), (-.85, .75), (-2.3, 2.3), vox)
    for k in range(5):
        a = TAU * k / 5 + .2
        c, s = math.cos(a), math.sin(a)
        X, Z = v.X * c + v.Z * s, -v.X * s + v.Z * c                                                    # out along the blade, and across it
        w = np.interp(X, [.2, .7, 1.4, 1.95, 2.2], [.26, .42, .80, .74, .45])
        v.add(v.on(.10 - np.abs(v.Y - Z * .52) * .88, np.minimum(np.minimum(w - np.abs(Z), 2.22 - np.hypot(X, Z * .9)), X - .1), .07), .05)
    v.add(v.spin([(-.62, 0), (-.60, .22), (-.48, .42), (-.30, .54), (.35, .56), (.42, .46), (.42, 0)], 'y'), .08)
    for k in range(5):
        a = TAU * (k + .5) / 5 + .2
        v.add(v.egg((.32 * math.cos(a), -.52, .32 * math.sin(a)), (.07, .06, .07)), .01)
    return v.mesh()


def valve(vox=.034):
    """The submarine's plumbing: a fat red elbow, hollow, flanges, a wheel to turn (valve_wheel) and a dial that says no (valve_brass, valve_dial)."""
    v = Toy((-2.4, 2.45), (-1.1, 1.0), (-1.5, 1.6), vox)
    P = C3((-2.2, 0, -.55), (-.6, 0, -.55), (.75, 0, -.55), (1.45, 0, -.10), (1.55, 0, .75), (1.55, 0, 1.4), n=9)
    v.add(v.worm(P, .56))
    for x in (-2.05, -.95, .45):
        v.add(v.rodx(0, -.55, .78, x - .14, x + .14, .06), .05)
        for k in range(6):
            a = TAU * k / 6
            v.add(v.egg((x + .15, .67 * math.cos(a), -.55 + .67 * math.sin(a)), (.07, .08, .08)))
    v.add(v.spin([(1.02, .3), (1.02, .78), (1.30, .78), (1.30, .3)], 'z', (1.55, 0, 0)), .05)
    v.add(v.capsule((-1.5, 0, -.5), (-1.5, 0, .35), .24), .10)
    v.add(v.spin([(-.2, 0), (-.2, .46), (.10, .50), (.28, .30), (.55, .20), (.55, 0)], 'z', (-.25, 0, 0)), .08)
    v.cut(v.worm(np.vstack([[(-3, 0, -.55)], P, [(1.55, 0, 2.2)]]), .38), .05)
    return v.mesh()


def valve_wheel(vox=.026):
    v = Toy((-1.4, .95), (-1.2, 1.2), (.4, 1.25), vox)
    v.add(v.ring((-.25, 0, .82), .82, .125, 'z'))
    for k in range(5):
        a = TAU * k / 5
        v.add(v.capsule((-.25, 0, .84), (-.25 + .82 * math.cos(a), .82 * math.sin(a), .82), .085), .06)
    v.add(v.spin([(.5, 0), (.5, .15), (.95, .20), (1.06, .12), (1.06, 0)], 'z', (-.25, 0, 0)), .05)
    return v.mesh()


def valve_brass():
    v = Toy((-2.2, -.8), (-.62, .4), (.15, 1.45), .024)
    v.add(v.spin([(-.42, .42), (-.42, .54), (-.34, .58), (.05, .56), (.10, 0), (-.10, 0), (-.18, .40)], 'y', (-1.5, 0, .80)))
    v.add(v.capsule((-1.5, 0, .2), (-1.5, 0, .5), .16), .05)
    return v.mesh()


def valve_dial():
    b = Board((-.5, .5), (-.5, .5), 200)
    m = K._new(b)
    for k in range(9):
        a = math.radians(-30 + k * 30)
        K._line(b, m, [(.28 * math.cos(a), .28 * math.sin(a)), (.36 * math.cos(a), .36 * math.sin(a))], .035)
    K._line(b, m, [(.07, .05), (-.27, -.16)], .07, .015), K._dot(b, m, (0, 0), .065)
    b.raised = m.astype(np.float32) / 255
    return at(relief(b, [(.43 * math.cos(a), .43 * math.sin(a)) for a in LIN(0, TAU, 50, endpoint=False)], .05, .05, full=.03, vox=.013, round_=.01), (-1.5, -.17, .80))


def bell(vox=.030):
    """The great bell: a waist with stars standing round it, two bands, a fat lip, hollow, a clapper that has been swung (bell_clapper), a ring to hang by."""
    v = Toy((-1.9, 1.9), (-1.9, 1.9), (-1.75, 2.15), vox)
    v.add(v.spin([*K.S((-1.55, 1.70), (-1.42, 1.78), (-1.24, 1.66), (-.85, 1.32), (-.20, 1.12), (.50, 1.02), (.95, .82), (1.18, .42)), (1.25, 0), (1.0, 0), (.85, .5), (.45, .84), (-.2, .94), (-.85, 1.12), (-1.30, 1.44), (-1.55, 1.56)], 'z'))
    for z, r in ((-1.02, 1.47), (.62, 1.00), (.78, .96)):
        v.add(v.ring((0, 0, z), r - .02, .065, 'z'), .02)
    R = np.hypot(v.X, v.Y)
    for k in range(5):
        a = TAU * k / 5 - math.pi / 2
        A, B = -v.X * math.sin(a) + v.Y * math.cos(a), v.X * math.cos(a) + v.Y * math.sin(a)
        r, g = np.hypot(A, v.Z + .12), np.arctan2(A, v.Z + .12)
        q = np.abs(((g / TAU * 5 + .5) % 1) - .5) * 2
        v.add(v.on(np.where(B > 0, .40 * (1 - .50 * q ** .85) - r, -9), np.minimum(1.22 - .10 * (v.Z + .12) - R, R - .95)), .02)
    v.add(v.spin([(1.1, 0), (1.1, .34), (1.36, .30), (1.40, 0)], 'z'), .05)
    v.add(v.ring((0, 0, 1.70), .30, .115, 'y'), .05)
    return v.mesh()


def bell_clapper():
    v = Toy((-.8, .8), (-.8, .8), (-2.5, .9), .028)
    e = np.array((.34, -.12, -1.78))
    v.add(v.capsule((0, 0, .85), e * .92, .085)).add(v.egg(e, (.36, .36, .36)), .06).add(v.capsule(e, e + (.05, -.02, -.42), .11), .06)
    return v.mesh()


# ================================================================ bedroom and kitchen
def bear(vox=.032):
    """The bear. One ear has been chewed and he is waving. (bear_cream: muzzle, belly, feet; bear_face: his nose and eyes)"""
    v = Toy((-2.15, 1.95), (-1.9, 1.1), (-2.2, 2.25), vox)
    v.add(v.egg((0, 0, -.70), (1.02, .86, 1.10)))
    v.add(v.egg((0, -.10, .92), (.98, .84, .84)), .16)
    v.add(v.eggs((.80, .02, 1.60), (.36, .20, .36)), .06)
    v.cut(v.egg((1.16, .0, 1.88), (.17, .4, .17)), .04)
    v.cut(v.eggs((.80, -.20, 1.60), (.20, .12, .20)), .06)
    v.add(v.worm(C3((.78, -.08, .05), (1.25, -.35, -.40), (1.30, -.75, -.95)), np.interp(LIN(0, 1, 15), [0, .6, 1], [.34, .34, .38])), .10)
    v.add(v.worm(C3((-.78, -.08, .05), (-1.38, -.20, .06), (-1.68, -.45, .62)), np.interp(LIN(0, 1, 15), [0, .6, 1], [.34, .33, .37])), .10)
    v.add(v.worms(C3((.55, -.20, -1.30), (.98, -.85, -1.52), (1.12, -1.38, -1.48)), np.interp(LIN(0, 1, 15), [0, .5, 1], [.48, .46, .44])), .12)
    v.cut(v.worm(C3((0, -.72, 1.72), (0, -.94, 1.30)), .030), .03)
    return v.mesh()


def bear_cream(vox=.028):
    v = Toy((-1.7, 1.7), (-2.0, 0), (-2.1, 1.3), vox)
    v.add(v.egg((0, -.84, .72), (.46, .36, .36)))
    v.add(v.eggs((1.14, -1.74, -1.47), (.32, .12, .34)))
    v.add(v.egg((0, -.50, -.78), (.66, .45, .74)))
    v.cut(v.worm(C3((0, -1.24, .78), (0, -1.24, .60)), .03), .02)
    v.cut(v.worms(C3((.0, -1.22, .60), (.12, -1.18, .53), (.24, -1.08, .58)), .032), .02)
    v.cut(v.worm(C3((0, -.95, -.02), (.0, -1.0, -.78), (0, -.95, -1.5)), .035), .03)
    return v.mesh()


def bear_face():
    v = Toy((-.6, .6), (-1.45, -.6), (.6, 1.35), .02)
    v.add(v.egg((0, -1.17, .90), (.17, .10, .115)))
    v.add(v.eggs((.37, -.86, 1.08), (.115, .09, .125)))
    return v.mesh()


STOOLS = (((-.25, 0, -1.7), 1.30, .14), ((1.20, -.45, -1.7), .70, -.10), ((-1.35, -.75, -1.7), .50, .05))          # foot, how big, how far it leans
_cap = lambda c, R, lean: np.array(c) + (-lean * .3, 0, R * 1.75)


def toadstools(vox=.032):
    """Three of them, cap and gills; their stems and spots are toadstool_stems and toadstool_spots. Not good for you."""
    out = []
    for c, R, lean in STOOLS:
        cap = _cap(c, R, lean)
        v = Toy((cap[0] - R * 1.1, cap[0] + R * 1.1), (cap[1] - R * 1.1, cap[1] + R * 1.1), (cap[2] - R * .5, cap[2] + R), vox)
        X, Y, Z = v.X - np.float32(cap[0]), v.Y - np.float32(cap[1]), v.Z - np.float32(cap[2])
        r = np.hypot(X, Y)
        v.add(v.on(v.egg(cap, (R, R, R * .86)), Z + .20 * R, .10 * R))
        v.cut(v.on(.04 * R + .030 * R * np.cos(np.arctan2(X, Y) * 34) - Z, R * .82 - r, .05))
        out.append(v.mesh())
    return join(out)


def toadstool_stems(vox=.030):
    v = Toy((-2.0, 1.7), (-1.3, .7), (-1.95, .85), vox)
    for c, R, lean in STOOLS:
        P = C3(c, np.array(c) + (lean, 0, R * .87), _cap(c, R, lean) + (0, 0, .12 * R))
        v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .25, 1], [R * .40, R * .33, R * .25])), .05)
        top = P[-6]
        v.add(v.on(v.egg(top, (R * .46, R * .46, R * .24)), np.float32(top[2] + R * .05) - v.Z, .04), .05)                        # its skirt
    v.cut(np.broadcast_to(-1.72 - v.Z, v.F.shape), .05)
    return v.mesh()


def toadstool_spots():
    out = []
    for c, R, lean in STOOLS:
        cap = _cap(c, R, lean)
        v = Toy((cap[0] - R * 1.1, cap[0] + R * 1.1), (cap[1] - R * 1.1, cap[1] + R * 1.1), (cap[2], cap[2] + R), .030)
        for th, ph, q in ((8, 40, .30), (52, 265, .27), (50, 325, .20), (54, 205, .22), (50, 100, .25), (55, 30, .20), (74, 235, .15), (75, 295, .16)):
            a, g = math.radians(th), math.radians(ph)
            d = np.array((math.sin(a) * math.cos(g), math.sin(a) * math.sin(g), math.cos(a) * .86))
            v.add(np.minimum(v.egg(cap + d * R * .99, (R * q,) * 3), v.egg(cap, (R * 1.045, R * 1.045, R * .905))))
        out.append(v.mesh())
    return join(out)


def sundae(vox=.030):
    """The biggest one they do: a fluted glass (this), ice cream, sauce, two wafers and a cherry with its stalk on."""
    v = Toy((-1.4, 1.4), (-1.4, 1.4), (-2.2, .75), vox)
    v.add(v.spin([(-2.05, 0), (-2.05, .92), (-1.95, .98), (-1.86, .80), (-1.72, .24), (-1.50, .20), (-1.38, .32), (-1.28, .22), (-1.08, .30), (-.75, .78), (0, 1.02), (.42, 1.20), (.52, 1.26), (.56, 1.18), (0, .88), (-.7, .62), (-.95, 0)], 'z'))
    v.F = (v.F + .060 * np.cos(np.arctan2(v.X, v.Y) * 10) * np.clip((v.Z + .95) * 3, 0, 1) * np.clip((.42 - v.Z) * 4, 0, 1)).astype(np.float32)
    return v.mesh()


def sundae_ice(vox=.032):
    v = Toy((-1.3, 1.3), (-1.3, 1.3), (-.9, 1.95), vox)
    v.add(v.spin([(-.7, 0), (-.7, .55), (0, .86), (.45, 1.02), (.5, 0)], 'z'))
    v.add(v.egg((-.42, .25, .80), (.66, .66, .62)), .05).add(v.egg((.50, .20, .78), (.62, .64, .58)), .05)
    for k in range(3):                                                                                   # and a swirl on the front of it
        r, t = .58 - .17 * k, LIN(0, TAU, 46)
        v.add(v.worm(np.c_[r * .8 * np.cos(t), -.10 + r * np.sin(t), .82 + .33 * k + .10 * t / TAU], .26 - .045 * k), .05)
    v.add(v.worm(C3((0, -.1, 1.60), (.03, -.1, 1.78), (-.02, -.12, 1.92)), LIN(.18, .02, 15)), .06)
    return v.mesh()


def sundae_sauce(vox=.028):
    v = Toy((-1.4, 1.4), (-1.45, 1.4), (-.75, 1.55), vox)
    for c, R, z in (((-.42, .25, .80), (.72, .72, .68), 1.02), ((.50, .20, .78), (.68, .70, .64), .98)):
        v.add(v.on(v.egg(c, R), v.Z - z + .10 * np.sin(np.arctan2(v.X - c[0], v.Y - c[1]) * 5), .05))
    for a, L in ((-100, .85), (-62, .55), (-128, .45), (-25, .70)):                                       # it has run over the edge
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        P = C3((1.0 * c, 1.0 * s, .62), (1.24 * c, 1.24 * s, .60), (1.26 * c, 1.26 * s, .40), ((1.22 - .17 * L) * c, (1.22 - .17 * L) * s, .45 - L))
        v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .8, 1], [.10, .10, .145])), .03)
    return v.mesh()


def sundae_wafers(vox=.026):
    v = Toy((-.36, .36), (-.12, .12), (-.2, 1.65), vox)
    v.add(v.box((-.30, .30), (-.075, .075), (-.1, 1.55), .05))
    for k in range(-6, 14):
        for s in (1, -1):
            for y in (1, -1):
                v.cut(v.capsule((-.4, y * .10, k * .19), (.4, y * .10, k * .19 + s * .62), .032))
    p = v.mesh()
    return join([at(p, (x - .1, .42, .65), (-14, tn, 0)) for x, tn in ((.62, 16), (.98, 32))])


def sundae_cherry():
    v = Toy((-.5, .6), (-.6, .4), (1.55, 2.6), .022)
    c = (-.02, -.12, 1.98)
    v.add(v.egg(c, (.29, .28, .27))).cut(v.egg((c[0], c[1], c[2] + .30), (.10, .10, .09)), .06)
    return join([v.mesh(), tube(C3((c[0], c[1], c[2] + .18), (.06, -.10, 2.42), (.28, -.05, 2.72)), .035, 8)])


def bow(vox=.028):
    """A ribbon tied by somebody who meant it: two loops you can put a finger in, a knot, two tails cut in a V."""
    v = Toy((-2.3, 2.3), (-.9, .75), (-2.05, 1.35), vox)
    for s in (1, -1):
        P = C3((s * .16, -.05, .06), (s * .85, -.42, .50), (s * 1.72, -.28, .55), (s * 1.96, .02, .30), (s * 1.62, .30, .10), (s * .85, .26, .05), (s * .16, .05, .0), n=10)
        half = np.interp(LIN(0, 1, len(P)), [0, .3, .5, .75, 1], [.16, .56, .62, .52, .16])
        best = np.full(v.F.shape, -9, np.float32)
        for p, q, a, b in zip(P, P[1:], half, half[1:]):                                                   # a strap swept along the loop, standing on its edge
            d = q - p
            t = np.clip(((v.X - p[0]) * d[0] + (v.Y - p[1]) * d[1]) / max(d[0] ** 2 + d[1] ** 2, 1e-6), 0, 1)
            side = .085 - np.hypot(v.X - p[0] - t * d[0], v.Y - p[1] - t * d[1])
            best = np.maximum(best, v.on(side, a + (b - a) * t - np.abs(v.Z - (p[2] + t * d[2]))))
        v.add(best, .02)
        T = K.S((s * .12, -.05), (s * .55, -.85), (s * 1.15, -1.75))
        d = np.minimum(v.side(T, width=np.interp(LIN(0, 1, len(T)), [0, 1], [.34, .82])), -v.side([(s * 1.02, -1.32), (s * .30, -2.6), (s * 2.6, -2.3)]))
        y0 = .02 + .12 * np.sin(v.z * 3.2) * np.clip(-v.z, 0, 1)
        v.add(v.on(.07 - np.abs(v.Y - np.float32(y0)[None, None, :]), d[:, None, :], .04), .03)
    v.add(v.egg((0, -.12, 0), (.36, .36, .42)), .06)
    for x in (-.16, 0, .15):
        v.cut(v.worm(C3((x, -.52, .36), (x * .5, -.56, 0), (x, -.52, -.36)), .035), .03)
    return v.mesh()


def heart(vox=.030):
    """Shot: a fat valentine with an arrow clean through it (heart_arrow, heart_feathers)."""
    v = Toy((-1.95, 1.95), (-1.0, 1.0), (-1.9, 1.75), vox)
    v.add(v.puff(K.heart_outline((0, 0), 1.75), .80, 1.0))
    b = Board((-1.95, 1.95), (-1.9, 1.75), 60)
    K.heart(b, (0, 0), 1.62)
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    L = nd.map_coordinates(nd.gaussian_filter(b.cut, 1.0), [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)
    v.F = np.where(v.Y < 0, v.F - .085 * L[:, None, :], v.F).astype(np.float32)
    return v.mesh()


ARROW = np.array((-2.45, -.10, -1.35)), np.array((2.45, .05, 1.35))
_f = (lambda d: (d[[0, 2]], np.array((-d[2], d[0]))))((ARROW[1] - ARROW[0]) / np.linalg.norm(ARROW[1] - ARROW[0]))


def heart_arrow(vox=.024):
    (a, b), (f, n) = ARROW, _f
    v = Toy((-2.6, 3.0), (-.5, .5), (-1.6, 1.85), vox)
    p = b[[0, 2]]
    v.add(v.capsule(a, b, .085))
    v.add(v.puff([p - f * .42 + n * .36, p + f * .42, p - f * .42 - n * .36, p - f * .22], .13, .20, y=.05), .02)
    return v.mesh()


def heart_feathers(vox=.022):
    f, n = _f
    v = Toy((-3.05, -1.3), (-.35, .15), (-2.0, -.35), vox)
    p = ARROW[0][[0, 2]]
    for s in (1, -1):
        v.add(v.puff([p - f * .22 + n * s * .06, p - f * .34 + n * s * .36, p + f * .42 + n * s * .36, p + f * .78 + n * s * .06], .05, .05, y=-.09))
        for k in range(5):
            q = p - f * .12 + f * k * .16
            e = q + n * s * .40 - f * .20
            q = q + n * s * .08
            v.cut(v.worm([(q[0], -.15, q[1]), (e[0], -.15, e[1])], .022))
    return v.mesh()


# ================================================================ things that go on a gun
def mute(vox=.034):
    """A trumpet's mute, worn on the end of the barrel: a brass cone, a cup, and the hole left open right through."""
    v = Toy((-.7, 7.0), (-2.5, 2.5), (-2.5, 2.5), vox)
    v.add(v.spin([(-.55, .88), (-.55, 1.25), (-.40, 1.36), (.35, 1.36), (.50, 1.20), (.9, 1.18), *K.S((1.0, 1.18), (2.6, 1.40), (3.9, 1.95), (4.55, 2.10), (5.0, 1.85)), (5.15, 1.30), (6.3, 1.18), (6.45, 1.30), (6.62, 1.30), (6.70, 1.18), (6.70, .92), (6.5, .88)]))
    for x, r in ((1.6, 1.22), (1.85, 1.25)):
        v.add(v.ring((x, 0, 0), r, .085, 'x'), .03)
    for k in range(10):
        a = TAU * k / 10
        v.cut(v.capsule((2.7, 1.56 * math.sin(a), 1.56 * math.cos(a)), (3.4, 1.86 * math.sin(a), 1.86 * math.cos(a)), .15), .04)
    return v.mesh()


def mute_rubber(vox=.036):
    """The red rubber cup off the end of a plunger. It is always the end of a plunger."""
    v = Toy((3.9, 6.5), (-2.75, 2.75), (-2.75, 2.75), vox)
    v.add(v.spin([(4.35, 1.95), (4.25, 2.15), (4.45, 2.34), (5.2, 2.44), (5.9, 2.58), (6.05, 2.66), (6.22, 2.58), (6.20, 2.40), (5.7, 2.22), (5.0, 2.06), (4.7, 1.85)]))
    v.add(v.ring((4.75, 0, 0), 2.40, .10, 'x'), .05).add(v.ring((5.45, 0, 0), 2.50, .10, 'x'), .05)
    return v.mesh()


def heart_sight(vox=.026):
    """A heart to look through, on a small foot with a fat bead each side of it."""
    t = Toy((-2.0, 2.0), (-.5, .5), (.7, 4.5), vox)
    d = t.side(K.heart_outline((0, 2.62), 1.62))
    t.add(t.on(.30 - np.abs(t.Y), (.20 - np.abs(d - .20))[:, None, :], .12))
    v = Toy((-1.2, 1.2), (-1.0, 1.0), (-.05, 1.5), vox)
    v.add(v.box((-1.05, 1.05), (-.62, .62), (0, .34), .12))
    v.add(v.capsule((0, 0, .2), (0, 0, 1.12), .24), .14)
    for s in (1, -1):
        v.add(v.egg((0, s * .36, .46), (.26, .20, .24)), .06)
        for x in (.75, -.75):
            v.add(v.egg((x, s * .36, .34), (.11, .11, .08)), .02)
    return join([_along(t.mesh()), v.mesh()])


def heart_pip():
    """A star held in the middle of it on two hairs: that is what you put on them."""
    v = Toy((-.4, .4), (-.12, .12), (2.0, 2.9), .012)
    v.add(v.puff(K.points((0, 2.45), .21, deep=.52), .07, .08))
    return join([_along(v.mesh())] + [tube([(0, s * 1.22, 2.45), (0, s * .6, 2.45), (0, s * .12, 2.45)], .022, 6) for s in (1, -1)])


def lamp(vox=.030):
    """A star off the front of a fairground, on a bracket. (lamp_star is what lights, lamp_bulbs go round it)"""
    v = Toy((-1.95, 1.95), (-.05, 2.6), (-1.95, 1.95), vox)
    v.add(v.box((-.62, .62), (0, .30), (-.85, .85), .09))
    for z in (-.58, .58):
        v.add(v.egg((0, .31, z), (.15, .08, .15)), .02)
    v.add(v.rody(0, 0, .30, .2, 1.45, .05), .10)
    v.add(v.spin([(1.30, 0), (1.30, .9), (1.45, 1.55), (1.60, 1.80), (2.05, 1.84), (2.14, 1.74), (2.10, 1.60), (1.86, 1.50), (1.74, 1.1), (1.70, 0)], 'y'), .04)
    return v.mesh()


def lamp_star():
    v = Toy((-1.4, 1.4), (1.5, 2.6), (-1.3, 1.4), .026)
    v.add(v.puff(K.points((0, 0), 1.30, deep=.54), .42, .55, y=1.95))
    return v.mesh()


def lamp_bulbs():
    return bulbs([(1.70 * math.sin(a), 2.14, 1.70 * math.cos(a)) for a in LIN(0, TAU, 15, endpoint=False)], .145)


def popgun(vox=.034):
    """A small star shooter hung under a big gun: a fat violet barrel, open at its end."""
    v = Toy((-4.4, 4.2), (-1.7, 1.7), (-3.6, .1), vox)
    v.add(v.spin([(-3.9, 0), (-3.9, .55), (-3.6, .95), (-3.2, 1.10), (3.6, 1.22), (3.9, 1.10), (3.9, .86), (-2.6, .80), (-2.8, 0)], 'x', (0, 0, -1.95)))
    for s in (1, -1):                                                                                     # two swells down its sides
        v.add(v.worm(C3((-2.8, s * .85, -2.05), (0, s * .98, -2.05), (3.2, s * 1.0, -2.05)), np.interp(LIN(0, 1, 15), [0, .2, .8, 1], [.18, .33, .33, .18])), .12)
    v.cut(v.rodx(0, -1.95, .78, -2.6, 9))
    return v.mesh()


def popgun_gold(vox=.032):
    """Its gold: the rail it hangs by, bands, and a crown of curled horns round the mouth."""
    v, c = Toy((-4.7, 5.9), (-2.15, 2.15), (-4.0, .1), vox), (0, 0, -1.95)
    v.add(v.box((-2.6, 2.6), (-.55, .55), (-.42, 0), .08))
    for x in (-1.9, 1.9):
        v.add(v.box((x - .40, x + .40), (-.42, .42), (-1.0, -.2), .08), .08)
        v.add(v.spin([(x - .30, 1.0), (x - .30, 1.33), (x - .20, 1.42), (x + .20, 1.42), (x + .30, 1.33), (x + .30, 1.0)], 'x', c), .03)
    v.add(v.spin([(3.5, .82), (3.5, 1.30), (3.7, 1.42), (4.2, 1.42), (4.4, 1.30), (4.55, 1.16), (4.6, 1.0), (4.55, .82)], 'x', c), .03)
    for k in range(5):
        o = np.array((0, math.sin(TAU * k / 5), math.cos(TAU * k / 5)))
        P = C3(*[np.array((x, 0, -1.95)) + o * r for x, r in ((4.1, 1.30), (4.75, 1.62), (5.25, 1.45), (5.30, 1.12), (5.02, 1.08))])
        v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .5, 1], [.27, .20, .07])), .08)
    v.add(v.spin([(-4.45, 0), (-4.40, .30), (-4.15, .42), (-4.0, .30), (-3.85, .60), (-3.6, .62), (-3.6, 0)], 'x', c), .03)
    v.cut(v.rodx(0, -1.95, .80, 3.0, 9), .04)
    return v.mesh()


def popgun_star():
    """What is in it, looking out, and five lamps between the horns."""
    v = Toy((-.9, .9), (-.5, .5), (-.9, .9), .024)
    v.add(v.puff(K.points((0, 0), .74, deep=.54), .26, .30))
    return join([at(_along(v.mesh()), (3.1, 0, -1.95)), bulbs([(4.1, 1.38 * math.sin(TAU * (k + .5) / 5), -1.95 + 1.38 * math.cos(TAU * (k + .5) / 5)) for k in range(5)], .14)])


def winder(vox=.032):
    """The key in its back. Wind it."""
    v, f, b = key(vox)
    return (np.c_[-(v[:, 2] + 2.70), v[:, 1], -v[:, 0]] * 1.35).astype(np.float32), np.ascontiguousarray(f[:, ::-1]), b          # its square end in the gun, ears out behind, one up and one down


def winder_plate(vox=.028):
    v = Toy((-1.1, .05), (-1.4, 1.4), (-1.4, 1.4), vox)
    v.add(v.spin([(0, 0), (0, 1.15), (-.10, 1.25), (-.26, 1.20), (-.34, .95), (-.62, .80), (-.85, .72), (-.95, .5), (-.95, 0)]))
    for k in range(5):
        a = TAU * k / 5
        v.add(v.egg((-.28, 1.02 * math.sin(a), 1.02 * math.cos(a)), (.09, .11, .11)), .02)
    return v.mesh()


_PACK = []


def _pack():
    """Gumballs, as they fell into a globe."""
    if not _PACK:
        rng, R, r, P = np.random.default_rng(3), 2.0, .36, []
        for _ in range(9000):
            p = rng.normal(0, 1, 3)
            p = p / np.linalg.norm(p) * R * rng.random() ** .28
            if p[2] < 1.25 and np.linalg.norm(p) < R - r * .55 and all(np.linalg.norm(p - q) > r * 1.72 for q in P):
                P.append(p)
        _PACK.extend(P)
    return _PACK, .36


def gum(k, n=5):
    """One colour of them."""
    P, r = _pack()
    return join([ball(np.array((0, 0, -3.25)) + p, r, 12) for i, p in enumerate(P) if i % n == k])


def gum_machine(vox=.034):
    """The machine: a clamp round the magazine's foot, a globe of six ribs, a base with a flap for one at a time."""
    v, c = Toy((-2.4, 2.4), (-2.4, 2.4), (-7.0, 1.1), vox), np.array((0, 0, -3.25))
    v.add(v.box((-1.55, 1.55), (-1.15, 1.15), (-.55, 1.0), .14)).cut(v.box((-1.28, 1.28), (-.88, .88), (-.02, 9), .05), .05)
    v.add(v.spin([(-1.35, 0), (-1.35, 1.30), (-1.22, 1.45), (-1.0, 1.42), (-.80, 1.10), (-.5, .9), (-.5, 0)], 'z'), .05)
    t = LIN(.62, 2.52, 26)
    for k in range(6):
        a = TAU * k / 6 + .26
        v.add(v.worm(c + 2.12 * np.c_[np.sin(t) * math.cos(a), np.sin(t) * math.sin(a), np.cos(t)], .095), .03)
    v.add(v.ring(c, 2.13, .11, 'z'), .03)
    v.add(v.spin([(-6.55, 0), (-6.55, 1.55), (-6.42, 1.68), (-6.25, 1.62), (-5.9, 1.25), (-5.25, 1.18), (-5.05, 1.38), (-4.85, 1.42), (-4.75, 1.30), (-4.80, 0)], 'z'), .03)
    v.add(v.box((-.52, .52), (.95, 1.42), (-6.15, -4.98), .10), .06).cut(v.box((-.32, .32), (1.18, 9), (-6.02, -5.70), .06), .03)
    return v.mesh()


def gum_knob():
    v = Toy((-.6, .6), (1.3, 2.0), (-5.8, -4.8), .022)
    v.add(v.spin([(1.38, 0), (1.38, .30), (1.68, .28), (1.68, 0)], 'y', (0, 0, -5.32))).add(v.box((-.44, .44), (1.60, 1.80), (-5.42, -5.22), .07), .03)
    return join([v.mesh(), ball((0, 1.34, -5.86), .15, 14)])


def _hung(f):
    """The bear, small, held up by the scruff, his face to the left, where you are."""
    return lambda: at(f(), (0, 0, -2.35), (0, 0, 180), scale=.62)


def bear_ring():
    t = LIN(0, TAU, 40, endpoint=False)
    return join([tube(np.c_[.30 * np.sin(t), 0 * t, -.36 + .30 * np.cos(t)], .085, 10, close=True), tube(C3((0, 0, -.66), (.02, .01, -.80), (0, 0, -1.30)), .075, 8)])


def bear_bow():
    return at(bow(.034), (0, .56, -2.42), (8, 0, 180), scale=.25)


# name: (its solid, its material on the sheet, dirt: none)
SHEET = dict(soul=(soul, 'soul_gold', 0), star=(star, 'soul_gold', 0), heart=(heart, 'toy_red', 0), coin=(coin, 'soul_gold', 0), horn=(horn, 'soul_gold', 0), key=(key, 'old_brass', 0), musicbox=(musicbox, 'beech', 0), balloon=(balloon, 'toy_yellow', 0),
             sign=(sign, 'toy_red', 0), fan=(fan, 'toy_red', 0), valve=(valve, 'toy_red', 0), bell=(bell, 'soul_gold', 0), bear=(bear, 'bear_plush', 0), toadstools=(toadstools, 'toy_violet', 0), sundae=(sundae, 'glass_pink', 0), bow=(bow, 'toy_pink', 0))
WITH = dict(soul=[('soul_eyes', soul_eyes, 'bulb')], heart=[('heart_arrow', heart_arrow, 'soul_gold'), ('heart_feathers', heart_feathers, 'toy_white')], horn=[('horn_buttons', horn_buttons, 'toy_white')],
            musicbox=[('box_brass', box_brass, 'soul_gold'), ('box_cloth', box_cloth, 'icing'), ('box_note', box_note, 'piano_black'), ('box_lamps', box_lamps, 'bulb')], balloon=[('balloon_stripe', balloon_stripe, 'toy_red'), ('balloon_ropes', balloon_ropes, 'beech'), ('balloon_basket', balloon_basket, 'wafer')],
            sign=[('sign_bulbs', sign_bulbs, 'bulb')], valve=[('valve_wheel', valve_wheel, 'toy_violet'), ('valve_brass', valve_brass, 'soul_gold'), ('valve_dial', valve_dial, 'toy_green')], bell=[('bell_clapper', bell_clapper, 'toy_violet')],
            bear=[('bear_cream', bear_cream, 'bear_cream'), ('bear_face', bear_face, 'piano_black')], toadstools=[('toadstool_stems', toadstool_stems, 'icing'), ('toadstool_spots', toadstool_spots, 'toy_yellow')],
            sundae=[('sundae_ice', sundae_ice, 'pink_icing'), ('sundae_sauce', sundae_sauce, 'chocolate'), ('sundae_wafers', sundae_wafers, 'wafer'), ('sundae_cherry', sundae_cherry, 'toy_red')])

# what this world puts on a gun. The pop gun shoots Golden Souls 2's own small star and eats its star dust, so its set needs that game under it
ATTACH = dict(
    mute=dict(tag='Trumpet Mute', place='muzzle', size=2, does=dict(quiet=.6, long=6.7), parts=[('brass', mute, 'soul_gold', 0), ('rubber', mute_rubber, 'toy_red', 0)]),
    heart_sight=dict(tag='Heart Sight', place='top', size=1, does=dict(sight=(0, 0, 2.45), spread=.85), parts=[('frame', heart_sight, 'toy_red', 0), ('star', heart_pip, 'soul_gold', 0)]),
    lamp=dict(tag='Fairground Star', place='side', size=1, does=dict(light=1), parts=[('dish', lamp, 'toy_violet', 0), ('star', lamp_star, 'lit_star', 0), ('bulbs', lamp_bulbs, 'bulb', 0)]),
    popgun=dict(tag='Star Popper', place='under', size=2, does=dict(fires='StarProjAlt', ammo='Starammo', use=1, wait=30), parts=[('body', popgun, 'toy_violet', 0), ('gold', popgun_gold, 'soul_gold', 0), ('star', popgun_star, 'lit_star', 0)]),
    winder=dict(tag='Wind-up Key', place='stock', size=1, does=dict(kick=.8), parts=[('key', winder, 'old_brass', 0), ('plate', winder_plate, 'toy_blue', 0)]),
    gumballs=dict(tag='Gumball Globe', place='magazine', size=2, does=dict(more=12), parts=[('machine', gum_machine, 'toy_red', 0), ('knob', gum_knob, 'soul_gold', 0)] + [('gum%d' % k, (lambda k=k: gum(k)), m, 0) for k, m in enumerate(('toy_yellow', 'toy_blue', 'toy_green', 'toy_pink', 'toy_white'))]),
    bear=dict(tag='The Bear', place='charm', size=1, does=dict(), parts=[('bear', _hung(bear), 'bear_plush', 0), ('cream', _hung(bear_cream), 'bear_cream', 0), ('face', _hung(bear_face), 'piano_black', 0), ('ring', bear_ring, 'soul_gold', 0), ('bow', bear_bow, 'toy_red', 0)]))
