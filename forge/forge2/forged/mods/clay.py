"""Modelling clay over solids.Vol: lumps, for skulls, faces, horns, wings. Everything here faces -y, up is +z."""
import math

import numpy as np

from ..kit.solids import Vol


class Clay(Vol):
    def egg(self, c, r, turn=0.0, tip=0.0, yaw=0.0):
        """An egg: middle c, half sizes r; turn it round y (degrees, + is its +x end up), tip it round x, yaw it round z."""
        X, Y, Z = np.broadcast_arrays(self.X - np.float32(c[0]), self.Y - np.float32(c[1]), self.Z - np.float32(c[2]))
        a, b, g = (math.radians(q) for q in (turn, tip, yaw))
        X, Z = X * math.cos(a) + Z * math.sin(a), -X * math.sin(a) + Z * math.cos(a)
        Y, Z = Y * math.cos(b) + Z * math.sin(b), -Y * math.sin(b) + Z * math.cos(b)
        X, Y = X * math.cos(g) + Y * math.sin(g), -X * math.sin(g) + Y * math.cos(g)
        k0 = np.sqrt((X / r[0]) ** 2 + (Y / r[1]) ** 2 + (Z / r[2]) ** 2)
        k1 = np.sqrt((X / r[0] ** 2) ** 2 + (Y / r[1] ** 2) ** 2 + (Z / r[2] ** 2) ** 2)
        return (k0 * (1 - k0) / np.maximum(k1, 1e-5)).astype(np.float32)

    def eggs(self, c, r, turn=0.0, tip=0.0, yaw=0.0):
        """One each side."""
        return np.maximum(self.egg(c, r, turn, tip, yaw), self.egg((-c[0], c[1], c[2]), r, -turn, tip, -yaw))

    def worm(self, P, r):
        """A fat line through 3D points; r a number, or one a point."""
        P = np.asarray(P, float)
        R = np.broadcast_to(np.asarray(r, float), len(P))
        out = None
        for a, b, p, q in zip(P, P[1:], R, R[1:]):
            d = b - a
            t = np.clip(((self.X - a[0]) * d[0] + (self.Y - a[1]) * d[1] + (self.Z - a[2]) * d[2]) / max(float(d @ d), 1e-9), 0, 1)
            s = (p + (q - p) * t) - np.sqrt((self.X - a[0] - t * d[0]) ** 2 + (self.Y - a[1] - t * d[1]) ** 2 + (self.Z - a[2] - t * d[2]) ** 2)
            out = s if out is None else np.maximum(out, s)
        return out.astype(np.float32)

    def worms(self, P, r):
        P = np.asarray(P, float)
        return np.maximum(self.worm(P, r), self.worm(P * (-1, 1, 1), r))
