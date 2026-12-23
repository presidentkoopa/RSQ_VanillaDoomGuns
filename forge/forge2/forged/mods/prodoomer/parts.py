"""PRODOOMER's own fittings, sculpted: the dragon out of its wall, the beasts off its medals, the cards its guns are improved with.
In cm, facing -y, up +z, middle at 0. ATTACH: what it would put on a gun, standing as forge2/mounts.py says (x ahead, y left, z up)."""
import math

import numpy as np

from ...kit import bin as B
from ...kit.bin import at, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)
TAU = 2 * math.pi


def ball(c, r, n=24):
    return turned([(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=c, n=n * 2)


# ---------------------------------------------------------------- the dragon
def dragon(vox=.030, hole=.62, clear=False):
    """clear: no teeth in front of the hole (something is going to come out of it). The dragon in the furnace wall. Its throat goes right through its head, and there is a fire at the other end of it."""
    v = Clay((-2.35, 2.35), (-2.05, 1.65), (-2.05, 2.35), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .25, .55), (1.25, 1.20, 1.10)))
    v.add(v.egg((0, -.55, .42), (.80, 1.05, .52)), .22)                                                      # the snout
    v.add(v.egg((0, -.15, -.80), (.86, 1.05, .52)), .22)                                                     # the lower jaw
    v.add(v.rody(0, -.15, hole + .45, -.2, 1.45, .12), .15)
    v.add(w(C3((.14, -1.15, .80), (.55, -.92, 1.08), (1.02, -.35, 1.16), (1.32, .30, 1.42)), np.linspace(.17, .22, 22)), .10)      # brows that run back into horns
    v.add(w(C3((.85, .15, 1.25), (1.35, .55, 1.72), (1.72, .85, 2.02), (1.78, 1.20, 2.25)), np.linspace(.32, .03, 22)), .10)
    v.add(w(C3((1.10, .10, .35), (1.65, .40, .52), (2.18, .85, .40)), np.linspace(.26, .02, 15)), .10)       # and more behind the jaw
    v.add(w(C3((1.05, .05, -.40), (1.55, .35, -.58), (1.95, .75, -.92)), np.linspace(.24, .02, 15)), .10)
    v.add(w(C3((.72, -.30, -1.05), (1.00, .05, -1.45), (1.12, .45, -1.95)), np.linspace(.20, .02, 15)), .10)
    v.add(w(C3((.20, -1.42, .52), (.62, -1.08, .20), (1.02, -.35, .02)), .13), .08)                          # lips
    v.add(w(C3((.05, -1.18, -.86), (.60, -.92, -.66), (1.02, -.30, -.40)), .13), .08)
    v.cut(e((.60, -.92, .74), (.27, .36, .13), turn=26), .04)
    v.cut(e((.17, -1.62, .62), (.075, .20, .10)), .03)
    v.cut(v.egg((0, -1.05, -.20), (.84, .95, .46)), .05)
    v.cut(v.rody(0, -.15, hole, -9, 9), .06)
    for x, y, L, r in ((.20, -1.30, .30, .075), (.44, -1.14, .52, .115), (.68, -.86, .34, .085), (.86, -.52, .26, .07)):
        if clear and x < .6:
            continue
        v.add(w([(x, y, .24), (x * 1.02, y - .06, .24 - L)], [r, .012]), .03)
        v.add(w([(x * .96, y + .14, -.62), (x, y + .06, -.62 + L * .85)], [r * .9, .012]), .03)
    for k in range(5):                                                                                       # plates down its nose
        y = -1.30 + k * .30
        v.cut(v.worm(C3((-.42, y + .22, .82 + k * .05), (0, y, .98 + k * .09), (.42, y + .22, .82 + k * .05)), .030), .02)
    for k in range(4):
        v.add(v.worm([(0, -.55 + .45 * k, 1.12 + .14 * k), (0, -.30 + .45 * k, 1.42 + .16 * k)], [.13, .012]), .05)
    return v.mesh()


def dragon_eyes():
    return join([ball((s * .60, -.70, .72), .17, 16) for s in (1, -1)])


def dragon_fire():
    return turned([(.95, 0), (.95, .60), (1.15, .60), (1.15, 0)], at=(0, 0, -.15), axis='y', n=48)


# ---------------------------------------------------------------- what is on its medals
def tusker(vox=.030):
    """The boar off the fourth emblem: tusks past its eyes and a ring in its nose."""
    v = Clay((-2.25, 2.25), (-1.65, .85), (-1.95, 2.15), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .0, .55), (1.12, .72, 1.05)))
    v.add(v.egg((0, -.38, -.55), (.62, .80, .95)), .25)
    v.add(v.egg((0, -.98, -1.02), (.46, .30, .36)), .12)                                                     # its disc of a nose
    v.cut(e((.17, -1.30, -1.00), (.09, .16, .14), turn=12), .03)
    v.add(w(C3((.08, -.95, .20), (.45, -.86, .62), (.95, -.46, .92)), np.linspace(.17, .14, 15)), .08)
    v.cut(e((.50, -.86, .30), (.25, .28, .11), turn=30), .04)
    v.add(w(C3((.62, .0, 1.15), (.98, -.08, 1.62), (1.05, -.05, 2.08)), np.linspace(.34, .03, 15)), .10)     # ears
    v.cut(e((.86, -.32, 1.48), (.12, .20, .30), turn=-20), .04)
    for k in range(6):                                                                                       # bristles
        s = (k - 2.5) / 2.5
        v.add(v.worm(C3((.28 * s, -.42, 1.10), (.36 * s, -.36, 1.55), (.42 * s + .06 * math.sin(3 * k), -.22, 1.98 - .3 * abs(s))), np.linspace(.13, .015, 15)), .05)
    for z in (-.10, -.32, -.54):
        v.cut(v.worm(C3((-.45, -1.02, z), (0, -1.20, z + .10), (.45, -1.02, z)), .035), .02)
    v.add(w(C3((.42, -.82, -1.22), (.80, -.72, -1.42), (1.02, -.50, -.90)), .11), .08)
    return v.mesh()


def tusker_tusks():
    out = []
    for s in (1, -1):
        P = C3((s * .50, -.78, -1.20), (s * 1.10, -1.02, -1.62), (s * 1.72, -.95, -1.10), (s * 1.92, -.70, -.10), (s * 1.62, -.52, .75))
        out.append(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, .2, .7, 1], [.20, .23, .14, .010]), 16))
        P = C3((s * .36, -1.00, -1.32), (s * .60, -1.28, -1.42), (s * .72, -1.30, -.95))
        out.append(tube(P, np.linspace(.10, .008, len(P)), 12))
    return join(out)


def tusker_ring():
    t = np.linspace(0, TAU, 40, endpoint=False)
    return join([tube(np.c_[.27 * np.cos(t), -1.27 - .05 * np.cos(t), -1.42 + .30 * np.sin(t)], .062, 12, close=True)] + [ball((s * .49, -.66, .31), .12, 14) for s in (1, -1)])


def stinger(vox=.028):
    """The scorpion off the third: come out of its shield, tail over its back."""
    v = Clay((-2.0, 2.0), (-1.75, .85), (-1.95, 2.0), vox)
    w = v.worms
    v.add(v.egg((0, .05, -.42), (.52, .34, .66)))
    for k in range(5):
        v.cut(v.worm(C3((-.52, -.12, -.02 - k * .20), (0, -.34, -.10 - k * .20), (.52, -.12, -.02 - k * .20)), .035), .02)
    T = [(0, .0, .22), (0, .12, .72), (.04, .06, 1.22), (.12, -.22, 1.60), (.14, -.66, 1.72), (.10, -1.05, 1.50)]
    for a, b, r in zip(T, T[1:], (.30, .28, .26, .24, .22)):                                                 # its tail, a bead at a time, coming over
        c = (np.array(a) + b) / 2
        d = np.array(b) - a
        L = np.linalg.norm(d) / 2
        v.add(v.worm([c - d * .22, c + d * .22], [r, r * .95]), .03)
    v.add(v.egg((.08, -1.22, 1.36), (.22, .22, .24)), .05)
    v.add(v.worm(C3((.08, -1.34, 1.24), (.06, -1.56, 1.02), (.02, -1.52, .72)), np.linspace(.13, .008, 15)), .04)
    for k in range(4):
        z = -.02 - k * .20
        v.add(w(C3((.42, .02, z), (.88 + .06 * k, -.30, z + .32 - .14 * k), (1.32 - .02 * k, -.05, z - .10 - .10 * k), (1.52 - .05 * k, .20, z - .42 - .10 * k)), np.linspace(.105, .020, 22)), .04)
    v.add(w(C3((.34, -.05, -.88), (.78, -.25, -.92), (.96, -.45, -1.20)), .135), .05)
    v.add(v.eggs((1.00, -.55, -1.36), (.32, .20, .28), turn=-30), .06)
    v.add(w(C3((1.18, -.58, -1.42), (1.28, -.66, -1.72), (1.00, -.74, -1.90)), np.linspace(.14, .02, 15)), .05)
    v.add(w(C3((.84, -.58, -1.48), (.74, -.66, -1.70), (.86, -.72, -1.86)), np.linspace(.11, .02, 15)), .05)
    v.cut(v.eggs((.13, -.36, -.92), (.055, .10, .055)), .01)
    v.add(v.eggs((.14, -.18, -1.10), (.10, .16, .10)), .04)
    return v.mesh()


def letter(what='S'):
    """The grade itself, cast: two steps and a bevel."""
    b = Board((-1.9, 1.9), (-1.9, 1.9), 90)
    b.words(what, (0, 0), 2.35, 'raised', kind='plain')
    import cv2
    face = (b.raised > .5).astype(np.uint8)
    back = cv2.GaussianBlur(cv2.dilate(face, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (37, 37))) * 255, (0, 0), 5) > 127
    d0, d1 = (cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) / b.k for m in (face, back))
    h = np.where(back, .16 + .16 * np.clip(d1 / .14, 0, 1), 0) + .30 * np.clip(d0 / .20, 0, 1) * face
    v = Vol((-2.0, 2.0), (-.95, .10), (-1.75, 1.75), .026)
    from scipy import ndimage as nd
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    S2 = lambda a: nd.map_coordinates(nd.gaussian_filter(a.astype(np.float32), 1.2), [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)
    side = S2(d1 - cv2.distanceTransform((~back).astype(np.uint8), cv2.DIST_L2, 5) / b.k)
    H = S2(h)
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y + H[:, None, :], -v.Y), v.F.shape), np.broadcast_to(side[:, None, :], v.F.shape), .03))
    return v.mesh()


def eagle_leaf():
    """The oak leaf, to be sewn on something."""
    b = Board((-1.9, 1.9), (-1.9, 1.9), 80)
    K.oak(b, (0, 0), 1.75)
    import cv2
    m = (b.raised > .5).astype(np.uint8)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / b.k
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
    return relief(b, np.c_[c[:, 0] / b.k + b.x0, c[:, 1] / b.k + b.z0], .10, .16, full=.18, extra=.14 * np.clip(d / .4, 0, 1) - .06 * b.cut, vox=.026, round_=.03)


# ---------------------------------------------------------------- the cards
def card(vox=.028):
    """An upgrade card you can hold: a chipped frame, a face, a row of contacts. It goes into a gun and stays there."""
    v = Vol((-1.75, 1.75), (-.45, .35), (-1.95, 1.75), vox)
    q = 1.62
    P = [(-.98, .62), (-.98, .98), (-.62, .98), (-.54, .88), (.54, .88), (.62, .98), (.98, .98), (.98, .62), (.88, .54), (.88, -.54), (.98, -.62), (.98, -.98), (.62, -.98), (.54, -.88), (-.54, -.88), (-.62, -.98), (-.98, -.98), (-.98, -.62), (-.88, -.54), (-.88, .54)]
    v.add(v.plate([(x * q, z * q) for x, z in P], .20, .05))
    v.cut(v.box((-1.18, 1.18), (-9, -.09), (-1.18, 1.18), .16), .03)
    v.add(v.box((-.72, .72), (-.06, .06), (-1.85, -1.4), .03), .02)
    g = [(-.86, -.02), (.86, -.02), (.86, -.28), (.10, -.32), (.0, -.46), (-.24, -.46), (-.40, -1.00), (-.84, -1.00), (-.60, -.34), (-.86, -.38)]
    v.add(v.plate(g, .09, .03, y=-.10), .01)
    return v.mesh()


def card_light(n=3):
    v = Vol((-1.45, 1.45), (-.27, -.05), (-1.45, 1.45), .024)
    for k in range(n):                                                                                       # a cross for each time it was made better
        x = (k - (n - 1) / 2) * .62
        v.add(v.box((x - .22, x + .22), (-.19, -.06), (.50, .64), .02)).add(v.box((x - .07, x + .07), (-.19, -.06), (.35, .79), .02))
    return v.mesh()


def card_line():
    q = 1.24
    c = .20
    P = [(-q + c, -q)] + [(q - c + c * math.sin(t), -q + c - c * math.cos(t)) for t in np.linspace(0, math.pi / 2, 6)] + [(q - c + c * math.cos(t), q - c + c * math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)] + [(-q + c - c * math.sin(t), q - c + c * math.cos(t)) for t in np.linspace(0, math.pi / 2, 6)] + [(-q + c - c * math.cos(t), -q + c - c * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)]
    return tube([(x, -.20, z) for x, z in P], .055, 10, close=True)


def stripes(vox=.026):
    """Your rank, as a slide that goes on a strap or a stock."""
    b = Board((-1.75, 1.75), (-1.9, 1.9), 80)
    K.rank(b, 3, 3, 'diamond', (0, 0), 1.7)
    v = Vol((-1.75, 1.75), (-.42, .10), (-1.95, 1.95), vox)
    v.add(v.plate([(-1.45, -1.6), (-1.25, -1.8), (1.25, -1.8), (1.45, -1.6), (1.45, 1.65), (1.25, 1.85), (-1.25, 1.85), (-1.45, 1.65)], .11, .05, y=-.02))
    for s in (1, -1):
        v.cut(v.box(sorted((s * 1.24, s * 1.30)), (-9, -.10), (-1.62, 1.68)), .01)
    return v.mesh()


def stripes_black():
    b = Board((-1.75, 1.75), (-1.9, 1.9), 80)
    K.rank(b, 3, 3, 'diamond', (0, .0), 1.55)
    from scipy import ndimage as nd
    import cv2
    v = Vol((-1.4, 1.4), (-.26, -.08), (-1.75, 1.75), .024)
    m = (b.inlay > .5).astype(np.uint8)
    d = (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)) / b.k
    i, j = np.clip((v.x - b.x0) * b.k, 0, b.w - 1), np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    D = nd.map_coordinates(d.astype(np.float32), [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y + .21, -.10 - v.Y), v.F.shape), np.broadcast_to(D[:, None, :], v.F.shape), .035))
    return v.mesh()


# ---------------------------------------------------------------- machines
def coil(vox=.032):
    """The front of the shock gun: a grey hood split round a stack of rings, two prongs over it."""
    v = Clay((-1.9, 2.5), (-1.25, 1.25), (-1.35, 1.45), vox)
    v.add(v.plate([(-1.7, -1.0), (-1.7, .85), (-1.2, 1.2), (.55, 1.2), (1.05, .85), (1.05, .55), (.35, .55), (.2, .35), (.2, -.35), (.35, -.55), (1.05, -.55), (1.05, -.85), (.55, -1.15), (-1.2, -1.15)], v.map(lambda x, z: 1.05 - .22 * np.clip(np.abs(z) - .5, 0, 1)), .14))
    for z in (.82, -.82):
        v.add(v.worm(C3((.7, 0, z), (1.5, 0, z * 1.05), (2.15, 0, z * .55)), np.linspace(.24, .07, 15)), .08)
    v.cut(v.rodx(0, 0, .42, .0, 9), .04)
    for i in range(4):
        for s in (1, -1):
            v.cut(v.plate([(-1.45 + i * .36, .72), (-1.62 + i * .36, -.70)], .14, 0, width=.15, y=s * 1.02), .03)
    return v.mesh()


def coil_glow():
    return join([tube([(.32 + k * .33, .52 * math.cos(t), .52 * math.sin(t)) for t in np.linspace(0, TAU, 36, endpoint=False)], .085, 10, close=True) for k in range(4)] + [tube([(.1, 0, 0), (1.55, 0, 0)], .16, 14), ball((1.62, 0, 0), .22, 14)])


def stone_cell(vox=.030):
    """A cell in brown stone and steel, with the light showing in the shape of a key."""
    v = Vol((-1.35, 1.35), (-.85, .75), (-1.65, 1.65), vox)
    v.add(v.box((-1.2, 1.2), (-.62, .62), (-1.35, 1.35), .08))
    v.cut(v.rody(0, .62, .58, -9, -.30), .06)
    v.cut(v.box((-.30, .30), (-9, -.30), (-1.00, .5), .06), .05)
    for z in (-1.40, 1.40):
        v.add(v.box((-1.28, 1.28), (-.72, .72), (z - .15, z + .15), .06), .03)
    for s in (1, -1):
        for z in (-.62, -.02):
            v.cut(v.box(sorted((s * .46, s * 1.8)), (-9, -.56), (z - .035, z + .035)), .02)
        v.add(v.rody(s * .92, .98, .13, -.74, -.5, .04), .02)
    return v.mesh()


def stone_cell_light():
    return join([ball((0, -.30, .62), .44), tube([(0, -.36, .4), (0, -.36, -.92)], .21, 18)])


def drum():
    """A drum of whatever its powers run on. Its blue."""
    P = [(-1.62, 0), (-1.62, 1.16), (-1.52, 1.26), (-1.30, 1.26), (-1.20, 1.16), (-1.18, 1.02), (1.18, 1.02), (1.20, 1.16), (1.30, 1.26), (1.52, 1.26), (1.62, 1.16), (1.62, .98), (1.50, .94), (1.50, 0)]
    return turned(P, axis='z', n=72)


def drum_mark(vox=.024):
    """A window with a bolt in it, bent round its side."""
    v = Vol((-.85, .85), (-1.25, -.55), (-.95, .95), vox)
    r = np.hypot(v.X, v.Y)
    fr = v.map(lambda x, z: np.minimum(.80 - np.maximum(np.abs(x), np.abs(z)), np.maximum(np.abs(x), np.abs(z)) - .66))
    bolt = v.side([(.20, .56), (-.36, -.02), (-.05, -.02), (-.22, -.58), (.36, .12), (.04, .12), (.30, .56)])
    d = np.maximum(np.array(fr), bolt)
    v.add(v.meet(np.broadcast_to(np.minimum(1.10 - r, r - .98), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .02))
    return v.mesh()


def sea_mine(vox=.034):
    """A black ball with nails. Somebody hung it in the air."""
    v = Clay((-2.0, 2.0), (-2.0, 2.0), (-2.0, 2.0), vox)
    v.add(v.egg((0, 0, 0), (1.18, 1.18, 1.18)))
    g = (1 + math.sqrt(5)) / 2
    D = [(0, s, t * g) for s in (1, -1) for t in (1, -1)]
    D = np.array(D + [(a[1], a[2], 0) for a in D] + [(a[2], 0, a[1]) for a in D]) / math.hypot(1, g)
    for d in D:
        v.add(v.worm([d * 1.05, d * 1.22, d * 1.92], [.30, .17, .010]), .07)
    for a in range(3):
        t = np.linspace(0, TAU, 60)
        q = np.c_[1.185 * np.cos(t), 1.185 * np.sin(t), 0 * t]
        v.cut(v.worm(np.roll(q, a, 1), .03), .02)
    return v.mesh()


def drone(vox=.034):
    """The domed sentinel: ribs over the top, a skirt, a green light that is always looking."""
    v = Clay((-2.05, 2.05), (-2.05, 2.05), (-1.75, 1.35), vox)
    q = np.hypot(v.X, v.Y)
    v.add(v.meet(v.egg((0, 0, 0), (1.42, 1.42, 1.20)), np.broadcast_to(v.Z + .05, v.F.shape), .04))
    v.add(v.meet(np.broadcast_to(1.90 - q, v.F.shape), np.broadcast_to(.09 - np.abs(v.Z), v.F.shape), .05), .03)
    v.add(v.meet(np.broadcast_to(1.15 + .38 * np.clip(v.Z + .1, -9, 0) - q, v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.25, -v.Z), v.F.shape), .08), .03)
    for k in range(8):
        a = TAU * (k + .5) / 8
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([(1.42 * math.cos(t) * c, 1.42 * math.cos(t) * s, 1.20 * math.sin(t)) for t in np.linspace(.08, 1.25, 10)], .11), .04)
        if k % 2:
            v.add(v.worm([(1.12 * c, 1.12 * s, -.2), (1.0 * c, 1.0 * s, -1.60)], [.12, .08]), .04)
    v.add(v.box((-.42, .42), (-1.62, -.8), (.06, .56), .06), .04)
    v.cut(v.box((-.30, .30), (-9, -1.45), (.14, .46), .04), .02)
    return v.mesh()


def drone_eye():
    v = Vol((-.35, .35), (-1.58, -1.4), (.05, .55), .022)
    return v.add(v.box((-.29, .29), (-1.52, -1.42), (.15, .45), .03)).mesh()


def dynamite():
    """Seven sticks and their fuses. Its red."""
    return join([turned([(-1.6, 0), (-1.6, .40), (-1.54, .44), (1.10, .44), (1.16, .40), (1.16, .13), (1.10, .10), (1.10, 0)], at=(y, z, 0), axis='z', n=36) for y, z in [(0, 0)] + B.RING(6, .89)])


def dynamite_rest():
    out = []
    for z in (-1.05, .45):
        t = np.linspace(0, TAU, 7)[:-1] + math.pi / 6 * 0
        P = []
        for k in range(6):
            a = TAU * k / 6 + math.pi / 2
            for d in np.linspace(-TAU / 12, TAU / 12, 5):
                P.append((.89 * math.cos(a) + .50 * math.cos(a + d), .89 * math.sin(a) + .50 * math.sin(a + d), z))
        P = np.array(P)
        for o in np.linspace(-.16, .16, 5):
            out.append(tube(P + (0, 0, o), .055, 8, close=True))
    for k, (x, y) in enumerate([(0, 0)] + B.RING(6, .89)):
        q = C3((x, y, 1.05), (x * .7, y * .7, 1.42), (x * .12, y * .12, 1.72), (.05 * math.sin(k), .05 * math.cos(k), 2.15))
        out.append(tube(q, .038, 7))
    return join(out)


def plate(vox=.028):
    """A piece of its walls: parts folded round each other the same on both sides, arrows down the middle."""
    b = Board((-1.9, 1.9), (-1.9, 1.9), 70)
    K.plating(b, (0, 0), 1.72)
    return relief(b, [(-1.75, -1.5), (-1.5, -1.75), (1.5, -1.75), (1.75, -1.5), (1.75, 1.5), (1.5, 1.75), (-1.5, 1.75), (-1.75, 1.5)], .22, .26, full=.09, rim=.09, vox=vox)


def cursor(vox=.026):
    """The gold square its green stone sits in."""
    v = Vol((-2.0, 2.0), (-.65, .35), (-2.0, 2.0), vox)
    r = np.abs(v.X) + np.abs(v.Z)
    h = (.42 - np.abs(r - 1.42) * .80).astype(np.float32)
    v.add(v.meet(np.broadcast_to(np.minimum(v.Y + h, .22 - v.Y), v.F.shape), np.broadcast_to(np.minimum(1.85 - r, r - .98) * .707, v.F.shape), .03))
    return v.mesh()


def cursor_stone():
    P, Q = [(0, 1.06), (1.06, 0), (0, -1.06), (-1.06, 0)], [(0, .50), (.50, 0), (0, -.50), (-.50, 0)]
    V = [(x, -.06, z) for x, z in P] + [(x, -.40, z) for x, z in Q] + [(0, -.40, 0)] + [(x, .16, z) for x, z in P] + [(0, .16, 0)]
    F = []
    for k in range(4):
        j = (k + 1) % 4
        F += [(k, j, 4 + j), (k, 4 + j, 4 + k), (4 + k, 4 + j, 8), (k, 9 + k, 9 + j), (k, 9 + j, j), (9 + j, 9 + k, 13)]
    v, f = np.array(V, np.float32), np.array(F, np.int32)
    if np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0:
        f = f[:, ::-1]
    v = v[f].reshape(-1, 3)
    return v, np.arange(len(v), dtype=np.int32).reshape(-1, 3), np.zeros(len(v), np.float32)


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(dragon=(dragon, 'dragon_iron', 0), tusker=(tusker, 'dragon_iron', 0), stinger=(stinger, 'ivory_bone', 0), letter=(letter, 'medal_gold', 0), leaf=(eagle_leaf, 'medal_gold', 0), card=(card, 'launcher_yellow', 0), stripes=(stripes, 'digi_camo', 0),
             coil=(coil, 'zeus_grey', 0), stone_cell=(stone_cell, 'dragon_iron', 0), drum=(drum, 'mana_drum', 0), sea_mine=(sea_mine, 'pro_black', 0), drone=(drone, 'medal_steel', 0), dynamite=(dynamite, 'thorn_red', 0), plate=(plate, 'zeus_grey', 0), cursor=(cursor, 'medal_gold', 0))
WITH = dict(dragon=[('dragon_eyes', dragon_eyes, 'dragon_fire'), ('dragon_fire', dragon_fire, 'dragon_fire')], tusker=[('tusks', tusker_tusks, 'ivory_bone'), ('nose_ring', tusker_ring, 'medal_gold')], card=[('card_light', card_light, 'thorn_red'), ('card_line', card_line, 'hud_cyan')],
            stripes=[('stripes_black', stripes_black, 'pro_black')], coil=[('coil_glow', coil_glow, 'zeus_blue')], stone_cell=[('cell_light', stone_cell_light, 'hud_cyan')], drum=[('drum_mark', drum_mark, 'hud_cyan')], drone=[('drone_eye', drone_eye, 'cursor_green')], dynamite=[('dynamite_rest', dynamite_rest, 'pro_black')], cursor=[('cursor_stone', cursor_stone, 'cursor_green')])


# ================================================================ what goes on a gun: the last step of each of its upgrades, in the hand
def _card(to, turn=(0, 0, 180), scale=.42, n=3):
    """The card that made it, pushed into its side."""
    f = lambda p: at(p, to, turn, scale=scale)
    return [('card', lambda: f(card(.034)), 'launcher_yellow', 0), ('pluses', lambda: f(card_light(n)), 'thorn_red', 0), ('line', lambda: f(card_line()), 'hud_cyan', 0)]


def throat(which):
    """The dragon on the end of a barrel. What you fire is what it breathes."""
    f = lambda p: at(p, (2.05, 0, .17), (0, 0, 90), scale=1.12)
    if which == 'eyes':
        return f(dragon_eyes())
    v = Clay((-1.4, 1.6), (-1.6, 1.6), (-1.6, 1.6), .034)
    v.add(v.rodx(0, 0, 1.18, -1.3, 1.4, .08))
    for x in (-1.0, -.62, -.24):
        v.add(v.rodx(0, 0, 1.30, x - .11, x + .11, .05), .02)
    v.cut(v.rodx(0, 0, .68, -9, 9), .05)
    return join([f(dragon(.034, .62, True)), v.mesh()])


def graded(which):
    """A long scope in steel with its grade on the side."""
    if which == 'grade':
        return at(letter('S'), (0, .98, 2.05), (0, 0, 180), scale=.44)
    v = Clay((-4.6, 5.2), (-1.35, 1.35), (-.05, 3.45), .040)
    v.add(v.box((-2.2, 2.2), (-.62, .62), (0, .42), .07))
    for x in (-1.5, 1.5):
        v.add(v.plate([(x - .55, .3), (x - .34, 1.35), (x + .34, 1.35), (x + .55, .3)], .44, .08), .05)
        v.add(v.rodx(0, 2.05, 1.06, x - .30, x + .30, .06), .04)
        for s in (1, -1):
            v.add(v.rody(x, 2.95, .13, -.42, .42, .04), .02)
    v.add(v.rodx(0, 2.05, lambda x: np.interp(x, [-4.4, -3.4, -2.9, 2.6, 3.4, 5.0], [1.0, 1.02, .84, .84, 1.18, 1.24]), -4.4, 5.0, .08), .03)
    for i in range(10):
        a = TAU * i / 10
        v.cut(v.capsule((-4.3, 1.08 * math.cos(a), 2.05 + 1.08 * math.sin(a)), (-3.5, 1.08 * math.cos(a), 2.05 + 1.08 * math.sin(a)), .09), .02)
    v.cut(v.rodx(0, 2.05, .74, -9, 9), .05)
    v.cut(v.rodx(0, 2.05, 1.04, 4.1, 9), .03)
    return v.mesh()


def steered(which):
    """One short rocket you steer with your hand. Look where it is going, not where you are."""
    if which == 'rocket':
        a = turned([(-1.9, 0), (-1.9, .50), (2.7, .50), (3.1, .62), (3.5, .62), (4.2, .36), (4.6, .12), (4.66, 0)], at=(0, 0, -1.55), n=40)
        return a
    if which == 'eye':
        return ball((4.55, 0, -1.55), .20, 14)
    v = Clay((-3.0, 3.8), (-1.45, 1.45), (-3.0, .06), .036)
    v.add(v.box((-2.4, 2.4), (-.56, .56), (-.5, 0), .07))
    v.add(v.rodx(0, -1.55, 1.05, -2.6, 2.7, .10), .06)
    for x in (-2.2, 2.3):
        v.add(v.rodx(0, -1.55, 1.24, x - .26, x + .26, .07), .03)
    v.cut(v.rodx(0, -1.55, .72, -9, 9), .05)
    for k in range(3):
        for s in (1, -1):
            v.cut(v.box((-1.5 + k * 1.05, -.85 + k * 1.05), sorted((s * .8, s * 9)), (-1.82, -1.28), .08), .04)
    return v.mesh()


def zeus_lamp(which):
    """The shock gun's coil on a bracket. It lights the room, and it hums."""
    f = lambda p: at(p, (-.3, 1.62, .10), scale=.95)
    if which == 'glow':
        return f(coil_glow())
    v = Vol((-1.9, 1.9), (-.04, .9), (-.95, .95), .034)
    v.add(v.box((-1.6, 1.4), (0, .44), (-.8, .8), .08)).add(v.box((-1.1, .6), (.3, .85), (-.5, .5), .08), .06)
    return join([f(coil(.034)), v.mesh()])


def two_drums(which):
    """A drum each side of the magazine's foot, because one was not enough for him."""
    f = lambda p, s: at(p, (0, s * 1.92, -1.05), (0, 0, 90 if s > 0 else -90), scale=.92)
    if which == 'marks':
        return join([f(drum_mark(), 1), f(drum_mark(), -1)])
    if which == 'drums':
        return join([f(drum(), 1), f(drum(), -1)])
    v = Vol((-1.9, 1.9), (-1.5, 1.5), (-2.2, 1.2), .038)
    v.add(v.box((-1.7, 1.7), (-1.1, 1.1), (-2.0, 1.05), .12))
    v.cut(v.box((-1.35, 1.35), (-.85, .85), (-.05, 9), .05), .04)
    for z in (-1.75, .35):
        v.add(v.box((-.5, .5), (-1.35, 1.35), (z - .2, z + .2), .05), .03)
    return v.mesh()


def decoration(which):
    """A medal on a short ribbon."""
    if which == 'ribbon':
        v = Vol((-.75, .75), (-.12, .12), (-1.95, .02), .024)
        v.add(v.plate([(-.62, -.28), (.62, -.28), (.62, -1.45), (0, -1.85), (-.62, -1.45)], .045, .02))
        for x in (-.32, 0, .32):
            v.cut(v.box((x - .025, x + .025), (-9, -.03), (-9, 9)), .01)
        return at(v.mesh(), turn=(0, 0, -148))
    if which == 'bar':
        v = Vol((-.85, .85), (-.16, .16), (-.42, .05), .024)
        v.add(v.box((-.72, .72), (-.10, .10), (-.36, -.18), .04)).add(v.capsule((0, 0, -.22), (0, 0, -.06), .10), .03)
        v.cut(v.rody(0, -.09, .05, -9, 9), .01)
        return at(v.mesh(), turn=(0, 0, -148))
    f = lambda p: at(p, (0, 0, -2.75), (0, 0, -148), scale=.66)
    if which == 'letter':
        return at(letter('S'), (-.05, .0, -2.72), (0, 0, -148), scale=.42)
    v = Vol((-1.6, 1.6), (-.05, .30), (-1.6, 1.6), .028)
    v.add(v.plate(K._star((0, 0), 1.5, 8, .80), .11, .05, y=.12))
    return f(v.mesh())


P = lambda f, *a: (lambda: f(*a))
ATTACH = dict(
    throat=dict(tag='Dragon\'s Throat', place='muzzle', size=3, does=dict(hurt=1.3, kick=1.15, long=4.4), parts=[('head', P(throat, 'head'), 'dragon_iron', 0), ('eyes', P(throat, 'eyes'), 'dragon_fire', 0)]),
    graded=dict(tag='Scope, Grade S', place='top', size=2, does=dict(sight=(-4.2, 0, 2.05), spread=.5), parts=[('body', P(graded, 'body'), 'zeus_grey', 0), ('grade', P(graded, 'grade'), 'medal_gold', 0)]),
    steered=dict(tag='Steered Rocket', place='under', size=2, does=dict(fires='RocketRemoteControl', ammo='RocketAmmo', use=1, wait=35), parts=[('tube', P(steered, 'tube'), 'launcher_yellow', 0), ('rocket', P(steered, 'rocket'), 'medal_steel', 0), ('eye', P(steered, 'eye'), 'hud_cyan', 0)] + _card((-1.55, 1.30, -1.55), scale=.34)),
    zeus=dict(tag='Zeus Lamp', place='side', size=2, does=dict(light=1), parts=[('coil', P(zeus_lamp, 'coil'), 'zeus_grey', 0), ('glow', P(zeus_lamp, 'glow'), 'zeus_blue', 0)]),
    two_drums=dict(tag='Two Drums', place='magazine', size=2, does=dict(more=40), parts=[('box', P(two_drums, 'box'), 'dragon_iron', 0), ('drums', P(two_drums, 'drums'), 'mana_drum', 0), ('marks', P(two_drums, 'marks'), 'hud_cyan', 0)]),
    decoration=dict(tag='Decorated', place='charm', size=1, does=dict(), parts=[('bar', P(decoration, 'bar'), 'medal_steel', 0), ('ribbon', P(decoration, 'ribbon'), 'thorn_red', 0), ('star', P(decoration, 'star'), 'medal_gold', 0), ('letter', P(decoration, 'letter'), 'medal_gold', 0)]))
