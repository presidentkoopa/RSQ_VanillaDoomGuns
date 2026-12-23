"""DoomRL Arsenal's own fittings, sculpted. The first of them matters most: `pack`, the modpack, because everything here is a gun with things put into it.
In cm, facing -y, up +z, middle at 0. ATTACH: what it would put on a gun, standing as forge2/mounts.py says (x ahead, y left, z up). One for each modpack."""
import math

import numpy as np

from ...kit import bin as B
from ...kit.bin import at, tube
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay

C3 = lambda *P: spline(np.asarray(P, float), 7)
TAU = 2 * math.pi


def ball(c, r, n=26):
    return turned([(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=c, n=n * 2)


def ring(r, n=56, y=0.0):
    return np.array([(r * math.cos(t), y, r * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)])


# ---------------------------------------------------------------- the modpacks
def pack(rare=False, vox=.028):
    """A modpack: a cast case with a window, a lamp in a corner, a key down each side so it only goes in one way. rare: the sort with teeth above and below the window."""
    v = Vol((-1.45, 1.45), (-.95, .75), (-1.75, 1.75), vox)
    v.add(v.plate([(-1.22, -1.55), (1.22, -1.55), (1.22, 1.02), (.86, 1.55), (-.86, 1.55), (-1.22, 1.02)], .66, .10))
    v.cut(v.box((-.90, .90), (-9, -.50), (-.52, .72), .06), .04)
    v.cut(v.box((-.74, .74), (-9, -.18), (-.36, .56), .05), .04)
    for z in (-1.42, 1.18):
        v.add(v.box((-1.30, 1.30), (-.76, .70), (z - .09, z + .09), .04), .03)
    for s in (1, -1):                                                                                        # keyways
        v.cut(v.box(sorted((s * 1.08, s * 2)), (-.16, .16), (-1.2, .75), .03), .03)
        v.add(v.box(sorted((s * 1.0, s * 1.34)), (-.42, .42), (-.95, -.60), .05), .02)
    for k in range(4):
        v.cut(v.box((-.62 + k * .34, -.42 + k * .34), (-9, -.58), (-1.18, -.98), .03), .02)
    v.cut(v.rody(.98, -1.10, .10, -9, -.52), .02)
    for k in range(5):                                                                                       # contacts underneath
        v.add(v.box((-.70 + k * .32, -.52 + k * .32), (-.22, .22), (-1.72, -1.5), .03), .01)
    if rare:
        for z in (.86, -.68):
            for k in range(7):
                v.add(v.box((-.98 + k * .30, -.82 + k * .30), (-.82, -.5), (z - .08, z + .08), .03), .02)
    return v.mesh()


def pack_window(vox=.026):
    v = Vol((-.8, .8), (-.48, -.05), (-.45, .65), vox)
    y = (-.36 + .10 * (v.x / .72) ** 2).astype(np.float32)[:, None, None]
    return v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y, -.12 - v.Y), v.F.shape), v.box((-.73, .73), (-9, 9), (-.35, .55), .05), .03)).mesh()


def pack_lamp():
    return ball((.98, -.62, -1.10), .085, 12)


def rack4(vox=.034):
    """Four sockets in a row on the side of a gun, for what goes into it."""
    v = Vol((-3.3, 3.3), (-.85, .55), (-1.25, 1.25), vox)
    v.add(v.box((-3.15, 3.15), (-.30, .45), (-1.1, 1.1), .10))
    for k in range(4):
        x = -2.28 + k * 1.52
        P = [(x - .62, -.80), (x + .62, -.80), (x + .62, .50), (x + .40, .82), (x - .40, .82), (x - .62, .50)]
        d = v.side(P)
        v.add(v.meet(np.broadcast_to(np.minimum(v.Y + .62, .2 - v.Y), v.F.shape), np.broadcast_to((.10 - np.abs(d + .02))[:, None, :], v.F.shape), .04), .02)
        v.cut(v.plate([(x - .50, -.68), (x + .50, -.68), (x + .50, .45), (x + .33, .70), (x - .33, .70), (x - .50, .45)], .62, .04, y=-.55), .02)
        for j in range(5):
            v.add(v.box((x - .34 + j * .15, x - .26 + j * .15), (-.10, .2), (-.55, -.25), .02), .01)
    for x in (-3.0, 3.0):
        for z in (-.92, .92):
            v.add(v.rody(x, z, .10, -.38, 0, .03), .01)
    return v.mesh()


def rack4_packs():
    return [at(pack(vox=.034), (-2.28 + k * 1.52, -.62, .02), scale=.40) for k in (0, 1)]


# ---------------------------------------------------------------- what the armour sets wear
def cyber(vox=.028):
    """The head the cybernetic armour grows: two sockets, a grille, and nobody was asked."""
    v = Clay((-1.55, 1.55), (-1.6, 1.35), (-1.75, 1.6), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .35), (1.15, 1.18, 1.12)))
    v.add(v.box((-.72, .72), (-.98, .5), (-1.15, .1), .22), .22)
    v.add(v.worm(C3((0, -1.12, .15), (0, -1.02, 1.0), (0, -.25, 1.52), (0, .75, 1.22)), .15), .10)              # crest
    for s in (1, -1):
        v.add(v.rody(s * .46, .18, .40, -1.26, -.4, .07), .06)
        v.cut(v.rody(s * .46, .18, .27, -9, -.92), .04)
        v.add(v.rodx(.05, -.05, .42, *sorted((s * .95, s * 1.32)), .08), .06)
        v.cut(v.rodx(.05, -.05, .20, *sorted((s * 1.22, s * 2))), .03)
        P = C3((s * .42, -1.06, -.72), (s * .86, -1.02, -.98), (s * 1.16, -.35, -.72), (s * 1.12, .05, -.30))
        v.add(v.worm(P, .13 + .02 * np.sign(np.sin(np.linspace(0, 30, len(P))))), .03)
    v.add(v.rody(0, -.62, .46, -1.30, -.6, .08), .08)
    for k in range(5):
        v.cut(v.box((-.30 + .03 * abs(k - 2), .30 - .03 * abs(k - 2)), (-9, -1.12), (-.86 + k * .11, -.81 + k * .11), .02), .01)
    for z in (1.02, .72):
        v.cut(w(C3((.22, -1.0, z), (.62, -.80, z + .02), (.98, -.35, z - .04)), .032), .02)
    v.add(v.rody(0, .72, .11, -1.25, -.9, .03), .03)
    return v.mesh()


def cyber_eyes():
    return join([ball((s * .46, -.90, .18), .22, 18) for s in (1, -1)])


def antlers(vox=.034):
    """The breastplate of a dead thing: ribs over leather, and it has gone on growing."""
    v = Clay((-2.5, 2.5), (-1.1, .8), (-1.9, 2.5), vox)
    w = v.worms
    d = v.side(spline([(-1.75, .75), (-1.0, .95), (0, .62), (1.0, .95), (1.75, .75), (1.38, -.2), (1.05, -1.55), (0, -1.75), (-1.05, -1.55), (-1.38, -.2)], 8, closed=True))
    y = (-.62 + .30 * (v.x / 1.7) ** 2).astype(np.float32)[:, None, None]
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y - y, y + .30 - v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .10))
    for k in range(5):
        z = .42 - k * .40
        v.add(w(C3((.06, -.72, z - .06), (.60, -.78, z + .10), (1.15, -.55, z + .02), (1.30 - .09 * k, -.25, z - .26)), np.linspace(.13, .055, 22)), .05)
    v.add(v.worm(C3((0, -.66, .70), (0, -.80, -.2), (0, -.72, -1.45)), np.linspace(.18, .12, 15)), .05)
    A = C3((.35, -.30, .85), (.95, -.35, 1.10), (1.62, -.30, 1.42), (1.95, -.25, 2.25))
    v.add(w(A, np.linspace(.20, .035, len(A))), .08)
    for i, (x, z) in ((4, (.62, 1.72)), (8, (1.05, 1.92)), (12, (1.45, 2.08)), (15, (2.30, 1.72))):
        q = C3(A[i], (A[i] + (x, -.32, z)) / 2 + (0, 0, -.08), (x, -.32, z))
        v.add(w(q, np.linspace(.115, .018, len(q))), .05)
    return v.mesh()


def pauldron(vox=.032):
    """A shoulder with nails through it, from the inside."""
    v = Clay((-1.95, 1.95), (-1.75, 1.2), (-1.25, 2.0), vox)
    v.add(v.egg((0, .10, -.30), (1.55, 1.22, 1.30)))
    v.cut(v.egg((0, .30, -.60), (1.36, 1.12, 1.20)))
    v.cut(v.box((-9, 9), (-9, 9), (-9, -.78)), .05)
    v.cut(v.box((-9, 9), (.55, 9), (-9, 9)), .05)
    for z, r in ((-.70, .11), (-.12, .07)):
        t = np.linspace(-.35, math.pi + .35, 34)
        q = math.sqrt(max(0, 1 - ((z + .30) / 1.30) ** 2))
        v.add(v.worm(np.c_[1.55 * q * np.cos(t), .10 - 1.22 * q * np.sin(t), 0 * t + z], r), .03)
    for a, b in ((-1.05, .35), (-.35, .75), (.42, .72), (1.08, .30), (-.75, 1.05), (.10, 1.25), (.80, 1.0)):
        n = np.array([math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)])
        p = np.array([0, .10, -.30]) + n * (1.45, 1.12, 1.20)
        v.add(v.worm([p, p + n * .18, p + n * .80], [.17, .10, .012]), .03)
    return v.mesh()


# ---------------------------------------------------------------- machines
def phase(vox=.030):
    """The phase device: a steel can with two bolts you slide, a panel, and a dome that is about to go off."""
    v = Clay((-1.2, 1.35), (-1.2, 1.2), (-2.25, .85), vox)
    q = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(1.02 - q, v.F.shape), np.broadcast_to(np.minimum(v.Z + 2.1, .72 - v.Z), v.F.shape), .08))
    for z in (-1.95, .58):
        v.add(v.meet(np.broadcast_to(1.12 - q, v.F.shape), np.broadcast_to(.12 - np.abs(v.Z - z), v.F.shape), .05), .03)
    for a in np.linspace(0, TAU, 18, endpoint=False):
        for z in (-1.70, .33):
            v.add(v.egg((1.02 * math.cos(a), 1.02 * math.sin(a), z), (.045, .045, .045)), .01)
    v.add(v.box((-.36, .36), (-1.14, -.7), (-.98, -.30), .05), .03)
    v.cut(v.box((-.20, .20), (-9, -1.07), (-.80, -.48), .03), .02)
    for z in (.02, -1.30):
        v.add(v.worm([(-.52, -1.02, z), (.30, -1.10, z)], .075), .02)
        v.add(v.box((.18, .52), (-1.20, -.75), (z - .19, z + .19), .05), .03)
        v.cut(v.rody(.35, z, .08, -9, -1.12), .01)
    for z in (-.12, -1.20):
        v.add(v.box((.88, 1.22), (-.30, .30), (z - .20, z + .20), .05), .03)
        v.cut(v.box((1.12, 9), (-.18, .18), (z - .10, z + .10), .02), .01)
    return v.mesh()


def phase_lamps():
    v = Vol((1.08, 1.2), (-.2, .2), (-1.4, .1), .022)
    for z in (-.12, -1.20):
        v.add(v.box((1.10, 1.17), (-.16, .16), (z - .085, z + .085), .02))
    return v.mesh()


def phase_dome(vox=.028):
    v = Clay((-1.05, 1.05), (-1.05, 1.05), (.60, 1.75), vox)
    v.add(v.meet(v.egg((0, 0, .68), (.96, .96, .98)), np.broadcast_to(v.Z - .66, v.F.shape), .02))
    for k in range(8):                                                                                       # a net under the glass
        a = TAU * k / 16
        t = np.linspace(0, math.pi, 26)
        v.cut(v.worm(np.c_[.97 * np.cos(t) * math.cos(a), .97 * np.cos(t) * math.sin(a), .68 + .99 * np.sin(t)], .022), .01)
    for z in (.95, 1.25, 1.48):
        q = .97 * math.sqrt(1 - ((z - .68) / .98) ** 2)
        v.cut(v.worm([(q * math.cos(t), q * math.sin(t), z) for t in np.linspace(0, TAU, 50)], .022), .01)
    return v.mesh()


def reactor(vox=.032):
    """The nuclear guns' cell: it fills itself, and you do not ask how. Trefoil on the shutter, three clamps, a pipe."""
    v = Clay((-1.95, 1.95), (-1.05, .85), (-1.95, 1.95), vox)
    v.add(v.rody(0, 0, 1.45, -.55, .70, .12))
    v.add(v.rody(0, 0, 1.62, -.10, .55, .10), .04)
    v.cut(v.rody(0, 0, 1.14, -9, -.42), .04)
    for k in range(3):                                                                                       # the trefoil is cut: what is behind it shows
        a = math.pi / 2 + TAU * k / 3 + math.pi
        t = np.linspace(a - .48, a + .48, 14)
        v.cut(v.plate([(.34 * math.cos(q), .34 * math.sin(q)) for q in t] + [(1.0 * math.cos(q), 1.0 * math.sin(q)) for q in t[::-1]], .30, .02, y=-.42), .03)
        b = a + math.pi
        c, s = math.cos(b), math.sin(b)
        v.add(v.plate([(1.05 * c - .30 * s, 1.05 * s + .30 * c), (1.82 * c - .22 * s, 1.82 * s + .22 * c), (1.82 * c + .22 * s, 1.82 * s - .22 * c), (1.05 * c + .30 * s, 1.05 * s - .30 * c)], .30, .07, y=-.46), .04)
        v.cut(v.rody(1.50 * c, 1.50 * s, .12, -9, -.62), .02)
    v.add(v.rody(0, 0, .20, -.55, 0, .04), .02)
    return v.mesh()


def reactor_glow():
    return turned([(-.20, 0), (-.20, 1.06), (.1, 1.06), (.1, 0)], axis='y', n=60)


def drum(vox=.034):
    """The barrel out of the reactor hall, half as tall as it should be: ribs, a bung, a trefoil pressed in its side."""
    v = Clay((-1.5, 1.5), (-1.5, 1.5), (-1.95, 1.95), vox)
    q = np.hypot(v.X, v.Y)
    r = 1.18 + .10 * np.exp(-((np.abs(v.Z) - .62) / .10) ** 2) + .10 * np.exp(-((np.abs(v.Z) - 1.72) / .09) ** 2) - .02 * np.cos(v.Z * 24) * (np.abs(np.abs(v.Z) - 1.17) < .35)
    v.add(v.meet(np.broadcast_to(r - q, v.F.shape), np.broadcast_to(1.82 - np.abs(v.Z), v.F.shape), .05))
    v.cut(v.meet(np.broadcast_to(1.08 - q, v.F.shape), np.broadcast_to(v.Z - 1.60, v.F.shape), .03), .03)
    v.add(v.capsule((.55, -.3, 1.5), (.55, -.3, 1.68), .20), .03)
    v.cut(v.egg((-.9, -.72, .02), (.26, .20, .30)), .10)                                                       # somebody kicked it
    for k in range(3):
        a = math.pi / 2 + TAU * k / 3 + math.pi
        t = np.linspace(a - .48, a + .48, 12)
        v.cut(v.plate([(.13 * math.cos(p), .13 * math.sin(p)) for p in t] + [(.46 * math.cos(p), .46 * math.sin(p)) for p in t[::-1]], .42, 0, y=-1.52), .02)
    v.cut(v.rody(0, 0, .075, -9, -1.10), .01)
    return v.mesh()


def drum_muck(vox=.034):
    v = Clay((-1.15, 1.35), (-1.6, 1.15), (.3, 2.1), vox)
    q = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(1.09 - q, v.F.shape), np.broadcast_to(.09 - np.abs(v.Z - 1.66 - .03 * np.sin(5 * v.X) * np.cos(4 * v.Y)), v.F.shape), .04))
    for a, L in ((-1.05, 1.15), (-1.32, .55), (-.72, .75)):
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(.90 * c, .90 * s, 1.70), (1.24 * c, 1.24 * s, 1.88), (1.33 * c, 1.33 * s, 1.66), (1.27 * c, 1.27 * s, 1.7 - L)], [.12, .11, .075, .13]), .05)
    return v.mesh()


def triple(vox=.030):
    """The megaton's: three barrels in one turning collar, each with its shell already in it."""
    v = Vol((-2.4, 2.6), (-1.35, 1.35), (-1.35, 1.40), vox)
    for y, z in B.RING(3, .62):
        v.add(v.rodx(y, z, .54, -2.0, 2.4, .04))
    for x in (-1.75, .25, 1.85):
        v.add(v.rodx(0, 0, 1.26, x - .26, x + .26, .07), .04)
        for y, z in B.RING(3, 1.30, 60):
            v.cut(v.capsule((x - 1, y, z), (x + 1, y, z), .34), .03)
    for y, z in B.RING(3, .62):
        v.cut(v.rodx(y, z, .39, -9, 9), .04)
    for x in (-1.0, -.5, 1.05):
        v.cut(np.minimum(np.broadcast_to(np.hypot(v.Y, v.Z) - .98, v.F.shape), np.broadcast_to(.05 - np.abs(v.X - x), v.F.shape)), .02)
    return v.mesh()


def triple_shells():
    return join([turned([(-2.12, 0), (-2.12, .10), (-2.08, .11), (-2.12, .16), (-2.12, .44), (-2.05, .46), (-1.9, .385), (-1.2, .385), (-1.2, 0)], at=(0, y, z), n=40) for y, z in B.RING(3, .62)])


def talons(vox=.030):
    """The grappling boots' feet: four toes of plate, each with somewhere to be."""
    v = Clay((-2.4, 2.0), (-1.05, 1.05), (-1.35, 1.75), vox)
    v.add(v.box((-.2, 1.35), (-.75, .75), (-.55, 1.55), .18))
    for k in range(5):
        v.add(v.box((-.28, 1.43), (-.83, .83), (-.35 + k * .40, -.19 + k * .40), .05), .02)
    for s, y0 in ((-1, -.55), (0, 0), (1, .55)):
        P = [(.1, y0, -.30), (-.75, y0 * 1.35, -.32), (-1.45, y0 * 1.6, -.62), (-2.05, y0 * 1.75, -1.18)]
        for a, b, r in zip(P, P[1:], (.30, .26, .21)):
            v.add(v.worm([a, b], [r, r * .86]), .03)
            v.cut(v.worm([(b[0], b[1] - .5, b[2] + .02), (b[0], b[1] + .5, b[2] + .02)], .035), .02)
        v.add(v.worm([P[-1], (P[-1][0] - .16, P[-1][1], P[-1][2] - .14)], [.17, .02]), .02)
    v.add(v.worm([(1.2, 0, -.35), (1.62, 0, -.72), (1.75, 0, -1.22)], [.30, .22, .02]), .05)
    v.cut(v.rody(.55, .60, .30, -9, -.74), .04)
    return v.mesh()


def sentry(vox=.026):
    """It stands on three legs, it counts to nobody, and it is on your side. The gun."""
    v = Clay((-.95, .95), (-1.35, .9), (.1, 1.75), vox)
    v.add(v.box((-.72, .72), (-.62, .75), (.52, 1.42), .16))
    v.add(v.box((-.60, .60), (-.40, .55), (1.30, 1.62), .10), .05)
    v.add(v.rody(0, .92, .40, -.98, -.3, .05), .04)
    for k in range(6):
        a = TAU * k / 6
        v.cut(v.rody(.25 * math.cos(a), .92 + .25 * math.sin(a), .085, -9, -.5), .02)
    v.cut(v.rody(0, .92, .07, -9, -.8), .01)
    v.add(v.capsule((0, 0, .15), (0, 0, .6), .16), .05)
    for s in (1, -1):
        v.cut(v.box(sorted((s * .45, s * .62)), (-9, -.55), (.65, 1.25), .03), .02)
    return v.mesh()


def sentry_legs():
    out = [tube([(0, 0, .35), (0, 0, -.7)], .13, 14), ball((0, 0, -.05), .24, 16)]
    for k in range(3):
        a = TAU * k / 3 + .5
        c, s = math.cos(a), math.sin(a)
        out += [tube([(.10 * c, .10 * s, -.02), (1.30 * c, 1.30 * s, -1.95)], .075, 10), tube([(.75 * c, .75 * s, -1.05), (0, 0, -.62)], .045, 8), at(turned([(-.05, 0), (-.05, .20), (.03, .20), (.08, .1), (.08, 0)], axis='z', n=20), (1.32 * c, 1.32 * s, -1.97))]
    return join(out)


def slab(vox=.028):
    """The handbook: a screen in a grey frame with ears to plug things into. It knows what you should have built."""
    v = Vol((-2.35, 2.45), (-.55, .45), (-1.45, 1.45), vox)
    v.add(v.plate([(-2.0, -1.30), (1.75, -1.30), (2.0, -1.05), (2.0, 1.05), (1.75, 1.30), (-2.0, 1.30), (-2.2, 1.10), (-2.2, -1.10)], .30, .08))
    v.cut(v.box((-1.85, 1.60), (-9, -.14), (-1.02, 1.02), .08), .05)
    for z in (.62, -.62):
        v.add(v.box((1.9, 2.35), (-.24, .24), (z - .38, z + .38), .07), .03)
        for k in range(3):
            v.cut(v.box((2.05, 9), (-.10, .10), (z - .24 + k * .19, z - .14 + k * .19), .02), .01)
    for k in range(6):
        v.cut(v.box((-1.7 + k * .30, -1.55 + k * .30), (-9, -.24), (1.12, 1.22), .02), .01)
    for x, z in ((-2.05, 1.12), (-2.05, -1.12), (1.80, 1.12), (1.80, -1.12)):
        v.add(v.rody(x, z, .075, -.36, 0, .02), .01)
    return v.mesh()


def slab_screen():
    v = Vol((-1.85, 1.6), (-.20, -.05), (-1.0, 1.0), .026)
    return v.add(v.box((-1.80, 1.55), (-.17, -.08), (-.97, .97), .03)).mesh()


def slab_picture():
    """What is on it: a gun, a pack, a pack, and a line under."""
    v = Vol((-1.7, 1.5), (-.23, -.15), (-.85, .8), .022)
    P = [[(-1.5, .55), (-.10, .55), (-.10, .32), (-.72, .28), (-.80, .10), (-.98, .10), (-1.10, -.42), (-1.48, -.42), (-1.30, .28), (-1.5, .32)]]
    for x in (.35, 1.05):
        P.append([(x - .24, -.20), (x + .24, -.20), (x + .24, .38), (x + .15, .55), (x - .15, .55), (x - .24, .38)])
    for q in P:
        d = v.side(q)
        v.add(v.meet(np.broadcast_to((.035 - np.abs(d))[:, None, :], v.F.shape), np.broadcast_to(.025 - np.abs(v.Y + .185), v.F.shape)))
    for k, L in enumerate((2.7, 2.1)):
        v.add(v.box((-1.48, -1.48 + L), (-.21, -.16), (-.62 - k * .15, -.57 - k * .15)))
    return v.mesh()


# ---------------------------------------------------------------- and the duck
def duck(vox=.026):
    """There is a duck. Nobody has explained the duck. Its body."""
    v = Clay((-1.55, 1.75), (-.95, .95), (-1.05, .85), vox)
    v.add(v.egg((.05, 0, -.10), (1.18, .74, .66), turn=10))
    v.add(v.egg((-.72, 0, .02), (.56, .52, .58)), .20)
    v.add(v.worm(C3((.85, 0, .02), (1.30, 0, .22), (1.58, 0, .46)), np.linspace(.36, .06, 15)), .15)
    for s in (1, -1):
        for k in range(4):
            v.add(v.worm(C3((-.30 + .12 * k, s * .66, .20 - .13 * k), (.35 + .12 * k, s * .76, .10 - .12 * k), (1.05 + .05 * k, s * .50, .12 - .10 * k)), np.linspace(.15, .05, 15)), .02)
    v.add(v.worm(C3((-.80, 0, .15), (-.92, 0, .50), (-.88, 0, .72)), [.36] * 7 + [.32] * 8), .10)
    return v.mesh()


def duck_head(vox=.024):
    v = Clay((-1.55, -.35), (-.55, .55), (.60, 1.55), vox)
    v.add(v.worm([(-.88, 0, .66), (-.90, 0, .92)], [.34, .36]))
    v.add(v.egg((-.96, 0, 1.08), (.44, .39, .40)), .08)
    for s in (1, -1):
        v.cut(v.egg((-1.14, s * .32, 1.16), (.095, .08, .095)), .02)
    return v.mesh()


def duck_orange(vox=.022):
    v = Clay((-2.05, .75), (-.65, .65), (-1.75, 1.25), vox)
    v.add(v.egg((-1.52, 0, 1.02), (.40, .20, .10), turn=-8))
    v.add(v.egg((-1.46, 0, .92), (.32, .17, .07), turn=-14), .02)
    v.cut(v.worm([(-1.9, .3, .965), (-1.9, -.3, .965)], .02))
    v.add(v.egg((-1.28, 0, 1.06), (.18, .20, .16)), .06)
    for s in (1, -1):
        v.add(v.worm([(.02, s * .28, -.55), (.05, s * .30, -1.45)], [.10, .075]), .03)
        for a in (-.5, 0, .5):
            v.add(v.worm([(.08, s * .30, -1.50), (.08 - .62 * math.cos(a), s * .30 + .62 * math.sin(a), -1.58)], [.075, .055]), .05)
        d = v.meet(np.broadcast_to(.035 - np.abs(v.Z + 1.57), v.F.shape), np.broadcast_to(np.minimum(.52 - np.hypot(v.X - .08, v.Y - s * .30), .58 * -(v.X - .10) - np.abs(v.Y - s * .30) * .95 + .02), v.F.shape))
        v.add(d, .02)
    return v.mesh()


def duck_eyes():
    return join([ball((-1.13, s * .335, 1.16), .065, 12) for s in (1, -1)] + [turned([(.60, .345), (.60, .40), (.70, .40), (.70, .345)], at=(-.885, 0, 0), axis='z', n=40)])


# name: (its solid, its material on the sheet, blood 0)
SHEET = dict(pack=(pack, 'canister', 0), pack_rare=((lambda: pack(True)), 'canister', 0), rack4=(rack4, 'receiver_black', 0), reactor=(reactor, 'receiver_black', 0), phase=(phase, 'nanomachic', 0), slab=(slab, 'canister', 0),
             cyber=(cyber, 'receiver_black', 0), antlers=(antlers, 'rig_leather', 0), pauldron=(pauldron, 'magma_plate', 0), triple=(triple, 'nanomachic', 0), talons=(talons, 'receiver_black', 0), drum=(drum, 'fallout_drum', 0), sentry=(sentry, 'onyx', 0), duck=(duck, 'duck_grey', 0))
WITH = dict(pack=[('w_power', pack_window, 'lamp_power'), ('l_power', pack_lamp, 'lamp_agility')], pack_rare=[('w_sniper', pack_window, 'lamp_sniper'), ('l_sniper', pack_lamp, 'lamp_agility')], rack4=[('rack_a', lambda: rack4_packs()[0], 'canister'), ('rack_b', lambda: rack4_packs()[1], 'canister'),
            ('rack_wa', lambda: at(pack_window(), (-2.28, -.62, .02), scale=.40), 'lamp_bulk'), ('rack_wb', lambda: at(pack_window(), (-.76, -.62, .02), scale=.40), 'lamp_technical')], reactor=[('reactor_glow', reactor_glow, 'lamp_agility')], phase=[('phase_dome', phase_dome, 'lamp_bulk'), ('phase_lamps', phase_lamps, 'lamp_power')],
            slab=[('slab_screen', slab_screen, 'onyx'), ('slab_picture', slab_picture, 'lamp_agility')], cyber=[('cyber_eyes', cyber_eyes, 'lamp_agility')], triple=[('triple_shells', triple_shells, 'menu_bronze')], drum=[('drum_muck', drum_muck, 'lamp_agility')], sentry=[('sentry_legs', sentry_legs, 'receiver_black')],
            duck=[('duck_head', duck_head, 'duck_green'), ('duck_orange', duck_orange, 'duck_bill'), ('duck_eyes', duck_eyes, 'nanomachic')])


# ================================================================ what goes on a gun: one from each modpack, and it always shows which
def _pack(colour, to, turn=(0, 0, 180), scale=.62, rare=False):
    """The pack that made it, plugged into it: its case, its window, its lamp, facing left unless turned."""
    f = lambda p: at(p, to, turn, scale=scale)
    return [('case', lambda: f(pack(rare, .034)), 'canister', 0), ('window', lambda: f(pack_window()), 'lamp_' + colour, 0)]


def power(vox=.032):
    """Power: a longer, thicker barrel end with the pack hung off its left side."""
    v = Clay((-1.4, 6.6), (-1.7, 1.95), (-1.55, 1.65), vox)
    v.add(v.rodx(0, 0, 1.15, -1.3, 6.4, .08))
    v.add(v.box((-1.3, 4.9), (-1.30, 1.30), (-1.0, 1.0), .22), .10)
    for i in range(4):
        v.cut(v.box((1.0 + i * .95, 1.42 + i * .95), (-9, 9), (-.42, .42), .06), .04)
    v.add(v.box((-.6, 1.05), (.9, 1.52), (-1.12, 1.12), .08), .05)
    for x in (5.35, 5.75):
        v.cut(B._tube(v, 1.0, 9, x, x + .16), .02)
    v.cut(v.rodx(0, 0, .86, -9, 9), .05)
    v.cut(v.rodx(0, 0, 1.0, 6.05, 9), .03)
    for s in (-1,):
        for i in range(5):
            v.add(v.rody(-1.0 + i * 1.35, .72, .10, -1.40, -1.2, .03), .01)
    return v.mesh()


def sniper():
    """Sniper: a long tube with a pink pack under its ear, and steps for your eye to go down."""
    v = Clay((-5.4, 6.0), (-1.5, 1.95), (-.05, 3.75), .040)
    v.add(v.box((-2.6, 2.6), (-.62, .62), (0, .45), .08))
    for x in (-1.6, 1.6):
        v.add(v.box((x - .42, x + .42), (-.50, .50), (.3, 1.3), .10), .08)
        v.add(v.rodx(0, 2.15, 1.02, x - .36, x + .36, .06), .05)
    v.add(v.rodx(0, 2.15, lambda x: np.interp(x, [-5.2, -4.2, -3.5, -2.6, 2.6, 3.4, 5.6], [.92, .95, .82, .80, .80, 1.20, 1.26]), -5.2, 5.6, .08), .03)
    v.cut(v.rodx(0, 2.15, .70, -9, 9), .05)
    v.cut(v.rodx(0, 2.15, 1.06, 4.6, 9), .03)
    v.add(v.capsule((0, 0, 2.9), (0, 0, 3.35), .42), .05)
    for k in range(12):
        a = TAU * k / 12
        v.cut(v.capsule((.44 * math.cos(a), .44 * math.sin(a), 3.1), (.44 * math.cos(a), .44 * math.sin(a), 4), .06), .01)
    v.add(v.box((-.62, .62), (.7, 1.30), (1.45, 2.85), .08), .05)
    return v.mesh()


def bulk(which):
    """Bulk: a drum round the bottom of the magazine; a slot in it to see how many are left."""
    r = 3.0
    if which == 'rounds':
        out = []
        for k in range(9):
            a = math.radians(-66 + k * 16.5)
            c = B.cartridge(case=.36, neck=.36, bullet=.28, long=2.0, tip=.8, rim=.38)
            out += [at(q, (-1.3, 2.42 * math.sin(a), -2.55 - 2.42 * math.cos(a))) for q in c]
        return join(out)
    v = Vol((-1.75, 1.75), (-3.25, 3.25), (-5.85, 1.25), .046)
    v.add(v.rodx(0, -2.55, r, -1.55, 1.55, .28))
    v.add(v.box((-1.45, 1.45), (-1.15, 1.15), (-1.2, 1.1), .12), .25)
    v.cut(v.box((-1.18, 1.18), (-.92, .92), (-.05, 9), .05), .04)
    for s in (1, -1):
        for y, z in B.RING(8, 1.0, 22.5):
            v.cut(v.capsule((s * 1.55, y * .9, -2.55 + z * .9), (s * 1.55, y * 1.75, -2.55 + z * 1.75), .15), .05)
        v.add(v.rodx(0, -2.55, .55, *sorted((s * 1.4, s * 1.70)), .07), .04)
    A = np.radians(np.linspace(-72, 72, 40))
    q = np.arctan2(v.Y, -(v.Z + 2.55))
    v.cut(v.meet(np.broadcast_to(np.minimum(np.hypot(v.Y, v.Z + 2.55) - 1.95, (1.22 - np.abs(q)) * 2.5), v.F.shape), np.broadcast_to(.42 - np.abs(v.X - .0), v.F.shape), .05), .03)
    return v.mesh()


def firestorm(which):
    """Firestorm: a burner under the barrel. Bottle, nozzle, a pilot light that never goes out."""
    if which == 'bottle':
        return turned([(-3.9, 0), (-3.9, .50), (-3.75, .78), (-3.4, .86), (-.6, .86), (-.25, .72), (0, .4), (.1, .3), (.1, 0)], at=(0, 0, -1.75), n=48)
    if which == 'flame':
        P = C3((5.25, 0, -2.42), (5.55, 0, -2.38), (5.95, 0, -2.22))
        return tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.05, .13, .004]), 14)
    v = Clay((-4.1, 5.6), (-1.25, 1.35), (-3.0, .06), .036)
    v.add(v.box((-2.9, 2.4), (-.55, .55), (-.6, 0), .07))
    for x in (-3.0, -1.1):
        v.add(v.rodx(0, -1.75, 1.02, x - .20, x + .20, .06), .04)
    v.add(v.box((-.15, 1.9), (-.80, .80), (-2.55, -.45), .14), .06)
    v.add(v.rodx(0, -1.6, .46, 1.6, 4.4, .06), .06)
    v.add(v.rodx(0, -1.6, lambda x: np.interp(x, [4.2, 5.3], [.58, .82]), 4.2, 5.3, .06), .04)
    v.cut(v.rodx(0, -1.6, .32, 2.2, 9), .04)
    v.cut(v.rodx(0, -1.6, lambda x: np.interp(x, [4.2, 5.4], [.34, .66]), 4.3, 9), .03)
    for i in range(6):
        v.cut(v.capsule((2.2 + i * .33, .5, -1.18), (2.2 + i * .33, -.5, -1.18), .09), .02)
    v.add(v.worm(C3((1.8, 0, -2.45), (3.0, 0, -2.62), (4.6, 0, -2.46), (5.2, 0, -2.42)), .10), .03)
    v.add(v.worm(C3((-.05, -.55, -1.2), (-.45, -.98, -.9), (.2, -1.08, -1.3), (.55, -.75, -1.75)), .10), .03)
    return v.mesh()


def nano(which):
    """Nano: a white block on the stock that makes ammunition out of nothing you will miss."""
    if which == 'tape':
        out = []
        for i in range(4):
            out += [at(q, (-1.15 - i * .95, .55, 1.42), (0, 0, -90)) for q in B.cartridge(case=.30, neck=.30, bullet=.24, long=1.0, tip=.5, rim=.33)]
        return join(out)
    v = Vol((-5.3, .1), (-1.25, 1.35), (-1.9, 1.9), .038)
    v.add(v.plate([(0, -1.2), (0, 1.2), (-.9, 1.62), (-4.4, 1.62), (-5.1, .95), (-5.1, -1.25), (-4.4, -1.72), (-1.3, -1.72)], 1.0, .20))
    v.cut(v.box((-4.35, -.75), (-.86, .86), (1.12, 9), .08), .04)
    for i in range(5):
        v.cut(v.box((-9, -4.98), (-.8, .8), (-1.1 + i * .42, -.92 + i * .42), .03), .03)
    v.cut(v.plate([(-3.6, -.95), (-1.2, -.95)], .16, 0, width=.40, y=-1.0), .04)
    for x in (-.55, -4.6):
        v.add(v.rody(x, -.1, .16, -1.08, 1.08, .04), .02)
    return v.mesh()


def charm_duck(which):
    if which == 'chain':
        return join([B.chain([(0, 0, .05), (0, 0, -1.35)], .40, .055), at(B.ring(.20, .055), (0, 0, -1.42))])
    f = dict(body=duck, head=duck_head, orange=duck_orange, eyes=duck_eyes)[which]
    return at(f(), (.04, 0, -1.93), (0, 0, 180), scale=.72)


P = lambda f, *a: (lambda: f(*a))
ATTACH = dict(
    power=dict(tag='Power Mod Barrel [P]', place='muzzle', size=3, does=dict(hurt=1.3, long=6.4, kick=1.1), parts=[('body', power, 'receiver_black', 0)] + _pack('power', (.22, 1.80, 0))),
    sniper=dict(tag='Sniper Mod Scope [S]', place='top', size=2, does=dict(sight=(-5.0, 0, 2.15), spread=.4), parts=[('body', sniper, 'receiver_black', 0)] + _pack('sniper', (0, 1.62, 2.15), scale=.44, rare=True)),
    bulk=dict(tag='Bulk Mod Drum [B]', place='magazine', size=2, does=dict(more=30), parts=[('drum', P(bulk, 'drum'), 'receiver_black', 0), ('rounds', P(bulk, 'rounds'), 'menu_bronze', 0)] + _pack('bulk', (0, 1.42, .28), scale=.52)),
    technical=dict(tag='Technical Mod Rail [T]', place='side', size=1, does=dict(laser=1, spread=.85), parts=[]),
    firestorm=dict(tag='Firestorm Mod Burner [F]', place='under', size=2, does=dict(fires='RLNapalmMissile', ammo='RocketAmmo', use=1, wait=35), parts=[('body', P(firestorm, 'body'), 'receiver_black', 0), ('bottle', P(firestorm, 'bottle'), 'fallout_drum', 0), ('flame', P(firestorm, 'flame'), 'lamp_firestorm', 0)] + _pack('firestorm', (.88, 1.10, -1.52), scale=.55, rare=True)),
    nano=dict(tag='Nano Mod Assembler [N]', place='stock', size=2, does=dict(more=6, kick=.85), parts=[('body', P(nano, 'body'), 'nanomachic', 0), ('tape', P(nano, 'tape'), 'menu_bronze', 0)] + _pack('nano', (-2.4, 1.22, -.42), scale=.60, rare=True)),
    duck=dict(tag='The Duck', place='charm', size=1, does=dict(), parts=[('chain', P(charm_duck, 'chain'), 'receiver_black', 0), ('body', P(charm_duck, 'body'), 'duck_grey', 0), ('head', P(charm_duck, 'head'), 'duck_green', 0), ('orange', P(charm_duck, 'orange'), 'duck_bill', 0), ('eyes', P(charm_duck, 'eyes'), 'nanomachic', 0)]))


def technical(which):
    """Technical: a yellow pack on a pivot, a laser, and three buttons only a technician presses."""
    if which == 'eye':
        return turned([(2.72, 0), (2.72, .20), (2.80, .20), (2.86, .1), (2.88, 0)], at=(0, 1.02, .52), n=30)
    v = Clay((-2.7, 3.0), (-.05, 1.75), (-1.35, 1.25), .032)
    v.add(v.box((-2.4, 2.4), (0, .42), (-.95, .95), .08))
    v.add(v.box((-2.0, 1.6), (.3, 1.20), (-1.15, .15), .10), .05)
    v.add(v.rodx(1.02, .52, .46, -1.9, 2.75, .06), .05)
    v.cut(v.rodx(1.02, .52, .30, 2.45, 9), .03)
    for i in range(5):
        v.cut(B._tube(v, .36, 9, -1.55 + i * .30, -1.42 + i * .30, 0, 1.02, .52), .02)
    for i in range(3):
        v.add(v.rody(.55 + i * .36, -.85, .11, 1.0, 1.32, .03), .02)
    v.add(v.worm(C3((-1.95, 1.02, .52), (-2.45, 1.0, .35), (-2.35, .95, -.35), (-1.9, .9, -.6)), .11), .03)
    return v.mesh()


ATTACH['technical']['parts'] = [('body', P(technical, 'body'), 'receiver_black', 0), ('eye', P(technical, 'eye'), 'lamp_power', 0)] + _pack('technical', (-.95, 1.40, -.42), scale=.50)
