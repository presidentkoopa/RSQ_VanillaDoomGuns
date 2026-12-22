"""Is it as rich as the Castlevania weapons? Measured on the game's own model and picture.    python -m forge2.bar <model.md3[,more.md3]> <skin.png> [...]

The owner's bar (2026-12-22): "we must get this thing capable of castlevania quality weapons". A gun can pass every other check and be plain. So this
walks over the surface in squares of 4 mm, as an eye does close up, and asks of each what there is to see in it:

    empty     of 100 squares, how many have next to nothing in them (paint that is one flat colour)
    detail    how much there is in the middling square: the spread of lightness in it once its slope is taken off (L*, 0 to 100)
    finishes  how many different finishes it wears: colours 14 apart or more, each on 3% of it or more
    dots      dots of picture to a centimetre
    corners   triangles to a square centimetre, which is what an edge or a cut catches light with

BAR is set from six that shipped, the worst of them on each with a little room. Measured 2026-12-22:

                     empty   detail  finishes   dots   corners
    axe                17      4.8       3        76       306
    bible              18      6.8       4        79       227
    cross               8      9.3       3        74       709
    dagger              4      6.6       3       136       982
    holy water         17      6.1       7       129       864
    stopwatch           1      9.1       7       152      1277
    engraved Webley     5      6.6       3        90       375
    Vanilla Doom's guns, the kit's plain finish with wear on it:  55 to 81, 0.8 to 1.2, 1 to 2, 13 to 44, 3 to 14

It says a thing is rich, never that it is good: look at it."""
import sys

import numpy as np
from PIL import Image

SQUARE = .4                                                   # cm
BAR = dict(empty=(None, 20), detail=(4.5, None), finishes=(3, None), dots=(70, None), corners=(200, None))      # (at least, at most)


def lab(rgb):
    c = rgb / 255.
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    q = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / np.array([.9505, 1, 1.089])
    f = np.where(q > .008856, np.cbrt(q), 7.787 * q + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def surface(paths):
    from .mesh import read_md3
    V, U, k = [], [], 0
    for p in paths:
        for _, v, f, u in read_md3(p):
            f = np.asarray(f).reshape(-1, 3)
            V.append(np.asarray(v, float)[f]), U.append(np.asarray(u, float)[f])
    return np.concatenate(V), np.concatenate(U)


def pieces(U, size):
    """Which piece of the picture each dot belongs to (0: none), so a square never looks past the edge of its own."""
    import cv2
    m = np.zeros((size, size), np.uint8)
    cv2.fillPoly(m, list(np.round(U * size).astype(np.int32)), 1)
    return cv2.connectedComponents(m, connectivity=4)[1]


def measure(paths, skin, squares=6000, n=16, seed=1):
    V, U = surface(paths)
    im = np.asarray(Image.open(skin).convert('RGB'))
    H = im.shape[0]
    U = U % 1.0 if (U.min() < -.01 or U.max() > 1.01) else U
    e1, e2 = V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]
    area = np.linalg.norm(np.cross(e1, e2), axis=1) / 2
    d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    ua = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2
    good = (area > 1e-7) & (ua > 1e-10)
    dots = H * np.sqrt(np.median(np.repeat(ua[good] / area[good], 1)))
    rng = np.random.default_rng(seed)
    t = rng.choice(len(V), squares, p=np.where(good, area, 0) / area[good].sum())
    a, b = rng.random((2, squares))
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    # a frame on each triangle, and what a centimetre along it is in the picture
    x = e1[t] / np.maximum(np.linalg.norm(e1[t], axis=1), 1e-9)[:, None]
    nn = np.cross(e1[t], e2[t])
    y = np.cross(nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None], x)
    P = np.stack([np.stack([(e1[t] * x).sum(1), (e1[t] * y).sum(1)], -1), np.stack([(e2[t] * x).sum(1), (e2[t] * y).sum(1)], -1)], 1)
    J = np.linalg.solve(P + np.eye(2) * 1e-12, np.stack([d1[t], d2[t]], 1))
    g = (np.arange(n) + .5) / n * SQUARE - SQUARE / 2
    q = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
    at = U[t, 0] + a[:, None] * d1[t] + b[:, None] * d2[t]
    uv = at[:, None] + q @ J
    px = np.clip((uv * H).astype(int), 0, H - 1)
    comp = pieces(U, H)
    home = np.clip((at * H).astype(int), 0, H - 1)
    on = comp[px[..., 1], px[..., 0]] == comp[home[:, 1], home[:, 0]][:, None]
    on &= (np.abs(uv - .5) <= .5).all(-1)
    C = lab(im[px[..., 1], px[..., 0]].astype(float))
    keep = on.mean(1) > .55
    C, on = C[keep], on[keep]
    w = on[..., None].astype(float)
    mean = (C * w).sum(1) / w.sum(1)
    A = np.c_[np.ones(n * n), q / SQUARE]
    # the slope of lightness across the square, taken off
    AtA = np.einsum('ki,sk,kj->sij', A, on.astype(float), A) + np.eye(3) * 1e-6
    co = np.linalg.solve(AtA, np.einsum('ki,sk->si', A, on * C[..., 0])[..., None])[..., 0]
    r = (C[..., 0] - co @ A.T) * on
    sd = np.sqrt((r ** 2).sum(1) / on.sum(1))
    seen = mean[:, 0] > 5                                     # black is the inside of something
    sd, mean = sd[seen], mean[seen]
    left, fin = mean.copy(), 0
    pts = C[seen].reshape(-1, 3)[on[seen].reshape(-1)]
    pts = pts[rng.choice(len(pts), min(len(pts), 20000), replace=False)] * (.5, 1, 1)
    total = len(pts)
    while len(pts):
        c = pts[rng.choice(len(pts), min(len(pts), 64), replace=False)]
        k = c[np.argmax([(np.linalg.norm(pts - p, axis=1) < 14).sum() for p in c])]
        near = np.linalg.norm(pts - k, axis=1) < 14
        if near.sum() < .03 * total:
            break
        fin += 1
        pts = pts[~near]
    return dict(empty=100 * float((sd < 1.5).mean()), detail=float(np.median(sd)), finishes=fin, dots=float(dots), corners=float(good.sum() / area[good].sum()), squares=int(len(sd)))


def judge(paths, skin):
    r = measure(paths, skin)
    say = dict(empty='%.0f of 100 squares of it are empty', detail='%.1f of detail in the middling square', finishes='%d finishes', dots='%.0f dots to a centimetre', corners='%.0f triangles to a square centimetre')
    out = []
    for k, (lo, hi) in BAR.items():
        ok = (lo is None or r[k] >= lo) and (hi is None or r[k] <= hi)
        out.append((ok, 'beside the Castlevania set: %s (%s %s)' % (say[k] % r[k], 'at least' if hi is None else 'at most', lo if hi is None else hi)))
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    for m, s in zip(a[::2], a[1::2]):
        r = measure(m.split(','), s)
        print('%-28s' % s.split('/')[-1], '  '.join('%s %.1f' % x for x in r.items()))
