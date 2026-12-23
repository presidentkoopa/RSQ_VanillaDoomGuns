"""Clay that also turns: a lathe whose bores are really bored, a way to work on one small spot, laid rope, balls. For the mods' own parts.py files."""
import math

import numpy as np

from ..kit.bin import tube
from ..kit.solids import join
from .clay import Clay

LIN = np.linspace


class Lathe(Clay):
    def spin(self, P, axis='x', at=(0, 0, 0)):
        """Turned on a lathe: P is a shut outline of (along, radius). A tube's outline goes out along its skin and back along its bore, so its hole is a hole."""
        i = 'xyz'.index(axis)
        A, al, s = (self.X, self.Y, self.Z), (self.x, self.y, self.z)[i] - at[i], .5 * self.vox
        j, k = [q for q in range(3) if q != i]
        R = np.hypot(A[j] - np.float32(at[j]), A[k] - np.float32(at[k]))
        P = np.asarray(P, float)
        r = np.arange(0, max(P[:, 1].max(), 0) + .6, s)
        near, inside = np.full((len(al), len(r)), 99.0), np.zeros((len(al), len(r)), bool)
        for (x0, r0), (x1, r1) in zip(P, np.roll(P, -1, 0)):                                       # how far each point is from each side of the outline, and whether it is in it
            u, w = al[:, None] - x0, r[None] - r0
            dx, dr = x1 - x0, r1 - r0
            if r0 > 1e-6 or r1 > 1e-6:                                                             # (the axis itself is no edge)
                t = np.clip((u * dx + w * dr) / max(dx * dx + dr * dr, 1e-12), 0, 1)
                near = np.minimum(near, np.hypot(u - t * dx, w - t * dr))
            up = (r0 > r[None]) != (r1 > r[None])
            inside ^= np.broadcast_to(up, inside.shape) & (al[:, None] < x0 + (r[None] - r0) * dx / (dr if dr else 1e-12))
        d = np.where(inside, near, -near)
        out = np.empty(self.F.shape, np.float32)
        q = np.minimum(np.squeeze(R, i) / s, len(r) - 1.001)
        f = q.astype(int)
        w = (q - f).astype(np.float32)
        for n in range(len(al)):
            out[tuple(n if e == i else slice(None) for e in range(3))] = d[n][f] * (1 - w) + d[n][f + 1] * w
        return out

    def near(self, c, r, do):
        """Work on only what is within r of c: do(a small Vol cut out of this one). For the hundredth rivet."""
        sl, sub = [], object.__new__(type(self))
        for a, q in zip((self.x, self.y, self.z), c):
            i, j = np.searchsorted(a, (q - r, q + r))
            if j - i < 2:
                return self
            sl.append(slice(i, j))
        sub.vox, sub.F = self.vox, self.F[tuple(sl)]
        sub.x, sub.y, sub.z = self.x[sl[0]], self.y[sl[1]], self.z[sl[2]]
        sub.X, sub.Y, sub.Z = sub.x[:, None, None], sub.y[None, :, None], sub.z[None, None, :]
        do(sub)
        self.F[tuple(sl)] = sub.F
        return self


def _lay(P, L, r, twist, strands, step=.12):
    n = max(8, int(L[-1] / (r * step * 3)))
    s = LIN(0, L[-1], n)
    Q = np.c_[[np.interp(s, L, P[:, k]) for k in range(3)]].T
    T = np.gradient(Q, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    N = np.empty_like(T)
    u = np.cross(T[0], (0, 0, 1.0) if abs(T[0][2]) < .9 else (1.0, 0, 0))
    for i in range(n):
        u = u - T[i] * (u @ T[i])
        u /= max(np.linalg.norm(u), 1e-9)
        N[i] = u
    B = np.cross(T, N)
    out = []
    for k in range(strands):
        a = s / r * 2 * math.pi / (twist * 2.2) + 2 * math.pi * k / strands
        out.append(Q + (N * np.cos(a)[:, None] + B * np.sin(a)[:, None]) * r * .50)
    return out


def rope(P, r=.2, twist=3.2, strands=3, m=9):
    """A laid rope along any line of points: three strands, each round the others."""
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return join([tube(q, r * .56, m) for q in _lay(P, L, r, twist, strands)])


def ball(c, r, n=24):
    t = LIN(0, math.pi, n)
    a = LIN(0, 2 * math.pi, 2 * n, endpoint=False)
    v = np.array([(c[0] + r * math.sin(p) * math.cos(q), c[1] + r * math.sin(p) * math.sin(q), c[2] + r * math.cos(p)) for p in t for q in a], np.float32)
    i, k = np.arange(n - 1)[:, None] * 2 * n, np.arange(2 * n)[None]
    q = np.stack([i + k, i + 2 * n + k, i + 2 * n + (k + 1) % (2 * n), i + (k + 1) % (2 * n)], -1).reshape(-1, 4)
    return v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]).astype(np.int32), np.zeros(len(v), np.float32)
