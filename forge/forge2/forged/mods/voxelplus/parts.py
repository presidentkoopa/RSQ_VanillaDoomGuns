"""VoxelPlus' own fittings, all of cubes: vanilla Doom's things as somebody with ten colours and a grid would build them. In cm, facing -y, up +z, middle at 0. blocks.py makes the cubes.

    from forge2.forged.mods.voxelplus import parts as P
    P.make('six')  ...        {colour: (v, f, bends)}: every colour a solid of its own, to be put on a gun with bin.at

Do not turn a thing of cubes by a crooked angle beside another: the grid is the look. Everything in ATTACH stands on its own (0, 0, 0) as forge2/mounts.py says: x ahead, y left, z up."""
import functools
import math

import numpy as np

from ...kit.bin import at
from ..mud import Mud
from .blocks import CELL, cubes

LIN = np.linspace
TAU = 2 * math.pi
MAKE = {}


def block(f):
    MAKE[f.__name__] = functools.lru_cache(None)(f)
    return f


make = lambda n: MAKE[n]()
grid = lambda x, y, z, cell=CELL: Mud((-x, x), (-y, y), (-z, z), cell)


def art(v, rows, y, x0, z0, cell=None, deep=1):
    """Pixels: rows of a drawing, '#' and '.', stood up on the plane y, its lower left cube at x0, z0. Gives which cubes."""
    c = cell or v.vox
    m = np.zeros(v.F.shape, bool)
    j = int(round((y - v.y[0]) / v.vox))
    for r, row in enumerate(reversed(rows)):
        for k, ch in enumerate(row):
            if ch in '#X':
                i, l = int(round((x0 + k * c - v.x[0]) / v.vox)), int(round((z0 + r * c - v.z[0]) / v.vox))
                m[i, j:j + deep, l] = True
    return m


def put(v, m):
    v.F = np.where(m, np.float32(.1), v.F)


SMALL = {'A': '.#. #.# ### #.# #.#', 'M': '#...# ##.## #.#.# #...# #...#', 'O': '### #.# #.# #.# ###', 'S': '### #.. ### ..# ###', 'H': '#.# #.# ### #.# #.#', 'E': '### #.. ##. #.. ###', 'L': '#.. #.. #.. #.. ###', '1': '.#. ##. .#. .#. ###', '9': '### #.# ### ..# ###', '3': '### ..# .## ..# ###', 'U': '#.# #.# #.# #.# ###', 'P': '### #.# ### #.. #..', '+': '... .#. ### .#. ...', '0': '### #.# #.# #.# ###', '5': '### #.. ### ..# ###', 'X': '#.# #.# .#. #.# #.#', '!': '# # # . #', ' ': '. . . . .'}


def words(t):
    G = [SMALL[c].split() for c in t]
    return ['.'.join(g[r] for g in G) for r in range(5)]


# ================================================================ off the guns
@block
def six():
    """The chaingun's end: six bright tubes in dark rings, a hole down each."""
    v = grid(2.0, 3.2, 2.0, .165)
    six_ = [(1.05 * math.cos(TAU * k / 6 + .52), 1.05 * math.sin(TAU * k / 6 + .52)) for k in range(6)]
    for x, z in six_:
        v.add(v.rody(x, z, .50, -3.0, 3.0))
    ring = np.zeros(v.F.shape, bool)
    for y0, y1, r in ((-2.8, -2.45, 1.86), (-1.5, -1.15, 1.75), (-.9, -.55, 1.75), (1.9, 3.1, 1.92)):
        q = v.rody(0, 0, r, y0, y1)
        v.add(q)
        ring |= q > 0
    for x, z in six_:
        v.cut(v.rody(x, z, .24, -9, 9))
    return cubes(v, block_barrel=None, block_grey=ring)


@block
def saw():
    """The saw's bar: black, and a chain that is nothing but teeth and gaps."""
    v = Mud((-3.2, 3.0), (-.4, .4), (-1.6, 1.6), .165)
    out = [(-3.2, -1.05), (1.9, -1.05), (2.4, -.75), (2.65, -.3), (2.65, .3), (2.4, .75), (1.9, 1.05), (-3.2, 1.05)]
    d = v.side(out)
    v.add(v.plate(d, .27, 0))
    big = v.plate(d + np.float32(.34), .13, 0) > 0
    a = np.arctan2(v.Z, v.X - np.float32(1.75))
    run = np.where(np.broadcast_to(v.X < 1.75, v.F.shape), np.broadcast_to(v.X, v.F.shape), np.broadcast_to(1.75 + a * 1.2 * np.sign(v.Z), v.F.shape))
    teeth = big & ~(v.F > 0) & ((np.floor(run / .33).astype(int) % 3) != 0)
    v.F = np.where(teeth, np.float32(.1), v.F)
    slot = np.broadcast_to((np.abs(v.Z) < .28) & (v.X > -2.6) & (v.X < 1.4) & (np.abs(v.Y) > .2), v.F.shape)
    return cubes(v, block_black=None, block_grey=slot, block_barrel=teeth)


@block
def grille():
    """The plasma rifle's middle: sand-coloured hoops over a dark box, and in its nose the blue."""
    v = Mud((-3.0, 3.0), (-1.5, 1.5), (-1.6, 1.6), .18)
    v.add(v.box((-2.9, 2.9), (-1.0, 1.0), (-1.1, 1.1)))
    ribs = np.zeros(v.F.shape, bool)
    for k in range(7):
        x = -2.55 + .54 * k
        q = v.box((x - .15, x + .15), (-1.35, 1.35), (-1.45, 1.45))
        v.add(q)
        ribs |= q > 0
    nose = v.box((1.35, 2.9), (-1.25, 1.25), (-1.35, 1.35))
    v.add(nose)
    win = (v.box((1.85, 2.45), (-1.4, -1.0), (-.36, .36)) > 0) | (v.box((1.85, 2.45), (1.0, 1.4), (-.36, .36)) > 0) | (v.box((2.5, 3.2), (-.5, .5), (-.5, .5)) > 0)
    for z in (-.95, -.70 + .02, .72, .98):
        for s in (1, -1):
            v.cut(v.box((1.6, 2.6), (s * 1.25 - .10, s * 1.25 + .10), (z - .08, z + .08)))
    return cubes(v, block_black=None, grille_sand=ribs, ray_blue=win)


@block
def vent():
    """The BFG's side: white, a red eye, and slots with the green coming through."""
    v = Mud((-2.8, 2.8), (-.9, .5), (-1.75, 1.75), .175)
    v.add(v.box((-2.6, .75), (-.55, .4), (-1.45, 1.45)))
    v.add(v.box((-2.4, .2), (-.75, .4), (-1.6, 1.2)))
    dark = v.box((.75, 2.6), (-.40, .4), (-1.35, 1.35))
    v.add(dark)
    grey = v.box((-.55, .75), (-.75, .4), (-1.1, .85))
    v.add(grey)
    glow = np.zeros(v.F.shape, bool)
    for x in LIN(1.1, 2.3, 4):
        for z0, z1 in ((-1.1, -.28), (.28, 1.1)):
            glow |= v.box((x - .09, x + .09), (-.5, -.2), (z0, z1)) > 0
    glow |= v.box((1.0, 2.4), (-.5, -.2), (-.09, .09)) > 0
    v.F = np.where(glow & (np.broadcast_to(v.Y, v.F.shape) < -.40), np.float32(-.1), v.F)
    for x in LIN(-.35, .55, 3):
        v.cut(v.box((x - .09, x + .09), (-1, -.6), (-.85, .6)))
    lamp = np.broadcast_to((np.abs(v.X + 1.45) + np.abs(v.Z - .55) < .62) & (v.Y < -.70), v.F.shape)
    v.F = np.where(np.broadcast_to((np.abs(v.X + 1.45) + np.abs(v.Z - .55) < .62) & (v.Y < -.70) & (v.Y > -.95), v.F.shape), np.float32(.1), v.F)
    return cubes(v, block_white=None, block_grey=grey, block_black=dark, core_green=glow, lamp_red=lamp)


@block
def lamp():
    """The red button by everything's grip, as big as a fist, in a stepped collar."""
    v = grid(1.8, 1.1, 1.8, .18)
    v.add(v.rody(0, 0, 1.65, -.3, .9)), v.add(v.rody(0, 0, 1.35, -.55, .9))
    v.add(v.egg((0, -.45, 0), (.95, .55, .95)))
    r = np.hypot(v.X, v.Z)
    red = np.broadcast_to((r < .98) & (v.Y < -.30), v.F.shape)
    ring = np.broadcast_to((r < 1.40) & (v.Y < -.30), v.F.shape)
    for a in range(4):
        v.cut(v.rody(1.45 * math.cos(math.pi * (a + .5) / 2), 1.45 * math.sin(math.pi * (a + .5) / 2), .13, -1, 0))
    return cubes(v, block_black=None, block_grey=ring, lamp_red=red)


@block
def shells():
    """Two for the double: red, a brass end, a hole in the end of each where the shot was."""
    v = Mud((-1.7, 1.7), (-.85, .85), (-1.9, 1.9), .165)
    for x in (-.80, .80):
        v.add(v.lathe([(-1.75, .82), (-1.55, .82), (-1.5, .70), (1.6, .70)], (x, 0)))
    v.cut(v.lathe([(1.25, .42), (3, .42)], (.80, 0)))
    brass = np.broadcast_to(v.Z < -.72, v.F.shape)
    return cubes(v, shell_red=None, shell_brass=brass)


@block
def rocket():
    """A rocket: brown, stepped to its point, four fins."""
    v = grid(1.4, 1.4, 2.5, .18)
    v.add(v.lathe([(-1.7, .62), (-1.6, .80), (.6, .80), (1.2, .66), (1.8, .40), (2.25, .14)]))
    for k in range(4):
        a = math.pi * k / 2 + .785
        c, s = math.cos(a), math.sin(a)
        q = np.minimum(np.minimum(np.float32(1.35) - np.hypot(v.X, v.Y), np.float32(.14) - np.abs(v.X * s - v.Y * c)), np.minimum(v.X * c + v.Y * s, np.minimum(v.Z + np.float32(2.3), np.float32(-.9) - v.Z - (np.hypot(v.X, v.Y) - .8))))
        v.add(np.broadcast_to(q, v.F.shape).astype(np.float32))
    v.add(v.lathe([(-2.2, .36), (-1.6, .45)]))
    band = np.broadcast_to((v.Z > .25) & (v.Z < .62), v.F.shape)
    tail = np.broadcast_to(v.Z < -1.65, v.F.shape) & np.broadcast_to(np.hypot(v.X, v.Y) < .5, v.F.shape)
    fins = np.broadcast_to(np.hypot(v.X, v.Y) > .86, v.F.shape)
    return cubes(v, stock_brown=None, block_grey=band, crate_green=fins, bang_orange=tail)


@block
def knuckles():
    """The oldest weapon in it: four fingers and a thumb, in a black cuff."""
    v = Mud((-1.9, 1.9), (-1.5, 1.3), (-2.0, 1.5), .19)
    v.add(v.box((-1.35, 1.35), (-.6, 1.0), (-.9, 1.05)))
    for k, x in enumerate((-1.14, -.38, .38, 1.14)):
        h = (0, .19, .19, 0)[k]
        v.add(v.box((x - .29, x + .29), (-1.25, .2), (-.25 + h, 1.2 + h))), v.add(v.box((x - .29, x + .29), (-1.05, .2), (-.85, .3)))
    v.add(v.box((-1.35, .55), (-1.35, -.8), (-1.0, -.42)))
    v.add(v.box((-1.5, 1.5), (-.75, 1.15), (-1.85, -.95)))
    cuff = np.broadcast_to(v.Z < -1.0, v.F.shape) & np.broadcast_to((v.Y > -.8), v.F.shape)
    line = cuff & np.broadcast_to((v.Z > -1.5) & (v.Z < -1.28), v.F.shape)
    return cubes(v, knuckle=None, block_black=cuff, block_grey=line)


@block
def butt():
    """A stock, cut out of steps, a black heel on it."""
    v = Mud((-3.3, 3.0), (-.7, .7), (-1.9, 1.2), .19)
    out = [(-2.9, .75), (-1.2, .80), (.2, .70), (1.3, .95), (2.8, .95), (2.8, .1), (1.6, .1), (1.1, -.55), (.3, -.55), (-1.0, -.45), (-2.2, -1.25), (-2.9, -1.6)]
    v.add(v.plate(out, .48, .18))
    heel = np.broadcast_to(v.X < -2.45, v.F.shape)
    return cubes(v, stock_orange=None, block_black=heel)


@block
def skull():
    """What you aim at a menu with: horned, and it is looking at you."""
    v = Mud((-2.2, 2.2), (-1.3, 1.2), (-1.7, 1.9), .165)
    v.add(v.egg((0, .1, .35), (1.15, 1.0, 1.0))), v.add(v.box((-.62, .62), (-.85, .4), (-1.3, -.2))), v.add(v.box((-.98, .98), (-.75, .3), (-.5, .15)))
    horns = v.worms([(1.0, .1, .75), (1.55, .05, 1.0), (1.95, 0, 1.55)], [.34, .26, .10])
    v.add(horns)
    v.cut(v.box((.22, .86), (-3, -.35), (-.14, .46))), v.cut(v.box((-.86, -.22), (-3, -.35), (-.14, .46))), v.cut(v.box((-.12, .12), (-3, -.62), (-.45, -.18)))
    for x in (-.40, 0, .40):
        v.cut(v.box((x - .09, x + .09), (-3, -.55), (-1.4, -1.0)))
    v.cut(v.box((-.62, .62), (-3, -.68), (-.92, -.76)))
    eye = np.broadcast_to((np.abs(np.abs(v.X) - .50) < .2) & (np.abs(v.Z - .14) < .17) & (v.Y < -.05) & (v.Y > -.42), v.F.shape)
    v.F = np.where(eye, np.float32(.1), v.F)
    return cubes(v, skull_bone=None, stock_brown=(horns > 0) & np.broadcast_to(np.abs(v.X) > 1.0, v.F.shape), lamp_red=eye)


@block
def double():
    """Two barrels with a ladder between them and a red bead: both holes go all the way."""
    v = Mud((-1.5, 1.5), (-3.2, 3.2), (-1.0, 1.35), .165)
    for x in (-.68, .68):
        v.add(v.rody(x, 0, .72, -3.0, 3.1))
    v.add(v.box((-.35, .35), (-3.0, 3.1), (-.35, .72)))
    for y in np.arange(-2.4, 3.0, .83):
        v.cut(v.box((-.3, .3), (y - .17, y + .17), (.45, 2)))
    wood = v.box((-1.35, 1.35), (.2, 3.1), (-.95, -.25))
    v.add(wood)
    bead = v.box((-.17, .17), (-2.95, -2.6), (.6, 1.12))
    v.add(bead)
    for x in (-.68, .68):
        v.cut(v.rody(x, 0, .42, -9, 9))
    return cubes(v, block_black=None, stock_brown=wood, lamp_red=(bead > 0) & np.broadcast_to(v.Z > .75, v.F.shape))


@block
def ball_nose():
    """The rocket launcher's round nose, a spade cut in it, and the pipe behind. Open right through."""
    v = grid(1.7, 2.8, 1.7, .18)
    v.add(v.egg((0, -1.45, 0), (1.6, 1.25, 1.6))), v.add(v.rody(0, 0, 1.05, -1.2, 2.7))
    ring = np.zeros(v.F.shape, bool)
    for y in (.2, .75, 1.3):
        q = v.rody(0, 0, 1.28, y, y + .3)
        v.add(q)
        ring |= q > 0
    v.cut(v.rody(0, -.10, .62, -9, 9)), v.cut(v.box((-.25, .25), (-9, -1.3), (.3, 1.05))), v.cut(v.box((-.44, .44), (-9, -1.5), (.3, .72)))
    face = np.broadcast_to(v.Y < -2.15, v.F.shape)
    return cubes(v, block_black=None, block_grey=ring | face)


@block
def cell():
    """A battery: four amber tubes standing in a dark case, three grey caps."""
    v = Mud((-2.1, 2.1), (-1.1, 1.0), (-1.6, 1.8), .175)
    v.add(v.box((-1.9, 1.9), (-.8, .85), (-1.4, 1.1)))
    v.add(v.box((-1.55, 1.55), (-.6, .7), (1.0, 1.35)))
    v.cut(v.box((-1.6, 1.6), (-3, -.45), (-.95, .75)))
    amber, caps = np.zeros(v.F.shape, bool), np.zeros(v.F.shape, bool)
    for k, x in enumerate((-1.15, -.38, .38, 1.15)):
        q = v.box((x - .21, x + .21), (-.75, -.3), (-.95, (.55, .15, .62, -.15)[k]))
        v.add(q)
        amber |= q > 0
    for x in (-.95, 0, .95):
        q = v.lathe([(1.2, .33), (1.62, .33)], (x, .05))
        v.add(q)
        caps |= q > 0
    foot = np.broadcast_to(v.Z < -1.05, v.F.shape)
    return cubes(v, block_black=None, block_grey=caps | foot, bang_orange=amber)


@block
def crate():
    """The green box, and the word on it, a cube to a dot."""
    v = Mud((-2.3, 2.3), (-1.2, 1.2), (-1.5, 1.4), .165)
    v.add(v.box((-2.05, 2.05), (-.9, .95), (-1.3, .75))), v.add(v.box((-2.2, 2.2), (-1.05, 1.1), (.6, 1.15)))
    w = words('AMMO')
    m = art(v, w, -.99, -(len(w[0]) - 1) * .165 / 2, -.72)
    put(v, m)
    latch = v.box((-.3, .3), (-1.2, -.8), (.35, .85))
    v.add(latch)
    lid = np.broadcast_to(v.Z > .55, v.F.shape)
    return cubes(v, crate_green=None, block_black=lid & np.broadcast_to(v.Z < .72, v.F.shape), shell_brass=m, block_barrel=latch)


@block
def bang():
    """A flash, held still: white in the middle, orange round it, red at the tips."""
    v = grid(2.2, 1.0, 2.2, .20)
    r = np.sqrt(v.X ** 2 + (v.Y * 1.8) ** 2 + v.Z ** 2)
    a = np.arctan2(v.Z, v.X)
    reach = 1.05 + .95 * np.abs(np.cos(a * 2)) ** 3 + .22 * np.cos(a * 7 + 1)
    v.add(np.broadcast_to(reach - r, v.F.shape).astype(np.float32))
    q = np.broadcast_to(np.hypot(v.X, v.Z) / reach, v.F.shape)                                            # as it is seen, not how deep it is
    return cubes(v, ember_block=None, lamp_red=q < .84, bang_orange=q < .62, bang_white=q < .36)


# ================================================================ what it hangs on a gun
@block
def a_hush():
    """A silencer with corners. Bored through."""
    v = Mud((-.6, 11.8), (-1.75, 1.75), (-1.75, 1.75), .19)
    v.add(v.rodx(0, 0, 1.08, -.4, .9)), v.add(v.rodx(0, 0, 1.55, .7, 11.4))
    band = np.zeros(v.F.shape, bool)
    for x in (1.2, 1.8, 10.2, 10.8):
        band |= np.broadcast_to(np.abs(v.X - x) < .10, v.F.shape)
    for k in range(4):
        for x in np.arange(3.0, 9.4, 1.55):
            c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
            v.cut(v.box((x, x + .85), (c * 1.45 - .28, c * 1.45 + .28), (s * 1.45 - .28, s * 1.45 + .28)))
    v.cut(v.rodx(0, 0, .56, -9, 99))
    return cubes(v, block_black=None, block_grey=band)


@block
def a_dot():
    """One cube to aim with. It stands on nothing: a red one in the middle of a frame."""
    v = Mud((-1.6, 1.6), (-1.6, 1.6), (.09, 3.7), .18)
    v.add(v.box((-1.4, 1.4), (-1.0, 1.0), (0, .5))), v.add(v.box((-.5, .5), (-1.45, 1.45), (.4, 3.6)))
    v.cut(v.box((-2, 2), (-1.05, 1.05), (.75, 3.2)))
    dot = v.box((-.10, .10), (-.10, .10), (1.9, 2.1))
    post = v.box((-.10, .10), (-.10, .10), (.5, 1.9))
    v.add(post), v.add(dot)
    red = np.broadcast_to((np.abs(v.X) < .1) & (np.abs(v.Y) < .1) & (v.Z > 1.88) & (v.Z < 2.1), v.F.shape)
    v.F = np.where(red, np.float32(.1), v.F)
    top = np.broadcast_to(v.Z > 3.3, v.F.shape)
    return cubes(v, block_black=None, block_grey=top, ray_cyan=np.broadcast_to((v.Z > 3.3) & (np.abs(v.Y) < .4) & (v.X < -.3), v.F.shape), lamp_red=red)


@block
def a_lamp():
    """A lantern: four black posts, a roof in steps, a white-hot cube of cubes."""
    v = Mud((-1.3, 1.3), (.1, 3.7), (-1.9, 1.9), .20)
    v.add(v.box((-.7, .7), (0, .5), (-.9, .9))), v.add(v.box((-.3, .3), (.3, 1.3), (.9, 1.3)))
    v.add(v.box((-1.1, 1.1), (1.1, 3.3), (1.0, 1.3))), v.add(v.box((-.7, .7), (1.5, 2.9), (1.2, 1.7))), v.add(v.box((-1.1, 1.1), (1.1, 3.3), (-1.5, -1.1)))
    for x in (-.95, .95):
        for y in (1.25, 3.15):
            v.add(v.box((x - .12, x + .12), (y - .12, y + .12), (-1.3, 1.2)))
    fire = v.box((-.52, .52), (1.7, 2.7), (-1.0, .52))
    v.add(fire)
    hot = np.broadcast_to((v.Z > -.75) & (v.Z < .2), v.F.shape)
    return cubes(v, block_black=None, bang_orange=fire, bang_white=(fire > 0) & hot)


@block
def a_tube():
    """A rocket tube slung under: green, two yellow bars, its rocket showing."""
    v = Mud((-3.8, 6.0), (-1.75, 1.75), (-3.9, .1), .20)
    z = -2.1
    v.add(v.rodx(0, z, 1.55, -3.2, 5.6)), v.add(v.box((-2.4, 2.4), (-.7, .7), (-1.0, 0)))
    v.cut(v.rodx(0, z, 1.15, -1.0, 9))
    tip = np.minimum(np.interp(v.x, [-1.2, 4.0, 5.0, 5.7], [.95, .95, .60, .15]).astype(np.float32)[:, None, None] - np.hypot(v.Y, v.Z - np.float32(z)), np.minimum(v.X + np.float32(1.3), np.float32(5.7) - v.X))
    v.add(np.broadcast_to(tip, v.F.shape))
    bars = np.broadcast_to((np.abs(v.X - 1.0) < .32) | (np.abs(v.X - 2.4) < .32), v.F.shape) & np.broadcast_to(np.hypot(v.Y, v.Z - z) > 1.2, v.F.shape)
    ends = np.broadcast_to((v.X > 4.9) | (v.X < -2.5), v.F.shape) & np.broadcast_to(np.hypot(v.Y, v.Z - z) > 1.0, v.F.shape)
    trig = v.box((-3.6, -2.6), (-.22, .22), (-3.8, -3.3))
    v.add(trig)
    return cubes(v, crate_green=None, block_black=np.broadcast_to(v.Z > -.9, v.F.shape) | ends | (trig > 0), saw_yellow=bars, stock_brown=tip)


@block
def a_saw():
    """A short saw for a bayonet: the bar, its teeth, and a yellow box to run it."""
    v = Mud((-4.0, 13.4), (-1.05, 1.05), (-3.3, .1), .20)
    motor = v.box((-3.6, 1.4), (-.82, .82), (-2.9, -.3))
    v.add(motor), v.add(v.box((-2.6, .6), (-.6, .6), (-.6, 0)))
    for x in np.arange(-3.0, .6, 1.0):
        for z in (-2.3, -1.5):
            for s in (1, -1):
                v.cut(v.box((x, x + .5), (s * .82 - .12, s * .82 + .12), (z, z + .4)))
    d = v.side([(1.0, -2.5), (11.6, -2.5), (12.5, -2.0), (12.5, -1.3), (11.6, -.9), (1.0, -.9)])
    bar = v.plate(d, .21, 0)
    v.add(bar)
    big = (v.plate(d + np.float32(.40), .11, 0) > 0) & ~(v.F > 0) & np.broadcast_to(v.X > 1.4, v.F.shape)
    k = np.floor((v.X + v.Z * np.where(v.X > 11.8, 1.0, 0)) / .4).astype(int) % 3
    teeth = big & np.broadcast_to(k != 0, v.F.shape)
    v.F = np.where(teeth, np.float32(.1), v.F)
    pin = v.box((-3.5, -2.9), (-.3, .3), (-.5, -.1))
    v.add(pin)
    return cubes(v, block_black=None, saw_yellow=motor, block_barrel=teeth, lamp_red=(pin > 0) & np.broadcast_to(v.X < -2.9, v.F.shape))


@block
def a_box():
    """The green box again, under the magazine: more."""
    v = Mud((-2.7, 2.7), (-1.9, 1.9), (-3.7, .7), .20)
    v.add(v.box((-2.4, 2.4), (-1.5, 1.5), (-3.4, .1))), v.add(v.box((-2.6, 2.6), (-1.7, 1.7), (-.2, .4)))
    v.cut(v.box((-1.7, 1.7), (-1.1, 1.1), (-.9, 9)))
    w = words('AMMO')
    m = np.zeros(v.F.shape, bool)
    for r, row in enumerate(reversed(w)):
        for k, ch in enumerate(row):
            if ch == '#' and r < 5:
                i = int(np.abs(v.x).argmin()) + len(row) // 2 - k                                # one cube a dot, on the cubes' own grid: between them the word broke up
                m |= np.broadcast_to((v.X == v.x[i]) & (np.abs(v.Y - 1.7) < .1) & (v.Z == v.z[int(np.abs(v.z + 2.3).argmin()) + r]), v.F.shape)
    put(v, m)
    return cubes(v, crate_green=None, block_black=np.broadcast_to((v.Z > -.25) & (v.Z < 0), v.F.shape), shell_brass=m)


@block
def a_heart():
    """An extra life, on a chain of three cubes."""
    v = Mud((-1.2, 1.2), (-.5, .5), (-3.5, .1), .18)
    R = ['.##...##.', '####.####', '#########', '#########', '#########', '.#######.', '..#####..', '...###...', '....#....']
    m = np.zeros(v.F.shape, bool)
    for j in (-.18, 0, .18):
        m |= art(v, R if j == 0 else ['.........'] + ['.' + r[1:-1] + '.' for r in R[1:-1]] + ['.........'], j, -.72, -3.0)
    put(v, m)
    for z in (-.09, -.27, -.45, -.63, -.81, -.99, -1.17, -1.35, -1.53, -1.71, -1.89):
        v.add(v.box((-.10, .10), (-.10, .10), (z - .1, z + .1)))
    for z in (-.27, -.63, -.99):
        v.add(v.box((-.28, .28), (-.10, .10), (z - .09, z + .09)))
    shine = m & np.broadcast_to((v.X < -.30) & (v.X > -.62) & (v.Z > -1.98) & (v.Z < -1.60), v.F.shape) & np.broadcast_to(np.abs(v.Y) > .1, v.F.shape)
    return cubes(v, block_grey=None, shell_red=m, block_white=shine)


def _colours(n, turn=None):
    """Every colour of a thing as sheet.py wants them: [(name, how, material)]."""
    return [('%s_%s' % (n, c), (lambda c=c: at(make(n)[c], turn=turn) if turn else make(n)[c]), c) for c in make(n)]


T = (0, 0, -30)
TURN = dict(six=T, double=T, ball_nose=(0, 0, -22), rocket=(0, 24, 0))
NAMES = ('six', 'saw', 'grille', 'vent', 'lamp', 'shells', 'rocket', 'knuckles', 'butt', 'skull', 'double', 'ball_nose', 'cell', 'crate', 'bang')
_all = {n: _colours(n, TURN.get(n)) for n in NAMES}
# name: (its solid, its material on the sheet, blood on it 0..1: none here, that is Blood's)
SHEET = {n: (q[0][1], q[0][2], 0) for n, q in _all.items()}
WITH = {n: q[1:] for n, q in _all.items() if len(q) > 1}
_p = lambda n: [(c, (lambda c=c: make(n)[c]), c, 0) for c in make(n)]
ATTACH = dict(
    hush=dict(tag='Square Silencer', place='muzzle', size=2, does=dict(quiet=.8, long=11.2, spread=.9), parts=_p('a_hush')),
    dot=dict(tag='One Cube Sight', place='top', size=1, does=dict(sight=(0, 0, 2.0)), parts=_p('a_dot')),
    lamp=dict(tag='Cube Lantern', place='side', size=1, does=dict(light=1), parts=_p('a_lamp')),
    tube=dict(tag='Rocket Tube', place='under', size=3, does=dict(fires='Rocket', ammo='RocketAmmo', wait=40), parts=_p('a_tube')),
    saw=dict(tag='Saw Bayonet', place='under', size=2, does=dict(blade=70), parts=_p('a_saw')),
    box=dict(tag='Ammo Box', place='magazine', size=2, does=dict(more=30), parts=_p('a_box')),
    heart=dict(tag='Extra Life', place='charm', size=1, does={}, parts=_p('a_heart')))
