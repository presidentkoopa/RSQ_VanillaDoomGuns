"""The game's copy of a forged weapon: each part cut down to its budget, unwrapped by rule onto one shared picture.

    python -m forge2.forged.kit.low <weapon folder>        parts.npz + weapon.json  ->  low.npz

The rule: every face is seen straight on along one of the six axes, the one it faces most, so flat sides and anything written on them stay
true and to scale. Faces of a kind that touch are one piece; a crumb joins the piece beside it. The pieces are packed side by side.

A weapon drawn on a board can lay its picture out itself, so an engraved face stays one piece. weapon.json then has
    "low": {"across": cm of surface across the picture,
            "flat":  {part: [x0, x1, z0, z1, [x, y of its front], [x, y of its back]]},      seen straight on, the back mirrored
            "round": {part: [x, y, width, height, z0, z1]}}                                   unrolled round z
which is how the seven Castlevania weapons do it.

Two things a weapon may say for itself, so that the picture goes where it is looked at:
    "same": {part: [another part, [9 numbers, a turn, row by row], [x, y, z]]}  in weapon.json: this part is that one turned and moved, and wears its piece of the picture (seven shells, one picture)
    dim(part, places) in weapon.py                                               how much of its due each place gets, 1 or less: the inside of a barrel wants little"""
import json
import os
import sys
import time

import bpy
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

AX = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
UV = [((0, 1, 0), (0, 0, 1)), ((0, -1, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1)), ((1, 0, 0), (0, 0, 1)), ((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, -1, 0))]


def cut(v, f, n):
    me = bpy.data.meshes.new('m')
    me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(f).tolist())
    o = bpy.data.objects.new('m', me)
    bpy.context.scene.collection.objects.link(o)
    if n and len(f) > n:
        d = o.modifiers.new('d', 'DECIMATE')
        d.ratio, d.use_collapse_triangulate = n / len(f), True
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', a)
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get('vertices', t)
    bpy.data.objects.remove(o)
    return a.reshape(-1, 3), t.reshape(-1, 3)


def edges(f):
    """Pairs of faces that share an edge."""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    who = np.tile(np.arange(len(f)), 3)
    k = e[:, 0].astype(np.int64) * (f.max() + 1) + e[:, 1]
    o = np.argsort(k, kind='stable')
    k, who = k[o], who[o]
    s = np.flatnonzero(k[1:] == k[:-1])
    return np.c_[who[s], who[s + 1]]


def pieces(v, f, crumb):
    """Which way each face is seen, and which piece it belongs to."""
    p = v[f].astype(float)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(2 * area[:, None], 1e-12)
    E = edges(f)
    dot = n @ AX.T
    dot[:, 2:4] += .12                                       # the sides, where it is looked at most, win a tie
    way = np.argmax(dot, 1)
    for _ in range(12):
        same = way[E[:, 0]] == way[E[:, 1]]
        g = E[same]
        c = connected_components(coo_matrix((np.ones(len(g)), (g[:, 0], g[:, 1])), (len(f),) * 2), directed=False)[1]
        big = np.bincount(c, area)
        small = big[c] < crumb
        if not small.any():
            break
        x = E[~same]
        x = np.r_[x, x[:, ::-1]]
        x = x[small[x[:, 0]]]
        ok = np.einsum('ij,ij->i', n[x[:, 0]], AX[way[x[:, 1]]]) > .17
        x = x[ok & (big[c[x[:, 1]]] > big[c[x[:, 0]]])]
        if not len(x):
            break
        x = x[np.argsort(big[c[x[:, 1]]], kind='stable')]
        way[x[:, 0]] = way[x[:, 1]]
    g = E[way[E[:, 0]] == way[E[:, 1]]]
    return way, connected_components(coo_matrix((np.ones(len(g)), (g[:, 0], g[:, 1])), (len(f),) * 2), directed=False)[1], n


def shelve(size, gap):
    """Rectangles on shelves in the smallest square that takes them. Returns (places, side, turned)."""
    turn = size[:, 1] > size[:, 0]
    s = np.where(turn[:, None], size[:, ::-1], size) + gap
    o = np.argsort(-s[:, 1], kind='stable')
    side = max(np.sqrt(s.prod(1).sum()) * 1.02, s.max())
    while True:
        at, shelves, y = np.zeros_like(s), [], 0.0           # a shelf: [y, height, x used]
        for i in o:
            for h in shelves:
                if h[2] + s[i, 0] <= side and s[i, 1] <= h[1]:
                    break
            else:
                h = [y, s[i, 1], 0.0]
                shelves.append(h)
                y += s[i, 1]
            at[i] = h[2], h[0]
            h[2] += s[i, 0]
        if y <= side:
            return at + gap / 2, side, turn
        side *= 1.02


def by_table(made, P, T):
    Q, Z = 1 / T['across'], {}
    for name, (_, budget) in made.items():
        v, f = cut(P[name + '_v'], P[name + '_f'], budget)
        p = v[f]
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        if name in T.get('flat', {}):
            xa, xb, za, _, (fx, fy), (bx, by) = T['flat'][name]
            s = n[:, 1] > 0
            uv = np.stack([(p[..., 0] - xa) + fx, (p[..., 2] - za) + fy], -1)
            uv[s] = np.stack([(xb - p[s][..., 0]) + bx, (p[s][..., 2] - za) + by], -1)
        else:
            x, y, w, h, za, zb = T['round'][name]
            th = np.arctan2(p[..., 1], p[..., 0]) / (2 * np.pi) % 1.0
            far = (th.max(1) - th.min(1)) > .5
            th[far] = np.where(th[far] < .5, th[far] + 1, th[far])
            uv = np.stack([x + th / 1.03 * w, y + (p[..., 2] - za) / (zb - za) * h], -1)
        me = bpy.data.meshes.new(name)
        me.from_pydata(v.astype(float).tolist(), [], f.tolist())
        me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
        me.set_sharp_from_angle(angle=np.radians(38))
        cn = np.empty(len(me.loops) * 3, np.float32)
        me.corner_normals.foreach_get('vector', cn)
        lo, hi = (uv * Q).min((0, 1)), (uv * Q).max((0, 1))
        if lo.min() < 0 or hi.max() > 1:
            print('LOW %s runs off the picture: %s to %s' % (name, lo.round(3), hi.round(3)))
        Z.update({name + '_v': v, name + '_f': f, name + '_uv': (uv * Q).astype(np.float32), name + '_n': cn.reshape(-1, 3, 3)})
        if name + '_c' in P.files:
            Z[name + '_c'] = P[name + '_c'][cKDTree(P[name + '_v']).query(v)[1]]
        print('%-9s %7d triangles' % (name, len(f)))
    return Z


def main(job):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = json.load(open(os.path.join(job, 'weapon.json')))
    made = spec['parts']
    P = np.load(os.path.join(job, 'parts.npz'))
    if 'low' in spec:
        Z = by_table(made, P, spec['low'])
        np.savez(os.path.join(job, 'low.npz'), **Z)
        print('LOW done: %d triangles, laid out by weapon.json, %.0f dots a cm at 4096, %.0f s' % (sum(len(Z[n + '_f']) for n in made), 4096 / spec['low']['across'], time.time() - t0))
        return
    out, rect, back, same, dim = {}, [], [], spec.get('same', {}), None
    if os.path.exists(os.path.join(job, 'weapon.py')):
        import importlib.util
        u = importlib.util.spec_from_file_location('weapon_of_low', os.path.join(job, 'weapon.py'))
        w = importlib.util.module_from_spec(u)
        u.loader.exec_module(w)
        dim = getattr(w, 'dim', None)
    for name, (_, budget) in made.items():
        if name in same:
            continue
        v, f = cut(P[name + '_v'], P[name + '_f'], budget)
        f = f[np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-9]
        way, piece, n = pieces(v, f, .02)
        bend = P[name + '_c'][cKDTree(P[name + '_v']).query(v)[1]]
        uv = np.zeros((len(f), 3, 2))
        for k in range(6):
            m = way == k
            uv[m] = np.stack([v[f[m]] @ np.array(UV[k][0], float), v[f[m]] @ np.array(UV[k][1], float)], -1)
        order = np.argsort(piece, kind='stable')
        ends = np.flatnonzero(np.r_[True, piece[order][1:] != piece[order][:-1], True])
        for a, b in zip(ends, ends[1:]):
            q = order[a:b]
            lo = uv[q].min((0, 1))
            uv[q] -= lo
            if dim is not None:
                uv[q] *= float(np.median(dim(name, v[f[q]].mean(1))))
            rect.append(uv[q].max((0, 1)))
            back.append((name, q))
        me = bpy.data.meshes.new(name)
        me.from_pydata(v.astype(float).tolist(), [], f.tolist())
        me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
        me.set_sharp_from_angle(angle=np.radians(40))
        cn = np.empty(len(me.loops) * 3, np.float32)
        me.corner_normals.foreach_get('vector', cn)
        out[name] = [v, f, uv, cn.reshape(-1, 3, 3), bend]
    at, side, turn = shelve(np.array(rect), .045)
    for (name, q), a, r, tr in zip(back, at, rect, turn):
        u = out[name][2][q]
        if tr:
            u = np.stack([u[..., 1], r[0] - u[..., 0]], -1)
        out[name][2][q] = u + a
    Z = {}
    for name, (v, f, uv, cn, bend) in out.items():
        uv = uv / side
        uv[..., 1] = 1 - uv[..., 1]                          # the picture's rows run down
        Z.update({name + '_v': v, name + '_f': f, name + '_uv': uv.astype(np.float32), name + '_n': cn, name + '_c': bend})
        print('%-9s %7d triangles' % (name, len(f)))
    for name, (of, turn_, to) in same.items():
        R = np.array(turn_, float).reshape(3, 3)
        Z.update({name + '_v': (out[of][0] @ R.T + to).astype(np.float32), name + '_f': out[of][1], name + '_uv': Z[of + '_uv'], name + '_n': (out[of][3] @ R.T).astype(np.float32), name + '_c': out[of][4]})
    np.savez(os.path.join(job, 'low.npz'), **Z)
    used = sum(a * b for a, b in rect) / side ** 2
    print('LOW done: %d triangles, %d pieces, %.1f cm of surface across the picture (%.0f dots a cm at 4096), %.0f%% of it used, %.0f s' % (
        sum(len(o[1]) for o in out.values()), len(rect), side, 4096 / side, used * 100, time.time() - t0))


if __name__ == '__main__':
    main(os.path.abspath(sys.argv[1]))
