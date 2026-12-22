"""Check pictures, drawn from the finished MD3 files (so they show what the game gets). Numpy only."""
import math

import numpy as np
from PIL import Image

SUN = np.array([0.45, -0.55, 0.75]) / np.linalg.norm([0.45, -0.55, 0.75])


def draw(meshes, eye, look, size=(640, 480), fov=32, up=(0, 0, 1), bg=(58, 64, 78), over=2, mirror=False, lamp=None, flat=False):
    """meshes: [(verts, tris, uv, texture array, tint or None)], or with a sixth thing: the skin's material maps as
    forge2.materials.read gives them. eye and look in cm.
    lamp   a place (cm): the picture is lit by a lamp there and nothing else, through the maps of each mesh that has them, by the
           same sums as the engine's (frame from the UVs, green up, shine from roughness as shaders/f2/shine.fp).
    flat   no light at all: the picture's own colours."""
    W, H = size[0] * over, size[1] * over
    eye, look = np.asarray(eye, float), np.asarray(look, float)
    f = (look - eye) / np.linalg.norm(look - eye)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    k = (H / 2) / math.tan(math.radians(fov) / 2)
    zb = np.zeros(W * H)
    img = np.empty((W * H, 3), np.float32)
    img[:] = np.array(bg) * np.repeat(np.linspace(1.12, 0.78, H), W)[:, None]
    for V, T, UV, tex, tint, *more in meshes:
        mp = more[0] if more else None
        c = (V - eye) @ np.array([r, u, f]).T
        ok = (c[T][:, :, 2] > 0.5).all(1)
        T = T[ok]
        p = np.c_[W / 2 + c[:, 0] * k / c[:, 2], H / 2 - c[:, 1] * k / c[:, 2]]
        iz = 1 / c[:, 2]
        a, b, d = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]
        area = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (d[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
        n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        n = -n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        lit = np.ones(len(n)) if flat else 0.62 + 0.5 * np.maximum(0, n @ SUN)
        if lamp is not None:                                   # which way the picture's u and v run on each triangle, as the engine finds it
            n = n * np.where((n * (eye - V[T[:, 0]])).sum(1) < 0, -1.0, 1.0)[:, None]      # what is seen faces the eye, however it is wound
            # round surfaces are shaded round: a corner takes the average of the faces that meet there, unless that is over 50 degrees off its own
            _, weld = np.unique(np.round(V, 3), axis=0, return_inverse=True)
            weld = weld.ravel()
            vn = np.zeros((weld.max() + 1, 3))
            fa = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1, keepdims=True)
            for k in range(3):
                np.add.at(vn, weld[T[:, k]], n * fa)
            vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
            cn = np.stack([np.where(((vn[weld[T[:, k]]] * n).sum(1) > .64)[:, None], vn[weld[T[:, k]]], n) for k in range(3)], 1)
            e1, e2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
            cr = np.cross(e1, e2)
            ar = np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
            d1, d2 = UV[T[:, 1]] - UV[T[:, 0]], UV[T[:, 2]] - UV[T[:, 0]]
            gr = lambda k: (d1[:, k:k + 1] * np.cross(e2, cr / ar) + d2[:, k:k + 1] * np.cross(cr / ar, e1)) / ar
            tu, tv = gr(0), gr(1)
            big = np.sqrt(np.maximum((tu * tu).sum(1), (tv * tv).sum(1)))[:, None]
            tu, tv = tu / np.maximum(big, 1e-12), tv / np.maximum(big, 1e-12)
        x0 = np.clip(np.floor(np.minimum(np.minimum(a, b), d)), 0, [W, H]).astype(int)
        x1 = np.clip(np.ceil(np.maximum(np.maximum(a, b), d)) + 1, 0, [W, H]).astype(int)
        wh = np.maximum(x1 - x0, 0)
        cnt = wh[:, 0] * wh[:, 1] * (np.abs(area) > 1e-9)
        todo = np.flatnonzero(cnt)
        while len(todo):
            cs = np.cumsum(cnt[todo])
            m = max(1, int(np.searchsorted(cs, 3_000_000)))
            t, todo = todo[:m], todo[m:]
            tri = np.repeat(t, cnt[t])
            off = np.arange(len(tri)) - np.repeat(np.cumsum(cnt[t]) - cnt[t], cnt[t])
            px, py = x0[tri, 0] + off % wh[tri, 0], x0[tri, 1] + off // wh[tri, 0]
            X, Y = px + 0.5, py + 0.5
            w1 = ((X - a[tri, 0]) * (d[tri, 1] - a[tri, 1]) - (d[tri, 0] - a[tri, 0]) * (Y - a[tri, 1])) / area[tri]
            w2 = ((b[tri, 0] - a[tri, 0]) * (Y - a[tri, 1]) - (X - a[tri, 0]) * (b[tri, 1] - a[tri, 1])) / area[tri]
            e = -1e-6
            q = (w1 >= e) & (w2 >= e) & (w1 + w2 <= 1 - e)
            tri, w1, w2, at = tri[q], w1[q], w2[q], py[q] * W + px[q]
            w0 = 1 - w1 - w2
            z0, z1, z2 = iz[T[tri, 0]], iz[T[tri, 1]], iz[T[tri, 2]]
            z = w0 * z0 + w1 * z1 + w2 * z2
            s = np.argsort(z, kind='stable')
            np.maximum.at(zb, at, z)
            win = z >= zb[at]
            uv = (UV[T[tri, 0]] * (w0 * z0)[:, None] + UV[T[tri, 1]] * (w1 * z1)[:, None] + UV[T[tri, 2]] * (w2 * z2)[:, None]) / z[:, None]
            tx = np.clip((uv[:, 0] * tex.shape[1]).astype(int), 0, tex.shape[1] - 1)
            ty = np.clip((uv[:, 1] * tex.shape[0]).astype(int), 0, tex.shape[0] - 1)
            if lamp is None:
                col = tex[ty, tx].astype(np.float32) * lit[tri][:, None]
            else:
                P = (V[T[tri, 0]] * (w0 * z0)[:, None] + V[T[tri, 1]] * (w1 * z1)[:, None] + V[T[tri, 2]] * (w2 * z2)[:, None]) / z[:, None]
                N = cn[tri, 0] * w0[:, None] + cn[tri, 1] * w1[:, None] + cn[tri, 2] * w2[:, None]
                N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
                rough, spec = .7, np.float32(.1)
                if mp is not None:
                    m = mp['n'][ty, tx]
                    N = tu[tri] * m[:, :1] - tv[tri] * m[:, 1:2] + N * m[:, 2:3]        # green up: the engine turns y over
                    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
                    rough, spec = mp['r'][ty, tx], mp['s'][ty, tx]
                Ld = np.asarray(lamp, float) - P
                Ld /= np.maximum(np.linalg.norm(Ld, axis=1, keepdims=True), 1e-9)
                Vd = eye - P
                Vd /= np.maximum(np.linalg.norm(Vd, axis=1, keepdims=True), 1e-9)
                Hd = Ld + Vd
                Hd /= np.maximum(np.linalg.norm(Hd, axis=1, keepdims=True), 1e-9)
                ndl = np.clip((N * Ld).sum(1), 0, 1)
                e = np.clip(2 / np.maximum(np.asarray(rough, float) ** 2, .03) ** 2 - 2, 2, 900)
                shine = (e + 8) * .04 * np.clip((N * Hd).sum(1), 0, 1) ** e * (ndl > 0)
                col = tex[ty, tx].astype(np.float32) * (.30 + .85 * ndl)[:, None] + 255 * np.clip(shine, 0, 1.4)[:, None] * (spec if np.ndim(spec) else spec * np.ones((1, 3)))
                if mp is not None and 'g' in mp:
                    g = mp['g'][ty, tx] > .5
                    col[g] = tex[ty, tx][g]
            if tint is not None:
                col = col * (1 - tint[3]) + np.array(tint[:3]) * tint[3]
            img[at[win]] = col[win]
    im = np.clip(img, 0, 255).astype(np.uint8).reshape(H, W, 3)
    return Image.fromarray(im).resize(size, Image.LANCZOS)
