"""Quicker, wider clay: clay.Clay with a potter's wheel, struck stone, hoops, and lumps that are only worked out where they are.

    from ..mud import Mud, ball
Faces -y, up is +z, in cm, like clay.py."""
import math

import numpy as np

from .clay import Clay

TAU = 2 * math.pi


class Mud(Clay):
    """Clay that only works where the lump is: the same shapes, many times quicker."""

    def near(self, lo, hi, fn, room=.36):
        """fn's shape worked out in a box round it, and `far outside` everywhere else."""
        at = [slice(max(0, int((a - room - q[0]) / self.vox)), max(0, int((b + room - q[0]) / self.vox) + 2)) for a, b, q in zip(lo, hi, (self.x, self.y, self.z))]
        out = np.full(self.F.shape, -1, np.float32)
        if all(q.start < min(q.stop, n) for q, n in zip(at, self.F.shape)):
            sub = Clay.__new__(Clay)
            sub.X, sub.Y, sub.Z = self.X[at[0]], self.Y[:, at[1]], self.Z[:, :, at[2]]
            out[tuple(at)] = fn(sub)
        return out

    def worm(self, P, r):
        P = np.asarray(P, float)
        if np.ndim(r) and len(r) != len(P):                   # a run of sizes not counted out to the points: spread along them
            r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
        return self.near(P.min(0) - np.max(r), P.max(0) + np.max(r), lambda v: Clay.worm(v, P, r))

    def egg(self, c, r, turn=0.0, tip=0.0, yaw=0.0):
        c, R = np.asarray(c, float), (np.asarray(r, float) if not (turn or tip or yaw) else np.full(3, max(r)))
        return self.near(c - R, c + R, lambda v: Clay.egg(v, c, r, turn, tip, yaw))

    def add(self, s, r=0.0):
        if r > 0:                                             # the fillet only where the two are near each other
            k = s > self.F - r
            a, b = self.F[k], s[k]
            h = np.clip(.5 + .5 * (b - a) / r, 0, 1)
            self.F[k] = a * (1 - h) + b * h + r * h * (1 - h)
            return self
        np.maximum(self.F, s, out=self.F)
        return self

    def cut(self, s, r=0.0):
        k = s > -.40
        a, b = self.F[k], -s[k]
        m = np.minimum(a, b)
        if r > 0:
            m = np.where((a < r) & (b < r), r - np.hypot(np.minimum(a - r, 0), np.minimum(b - r, 0)), m)
        self.F[k] = m
        return self

    def lathe(self, prof, c=(0.0, 0.0), axis='z', squash=1.0):
        """Turned on a wheel: prof [(along the axis, radius)], straight between. squash: how much narrower it is in its second way."""
        p = np.asarray(prof, float)
        A, U, V = dict(z=(self.Z, self.X, self.Y), x=(self.X, self.Y, self.Z), y=(self.Y, self.X, self.Z))[axis]
        a = A.ravel()
        r = np.interp(a, p[:, 0], p[:, 1]).astype(np.float32)
        s = np.gradient(r, self.vox)
        k = (r / np.sqrt(1 + np.clip(s, -6, 6) ** 2)).reshape(A.shape)
        w = (1 / np.sqrt(1 + np.clip(s, -6, 6) ** 2)).astype(np.float32).reshape(A.shape)
        d = k - np.hypot(U - np.float32(c[0]), (V - np.float32(c[1])) / squash) * w
        return np.broadcast_to(np.minimum(d, np.minimum(A - p[0, 0], p[-1, 0] - A)), self.F.shape).astype(np.float32)

    def hull(self, P):
        """Flat faces round a handful of points: a stone struck to shape, a crystal, a carved plane."""
        from scipy.spatial import ConvexHull
        out = None
        for a, b, c, d in np.unique(np.round(ConvexHull(np.asarray(P, float)).equations, 5), axis=0):
            q = -(self.X * np.float32(a) + self.Y * np.float32(b) + self.Z * np.float32(c) + np.float32(d))
            out = q if out is None else np.minimum(out, q)
        return np.broadcast_to(out, self.F.shape).astype(np.float32)

    def hulls(self, P):
        P = np.asarray(P, float)
        return np.maximum(self.hull(P), self.hull(P * (-1, 1, 1)))

    def hoop(self, c, R, r, axis='y', squash=1.0, part=(0.0, 1.0)):
        """A ring; part: how much of it, from the top, clockwise."""
        t = np.linspace(TAU * part[0], TAU * part[1], 56)
        a, b, o = R * np.sin(t), R * squash * np.cos(t), 0 * t
        return self.worm(np.asarray(c, float) + dict(y=np.c_[a, o, b], z=np.c_[a, -b, o], x=np.c_[o, a, b])[axis], r)


def ball(c, r, n=18):
    t, p = np.linspace(0, math.pi, n), np.linspace(0, TAU, n * 2, endpoint=False)
    v = np.stack([np.outer(np.sin(t), np.cos(p)), np.outer(np.sin(t), np.sin(p)), np.outer(np.cos(t), np.ones(len(p)))], -1).reshape(-1, 3) * r + c
    i, k = np.arange(n - 1)[:, None] * n * 2, np.arange(n * 2)[None]
    q = np.stack([i + k, i + n * 2 + k, i + n * 2 + (k + 1) % (n * 2), i + (k + 1) % (n * 2)], -1).reshape(-1, 4)
    return v.astype(np.float32), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]).astype(np.int32), np.zeros(len(v), np.float32)
