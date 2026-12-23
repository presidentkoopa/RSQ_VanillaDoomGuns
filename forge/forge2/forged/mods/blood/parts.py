"""Blood's own fittings, sculpted: what its walls, doors and altars wear. Only Blood's. In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.blood import parts as P
    P.skull()  P.jaw()  ...                 each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)"""
import math

import numpy as np

from ...kit.bin import at, ring, tube
from ...kit.ornament import Board
from ...kit.solids import Vol, join, spline, turned
from ..clay import Clay
from ..relief import relief
from . import carving as K

C3 = lambda *P: spline(np.asarray(P, float), 7)


def _skull(v, k=1.0):
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .30, .38), (1.02, 1.28, 1.0)))                                                    # the dome
    v.add(v.egg((0, -.42, .30), (.80, .60, .72)), .15)                                                # the forehead
    v.add(v.egg((0, -.58, -.55), (.58, .52, .62)), .16)                                               # the face
    v.add(w(C3((.06, -1.02, .02), (.34, -1.04, .13), (.70, -.80, .02), (.84, -.56, -.20)), .115), .14)       # brows
    v.add(w(C3((.38, -.98, -.52), (.66, -.84, -.50), (.90, -.42, -.36), (.96, .10, -.28)), np.linspace(.15, .075, 22)), .10)   # cheekbones
    v.add(w(C3((.86, -.56, -.18), (.84, -.60, -.34), (.72, -.78, -.48)), .085), .08)
    v.cut(e((1.10, -.36, -.02), (.24, .40, .34)), .10)                                                # temples
    v.cut(e((.40, -1.06, -.21), (.265, .52, .225), turn=-14), .05)                                    # eyes
    v.cut(np.maximum(e((.085, -1.12, -.66), (.085, .40, .15), turn=16), v.egg((0, -1.12, -.54), (.06, .40, .15))), .03)      # nose
    v.add(v.worm([(0, -1.03, -.10), (0, -1.13, -.36)], [.11, .06]), .08)
    v.cut(e((.62, -.98, -.80), (.15, .24, .17)), .08)                                                 # under the cheeks
    v.cut(v.egg((0, .10, -1.10), (.52, .62, .52)), .08)                                               # hollow under it
    for i in range(5):                                                                              # its upper teeth, set round an arc
        a = math.radians(8 + i * 17)
        x, y = .47 * math.sin(a), -.60 - .50 * math.cos(a)
        v.add(w([(x, y + .03, -1.02), (x * .97, y + .02, -1.27 + .015 * (i % 2))], [.075, .058]), .02)
    v.add(w(C3((.02, -1.08, -1.0), (.32, -.98, -1.0), (.47, -.68, -.98)), .085), .05)
    for P in (((.18, -1.02, .95), (.24, -.88, .62), (.12, -1.0, .52), (.20, -1.10, .28)), ((.24, -.88, .62), (.42, -.72, .58), (.50, -.60, .72))):
        v.cut(v.worm(np.asarray(P) + (0, -.06, .02), .035), .02)                                     # cracked


def _jaw(v):
    w = v.worms
    v.add(w(C3((.02, -1.04, -1.68), (.32, -.94, -1.70), (.58, -.52, -1.56), (.72, .04, -1.38)), np.linspace(.17, .13, 22)))
    v.add(w([(.72, .02, -1.38), (.82, .16, -.80), (.84, .10, -.46)], [.14, .12, .07]), .08)
    v.add(v.egg((0, -1.08, -1.76), (.26, .14, .15)), .10)
    v.add(w(C3((.02, -1.02, -1.52), (.30, -.92, -1.52), (.48, -.56, -1.45)), .09), .07)
    for i in range(5):
        a = math.radians(8 + i * 17)
        x, y = .44 * math.sin(a), -.60 - .44 * math.cos(a)
        v.add(w([(x, y + .02, -1.50), (x, y, -1.30 + .012 * (i % 2))], [.072, .052]), .02)


def skull(jaw=0.0, vox=.026):
    """A skull with its teeth. jaw: how far it hangs open, in degrees; None: no jaw."""
    v = Clay((-1.15, 1.15), (-1.35, 1.7), (-1.45, 1.5), vox)
    _skull(v)
    a = v.mesh()
    if jaw is None:
        return a
    u = Clay((-1.1, 1.1), (-1.35, .45), (-2.05, -.30), vox)
    _jaw(u)
    p, f, b = u.mesh()
    t, o = math.radians(jaw), np.array([0, .10, -.48])
    q = p - o
    p = (np.c_[q[:, 0], q[:, 1] * math.cos(t) - q[:, 2] * math.sin(t), q[:, 1] * math.sin(t) + q[:, 2] * math.cos(t)] + o).astype(np.float32)
    return join([a, (p, f, b)])


def ram(vox=.03):
    """The horned skull off its walls."""
    v = Clay((-2.7, 2.7), (-1.25, 1.15), (-2.35, 1.45), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .10, .55), (.66, .72, .62)))
    v.add(v.worm(C3((0, -.10, .60), (0, -.22, -.30), (0, -.20, -1.20), (0, -.10, -2.0)), np.linspace(.58, .24, 22)), .15)
    v.add(w(C3((.22, -.60, .80), (.50, -.52, .52), (.66, -.22, .20)), .15), .12)
    v.add(w([(.60, -.10, .20), (.36, -.12, -.70)], [.13, .07]), .12)
    v.cut(e((.50, -.46, .18), (.19, .36, .20), turn=-25), .05)
    v.cut(e((.11, -.44, -1.55), (.075, .34, .30), turn=4), .03)
    v.cut(e((.46, -.05, -1.10), (.20, .42, .55), turn=-8), .10)
    v.cut(v.worm([(0, -.80, .75), (.03, -.80, .2), (-.02, -.78, -.35)], .035), .02)
    for i in range(4):
        v.add(w([(.12 + .02 * i, -.02 + .16 * i, -2.0 + .05 * i), (.13 + .02 * i, .0 + .16 * i, -2.2 + .06 * i)], [.085, .06]), .03)
    P = C3((.42, .0, .85), (.95, .15, 1.16), (1.62, .20, 1.02), (2.12, .05, .48), (2.10, -.25, -.12), (1.70, -.55, -.28), (1.42, -.75, .02))
    n = len(P)
    t = np.linspace(0, 1, n)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    Q = np.array([[np.interp(s, d, P[:, k]) for k in range(3)] for s in np.linspace(0, d[-1], 74)])
    t = np.linspace(0, 1, 74)
    R = (.36 - .30 * t ** 1.4) * (1 + .13 * np.abs(np.sin(t * 15 * math.pi)) - .06)                     # ringed all the way round
    v.add(w(Q, R), .05)
    return v.mesh()


def devil(gems=True, vox=.028):
    """The face on its brass doors: horns swept back, a mouth to hang a ring in, sat in a rope of metal. Gems (devil_gems) go in the eyes."""
    v = Clay((-2.15, 2.15), (-1.5, .35), (-2.15, 2.15), vox)
    e, w = v.eggs, v.worms
    v.add(v.rody(0, 0, 1.95, -.12, .28, .10))
    t = np.linspace(0, 2 * math.pi, 46, endpoint=True)
    v.add(v.worm(np.c_[1.82 * np.cos(t), 0 * t - .10, 1.82 * np.sin(t)], .17), .06)
    v.add(v.egg((0, -.10, .05), (1.12, .72, 1.30)), .12)
    v.add(v.egg((0, -.62, .02), (.30, .42, .50)), .16)                                               # nose
    v.add(e((.24, -.86, -.26), (.19, .20, .16)), .08)
    v.cut(e((.17, -1.10, -.34), (.075, .16, .07)), .02)
    v.add(w(C3((.10, -.82, .34), (.40, -.80, .62), (.82, -.52, .74), (1.10, -.24, .98)), np.linspace(.17, .10, 22)), .10)     # brows
    v.add(w(C3((.36, -.72, -.20), (.70, -.62, -.18), (.95, -.36, .10)), .20), .16)                    # cheeks
    v.cut(e((.47, -.80, .27), (.235, .30, .185), turn=18), .04)
    v.add(w(C3((.30, -.62, .92), (.52, -.72, 1.26), (.96, -.66, 1.44), (1.34, -.48, 1.16)), np.linspace(.21, .045, 22)), .10)  # horns
    v.add(e((1.22, -.18, .10), (.20, .12, .42), turn=-20), .10)                                       # ears
    v.cut(e((1.24, -.32, .12), (.10, .10, .28), turn=-20), .04)
    v.cut(v.egg((0, -.80, -.66), (.56, .50, .25)), .05)                                                # mouth
    v.add(w(C3((.02, -.82, -.42), (.36, -.76, -.44), (.62, -.50, -.62)), .10), .06)
    v.add(w(C3((.02, -.80, -.92), (.36, -.72, -.88), (.62, -.50, -.68)), .10), .06)
    for x, a, b, r in ((.10, -.50, -.62, .06), (.26, -.50, -.62, .06), (.42, -.50, -.82, .085)):
        v.add(w([(x, -.80 + x * .25, a), (x, -.83 + x * .25, b)], [r, r * .35]), .02)
        v.add(w([(x + .06, -.78 + x * .25, -.86), (x + .06, -.80 + x * .25, -.86 + (.26 if x < .3 else .16))], [r * .9, r * .3]), .02)
    for s in np.linspace(-1, 1, 7):                                                                   # the beard, in locks
        P = C3((.42 * s, -.62, -1.04), (.60 * s, -.52, -1.34), (.52 * s + .10 * math.sin(5 * s), -.30, -1.66 + .22 * abs(s)))
        v.add(v.worm(P, np.linspace(.17, .05, len(P))), .05)
    for s in (.35, .62, .88):
        v.cut(w(C3((.10, -.98, .30 + s * .5), (.30, -.92, .40 + s * .5), (.55, -.80, .42 + s * .5)), .030), .02)
    return v.mesh()


def devil_gems():
    return join([_ball((s * .47, -.56, .27), .20) for s in (1, -1)])


def _ball(c, r, n=26):
    t = np.linspace(0, math.pi, n)
    v, f, b = turned([(c[0] - r * math.cos(a), r * math.sin(a)) for a in t], at=(0, c[1], c[2]), n=n * 2)
    return v, f, b


def knocker(vox=.028):
    """The ring in its teeth."""
    t = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    y = np.array([-.92 - .16 * (1 - math.sin(a)) * .5 for a in t])
    return tube(np.c_[.82 * np.cos(t), y, -1.36 + .82 * np.sin(t) * .95], .115 + .025 * np.cos(t * 1) * 0 + .03 * (np.sin(t) < -.2) * np.abs(np.sin(t * 9)), 14, close=True)


def _disc(r, n=64):
    return [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def seal(what='eye', spikes=0, vox=.022):
    """A key: an iron eight-sided plate with its sign standing in it."""
    b = Board((-2.1, 2.1), (-2.1, 2.1), 90)
    r = 1.5
    if spikes:
        out = []
        for k in range(spikes * 2):
            a = math.pi * k / spikes + math.pi / 2
            out.append((r * (1.36 if k % 2 == 0 else .98) * math.cos(a), r * (1.36 if k % 2 == 0 else .98) * math.sin(a)))
    else:
        out = K.octagon((0, 0), r * 1.0)
    K.seal(b, (0, 0), r * .97, what)
    d = b.inside(K.octagon((0, 0), r * .78))
    dish = -np.clip(d / .10, 0, 1) * .13                                                              # sunk inside its rim
    sign = dict(eye=.40, moon=.34, flame=.30, skull=.42, dagger=.34, spider=.36)[what]
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    q = np.clip(1 - ((x - 2.1) ** 2 + (y - 2.1) ** 2) / (r * .66) ** 2, 0, 1)
    return relief(b, out, .30, .30, full=sign, extra=dish + .16 * q * (d > .1), vox=vox)


def trophy(vox=.024):
    """Crossed axes and the skull, to go on a stock or a receiver."""
    b = Board((-2.3, 2.3), (-2.4, 2.2), 90)
    K.axes(b, (0, 0), 1.9)
    m = (b.raised > .5).astype(np.uint8)
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    up = .30 * np.sqrt(np.clip(1 - ((x - 2.3) ** 2 + (y - 2.44) ** 2) / .68 ** 2, 0, 1))
    P = _outline(b, m)
    return relief(b, P, .16, .26, full=.22, extra=up, vox=vox, round_=.03)


def _outline(b, m):
    """Round everything that is drawn, with the gaps between its pieces bridged by the plate behind them."""
    import cv2
    m = cv2.morphologyEx(np.pad(m, 40), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35)))[40:-40, 40:-40]
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
    return np.c_[c[:, 0] / b.k + b.x0, c[:, 1] / b.k + b.z0]


def maw(r=1.05, vox=.028):
    """The hearth's skull as a muzzle: the bore is its open mouth, ringed with fangs. r: the hole."""
    v = Clay((-2.2, 2.2), (-1.3, 1.6), (-1.75, 2.9), vox)
    e, w = v.eggs, v.worms
    v.add(v.rody(0, 0, r + .52, -.55, 1.4, .12))
    v.add(v.egg((0, .35, 1.45), (1.45, 1.05, 1.15)), .30)
    v.add(w(C3((.10, -.62, 1.50), (.52, -.74, 1.84), (1.02, -.52, 1.84), (1.36, -.10, 1.50)), np.linspace(.20, .13, 22)), .14)
    v.add(w(C3((.62, -.66, 1.02), (1.18, -.44, .92), (1.55, .10, .60)), .20), .16)
    v.cut(e((.62, -.66, 1.40), (.40, .60, .25), turn=16), .05)
    v.cut(e((.13, -.76, 1.12), (.10, .34, .17), turn=20), .03)
    v.add(w(C3((1.50, .0, .50), (1.56, -.02, -.20), (1.20, -.06, -1.0), (.40, -.10, -1.46), (.01, -.12, -1.52)), .20), .16)
    v.cut(v.rody(0, 0, r, -3, 3), .06)
    for k in range(16):
        a = 2 * math.pi * (k + .5) / 16
        L = .42 if k % 2 else .30
        c, s = math.cos(a), math.sin(a)
        v.add(v.worm([((r + .16) * c, -.50, (r + .16) * s), ((r + .02) * c, -.86, (r + .02) * s), ((r - L) * c, -1.02, (r - L) * s)], [.155, .115, .018]), .05)
    return v.mesh()


def coil(n=7, vox=0):
    """The laboratory's lightning coil: ribbed glazed foot, a wound stem, two horns with balls (coil_wire: the winding)."""
    P = [(-1.6, .0), (-1.6, .95), (-1.45, 1.0)]
    for k in range(4):
        x = -1.45 + k * .30
        P += [(x + .04, .70), (x + .10, .98 - .05 * k), (x + .20, .98 - .05 * k), (x + .28, .70)]
    P += [(-.2, .62), (-.1, .34), (1.3, .30), (1.36, .52), (1.5, .55), (1.6, .40), (1.62, 0)]
    v, f, b = turned(P, n=56)
    out = [(np.c_[v[:, 2], v[:, 1], v[:, 0]].astype(np.float32), f[:, ::-1], b)]
    for s in (1, -1):
        q = C3((s * .20, 0, 1.55), (s * .34, 0, 2.2), (s * .62, 0, 2.9), (s * .42, 0, 3.35))
        out += [tube(q, np.linspace(.075, .055, len(q)), 12), _ball((s * .42, 0, 3.38), .17)]
    return join(out)


def coil_wire():
    t = np.linspace(0, 2 * math.pi * 13, 560)
    return tube(np.c_[.36 * np.cos(t), .36 * np.sin(t), -.05 + 1.28 * t / t[-1]], .040, 8)


def saw(long=6.0, tall=1.0, thick=.10, n=8, vox=.022):
    """Teeth of a trap, the length of a barrel: hooked, chipped, one gone."""
    rng = np.random.default_rng(4)
    s = long / n
    P = [(0, 0)]
    for k in range(n):
        h = tall * (.35 if k == 5 else rng.uniform(.88, 1.0))
        P += [(k * s + s * .05, .30 * tall), (k * s + s * .82, h), (k * s + s * .98, .34 * tall)]
    P += [(long, 0)]
    P = np.array(P) - (long / 2, tall / 2)
    v = Clay((-long / 2 - .1, long / 2 + .1), (-thick * 2.2, thick * 2.2), (-tall / 2 - .1, tall / 2 + .1), vox)
    d = v.side(P)
    v.add(v.plate(d, np.minimum(thick, .012 + d * .42), .01))                                          # ground to an edge
    v.add(v.box((-long / 2, long / 2), (-thick * 1.8, thick * 1.8), (-tall / 2, -tall / 2 + .24 * tall), .05))
    for k in range(4):
        v.add(v.rody(-long / 2 + long * (k + .5) / 4, -tall / 2 + .12 * tall, .075, -thick * 2.1, thick * 2.1, .03))
    return v.mesh()


def rings(n=3, vox=0):
    """Its floor of iron rings, each through the next."""
    out = []
    t = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    for k in range(n):
        lean = .16 * (1 if k % 2 else -1)
        out.append(tube(np.c_[(k - (n - 1) / 2) * 1.55 + 1.05 * np.cos(t), .20 * np.sin(2 * t) * 0 + lean * np.cos(t) * 1.6, 1.05 * np.sin(t)], .17, 14, close=True))
    return join(out)


def rope(long=5.0, r=.34, knot=True, vox=0):
    """Hangman's rope: three strands laid up, a knot pulled into it."""
    out = []
    s = np.linspace(-long / 2, long / 2, 260)
    swell = r * (1 + .0 * s)
    for k in range(3):
        a = s * 4.2 + 2 * math.pi * k / 3
        out.append(tube(np.c_[s, swell * .50 * np.cos(a), swell * .50 * np.sin(a)], r * .56, 10))
    if knot:                                                                                          # turns taken round it, tight
        for j in range(5):
            t = np.linspace(0, 2 * math.pi, 64, endpoint=False)
            x = -.80 + j * .40
            for k in range(2):
                a = t * 7 + math.pi * k
                R = r * 1.62 + r * .20 * np.cos(a)
                out.append(tube(np.c_[x + .10 * np.sin(t) + r * .20 * np.sin(a), R * np.cos(t), R * np.sin(t)], r * .30, 8, close=True))
    return join(out)


def wing(vox=.026):
    """A gargoyle's wing, folded back along the side of a thing. +x is its tip."""
    v = Clay((-.6, 4.6), (-.75, .40), (-1.6, 1.4), vox)
    arm = C3((0, 0, 0), (.55, -.10, .85), (1.30, -.18, 1.10), (2.30, -.10, 1.02))
    tips = [((2.30, 1.02), (3.50, .85), (4.45, .30)), ((2.20, 1.00), (3.10, .30), (3.75, -.42)), ((1.95, 1.02), (2.35, .05), (2.75, -.95)), ((1.35, 1.05), (1.45, .0), (1.60, -1.25)), ((.60, .85), (.55, -.1), (.52, -1.20))]
    F = [spline(np.array(q), 10) for q in tips]
    web = np.vstack([arm[:, [0, 2]], F[0], *[spline(np.array([a[-1], (a[-1] + b[-1]) / 2 + (-.18, .42), b[-1]]), 8) for a, b in zip(F, F[1:])], [(0, -.5)]])
    d = v.side(web)
    sag = np.full_like(d, 9.0)
    for q in F:
        for a, b in zip(q, q[1:]):
            m = (a + b) / 2
            sag = np.minimum(sag, np.hypot(v.x[:, None] - m[0], v.z[None] - m[1]))
    y0 = np.float32(-.12 + .26 * np.clip(sag / .55, 0, 1))                                                  # the skin hollows between the fingers
    v.add(v.meet(np.broadcast_to(.07 - np.abs(v.Y - y0[:, None, :]), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .03))
    v.add(v.worm(arm, np.linspace(.30, .17, len(arm))), .10)
    v.add(v.egg((0, .0, -.05), (.42, .30, .50)), .12)
    for q in F:
        v.add(v.worm(np.c_[q[:, 0], -.16 + 0 * q[:, 0], q[:, 1]], np.linspace(.14, .045, len(q))), .07)
        for t in (12,):
            if t < len(q):
                v.add(v.egg((q[t][0], -.20, q[t][1]), (.13, .10, .13)), .05)
    v.add(v.worm(C3((1.30, -.24, 1.12), (1.36, -.36, 1.28), (1.24, -.52, 1.33)), np.linspace(.10, .015, 15)), .04)                 # the thumb's claw
    for k in range(5):
        v.cut(v.worm(C3((-.22 + .08 * k, -.36, .30 - .16 * k), (.05 + .08 * k, -.40, .12 - .16 * k), (.30, -.34, -.02 - .12 * k)), .022), .015)
    return v.mesh()


def gate(vox=.03):
    """The stone ring of cogs and studs with the red eye shut in it (gate_eye)."""
    v = Clay((-2.3, 2.3), (-.6, .4), (-2.3, 2.3), vox)
    v.add(v.rody(0, 0, 1.92, -.25, .28, .06))
    for k in range(16):
        a = 2 * math.pi * (k + .5) / 16
        c, s = math.cos(a), math.sin(a)
        L = 2.14 if k % 4 else 2.2
        v.add(v.meet(v.plate([(1.7 * c - .17 * s, 1.7 * s + .17 * c), (L * c - .11 * s, L * s + .11 * c), (L * c + .11 * s, L * s - .11 * c), (1.7 * c + .17 * s, 1.7 * s - .17 * c)], .22, .04), v.F * 0 + 9), .0)
    t = np.linspace(0, 2 * math.pi, 50)
    for R, r in ((1.66, .10), (1.24, .13)):
        v.add(v.worm(np.c_[R * np.cos(t), 0 * t - .24, R * np.sin(t)], r), .04)
    for k in range(8):
        a = 2 * math.pi * k / 8
        v.add(v.egg((1.45 * math.cos(a), -.27, 1.45 * math.sin(a)), (.115, .13, .115)), .02)
    v.cut(v.rody(0, 0, 1.18, -2, -.02), .04)
    return v.mesh()


def gate_eye(vox=.03):
    v = Clay((-1.25, 1.25), (-.55, .12), (-1.25, 1.25), vox)
    v.add(v.rody(0, 0, 1.17, -.06, .08, .02))
    v.add(v.egg((0, .10, 0), (1.10, .40, .62)), .08)
    v.add(v.worms(C3((-1.02, -.10, .0), (-.45, -.26, .42), (.45, -.26, .42), (1.02, -.10, .0)), .075), .05)
    v.add(v.worms(C3((-1.02, -.10, .0), (-.45, -.26, -.42), (.45, -.26, -.42), (1.02, -.10, .0)), .075), .05)
    v.cut(v.egg((0, -.36, 0), (.075, .16, .33)), .03)                                                       # it is looking
    for k in range(14):
        a = 2 * math.pi * k / 14
        v.cut(v.worm([(.42 * math.cos(a), -.30, .28 * math.sin(a)), (.85 * math.cos(a), -.22, .36 * math.sin(a))], .018), .01)
    return v.mesh()


def padded(w=4.0, h=3.0, vox=.030):
    """A panel of hide stitched over stuffing, pulled down by a button in the middle, in an iron frame (padded_frame)."""
    v = Clay((-w / 2, w / 2), (-.75, .25), (-h / 2, h / 2), vox)
    x, z = v.x[:, None] / (w / 2), v.z[None] / (h / 2)
    e = np.clip(1 - np.maximum(np.abs(x), np.abs(z)), 0, 1)
    seam = np.minimum(np.abs(x - z), np.abs(x + z))
    H = .10 + .48 * np.sqrt(np.clip(e * 1.7, 0, 1)) * (1 - .55 * np.exp(-(seam / .085) ** 2)) * (1 - .45 * np.exp(-((x * x + z * z) / .03)))
    wr = np.sin(28 * np.arctan2(z, x) + 6 * np.hypot(x, z)) * .022 * np.exp(-((np.hypot(x, z) - .22) / .16) ** 2)              # it puckers at the button
    v.add(v.meet(np.broadcast_to((v.Y + np.float32(H + wr)[:, None, :]), v.F.shape), np.broadcast_to(.15 - v.Y, v.F.shape)))
    v.add(v.egg((0, -.34, 0), (.15, .10, .15)), .02)
    for s in (1, -1):                                                                                     # the thread
        for k in range(-7, 8):
            if abs(k) > 1:
                c = np.array([k / 8.2 * w / 2, s * k / 8.2 * h / 2])
                n = np.array([-s * h, w]) / math.hypot(w, h) * .13
                y = -(.10 + .48 * .45 * math.sqrt(min(1, (1 - abs(k) / 8.2) * 1.7))) - .02
                v.add(v.worm([(c[0] - n[0], y, c[1] - n[1]), (c[0], y - .05, c[1]), (c[0] + n[0], y, c[1] + n[1])], .028), .01)
    return v.mesh()


def padded_frame(w=4.0, h=3.0, vox=.030):
    v = Clay((-w / 2 - .5, w / 2 + .5), (-.5, .35), (-h / 2 - .5, h / 2 + .5), vox)
    v.add(v.box((-w / 2 - .32, w / 2 + .32), (-.26, .26), (-h / 2 - .32, h / 2 + .32), .08))
    v.cut(v.box((-w / 2 + .08, w / 2 - .08), (-2, 2), (-h / 2 + .08, h / 2 - .08)), .05)
    for k in range(5):
        for s in (1, -1):
            v.add(v.egg((-w / 2 + w * k / 4, -.27, s * (h / 2 + .12)), (.11, .10, .11)), .015)
            if 0 < k < 4:
                v.add(v.egg((s * (w / 2 + .12), -.27, -h / 2 + h * k / 4), (.11, .10, .11)), .015)
    return v.mesh()


def femur(long=6.4, vox=.030):
    """A thigh bone: a grip, a handle, a pump. Along x."""
    v = Clay((-long / 2 - .8, long / 2 + .8), (-1.0, 1.0), (-1.1, 1.1), vox)
    L = long / 2
    q = C3((-L, 0, -.10), (-L * .4, 0, .10), (L * .4, 0, .10), (L, 0, -.06))
    v.add(v.worm(q, .30 + .14 * np.abs(np.linspace(-1, 1, len(q))) ** 3))
    for y in (1, -1):
        v.add(v.egg((L + .15, y * .34, -.12), (.46, .36, .48)), .22)
    v.add(v.egg((-L - .10, .0, .40), (.42, .42, .40)), .16)
    v.add(v.egg((-L - .02, .0, -.42), (.36, .30, .34)), .22)
    v.cut(v.egg((L + .55, 0, -.02), (.30, .13, .5)), .10)
    v.cut(v.worm(C3((-1.2, -.36, .22), (.2, -.38, .16), (1.3, -.36, .24)), .025), .02)
    return v.mesh()


# ================================================================ dynamite
_SIX = [(0, 0)] + [(.86 * math.cos(math.radians(60 * k)), .86 * math.sin(math.radians(60 * k))) for k in range(6)]


def bundle(long=5.6, vox=.030):
    """Seven sticks along x, their paper folded in at the ends. bundle_tape, bundle_box (it listens for you), bundle_fuse, bundle_wire, bundle_lamp."""
    v, L = Clay((-long / 2 - .3, long / 2 + .3), (-1.5, 1.5), (-1.5, 1.5), vox), long / 2
    rng = np.random.default_rng(9)
    for y, z in _SIX:
        o = rng.uniform(-.14, .14)
        v.add(v.rodx(y, z, .415, -L + o, L + o, .07))
        for x in (-L + o, L + o):                                                                       # the twist of paper at each end
            s = 1 if x > 0 else -1
            v.cut(v.egg((x + s * .05, y, z), (.16, .25, .25)), .04)
            for k in range(6):
                a = math.radians(60 * k + rng.uniform(-10, 10))
                v.cut(v.worm([(x, y + .10 * math.cos(a), z + .10 * math.sin(a)), (x, y + .34 * math.cos(a), z + .34 * math.sin(a))], .028), .01)
        a = rng.uniform(0, 6.28)
        v.cut(v.worm([(-L * .9, y + .425 * math.cos(a), z + .425 * math.sin(a)), (L * .9, y + .425 * math.cos(a + .15), z + .425 * math.sin(a + .15))], .022), .015)      # the seam
    return v.mesh()


def _round_bundle(n=90, r=.415):
    """The line a tape takes round seven sticks."""
    P = np.array([(y, z) for y, z in _SIX[1:]])
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    d = np.c_[np.cos(a), np.sin(a)]
    k = np.argmax(d @ P.T, 1)
    return P[k] + d * r


def bundle_tape(at_=(-1.25, 1.35), wide=.62):
    """Black cloth tape, twice round, its end lifting."""
    out = []
    for i, x0 in enumerate(at_):
        for j, r in enumerate((.445, .475)):
            q = _round_bundle(r=r)
            x = x0 + .10 * j + .04 * np.sin(np.linspace(0, 4 * math.pi, len(q)) + i)
            w = wide / 2
            n = len(q)
            ring_ = [np.c_[x + dx, q * k] for dx, k in ((-w, 1.0), (w, 1.0), (w, .965), (-w, .965))]
            v = np.vstack(ring_).astype(np.float32)
            f = []
            for a in range(4):
                b = (a + 1) % 4
                I = np.arange(n)
                J = (I + 1) % n
                f += [np.c_[a * n + I, b * n + I, b * n + J], np.c_[a * n + I, b * n + J, a * n + J]]
            f = np.vstack(f).astype(np.int32)
            c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
            m = v[f].mean(1) - (x0, 0, 0)
            if (c[: 2 * n] * m[: 2 * n]).sum() < 0:
                f = f[:, ::-1]
            out.append((v, f.copy(), np.zeros(len(v), np.float32)))
    return join(out)


def bundle_box(vox=.026):
    """The tin that hears you walk by: strapped on in front, two holes to listen with."""
    v = Clay((-1.0, 1.0), (-2.05, -1.0), (-.85, .85), vox)
    v.add(v.box((-.82, .82), (-1.82, -1.15), (-.62, .62), .12))
    v.add(v.box((-.90, .90), (-1.46, -1.38), (-.70, .70), .03))
    for x in (.30, .60):
        for z in (.26, -.02, -.30):
            v.cut(v.rody(x, z, .075, -3, -1.70), .02)
    v.cut(v.rody(-.40, .16, .24, -3, -1.74), .03)
    for x, z in ((-.68, .48), (.68, .48), (-.68, -.48), (.68, -.48)):
        v.add(v.egg((x, -1.83, z), (.075, .05, .075)), .01)
    return v.mesh()


def bundle_lamp():
    return _ball((-.40, -1.80, .16), .19)


def bundle_wire():
    """Out of the box, round the end and into the sticks."""
    out = []
    for z, d, e in ((-.45, .0, .30), (-.30, .30, -.30)):
        out.append(tube(C3((-.80, -1.55, z), (-1.35 - d, -1.95, z - .10), (-2.45 - d * .6, -1.60, z + .30), (-3.25, -.75, z + .30 + e), (-3.05, -.25 + e, e), (-2.75, -.20 + e, e)), .055, 10))
    return join(out)


def bundle_fuse():
    P = C3((2.60, 0, 0), (3.15, 0, .10), (3.55, -.15, .55), (3.45, -.30, 1.05), (3.80, -.25, 1.45))
    return tube(P, .085 + .012 * (np.arange(len(P)) % 2), 10)


def bundle_spark():
    rng, c = np.random.default_rng(3), np.array((3.84, -.25, 1.50))
    out = [_ball(tuple(c), .12, 14)]
    for _ in range(11):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        out.append(tube([c, c + d * rng.uniform(.25, .55)], [.035, .004], 6))
    return join(out)


# ================================================================ what goes on a gun. Each stands on its own (0, 0, 0) as forge2/mounts.py says: x ahead, y left, z up
def hush(vox=.036):
    """A spray can with its bottom out, clamped over the barrel. Straight through."""
    v = Clay((-.2, 11.4), (-2.05, 2.05), (-2.05, 2.05), vox)
    prof = lambda x: np.interp(x, [0, .18, .40, .62, 8.7, 8.95, 9.15, 9.7, 10.15, 10.35, 11.1], [1.62, 1.86, 1.86, 1.70, 1.70, 1.80, 1.80, 1.40, 1.16, 1.02, 1.02]).astype(np.float32)
    v.add(v.rodx(0, 0, prof, 0, 11.1, .06))
    v.add(v.rodx(0, 0, 1.22, 10.70, 11.05, .10), .03)                                                   # the lip its nozzle sat in
    v.add(v.worm([(.7, 0, -1.70), (8.6, 0, -1.70)], .075), .03)                                          # its soldered seam
    for c, r in (((3.6, 1.95, .55), (1.0, .42, .75)), ((6.7, 1.2, 1.45), (.8, .52, .50)), ((5.3, -1.72, .3), (1.3, .36, .8)), ((7.9, 1.85, -.75), (.5, .34, .45))):      # it has been dropped
        v.cut(v.egg(c, r), .20)
    v.cut(v.rodx(0, 0, .78, -1, 12), .05)
    v.cut(v.rodx(0, 0, 1.05, -1, .45), .05)
    return v.mesh()


def hush_clamp(vox=.034):
    """A hose clamp and its screw."""
    v = Clay((.75, 2.0), (-2.2, 2.5), (-2.2, 2.2), vox)
    v.add(v.rodx(0, 0, 1.86, .95, 1.80, .05)).cut(v.rodx(0, 0, 1.68, 0, 3), .01)
    v.add(v.box((1.0, 1.75), (1.55, 2.10), (-.42, .42), .08), .06)
    v.add(v.capsule((1.38, 1.95, -.75), (1.38, 1.95, .85), .17), .03).add(v.capsule((1.38, 1.95, .85), (1.38, 1.95, 1.05), .27), .02)
    v.cut(v.box((1.0, 1.8), (1.89, 2.01), (1.18, 2), 0), .01)
    for k in range(12):
        a = math.radians(100 + 22 * k)
        v.cut(v.worm([(1.15, 1.90 * math.cos(a), 1.90 * math.sin(a)), (1.60, 1.90 * math.cos(a), 1.90 * math.sin(a))], .055), .01)
    return v.mesh()


def beast(vox=.036):
    """Half of the Beast's goggles is for you: the right barrel is open from end to end (scope= in ATTACH), the left one is its own eye, and it looks at you too (beast_eye)."""
    zc, v = 2.15, Clay((-3.6, 3.9), (-1.5, 4.4), (-.1, 4.1), vox)
    prof = lambda x: np.interp(x, [-3.4, -2.6, -2.3, -1.0, -.6, 1.6, 2.2, 3.6], [1.46, 1.46, 1.12, 1.12, 1.02, 1.02, 1.36, 1.44]).astype(np.float32)
    for y in (0, 2.95):
        v.add(v.rodx(y, zc, prof, -3.4, 3.6, .10))
        v.add(v.rodx(y, zc, 1.58, 3.18, 3.62, .07), .02)
        for k in range(14):
            a = 2 * math.pi * k / 14
            v.cut(v.capsule((-2.15, y + 1.17 * math.sin(a), zc + 1.17 * math.cos(a)), (-1.10, y + 1.17 * math.sin(a), zc + 1.17 * math.cos(a)), .085), .02)
    v.add(v.box((-1.7, 2.3), (.7, 2.3), (zc - .42, zc + .30), .16), .22)                                 # the nose of them
    v.add(v.box((-1.4, 1.5), (-.62, .62), (0, 1.35), .12), .16)                                         # one foot
    v.add(v.box((-1.8, 1.9), (-.80, .80), (0, .42), .08), .06)
    for x in (-1.1, 1.2):
        v.add(v.rody(x, .72, .17, -.80, .80, .04), .01)
    for y, s in ((3.95, 1), (-1.02, -1)):                                                               # ears for the strap
        v.add(v.box((-.55, .55), (y - .12, y + .12), (zc - .52, zc + .52), .06), .10)
        v.cut(v.box((-.22, .22), (y - 1, y + 1) if s < 0 else (y - .05, y + 1), (zc - .34, zc + .34), .05), .02) if s > 0 else None
    inner = lambda x: np.interp(x, [-4, -3.2, -2.2, -.6, 1.6, 2.4, 4], [1.24, 1.18, .90, .82, .82, 1.14, 1.20]).astype(np.float32)
    v.cut(v.rodx(0, zc, inner, -9, 9), .03)
    v.cut(v.rodx(2.95, zc, 1.16, 3.05, 9), .03).cut(v.rodx(2.95, zc, 1.20, -9, -2.95), .03)
    return v.mesh()


def beast_eye():
    """A red lens at both ends of the left barrel, bulging."""
    out = []
    for x, s in ((3.02, 1), (-2.92, -1)):
        t = np.linspace(0, math.pi / 2, 14)
        out.append(turned([(x - s * .06, 0), (x - s * .06, 1.13)] + [(x + s * .42 * math.sin(a), 1.13 * math.cos(a)) for a in t[:-1]] + [(x + s * .42, 0)], at=(0, 2.95, 2.15), n=48))
    return join(out)


def beast_slit(vox=.030):
    """A slit down each: it is an animal's."""
    v = Clay((-3.6, 3.7), (2.4, 3.5), (1.0, 3.3), vox)
    for x in (3.42, -3.32):
        v.add(v.egg((x, 2.95, 2.15), (.075, .17, .74)))
    return v.mesh()


_side = lambda p, to=(0, 0, 0), scale=1.0: at(p, to, (0, 0, 90), scale=scale)                           # a thing that faced -y looks ahead, +x
_CD = (0, 2.55, .25)


def candle_skull():
    return _side(skull(4.0, vox=.030), _CD, .92)


def candle_wax(vox=.030):
    """The stub on his crown, and what ran off it: down his forehead, into one eye, off his jaw's hinge."""
    v = Clay((-1.75, 1.5), (-1.75, 1.75), (-1.5, 2.9), vox)
    w = lambda P, r: v.worm(np.asarray(P, float), r)
    dome = lambda a, h, k=1.03: (k * 1.28 * math.cos(h) * math.cos(a) - .30, -k * 1.02 * math.cos(h) * math.sin(a), .38 + k * 1.0 * math.sin(h))      # on his crown; a = 0 is his face
    v.add(v.rodz(-.25, 0, .52, 1.10, 2.25, .10) if hasattr(v, 'rodz') else v.meet(np.broadcast_to(np.float32(.50) - np.hypot(v.X + .25, v.Y), v.F.shape), np.minimum(v.Z - 1.05, 2.25 - v.Z), .10))
    v.add(v.meet(v.egg((-.30, 0, .38), (1.35, 1.09, 1.08)), v.Z - 1.02, .10), .14)                       # it pooled on him, and lies on him
    v.cut(v.egg((-.25, 0, 2.38), (.36, .36, .24)), .06)                                                 # hollow where it burnt down
    v.cut(v.egg((.22, .10, 2.30), (.20, .16, .22)), .06)                                                # and over one side
    rng = np.random.default_rng(12)
    for a, end, r in ((.30, .02, .15), (-.42, .42, .12), (.95, -.18, .16), (-1.15, -.30, .15), (1.75, .10, .13), (-1.9, -.10, .15), (2.6, .28, .13), (-2.7, .0, .12), (0.0, .55, .11), (-.75, .16, .10), (1.35, .45, .10), (3.1, .35, .12)):
        H = np.linspace(1.42, end, 9)
        P = [dome(a + .06 * math.sin(5 * h + a), h) for h in H]
        v.add(w(P, np.interp(np.linspace(0, 1, 9), [0, .6, 1], [r * .9, r * .62, r * 1.15])), .07)
        v.add(v.egg(P[-1], (r * 1.15, r * 1.15, r * 1.5)), .05)
    for y, z0, z1, x in ((.13, 2.2, 1.45, .16), (-.36, 2.1, 1.5, -.02), (.42, 2.15, 1.35, -.42), (-.12, 2.2, 1.6, -.74)):
        v.add(w([(x, y, z0), (x + .03, y * 1.05, (z0 + z1) / 2), (x, y * 1.05, z1)], [.09, .07, .11]), .05)
    return at(v.mesh(), _CD, scale=.92)


def candle_flame(vox=.022):
    v = Clay((-.35, .35), (-.35, .35), (-.4, 1.25), vox)
    v.add(v.worm(C3((0, 0, -.12), (.01, 0, .10), (-.02, .01, .38), (.05, .0, .72), (-.03, 0, 1.12)), np.interp(np.linspace(0, 1, 29), [0, .25, .55, 1], [.12, .22, .15, .012])))
    return at(v.mesh(), (_CD[0] - .23, _CD[1], _CD[2] + 2.22), scale=.92)


def candle_wick():
    return at(tube([(0, 0, -.35), (.02, .01, 0), (.06, 0, .16)], [.05, .05, .035], 8), (_CD[0] - .23, _CD[1], _CD[2] + 2.17))


def candle_iron(vox=.034):
    """The bracket: a plate on the gun's side, an arm, a dish under him with three claws."""
    v = Clay((-1.75, 1.75), (-.05, 4.2), (-2.35, 1.1), vox)
    v.add(v.box((-.85, .85), (0, .26), (-1.9, .8), .07))
    for z in (-1.55, .45):
        v.add(v.egg((0, .28, z), (.24, .13, .24)), .02).cut(v.box((-.3, .3), (.33, 1), (z - .04, z + .04)), .01)
    v.add(v.worm(C3((0, .15, -.6), (0, .75, -1.35), (0, 1.55, -1.95), (.0, 2.5, -1.92)), np.linspace(.27, .21, 22)), .16)
    disc = v.meet(np.broadcast_to(np.float32(1.02) - np.hypot(v.X + .05, v.Y - 2.5), v.F.shape), np.minimum(v.Z + 1.95, -1.70 - v.Z), .06)
    v.add(disc, .10)
    v.cut(v.egg((-.05, 2.5, -1.45), (.86, .86, .32)), .04)
    for a in (150, 210, 30, -30):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        v.add(v.worm(C3((.9 * c, 2.5 + .9 * s, -1.80), (1.25 * c, 2.5 + 1.12 * s, -1.55), (1.22 * c, 2.5 + 1.08 * s, -1.10), (.98 * c, 2.5 + .92 * s, -.88)), np.linspace(.13, .045, 22)), .05)
    return v.mesh()


_ahead = lambda p, to, scale=1.0: at(p, to, (0, 90, 0), scale=scale)                                    # a thing that stood up points ahead


def tesla():
    return _ahead(coil(), (1.0, 0, -2.45), 1.30)


def tesla_wire():
    return _ahead(coil_wire(), (1.0, 0, -2.45), 1.30)


def tesla_iron(vox=.036):
    """A cradle of black iron: a saddle under the barrel, two bands round the clay, a knife switch behind."""
    v = Clay((-3.2, 2.4), (-1.75, 1.75), (-4.3, .05), vox)
    v.add(v.box((-2.7, 1.6), (-.72, .72), (-.42, 0), .08))
    for x, r in ((-1.75, 1.56), (1.35, .72)):
        v.add(v.rodx(0, -2.45, r, x - .24, x + .24, .05), .02)
        v.add(v.box((x - .24, x + .24), (-.45, .45), (-2.45, -.2), .05), .10)
    v.cut(v.rodx(0, -2.45, 1.30, -2.4, -.9), .02).cut(v.rodx(0, -2.45, .46, -9, 9), .02)
    for x in (-2.35, 1.25):
        for s in (1, -1):
            v.add(v.egg((x, s * .73, -.21), (.15, .08, .15)), .01)
    v.add(v.box((-2.75, -2.25), (-.95, .95), (-3.3, -1.6), .10), .05)                                    # its back plate
    for s in (1, -1):
        v.add(v.worm([(-2.75, s * .5, -2.9), (-3.0, s * .5, -2.9)], .16), .03)
    return v.mesh()


def tesla_arc():
    """What it is doing between its horns."""
    rng = np.random.default_rng(6)
    a, b = np.array((1.0 + 3.38 * 1.3, .42 * 1.3, -2.45)), np.array((1.0 + 3.38 * 1.3, -.42 * 1.3, -2.45))
    out = []
    for k, (lift, r) in enumerate(((.55, .045), (.25, .032))):
        t = np.linspace(0, 1, 13)
        P = a + (b - a) * t[:, None] + np.c_[lift * np.sin(math.pi * t), 0 * t, .10 * (1 - 2 * k) * np.sin(math.pi * t)] + rng.normal(size=(13, 3)) * .075 * np.sin(math.pi * t)[:, None]
        out.append(tube(P, r, 8))
        for i in (4, 8):
            q = P[i] + np.cumsum(np.r_[[(0, 0, 0)], rng.normal(size=(3, 3)) * .11 + (.10, 0, .05 * (1 - 2 * k))], 0)
            out.append(tube(q, np.linspace(r * .7, .006, 4), 6))
    return join(out)


def fork(vox=.040):
    """The pitchfork's head: a crossbar bent back at its corners, four long tines. Under the barrel, points ahead."""
    v = Clay((-3.4, 16.2), (-3.4, 3.4), (-2.6, -.35), vox)
    z = -1.35
    v.add(v.worm(C3((2.2, -2.85, z), (1.55, -2.35, z), (1.35, -1.0, z), (1.30, 0, z), (1.35, 1.0, z), (1.55, 2.35, z), (2.2, 2.85, z)), .30))
    for y, L in ((2.88, 14.6), (.97, 15.6), (-.97, 14.9), (-2.88, 15.4)):
        x0 = 2.1 if abs(y) > 2 else 1.4
        P = C3((x0, y, z), (5.0, y * 1.03, z - .32), (10.0, y * 1.04, z - .30), (L, y * 1.0, z + .22))
        v.add(v.worm(P, np.interp(np.linspace(0, 1, len(P)), [0, .75, 1], [.29, .21, .012])), .10)
    v.add(v.rodx(0, z, lambda x: np.interp(x, [-3.2, -.6, .6, 1.3], [.60, .60, .48, .36]).astype(np.float32), -3.2, 1.4, .05), .14)     # the socket
    v.cut(v.rodx(0, z, .44, -9, -.2), .02)
    for x in (-2.4, -1.0):
        v.add(v.egg((x, .60, z), (.15, .10, .15)), .01).add(v.egg((x, -.60, z), (.15, .10, .15)), .01)
    return v.mesh()


def fork_shaft(vox=.034):
    """What is left of its handle, snapped off."""
    v = Clay((-9.0, 0), (-.8, .8), (-2.2, -.05), vox)
    v.add(v.rodx(0, -1.35, lambda x: np.interp(x, [-8.6, -3.4, -3.2, 0], [.62, .60, .43, .43]).astype(np.float32), -8.2, -.3, .03))
    rng = np.random.default_rng(2)
    for _ in range(9):
        y, z = rng.uniform(-.42, .42, 2)
        v.add(v.worm([(-7.9, y, -1.35 + z), (-8.2 - rng.uniform(.1, .6), y * 1.05, -1.35 + z * 1.05)], [.17, .02]), .02)
    v.add(v.box((-6.6, -4.4), (-.40, .40), (-1.0, 0), .10), .10)                                         # a block let into it, that sits on the gun
    return v.mesh()


def fork_rope():
    """Lashed on."""
    out = []
    for x0 in (-6.35, -5.05):
        t = np.linspace(0, 2 * math.pi * 3, 170)
        out.append(tube(np.c_[x0 + .30 * t / (2 * math.pi), .74 * np.cos(t), -.92 + 1.12 * np.sin(t)], .150 + .020 * np.sin(np.arange(170) * 2.1), 10))
    out.append(tube(C3((-6.35, .74, -.92), (-6.7, 1.0, -1.7), (-6.55, .95, -2.35)), .11, 8))
    return join(out)


def drum(vox=.040):
    """The Tommy's drum, twice as deep, let on under the magazine: ribs round its rim, the four-armed plate on its face, a key to wind it. A slot at the back shows what is left (drum_rounds)."""
    zc, r, v = -3.1, 4.0, Clay((-2.4, 3.0), (-4.35, 4.35), (-7.45, 1.35), vox)
    v.add(v.rodx(0, zc, r, -1.75, 1.75, .28))
    for x in (-1.15, 0, 1.15):
        v.cut(np.broadcast_to(np.minimum(np.hypot(v.Y, v.Z - zc) - (r - .10), .20 - np.abs(v.X - x)), v.F.shape), .04)
    v.add(v.rodx(0, zc, 3.45, -1.95, 1.95, .10), .05)
    for s in (1, -1):                                                                                   # pressed into both faces
        for k in range(4):
            a = math.pi / 2 * k + math.pi / 4
            c, d = math.cos(a), math.sin(a)
            v.cut(v.worm([(s * 2.02, 1.45 * c, zc + 1.45 * d), (s * 2.02, 2.75 * c, zc + 2.75 * d)], [.34, .52]), .06)
        t = np.linspace(0, 2 * math.pi, 50)
        v.cut(v.worm(np.c_[0 * t + s * 1.97, .92 * np.cos(t), zc + .92 * np.sin(t)], .085), .02)
    v.add(v.box((-1.35, 1.35), (-1.12, 1.12), (.2, 1.2), .10), .20)                                      # the collar round the old magazine
    v.cut(v.box((-.98, .98), (-.80, .80), (.55, 3), .04), .03)
    v.add(v.rodx(0, zc, .42, 1.7, 2.45, .05), .08)                                                      # the key
    v.add(v.box((2.25, 2.62), (-1.10, 1.10), (zc - .27, zc + .27), .10), .05)
    for s in (1, -1):
        v.cut(v.rodx(s * .72, zc, .13, 0, 9), .02)
    ang = np.arctan2(v.Z - zc, v.Y)                                                                     # the slot, an arc of it
    d = np.minimum(.30 - np.abs(np.hypot(v.Y, v.Z - zc) - 3.02), 3.0 * (math.radians(62) - np.abs(ang - math.pi / 2)))
    v.cut(v.meet(np.broadcast_to(d, v.F.shape), np.broadcast_to(-1.35 - v.X, v.F.shape)), .04)
    return v.mesh()


def drum_rounds():
    """Brass, base out, all the way round the slot."""
    out = []
    for k in range(9):
        a = math.radians(38 + 13 * k)
        out.append(turned([(-1.62, 0), (-1.62, .09), (-1.68, .10), (-1.68, .25), (-1.60, .275), (-1.50, .275), (-1.47, .22), (-1.2, .22), (-1.2, 0)], at=(0, 3.02 * math.cos(a), -3.1 + 3.02 * math.sin(a)), n=22))
    return join(out)


def doll(vox=.030):
    """Somebody. Sewn out of sacking, stuffed too full, hung by the neck."""
    v = Clay((-1.45, 1.45), (-1.0, .85), (-5.6, -.9), vox)
    w = v.worms
    v.add(v.egg((0, 0, -1.85), (.78, .62, .74)))
    v.add(v.egg((0, .0, -3.35), (.86, .60, .92)), .14).add(v.egg((0, -.12, -3.70), (.80, .62, .60)), .10)
    v.add(v.worm([(0, 0, -2.4), (0, 0, -2.8)], .36), .10)
    v.add(w(C3((.55, 0, -2.85), (1.0, -.05, -3.05), (1.18, -.16, -3.65)), [.30] * 8 + [.27] * 7), .10)                       # arms
    v.add(v.eggs((1.18, -.18, -3.80), (.27, .24, .27)), .06)
    v.add(w(C3((.36, -.05, -4.05), (.46, -.12, -4.65), (.52, -.10, -5.15)), .34), .10)
    v.add(v.eggs((.56, -.24, -5.25), (.32, .42, .24)), .08)
    v.cut(v.worm(C3((-.40, -.60, -2.12), (-.15, -.72, -2.06), (.18, -.70, -2.16), (.42, -.58, -2.06)), .045), .03)          # mouth
    v.cut(v.worm([(0, -.80, -2.75), (.03, -.82, -3.4), (-.02, -.84, -4.1)], .045), .04)                                     # where it was closed up
    for P in (((.84, 0, -1.55), (.84, 0, -2.2)), ((.92, 0, -3.0), (.92, .0, -3.8))):
        v.cut(w(P, .03), .02)
    v.cut(v.eggs((.30, -.66, -1.72), (.17, .14, .16)), .05)                                                                 # sockets
    v.cut(v.worm(C3((.55, -.45, -1.35), (.38, -.62, -1.48)), .03), .02)
    return v.mesh()


def doll_eyes():
    return join([_ball((s * .30, -.56, -1.72), .15 if s > 0 else .13) for s in (1, -1)])


def doll_thread(vox=0):
    """Black stitches: its mouth, its belly, its seams; one eye that is only a cross."""
    out = []
    st = lambda a, b, r=.026: out.append(tube(np.array([a, (np.array(a) + b) / 2 + (0, -.045, 0), b]), r, 7))
    for x, z in ((-.30, -2.09), (-.14, -2.06), (.03, -2.10), (.20, -2.15), (.34, -2.10)):
        y = -.62 * math.sqrt(max(.05, 1 - (x / .78) ** 2 - ((z + 1.85) / .74) ** 2)) - .02
        st((x - .03, y - .01, z + .13), (x + .03, y + .02, z - .13))
    for k in range(7):
        z = -2.88 - .19 * k
        y = -.60 * math.sqrt(max(.1, 1 - ((z + 3.45) / 1.0) ** 2)) - .10 - (.06 if z < -3.3 else 0)
        st((-.17, y + .03, z + .05), (.17, y + .03, z - .04))
    for s in (1, -1):
        for k in range(4):
            z = -3.05 - .22 * k
            st((s * .82, -.14, z), (s * .84, .14, z - .03))
    out.append(tube(C3((.46, -.60, -1.30), (.50, -.70, -1.45), (.34, -.78, -1.62)), .022, 7))
    return join(out)


def doll_hair():
    """Lank."""
    rng, out = np.random.default_rng(8), []
    for k in range(22):
        a = rng.uniform(.75, 2 * math.pi - .75)
        c, s = math.sin(a), -math.cos(a)
        L = rng.uniform(.9, 1.7)
        P = C3((.12 * c, .10 * s, -1.10), (.62 * c, .52 * s, -1.32), (.84 * c, .70 * s, -1.85), ((.86 + rng.uniform(-.05, .12)) * c, (.74 + rng.uniform(-.05, .12)) * s, -1.85 - L * .6), (.80 * c + rng.uniform(-.1, .1), .72 * s, -1.85 - L))
        out.append(tube(P, np.linspace(.055, .018, len(P)), 7))
    return join(out)


_PINS = (((.30, -.52, -3.05), (.55, -1.75, -2.55)), ((-.28, -.50, -3.55), (-1.05, -1.75, -3.35)), ((.10, -.45, -4.00), (.35, -1.65, -4.35)), ((-.95, -.15, -3.3), (-1.75, -.95, -2.85)))


def doll_pins():
    return join([tube([a, b], [.030, .042], 9) for a, b in _PINS])


def doll_heads():
    return join([_ball(b, .125, 14) for _, b in _PINS] + [_ball((s * .31, -.665, -1.73), .062, 12) for s in (1, -1)])          # and his pupils


def doll_noose():
    """The rope he hangs by, seven turns and a loop round his neck; its top is where it is tied on."""
    out = []
    for k in range(3):
        s = np.linspace(0, 1, 60)
        a = s * 12 + 2 * math.pi * k / 3
        out.append(tube(np.c_[.05 * np.cos(a), .48 + .05 * np.sin(a), -.10 - 1.15 * s], .055, 8))
    t = np.linspace(0, 2 * math.pi * 6, 200)
    out.append(tube(np.c_[.15 * np.cos(t), .48 + .15 * np.sin(t), -1.15 - .78 * t / t[-1]], .070, 9))
    t = np.linspace(0, 2 * math.pi, 50, endpoint=False)
    for d in (0, .13):
        out.append(tube(np.c_[.46 * np.sin(t), .44 * np.cos(t), -2.55 - d + .30 * np.clip(np.cos(t), 0, 1)], .085, 9, close=True))
    out.append(tube(C3((.05, .48, -.30), (.05, .40, -.05), (0, .10, .0), (0, -.10, -.06), (0, .05, -.22), (0, .40, -.30)), .065, 8))
    return join(out)


_hang = lambda f: (lambda: at(f(), turn=(0, 0, 90), scale=.86))                                          # he looks ahead with you
ATTACH = dict(
    hush=dict(tag='Spray Can Hush', place='muzzle', size=2, does=dict(quiet=.75, long=11.0, spread=.9), parts=[('can', hush, 'spray_tin', 0), ('clamp', hush_clamp, 'crypt_iron', 0)]),
    beast=dict(tag='Beast Eyes', place='top', size=2, alive='pulse', does=dict(sight=(-3.4, 0, 2.15)), scope=dict(at=(-3.05, 0, 2.15), half=1.12, power=3, colour=(170, 12, 8)), parts=[('body', beast, 'crypt_iron', 0), ('eye', beast_eye, 'beast_red', 0), ('slit', beast_slit, 'wrap', 0)]),
    candle=dict(tag='Skull Candle', place='side', size=1, alive='pulse', does=dict(light=1), parts=[('skull', candle_skull, 'grave_bone', 0), ('wax', candle_wax, 'candle_red', 0), ('wick', candle_wick, 'wrap', 0), ('flame', candle_flame, 'taper_flame', 0), ('iron', candle_iron, 'crypt_iron', 0)]),
    tesla=dict(tag='Lightning Coil', place='under', size=3, alive='crawl', does=dict(fires='TeslaProjectile', ammo='TeslaCharge', use=1, wait=8), parts=[('clay', tesla, 'oxblood_glaze', 0), ('wire', tesla_wire, 'copper', 0), ('iron', tesla_iron, 'crypt_iron', 0), ('arc', tesla_arc, 'arc_light', 0)]),
    fork=dict(tag='Pitchfork', place='under', size=2, does=dict(blade=60), parts=[('tines', fork, 'crypt_iron', .75), ('shaft', fork_shaft, 'fork_ash', 0), ('rope', fork_rope, 'hemp', .2)]),
    drum=dict(tag='Fat Drum', place='magazine', size=2, does=dict(more=50), parts=[('body', drum, 'crypt_iron', 0), ('rounds', drum_rounds, 'brass', 0)]),
    doll=dict(tag='The Doll', place='charm', size=1, does={}, parts=[('body', _hang(doll), 'doll_sack', .15), ('eyes', _hang(doll_eyes), 'grave_bone', 0), ('thread', _hang(doll_thread), 'wrap', 0), ('hair', _hang(doll_hair), 'wrap', 0), ('pins', _hang(doll_pins), 'steel', 0), ('heads', _hang(doll_heads), 'blood_gem', 0), ('noose', _hang(doll_noose), 'hemp', 0)]))


# name: (its solid, its material on the sheet, blood on it 0..1)
SHEET = dict(skull=((lambda: skull(9.0)), 'grave_bone', .35), ram=(ram, 'grave_bone', 0), devil=((lambda: devil()), 'crypt_bronze', 0), maw=(maw, 'crypt_iron', .25), trophy=(trophy, 'crypt_iron', .3), wing=(wing, 'grave_marble', 0),
             seal_eye=((lambda: seal('eye')), 'crypt_iron', 0), seal_moon=((lambda: seal('moon')), 'crypt_iron', 0), seal_skull=((lambda: seal('skull')), 'crypt_iron', 0), seal_flame=((lambda: seal('flame', 12)), 'crypt_iron', 0), seal_dagger=((lambda: seal('dagger')), 'crypt_iron', 0), seal_spider=((lambda: seal('spider', 12)), 'crypt_iron', 0), gate=(gate, 'grave_marble', 0), padded=(padded, 'hide', .1),
             coil=(coil, 'oxblood_glaze', 0), saw=(saw, 'crypt_iron', .8), rings=(rings, 'crypt_iron', 0), rope=(rope, 'hemp', .15), femur=(femur, 'grave_bone', .3), bundle=(bundle, 'tnt_paper', 0))
WITH = dict(bundle=[('bundle_tape', bundle_tape, 'wrap'), ('bundle_box', bundle_box, 'crypt_iron'), ('bundle_lamp', bundle_lamp, 'beast_red'), ('bundle_wire', bundle_wire, 'copper'), ('bundle_fuse', bundle_fuse, 'hemp'), ('bundle_spark', bundle_spark, 'taper_flame')], devil=[('devil_gems', devil_gems, 'blood_gem'), ('knocker', knocker, 'crypt_iron')], gate=[('gate_eye', gate_eye, 'gore')], coil=[('coil_wire', coil_wire, 'copper')], padded=[('padded_frame', padded_frame, 'crypt_iron')])
