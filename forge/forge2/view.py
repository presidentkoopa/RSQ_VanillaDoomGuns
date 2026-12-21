"""Check pictures, drawn from the finished MD3 files (so they show what the game gets). Numpy only."""
import math

import numpy as np
from PIL import Image

SUN = np.array([0.45, -0.55, 0.75]) / np.linalg.norm([0.45, -0.55, 0.75])


def draw(meshes, eye, look, size=(640, 480), fov=32, up=(0, 0, 1), bg=(58, 64, 78), over=2, mirror=False):
    """meshes: [(verts, tris, uv, texture array, tint or None)]. eye and look in cm."""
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
    for V, T, UV, tex, tint in meshes:
        c = (V - eye) @ np.array([r, u, f]).T
        ok = (c[T][:, :, 2] > 0.5).all(1)
        T = T[ok]
        p = np.c_[W / 2 + c[:, 0] * k / c[:, 2], H / 2 - c[:, 1] * k / c[:, 2]]
        iz = 1 / c[:, 2]
        a, b, d = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]
        area = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (d[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
        n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        n = -n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        lit = 0.62 + 0.5 * np.maximum(0, n @ SUN)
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
            col = tex[ty, tx].astype(np.float32) * lit[tri][:, None]
            if tint is not None:
                col = col * (1 - tint[3]) + np.array(tint[:3]) * tint[3]
            img[at[win]] = col[win]
    im = np.clip(img, 0, 255).astype(np.uint8).reshape(H, W, 3)
    return Image.fromarray(im).resize(size, Image.LANCZOS)
