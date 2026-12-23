"""Solids for a forged weapon, worked out as distances in 3D and turned into surfaces by marching cubes.

A weapon file says its parts in cm: x to the muzzle, y left, z up. Each part is a Vol: a box of space holding, at each point, how far
inside the part it is (+ inside, - outside). Shapes are added and cut; edges are rounded as they are made, not afterwards.

    v = Vol((x0, x1), (y0, y1), (z0, z1), .02)
    v.add(v.plate(outline, half, r=.06))        an outline seen from the side, `half` thick either way (a number or a map from v.map)
    v.cut(v.rodx(0, 0, .57, 4, 20))             a hole along x
    verts, tris, bend = v.mesh()                bend: how the surface bends at each corner, -1 hollow .. 0 flat .. 1 a sharp edge
"""
import math

import cv2
import numpy as np
from scipy import ndimage as nd


def spline(P, n=14, closed=False):
    """A smooth line through the points."""
    P = np.asarray(P, float)
    Q = np.vstack([P[-1], P, P[:2]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])]
    return np.vstack(out + ([] if closed else [P[-1:]]))


def outline(P, sharp=(), n=8):
    """A closed line through the points: smooth, but with a real corner at each point numbered in `sharp`. (gui/page/lines.js draws the same one)"""
    P, k = [tuple(p) for p in P], sorted(set(sharp))
    if not k:
        return spline(P, n, closed=True)
    out = []
    for a, b in zip(k, k[1:] + [k[0] + len(P)]):
        run = [P[i % len(P)] for i in range(a, b + 1)]
        out.append(np.asarray(run[:1], float) if len(run) == 2 else spline(run, n)[:-1])
    return np.vstack(out)


class Vol:
    def __init__(self, xr, yr, zr, vox=.02):
        self.vox = vox
        self.x, self.y, self.z = (np.arange(a, b + vox / 2, vox, dtype=np.float32) for a, b in (xr, yr, zr))
        self.F = np.full((len(self.x), len(self.y), len(self.z)), -9, np.float32)
        self.X, self.Y, self.Z = self.x[:, None, None], self.y[None, :, None], self.z[None, None, :]

    # ---- maps over the side view: [x, z]
    def map(self, fn):
        """fn(x, z) over the side view."""
        return np.broadcast_to(np.asarray(fn(self.x[:, None], self.z[None, :]), np.float32), (len(self.x), len(self.z)))

    def side(self, outline, width=None, closed=False):
        """How far inside an outline each point of the side view is. With `width`: inside a stroke along the line (a number, or one a point)."""
        up = 4
        k = up / self.vox
        m = np.zeros((len(self.x) * up, len(self.z) * up), np.uint8)
        P = np.asarray(outline, float)
        q = np.c_[(P[:, 1] - self.z[0] + self.vox / 2) * k - .5, (P[:, 0] - self.x[0] + self.vox / 2) * k - .5]
        if width is None:
            cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        else:
            w = np.broadcast_to(np.asarray(width, float), len(P)) * k / 2
            qq = np.vstack([q, q[:1]]) if closed else q
            ww = np.r_[w, w[:1]] if closed else w
            for a, b, ra, rb in zip(qq, qq[1:], ww, ww[1:]):
                n = max(2, int(np.hypot(*(b - a)) / 2))
                for t in np.linspace(0, 1, n):
                    c = a + (b - a) * t
                    cv2.circle(m, tuple(int(round(v * 16)) for v in c), int(round((ra + (rb - ra) * t) * 16)), 255, -1, cv2.LINE_8, 4)
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)
        d = cv2.resize(d, (len(self.z), len(self.x)), interpolation=cv2.INTER_AREA) / k
        return nd.gaussian_filter(d, .6).astype(np.float32)

    # ---- shapes: arrays the size of the volume
    def meet(self, a, b, r=0.0):
        """Inside both, the edge between them rounded to r."""
        m = np.minimum(a, b)
        if r > 0:
            m = np.where((a < r) & (b < r), r - np.hypot(np.minimum(a - r, 0), np.minimum(b - r, 0)), m)
        return m

    def plate(self, outline, half, r=.05, y=0.0, width=None, closed=False):
        d = outline if isinstance(outline, np.ndarray) and outline.shape == (len(self.x), len(self.z)) else self.side(outline, width, closed)
        h = half if np.ndim(half) else np.float32(half)
        a = (h[:, None, :] if np.ndim(half) else h) - np.abs(self.Y - np.float32(y))
        return self.meet(np.broadcast_to(a, self.F.shape), d[:, None, :], r)

    def rodx(self, y, z, r, x0, x1, e=.0):
        """A round bar along x. r may be a function of x."""
        rr = np.asarray(r(self.x), np.float32)[:, None, None] if callable(r) else np.float32(r)
        a = rr - np.hypot(self.Y - np.float32(y), self.Z - np.float32(z))
        return self.meet(np.broadcast_to(a, self.F.shape), np.minimum(self.X - x0, x1 - self.X), e)

    def rody(self, x, z, r, y0, y1, e=.0):
        a = np.float32(r) - np.hypot(self.X - np.float32(x), self.Z - np.float32(z))
        return self.meet(np.broadcast_to(a, self.F.shape), np.minimum(self.Y - y0, y1 - self.Y), e)

    def capsule(self, a, b, r):
        a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
        d = b - a
        t = np.clip(((self.X - a[0]) * d[0] + (self.Y - a[1]) * d[1] + (self.Z - a[2]) * d[2]) / float(d @ d), 0, 1)
        return np.float32(r) - np.sqrt((self.X - a[0] - t * d[0]) ** 2 + (self.Y - a[1] - t * d[1]) ** 2 + (self.Z - a[2] - t * d[2]) ** 2)

    def box(self, xr, yr, zr, r=0.0):
        a = self.meet(np.broadcast_to(np.minimum(self.X - xr[0], xr[1] - self.X), self.F.shape), np.minimum(self.Y - yr[0], yr[1] - self.Y), r)
        return self.meet(a, np.minimum(self.Z - zr[0], zr[1] - self.Z), r)

    def add(self, s, r=0.0):
        """r: a fillet where the new shape meets the old."""
        if r > 0:
            h = np.clip(.5 + .5 * (s - self.F) / r, 0, 1)
            self.F = (self.F * (1 - h) + s * h + r * h * (1 - h)).astype(np.float32)
        else:
            self.F = np.maximum(self.F, s).astype(np.float32)
        return self

    def cut(self, s, r=0.0):
        """r: how far the lip of the cut is broken."""
        self.F = self.meet(self.F, -s, r).astype(np.float32)
        return self

    def mesh(self, feel=.07):
        from skimage.measure import marching_cubes
        F = np.pad(np.clip(self.F, -.3, .3), 1, constant_values=-.1)
        v, f, _, _ = marching_cubes(F, 0)
        v = (v - 1) * self.vox + (self.x[0], self.y[0], self.z[0])
        v, f = outward(v.astype(np.float32), f.astype(np.int32))
        return v, f, bends(v, f, feel)


def bends(v, f, feel=.07):
    """How the surface bends at each corner, felt along the surface for `feel` cm: -1 hollow, 0 flat, 1 a square edge. Along it and not
    through it: a thin wall is not an edge (the Webley's cylinder walls came out worn bright all over when it was felt through the metal)."""
    from scipy.sparse import coo_matrix, diags
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    W = coo_matrix((np.ones(len(e), np.float32), (e[:, 0], e[:, 1])), (len(v),) * 2).tocsr()
    W = ((W + W.T) > 0).astype(np.float32)
    W = (diags(1 / np.maximum(np.asarray(W.sum(1)).ravel(), 1)) @ W).astype(np.float32).tocsr()
    step = float(((v[e[:, 0]] - v[e[:, 1]]) ** 2).sum(1).mean())
    q = v
    for _ in range(max(1, round(2 * feel ** 2 / step))):
        q = W @ q
    n = np.zeros((len(v), 3))
    c = np.cross(v[f[:, 1]].astype(float) - v[f[:, 0]], v[f[:, 2]].astype(float) - v[f[:, 0]])
    for k in range(3):
        for a in range(3):
            n[:, a] += np.bincount(f[:, k], c[:, a], len(v))
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return np.clip(np.einsum('ij,ij->i', n, v - q) / (.56 * feel), -1, 1).astype(np.float32)


def outward(v, f):
    a = v[f].astype(float) - v.mean(0)
    return v, (f[:, ::-1] if np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() < 0 else f)


def turned(profile, at=(0, 0, 0), axis='x', n=64):
    """A turned part: profile [(along, radius)]. Returns (verts, tris, bend 0)."""
    p = np.asarray(profile, float)
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    A, R = np.repeat(p[:, 0], n), np.repeat(p[:, 1], n)
    c, s = np.tile(np.cos(th), len(p)) * R, np.tile(np.sin(th), len(p)) * R
    v = {'x': np.c_[A, c, s], 'y': np.c_[s, A, c], 'z': np.c_[c, s, A]}[axis] + np.asarray(at, float)
    i, k = np.arange(len(p) - 1)[:, None] * n, np.arange(n)[None]
    k2 = (k + 1) % n
    q = np.stack([i + k, i + k2, i + n + k2, i + n + k], -1).reshape(-1, 4)
    v, f = outward(v.astype(np.float32), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]).astype(np.int32))
    return v, f, np.zeros(len(v), np.float32)


def join(parts):
    V, F, C, o = [], [], [], 0
    for v, f, c in parts:
        V.append(v), F.append(f + o), C.append(c)
        o += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)


def save(path, parts):
    """parts: {name: (verts, tris, bend)}"""
    np.savez(path, **{n + '_' + k: a for n, p in parts.items() for k, a in zip('vfc', p)})
    for n, (v, f, _) in parts.items():
        print('%-9s %8d triangles  x %6.2f..%5.2f  y %5.2f..%4.2f  z %6.2f..%5.2f' % (n, len(f), *np.stack([v.min(0), v.max(0)], 1).ravel()))
    print('all', sum(len(p[1]) for p in parts.values()))
