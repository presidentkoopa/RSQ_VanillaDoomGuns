"""What Heretic Voidwalker writes, carves and wears. Drawn new; docs/mods/voidwalker/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r, turn=0.0):
    c, t = np.asarray(c, float), math.radians(turn)
    return lambda x, y: c + r * np.array([x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)])


# ---- its letters: the bracer and the rune shield are written in them
RUNES = dict(A='.3,0 .3,1|.3,1 .7,.75|.3,.7 .7,.45', B='.2,0 .2,1 .7,.76 .2,.5 .7,.25 .2,0', C='.7,.9 .25,.5 .7,.1', D='.1,0 .1,1 .8,0 .8,1 .1,0', E='.1,0 .1,1 .45,.72 .8,1 .8,0', F='.2,0 .2,1|.2,.5 .75,.75|.2,.75 .75,1', G='.1,0 .8,1|.1,1 .8,0',
             H='.15,0 .15,1|.75,0 .75,1|.15,.65 .75,.4', I='.45,0 .45,1', J='.5,1 .15,.65 .5,.35|.45,.65 .8,.35 .45,0', K='.7,.9 .25,.5 .7,.1', L='.3,0 .3,1 .75,.7', M='.1,0 .1,1 .8,.6|.8,0 .8,1 .1,.6', N='.45,0 .45,1|.15,.65 .75,.35', O='.15,0 .45,.35 .8,.7 .45,1 .1,.7 .45,.35 .75,0',
             P='.2,0 .2,1|.2,1 .47,.76 .75,1|.2,0 .47,.24 .75,0', Q='.7,.9 .25,.5 .7,.1|.5,.5 .8,.5', R='.2,0 .2,1 .7,.75 .2,.5 .75,0', S='.7,1 .25,.7 .7,.38 .25,0', T='.45,0 .45,1|.1,.7 .45,1 .8,.7', U='.15,0 .15,1 .75,.7 .75,0', V='.2,0 .2,1|.2,1 .7,.8 .2,.55', W='.2,0 .2,1 .7,.72 .2,.45', X='.45,0 .45,1|.1,1 .45,.6 .8,1',
             Y='.45,0 .45,.5|.1,1 .45,.5 .8,1', Z='.2,.05 .45,0 .45,1 .75,.95')


def _rune(b, m, ch, u, w):
    for s in RUNES[ch].split('|'):
        P = [u(*(float(v) for v in p.split(','))) for p in s.split(' ')]
        for p, q in zip(P, P[1:]):
            _line(b, m, [p, q], w)


def runes(b, text, at, tall, into='inlay', w=.13, middle=True):
    """Words along a line. They can be read."""
    m, x = _new(b), 0.0
    n = sum(.95 if c in RUNES else .55 for c in text.upper())
    o = np.asarray(at, float) - ((n * tall * .5 if middle else 0), tall / 2)
    for ch in text.upper():
        if ch in RUNES:
            _rune(b, m, ch, lambda p, q, x=x: o + (tall * (x + p * .85), tall * q), tall * w)
            x += .95
        else:
            _dot(b, m, o + (tall * (x + .25), tall * .5), tall * .09)
            x += .55
    return lay(b, m, into, mat=False)


def rune_ring(b, c, r, text, into='inlay', tall=.20):
    """Words round a ring, feet to the middle, between two lines."""
    m = _new(b)
    _dot(b, m, c, r, line=r * .025), _dot(b, m, c, r * (1 - tall * 1.35), line=r * .025)
    n = len(text)
    for k, ch in enumerate(text.upper()):
        a = math.pi / 2 - 2 * math.pi * k / n
        q, d = np.array([math.cos(a), math.sin(a)]), np.array([math.sin(a), -math.cos(a)])
        u = lambda x, y: np.asarray(c, float) + q * r * (1 - tall * 1.17 + y * tall) + d * r * tall * .8 * (x - .45)
        if ch in RUNES:
            _rune(b, m, ch, u, r * tall * .13)
        else:
            _dot(b, m, u(.45, .5), r * .02)
    return lay(b, m, into, mat=False)


def braid_ring(b, c, r, wide=.16, n=12, into='raised'):
    """Two cords plaited into a ring, over and under."""
    m = _new(b)
    for k in range(2 * n):                                     # piece by piece, so each crossing has one on top
        a = np.linspace(math.pi * k / n - .02, math.pi * (k + 1) / n + .02, 14) + math.pi / (2 * n)
        for s in ((1, -1) if k % 2 else (-1, 1)):
            P = np.c_[c[0] + (r + s * wide * r * .5 * np.sin(n * a)) * np.cos(a), c[1] + (r + s * wide * r * .5 * np.sin(n * a)) * np.sin(a)]
            _line(b, m, P[1:-1], r * wide * .62, on=0), _line(b, m, P, r * wide * .36)
    for q in (r * (1 + wide * .95), r * (1 - wide * .95)):
        _dot(b, m, c, q, line=r * .035)
    return lay(b, m, into, mat=False)


def braid(b, xr, z, tall, into='raised'):
    """The same cords along a band."""
    n = max(2, int(round((xr[1] - xr[0]) / (tall * .95))))
    s, m = (xr[1] - xr[0]) / n, _new(b)
    for k in range(n):
        x = np.linspace(-.02, 1.02, 16)
        for q in ((1, -1) if k % 2 else (-1, 1)):
            P = np.c_[xr[0] + (k + x) * s, z + tall / 2 + q * tall * .33 * np.cos(math.pi * (x + k))]
            _line(b, m, P[2:-2], tall * .40, on=0), _line(b, m, P, tall * .22)
    for y in (z, z + tall):
        _line(b, m, [(xr[0], y), (xr[1], y)], tall * .08)
    return lay(b, m, into, box(xr, (z - tall * .1, z + tall * 1.1)) if into == 'raised' else None, mat=False)


def star(b, c, r, into='raised'):
    """The Chaos Device: a red star of eight points, long and short, in a stone ring with eight wedges."""
    m, u = _new(b), _in(c, r)
    _dot(b, m, c, r), _dot(b, m, c, r * .84, 0)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        P = lambda q, d: u(q * math.cos(a + d), q * math.sin(a + d))
        _poly(b, m, [P(.86, -.20), P(.86, .20), P(.60, 0)])
    lay(b, m, into, mat=False)
    s = _new(b)
    for k in range(8):
        a, L, w = math.pi * k / 4, (.80 if k % 2 == 0 else .52), (.085 if k % 2 == 0 else .10)
        P = lambda x, y: u(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
        _poly(b, s, [P(0, -w), P(L * .80, -w * .8), P(L * .80, -w * 1.7), P(L, 0), P(L * .80, w * 1.7), P(L * .80, w * .8), P(0, w)])
    b.put('inlay', s.astype(np.float32) / 255)


def shadow_face(b, c, r, into='raised'):
    """A mask of stripes: brows that dive, cheeks in three folds, a wide shut mouth full of teeth."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(0, -.86), u(-.52, -.74), u(-.88, -.32), u(-.96, .16), u(-.72, .62), u(-.30, .84), u(.30, .84), u(.72, .62), u(.96, .16), u(.88, -.32), u(.52, -.74)))
    for s in (1, -1):
        _poly(b, m, [u(s * .16, .20), u(s * .70, .42), u(s * .62, .16), u(s * .34, .08)], 0)
        for k in range(3):
            _line(b, m, S(u(s * .06, .46 + .10 * k), u(s * .36, .50 + .11 * k), u(s * .74, .62 + .05 * k)), r * .035, r * .012, on=0)
            _line(b, m, S(u(s * (.24 + .13 * k), -.02 - .02 * k), u(s * (.40 + .15 * k), -.20), u(s * (.42 + .15 * k), -.46)), r * .035, r * .014, on=0)
        _line(b, m, S(u(s * .05, .30), u(s * .10, .05), u(s * .20, -.10)), r * .03, on=0)
    _poly(b, m, C(u(0, -.24), u(-.34, -.22), u(-.60, -.10), u(-.50, -.44), u(-.24, -.56), u(0, -.58), u(.24, -.56), u(.50, -.44), u(.60, -.10), u(.34, -.22)), 0)
    for k in range(-4, 5):
        x = k * .105
        _poly(b, m, C(u(x - .042, -.27 - abs(k) * .0), u(x + .042, -.27), u(x + .042, -.38), u(x - .042, -.38)))
        _poly(b, m, C(u(x - .042, -.41), u(x + .042, -.41), u(x + .038, -.52), u(x - .038, -.52)))
    lay(b, m, into)


def feathers(b, c, r, n=5, into='raised'):
    """The phoenix's fan: broad feathers each side, each with its rib."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        for k in range(n):
            a = math.radians(74 - k * 150 / n)
            d, e = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            L, w = 1.0 - .07 * k, .155
            f = lambda t, y: u(s * (.10 + d[0] * t * L + e[0] * y), -.25 + d[1] * t * L * 1.05 + e[1] * y)
            _poly(b, m, [f(.10, -.03), f(.55, -w * .80), f(.90, -w), f(1.0, -w * .45), f(1.02, w * .35), f(.92, w), f(.55, w * .80), f(.10, .03)])
            _line(b, m, [f(.10, -w * .28), f(.55, -w * 1.02), f(.98, -w * 1.22)], r * .030, on=0)
            _line(b, l, [f(.22, 0), f(.90, 0)], r * .022, r * .010)
    _dot(b, m, u(0, -.12), r * .26, 0), _dot(b, m, u(0, -.12), r * .22), _dot(b, m, u(0, -.12), r * .13, 0)
    _poly(b, m, C(u(-.09, -.32), u(.09, -.32), u(.06, -.75), u(0, -.98), u(-.06, -.75)))
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)
    k = _new(b)
    _dot(b, k, u(0, -.12), r * .11)
    b.put('inlay', k.astype(np.float32) / 255)


def serpent(b, P, wide, into='raised'):
    """A serpent along a line, thick in the middle, scaled, its head at the end."""
    m, l = _new(b), _new(b)
    Q = spline(np.asarray(P, float), 22)
    n, t = len(Q), np.linspace(0, 1, len(Q))
    w = wide * np.interp(t, [0, .25, .75, .93, 1], [.10, .75, 1, .72, .72])
    _line(b, m, Q, w)
    T = np.gradient(Q, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]
    for k in range(6, n - 10, 3):
        _line(b, l, [Q[k] + N[k] * w[k] * .46, Q[k] + T[k] * w[k] * .30, Q[k] - N[k] * w[k] * .46], wide * .045)
    h, d, e = Q[-1], T[-1], N[-1]
    f = lambda x, y: h + wide * (d * x + e * y)
    _poly(b, m, C(f(-.25, .36), f(.25, .66), f(.75, .46), f(1.25, .20), f(1.30, -.20), f(.75, -.46), f(.25, -.66), f(-.25, -.36)))
    for s in (1, -1):
        _dot(b, m, f(.52, s * .30), wide * .11, 0)
        _line(b, m, S(f(1.28, s * .05), f(1.60, s * .06), f(1.85, s * .24)), wide * .09, wide * .03)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def scales(b, xr, zr, size=.42, into='raised'):
    """Dragon hide, scale over scale."""
    m, row = _new(b), 0
    z = zr[0] - size
    while z < zr[1] + size:                                    # from the bottom up, so each row lies over the one under it
        z += size * .62
        for k in range(int((xr[1] - xr[0]) / size) + 3):
            x = xr[0] + (k - .5 * (row % 2)) * size
            P = [(x - size * .5, z + size * .7), (x - size * .5, z + size * .1), (x - size * .30, z - size * .34), (x, z - size * .60), (x + size * .30, z - size * .34), (x + size * .5, z + size * .1), (x + size * .5, z + size * .7)]
            _poly(b, m, P, 0), _poly(b, m, [(x + (p[0] - x) * .84, z + size * .06 + (p[1] - z) * .86) for p in P])
        row += 1
    lay(b, m, into, box(xr, zr), .06, mat=False)


def life_loop(b, c, r, into='raised'):
    """The sign on the Mystic Urn: a loop on a flared cross, cut like a jewel."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(0, .10), u(-.18, .32), u(-.31, .66), u(-.16, .94), u(.16, .94), u(.31, .66), u(.18, .32)))
    _poly(b, m, C(u(0, .26), u(-.09, .44), u(-.15, .66), u(-.07, .80), u(.07, .80), u(.15, .66), u(.09, .44)), 0)
    for s in (1, -1):
        _poly(b, m, [u(0, .13), u(s * .50, .22), u(s * .56, .06), u(s * .50, -.10), u(0, -.01)])
    _poly(b, m, [u(-.075, .05), u(.075, .05), u(.16, -.88), u(0, -.98), u(-.16, -.88)])
    _line(b, l, [u(0, -.04), u(0, -.84)], r * .025), _line(b, l, [u(-.46, .06), u(.46, .06)], r * .025)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def key_heart(b, c, r, into='raised'):
    """One of its gate keys: a notched blade of a thing with a hole through its heart, horns at its shoulders."""
    m, u = _new(b), _in(c, r)
    H = [(0, 1.0), (.13, .66), (.34, .52), (.30, .30), (.62, .44), (.92, .16), (.70, -.04), (.86, -.34), (.50, -.30), (.30, -.62), (0, -1.0)]
    _poly(b, m, [u(*p) for p in H] + [u(-x, y) for x, y in H[::-1]])
    _poly(b, m, [u(0, .34), u(.26, .02), u(0, -.36), u(-.26, .02)], 0)
    lay(b, m, into)
    l = _new(b)
    for s in (1, -1):
        _line(b, l, [u(s * .40, .28), u(s * .62, .12), u(s * .48, -.12), u(s * .20, -.52)], r * .035)
    b.put('cut', l.astype(np.float32) / 255)


def plan(b, xr, zr, seed=4, into='cut'):
    """A piece of the Map Scroll: rooms and passages in brown ink, one of them round, with something in it."""
    rng, m = np.random.default_rng(seed), _new(b)
    w = .035
    X = lambda t: xr[0] + (xr[1] - xr[0]) * t
    Z = lambda t: zr[0] + (zr[1] - zr[0]) * t
    o = np.array([X(.62), Z(.40)])
    r = .24 * (xr[1] - xr[0])
    for q in (1, .82, .34):
        _dot(b, m, o, r * q, line=w)
    for k in range(8):
        a = 2 * math.pi * k / 8 + .2
        _line(b, m, [o + r * .82 * np.array([math.cos(a), math.sin(a)]), o + r * np.array([math.cos(a), math.sin(a)])], w)
    for x0, z0, x1, z1 in ((.05, .62, .30, .92), (.05, .30, .22, .52), (.40, .76, .62, .95), (.74, .74, .95, .92), (.06, .06, .34, .20)):
        P = [(X(x0), Z(z0)), (X(x1), Z(z0)), (X(x1), Z(z1)), (X(x0), Z(z1)), (X(x0), Z(z0))]
        _line(b, m, np.array(P), w)
        for t in np.linspace(.15, .85, 5):
            if rng.random() < .8:
                _line(b, m, [(X(x0 + (x1 - x0) * t), Z(z0)), (X(x0 + (x1 - x0) * t), Z(z0) + .10)], w * .8)
    for P in ([(.30, .77), (.40, .85)], [(.62, .86), (.74, .83)], [(.17, .62), (.14, .52)], [(.14, .30), (.18, .20)], [(.22, .42), (.40, .42)], [(.34, .13), (.52, .20)], [(.84, .74), (.76, .60)]):
        P = np.array([(X(p), Z(q)) for p, q in P])
        for s in (-.05, .05):
            _line(b, m, P + (s, s * .4), w)
    _line(b, m, [o - (.12, .16), o + (.12, .16)], w * 1.6), _line(b, m, [o + (-.12, .16), o + (.12, -.16)], w * 1.6)
    lay(b, m, into, mat=False)


def lightning(b, a, z, wide=.09, seed=2, into='inlay', forks=6):
    """What the Gauntlets and the Claw throw: a crooked line, with its branches."""
    rng, m = np.random.default_rng(seed), _new(b)

    def bolt(p, q, w, deep):
        n = 9 if deep else 6
        t = np.linspace(0, 1, n)[:, None]
        L = np.linalg.norm(q - p)
        P = p + (q - p) * t + rng.normal(0, .055 * L, (n, 2)) * np.sin(math.pi * t) ** .5
        for i in range(n - 1):
            _line(b, m, [P[i], P[i + 1]], w * (1 - .75 * i / n), w * (1 - .75 * (i + 1) / n))
        if deep:
            for _ in range(forks if deep == 2 else 2):
                i = int(rng.integers(1, n - 2))
                d = (q - p) / L
                s = rng.choice([-1, 1]) * rng.uniform(.5, 1.1)
                e = np.array([d[0] * math.cos(s) - d[1] * math.sin(s), d[0] * math.sin(s) + d[1] * math.cos(s)])
                bolt(P[i], P[i] + e * L * rng.uniform(.22, .42) * (1 if deep == 2 else .8), w * .55, deep - 1)
    bolt(np.asarray(a, float), np.asarray(z, float), wide, 2)
    b.put(into, m.astype(np.float32) / 255)


def corner(b, c, r, into='raised'):
    """The silver corner and hinge of the Tome: a quarter plate with a leaf in it."""
    m, u = _new(b), _in(c, r)
    _poly(b, m, [u(-1, 1), u(1, 1)] + S(u(1, 1), u(.72, .62), u(.42, .62), u(.20, .28), u(-.10, .10), u(-.28, -.20), u(-.62, -.42), u(-.62, -.72), u(-1, -1)).tolist())
    for t in ((-.72, .72, .13), (.52, .82, .07), (-.82, -.52, .07)):
        _dot(b, m, u(*t[:2]), r * t[2], 0), _dot(b, m, u(*t[:2]), r * t[2] * .72)
    for s in (0, 1):
        f = (lambda x, y: u(x, y)) if s == 0 else (lambda x, y: u(-y, -x))
        _line(b, m, S(f(-.52, .62), f(-.20, .72), f(.10, .66), f(.22, .50)), r * .05, r * .02, on=0)
    lay(b, m, into)


def shield_seal(b, c, r):
    """All of the Rune Shield: the words, the plait, and in the middle a serpent round a staff."""
    rune_ring(b, c, r, 'HERETIC.STAFF.AND.SHIELD.', tall=.17)
    m = _new(b)
    braid_ring(b, c, r * .62, .17, 10, into='inlay')
    u = _in(c, r)
    _line(b, m, [u(0, -.40), u(0, .30)], r * .055), _poly(b, m, [u(0, .48), u(.075, .33), u(0, .24), u(-.075, .33)]), _poly(b, m, [u(-.05, -.38), u(.05, -.38), u(0, -.49)])
    t = np.linspace(0, 1, 60)
    P = np.array([u(.17 * math.sin(2 * math.pi * 1.5 * q) * (1.1 - .25 * q), -.36 + .60 * q) for q in t])
    _line(b, m, P, r * np.interp(t, [0, .3, 1], [.02, .062, .055])), _dot(b, m, P[-1], r * .05)
    b.put('inlay', m.astype(np.float32) / 255)


_f = dict(proud='own')
GOLD, RED, INK = (.95, .72, .05), (.42, .010, .008), (.050, .018, .006)
_g = dict(paint=True, gold=GOLD)
W = (-1.75, 1.75)
_cat = lambda *F: (lambda b: [f(b) for f in F] and None)
# name: (how it is drawn, what on, blood thrown at it, how it is cut)
SHEET = dict(rune_shield=(lambda b: shield_seal(b, (0, 0), 1.80), 'torch_iron', 0, _g),
             rune_band=(_cat(lambda b: runes(b, 'SHADOW', (0, .95), .72), lambda b: runes(b, 'OF.THE', (0, .0), .72), lambda b: runes(b, 'SERPENT', (0, -.95), .62)), 'shadow_jade', 0, dict(gold=(1.0, .60, .14))),
             braid=(_cat(lambda b: braid(b, W, .55, .80), lambda b: braid(b, W, -1.35, 1.10)), 'bow_wood', 0, _f), chaos_star=(lambda b: star(b, (0, 0), 1.72), 'claw_horn', 0, dict(paint=True, gold=RED)),
             shadow_face=(lambda b: shadow_face(b, (0, 0), 1.72), 'shadow_jade', 0, _f), feathers=(lambda b: feathers(b, (0, .15), 1.60), 'phoenix_gold', 0, dict(proud='own', gold=(.65, .010, .010))),
             serpent=(lambda b: serpent(b, [(-1.6, -1.35), (-.6, -1.55), (.9, -1.1), (.9, -.2), (-.8, .0), (-1.0, .85), (.0, 1.15), (.75, .85)], .52), 'torch_iron', 0, _f), scales=(lambda b: scales(b, W, W), 'dragon_scale', 0, _f),
             life_loop=(lambda b: life_loop(b, (0, 0), 1.70), 'phoenix_gold', 0, _f), key_heart=(lambda b: key_heart(b, (0, .05), 1.70), 'phoenix_gold', 0, _f), map_plan=(lambda b: plan(b, W, W), 'tome_hide', 0, dict(ground=INK)),
             storm=(lambda b: lightning(b, (-1.6, 1.5), (1.5, -1.5)), 'dragon_scale', 0, dict(wake=(.35, .55, 1.0), gold=(.70, .80, 1.0))), tome_corner=(lambda b: corner(b, (0, 0), 1.65), 'tome_hide', 0, dict(proud=(.74, .74, .80), polish=.95)))
