"""Everything of VoxelPlus is made of cubes, so its kit is too. Shape a thing with Mud at vox=CELL (one point a cube), say which cubes are which colour, and get a mesh a colour:
each cube has its edges broken and touches its neighbours, so there is a groove round every one and light catches each. What no eye could reach is not made.

    v = Mud((-2, 2), (-1, 1), (-2, 2), CELL);  v.add(...);  v.cut(...)
    cubes(v, white=None, red=v.Z > 1)          {colour: (v, f, bends)}: a later colour takes cubes from an earlier one; None: all that is there
The bends of a cube are one number for the whole cube: its own shade. materials.py reads it."""
import itertools

import numpy as np

CELL = .20


def _cube(d):
    """One cube of side 1 about 0, its edges cut off by d: 24 corners, 44 triangles, all facing out, and for each which of the six faces (x-, x+, y-, y+, z-, z+) must be open for it to be seen."""
    P, at, S = [], {}, []
    side = lambda a, q: 1 << (2 * a + (q > 0))
    for s in itertools.product((-1, 1), repeat=3):
        for a in range(3):
            p = [.5 * q * (1 if i == a else 1 - 2 * d) for i, q in enumerate(s)]
            at[s, a] = len(P)
            P.append(p)
    F = []
    for a in range(3):                                                       # faces
        b, c = (a + 1) % 3, (a + 2) % 3
        for q in (-1, 1):
            k = lambda u, w: at[tuple({a: q, b: u, c: w}[i] for i in range(3)), a]
            F += [(k(-1, -1), k(1, -1), k(1, 1)), (k(-1, -1), k(1, 1), k(-1, 1))]
            S += [side(a, q)] * 2
        for u, w in itertools.product((-1, 1), repeat=2):                    # the edge along a, between the faces b and c
            k = lambda q, face: at[tuple({a: q, b: u, c: w}[i] for i in range(3)), face]
            F += [(k(-1, b), k(1, b), k(1, c)), (k(-1, b), k(1, c), k(-1, c))]
            S += [side(b, u) | side(c, w)] * 2
    F += [tuple(at[s, a] for a in range(3)) for s in itertools.product((-1, 1), repeat=3)]
    S += [sum(side(a, s[a]) for a in range(3)) for s in itertools.product((-1, 1), repeat=3)]
    P, F = np.array(P, float), np.array(F)
    n = np.einsum('ij,ij->i', np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), P[F].mean(1))
    F[n < 0] = F[n < 0][:, ::-1]
    return P, F, np.array(S)


def mesh(full, origin, cell, only=None, d=.09, seed=1, uneven=.35):
    """full: which cubes are there. only: which of them to make (the rest still hide the faces they touch)."""
    p = np.pad(full, 1)
    open_ = sum((~np.roll(p, s, a)).astype(int) << (2 * a + (s < 0)) for a in range(3) for s in (1, -1))[1:-1, 1:-1, 1:-1]
    I = np.argwhere(full & (open_ > 0) & (True if only is None else only))
    P, F, S = _cube(d)
    rng = np.random.default_rng(seed)
    v = (I[:, None] + P[None]).reshape(-1, 3) * cell + np.asarray(origin, float)
    f = (F[None] + np.arange(len(I))[:, None, None] * len(P)).reshape(-1, 3)
    # flat, however it is lit: no two triangles that face apart share a corner
    seen = (open_[tuple(I.T)][:, None] & S[None]) > 0
    c = np.repeat(np.repeat(rng.normal(0, uneven, len(I)).clip(-1, 1), len(F)).reshape(seen.shape)[seen], 3)
    f = f[seen.ravel()]
    v, f = v[f.ravel()], np.arange(f.size).reshape(-1, 3)
    return v.astype(np.float32), f.astype(np.int32), c.astype(np.float32)


def cubes(v, seed=1, **colours):
    full = v.F > 0
    own = np.full(full.shape, -1, int)
    for k, m in enumerate(colours.values()):
        own[full & (np.broadcast_to(True if m is None else (m > 0 if getattr(m, 'dtype', None) == np.float32 else m), full.shape))] = k
    o = (v.x[0], v.y[0], v.z[0])
    out = {n: mesh(full, o, v.vox, own == k, seed=seed + k) for k, n in enumerate(colours) if (full & (own == k)).any()}
    return {n: m for n, m in out.items() if len(m[1])}                       # not one with every cube buried
