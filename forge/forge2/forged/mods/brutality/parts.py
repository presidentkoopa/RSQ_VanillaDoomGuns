"""Project Brutality's own fittings, sculpted, and what it would hang on a gun beside the nine it has already. In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.brutality import parts as P
    P.latch()  P.rotary()  ...        each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)

Its silencer, lightning prongs, 40 mm launcher, lamp, side scope, laser finder, long magazine, recoil pad and dog tags are made: examples/uac_parts.py. They are not made again here.
Everything in ATTACH stands on its own (0, 0, 0) as forge2/mounts.py says: x ahead, y left, z up."""
import math

import numpy as np
from scipy import ndimage as nd

from ...kit.bin import at, tube
from ...kit.ornament import Board
from ...kit.solids import join, spline
from ..knack import ball, bush
from ..mud import Mud
from ..relief import relief

C3 = lambda *P: spline(np.asarray(P, float), 7)
LIN = np.linspace
mir = lambda P: np.asarray(P, float) * (-1, 1, 1)


def letters(s, cap=.6, thick=.05, track=.06, kind='plain', vox=.018):
    """Words standing up off a face: turn and place them with at()."""
    w = cap * (len(s) + 1) * .62
    b = Board((-w, w), (-cap, cap), 90)
    b.words(s, (0, 0), cap, into='raised', kind=kind, track=track)
    v = Mud((-w, w), (-thick, thick), (-cap * .8, cap * .8), vox)
    i, k = np.clip(((v.x - b.x0) * b.k).astype(int), 0, b.w - 1), np.clip(((v.z - b.z0) * b.k).astype(int), 0, b.h - 1)
    m = b.raised > .5
    d = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) / b.k
    v.add(v.meet(np.broadcast_to(d[np.ix_(k, i)].T[:, None, :].astype(np.float32), v.F.shape), np.broadcast_to(np.float32(thick) - np.abs(v.Y), v.F.shape), .012))
    return v.mesh()


def spikes(rows, m=10):
    """[(line of points, radius at its foot)]: fangs, claws, thorns."""
    return join([tube(C3(*P), np.interp(LIN(0, 1, (len(P) - 1) * 7 + 1), [0, .35, .8, 1], [r, r * .92, r * .42, r * .06]), m) for P, r in rows])


# ================================================================ out of hell
def latch(vox=.030):
    """The demon the quad-barrel is shut by: brows in a V, horns that go out and come round under. Its fangs and eyes are latch_fangs, latch_eyes."""
    v = Mud((-2.45, 2.45), (-1.45, .95), (-2.15, 2.25), vox)
    w = v.worms
    v.add(v.egg((0, .10, .45), (1.02, .78, 1.0)))
    v.add(v.egg((0, -.12, -.70), (.80, .74, .82)), .28)
    v.add(v.worm([(0, -.55, 1.15), (0, -.35, 1.75), (0, .05, 2.05)], [.26, .20, .10]), .16)                    # the comb the sight sits on
    v.add(w(C3((.03, -.82, .22), (.42, -.86, .52), (.98, -.42, .98)), LIN(.24, .13, 15)), .08)                   # brows
    v.add(v.egg((0, -.88, -.10), (.30, .34, .30)), .12)
    v.add(v.eggs((.24, -.92, -.18), (.17, .20, .15)), .06)
    v.cut(v.eggs((.16, -1.14, -.22), (.075, .16, .065), turn=20), .03)
    v.cut(v.eggs((.44, -.88, .17), (.25, .28, .115), turn=28), .04)
    v.add(w(C3((.62, -.62, .02), (.98, -.34, -.45), (.84, -.40, -1.12), (.34, -.62, -1.60)), LIN(.15, .19, 22)), .14)   # cheeks run down into the chin
    v.cut(v.egg((0, -.86, -.86), (.50, .56, .44)), .05)
    for k in range(3):
        v.cut(w(C3((.10, -.94 + .06 * k, .56 + .20 * k), (.30, -.86 + .08 * k, .74 + .22 * k), (.52, -.66 + .08 * k, 1.0 + .22 * k)), .032), .02)
    H = C3((.62, .05, 1.05), (1.35, .12, 1.52), (2.02, .02, 1.05), (2.05, -.18, .12), (1.62, -.42, -.42), (1.30, -.62, -.10))
    R = np.interp(LIN(0, 1, len(H)), [0, .25, .7, 1], [.44, .40, .24, .03])
    v.add(w(H, R), .12)
    T = np.gradient(H, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    for i in range(6, len(H) - 5, 3):                                                                            # rings cut round each horn
        t = LIN(0, 2 * math.pi, 13)
        a = np.cross(T[i], (0, 1, 0))
        a /= np.linalg.norm(a)
        c = np.cross(T[i], a)
        v.cut(w(H[i] + R[i] * 1.02 * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * c), .030), .02)
    return v.mesh()


def latch_fangs():
    out = []
    for s in (1, -1):
        out += [([(s * .36, -.98, -.52), (s * .40, -1.14, -.80), (s * .35, -1.10, -1.12)], .105), ([(s * .15, -1.06, -.50), (s * .15, -1.13, -.62), (s * .14, -1.10, -.74)], .075),
                ([(s * .30, -.92, -1.30), (s * .33, -1.06, -1.10), (s * .27, -1.04, -.88)], .085), ([(s * .11, -.98, -1.34), (s * .11, -1.06, -1.22), (s * .11, -1.04, -1.10)], .065)]
    return spikes(out)


latch_eyes = lambda: join([ball((s * .43, -.64, .17), .135, 14) for s in (1, -1)])


def _ribs():
    out = []
    for k in range(7):
        x = -.62 + .62 * k
        q = 1 - .045 * k
        out.append(([(x + .62, .30, 1.18 * q), (x + .42, -.42, .98 * q), (x + .10, -.80, .30), (x - .26, -.70, -.48), (x - .62, -.12, -1.12 * q)], .175 - .008 * k))
    return out


def rib_eye():
    """The Unmaker's side: an iron ring about its eye, ribs swept back off a spine, claws behind. Meat, eye and wires: rib_meat, rib_lens, rib_wire."""
    out = [bush([(.35, .72), (-.35, .66), (-.62, .74), (-.70, .92), (-.55, 1.12), (-.30, 1.22), (.35, 1.22)], 'y', (-2.05, 0, 0))]
    for k in range(10):
        a = 2 * math.pi * k / 10 + .3
        out.append(ball((-2.05 + 1.14 * math.cos(a), -.52, 1.14 * math.sin(a)), .10, 8))
    for P, r in _ribs():
        P = C3(*P)
        out.append(tube(P, r * (1 + .10 * np.cos(LIN(0, 1, len(P)) * 60)) * np.interp(LIN(0, 1, len(P)), [0, .15, .8, 1], [1.25, 1.0, .72, .10]), 12))
    for z, y in ((1.22, .30), (-1.12, .05)):
        P = C3((-2.3, y, z * 1.02), (-.6, y, z), (1.4, y, z * .93), (3.7, y, z * .74))
        n = len(P)
        out.append(tube(P, .17 + .05 * np.cos(LIN(0, 1, n) * 95), 12))
    for a0, L in ((128, 1.5), (152, 1.9), (178, 2.1), (204, 1.9), (228, 1.5)):                                      # behind the ring
        a = math.radians(a0)
        o = np.array([-2.05 + 1.05 * math.cos(a), .0, 1.05 * math.sin(a)])
        d = np.array([math.cos(a), 0, math.sin(a)])
        out.append(spikes([([o, o + d * L * .5 + (0, -.18, .14), o + d * L * .9 + (.10, -.55, -.10)], .17)]))
    return join(out)


def rib_meat(vox=.036):
    v = Mud((-2.0, 3.9), (-.95, .95), (-1.35, 1.35), vox)
    v.add(v.worm(C3((-1.7, .12, 0), (.2, .10, .04), (2.0, .08, 0), (3.4, .05, 0)), np.interp(LIN(0, 1, 22), [0, .3, 1], [.70, .80, .46])))
    rng = np.random.default_rng(4)
    for k in range(13):
        a0, tw = rng.uniform(0, 6.28), rng.uniform(-1.5, 1.5)
        t = LIN(0, 1, 9)
        r = np.interp(t, [0, .3, 1], [.66, .78, .44])
        v.add(v.worm(np.c_[-1.7 + 5.1 * t, .10 - r * np.cos(a0 + tw * t), r * np.sin(a0 + tw * t)], rng.uniform(.14, .24)), .05)
    return v.mesh()


rib_lens = lambda: ball((-2.05, -.18, 0), .64, 24)


def rib_wire():
    out = []
    for k, (z, h) in enumerate(((.95, .5), (.62, .85), (-.72, .7), (-1.0, .4))):
        out.append(tube(C3((-1.35 + .1 * k, -.62, z), (-.9 + .3 * k, -1.02 - .1 * h, z * .9), (-.1 + .45 * k, -.95, z * .35 + .2)), .055, 8))
    return join(out)


def skull_key(vox=.026):
    """A key a skull was cast on, its own neck for a shank."""
    v = Mud((-1.25, 1.55), (-1.15, 1.05), (-3.75, 2.35), vox)
    v.add(v.egg((0, .10, 1.32), (.88, .90, .92)))
    v.add(v.egg((0, -.40, .55), (.56, .46, .50)), .22)
    v.add(v.eggs((.56, -.50, .72), (.24, .28, .18), turn=-15), .10)                                              # cheekbones
    v.add(v.worms(C3((.05, -.80, 1.22), (.34, -.82, 1.36), (.68, -.52, 1.28)), .13), .08)
    v.cut(v.eggs((.34, -.80, 1.02), (.23, .34, .20), turn=-12), .04)
    v.cut(v.hull([(-.13, -1.2, .56), (.13, -1.2, .56), (0, -1.2, .86), (-.13, -.55, .56), (.13, -.55, .56), (0, -.55, .86)]), .03)
    v.add(v.worms([(.10, -.74, .24), (.30, -.66, .26), (.42, -.50, .30)], .13), .05)
    for x in (-.30, -.15, 0, .15, .30):
        v.cut(v.worm([(x + (.0 if x else 0), -1.05, .34), (x, -1.0, .06)], .028), .02)
    v.cut(v.worms(C3((.60, -.10, 1.75), (.40, -.55, 1.95), (.22, -.62, 1.70), (.30, -.70, 1.50)), .022), .015)                 # a crack
    for k in range(11):                                                                                           # the neck
        z = -.02 - .30 * k
        s = 1 - .02 * k
        v.add(v.lathe([(z - .17, .15), (z - .10, .27 * s), (z + .08, .27 * s), (z + .15, .15)]), .03)
        v.add(v.worms([(.18, .02, z), (.40 * s, .10, z - .08)], [.10, .05]), .04)
        v.add(v.worm([(0, .15, z), (0, .42 * s, z - .10)], [.10, .05]), .04)
    for z, L in ((-2.35, 1.05), (-3.05, 1.25)):
        v.add(v.box((.10, L), (-.12, .12), (z - .14, z + .14), .03), .04)
        v.add(v.box((L - .34, L), (-.12, .12), (z - .34, z + .34), .03), .03)
        v.cut(v.box((L - .22, L - .10), (-1, 1), (z - .10, z + .10)))
    v.add(v.box((-.46, -.05), (-.10, .10), (-2.5, -2.24), .03), .04)
    return v.mesh()


skull_key_fangs = lambda: spikes([([(s * x, -.80 + .3 * x, .12), (s * x, -.92 + .3 * x, -.06), (s * x * .96, -.86 + .3 * x, -.06 - L)], r) for s in (1, -1) for x, L, r in ((.22, .34, .075), (.08, .10, .055), (.36, .16, .06))])
skull_key_eyes = lambda: join([ball((s * .34, -.56, 1.02), .15, 12) for s in (1, -1)])


def skull_cannon(r=.60, vox=.036):
    """The Mancubus's arm: horn wound round itself, and a skull at the end that the shot comes out of. The bore goes right through."""
    v = Mud((-2.1, 2.1), (-3.0, 3.3), (-2.15, 2.25), vox)
    v.add(v.lathe([(-1.3, r + .32), (-.4, 1.22), (2.4, 1.32), (3.0, 1.18), (3.2, 1.0)], axis='y'))
    for k in range(7):                                                                                             # the winding, a little uneven
        y = -.10 + .46 * k
        t = LIN(0, 2 * math.pi, 25)
        q = 1.26 + .06 * math.sin(k * 2.1)
        v.add(v.worm(np.c_[q * np.cos(t), y + .20 * np.sin(t + k), q * np.sin(t)], .23), .07)
    v.add(v.egg((0, -.90, .62), (1.32, 1.20, 1.15)), .20)
    v.add(v.eggs((.88, -1.60, .22), (.38, .44, .28), turn=-15), .14)
    v.add(v.worms(C3((.10, -1.92, .98), (.55, -1.98, 1.20), (1.10, -1.42, 1.05)), .20), .10)
    v.add(v.worm(C3((-.92, -1.50, -.18), (-.55, -2.10, -.10), (0, -2.26, -.05), (.55, -2.10, -.10), (.92, -1.50, -.18)), .23), .14)     # upper jaw, over the bore
    v.add(v.worms(C3((1.20, -.60, -.10), (1.16, -1.10, -1.02), (.70, -1.95, -1.30), (.03, -2.20, -1.32)), LIN(.30, .24, 22)), .10)
    v.cut(v.eggs((.52, -1.98, .66), (.34, .58, .29), turn=-14), .06)
    v.cut(v.hull([(-.17, -2.9, .20), (.17, -2.9, .20), (0, -2.9, .58), (-.17, -1.7, .20), (.17, -1.7, .20), (0, -1.7, .58)]), .04)
    for s in (1, -1):
        v.add(v.worm(C3((s * 1.05, -.35, 1.30), (s * 1.62, -.10, 1.72), (s * 1.86, -.45, 2.12)), LIN(.27, .03, 15)), .10)                  # horns
        v.add(v.worm(C3((s * 1.20, 1.0, .9), (s * 1.62, 1.1, 1.22), (s * 1.75, .72, 1.52)), LIN(.18, .03, 15)), .06)
    on = lambda a, e: (1.32 * math.cos(e) * math.sin(a), -.90 - 1.20 * math.cos(e) * math.cos(a), .62 + 1.15 * math.sin(e))       # a point on the brow
    rng = np.random.default_rng(6)
    for a0, e0, a1, e1, w in ((-.15, .55, .25, 1.45, .055), (.25, 1.45, 2.4, .9, .05), (.55, .75, 1.25, .95, .04), (-1.0, .55, -1.5, 1.2, .045), (-.45, .95, -.9, .75, .035)):      # it has been hit, and grown over
        P = [on(a, e) + rng.normal(0, .035, 3) for a, e in zip(LIN(a0, a1, 13), LIN(e0, e1, 13))]
        v.cut(v.worm(np.array(P), LIN(w, w * .4, 13)), .03)
    for k in range(26):
        q, y = rng.uniform(-.4, math.pi + .4), rng.uniform(.0, 3.0)
        v.cut(v.egg((1.52 * math.cos(q), y, 1.52 * math.sin(q)), rng.uniform(.05, .13, 3)), .04)                                        # pits in the windings
    v.cut(v.worm([(0, -4, -.68), (0, -1.0, -.42)], r * .98), .05)
    v.cut(v.worm([(0, -1.0, -.42), (0, .2, 0)], r), .04)
    v.cut(v.rody(0, 0, r, -.1, 5), .05)
    return v.mesh()


def skull_cannon_teeth():
    out = []
    for x, y in ((.13, -2.42), (.38, -2.34), (.62, -2.12), (.80, -1.86)):
        for s in (1, -1):
            out.append(([(s * x, y + .12, -.14), (s * x, y, -.34), (s * x, y + .06, -.52 - (.16 if x == .62 else 0))], .115))
            out.append(([(s * x, y + .16, -1.24), (s * x, y + .04, -1.04), (s * x, y + .08, -.88)], .10))
    return spikes(out)


# ================================================================ out of the armoury
def rotary(vox=.036):
    """The R51's end: six barrels round a shaft, two clamps, a can over their muzzles. Six holes, open from end to end."""
    v = Mud((-2.0, 2.0), (-3.4, 3.4), (-2.0, 2.0), vox)
    six = [(1.02 * math.cos(math.pi * k / 3), 1.02 * math.sin(math.pi * k / 3)) for k in range(6)]
    v.add(v.rody(0, 0, .42, -2.6, 3.3, .05))
    for x, z in six:
        v.add(v.rody(x, z, .40, -3.0, 3.3, .04))
    for y0, y1, r in ((2.35, 2.75, 1.60), (.10, .55, 1.62), (-3.2, -1.95, 1.72)):
        v.add(v.rody(0, 0, r, y0, y1, .10), .03)
    v.cut(v.meet(v.rody(0, 0, 9, -2.42, -2.28), np.broadcast_to(np.hypot(v.X, v.Z) - np.float32(1.62), v.F.shape)), .03)
    for k in range(6):                                                                                              # bitten out between the barrels
        a = math.pi * (k + .5) / 3
        for y0, y1, q in ((2.2, 2.9, 1.86), (0, .65, 1.88), (-3.3, -1.8, 1.98)):
            v.cut(v.rody(q * math.cos(a), q * math.sin(a), .42, y0, y1), .05)
        for y in (2.55, .32):
            v.add(v.near((-3, -3, -3), (3, 3, 3), lambda u: u.capsule((1.45 * math.cos(math.pi * k / 3), y, 1.45 * math.sin(math.pi * k / 3)), (1.70 * math.cos(math.pi * k / 3), y, 1.70 * math.sin(math.pi * k / 3)), .13)), .02)
    for x, z in six:
        v.cut(v.rody(x, z, .27, -9, 9), .03)
        v.cut(v.lathe([(-3.5, .40), (-3.0, .27), (-2.9, .0)], (x, z), 'y'))
    v.cut(v.rody(0, 0, .20, -9, -2.2), .04)
    return v.mesh()


def quad(vox=.032):
    """Four barrels in a square, a rib down the middle. All four are open right through; the beads on the rib are quad_beads."""
    v = Mud((-1.7, 1.7), (-3.2, 3.2), (-1.6, 2.0), vox)
    q = [(x, z) for x in (-.68, .68) for z in (-.66, .66)]
    for x, z in q:
        v.add(v.rody(x, z, .64, -3.0, 3.1, .05), .03)
    v.add(v.box((-.72, .72), (-2.9, 3.1), (-.72, .72), .05), .06)
    v.add(v.box((-.22, .22), (-3.0, 3.1), (.9, 1.52), .05), .10)
    for y0, y1, g in ((1.9, 2.5, .20), (-2.75, -2.35, .13)):
        for x, z in q:
            v.add(v.rody(x, z, .64 + g, y0, y1, .07), .02)
        v.add(v.box((-.70 - .2, .70 + .2), (y0, y1), (-1.3 - g, 1.3 + g), .07), .02)
        v.add(v.box((-1.32 - g, 1.32 + g), (y0, y1), (-.72, .72), .07), .02)
    for y in LIN(-1.8, 1.4, 5):
        v.cut(v.box((-2, 2), (y - .22, y + .22), (1.12, 1.30)), .03)                                                 # the rib is on legs
    for s in (1, -1):
        v.cut(v.capsule((s * 1.66, -1.9, 0), (s * 1.66, 1.4, 0), .30), .05)
    for x, z in q:
        v.cut(v.rody(x, z, .47, -9, 9), .04)
    return v.mesh()


quad_beads = lambda: join([ball((0, y, 1.55), .13, 12) for y in (-2.75, -1.35, -.2, .95, 2.1)])


def green_jaws(vox=.040):
    """The BFG from above: slats laid over like ribs, five a side, shut on a green tube. The tube and its caps: jaws_core."""
    v = Mud((-3.1, 3.1), (-1.75, 1.75), (-1.15, 1.95), vox)
    v.add(v.box((-2.8, 2.8), (-1.25, 1.25), (-.95, -.45), .12))
    for x0, x1 in ((-2.95, -2.45), (2.45, 2.95)):
        v.add(v.rodx(0, .30, 1.38, x0, x1, .12), .05)
        v.cut(v.rodx(0, .30, .78, x0 - .1, x1 + .1), .06)
    for k in range(6):
        x = -1.95 + .74 * k
        for s in (1, -1):
            t = np.radians(LIN(-62, 72, 12))
            P = np.c_[x + .42 * LIN(0, 1, 12) ** 1.4, s * (1.22 * np.cos(t)), .30 + 1.30 * np.sin(t)]
            v.add(v.worm(P, np.interp(LIN(0, 1, 12), [0, .3, .85, 1], [.20, .24, .17, .08])), .04)
    for s in (1, -1):
        v.add(v.worm([(-2.6, s * 1.22, -.55), (2.6, s * 1.22, -.55)], .24), .06)
        v.cut(v.box((-2.2, 2.2), (s * 1.42 - .10, s * 1.42 + .10), (-.62, -.50)), .02)
    return v.mesh()


jaws_core = lambda: bush([(-2.7, .02), (-2.7, .55), (-2.5, .72), (2.5, .72), (2.7, .55), (2.7, .02)], 'x', (0, 0, .30))


def cell_pack(vox=.034):
    """A big cell: four pegs to a side standing out of it, a window with its charge in it, feet. Pegs and lights: cell_pegs, cell_bars."""
    v = Mud((-2.1, 2.1), (-1.15, 1.05), (-2.0, 1.6), vox)
    v.add(v.plate([(-1.75, -1.6), (1.75, -1.6), (1.75, .75), (1.35, 1.25), (-1.35, 1.25), (-1.75, .75)], .85, .10))
    v.cut(v.box((-1.36, 1.36), (-2, -.68), (-.35, .62), .04), .05)
    v.add(v.box((-1.02, 1.02), (-.98, 0), (-1.32, -.62), .06), .02)
    for s in (1, -1):
        v.add(v.box((s * 1.70 - .32, s * 1.70 + .32), (-1.02, .95), (-1.85, -.85), .12), .04)
        v.cut(v.box((s * 2.02 - .20, s * 2.02 + .20), (-.5, .5), (-1.5, -1.2)), .03)
        for z in LIN(-.45, .55, 5):
            v.cut(v.box((s * 1.85 - .18, s * 1.85 + .18), (-.60, .60), (z - .055, z + .055)), .02)
    v.cut(v.rody(-.62, -.97, .20, -2, -.90), .03)
    for k in range(3):
        for z in (-.84, -1.10):
            v.cut(v.box((-.18 + .36 * k, .04 + .36 * k), (-2, -.91), (z - .07, z + .07)), .02)
    for x in LIN(-1.05, 1.05, 4):
        v.cut(v.lathe([(.9, .24), (2, .24)], (x, -.30)), .03), v.cut(v.lathe([(.9, .24), (2, .24)], (x, .38)), .03)
    return v.mesh()


def cell_pegs():
    out = []
    for x in LIN(-1.05, 1.05, 4):
        for y, h in ((-.30, 0), (.38, .06)):
            out.append(bush([(.9, .01), (.9, .20), (1.44 + h, .20), (1.46 + h, .25), (1.62 + h, .25), (1.68 + h, .19), (1.68 + h, .01)], 'z', (x, y, 0), 28))
    return join(out)


def cell_bars(vox=.03):
    v = Mud((-1.4, 1.4), (-.75, -.45), (-.4, .7), vox)
    for x in LIN(-1.18, 1.18, 10):
        v.add(v.box((x - .075, x + .075), (-.70, -.55), (-.22, .50), .03))
    return v.mesh()


def _hose_path():
    return spline(np.array([(-2.6, 0, -.9), (-1.7, 0, -.88), (-.75, -.35, -.25), (.0, -.75, .55), (.95, -.42, .95), (1.75, 0, .62), (2.55, 0, .58)]), 40)


def hose():
    """Ribbed hose, as down the railgun's and the demon rifle's side, bent where it goes round a corner. hose_ends screw into the gun."""
    P = _hose_path()
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return tube(P, .38 + .10 * np.clip(np.sin(L * 2 * math.pi / .30) * 1.6, -1, 1), 28)


hose_ends = lambda: join([bush([(-.55, .30), (-.55, .62), (-.38, .66), (-.20, .66), (-.16, .58), (.12, .58), (.16, .66), (.34, .66), (.40, .56), (.40, .40)], 'x', (x, 0, z), 40) for x, z in ((-2.6, -.9), (2.5, .58))])


def bottle(vox=.036):
    """The gas bottle slung under the nailgun: dented, two straps, a valve with a wheel to it. Straps and valve: bottle_iron, warning: bottle_sign."""
    v = Mud((-2.7, 2.5), (-1.25, 1.25), (-1.25, 1.25), vox)
    v.add(v.lathe([(-2.45, .25), (-2.36, .70), (-2.10, .98), (-1.75, 1.10), (1.35, 1.10), (1.78, .96), (2.02, .62), (2.10, .42), (2.38, .40), (2.42, .30)], axis='x'))
    v.cut(v.egg((.95, -1.28, .52), (.44, .32, .36)), .12)
    v.cut(v.egg((-1.75, -1.1, -.75), (.40, .30, .34)), .12)
    return v.mesh()


def bottle_iron(vox=.034):
    v = Mud((-1.7, 3.7), (-1.55, 1.55), (-1.45, 1.75), vox)
    for x in (-1.05, .85):
        v.add(v.meet(v.rodx(0, 0, 1.25, x - .24, x + .24, .05), np.broadcast_to(np.hypot(v.Y, v.Z) - np.float32(1.08), v.F.shape)))
        v.add(v.box((x - .24, x + .24), (-.32, .32), (1.10, 1.58), .06), .04)
        v.cut(v.box((x - .5, x + .5), (-.06, .06), (1.0, 2)))
        v.add(v.rody(x, 1.38, .13, -.52, .52, .03), .02)
    v.add(v.rodx(0, 0, .50, 2.32, 2.62, .05)), v.add(v.rodx(0, 0, .33, 2.5, 3.35, .04), .04)
    v.add(v.capsule((2.95, 0, 0), (2.95, 0, .72), .17), .05)
    v.add(v.hoop((2.95, 0, .80), .42, .10, 'z'))
    for a in (0, 60, 120):
        c, s = .40 * math.cos(math.radians(a)), .40 * math.sin(math.radians(a))
        v.add(v.capsule((2.95 - c, -s, .80), (2.95 + c, s, .80), .065), .02)
    v.cut(v.rodx(0, 0, .17, 2.9, 9), .03)
    return v.mesh()


def bottle_sign():
    b = Board((-.6, .6), (-.6, .6), 90)
    tri = [(-.50, -.42), (.50, -.42), (0, .46)]
    b.lines(tri, .13, 'raised', closed=True)
    b.lines([(0, .16), (0, -.10)], .12, 'raised'), b.lines([(0, -.26), (0, -.27)], .12, 'raised')
    p = relief(b, np.array([(-.60, -.50), (.60, -.50), (.60, -.44), (.04, .56), (-.04, .56), (-.60, -.44)]), .03, .05, full=.05, vox=.018)
    return at(p, (-.10, -1.10, 0))


def key_card(vox=.028):
    """A keycard's frame, stepped on one side as they are cut. In it: card_board, card_gold, card_steel, card_ball."""
    v = Mud((-1.6, 1.9), (-.35, .35), (-2.2, 2.3), vox)
    out = [(-1.35, -1.65), (1.45, -1.65), (1.45, .30), (.88, .72), (.88, 1.62), (.62, 2.02), (-1.05, 2.02), (-1.35, 1.62)]
    v.add(v.plate(out, .24, .07))
    inn = [(-1.02, -1.30), (1.12, -1.30), (1.12, .12), (.55, .55), (.55, 1.45), (-1.02, 1.45)]
    v.cut(v.plate(inn, .20, .0, y=-.18), .03)
    v.cut(v.plate([(-.92, 1.55), (.50, 1.55), (.50, 2.2), (-.92, 2.2)], .20, 0, y=-.18), .03)
    v.add(v.meet(v.rody(-.36, -.62, .52, -.30, .1, .05), np.broadcast_to(np.hypot(v.X + np.float32(.36), v.Z + np.float32(.62)) - np.float32(.32), v.F.shape), .03), .03)
    for a, b in (((-.9, -.62), (-1.1, -.62)), ((-.36, -1.12), (-.36, -1.35))):
        v.add(v.plate([a, b], .26, .04, width=.26), .02)
    v.add(v.box((1.18, 1.36), (-.14, .14), (.62, 1.72), .04))
    return v.mesh()


def card_board_(vox=.03):
    v = Mud((-1.1, 1.2), (-.1, .1), (-1.4, 1.55), vox)
    return v.add(v.plate([(-1.04, -1.32), (1.14, -1.32), (1.14, .13), (.57, .57), (.57, 1.47), (-1.04, 1.47)], .05, 0, y=.03)).mesh()


def card_steel():
    """Its conductors, each turning twice, and the foot with the maker's letters."""
    out = []
    for k in range(6):
        x = -.86 + .235 * k
        d = (.62 if k > 3 else 0) + (.12 * k if k < 4 else 0)
        P = [(x, 1.42), (x, .95 - .12 * k), (x + d * .55, .95 - .12 * k - d * .55 - .02), (x + d * .55, -.05 - .13 * abs(k - 2)), (x + d * .55 + (.30 if k > 2 else -.0), -.05 - .13 * abs(k - 2) - .32), (x + d * .55 + (.30 if k > 2 else 0), -.62 if k < 3 else -1.24)]
        P = np.array([(a, -.03, b) for a, b in P])
        Q = np.vstack([LIN(p, q, 6) for p, q in zip(P, P[1:])])
        out.append(at(tube(Q, .048, 8), (0, 0, 0)))
    v = Mud((-1.75, 1.9), (-.45, .42), (-2.35, -1.45), .028)
    v.add(v.plate([(-1.58, -2.18), (1.68, -2.18), (1.68, -1.40), (1.20, -1.40), (.98, -1.62), (-1.58, -1.62)], .32, .06))
    out.append(v.mesh())
    out.append(at(letters('U A C', .32, .04), (.02, -.33, -1.90)))
    return join(out)


def card_gold():
    v = Mud((-1.0, .6), (-.2, .1), (1.5, 2.1), .026)
    for x in LIN(-.80, .38, 7):
        v.add(v.box((x - .055, x + .055), (-.10, .04), (1.58, 2.0), .02))
    return v.mesh()


card_ball = lambda: ball((-.36, -.10, -.62), .30, 18)


def mine(vox=.032):
    """The proximity mine: two steel halves, each in panels, and between them the tape. Band and lamp: mine_band, mine_lamp."""
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-1.55, 1.75), vox)
    v.add(v.egg((0, 0, 0), (1.55, 1.55, 1.30)))
    v.cut(v.meet(np.broadcast_to(np.float32(.30) - np.abs(v.Z), v.F.shape), np.broadcast_to(np.hypot(v.X, v.Y) - np.float32(1.36), v.F.shape)), .03)
    for k in range(6):
        a = math.pi * k / 3 + .26
        c, s = math.cos(a), math.sin(a)
        for q in (1, -1):
            v.cut(v.worm(np.array([(1.57 * math.cos(t) * c, 1.57 * math.cos(t) * s, q * 1.32 * math.sin(t)) for t in LIN(.30, 1.25, 8)]), .060), .03)
    v.add(v.lathe([(1.05, .52), (1.38, .48), (1.44, .40)]), .04)
    v.cut(v.lathe([(1.30, .24), (1.7, .24)]), .03)
    v.add(v.lathe([(-1.44, .40), (-1.38, .48), (-1.05, .52)]), .04)
    for k in range(3):                                                                                             # legs, folded flat to it
        a = 2 * math.pi * k / 3 + .8
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(.45 * c, .45 * s, -1.30), (1.12 * c, 1.12 * s, -1.06), (1.52 * c, 1.52 * s, -.52)], .11), .02)
    return v.mesh()


mine_band = lambda: bush([(-.29, 1.30), (-.29, 1.50), (-.22, 1.56), (.22, 1.56), (.29, 1.50), (.29, 1.30)], 'z', n=120)
mine_lamp = lambda: join([ball((0, 0, 1.36), .20, 14), ball((.42, -1.16, .78), .11, 10)])


def leech():
    """The grenade that drinks: iron claws shut on a red ball, thorns through them. The ball: leech_ball."""
    out = []
    for k in range(5):
        a = 2 * math.pi * k / 5 - .32
        c, s = math.cos(a), math.sin(a)
        f = lambda t, r=1.42: np.array([r * math.cos(t) * c, r * math.cos(t) * s, r * math.sin(t)])
        P = np.array([f(t) for t in LIN(-1.45, .95, 26)])
        out.append(tube(P, np.interp(LIN(0, 1, 26), [0, .5, .85, 1], [.17, .20, .12, .015]), 12))
        for t, L in ((-.35, .42), (.25, .34)):
            out.append(spikes([([f(t), f(t, 1.42 + L * .6), f(t + .14, 1.42 + L)], .13)], 8))
    out.append(bush([(-1.72, .05), (-1.72, .34), (-1.60, .42), (-1.40, .56), (-1.25, .56), (-1.25, .05)], 'z'))
    for k in range(3):
        a = 2 * math.pi * k / 3
        out.append(tube([(.12 * math.cos(a), .12 * math.sin(a), 1.2), (.10 * math.cos(a), .10 * math.sin(a), 1.75), (.24 * math.cos(a), .24 * math.sin(a), 2.05 - .15 * k)], [.05, .045, .03], 8))
    return join(out)


def leech_ball(vox=.036):
    v = Mud((-1.45, 1.45), (-1.45, 1.45), (-1.45, 1.45), vox)
    v.add(v.egg((0, 0, 0), (1.27, 1.27, 1.27)))
    rng = np.random.default_rng(8)
    for _ in range(9):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        v.add(v.egg(d * 1.05, (.34,) * 3), .22)
    return v.mesh()


def axe(vox=.030):
    """A fire axe's head: the pick behind, the painted cheeks, and the ground edge (axe_edge) that is nobody's colour. The stub of the shaft is axe_haft."""
    v = Mud((-2.6, 2.3), (-.62, .62), (-2.1, 1.9), vox)
    v.add(v.plate([(-.95, -.62), (-.95, .72), (.95, .72), (.95, -.62)], .46, .12))
    out = spline([(.6, .72), (1.2, .82), (1.82, 1.20), (1.82, -.2), (1.75, -1.55), (1.2, -.95), (.6, -.62)], 8)
    v.add(v.plate(out, v.map(lambda x, z: np.interp(x, [.5, 1.9], [.44, .13])), .05), .08)
    v.add(v.worm(C3((-.8, 0, .22), (-1.55, 0, .10), (-2.45, 0, -.42)), LIN(.42, .05, 15)), .12)                       # the pick
    v.cut(v.box((-.46, .46), (-.30, .30), (-3, 3), .10), .04)
    for s in (1, -1):
        v.cut(v.plate([(.78, .30), (1.32, .55), (1.32, -.50), (.78, -.25)], .05, .02, y=s * .40), .03)
    return v.mesh()


def axe_edge(vox=.026):
    v = Mud((1.55, 2.45), (-.3, .3), (-2.0, 1.7), vox)
    P = spline([(1.72, 1.22), (2.05, 1.32), (2.26, .55), (2.30, -.25), (2.20, -1.10), (1.95, -1.80), (1.66, -1.58)], 8).tolist() + [(1.72, -.2)]
    return v.add(v.plate(np.array(P), v.map(lambda x, z: np.interp(x, [1.65, 2.30], [.155, .008])), .01)).mesh()


def axe_haft(vox=.03):
    v = Mud((-.6, .6), (-.45, .45), (-3.4, 1.2), vox)
    v.add(v.box((-.44, .44), (-.28, .28), (-3.3, 1.02), .12))
    v.cut(v.box((-.04, .04), (-1, 1), (.75, 2)))
    return v.mesh()


def saw_nose(vox=.030):
    """The end of the MIXOM's bar, slotted, with holes to lighten it. Its chain is saw_chain."""
    v = Mud((-3.1, 2.0), (-.35, .35), (-1.3, 1.3), vox)
    out = [(-3.0, -.86), (.95, -.86)] + [(.95 + .86 * math.cos(t), .86 * math.sin(t)) for t in LIN(-math.pi / 2, math.pi / 2, 20)] + [(-3.0, .86)]
    v.add(v.plate(out, .13, .03))
    for x, r in ((-2.25, .27), (-1.30, .27), (-.35, .27)):
        v.cut(v.plate([(x - .13, 0), (x + .13, 0)], 1, 0, width=2 * r), .03)
    for k in range(6):
        v.cut(v.rody(.95 + .42 * math.cos(k * math.pi / 3), .42 * math.sin(k * math.pi / 3), .07, -1, 1))
    v.add(v.rody(.95, 0, .20, -.19, .19, .04), .02)
    return v.mesh()


def saw_chain(vox=.030):
    v = Mud((-3.2, 2.6), (-.35, .35), (-1.75, 1.75), vox)
    L = 3.95
    def on(q):
        if q < L:
            return np.array([-3.0 + q, .98]), np.array([1.0, 0])
        a = math.pi / 2 - (q - L) / .98
        if a > -math.pi / 2:
            return np.array([.95 + .98 * math.cos(a), .98 * math.sin(a)]), np.array([math.sin(a), -math.cos(a)])
        return np.array([.95 - (q - L - math.pi * .98), -.98]), np.array([-1.0, 0])
    total = 2 * L + math.pi * .98
    n = 26
    for k in range(n):
        q = total * (k + .5) / n
        (c, t), s = on(q), total / n
        o = np.array([-t[1], t[0]])
        y = .15 * (1 if k % 2 else -1)
        a, b = c - t * s * .42, c + t * s * .42
        v.add(v.plate([a, b], .055, .02, y=y, width=.30))
        v.add(v.plate([a, b], .055, .02, y=-y, width=.30))
        v.add(v.rody(a[0], a[1], .075, -.25, .25, .02)), v.add(v.rody(b[0], b[1], .075, -.25, .25, .02))
        if k % 2 == 0:                                                                                             # cutter: a hooked tooth and the stop in front of it
            P = np.array([a, a + o * .62 - t * .02, c + o * .50, c + o * .22, b, a])
            v.add(v.plate(P, .19, .02), .02)
            v.add(v.plate([c + t * s * .20, c + t * s * .34 + o * .32], .06, .02, width=.14), .02)
    return v.mesh()


def drum(vox=.040):
    """The grenade drum of the M7: teeth all round it to be turned by, six holes. Its painted rims: drum_rims; what is in it: drum_shells."""
    v = Mud((-1.65, 1.65), (-2.2, 2.2), (-2.2, 2.2), vox)
    v.add(v.rodx(0, 0, 1.86, -1.35, 1.35, .12))
    for k in range(28):
        a = 2 * math.pi * k / 28
        v.add(v.capsule((-1.05, 1.90 * math.cos(a), 1.90 * math.sin(a)), (1.05, 1.90 * math.cos(a), 1.90 * math.sin(a)), .115), .02)
    for k in range(6):
        a = math.pi * k / 3 + .3
        v.cut(v.rodx(1.14 * math.cos(a), 1.14 * math.sin(a), .48, -3, 3), .05)
    v.cut(v.rodx(0, 0, .34, -3, 3), .04)
    return v.mesh()


drum_rims = lambda: join([bush([(x - .16, 1.78), (x - .16, 2.02), (x - .08, 2.10), (x + .08, 2.10), (x + .16, 2.02), (x + .16, 1.78)], 'x', n=96) for x in (-1.24, 1.24)])


def drum_shells(tips=True):
    out = []
    for k in range(6):
        if k == 2:
            continue                                                                                               # one has been fired
        a = math.pi * k / 3 + .3
        out.append(bush([(-1.2, .02), (-1.2, .44), (-1.0, .44), (.9, .43), (1.18, .36), (1.42, .22), (1.50, .02)] if tips else [(-1.42, .02), (-1.42, .45), (-1.30, .47), (-1.16, .47), (-1.16, .02)], 'x', (0, 1.14 * math.cos(a), 1.14 * math.sin(a)), 30))
    return join(out)


# ================================================================ what the nine did not have
def kukri(vox=.036):
    """The mod's own knife, under the barrel: it drops toward the point and is widest there. The blade."""
    v = Mud((.6, 18.8), (-.5, .5), (-4.2, .4), vox)
    back = spline([(1.0, -.55), (4.5, -.50), (7.6, -.72), (11.0, -1.55), (14.5, -1.95), (18.4, -1.55)], 14)
    edge = spline([(18.4, -1.55), (16.4, -3.05), (13.4, -3.92), (10.4, -3.62), (7.4, -2.55), (4.4, -1.82), (1.0, -1.75)], 14)
    d = v.side(np.vstack([back, edge]))
    e = v.side(edge, .02) * -1                                                                                    # how far from the edge
    v.add(v.plate(d, np.clip(np.minimum(.010 + e * .135, .17), .010, .17).astype(np.float32), .008))
    P = spline([(2.2, -.88), (5.2, -.86), (8.2, -1.14), (11.6, -2.02)], 10)
    for s in (1, -1):
        v.cut(v.plate(P, .055, .02, y=s * .18, width=.20), .02)                                                    # two hollows along its back
    v.cut(v.rody(2.6, -1.85, .20, -1, 1), .02), v.cut(v.rody(2.98, -1.88, .14, -1, 1), .02)                            # the notch by the guard
    return v.mesh()


def kukri_grip(vox=.036):
    v = Mud((-4.6, 1.8), (-1.1, 1.1), (-2.6, .05), vox)
    v.add(v.box((-4.0, .7), (-.72, .72), (-1.0, 0), .10))
    v.add(v.plate(spline([(-4.3, -.75), (-3.0, -.62), (-1.0, -.72), (.9, -.62), (.9, -1.85), (-1.0, -1.72), (-3.0, -1.98), (-4.3, -2.15)], 6), .52, .22), .08)
    v.add(v.box((.80, 1.22), (-.62, .62), (-2.25, -.35), .08), .04)
    for x in (-3.3, -.1):
        v.add(v.rody(x, -.42, .26, -.86, .86, .05), .02)
        for s in (1, -1):
            v.cut(v.box((x - .05, x + .05), (s * .86 - .08, s * .86 + .08), (-.75, -.1)))
    for x in LIN(-3.6, .3, 7):
        v.cut(v.hoop((x, 0, -1.32), .72, .09, 'x'), .04)
    return v.mesh()


def holo(vox=.034):
    """The heavy rifle's sight: an eight-cornered frame with ribbed knobs, on a hood. The window is empty here: the gun lights it. Letters: holo_mark."""
    v = Mud((-2.4, 2.5), (-2.3, 2.3), (-.05, 4.15), vox)
    v.add(v.box((-2.2, 2.2), (-1.05, 1.05), (0, .75), .10))
    v.add(v.box((-1.9, 2.0), (-1.32, 1.32), (.55, 1.30), .22), .06)
    oct_ = lambda a, r=.0: np.minimum(np.minimum(np.float32(a) - np.abs(v.Y), np.float32(a * .86) - np.abs(v.Z - np.float32(2.60))), (np.float32(a * 1.46) - np.abs(v.Y) - np.abs(v.Z - np.float32(2.60))) * np.float32(.707))
    x = np.minimum(v.X + np.float32(.70), np.float32(1.05) - v.X)
    v.add(v.meet(np.broadcast_to(oct_(1.52), v.F.shape), np.broadcast_to(x, v.F.shape), .10), .05)
    v.cut(np.broadcast_to(oct_(1.20), v.F.shape), .06)
    for s in (1, -1):
        v.add(v.rody(.2, 2.55, .52, min(s * 1.4, s * 2.05), max(s * 1.4, s * 2.05), .08), .03)
        for k in range(12):
            a = 2 * math.pi * k / 12
            v.cut(v.capsule((.2 + .54 * math.cos(a), s * 1.62, 2.55 + .54 * math.sin(a)), (.2 + .54 * math.cos(a), s * 2.3, 2.55 + .54 * math.sin(a)), .075), .02)
        v.add(v.rody(-1.45, .38, .24, min(s * 1.0, s * 1.22), max(s * 1.0, s * 1.22), .04), .02)
        v.add(v.rody(1.45, .38, .24, min(s * 1.0, s * 1.22), max(s * 1.0, s * 1.22), .04), .02)
    v.cut(v.box((-9, 9), (-.62, .62), (-.1, .32), .05), .03)
    return v.mesh()


holo_mark = lambda: join([at(letters('UAC', .46, .035), (.05, 1.33, .95), turn=(0, 0, 180))])
holo_lamp = lambda: ball((-1.98, .72, .98), .12, 12)


_t = lambda f, a: (lambda: at(f(), turn=a))
TILT = (0, 0, -34)
# name: (its solid, its material on the sheet, blood on it 0..1: that is Blood's, so none; this mod's is `gored`)
SHEET = dict(latch=(latch, 'demon_brass', 0), rib_eye=(rib_eye, 'demon_iron', 0), skull_key=(skull_key, 'skullkey_green', 0), skull_cannon=(_t(skull_cannon, (0, 0, -24)), 'arm_ridge', 0), leech=(leech, 'demon_iron', 0), saw_nose=(saw_nose, 'bare_steel', 0),
             rotary=(_t(rotary, (0, 0, -20)), 'bare_steel', 0), quad=(_t(quad, (0, 0, -20)), 'party_black', 0), green_jaws=(_t(green_jaws, (32, 0, 0)), 'party_black', 0), cell_pack=(cell_pack, 'party_black', 0), hose=(hose, 'black_hose', 0), bottle=(bottle, 'gas_maroon', 0),
             key_card=(key_card, 'mercy_red', 0), mine=(mine, 'bare_steel', 0), axe=(axe, 'mercy_red', 0), drum=(_t(drum, (0, 0, -60)), 'party_black', 0))
WITH = dict(latch=[('latch_fangs', latch_fangs, 'fang'), ('latch_eyes', latch_eyes, 'ember_eye')], rib_eye=[('rib_meat', rib_meat, 'unmaker_meat'), ('rib_lens', rib_lens, 'ember_eye'), ('rib_wire', rib_wire, 'hazard')],
            skull_key=[('skull_key_fangs', skull_key_fangs, 'fang'), ('skull_key_eyes', skull_key_eyes, 'tritium')], skull_cannon=[('cannon_teeth', _t(skull_cannon_teeth, (0, 0, -24)), 'fang')], leech=[('leech_ball', leech_ball, 'leech_red')],
            saw_nose=[('saw_chain', saw_chain, 'gored')], quad=[('quad_beads', _t(quad_beads, (0, 0, -20)), 'demon_brass')], green_jaws=[('jaws_core', _t(jaws_core, (32, 0, 0)), 'core_green')],
            cell_pack=[('cell_pegs', cell_pegs, 'demon_brass'), ('cell_bars', cell_bars, 'meter_green')], hose=[('hose_ends', hose_ends, 'bare_steel')], bottle=[('bottle_iron', bottle_iron, 'party_black'), ('bottle_sign', bottle_sign, 'hazard')],
            key_card=[('card_back', card_board_, 'card_board'), ('card_steel', card_steel, 'bare_steel'), ('card_gold', card_gold, 'demon_brass'), ('card_ball', card_ball, 'leech_red')], mine=[('mine_band', mine_band, 'hazard'), ('mine_lamp', mine_lamp, 'arming_red')],
            axe=[('axe_edge', axe_edge, 'gored'), ('axe_haft', axe_haft, 'hazard')], drum=[('drum_rims', _t(drum_rims, (0, 0, -60)), 'hazard'), ('drum_shells', _t(drum_shells, (0, 0, -60)), 'field_green')])

# The nine that are made already are in examples/uac_parts.py (Silencer, Prongs, Launcher, Lamp, Scope, Finder, Longer, Pad, Tags). These are the two they left out: a blade, and a sight that stands on top.
ATTACH = dict(
    kukri=dict(tag='Kukri', place='under', size=2, does=dict(blade=70), parts=[('blade', kukri, 'gored', 0), ('grip', kukri_grip, 'party_black', 0)]),
    holo=dict(tag='Heavy Rifle Sight', place='top', size=2, does=dict(sight=(0, 0, 2.60)), glass=dict(at=(.18, 0, 2.60), half=1.18, tall=1.0, colour=(40, 220, 60)), parts=[('body', holo, 'field_green', 0), ('mark', holo_mark, 'party_black', 0), ('lamp', holo_lamp, 'tritium', 0)]))
