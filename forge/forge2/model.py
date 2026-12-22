"""Hands on a model that is already made:  python -m forge2.model <out folder> <model> (--size METRES | --unit METRES) [--name n]

Forge 2 does not make the object here. It reads a finished model (GLB, OBJ, IQM or MD3), fills it with cubes, and puts hands
on it with forge2.hold: the same holds, checks, .vrhold, .vrgrid and check picture as a stand-in gets.

  --size   how long its longest side really is, metres            --unit   how many metres one unit of the file is

WHERE THE HANDS GO
  * The model marks its own holds: a node with no mesh (GLB: an empty), a joint (IQM), or a small triangle object (OBJ, which
    has no empties), named  hold_<name>_<type>[.L]   e.g.  hold_main_bail   hold_support_edge.L
    <type> is pinch, bail, wrap, palm or edge. The mark's place is the hold's `at`, its own Z is the hold's `axis` and its
    own X is the hold's `out` (contract.Hold says what those mean for each type). For an OBJ triangle: its middle, its
    normal, and its first edge.
  * No marks: up to three holds are proposed from the model's shape, best first, each solved and checked like any other.

Everything stays in the file's own axes. Nothing is turned to make z up; the .vrhold's seats are for the model as the file
has it, scaled to metres (the `scale` line says by how much).
"""
import argparse
import json
import os
import re
import struct

import numpy as np
from scipy import ndimage

from . import grid as gridmod, hand as handmod, hold, make, mesh
from .contract import HOLDS, Hold, Weapon
from .grid import CELL
from .hand import _unit

MARK = re.compile(r'^hold[_ ]', re.I)


def mark_of(name):
    """('main', 'bail', 'R') from 'hold_main_bail', 'hold_main.bail.L' ...; None when it is not a mark or names no type."""
    if not MARK.match(name or ''):
        return None
    bits = [b for b in re.split(r'[_. ]+', name.lower())[1:] if b]
    side = 'L' if 'l' in bits or 'left' in bits else 'R'
    kind = [b for b in bits if b in HOLDS]
    rest = [b for b in bits if b not in HOLDS and b not in ('l', 'r', 'left', 'right')]
    return ('_'.join(rest) or 'main', kind[0], side) if kind else None


# ------------------------------------------------------------------------------------------------------------ readers
def read_obj(path):
    V, parts, name = [], {}, 'model'
    for ln in open(path, errors='replace'):
        b = ln.split()
        if not b:
            continue
        if b[0] == 'v':
            V.append([float(x) for x in b[1:4]])
        elif b[0] in ('o', 'g') and len(b) > 1:
            name = ' '.join(b[1:])
        elif b[0] == 'f':
            i = [int(x.split('/')[0]) for x in b[1:]]
            i = [k - 1 if k > 0 else len(V) + k for k in i]
            parts.setdefault(name, []).extend([i[0], i[k], i[k + 1]] for k in range(1, len(i) - 1))
    V = np.array(V, float)
    surf, marks = [], []
    for n, T in parts.items():
        T = np.array(T, int)
        m = mark_of(n)
        if m:                                                   # a triangle: its middle, its normal, its first edge
            a, b, c = V[T[0]]
            marks.append(m + ((a + b + c) / 3, _unit(np.cross(b - a, c - a)), _unit(b - a)))
        else:
            used = np.unique(T)
            surf.append((n, V[used], np.searchsorted(used, T)))
    return surf, marks


def _node_matrix(n):
    if 'matrix' in n:
        return np.array(n['matrix'], float).reshape(4, 4).T
    M = np.eye(4)
    if 'rotation' in n:
        M[:3, :3] = handmod._quat_mat(n['rotation'])
    M[:3, :3] = M[:3, :3] * np.array(n.get('scale', (1, 1, 1)), float)
    M[:3, 3] = n.get('translation', (0, 0, 0))
    return M


def read_glb(path):
    d = open(path, 'rb').read()
    if d[:4] != b'glTF':
        raise ValueError('%s is not a GLB' % path)
    off, js, blob = 12, None, b''
    while off < len(d):
        n, kind = struct.unpack_from('<II', d, off)
        if kind == 0x4E4F534A:
            js = json.loads(d[off + 8:off + 8 + n])
        elif kind == 0x004E4942:
            blob = d[off + 8:off + 8 + n]
        off += 8 + n
    fmt = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
    width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

    def acc(i):
        a = js['accessors'][i]
        bv = js['bufferViews'][a['bufferView']]
        dt, w = np.dtype(fmt[a['componentType']]), width[a['type']]
        start, stride = bv.get('byteOffset', 0) + a.get('byteOffset', 0), bv.get('byteStride', 0)
        if stride and stride != dt.itemsize * w:
            raw = np.frombuffer(blob, 'u1', stride * (a['count'] - 1) + dt.itemsize * w, start)
            rows = np.lib.stride_tricks.as_strided(raw, (a['count'], dt.itemsize * w), (stride, 1))
            return np.frombuffer(np.ascontiguousarray(rows).tobytes(), dt).reshape(a['count'], w)
        return np.frombuffer(blob, dt, a['count'] * w, start).reshape(a['count'], w)

    surf, marks = [], []

    def walk(i, M):
        n = js['nodes'][i]
        M = M @ _node_matrix(n)
        name = n.get('name', 'node%d' % i)
        if 'mesh' in n:
            for k, p in enumerate(js['meshes'][n['mesh']]['primitives']):
                if p.get('mode', 4) != 4:
                    continue
                P = acc(p['attributes']['POSITION']).astype(float)
                T = acc(p['indices']).astype(int).reshape(-1, 3) if 'indices' in p else np.arange(len(P)).reshape(-1, 3)
                surf.append((name if k == 0 else '%s_%d' % (name, k), P @ M[:3, :3].T + M[:3, 3], T))
        elif mark_of(name):
            marks.append(mark_of(name) + (M[:3, 3].copy(), _unit(M[:3, 2]), _unit(M[:3, 0])))
        for c in n.get('children', []):
            walk(c, M)

    scene = js['scenes'][js.get('scene', 0)] if js.get('scenes') else {'nodes': range(len(js['nodes']))}
    for i in scene['nodes']:
        walk(i, np.eye(4))
    return surf, marks


def read_iqm(path):
    q = handmod._Iqm(path)
    marks = []
    for (name, _, _), W in zip(q.joints, q.world()):
        if mark_of(name):
            marks.append(mark_of(name) + (W[:3, 3].copy(), _unit(W[:3, 2]), _unit(W[:3, 0])))
    return [('model', q.pos, q.tris)], marks


def read_md3(path):
    return [(n, V, T) for n, V, T, _ in mesh.read_md3(path)], []           # an MD3 has nowhere to name a mark


READ = {'.obj': read_obj, '.glb': read_glb, '.iqm': read_iqm, '.md3': read_md3}


def load(path, size=None, unit=None, name=None):
    """A finished model as a prop: (Weapon with no holds yet, its marks in cm, metres to one unit of the file)."""
    ext = os.path.splitext(path)[1].lower()
    if ext not in READ:
        raise ValueError('%s: GLB, OBJ, IQM and MD3 are read; not %s' % (path, ext or 'a file with no ending'))
    surf, marks = READ[ext](path)
    surf = [(n, V, T) for n, V, T in surf if len(T)]
    if not surf:
        raise ValueError('%s has no triangles' % path)
    allv = np.concatenate([V for _, V, _ in surf])
    if unit is None:
        if size is None:
            raise ValueError('say how big it is: --size (its longest side, metres) or --unit (metres to one unit of the file)')
        unit = size / np.ptp(allv, 0).max()
    k = unit * 100                                              # the file's units -> cm
    name = name or os.path.splitext(os.path.basename(path))[0]
    seen, use = {}, []
    for n, V, T in surf:                                        # every part its own name
        seen[n] = seen.get(n, 0) + 1
        use.append((n if seen[n] == 1 else '%s_%d' % (n, seen[n]), V, T, None))
    return Weapon(name, 'prop', cubes(name, use, k)), [(n, t, s, at * k, axis, out) for n, t, s, at, axis, out in marks], unit


def cubes(name, surfaces, k):
    """A model as cubes, true to size. grid.from_md3 makes a cube of every cell the skin passes through, which leaves a
    model up to a cell fatter all round: nothing to a gun's grip, but 3 mm on a book is the difference between a thumb that
    reaches its cover and one that does not. So it is filled at twice the fineness, and a cube is kept when half of it or
    more is inside (more than half: a skin lying exactly on a cell wall marks the half-cell either side of it)."""
    fine = gridmod.from_md3(name, surfaces, 2 * k)
    lo = np.floor(fine.lo / 2).astype(int)
    pad = fine.lo - 2 * lo
    f = np.pad(fine.part, [(int(a), int((b + a) % 2)) for a, b in zip(pad, fine.part.shape)])
    eight = f.reshape(f.shape[0] // 2, 2, f.shape[1] // 2, 2, f.shape[2] // 2, 2).transpose(0, 2, 4, 1, 3, 5).reshape(f.shape[0] // 2, f.shape[1] // 2, f.shape[2] // 2, 8)
    g = gridmod.Grid(name, (0, 1, 0, 1, 0, 1))
    g.lo, g.names = lo, list(fine.names)
    g.part = np.where((eight > 0).sum(3) > 4, eight.max(3), 0).astype(np.uint8)
    g.rgb = np.full(g.part.shape + (3,), 128, np.uint8)
    return g


# ------------------------------------------------------------------------------------------------- where hands could go
def _shape(pts):
    """A cloud of cube middles: its middle, its three own directions (longest first) and how long it is along each, cm."""
    c = (pts.min(0) + pts.max(0)) / 2
    w, v = np.linalg.eigh(np.cov((pts - pts.mean(0)).T) + np.eye(3) * 1e-9)
    ax = v[:, ::-1].T
    ext = np.array([np.ptp(pts @ a) + CELL for a in ax])
    order = np.argsort(-ext)
    ax, ext = ax[order], ext[order]
    c = sum(a * ((pts @ a).min() + (pts @ a).max()) / 2 for a in ax)
    return c, ax, ext


def nearest_part(g, at):
    cells = np.argwhere(g.part > 0)
    i = cells[np.linalg.norm((cells + g.lo + 0.5) * CELL - np.asarray(at, float), axis=1).argmin()]
    return g.names[g.part[tuple(i)]]


def propose(g):
    """Holds worth trying on a shape nobody has marked, the likeliest first: [(name, Hold)]. Each is only a place to try;
    forge2.hold solves it and its own checks say whether it is a hold."""
    out = []
    allp = (np.argwhere(g.part > 0) + g.lo + 0.5) * CELL
    C, A, E = _shape(allp)
    for part in g.parts():                                      # a thin bar standing off the rest: carry it by that
        p = (np.argwhere(g.part == g.names.index(part)) + g.lo + 0.5) * CELL
        thick = 2 * ndimage.distance_transform_edt(np.pad(g.part == g.names.index(part), 1)).max() * CELL
        if thick <= 1.2 and len(p) < 0.2 * len(allp) and np.ptp(p, 0).max() >= 6:
            top = p[np.linalg.norm(p - allp.mean(0), axis=1).argmax()]
            near = p[np.linalg.norm(p - top, axis=1) < 2.5]
            along = _shape(near)[1][0]
            out.append(('carry', Hold('bail', tuple(top), tuple(along), tuple(_unit(allp.mean(0) - top)), part=part)))
    if E[2] <= 0.8 and E[1] >= 1.2:                             # thin and flat: pinch it by the end that is wider
        ends = []
        for s in (1, -1):
            at = C + A[0] * s * (E[0] / 2 - 0.4 - min(0.5, E[0] / 6))
            wide = np.ptp(allp[np.abs((allp - at) @ A[0]) < 0.6] @ A[1]) if (np.abs((allp - at) @ A[0]) < 0.6).any() else 0
            ends.append((-wide, s, at))
        for _, s, at in sorted(ends, key=lambda e: e[0])[:1]:
            solid = allp[np.linalg.norm(allp - at, axis=1).argmin()]        # on the thing itself: an end can have a hole in it
            out.append(('pinch', Hold('pinch', tuple(solid), tuple(A[2]), tuple(A[0] * s))))
    if 0.3 <= E[2] <= 5.5 and E[1] >= 8:                        # a slab: by its long edges, one hand each
        for i, s in enumerate((1, -1)):
            out.append(('edge' if i == 0 else 'edge_left', Hold('edge', tuple(C + A[1] * s * E[1] / 2), tuple(A[2]), tuple(-A[1] * s),
                                                               hand='R' if i == 0 else 'L', other=None if i == 0 else 'edge', slip=(-6.0, 6.0))))
    if E[1] <= 5.5 and E[2] >= 1.0 and E[0] >= 7:               # a handle: round it
        out.append(('wrap', Hold('wrap', tuple(C - A[0] * E[0] / 6), tuple(A[0]), tuple(A[1]))))
    if E[0] <= 9.5 and E[2] >= 1.0:                             # small enough to lie in the palm: on its flattest side first
        out.append(('palm', Hold('palm', tuple(C), tuple(A[2]), tuple(A[0]))))
        out.append(('palm_over', Hold('palm', tuple(C), tuple(-A[2]), tuple(A[0]))))
        out.append(('palm_side', Hold('palm', tuple(C), tuple(A[1]), tuple(A[0]))))
    return out


def build(path, out, hand, hm, size=None, unit=None, name=None, say=print):
    w, marks, unit = load(path, size, unit, name)
    if marks:
        say('%s: %d holds marked in the model' % (w.name, len(marks)))
        w.holds = {n: Hold(t, tuple(at), tuple(axis), tuple(o), hand=s, part=nearest_part(w.grid, at)) for n, t, s, at, axis, o in marks}
        results, report = hold.build(w, out, hand, hm, say=say)
    else:
        tries = propose(w.grid)
        say('%s: no holds marked; trying %s' % (w.name, ', '.join('%s (%s)' % (n, h.type) for n, h in tries) or 'nothing: no hold suggests itself'))
        good, done = {}, {}
        for n, h in tries:                                      # keep the first three that pass their own checks
            if len(good) == 3 or (n.startswith('palm_') and 'palm' in good):
                break                                           # (one way of lying in the palm is enough)
            if h.other and h.other not in good:
                h.other = None
            r = hold.solve(hand, w.grid, n, h, there=hold.in_object(hand, done[h.other]) if h.other else None)
            ok = r.seat is not None and all(a for a, _ in r.report)
            say('    %-10s %s' % (n, 'holds' if ok else 'refused: ' + [b for a, b in r.report if not a][0]))
            if ok:
                good[n], done[n] = h, r
        w.holds = good
        if not good:
            say('%s: nothing proposed is a hold. Mark it in the model: hold_<name>_<type>' % w.name)
            return {}, [(False, 'no hold was found for %s' % w.name)]
        results, report = hold.build(w, out, hand, hm, say=say, solved=done)
    p = os.path.join(out, w.name + '.vrhold')
    text = open(p).read().replace('\nsize ', '\nscale    %.9f                                  metres to one unit of %s\nsize ' % (unit, os.path.basename(path)), 1)
    make.write_text(p, text)
    return results, report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('model')
    ap.add_argument('--size', type=float, help='its longest side, metres')
    ap.add_argument('--unit', type=float, help='metres to one unit of the file')
    ap.add_argument('--name')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    hand = hold.HoldHand()
    results, report = build(a.model, a.out, hand, make.HandMesh(hand), a.size, a.unit, a.name)
    raise SystemExit(0 if report and all(ok for ok, _ in report) else 1)


if __name__ == '__main__':
    main()
