"""Hocus Doom's own fittings: for wands, staffs and gauntlets first, and for a gun if a wizard is made to carry one. Only Hocus Doom's.
In cm, facing -y, up +z, middle at 0; the ATTACH ones stand the way mounts.py says, x to the muzzle (a wand's tip)."""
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


class Spell(Lathe):
    def on(self, a, b, r=0.0):
        """Inside both, whatever shape each came in."""
        return self.meet(np.broadcast_to(np.float32(a), self.F.shape), np.broadcast_to(np.float32(b), self.F.shape), r)

    def ring(self, c, R, r, axis='y'):
        q = [self.X - np.float32(c[0]), self.Y - np.float32(c[1]), self.Z - np.float32(c[2])]
        a = q.pop('xyz'.index(axis))
        return np.broadcast_to((r - np.hypot(np.hypot(*q) - np.float32(R), a)).astype(np.float32), self.F.shape)

    def crystal(self, a, b, r, tip=.42, seed=0, sides=6, root=.12):
        """A crystal from a to b: flat faces, none quite the same, cut to a point that is never in the middle."""
        a, b, rng = np.asarray(a, float), np.asarray(b, float), np.random.default_rng(seed)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        n = np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (1.0, 0, 0))
        n /= np.linalg.norm(n)
        m = np.cross(d, n)
        p = [self.X - np.float32(a[0]), self.Y - np.float32(a[1]), self.Z - np.float32(a[2])]
        dot = lambda w: p[0] * np.float32(w[0]) + p[1] * np.float32(w[1]) + p[2] * np.float32(w[2])
        t, u, w = dot(d), dot(n), dot(m)
        F, off = None, rng.uniform(-.18, .18, 2) * r
        for k in range(sides):
            g = TAU * k / sides + rng.uniform(-.16, .16)
            c, s, q = math.cos(g), math.sin(g), r * rng.uniform(.80, 1.0)
            side = q - (u * c + w * s)                                                               # a face
            sl = q / (tip * L) * rng.uniform(.8, 1.2)
            end = ((L - t) * sl - ((u - off[0]) * c + (w - off[1]) * s)) / math.hypot(1, sl)            # and the same face of its point
            f = np.minimum(side, end)
            if root:
                f = np.minimum(f, (t * 1.1 + q * (1 - root * 2) - (u * c + w * s)) / 1.4)
            F = f if F is None else np.minimum(F, f)
        return np.broadcast_to(np.minimum(F, t + .02).astype(np.float32), self.F.shape)

    def wrap(self, b, R, high, axis='x', c=(0, 0)):
        """Cuts a drawing into a round thing: the board's x runs along it, its z round it (cm, at radius R). high < 0 cuts in, > 0 stands up."""
        al = (self.x, self.y, self.z)['xyz'.index(axis)]
        A, B = {'x': (self.Y, self.Z), 'z': (self.X, -self.Y)}[axis]
        s = np.arctan2(A - np.float32(c[0]), B - np.float32(c[1])) * R
        h = nd.gaussian_filter(np.clip(b.raised + b.inlay, 0, 1), .8)
        i, j = np.clip((al - b.x0) * b.k, 0, b.w - 1), np.clip((np.squeeze(s) - b.z0) * b.k, 0, b.h - 1)
        out = np.empty(self.F.shape, np.float32)
        for q, x in enumerate(i):
            inn = b.x0 <= al[q] <= b.x1
            sl = nd.map_coordinates(h, [j, np.full(j.shape, x)], order=1) * high * inn
            out[(q, slice(None), slice(None)) if axis == 'x' else (slice(None), slice(None), q)] = sl
        self.F = (self.F + out).astype(np.float32)
        return self


def _puff(v, outline, thick, full, y=0.0, r=.05):
    d = v.side(outline)
    h = thick * np.sqrt(np.clip(1 - (1 - np.clip(d / full, 0, 1)) ** 2, 0, 1))
    return v.on(h[:, None, :] - np.abs(v.Y - np.float32(y)), d[:, None, :] + .02, r)


def _along(p):
    """A thing that faced you, turned to face the muzzle: its x becomes left and right."""
    v, f, b = p
    return np.c_[-v[:, 1], v[:, 0], v[:, 2]].astype(np.float32), np.ascontiguousarray(f), b


def _claw(v, a, b, c, r, r1=.03, into=.04):
    """One talon, from a over b to its point at c."""
    P = C3(a, (np.array(a) + b) / 2 + (np.array(b) - (np.array(a) + c) / 2) * .35, b, c, n=8)
    v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .6, 1], [r, r * .75, r1])), into)


# ================================================================ the wand's own
def orb(vox=.030):
    """A crystal ball, on a gold foot with four talons that have no intention of letting go (this is the gold; orb_ball is what is in it)."""
    v = Spell((-1.7, 1.7), (-1.7, 1.7), (-2.3, 1.6), vox)
    v.add(v.spin([(-2.15, 0), (-2.15, 1.15), (-2.02, 1.28), (-1.86, 1.18), (-1.70, .72), (-1.48, .50), (-1.30, .58), (-1.16, .82), (-1.02, .86), (-.98, 0)], 'z'))
    v.add(v.ring((0, 0, -1.42), .54, .09, 'z'), .03)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        u = lambda r, z: np.array((r * c, r * s, z))
        P = C3(u(.62, -1.10), u(1.22, -.72), u(1.46, .12), u(1.22, .86), u(.92, 1.08), n=8)
        v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .4, .8, 1], [.26, .20, .15, .03])), .08)
        v.add(v.egg(P[14], (.24, .24, .20)), .05)                                                        # a knuckle
        v.add(v.egg(u(1.10, -2.08), (.24, .24, .16)), .06)
    return v.mesh()


def orb_ball():
    return ball((0, 0, .06), 1.20, 44)


def head(vox=.030):
    """The end of a wand that means it: two gold wings, notched, curling in over a stone (head_orb), crystal growing out of the inside of each (head_shards)."""
    v = Spell((-2.5, 2.5), (-.75, .75), (-2.4, 2.3), vox)
    v.add(v.spin([(-2.3, 0), (-2.3, .52), (-2.15, .60), (-1.95, .52), (-1.6, .44), (-1.35, .56), (-1.15, .60), (-.95, .40), (-.9, 0)], 'z'))
    for s in (1, -1):
        o = K.S((s * .10, -1.35), (s * 1.15, -1.05), (s * 1.95, -.10), (s * 2.10, 1.05), (s * 1.42, 2.15))
        i = K.S((s * 1.42, 2.15), (s * 1.52, 1.20), (s * 1.34, .20), (s * .80, -.55), (s * .10, -.80))
        d = v.side(np.vstack([o, i]))
        for k, (x, z, w) in enumerate(((2.28, .30, .42), (2.18, -.72, .40), (1.40, -1.50, .40))):               # bites out of its back: feathers, or teeth
            d = np.minimum(d, -v.side([(s * x, z + w * .55), (s * (x - w * 1.0), z - w * .10), (s * x, z - w * .62), (s * (x + .5), z)]))
        ridge = np.clip(d / .34, 0, 1)
        v.add(v.on((.12 + .26 * ridge)[:, None, :] - np.abs(v.Y), d[:, None, :], .05), .06)
        for z, x in ((1.10, 1.80), (.10, 1.66)):
            v.add(v.egg((s * x, -.34, z), (.15, .10, .15)), .03)
        v.cut(v.worm(C3((s * .55, -.42, -.98), (s * 1.30, -.42, -.62), (s * 1.62, -.42, .60)), LIN(.05, .02, 15)), .02)
    return v.mesh()


def head_orb():
    return ball((0, 0, .28), .82, 36)


def head_shards():
    v = Spell((-1.7, 1.7), (-.5, .5), (-.9, 2.0), .024)
    for s in (1, -1):
        for k, (x, z, dx, dz, r) in enumerate(((1.66, 1.14, -.52, .62, .20), (1.62, .56, -.78, .58, .25), (1.40, -.10, -.56, .40, .20), (.96, -.62, -.14, .42, .16))):
            v.add(v.crystal((s * x, 0, z), (s * (x + dx), 0, z + dz), r, .6, seed=k + (0 if s > 0 else 9)))
    return v.mesh()


def grip(vox=.030):
    """What a hand goes round: wine leather wound on a stick, each turn over the last (this), gold at both ends (grip_gold), a small stone to finish (grip_stone). Along x."""
    v = Spell((-3.0, 3.0), (-.85, .85), (-.85, .85), vox)
    prof = np.interp(v.x, [-2.6, -1.2, .2, 1.6, 2.6], [.52, .62, .55, .60, .50])[:, None, None]
    ph = (v.X * 2.15 + np.arctan2(v.Y, v.Z) / TAU) % 1
    lap = .075 * (1 - ph) - .055 * np.exp(-(np.minimum(ph, 1 - ph) / .05) ** 2)
    v.add(v.on(prof + lap - np.hypot(v.Y, v.Z), 2.6 - np.abs(v.X), .03))
    return v.mesh()


def grip_gold(vox=.028):
    v = Spell((-3.4, 3.3), (-1.05, 1.05), (-1.05, 1.05), vox)
    v.add(v.spin([(2.35, .3), (2.35, .72), (2.50, .80), (2.66, .70), (2.86, .72), (3.06, .92), (3.18, .86), (3.18, .3)]))
    v.add(v.spin([(-3.10, .3), (-3.10, .62), (-2.98, .80), (-2.72, .86), (-2.54, .74), (-2.42, .78), (-2.30, .70), (-2.30, .3)]))
    for k in range(8):
        a = TAU * k / 8
        v.add(v.egg((2.95, .84 * math.sin(a), .84 * math.cos(a)), (.10, .10, .10)), .02)
        v.cut(v.capsule((-3.1, .88 * math.sin(a), .88 * math.cos(a)), (-2.65, .92 * math.sin(a), .92 * math.cos(a)), .10), .03)
    return v.mesh()


def grip_stone():
    v = Spell((-3.95, -2.9), (-.6, .6), (-.6, .6), .022)
    v.add(v.crystal((-2.95, 0, 0), (-3.85, 0, 0), .50, .62, seed=3, sides=8, root=0))
    return v.mesh()


def staff(vox=.032):
    """The top of a staff that grew this way: four roots go up round a crystal (staff_stone) and cannot agree which is in front."""
    v = Spell((-1.75, 1.75), (-1.55, 1.55), (-2.6, 2.6), vox)
    v.add(v.worm(C3((0, 0, -2.6), (.05, 0, -1.9), (0, 0, -1.2)), [.52] * 8 + [.60] * 7))
    t = LIN(0, 1, 44)
    for k in range(4):
        a = TAU * k / 4 + .3 + 2.5 * t
        r = np.interp(t, [0, .22, .55, .85, 1], [.30, .70, 1.12, .62, .22 + .18 * (k % 2)])
        P = np.c_[r * np.cos(a), r * np.sin(a), -1.5 + (3.75 + .18 * (k % 3)) * t]
        v.add(v.worm(P, np.interp(t, [0, .5, .92, 1], [.34, .24, .13, .05])), .07)
        for q in (13, 27):
            v.add(v.egg(P[q], (.30, .30, .26)), .10)
            v.cut(v.egg(P[q] + np.array((math.cos(a[q]), math.sin(a[q]), 0)) * .30, (.09, .09, .09)), .04)       # a knot, with its eye
        e = P[18]
        o = np.array((math.cos(a[18]), math.sin(a[18]), 0))
        if k % 2 == 0:
            v.add(v.worm(C3(e, e + o * .30 + (0, 0, .16), e + o * .42 + (0, 0, .46)), LIN(.13, .03, 15)), .05)           # a twig it kept
    for k in range(5):
        a = TAU * k / 5
        v.cut(v.worm([(.60 * math.cos(a + z * .7), .60 * math.sin(a + z * .7), z) for z in LIN(-2.7, -1.5, 8)], .05), .03)
    return v.mesh()


def staff_stone():
    v = Spell((-.75, .75), (-.75, .75), (-1.3, 1.9), .026)
    v.add(v.crystal((0, 0, -1.2), (.10, 0, 1.75), .60, .42, seed=5))
    return v.mesh()


def shards(vox=.028):
    """A cluster, as it came out of the ground (shards_rock is the ground)."""
    v = Spell((-2.1, 2.1), (-1.5, 1.4), (-1.5, 2.4), vox)
    for k, (x, y, a, tl, L, r) in enumerate(((0, 0, 4, 0, 3.1, .58), (-.62, -.12, -22, 8, 2.35, .46), (.66, .0, 24, 4, 2.45, .44), (-.20, -.55, -7, 30, 1.70, .36), (.42, -.55, 15, 34, 1.45, .32), (-1.05, .12, -46, 6, 1.60, .32), (1.12, -.05, 50, 8, 1.55, .30), (.10, .50, 4, -26, 2.1, .38), (-.72, -.60, -36, 40, .95, .22), (.95, -.55, 48, 42, .85, .20))):
        a, tl = math.radians(a), math.radians(tl)
        d = np.array((math.sin(a) * math.cos(tl), -math.sin(tl), math.cos(a) * math.cos(tl)))
        p = np.array((x * .7, y * .8, -1.0))
        v.add(v.crystal(p, p + d * L, r, .36, seed=k + 20))
    return v.mesh()


def shards_rock(vox=.032):
    v, rng = Spell((-1.9, 1.9), (-1.6, 1.5), (-1.75, -.3), vox), np.random.default_rng(5)
    v.add(v.egg((0, 0, -1.25), (1.45, 1.10, .42)))
    for _ in range(16):
        a = rng.uniform(0, TAU)
        v.add(v.egg((1.15 * math.cos(a), .85 * math.sin(a), rng.uniform(-1.45, -1.05)), (rng.uniform(.25, .5), rng.uniform(.25, .45), rng.uniform(.2, .36)), rng.uniform(0, 90)), .02)
    v.cut(np.broadcast_to(-1.52 - v.Z, v.F.shape), .05)
    n = nd.gaussian_filter(rng.random(v.F.shape), 2.4)
    v.F = (v.F + (n - n.mean()) / n.std() * .022).astype(np.float32)
    return v.mesh()


# ================================================================ what he wears
def hat(vox=.032):
    """The hat. It has been sat on, rained on and slept in, and the point has opinions of its own."""
    v = Spell((-2.35, 2.35), (-2.2, 2.2), (-1.8, 2.45), vox)
    R, a = np.hypot(v.X, v.Y), np.arctan2(v.X, v.Y)
    sag = .16 * np.sin(a * 2 + .6) + .09 * np.sin(a * 5) - .13 * (R / 2) ** 2
    v.add(v.on(.075 - np.abs(v.Z + 1.32 - sag * np.clip((R - .9) / 1.1, 0, 1)) * .9, np.minimum(2.10 + .07 * np.sin(a * 3 + 1) - R, R - .85), .05))
    P = C3((0, 0, -1.45), (.02, 0, -.60), (-.06, 0, .30), (.22, 0, 1.15), (.85, -.05, 1.72), (1.52, -.10, 1.50), n=9)
    r = np.interp(LIN(0, 1, len(P)), [0, .2, .45, .70, .9, 1], [1.24, 1.02, .74, .44, .20, .10])
    v.add(v.worm(P, r), .10)
    for z, d, s in ((-.30, .10, 1), (.22, .12, -1), (.70, .10, 1)):                                        # creases it has settled into
        q = np.interp(z, P[:, 2][:36], r[:36])
        t = LIN(0, TAU, 36)
        x0 = np.interp(z, P[:, 2][:36], P[:, 0][:36])
        v.cut(v.worm(np.c_[x0 + (q + .02) * np.sin(t), (q + .02) * np.cos(t), z + .16 * s * np.sin(t + .8) + .05 * np.sin(3 * t)], .035 + .06 * np.clip(np.sin(t * 1.5 + s), 0, 1)), .06)
    v.cut(v.egg((0, 0, -1.72), (1.08, 1.08, .75)), .05)
    return v.mesh()


def hat_band(vox=.026):
    v = Spell((-1.45, 1.45), (-1.45, 1.45), (-1.45, -.5), vox)
    v.add(v.spin([(-1.24, 1.08), (-1.24, 1.30), (-1.16, 1.33), (-.86, 1.24), (-.80, 1.20), (-.80, 1.0)], 'z'))
    q, h = v.egg((0, -1.26, -1.02), (.42, .16, .42)), v.egg((.16, -1.34, -.96), (.32, .4, .32))
    m = np.minimum(q, -h)
    v.add(m, .02)
    v.add(v.egg((.17, -1.30, -.95), (.10, .09, .10)))
    return v.mesh()


def ring(vox=.018):
    """A finger ring with more stone than sense: two moons for shoulders, six claws (ring_stone)."""
    v = Spell((-1.5, 1.5), (-.75, .75), (-1.45, 1.95), vox)
    a = np.arctan2(v.X, -v.Z)
    v.add(v.on(.20 + .05 * (1 - np.cos(a)) - np.abs(np.hypot(v.X, v.Z) - 1.12), .30 + .14 * (1 - np.cos(a)) / 2 - np.abs(v.Y), .10))
    v.add(v.spin([(1.05, 0), (1.05, .42), (1.18, .60), (1.42, .72), (1.50, .70), (1.46, .56), (1.30, 0)], 'z'), .06)
    for k in range(6):
        q = TAU * k / 6
        c, s = math.cos(q), math.sin(q)
        _claw(v, (.58 * c, .58 * s, 1.30), (.76 * c, .76 * s, 1.55), (.56 * c, .56 * s, 1.84), .085, .04)
    for s in (1, -1):
        m = np.minimum(v.egg((s * 1.03, -.40, .74), (.26, .12, .26)), -v.egg((s * .92, -.46, .84), (.20, .2, .20)))
        v.add(m, .015), v.add(np.minimum(v.egg((s * 1.03, .40, .74), (.26, .12, .26)), -v.egg((s * .92, .46, .84), (.20, .2, .20))), .015)
    for t in LIN(-.9, .9, 9):
        v.cut(v.capsule((1.36 * math.sin(t), -.5, -1.36 * math.cos(t)), (1.36 * math.sin(t), .5, -1.36 * math.cos(t)), .035), .01)
    return v.mesh()


def ring_stone():
    v = Spell((-.8, .8), (-.8, .8), (1.2, 2.1), .016)
    F = 2.02 - v.Z
    for k in range(8):
        a = TAU * k / 8
        q = v.X * math.cos(a) + v.Y * math.sin(a)
        F = np.minimum(F, np.minimum((.66 - q), (1.98 - v.Z - (q - .36) * .95) / 1.38))
        a += TAU / 16
        q = v.X * math.cos(a) + v.Y * math.sin(a)
        F = np.minimum(F, (v.Z - 1.22 - (q - .30) * .8) / 1.28)
    v.add(np.broadcast_to(F.astype(np.float32), v.F.shape))
    return v.mesh()


def cuff(vox=.034):
    """A casting cuff: steel bent round a wrist, open where it goes on, spell letters round it, a gold edge (cuff_gold) and one big stone (cuff_stone). Along x: the hand is ahead."""
    v = Spell((-2.6, 2.6), (-2.1, 2.1), (-2.1, 2.1), vox)
    v.add(v.spin([(-2.4, 1.72), (-2.4, 1.86), (0, 1.52), (2.3, 1.50), (2.3, 1.36), (0, 1.38)]))
    b = Board((-2.4, 2.4), (-5.4, 5.4), 60)
    m = K._new(b)
    for k in range(10):
        K.sigil(b, m, k * 3 + 1, (.62, -4.4 + k * .98), .82, .15, 90)
    for x in (-.02, 1.25):
        K._line(b, m, [(x, -5.4), (x, 5.4)], .07)
    b.inlay = m.astype(np.float32) / 255
    v.wrap(b, 1.52, -.055)
    v.cut(v.box((-9, 9), (-.42, .42), (-9, 0)), .05)
    return v.mesh()


def cuff_gold(vox=.032):
    v = Spell((-2.8, 2.8), (-2.3, 2.3), (-2.3, 2.6), vox)
    v.add(v.spin([(-2.62, 1.78), (-2.58, 1.98), (-2.42, 2.04), (-2.24, 1.94), (-2.22, 1.70)])).add(v.spin([(2.12, 1.38), (2.14, 1.62), (2.28, 1.70), (2.44, 1.62), (2.46, 1.38)]))
    v.cut(v.box((-9, 9), (-.42, .42), (-9, 0)), .05)
    v.add(v.spin([(1.40, 0), (1.40, .86), (1.62, .95), (1.86, .92), (1.90, .80), (1.70, .70), (1.70, 0)], 'z', (-1.05, 0, 0)), .05)
    for k in range(7):                                                                                   # wings either side of the stone, laid along the arm
        for s in (1, -1):
            a, p, L = math.radians(20 + k * 17), (-1.05, 0, 0), .95 - .08 * k
            x, y = 1.02 * math.cos(a), s * 1.02 * math.sin(a)
            z = lambda q: math.sqrt(max(.1, 1.66 ** 2 - q * q)) + .06
            e = (x + L * .9, y + s * L * .30)
            if e[0] > .35:
                P = np.array([(p[0] + x * .9, y * .9, z(y * .9)), (p[0] + (x + e[0]) / 2, (y + e[1]) / 2, z((y + e[1]) / 2) + .03), (p[0] + e[0], e[1], z(e[1]))])
                v.add(v.worm(P, [.12, .11, .03]), .02)
    for k in range(6):
        a = TAU * k / 6 + .3
        _claw(v, (-1.05 + .80 * math.cos(a), .80 * math.sin(a), 1.75), (-1.05 + .92 * math.cos(a), .92 * math.sin(a), 2.05), (-1.05 + .66 * math.cos(a), .66 * math.sin(a), 2.30), .10, .04)
    return v.mesh()


def cuff_stone():
    v = Spell((-2.0, -.1), (-1.0, 1.0), (1.4, 2.6), .024)
    v.add(v.on(v.egg((-1.05, 0, 1.72), (.80, .80, .70)), v.Z - 1.55))
    return v.mesh()


def cuff_lace():
    """The thong that shuts it."""
    P = []
    for k, x in enumerate(LIN(-1.7, 1.7, 7)):
        r = float(np.interp(x, [-2.4, 0, 2.3], [1.86, 1.52, 1.50])) + .05
        P.append((x, (.62 if k % 2 else -.62), -math.sqrt(r * r - .62 ** 2)))
    out = []
    Q = np.array(P)
    for s in (1, -1):
        W = Q * (1, s, 1)
        path = [W[0]]
        for a, b in zip(W, W[1:]):
            path += [(a + b) / 2 + (0, 0, -.12 - .06 * s), b]
        out.append(tube(spline(np.array(path), 6), .085, 9))
    for x, y in ((-1.7, .3), (-1.7, -.3)):
        out.append(tube(C3((-1.7, y * 2, -1.62), (-2.0, y * 2.4, -1.95), (-2.5, y * 3.2, -2.0)), LIN(.085, .06, 15), 8))
    return join(out)


# ================================================================ what is lying about
def potion(vox=.028):
    """A round flask, full: the stuff in it is this; its glass lip, cork, gold net and a tag are potion_neck, potion_cork, potion_net, potion_tag."""
    v = Spell((-1.5, 1.5), (-1.5, 1.5), (-1.9, 1.3), vox)
    v.add(v.spin([(-1.62, 0), (-1.62, .72), (-1.52, .92), *K.S((-1.30, 1.15), (-.62, 1.36), (.05, 1.22), (.52, .74), (.78, .42)), (1.12, .36), (1.12, 0)], 'z'))
    return v.mesh()


def potion_neck():
    v = Spell((-.7, .7), (-.7, .7), (.9, 2.1), .022)
    v.add(v.spin([(1.05, .28), (1.05, .42), (1.62, .38), (1.70, .52), (1.84, .56), (1.94, .50), (1.94, .30)], 'z'))
    return v.mesh()


def potion_cork():
    v = Spell((-.5, .5), (-.5, .5), (1.5, 2.6), .020)
    v.add(v.spin([(1.6, 0), (1.6, .27), (1.94, .30), (2.38, .36), (2.44, .30), (2.44, 0)], 'z'))
    return v.mesh()


def potion_net():
    out = []
    f = lambda z: float(np.interp(z, [-1.62, -1.52, -1.30, -.62, .05, .52, .78, 1.12], [.74, .94, 1.17, 1.38, 1.24, .76, .45, .38])) + .035
    Z = LIN(-1.50, .92, 40)
    for s in (1, -1):
        for k in range(8):
            a = TAU * k / 8 + s * (Z + 1.5) * 1.05
            out.append(tube(np.c_[[f(z) * math.cos(q) for z, q in zip(Z, a)], [f(z) * math.sin(q) for z, q in zip(Z, a)], Z], .040, 7))
    t = LIN(0, TAU, 40, endpoint=False)
    for z, r in ((-1.50, .07), (.92, .07), (1.02, .06)):
        out.append(tube(np.c_[f(z) * np.cos(t), f(z) * np.sin(t), 0 * t + z], r, 9, close=True))
    return join(out)


def potion_tag():
    b = Board((-.62, .62), (-.85, .85), 150)
    m = K._new(b)
    K.sigil(b, m, 7, (0, -.10), .85, .14)
    K._dot(b, m, (0, .66), .09)
    b.raised = m.astype(np.float32) / 255
    p = relief(b, [(-.50, .55), (-.28, .80), (.28, .80), (.50, .55), (.52, -.74), (0, -.80), (-.50, -.72)], .05, .05, full=.05, vox=.018, round_=.02)
    return join([at(p, (.82, -1.36, .10), (-10, 14, 24)), tube(C3((.30, -.36, 1.02), (.52, -.80, 1.05), (.70, -1.25, .75)), .028, 7)])


def key(vox=.022):
    """The gold key: a moon and a star to hold it by, two beads, teeth like a flight of steps."""
    v = Spell((-1.4, 1.4), (-.45, .45), (-2.6, 2.3), vox)
    v.add(v.ring((0, 0, 1.12), .88, .17))
    m = v.on(np.minimum((v.X * 0 + .60 - np.hypot(v.X + .06, v.Z - 1.12)), np.hypot(v.X - .22, v.Z - 1.16) - .48), .15 - np.abs(v.Y), .05)
    v.add(m, .03).add(v.capsule((-.62, 0, 1.12), (-.9, 0, 1.12), .10), .04)
    v.add(_puff(v, [(.24 + .30 * q * math.sin(a), 1.15 + .30 * q * math.cos(a)) for i in range(10) for q, a in [((1, .45)[i % 2], math.pi * i / 5)]], .13, .12))
    v.add(v.capsule((.44, 0, 1.12), (.85, 0, 1.12), .07), .04)
    v.add(v.spin([(-2.35, 0), (-2.35, .19), (-.10, .19), (-.02, .34), (.12, .38), (.26, .28), (.26, 0)], 'z'), .04)
    for z in (-.42, -.62):
        v.add(v.ring((0, 0, z), .19, .08, 'z'), .02)
    v.add(v.box((.05, .92), (-.13, .13), (-2.28, -1.30), .03), .02)
    for x, z, w, h in ((.62, -1.92, .30, .16), (.92, -2.28, .22, .22), (.92, -1.30, .24, .20), (.50, -1.60, .12, .10)):
        v.cut(v.box((x - w, x + w), (-9, 9), (z - h, z + h), .02), .02)
    return v.mesh()


def crown(vox=.028):
    """Treasure: a small king's crown, thin gold, five points with a pearl on each (crown_gems: a stone under each)."""
    v = Spell((-2.0, 2.0), (-2.0, 2.0), (-1.4, 1.75), vox)
    R = np.hypot(v.X, v.Y)
    a = np.arctan2(v.X, -v.Y)
    flare = 1.52 + .14 * (v.Z + 1.2) / 2.4
    q = np.abs(((a / TAU * 5 + .5) % 1) - .5) * 2                                                       # 0 on a point, 1 between
    top = 1.10 - 1.35 * q ** .75
    v.add(v.on(.085 - np.abs(R - flare), np.minimum(v.Z + 1.2, (top - v.Z) * .7), .03))
    for z, r in ((-1.12, .13), (-.52, .10)):
        v.add(v.ring((0, 0, z), 1.55 + .14 * (z + 1.2) / 2.4, r, 'z'), .03)
    for k in range(5):
        t = TAU * k / 5
        r = 1.52 + .14 * 2.35 / 2.4
        v.add(v.egg((r * math.sin(t), -r * math.cos(t), 1.20), (.19, .19, .19)), .04)
        for d in (-.33, .33):
            s = t + d
            v.add(v.egg((1.60 * math.sin(s), -1.60 * math.cos(s), -.82), (.085, .085, .085)), .02)
        v.cut(v.egg((1.62 * math.sin(t), -1.62 * math.cos(t), .28), (.17, .17, .24)), .03)
    return v.mesh()


def crown_gems():
    v = Spell((-1.95, 1.95), (-1.95, 1.95), (-1.15, -.45), .026)
    for k in range(5):
        t = TAU * k / 5
        v.add(v.egg((1.58 * math.sin(t), -1.58 * math.cos(t), -.82), (.24, .24, .21)))
    return v.mesh()


def tome(vox=.030):
    """The book: boards, five ribs on its back; tome_pages, tome_gold (corners, clasp, the moon on its front), and tome_eye, which is why it is kept shut."""
    v = Spell((-1.75, 1.75), (-.85, .85), (-2.1, 2.1), vox)
    for y in (-.62, .62):
        v.add(v.box((-1.42, 1.55), (y - .11, y + .11), (-1.95, 1.95), .06))
    q = np.hypot((v.X + 1.35) * .62, v.Y)
    v.add(v.on(np.minimum(.70 - q, q - .54), np.minimum(-1.25 - v.X, 1.95 - np.abs(v.Z)), .03), .03)
    for z in LIN(-1.45, 1.45, 5):
        v.add(v.on(np.minimum(.80 - q, q - .54), np.minimum(-1.22 - v.X, .12 - np.abs(v.Z - z)), .05), .02)
    v.cut(v.on(.022 - np.abs(np.maximum(np.abs(v.X - .07) - 1.22, np.abs(v.Z) - 1.68)), -.70 - v.Y), .01)
    return v.mesh()


def tome_pages():
    v = Spell((-1.5, 1.5), (-.6, .6), (-1.9, 1.9), .026)
    v.add(v.box((-1.42, 1.40), (-.53, .53), (-1.80, 1.80), .03))
    rng = np.random.default_rng(1)
    for y in LIN(-.46, .46, 15):
        y = y + rng.uniform(-.012, .012)
        v.cut(v.box((1.33, 9), (y - .010, y + .010), (-9, 9))), v.cut(v.box((-9, 9), (y - .010, y + .010), (1.74, 9))), v.cut(v.box((-9, 9), (y - .010, y + .010), (-9, -1.74)))
    return v.mesh()


def tome_gold(vox=.026):
    b = Board((-1.3, 1.3), (-1.3, 1.3), 110)
    K.moon(b, (0, 0), 1.08)
    h = nd.gaussian_filter(np.clip(b.raised, 0, 1), 1.0)
    v = Spell((-1.75, 1.85), (-1.05, .85), (-2.15, 2.15), vox)
    i, j = np.clip((v.x - .07 - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    H = nd.map_coordinates(h, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)[:, None, :]
    v.add(v.on(np.minimum(v.Y + .72 + .12 * H + .02, -.68 - v.Y), (H - .42) * .12))
    for y in (-.62, .62):
        for x, sx in ((1.55, 1), (-1.28, -1)):
            for s in (1, -1):
                d = .72 - (sx * (x - v.X) + 1.95 - s * v.Z) * .72
                corner = np.minimum(np.minimum(sx * (x - v.X) + .06, 1.95 - s * v.Z + .06), d)
                v.add(v.on(corner, .165 - np.abs(v.Y - y), .04), .0)
                v.add(v.egg((x - sx * .22, y - .16 * (1 if y < 0 else -1), s * 1.73), (.09, .07, .09)), .02)
    v.add(v.box((1.30, 1.72), (-.80, .80), (-.26, .26), .05)).cut(v.box((1.0, 1.62), (-.72, .72), (-.4, .4), .02))
    v.add(v.box((.95, 1.65), (-.86, -.70), (-.26, .26), .05), .02).add(v.egg((1.10, -.88, 0), (.12, .10, .12)), .02)
    return v.mesh()


def tome_eye():
    v = Spell((-.1, .75), (-1.15, -.6), (-.35, .5), .018)
    v.add(v.egg((.33, -.80, .07), (.22, .17, .22)))
    return v.mesh()


def feather(vox=.022):
    """One off its tail: a long quill (feather_quill), barbs split here and there where it has been through things, an eye near its end (feather_eye)."""
    v = Spell((-1.15, 1.35), (-.5, .35), (-2.5, 2.6), vox)
    sp = lambda z: .30 * np.sin((z + 2.4) * .55) - .10
    x, z = np.meshgrid(v.x, v.z, indexing='ij')
    u = x - sp(z)
    w = np.interp(z, [-1.55, -1.1, .2, 1.3, 1.95, 2.40, 2.52], [0, .34, .62, .92, .84, .30, 0])
    d = w - np.abs(u)
    for z0, s in ((-.55, 1), (.30, -1), (.95, 1), (-.90, -1), (1.62, -1)):                                      # splits
        c = np.abs(z - z0 - np.abs(u) * .72)
        d = np.where(u * s > .10, np.minimum(d, c - .055 * np.clip(np.abs(u) * 2.4, 0, 1)), d)
    ph = np.sin((z - np.abs(u) * .72) * 40)
    y0 = -.24 * u ** 2 + .05 * z ** 2 * .3
    v.add(v.on((.050 + .020 * ph)[:, None, :] - np.abs(v.Y - np.float32(y0)[:, None, :]), d[:, None, :], .02))
    return v.mesh()


def _spine(z):
    return np.c_[.30 * np.sin((z + 2.4) * .55) - .10, .015 * z ** 2 - .05, z]


def feather_quill():
    P = _spine(LIN(-2.45, 2.2, 40))
    return tube(P, np.interp(LIN(0, 1, 40), [0, .04, .3, 1], [.03, .10, .085, .02]), 10)


def feather_eye():
    v = Spell((-.6, 1.2), (-.4, .3), (.8, 2.2), .018)
    c = _spine(np.array([1.46]))[0]
    x, z = np.meshgrid(v.x - c[0], v.z - 1.46, indexing='ij')
    y0 = -.24 * x ** 2 + .015 * (z + 1.46) ** 2
    r = np.hypot(x, z * .82)
    v.add(v.on(.095 - np.abs(v.Y - np.float32(y0)[:, None, :]), np.maximum(np.minimum(.40 - r, r - .25), .15 - r)[:, None, :], .03))
    return v.mesh()


def phoenix(vox=.030):
    """Its head, for the end of a thing: hooked bill, a brow like thunder (phoenix_plumes: seven crest feathers and a ruff to hide the join; phoenix_eyes)."""
    v = Spell((-1.5, 1.5), (-2.5, 2.1), (-2.3, 2.6), vox)
    v.add(v.egg((0, 0, .15), (.84, 1.06, .88)))
    v.add(v.worm(C3((0, .25, .0), (0, .40, -.9), (0, .30, -1.9)), LIN(.74, .84, 15)), .25)
    P = C3((0, -.70, .22), (0, -1.45, .28), (0, -2.02, -.08), (0, -2.05, -.62), n=8)
    v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .35, .75, 1], [.50, .40, .22, .03])), .14)
    v.add(v.worm(C3((0, -.70, -.22), (0, -1.25, -.34), (0, -1.60, -.36)), LIN(.34, .10, 15)), .08)
    v.cut(v.worm(C3((-.6, -.95, -.10), (0, -1.75, -.16), (.6, -.95, -.10)), .045), .04), v.cut(v.worms(C3((.55, -.62, -.16), (.40, -1.1, -.09), (.0, -1.75, -.16)), .045), .03)
    v.cut(v.eggs((.24, -1.30, .46), (.06, .12, .06)), .03)
    v.add(v.worms(C3((.24, -1.02, .62), (.62, -.72, .74), (.88, -.05, .60)), LIN(.18, .10, 15)), .10)
    v.cut(v.eggs((.70, -.68, .34), (.24, .30, .20)), .05)
    return v.mesh()


def phoenix_plumes(vox=.030):
    """Its crest, and a ruff of small feathers laid like tiles."""
    v = Spell((-1.5, 1.5), (-1.3, 2.1), (-2.75, 2.6), vox)
    for k in range(7):                                                                                   # the crest
        s = (k - 3) / 3
        P = C3((.18 * s, -.30, .85), (.50 * s, .35, 1.65 - .25 * abs(s)), (.80 * s, 1.15, 2.05 - .55 * abs(s)), (.98 * s, 1.75, 1.80 - .75 * abs(s)))
        v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .5, .82, 1], [.11, .10, .20, .02])), .04)
    for row in range(4):                                                                                 # the ruff
        for k in range(13):
            a = TAU * (k + .5 * (row % 2)) / 13
            z, r = -.55 - .42 * row, .80 + .07 * row
            o = np.array((math.sin(a), -math.cos(a) * 1.0, 0))
            c = np.array((0, .33, 0))
            e = c + o * (r + .16) + (0, 0, z - .52)
            v.near(e + (0, 0, .25), .75, lambda q: q.add(q.egg(c + o * (r + .06) + (0, 0, z - .24), (.23, .075, .36), yaw=math.degrees(a)), .01))
    return v.mesh()


def phoenix_eyes():
    return join([ball((s * .66, -.62, .33), .155, 16) for s in (1, -1)])


def bolt(vox=.026):
    """Caught: a jag of it, cut like glass."""
    v = Spell((-1.4, 1.5), (-.5, .5), (-2.4, 2.4), vox)
    d = v.side([(.10, 2.3), (-1.05, -.12), (-.18, .06), (-.62, -2.3), (1.10, .52), (.24, .36), (.98, 2.3)])
    v.add(v.on(np.minimum(.05 + np.clip(d, 0, 9) * .95, .26 + np.clip(d, 0, 9) * .10)[:, None, :] - np.abs(v.Y), d[:, None, :], .02))
    return v.mesh()


def _arc(a, b, seed, r=.05, jag=.16, n=9, forks=2):
    """A small lightning between two points."""
    rng, a, b = np.random.default_rng(seed), np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    P = a + (b - a) * LIN(0, 1, n)[:, None] + rng.normal(0, L * jag, (n, 3)) * np.sin(LIN(0, 1, n) * math.pi)[:, None]
    dense = np.vstack([p + (q - p) * t for p, q in zip(P, P[1:]) for t in (0, .33, .66)] + [P[-1:]])
    out = [tube(dense, np.interp(LIN(0, 1, len(dense)), [0, .1, .9, 1], [r * .4, r, r * .8, r * .2]), 7)]
    for k in rng.choice(np.arange(2, n - 1), forks, replace=False):
        d = rng.normal(0, 1, 3)
        d = d / np.linalg.norm(d) * L * .28
        out.append(tube([P[k], P[k] + d * .5 + rng.normal(0, L * .04, 3), P[k] + d], [r * .7, r * .5, r * .05], 6))
    return join(out)


def bolt_arcs():
    return join([_arc((1.05, -.1, 2.1), (1.12, -.1, .7), 1, .045), _arc((-.95, -.1, -.1), (-.80, -.05, -1.9), 2, .045), _arc((-1.0, -.1, .2), (.1, -.35, 1.9), 7, .04, .12), _arc((1.1, 0, .4), (-.6, -.2, -1.9), 5, .04, .12)])


# ================================================================ things that go on a wand, a staff, or a gun that has been lent to a wizard
def prism(vox=.032):
    """The splitter: a gold collar and three talons, each with a crystal out in front of the bore and none of them in it (prism_shards)."""
    v = Spell((-1.1, 3.6), (-2.6, 2.6), (-2.6, 2.6), vox)
    v.add(v.spin([(-.95, .92), (-.95, 1.30), (-.78, 1.42), (-.52, 1.30), (.10, 1.24), (.30, 1.40), (.62, 1.54), (.92, 1.44), (1.0, 1.26), (1.0, .92)]))
    for k in range(3):
        a = TAU * k / 3
        o, s = np.array((0, math.sin(a), math.cos(a))), np.array((0, math.cos(a), -math.sin(a)))
        for q in (1, -1):
            P = C3(np.array((.4, 0, 0)) + o * 1.28 + s * q * .34, np.array((1.2, 0, 0)) + o * 1.95 + s * q * .62, np.array((2.0, 0, 0)) + o * 2.15 + s * q * .50, np.array((2.5, 0, 0)) + o * 1.98 + s * q * .28)
            v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .5, 1], [.22, .16, .04])), .06)
        v.add(v.egg(np.array((.66, 0, 0)) + o * 1.50, (.20, .22, .22)), .04)
        for j in (1, 2, 3):
            b = a + TAU / 3 * j / 4
            v.add(v.egg((.62, 1.50 * math.sin(b), 1.50 * math.cos(b)), (.11, .11, .11)), .02)
    v.cut(v.rodx(0, 0, .92, -9, 9), .05)
    return v.mesh()


def prism_shards(vox=.028):
    v = Spell((.6, 4.4), (-2.5, 2.5), (-2.5, 2.5), vox)
    for k in range(3):
        a = TAU * k / 3
        o = np.array((0, math.sin(a), math.cos(a)))
        v.add(v.crystal(np.array((.95, 0, 0)) + o * 1.62, np.array((4.15, 0, 0)) + o * 1.46, .43, .46, seed=k + 40))
    return v.mesh()


def scry(vox=.026):
    """A scrying ring to aim through: a hoop of gold with a moon lying in the bottom of it, on a twisted foot (scry_star: what you put on them; scry_beads)."""
    t = Spell((-1.7, 1.7), (-.35, .35), (.9, 4.4), vox)
    t.add(t.ring((0, 0, 2.60), 1.42, .15))
    t.add(t.on(np.minimum(1.36 - np.hypot(t.X, t.Z - 2.60), np.hypot(t.X, t.Z - 2.98) - 1.24), .11 - np.abs(t.Y), .05), .03)
    for k in range(5):
        a = math.radians(-72 + 36 * k)
        x, z = 1.55 * math.sin(a), 2.60 + 1.55 * math.cos(a)
        t.add(t.worm([(x, 0, z), (1.76 * math.sin(a), 0, 2.60 + 1.76 * math.cos(a))], [.10, .02]), .04)
    v = Spell((-1.2, 1.2), (-.75, .75), (-.05, 1.5), vox)
    v.add(v.box((-1.05, 1.05), (-.58, .58), (0, .26), .06))
    a = np.arctan2(v.X, v.Y)
    v.add(v.on(.30 + .06 * np.cos(4 * (a + v.Z * 4)) - np.hypot(v.X, v.Y) + .12 * np.clip(.55 - v.Z, 0, 1), np.minimum(1.30 - v.Z, v.Z - .08)), .06)
    return join([_along(t.mesh()), v.mesh()])


def scry_star():
    v = Spell((-.4, .4), (-.1, .1), (2.2, 3.0), .012)
    P = [(.24 * q * math.sin(a), 2.60 + .24 * q * math.cos(a)) for i in range(8) for q, a in [((1, .26)[i % 2], math.pi * i / 4)]]
    v.add(_puff(v, P, .06, .06, r=.02))
    return join([_along(v.mesh())] + [tube([(0, 0, 2.60 + s * .2), (0, 0, 2.60 + s * 1.0 + (.42 if s > 0 else 0))], .018, 6) for s in (1, -1)] + [tube([(0, s * .2, 2.60), (0, s * 1.40, 2.60)], .018, 6) for s in (1, -1)])


def scry_beads():
    return join([ball((x, y, .30), .15, 14) for x in (-.76, .76) for y in (-.34, .34)])


def wisp(vox=.030):
    """A wisp's cage: a bracket like a vine, a hook, eight bars drawn in to a point, a door it could open if it liked."""
    v, c = Spell((-1.9, 1.9), (-.1, 5.0), (-4.3, 2.3), vox), np.array((0, 3.0, -1.3))
    v.add(v.box((-.55, .55), (0, .26), (-1.05, .75), .08))
    for z in (-.78, .48):
        v.add(v.egg((0, .27, z), (.14, .09, .14)), .02)
    P = C3((0, .15, -.70), (0, .95, -.35), (0, 1.35, .60), (0, 2.1, 1.42), (0, 2.95, 1.45), (0, 3.18, .95), n=9)
    v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .7, 1], [.20, .14, .08])), .06)
    t = LIN(0, 1, 26)
    v.add(v.worm(np.c_[0 * t, .95 + .42 * (1 - .8 * t) * np.cos(5.4 * t + 2.2), .62 + .42 * (1 - .8 * t) * np.sin(5.4 * t + 2.2)], LIN(.12, .05, 26)), .05)
    v.add(v.ring((0, 3.06, .92), .20, .06, 'x'), .02)
    z = lambda q: c[2] + q
    v.add(v.spin([(z(2.05), 0), (z(2.02), .13), (z(1.88), .20), (z(1.76), .14), (z(1.66), .26), (z(1.55), .22), (z(1.50), 0)], 'z', (0, c[1], 0)), .02)
    for k in range(8):
        a = TAU * k / 8 + .2
        r = np.interp(t, [0, .12, .45, .8, 1], [.75, 1.12, 1.30, .72, .16])
        v.add(v.worm(np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a), z(-1.35) + 2.95 * t], .075), .03)
    v.add(v.ring((0, c[1], z(-.15)), 1.29, .085, 'z'), .03)
    v.add(v.spin([(z(-1.90), 0), (z(-1.86), .16), (z(-1.70), .24), (z(-1.55), .55), (z(-1.42), .92), (z(-1.28), .95), (z(-1.24), .78), (z(-1.30), 0)], 'z', (0, c[1], 0)), .02)
    for k in range(4):
        a = TAU * k / 4 + .2
        v.add(v.egg((1.31 * math.cos(a), c[1] + 1.31 * math.sin(a), z(-.15)), (.15, .15, .15)), .02)
    return v.mesh()


def wisp_light():
    """What is in there: a head, two trails, and three that follow it about."""
    v = Spell((-1.0, 1.0), (2.0, 4.0), (-2.6, .2), .024)
    c = np.array((0, 3.0, -1.2))
    v.add(v.egg(c, (.38, .38, .38)))
    t = LIN(0, 1, 30)
    for s in (1, -1):
        a = 5.0 * t + (0 if s > 0 else math.pi)
        v.add(v.worm(c + np.c_[(.20 + .42 * t) * np.cos(a), (.20 + .42 * t) * np.sin(a), -.1 - .85 * t * s * (.6 if s < 0 else 1)], LIN(.26, .02, 30)), .08)
    for p, r in (((.45, -.40, .55), .08), ((-.5, .3, .30), .06), ((.2, .55, -.65), .05)):
        v.add(v.egg(c + p, (r, r, r)))
    return v.mesh()


def spark(vox=.032):
    """Pocket lightning, slung under: a gold fork with a stone in its throat (spark_stone), blue fire going across its teeth (spark_arcs)."""
    v, c = Spell((-3.6, 5.2), (-2.0, 2.0), (-3.9, .1), vox), (0, 0, -1.85)
    v.add(v.box((-2.3, 2.3), (-.55, .55), (-.38, 0), .08))
    for x in (-1.6, 1.1):
        v.add(v.box((x - .30, x + .30), (-.34, .34), (-1.4, -.2), .08), .08)
    v.add(v.spin([(-3.3, 0), (-3.25, .30), (-3.0, .44), (-2.80, .34), (-2.55, .62), (-2.2, .78), (-1.0, .84), (.4, .80), (1.0, .96), (1.35, 1.12), (1.62, 1.04), (1.72, .80), (1.40, .62), (1.20, 0)], 'x', c), .06)
    for x in (-2.0, -.25):
        v.add(v.ring((x, 0, -1.85), .82, .10, 'x'), .03)
    for s in (1, -1):                                                                                     # the two horns
        P = C3((1.0, s * .72, -1.85), (2.0, s * 1.45, -1.85), (3.3, s * 1.50, -1.85), (4.4, s * 1.02, -1.85), (4.9, s * .58, -1.85), n=8)
        v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .4, .85, 1], [.36, .30, .17, .04])), .10)
        for x, y in ((2.35, 1.62), (3.25, 1.64)):                                                          # spurs off their backs
            v.add(v.worm([(x, s * (y - .15), -1.85), (x + .10, s * (y + .20), -1.85), (x + .42, s * (y + .34), -1.85)], [.17, .11, .02]), .05)
    for k in range(4):
        a = TAU * (k + .5) / 4
        _claw(v, (1.3, .85 * math.sin(a), -1.85 + .85 * math.cos(a)), (2.0, .98 * math.sin(a), -1.85 + .98 * math.cos(a)), (2.6, .62 * math.sin(a), -1.85 + .62 * math.cos(a)), .16, .04)
    return v.mesh()


def spark_stone():
    v = Spell((.9, 3.3), (-1.0, 1.0), (-2.9, -.9), .026)
    v.add(v.crystal((1.2, 0, -1.85), (3.15, 0, -1.85), .72, .52, seed=61, sides=7, root=.05))
    return v.mesh()


def spark_arcs():
    f = lambda x, s: (x, s * float(np.interp(x, [2.0, 3.3, 4.4, 4.9], [1.45, 1.50, 1.02, .58])) * .86, -1.85)
    return join([_arc(f(4.6, 1), f(4.6, -1), 11, .055, .10), _arc(f(3.7, 1), f(3.8, -1), 12, .06, .09, 11), _arc((3.05, 0, -1.85), f(4.2, 1), 13, .05, .10), _arc((3.05, 0, -1.85), f(4.4, -1), 14, .05, .10), _arc(f(3.0, 1), (2.7, .3, -1.5), 15, .04, .12), _arc(f(3.0, -1), (2.7, -.3, -2.2), 16, .04, .12)])


def flask(vox=.030):
    """A flask of the blue, hung neck up under whatever is hungry: gold talons round it, a pipe up into the works (flask_brew)."""
    v, c = Spell((-1.9, 1.9), (-1.9, 1.9), (-5.2, 1.1), vox), np.array((0, 0, -2.75))
    v.add(v.box((-1.50, 1.50), (-1.10, 1.10), (-.50, 1.0), .16)).cut(v.box((-1.26, 1.26), (-.86, .86), (-.02, 9), .05), .05)
    v.add(v.spin([(-1.55, .3), (-1.55, .56), (-1.42, .66), (-1.28, .58), (-1.05, .52), (-.80, .78), (-.62, .98), (-.45, 1.02), (-.45, 0), (-1.0, .3)], 'z'), .05)
    for k in range(5):
        a = TAU * k / 5 + .3
        q, s = math.cos(a), math.sin(a)
        P = C3((.60 * q, .60 * s, -1.25), (1.30 * q, 1.30 * s, -1.60), (1.62 * q, 1.62 * s, -2.75), (1.22 * q, 1.22 * s, -3.85), (.80 * q, .80 * s, -4.15), n=8)
        v.add(v.worm(P, np.interp(LIN(0, 1, len(P)), [0, .4, .85, 1], [.20, .15, .13, .03])), .06)
        v.add(v.egg(P[16], (.20, .20, .17)), .05)
    v.add(v.spin([(-4.95, 0), (-4.90, .14), (-4.72, .22), (-4.55, .16), (-4.42, .50), (-4.25, .62), (-4.12, .50), (-4.12, 0)], 'z'), .03)
    return v.mesh()


def flask_brew():
    v = Spell((-1.6, 1.6), (-1.6, 1.6), (-4.35, -.9), .030)
    v.add(v.egg((0, 0, -2.78), (1.44, 1.44, 1.42))).add(v.capsule((0, 0, -2), (0, 0, -1.1), .40), .20)
    return v.mesh()


def plume():
    """A phoenix's tail off the back of the thing: five feathers, fanned (each a feather's own shape, smaller)."""
    f = [feather(.034), feather_quill()]
    out = []
    for i in range(5):
        s = (i - 2) / 2
        for p in f:
            q = at(p, (0, 0, 2.45), scale=1.0)                                                             # quill's end at 0, going up
            q = at(q, turn=(0, -90, 0), scale=1.28 - .22 * abs(s))                                          # going back
            q = at(q, (-.55, 0, 0), (0, 0, 0))
            out.append(_tilt(q, 36 * s, i))
    return join(out)


def _tilt(p, a, i):
    v, f, b = p
    t = math.radians(a)
    x, y, z = v[:, 0], v[:, 1] + .16 * ((i % 2) - .5), v[:, 2]
    return np.c_[x * math.cos(t) - z * math.sin(t), y, x * math.sin(t) + z * math.cos(t)].astype(np.float32), f, b


def plume_eyes():
    out = []
    for i in range(5):
        s = (i - 2) / 2
        q = at(at(at(feather_eye(), (0, 0, 2.45)), turn=(0, -90, 0), scale=1.28 - .22 * abs(s)), (-.55, 0, 0))
        out.append(_tilt(q, 36 * s, i))
    return join(out)


def plume_socket(vox=.028):
    v = Spell((-1.9, .05), (-1.3, 1.3), (-1.3, 1.3), vox)
    v.add(v.spin([(0, 0), (0, 1.02), (-.10, 1.14), (-.28, 1.10), (-.42, .84), (-.80, .74), (-1.05, .86), (-1.22, .92), (-1.40, .80), (-1.40, 0)]))
    for k in range(9):
        a = TAU * k / 9
        o = np.array((0, math.sin(a), math.cos(a)))
        v.add(v.worm([np.array((-1.1, 0, 0)) + o * .82, np.array((-1.5, 0, 0)) + o * .92, np.array((-1.82, 0, 0)) + o * .72], [.16, .13, .02]), .03)
    return v.mesh()


def toad(vox=.026):
    """The apprentice. It went wrong, he is quite happy, and nobody has told him about the hat."""
    v = Spell((-1.75, 1.75), (-1.35, 1.75), (-5.6, -2.4), vox)
    v.add(v.egg((0, -.05, -4.62), (1.10, 1.05, .80), tip=-14))
    v.add(v.egg((0, .46, -3.90), (.98, .80, .58)), .22)                                                    # his face is to the left (+y)
    v.add(v.eggs((.56, .52, -3.42), (.34, .34, .32)), .08)
    M = C3((-.94, .42, -3.96), (-.60, 1.04, -4.02), (0, 1.27, -4.05), (.60, 1.04, -4.02), (.94, .42, -3.96))
    v.cut(v.worm(M, .035), .05)
    v.cut(v.eggs((.13, 1.22, -3.72), (.035, .06, .035)), .02)
    v.add(v.egg((0, .72, -4.40), (.66, .46, .34)), .16)                                                    # a throat about to say something
    for s in (1, -1):
        v.add(v.egg((s * .98, -.30, -4.92), (.44, .72, .48)), .12)                                         # haunches
        v.add(v.worm(C3((s * 1.02, .05, -5.25), (s * 1.18, .55, -5.38), (s * 1.12, .98, -5.42)), LIN(.24, .16, 15)), .08)
        v.add(v.worm(C3((s * .62, .55, -4.62), (s * .80, .86, -4.98), (s * .66, 1.10, -5.38)), LIN(.24, .15, 15)), .08)
        for k in (-1, 0, 1):
            for x, y in ((1.12, .98), (.66, 1.10)):
                v.near((s * x + .16 * k, y + .2, -5.45), .45, lambda q: q.add(q.worm([(s * x, y, -5.43), (s * x + .20 * k, y + .30 - .04 * abs(k), -5.47)], [.10, .085]), .03))
    rng = np.random.default_rng(11)
    for _ in range(46):
        a, b = rng.uniform(.25, math.pi - .25), rng.uniform(math.pi * 1.02, math.pi * 1.98)
        p = np.array((1.10 * math.sin(a) * math.cos(b), -.05 + 1.05 * math.sin(a) * math.sin(b), -4.62 + .80 * math.cos(a)))
        r = rng.uniform(.05, .12)
        v.near(p, .4, lambda q: q.add(q.egg(p, (r, r, r * .9)), .05))
    return v.mesh()


def toad_eyes():
    v = Spell((-1.0, 1.0), (.2, 1.05), (-3.8, -3.0), .018)
    v.add(v.eggs((.60, .64, -3.40), (.27, .25, .25)))
    return v.mesh()


def toad_pupils():
    v = Spell((-1.0, 1.0), (.5, 1.05), (-3.7, -3.1), .016)
    v.add(v.eggs((.62, .82, -3.41), (.16, .085, .055)))
    return v.mesh()


HAT = (0, -.02, -2.40), (10, 0, 168)


def _worn(f):
    """The hat, his size, on the back of his head."""
    return lambda: at(f(), *HAT, scale=.56)


def toad_ring():
    t = LIN(0, TAU, 40, endpoint=False)
    tip = at((np.array([(.60, -.03, 1.78)]), np.zeros((1, 3), int), None), *HAT, scale=.56)[0][0]                 # the bend of the hat, where the thread is sewn on
    return join([tube(np.c_[.28 * np.sin(t), 0 * t, -.34 + .28 * np.cos(t)], .08, 10, close=True), tube(C3((0, 0, -.62), tip * .5 + (0, 0, -.35), tip), .040, 7)])


def _side(f):
    """(Turned on the sheet, so its bill can be seen. Fitted, it faces -y.)"""
    return lambda: at(f(), turn=(0, 0, 62))


# name: (its solid, its material on the sheet, dirt: none)
SHEET = dict(orb=(orb, 'conjured_gold', 0), head=(head, 'conjured_gold', 0), staff=(staff, 'plum_wood', 0), grip=(grip, 'claret_wrap', 0), shards=(shards, 'amethyst_shard', 0), bolt=(bolt, 'frost_shard', 0),
             hat=(hat, 'hat_felt', 0), ring=(ring, 'conjured_gold', 0), cuff=(cuff, 'moon_steel', 0), phoenix=(_side(phoenix), 'conjured_gold', 0), feather=(feather, 'phoenix_plume', 0), potion=(potion, 'brew_red', 0),
             tome=(tome, 'spell_violet', 0), key=(key, 'conjured_gold', 0), crown=(crown, 'conjured_gold', 0))
WITH = dict(orb=[('orb_ball', orb_ball, 'brew_violet')], head=[('head_orb', head_orb, 'brew_violet'), ('head_shards', head_shards, 'amethyst_shard')], staff=[('staff_stone', staff_stone, 'ember_shard')], grip=[('grip_gold', grip_gold, 'conjured_gold'), ('grip_stone', grip_stone, 'amethyst_shard')],
            shards=[('shards_rock', shards_rock, 'basalt')], bolt=[('bolt_arcs', bolt_arcs, 'spark_blue')], hat=[('hat_band', hat_band, 'conjured_gold')], ring=[('ring_stone', ring_stone, 'ring_emerald')],
            cuff=[('cuff_gold', cuff_gold, 'conjured_gold'), ('cuff_stone', cuff_stone, 'brew_violet'), ('cuff_lace', cuff_lace, 'claret_wrap')], phoenix=[('phoenix_plumes', _side(phoenix_plumes), 'phoenix_plume'), ('phoenix_eyes', _side(phoenix_eyes), 'toad_eye')], feather=[('feather_quill', feather_quill, 'vellum'), ('feather_eye', feather_eye, 'spell_violet')],
            potion=[('potion_neck', potion_neck, 'frost_shard'), ('potion_cork', potion_cork, 'cork'), ('potion_net', potion_net, 'conjured_gold'), ('potion_tag', potion_tag, 'vellum')], tome=[('tome_pages', tome_pages, 'vellum'), ('tome_gold', tome_gold, 'conjured_gold'), ('tome_eye', tome_eye, 'toad_eye')],
            crown=[('crown_gems', crown_gems, 'brew_red')])

# what this mod puts on a wand, or a gun. Its own upgrades come first: the splitter, the power shot. The fork shoots the mod's own LightningPowerShot and eats its LightningAmmo, so its set needs Hocus Doom under it
ATTACH = dict(
    prism=dict(tag='Splitter Prism', place='muzzle', size=2, does=dict(hurt=1.3, spread=1.6, long=4.1), parts=[('gold', prism, 'conjured_gold', 0), ('shards', prism_shards, 'amethyst_shard', 0)]),
    scry=dict(tag='Scrying Ring', place='top', size=1, does=dict(sight=(0, 0, 2.60), spread=.8), parts=[('ring', scry, 'conjured_gold', 0), ('star', scry_star, 'spark_blue', 0), ('beads', scry_beads, 'brew_violet', 0)]),
    wisp=dict(tag='Caged Wisp', place='side', size=1, does=dict(light=1), parts=[('cage', wisp, 'conjured_gold', 0), ('wisp', wisp_light, 'wisp_light', 0)]),
    spark=dict(tag='Pocket Lightning', place='under', size=2, does=dict(fires='LightningPowerShot', ammo='LightningAmmo', use=5, wait=25), parts=[('fork', spark, 'conjured_gold', 0), ('stone', spark_stone, 'amethyst_shard', 0), ('arcs', spark_arcs, 'spark_blue', 0)]),
    flask=dict(tag='Mana Flask', place='magazine', size=2, does=dict(more=15), parts=[('gold', flask, 'conjured_gold', 0), ('brew', flask_brew, 'brew_blue', 0)]),
    plume=dict(tag='Phoenix Tail', place='stock', size=1, does=dict(kick=.7), parts=[('feathers', plume, 'phoenix_plume', 0), ('eyes', plume_eyes, 'spell_violet', 0), ('socket', plume_socket, 'conjured_gold', 0)]),
    toad=dict(tag='The Apprentice', place='charm', size=1, does=dict(), parts=[('toad', toad, 'toad_skin', 0), ('eyes', toad_eyes, 'toad_eye', 0), ('pupils', toad_pupils, 'jet', 0), ('hat', _worn(hat), 'hat_felt', 0), ('band', _worn(hat_band), 'conjured_gold', 0), ('ring', toad_ring, 'conjured_gold', 0)]))
