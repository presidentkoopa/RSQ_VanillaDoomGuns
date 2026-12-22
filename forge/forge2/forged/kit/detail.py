"""What the big model has and the game's copy has not, put on the shared picture dot by dot.

    python -m forge2.forged.kit.detail <weapon folder> [size]       parts.npz + low.npz  ->  bend.png, detail_n.png

Every dot of the picture is a place on the game's copy; the nearest place on the big model says how the surface bends there (bend.png:
wear and dirt are painted from it) and which way it really faces (detail_n.png: a normal map, tangent space, green up, so carving that the
game's copy lost still catches the light)."""
import json
import os
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree


def dots(uv, size):
    """Every dot inside each triangle: (triangle, w0, w1, w2, row, column)."""
    p = uv * size - .5
    lo = np.maximum(np.floor(p.min(1)).astype(int), 0)
    hi = np.minimum(np.ceil(p.max(1)).astype(int), size - 1)
    wh = np.maximum(hi - lo + 1, 0)
    cnt = wh[:, 0] * wh[:, 1]
    a, b, c = p[:, 0], p[:, 1], p[:, 2]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    todo = np.flatnonzero(np.abs(area) > 1e-9)
    while len(todo):
        m = max(1, int(np.searchsorted(np.cumsum(cnt[todo]), 6_000_000)))
        t, todo = todo[:m], todo[m:]
        tri = np.repeat(t, cnt[t])
        off = np.arange(len(tri)) - np.repeat(np.cumsum(cnt[t]) - cnt[t], cnt[t])
        x, y = lo[tri, 0] + off % wh[tri, 0], lo[tri, 1] + off // wh[tri, 0]
        w1 = ((x - a[tri, 0]) * (c[tri, 1] - a[tri, 1]) - (c[tri, 0] - a[tri, 0]) * (y - a[tri, 1])) / area[tri]
        w2 = ((b[tri, 0] - a[tri, 0]) * (y - a[tri, 1]) - (x - a[tri, 0]) * (b[tri, 1] - a[tri, 1])) / area[tri]
        k = (w1 >= -.02) & (w2 >= -.02) & (w1 + w2 <= 1.02)
        yield tri[k], 1 - w1[k] - w2[k], w1[k], w2[k], y[k], x[k]


def vertex_normals(v, f):
    n = np.zeros((len(v), 3))
    q = np.cross(v[f[:, 1]].astype(float) - v[f[:, 0]], v[f[:, 2]].astype(float) - v[f[:, 0]])
    for k in range(3):
        for a in range(3):
            n[:, a] += np.bincount(f[:, k], q[:, a], len(v))
    return (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)).astype(np.float32)


def spread(a, on, by=6):
    """The colours of the pieces run a few dots past their edges, so no seam shows."""
    i = nd.distance_transform_edt(~on, return_distances=False, return_indices=True)
    d = nd.distance_transform_edt(~on)
    m = (~on) & (d <= by)
    a[m] = a[i[0][m], i[1][m]]
    return a


def main(job, size=4096):
    t0 = time.time()
    P, Q = np.load(os.path.join(job, 'parts.npz')), np.load(os.path.join(job, 'low.npz'))
    bend, nrm, on = np.zeros((size, size), np.float32), np.zeros((size, size, 3), np.float32), np.zeros((size, size), bool)
    nrm[..., 2] = 1
    far = []
    for name in json.load(open(os.path.join(job, 'weapon.json')))['parts']:
        V, F, B = (P[name + '_' + k] for k in 'vfc')
        N = vertex_normals(V, F)
        v, f, uv, cn = (Q[name + '_' + k] for k in ('v', 'f', 'uv', 'n'))
        tree = cKDTree(V)
        e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]
        d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
        det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
        det = np.where(np.abs(det) < 1e-14, 1e-14, det)
        T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det[:, None]            # the way u runs on each triangle, and v (down the picture)
        S = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det[:, None]
        for tri, w0, w1, w2, y, x in dots(uv.astype(float), size):
            w = np.stack([w0, w1, w2], 1).astype(np.float32)[..., None]
            p = (v[f[tri]] * w).sum(1)
            n = (cn[tri] * w).sum(1)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            d, i = tree.query(p, k=3, workers=-1)
            facing = np.einsum('ijk,ik->ij', N[i], n) > .2               # not the other side of a thin wall
            g = np.where(facing, 1 / np.maximum(d, 1e-4) ** 2, 0)
            none = (g.sum(1) <= 0) | (d[:, 0] > .06)                     # a part made of few big faces has no detail to give
            g[none] = 0
            s = np.maximum(g.sum(1, keepdims=True), 1e-9)
            real = np.where(none[:, None], n, (N[i] * (g / s)[..., None]).sum(1))
            real /= np.maximum(np.linalg.norm(real, axis=1, keepdims=True), 1e-9)
            t = T[tri] - n * np.einsum('ij,ij->i', T[tri], n)[:, None]
            b = S[tri] - n * np.einsum('ij,ij->i', S[tri], n)[:, None]
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12)
            b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-12)
            m = np.stack([np.einsum('ij,ij->i', real, t), -np.einsum('ij,ij->i', real, b), np.maximum(np.einsum('ij,ij->i', real, n), .05)], 1)
            nrm[y, x] = m / np.linalg.norm(m, axis=1, keepdims=True)
            bend[y, x] = (B[i] * np.where(none[:, None], 1 / 3, g / s)).sum(1)
            on[y, x] = True
            far.append(float(np.percentile(d[~none, 0], 99)) if (~none).any() else 0.0)
    bend, nrm = spread(bend, on), spread(nrm, on)
    Image.fromarray(np.clip(np.round(bend * 127 + 128), 0, 255).astype(np.uint8)).save(os.path.join(job, 'bend.png'))
    Image.fromarray(np.clip(np.round(nrm * 127 + 128), 0, 255).astype(np.uint8)).save(os.path.join(job, 'detail_n.png'))
    Image.fromarray((on * 255).astype(np.uint8)).save(os.path.join(job, 'on.png'))
    lean = np.degrees(np.sqrt((np.arccos(np.clip(nrm[on][:, 2], -1, 1)) ** 2).mean()))
    print('DETAIL done: %d dots, the big model %.3f cm away at most (99 of 100), leaning %.1f degrees, %.0f s' % (on.sum(), max(far), lean, time.time() - t0))


if __name__ == '__main__':
    main(os.path.abspath(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4096)
