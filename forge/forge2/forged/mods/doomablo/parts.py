"""doomablo's own fittings: what drops, what you drink, what you read, and what you leave behind on three legs. Only this mod's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, coil, crystal, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)


def lens(c, r, deep=.5, out=.0):
    """A round of glass facing you, let into a hole."""
    P = [(-r * deep * math.cos(t) - out, r * math.sin(t)) for t in L(0, math.pi / 2, 10)]
    return turned(P + [(.12, r), (.12, 0)], c, 'y', 36)


# ================================================================ what you drink
def flask_big():
    """FSKBA0: a squat one, wider than it is tall (big_glass is what is in it)."""
    P = spline([(-1.45, .95), (-1.32, 1.42), (-.80, 1.78), (-.15, 1.72), (.36, 1.18), (.62, .62), (.78, .46)], 6)
    return turned(np.vstack([[(-1.47, 0)], P, [(.80, 0)]]), (0, 0, 0), 'z', 64)


def flask_brass():
    """Stopper, collar, foot and a net of wire to stop it going off in the bag."""
    out = [turned([(.66, .48), (.70, .66), (.80, .72), (.92, .66), (.98, .50), (1.02, .40), (1.16, .36), (1.26, .52), (1.40, .60), (1.52, .50), (1.60, .28), (1.78, .24), (1.92, .30), (2.06, .20), (2.12, 0)], (0, 0, 0), 'z', 40), turned([(-1.62, 0), (-1.62, 1.12), (-1.52, 1.22), (-1.40, 1.20), (-1.36, 1.05), (-1.36, 0)], (0, 0, 0), 'z', 48)]
    for k in range(6):
        a = TAU * k / 6
        f = lambda r, z: (r * math.cos(a), r * math.sin(a), z)
        out.append(tube(C3(f(1.12, -1.48), f(1.70, -1.10), f(1.80, -.45), f(1.52, .12), f(.86, .54), f(.62, .74)), .060, 10))
    t = L(0, TAU, 60, endpoint=False)
    out += [tube(np.c_[1.83 * np.cos(t), 1.83 * np.sin(t), 0 * t - .48], .055, 10, close=True)] + [ball((1.85 * math.cos(TAU * k / 6), 1.85 * math.sin(TAU * k / 6), -.48), .115, 12) for k in range(6)]
    return join(out)


_VIALS = ((-1.35, .74, 1.0), (0, .62, .80), (1.35, .74, 1.0))


def vial_belt(vox=.036):
    """Three on a strap, because you will need the third (vial_brew, vial_corks)."""
    v = Mud((-2.35, 2.35), (-1.0, .75), (-1.0, .75), vox)
    v.add(v.box((-2.3, 2.3), (.42, .66), (-.62, .42), .08))
    for x, r, _ in _VIALS:
        v.add(v.meet(v.lathe([(-.56, r + .13), (-.02, r + .13)], c=(x, -.10)), v.F * 0 + 9), .06)
    for x, r, _ in _VIALS:
        v.cut(v.lathe([(-9, r), (9, r)], c=(x, -.10)), .03)
    for x in (-2.05, -.68, .68, 2.05):
        v.add(v.egg((x, .42, -.28), (.10, .08, .10)), .02)
    for z in (-.50, -.08):
        for x, r, _ in _VIALS:
            v.cut(v.hoop((x, -.10, z), r + .135, .022, 'z'), .01)
    return v.mesh()


def vial_brew():
    out = []
    for x, r, h in _VIALS:
        out.append(turned(np.vstack([[(-1.42 * h - .1, 0)], spline([(-1.42 * h - .08, r * .5), (-1.25 * h - .05, r * .93), (-.7, r), (.05, r * .98), (.42 * h, r * .60), (.62 * h, r * .36), (.86 * h, r * .34)], 6), [(.88 * h, 0)]]), (x, -.10, 0), 'z', 40))
    return join(out)


def vial_corks():
    return join([turned([(.78 * h, r * .38), (.80 * h, r * .58), (.90 * h, r * .60), (.98 * h, r * .40), (1.10 * h, r * .34), (1.20 * h, r * .52), (1.36 * h, r * .50), (1.44 * h, r * .20), (1.45 * h, 0)], (x, -.10, 0), 'z', 32) for x, r, h in _VIALS])


# ================================================================ what you find
def shell_crate(vox=.036):
    """40BXA0: the lid thrown back, five fat ones in a row (crate_shells, crate_iron)."""
    v = Mud((-2.2, 2.2), (-1.1, 1.35), (-1.55, 1.75), vox)
    v.add(v.box((-2.05, 2.05), (-.92, .92), (-1.42, .20), .05)).cut(v.box((-1.85, 1.85), (-.72, .72), (-1.15, 9), .03), .02)
    a = v.box((-2.05, 2.05), (.92, 1.12), (.15, 1.60), .05)
    v.add(a)
    for z in (-.88, -.34):
        v.cut(v.box((-9, 9), (-9, -.88), (z - .022, z + .022)), .01), v.cut(v.box((-9, 9), (.8, .945), (z + 1.4, z + 1.44)), .01)
    for s in (1, -1):
        v.add(v.box(sorted((s * 1.55, s * 1.95)), (-1.02, -.88), (-1.42, .20), .04)), v.add(v.box(sorted((s * 1.55, s * 1.95)), (.84, .95), (.28, 1.55), .03))
        v.add(v.box(sorted((s * 2.0, s * 2.12)), (-.45, .45), (-.42, -.18), .04), .02)
    return v.mesh()


def crate_shells():
    out = []
    for k in range(5):
        x = -1.44 + .72 * k
        out += [turned([(-1.1, 0), (-1.1, .30), (.22, .30), (.26, .27), (.26, 0)], (x, -.32 + .0 * k, 0), 'z', 28), turned([(-1.1, 0), (-1.1, .30), (.05, .30), (.05, 0)], (x, .38, 0), 'z', 24)]
    return join(out)


def crate_tips():
    out = []
    for k in range(5):
        x = -1.44 + .72 * k
        for y, z in ((-.32, .26), (.38, .05)):
            out.append(turned([(z, 0), (z, .285), (z + .12, .295), (z + .20, .27)] + [(z + .20 + .36 * math.sin(t), .27 * math.cos(t)) for t in L(0.05, math.pi / 2, 9)], (x, y, 0), 'z', 28))
    return join(out)


def crate_iron():
    v = Mud((-2.25, 2.25), (-1.2, 1.3), (-1.55, .55), .032)
    v.add(v.box((-.26, .26), (-1.08, -.90), (-.32, .10), .05)).cut(v.rody(0, -.14, .07, -9, -.9), .02)
    for s in (1, -1):
        for q in (1, -1):
            v.add(v.hull([(s * 2.10, q * .97, z) for z in (-1.48, -1.0)] + [(s * 1.62, q * .97, -1.48), (s * 2.10, q * .5, -1.48), (s * 1.62, q * .90, -1.48), (s * 2.02, q * .5, -1.48), (s * 2.02, q * .90, -1.0)]), .02)
        v.add(v.rodx(.94, .20, .10, s * 1.2 - .25, s * 1.2 + .25, .02), .02)
    return v.mesh()


def green_cage(vox=.032):
    """ACONA0: the armour kit: a green thing alive in an iron beetle (cage_glow)."""
    v = Mud((-1.45, 1.45), (-1.15, .95), (-2.15, 1.95), vox)
    v.add(v.box((-1.05, 1.05), (-.55, .70), (.48, .92), .10)).add(v.box((-.24, .24), (-.95, .70), (-1.55, 1.75), .09), .06)
    v.add(v.worms(C3((.95, -.12, .75), (1.28, -.20, .0), (1.15, -.16, -.95), (.62, -.10, -1.92)), L(.24, .07, 22)), .06)
    v.add(v.worms(C3((.55, -.22, .85), (.92, -.36, 1.35), (.72, -.30, 1.82)), L(.19, .07, 15)), .05)
    v.add(v.worms(C3((.12, -.62, .30), (.62, -.86, .05), (1.12, -.48, -.12)), .12), .05).add(v.worms(C3((.12, -.62, -.62), (.55, -.78, -.80), (1.0, -.38, -.98)), .11), .05)
    v.add(v.box((-.75, .75), (.30, .75), (-1.5, .6), .10), .05)
    for z in (1.30, -1.25):
        v.add(v.egg((0, -.94, z), (.15, .10, .15)), .03)
    return v.mesh()


def cage_glow():
    v = Mud((-1.25, 1.25), (-.85, .55), (-1.65, 1.75), .034)
    v.add(v.egg((0, -.05, -.45), (.98, .62, 1.12))).add(v.eggs((.42, -.06, 1.12), (.30, .30, .50)), .08)
    return v.mesh()


def gold_plate(vox=.036):
    """ARMXA0: the breastplate: black, and shut inside a line of light (plate_rim)."""
    v = Mud((-2.2, 2.2), (-1.35, .9), (-2.0, 1.75), vox)
    P = _torso(0)
    d = v.side(P)
    y = lambda k: v.X * 0 + (-.72 + .16 * (v.X / 1.6) ** 2 * 1.6 + .05 * (v.Z / 1.5) ** 2)
    f = y(0) - .20 * np.exp(-(((np.abs(v.X) - .78) / .52) ** 2 + ((v.Z - .52) / .50) ** 2)) - .10 * np.exp(-(((np.abs(v.X) - .30) / .22) ** 2 + ((v.Z + .55) / .55) ** 2))
    v.add(v.meet(v.meet(np.broadcast_to(v.Y - f, v.F.shape), np.broadcast_to(f + .42 - v.Y, v.F.shape)), d[:, None, :], .06))
    v.cut(v.worm(C3((0, -1.0, 1.10), (0, -.98, .2), (0, -.92, -1.2)), .05), .06)
    for z in (-.35, -.80):
        v.cut(v.worm(C3((-.62, -.88, z - .06), (0, -1.0, z), (.62, -.88, z - .06)), .035), .04)
    return v.mesh()


def _torso(e):
    H = [(0, .92), (.38, 1.02), (.62, 1.48), (1.10, 1.50), (1.66, 1.20), (1.84, .92), (1.52, .62), (1.40, .15), (1.38, -.35), (1.16, -.95), (1.24, -1.45), (.62, -1.72), (0, -1.84)]
    Q = [(x + e * (1 if x else 0), z + e * np.sign(z)) for x, z in H]
    return spline(Q + [(-x, z) for x, z in Q[::-1][1:-1]], 5, closed=True)


def plate_rim():
    P = _torso(.02)
    return tube(np.array([(x, -.52 + .16 * (x / 1.6) ** 2 * 1.6 + .05 * (z / 1.5) ** 2, z) for x, z in P]), .115, 12, close=True)


def field_kit(vox=.034):
    """EARMA0: two bottles, a box and a red eye, strapped into one lump by somebody in a hurry (kit_strap, kit_eye, kit_roll)."""
    v = Mud((-1.75, 1.75), (-1.1, .95), (-1.75, 1.85), vox)
    v.add(v.box((-1.35, 1.35), (-.55, .75), (-1.55, .35), .12))
    for x in (-.70, .62):
        v.add(v.lathe([(.1, .60), (1.15, .60), (1.42, .46), (1.50, .24), (1.72, .22)], c=(x, .10)), .04)
        v.cut(v.hoop((x, .10, .92), .61, .035, 'z'), .02)
    v.add(v.rody(.45, -.82, .58, -.80, -.4, .06), .04).cut(v.rody(.45, -.82, .40, -9, -.55), .03)
    for k in range(8):
        a = TAU * k / 8
        v.cut(v.egg((.45 + .49 * math.cos(a), -.80, -.82 + .49 * math.sin(a)), (.045, .05, .045)), .01)
    for k in range(4):
        v.cut(v.box((-1.15 + .20 * k, -1.04 + .20 * k), (-9, -.46), (-.62, -.12), .02), .02)
    v.add(v.box((-1.52, 1.52), (-.30, .45), (-1.05, -.75), .06), .03)
    return v.mesh()


def kit_strap():
    v = Mud((-1.75, 1.75), (-1.1, 1.0), (-1.75, 1.75), .034)
    d = v.side([(-1.45, -1.62), (-1.02, -1.62), (1.42, 1.35), (1.12, 1.62), (.85, 1.52)])
    v.add(v.plate(d, .055, .02, y=-.66)).add(v.box((-.20, .28), (-.80, -.62), (-.18, .26), .05), .02)
    return v.mesh()


def kit_eye():
    return lens((.45, -.60, -.82), .39, .75)


def kit_roll():
    """A roll of something green down the side. Do not ask."""
    out = [tube(C3((-1.55, -.55, .10), (-1.62, -.55, -.7), (-1.45, -.50, -1.45)), .27, 20)] + [tube(coil(.285, -.05, .05, 1) @ np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]) + (-1.58, -.55, z), .045, 8) for z in (-.15, -.95)]
    return join(out + [ball((-1.55, -.55, .10), .265, 16), ball((-1.45, -.50, -1.45), .265, 16)])


def torn_pack(vox=.038):
    """BPK3A0: another man's bag, open at the front, with everything still in it (pack_inside, pack_metal)."""
    v = Mud((-2.0, 1.9), (-1.15, 1.0), (-1.75, 1.85), vox)
    v.add(v.box((-1.15, 1.35), (-.70, .75), (-1.55, 1.05), .30)).add(v.box((-1.22, 1.42), (-.80, .80), (.80, 1.42), .24), .06)
    v.cut(v.hull([(x, y, z) for y in (-2, -.32) for x, z in ((-.62, .95), (.62, .92), (.25, -.05), (-.18, -1.05), (-.42, -.9))]), .05)
    v.add(v.hull([(.62, -.78, .92), (1.25, -.76, .78), (1.10, -1.02, .10), (.10, -.95, -.82), (-.02, -.84, -.75), (.50, -.72, .2)]), .04)
    v.add(v.worm(C3((-1.0, .10, 1.10), (-1.72, .0, .95), (-1.85, -.1, .1), (-1.68, -.1, -.65), (-1.05, .0, -1.15)), .155), .05)
    for z in (-1.28,):
        for x in L(-.9, 1.1, 9):
            v.cut(v.box((x - .06, x + .06), (-9, -.67), (z - .02, z + .02)), .01)
    return v.mesh()


def pack_inside():
    return join([tube([(-.30, -.38, -.5), (-.24, -.42, .78)], .15, 14), tube([(.05, -.36, -.2), (.12, -.42, .82)], .17, 16), ball((.34, -.40, .62), .20, 16)])


def pack_metal():
    out = [ball((-1.84, -.12, -.10), .24, 18), turned([(-.17, 0), (-.17, .22), (.17, .22), (.17, 0)], (-1.78, -.1, -.45), 'z', 20)]
    for x in (-.72, .95):
        out += [at(ring(.20, .045), (x, -.86, .80), (0, 0, 0)), tube([(x, -.88, .60), (x, -.90, 1.02)], .035, 8)]
    return join(out)


# ================================================================ what you read, and what you break
def tome(vox=.034):
    """FSTMA0: turns your best thing into something else (tome_brass, tome_leaves)."""
    v = Mud((-1.75, 1.85), (-.75, .75), (-1.95, 1.95), vox)
    for y in (-.56, .56):
        v.add(v.box((-1.25, 1.55), (y - .10, y + .10), (-1.75, 1.75), .06))
    v.add(v.meet(v.lathe([(-1.75, .62), (1.75, .62)], c=(-1.15, 0), squash=1.06), v.box((-9, -1.0), (-9, 9), (-9, 9))), .06)
    for z in (-1.2, -.4, .4, 1.2):
        v.add(v.meet(v.hoop((-1.15, 0, z), .63, .09, 'z'), v.box((-9, -1.02), (-9, 9), (-9, 9))), .05)
    return v.mesh()


def tome_leaves():
    v = Mud((-1.3, 1.5), (-.52, .52), (-1.7, 1.7), .034)
    v.add(v.box((-1.2, 1.38), (-.46, .46), (-1.62, 1.62), .03))
    for k in range(7):
        v.cut(v.box((1.33, 9), (-.40 + .12 * k, -.385 + .12 * k), (-9, 9)))
    return v.mesh()


def tome_brass():
    def draw(b, m):
        t = b.raised * 0
        K.looped_cross(b)
        m[:] = (b.raised * 255).astype(np.uint8)
    f = fret(draw, 1.85, .055, y=0, vox=.026, edge=.04)
    v, i, q = f
    f = ((v * np.array((.76, 1, .98), np.float32) + np.array((.15, -.69, 0), np.float32)), i, q)
    c = Mud((.7, 1.95), (-.9, .9), (-.45, .45), .030)
    c.add(c.box((.95, 1.72), (-.76, -.64), (-.17, .17), .04)).add(c.box((1.58, 1.76), (-.76, .76), (-.17, .17), .05), .03).add(c.rody(1.12, 0, .22, -.84, -.6, .04), .02)
    return join([f, c.mesh()])


def scroll(vox=.030):
    """HRADA0: a grey scroll, torn down one side. It makes you better at one thing (scroll_rods, scroll_ink)."""
    v = Mud((-1.35, 1.35), (-.65, .55), (-1.95, 1.95), vox)
    d = v.side([(-1.12, 1.5), (1.12, 1.5), (.98, 1.12), (1.10, .82), (.86, .42), (1.0, .10), (.80, -.30), (1.02, -.72), (.92, -1.1), (1.10, -1.5), (-1.12, -1.5)])
    y = -.12 + .14 * np.sin(v.Z * 1.5 + .4) + .05 * np.sin(v.X * 2.1)
    v.add(v.meet(np.broadcast_to(.05 - np.abs(v.Y - y), v.F.shape), d[:, None, :]))
    for z in (1.52, -1.52):
        v.add(v.rodx(0, z, .33, -1.12, 1.12, .04), .03)
        v.cut(v.worm(np.c_[L(-.0, .0, 30) + 1.13, .20 * L(.2, 1, 30) * np.cos(L(0, 9, 30)), z + .20 * L(.2, 1, 30) * np.sin(L(0, 9, 30))], .03))
    return v.mesh()


def scroll_rods():
    return join([turned([(-1.72, 0), (-1.70, .16), (-1.58, .25), (-1.42, .22), (-1.32, .13), (-1.16, .13), (-1.10, .28), (-1.04, .28), (-1.0, .1), (1.0, .1), (1.04, .28), (1.10, .28), (1.16, .13), (1.32, .13), (1.42, .22), (1.58, .25), (1.70, .16), (1.72, 0)], (0, 0, z), 'x', 28) for z in (1.52, -1.52)])


def scroll_ink():
    """Whatever it says, it says it in blue."""
    def draw(b, m):
        for P in ([(-.62, .55), (.42, .62), (.10, .20), (.28, -.42)], [(-.35, .18), (.12, .22)], [(-.62, -.05), (-.30, -.48), (-.55, -.80)]):
            K._line(b, m, P, .12)
        K._dot(b, m, (.12, -.78), .09)
    v, f, b = fret(draw, 1.1, .045, y=0, vox=.022, edge=.02, tall=1.2)
    v = v.copy()
    v[:, 1] += -.175 + .14 * np.sin(v[:, 2] * 1.5 + .4) + .05 * np.sin(v[:, 0] * 2.1)
    return v, f, b


def sigil(vox=.034):
    """TELOA0: an iron cross with a fire laid in it, eight ways out from the middle (sigil_burn)."""
    v = Mud((-2.05, 2.05), (-.5, .45), (-2.05, 2.05), vox)
    for a in (0, 90):
        t = math.radians(a)
        R = lambda x, z: (x * math.cos(t) - z * math.sin(t), x * math.sin(t) + z * math.cos(t))
        v.add(v.plate([R(*p) for p in ((-1.92, -.52), (-1.42, -.52), (-1.30, -.36), (1.30, -.36), (1.42, -.52), (1.92, -.52), (1.92, .52), (1.42, .52), (1.30, .36), (-1.30, .36), (-1.42, .52), (-1.92, .52))], .22, .07), .02)
    for k in range(4):
        v.add(v.meet(v.hoop((0, 0, 0), 1.42, .15), v.F * 0 + 9), .04) if k == 0 else None                      # the ring that holds it
        a = TAU * k / 4 + TAU / 8
        v.add(v.rody(.78 * math.cos(a), .78 * math.sin(a), .38, -.24, .22, .06), .05)
        q = lambda r: (r * math.cos(a), 0, r * math.sin(a))
        v.cut(v.worm([q(.1) + np.array((0, -.24, 0)), q(.95) + np.array((0, -.24, 0))], [.17, .06]), .03)
        a -= TAU / 8
        v.cut(v.worm([np.array(q(.0)) + (0, -.24, 0), np.array(q(1.55)) + (0, -.24, 0)], [.17, .13]), .03)
        for s in (1, -1):
            v.add(v.egg((1.72 * math.cos(a) - s * .34 * math.sin(a), -.22, 1.72 * math.sin(a) + s * .34 * math.cos(a)), (.085, .07, .085)), .02)
    return v.mesh()


def sigil_burn():
    out = [ball((0, -.16, 0), .24, 20)]
    for k in range(8):
        a = TAU * k / 8
        r = 1.5 if k % 2 == 0 else .88
        out.append(tube([(0, -.17, 0), (r * .6 * math.cos(a), -.17, r * .6 * math.sin(a)), (r * math.cos(a), -.17, r * math.sin(a))], [.12, .10, .02], 12))
    return join(out)


def refill_stone(vox=.030):
    """TBCYA0: a cut stone the height of your thumb, cold. In a stand of three claws (stone_claws)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-1.75, 2.35), vox)
    v.add(crystal(v, (0, 0, -1.62), (0, 0, 2.25), .92, 6, tip=.30, turn=.25, tail=.30, round_=.012))
    return v.mesh()


def stone_claws():
    out = [turned([(-2.25, 0), (-2.25, .92), (-2.12, 1.02), (-1.98, .95), (-1.86, .62), (-1.66, .52), (-1.66, 0)], (0, 0, 0), 'z', 40)]
    for k in range(3):
        a = TAU * k / 3 + .5
        f = lambda r, z: (r * math.cos(a), r * math.sin(a), z)
        out += [tube(C3(f(.55, -1.85), f(1.20, -1.55), f(1.32, -.65), f(1.02, .12), f(.86, .28)), L(.19, .05, 29), 14), ball(f(1.0, -2.08), .19, 14)]
    return join(out)


def storm_pillar(vox=.034):
    """TOMEA0: a stub of a column, and the storm that will not leave it alone (pillar_arcs)."""
    v = Mud((-1.05, 1.05), (-1.05, 1.05), (-2.2, 2.2), vox)
    v.add(v.lathe([(-2.1, .86), (-1.9, .90), (-1.75, .80), (-1.62, .66), (.62, .62), (.70, .74), (.86, .74), (.95, .60), (1.02, .60), (1.12, .80), (1.45, .86), (1.95, .86), (2.08, .78)]))
    for k in range(12):
        a = TAU * k / 12
        v.cut(v.worm([(.67 * math.cos(a), .67 * math.sin(a), -1.48), (.64 * math.cos(a), .64 * math.sin(a), .48)], .075), .03)
    v.cut(v.hull([(.3, -1, 2.3), (1.1, -1, 2.3), (1.1, -1, 1.55), (1.1, .2, 2.3), (1.1, .2, 1.75), (.45, .1, 2.3)]), .03)
    v.cut(v.worm(C3((-.5, -.72, 1.9), (-.25, -.84, 1.5), (-.45, -.80, 1.15)), .035), .02)
    return v.mesh()


def pillar_arcs():
    rng = np.random.default_rng(12)
    out = []
    for s, z0, z1, n in ((0, -1.7, 1.9, 26), (2.1, -1.2, 2.0, 22), (4.0, -1.9, .9, 20)):
        t = L(0, 1, n)
        a = s + 4.2 * t + rng.normal(0, .16, n)
        r = .98 + rng.normal(0, .09, n)
        P = np.c_[r * np.cos(a), r * np.sin(a), z0 + (z1 - z0) * t + rng.normal(0, .07, n)]
        out.append(tube(P, np.where(np.arange(n) % 2, .045, .035), 6))
        for k in range(4, n - 2, 6):
            q = P[k]
            out.append(tube([q, q * (1.18, 1.18, 1) + (0, 0, .15), q * (1.30, 1.30, 1) + (.05, 0, .05)], [.03, .024, .008], 6))
    return join(out)


def relic_screen(vox=.034):
    """MMAPA0: a relic: a red screen in a stone-grey box with mould on it, and one green lamp (relic_glow, relic_lamp)."""
    v = Mud((-1.95, 1.95), (-1.0, 1.0), (-1.95, 1.95), vox)
    v.add(v.box((-1.72, 1.72), (-.62, .80), (-1.72, 1.72), .14))
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box(sorted((s * 1.18, s * 1.86)), (-.78, .86), sorted((t * 1.18, t * 1.86)), .12), .03)
            v.cut(v.rody(s * 1.52, t * 1.52, .13, -9, -.68), .03)
    v.cut(v.box((-1.16, 1.16), (-9, -.36), (-.92, 1.18), .10), .06)
    v.add(v.box((-.42, .42), (-.80, -.4), (-1.50, -1.10), .05), .03).cut(v.rody(0, -1.30, .16, -9, -.62), .02)
    for s in (1, -1):
        for k in range(4):
            v.cut(v.box(sorted((s * 1.64, s * 9)), (-.30, .55), (-.75 + .42 * k, -.58 + .42 * k), .03), .03)
    return v.mesh()


def relic_glow():
    v = Mud((-1.2, 1.2), (-.62, -.2), (-1.0, 1.3), .030)
    v.add(v.meet(v.box((-1.13, 1.13), (-9, -.28), (-.90, 1.16), .06), np.broadcast_to(v.Y + .50 - .10 * ((v.X / 1.13) ** 2 + ((v.Z - .13) / 1.03) ** 2), v.F.shape)))
    return v.mesh()


def relic_lamp():
    return lens((0, -.70, -1.30), .15, .7)


# ================================================================ what you leave behind
def sentry(vox=.034):
    """SENTA1: stand it up, walk away, hear it start (sentry_legs, sentry_iron)."""
    v = Mud((-1.25, 1.25), (-1.05, 1.25), (.75, 2.35), vox)
    v.add(v.box((-.95, .95), (-.62, .95), (1.02, 2.12), .22)).add(v.box((-1.12, 1.12), (-.35, .65), (1.62, 2.22), .16), .05)
    v.cut(v.rody(0, 1.45, .52, -9, -.40), .04)
    for k in range(4):
        v.cut(v.box((-.52 + .30 * k, -.38 + .30 * k), (-.1, .6), (2.14, 9), .02), .02)
    return v.mesh()


def sentry_iron():
    v = Mud((-1.0, 1.0), (-1.75, .9), (-.05, 2.05), .032)
    v.add(v.rody(0, 1.45, .49, -.62, -.2, .04))
    for k in range(6):
        a = TAU * k / 6
        x, z = .27 * math.cos(a), 1.45 + .27 * math.sin(a)
        v.add(v.rody(x, z, .115, -1.62, -.5, .02))
    v.add(v.rody(0, 1.45, .43, -1.42, -1.24, .03))
    for k in range(6):
        a = TAU * k / 6
        v.cut(v.rody(.27 * math.cos(a), 1.45 + .27 * math.sin(a), .065, -9, -.9), .01)
    v.add(v.lathe([(.05, .20), (.55, .20), (.62, .34), (.85, .38), (1.05, .30)], c=(0, .12)), .03)
    return v.mesh()


def sentry_legs():
    out = [turned([(-.12, 0), (-.12, .30), (.0, .36), (.14, .36), (.22, .22), (.22, 0)], (0, .12, 0), 'z', 32), tube([(0, .12, 0), (0, .12, -1.35)], .085, 12), ball((0, .12, -1.38), .13, 12)]
    for k in range(3):
        a = TAU * k / 3 - math.pi / 2 + .52
        c, s = math.cos(a), math.sin(a)
        f = lambda r, z: (r * c, .12 + r * s, z)
        out += [tube([f(.22, .0), f(1.05, -1.12)], .115, 12), tube([f(.98, -1.02), f(1.72, -2.12)], .075, 12), tube([f(.0, -1.0), f(.98, -1.02)], .045, 8), turned([(-.06, 0), (-.06, .22), (.05, .20), (.12, .08), (.12, 0)], f(1.75, -2.18), 'z', 20), turned([(-.10, 0), (-.10, .16), (.10, .16), (.10, 0)], f(1.02, -1.07), 'z', 16)]
    return join(out)


def forty_wheel(vox=.034):
    """GLMMA0: its wheel out of the frame: six fat chambers, straps round it, two spent (wheel_shells)."""
    v = Mud((-1.55, 1.55), (-1.9, 1.9), (-1.95, 1.95), vox)
    v.add(v.rodx(0, 0, 1.42, -1.35, 1.35, .08))
    for k in range(6):
        a = TAU * k / 6
        y, z = .98 * math.cos(a), .98 * math.sin(a)
        v.add(v.rodx(y, z, .62, -1.35, 1.35, .06), .04)
    for k in range(6):
        a = TAU * k / 6
        y, z = .98 * math.cos(a), .98 * math.sin(a)
        v.cut(v.rodx(y, z, .445, -9, 9), .04)
        b = a + TAU / 12
        v.cut(v.worm([(-1.0, 1.48 * math.cos(b), 1.48 * math.sin(b)), (1.0, 1.48 * math.cos(b), 1.48 * math.sin(b))], .18), .05)
    v.cut(v.rodx(0, 0, .22, -9, 9), .03)
    return at(v.mesh(), (0, 0, 0), (0, 0, 52))


def wheel_shells():
    out = []
    for k in (0, 1, 3, 4):
        a = TAU * k / 6
        y, z = .98 * math.cos(a), .98 * math.sin(a)
        out.append(turned([(-1.42, 0), (-1.42, .47), (-1.34, .49), (-1.28, .43), (1.0, .43)] + [(1.0 + .52 * math.sin(t), .43 * math.cos(t)) for t in L(.05, math.pi / 2, 9)], (0, y, z), 'x', 32))
    return at(join(out), (0, 0, 0), (0, 0, 52))


def wheel_straps():
    out = [bush([(x - .12, 1.58), (x - .12, 1.68), (x + .12, 1.68), (x + .12, 1.58)]) for x in (-.75, .75)]
    return at(join(out + [tube([(-1.75, 0, 0), (1.75, 0, 0)], .17, 16), turned([(-1.95, 0), (-1.95, .30), (-1.75, .34), (-1.62, .28), (-1.62, 0)], (0, 0, 0), 'x', 12)]), (0, 0, 0), (0, 0, 52))


# ================================================================ on a gun
def rib_muzzle():
    """PKPLA0: a stack of tan ribs, wider at the front, open all the way."""
    P = [(0, .55), (0, .92)]
    for k in range(9):
        x, r = .45 + .34 * k, .95 + .055 * k
        P += [(x, r - .10), (x + .06, r + .06), (x + .20, r + .08), (x + .26, r - .08)]
    P += [(3.62, 1.36), (3.72, 1.42), (4.05, 1.42), (4.12, 1.34), (4.10, 1.02), (3.7, .86), (3.0, .74), (1.0, .60)]
    return bush(P)


def rib_iron():
    out = [bush([(-.05, .90), (-.05, 1.10), (.38, 1.12), (.42, .92)]), bush([(3.52, 1.34), (3.52, 1.52), (3.92, 1.55), (3.98, 1.40)])]
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        f = lambda r, x: (x, r * math.cos(a), r * math.sin(a))
        out.append(tube([f(1.10, .15), f(1.18, 1.0), f(1.52, 3.75)], .11, 14))
    return join(out)


def rarity_ring():
    """Top: a ring with a stone for each step, common at the bottom left, and round to the one you will never see."""
    v = Mud((-1.75, 1.75), (-.42, .42), (.25, 3.55), .028)
    v.add(v.rody(0, 1.95, 1.48, -.26, .26, .08)).add(v.box((-.42, .42), (-.30, .30), (.35, .80), .08), .10)
    v.cut(v.rody(0, 1.95, 1.02, -9, 9), .05)
    for k in range(7):
        x, z = _gem(k)
        v.add(v.rody(x, z, .22, -.33, .33, .04), .03), v.cut(v.rody(x, z, .155, -9, 9), .01)
    return at(v.mesh(), (0, 0, 0), FWD)


def _gem(k):
    a = math.radians(225 - 45 * k)
    return 1.25 * math.cos(a), 1.95 + 1.25 * math.sin(a)


def rarity_gem(k):
    def make():
        x, z = _gem(k)
        return at(turned([(-.37, 0), (-.37, .085), (-.26, .16), (.26, .16), (.37, .085), (.37, 0)], (x, 0, z), 'y', 8), (0, 0, 0), FWD)
    return make


def rarity_foot():
    v = Mud((-1.3, 1.3), (-.72, .72), (-.05, .55), .030)
    v.add(v.box((-1.15, 1.15), (-.58, .58), (0, .36), .07)).add(v.box((-.42, .42), (-.48, .48), (.2, .50), .06), .06)
    for x in (-.80, .80):
        v.add(v.rody(x, .18, .14, -.70, .70, .04), .02)
    return join([v.mesh(), tube([(0, 0, .95), (0, 0, 1.62), (0, 0, 1.88)], [.07, .05, .035], 12)])


def rarity_bead():
    return ball((0, 0, 1.95), .085, 18)


def beam_lamp():
    """Side: the light that stands over good loot, in a jar."""
    return turned([(-1.28, 0), (-1.28, .36), (-1.18, .42), (1.18, .42), (1.28, .36), (1.28, 0)], (.35, .98, .10), 'x', 36)


def beam_case():
    v = Mud((-1.45, 2.15), (-.05, 1.65), (-.95, 1.1), .030)
    v.add(v.box((-.75, 1.45), (0, .26), (-.62, .80), .06)).add(v.box((-.35, 1.05), (.15, .66), (-.22, .42), .08), .06)
    v.add(v.rodx(.98, .10, .60, 1.45, 2.02, .08)).add(v.rodx(.98, .10, .60, -1.35, -.82, .08))
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        v.add(v.worm([(-1.0, .98 + .53 * math.cos(a), .10 + .53 * math.sin(a)), (1.7, .98 + .53 * math.cos(a), .10 + .53 * math.sin(a))], .075), .03)
    v.cut(v.rodx(.98, .10, .43, -.85, 9), .03)
    for x in (-.45, 1.15):
        v.add(v.egg((x, .26, .10), (.11, .07, .11)), .02)
    return v.mesh()


def under_forty():
    """Under: a short fat tube with a wheel of its own (forty_six, forty_grip, forty_noses)."""
    v = Mud((-.2, 5.4), (-1.25, 1.25), (-2.55, .05), .034)
    v.add(v.rodx(0, -1.25, .60, 2.3, 5.1, .06)).add(v.rodx(0, -1.25, .70, 4.75, 5.25, .06), .03).add(v.box((.0, 4.0), (-.36, .36), (-.55, 0), .08))
    v.add(v.box((2.35, 3.0), (-.34, .34), (-1.0, -.2), .06), .05).add(v.box((.05, .50), (-.62, .62), (-2.1, -.2), .12), .05)
    for x in (3.35, 3.75, 4.15):
        v.cut(v.rodx(0, -1.25, 9, x - .06, x + .06) if False else v.hoop((x, 0, -1.25), .61, .05, 'x'), .02)
    v.cut(v.rodx(0, -1.25, .45, 2.0, 9), .04)
    return v.mesh()


def forty_six():
    v = Mud((.4, 2.45), (-1.25, 1.25), (-2.5, .0), .034)
    v.add(v.rodx(0, -1.25, .82, .55, 2.28, .06))
    for k in range(6):
        a = TAU * k / 6 + math.pi / 2
        v.add(v.rodx(.60 * math.cos(a), -1.25 + .60 * math.sin(a), .40, .55, 2.28, .05), .03)
    for k in range(6):
        a = TAU * k / 6 + math.pi / 2
        v.cut(v.rodx(.60 * math.cos(a), -1.25 + .60 * math.sin(a), .275, .9, 9), .03)
    return v.mesh()


def forty_noses():
    out = []
    for k in range(1, 6):
        a = TAU * k / 6 + math.pi / 2
        out.append(turned([(1.1, 0), (1.1, .265), (1.95, .265)] + [(1.95 + .30 * math.sin(t), .265 * math.cos(t)) for t in L(.05, math.pi / 2, 8)], (0, .60 * math.cos(a), -1.25 + .60 * math.sin(a)), 'x', 20))
    return join(out)


def forty_grip():
    v = Mud((3.0, 5.0), (-.95, .95), (-2.25, -.55), .032)
    v.add(v.rodx(0, -1.25, .80, 3.15, 4.68, .10)).cut(v.rodx(0, -1.25, .62, -9, 9)).cut(v.box((-9, 9), (-9, 9), (-.95, 9)), .03)
    for k in range(6):
        v.cut(v.hoop((3.35 + .23 * k, 0, -1.25), .82, .05, 'x'), .02)
    return v.mesh()


def flask_mag():
    """Magazine: a flask with its neck in the gun. It fills up when you kill things."""
    P = spline([(.92, .42), (.45, .50), (.0, .95), (-.65, 1.25), (-1.35, 1.18), (-1.80, .70)], 6)
    return at(turned(np.vstack([[(-1.84, 0)], P[::-1], [(.94, 0)]]), (0, 0, 0), 'z', 56), (0, 0, -2.0))


def flask_jaw():
    v = Mud((-1.4, 1.4), (-1.35, 1.35), (-3.95, .1), .034)
    v.add(v.box((-1.18, 1.18), (-.78, .78), (-.95, 0), .10)).cut(v.box((-.95, .95), (-.52, .52), (-.6, 9), .04), .03)
    v.add(v.lathe([(-1.35, .62), (-1.05, .66), (-.85, .78)]), .06)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        f = lambda r, z: (r * math.cos(a), r * math.sin(a), z)
        v.add(v.worm(C3(f(.62, -1.0), f(.92, -1.62), f(1.28, -2.5), f(1.22, -3.35), f(.62, -3.82)), .085), .04)
    v.add(v.lathe([(-3.92, .70), (-3.84, .74), (-3.76, .66)]), .04)
    return v.mesh()


def _tag(p):
    return at(p, (.05, 0, -2.45), (0, 7, 180))                              # its words on the left, where he sees them


def tag_plate():
    """The tag off the last thing you picked up, read, and dropped."""
    v = Mud((-1.2, 1.2), (-.12, .12), (-.85, .95), .024)
    v.add(v.plate([(-1.05, -.72), (1.05, -.72), (1.05, .42), (.70, .80), (-.70, .80), (-1.05, .42)], .06, .025)).cut(v.rody(0, .58, .10, -9, 9), .01)
    v.cut(v.plate([(-.92, -.60), (.92, -.60), (.92, .22), (-.92, .22)], .035, .01, y=-.075), .01)
    return _tag(v.mesh())


def tag_words():
    def draw(b, m):
        b.words('+1', (0, .02), .40, 'raised', kind='plain', track=.03), b.words('TO NOTHING', (0, -.40), .165, 'raised', kind='plain', track=.02)
        m[:] = np.maximum(m, (b.raised * 255).astype(np.uint8))
    return _tag(at(fret(draw, 1.05, .03, y=-.052, tall=.85, edge=.0, vox=.015, dots=130), (0, 0, 0)))


def tag_wire():
    return join([at(ring(.24, .05), (0, 0, -.25)), tube(C3((0, 0, -.46), (.10, .02, -.95), (-.02, 0, -1.35), (-.05, .10, -1.80), (-.03, .0, -1.92), (.02, -.10, -1.80), (.04, 0, -1.40)), .035, 10)])


SHEET = dict(flask_big=(flask_big, 'flask_brew', 0), vial_belt=(vial_belt, 'pack_hide', 0), shell_crate=(shell_crate, 'crate_plank', 0), green_cage=(green_cage, 'common_iron', 0), gold_plate=(gold_plate, 'common_iron', 0), field_kit=(field_kit, 'sentry_tin', 0), torn_pack=(torn_pack, 'pack_hide', 0),
             tome=(tome, 'tome_hide', 0), scroll=(scroll, 'scroll_slate', 0), sigil=(sigil, 'beta_silver', 0), refill_stone=(refill_stone, 'refill_crystal', 0), storm_pillar=(storm_pillar, 'sentry_tin', 0), relic_screen=(relic_screen, 'sentry_tin', 0), sentry=(sentry, 'field_olive', 0), forty_wheel=(forty_wheel, 'revolver_blue', 0))
WITH = dict(flask_big=[('flask_brass', flask_brass, 'shell_forty')], vial_belt=[('vial_brew', vial_brew, 'flask_brew'), ('vial_corks', vial_corks, 'shell_forty')], shell_crate=[('crate_shells', crate_shells, 'shell_forty'), ('crate_tips', crate_tips, 'beta_silver'), ('crate_iron', crate_iron, 'common_iron')],
            green_cage=[('cage_glow', cage_glow, 'kit_green')], gold_plate=[('plate_rim', plate_rim, 'loot_beam')], field_kit=[('kit_strap', kit_strap, 'pack_hide'), ('kit_eye', kit_eye, 'relic_glass'), ('kit_roll', kit_roll, 'field_olive')], torn_pack=[('pack_inside', pack_inside, 'common_iron'), ('pack_metal', pack_metal, 'beta_silver')],
            tome=[('tome_leaves', tome_leaves, 'scroll_slate'), ('tome_brass', tome_brass, 'shell_forty')], scroll=[('scroll_rods', scroll_rods, 'shell_forty'), ('scroll_ink', scroll_ink, 'time_blue')], sigil=[('sigil_burn', sigil_burn, 'sigil_fire')], refill_stone=[('stone_claws', stone_claws, 'common_iron')],
            storm_pillar=[('pillar_arcs', pillar_arcs, 'time_blue')], relic_screen=[('relic_glow', relic_glow, 'relic_glass'), ('relic_lamp', relic_lamp, 'kit_green')], sentry=[('sentry_iron', sentry_iron, 'common_iron'), ('sentry_legs', sentry_legs, 'common_iron')],
            forty_wheel=[('wheel_shells', wheel_shells, 'shell_forty'), ('wheel_straps', wheel_straps, 'field_olive')])

# what this mod puts on a gun. fires: the engine's own Grenade: the mod's takes its damage from the gun that threw it, so on another gun it would do none
_STEPS = ('sentry_tin', 'kit_green', 'time_blue', 'flask_brew', 'loot_beam', 'refill_crystal', 'sigil_fire')
ATTACH = dict(
    RibMuzzle=dict(tag='Plasma Ribs', place='muzzle', size=3, does=dict(hurt=1.2, kick=.9, long=4.1), parts=[('ribs', rib_muzzle, 'plasma_ribs', 0.0), ('iron', rib_iron, 'common_iron', 0.0)]),
    RarityRing=dict(tag='Rarity Ring', place='top', size=2, does=dict(sight=(0, 0, 1.95)), parts=[('ring', rarity_ring, 'legendary_gold', 0.0), ('foot', rarity_foot, 'common_iron', 0.0), ('bead', rarity_bead, 'sigil_fire', 0.0)] + [(f'gem{k}', rarity_gem(k), s, 0.0) for k, s in enumerate(_STEPS)]),
    LootLamp=dict(tag='Loot Beam in a Jar', place='side', size=2, does=dict(light=1), parts=[('case', beam_case, 'common_iron', 0.0), ('beam', beam_lamp, 'loot_beam', 0.0)]),
    SixForty=dict(tag='Six of Forty', place='under', size=3, does=dict(fires='Grenade', ammo='RocketAmmo', use=1, wait=22), parts=[('tube', under_forty, 'common_iron', 0.0), ('wheel', forty_six, 'revolver_blue', 0.0), ('noses', forty_noses, 'shell_forty', 0.0), ('grip', forty_grip, 'field_olive', 0.0)]),
    FlaskMag=dict(tag='Flask of Leadstorm', place='magazine', size=2, does=dict(more=25), parts=[('jaw', flask_jaw, 'shell_forty', 0.0), ('flask', flask_mag, 'flask_brew', 0.0)]),
    LootTag=dict(tag='+1 To Nothing', place='charm', size=1, does={}, parts=[('plate', tag_plate, 'shell_forty', 0.0), ('words', tag_words, 'tome_hide', 0.0), ('wire', tag_wire, 'beta_silver', 0.0)]))
