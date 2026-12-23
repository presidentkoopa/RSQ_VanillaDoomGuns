"""Shapes that every mod's parts.py needs and no mod owns: a ball, a ring with a real hole, a cut stone, a plate from a drawing, letters standing up."""
import math

import cv2
import numpy as np

from ..kit.bin import at, tube
from ..kit.ornament import Board
from ..kit.solids import join, outward, spline, turned
from .clay import Clay
from .relief import relief

C3 = lambda *P: spline(np.asarray(P, float), 7)
circle = lambda r, n=64, c=(0, 0): [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def ball(c, r, n=26):
    t = np.linspace(0, math.pi, n)
    return turned([(c[0] - r * math.cos(a), r * math.sin(a)) for a in t], at=(0, c[1], c[2]), n=n * 2)


def balls(cs, r, n=14):
    return join([ball(c, r, n) for c in cs])


def bush(profile, axis='x', to=(0, 0, 0), n=72):
    """Turned, with a real hole: profile is a shut loop of (along, radius) that never touches the middle."""
    p = np.asarray(profile, float)
    p = np.vstack([p, p[:1]])
    v, f, b = turned(p, to, axis, n)
    x = v[f].astype(float)                                                  # which way is out is asked of its volume, not of its middle
    if np.einsum('ij,ij->i', x[:, 0], np.cross(x[:, 1], x[:, 2])).sum() < 0:
        f = f[:, ::-1]
    return v, np.ascontiguousarray(f), b


def stone(v, planes, c=(0, 0, 0), r=.02):
    """A cut stone or a crystal: inside every plane (which way it faces, how far out)."""
    out = None
    for n, d in planes:
        n = np.asarray(n, float) / np.linalg.norm(n)
        a = np.broadcast_to(np.float32(d) - ((v.X - np.float32(c[0])) * np.float32(n[0]) + (v.Y - np.float32(c[1])) * np.float32(n[1]) + (v.Z - np.float32(c[2])) * np.float32(n[2])), v.F.shape)
        out = a if out is None else v.meet(out, a, r)
    return out


def crystal(v, a, b, r, sides=6, tip=.35, turn=0.0, tail=.12, round_=.015):
    """A crystal grown from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    u = (b - a) / L
    p = np.cross(u, (0, 1.0, 0) if abs(u[1]) < .9 else (1.0, 0, 0))
    p /= np.linalg.norm(p)
    q = np.cross(u, p)
    P = []
    for k in range(sides):
        t = 2 * math.pi * k / sides + turn
        n = p * math.cos(t) + q * math.sin(t)
        P += [(n, r * (1 + .06 * (k % 2)))]
        s = r / (tip * L)                                                   # the point: planes that lean in to meet at b
        m = (n + u * s) / math.sqrt(1 + s * s)
        P += [(m, float(m @ (b - a)) * (1 + .02 * (k % 3)))]
        s = r / (tail * L)
        m = (n - u * s) / math.sqrt(1 + s * s)
        P += [(m, .55 * r)]
    return stone(v, P, a, round_)


def outline(b, m, shut=9):
    """The outside of a drawing (a mask), as an outline for relief()."""
    m = cv2.morphologyEx((np.asarray(m) > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((shut, shut), np.uint8))
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
    return np.c_[c[:, 0] / b.k + b.x0, c[:, 1] / b.k + b.z0]


def drawn(draw, half=2.2, plate=None, thick=.18, high=.22, full=.24, rim=0.0, extra=None, vox=.024, dots=90, round_=.04, tall=None):
    """A drawing (draw(board)) made solid. plate: its outline; none: cut out round the drawing itself."""
    b = Board((-half, half), (-(tall or half), tall or half), dots)
    draw(b)
    return relief(b, plate if plate is not None else outline(b, b.raised), thick, high, full=full, rim=rim, extra=extra, vox=vox, round_=round_)


def arc(r, a0, a1, n=40, y=0.0, c=(0, 0)):
    t = np.radians(np.linspace(a0, a1, n))
    return np.c_[c[0] + r * np.cos(t), 0 * t + y, c[1] + r * np.sin(t)]


def coil(r, x0, x1, turns, n=28):
    """A line wound round the x axis; r a number or one at each end."""
    t = np.linspace(0, 1, int(turns * n))
    a = 2 * math.pi * turns * t
    R = np.interp(t, np.linspace(0, 1, np.size(r)), np.atleast_1d(r))
    return np.c_[x0 + (x1 - x0) * t, R * np.cos(a), R * np.sin(a)]


def fret(draw, half, thick=.16, y=0.0, vox=.026, edge=.04, tall=None, dots=70, more=None):
    """Sawn out of plate: a drawing (draw(board, mask)), holes and all. more(v): anything else on the same piece."""
    b = Board((-half, half), (-(tall or half), tall or half), dots)
    m = np.zeros((b.h, b.w), np.uint8)
    draw(b, m)
    a = m > 127
    from scipy import ndimage as nd

    from .mud import Mud
    d = (nd.distance_transform_edt(a) - nd.distance_transform_edt(~a)) / b.k
    v = Mud((-half, half), (y - thick - .5, y + thick + .5), (b.z0, b.z1), vox)
    i, j = np.clip((v.x - b.x0) * b.k - .5, 0, b.w - 1), np.clip((v.z - b.z0) * b.k - .5, 0, b.h - 1)
    d = nd.map_coordinates(d, np.meshgrid(j, i, indexing='xy'), order=1).astype(np.float32)
    v.add(v.plate(d, thick, edge, y=y))
    if more:
        more(v)
    return v.mesh()


def rough(v, seed, by=.022, s=(2.0, 5.0)):
    """Hammered, windworn, cast in dirt: lumps over everything the clay holds so far. s: how wide the lumps are, in cells."""
    from scipy import ndimage as nd
    g = np.random.default_rng(seed).normal(0, 1, v.F.shape).astype(np.float32)
    v.F = v.F + sum(q / q.std() for q in (nd.gaussian_filter(g, k) for k in s)) / len(s) * by
    return v


def slab(x, y, z, r=.03, vox=.026):
    """One plain block, edges rounded to r."""
    from .mud import Mud
    v = Mud((x[0] - .1, x[1] + .1), (y[0] - .1, y[1] + .1), (z[0] - .1, z[1] + .1), vox)
    return v.add(v.box(x, y, z, r)).mesh()


def flame(c, r, tall, n=26, lean=.26):
    """A flame standing at c."""
    v, f, b = turned([(z * tall, q * r) for z, q in spline(np.array([(0, 0), (.06, .60), (.20, 1.0), (.38, .82), (.58, .44), (.80, .16), (1.0, .012)]), 5)], (0, 0, 0), 'z', n)
    v = v.copy()
    k = v[:, 2] / tall
    v[:, 0] += lean * r * np.sin(k * 5.2) * k
    return v + np.array(c, np.float32), f, b
