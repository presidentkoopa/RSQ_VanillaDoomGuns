"""Just enough of an IQM model: read the vertices, find the open ends, close them. Used by free_hand.py."""
import struct, collections
import numpy as np
from PIL import Image
def close(d, skin):
    """a lid on every open end (the wrist), in one plain colour out of its own rim, as avatar/solid.py does it for the md3s: a held model is drawn
    one-sided, so an open wrist is a black hole. The bones, the poses and the old vertices stay as they are."""
    h = list(struct.unpack('<27I', d[16:124])); nva, nv, ova, ntri, otri = h[7:12]; nm, om = h[5], h[6]
    va = [list(struct.unpack('<5I', d[ova + i * 20:ova + i * 20 + 20])) for i in range(nva)]; assert nm == 1
    kind = {1: 'u1', 7: '<f4'}; A = {a[0]: np.frombuffer(d, kind[a[2]], nv * a[3], a[4]).reshape(-1, a[3]).copy() for a in va}
    T = np.frombuffer(d, '<u4', ntri * 3, otri).reshape(-1, 3).copy(); P, UV = A[0], A[1]
    key = [tuple(np.round(p, 3)) for p in P]; ed = collections.Counter(); who = {}
    for t in T:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            e = tuple(sorted((key[t[a]], key[t[b]]))); ed[e] += 1; who[e] = (int(t[a]), int(t[b]))
    rim = [who[e] for e, c in ed.items() if c == 1]
    if not rim: return d, 0
    # an end that was closed before in a colour that is black (forge2/fingers.py): every corner of its faces has one and the same spot of the picture. It gets this colour too
    # the ends: rim edges that share a point belong together
    at = collections.defaultdict(list)
    for i, (a, b) in enumerate(rim): at[key[a]].append(i); at[key[b]].append(i)
    left = set(range(len(rim))); ends = []
    while left:
        q = [left.pop()]; L = []
        while q:
            i = q.pop(); L.append(i)
            for v in rim[i]:
                for j in at[key[v]]:
                    if j in left: left.discard(j); q.append(j)
        ends.append([rim[i] for i in L])
    tex = np.asarray(Image.open(skin).convert('RGB')).astype(float); new = {k: [] for k in A}; tris = []; n = nv
    for L in ends:
        vs = sorted({v for e in L for v in e}); c = P[vs].mean(0)
        px = [tex[min(tex.shape[0] - 1, int((UV[v][1] % 1) * tex.shape[0])), min(tex.shape[1] - 1, int((UV[v][0] % 1) * tex.shape[1]))] for v in vs]
        # the middle colour of the rim that has a colour at all (one marine's picture is empty outside his hands)
        # (the brighter end of it: a flat face in the dark middle colour still looked like a hole)
        o_ = sorted(range(len(vs)), key=lambda i: px[i].sum()); uv = UV[vs[o_[int(len(o_) * 0.8)]]]
        out = c - P.mean(0); out = out / np.linalg.norm(out); mate = min(vs, key=lambda v: np.linalg.norm(P[v] - c)); idx = {}
        def add(p, like):
            nonlocal n
            for k in A: new[k].append({0: p, 1: uv, 2: out}.get(k, A[k][like]).astype(A[k].dtype))
            n += 1; return n - 1
        mc = add(c, mate)
        for v in vs: idx[v] = add(P[v], v)
        for a, b in L: tris.append((idx[b], idx[a], mc))          # the other way round from the face it closes, so it looks out
    flat = [v for t in T if np.ptp(UV[t], axis=0).max() < 1e-4 for v in t]
    for v in set(flat): A[1][v] = uv
    o = bytearray(d); va2 = []
    for a in va:
        while len(o) % 4: o.append(0)
        va2.append([a[0], a[1], a[2], a[3], len(o)]); o += np.vstack([A[a[0]], np.array(new[a[0]], A[a[0]].dtype)]).tobytes()
    while len(o) % 4: o.append(0)
    ot = len(o); T2 = np.vstack([T, np.array(tris, '<u4')]).astype('<u4'); o += T2.tobytes()
    for i, a in enumerate(va2): struct.pack_into('<5I', o, ova + i * 20, *a)
    name, mat, fv, nvm, ft, ntm = struct.unpack('<6I', o[om:om + 24]); struct.pack_into('<6I', o, om, name, mat, 0, n, 0, len(T2))
    h[8] = n; h[10] = len(T2); h[11] = ot; h[12] = 0; h[1] = len(o); struct.pack_into('<27I', o, 16, *h)
    return bytes(o), len(ends)
