"""A Grid becomes a game model: one MD3 surface per part, few triangles, all the colour in one small texture.

COLOUR LIVES IN THE TEXTURE. Neighbouring faces join into one rectangle whatever their colours are, and every cell of
that rectangle gets its own texel. (Forge 1 needed a new face for every change of colour.) Each rectangle carries a
one-texel border of its own edge colours, so a filtered or shrunk texture does not bleed a neighbour in.
"""
import math
import struct

import numpy as np
from PIL import Image

from .grid import CELL

LIGHT = {(2, 1): 1.06, (2, -1): 0.74, (1, 1): 0.94, (1, -1): 0.94, (0, 1): 1.0, (0, -1): 0.86}
WOBBLE = 0.05       # each 2 x 2 x 2 block of cells is this much lighter or darker than its neighbours, at most
CREASE = 0.055      # darkening per cell standing over a face: inside corners read as corners


def _rects(m):
    """Cover a 2D mask with rectangles: (u, v, du, dv)."""
    m, out = m.copy(), []
    for u in range(m.shape[0]):
        row = m[u]
        v = 0
        while True:
            nz = np.flatnonzero(row[v:])
            if not len(nz):
                break
            v += nz[0]
            stop = np.flatnonzero(~row[v:])
            dv = stop[0] if len(stop) else len(row) - v
            du = 1
            while u + du < m.shape[0] and m[u + du, v:v + dv].all():
                du += 1
            m[u:u + du, v:v + dv] = False
            out.append((u, v, du, dv))
            v += dv
    return out


def build(g, rigid=()):
    """{part: (verts n x 4 x 3 in cm, normals n x 3, uv n x 4 x 2)}, and the texture.

    rigid: groups of part names that never move against each other; faces between them are left out.
    """
    mate = {}
    for grp in rigid:
        for a in grp:
            mate[a] = set(grp)
    P = np.pad(g.part, 1)
    quads, tiles, tile_id = {}, [], {}
    blk = [(np.arange(n) + g.lo[a]) // 2 for a, n in enumerate(g.part.shape)]
    h = (blk[0][:, None, None] * 73856093) ^ (blk[1][None, :, None] * 19349663) ^ (blk[2][None, None, :] * 83492791)
    wob = 1 + WOBBLE * ((((h ^ (h >> 13)) * 1274126177 >> 8) & 255) / 127.5 - 1)
    for name in g.parts():
        i = g.names.index(name)
        same = np.isin(P, [g.names.index(n) for n in mate.get(name, {name}) if n in g.names])
        mine = P == i
        for ax in range(3):
            u, v = [a for a in range(3) if a != ax]
            for sg in (1, -1):
                over = np.roll(same, -sg, ax)
                face = (mine & ~over)[1:-1, 1:-1, 1:-1]
                if not face.any():
                    continue
                near = sum(np.roll(over, (a, b), (u, v)).astype(np.int8) for a in (-1, 0, 1) for b in (-1, 0, 1)
                           if a or b)[1:-1, 1:-1, 1:-1]
                k = LIGHT[(ax, sg)] * wob * (1 - CREASE * near)
                for s in np.flatnonzero(face.any((u, v))):
                    m = np.take(face, s, ax)
                    c = np.clip(np.take(g.rgb, s, ax) * np.take(k, s, ax)[..., None], 0, 255).astype(np.uint8)
                    for a, b, da, db in _rects(m):
                        t = c[a:a + da, b:b + db]
                        key = (da, db, t.tobytes())
                        if key not in tile_id:
                            tile_id[key] = len(tiles)
                            tiles.append(t)
                        q = np.zeros((4, 3))
                        q[:, ax] = s + (sg > 0)
                        q[:, u] = [a, a + da, a + da, a]
                        q[:, v] = [b, b, b + db, b + db]
                        n = np.zeros(3)
                        n[ax] = sg
                        flip = np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n) < 0
                        quads.setdefault(name, []).append((q, n, tile_id[key], flip))
    # ---- pack the tiles, tallest first, in rows
    order = sorted(range(len(tiles)), key=lambda t: (-tiles[t].shape[1], -tiles[t].shape[0]))
    area = sum((t.shape[0] + 2) * (t.shape[1] + 2) for t in tiles)
    wide = 64
    while True:
        at, x, y, row, fits = {}, 0, 0, 0, True
        for t in order:
            w, hh = tiles[t].shape[0] + 2, tiles[t].shape[1] + 2
            if w > wide:
                fits = False
                break
            if x + w > wide:
                x, y, row = 0, y + row, 0
            at[t] = (x, y)
            x, row = x + w, max(row, hh)
        tall = y + row
        if fits and wide * wide >= area and tall <= wide:
            break
        wide *= 2
    hgt = 64
    while hgt < tall:
        hgt *= 2
    tex = np.zeros((hgt, wide, 3), np.uint8)
    for t, (x, y) in at.items():
        p = np.pad(tiles[t], ((1, 1), (1, 1), (0, 0)), mode='edge').transpose(1, 0, 2)
        tex[y:y + p.shape[0], x:x + p.shape[1]] = p
    out = {}
    for name, qs in quads.items():
        V, N, UV = [], [], []
        for q, n, t, flip in qs:
            (x, y), (da, db) = at[t], tiles[t].shape[:2]
            uv = np.array([(x + 1, y + 1), (x + 1 + da, y + 1), (x + 1 + da, y + 1 + db), (x + 1, y + 1 + db)]) / (wide, hgt)
            if flip:
                q, uv = q[::-1], uv[::-1]
            V.append((q + g.lo) * CELL)
            N.append(n)
            UV.append(uv)
        out[name] = (np.array(V), np.array(N), np.array(UV))
    return out, tex


def _latlng(n):
    x, y, z = n
    if abs(x) < 1e-9 and abs(y) < 1e-9:
        return 0 if z > 0 else 128 << 8
    lat = int(round(math.atan2(y, x) * 255 / (2 * math.pi))) & 255
    lng = int(round(math.acos(max(-1, min(1, z))) * 255 / (2 * math.pi))) & 255
    return lat << 8 | lng


def write_md3(path, surfaces, shader):
    """surfaces: [(name, verts [frames x quads x 4 x 3], normals [frames x quads x 3], uv [quads x 4 x 2])], cm."""
    blobs = []
    allv = np.concatenate([s[1].reshape(-1, 3) for s in surfaces])
    if np.abs(allv).max() * 64 > 32767:
        raise ValueError('%s: too big for an MD3' % path)
    nf = surfaces[0][1].shape[0]
    for name, V, N, UV in surfaces:
        nq = V.shape[1]
        base = np.arange(nq)[:, None] * 4
        # MD3 winds its triangles clockwise seen from outside
        tri = np.concatenate([base + [0, 2, 1], base + [0, 3, 2]], 1).astype('<i4')
        rec = np.zeros((nf, nq, 4), dtype=[('p', '<i2', 3), ('n', '<u2')])
        rec['p'] = np.round(V * 64)
        rec['n'] = np.array([[_latlng(n) for n in fr] for fr in N])[:, :, None]
        st = UV.astype('<f4').tobytes()
        o_tri = 108
        o_sh = o_tri + tri.nbytes
        o_st = o_sh + 68
        o_xyz = o_st + len(st)
        end = o_xyz + rec.nbytes
        blobs.append(b'IDP3' + name.encode()[:63].ljust(64, b'\0')
                     + struct.pack('<10i', 0, nf, 1, nq * 4, nq * 2, o_tri, o_sh, o_st, o_xyz, end)
                     + tri.tobytes() + shader.encode()[:63].ljust(64, b'\0') + struct.pack('<i', 0) + st + rec.tobytes())
    _write(path, blobs, nf, allv)
    return sum(s[1].shape[1] * 2 for s in surfaces)


def write_md3_tris(path, surfaces, shader):
    """Like write_md3 for ordinary triangle meshes: [(name, verts [frames x n x 3], normals [frames x n x 3], uv [n x 2],
    triangles [m x 3], counter-clockwise seen from outside)]."""
    blobs = []
    allv = np.concatenate([s[1].reshape(-1, 3) for s in surfaces])
    nf = surfaces[0][1].shape[0]
    for name, V, N, UV, T in surfaces:
        tri = np.asarray(T)[:, ::-1].astype('<i4')
        rec = np.zeros((nf, V.shape[1]), dtype=[('p', '<i2', 3), ('n', '<u2')])
        rec['p'] = np.round(V * 64)
        rec['n'] = np.array([[_latlng(n) for n in fr] for fr in N])
        st = np.asarray(UV).astype('<f4').tobytes()
        o_sh = 108 + tri.nbytes
        o_st = o_sh + 68
        o_xyz = o_st + len(st)
        end = o_xyz + rec.nbytes
        blobs.append(b'IDP3' + name.encode()[:63].ljust(64, b'\0')
                     + struct.pack('<10i', 0, nf, 1, V.shape[1], len(tri), 108, o_sh, o_st, o_xyz, end)
                     + tri.tobytes() + shader.encode()[:63].ljust(64, b'\0') + struct.pack('<i', 0) + st + rec.tobytes())
    _write(path, blobs, nf, allv)
    return sum(len(s[4]) for s in surfaces)


def _write(path, blobs, nf, allv):
    o_surf = 108 + 56 * nf
    lo, hi = allv.min(0), allv.max(0)
    head = b'IDP3' + struct.pack('<i', 15) + b'forge2'.ljust(64, b'\0') + struct.pack(
        '<9i', 0, nf, 0, len(blobs), 0, 108, o_surf, o_surf, o_surf + sum(map(len, blobs)))
    fr = b''.join(struct.pack('<10f', *lo, *hi, 0, 0, 0, float(np.linalg.norm(np.maximum(abs(lo), abs(hi)))))
                  + (b'f%d' % f).ljust(16, b'\0') for f in range(nf))
    with open(path, 'wb') as fh:
        fh.write(head + fr + b''.join(blobs))


def read_md3(path, frame=0):
    """[(surface name, verts, tris, uv)]: the pictures are drawn from this, so they show the file the game gets."""
    d = open(path, 'rb').read()
    ns, o = struct.unpack_from('<i', d, 84)[0], struct.unpack_from('<i', d, 100)[0]
    out = []
    for _ in range(ns):
        name = d[o + 4:o + 68].split(b'\0')[0].decode()
        _, nf, _, nv, nt, o_tri, _, o_st, o_xyz, end = struct.unpack_from('<10i', d, o + 68)
        tri = np.frombuffer(d, '<i4', nt * 3, o + o_tri).reshape(-1, 3)
        uv = np.frombuffer(d, '<f4', nv * 2, o + o_st).reshape(-1, 2)
        xyz = np.frombuffer(d, '<i2', nv * 4, o + o_xyz + min(frame, nf - 1) * nv * 8).reshape(-1, 4)[:, :3] / 64.0
        out.append((name, xyz, tri, uv))
        o += end
    return out


def save_texture(path, tex):
    Image.fromarray(tex).save(path)
