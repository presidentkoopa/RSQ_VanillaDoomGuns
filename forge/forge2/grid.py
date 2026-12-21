"""The cube grid: one block of cells, each empty or one colour and one named part. Numpy only, no Blender.

ONE CELL IS 11/64 cm (1.72 mm), CubeKit's half cube. MD3 stores positions in steps of 1/64, so this size lands exactly
on them and every cube comes out the same size in the game (1.7 mm would make cubes of 10 and 11 steps, side by side).

Axes, as every CubeKit gun: x = back to muzzle, y = the gun's LEFT, z = up. Centimetres.
"""
import io
import math
import os
import zipfile

import numpy as np
from PIL import Image
from scipy import ndimage

CELL = 11 / 64
ART = None                  # a mod (.ipk3 / .pk3 / .zip) or a folder that sprites are read from: make.py --art


def art(name):
    """A sprite by its lump name, straight out of the mod. The mod's pictures are never copied into a design's folder."""
    if ART is None:
        raise ValueError('sprite %s is read from the mod itself: give make.py --art <the mod file>' % name)
    if os.path.isdir(ART):
        for r, _, fs in os.walk(ART):
            for f in fs:
                if os.path.splitext(f)[0].upper() == name:
                    return os.path.join(r, f)
    else:
        with zipfile.ZipFile(ART) as z:
            for n in z.namelist():
                if os.path.splitext(os.path.basename(n))[0].upper() == name:
                    return io.BytesIO(z.read(n))
    raise ValueError('no sprite %s in %s' % (name, ART))


class Grid:
    def __init__(self, name, bounds):
        """bounds: (x0, x1, y0, y1, z0, z1) in cm; everything the model will ever hold has to fit."""
        self.name = name
        self.lo = np.array([math.floor(bounds[i] / CELL) for i in (0, 2, 4)])
        hi = np.array([math.ceil(bounds[i] / CELL) for i in (1, 3, 5)])
        self.part = np.zeros(tuple(hi - self.lo), np.uint8)
        self.rgb = np.zeros(self.part.shape + (3,), np.uint8)
        self.names = [None]

    def pid(self, name):
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)

    def parts(self):
        return [n for i, n in enumerate(self.names) if i and (self.part == i).any()]

    def centres(self):
        return [((np.arange(n) + self.lo[a] + 0.5) * CELL) for a, n in enumerate(self.part.shape)]

    def put(self, part, mask, colour, keep=False):
        """Cells of `mask` become `part`. colour: an rgb, or an array of the grid's shape + (3,)."""
        if keep:
            mask = mask & (self.part == 0)
        self.part[mask] = self.pid(part)
        self.rgb[mask] = colour if np.ndim(colour) == 1 else colour[mask]

    def cut(self, mask, only=None):
        self.part[mask if only is None else mask & (self.part == self.pid(only))] = 0

    # ---- shapes, as masks: add them with |, cut with & ~
    def box(self, x0, x1, y0, y1, z0, z1):
        X, Y, Z = np.ix_(*self.centres())
        return (X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (Z > z0) & (Z < z1)

    def rod(self, x0, x1, y, z, r):
        X, Y, Z = np.ix_(*self.centres())
        return (X > x0) & (X < x1) & ((Y - y) ** 2 + (Z - z) ** 2 < r * r)

    def lean(self, mask, z0, per_cm):
        """Shear a mask along x: `per_cm` cm for every cm under z0. A raked grip."""
        out = np.zeros_like(mask)
        for k, z in enumerate(self.centres()[2]):
            out[:, :, k] = np.roll(mask[:, :, k], int(round((z - z0) * per_cm / CELL)), axis=0)
        return out

    def view(self, png, axis, colour_inside=128):
        """Keep only what a second drawing allows: a silhouette seen along `axis` ('x' front, 'z' top), stretched over
        the model's own extent. This is the visual hull: side view AND front view AND top view."""
        a = np.asarray(Image.open(png).convert('RGBA'))[:, :, 3] >= colour_inside
        a = a[np.ix_(a.any(1), a.any(0))]
        used = np.argwhere(self.part)
        lo, hi = used.min(0), used.max(0) + 1
        u, v = (1, 2) if axis == 'x' else (0, 1)
        iu = ((np.arange(lo[u], hi[u]) - lo[u] + 0.5) * a.shape[1] / (hi[u] - lo[u])).astype(int)
        iv = ((np.arange(lo[v], hi[v]) - lo[v] + 0.5) * a.shape[0] / (hi[v] - lo[v])).astype(int)
        keep = np.zeros((self.part.shape[u], self.part.shape[v]), bool)
        # pictures run downward; z and y (left is +) both run up the picture. Seen from the front, +y is on the right.
        keep[lo[u]:hi[u], lo[v]:hi[v]] = a[::-1][np.ix_(iv, iu)].T
        self.part[~(keep[None, :, :] if axis == 'x' else keep[:, :, None]) & np.ones_like(self.part, bool)] = 0

    def solid_at(self, pts):
        """Which of these points (n x 3, cm) are inside a cube."""
        i = np.floor(np.asarray(pts) / CELL).astype(int) - self.lo
        ok = ((i >= 0) & (i < self.part.shape)).all(-1)
        out = np.zeros(ok.shape, bool)
        j = i[ok]
        out[ok] = self.part[j[:, 0], j[:, 1], j[:, 2]] > 0
        return out


def scale2x(a):
    """Pixel-art doubling (edges crisp, diagonals smoothed), as forge_sprite's, on a 2D array of ids."""
    p = np.pad(a, 1, mode='edge')
    A, B, C, D, P = p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1], a
    go = (C != B) & (A != D)
    out = np.empty((a.shape[0] * 2, a.shape[1] * 2), a.dtype)
    out[0::2, 0::2] = np.where(go & (C == A), A, P)
    out[0::2, 1::2] = np.where(go & (A == B), B, P)
    out[1::2, 0::2] = np.where(go & (C == D), C, P)
    out[1::2, 1::2] = np.where(go & (D == B), D, P)
    return out


def _narrow(ids, own, me, f):
    ys, xs = np.nonzero(own == me)
    c = (xs.min() + xs.max()) / 2
    for y in np.unique(ys):
        row = np.nonzero(own[y] == me)[0]
        r_ids, r_own = ids[y].copy(), own[y].copy()
        ids[y, row], own[y, row] = -1, 0
        for x in range(row.min(), row.max() + 1):
            s = int(round(c + (x - c) / f))
            if row.min() <= s <= row.max() and r_own[s] == me:
                ids[y, x], own[y, x] = r_ids[s], me


def from_sprite(name, png, times, parts, pad=1.0, glass=None):
    """A Grid from one side-view sprite. One sprite pixel becomes 2 ** times cells.

    parts: {name: {'rects': [(x0, y0, x1, y1), ...] in sprite pixels (leave out: everything not claimed),
                   'shape': 'round' | 'blade' | 'slab',
                   'half': the most it may stick out each side, cm (round: worked out from its width),
                   'slope': blade: cm of half thickness per cm in from the edge,
                   'steps': blade: thicken in this many steps, not cube by cube (a big blade: far fewer triangles),
                   'bevel': slab: cm of rounded-off edge,
                   'deep': round: depth against width, 1 = truly round,
                   'narrow': make an upright part this much of its drawn width (pixel art draws handles fat),
                   'narrow_z': the same for a part that lies flat}}
    glass: an rgb: holes inside the drawing are filled with it (a see-through bottle).
    Depth comes from how far each cell is from the edge of the drawing, whichever way the part runs, so a slanted
    handle is as round as an upright one.
    """
    im = np.asarray(Image.open(png).convert('RGBA')).astype(np.int64)
    solid = im[:, :, 3] >= 128
    ids = np.where(solid, (im[:, :, 0] << 16) | (im[:, :, 1] << 8) | im[:, :, 2], -1)
    if glass is not None:
        hole = ndimage.binary_fill_holes(solid) & ~solid
        ids[hole] = glass[0] << 16 | glass[1] << 8 | glass[2]
        solid = solid | hole
    own = np.zeros(ids.shape, np.int64)
    order = list(parts)
    rest = [i for i, n in enumerate(order) if not parts[n].get('rects')]
    if rest:
        own[:] = rest[0] + 1
    for i, n in enumerate(order):
        for x0, y0, x1, y1 in parts[n].get('rects', []):
            own[y0:y1, x0:x1] = i + 1
    own[~solid] = 0
    for _ in range(times):
        ids, own = scale2x(ids), scale2x(own)
    own[ids < 0] = 0
    for i, n in enumerate(order):
        if parts[n].get('narrow'):
            _narrow(ids, own, i + 1, parts[n]['narrow'])
        if parts[n].get('narrow_z'):
            _narrow(ids.T, own.T, i + 1, parts[n]['narrow_z'])
    dist = ndimage.distance_transform_edt(np.pad(own > 0, 1))[1:-1, 1:-1] * CELL
    half = np.zeros(own.shape)
    for i, n in enumerate(order):
        p, m = parts[n], own == i + 1
        if not m.any():
            raise ValueError('%s: part %r covers no pixels of %s' % (name, n, png))
        kind = p.get('shape', 'round')
        if kind == 'round':
            R = p.get('half') or ndimage.distance_transform_edt(np.pad(m, 1)).max() * CELL
            d = np.minimum(dist, R)
            h = np.sqrt(np.maximum(0, R * R - (R - d) ** 2)) * p.get('deep', 1.0)
        elif kind == 'blade':
            h = np.minimum(p['half'], CELL * 0.6 + (dist - CELL) * p.get('slope', 0.35))
            if p.get('steps'):
                n_ = p['half'] / p['steps']
                h = np.maximum(np.ceil(h / n_ - 0.35) * n_, CELL * 0.6)
        elif kind == 'slab':
            h = np.minimum(p['half'], p['half'] - p.get('bevel', 0.2) + dist)
        else:
            raise ValueError('%s: part %r has an unknown shape %r' % (name, n, kind))
        half[m] = np.maximum(h[m], CELL)
    H, W = own.shape
    deep = half.max() + pad
    g = Grid(name, (-W * CELL / 2 - pad, W * CELL / 2 + pad, -deep, deep, -pad, H * CELL + pad))
    g.px_cm = CELL * 2 ** times
    xs, yc, zs = g.centres()
    col, row = np.floor(xs / CELL + W / 2).astype(int), H - 1 - np.floor(zs / CELL).astype(int)
    okc, okr = (col >= 0) & (col < W), (row >= 0) & (row < H)
    pick = np.ix_(row[okr], col[okc])
    halfg = np.zeros((len(xs), len(zs)))
    owng, idg = np.zeros(halfg.shape, int), np.zeros(halfg.shape, np.int64)
    sel = np.ix_(okc, okr)
    halfg[sel], owng[sel], idg[sel] = half[pick].T, own[pick].T, np.maximum(ids[pick].T, 0)
    fill = np.abs(yc)[None, :, None] < halfg[:, None, :]
    rgb = np.stack([(idg >> s) & 255 for s in (16, 8, 0)], -1).astype(np.uint8)
    rgb = np.broadcast_to(rgb[:, None], fill.shape + (3,))
    for i, n in enumerate(order):
        g.put(n, fill & (owng == i + 1)[:, None, :], rgb)
    return g


def from_md3(name, surfaces, scale=1.0, hide=()):
    """A Grid from a gun that already exists: [(surface name, verts, tris, uv)] as mesh.read_md3 gives them. Each surface
    becomes a part. The shell is filled in, so it is solid to a hand; colours are not kept (the gun keeps its own model)."""
    use = [(n, V * scale, T) for n, V, T, _ in surfaces if n not in hide and np.ptp(V, 0).max() > 0.01]
    allv = np.concatenate([V for _, V, _ in use])
    lo, hi = allv.min(0) - 1, allv.max(0) + 1
    g = Grid(name, (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    for n, V, T in use:
        pts = []
        for a, b, c in V[T]:                                    # points over every triangle, closer than a cell
            k = max(1, int(math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / (CELL * 0.7))))
            i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij')
            m = i + j <= k
            pts.append(a + np.outer(i[m] / k, b - a) + np.outer(j[m] / k, c - a))
        i = np.floor(np.concatenate(pts) / CELL).astype(int) - g.lo
        shell = np.zeros(g.part.shape, bool)
        shell[tuple(i.T)] = True
        g.put(n, ndimage.binary_fill_holes(shell), (128, 128, 128), keep=True)
    return g
