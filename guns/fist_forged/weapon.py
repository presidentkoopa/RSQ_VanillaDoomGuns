"""Doom's fist, forged: the spiked knuckles of PUNGB0 to PUNGD0. A dark steel strap lies over the knuckles and thorns grow out of it.

Built ON the hand the kit closes (forge2.gun.FIST, the glove, its fingers at 1.25): the hand's own skin is measured first and everything is a
distance from it. So a ring's bore is the finger, all the way round, and nothing floats. x ahead, y toward the palm, z up; cm; the frame of ../fist.py.

    python weapon.py [coarse]        parts.npz, weapon.json.   coarse=2: twice as rough, for a look

  iron    one piece: four rings, the strap over the knuckles, the bar in the palm behind the rings, four thorns. Hammered; no two thorns alike.
  braze   the first finger's ring cracked across its top. Somebody ran brass into it.
  blood1 blood2 blood3    what a punch leaves, each more than the last, 0.012 proud.   dry1..3: the same shapes, dried.
  hot     a skin 0.008 proud over the thorns: Berserk."""
import json
import os
import sys

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, ROOT)
from forge2.forged.kit.solids import Vol, save  # noqa: E402

ROUGH = 1.0
BOX = (-3.1, 4.75), (.55, 3.35), (-4.95, 3.25)
FINGERS = ('index', 'middle', 'ring', 'pinky')
PRESS = .012                                    # the glove gives this much under the steel
RING_Y = dict(index=2.10, middle=1.98, ring=1.95, pinky=1.88)      # where along the finger each ring goes
RING_T = dict(index=.21, middle=.22, ring=.20, pinky=.19)          # how thick
STRAP = .42                                     # how thick the strap is over the knuckles
CRACK_X = .78                                   # where the first ring broke
#          where it stands (y, z)  lean (y, z)  long  root   flats  twist  how it bends (y, z)  tip
THORNS = [((2.02, 1.52), (.05, .10), 1.92, .53, 5, .5, (.05, .14), .040),
          ((1.58, -.27), (.03, .02), 2.18, .56, 4, -.7, (.16, .05), .026),
          ((1.52, -2.12), (.02, -.05), 1.62, .55, 5, .3, (-.10, .10), .100),          # its point snapped off, and was ground again
          ((1.62, -3.62), (-.03, -.12), 1.52, .43, 4, .9, (.06, .24), .030)]
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


# ================================================================ the hand it is made on
_kept = {}


def fist():
    """The closed glove as the kit poses it, in this file's frame: verts, triangles, and which bone has each triangle."""
    if 'fist' not in _kept:
        from forge2 import gamehand, hand as handmod
        from forge2.gun import FIST, FREE_BEND, HAND
        gh = gamehand.GameHand(handmod.Hand(handmod.SKELETON).lengthen(1.25), style='glove')
        v = gh.pose(FIST, FREE_BEND)[0][1] @ HAND.T
        b = gh.weights().argmax(1)
        _kept['fist'] = v, gh.t, b[gh.t[:, 0]], gamehand.KEYS
    return _kept['fist']


def skin(which=None, step=.035):
    """Points all over the hand's skin, and which way it faces there. which: the triangles wanted."""
    v, t, _, _ = fist()
    t = t if which is None else t[which]
    p = v[t]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    a = np.linalg.norm(n, axis=1)
    keep = (a > 1e-9) & (p[:, :, 0].max(1) > -4.5)
    p, n = p[keep], n[keep] / a[keep, None]
    k = np.maximum(1, np.ceil(np.linalg.norm(p - np.roll(p, 1, 1), axis=2).max(1) / step)).astype(int)
    P, N = [], []
    for m in np.unique(k):
        i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing='ij')
        w = np.stack([i, j, m - i - j], -1)[i + j <= m] / m
        q = p[k == m]
        P.append(np.einsum('wk,tkc->twc', w, q).reshape(-1, 3)), N.append(np.repeat(n[k == m], len(w), 0))
    P, N = np.concatenate(P), np.concatenate(N)
    one = np.unique(np.round(P / (step * .8)).astype(np.int64) @ np.array([1, 4096, 4096 ** 2]), return_index=True)[1]         # not the same place twice
    return P[one], N[one]


def tree():
    if 'tree' not in _kept:
        _kept['tree'] = cKDTree(skin()[0])
    return _kept['tree']


def inside(xs, ys, zs):
    """Which points of a grid are in the hand: the crossings along x are counted, so a finger pressed into another is still inside."""
    v, t, _, _ = fist()
    p = v[t]
    y0, z0, h = ys[0] + 1.7e-4, zs[0] + 2.3e-4, ys[1] - ys[0]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])[:, 0]
    W = np.zeros((len(xs) + 1, len(ys), len(zs)), np.int16)
    for q, nx in zip(p, n):
        if abs(nx) < 1e-9:
            continue
        a, b = q[:, 1:].min(0), q[:, 1:].max(0)
        i = np.arange(max(0, int(np.ceil((a[0] - y0) / h))), min(len(ys) - 1, int((b[0] - y0) // h)) + 1)
        j = np.arange(max(0, int(np.ceil((a[1] - z0) / h))), min(len(zs) - 1, int((b[1] - z0) // h)) + 1)
        if not len(i) or not len(j):
            continue
        Y, Z = np.meshgrid(y0 + i * h, z0 + j * h, indexing='ij')
        d = (q[1, 1] - q[0, 1]) * (q[2, 2] - q[0, 2]) - (q[2, 1] - q[0, 1]) * (q[1, 2] - q[0, 2])
        w1 = ((Y - q[0, 1]) * (q[2, 2] - q[0, 2]) - (q[2, 1] - q[0, 1]) * (Z - q[0, 2])) / d
        w2 = ((q[1, 1] - q[0, 1]) * (Z - q[0, 2]) - (Y - q[0, 1]) * (q[1, 2] - q[0, 2])) / d
        m = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
        x = q[0, 0] + w1 * (q[1, 0] - q[0, 0]) + w2 * (q[2, 0] - q[0, 0])
        I, J = np.meshgrid(i, j, indexing='ij')
        at = np.clip(np.ceil((x[m] - xs[0]) / h), 0, len(xs)).astype(int)            # inside for every x before the crossing
        np.add.at(W, (at, I[m], J[m]), int(np.sign(nx)))
    return np.cumsum(W[::-1], 0)[::-1][1:] > 0


class Fields:
    """How far every point is from the hand (minus: in it), and from each finger alone. Worked out on a rough grid, read between its points."""
    H = .055

    def __init__(s):
        s.ax = [np.arange(a - .3, b + .3, s.H) for a, b in BOX]
        G = np.stack(np.meshgrid(*s.ax, indexing='ij'), -1).reshape(-1, 3)
        sh = tuple(len(a) for a in s.ax)
        d = np.minimum(tree().query(G, distance_upper_bound=.8)[0], .8).reshape(sh)
        s.hand = nd.gaussian_filter(np.where(inside(*s.ax), -d, d), .6).astype(np.float32)
        s.soft = nd.gaussian_filter(s.hand, .16 / s.H)
        _, _, bone, KEYS = fist()
        s.f = {}
        for f in FINGERS:
            P, N = skin(bone == KEYS.index((f, 0)))
            d, i = cKDTree(P).query(G, k=3, distance_upper_bound=.8)
            hit = np.isfinite(d[:, 2])
            side = np.ones(len(G))
            side[hit] = np.einsum('ikj,ikj->i', G[hit][:, None] - P[i[hit]], N[i[hit]])
            s.f[f] = nd.gaussian_filter((np.sign(side) * np.minimum(d[:, 0], .8)).reshape(sh), .7).astype(np.float32)
        r = np.random.default_rng(7)
        lo, hi = np.array(BOX).T
        blow = lambda near, n: np.clip(1 - (cKDTree(r.uniform(lo, hi, (n, 3))).query(G, workers=-1)[0].reshape(sh) / near) ** 2, 0, 1).astype(np.float32)
        s.big, s.small = blow(.46, 900), blow(.24, 5200)               # hammer blows: hollows with ridges where they meet
        s.wave = nd.gaussian_filter(r.standard_normal(sh), .42 / s.H).astype(np.float32)
        s.wave /= s.wave.std()

    def on(s, g, v):
        """A rough field on a volume's own points."""
        i = [np.clip((a - b[0]) / s.H, 0, len(b) - 1.001) for a, b in zip((v.x, v.y, v.z), s.ax)]
        q = g
        for k, t in enumerate(i):                # one way at a time: far less memory than all at once
            a = np.floor(t).astype(int)
            w = (t - a).astype(np.float32).reshape([-1 if m == k else 1 for m in range(3)])
            q = np.take(q, a, k) * (1 - w) + np.take(q, a + 1, k) * w
        return q.astype(np.float32)

    def at(s, g, p):
        return nd.map_coordinates(g, [(p[:, k] - s.ax[k][0]) / s.H for k in range(3)], order=1, mode='nearest')


def axis(f):
    """A finger's first bone where its ring goes: (a point on its middle, the way it runs)."""
    v, t, bone, KEYS = fist()
    P, _ = skin(bone == KEYS.index((f, 0)), .08)
    d = np.linalg.svd(P - P.mean(0), full_matrices=False)[2][0]
    d = d * np.sign(d[1])
    near = P[np.abs(P[:, 1] - RING_Y[f]) < .3]
    return (near.max(0) + near.min(0)) / 2, d


# ================================================================ the steel
def front(F, z, y):
    """How far ahead the knuckles reach at this height, smoothed: the strap does not dip between fingers."""
    out = []
    for a, b in zip(np.atleast_1d(z), np.atleast_1d(y)):
        x = np.linspace(-2.5, 3.5, 601)
        d = F.at(F.soft, np.c_[x, np.full(601, b), np.full(601, a)])
        on = np.nonzero(d < 0)[0]
        out.append(x[on[-1]] if len(on) else np.nan)
    return np.array(out)


def near_thorn(v, i, F):
    """The part of the volume a thorn stands in: the whole of it, five times over, is more than this machine holds."""
    (y, z), *_ = THORNS[i]
    i0, k0, k1 = np.searchsorted(v.x, front(F, z, y)[0] - .5), *np.searchsorted(v.z, (z - 1.15, z + 1.15))
    at = (slice(i0, None), slice(None), slice(k0, k1))
    q = Vol.__new__(Vol)
    q.vox, q.x, q.y, q.z, q.F = v.vox, v.x[i0:], v.y, v.z[k0:k1], v.F[at].copy()
    q.X, q.Y, q.Z = q.x[:, None, None], q.y[None, :, None], q.z[None, None, :]
    return q, at


def thorn(v, i, F):
    """(how far inside, how far along: 0 root .. 1 tip)"""
    (y, z), lean, L, R, flats, twist, bow, tip = THORNS[i]
    base = np.array([front(F, z, y)[0] + STRAP - .10, y, z])
    d = np.array([1.0, *lean])
    d /= np.linalg.norm(d)
    e1 = np.cross(d, (0, 0, 1.0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d, e1)
    X, Y, Z = v.X - base[0], v.Y - base[1], v.Z - base[2]
    u = (X * d[0] + Y * d[1] + Z * d[2]) / (L + .10)
    k = np.clip(u, 0, 1) ** 2
    Y, Z = Y - bow[0] * k, Z - bow[1] * k        # it was drawn out by eye, and never quite straight
    a = X * e1[0] + Y * e1[1] + Z * e1[2]
    b = X * e2[0] + Y * e2[1] + Z * e2[2]
    w = np.clip(1 - u, 0, 1.15)
    r = tip * .8 + R * (.70 * w ** 1.08 + .30 * w ** 5)
    rho, th = np.hypot(a, b), np.arctan2(b, a) - twist * u
    rng = np.random.default_rng(20 + i)
    turn = np.cumsum(np.r_[rng.uniform(0, 1), 2 * np.pi / flats * rng.uniform(.88, 1.12, flats - 1)])
    flat = np.max([rho * np.cos(th - q) * s for q, s in zip(turn, rng.uniform(.93, 1.05, flats))], 0)      # hammered to flats, no two as wide
    s = .62 * flat + .38 * rho
    f = np.minimum((r - s) * .93, (u + .12) * L)
    end = (1 - u) * (L + .10) - (.55 * a + .3 * b if i == 2 else 0)                 # the reground one ends in a slant
    return v.meet(np.broadcast_to(f, v.F.shape).astype(np.float32), np.broadcast_to(end, v.F.shape).astype(np.float32), min(tip, .05)).astype(np.float32), u


def steel(F, vox):
    v = Vol(*BOX, vox)
    on = lambda g: F.on(g, v)
    soft, big, small = on(F.soft), on(F.big), on(F.small)
    f = {k: on(q) for k, q in F.f.items()}
    ax = {k: axis(k) for k in FINGERS}
    z_ = np.array([THORNS[i][0][1] for i in (3, 2, 1, 0)])
    y_ = np.array([THORNS[i][0][0] for i in (3, 2, 1, 0)])
    py = np.interp(v.z, z_, y_)
    py = nd.gaussian_filter1d(py, .30 / vox, mode='nearest').astype(np.float32)
    # ---- the strap: its edge swells at each thorn and draws in between them
    near = np.exp(-(np.abs(v.z[:, None] - z_[None]) / .62) ** 2).max(1)
    half = (.55 + .19 * near).astype(np.float32)
    xf = np.interp(v.z, np.linspace(-4.2, 2.3, 60), nd.gaussian_filter1d(np.nan_to_num(front(F, np.linspace(-4.2, 2.3, 60), np.interp(np.linspace(-4.2, 2.3, 60), z_, y_)), nan=-.9), 3)).astype(np.float32)
    band = half[None, None] - np.abs(v.Y - py[None, None]) + np.float32(.025) * on(F.wave)
    body = v.meet(STRAP - soft, band, .15)
    body = v.meet(body, np.broadcast_to(v.X - (xf - .62)[None, None], v.F.shape), .15)
    body = v.meet(body, np.broadcast_to(np.minimum(2.62 - v.Z, v.Z + 4.42), v.F.shape), .2)
    v.add(body)
    # a hollow run along it from thorn to thorn with a round-nosed chisel, deeper in places: where the blood sits
    run = v.meet(np.broadcast_to(.15 - np.abs(v.Y - py[None, None] - .03 * np.sin(v.Z * 2.1)), v.F.shape), soft - (STRAP - .085), 0)
    v.cut(v.meet(run, np.broadcast_to(np.minimum(1.9 - v.Z, v.Z + 3.95), v.F.shape)), r=.05)
    # ---- the bar in the palm, close behind the rings
    bz = np.array([ax[k][0][2] for k in FINGERS])[::-1]
    back = []
    for k in FINGERS[::-1]:
        c = ax[k][0]
        x = np.linspace(c[0] - 2, c[0], 300)
        d = F.at(F.f[k], np.c_[x, np.full(300, 2.15), np.full(300, c[2])])
        back.append(x[np.nonzero(d > 0)[0][-1]])
    slope = np.gradient(np.interp(v.z, bz, back), vox)
    slope = nd.gaussian_filter1d(slope, .5 / vox, mode='nearest')
    bx = nd.gaussian_filter1d(np.interp(v.z, bz, back), .35 / vox, mode='nearest').astype(np.float32) - .36
    c_ = (1 / np.sqrt(1 + slope ** 2)).astype(np.float32)
    a, b = np.abs(v.X - bx[None, None]) * c_[None, None] / .43, np.abs(v.Y - 2.17) / .80
    bar = (1 - (a ** 2.6 + b ** 2.6) ** (1 / 2.6)) * .45
    bar = v.meet(np.broadcast_to(bar.astype(np.float32), v.F.shape), np.broadcast_to(np.minimum(1.95 - v.Z, v.Z + 4.12), v.F.shape), .28)
    v.add(bar, r=.12)
    # ---- the rings
    bands = {}
    for k in FINGERS:
        c, d = ax[k]
        s = ((v.X - c[0]) * d[0] + (v.Y - RING_Y[k]) * d[1] + (v.Z - c[2]) * d[2]).astype(np.float32)
        bands[k] = np.broadcast_to(.43 - np.abs(s), v.F.shape)
        v.add(v.meet(RING_T[k] - f[k], bands[k], .10), r=.13)
    dent = .080 * big + .018 * small - .030
    v.F = v.F - dent * ss(-.02, .10, soft)                              # the hammer, outside only
    for i in range(4):
        q, at = near_thorn(v, i, F)
        t, u = thorn(q, i, F)
        v.F[at] = q.add(t - .030 * small[at] * ss(1.0, .3, u), r=.20).F
    # ---- the crack across the first ring, opened to be filled
    c, d = ax['index']
    crack = np.broadcast_to(.055 + .03 * ss(0, .3, f['index']) - np.abs(v.X - CRACK_X - .06 * np.sin(v.Y * 7.0) - .03 * np.sin(v.Y * 17)), v.F.shape)
    gap = np.minimum(crack, np.broadcast_to(v.Z - c[2] - .4, v.F.shape))
    iron = v.F.copy()
    v.cut(gap, r=.015)
    # ---- the hand is taken out of it all: the bore of every ring is that finger
    H = on(F.hand)
    v.F = np.minimum(v.F, H + PRESS)
    # where two fingers lie against each other there is no room: a web .10 thick stays there between them, in the leather
    for p, q in zip(FINGERS, FINGERS[1:]):
        w = np.minimum(.05 - np.abs(f[p] - f[q]) / 2, .16 - np.maximum(f[p], f[q]))
        w = np.minimum(w, .15 + np.minimum(f[p], f[q]))
        v.add(np.minimum(w, np.minimum(bands[p], bands[q]) - .05))
    # ---- the brass: it ran over the edges, and stands a little proud in three lumps
    lump = .016 * np.sin(v.Y * 9.0 + 1.0) + .03 * small
    bead = np.minimum(iron + .040 + lump, crack + .055 + lump)
    bead = np.minimum(np.minimum(bead, H + PRESS), np.broadcast_to(v.Z - c[2] - .45, v.F.shape))
    B = Vol((CRACK_X - .5, CRACK_X + .5), (1.4, 2.9), (c[2] + .3, 3.2), vox)
    lo = [int(round((b0 - a0) / vox)) for a0, b0 in zip((v.x[0], v.y[0], v.z[0]), (CRACK_X - .5, 1.4, c[2] + .3))]
    cut = tuple(slice(o, o + n) for o, n in zip(lo, B.F.shape))
    B.F = bead[cut].astype(np.float32)
    B.x, B.y, B.z = v.x[cut[0]], v.y[cut[1]], v.z[cut[2]]
    return whole(*v.mesh()), whole(*B.mesh())


def whole(v, f, c, least=.02):
    """Crumbs go: only pieces of some size stay."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    g = connected_components(coo_matrix((np.ones(len(f) * 2), (f[:, [0, 1]].ravel(), f[:, [1, 2]].ravel())), (len(v),) * 2), directed=False)[1]
    n = np.bincount(g[f[:, 0]])
    keep = n[g[f[:, 0]]] > least * n.max()
    print('   %d pieces, %d kept: %s triangles' % ((n > 0).sum(), (n > least * n.max()).sum(), sorted(n[n > least * n.max()])[::-1]))
    return pick(v, f, c, keep)


def pick(v, f, c, keep):
    f = f[keep]
    u, i = np.unique(f, return_inverse=True)
    return v[u], i.reshape(-1, 3).astype(np.int32), c[u]


# ================================================================ what lies on it
def normals(v, f):
    from forge2.forged.kit.detail import vertex_normals
    return vertex_normals(v, f)


def along(p, F):
    """For each point, the nearest thorn's own measure: 0 at its root, 1 at its tip; under 0 on the strap."""
    out = np.full(len(p), -1.0)
    for (y, z), lean, L, R, *_, bow, tip in THORNS:
        b = np.array([front(F, z, y)[0] + STRAP - .10, y, z])
        d = np.array([1.0, *lean])
        d /= np.linalg.norm(d)
        u = (p - b) @ d / (L + .10)
        k = np.clip(u, 0, 1) ** 2
        off = np.linalg.norm(p - b - np.outer(u * (L + .10), d) - np.c_[0 * k, bow[0] * k, bow[1] * k], axis=1)
        m = off < R * 1.35 * np.clip(1.15 - u, .12, 1)
        out[m] = np.maximum(out[m], u[m])
    return out


def film(iron, how, proud, under=.004):
    """The surface of the steel again, lifted `proud` where how is 1, sunk just under it where how is 0. Only what shows is kept."""
    v, f, c = iron
    h = how * (proud + under) - under
    w = v + normals(v, f) * h[:, None]
    return pick(w.astype(np.float32), f, c, (h[f] > -under * .98).any(1))


def lies(iron, F):
    v, f, c = iron
    u = along(v, F)
    n = normals(v, f)
    r = np.random.default_rng(3)
    ax = [np.arange(a, b, .07) for a, b in BOX]
    sh = tuple(len(a) for a in ax)
    soft = lambda *s: (lambda g: g / g.std())(nd.gaussian_filter(r.standard_normal(sh), [q / .07 for q in s]))
    at = lambda g: nd.map_coordinates(g, [(v[:, k] - ax[k][0]) / .07 for k in range(3)], order=1, mode='nearest')
    blot, runs, speck = at(soft(.24, .24, .30)), at(soft(.13, .10, .55)), at(soft(.075, .075, .075))        # it ran down, z
    low = np.clip((v[:, 0] - (.10 + .39 * v[:, 2])) / 1.6, 0, 1.2)                                          # 0 at the middle of the fingers, 1 on the strap's face
    hit = np.exp(-((v[:, 2] + .1) / 1.9) ** 2)                                                              # the first two knuckles do the work
    B = 1.25 * np.clip(u, 0, 1) + .55 * low + .75 * hit + .34 * blot + .30 * runs + .17 * speck + np.where(u > 0, .25, 0) + .22 * np.clip(-c, 0, 1)
    out_ = (tree().query(v, workers=-1)[0] > .12) & (low > .06)
    B = np.where(out_, B, -9)
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2
    val, can = B[f].mean(1), out_[f].all(1)
    o = np.argsort(-val[can])
    cum = np.cumsum(area[can][o]) / area[can].sum()
    out = {}
    for k, share in enumerate((.13, .33, .62)):                       # how much of the front each one covers
        T = val[can][o][np.searchsorted(cum, share)]
        thick = .80 + .20 * np.clip(blot, -1, 1.5) + .25 * np.clip(speck - 1, 0, 1)
        fm = film(iron, ss(T - .02, T + .16, B) * np.clip(thick, .6, 1.35), .012)
        out['blood%d' % (k + 1)] = fm
        out['dry%d' % (k + 1)] = tuple(q.copy() for q in fm)
    out['hot'] = film(iron, ss(.02, .10, u + .02 * speck), .008)
    return out


def fields():
    """Measuring the hand takes a minute. F2_FAST=1 keeps it for the next look (throw __pycache__ away if the hand or BOX has changed)."""
    import pickle
    at = os.path.join(HERE, '__pycache__', 'fields.pkl')
    if os.environ.get('F2_FAST') and os.path.exists(at):
        F = Fields.__new__(Fields)
        F.__dict__.update(pickle.load(open(at, 'rb')))
        return F
    F = Fields()
    if os.environ.get('F2_FAST'):
        os.makedirs(os.path.dirname(at), exist_ok=True)
        pickle.dump(F.__dict__, open(at, 'wb'))
    return F


def build():
    F = fields()
    iron, braze = steel(F, .022 * ROUGH)
    out = dict(iron=iron, braze=braze)
    out.update(lies(iron, F))
    return out


MADE = dict(iron=('black_iron', 150000), braze=('brass', 5000), blood1=('red_lacquer', 9000), blood2=('red_lacquer', 18000), blood3=('red_lacquer', 28000),
            dry1=('leather', 9000), dry2=('leather', 18000), dry3=('leather', 28000), hot=('red_lacquer', 16000))


def dim(part, p):
    """The insides of the rings are only seen on nobody's hand."""
    if part != 'iron':
        return np.full(len(p), .8 if part[:3] == 'dry' or part == 'hot' else .9)
    return np.where(tree().query(p, workers=-1)[0] < .07, .40, 1.0)


if __name__ == '__main__':
    import time
    ROUGH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t = time.time()
    json.dump(dict(parts=MADE, pack='plain', sky='gun'), open(os.path.join(HERE, 'weapon.json'), 'w'))
    save(os.path.join(HERE, 'parts.npz'), build())
    print('%.0f s' % (time.time() - t))
