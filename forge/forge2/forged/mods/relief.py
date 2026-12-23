"""A drawing made solid: anything a Board can draw, swelled up into a real relief on a plate. For seals, badges, plaques, bosses.

    b = Board((-2, 2), (-2, 2), 80); draw on it with b.raised
    part = relief(b, outline, thick=.25, high=.22)       faces -y, its back at y = 0"""
import numpy as np
from scipy import ndimage as nd

from ..kit.solids import Vol


def swell(mask, k, full):
    """Height 0..1 of a shape blown up like a cushion: round at its edges, full where it is `full` cm from them. Lines swell less than lumps, as carving does."""
    d = nd.distance_transform_edt(mask > .5) / k
    t = np.clip(d / full, 0, 1)
    return np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))


def relief(b, outline, thick=.25, high=.22, full=.28, rim=0.0, extra=None, vox=.02, round_=.05):
    """b.raised stands up off a plate cut to `outline`; b.cut goes in. extra: a height map (cm, the board's size) added on top."""
    h = swell(b.raised, b.k, full) * high - np.clip(b.cut, 0, 1) * .05
    if rim:
        d = b.inside(outline)
        h = np.maximum(h, np.where(d < rim, np.sqrt(np.clip(1 - (d / rim * 2 - 1) ** 2, 0, 1)) * high * .8, 0))
    if extra is not None:
        h = h + extra
    h = nd.gaussian_filter(h, .010 * b.k)
    v = Vol((b.x0 - .1, b.x1 + .1), (-thick - h.max() - .1, .12), (b.z0 - .1, b.z1 + .1), vox)
    i = np.clip((v.x - b.x0) * b.k, 0, b.w - 1)
    j = np.clip((v.z - b.z0) * b.k, 0, b.h - 1)
    H = nd.map_coordinates(h, np.meshgrid(j, i, indexing='xy')[::1], order=1).reshape(len(v.x), len(v.z)) if False else nd.map_coordinates(h, [np.repeat(j[None], len(i), 0), np.repeat(i[:, None], len(j), 1)], order=1)
    d = v.side(outline)
    top = v.Y + (thick + H[:, None, :])
    v.add(v.meet(v.meet(np.broadcast_to(np.minimum(top, 9), v.F.shape), np.broadcast_to(-v.Y, v.F.shape), .02), np.broadcast_to(d[:, None, :], v.F.shape), round_))
    return v.mesh()
