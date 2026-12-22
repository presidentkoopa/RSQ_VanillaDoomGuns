"""A body's own hand, solved and posed like the detailed one, for a set worn with RSQ Avatar (the UBQ series).

    python -m forge2.suit <RS_Avatar checkout> <the avatar's tools folder> <out.npz>      reads the body's hand, once

The body keeps its own hand; the FBX hand is only the pose data (RS_Avatar's rule). So this hand has that body's bones, its skin
and its thickness, and each of its joints turns the way the FBX hand's does, step by step: the solver then closes THESE fingers on
a gun, and what it finds touches. The mesh is the avatar's and is not kept in this repository: F2_SUIT says where the .npz is, and
without it a set is made with its gloves only.
"""
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

from . import hand as handmod
from .grid import CELL
from .hand import FINGERS, SKELETON, _unit

FILE = os.environ.get('F2_SUIT', '')
SIZE, LONG = .90, 1.25          # RS_Avatar's own numbers for this body on a gun (VRGUNFIT, VRHANDFIT): drawn at .90, every finger bone 1.25 as long
CM = 2.54                       # its model units are inches of a tall man: cm for one
P = 'ValveBiped.Bip01_'


def read(rs_avatar, tools, out):
    sys.path.insert(0, tools)
    from srcmdl import read_bones, read_mdl, read_vtx, read_vvd
    M = os.path.join(rs_avatar, 'models/avatars/pechenko_doomslayer/doomslayer')
    mdl, vv, bones = read_mdl(M + '.mdl'), read_vvd(M + '.vvd'), read_bones(M + '.mdl')
    tris = np.concatenate([t for _, t in read_vtx(M + '.dx90.vtx', mdl)])
    pos, nrm, uv = (vv[k].astype(float) for k in ('pos', 'nrm', 'uv'))
    name = [b['name'] for b in bones]
    at = lambda n: bones[name.index(P + n)]['world'][:3, 3].copy()
    W = np.zeros((len(pos), len(bones)))
    for k in range(3):
        m = vv['nb'] > k
        W[np.where(m)[0], vv['b'][m, k]] += vv['w'][m, k]
    W /= W.sum(1, keepdims=True)
    chain = [['R_Finger%d%s' % (i, s) for s in ('', '1', '2')] for i in range(5)]
    keys = [name.index(P + n) for c in chain for n in c]
    palm = [i for i, n in enumerate(name) if n in (P + 'R_Hand', 'ValveBiped.Anim_Attachment_RH')]
    own = W[:, keys + palm].sum(1) > .5
    t = tris[own[tris].all(1)]                              # not the ring round the wrist: that is the avatar's own forearm, and it is there
    H = at('R_Hand')                                       # nor the cuff's black lining, which would be drawn over that forearm: what near the wrist faces the arm's own middle
    c, m = pos[t].mean(1) - H, nrm[t].mean(1)
    ax = _unit(np.mean([at('R_Finger%d' % i) for i in (1, 2, 3, 4)], 0) - H)
    al, side = c @ ax, c - np.outer(c @ ax, ax)
    t = t[~((al < 1.1) & ((m * side).sum(1) < .35 * np.linalg.norm(m, axis=1) * np.linalg.norm(side, axis=1)))]
    t = t[((pos[t] - H) @ ax).min(1) > .12]                 # and it ends at the wrist joint: what is behind is the forearm's own armour
    used = np.unique(t)
    t = np.searchsorted(used, t)
    w = np.c_[1 - W[used][:, keys].sum(1), W[used][:, keys]]
    H, J = at('R_Hand'), np.array([[at(n) for n in c] for c in chain])
    F = _unit(J[2, 0] - H)
    K = J[1, 0] - J[4, 0]
    K = _unit(K - F * (K @ F))
    N = np.cross(K, F)
    curl = sum(J[i, 2] - J[i, 0] for i in range(1, 5))
    if curl @ N < 0:
        raise SystemExit('its fingers fold the wrong way for a right hand')
    B = np.array([F, N, K])
    to = lambda p: (p - J[2, 0]) @ B.T * CM
    v = to(pos[used])
    tip = []
    for i in range(5):                                      # no bone at the tip: the far end of what the last one carries
        q = v[np.argmax(w, 1) == 3 + 3 * i]
        d = np.linalg.norm(q - to(J[i, 2]), axis=1)
        tip.append(q[d >= np.percentile(d, 90)].mean(0))
    np.savez_compressed(out, v=v, n=nrm[used] @ B.T, uv=uv[used], t=t, w=w, joint=to(J.reshape(-1, 3)).reshape(5, 3, 3), tip=np.array(tip), wrist=to(H))
    print('%s: %d triangles, wrist to middle knuckle %.1f cm, index bones %s cm' % (out, len(t), np.linalg.norm(to(H)), np.linalg.norm(np.diff(np.r_[to(J[1]), [tip[1]]], axis=0), axis=1).round(1)))


class SuitHand(handmod.Hand):
    """The same solver on that body's hand. scale: drawn this much of its size (a gauntlet is a big hand for a trigger guard)."""
    def __init__(self, path=FILE, scale=SIZE, long=LONG):
        fbx, d = handmod.Hand(SKELETON), np.load(path)
        self.data, self.scale, self.basis = d, scale, np.eye(3)
        self.wrist = d['wrist'] * scale
        self.arm = self.wrist + (2.0, 0, 0)                     # where the avatar's forearm is asked to end: a little way in, under this hand
        self.joint = {(f, j): d['joint'][i, j] * scale for i, (f, _) in enumerate(FINGERS) for j in range(3)}
        self.open = {f: d['tip'][i] * scale for i, (f, _) in enumerate(FINGERS)}
        self.frame, self.step = {}, {}
        for f, _ in FINGERS:
            for j in range(3):
                a, b = self.joint[(f, j)], self.joint[(f, j + 1)] if j < 2 else self.open[f]
                X = _unit(b - a)
                Z = _unit(np.cross(X, (0, 1, 0)))
                self.frame[(f, j)] = np.array([X, np.cross(Z, X), Z]).T
                L = self.frame[(f, j)] @ fbx.frame[(f, j)].T  # the FBX joint's turn, in this joint's own frame
                self.step[(f, j)] = [L @ T @ L.T for T in fbx.step[(f, j)]]
        self.base = fbx.base
        # its skin, as points a cube apart, each with the bone that carries it
        v, t = d['v'] * scale, d['t']
        bone = np.argmax(d['w'], 1)
        pts, own = [], []
        for tri in t:
            a, b, c = v[tri]
            n = max(1, int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / (CELL * .8))))
            for i in range(n + 1):
                for k in range(n + 1 - i):
                    u = np.array([n - i - k, i, k]) / n
                    pts.append(u @ v[tri])
                    own.append(bone[tri[np.argmax(u)]])
        pts, own = np.array(pts), np.array(own)
        _, one = np.unique(np.floor(pts / CELL).astype(int), axis=0, return_index=True)
        pts, own = pts[one], own[one]
        keep = pts[:, 0] > self.wrist[0] - 2.0
        pts, own = pts[keep], own[keep]
        self.skin = {None: pts[own == 0]}
        self.skin.update({(f, j): pts[own == 1 + 3 * i + j] for i, (f, _) in enumerate(FINGERS) for j in range(3)})
        self.all_skin, self.some_skin = self.skin, {k: q[::3] for k, q in self.skin.items()}

        self.lengthen(long)

    def hold(self):
        """The middle of a handle in this palm, as hand.py's HOLD is in the FBX hand's: a grip's half width off the face of the palm."""
        p = self.all_skin[None]
        p = p[(p[:, 0] > -5 * self.scale) & (np.abs(p[:, 2]) < 2.5)]
        return np.array([1.05, np.percentile(p[:, 1], 95) + 1.4, 0.0])


class SuitGame:
    """That hand as a game model: pose() as GameHand's, one surface, in the avatar's own skin."""
    style = 'suit'

    def __init__(self, hand):
        self.hand, d = hand, hand.data
        self.n, self.uv, self.t, self.w = d['n'], d['uv'], d['t'], d['w']
        keys = [None] + [(f, j) for f, _ in FINGERS for j in range(3)]
        self.v = sum(self.w[:, i:i + 1] * hand.stretch(d['v'] * hand.scale, k) for i, k in enumerate(keys))
        a, b, c = (self.v[self.t[:, k]] for k in range(3))     # the solver's triangles turn the way GameHand's do
        out = (np.cross(b - a, c - a) * self.n[self.t].sum(1)).sum(1)
        self.t = np.where((out < 0)[:, None], self.t[:, ::-1], self.t)

    def pose(self, closed, bend=0.0):
        at = self.hand.place(closed)
        keys = [None] + [(f, j) for f, _ in FINGERS for j in range(3)]
        v, n = np.zeros_like(self.v), np.zeros_like(self.n)
        for i, k in enumerate(keys):
            R, t = at[k]
            v += self.w[:, i:i + 1] * (self.v @ R.T + t)
            n += self.w[:, i:i + 1] * (self.n @ R.T)
        # the cuff turns with the wrist, to meet the avatar's own forearm
        down, back = bend if isinstance(bend, tuple) else (bend, 0.0)
        w = np.clip((self.hand.wrist[0] + 2.2 - v[:, 0]) / 3.0, 0, 1)
        w = w * w * (3 - 2 * w)
        for deg, a, b in ((down, 0, 2), (back, 0, 1)):
            c, q = np.cos(np.radians(deg) * w), np.sin(np.radians(deg) * w)
            for m, o in ((v, self.hand.wrist), (n, np.zeros(3))):
                x, y = m[:, a] - o[a], m[:, b] - o[b]
                m[:, a], m[:, b] = o[a] + x * c - y * q, o[b] + y * c + x * q
        return [('hand', v, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9), self.uv, self.t)]


if __name__ == '__main__':
    read(*sys.argv[1:4])
