"""Elementalism: its own fittings: one or two from each of the four, and what they stand on. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, chain, ring, tube
from ...kit.solids import join, turned
from ..knack import C3, ball, balls, bush, coil, flame, fret, rough, slab
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


_yaw = lambda fn, a, k=1.0: lambda: at(fn(), (0, 0, 0), (0, 0, a), scale=k)


def _flame(v, c, s, seed=0):
    """A tongue of fire in clay at c, s times 1 high."""
    rng = np.random.default_rng(seed)
    x, y, z = c
    a = rng.uniform(0, TAU)
    d = lambda q: (q * math.cos(a), q * math.sin(a))
    P = C3((x, y, z), (x + d(.10 * s)[0], y + d(.10 * s)[1], z + .34 * s), (x - d(.10 * s)[0], y - d(.10 * s)[1], z + .70 * s), (x + d(.08 * s)[0], y + d(.08 * s)[1], z + 1.0 * s))
    return v.add(v.worm(P, (.20 * s, .27 * s, .22 * s, .13 * s, .06 * s, .008 * s)), .06)


def lit_bowl(vox=.030):
    """clay_brazier: it has not gone out. It has gone for a walk, twice (bowl_fire, bowl_legs)."""
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (-1.1, .5), vox)
    v.add(v.lathe([(-.98, .40), (-.80, .82), (-.40, 1.24), (.02, 1.36), (.20, 1.46), (.30, 1.44)])).cut(v.egg((0, 0, .42), (1.26, 1.26, .92)))
    for k in range(10):
        a = TAU * k / 10
        v.cut(v.hull([(q * math.cos(a + d), q * math.sin(a + d), z) for q in (.95, 1.7) for d, z in ((-.17, -.14), (.17, -.14), (0, -.56))]), .02)
    return rough(v, 5, .030).mesh()


def bowl_fire():
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-.7, 2.1), .032)
    v.add(v.egg((0, 0, -.05), (1.16, 1.16, .42)))
    for k, (x, y, s) in enumerate(((0, .05, 1.9), (-.50, -.10, 1.35), (.52, .05, 1.45), (.10, -.55, 1.05), (-.15, .55, 1.3), (-.82, .25, .85), (.85, -.30, .8), (-.42, -.72, .72))):
        _flame(v, (x, y, .02), s, k + 2)
    return v.mesh()


def bowl_legs():
    v = Mud((-1.5, 1.5), (-1.5, 1.5), (-2.1, .1), .030)
    for k in range(3):
        a = TAU * k / 3 + .55
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((1.26 * c, 1.26 * s, -.16), (1.05 * c, 1.05 * s, -.95), (.62 * c, .62 * s, -1.30), (.92 * c, .92 * s, -1.88)), (.12, .11, .10, .12))).add(v.egg((1.0 * c, 1.0 * s, -1.92), (.22, .22, .13)), .05)
    v.add(v.worm(np.array([(.66 * math.cos(a), .66 * math.sin(a), -1.30) for a in L(0, TAU, 40)]), .075), .03)
    return rough(v, 5, .012).mesh()


def mill_wheel(vox=.030):
    """waterwheel1: it goes when you are not looking for it (wheel_iron, wheel_water)."""
    v = Mud((-1.9, 1.9), (-.8, .8), (-1.9, 1.9), vox)
    for y in (-.48, .48):
        v.add(v.lathe([(y - .08, 1.42), (y + .08, 1.42)], axis='y')).cut(v.lathe([(y - .2, 1.14), (y + .2, 1.14)], axis='y'))
    for k in range(10):
        a = TAU * k / 10
        d, n = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        v.add(v.hull([tuple(d * q + n * t + np.array((0, y, 0))) for q, o in ((1.08, 0), (1.72, .14)) for t in (o - .05, o + .05) for y in (-.54, .54)]), .01)
        if k % 2 == 0:
            for y in (-.48, .48):
                v.add(v.hull([tuple(d * q + n * t + np.array((0, y + e, 0))) for q in (.1, 1.2) for t in (-.085, .085) for e in (-.055, .055)]), .01)
    return rough(v, 5, .018).mesh()


def wheel_iron():
    v = Mud((-.6, .6), (-1.0, 1.0), (-.6, .6), .026)
    v.add(v.lathe([(-.72, .30), (-.60, .36), (.60, .36), (.72, .30)], axis='y')).add(v.lathe([(-.92, .13), (.92, .13)], axis='y'), .03)
    for k in range(6):
        a = TAU * k / 6 + .2
        v.add(v.egg((.24 * math.cos(a), -.71, .24 * math.sin(a)), (.05, .05, .05)))
    return v.mesh()


def wheel_water():
    v = Mud((-2.0, 2.0), (-.8, .8), (-2.1, 2.3), .032)
    P = C3((-1.95, 0, 1.90), (-.7, 0, 1.94), (.85, 0, 1.72), (1.66, 0, .85), (1.72, 0, -.35), (1.50, 0, -1.55))
    for y in (-.32, -.12, .10, .32):
        v.add(v.worm(P + np.array((0, y, .04 * math.sin(9 * y))), (.12, .13, .11, .12, .10, .13)), .05)
    rng = np.random.default_rng(3)
    for _ in range(16):
        v.add(v.egg((rng.uniform(1.0, 1.85), rng.uniform(-.5, .5), rng.uniform(-1.95, -1.5)), (rng.uniform(.10, .24),) * 3), .08)
    return rough(v, 5, .05).mesh()


def pulse_stone(vox=.032):
    """STNBA0: it was in the garden. It was in a different part of the garden yesterday (stone_shoot)."""
    v = Mud((-1.8, 1.8), (-1.5, 1.5), (-1.7, 1.3), vox)
    rng = np.random.default_rng(21)
    P = []
    for _ in range(34):
        q = rng.normal(0, 1, 3)
        q = q / np.linalg.norm(q) * (1.52, 1.18, 1.22)
        P.append(tuple(np.maximum(q + (0, 0, -.22), (-9, -9, -1.35))))
    v.add(v.hull(P), .12)
    return rough(v, 4, .10, (4, 7)).mesh()


def stone_shoot():
    v = Mud((-1.2, 1.4), (-1.4, 1.0), (.3, 2.4), .022)
    v.add(v.worm(C3((.12, -.30, .55), (.02, -.36, 1.15), (.22, -.42, 1.62)), (.085, .065, .05)))
    for c, d, l, w in (((.22, -.42, 1.60), (.75, -.15, .55), .95, .27), ((.20, -.42, 1.60), (-.85, -.10, .45), .90, .27), ((.03, -.36, 1.12), (-.8, -.2, .2), .55, .16)):
        c, d = np.array(c), np.array(d) / np.linalg.norm(d)
        s = np.cross(d, (0, -.5, 1))
        s = s / np.linalg.norm(s)
        u = np.cross(s, d)
        Q = [c, c + d * l * .35 + s * w, c + d * l * .35 - s * w, c + d * l * .68 + s * w * .82, c + d * l * .68 - s * w * .82, c + d * l]
        v.add(v.hull([tuple(q + u * t) for q in Q for t in (-.03, .03)]), .03).cut(v.worm([tuple(c + d * l * .1 + u * .05), tuple(c + d * l * .9 + u * .05)], .020), .02)
    return v.mesh()


def kept_storm(vox=.032):
    """SMT3A0: he keeps it on the shelf. It is on the shelf because it wants to be (storm_iron, storm_grit)."""
    v = Mud((-1.8, 1.8), (-1.8, 1.8), (-1.5, 2.1), vox)
    T = L(0, 1, 90)
    for o, w in ((0, .20), (math.pi * .67, .18), (math.pi * 1.33, .19)):
        P = np.array([((.10 + 1.18 * t ** 1.5) * math.cos(15 * t + o) + .22 * math.sin(3.4 * t), (.10 + 1.18 * t ** 1.5) * math.sin(15 * t + o), -1.35 + 2.95 * t) for t in T])
        v.add(v.worm(P, tuple(.09 + w * t for t in L(0, 1, 8))), .10)
    for k in range(14):
        a = TAU * k / 14
        v.add(v.egg((1.10 * math.cos(a) - .05, 1.10 * math.sin(a), 1.62 + .10 * math.sin(3 * a)), (.38, .38, .24)), .10)
    return rough(v, 6, .07).mesh()


def storm_iron():
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-2.2, -.6), .028)
    v.add(v.lathe([(-2.08, 1.05), (-1.88, 1.10), (-1.76, .74), (-1.58, .50), (-1.42, .54)])).cut(v.egg((0, 0, -1.32), (.42, .42, .22)))
    for k in range(5):
        a = TAU * k / 5 + .3
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.84 * c, .84 * s, -1.86), (1.10 * c, 1.10 * s, -1.42), (.92 * c, .92 * s, -.92), (.64 * c, .64 * s, -.76)), (.11, .09, .075, .02)), .05)
    return rough(v, 5, .010).mesh()


def storm_grit():
    rng = np.random.default_rng(8)
    v = Mud((-2.0, 2.0), (-2.0, 2.0), (-1.4, 1.8), .034)
    for k in range(22):
        t = rng.uniform(.15, .9)
        a = rng.uniform(0, TAU)
        q = .42 + 1.25 * t ** 1.4 + rng.uniform(.0, .22)
        c = np.array((q * math.cos(a), q * math.sin(a), -1.35 + 2.8 * t))
        v.add(v.hull([tuple(p) for p in c + rng.normal(0, .075, (7, 3))]))
    return v.mesh()


def four_seat(vox=.028):
    """EWNDA0: take one. Only one. We are serious this time (seat_stone)."""
    v = Mud((-1.8, 1.8), (-1.5, 1.5), (-1.8, 1.9), vox)
    v.add(v.hull([(1.42 * math.cos(a), 1.05 * math.sin(a), z) for a in L(0, TAU, 22) for z in (.44, .72)] + [(.90 * math.cos(a), .62 * math.sin(a), .10) for a in L(0, TAU, 16)]), .03)
    v.cut(v.hull([(1.20 * math.cos(a), .84 * math.sin(a), z) for a in L(0, TAU, 22) for z in (.54, 1.6)]), .02)
    v.add(v.lathe([(-1.62, .92), (-1.42, .96), (-1.30, .52), (-.6, .34), (.12, .56)]))
    for k in range(4):
        a = TAU * (k + .5) / 4
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((1.36 * c, 1.02 * s, .50), (1.66 * c, 1.28 * s, .92), (1.60 * c, 1.24 * s, 1.52)), (.17, .15, .11, .03)), .05)
        v.add(v.worm(C3((1.06 * c, .90 * s, .32), (1.32 * c, 1.10 * s, -.46), (.70 * c, .60 * s, -.98), (1.22 * c, 1.02 * s, -1.60)), (.12, .11, .10, .13)), .05)
    return rough(v, 5, .010).mesh()


def seat_stone():
    H = [(1.16 * math.cos(a), .80 * math.sin(a), .60) for a in L(0, TAU, 11)] + [(.94 * math.cos(a + .28), .64 * math.sin(a + .28), .94) for a in L(0, TAU, 11)] + [(.44 * math.cos(a), .30 * math.sin(a), 1.16) for a in L(0, TAU, 7)]
    v = Mud((-1.3, 1.3), (-1.0, 1.0), (.4, 1.3), .022)
    return v.add(v.hull(H)).mesh()


def drain_gate(vox=.032):
    """5VORTEX1: where all four meet. They do not, much (gate_twist, gate_studs)."""
    v = Mud((-1.9, 1.9), (-.8, .8), (-1.9, 1.9), vox)
    N = 12
    for k in range(N):
        a0, a1 = TAU * (k + .04) / N, TAU * (k + .96) / N
        o = 1.70 if k % 3 else 1.84
        v.add(v.hull([(q * math.cos(a), y, q * math.sin(a)) for q in (1.12, o) for a in (a0, (a0 + a1) / 2, a1) for y in ((-.46, .46) if k % 3 else (-.58, .52))]), .0)
    v.add(v.lathe([(-.28, 1.52), (.28, 1.52)], axis='y')).cut(v.lathe([(-9, 1.13), (9, 1.13)], axis='y'), .02)
    return rough(v, 5, .045).mesh()


def gate_twist():
    v = Mud((-1.3, 1.3), (-.6, .5), (-1.3, 1.3), .028)
    v.add(v.lathe([(-.02, 1.18), (.16, 1.18)], axis='y'))
    for k in range(5):
        P = np.array([((.14 + 1.0 * t) * math.cos(TAU * k / 5 + 3.0 * t), .10 - .30 * math.sin(math.pi * t) * .6 + .10 * (1 - t), (.14 + 1.0 * t) * math.sin(TAU * k / 5 + 3.0 * t)) for t in L(0, 1, 26)])
        v.add(v.worm(P, (.07, .13, .17, .12, .05)), .05)
    return v.cut(v.egg((0, -.12, 0), (.22, .26, .22)), .06).mesh()


def gate_studs():
    return balls([(1.42 * math.cos(TAU * (k + .5) / 4 - TAU / 8 + TAU / 24), -.55, 1.42 * math.sin(TAU * (k + .5) / 4 - TAU / 8 + TAU / 24)) for k in range(4)], .15, 14)


def wire_wolf():
    """WOLFW06: drawn on the wall at night. In the morning the wall is empty (wolf_plinth, wolf_eyes)."""
    V = dict(e=(.62, .10, 1.95), ei=(.26, -.05, 1.10), eo=(.92, .30, .92), br=(.24, -.42, .72), bo=(.72, -.18, .60), ck=(1.02, .20, .10), jw=(.60, -.25, -.62), sn=(.24, -1.05, .16), nt=(.18, -1.38, -.02), mz=(.32, -.85, -.32), ch=(.16, -1.18, -.40), bk=(.80, .75, .20), na=(.50, -.10, -1.40), nc=(.72, .80, -1.40))
    E2 = 'e-ei e-eo ei-eo ei-br br-bo bo-eo bo-ck eo-ck br-sn bo-mz sn-mz sn-nt nt-ch ch-mz mz-jw jw-ck bo-jw mz-ck ch-jw ei-bo eo-bk e-bk ck-bk jw-bk jw-na bk-nc na-nc ch-na bk-na'.split()
    out, seen = [], set()
    for s in (1, -1):
        p = {k: (s * x, y, z) for k, (x, y, z) in V.items()}
        out += [tube([p[q] for q in e.split('-')], .046 if 'bk' not in e else .024, 8) for e in E2]
        seen |= set(p.values())
    for k in ('ei', 'br', 'sn', 'nt', 'ch', 'jw', 'na', 'nc'):
        x, y, z = V[k]
        out.append(tube([(-x, y, z), (x, y, z)], .046, 8))
    out.append(balls(sorted(seen), .070, 10))
    return at(join(out), (0, .10, .10), (0, 0, 30), scale=1.0)


def wolf_eyes():
    out = [at(slab((-.17, .17), (-.05, .05), (-.07, .07), .02), (s * .47, -.42, .42), (0, s * -20, s * 28)) for s in (1, -1)]
    return at(join(out), (0, .10, .10), (0, 0, 30), scale=1.0)


def wolf_plinth():
    v = Mud((-1.5, 1.5), (-1.3, 1.6), (-2.1, -.8), .030)
    v.add(v.box((-1.2, 1.2), (-.75, 1.30), (-1.95, -1.30), .05)).add(v.box((-1.32, 1.32), (-.88, 1.42), (-1.38, -1.08), .05), .02)
    return rough(v, 5, .035).mesh()


# ================================================================ on a gun
def lit_brake(vox=.028):
    """Muzzle: it was a small oven. It is still at the right heat."""
    v = Mud((-.1, 3.6), (-1.2, 1.2), (-1.2, 1.2), vox)
    v.add(v.lathe([(0, .74), (.35, .74), (.50, .70), (1.3, 1.02), (2.1, 1.06), (2.9, .76), (3.2, .78), (3.38, .84)], axis='x')).cut(v.lathe([(-9, .44), (9, .44)], axis='x'), .01)
    v.cut(v.lathe([(.85, .62), (1.4, .84), (2.1, .88), (2.7, .62)], axis='x'), .01).add(v.lathe([(.3, .58), (3.0, .58)], axis='x')).cut(v.lathe([(-9, .44), (9, .44)], axis='x'), .01)
    for k in range(7):
        a = TAU * k / 7
        d, n = np.array((0, math.cos(a), math.sin(a))), np.array((0, -math.sin(a), math.cos(a)))
        X = np.array((1, 0, 0))
        v.cut(v.hull([tuple(X * x + n * t + d * q) for q in (.70, 1.4) for x, t in ((1.05, -.20), (1.05, .20), (1.75, .26), (1.75, -.26), (2.45, 0))]), .01)
    return rough(v, 5, .025).mesh()


def brake_fire():
    v = Mud((.7, 2.9), (-1.1, 1.1), (-1.1, 1.1), .030)
    return rough(v.add(v.lathe([(.90, .60), (1.4, .82), (2.1, .84), (2.65, .60)], axis='x')).cut(v.lathe([(-9, .52), (9, .52)], axis='x')), 5, .05).mesh()


def drain_sight():
    """Top: look through the middle. Do not let it look back."""
    v = Mud((-.9, .9), (-1.3, 1.3), (-.05, 2.8), .028)
    v.add(v.box((-.80, .80), (-.46, .46), (0, .28), .05)).add(v.box((-.24, .24), (-.34, .34), (.2, .62), .04), .03)
    N = 10
    for k in range(N):
        a0, a1 = TAU * (k + .06) / N, TAU * (k + .94) / N
        v.add(v.hull([(x, q * math.cos(a), 1.58 + q * math.sin(a)) for q in (.86, 1.14) for a in (a0, (a0 + a1) / 2, a1) for x in (-.18, .18)]))
    v.add(v.lathe([(-.09, 1.06), (.09, 1.06)], (0, 1.58), axis='x')).cut(v.lathe([(-9, .86), (9, .86)], (0, 1.58), axis='x'), .01)
    return rough(v, 5, .020).mesh()


def drain_arms():
    out = [ball((0, 0, 1.58), .040, 9)]
    for k in range(4):
        out.append(tube([(0, (.20 + .68 * t) * math.cos(TAU * k / 4 + 1.5 * t), 1.58 + (.20 + .68 * t) * math.sin(TAU * k / 4 + 1.5 * t)) for t in L(0, 1, 18)], .026, 8))
    return join(out)


def filled_lamp():
    """Side: a glassful of the second one's. He counted."""
    v = Mud((-1.4, 1.4), (-.05, 1.9), (-1.1, 1.1), .028)
    v.add(v.box((-.85, .85), (0, .20), (-.46, .46), .05)).add(v.lathe([(.16, .56), (.34, .62), (.46, .52)], axis='y'), .03)
    for k in range(5):
        a = TAU * k / 5 + .3
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.48 * c, .26, .48 * s), (.94 * c, .62, .94 * s), (.88 * c, 1.22, .88 * s), (.50 * c, 1.62, .50 * s)), (.12, .10, .085, .03)), .05)
    return rough(v, 5, .010).mesh()


def lamp_sea():
    v = Mud((-.9, .9), (.1, 1.8), (-.9, .9), .028)
    return v.add(v.egg((0, .92, 0), (.74, .74, .74))).mesh()


def planted_blade(vox=.026):
    """Under: it was a stone. He watered it, and it came up sharp."""
    v = Mud((.6, 5.3), (-.6, .6), (-1.9, .1), vox)
    O = [(.8, -.42), (1.9, -.30), (3.0, -.52), (4.1, -.62), (5.15, -1.10), (4.0, -1.34), (3.1, -1.16), (2.2, -1.52), (.8, -1.20)]
    for a, c in ((O[:3] + O[6:], .22), (O[2:7], .18)):
        m = np.mean(np.array(a), 0)
        v.add(v.hull([(x, 0, z) for x, z in a] + [(m[0] + (x - m[0]) * .55, s * c, m[1] + (z - m[1]) * .45) for x, z in a for s in (1, -1)]), .02)
    for x, z, t in ((2.5, -1.40, -1), (3.55, -1.24, -1), (2.6, -.36, 1)):
        v.cut(v.hull([(x + d, y, z + t * e) for y in (-1, 1) for d, e in ((-.16, .3), (.16, .3), (.02, -.14))]))
    return rough(v, 5, .030, (3, 7)).mesh()


def blade_root():
    v = Mud((-.1, 3.0), (-.7, .7), (-1.6, .1), .026)
    v.add(v.box((0, 1.5), (-.36, .36), (-.30, 0), .05))
    for k in range(6):
        a = TAU * k / 6
        P = np.array([(.15 + (1.6 + .22 * (k % 3)) * t, (.34 + .06 * math.sin(5 * t)) * math.cos(a + 2.6 * t), -.72 + (.46 - .06 * t) * math.sin(a + 2.6 * t)) for t in L(0, 1, 20)])
        v.add(v.worm(P, (.17, .15, .12, .04)), .05)
    v.add(v.box((.2, 1.3), (-.26, .26), (-.8, -.2), .05), .05)
    return rough(v, 5, .02).mesh()


def four_mag(vox=.028):
    """Magazine: one each. They have already swapped."""
    v = Mud((-1.2, 1.2), (-.8, .8), (-3.9, .1), vox)
    v.add(v.box((-.74, .74), (-.44, .44), (-.7, 0), .05)).add(v.box((-.98, .98), (-.56, .56), (-3.74, -.55), .10), .02)
    for s in (1, -1):
        for k in range(4):
            v.cut(v.lathe(sorted([(s * .30, .31), (s * 9, .31)]), ((-.34, .34)[k % 2], -1.10 - .66 * k), axis='y'), .02)
            v.add(v.lathe(sorted([(s * .5, .40), (s * .62, .38)]), ((-.34, .34)[k % 2], -1.10 - .66 * k), axis='y'), .02).cut(v.lathe(sorted([(s * .30, .30), (s * 9, .30)]), ((-.34, .34)[k % 2], -1.10 - .66 * k), axis='y'), .01)
    return rough(v, 5, .018).mesh()


_eye = lambda k: join([at(ball((0, 0, 0), .30, 20), ((-.34, .34)[k % 2], s * .40, -1.10 - .66 * k)) for s in (1, -1)])
_hang = lambda p: at(p, (0, 0, -2.45), (0, 8, 180), scale=.48)


def tiny_storm():
    """His name is Gerald."""
    return _hang(kept_storm())


def tiny_iron():
    return _hang(storm_iron())


def tiny_grit():
    return _hang(storm_grit())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (0, 0, -1.55)], .26, .035)])


_tip = lambda fn, a, k=1.0: lambda: at(fn(), (0, 0, 0), (a, 0, 0), scale=k)
SHEET = dict(lit_bowl=(lit_bowl, 'kiln_red', 0), mill_wheel=(_yaw(mill_wheel, 0, .92), 'mill_wood', 0), pulse_stone=(pulse_stone, 'root_split', 0), kept_storm=(kept_storm, 'named_storm', 0), four_seat=(_tip(four_seat, 34, .88), 'stand_iron', 0), drain_gate=(drain_gate, 'kiln_pale', 0), wire_wolf=(wire_wolf, 'night_wire', 0))
WITH = dict(lit_bowl=[('bowl_fire', bowl_fire, 'tame_fire'), ('bowl_legs', bowl_legs, 'stand_iron')], mill_wheel=[('wheel_iron', _yaw(wheel_iron, 0, .92), 'stand_iron'), ('wheel_water', _yaw(wheel_water, 0, .92), 'rush_water')], pulse_stone=[('stone_shoot', stone_shoot, 'planted_marble')], kept_storm=[('storm_iron', storm_iron, 'stand_iron'), ('storm_grit', storm_grit, 'kiln_red')],
            four_seat=[('seat_stone', _tip(seat_stone, 34, .88), 'twist_leaf')], drain_gate=[('gate_twist', gate_twist, 'twist_dusk'), ('gate_studs', gate_studs, 'lit_marble')], wire_wolf=[('wolf_eyes', wolf_eyes, 'twist_sea'), ('wolf_plinth', wolf_plinth, 'kiln_black')])

# what this mod puts on a gun. It has none of its own: docs/mods/elem/KIT.md. Nothing here fires
ATTACH = dict(
    LitBrake=dict(tag='Still at the Right Heat', place='muzzle', size=2, does=dict(hurt=1.18, kick=.92, long=3.38), parts=[('oven', lit_brake, 'kiln_red', 0.0), ('fire', brake_fire, 'tame_fire', 0.0)]),
    DrainSight=dict(tag='Do Not Let It Look Back', place='top', size=2, does=dict(sight=(0, 0, 1.58)), parts=[('stones', drain_sight, 'kiln_pale', 0.0), ('arms', drain_arms, 'twist_dusk', 0.0)]),
    FilledLamp=dict(tag='He Counted', place='side', size=2, does=dict(light=1), parts=[('claw', filled_lamp, 'stand_iron', 0.0), ('sea', lamp_sea, 'twist_sea', 0.0)]),
    PlantedBlade=dict(tag='It Came Up Sharp', place='under', size=3, does=dict(blade=110), parts=[('stone', planted_blade, 'root_split', 0.0), ('root', blade_root, 'mill_wood', 0.0)]),
    FourMag=dict(tag='They Have Already Swapped', place='magazine', size=2, does=dict(more=44), parts=[('case', four_mag, 'empty_marble', 0.0)] + [(n, lambda k=k: _eye(k), t, 0.0) for k, (n, t) in enumerate((('fire', 'twist_ember'), ('sea', 'twist_sea'), ('leaf', 'twist_leaf'), ('air', 'named_storm')))]),
    TinyStorm=dict(tag='His Name Is Gerald', place='charm', size=1, does={}, parts=[('storm', tiny_storm, 'named_storm', 0.0), ('iron', tiny_iron, 'stand_iron', 0.0), ('grit', tiny_grit, 'kiln_red', 0.0), ('chain', tiny_ring, 'stand_iron', 0.0)]))
