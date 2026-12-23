"""Bloom's own fittings: machines with meat in them, meat with machines in it, and the same again under ice. Only this mod's: Blood's skulls, seals and bones are
in blood/ and are not used or copied here. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import _tube, at, tube
from ...kit.ornament import Board
from ...kit.solids import join, spline, turned
from ..clay import Clay
from ..knack import C3, ball, balls, bush, circle, stone
from ..relief import relief
from . import carving as K

_out = lambda p, to=(0, 0, 0), k=1.0: at(p, to, (0, 0, 90), scale=k)                                      # faces -y: now faces ahead


def _tooth(v, foot, tip, r):
    """A blunt tooth from foot to tip."""
    a, b = np.asarray(foot, float), np.asarray(tip, float)
    return v.worm([a, a + (b - a) * .45, a + (b - a) * .85, b], [r * .82, r, r * .78, r * .42])


def _wrinkle(v, P, w=.03):
    v.cut(v.worm(C3(*P), w), .02)


# ---- the door that has started to eat
def eating_door(vox=.026):
    """A wall plate of the base with a mouth come through it: the plate (door_flesh, door_teeth3, door_ball)."""
    v = Clay((-2.1, 2.1), (-.75, .35), (-2.1, 2.1), vox)
    v.add(v.box((-2.0, 2.0), (-.10, .25), (-2.0, 2.0), .05))
    for x0, x1, z0, z1 in ((-1.95, -.75, 1.05, 1.92), (-.65, .55, 1.35, 1.92), (.65, 1.95, 1.05, 1.92), (-1.95, -1.45, -.55, .95), (1.45, 1.95, -.55, .95), (-1.95, -.35, -1.92, -1.35), (-.25, .85, -1.92, -1.5), (.95, 1.95, -1.92, -1.2)):
        v.add(v.box((x0, x1), (-.24, 0), (z0, z1), .05), .02)
    for x, z in ((-1.75, 1.75), (1.75, 1.75), (-1.75, -1.75), (1.75, -1.75)):
        v.add(v.rody(x, z, .10, -.31, 0, .02)), v.cut(v.box((x - .08, x + .08), (-9, -.28), (z - .015, z + .015)), .0)
    for k in range(5):
        v.cut(v.box((-1.75, -1.0), (-9, -.17), (1.20 + k * .10, 1.245 + k * .10)), .01), v.cut(v.box((1.10 + k * .15, 1.17 + k * .15), (-9, -.17), (-1.75, -1.35)), .01)
    v.add(v.worm(C3((1.05, -.26, 1.5), (1.4, -.34, 1.3), (1.7, -.30, .8), (1.7, -.28, .0)), .07), .02)
    hole = K.C((-1.40, .10), (-1.10, .95), (-.30, 1.25), (.55, 1.05), (1.30, .75), (1.38, -.15), (1.15, -.95), (.30, -1.30), (-.75, -1.22), (-1.30, -.60))
    v.cut(v.plate(hole, .7, .02), .05)
    return v.mesh()


def door_flesh(vox=.028):
    v = Clay((-1.75, 1.75), (-.95, .25), (-1.65, 1.55), vox)
    e, w = v.egg, v.worm
    v.add(v.meet(e((0, .15, -.02), (1.62, .42, 1.45)), np.broadcast_to(.2 - v.Y, v.F.shape)))
    for q in (((-1.42, -.10, .2), (-1.05, -.32, .95), (-.2, -.34, 1.22), (.7, -.32, 1.0), (1.36, -.12, .55)), ((-1.38, -.10, -.4), (-.95, -.30, -1.05), (.1, -.36, -1.28), (.95, -.30, -1.0), (1.36, -.10, -.3))):
        v.add(w(C3(*q), .21), .14)
    v.add(w(C3((-1.25, -.30, -.02), (-.6, -.50, .10), (.2, -.52, .02), (1.2, -.30, -.10)), .20), .12)          # upper gum
    v.add(w(C3((-1.15, -.28, -.88), (-.5, -.46, -1.0), (.3, -.48, -1.02), (1.1, -.28, -.85)), .20), .12)       # lower gum
    v.cut(e((0, -.55, -.48), (1.05, .40, .36)), .10)
    v.add(e((.05, -.32, .66), (.62, .38, .52)), .14)
    v.cut(e((.05, -.68, .66), (.40, .34, .36)), .06)
    for a in np.radians([20, 60, 105, 150, 200, 250, 300, 340]):
        v.add(w(C3((.05 + .55 * math.cos(a), -.40, .66 + .46 * math.sin(a)), (.05 + .85 * math.cos(a + .15), -.32, .66 + .68 * math.sin(a + .15)), (.05 + 1.15 * math.cos(a + .1), -.16, .66 + .85 * math.sin(a + .1))), np.linspace(.075, .025, 15)), .05)
    return v.mesh()


def door_teeth3(vox=.024):
    rng = np.random.default_rng(4)
    v = Clay((-1.45, 1.45), (-.95, .0), (-1.2, .35), vox)
    for up, z0, n in ((-1, -.02, 8), (1, -.92, 7)):
        for k in range(n):
            x = -1.05 + 2.1 * (k + .5) / n
            y = -.46 + .16 * x * x
            L = rng.uniform(.40, .56)
            v.add(_tooth(v, (x, y, z0 - up * .04), (x + rng.uniform(-.04, .04), y - .06, z0 + up * L), .155), .0)
    return v.mesh()


def door_ball():
    return ball((.05, -.52, .66), .36, 26)


# ---- meat with machines in it
def sewn_cannon(vox=.030):
    """An arm that ends in a gun: what they did to the demons. The steel (sewn_arm: the arm it went into; sewn_pipe). Points along +x, open to its end."""
    v = Clay((-1.4, 3.6), (-1.45, 1.45), (-1.45, 1.45), vox)
    v.add(v.rodx(0, 0, 1.02, -1.2, 3.2, .08))
    for x, w, r in ((-.75, .24, 1.22), (-.05, .16, 1.15), (.55, .24, 1.24), (1.20, .12, 1.12), (1.62, .12, 1.12), (2.95, .30, 1.28)):
        v.add(v.rodx(0, 0, r, x - w, x + w, .07), .03)
    for k in range(6):
        a = 2 * math.pi * k / 6 + .3
        c, s = math.cos(a), math.sin(a)
        v.cut(v.capsule((1.95, 1.05 * c, 1.05 * s), (2.45, 1.05 * c, 1.05 * s), .15), .03)
        v.add(v.egg((.55, 1.24 * c, 1.24 * s), (.10, .10, .10)), .01), v.add(v.egg((-.75, 1.22 * c, 1.22 * s), (.10, .10, .10)), .01)
    v.cut(v.rodx(0, 0, .72, .8, 9), .06), v.cut(v.rodx(0, 0, .95, 2.95, 9), .08), v.cut(v.rodx(0, 0, .32, -9, 9), .03)
    return v.mesh()


def sewn_arm(vox=.032):
    v = Clay((-3.9, .1), (-1.55, 1.55), (-1.6, 1.6), vox)
    v.add(v.worm(C3((-3.7, 0, .55), (-2.7, 0, .10), (-1.6, 0, 0), (-1.0, 0, 0)), np.interp(np.linspace(0, 1, 22), [0, .45, .8, 1], [.86, 1.10, .96, 1.12])))
    v.add(v.egg((-2.6, -.45, .55), (.95, .55, .60), turn=-18), .25), v.add(v.egg((-2.5, .50, -.25), (1.0, .50, .60)), .25)
    for k in range(9):                                                                                     # it has grown over the steel in tongues
        a = 2 * math.pi * k / 9 + .2 * math.sin(3 * k)
        L = (.55, .30, .75, .40, .62, .28, .70, .36, .50)[k]
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((-1.35, 1.0 * c, 1.0 * s), (-1.0, 1.24 * c, 1.24 * s), (-.95 + L, 1.16 * math.cos(a + .1), 1.16 * math.sin(a + .1))), np.linspace(.27, .09, 15)), .12)
    for q in (((-3.4, -.80, .5), (-2.6, -1.05, .10), (-1.8, -.98, -.2)), ((-3.3, -.62, .95), (-2.4, -.92, .75), (-1.5, -.88, .50)), ((-3.2, -.75, -.1), (-2.4, -.95, -.40), (-1.5, -.80, -.55))):
        v.add(v.worm(C3(*q), .065), .05)
    v.cut(v.egg((-3.95, 0, .62), (.45, .62, .62)), .08)
    return v.mesh()


def sewn_pipe():
    ends = [tube(C3((-2.9, -.95 * s, .75), (-1.9, -1.35 * s, 1.05), (-.6, -1.20 * s, .95), (.55, -.88 * s, .92)), .105, 10) for s in (1, -1)]
    return join(ends + [tube(np.array([(-3.62, 0, .55), (-3.62 - .35, .02, .62)]), .20, 12)])


def pod_walker(vox=.030):
    """An egg out of the marsh with a machine's legs: the egg (walker_legs, walker_glow at its crack)."""
    v = Clay((-1.9, 1.9), (-1.75, 1.75), (-1.2, 1.95), vox)
    v.add(v.egg((0, 0, .15), (1.15, 1.10, 1.25)))
    v.add(v.egg((0, 0, 1.15), (.55, .52, .55)), .25)
    for k in range(7):                                                                                     # hooks at its lip
        a = 2 * math.pi * k / 7
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm(C3((.78 * c, .74 * s, 1.0), (.50 * c, .48 * s, 1.55), (.30 * c, .28 * s, 1.80)), np.linspace(.16, .03, 15)), .10)
        v.add(v.worm(C3((.82 * c, .78 * s, .95), (1.17 * c, 1.12 * s, .10), (.86 * c, .82 * s, -.85)), [.10] * 15), .09)
    v.cut(v.egg((0, 0, 1.75), (.32, .32, .62)), .06)
    rng = np.random.default_rng(8)
    for _ in range(34):
        n = rng.normal(0, 1, 3)
        n /= np.linalg.norm(n)
        if n[2] < .7:
            v.add(v.egg(n * (1.13, 1.08, 1.23) + (0, 0, .15), (.11, .11, .11)), .05)
    v.F = np.minimum(v.F, np.broadcast_to(v.Z + 1.0, v.F.shape)).astype(np.float32)
    return v.mesh()


def walker_legs(vox=.034):
    v = Clay((-2.9, 2.9), (-2.6, 2.6), (-2.05, .85), vox)
    v.add(v.meet(np.broadcast_to(1.22 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(.24 - np.abs(v.Z + .72), v.F.shape), .06))
    for a in np.radians([-25, 28, 152, 205, 90 + 180]):
        c, s = math.cos(a), math.sin(a)
        p = [(1.0 * c, 1.0 * s, -.70), (1.95 * c, 1.8 * s, .45), (2.55 * c, 2.35 * s, -1.85)]
        v.add(v.worm(p[:2], [.24, .19]), .05), v.add(v.worm(p[1:], [.20, .07]), .0)
        v.add(v.egg(p[1], (.27, .27, .27)), .03)
        q = np.array(p[1]) * .55 + np.array(p[2]) * .45
        v.add(v.egg(q, (.19, .19, .19)), .03)
        v.add(v.worm([np.array(p[0]) + (0, 0, .32), np.array(p[1]) + (-.22 * c, -.22 * s, .10)], .08), .02)
    for k in range(10):
        a = 2 * math.pi * k / 10
        v.cut(v.worm([(1.25 * math.cos(a), 1.25 * math.sin(a), -.62), (1.25 * math.cos(a), 1.25 * math.sin(a), -.84)], .07), .02)
    return v.mesh()


def walker_glow():
    return ball((0, 0, 1.30), .34, 18)


def _hand(v, k=1.0, spread=1.0):
    """A cut-off hand standing on its fingers, facing -y; its wrist up."""
    v.add(v.egg((0, .10, .05), (.82, .42, .92)))
    v.add(v.worm(C3((0, .16, .5), (0, .22, 1.15), (.02, .22, 1.62)), [.50] * 8 + [.46] * 7), .20)
    for i, (x, L) in enumerate(((-.62, .92), (-.22, 1.12), (.20, 1.06), (.60, .84))):
        s = (x + .02) * spread
        a = (x, -.10, -.50)
        P = [a, (x + s * .32, -.62, -.62 - .15 * L), (x + s * .52, -.88, -1.18 - .10 * L), (x + s * .60, -.92, -1.38 - .32 * L)]
        v.add(v.worm(P[:2], [.225, .20]), .12), v.add(v.worm(P[1:3], [.20, .175]), .04), v.add(v.worm(P[2:], [.175, .13]), .03)
        for q in P[1:3]:
            v.add(v.egg(q, (.215, .20, .215)), .05)
        v.add(v.worm(C3((x * .6, -.18, .45), (x * .85, -.36, -.05), a), .07), .08)
        n = np.array(P[3])
        v.cut(v.egg(n + (0, -.155, .12), (.10, .05, .16)), .015)
    P = [(.70, -.05, .10), (1.18, -.40, -.35), (1.28, -.70, -.95), (1.20, -.82, -1.42)]
    v.add(v.worm(P[:2], [.27, .22]), .14), v.add(v.worm(P[1:3], [.215, .19]), .05), v.add(v.worm(P[2:], [.185, .13]), .04)


def crawler(vox=.028):
    """The hand that carries a brain about: cut at the wrist, walking on its fingers (crawler_brain, crawler_wire)."""
    v = Clay((-1.5, 1.7), (-1.35, .85), (-1.95, 1.75), vox)
    _hand(v)
    v.cut(v.egg((.02, .22, 1.72), (.38, .36, .22)), .05)
    v.add(v.worm([(.02, .22, 1.3), (.02, .22, 1.62)], [.15, .13]), .02), v.add(v.worm([(.18, .34, 1.3), (.18, .34, 1.58)], [.10, .08]), .02)
    v.cut(v.egg((0, -.44, .62), (.52, .20, .40)), .06)
    return v.mesh()


def _brain(v, c, r):
    x, y, z = c
    q = 1 - np.sqrt(((v.X - x) / r[0]) ** 2 + ((v.Y - y) / r[1]) ** 2 + ((v.Z - z) / r[2]) ** 2)
    a, b, d = (v.X - x) / r[0], (v.Y - y) / r[1], (v.Z - z) / r[2]
    s = np.sin(7.5 * a + 2.2 * np.sin(5.0 * d + 1.0) + 1.1 * np.sin(9 * b)) * np.cos(6.5 * d + 2.0 * np.sin(4.6 * a) + 1.4 * np.sin(6 * b))
    v.add(np.broadcast_to((q * min(r) + .085 * min(r) * 1.4 * np.tanh(s * 3.2)), v.F.shape).astype(np.float32))
    v.cut(v.meet(np.broadcast_to(.05 - np.abs(v.X - x), v.F.shape), np.broadcast_to(.16 + q * min(r) * -1 + .1, v.F.shape)), .06)


def crawler_brain(vox=.024):
    v = Clay((-.95, .95), (-1.15, .15), (.0, 1.3), vox)
    _brain(v, (0, -.48, .66), (.66, .44, .48))
    return v.mesh()


def crawler_wire():
    out = [tube(C3((.25, -.62, 1.0), (.45, -.72, 1.45), (.52, -.55, 2.05)), .045, 8), ball((.52, -.55, 2.08), .10, 12), tube(C3((-.55, -.50, .62), (-.86, -.42, .40), (-.80, -.20, .0)), .05, 8), tube(C3((.55, -.50, .62), (.92, -.42, .36), (.86, -.22, .02)), .05, 8)]
    return join(out + [at(bush([(-.05, .10), (-.05, .16), (.05, .16), (.05, .10)], 'z', n=24), (.52, -.55, 1.84))])


def brain_jar():
    """The specimen jar: its lid and its bottom ring (jar_glass_full, jar_brain)."""
    return join([turned([(1.28, 0), (1.28, 1.12), (1.36, 1.18), (1.48, 1.18), (1.54, 1.10), (1.58, .60), (1.66, .24), (1.70, .20), (1.80, .24), (1.90, .20), (1.94, .10), (1.95, 0)], axis='z', n=64), bush([(-1.62, .80), (-1.62, 1.14), (-1.38, 1.14), (-1.30, 1.08), (-1.30, .80)], 'z'), turned([(-1.60, 0), (-1.60, .85), (-1.50, .85), (-1.50, 0)], axis='z', n=48)] +
                [tube([(1.13 * math.cos(a), 1.13 * math.sin(a), -1.45), (1.13 * math.cos(a), 1.13 * math.sin(a), 1.35)], .055, 8) for a in np.radians([35, 145, 215, 325])])


def jar_brain(vox=.028):
    v = Clay((-1.0, 1.0), (-1.05, 1.05), (-1.3, 1.1), vox)
    _brain(v, (0, 0, .22), (.80, .88, .66))
    v.add(v.worm(C3((0, .30, -.30), (.05, .32, -.75), (-.05, .15, -1.2)), np.linspace(.20, .06, 15)), .08)
    v.add(v.egg((0, .48, -.32), (.42, .30, .24)), .06)
    return v.mesh()


def gill_jaw(vox=.030):
    """The fish that guards the wells, only its mouth: a dome of a head, a ring of rows of teeth (gill_teeth). Looks at you."""
    v = Clay((-1.95, 1.95), (-1.7, 1.45), (-1.75, 1.85), vox)
    e, w = v.egg, v.worm
    v.add(e((0, .15, .25), (1.55, 1.35, 1.30)))
    v.add(w(C3((-1.45, -.35, .15), (-.75, -1.15, .42), (0, -1.35, .50), (.75, -1.15, .42), (1.45, -.35, .15)), .24), .16)
    v.add(w(C3((-1.45, -.30, -.05), (-1.0, -.95, -.85), (0, -1.25, -1.18), (1.0, -.95, -.85), (1.45, -.30, -.05)), .25), .16)
    v.add(e((0, .10, -.75), (1.15, .95, .70)), .2)
    v.cut(e((0, -1.0, -.25), (1.10, 1.05, .62)), .10)
    v.add(v.eggs((.95, -.62, .92), (.24, .24, .24)), .08), v.cut(v.eggs((1.02, -.86, .95), (.07, .10, .16)), .02)
    v.add(v.meet(np.broadcast_to(.09 + .05 * (1.4 - v.Z) - np.abs(v.X), v.F.shape), e((0, .35, 1.05), (.5, 1.05, .78)), .04), .10)
    for s in (1, -1):
        for k in range(4):
            _wrinkle(v, ((s * (1.05 + .10 * k), .1 + .22 * k, -.95), (s * (1.36 + .05 * k), .15 + .22 * k, -.35), (s * (1.38 + .03 * k), .20 + .22 * k, .2)), .055)
    for k in range(3):
        _wrinkle(v, ((-1.0, -.72 + .15 * k, .90 + .16 * k), (0, -1.10 + .20 * k, 1.05 + .18 * k), (1.0, -.72 + .15 * k, .90 + .16 * k)), .03)
    return v.mesh()


def gill_teeth(vox=.026):
    v = Clay((-1.4, 1.4), (-1.65, -.1), (-1.3, .75), vox)
    for row in (0, 1):
        for k in range(11 - row * 2):
            t = -1 + 2 * (k + .5) / (11 - row * 2)
            x, y = 1.12 * t * (1 - .1 * row), -1.32 + .72 * t * t + .22 * row
            L = .34 * (1 - .3 * abs(t)) * (1.0 if k % 2 else 1.3)
            v.add(v.worm([(x, y, .36 - .10 * abs(t)), (x * .98, y - .06 + .10 * row, .36 - .10 * abs(t) - L - .08)], [.095, .012]), .0)
            v.add(v.worm([(x * .96, y + .02, -.98 + .55 * t * t), (x * .94, y - .04 + .10 * row, -.98 + .55 * t * t + L + .05)], [.095, .012]), .0)
    return v.mesh()


def shoulder_mortar(vox=.030):
    """The tube the thin ones carry on their shoulders, screwed to the bone: tube, collar, sight (mortar_bone, mortar_load)."""
    v = Clay((-2.3, 2.4), (-1.05, 1.05), (-.75, 1.65), vox)
    c = .72
    v.add(v.rodx(0, c, .72, -2.0, 2.1, .07)), v.add(v.rodx(0, c, .86, 1.7, 2.2, .06), .03), v.add(v.rodx(0, c, .84, -2.15, -1.55, .10), .03)
    for x in (-.9, .0, .9):
        v.add(v.rodx(0, c, .80, x - .10, x + .10, .03), .02)
    v.cut(v.rodx(0, c, .56, -1.2, 9), .06), v.cut(v.rodx(0, c, .30, -9, 0), .04)
    v.add(v.box((-1.1, .9), (-.28, .28), (-.55, .15), .08), .06), v.add(v.box((-.35, .35), (-.12, .12), (1.3, 1.62), .03), .03), v.cut(v.rodx(0, 1.5, .06, -9, 9), .01)
    for x in (-.8, .6):
        v.add(v.rody(x, -.25, .14, -.42, .42, .03), .01), v.cut(v.box((x - .11, x + .11), (-9, -.38), (-.27, -.23)), .0)
    return v.mesh()


def mortar_bone(vox=.030):
    v = Clay((-1.9, 1.7), (-1.1, 1.1), (-2.05, -.25), vox)
    v.add(v.worm(C3((-1.2, 0, -.62), (-.4, 0, -.75), (.4, 0, -.75), (1.2, 0, -.55)), [.26] * 22), .0)
    v.add(v.eggs((1.22, 0, -.55), (.36, .34, .34)), .12)
    for s in (1, -1):
        v.add(v.worm(C3((-.3, s * .1, -.75), (-.1, s * .72, -1.05), (.25, s * .85, -1.75)), np.linspace(.22, .10, 15)), .12)
    v.add(v.worm(C3((-.2, 0, -.8), (-.35, 0, -1.4), (-.2, 0, -1.95)), np.linspace(.26, .14, 15)), .14)
    for k in range(3):
        v.add(v.egg((-.30 - .02 * k, 0, -1.10 - .36 * k), (.30, .28, .13)), .06)
    return v.mesh()


def mortar_load():
    return at(turned([(-.6, 0), (-.6, .46), (.15, .46), (.45, .34), (.75, .14), (.86, 0)], n=40), (.95, 0, .72))


# ---- the three guns the base made
def cryo_rack(vox=.026):
    """The frost gun's side: three vials in a clamp, slanted back, a gauge under them (cryo_vials)."""
    v = Clay((-1.7, 1.8), (-.85, .65), (-1.45, 1.55), vox)
    v.add(v.box((-1.45, 1.45), (-.10, .45), (-1.25, -.55), .08)), v.add(v.box((-1.45, 1.45), (.10, .50), (-.7, 1.2), .08), .03)
    v.cut(v.box((-1.15, 1.15), (-9, -.02), (-1.17, -.98), .03), .02)
    for x in (-1.3, 1.3):
        v.add(v.egg((x, -.10, -1.08), (.08, .06, .08)), .01)
    return join([v.mesh()] + [p for k in range(3) for p in _caps((-1.0 + .85 * k, -.32, -.78), (-.62 + .85 * k, -.32, 1.12))])


def _caps(a, b, r=.30):
    """The metal of one vial from a to b: a foot, a head with a nipple, two thin bands. The rest is glass."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    L = np.linalg.norm(b - a)
    q = lambda t0, t1, k: tube([a + u * t0, a + u * (t0 + t1) / 2, a + u * t1], [k, k, k], 26)
    return [q(-.08, .22, r * 1.26), q(.18, .28, r * 1.12), q(L * .42, L * .42 + .07, r * 1.10), q(L * .62, L * .62 + .07, r * 1.10), q(L - .20, L - .12, r * 1.12), q(L - .14, L + .12, r * 1.24), q(L + .10, L + .24, r * .55)]


def cryo_vials():
    out = [tube([np.array([-1.0 + .85 * k, -.32, -.78]) + np.array([.38, 0, 1.90]) * t for t in (.05, .5, .95)], .305, 28) for k in range(3)]
    v = Clay((-1.2, 1.2), (-.12, .1), (-1.25, -.9), .02)
    v.add(v.box((-1.12, 1.12), (-.055, .05), (-1.14, -1.01), .02))
    return join(out + [v.mesh()])


def arc_fork(vox=.026):
    """The tesla gun's nose: four broad fins folding open round a pin, two arms out with balls on them (arc_glow). Along +x, hollow behind."""
    v = Clay((-2.2, 2.6), (-2.1, 2.1), (-1.5, 1.5), vox)
    v.add(v.rodx(0, 0, .72, -2.0, -.1, .06))
    for x in (-1.7, -1.25, -.8):
        v.add(v.rodx(0, 0, .86, x - .11, x + .11, .04), .02)
    v.add(v.rodx(0, 0, .95, -.45, .0, .07), .03)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        along = v.Y * c + v.Z * s
        across = -v.Y * s + v.Z * c
        mid = np.interp(v.x, [-.2, .8, 1.7, 2.4], [.66, .92, 1.02, .62]).astype(np.float32)[:, None, None]
        w = np.interp(v.x, [-.2, .5, 1.6, 2.2, 2.45], [.30, .46, .50, .34, .10]).astype(np.float32)[:, None, None]
        v.add(v.meet(np.broadcast_to(np.minimum(.10 - np.abs(along - mid), w - np.abs(across)), v.F.shape), np.broadcast_to(np.minimum(v.X + .2, 2.45 - v.X), v.F.shape), .04), .03)
        v.cut(v.capsule((.7, .97 * c, .97 * s), (1.5, 1.02 * c, 1.02 * s), .13), .02)
    v.add(v.worm([(-.1, 0, 0), (1.15, 0, 0), (1.5, 0, 0)], [.20, .13, .03]), .05)
    for s in (1, -1):
        v.add(v.worm([(-1.0, 0, 0), (-1.0, s * 1.55, 0)], .16), .05)
        for y in (1.05, 1.22, 1.39):
            v.add(v.meet(np.broadcast_to(.25 - np.hypot(v.X + 1.0, v.Z), v.F.shape), np.broadcast_to(.045 - np.abs(v.Y - s * y), v.F.shape), .02), .01)
    v.cut(v.rodx(0, 0, .42, -9, -.5), .04)
    return v.mesh()


def arc_glow():
    rng = np.random.default_rng(3)
    out = [ball((-1.0, s * 1.78, 0), .27, 18) for s in (1, -1)] + [ball((1.45, 0, 0), .13, 14)]
    for s in (1, -1):
        t = np.linspace(0, 1, 12)[:, None]
        P = np.array([-1.0, s * 1.78, 0]) * (1 - t) + np.array([1.45, 0, 0]) * t + np.array([.35, s * .25, .25]) * np.sin(math.pi * t) + rng.normal(0, .085, (12, 3)) * np.sin(math.pi * t)
        out.append(tube(P, .035, 6))
    return join(out)


def fuel_bottle(vox=.030):
    """The flamethrower's tank: a dented bottle, a valve, a strap of iron (fuel_iron: valve and hose)."""
    v = Clay((-1.15, 1.15), (-1.15, 1.15), (-2.2, 1.7), vox)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(np.interp(v.z, [-2.1, -1.95, -1.5, .7, 1.15, 1.4, 1.6], [.55, .86, .98, .98, .72, .42, .40]).astype(np.float32)[None, None] - r, v.F.shape), np.broadcast_to(np.minimum(v.Z + 2.08, 1.58 - v.Z), v.F.shape), .08))
    for z in (-1.45, .55):
        v.add(np.broadcast_to(.07 - np.hypot(r - .98, v.Z - z), v.F.shape), .03)
    for c, q in (((-.62, -.98, -.4), (.34, .22, .5)), ((.72, -.86, .1), (.25, .2, .3)), ((.2, -1.12, -1.0), (.3, .2, .22))):
        v.cut(v.egg(c, q), .16)
    return v.mesh()


def fuel_iron():
    b = [bush([(z - .13, .985), (z - .13, 1.06), (z + .13, 1.06), (z + .13, .985)], 'z') for z in (-.95, .1)]
    b += [turned([(1.5, 0), (1.5, .46), (1.72, .46), (1.75, .30), (1.95, .30), (1.98, .20), (2.12, .20), (2.12, 0)], axis='z', n=8), tube([(-.55, 0, 2.05), (.55, 0, 2.05)], .07, 8), ball((-.55, 0, 2.05), .13, 12), ball((.55, 0, 2.05), .13, 12)]
    q = C3((0, -.30, 1.82), (-.1, -1.05, 1.78), (-.75, -1.45, 1.0), (-1.15, -1.05, -.2), (-.85, -1.25, -1.45))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    s = np.linspace(0, d[-1], 200)
    q = np.c_[tuple(np.interp(s, d, q[:, k]) for k in range(3))]
    return join(b + [tube(q, .17 + .022 * np.sin(np.linspace(0, 150, 200)), 14)])


def toxic_drum(vox=.032):
    """A drum of the base's, split at the seam and running (drum_slime)."""
    v = Clay((-1.45, 1.45), (-1.45, 1.45), (-1.85, 1.85), vox)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(1.20 - r, v.F.shape), np.broadcast_to(1.68 - np.abs(v.Z), v.F.shape), .05))
    for z in (-1.62, -.55, .55, 1.62):
        v.add(np.broadcast_to(.085 - np.hypot(r - 1.21, v.Z - z), v.F.shape), .04)
    v.cut(v.meet(np.broadcast_to(1.10 - r, v.F.shape), np.broadcast_to(v.Z - 1.55, v.F.shape), .03), .02)
    for c, q in (((.75, -1.12, -1.05), (.42, .22, .36)), ((-.95, -.95, .1), (.3, .25, .32))):
        v.cut(v.egg(c, q), .12)
    v.cut(v.worm(C3((-.15, -1.25, 1.30), (.12, -1.28, .85), (-.05, -1.28, .30), (.10, -1.28, -.15)), [.05] * 5 + [.13] * 8 + [.10] * 5 + [.03] * 4), .04)
    return v.mesh()


def drum_slime(vox=.030):
    v = Clay((-1.3, 1.3), (-1.65, .9), (-1.95, 1.75), vox)
    v.add(v.meet(np.broadcast_to(1.09 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(.05 - np.abs(v.Z - 1.60), v.F.shape), .02))
    for x, z0, z1, w in ((.03, 1.0, -1.35, .20), (-.22, .35, -.75, .12), (.30, .30, -1.72, .15), (.12, -.1, -1.0, .17)):
        y = -1.24
        v.add(v.worm(np.array([(x + .03 * math.sin(3 * t), y, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 10)]), w * np.interp(np.linspace(0, 1, 10), [0, .3, .8, 1], [.6, 1, .55, .9])), .10)
        v.add(v.egg((x + .03 * math.sin(3), y - .02, z1), (w * 1.15, w, w * 1.3)), .06)
    return v.mesh()


def iron_pineapple(vox=.022):
    """The marine's grenade: cut in squares, a brass neck and a spoon (pineapple_pin)."""
    v = Clay((-1.05, 1.05), (-1.0, 1.0), (-1.45, 1.1), vox)
    v.add(v.egg((0, 0, -.20), (.92, .92, 1.16)))
    for z in np.arange(-1.1, .8, .37):
        v.cut(np.broadcast_to(.055 - np.abs(v.Z - z), v.F.shape) + np.minimum(0, v.egg((0, 0, -.20), (.82, .82, 1.06)) * -1), .03)
    a = np.arctan2(v.Y, v.X)
    r = np.hypot(v.X, v.Y)
    k = np.abs((a / (2 * math.pi / 9)) % 1 - .5) * (2 * math.pi / 9) * r
    v.cut(np.minimum(np.broadcast_to(.055 - np.where(np.abs((a / (2 * math.pi / 9)) % 1 - .5) < .25, k, 9), v.F.shape), -v.egg((0, 0, -.20), (.82, .82, 1.06))), .03)
    v.add(v.meet(np.broadcast_to(.36 - r, v.F.shape), np.broadcast_to(np.minimum(v.Z - .7, 1.0 - v.Z), v.F.shape), .03), .03)
    return v.mesh()


def pineapple_pin():
    v = Clay((-1.4, .75), (-.55, .55), (-.75, 1.45), .022)
    v.add(v.box((-.26, .26), (-.26, .26), (.95, 1.30), .05))
    P = [(.25, 1.22), (-.30, 1.36), (-.62, 1.20), (-1.02, .55), (-1.16, -.25), (-1.10, -.60)]
    v.add(v.plate(spline(np.array(P), 8), .17, .02, width=.075), .01)
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    return join([v.mesh(), tube(np.c_[.62 + .34 * np.cos(t), .05 * np.sin(t), 1.12 + .34 * np.sin(t)], .045, 8, close=True), tube([(-.1, 0, 1.12), (.42, 0, 1.12)], .04, 8)])


def back_rail(vox=.028):
    """A demon's back bone used as a rail, bolted down every second joint (rail_bolts). Along x."""
    v = Clay((-3.3, 3.3), (-1.15, 1.15), (-.55, 1.15), vox)
    for k in range(9):
        x = -2.8 + .70 * k
        v.add(v.egg((x, 0, .10), (.30, .46, .34)), .03), v.add(v.rodx(0, .10, .30, x - .38, x + .38), .06)
        v.add(v.worm(C3((x - .02, 0, .28), (x - .10, 0, .72), (x - .24, 0, .98)), np.linspace(.17, .055, 15)), .07)
        for s in (1, -1):
            v.add(v.worm(C3((x, s * .30, .12), (x + .05, s * .72, .18), (x - .04, s * 1.0, -.10)), np.linspace(.15, .055, 15)), .06)
        v.cut(v.egg((x + .35, 0, .10), (.05, .52, .40)), .04)
    v.F = np.minimum(v.F, np.broadcast_to(v.Z + .35, v.F.shape)).astype(np.float32)
    return at(v.mesh(), turn=(62, 0, 0))


def rail_bolts(vox=.024):
    v = Clay((-3.3, 3.3), (-.95, .95), (-.6, .6), vox)
    v.add(v.box((-3.15, 3.15), (-.34, .34), (-.52, -.18), .05))
    for x in (-2.10, -.70, .70, 2.10):
        v.add(v.box((x - .14, x + .14), (-.86, .86), (-.52, -.30), .04), .02)
        for s in (1, -1):
            v.add(v.meet(np.broadcast_to(np.minimum.reduce([.17 - np.abs((v.X - x) * math.cos(t) + (v.Y - s * .70) * math.sin(t)) for t in np.radians([0, 60, 120])]), v.F.shape), np.broadcast_to(.20 - np.abs(v.Z + .25), v.F.shape), .02))
    return at(v.mesh(), turn=(62, 0, 0))


# ================================================================ what goes on a gun
def gill_muzzle(vox=.030):
    """Muzzle: the fish's head pushed over the barrel from behind; the shot comes up its throat and out between its teeth."""
    v = Clay((-1.95, 1.95), (-2.9, .75), (-1.75, 1.95), vox)
    e, w = v.egg, v.worm
    v.add(v.rody(0, 0, .98, -1.4, .6, .06)), v.add(e((0, -1.15, .12), (1.48, 1.25, 1.38)), .15)
    v.add(w(C3((-1.35, -1.55, .1), (-.75, -2.25, .72), (0, -2.45, .92), (.75, -2.25, .72), (1.35, -1.55, .1)), .24), .14), v.add(w(C3((-1.35, -1.50, -.05), (-.80, -2.15, -.78), (0, -2.35, -1.02), (.80, -2.15, -.78), (1.35, -1.50, -.05)), .24), .14)
    v.cut(e((0, -2.35, -.03), (1.02, 1.0, .78)), .08), v.cut(v.rody(0, 0, .50, -9, 9), .05), v.cut(v.rody(0, 0, .74, -.15, 9), .03)
    v.add(v.eggs((.92, -1.80, 1.02), (.23, .23, .23)), .08), v.cut(v.eggs((1.0, -2.0, 1.06), (.06, .09, .15)), .02)
    v.add(v.meet(np.broadcast_to(.09 + .05 * (1.6 - v.Z) - np.abs(v.X), v.F.shape), e((0, -.75, 1.25), (.5, .95, .70)), .04), .10)
    for s in (1, -1):
        for k in range(4):
            _wrinkle(v, ((s * (.95 + .06 * k), -1.35 + .24 * k, -.98), (s * (1.36 - .02 * k), -1.30 + .24 * k, -.35), (s * (1.36 - .02 * k), -1.25 + .24 * k, .35)), .06)
    return _out(v.mesh())


def gill_muzzle_teeth(vox=.026):
    v = Clay((-1.4, 1.4), (-2.85, -1.2), (-1.2, 1.1), vox)
    for k in range(20):
        a = 2 * math.pi * (k + .5) / 20
        c, s = math.cos(a), math.sin(a)
        y = -2.38 + .55 * c * c
        for row, L in ((0, .30), (1, .22)):
            R = np.array([1.05, .86]) * (1 - .10 * row)
            v.add(v.worm([(R[0] * c, y + .28 * row, R[1] * s), ((R[0] - L) * c, y - .12 + .28 * row, max(.0, R[1] - L) * s)], [.105, .014]), .0)
    v.cut(v.rody(0, 0, .52, -9, 9))
    return _out(v.mesh())


def gill_band():
    return join([bush([(-.55, .96), (-.55, 1.10), (.10, 1.10), (.10, .96)])] + [at(turned([(0, 0), (0, .15), (.10, .15), (.13, .10), (.13, 0)], axis='z', n=6), (-.22, 1.08 * math.cos(a), 1.08 * math.sin(a)), (math.degrees(-(math.pi / 2 - a)), 0, 0)) for a in np.arange(6) * math.pi / 3])


def eye_sight(vox=.022):
    """Top: an iron foot and a ring of teeth; the eye in the ring looks where you should (eye_teeth, eye_ball)."""
    v = Clay((-1.5, 1.5), (-1.35, 1.35), (-.02, 2.95), vox)
    c = 1.62
    v.add(v.box((-1.35, 1.35), (-.58, .58), (0, .28), .06)), v.add(v.box((-.32, .32), (-.40, .40), (.15, .85), .08), .12)
    r = np.hypot(v.Y, v.Z - c)
    v.add(np.broadcast_to(.17 - np.hypot(r - 1.0, v.X), v.F.shape), .10)
    v.add(np.broadcast_to(.09 - np.hypot(r - 1.0, np.abs(v.X) - .16), v.F.shape), .04)
    for x in (-1.0, 1.0):
        v.add(v.egg((x, 0, .28), (.17, .17, .11)), .02), v.cut(v.box((x - .2, x + .2), (-.03, .03), (.34, .6)), .01)
    v.F = np.minimum(v.F, np.broadcast_to(v.Z, v.F.shape)).astype(np.float32)
    return v.mesh()


def eye_teeth():
    v = Clay((-.3, .3), (-1.1, 1.1), (.5, 2.75), .020)
    for a in np.radians([40, 90, 140, 180, 0, 220, 320]):
        c, s = math.cos(a), math.sin(a)
        L = .52 if s < .9 else .34
        v.add(v.worm([(0, .92 * c, 1.62 + .92 * s), (0, (.92 - L * .6) * c, 1.62 + (.92 - L * .6) * s), (0, (.92 - L) * c, 1.62 + (.92 - L) * s)], [.115, .085, .012]))
    return v.mesh()


def eye_ball():
    """The bead at the bottom, wet and red; the top of it is the point of aim."""
    return at(ball((0, 0, 0), .26, 20), (0, 0, 1.02))


def jar_lamp():
    """Side: a specimen jar in an iron cage. The brine glows; what is in it does not like the light (jar_lamp_brine, jar_lamp_brain)."""
    v = Clay((-1.0, 1.0), (-.02, 1.2), (-1.3, 1.3), .028)
    v.add(v.box((-.62, .62), (0, .25), (-1.15, 1.15), .06)), v.add(v.box((-.25, .25), (.1, .8), (-.95, -.6), .06), .06), v.add(v.box((-.25, .25), (.1, .8), (.62, .95), .06), .06)
    for z in (-.95, .95):
        v.add(v.egg((.42, .26, z), (.09, .07, .09)), .01), v.add(v.egg((-.42, .26, z), (.09, .07, .09)), .01)
    return join([at(brain_jar(), (0, 1.50, 0), scale=.92), v.mesh()])


def jar_lamp_brine():
    return at(jar_glass_full(), (0, 1.50, 0), scale=.92)


def jar_glass_full():
    """The jar's glass to the brine's top, with the brain standing out of it."""
    return turned([(-1.35, 0), (-1.35, 1.02), (.18, 1.02), (.22, .98), (.22, 0)], axis='z', n=64)


def jar_lamp_brain():
    return at(jar_brain(), (0, 1.50, .30), scale=.92)


def cryo_under(vox=.030):
    """Under the barrel: the frost gun's works cut down to a tube: three vials lying in a clamp, a nozzle white with ice (cryo_under_vials)."""
    v = Clay((-3.3, 4.2), (-1.35, 1.35), (-2.75, .02), vox)
    c = -1.35
    v.add(v.box((-2.9, 2.0), (-.75, .75), (-1.95, -.55), .14))
    for x in (-1.9, 1.1):
        v.add(v.box((x - .42, x + .42), (-.46, .46), (-.8, 0), .06), .08)
    v.add(v.rodx(0, c, .55, 1.8, 3.6, .05), .05), v.add(v.rodx(0, c, .72, 3.15, 3.95, .08), .05)
    for x in (2.2, 2.5, 2.8):
        v.add(v.rodx(0, c, .68, x - .06, x + .06, .02), .01)
    v.cut(v.rodx(0, c, .34, 1.4, 9), .05)
    for k in range(6):
        a = 2 * math.pi * k / 6
        v.cut(v.worm([(3.55, .5 * math.cos(a), c + .5 * math.sin(a)), (3.55, 1 * math.cos(a), c + 1 * math.sin(a))], .10), .02)
    v.add(v.box((-3.15, -2.8), (-.5, .5), (-1.75, -.8), .06), .03)
    return join([v.mesh()] + [p for s in (1, -1) for k in range(3) for p in _caps((-2.30 + 1.25 * k, s * .82, -2.05), (-1.80 + 1.25 * k, s * .82, -.62), .28)])


def cryo_under_vials():
    out = []
    for s in (1, -1):
        for k in range(3):
            a, b = np.array([-2.30 + 1.25 * k, s * .82, -2.05]), np.array([-1.80 + 1.25 * k, s * .82, -.62])
            out.append(tube([a, (a + b) / 2, b], .285, 24))
    v = Clay((-3.3, -3.0), (-.45, .45), (-1.7, -.9), .024)
    v.add(v.box((-3.19, -3.05), (-.36, .36), (-1.38, -1.05), .03))
    return join(out + [v.mesh()])


def gut_feed(vox=.034):
    """Magazine: a sack of gut that has got hold of the magazine and keeps the rounds warm. There are more in it than you put there (gut_brass)."""
    v = Clay((-2.5, 2.5), (-1.95, 1.95), (-3.3, 1.25), vox)
    v.add(v.egg((-.1, 0, -1.55), (1.95, 1.35, 1.35))), v.add(v.box((-1.72, 1.72), (-1.0, 1.0), (-1.4, .55), .30), .30)
    rng = np.random.default_rng(5)
    for s in (1, -1):
        for k in range(4):
            z = -2.45 + .62 * k
            q = C3((-1.75 + .1 * k, s * .95, z + .1), (-.7, s * (1.32 + .05 * (k == 1)), z - .10), (.5, s * 1.36, z + .12), (1.65, s * .95, z))
            v.add(v.worm(q, .27 + .035 * np.sin(np.linspace(0, 22, len(q)))), .06)
        for k in range(4):                                                                                 # fingers of it up the magazine
            x = -1.25 + .82 * k + rng.uniform(-.1, .1)
            v.add(v.worm(C3((x, s * 1.02, .2), (x + .08, s * 1.02, .72), (x - .05, s * .92, .95 + .22 * (k % 2))), np.linspace(.24, .09, 15)), .10)
    for x in (-1.75, 1.75):
        v.add(v.worm(C3((x, .3, -.9), (x * 1.08, 0, -.1), (x, -.2, .85)), np.linspace(.26, .10, 15)), .10)
    v.cut(v.box((-1.42, 1.42), (-.74, .74), (-.35, 9), .15), .05)
    v.cut(v.egg((.35, 1.60, -1.50), (.62, .40, .42)), .08)                                                  # it is torn there: look in
    return v.mesh()


def gut_brass():
    from ...kit.bin import cartridge
    rng = np.random.default_rng(2)
    return join([at(cartridge(.17, .14, .13, .80, .30, nose='round')[0], (.0 + .13 * k + rng.uniform(-.04, .04), .85 + rng.uniform(0, .22), -1.72 + .12 * (k % 4)), (0, rng.uniform(-30, 30), rng.uniform(-40, 40))) for k in range(8)])


def crawl_charm(vox=.022):
    """Charm: a hand on a chain, still looking for something to hold (crawl_chain)."""
    v = Clay((-1.5, 1.7), (-1.35, .85), (-1.95, 1.75), .034)
    _hand(v)
    v.cut(v.egg((.02, .22, 1.80), (.34, .32, .20)), .05)
    return at(v.mesh(), (0, 0, -1.62), scale=.52)


def crawl_chain():
    from ...kit.bin import chain
    return join([chain([(0, .06, 0), (0, .10, -.78)], .30, .042), at(bush([(-.05, .235), (-.05, .285), (.05, .285), (.05, .235)], 'z', n=32), (.01, .11, -.88))])


# name: (its solid, its material on the sheet, ice on it 0..1)
SHEET = dict(eating_door=(eating_door, 'base_plate', 0), sewn_cannon=(lambda: at(sewn_cannon(), turn=(0, 0, -30)), 'cannon_steel', 0), pod_walker=(pod_walker, 'sick_hide', 0), crawler=(crawler, 'pale_skin', 0), brain_jar=(brain_jar, 'cannon_steel', 0), gill_jaw=(gill_jaw, 'sick_hide', 0),
             shoulder_mortar=(lambda: at(shoulder_mortar(), turn=(0, 0, -25)), 'cannon_steel', 0), cryo_rack=(cryo_rack, 'uac_black', .55), arc_fork=(lambda: at(arc_fork(), turn=(0, 0, -35)), 'uac_black', 0), fuel_bottle=(fuel_bottle, 'tank_red', 0), toxic_drum=(toxic_drum, 'cannon_steel', 0), iron_pineapple=(iron_pineapple, 'base_plate', 0),
             back_rail=(back_rail, 'door_tooth', 0), frozen_door=(eating_door, 'base_plate', .8))
WITH = dict(eating_door=[('door_flesh', door_flesh, 'graft_meat'), ('door_teeth3', door_teeth3, 'door_tooth'), ('door_ball', door_ball, 'door_eye')], sewn_cannon=[('sewn_arm', lambda: at(sewn_arm(), turn=(0, 0, -30)), 'sick_hide'), ('sewn_pipe', lambda: at(sewn_pipe(), turn=(0, 0, -30)), 'uac_black')],
            pod_walker=[('walker_legs', walker_legs, 'cannon_steel'), ('walker_glow', walker_glow, 'nuke_slime')], crawler=[('crawler_brain', crawler_brain, 'grey_brain'), ('crawler_wire', crawler_wire, 'cannon_steel')], brain_jar=[('jar_brine', jar_glass_full, 'jar_brine'), ('jar_brain', lambda: at(jar_brain(), (0, 0, .33)), 'grey_brain')],
            gill_jaw=[('gill_teeth', gill_teeth, 'door_tooth')], shoulder_mortar=[('mortar_bone', lambda: at(mortar_bone(), turn=(0, 0, -25)), 'door_tooth'), ('mortar_load', lambda: at(mortar_load(), turn=(0, 0, -25)), 'tank_red')], cryo_rack=[('cryo_vials', cryo_vials, 'cryo_glow')], arc_fork=[('arc_glow', lambda: at(arc_glow(), turn=(0, 0, -35)), 'cryo_glow')],
            fuel_bottle=[('fuel_iron', fuel_iron, 'uac_black')], toxic_drum=[('drum_slime', drum_slime, 'nuke_slime')], iron_pineapple=[('pineapple_pin', pineapple_pin, 'cannon_steel')], back_rail=[('rail_bolts', rail_bolts, 'uac_black')],
            frozen_door=[('frozen_flesh', door_flesh, 'frozen_meat'), ('frozen_teeth', door_teeth3, 'door_tooth'), ('frozen_ball', door_ball, 'cryo_glow')])
ATTACH = dict(
    GillJaw=dict(tag='Gill Jaw', place='muzzle', size=2, does=dict(hurt=1.10, kick=.90, long=2.6), parts=[('head', gill_muzzle, 'sick_hide', 0.0), ('teeth', gill_muzzle_teeth, 'door_tooth', 0.0), ('band', gill_band, 'cannon_steel', 0.0)]),
    DoorEye=dict(tag='Door Eye', place='top', size=1, does=dict(sight=(0, 0, 1.28)), parts=[('ring', eye_sight, 'uac_black', 0.0), ('teeth', eye_teeth, 'door_tooth', 0.0), ('eye', eye_ball, 'door_eye', 0.0)]),
    JarLamp=dict(tag='Specimen Lamp', place='side', size=2, does=dict(light=1), parts=[('cage', jar_lamp, 'uac_black', 0.0), ('brine', jar_lamp_brine, 'jar_brine', 0.0), ('brain', jar_lamp_brain, 'grey_brain', 0.0)]),
    CryoTube=dict(tag='Cryo Tube', place='under', size=2, does=dict(fires='FrostPlasma', ammo='FrostAmmo', use=1, wait=20), parts=[('body', cryo_under, 'uac_black', .55), ('vials', cryo_under_vials, 'cryo_glow', 0.0)]),
    GutFeed=dict(tag='Gut Feed', place='magazine', size=2, does=dict(more=25), parts=[('sack', gut_feed, 'graft_meat', 0.0), ('brass', gut_brass, 'brass', 0.0)]),
    Crawler=dict(tag='Hand on a Chain', place='charm', size=1, does={}, parts=[('hand', crawl_charm, 'pale_skin', 0.0), ('chain', crawl_chain, 'cannon_steel', 0.0)]))
