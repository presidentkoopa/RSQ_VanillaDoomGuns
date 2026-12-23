"""Back to Saturn X, episode two: its own fittings: the older town, under the town. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def _cane(p, l, r, turn=(0, 0, 0), n=20, tip=None):
    """A length of bamboo standing up from p: joints, and open at the top unless it has a tip."""
    P = [(0, 0), (0, r)]
    z = .55
    while z < l - .2:
        P += [(z - .05, r), (z - .02, r * 1.12), (z + .02, r * 1.12), (z + .05, r * .97)]
        z += .72
    P += [(l, r), (l, r * .72), (l - .30, r * .70), (l - .30, 0)] if tip is None else [(l - tip, r), (l, .012)]
    return at(turned(P, (0, 0, 0), 'z', n), p, turn)


def cane_screen():
    """BAMBB12: a wall of it. You can hear through, not see through (screen_ties)."""
    out = [_cane((-1.45 + .36 * k, .02 * (k % 2), -1.95 + .05 * ((k * 7) % 3)), 3.85 + .10 * ((k * 5) % 3), .175) for k in range(9)]
    out += [_cane((-1.85, -.30, z), 3.7, .13, (0, 90, 0)) for z in (-1.15, 1.15)]
    return join(out)


def screen_ties():
    out = []
    for z in (-1.15, 1.15):
        for k in range(9):
            x = -1.45 + .36 * k
            for s in (1, -1):
                out.append(tube([(x + s * .15, -.46, z + .15), (x, -.475, z), (x - s * .15, -.46, z - .15)], .035, 7))
            out.append(tube([(x + .15 * math.cos(a) * 1.35, -.16 + .30 * math.sin(a), z + .15) for a in L(0, TAU, 20, endpoint=False)], .03, 6, close=True))
    return join(out)


def pit_spikes():
    """Under every third floor (pit_frame)."""
    rng, out = np.random.default_rng(6), []
    for i in range(4):
        for j in range(3):
            l = rng.uniform(2.3, 3.2)
            out.append(_cane((-1.2 + .8 * i, -.75 + .75 * j, -1.45), l, .19, (rng.uniform(-9, 9), rng.uniform(-9, 9), 0), 18, tip=.75))
    return join(out)


def pit_frame():
    v = Mud((-1.95, 1.95), (-1.5, 1.5), (-2.0, -1.0), .036)
    v.add(v.box((-1.75, 1.75), (-1.28, 1.28), (-1.85, -1.20), .06)).cut(v.box((-1.48, 1.48), (-1.02, 1.02), (-1.45, 9), .05), .03)
    return rough(v, 3, .036, (2, 6)).mesh()


def face_stone(vox=.036):
    """SLABADOR (face_eyes)."""
    v = Mud((-2.1, 2.1), (-1.0, .8), (-2.1, 2.1), vox)
    v.add(v.rody(0, 0, 1.92, -.15, .62, .06)).add(v.meet(v.hoop((0, -.15, 0), 1.70, .15, 'y'), v.F * 0 + 9), .03)
    for k in range(20):
        a = TAU * k / 20
        v.cut(v.worm([(1.54 * math.cos(a), -.32, 1.54 * math.sin(a)), (1.90 * math.cos(a), -.26, 1.90 * math.sin(a))], .06), .03)
    v.add(v.egg((0, -.05, .02), (1.02, .72, 1.30)), .10)
    for s in (1, -1):
        v.add(v.worm(C3((s * .08, -.74, .42), (s * .46, -.74, .56), (s * .84, -.44, .40)), .12), .08).cut(v.egg((s * .42, -.76, .22), (.28, .22, .14)), .05)
        v.add(v.egg((s * .56, -.46, -.22), (.28, .20, .24)), .12).add(v.egg((s * 1.02, -.18, .10), (.16, .20, .40)), .06)
        v.cut(v.egg((s * .11, -.98, -.16), (.055, .10, .05)), .02)
    v.add(v.hull([(-.10, -.66, .40), (.10, -.66, .40), (-.26, -.96, -.14), (.26, -.96, -.14), (-.24, -.6, -.24), (.24, -.6, -.24)]), .06)
    v.cut(v.box((-.44, .44), (-9, -.52), (-.78, -.52), .03), .03)
    for k in range(5):
        v.add(v.box((-.40 + .165 * k, -.265 + .165 * k), (-.66, -.4), (-.75, -.55), .02), .01)
    for x in (-.30, 0, .30):
        v.cut(v.worm([(x, -.72, .82), (x * .9, -.60, 1.08)], .05), .03)
    return rough(v, 5, .030).mesh()


def face_eyes():
    v = Mud((-.8, .8), (-.75, -.35), (.0, .42), .024)
    return v.add(v.eggs((.42, -.54, .22), (.23, .12, .11))).mesh()


def breath_arch(vox=.036):
    """MARBDK52 (arch_ribs, arch_meat)."""
    v = Mud((-1.75, 1.75), (-.75, .85), (-2.2, 2.25), vox)
    q = lambda w, h: [(-w, -2.4), (-w, .35)] + [(-w + 2 * w * t, .35 + h * (1 - abs(2 * t - 1) ** 1.9)) for t in L(0, 1, 30)] + [(w, .35), (w, -2.4)]
    v.add(v.plate(q(1.55, 1.72), .36, .05, y=.15)).cut(v.plate(q(1.12, 1.36), 9, .02), .02)
    v.F = np.minimum(v.F, v.Z + 2.05).astype(np.float32)
    P = [(x, z) for x, z in q(1.32, 1.52) if z > -2.1]
    v.add(v.worm(np.array([(x, -.24, z) for x, z in [(-1.32, -2.0)] + P + [(1.32, -2.0)]]), .10), .03)
    for k in range(5):
        z = -1.65 + .52 * k
        for s in (1, -1):
            v.cut(v.box(sorted((s * 1.14, s * 1.56)), (-.24, 9), (z - .02, z + .02)), .01)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.0, s * 1.66)), (-.38, .55), (-2.08, -1.72), .04), .02)
    return rough(v, 7, .024).mesh()


def arch_ribs():
    v = Mud((-1.25, 1.25), (-.40, .45), (-2.05, 1.65), .034)
    for k in range(10):
        z, w = 1.28 - .33 * k, min(1.05, .42 + .20 * k)
        for s in (1, -1):
            v.add(v.worm(C3((s * .10, .12, z), (s * w * .5, -.20, z + .10), (s * w * .92, -.16, z - .06), (s * w * 1.06, .12, z - .30)), (.10, .095, .06)), .02)
        v.add(v.egg((0, .02, z), (.15, .16, .13)), .02).add(v.worm([(0, -.05, z), (0, -.28, z - .06)], (.07, .02)), .03)
    return v.mesh()


def arch_meat():
    v = Mud((-1.25, 1.25), (.05, .55), (-2.1, 1.8), .036)
    q = [(-1.16, -2.02), (-1.16, .35)] + [(-1.16 + 2.32 * t, .35 + 1.40 * (1 - abs(2 * t - 1) ** 1.9)) for t in L(0, 1, 30)] + [(1.16, .35), (1.16, -2.02)]
    v.add(v.plate(q, .10, .02, y=.30))
    rng = np.random.default_rng(9)
    for _ in range(26):
        v.add(v.egg((rng.uniform(-1, 1), .24, rng.uniform(-1.9, 1.1)), (rng.uniform(.14, .3), .10, rng.uniform(.10, .2))), .08)
    v.F = np.minimum(v.F, v.side(q)[:, None, :]).astype(np.float32)
    return v.mesh()


def glass_lantern(vox=.032):
    """GLASSA04 (lantern_panes, lantern_hook)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-1.8, 1.75), vox)
    O = lambda z, r: [(r * math.cos(TAU * (k + .5) / 6), r * math.sin(TAU * (k + .5) / 6), z) for k in range(6)]
    v.add(v.hull(O(-1.60, .70) + O(-1.42, .98) + O(-1.22, .98))).add(v.hull(O(.98, .98) + O(1.10, 1.08) + O(1.50, .40) + O(1.60, .22)))
    v.add(v.hull(O(-1.72, .30) + O(-1.55, .45)))
    for k in range(6):
        a, b2 = TAU * (k + .5) / 6, TAU * (k + 1.5) / 6
        p, q = np.array((.90 * math.cos(a), .90 * math.sin(a))), np.array((.90 * math.cos(b2), .90 * math.sin(b2)))
        v.add(v.worm([(*p, -1.25), (*p, 1.0)], .075), .02)
        m = (p + q) / 2
        for z0, z1 in ((-1.25, -.20), (1.0, -.05)):
            v.add(v.worm([(*(p * .7 + q * .3), z0), (*m, z1), (*(p * .3 + q * .7), z0)], .035), .01)
        v.add(v.worm([(*p, -.12), (*q, -.12)], .04), .01)
        v.add(v.worm(C3((1.08 * math.cos(a), 1.08 * math.sin(a), 1.08), (1.20 * math.cos(a), 1.20 * math.sin(a), 1.20), (1.10 * math.cos(a), 1.10 * math.sin(a), 1.36)), (.06, .012)), .02)
    return v.mesh()


def lantern_panes():
    v = Mud((-.95, .95), (-.95, .95), (-1.35, 1.1), .034)
    v.add(v.hull([(.84 * math.cos(TAU * (k + .5) / 6), .84 * math.sin(TAU * (k + .5) / 6), z) for k in range(6) for z in (-1.24, 1.0)]))
    return v.mesh()


def lantern_hook():
    return join([at(ring(.26, .06), (0, 0, 1.80)), chain([(0, 0, 2.05), (0, 0, 2.75)], .36, .055)])


def spark_well(vox=.036):
    """The fountain. Do not drink (well_sparks, well_fire)."""
    v = Mud((-1.9, 1.9), (-1.9, 1.9), (-1.9, .15), vox)
    O = lambda z, r: [(r * math.cos(TAU * (k + .5) / 8), r * math.sin(TAU * (k + .5) / 8), z) for k in range(8)]
    v.add(v.hull(O(-1.8, 1.35) + O(-1.5, 1.35))).add(v.hull(O(-1.5, 1.05) + O(-.55, 1.15))).add(v.hull(O(-.60, 1.55) + O(-.45, 1.68) + O(-.10, 1.68) + O(.0, 1.60)))
    v.cut(v.lathe([(-.42, 1.05), (-.1, 1.32), (9, 1.32)]), .04)
    for k in range(8):
        a = TAU * k / 8
        c, s = math.cos(a), math.sin(a)
        v.cut(v.hull([(r * c - w * s, r * s + w * c, z) for r in (.95, 1.4) for w, z in ((-.26, -1.32), (.26, -1.32), (.26, -.72), (-.26, -.72))]), .02).add(v.egg((.96 * c, .96 * s, -1.02), (.17, .17, .20)), .03)
    return rough(v, 11, .026).mesh()


def well_sparks():
    rng, out = np.random.default_rng(5), []

    def grow(p, d, n, r):
        P = [p]
        for _ in range(5):
            d = d + rng.normal(0, .26, 3) + (0, 0, .06)
            d = d / np.linalg.norm(d)
            p = p + d * .17
            P.append(p)
        out.append(tube(np.array(P), L(r, r * .62, len(P)), 7))
        if n:
            for _ in range(2):
                e = d + rng.normal(0, .55, 3)
                grow(p, e / np.linalg.norm(e), n - 1, r * .62)
        else:
            out.append(ball(tuple(p + d * .05), .035, 8))
    for k in range(5):
        a = TAU * k / 5
        grow(np.array((.32 * math.cos(a), .32 * math.sin(a), -.35)), np.array((.25 * math.cos(a), .25 * math.sin(a), 1.0)), 2, .085)
    return join(out)


def well_fire():
    return turned([(-.45, 0), (-.45, 1.05), (-.30, 1.22), (-.26, 1.2), (-.24, 0)], (0, 0, 0), 'z', 40)


def boss_plate(vox=.036):
    """COPRB47 (boss_lamps)."""
    v = Mud((-1.85, 1.85), (-.65, .55), (-1.85, 1.85), vox)
    v.add(v.box((-1.7, 1.7), (-.12, .42), (-1.7, 1.7), .05))
    for x in (-.86, .86):
        for z in (-.86, .86):
            v.add(v.rody(x, z, .72, -.24, .1, .05), .03).cut(v.rody(x, z, .46, -9, -.10), .03).add(v.meet(v.hoop((x, -.24, z), .56, .075, 'y'), v.F * 0 + 9), .02)
            for k in range(8):
                a = TAU * (k + .5) / 8
                v.add(v.egg((x + .66 * math.cos(a), -.25, z + .66 * math.sin(a)), (.045, .04, .045)))
    v.cut(v.box((-.025, .025), (-9, -.08), (-9, 9)), .01).cut(v.box((-9, 9), (-9, -.08), (-.025, .025)), .01).add(v.egg((0, -.14, 0), (.17, .10, .17)), .02)
    return rough(v, 13, .014).mesh()


def boss_lamps():
    out = []
    for x in (-.86, .86):
        for z in (-.86, .86):
            v, f, b = ball((0, 0, 0), 1, 22)
            out.append((v * np.array((.44, .30, .44), np.float32) + np.array((x, -.10, z), np.float32), f, b))
    return join(out)


def lit_head(vox=.030):
    """SKULBLU: on a post outside every door. The colour is the key (head_post)."""
    v = Mud((-1.0, 1.0), (-1.0, .95), (-.95, 1.45), vox)
    v.add(v.egg((0, .05, .55), (.80, .80, .72))).add(v.hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((.46, -.66, .15), (.42, .1, .15), (.32, -.62, -.62), (.28, .0, -.58))]), .15)
    for s in (1, -1):
        v.add(v.worm(C3((s * .05, -.76, .50), (s * .36, -.80, .62), (s * .70, -.44, .50)), .10), .06).add(v.worm(C3((s * .30, -.68, .04), (s * .60, -.46, .08), (s * .76, -.05, .28)), .10), .06)
        v.cut(v.egg((s * .32, -.78, .32), (.23, .34, .18)), .05).cut(v.egg((s * .065, -.84, .04), (.05, .2, .11)), .02)
    v.cut(v.box((-.34, .34), (-9, -.46), (-.36, -.33), .01), .01)
    for x in L(-.24, .24, 5):
        v.cut(v.box((x - .014, x + .014), (-9, -.50), (-.56, -.12), .005), .01)
    return v.mesh()


def head_post():
    v = Mud((-1.15, 1.15), (-1.1, 1.1), (-2.45, .6), .034)
    v.add(v.lathe([(-2.35, .78), (-2.18, .84), (-2.0, .62), (-1.8, .26), (-.95, .22), (-.80, .42), (-.62, .48)])).cut(v.lathe([(-.68, .32), (9, .32)]), .03)
    for k in range(5):
        a = TAU * k / 5 + TAU / 20
        v.add(v.worm(C3((.40 * math.cos(a), .40 * math.sin(a), -.78), (.98 * math.cos(a), .98 * math.sin(a), -.40), (.92 * math.cos(a), .92 * math.sin(a), .35)), (.10, .02)), .05)
        v.add(v.worm(C3((.24 * math.cos(a), .24 * math.sin(a), -1.2), (.52 * math.cos(a), .52 * math.sin(a), -1.05), (.62 * math.cos(a), .62 * math.sin(a), -.82)), (.07, .01)), .03)
    return rough(v, 17, .014).mesh()


# ================================================================ on a gun
def cane_brake():
    """Muzzle: three hands of it, burnt hard at the end."""
    return bush([(.1, .50), (.1, .76), (.85, .75), (.92, .86), (1.02, .86), (1.09, .74), (2.35, .73), (2.42, .84), (2.52, .84), (2.59, .72), (3.8, .71), (3.86, .66), (3.86, .54), (3.7, .50)], n=56)


def brake_cord():
    out = []
    for x0 in (.22, 1.55, 3.05):
        out += [tube([(x0 + .085 * k, .77 * math.cos(a), .77 * math.sin(a)) for a in L(0, TAU, 44, endpoint=False)], .048, 7, close=True) for k in range(5)]
    return join(out)


def lead_sight():
    """Top: a round window off the stair. One pane is out, so you can see him."""
    v = Mud((-.95, .95), (-1.15, 1.15), (-.05, 2.6), .030)
    v.add(v.box((-.78, .78), (-.50, .50), (0, .34), .05)).add(v.hull([(x, y, z) for x in (-.18, .18) for y, z in ((-.44, .3), (.44, .3), (.30, .72), (-.30, .72))]), .04)
    v.add(v.rodx(0, 1.52, 1.0, -.16, .16, .04), .02).cut(v.rodx(0, 1.52, .82, -9, 9), .02).add(v.meet(v.hoop((0, 0, 1.52), .42, .05, 'x'), v.F * 0 + 9))
    for k in range(6):
        a = TAU * k / 6 + .3
        v.add(v.worm([(0, .42 * math.cos(a), 1.52 + .42 * math.sin(a)), (0, .86 * math.cos(a), 1.52 + .86 * math.sin(a))], .04), .01)
    return rough(v, 19, .008).mesh()


def sight_panes():
    v = Mud((-.12, .12), (-.9, .9), (.6, 2.45), .024)
    v.add(v.rodx(0, 1.52, .85, -.030, .030)).cut(v.rodx(0, 1.52, .40, -9, 9))
    return v.mesh()


def sight_dot():
    return join([tube([(0, .36 * c, 1.52 + .36 * s), (0, .10 * c, 1.52 + .10 * s)], .016, 6) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [ball((0, 0, 1.52), .035, 8)])


_LN = dict(to=(0, .62, 0), turn=(0, 90, 0), scale=.56)


def side_lantern():
    """Side: off its chain, lying down, still lit."""
    v = Mud((-.95, .95), (-.05, .6), (-.4, .4), .030)
    v.add(v.box((-.62, .62), (0, .20), (-.30, .30), .04))
    for x in (-.42, .42):
        v.add(v.box((x - .09, x + .09), (.1, .30), (-.24, .24), .04), .03)
    return join([v.mesh(), at(glass_lantern(), **_LN)])


def side_panes():
    return at(lantern_panes(), **_LN)


def pit_stake():
    """Under: out of the floor. You were lucky once."""
    return join([_cane((.5, 0, -.92), 6.6, .30, (0, 90, 0), 26, tip=1.7)] + [_cane((.7, s * .30, -.66), 4.5 - .5 * s, .17, (0, 90, 0), 20, tip=.9) for s in (1, -1)])


def stake_cord():
    v = Mud((-.05, 3.4), (-.6, .6), (-.5, .08), .032)
    v.add(v.box((.2, 3.2), (-.36, .36), (-.34, 0), .05))
    out = [v.mesh()]
    for x0 in (.75, 2.3):
        out += [tube([(x0 + .11 * k, .53 * math.cos(a), -.66 + .62 * math.sin(a) * (1.0 if math.sin(a) < 0 else .62)) for a in L(0, TAU, 40, endpoint=False)], .058, 8, close=True) for k in range(5)]
    return join(out)


def rib_mag():
    """Magazine: put your hand on it. In. Out."""
    v = Mud((-1.2, 1.2), (-.95, .95), (-4.1, .1), .034)
    v.add(v.box((-.74, .74), (-.44, .44), (-.75, 0), .05)).add(v.box((-.92, .92), (-.60, .60), (-.95, -.62), .06), .03).add(v.box((-.86, .86), (-.56, .56), (-3.98, -3.70), .08), .02)
    v.add(v.worm([(0, .52, -.8), (0, .52, -3.8)], .13), .03)
    for k in range(7):
        z = -1.12 - .37 * k
        for s in (1, -1):
            v.add(v.worm(C3((0, .54, z), (s * .72, .46, z + .06), (s * .92, -.10, z - .02), (s * .52, -.60, z - .16), (s * .10, -.66, z - .20)), (.095, .10, .05)), .02)
    v.add(v.worm([(0, -.66, -1.25), (0, -.66, -3.55)], .075), .03)
    return v.mesh()


def mag_meat():
    v = Mud((-1.0, 1.0), (-.8, .8), (-3.9, -.7), .034)
    v.add(v.egg((0, -.02, -2.25), (.74, .48, 1.50)))
    rng = np.random.default_rng(4)
    for _ in range(18):
        a, z = rng.uniform(0, TAU), rng.uniform(-3.3, -1.2)
        v.add(v.egg((.60 * math.cos(a), .38 * math.sin(a), z), (.18, .16, .24)), .08)
    return v.mesh()


_hang = lambda p: at(p, (.05, 0, -1.95), (0, 6, 180), scale=.42)


def tiny_face():
    """It has not opened yet."""
    return _hang(face_stone())


def tiny_eyes():
    return _hang(face_eyes())


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.02, 0, -1.22)], .26, .035)])


SHEET = dict(cane_screen=(cane_screen, 'cane_tan', 0), pit_spikes=(pit_spikes, 'cane_green', 0), face_stone=(face_stone, 'slab_olive', 0), breath_arch=(breath_arch, 'slab_black', 0), glass_lantern=(glass_lantern, 'thorn_iron', 0), spark_well=(spark_well, 'slab_pale', 0), boss_plate=(boss_plate, 'copper_green', 0), lit_head=(lit_head, 'ghost_blue', 0))
WITH = dict(cane_screen=[('screen_ties', screen_ties, 'board_black')], pit_spikes=[('pit_frame', pit_frame, 'slab_olive')], face_stone=[('face_eyes', face_eyes, 'ghost_gold')], breath_arch=[('arch_ribs', arch_ribs, 'old_rib'), ('arch_meat', arch_meat, 'rib_meat')], glass_lantern=[('lantern_panes', lantern_panes, 'lead_gold'), ('lantern_hook', lantern_hook, 'thorn_iron')], spark_well=[('well_sparks', well_sparks, 'ghost_gold'), ('well_fire', well_fire, 'spark_root')],
            boss_plate=[('boss_lamps', boss_lamps, 'ghost_gold')], lit_head=[('head_post', head_post, 'thorn_iron')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    CaneBrake=dict(tag='Burnt Hard', place='muzzle', size=2, does=dict(hurt=1.1, kick=.85, long=3.9), parts=[('cane', cane_brake, 'cane_tan', 0.0), ('cord', brake_cord, 'board_black', 0.0)]),
    LeadSight=dict(tag='One Pane Out', place='top', size=2, does=dict(sight=(0, 0, 1.52)), parts=[('lead', lead_sight, 'thorn_iron', 0.0), ('panes', sight_panes, 'lead_red', 0.0), ('dot', sight_dot, 'ghost_gold', 0.0)]),
    StairLantern=dict(tag='Off Its Chain', place='side', size=2, does=dict(light=1), parts=[('frame', side_lantern, 'thorn_iron', 0.0), ('panes', side_panes, 'lead_gold', 0.0)]),
    PitStake=dict(tag='Every Third Floor', place='under', size=3, does=dict(blade=95), parts=[('cane', pit_stake, 'cane_green', 0.0), ('cord', stake_cord, 'board_black', 0.0)]),
    RibMag=dict(tag='In. Out.', place='magazine', size=2, does=dict(more=45), parts=[('ribs', rib_mag, 'old_rib', 0.0), ('meat', mag_meat, 'rib_meat', 0.0)]),
    TinyFace=dict(tag='Not Yet', place='charm', size=1, does={}, parts=[('stone', tiny_face, 'slab_olive', 0.0), ('eyes', tiny_eyes, 'ghost_gold', 0.0), ('chain', tiny_ring, 'thorn_iron', 0.0)]))
