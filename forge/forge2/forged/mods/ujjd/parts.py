"""UJJD's own fittings, sculpted: the things that lie about on thirty bright planets, fat and round and clean.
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


def ball(c, r, n=22):
    return turned([(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, n)], at=c, n=n * 2)


def hoop(r, c=(0, 0, 0), ax='y', n=48):
    t = np.linspace(0, TAU, n)
    a, b, z = r * np.cos(t), r * np.sin(t), 0 * t
    return np.stack(dict(x=(z, a, b), y=(a, z, b), z=(a, b, z))[ax], 1) + np.asarray(c, float)


def words(draw, half=1.0, tall=None, k=90, up=.05):
    """Lettering or a picture as a thin solid of its own, so it can be its own colour. Its back is y = 0."""
    tall = tall or half
    b = Board((-half, half), (-tall, tall), k)
    m = K._new(b)
    draw(b, m)
    v = Vol((-half, half), (-up - .05, .05), (-tall, tall), max(.014, half * .016))
    i, j = (np.clip((v.x + half) * k, 0, b.w - 1)).astype(int), (np.clip((v.z + tall) * k, 0, b.h - 1)).astype(int)
    from scipy import ndimage as nd
    d = nd.distance_transform_edt(m > 127) - nd.distance_transform_edt(m <= 127)
    d = nd.gaussian_filter(d / k, 1.0)[np.ix_(j, i)].T
    v.add(v.meet(np.broadcast_to(d[:, None, :].astype(np.float32), v.F.shape), np.broadcast_to(np.minimum(v.Y + up, -v.Y + .02), v.F.shape), .012))
    return v.mesh()


# ---------------------------------------------------------------- what lies about
def crate(vox=.032):
    """The box ammunition comes in. Fat boards round every face, a slatted lid."""
    v = Vol((-1.6, 1.6), (-1.4, 1.4), (-1.5, 1.5), vox)
    X, Y, Z = 1.42, 1.22, 1.26
    v.add(v.box((-X + .14, X - .14), (-Y + .14, Y - .14), (-Z + .14, Z - .14)))
    for s in (1, -1):
        for t in (1, -1):
            for a in (v.box((-X, X), sorted((s * Y, s * (Y - .36))), sorted((t * Z, t * (Z - .36))), .06), v.box(sorted((s * X, s * (X - .36))), (-Y, Y), sorted((t * Z, t * (Z - .36))), .06), v.box(sorted((s * X, s * (X - .36))), sorted((t * Y, t * (Y - .36))), (-Z, Z), .06)):
                v.add(a, .01)
    for x in np.arange(-.75, .8, .5):                                                                        # its lid is slats
        v.cut(v.box((x - .035, x + .035), (-Y + .36, Y - .36), (Z - .20, 9)), .01)
    for z in np.arange(-.60, .7, .40):                                                                       # and its ends
        v.cut(v.box((X - .22, 9), (-Y + .36, Y - .36), (z - .03, z + .03)), .01)
    for x in (-X + .18, X - .18):
        for z in (-Z + .18, Z - .18):
            v.add(v.rody(x, z, .075, -Y - .05, -Y + .1, .03), .01)
    return v.mesh()


def crate_words():
    return at(words(lambda b, m: K.brush(b, 'TNT', (0, 0), .92, m=m, fat=.19), 1.0, .7), (0, -1.08, 0))


def television(vox=.030):
    """A power-up: a small white set on a foot, showing you what it makes better."""
    v = Clay((-1.75, 1.75), (-1.35, 1.35), (-1.75, 1.75), vox)
    v.add(v.box((-1.5, 1.5), (-1.0, .15), (-1.05, 1.55), .30))
    v.add(v.box((-1.05, 1.05), (-.2, 1.10), (-.70, 1.20), .40), .25)
    v.cut(v.box((-1.16, 1.16), (-9, -.80), (-.72, 1.22), .16), .05)
    v.add(v.capsule((0, -.2, -1.0), (0, -.2, -1.35), .32), .08)
    v.add(v.meet(np.broadcast_to(1.0 - np.hypot(v.X, v.Y + .1), v.F.shape), np.broadcast_to(np.minimum(v.Z + 1.68, -1.36 - v.Z), v.F.shape), .08), .06)
    for z in (-.2, .15, .5):
        v.cut(v.box((-.6, .6), (.9, 9), (z, z + .12), .04), .02)
    return v.mesh()


def television_seam():
    """The yellow round its glass."""
    P = [(1.12 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .30, -1.0, .25 + .93 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .30) for a in np.linspace(0, TAU, 60)]
    return tube(np.array(P), .085, 10)


def television_glass():
    v = Clay((-1.2, 1.2), (-1.05, -.55), (-.8, 1.3), .03)
    v.add(v.meet(v.box((-1.10, 1.10), (-9, -.70), (-.67, 1.17), .12), 1.93 - np.sqrt(v.X ** 2 * .25 + (v.Z - .25) ** 2 * .25 + (v.Y - .95) ** 2).astype(np.float32), .04))
    return v.mesh()


def _shot(b, m):                                                                                             # quicker: two balls and a ring that chases itself
    K._dot(b, m, (0, 0), .52, line=.13)
    for a in (.5, .5 + math.pi):
        p, t = np.array([math.cos(a), math.sin(a)]) * .52, np.array([-math.sin(a), math.cos(a)])
        n = np.array([math.cos(a), math.sin(a)])
        K._poly(b, m, [p + t * .36, p + n * .24, p - n * .24])


def television_blue():
    return at(words(_shot, .85), (0, -.98, .25))


def television_red():
    v = Clay((-.35, .35), (-1.15, -.75), (-.1, .6), .022)
    v.add(v.egg((0, -.90, .25), (.24, .15, .24)))
    return v.mesh()


def cut_gem(vox=.030, sides=8):
    """What every wall of the diamond planet grows: a flat top, a sharp foot."""
    v = Vol((-1.7, 1.7), (-1.7, 1.7), (-1.85, 1.35), vox)
    d = np.broadcast_to(1.05 - v.Z, v.F.shape).copy()
    for k in range(sides):
        a = TAU * (k + .5) / sides
        u = v.X * math.cos(a) + v.Y * math.sin(a)
        d = np.minimum(d, np.minimum((1.50 - u), (1.50 + .0 - u * .82 - (v.Z - .42) * .62)))                  # its waist, its crown
        d = np.minimum(d, 1.38 - u * .80 + (v.Z - .25) * .66 - .16)
        a += TAU / sides / 2
        u = v.X * math.cos(a) + v.Y * math.sin(a)
        d = np.minimum(d, np.minimum(1.60 - u * .66 - (v.Z - .1) * .80, 1.36 - u * .72 + (v.Z - .1) * .62))
    v.add(d.astype(np.float32))
    return v.mesh(feel=.03)


def tin_ball(vox=.032):
    """It rolls after you: a banded steel ball in orange ears, a bulb for a mouth and an eye on top."""
    v = Clay((-1.95, 1.95), (-1.75, 1.75), (-1.6, 1.3), vox)
    v.add(v.egg((0, 0, -.15), (1.42, 1.42, 1.28)))
    v.cut(v.box((-9, 9), (-9, 9), (.62, 9)), .05)
    for z in (-.02, .20, .42):
        q = v.meet(np.broadcast_to(np.hypot(v.X, v.Y) - 1.38, v.F.shape), np.broadcast_to(.030 - np.abs(v.Z - z), v.F.shape))
        v.cut(q, .02)
    v.add(v.meet(np.broadcast_to(1.52 - np.hypot(v.X, v.Y), v.F.shape), np.broadcast_to(.13 - np.abs(v.Z + .36), v.F.shape), .05), .03)
    for k in range(14):
        a = TAU * k / 14
        v.cut(v.egg((1.52 * math.cos(a), 1.52 * math.sin(a), -.36), (.085, .085, .075)), .02)
    v.cut(v.egg((0, 0, .75), (.92, .92, .30)), .04)
    v.cut(v.rody(0, -.05, .34, -9, -1.2), .04)
    return v.mesh()


def tin_ball_orange(vox=.032):
    v = Clay((-1.95, 1.95), (-1.75, 1.75), (-1.55, 1.75), vox)
    for s in (1, -1):
        v.add(v.worm(C3((s * 1.36, -.05, .50), (s * 1.62, -.05, -.05), (s * 1.62, -.05, -.65), (s * 1.18, -.05, -1.05)), np.interp(np.linspace(0, 1, 22), [0, .3, .6, 1], [.16, .28, .27, .10])))
        v.add(v.worm(C3((s * .98, -.60, .62), (s * .92, -.42, 1.05), (s * .52, -.25, 1.38), (s * .18, -.15, 1.52)), np.linspace(.30, .17, 22)), .05)       # its two eyelids
        v.add(v.worm(C3((s * .98, .60, .62), (s * .90, .52, 1.05), (s * .45, .45, 1.38), (0, .42, 1.50)), np.linspace(.30, .20, 22)), .05)
    v.add(v.meet(np.broadcast_to(np.minimum(1.20 - np.hypot(v.X, v.Y), np.hypot(v.X, v.Y) - .82), v.F.shape), np.broadcast_to(.15 - np.abs(v.Z - .68), v.F.shape), .06), .08)
    return v.mesh()


def spiked_ball(vox=.030):
    """Hang it over a gap."""
    v = Clay((-1.95, 1.95), (-1.95, 1.95), (-1.95, 1.95), vox)
    v.add(v.egg((0, 0, 0), (1.02, 1.02, 1.02)))
    D = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0) and abs(x) + abs(y) + abs(z) != 2]
    for d in D:
        d = np.array(d, float) / np.linalg.norm(d)
        v.add(v.worm([d * .85, d * 1.18, d * 1.78], [.40, .30, .015]), .07)
    return v.mesh()


def pipe(vox=.036):
    """A bend of violet pipe with fat collars. You can see round it."""
    v = Clay((-2.2, 2.2), (-1.25, 1.25), (-2.2, 2.2), vox)
    P = C3((-2.0, 0, 1.05), (-.55, 0, 1.05), (.75, 0, .75), (1.05, 0, -.55), (1.05, 0, -2.0))
    v.add(v.worm(P, .80))
    for a, b in (((-1.95, 0, 1.05), (-1.42, 0, 1.05)), ((1.05, 0, -1.95), (1.05, 0, -1.42))):
        a, b = np.array(a), np.array(b)
        x = 0 if a[2] == b[2] else 2
        s = v.X if x == 0 else v.Z
        q = np.hypot(v.Y, v.Z - 1.05) if x == 0 else np.hypot(v.Y, v.X - 1.05)
        v.add(v.meet(np.broadcast_to(1.05 - q, v.F.shape), np.broadcast_to(np.minimum(s - a[x], b[x] - s), v.F.shape), .09), .04)
    v.cut(np.broadcast_to(np.maximum(-1.93 - v.X, -1.93 - v.Z), v.F.shape))
    v.add(v.worm(hoop(.46, (.62, -.78, .66)), .11), .05)                                                      # a seat for the lamp
    v.cut(v.worm(np.r_[[(-3, 0, 1.05)], P, [(1.05, 0, -3)]], .58), .05)
    return v.mesh()


def pipe_lamp():
    v = Clay((.1, 1.15), (-1.35, -.55), (.15, 1.2), .026)
    v.add(v.egg((.62, -.82, .66), (.40, .36, .40)))
    return v.mesh()


def mask(vox=.030):
    """The castle's knocker: a stout beast of no kind in particular, holding a ring."""
    v = Clay((-1.75, 1.75), (-1.45, .4), (-1.75, 1.75), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .05, .1), (1.28, .72, 1.30)))
    v.add(v.egg((0, -.55, -.42), (.80, .55, .52)), .16)                                                       # muzzle
    v.add(e((.34, -.92, -.42), (.38, .34, .30)), .08)                                                         # cheeks of it
    v.add(v.egg((0, -1.08, -.08), (.34, .24, .20)), .07)                                                      # nose
    v.add(w(C3((.14, -.80, .42), (.55, -.84, .66), (1.02, -.45, .74)), np.linspace(.22, .17, 15)), .07)       # brow
    v.cut(e((.47, -.80, .30), (.25, .26, .19), turn=-12), .04)
    v.add(e((.47, -.60, .30), (.17, .17, .15)), .01)
    v.add(w(C3((.85, -.05, 1.05), (1.15, -.10, 1.45), (1.45, -.28, 1.58)), np.linspace(.36, .08, 15)), .10)   # ears
    for a in np.linspace(-.5, 1.25, 6):                                                                      # a ruff of fat curls
        v.add(e((1.34 * math.cos(a - .25), .02, 1.30 * math.sin(a - .55)), (.33, .30, .33)), .05)
    v.add(v.egg((0, .02, -1.30), (.46, .34, .34)), .06)
    v.cut(w(C3((.0, -1.24, -.42), (.0, -1.18, -.62), (.38, -1.05, -.72), (.72, -.72, -.55)), .045), .03)
    v.cut(v.worm(C3((-.62, -.98, -.86), (0, -1.2, -.80), (.62, -.98, -.86)), .15), .04)                       # where the ring goes
    v.cut(np.broadcast_to(v.Y - .30, v.F.shape))
    return v.mesh()


def mask_ring():
    t = np.linspace(0, TAU, 60)
    return tube(np.c_[.80 * np.cos(t), -1.12 - .10 * np.sin(t), -1.40 + .72 * np.sin(t)], .135, 14)


def glass_carrot():
    """Somebody else's health, kept in a glass one. It is empty."""
    P = [(-1.30, .0), (-1.30, .16), (-.95, .30), (-.3, .52), (.55, .70), (1.0, .72), (1.02, .60), (.5, .58), (-.3, .40), (-.95, .16), (-1.05, 0)]
    return at(turned(P, n=48), turn=(0, -90, 0))


def carrot_ends():
    tip = at(turned([(-2.05, 0), (-1.95, .05), (-1.55, .22), (-1.24, .37), (-1.18, .37), (-1.16, .0)], n=40), turn=(0, -90, 0))
    v = Clay((-1.0, 1.0), (-1.0, 1.0), (.8, 1.7), .026)
    v.add(v.egg((0, 0, 1.12), (.80, .80, .27)))
    for k in range(7):
        a = TAU * k / 7
        v.add(v.egg((.56 * math.cos(a), .56 * math.sin(a), 1.15), (.29, .29, .24)), .05)
    v.add(v.egg((0, 0, 1.34), (.40, .40, .22)), .08)
    return join([tip, v.mesh()])


def carrot_leaf():
    v = Clay((-1.35, 1.35), (-1.1, 1.1), (1.2, 2.75), .026)
    for k, (x, y, h) in enumerate(((.95, -.1, 2.25), (-.95, .1, 2.25), (.45, .72, 2.42), (-.42, -.70, 2.38), (0, .05, 2.62), (.55, -.62, 2.30), (-.55, .60, 2.30))):
        v.add(v.worm(C3((x * .12, y * .12, 1.35), (x * .45, y * .45, h - .05), (x, y, h - .22), (x * 1.18, y * 1.18, h - .62)), np.interp(np.linspace(0, 1, 22), [0, .5, 1], [.10, .19, .025])), .05)
    return v.mesh()


def carrot_glint():
    return join([at(tube(C3((-.34, -.40, .62), (-.30, -.36, .0), (-.17, -.27, -.65)), np.linspace(.055, .03, 15), 8)), tube([(.18, -.52, .55), (.16, -.49, .28)], .045, 8)])


def lollipop():
    """A sweet on a stick. The whirl goes right through it."""
    v = Clay((-1.4, 1.4), (-.6, .6), (-.75, 2.05), .030)
    v.add(v.egg((0, 0, .65), (1.28, .48, 1.28)))
    P = [(.10 + .165 * t) * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(0, 6.6, 80)]
    for s in (1, -1):
        L = np.array([(x, s * .49 * math.sqrt(max(0, 1 - (x * x + z * z) / 1.66)), z + .65) for x, z in P])
        v.cut(v.worm(L, .045), .05)
    return v.mesh()


def lolly_whirl():
    out = []
    for q in range(2):
        P = [(.12 + .155 * t) * np.array([math.cos(t + math.pi * q), math.sin(t + math.pi * q)]) for t in np.linspace(.2, 6.2, 70)]
        for s in (1, -1):
            L = np.array([(x, s * (.485 * math.sqrt(max(0, 1 - (x * x + z * z) / 1.66)) - .01), z + .65) for x, z in P])
            out.append(tube(L, np.interp(np.linspace(0, 1, len(L)), [0, .1, .9, 1], [.03, .085, .11, .03]), 8))
    return join(out)


def lolly_stick():
    return tube([(0, 0, .2), (0, 0, -.6), (0, 0, -2.35)], .105, 16)


def lava_lamp():
    """Its foot and its cap. There is a shop full of these on the way to somewhere."""
    foot = [(-2.05, 0), (-2.05, .86), (-1.85, .86), (-1.72, .72), (-1.05, .30), (-.85, .28), (-.70, .36), (-.15, .82), (-.02, .84), (-.02, .74), (-.12, .72), (-.5, .4), (-.5, 0)]
    cap = [(1.78, 0), (1.78, .40), (1.92, .46), (2.12, .44), (2.18, .30), (2.18, 0)]
    return at(join([turned(foot, n=56), turned(cap, n=48)]), turn=(0, -90, 0))


def lava_glass():
    return at(turned([(-.10, 0), (-.10, .70), (.2, .73), (.7, .70), (1.5, .48), (1.80, .40), (1.80, 0)], n=48), turn=(0, -90, 0))


def lava(vox=.026):
    """It comes up through the glass a little, so that it can be seen."""
    v = Clay((-.95, .95), (-.95, .95), (-.2, 1.9), vox)
    for c, r in (((.16, -.36, .28), (.46, .44, .36)), ((-.22, -.32, .78), (.30, .38, .30)), ((.16, -.33, 1.20), (.24, .28, .30)), ((-.05, -.28, 1.58), (.14, .20, .13)), ((-.35, .38, .4), (.38, .38, .40)), ((.2, .32, 1.05), (.30, .32, .34))):
        v.add(v.egg(c, r), .10)
    return v.mesh()


def blaster_nose(vox=.034):
    """The front of the one gun: a fat tube that narrows, a ring round its mouth, and a mouth you could put a fist in."""
    v = Clay((-2.5, 2.6), (-1.55, 1.55), (-1.65, 1.65), vox)
    v.add(v.rodx(0, 0, lambda x: np.interp(x, [-2.4, -1.8, -.4, 1.4, 1.9], [1.06, 1.18, 1.26, 1.10, 1.08]), -2.35, 2.2, .12))
    v.add(v.rodx(0, 0, 1.36, 1.55, 2.38, .16), .08)
    v.add(v.rodx(0, 0, 1.36, -1.10, -.78, .10), .05)
    v.add(v.worm(C3((-2.0, 0, 1.18), (-.9, 0, 1.34), (.6, 0, 1.24), (1.5, 0, 1.20)), .16), .10)              # the ridge along its back
    for s in (1, -1):
        v.cut(v.egg((.22, s * .56, 1.08), (.36, .22, .22)), .05)
    v.cut(v.rodx(0, 0, .92, .9, 9), .08)
    v.cut(v.rodx(0, 0, .62, -9, 9), .05)
    for k in range(3):
        v.add(B._tube(v, .84, 1.05, 1.05 + k * .36, 1.18 + k * .36, .03), .03)
    return v.mesh()


def blaster_lamps():
    v = Clay((-.3, .75), (-.95, .95), (.8, 1.4), .022)
    for s in (1, -1):
        v.add(v.egg((.22, s * .56, 1.06), (.30, .17, .19)))
    return v.mesh()


def gold_sun(vox=.030):
    v = Clay((-1.95, 1.95), (-.62, .3), (-1.95, 1.95), vox)
    A = np.arctan2(v.Z, v.X)
    q = np.hypot(v.X, v.Z)
    n = 10
    t = (A * n / TAU) % 1.0
    k = 1 - np.abs(t * 2 - 1)                                                                                # 1 along the middle of a ray
    h = np.clip((1.88 - q) - (1 - k) * .95, -.5, 9)
    ray = np.minimum(np.minimum(h * .8, q - .92), .06 + .26 * k * np.clip((1.95 - q) / .8, .25, 1) + v.Y + .0)
    v.add(v.meet(np.broadcast_to(ray, v.F.shape), np.broadcast_to(.22 - v.Y, v.F.shape)))
    v.add(v.worm(hoop(.98, (0, -.12, 0)), .20), .03)
    v.add(v.meet(np.broadcast_to(1.0 - q, v.F.shape), np.broadcast_to(np.minimum(v.Y + .14, .2 - v.Y), v.F.shape), .03), .02)
    return v.mesh()


def sun_red():
    return at(words(lambda b, m: K.brush(b, '500', (0, 0), .74, m=m, fat=.20), .95, .6), (0, -.13, 0), (0, -14, 0))


def brick(vox=.030):
    """A building brick, two by three, hollow underneath as they are."""
    v = Vol((-1.75, 1.75), (-1.25, 1.25), (-.95, 1.05), vox)
    v.add(v.box((-1.62, 1.62), (-1.10, 1.10), (-.85, .60), .05))
    for x in (-1.08, 0, 1.08):
        for y in (-.54, .54):
            v.add(v.meet(np.broadcast_to(.34 - np.hypot(v.X - x, v.Y - y), v.F.shape), np.broadcast_to(np.minimum(v.Z, .92 - v.Z), v.F.shape), .05), .02)
    v.cut(v.box((-1.44, 1.44), (-.92, .92), (-9, .42), .04))
    for x in (-.54, .54):
        q = np.hypot(v.X - x, v.Y)
        v.add(v.meet(np.broadcast_to(np.minimum(.42 - q, q - .30), v.F.shape), np.broadcast_to(np.minimum(v.Z + .82, .5 - v.Z), v.F.shape)))
    return v.mesh()


def chalkboard(vox=.030):
    """The one that told you the first gun is boring."""
    v = Vol((-2.2, 2.2), (-.5, .5), (-1.85, 1.75), vox)
    v.add(v.box((-2.0, 2.0), (-.10, .16), (-1.45, 1.6)))
    for a in (v.box((-2.1, 2.1), (-.26, .24), (1.30, 1.65), .07), v.box((-2.1, 2.1), (-.26, .24), (-1.55, -1.20), .07), v.box((-2.1, -1.76), (-.24, .22), (-1.5, 1.6), .07), v.box((1.76, 2.1), (-.24, .22), (-1.5, 1.6), .07)):
        v.add(a, .01)
    v.add(v.box((-1.9, 1.9), (-.44, 0), (-1.72, -1.52), .05), .02)
    for x in (-1.93, 1.93):
        for z in (-1.38, 1.48):
            v.add(v.rody(x, z, .07, -.31, 0, .03), .01)
    return v.mesh()


def board_face():
    v = Vol((-1.8, 1.8), (-.2, 0), (-1.25, 1.35), .04)
    v.add(v.box((-1.77, 1.77), (-.14, -.02), (-1.21, 1.31)))
    return v.mesh()


def board_words():
    def d(b, m):
        for t, x, z, s in (('PROS:', -.95, .85, 1), ('BOUNCES', .45, .38, 2), ('CONS:', -.95, -.20, 3), ('BORING.', .45, -.68, 4)):
            K.brush(b, t, (x, z), .40, m=m, fat=.15, seed=s)
    return join([at(words(d, 1.72, 1.2, 80, .06), (0, -.14, .05)), at(turned([(-.26, 0), (-.26, .06), (.26, .06), (.26, 0)], n=16), (1.0, -.34, -1.46))])


# name: (its solid, its material on the sheet, 0)
SHEET = dict(blaster_nose=((lambda: at(at(blaster_nose(), turn=(0, 0, -30)), turn=(32, 0, 0))), 'blaster_blue', 0), television=(television, 'tv_white', 0), crate=((lambda: at(crate(), turn=(0, 0, 0))), 'crate_orange', 0), cut_gem=((lambda: at(cut_gem(), turn=(-14, 18, 0))), 'gem_red', 0), tin_ball=(tin_ball, 'tin', 0), spiked_ball=((lambda: at(spiked_ball(), turn=(18, 0, 24))), 'tin', 0), pipe=(pipe, 'pipe_violet', 0),
             mask=(mask, 'castle_brown', 0), glass_carrot=(glass_carrot, 'gem_blue', 0), lollipop=(lollipop, 'toy_yellow', 0), lava_lamp=(lava_lamp, 'toy_red', 0), gold_sun=(gold_sun, 'sun_gold', 0), brick=((lambda: at(brick(), turn=(24, 0, 28))), 'toy_green', 0), chalkboard=(chalkboard, 'castle_brown', 0))
WITH = dict(blaster_nose=[('blaster_lamps', lambda: at(at(blaster_lamps(), turn=(0, 0, -30)), turn=(32, 0, 0)), 'lamp_orange')], television=[('television_seam', television_seam, 'toy_yellow'), ('television_glass', television_glass, 'screen_black'), ('television_blue', television_blue, 'gem_blue'), ('television_red', television_red, 'toy_red')], crate=[('crate_words', crate_words, 'ink_black')],
            tin_ball=[('tin_ball_orange', tin_ball_orange, 'crate_orange'), ('tin_eye', lambda: ball((0, -.12, .92), .60), 'tv_white'), ('tin_iris', lambda: ball((0, -.36, 1.03), .40), 'gem_blue'), ('tin_pupil', lambda: ball((0, -.58, 1.13), .20), 'screen_black'), ('tin_bulb', lambda: ball((0, -1.30, -.05), .29), 'lamp_yellow')], pipe=[('pipe_lamp', pipe_lamp, 'lamp_yellow')], mask=[('mask_ring', mask_ring, 'sun_gold')],
            glass_carrot=[('carrot_ends', carrot_ends, 'crate_orange'), ('carrot_leaf', carrot_leaf, 'toy_green'), ('carrot_glint', carrot_glint, 'tv_white')], lollipop=[('lolly_whirl', lolly_whirl, 'toy_green'), ('lolly_stick', lolly_stick, 'gem_blue')], lava_lamp=[('lava_glass', lava_glass, 'tv_white'), ('lava', lava, 'lamp_orange')], gold_sun=[('sun_red', sun_red, 'letter_red')],
            chalkboard=[('board_face', board_face, 'screen_black'), ('board_words', board_words, 'tv_white')])


# ================================================================ what goes on a gun
def candy_barrel(which):
    """A stick of rock for a barrel. It does what a longer barrel does, and it is striped all the way round."""
    if which == 'gold':
        v = Vol((-1.4, 5.4), (-1.6, 1.6), (-1.6, 1.6), .034)
        v.add(v.rodx(0, 0, 1.42, -1.25, .30, .14)), v.add(v.rodx(0, 0, 1.36, 4.45, 5.15, .16))
        B.knurl(v, -.9, -.05, 1.42, 16, .07, .3)
        v.cut(v.rodx(0, 0, .72, -9, 9), .05), v.cut(v.rodx(0, 0, .95, 4.95, 9), .08)
        return v.mesh()
    v = Vol((.1, 4.7), (-1.3, 1.3), (-1.3, 1.3), .034)
    v.add(v.rodx(0, 0, 1.12, .2, 4.6, .05))
    v.cut(v.rodx(0, 0, .74, -9, 9))
    return v.mesh()


def tv_sight(which):
    """The little television with its glass and its back taken out. What it shows you is what is really there."""
    if which == 'dot':
        return ball((.0, 0, 1.92), .075, 12)
    if which == 'wires':
        return join([tube([(0, 0, .98), (0, 0, 1.62)], .035, 8), tube([(0, -.95, 1.92), (0, -.32, 1.92)], .035, 8), tube([(0, .95, 1.92), (0, .32, 1.92)], .035, 8), tube([(0, 0, 2.86), (0, 0, 2.22)], .035, 8)])
    if which == 'seam':
        P = [(1.05 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .30, 1.92 + 1.0 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .30) for a in np.linspace(0, TAU, 60)]
        return join([tube(np.array([(x, y, z) for y, z in P]), .08, 10) for x in (.66, -.66)])
    if which == 'ears':                                                                                      # it gets one channel
        out = []
        for s in (1, -1):
            out += [tube([(0, s * .25, 3.18), (-.2, s * 1.25, 4.45)], .045, 10), ball((-.2, s * 1.25, 4.45), .13, 12)]
        return join(out)
    v = Clay((-1.7, 1.7), (-1.7, 1.7), (-.04, 3.5), .032)
    v.add(v.box((-1.45, 1.45), (-.78, .78), (0, .36), .07))
    v.add(v.capsule((0, 0, .46), (0, 0, .7), .42), .12)
    v.add(v.box((-.68, .68), (-1.36, 1.36), (.60, 3.22), .30), .08)
    v.add(v.capsule((0, 0, 3.15), (0, 0, 3.25), .26), .05)
    v.cut(v.box((-9, 9), (-.98, .98), (.98, 2.86), .18), .05)
    for z in (1.5, 1.9):
        v.add(v.egg((0, -1.36, z), (.14, .12, .14)), .02)
    return v.mesh()


def side_lava(which):
    """A lava lamp, lying down. It lights what is in front and is in no hurry about it."""
    c = (.4, 1.45, .1)
    if which == 'glass':
        return at(turned([(-.75, 0), (-.75, .72), (-.4, .74), (.2, .70), (1.05, .50), (1.05, 0)], n=44), c)
    if which == 'lava':
        v = Clay((-.8, 1.2), (-.9, .9), (-.9, .9), .026)
        for q, r in (((-.35, .34, .28), (.36, .46, .44)), ((.18, .30, -.25), (.30, .42, .36)), ((.62, .18, .28), (.26, .38, .30)), ((-.25, -.30, -.30), (.40, .44, .40)), ((.35, -.32, .20), (.32, .38, .34)), ((.80, .22, -.22), (.17, .30, .26))):
            v.add(v.egg(q, r), .10)
        return at(v.mesh(), c)
    if which == 'lens':
        return at(turned([(1.42, 0), (1.42, .36), (1.56, .30), (1.62, .16), (1.64, 0)], n=32), c)
    v = Clay((-2.4, 2.2), (-.04, 2.5), (-1.0, 1.1), .032)
    v.add(v.box((-.9, .9), (0, .34), (-.62, .82), .08))
    y, z = c[1], c[2]
    v.add(v.capsule((-1.0, .2, z), (-1.0, y, z), .26), .08)
    v.add(v.capsule((.2, .2, z), (.2, .7, z), .22), .06)
    v.add(v.rodx(y, z, lambda x: np.interp(x, [-2.3, -2.05, -1.95, -1.45, -1.2, -.6, -.3], [.84, .84, .70, .34, .36, .80, .84]), -2.3, -.28, .05), .03)
    v.add(v.rodx(y, z, .58, 1.40, 1.92, .08))
    v.cut(v.rodx(y, z, .76, -.40, 1.2)), v.cut(v.rodx(y, z, .40, 1.5, 9), .03)
    return v.mesh()


def two_rockets(which):
    """The RF Missile's: two at once, always. Blue tubes, red noses."""
    T = (-.80, .80)
    if which == 'noses':
        return join([turned([(2.5, 0), (2.5, .46), (3.3, .48), (3.8, .42), (4.35, .24), (4.7, .06), (4.72, 0)], at=(0, y, -1.35), n=34) for y in T])
    if which == 'gold':
        out = []
        for y in T:
            out.append(turned([(2.85, .60), (2.85, .84), (2.95, .92), (3.15, .92), (3.25, .84), (3.25, .60), (2.85, .60)], at=(0, y, -1.35), n=40)), out.append(turned([(-2.7, .60), (-2.7, .84), (-2.6, .90), (-2.4, .90), (-2.3, .84), (-2.3, .60), (-2.7, .60)], at=(0, y, -1.35), n=40))
        return join(out)
    if which == 'lamps':
        return join([ball((x, s * 1.52, -1.10), .15, 12) for s in (1, -1) for x in (-.9, 0, .9)])
    v = Clay((-3.0, 3.4), (-1.8, 1.8), (-2.5, .05), .036)
    v.add(v.box((-1.9, 1.9), (-.62, .62), (-.7, 0), .10))
    for y in T:
        v.add(v.rodx(y, -1.35, lambda x: np.interp(x, [-2.7, -1.6, 1.6, 3.2], [.70, .82, .82, .74]), -2.65, 3.2, .06), .12)
        v.cut(v.rodx(y, -1.35, .53, 1.9, 9), .04), v.cut(v.rodx(y, -1.35, .40, -9, -2.2), .06)
    return v.mesh()


def crate_drum(which):
    """THIS END UP. The gun is upside down now."""
    if which == 'words':
        def d(b, m):
            for i, t in enumerate(('THIS', 'END', 'UP')):
                K.brush(b, t, (-.28, .60 - .60 * i), .46, m=m, fat=.19, seed=i)
            K._line(b, m, [(.80, -.70), (.80, .25)], .15), K._poly(b, m, [(.50, .18), (1.10, .18), (.80, .75)])
        w = words(d, 1.2, 1.0)
        return join([at(w, (0, s * 1.42, -2.1), (0, 0, 0 if s < 0 else 180)) for s in (1, -1)])
    if which == 'rounds':
        return join([ball((x, y, -.30), .34, 14) for x in (-.95, -.2, .55, 1.15) for y in (-.62, .12, .70)])
    v = Vol((-2.1, 2.1), (-1.8, 1.8), (-3.75, .95), .040)
    X, Y, a, b = 1.75, 1.56, -3.55, -.35
    v.add(v.box((-X + .15, X - .15), (-Y + .15, Y - .15), (a + .15, b - .25)))
    for s in (1, -1):
        for t in (1, -1):
            for q in (v.box((-X, X), sorted((s * Y, s * (Y - .40))), (a, a + .42) if t > 0 else (b - .42, b), .07), v.box(sorted((s * X, s * (X - .40))), (-Y, Y), (a, a + .42) if t > 0 else (b - .42, b), .07), v.box(sorted((s * X, s * (X - .40))), sorted((t * Y, t * (Y - .40))), (a, b), .07)):
                v.add(q, .01)
    v.cut(v.box((-X + .32, X - .32), (-Y + .32, Y - .32), (a + .5, 9)))                                       # its lid is off: look in
    for s in (1, -1):                                                                                        # two straps over the magazine's foot
        v.add(v.box(sorted((s * .95, s * 1.4)), (-1.30, -.98), (-.9, .80), .05), .02), v.add(v.box(sorted((s * .95, s * 1.4)), (.98, 1.30), (-.9, .80), .05), .02)
    return v.mesh()


def gem_charm(which):
    if which == 'chain':
        return join([B.chain([(0, 0, .05), (0, 0, -.85)], .36, .050)])
    if which == 'claw':
        out = [tube(hoop(.30, (0, 0, -1.12), 'z'), .06, 10)]
        for k in range(4):
            a = TAU * k / 4 + .4
            out.append(tube(C3((0, 0, -.86), (.30 * math.cos(a), .30 * math.sin(a), -1.05), (.66 * math.cos(a), .66 * math.sin(a), -1.28), (.70 * math.cos(a), .70 * math.sin(a), -1.62)), .052, 9))
        return join(out)
    return at(cut_gem(.036), (0, 0, -1.72), scale=.45)


P = lambda f, *a: (lambda: f(*a))
ATTACH = dict(
    candy_barrel=dict(tag='Stick of Rock', place='muzzle', size=2, does=dict(long=5.1, spread=.7, hurt=1.1), parts=[('rock', P(candy_barrel, 'rock'), 'candy', 0), ('gold', P(candy_barrel, 'gold'), 'sun_gold', 0)]),
    tv_sight=dict(tag='Television', place='top', size=1, does=dict(sight=(0, 0, 1.92)), parts=[('set', P(tv_sight, 'set'), 'tv_white', 0), ('seam', P(tv_sight, 'seam'), 'toy_yellow', 0), ('wires', P(tv_sight, 'wires'), 'ink_black', 0), ('ears', P(tv_sight, 'ears'), 'tin', 0), ('dot', P(tv_sight, 'dot'), 'lamp_orange', 0)]),
    two_rockets=dict(tag='Two Rockets', place='under', size=3, does=dict(fires='DualRocket', ammo='JJRocketAmmo', use=2, wait=30), parts=[('tubes', P(two_rockets, 'tubes'), 'blaster_blue', 0), ('gold', P(two_rockets, 'gold'), 'sun_gold', 0), ('noses', P(two_rockets, 'noses'), 'toy_red', 0), ('lamps', P(two_rockets, 'lamps'), 'lamp_yellow', 0)]),
    lava_lamp=dict(tag='Lava Lamp', place='side', size=1, does=dict(light=1), parts=[('body', P(side_lava, 'body'), 'toy_red', 0), ('glass', P(side_lava, 'glass'), 'tv_white', 0), ('lava', P(side_lava, 'lava'), 'lamp_orange', 0), ('lens', P(side_lava, 'lens'), 'lamp_yellow', 0)]),
    crate_drum=dict(tag='This End Up', place='magazine', size=2, does=dict(more=40), parts=[('crate', P(crate_drum, 'crate'), 'crate_orange', 0), ('words', P(crate_drum, 'words'), 'ink_black', 0), ('rounds', P(crate_drum, 'rounds'), 'gem_blue', 0)]),
    gem=dict(tag='A Gem', place='charm', size=1, does=dict(), parts=[('chain', P(gem_charm, 'chain'), 'sun_gold', 0), ('claw', P(gem_charm, 'claw'), 'sun_gold', 0), ('stone', P(gem_charm, 'stone'), 'gem_red', 0)]))
