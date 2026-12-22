"""Quake VR's grasp solve on Forge 2's hand: finds where a hand sits on a grip; Forge 2's own solver then closes the fingers there.

UZDXREMA closes hands in the game with this same solver, so a gun made for it can be seated by the code that will hold it.
The solver is Vittorio Romeo's (Quake VR, GPLv2 or later). None of it is here: it is called from REMA's built library, outside this
repository. Say where that is:  QVRHANDS=<UZDXREMA>/libraries/quakevr_hands/bin/libqvrhands.so

    q = QvrHand(game_hand)            the hand laid on Quake VR's: its rest is flat, ours is half curled, so ours is straightened first
    where, took = q.places(grid, grip, triangles)
    seat, closed = hand.seat_on(grid, grip, places=[w[:3] for w in where])
"""
import ctypes as C
import os

import numpy as np

from .hand import FINGERS, _unit

U = 10 / 12.86                              # one of the solver's hand units is 12.86 mm


class Vertex(C.Structure):
    _fields_ = [('pos', C.c_float * 3), ('count', C.c_int), ('seg', C.c_int * 4), ('weight', C.c_float * 4)]


class Settings(C.Structure):
    _fields_ = [('overlap', C.c_float), ('palmLimit', C.c_float), ('searchPlace', C.c_int), ('thumbTop', C.c_int)]


class Solution(C.Structure):
    _fields_ = [('stop', (C.c_float * 3) * 5), ('met', C.c_int * 5), ('thumbTurn', C.c_float * 4), ('palm', C.c_float * 3), ('palmTurn', C.c_float * 4),
                ('triangles', C.c_int), ('seconds', C.c_double)]


def library():
    p = os.environ.get('QVRHANDS', '')
    return C.CDLL(p) if p and os.path.exists(p) else None


def farr(a):
    a = np.ascontiguousarray(a, np.float32).ravel()
    return (C.c_float * len(a))(*a)


def between(a, b):
    """The smallest turn that takes direction a to b."""
    a, b = _unit(a), _unit(b)
    v, c = np.cross(a, b), float(a @ b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


class QvrHand:
    def __init__(self, gh):
        """gh: a gamehand.GameHand. Its skin and weights, straightened joint by joint onto Quake VR's flat hand, in the solver's units."""
        self.L, h = library(), gh.hand
        if self.L is None:
            raise RuntimeError('QVRHANDS does not name the library')
        p, t, w, c = ((C.c_float * n)() for n in (45, 15, 3, 3))
        self.L.qvrh_reference(p, t, w, c)
        ref, tip = np.array(p).reshape(5, 3, 3), np.array(t).reshape(5, 3)
        q = np.array([[h.joint[(f, j)] for j in range(3)] for f, _ in FINGERS])
        e = np.array([h.open[f] for f, _ in FINGERS])
        # the palm: turned so its knuckles lie as Quake VR's do, the four fingers' first joints on theirs
        a, b = q[1:, 0], ref[1:, 0] / U
        A, B = np.r_[a, [a.mean(0) + (0, 0, 0)]], np.r_[b, [b.mean(0)]]
        self.shift = B.mean(0) - A.mean(0)
        seg = {None: (np.eye(3), np.zeros(3))}
        piv = np.zeros((5, 3, 3))
        for i, (f, _) in enumerate(FINGERS):
            at = q[i, 0]                                    # where this finger's first joint is: it does not move
            for j in range(3):
                bone = (q[i, j + 1] if j < 2 else e[i]) - q[i, j]
                want = (ref[i, j + 1] if j < 2 else tip[i]) - ref[i, j]
                R = between(bone, want)
                seg[(f, j)] = (R, at - R @ q[i, j])
                piv[i, j] = at
                at = at + R @ bone
        self.seg = seg
        key = [None] + [(f, j) for f, _ in FINGERS for j in range(3)]
        W = gh.weights()                                    # vertex x 16: the palm, then finger by finger
        v = np.einsum('vk,vki->vi', W, np.stack([gh.v @ seg[k][0].T + seg[k][1] for k in key], 1))
        self.v, self.t = (v + self.shift) * U, gh.t
        # one corner a place: the picture's seams split the skin, and the solver wants it whole
        first, inv = np.unique(gh.weld, return_index=True, return_inverse=True)[1:]
        self.v, W, tri = self.v[first], W[first], inv.ravel()[np.asarray(gh.t)]
        v = self.v
        tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
        V = (Vertex * len(v))()
        for i in range(len(v)):
            top = [k for k in np.argsort(-W[i])[:4] if W[i, k] > .01]
            s = W[i, top].sum()
            V[i].pos[:] = [float(x) for x in self.v[i]]
            V[i].count = len(top)
            for n, k in enumerate(top):
                V[i].seg[n], V[i].weight[n] = int(k), float(W[i, k] / s)
        rep = C.create_string_buffer(1 << 16)
        for flip in (False, True):                          # its triangles run clockwise seen from outside
            tr = tri[:, ::-1] if flip else tri
            T = (C.c_int * tr.size)(*[int(x) for x in tr.ravel()])
            vol = np.einsum('ij,ij->i', self.v[tr[:, 0]], np.cross(self.v[tr[:, 1]], self.v[tr[:, 2]])).sum()
            if vol < 0:
                break
        self.ok = self.L.qvrh_set_hand(farr((piv + self.shift) * U), V, len(v), T, len(tr), rep, len(rep))
        self.report = rep.value.decode()
        pt, dr, rad = (C.c_float * 3)(), (C.c_float * 3)(), C.c_float()     # where a handle lies in the half closed fingers, by its own reckoning
        self.L.qvrh_grip_channel(pt, dr, C.byref(rad))
        self.channel = np.array(pt) / U - self.shift, _unit(np.array(dr)), rad.value / U

    def solve(self, shape, M, palm=0.0, search=0, overlap=.3, slot=0):
        """overlap and palm in cm."""
        s, out = Settings(overlap * U, palm * U, search, 0), Solution()
        ok = self.L.qvrh_solve(slot, shape, farr(np.asarray(M, np.float32).T), C.byref(s), C.byref(out))
        return ok, out

    def shape(self, tris):
        t = np.asarray(tris, np.float32).reshape(-1, 9)
        return self.L.qvrh_shape(farr(t), len(t))

    def places(self, grid, grip, tris, reach=5.0, yaws=range(-60, 31, 10), starts=(0,)):
        """Where the solver would put the palm on this grip, for each turn of the hand: [(turn, back, up)] for Hand.seat_on(places=),
        and the solver's own seconds. grid and grip as the right hand sees them; tris: the gun's triangles there, cm."""
        from .contract import turn
        from .hand import CELL
        K = _unit(np.asarray(grip.up, float))
        F = np.asarray(grip.ahead, float)
        F = _unit(F - K * (F @ K))
        base, at = np.array([F, np.cross(K, F), K]).T, np.asarray(grip.at, float)
        sh, out, took = self.shape(tris), [], 0.0
        for yaw in yaws:
            R = base @ turn((0, 0, 1), yaw)
            for along in starts:                                   # and along the handle, cm
                t = at + K * along - R @ self.channel[0]
                M = np.eye(4)
                M[:3, :3], M[:3, 3] = R.T * U, (self.shift - R.T @ t) * U
                ok, s = self.solve(sh, M, palm=reach, search=1)
                took += s.seconds
                if not ok:
                    continue
                d = R.T @ (at - (t + R @ (np.array(s.palm) / U)))
                out.append((yaw, float(np.clip(d[0], -5.5, 3.0)), float(np.clip(-d[2], grip.slip[0], grip.slip[1])), sum(s.met)))
        self.L.qvrh_shape_free(sh)
        return out, took
