"""Back to Saturn X, episode one: its own fittings: a company town on a moon, and the company has gone. Only this mod's. In cm, facing -y, up +z, middle at 0."""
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


def town_fan(vox=.036):
    """FAN128 (fan_blades, fan_hub)."""
    v = Mud((-2.05, 2.05), (-.55, .75), (-2.05, 2.05), vox)
    v.add(v.box((-1.9, 1.9), (-.25, .62), (-1.9, 1.9), .06)).cut(v.rody(0, 0, 1.70, -9, .45), .04).add(v.meet(v.hoop((0, -.25, 0), 1.76, .10, 'y'), v.F * 0 + 9), .02)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.egg((s * 1.68, -.27, t * 1.68), (.13, .09, .13)), .02).cut(v.box((s * 1.68 - .09, s * 1.68 + .09), (-9, -.30), (t * 1.68 - .02, t * 1.68 + .02)))
    return rough(v, 3, .012).mesh()


def fan_blades():
    v = Mud((-1.75, 1.75), (-.3, .45), (-1.75, 1.75), .034)
    for r, w in ((1.60, .05), (1.24, .04), (.90, .04), (.60, .04)):
        v.add(v.meet(v.hoop((0, -.10, 0), r, w, 'y'), v.F * 0 + 9), .01)
    for k in range(15):
        if k in (3, 4):
            continue
        a = TAU * k / 15
        c, s = math.cos(a), math.sin(a)
        p = lambda r, w, y: (r * c - w * s, y, r * s + w * c)
        v.add(v.hull([p(.25, .05, .1), p(.25, -.05, .1), p(1.62, .19, .28), p(1.62, -.10, -.02), p(1.62, .19, .22), p(1.62, -.10, -.08), p(.25, .05, .02), p(.25, -.05, .02)]))
    return v.mesh()


def fan_hub():
    return turned([(-.42, 0), (-.40, .16), (-.32, .32), (-.18, .40), (.2, .40), (.2, 0)], (0, 0, 0), 'y', 36)


def beam_ring(vox=.036):
    """SHNPRT08: how you get to work (ring_beams, ring_lit, ring_floor)."""
    v = Mud((-1.95, 1.95), (-1.95, 1.95), (-2.0, 2.0), vox)
    O = lambda z, r: [(r * math.cos(TAU * (k + .5) / 8), r * math.sin(TAU * (k + .5) / 8), z) for k in range(8)]
    for s in (1, -1):
        v.add(v.hull(O(s * 1.30, 1.72) + O(s * 1.62, 1.72) + O(s * 1.85, 1.35)))
        v.cut(v.meet(v.lathe(sorted([(s * 1.18, 1.38), (s * 1.42, 1.38)])), v.F * 0 + 9), .03)
        for k in range(8):
            a = TAU * k / 8
            v.cut(v.egg((1.62 * math.cos(a), 1.62 * math.sin(a), s * 1.46), (.12, .12, .09)), .02)
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        v.add(v.worm([(1.56 * math.cos(a), 1.56 * math.sin(a), -1.4), (1.56 * math.cos(a), 1.56 * math.sin(a), 1.4)], .13), .05)
    return rough(v, 5, .010).mesh()


def ring_floor():
    return join([turned(sorted([(s * 1.36, 0), (s * 1.36, 1.34), (s * 1.44, 1.34), (s * 1.44, 0)]), (0, 0, 0), 'z', 48) for s in (1, -1)])


def ring_beams():
    out = []
    for k in range(11):
        a, b = TAU * k / 11, TAU * k / 11 + 1.25
        out.append(tube([(1.08 * math.cos(a), 1.08 * math.sin(a), -1.36), (1.08 * math.cos(b), 1.08 * math.sin(b), 1.36)], .034, 8))
    return join(out + [tube([(1.12 * math.cos(a), 1.12 * math.sin(a), z) for a in L(0, TAU, 60, endpoint=False)], .05, 8, close=True) for z in (-1.30, 1.30)])


def pump_face(vox=.036):
    """MTRST1S: it says MAINTENANCE on the other side (face_eyes, face_teeth)."""
    v = Mud((-1.95, 1.95), (-1.05, .75), (-1.95, 1.95), vox)
    O = [(-1.15, 1.75), (1.15, 1.75), (1.70, 1.0), (1.78, -.25), (1.45, -1.18), (.98, -1.75), (-.98, -1.75), (-1.45, -1.18), (-1.78, -.25), (-1.70, 1.0)]
    v.add(v.hull([(x, y, z) for x, z in O for y in (-.1, .6)] + [(x * .80, -.55, z * .82) for x, z in O]))
    for s in (1, -1):
        v.add(v.hull([(s * x, y, z) for x, z in ((.10, 1.16), (1.22, 1.30), (1.34, 1.02), (.14, .88)) for y in (-.78, -.4)]), .04)
        v.cut(v.hull([(s * x, y, z) for x, z in ((.26, .84), (1.10, .96), (1.20, .58), (.42, .36)) for y in (-9, -.34)]), .04)
        v.add(v.rody(s * 1.36, -.40, .24, -.62, -.1, .03), .03).cut(v.rody(s * 1.36, -.40, .13, -9, -.45), .02)
        v.add(v.worm(C3((s * 1.36, -.50, -.40), (s * 1.62, -.72, -1.0), (s * 1.05, -.70, -1.42), (s * .55, -.50, -1.46)), .10), .03)
    v.add(v.box((-.88, .88), (-.74, -.4), (-1.14, .12), .10), .04).cut(v.box((-.72, .72), (-9, -.40), (-.98, -.04), .05), .03)
    v.add(v.box((-.42, .42), (-.66, -.4), (1.42, 1.70), .04), .02)
    return rough(v, 7, .014).mesh()


def face_eyes():
    out = []
    for s in (1, -1):
        v = Mud((min(s * .2, s * 1.3) - .05, max(s * .2, s * 1.3) + .05), (-.5, -.2), (.25, 1.05), .028)
        out.append(v.add(v.hull([(s * x, y, z) for x, z in ((.30, .80), (1.06, .91), (1.15, .62), (.45, .42)) for y in (-.44, -.3)])).mesh())
    return join(out)


def face_teeth():
    return join([slab((-.70, .70), (-.60, -.42), (-.92 + .23 * k, -.78 + .23 * k), .03, .030) for k in range(4)])


def hex_key(vox=.030):
    """KEYB3264: the lock is a lamp (hex_cells)."""
    v = Mud((-1.25, 1.25), (-.45, .55), (-2.0, 2.0), vox)
    v.add(v.box((-1.08, 1.08), (-.10, .42), (-1.82, 1.82), .07)).add(v.box((-1.16, 1.16), (-.22, .42), (1.62, 1.88), .05), .02).add(v.box((-1.16, 1.16), (-.22, .42), (-1.88, -1.62), .05), .02)
    for j in range(3):
        z = 1.02 - 1.02 * j
        for s in (1, -1):
            v.cut(v.hull([(s * x, y, z + q) for x, q in ((.08, .42), (.58, .42), (.86, .0), (.58, -.42), (.08, -.42)) for y in (-9, .06)]), .03)
    for s in (1, -1):
        for x in (-.9, .9):
            v.add(v.egg((x, -.23, s * 1.75), (.07, .05, .07)))
    return rough(v, 9, .008).mesh()


def hex_cells():
    out = []
    for j in range(3):
        z = 1.02 - 1.02 * j
        for s in (1, -1):
            for q in range(5):
                w = .76 - .125 * abs(q - 2)
                out.append(slab(sorted((s * .13, s * w)), (-.06, .08), (z + .31 - .155 * q - .055, z + .31 - .155 * q + .055), .02, .024))
    return join(out)


def town_player(vox=.034):
    """M_DOOM: feed it (player_tape, player_lights)."""
    v = Mud((-2.2, 2.2), (-1.35, 1.35), (-.9, .9), vox)
    v.add(v.box((-2.0, 2.0), (-1.1, 1.15), (-.62, .62), .07)).add(v.box((-1.7, 1.7), (-1.14, 1.0), (-.76, -.5), .05), .02)
    v.cut(v.box((-1.35, .75), (-9, -.62), (-.05, .44), .05), .03)
    for s in (1, -1):
        for k in range(5):
            v.cut(v.box(sorted((s * 1.66, s * 1.92)), (-9, -1.02), (-.42 + .20 * k, -.34 + .20 * k), .02), .01).cut(v.box(sorted((s * 1.55, s * 1.90)), (-.8 + .32 * k, -.66 + .32 * k), (.55, 9), .02), .01)
    for k in range(5):
        v.add(v.box((-1.30 + .42 * k, -.95 + .42 * k), (-1.18, -1.0), (-.44, -.26), .04), .01)
    v.add(v.rody(1.22, .08, .30, -1.24, -1.0, .04), .02).cut(v.box((1.20, 1.24), (-9, -1.18), (.12, .36)))
    return rough(v, 11, .006).mesh()


def player_tape():
    v = Mud((-1.4, .8), (-1.75, -.2), (-.05, .5), .030)
    v.add(v.box((-1.22, .62), (-1.58, -.4), (.02, .37), .04)).cut(v.box((-1.05, .45), (-9, -1.50), (.10, .29), .02), .01)
    return v.mesh()


def player_lights():
    return join([slab((-1.02, .42), (-1.53, -1.45), (.12, .27), .01), slab((1.02, 1.10), (-1.14, -1.05), (-.40, -.32), .01), slab((1.20, 1.28), (-1.14, -1.05), (-.40, -.32), .01), slab((1.38, 1.46), (-1.14, -1.05), (-.40, -.32), .01)])


def pipe_wall(vox=.036):
    """PIPECR11 (pipe_hot, pipe_joints)."""
    v = Mud((-1.9, 1.9), (-.5, .75), (-1.9, 1.9), vox)
    v.add(v.box((-1.75, 1.75), (.12, .60), (-1.75, 1.75), .05))
    for x, z in ((-1.55, -1.55), (1.55, 1.55), (-1.55, 1.55), (1.55, -1.55)):
        v.add(v.egg((x, .12, z), (.11, .08, .11)))
    return rough(v, 13, .016).mesh()


def _run(k):
    q = 1.36 - .55 * k
    return C3((-1.86, -.10, q), (q - .55, -.10, q), (q - .10, -.10, q - .10), (q, -.10, q - .55), (q, -.10, -1.86))


def pipe_hot():
    return join([tube(_run(k), .215, 18) for k in range(5)])


def pipe_joints():
    out = []
    for k in range(5):
        q = 1.36 - .55 * k
        for d in (.62, 1.75):
            if q - d > -1.75:
                out += [bush([(-.09, .20), (-.09, .275), (.09, .275), (.09, .20)], 'x', (q - d, -.10, q), 24), bush([(-.09, .20), (-.09, .275), (.09, .275), (.09, .20)], 'z', (q, -.10, q - d), 24)]
    return join(out)


def lamp_block(vox=.034):
    """LITFCBLU (block_lamp)."""
    def cut(b, m):
        K._poly(b, m, B((-1.7, 1.7), (-1.7, 1.7)))
        for P in ([(-1.30, 1.45), (1.30, 1.45), (0, .22)], [(-1.30, -1.45), (1.30, -1.45), (0, -.22)], [(-1.45, 1.30), (-1.45, -1.30), (-.22, 0)], [(1.45, 1.30), (1.45, -1.30), (.22, 0)]):
            K._poly(b, m, P, 0)
    out = [at(fret(cut, 1.8, .13, vox=vox, edge=.04), (0, -.28, 0))]
    v = Mud((-1.8, 1.8), (-.35, .75), (-1.8, 1.8), .036)
    v.add(v.box((-1.7, 1.7), (-.28, .60), (-1.7, 1.7), .05)).cut(v.box((-1.46, 1.46), (-9, .10), (-1.46, 1.46), .04), .02)
    n = fret(lambda b, m: [K._line(b, m, [(q - 1.6 * s, -1.6), (q + 1.6 * s, 1.6)], .055) for q in L(-3, 3, 17) for s in (1, -1)], 1.45, .03, vox=.030, edge=.0)
    return join(out + [v.mesh(), at(n, (0, -.06, 0))])


def block_lamp():
    return slab((-1.44, 1.44), (.02, .14), (-1.44, 1.44), .02, .036)


def cargo_box(vox=.038):
    """CRATGN01, ZZSUNK14: one of eleven thousand. This one was opened (cargo_bars)."""
    v = Mud((-2.35, 2.35), (-1.15, 1.15), (-1.25, 1.25), vox)
    v.add(v.box((-2.1, 2.1), (-.90, .90), (-1.0, 1.0), .03))
    for k in range(17):
        x = -1.92 + .24 * k
        for s in (1, -1):
            v.cut(v.hull([(x + p, s * y, z) for p, y in ((-.075, .91), (.075, .91), (-.045, .83), (.045, .83), (0, 9)) for z in (-.86, .86)]), .01)
        v.cut(v.hull([(x + p, y, z) for p, z in ((-.075, 1.01), (.075, 1.01), (-.045, .93), (.045, .93), (0, 9)) for y in (-.78, .78)]), .01)
    for s in (1, -1):
        for t in (1, -1):
            for q in (1, -1):
                v.add(v.box(sorted((s * 1.86, s * 2.20)), sorted((t * .70, t * 1.0)), sorted((q * .80, q * 1.10)), .03), .01).cut(v.egg((s * 2.04, t * 1.02, q * .95), (.09, .08, .07)), .01)
    return rough(v, 17, .010).mesh()


def cargo_bars():
    out = []
    for x in (-1.2, 1.2):
        out += [tube([(x, -1.02, -1.02), (x, -1.02, 1.02)], .055, 10)] + [slab((x - .13, x + .13), (-1.06, -.86), (z - .07, z + .07), .02) for z in (-.8, 0, .8)] + [tube([(x, -1.06, -.25), (x + .55, -1.10, -.22)], .05, 8)]
    return join(out)


def shaft_door(vox=.036):
    """DOORBG7: the lift. You can see what it hangs from (shaft_wire, shaft_glow)."""
    def cut(b, m):
        K._poly(b, m, B((-1.85, 1.85), (-1.85, 1.85)))
        H = [(1.42 * math.cos(TAU * (k + .5) / 6), 1.42 * math.sin(TAU * (k + .5) / 6)) for k in range(6)]
        K._poly(b, m, H, 0)
        for k in range(6):
            a = TAU * k / 6
            K._line(b, m, [K.pol(.42, a), K.pol(1.5, a)], .22)
        K._poly(b, m, [(.55 * math.cos(TAU * (k + .5) / 6), .55 * math.sin(TAU * (k + .5) / 6)) for k in range(6)])
        K._poly(b, m, [(.34 * math.cos(TAU * (k + .5) / 6), .34 * math.sin(TAU * (k + .5) / 6)) for k in range(6)], 0)
    out = [at(fret(cut, 1.95, .16, vox=vox, edge=.05), (0, -.25, 0))]
    v = Mud((-2.0, 2.0), (-.5, .8), (-2.0, 2.0), .038)
    v.add(v.box((-1.85, 1.85), (-.25, .65), (-1.85, 1.85), .05)).cut(v.rody(0, 0, 1.52, -9, .30), .03)
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box(sorted((s * 1.30, s * 1.90)), (-.50, -.2), sorted((t * 1.42, t * 1.90)), .05), .03)
    return join(out + [rough(v, 19, .012).mesh()])


def shaft_wire():
    rng, out = np.random.default_rng(4), []
    for k in range(9):
        a = rng.uniform(-1.2, 1.2, 4)
        out.append(tube(C3((a[0], .12, 1.45), (a[1] * .7, rng.uniform(-.05, .2), .5), (a[2] * .7, rng.uniform(-.05, .2), -.5), (a[3], .12, -1.45)), rng.uniform(.05, .13), 10))
    return join(out)


def shaft_glow():
    return turned([(.20, 0), (.20, 1.50), (.29, 1.50), (.29, 0)], (0, 0, 0), 'y', 36)


# ================================================================ on a gun
def pipe_brake():
    """Muzzle: a length of the hot one."""
    out = [bush([(.1, .50), (.1, .70), (3.9, .70), (3.9, .60), (3.8, .50)], n=48)]
    out += [bush([(x - .14, .62), (x - .14, .86), (x - .08, .92), (x + .08, .92), (x + .14, .86), (x + .14, .62)], n=48) for x in (.30, 2.0, 3.62)]
    return join(out)


def brake_wrap():
    v = Mud((-.05, 4.0), (-1.1, 1.1), (-1.1, 1.1), .030)
    for x in (.30, 2.0, 3.62):
        for k in range(8):
            a = TAU * k / 8
            v.add(v.hull([(x + p, (.92 + .0) * math.cos(a) + q * math.cos(a + 1.57), .92 * math.sin(a) + q * math.sin(a + 1.57)) for p in (-.11, .11) for q in (-.09, .09)] + [(x + p, 1.02 * math.cos(a) + q * math.cos(a + 1.57), 1.02 * math.sin(a) + q * math.sin(a + 1.57)) for p in (-.09, .09) for q in (-.07, .07)]))
    return v.mesh()


def ring_sight():
    """Top: the ring you step into. Put him in it."""
    v = Mud((-.95, .95), (-1.15, 1.15), (-.05, 2.65), .030)
    v.add(v.box((-.8, .8), (-.50, .50), (0, .36), .05)).add(v.hull([(x, y, z) for x in (-.22, .22) for y, z in ((-.46, .3), (.46, .3), (.36, .72), (-.36, .72))]), .04)
    O = lambda x, r: [(x, r * math.cos(TAU * (k + .5) / 8), 1.55 + r * math.sin(TAU * (k + .5) / 8)) for k in range(8)]
    v.add(v.hull(O(-.20, 1.02) + O(.20, 1.02))).cut(v.rodx(0, 1.55, .80, -9, 9), .03)
    for k in range(8):
        a = TAU * k / 8
        for s in (1, -1):
            v.add(v.egg((s * .20, .90 * math.cos(a), 1.55 + .90 * math.sin(a)), (.05, .06, .06)))
    return v.mesh()


def sight_beams():
    out = [tube([(0, .76 * math.cos(a), 1.55 + .76 * math.sin(a)) for a in L(0, TAU, 48, endpoint=False)], .04, 8, close=True)]
    for a in (.9, -.9):
        c, s = math.cos(a), math.sin(a)
        for o in (-.20, .20):
            q = math.sqrt(.76 ** 2 - o * o)
            for t in (1, -1):
                out.append(tube([(0, -s * o + t * c * .22, 1.55 + c * o + t * s * .22), (0, -s * o + t * c * q, 1.55 + c * o + t * s * q)], .018, 6))
    return join(out + [ball((0, 0, 1.55), .045, 10)])


_HX = dict(to=(0, .42, 0), turn=(0, 90, 180), scale=.56)


def side_hex():
    """Side: a lock, still lit. It is the lamp and the key."""
    return at(hex_key(), **_HX)


def side_cells():
    return at(hex_cells(), **_HX)


def fan_blade():
    """Under: the one that is missing."""
    v = Mud((2.9, 7.4), (-.45, .45), (-1.75, -.05), .028)
    v.add(v.hull([(3.0, .16, -.62), (3.0, -.02, -1.20), (3.0, .04, -.62), (3.0, -.14, -1.20), (6.6, .26, -.30), (6.6, -.12, -1.42), (6.6, .18, -.30), (6.6, -.20, -1.42), (7.2, .10, -.55), (7.1, -.12, -1.30)]))
    for x in (4.2, 5.2, 6.2):
        v.cut(v.worm([(x, .3, -.35), (x + .12, 0, -.86), (x, -.3, -1.40)], .035), .02)
    rng = np.random.default_rng(2)
    for _ in range(7):
        x = rng.uniform(3.8, 7.0)
        v.cut(v.egg((x, -.12, -1.36 - .02 * (x - 5)), (rng.uniform(.05, .12), .3, .07)), .01)
    return v.mesh()


def blade_clamp():
    v = Mud((-.05, 3.7), (-.65, .65), (-1.55, .08), .032)
    v.add(v.box((.2, 3.2), (-.38, .38), (-.34, 0), .05)).add(v.box((.5, 3.4), (-.40, .40), (-1.36, -.28), .07), .04)
    v.cut(v.box((2.6, 9), (-.20, .20), (-1.28, -.52)), .01)
    for x in (.9, 1.8, 2.7):
        for s in (1, -1):
            v.add(v.rody(x, -.82, .15, *sorted((s * .36, s * .54)), .02)).cut(v.box((x - .11, x + .11), sorted((s * .50, s * 9)), (-.84, -.80)))
    return rough(v, 23, .008).mesh()


def tape_mag():
    """Magazine: rewind before use."""
    v = Mud((-1.15, 1.15), (-.75, .75), (-4.05, .1), .032)
    v.add(v.box((-.72, .72), (-.42, .42), (-.7, 0), .05)).add(v.box((-.98, .98), (-.50, .50), (-3.95, -.45), .06), .02)
    for s in (1, -1):
        v.cut(v.box((-.62, .62), sorted((s * .44, s * 9)), (-3.30, -1.10), .05), .02)
        for k in range(4):
            v.cut(v.box((-.80, .80), sorted((s * .47, s * 9)), (-3.82 + .11 * k, -3.76 + .11 * k), .01), .01)
        for x in (-.84, .84):
            for z in (-.62, -3.42):
                v.add(v.egg((x, s * .50, z), (.05, .04, .05)))
    return v.mesh()


def mag_reels():
    out = []
    for z, r in ((-1.68, .50), (-2.74, .34)):
        out.append(turned([(-.42, 0), (-.42, r), (.42, r), (.42, 0)], (0, 0, z), 'y', 40))
    return join(out)


def mag_hubs():
    out = []
    for z in (-1.68, -2.74):
        out.append(turned([(-.455, 0), (-.455, .16), (.455, .16), (.455, 0)], (0, 0, z), 'y', 6))
    return join(out + [slab((.54, .60), (-.46, .46), (-3.28, -1.12), .01), slab((-.60, -.54), (-.46, .46), (-3.28, -1.12), .01)])


_hang = lambda p: at(p, (.05, 0, -1.95), (8, 6, 180), scale=.42)


def tiny_fan():
    """Blow on it."""
    return _hang(town_fan())


def tiny_blades():
    return _hang(join([fan_blades(), fan_hub()]))


def tiny_ring():
    return join([at(ring(.24, .05), (0, 0, -.25)), chain([(0, 0, -.45), (.02, 0, -1.20)], .26, .035)])


SHEET = dict(town_fan=(town_fan, 'town_grey', 0), beam_ring=(beam_ring, 'town_grey', 0), pump_face=(pump_face, 'town_olive', 0), hex_key=(hex_key, 'bronze_black', 0), town_player=(town_player, 'deck_black', 0), pipe_wall=(pipe_wall, 'bronze_black', 0), lamp_block=(lamp_block, 'bronze_black', 0), cargo_box=(cargo_box, 'bronze_moss', 0), shaft_door=(shaft_door, 'town_brown', 0))
WITH = dict(town_fan=[('fan_blades', fan_blades, 'fan_iron'), ('fan_hub', fan_hub, 'rail_silver')], beam_ring=[('ring_beams', ring_beams, 'wafer_blue'), ('ring_floor', ring_floor, 'clean_water')], pump_face=[('face_eyes', face_eyes, 'wafer_red'), ('face_teeth', face_teeth, 'rail_silver')], hex_key=[('hex_cells', hex_cells, 'wafer_gold')], town_player=[('player_tape', player_tape, 'town_grey'), ('player_lights', player_lights, 'wafer_red')],
            pipe_wall=[('pipe_hot', pipe_hot, 'bronze_moss'), ('pipe_joints', pipe_joints, 'rail_silver')], lamp_block=[('block_lamp', block_lamp, 'wafer_ember')], cargo_box=[('cargo_bars', cargo_bars, 'rail_silver')], shaft_door=[('shaft_wire', shaft_wire, 'cable_rot'), ('shaft_glow', shaft_glow, 'wafer_blue')])

# what this mod puts on a gun. Its shots are the engine's own, so nothing here fires
ATTACH = dict(
    PipeBrake=dict(tag='A Length of the Hot One', place='muzzle', size=2, does=dict(hurt=1.1, kick=.8, long=3.9), parts=[('pipe', pipe_brake, 'bronze_moss', 0.0), ('nuts', brake_wrap, 'rail_silver', 0.0)]),
    RingSight=dict(tag='Step In', place='top', size=2, does=dict(sight=(0, 0, 1.55)), parts=[('ring', ring_sight, 'town_grey', 0.0), ('beams', sight_beams, 'wafer_blue', 0.0)]),
    HexLock=dict(tag='Lamp and Key', place='side', size=2, does=dict(light=1), parts=[('lock', side_hex, 'bronze_black', 0.0), ('cells', side_cells, 'wafer_gold', 0.0)]),
    FanBlade=dict(tag='The Missing One', place='under', size=3, does=dict(blade=110), parts=[('blade', fan_blade, 'fan_iron', 0.0), ('clamp', blade_clamp, 'town_olive', 0.0)]),
    TapeMag=dict(tag='Be Kind', place='magazine', size=2, does=dict(more=40), parts=[('case', tape_mag, 'deck_black', 0.0), ('reels', mag_reels, 'cable_rot', 0.0), ('hubs', mag_hubs, 'wafer_white', 0.0)]),
    TinyFan=dict(tag='Blow on It', place='charm', size=1, does={}, parts=[('frame', tiny_fan, 'town_grey', 0.0), ('blades', tiny_blades, 'fan_iron', 0.0), ('chain', tiny_ring, 'rail_silver', 0.0)]))
