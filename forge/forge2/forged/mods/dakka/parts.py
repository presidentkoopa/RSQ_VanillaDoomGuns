"""DakkaPoints' own fittings. The mod's one idea is MORE: three launchers bolted together, two cannons that shoot your empties, a score. So: everything here comes in threes, or is made of what was left over.
In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.dakka import parts as P
    P.dome()  P.triple()  ...        each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)

Everything in ATTACH stands on its own (0, 0, 0) as forge2/mounts.py says: x ahead, y left, z up."""
import math

import numpy as np

from ...kit.bin import at, cartridge, chain, tube
from ...kit.solids import join, spline
from ..knack import ball, bush
from ..mud import Mud

C3 = lambda *P: spline(np.asarray(P, float), 7)
LIN = np.linspace
TAU = 2 * math.pi
SEG = dict(a=((-.36, .80), (.36, .80)), b=((.44, .72), (.44, .08)), c=((.44, -.08), (.44, -.72)), d=((-.36, -.80), (.36, -.80)), e=((-.44, -.08), (-.44, -.72)), f=((-.44, .72), (-.44, .08)), g=((-.36, 0), (.36, 0)))
DIGIT = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcfgd'}


def nugget(v, c, r, seed, n=16, flat=1.0):
    """A lump broken, not turned: flat faces, sharp corners."""
    rng = np.random.default_rng(seed)
    P = rng.normal(size=(n, 3))
    P = P / np.linalg.norm(P, axis=1)[:, None] * rng.uniform(.80, 1.08, n)[:, None] * r * (1, flat, 1) + c
    return v.near(P.min(0), P.max(0), lambda u: Mud.hull(_as(u, v), P))


def _as(u, v):
    q = Mud.__new__(Mud)
    q.X, q.Y, q.Z, q.F = u.X, u.Y, u.Z, np.empty((u.X.shape[0], u.Y.shape[1], u.Z.shape[2]))
    return q


# ================================================================ barrels, more of them
def dome(vox=.038):
    """The minigun from the front: six holes in a bright dome, and a second dome behind it, with windows between. Bored right through."""
    v = Mud((-2.15, 2.15), (-2.9, 2.6), (-2.15, 2.15), vox)
    v.add(v.lathe([(-2.62, .62), (-2.52, .98), (-2.30, 1.32), (-1.95, 1.58), (-1.45, 1.72), (-1.05, 1.74), (-.95, 1.62), (-.80, 1.58)], axis='y'))
    v.add(v.lathe([(-.85, 1.50), (-.62, 1.78), (-.25, 1.96), (.30, 2.02), (.62, 1.98), (.72, 1.80), (2.4, 1.72), (2.5, 1.60)], axis='y'), .02)
    six = [(1.02 * math.cos(TAU * k / 6), 1.02 * math.sin(TAU * k / 6)) for k in range(6)]
    for k in range(6):
        a = TAU * (k + .5) / 6
        c, s = math.cos(a), math.sin(a)
        v.cut(v.worm([(1.62 * c, -2.35, 1.62 * s), (1.86 * c, -1.40, 1.86 * s)], [.30, .24]), .07)                        # scooped between the barrels
        v.cut(v.worm([(1.98 * c, 1.05, 1.98 * s), (1.98 * c, 1.95, 1.98 * s)], .34), .06)
        v.cut(v.worm([(2.16 * c, -.30, 2.16 * s), (2.20 * c, .30, 2.20 * s)], .24), .05)
        c, s = math.cos(TAU * k / 6), math.sin(TAU * k / 6)
        v.add(v.egg((1.90 * c, .10, 1.90 * s), (.16, .16, .16)), .02)
    for x, z in six:
        v.cut(v.rody(x, z, .30, -9, 9), .05)
    v.cut(v.rody(0, 0, .26, -9, 9), .05)
    return v.mesh()


def triple(vox=.038):
    """Three launchers made one: tubes in a row, open at both ends. Its two straps: triple_straps; what is in the tubes: triple_rockets."""
    v = Mud((-2.55, 2.55), (-2.9, 2.9), (-1.05, 1.05), vox)
    for x in (-1.55, 0, 1.55):
        v.add(v.lathe([(-2.7, .74), (-2.6, .82), (-2.2, .82), (-2.1, .76), (2.2, .76), (2.3, .84), (2.7, .84)], (x, 0), 'y'), .04)
    for x in (-1.55, 0, 1.55):
        v.cut(v.rody(x, 0, .62, -9, 9), .05)
    return v.mesh()


def triple_straps(vox=.036):
    v = Mud((-2.75, 2.75), (-2.1, 2.1), (-1.35, 1.45), vox)
    for y0, y1 in ((-1.75, -1.05), (1.05, 1.80)):
        v.add(v.box((-2.55, 2.55), (y0, y1), (-1.05, 1.05), .30))
        for x in (-.78, .78):
            v.cut(v.box((x - .16, x + .16), (y0 - 1, y1 + 1), (.86, 2), .02), .05), v.cut(v.box((x - .16, x + .16), (y0 - 1, y1 + 1), (-2, -.86), .02), .05)
        for x in (-2.12, 2.12, 0):
            v.add(v.lathe([(1.0, .26), (1.20, .24), (1.26, .16)], (x, (y0 + y1) / 2)), .02)
        for x in (-1.55, 0, 1.55):
            v.cut(v.rody(x, 0, .775, -9, 9), .03)
    return v.mesh()


def triple_rockets():
    out = []
    for x, y in ((-1.55, -.10), (0, -.45), (1.55, -.10)):
        out.append(bush([(y - 2.75, .02), (y - 2.70, .14), (y - 2.40, .34), (y - 1.95, .50), (y - 1.60, .55), (y + 1.4, .55), (y + 1.5, .40), (y + 1.9, .44), (y + 1.9, .02)], 'y', (x, 0, 0), 44))
    return join(out)


def lance(vox=.036):
    """The Lancer's two noses, ribbed like knuckles, a spine between them. Both open. What breathes out of them: lance_vents."""
    v = Mud((-1.95, 1.95), (-3.0, 2.6), (-1.15, 1.35), vox)
    for x in (-.95, .95):
        v.add(v.lathe([(-2.8, .34), (-2.7, .46), (-2.2, .62), (-1.2, .84), (2.4, .90)], (x, 0), 'y'))
        for k in range(8):
            y = -2.15 + .56 * k
            r = np.interp(y, [-2.2, -1.2, 2.4], [.62, .84, .90])
            v.add(v.hoop((x, y, 0), r - .02, .125), .03)
        for k in range(3):
            y = -1.86 + .56 * k
            v.cut(v.box((x - .42, x + .42), (y - .13, y + .13), (.42, 2), .05), .04)
    v.add(v.box((-.34, .34), (-1.6, 2.4), (-.55, .95), .10), .06)
    for k in range(6):
        v.add(v.box((-.24, .24), (-1.35 + .62 * k, -1.0 + .62 * k), (.8, 1.18), .08), .03)
    v.add(v.box((-1.5, 1.5), (.3, 2.4), (-1.0, -.4), .14), .10)
    for x in (-.95, .95):
        v.cut(v.rody(x, 0, .27, -9, 9), .05)
        v.cut(v.lathe([(-3.4, .40), (-2.6, .27), (-2.5, 0)], (x, 0), 'y'), .02)
    return v.mesh()


lance_vents = lambda: join([bush([(y - .115, .30), (y - .115, .56 + .10 * k), (y + .115, .58 + .10 * k), (y + .115, .30)], 'y', (x, 0, 0), 48) for x in (-.95, .95) for k, y in enumerate((-1.86, -1.30, -.74))])


def stack(vox=.036):
    """One muzzle brake is good. So."""
    v = Mud((-1.65, 1.65), (-3.6, 2.7), (-1.55, 1.55), vox)
    v.add(v.rody(0, 0, .74, -3.0, 2.5, .05))
    for y, w, h in ((-3.35, 1.45, 1.30), (-1.45, 1.22, 1.08), (.30, 1.02, .92)):
        v.add(v.box((-w, w), (y, y + 1.42), (-h, h), .22), .05)
        for k in (0, 1):
            v.cut(v.box((-9, 9), (y + .24 + .56 * k, y + .54 + .56 * k), (-h * .58, h * .58), .06), .05)
        v.cut(v.box((-w * .5, w * .5), (y + .24, y + .54), (h * .4, 9), .05), .04), v.cut(v.box((-w * .5, w * .5), (y + .80, y + 1.10), (h * .4, 9), .05), .04)
        for s in (1, -1):
            v.add(v.rody(s * w * .74, -h * .78, .12, y - .05, y + .1, .03), .01)
    for k in range(3):
        v.add(v.hoop((0, 1.95 + .22 * k, 0), .74, .085), .02)
    v.cut(v.rody(0, 0, .46, -9, 9), .05)
    return v.mesh()


# ================================================================ left over
def bale(vox=.040):
    """A block out of the scrap press, wired round. Its wire: bale_wire."""
    v = Mud((-2.0, 2.0), (-1.35, 1.35), (-1.6, 1.6), vox)
    v.add(v.box((-1.62, 1.62), (-.98, .98), (-1.22, 1.22), .16))
    rng = np.random.default_rng(6)
    for k in range(170):                                                                                            # its faces are what was thrown in
        f = rng.integers(0, 6)
        u, w = rng.uniform(-1, 1, 2)
        c = [(1.45, .85 * u, 1.08 * w), (-1.45, .85 * u, 1.08 * w), (1.50 * u, -.80, 1.08 * w), (1.50 * u, -.80, 1.08 * w), (1.50 * u, .80, 1.08 * w), (1.50 * u, .85 * w, 1.05)][f]
        v.add(nugget(v, np.array(c), rng.uniform(.22, .36), 100 + k, 9), .01)
    for x, z, a in ((-.9, .35, .4), (.55, -.55, 2.1), (.25, .75, 1.2)):                                              # and three cases that kept their shape
        d = np.array([math.cos(a), 0, math.sin(a)])
        o = np.array([x, -1.02, z])
        v.add(v.capsule(o - d * .32, o + d * .32, .15), .01)
    return v.mesh()


def bale_wire():
    out = []
    for x in (-.85, .80):
        P = np.array([(x, -1.06, -1.28), (x + .04, -1.13, 0), (x, -1.06, 1.28), (x - .03, 0, 1.36), (x, 1.06, 1.28), (x + .03, 1.12, 0), (x, 1.06, -1.28), (x, 0, -1.33)])
        out.append(tube(spline(P, 8, closed=True), .062, 10, close=True))
        t = LIN(0, 1, 40)
        for q in (0, math.pi):
            out.append(tube(np.c_[x + .30 * t, -1.18 + .06 * np.sin(TAU * 3 * t + q), .55 + .30 * t + .06 * np.cos(TAU * 3 * t + q)], .045, 8))
    return join(out)


def slag(vox=.034):
    """What the Scrapper throws: one lump, melting, a splash frozen off it."""
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-1.75, 1.85), vox)
    v.add(nugget(v, np.zeros(3), 1.55, 3, 26))
    for k, (d, r) in enumerate((((.9, -.7, .8), .55), ((-1.0, -.5, -.5), .60), ((.2, -.9, -.9), .50), ((-.4, -.6, 1.1), .52))):
        v.add(nugget(v, np.array(d), r, 40 + k, 14), .02)
    return v.mesh()


def cluster(vox=.034):
    """The shotgun's sticky grenade: a shell with five small ones strapped round it, waiting. The five: cluster_five."""
    v = Mud((-1.65, 1.65), (-1.65, 1.65), (-2.4, 2.1), vox)
    v.add(v.lathe([(-2.2, .72), (-2.15, .98), (-1.95, .98), (-1.85, .86), (-1.2, .86), (-1.1, .62), (1.05, .62), (1.25, .80), (1.55, .74), (1.85, .42), (1.95, .16)]))
    for z in (-.72, .62):
        v.add(v.lathe([(z - .13, .95), (z - .13, 1.46), (z + .13, 1.46), (z + .13, .95)]), .02)
    for k in range(5):
        a = TAU * k / 5 - 1.2
        v.cut(v.lathe([(-1.05, .43), (1.0, .43)], (1.06 * math.cos(a), 1.06 * math.sin(a))), .03)
        c, s = math.cos(a + TAU / 10), math.sin(a + TAU / 10)
        for z in (-.72, .62):
            v.add(v.worm([(1.35 * c, 1.35 * s, z), (1.66 * c, 1.66 * s, z + .05)], [.12, .02]), .02)                            # hooks: it sticks
    v.cut(v.hoop((0, 0, -1.52), .90, .07, 'z'), .02)
    return v.mesh()


cluster_five = lambda: join([bush([(-1.02, .02), (-1.02, .30), (-.92, .37), (.55, .37), (.80, .30), (.98, .12), (1.02, .02)], 'z', (1.06 * math.cos(a), 1.06 * math.sin(a), 0), 30) for a in TAU * np.arange(5) / 5 - 1.2])


def _bandolier():
    return spline(np.array([(-2.5, -.05, 1.30), (-1.6, -.15, .35), (-.55, -.25, -.45), (.60, -.25, -.62), (1.70, -.15, .05), (2.55, -.05, 1.15)]), 30)


def belt(n=15):
    """A belt, hanging: brass, tips up. Its bullets' noses: belt_tips; its links: belt_links."""
    return _belt(n)[0]


def _belt(n=15):
    P = _bandolier()
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    B, T, K = [], [], []
    for s in LIN(.15, L[-1] - .15, n):
        c = np.array([np.interp(s, L, P[:, k]) for k in range(3)])
        t = np.array([np.interp(s + .1, L, P[:, k]) - np.interp(s - .1, L, P[:, k]) for k in range(3)])
        lean = math.degrees(math.atan2(t[2], t[0]))
        br, le = cartridge(.59, .36, .34, 4.3, 1.45, .55, .64, 'sharp')
        for q, out in ((br, B), (le, T)):
            out.append(at(at(q, (-.95, 0, 0), scale=.315), c, (0, -90 - lean, 0)))
        o = np.array([-math.sin(math.radians(lean)), 0, math.cos(math.radians(lean))])
        for h in (-.42, .02):
            K.append(tube(np.array([c + o * h + .215 * (math.cos(a) * np.array([math.cos(math.radians(lean)), 0, math.sin(math.radians(lean))]) + math.sin(a) * np.array([0, 1.0, 0])) for a in LIN(0, TAU, 22, False)]), .042, 8, close=True))
    return join(B), join(T), join(K)


belt_tips, belt_links = lambda: _belt()[1], lambda: _belt()[2]


# ================================================================ the scoreboard and the rest
def _number(text, cap, y, off=False):
    """Seven-segment numbers as solids; off: the segments that are dark."""
    v = Mud((-cap * .62 * len(text) - .1, cap * .62 * len(text) + .1), (y - .12, y + .12), (-cap * .6, cap * .6), .024)
    for i, ch in enumerate(text):
        x0 = (i - (len(text) - 1) / 2) * cap * 1.10 * .62 * 1.12
        for k, (a, b) in SEG.items():
            if (k in DIGIT[ch]) == (not off):
                f = lambda p: (x0 + p[0] * cap * .56 + .10 * p[1] * cap * .5, p[1] * cap * .52)
                v.add(v.plate([f(a), f(b)], .06, .02, y=y, width=cap * .115))
    return v.mesh()


def counter(vox=.032):
    """How many: a hooded box, three numbers in a black window. Lit: counter_on; dark: counter_off; the glass behind: counter_back."""
    v = Mud((-2.15, 2.15), (-1.15, .95), (-1.45, 1.55), vox)
    v.add(v.box((-1.95, 1.95), (-.62, .80), (-1.25, 1.25), .14))
    v.add(v.box((-2.05, 2.05), (-1.05, .30), (1.02, 1.38), .10), .06)
    v.cut(v.box((-1.62, 1.62), (-2, -.38), (-.88, .92), .05), .05)
    for s in (1, -1):
        for z in (-1.02, .80):
            v.add(v.egg((s * 1.80, -.62, z), (.12, .09, .12)), .01)
        for z in LIN(-.7, .7, 5):
            v.cut(v.box((s * 1.95 - .12, s * 1.95 + .12), (-.25, .55), (z - .07, z + .07)), .02)
    for x in LIN(-1.2, 1.2, 5):
        v.cut(v.box((x - .12, x + .12), (-.45, .5), (-1.4, -1.14)), .02)
    return v.mesh()


def _slab(xr, yr, zr, r=.02, vox=.04):
    v = Mud((xr[0] - .1, xr[1] + .1), (yr[0] - .1, yr[1] + .1), (zr[0] - .1, zr[1] + .1), vox)
    return v.add(v.box(xr, yr, zr, r)).mesh()


counter_back = lambda: _slab((-1.6, 1.6), (-.40, -.32), (-.86, .90))
counter_on = lambda: _number('937', 1.40, -.42)
counter_off = lambda: _number('937', 1.40, -.42, True)


def deck(vox=.036):
    """Off the top of the BFG: two pipes, an eye in the middle, slots, blocks on blocks. Its lamps: deck_lamps; its pipes: deck_pipes."""
    v = Mud((-2.4, 2.4), (-1.05, .35), (-1.75, 1.75), vox)
    P = [(-1.45, 1.55), (1.45, 1.55), (1.62, .60), (2.15, .30), (2.25, -1.55), (-2.25, -1.55), (-2.15, .30), (-1.62, .60)]
    v.add(v.plate(P, .22, .06))
    v.add(v.plate([(-.62, 1.35), (.62, 1.35), (.80, .1), (-.80, .1)], .24, .05, y=-.28), .03)
    v.add(v.box((-.42, .42), (-.72, 0), (-.30, .32), .08), .03)
    v.add(v.rody(0, -.92, .52, -.62, 0, .07), .03), v.cut(v.rody(0, -.92, .34, -2, -.30), .05), v.add(v.rody(0, -.92, .18, -.52, 0, .05), .02)
    for s in (1, -1):
        v.add(v.box((min(s * .70, s * 1.0), max(s * .70, s * 1.0)), (-.42, 0), (.70, 1.36), .05), .02)
        v.add(v.box((min(s * 1.45, s * 2.1), max(s * 1.45, s * 2.1)), (-.52, 0), (-1.42, -.72), .09), .04)
        v.add(v.box((min(s * 1.62, s * 2.05), max(s * 1.62, s * 2.05)), (-.40, 0), (-.55, .12), .06), .03)
        for z in LIN(-1.28, -.86, 3):
            v.cut(v.box((s * 1.78 - .24, s * 1.78 + .24), (-1, -.42), (z - .045, z + .045)), .02)
        for k in range(4):
            v.cut(v.box((s * .34 - .20, s * .34 + .20), (-1, -.44), (.52 + .20 * k, .60 + .20 * k)), .02)
        v.add(v.rody(s * .62, -1.30, .11, -.34, 0, .03), .01)
    for x in LIN(-.42, .42, 5):
        v.cut(v.box((x - .055, x + .055), (-1, -.12), (-1.50, -1.42)), .01)
    return v.mesh()


deck_pipes = lambda: join([tube(C3((s * .98, -.30, 1.60), (s * 1.10, -.38, .8), (s * 1.18, -.38, -.2), (s * 1.02, -.36, -1.05), (s * .92, -.22, -1.50)), .20, 20) for s in (1, -1)] + [bush([(-.13, .16), (-.13, .27), (.13, .27), (.13, .16)], 'z', (s * (1.10 if z > 0 else 1.12), -.38, z), 40) for s in (1, -1) for z in (.75, -.55)])
deck_lamps = lambda: join([_slab((min(s * .10, s * .32), max(s * .10, s * .32)), (-.78, -.68), (-.02, .14), .03, .028) for s in (1, -1)] + [_slab((min(s * .74, s * .96), max(s * .74, s * .96)), (-.48, -.38), (z, z + .16), .03, .028) for s in (1, -1) for z in (.80, 1.08)] + [ball((0, -.50, -.92), .13, 12)])


def crank(vox=.034):
    """The big guns' back handle: a neck, a grip with three finger-rests, and the red button under the thumb (crank_button)."""
    v = Mud((-2.0, 1.55), (-.75, .75), (-2.3, 2.45), vox)
    v.add(v.worm(C3((1.2, 0, -1.9), (.30, 0, -1.75), (-.45, 0, -1.0), (-.70, 0, .1), (-.62, 0, 1.2), (-.42, 0, 1.75)), np.interp(LIN(0, 1, 36), [0, .25, .45, .8, 1], [.44, .38, .46, .50, .42])))
    for z, x in ((-.72, -.20), (-.02, -.26), (.68, -.22)):
        v.cut(v.capsule((x + .24, -2, z), (x + .24, 2, z), .29), .10)
    v.add(v.near((-1.3, -.7, 1.4), (.6, .7, 2.3), lambda u: u.capsule((-.55, 0, 1.75), (-.15, 0, 1.95), .52)), .10)
    v.add(v.box((.75, 1.35), (-.66, .66), (-2.2, -1.35), .12), .06)
    for y in (-.42, .42):
        v.cut(v.rodx(y, -1.78, .13, 1.2, 9), .02)
    for z in LIN(-.9, 1.1, 9):
        for s in (1, -1):
            v.cut(v.capsule((-1.3, s * .52, z), (-.5, s * .56, z + .10), .045), .02)
    return v.mesh()


crank_button = lambda: at(bush([(0, .02), (0, .30), (.14, .30), (.26, .22), (.30, .10), (.30, .02)], 'z', n=40), (-.38, 0, 2.28), (0, -18, 0))


def orb(vox=.032):
    """The vampire's sphere: red glass with its owner grinning through."""
    v = Mud((-1.75, 1.75), (-1.75, 1.75), (-1.75, 1.75), vox)
    v.add(v.egg((0, 0, 0), (1.58, 1.58, 1.58)))
    v.cut(v.eggs((.55, -1.45, .30), (.36, .42, .28), turn=-14), .10)
    v.cut(v.hull([(-.16, -2, -.18), (.16, -2, -.18), (0, -2, .12), (-.16, -1.2, -.18), (.16, -1.2, -.18), (0, -1.2, .12)]), .05)
    v.cut(v.worm(C3((-1.02, -1.12, -.28), (-.62, -1.40, -.72), (0, -1.48, -.90), (.62, -1.40, -.72), (1.02, -1.12, -.28)), np.interp(LIN(0, 1, 29), [0, .5, 1], [.10, .24, .10])), .06)
    for x in (-.62, -.32, 0, .32, .62):
        z = -.90 + .42 * abs(x) ** 1.6
        v.add(v.worm([(x, -1.32, z + .22), (x, -1.38, z - .04)], [.13, .10]), .04)
    v.cut(v.worms(C3((.12, -1.52, .62), (.50, -1.48, .72), (.92, -1.22, .62)), .07), .05)
    return v.mesh()


def orb_claw():
    """Three iron fingers hold it from behind."""
    out = [bush([(1.20, .02), (1.20, .55), (1.45, .70), (1.85, .70), (1.95, .55), (1.95, .02)], 'y', n=60)]
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        P = np.array([(1.68 * math.sin(t) * c, 1.68 * math.cos(t), 1.68 * math.sin(t) * s) for t in LIN(.25, 2.0, 20)])
        out.append(tube(P, np.interp(LIN(0, 1, 20), [0, .7, 1], [.22, .17, .02]), 12))
    return join(out)


def knuckles(vox=.034):
    """Fists, but more: four rings, a bar, and on each a hexagon nut that somebody could spare."""
    v = Mud((-2.6, 2.6), (-.62, .62), (-1.35, 1.75), vox)
    X = (-1.62, -.54, .54, 1.62)
    for k, x in enumerate(X):
        z = .20 + (.12 if k in (1, 2) else 0)
        v.add(v.rody(x, z, .68, -.36, .36, .12), .06)
    v.add(v.worm(C3((-1.95, 0, -.55), (-1.0, 0, -.98), (0, 0, -1.08), (1.0, 0, -.98), (1.95, 0, -.55)), .27), .10)
    for s in (1, -1):
        v.add(v.worm([(s * 1.95, 0, -.55), (s * 1.95, 0, .1)], .27), .10)
    for k, x in enumerate(X):
        z = .20 + (.12 if k in (1, 2) else 0)
        v.cut(v.rody(x, z, .43, -1, 1), .08)
        h = [(x + .36 * math.cos(a), z + .92 + .36 * math.sin(a) * .9) for a in np.arange(6) * TAU / 6 + .26 * (k % 2)]
        v.add(v.plate(np.array(h), .34, .05), .02)
    return v.mesh()


def canister(vox=.036):
    """The flamethrower's fuel: a dome, a brown band with teeth painted in it, a foot. The band: canister_band."""
    v = Mud((-1.45, 1.45), (-1.45, 1.45), (-2.3, 2.45), vox)
    v.add(v.lathe([(-2.1, .95), (-2.05, 1.12), (-1.72, 1.12), (-1.62, 1.0), (-1.45, 1.0), (1.15, 1.0), (1.55, .90), (1.85, .62), (1.95, .30), (2.02, .30), (2.02, .46), (2.28, .46), (2.32, .36)]))
    for k in range(8):
        a = TAU * k / 8
        v.cut(v.worm([(.98 * math.cos(a), .98 * math.sin(a), 1.32), (.62 * math.cos(a), .62 * math.sin(a), 1.86)], .07), .05)
    v.cut(v.lathe([(2.1, .20), (9, .20)]), .03)
    return v.mesh()


def canister_band(vox=.032):
    v = Mud((-1.4, 1.4), (-1.4, 1.4), (-1.35, .95), vox)
    r = np.hypot(v.X, v.Y)
    v.add(v.meet(np.broadcast_to(np.minimum(np.float32(1.20) - r, r - np.float32(.97)), v.F.shape), np.broadcast_to(np.minimum(v.Z + np.float32(1.2), np.float32(.82) - v.Z), v.F.shape), .05))
    for k in range(12):
        a = TAU * k / 12
        c, s = math.cos(a), math.sin(a)
        v.cut(v.worm([(1.24 * c, 1.24 * s, -.95), (1.24 * c, 1.24 * s, -.55)], [.15, .10]), .03)
    for z in (.30, .60):
        v.cut(v.hoop((0, 0, z), 1.21, .05, 'z'), .02)
    return v.mesh()


# ================================================================ what it hangs on a gun
_sx = lambda p, to=(0, 0, 0), s=1.0: at(p, to, (0, 0, 90), scale=s)                                              # made facing -y; on a gun ahead is +x


def brakes():
    """The stack again, on a real barrel: its three brakes ahead of the muzzle."""
    return _sx(stack(), (3.4, 0, 0), 1.25)


def tally(vox=.034):
    """The score counter: a sight whose back is a number. You aim through the notch on top of it, and it counts."""
    v = Mud((-1.7, 1.7), (-1.65, 1.65), (-.05, 3.3), vox)
    v.add(v.box((-1.4, 1.4), (-.95, .95), (0, .55), .10))
    v.add(v.box((-1.0, 1.2), (-1.42, 1.42), (.42, 2.45), .16), .06)
    v.add(v.box((-1.45, .4), (-1.50, 1.50), (2.18, 2.52), .08), .04)
    v.cut(v.box((-3, -.80), (-1.16, 1.16), (.68, 2.05), .05), .05)
    for s in (1, -1):
        v.add(v.box((.35, .85), (min(s * .28, s * .60), max(s * .28, s * .60)), (2.3, 3.10), .07), .04)
        for z in LIN(.8, 2.0, 5):
            v.cut(v.box((-.6, .8), (s * 1.42 - .10, s * 1.42 + .10), (z - .06, z + .06)), .02)
    v.cut(v.box((-9, 9), (-.50, .50), (-.1, .26), .04), .03)
    return v.mesh()


_facing_back = lambda p: at(p, (-.42, 0, 1.36), (0, 0, -90), scale=.86)
tally_on, tally_off = lambda: _facing_back(_number('207', 1.30, -.42)), lambda: _facing_back(_number('207', 1.30, -.42, True))
tally_back = lambda: _slab((-.80, -.74), (-1.15, 1.15), (.70, 2.03), .01, .034)


def arc_lamp(vox=.036):
    """A piece of the Lancer for a lamp: a ribbed drum on a bracket, open in front, cyan in its slots. Light: arc_glow."""
    v = Mud((-2.2, 2.9), (-.05, 3.4), (-1.55, 1.55), vox)
    c = (1.95, 0)
    v.add(v.lathe([(-1.95, .60), (-1.8, .95), (-1.4, 1.10), (2.2, 1.22), (2.65, 1.32), (2.7, 1.22)], c, 'x'))
    for k in range(6):
        v.add(v.hoop((-1.25 + .52 * k, c[0], 0), 1.16 + .02 * k, .12, 'x'), .03)
    for k in range(3):
        x = -.99 + 1.04 * k
        v.cut(v.box((x - .12, x + .12), (c[0] - .55, 9), (-.5, .5), .05), .03), v.cut(v.box((x - .12, x + .12), (c[0] - .5, c[0] + .5), (.4, 9), .05), .03)
    v.cut(v.rodx(c[0], 0, .92, -1.1, 9), .06)
    v.add(v.box((-.9, .9), (0, .42), (-.85, .85), .10))
    for z in (-.42, .42):
        v.add(v.box((-.62, .62), (.2, 1.2), (z - .14, z + .14), .06), .06)
    v.cut(v.rodx(c[0], 0, .92, -1.1, 9), .02)
    return v.mesh()


arc_glow = lambda: join([bush([(-1.05, .02), (-1.05, .80), (1.2, .80), (1.45, .40), (1.52, .02)], 'x', (0, 1.95, 0), 60)])


def torch_tube(vox=.040):
    """The minigun's flamethrower for a gun that has not got one: a nozzle under the barrel, a cowl with holes, a tap. Its bottle: torch_can; its pilot flame: torch_pilot."""
    v = Mud((-4.6, 8.4), (-1.6, 1.6), (-5.35, .05), vox)
    z = -1.75
    v.add(v.rodx(0, z, .58, -3.4, 7.8, .05))
    v.add(v.lathe([(3.4, .70), (3.6, 1.05), (7.7, 1.15), (8.0, 1.22), (8.15, 1.12)], (0, z), 'x'), .03)
    v.cut(v.rodx(0, z, .92, 4.0, 9), .05)
    v.add(v.rodx(0, z, .50, 3.0, 7.2, .06), .02)
    v.cut(v.rodx(0, z, .28, -2.0, 9), .04)
    for k in range(6):
        for i in range(3):
            a = TAU * (k + .5 * (i % 2)) / 6
            x = 4.7 + 1.05 * i
            v.cut(v.near((x - .5, -2, z - 2), (x + .5, 2, z + 2), lambda u: u.capsule((x, .75 * math.sin(a), z + .75 * math.cos(a)), (x, 1.5 * math.sin(a), z + 1.5 * math.cos(a)), .24)), .03)
    v.add(v.box((-3.2, 2.6), (-.62, .62), (-1.05, 0), .10), .08)
    for x in (-2.5, 1.9):
        v.add(v.rody(x, -.40, .22, -.80, .80, .05), .02)
    v.add(v.capsule((-2.55, 0, z), (-2.55, 0, z - 1.0), .22), .06), v.add(v.worm(C3((-2.55, 0, z - 1.0), (-2.75, 0, z - 1.8), (-2.35, 0, z - 2.3)), .20), .04)
    for x in (-1.1, 1.55):                                                                                            # two hangers for its bottle
        v.add(v.hoop((x, 0, -4.05), 1.08, .13, 'x'), .02), v.add(v.capsule((x, 0, z), (x, 0, -2.95), .24), .05)
    return v.mesh()


torch_can = lambda: at(canister(), (.15, 0, -4.05), (0, 90, 0), scale=.92)
torch_band = lambda: at(canister_band(), (.15, 0, -4.05), (0, 90, 0), scale=.92)


def torch_pilot(vox=.034):
    v = Mud((7.4, 10.4), (-.8, .8), (-2.6, -.6), vox)
    v.add(v.worm(C3((7.7, 0, -1.75), (8.6, .06, -1.70), (9.3, -.04, -1.48), (10.1, 0, -1.02)), np.interp(LIN(0, 1, 22), [0, .3, .7, 1], [.26, .44, .24, .02])))
    v.add(v.worm(C3((8.3, .1, -1.6), (8.9, .22, -1.25), (9.2, .15, -.85)), LIN(.26, .02, 15)), .10)
    return v.mesh()


def hopper(vox=.040):
    """Nothing is wasted: a bin round the magazine's foot that your empties go into and come out of again. Heaped: hopper_scrap."""
    v = Mud((-2.9, 2.9), (-2.1, 2.1), (-3.2, 1.7), vox)
    H = [(sx * a, sy * b, z) for sx in (1, -1) for sy in (1, -1) for a, b, z in ((2.6, 1.8, 1.0), (1.75, 1.25, -2.7))]
    v.add(v.hull(H))
    I = [(sx * a, sy * b, z) for sx in (1, -1) for sy in (1, -1) for a, b, z in ((2.36, 1.56, 1.2), (1.55, 1.05, -2.4))]
    v.cut(v.hull(I), .05)
    v.add(v.meet(v.box((-2.78, 2.78), (-1.98, 1.98), (.72, 1.10), .08), -v.box((-2.3, 2.3), (-1.50, 1.50), (0, 2), .05)), .04)
    for s in (1, -1):
        for x in (-1.6, 0, 1.6):
            v.add(v.egg((x, s * 1.96, .90), (.17, .12, .17)), .01)
        v.add(v.worm([(-1.9, s * 1.52, -.55), (1.9, s * 1.52, -.55)], .14), .04)
    v.add(v.box((-1.45, 1.45), (-1.0, 1.0), (-2.95, -2.6), .08), .04)
    return v.mesh()


def hopper_scrap(vox=.042):
    v = Mud((-2.5, 2.5), (-1.7, 1.7), (-.4, 2.6), vox)
    rng = np.random.default_rng(12)
    v.add(v.box((-2.25, 2.25), (-1.45, 1.45), (-.2, .98), .1))
    for k in range(46):
        x, y = rng.uniform(-2.0, 2.0), rng.uniform(-1.25, 1.25)
        if abs(x) < 1.45 and abs(y) < .85:
            continue                                                                                                 # the magazine stands here
        v.add(nugget(v, np.array([x, y, 1.10 + .55 * rng.random()]), rng.uniform(.28, .52), 300 + k, 9), .01)
    v.cut(v.box((-1.40, 1.40), (-.80, .80), (-1, 3), .06), .03)
    return v.mesh()


def feeder():
    """The little vampire on a chain: his sphere, its claw turned up to be hung by."""
    return at(orb(), (0, 0, -2.35), (0, 0, 180), scale=.72)


feeder_iron = lambda: join([at(orb_claw(), (0, 0, -2.35), (90, 0, 0), scale=.72), chain([(0, 0, -1.02), (0, 0, .02)], .42, .065)])

T = (0, 0, -36)
_t = lambda f, a=T: (lambda: at(f(), turn=a))
UP = (38, 0, -14)
# name: (its solid, its material on the sheet, blood on it 0..1: none here, that is Blood's)
SHEET = dict(dome=(_t(dome), 'dome_chrome', 0), triple=(_t(triple, (18, 0, -30)), 'soot_steel', 0), lance=(_t(lance, UP), 'lancer_black', 0), stack=(_t(stack), 'soot_steel', 0), bale=(bale, 'scrap', 0), slag=(slag, 'scrap_hot', 0), cluster=(cluster, 'soot_steel', 0), belt=(belt, 'belt_brass', 0),
             counter=(counter, 'rain_plate', 0), deck=(deck, 'big_white', 0), crank=(crank, 'lancer_black', 0), orb=(orb, 'vampire', 0), knuckles=(knuckles, 'soot_steel', 0), canister=(canister, 'soot_steel', 0))
WITH = dict(triple=[('triple_straps', _t(triple_straps, (18, 0, -30)), 'strap_green'), ('triple_rockets', _t(triple_rockets, (18, 0, -30)), 'caution')], lance=[('lance_vents', _t(lance_vents, UP), 'arc_cyan')], bale=[('bale_wire', bale_wire, 'soot_steel')], cluster=[('cluster_five', cluster_five, 'strap_green')],
            belt=[('belt_tips', belt_tips, 'scrap_hot'), ('belt_links', belt_links, 'soot_steel')], counter=[('counter_back', counter_back, 'number_off'), ('counter_off', counter_off, 'number_off'), ('counter_on', counter_on, 'number_red')],
            deck=[('deck_pipes', deck_pipes, 'dome_chrome'), ('deck_lamps', deck_lamps, 'number_red')], crank=[('crank_button', crank_button, 'number_red')], orb=[('orb_claw', orb_claw, 'soot_steel')], canister=[('canister_band', canister_band, 'caution')])
ATTACH = dict(
    brakes=dict(tag='Brake, Brake and Brake', place='muzzle', size=3, does=dict(kick=.45, spread=.9, long=7.6), parts=[('brakes', brakes, 'soot_steel', 0)]),
    tally=dict(tag='Score Counter', place='top', size=2, does=dict(sight=(.6, 0, 2.86)), parts=[('box', tally, 'rain_plate', 0), ('back', tally_back, 'number_off', 0), ('off', tally_off, 'number_off', 0), ('on', tally_on, 'number_red', 0)]),
    arc=dict(tag='Arc Lamp', place='side', size=1, does=dict(light=1), parts=[('case', arc_lamp, 'lancer_black', 0), ('glow', arc_glow, 'arc_cyan', 0)]),
    torch=dict(tag='Burn It Too', place='under', size=3, does=dict(fires='MinigunFlame', ammo='DakkaFlamerFuel', use=1, wait=2), parts=[('tube', torch_tube, 'soot_steel', 0), ('can', torch_can, 'soot_steel', 0), ('band', torch_band, 'caution', 0), ('pilot', torch_pilot, 'scrap_hot', 0)]),
    hopper=dict(tag='Waste Not', place='magazine', size=2, does=dict(more=25, hurt=.95), parts=[('bin', hopper, 'rain_plate', 0), ('scrap', hopper_scrap, 'scrap', 0)]),
    feeder=dict(tag='Little Vampire', place='charm', size=1, does={}, parts=[('orb', feeder, 'vampire', 0), ('iron', feeder_iron, 'soot_steel', 0)]))
