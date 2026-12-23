"""The detailed hand as a game model: a real skinned hand, light enough for a headset, with its detail in one picture.

    python -m forge2.gamehand            (Blender's Python: pip install bpy scipy pillow)   makes hand/game_hand.npz

The mesh is made ONCE: the hand skeleton's own skin, smoothed and sculpted (knuckles, tendons, veins, nails, creases:
examples/detailed_hand/sculpt.py), then thinned to TRIANGLES. Every weapon only poses it (GameHand.pose) with the
finger steps the cube hand's solver found, so both hands hold a thing the same way. The leather bracer is a second
surface with its own picture, so a game that wants a bare arm or a sleeve hides or swaps that one surface.
`forge2/bake.py` paints the light and shadow for each pose.

Hand space, as everywhere: cm, x wrist to middle knuckle, y out of the palm, z little finger to index.
"""
import math
import os

import numpy as np

from . import hand as handmod

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, '..', 'hand', 'game_hand.npz')
TRIANGLES = 7600
KEYS = [None] + [(f, j) for f, _ in handmod.FINGERS for j in range(3)]
WRIST = -9.0                # where the wrist bends


def bend_wrist(p, down=0.0):
    """The forearm turned `down` degrees toward the little finger's side, blended over the wrist."""
    w = np.clip((-7.6 - p[:, 0]) / 3.2, 0, 1)
    w, back = w * w * (3 - 2 * w), 0.0
    if isinstance(down, tuple):                             # and `back` degrees toward the back of the hand
        down, back = down
    a, b = np.radians(down) * w, np.radians(back) * w
    c, s, x = np.cos(a), np.sin(a), p[:, 0] - WRIST
    x, y, z = x * c - p[:, 2] * s, p[:, 1], p[:, 2] * c + x * s
    c, s = np.cos(b), np.sin(b)
    return np.c_[WRIST + x * c - y * s, y * c + x * s, z]


# where a fingerless glove stops: the share of each finger's first two bones it covers
GLOVE = dict(thumb=1.28, index=.80, middle=.84, ring=.82, pinky=.80)


class GameHand:
    """style: 'bare', nothing on it; 'glove', a black fingerless glove; 'dawn', that glove in a herringbone knit with white armour plates on the
    back of the hand and the forearm (Selaco's Dawn, sprites ROR7 E..V); 'bracer', bare with Castlevania's studded bracer and for that set
    ONLY (the owner, 2026-12-22). It is what you get by not asking because that set's own scripts, in another repo, do not ask."""
    def __init__(self, hand, path=FILE, style='bracer'):
        d = np.load(path)
        self.hand, self.style = hand, style
        self.v, self.t, self.uv, self.weld = d['v'], d['t'], d['uv'], d['weld']
        self.bi, self.bw = d['bi'], d['bw']
        self.cv, self.ct, self.cuv, self.cweld = d['cv'], d['ct'], d['cuv'], d['cweld']
        if hand.long != 1:                                      # the skin goes with the bones that carry it
            v = self.v.astype(float)
            self.v = sum(self.bw[:, c:c + 1] * np.array([hand.stretch(p, KEYS[i]) for p, i in zip(v, self.bi[:, c])]) for c in range(self.bi.shape[1]))
        self.glove = np.full(len(self.v), -9.0)                 # cm inside the glove's edge (minus: bare skin)
        self.plates = None
        if style in ('glove', 'dawn'):
            v = self.v.astype(float)
            best = np.full(len(v), 9.0)
            self.glove[:] = 9.0
            for f, _ in handmod.FINGERS:
                j = [hand.joint[(f, 0)], hand.joint[(f, 1)], hand.joint[(f, 2)], hand.open[f]]
                own = np.isin(self.bi[np.arange(len(v)), np.argmax(self.bw, 1)], [KEYS.index((f, k)) for k in range(3)])
                along = np.full(len(v), -9.0)
                gone, near = 0.0, np.full(len(v), 9e9)
                for k in range(3):
                    a, b = j[k], j[k + 1]
                    l = np.linalg.norm(b - a)
                    t = ((v - a) @ (b - a)) / l
                    tc = np.clip(t, 0 if k else -9, l if k < 2 else 9)
                    d2 = np.linalg.norm(v - a - np.outer(tc, (b - a) / l), axis=1)
                    m = d2 < near
                    along[m], near[m] = gone + tc[m], d2[m]
                    gone += l
                g = GLOVE[f]
                L1, L2 = np.linalg.norm(j[1] - j[0]), np.linalg.norm(j[2] - j[1])
                cut = L1 * min(g, 1) + L2 * max(g - 1, 0)
                self.glove[own] = (cut - along)[own]
            n = self.normals(v, self.t, self.weld)
            self.v = v + n * (np.clip(self.glove / .12, 0, 1) * .10)[:, None]
        if style == 'dawn':
            # the bracer's shell without its studs, drawn in close: a cuff with a strap
            keep = self.cuv[self.ct][:, :, 1].min(1) > STUD_UV - 1e-6
            self.ct = self.ct[keep]
            c = self.cv.astype(float)
            ax = c[:, 1:].mean(0)
            r = c[:, 1:] - ax
            c[:, 1:] = ax + r * .93
            self.cv = c
            # the wrist goes in under the sleeve: nothing of it shows through the cloth
            k = np.clip((c[:, 0].max() - .4 - self.v[:, 0]) / 1.0, 0, 1)[:, None]
            rim = np.clip(np.linalg.norm(self.v[:, 1:] - ax, axis=1)[:, None], .1, None)
            room = np.percentile(np.linalg.norm(r, axis=1), 20) * .93 - .25
            self.v[:, 1:] = ax + (self.v[:, 1:] - ax) * (1 + k * (np.minimum(1, room / rim) * .94 - 1))
            self.plates = armour(self)
        if style not in ('bare', 'glove', 'bracer', 'dawn'):
            raise ValueError('no hand style called %r: bare, glove, bracer or dawn' % style)
        self.cuff = ['cuff.png'] if style in ('bracer', 'dawn') else []       # what a model of this hand wears besides its own picture

    def weights(self):
        """vertex x 16: how much each bone moves it (KEYS: the palm, then each finger's three)."""
        W = np.zeros((len(self.v), len(KEYS)))
        for c in range(self.bi.shape[1]):
            np.add.at(W, (np.arange(len(W)), self.bi[:, c]), self.bw[:, c])
        return W / np.maximum(W.sum(1, keepdims=True), 1e-9)

    def skin(self, closed):
        at = self.hand.place(closed)
        R, t = np.array([at[k][0] for k in KEYS]), np.array([at[k][1] for k in KEYS])
        out = np.zeros_like(self.v)
        for c in range(self.bi.shape[1]):
            i = self.bi[:, c]
            out += self.bw[:, c:c + 1] * (np.einsum('vij,vj->vi', R[i], self.v) + t[i])
        return out

    @staticmethod
    def normals(v, t, weld):
        n = np.zeros((weld.max() + 1, 3))
        a, b, c = (v[t[:, k]] for k in range(3))
        f = np.cross(b - a, c - a)
        for k in range(3):
            np.add.at(n, weld[t[:, k]], f)
        n = n[weld]
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

    def pose(self, closed, bend=0.0):
        """[(name, verts, normals, uv, triangles)] in hand space: the hand, and its bracer if it has one."""
        v = bend_wrist(self.skin(closed), bend)
        out = [('hand', v, self.normals(v, self.t, self.weld), self.uv, self.t)]
        if self.cuff:
            c = bend_wrist(self.cv, bend)
            out.append(('cuff', c, self.normals(c, self.ct, self.cweld), self.cuv, self.ct))
        if self.plates:                                         # stiff: they ride the palm and the forearm, they do not bend
            pv, pt, puv = self.plates
            w = bend_wrist(pv, bend)
            out.append(('plate', w, self.normals(w, pt, np.arange(len(w))), puv, pt))
        return out


# Dawn's armour: middle (x, z), half sizes, how square, how thick, how far it stands off, cm in hand space; x runs wrist to knuckle
PLATES = [((-3.15, -.70), (2.05, 2.25), 4.5, .34, 'hand'), ((-6.15, -.70), (.62, 2.05), 4.0, .26, 'hand'), ((-11.7, 0.10), (2.35, 1.75), 5.0, .34, 'cuff')]


def armour(gh, n=40):
    """Curved white plates laid on the back of the hand and the forearm: (verts, triangles, uv). One picture, a third each."""
    V, T, U = [], [], []
    for k, ((cx, cz), (a, b), sq, thick, on) in enumerate(PLATES):
        src, tri, weld = (gh.v, gh.t, gh.weld) if on == 'hand' else (gh.cv, gh.ct, gh.cweld)
        src = np.asarray(src, float)
        nr = gh.normals(src, tri, weld)
        m = (nr[:, 1] < -.25) & (np.abs(src[:, 0] - cx) < a * 1.35) & (np.abs(src[:, 2] - cz) < b * 1.25)
        if on == 'cuff':                                        # the sleeve has an inside too, and its far wall also faces this way
            m &= ((src[:, 1:] - src[:, 1:].mean(0)) * nr[:, 1:]).sum(1) > 0
        x, z, y = src[m, 0] - cx, src[m, 2] - cz, src[m, 1]
        M = lambda x, z: np.c_[np.ones_like(x), x, z, x * x, z * z, x * z]
        f = np.linalg.lstsq(M(x, z), y, rcond=None)[0]
        low = np.percentile(y - M(x, z) @ f, 6)                 # a stiff plate sits on the highest places
        # rings from the middle out: a flat top, a groove line, a rounded edge, and the skirt down to the cloth
        rings = [(0, 1), (.35, 1), (.62, 1), (.70, 1), (.725, .80), (.75, .80), (.775, 1), (.90, .98), (.965, .86), (1.0, .58), (1.012, .1), (.99, -.35)]
        base = len(V)
        for r, h in rings:
            for j in range(n):
                t = 2 * math.pi * j / n
                c, s = math.cos(t), math.sin(t)
                q = (abs(c) ** sq + abs(s) ** sq) ** (-1 / sq)
                px, pz = a * r * c * q, b * r * s * q
                py = float((M(np.array([px]), np.array([pz])) @ f)[0]) + min(low, 0) * (1.0 if on == 'cuff' else .6) - thick * h
                # by the cloth as it is here: the shell stays above it, the skirt just goes in (the sleeve is a thin wall: no deeper)
                dd = (src[m, 0] - cx - px) ** 2 + (src[m, 2] - cz - pz) ** 2
                near = np.argsort(dd)[:5]
                w = 1 / (dd[near] + .01)
                cloth = float((y[near] * w).sum() / w.sum())
                py = min(py, cloth - .05) if h >= .2 else cloth + (.06 if h < 0 else 0)
                V.append((cx + px, py, cz + pz))
                U.append(((k + .5 + .47 * r * c * q) / 3, .5 + .47 * r * s * q))
        for i in range(len(rings) - 1):
            for j in range(n):
                p, q_, r_, s_ = base + i * n + j, base + i * n + (j + 1) % n, base + (i + 1) * n + (j + 1) % n, base + (i + 1) * n + j
                T += [(p, q_, r_), (p, r_, s_)] if i else [(p, r_, s_)]
    V, T, U = np.array(V), np.array(T), np.array(U)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    top = np.abs(f[:, 1]) > .8 * np.linalg.norm(f, axis=1)
    if f[top, 1].sum() > 0:                                     # the back of the hand is -y
        T = T[:, ::-1]
    return V, T, U


def armour_picture(path, size=1024):
    """The plates' picture: white shell, a dark groove, a scuffed edge."""
    from PIL import Image
    from scipy import ndimage as nd
    rng = np.random.default_rng(11)
    y, x = np.mgrid[0:size, 0:size] / size
    k = np.minimum((x * 3).astype(int), 2)
    u, w = (x * 3 - k - .5) / .47, (y - .5) / .47
    sq = np.array([p[2] for p in PLATES])[k]
    r = (np.abs(u) ** sq + np.abs(w) ** sq) ** (1 / sq)
    noise = nd.gaussian_filter(rng.random((size, size)), size / 90)
    noise = (noise - noise.min()) / np.ptp(noise)
    fine = nd.gaussian_filter(rng.random((size, size)), .8)
    c = np.full((size, size, 3), (222, 224, 228), float) * (.90 + .10 * noise)[..., None]
    c *= (1 - .80 * np.exp(-((r - .735) / .022) ** 2))[..., None]
    c *= (1 - .55 * np.clip((r - .93) / .07, 0, 1))[..., None]
    scuff = (np.abs(r - .93) < .03) & (noise > .55) & (fine > .5)
    c[scuff] *= .62
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(path)


def make(path=FILE):
    import sys
    import bpy
    import bmesh
    root = os.path.join(HERE, '..')
    sys.path.insert(0, os.path.join(root, 'examples', 'detailed_hand'))
    import sculpt
    from base import Base, TEX
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    B = Base()
    key = np.round(B.v, 3)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    tri = inv[B.tris]
    good = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    tri, uvc = tri[good], B.uv[B.tris[good]]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new('hand')
    me.from_pydata(B.v[first].tolist(), [], tri.tolist())
    fl = uvc.reshape(-1, 2).copy()
    fl[:, 1] = 1 - fl[:, 1]
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', fl.ravel().astype(np.float32))
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.join_triangles(bm, faces=bm.faces, cmp_seam=True, cmp_uvs=True, angle_face_threshold=.9, angle_shape_threshold=1.2)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('hand', me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('s', 'SUBSURF')
    m.levels = m.render_levels = 2
    m.boundary_smooth = 'ALL'
    dg = bpy.context.evaluated_depsgraph_get()
    hi = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    n = len(hi.vertices)
    co, no = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    hi.vertices.foreach_get('co', co)
    hi.vertices.foreach_get('normal', no)
    co, no = co.reshape(-1, 3).astype(float), no.reshape(-1, 3).astype(float)
    # the sculpt, on the geometry itself: knuckles, tendons, nails
    col, hgt, nail = sculpt.maps(TEX, uvc)
    uv = np.empty(len(hi.loops) * 2, np.float32)
    hi.uv_layers[0].data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2)
    lv = np.empty(len(hi.loops), np.int32)
    hi.loops.foreach_get('vertex_index', lv)
    s = nd.map_coordinates(hgt, [(1 - uv[:, 1]) * 2048 - .5, uv[:, 0] * 2048 - .5], order=1, mode='nearest')
    a, c = np.zeros(n), np.zeros(n)
    np.add.at(a, lv, s)
    np.add.at(c, lv, 1)
    big, _, _ = sculpt.body(co, no, B.h.joint)
    co += no * (big + a / np.maximum(c, 1))[:, None]
    hi.vertices.foreach_set('co', co.ravel().astype(np.float32))
    ob2 = bpy.data.objects.new('hi', hi)
    bpy.context.scene.collection.objects.link(ob2)
    d = ob2.modifiers.new('t', 'TRIANGULATE')
    d = ob2.modifiers.new('d', 'DECIMATE')
    d.ratio = TRIANGLES / (2 * len(hi.polygons))
    d.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    lo = bpy.data.meshes.new_from_object(ob2.evaluated_get(dg))
    lo.calc_loop_triangles()
    nv, nt = len(lo.vertices), len(lo.loop_triangles)
    p = np.empty(nv * 3, np.float32)
    lo.vertices.foreach_get('co', p)
    p = p.reshape(-1, 3).astype(float)
    lt = np.empty(nt * 3, np.int32)
    lo.loop_triangles.foreach_get('loops', lt)
    lvi = np.empty(len(lo.loops), np.int32)
    lo.loops.foreach_get('vertex_index', lvi)
    u = np.empty(len(lo.loops) * 2, np.float32)
    lo.uv_layers[0].data.foreach_get('uv', u)
    u = u.reshape(-1, 2)
    u[:, 1] = 1 - u[:, 1]
    # one point for each (corner, uv)
    vt = np.c_[lvi[lt], np.round(u[lt] * 4096)].astype(np.int64)
    uq, fi, iv = np.unique(vt, axis=0, return_index=True, return_inverse=True)
    v, weld, uvv, t = p[uq[:, 0]], uq[:, 0], u[lt][fi], iv.ravel().reshape(-1, 3)
    # which way round: normals point out
    ctr = v.mean(0)
    nn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    if (nn * (v[t].mean(1) - ctr)).sum() < 0:
        t = t[:, ::-1]
    # weights from the skeleton's own skin
    near = cKDTree(B.v).query(v, k=4)
    w = 1 / np.maximum(near[0], .02) ** 2
    w /= w.sum(1, keepdims=True)
    W = np.zeros((len(v), len(KEYS)))
    idx = {k: i for i, k in enumerate(KEYS)}
    bone = np.array([idx[k] for k in B.keys])
    for k in range(4):
        for c in range(4):
            np.add.at(W, (np.arange(len(v)), bone[B.bi[near[1][:, k], c]]), w[:, k] * B.bw[near[1][:, k], c])
    order = np.argsort(-W, 1)[:, :4]
    bw = np.take_along_axis(W, order, 1)
    bw /= bw.sum(1, keepdims=True)
    cv, ct, cuv, cweld = cuff(v)
    np.savez_compressed(path, v=v.astype(np.float32), t=t.astype(np.int32), uv=uvv.astype(np.float32), weld=weld.astype(np.int32),
                        bi=order.astype(np.int32), bw=bw.astype(np.float32), cv=cv.astype(np.float32), ct=ct.astype(np.int32),
                        cuv=cuv.astype(np.float32), cweld=cweld.astype(np.int32))
    print('hand %d triangles, %d points; bracer %d triangles' % (len(t), len(v), len(ct)))


STUD_UV = 0.125             # the studs' own corner of the bracer's picture


def cuff(rest, n=36):
    """The leather bracer: a rolled-edge cuff round the wrist with three rows of brass studs."""
    wr = rest[(rest[:, 0] < -9) & (rest[:, 0] > -10.6)]
    cy, cz = (wr[:, 1].min() + wr[:, 1].max()) / 2, (wr[:, 2].min() + wr[:, 2].max()) / 2
    ry, rz = np.ptp(wr[:, 1]) / 2, np.ptp(wr[:, 2]) / 2
    end = rest[rest[:, 0] < -12.2]
    fl = max(np.ptp(end[:, 1]) / 2 - ry, np.ptp(end[:, 2]) / 2 - rz, 0)
    r = lambda x: .10 + fl * max(0, (-9.6 - x) / 3.2)
    roll = lambda x, k: [(x + .19 * math.cos(a), r(x) + .29 + .22 * math.sin(a)) for a in np.linspace(math.pi, 0, k)]
    prof = [(-12.2, 0.06 - ry), (-12.3, -.12), (-14.35, r(-14.4) - .06), *roll(-14.45, 5), (-13.9, r(-13.9) + .30), (-12.7, r(-12.7) + .33), (-11.5, r(-11.5) + .33),
            (-10.3, r(-10.3) + .33), (-9.5, r(-9.5) + .30), *roll(-9.05, 5), (-8.86, r(-9) + .02), (-9.6, r(-9.6) - .06)]
    m = len(prof)
    L = np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])])]
    L /= L[-1]
    v, uv, t, weld = [], [], [], []
    for i, (x, rr) in enumerate(prof):
        for k in range(n + 1):
            a = 2 * math.pi * k / n
            v.append((x, cy + math.cos(a) * (ry + rr), cz + math.sin(a) * (rz + rr)))
            uv.append((k / n, STUD_UV + (1 - STUD_UV) * (0.004 + .992 * L[i])))
            weld.append(i * n + k % n)
    for i in range(m - 1):
        for k in range(n):
            a, b, c, d = i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k
            t += [(a, c, b), (a, d, c)]
    w0 = m * n
    for i, x in enumerate((-13.45, -12.1, -10.75)):
        for k in range(12):
            a = 2 * math.pi * (k + .5 * (i % 2)) / 12
            out = np.array([0, math.cos(a) * ry, math.sin(a) * rz])
            c = np.array([x, cy + math.cos(a) * (ry + r(x) + .27), cz + math.sin(a) * (rz + r(x) + .27)])
            nrm = np.array([0, math.cos(a) / ry, math.sin(a) / rz])
            nrm /= np.linalg.norm(nrm)
            e1 = np.array([1.0, 0, 0])
            e2 = np.cross(nrm, e1)
            b0 = len(v)
            for ring, (rad, up) in enumerate(((.24, 0), (.19, .13), (0, .20))):
                for s in range(8 if rad else 1):
                    q = 2 * math.pi * s / 8
                    v.append(c + e1 * math.cos(q) * rad + e2 * math.sin(q) * rad + nrm * up)
                    f = rad / .25
                    uv.append((STUD_UV / 2 * (1 + .92 * f * math.cos(q)), STUD_UV / 2 * (1 + .92 * f * math.sin(q))))
                    weld.append(w0)
                    w0 += 1
            for s in range(8):
                s2 = (s + 1) % 8
                t += [(b0 + s, b0 + s2, b0 + 8 + s2), (b0 + s, b0 + 8 + s2, b0 + 8 + s), (b0 + 8 + s, b0 + 8 + s2, b0 + 16)]
    v, t = np.array(v), np.array(t)
    q = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    mid = v[t].mean(1)
    side = (q[:, 1] * (mid[:, 1] - cy) + q[:, 2] * (mid[:, 2] - cz))
    if side[2 * n * 4:2 * n * 8].sum() < 0:
        t[:2 * (m - 1) * n] = t[:2 * (m - 1) * n, ::-1]
    if side[2 * (m - 1) * n:].sum() < 0:
        t[2 * (m - 1) * n:] = t[2 * (m - 1) * n:, ::-1]
    return v, t, np.array(uv), np.array(weld)


if __name__ == '__main__':
    make()
