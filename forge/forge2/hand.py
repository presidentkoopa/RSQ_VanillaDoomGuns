"""The hand: a cube hand on a real hand skeleton, and the solver that closes it round a cube weapon.

The skeleton and its open and closed hands are read from an IQM: `hand/hand_fbx_A.iqm`, or another given with `--hand`. It
has to have the joints Root, HANDPALM and BASE / MID / TOP for each finger, an open-hand frame and a fist frame.

CONTACT IS OCCUPANCY. A finger closes a step at a time; when its cubes would go into the weapon's cubes it stops. Joints
above the touch stop, joints below it carry on, so the finger wraps. That is all there is to it: no surfaces to fit.
"""
import math
import os
import struct

import numpy as np
from scipy.spatial import cKDTree

from . import fast
from .contract import turn
from .grid import CELL, Grid

SKELETON = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hand', 'hand_fbx_A.iqm')
FINGERS = [('thumb', 'THUMB'), ('index', 'INDEX'), ('middle', 'MIDDLE_F'), ('ring', 'RING'), ('pinky', 'PINK')]
SEGS = ('BASE', 'MID', 'TOP')
LENGTH = 19.0               # cm, wrist to the tip of the middle finger
STEPS = 45                  # how finely a finger closes
OVER = 1.10                 # a joint may close this much further than the fist frame
SOFT = 0.035                # share of a segment's skin cubes that may sink in: flesh gives
# A thumb's base joint moves two ways before the thumb closes: it swings across the palm, and it opens away from it (which
# is what lets a handle in between). Degrees, every pair of them tried.
THUMB = tuple((c, o) for c in range(-30, 61, 15) for o in range(-10, 61, 10))
THUMB += tuple((c, o) for c in range(-40, 61, 10) for o in range(-15, 76, 5))     # and closer together, for laying it down at rest
LIFT = (0, 8, 16, 24)       # degrees the trigger finger may angle up, away from the middle finger, to reach a trigger
PALM_SOFT = 0.02            # the same for the palm, a much bigger piece
THUMB_WORTH = 1.5           # a thumb that lies well, against one more finger bone that touches
SKIN, SKIN_DARK = (214, 158, 118), (150, 96, 66)
CUFF, CUFF_DARK, STUD = (92, 58, 34), (54, 33, 20), (196, 156, 70)


def _quat_mat(q):
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _mat_quat(m):
    w = math.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    if w > 1e-3:
        return np.array([(m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w), w])
    i = int(np.argmax(np.diag(m)))
    j, k = (i + 1) % 3, (i + 2) % 3
    q = np.zeros(4)
    q[i] = math.sqrt(max(0, 1 + m[i, i] - m[j, j] - m[k, k])) / 2
    q[j], q[k] = (m[j, i] + m[i, j]) / (4 * q[i]), (m[k, i] + m[i, k]) / (4 * q[i])
    q[3] = (m[k, j] - m[j, k]) / (4 * q[i])
    return q if q[3] >= 0 else -q


def _axis_angle(m):
    q = _mat_quat(m)
    s = np.linalg.norm(q[:3])
    return (q[:3] / s, math.degrees(2 * math.atan2(s, q[3]))) if s > 1e-7 else (np.array([0, 0, 1.0]), 0.0)


def _unit(v):
    return v / np.linalg.norm(v)


class _Iqm:
    def __init__(self, path):
        d = open(path, 'rb').read()
        h = struct.unpack_from('<27I', d, 16)
        text = d[h[4]:h[4] + h[3]]
        cs = lambda o: text[o:text.index(b'\0', o)].decode()
        nv = h[8]
        self.joints = [(cs(struct.unpack_from('<I', d, h[14] + 48 * i)[0]), struct.unpack_from('<i', d, h[14] + 4 + 48 * i)[0],
                        struct.unpack_from('<10f', d, h[14] + 8 + 48 * i)) for i in range(h[13])]
        self.poses = [(struct.unpack_from('<I', d, h[16] + 4 + 88 * i)[0], np.array(struct.unpack_from('<20f', d, h[16] + 8 + 88 * i)))
                      for i in range(h[15])]
        self.nch, self.fr = h[20], np.frombuffer(d, '<u2', h[19] * h[20], h[21]).reshape(h[19], h[20])
        self.tris = np.frombuffer(d, '<u4', h[10] * 3, h[11]).reshape(-1, 3).astype(int)
        for i in range(h[7]):
            t, _, _, n, o = struct.unpack_from('<5I', d, h[9] + 20 * i)
            if t == 0:
                self.pos = np.frombuffer(d, '<f4', nv * 3, o).reshape(-1, 3).astype(float)
            if t == 4:
                self.bi = np.frombuffer(d, '<u1', nv * 4, o).reshape(-1, 4).astype(int)
            if t == 5:
                self.bw = np.frombuffer(d, '<u1', nv * 4, o).reshape(-1, 4) / 255.0

    def world(self, frame=None):
        """Every joint's 4 x 4 matrix; the bind pose when frame is None."""
        out, c = [], 0
        for (name, parent, bind), (mask, os_) in zip(self.joints, self.poses):
            v = np.array(bind, float)
            if frame is not None:
                v = os_[:10].copy()
                for k in range(10):
                    if mask & (1 << k):
                        v[k] += self.fr[frame, c] * os_[10 + k]
                        c += 1
            m = np.eye(4)
            m[:3, :3] = _quat_mat(v[3:7]) * v[7:10]
            m[:3, 3] = v[:3]
            out.append(m if parent < 0 else out[parent] @ m)
        return out

    def skinned(self, frame):
        W, B = self.world(frame), self.world()
        S = np.array([w @ np.linalg.inv(b) for w, b in zip(W, B)])
        p = np.c_[self.pos, np.ones(len(self.pos))]
        w = self.bw / np.maximum(self.bw.sum(1, keepdims=True), 1e-9)
        return np.einsum('vk,vkij,vj->vi', w, S[self.bi], p)[:, :3]


def wrist_to(R, arm):
    """How a wrist bends to send the forearm along `arm`, inside what a wrist can do: degrees toward the little finger,
    degrees toward the back of the hand, and how near it gets (the cosine of what is left over)."""
    a = R.T @ _unit(np.asarray(arm, float))
    down = float(np.clip(np.degrees(np.arcsin(np.clip(-a[2], -1, 1))), -15, 25))
    back = float(np.clip(np.degrees(np.arctan2(-a[1], -a[0])), -10, 50))
    d, b = np.radians(down), np.radians(back)
    return down, back, float(np.array([-np.cos(d) * np.cos(b), -np.cos(d) * np.sin(b), -np.sin(d)]) @ a)


class Hand:
    """The RIGHT hand. A left hand is the same thing solved against the weapon mirrored left to right."""
    CELL, fast, _reach = CELL, None, None


    def __init__(self, path, open_frame=1, fist_frame=319):
        q = _Iqm(path)
        J = {n: i for i, (n, _, _) in enumerate(q.joints)}
        rigid = lambda m: np.array([_unit(m[:3, k]) for k in range(3)]).T
        Wo, Wf = q.world(open_frame), q.world(fist_frame)
        root, tip = Wo[J['Root_joint']][:3, 3], Wo[J['MIDDLE_F_UP_TOP_joint']][:3, 3]
        k = LENGTH / np.linalg.norm(tip - root)
        P = {n: Wo[i][:3, 3] * k for n, i in J.items()}
        R = {n: rigid(Wo[i]) for n, i in J.items()}
        Rf = {n: rigid(Wf[i]) for n, i in J.items()}
        # the hand's own frame: F wrist to middle knuckle, K little finger to index, N out of the palm
        F = _unit(P['MIDDLE_F_BASE_joint'] - P['Root_joint'])
        kr = P['INDEX_BASE_joint'] - P['PINK_BASE_joint']
        K = _unit(kr - F * (kr @ F))
        N = np.cross(K, F)
        in_palm = lambda W, b: rigid(W[J['HANDPALM_joint']]).T @ (W[J[b + '_TOP_joint']][:3, 3] - W[J['HANDPALM_joint']][:3, 3])
        curl = sum((in_palm(Wf, b) - in_palm(Wo, b)) @ (R['HANDPALM_joint'].T @ N) for b in ('INDEX', 'MIDDLE_F', 'RING', 'PINK'))
        if curl < 0:
            raise ValueError('this skeleton is a LEFT hand: its fist closes away from a right palm')
        self.basis = np.array([F, N, K])                       # rows: into hand space (x F, y N, z K)
        home = P['MIDDLE_F_BASE_joint']
        to = lambda p: (p - home) @ self.basis.T
        self.joint, self.open, self.step = {}, {}, {}
        for fn, fb in FINGERS:
            for j, s in enumerate(SEGS):
                n = '%s_%s_joint' % (fb, s)
                up = 'HANDPALM_joint' if j == 0 else '%s_%s_joint' % (fb, SEGS[j - 1])
                self.joint[(fn, j)] = to(P[n])
                Lo, Lf = R[up].T @ R[n], Rf[up].T @ Rf[n]
                ax, deg = _axis_angle(Lf @ Lo.T)               # in the parent's own axes
                ax = self.basis @ (R[up] @ ax)                 # and in hand space, with the hand open
                self.step[(fn, j)] = [turn(ax, deg * OVER * t / STEPS) for t in range(STEPS + 1)]
            self.open[fn] = to(P['%s_UP_TOP_joint' % fb])
        self.base = {'thumb': [turn((0, 0, 1), o) @ turn((1, 0, 0), -c) for c, o in THUMB],
                     'index': [turn((0, 1, 0), -a) for a in LIFT]}
        self._bones(P, R, J, q)
        self._cubes(to(q.skinned(open_frame) * k), q, J)

    def _bones(self, P, R, J, q):
        """Each finger joint's bone frame (x along the bone, z the fold axis), for writing engine poses."""
        self.frame = {}
        F = self.basis[0]
        kr = P['INDEX_BASE_joint'] - P['PINK_BASE_joint']
        palm = _unit(np.cross(_unit(kr - F * (kr @ F)), F))
        for fn, fb in FINGERS:
            for j, s in enumerate(SEGS):
                a = P['%s_%s_joint' % (fb, s)]
                b = P['%s_%s_joint' % (fb, SEGS[j + 1])] if j < 2 else P['%s_UP_TOP_joint' % fb]
                X = _unit(b - a)
                Z = _unit(np.cross(X, palm))
                self.frame[(fn, j)] = self.basis @ np.array([X, np.cross(Z, X), Z]).T

    def _cubes(self, verts, q, J):
        """Fill the skin with cubes and give each cube to one bone."""
        lo, hi = verts.min(0) - 0.6, verts.max(0) + 0.6
        g = Grid('hand', (lo[0] - 3.5, hi[0], lo[1], hi[1], lo[2], hi[2]))
        X, Y, Z = g.centres()
        cross = [[[] for _ in Z] for _ in X]
        for t in q.tris:                                       # rays across the palm: they never meet the open wrist
            a, b, c = verts[t]
            d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
            if abs(d) < 1e-9:
                continue
            i0, i1 = np.searchsorted(X, [min(a[0], b[0], c[0]), max(a[0], b[0], c[0])])
            k0, k1 = np.searchsorted(Z, [min(a[2], b[2], c[2]), max(a[2], b[2], c[2])])
            for i in range(i0, i1):
                for kk in range(k0, k1):
                    u = ((X[i] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (Z[kk] - a[2])) / d
                    v = ((b[0] - a[0]) * (Z[kk] - a[2]) - (X[i] - a[0]) * (b[2] - a[2])) / d
                    if u >= 0 and v >= 0 and u + v <= 1:
                        cross[i][kk].append(a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
        full = np.zeros(g.part.shape, bool)
        for i in range(len(X)):
            for kk in range(len(Z)):
                h = sorted(cross[i][kk])
                for a, b in zip(h[0::2], h[1::2]):
                    full[i, :, kk] |= (Y >= a) & (Y <= b)
        bone = []
        names = [n for n, _, _ in q.joints]
        for n in names:
            hit = [(fn, j) for fn, fb in FINGERS for j, s in enumerate(SEGS) if n == '%s_%s_joint' % (fb, s)]
            tip = [(fn, 2) for fn, fb in FINGERS if n == '%s_UP_TOP_joint' % fb]
            bone.append((hit or tip or [None])[0])
        owner = q.bi[np.arange(len(q.bi)), q.bw.argmax(1)]
        idx = np.argwhere(full)
        pts = (idx + g.lo + 0.5) * CELL
        near = cKDTree(verts).query(pts)[1]
        seg = [bone[o] for o in owner[near]]
        wrist = verts[:, 0].min()
        yz = pts[pts[:, 0] < wrist + 1.2][:, 1:]
        c, r = (yz.min(0) + yz.max(0)) / 2, (yz.max(0) - yz.min(0)) / 2
        self.grids = {}
        for key in [None] + [(fn, j) for fn, _ in FINGERS for j in range(3)]:
            sg = Grid('palm' if key is None else '%s%d' % (key[0], key[1] + 1), (0, 1, 0, 1, 0, 1))
            sg.lo, sg.part, sg.rgb = g.lo, np.zeros_like(g.part), np.zeros_like(g.rgb)
            m = np.zeros(g.part.shape, bool)
            own = idx[[s == key for s in seg]]
            m[tuple(own.T)] = True
            if key is not None:                                # a round knuckle, shared with the bone before it
                ju = self.joint[key]
                thick = 0.5 * np.ptp(pts[[s == key for s in seg]], 0)[1]
                m |= full & (sum((A - x) ** 2 for A, x in zip(np.ix_(X, Y, Z), ju)) < (thick * 1.02) ** 2)
            sg.put(sg.name, m, SKIN)
            if key is None:
                A, B, C = np.ix_(X, Y, Z)
                rr = ((B - c[0]) / (r[0] + 0.45)) ** 2 + ((C - c[1]) / (r[1] + 0.45)) ** 2
                cuff = (A > wrist - 3.2) & (A < wrist + 1.4) & (rr < 1)
                rib = (np.abs(A - (wrist - 2.9)) < 0.35) | (np.abs(A - (wrist + 1.1)) < 0.35)
                sg.put('palm', cuff, CUFF)
                sg.put('palm', cuff & rib, CUFF_DARK)
                sg.put('palm', cuff & ~rib & ((np.floor(A / 1.03) + np.floor(C / 1.03)) % 2 == 0) & (np.abs(A % 1.03 - 0.5) < 0.2)
                       & (np.abs(C % 1.03 - 0.5) < 0.2), STUD)
            else:                                              # creases at the joints, so fingers read as fingers
                A, B, C = np.ix_(X, Y, Z)
                near_j = sum((q_ - x) ** 2 for q_, x in zip((A, B, C), self.joint[key]))
                back = B < self.joint[key][1]
                sg.rgb[m & back & (np.abs(np.sqrt(near_j) - 0.55) < 0.12)] = SKIN_DARK
            self.grids[key] = sg
        self.skin = {}
        for key, sg in self.grids.items():
            s = np.pad(sg.part > 0, 1)
            inner = np.all([np.roll(s, d, a) for a in range(3) for d in (1, -1)], 0)
            i = np.argwhere((s & ~inner)[1:-1, 1:-1, 1:-1])
            self.skin[key] = (i + sg.lo + 0.5) * CELL
        self.all_skin, self.some_skin = self.skin, {k: v[::3] for k, v in self.skin.items()}

    long = 1.0

    def lengthen(self, k):
        """Every finger bone k times as long, along its own length and no thicker (RS_Avatar's VRHANDFIT): a hand that has to come
        round a grip and still reach the trigger. Before anything is solved or drawn with it."""
        if k == 1:
            return self
        self.long, self.was = k, (dict(self.joint), {})
        for f, _ in FINGERS:
            ends = [self.joint[(f, j)] for j in range(3)] + [self.open[f]]
            at = ends[0]
            for j in range(3):
                self.joint[(f, j)] = at
                at = at + (ends[j + 1] - ends[j]) * k
            self.open[f] = at
        for f, _ in FINGERS:
            for j in range(3):
                self.was[1][(f, j)] = np.eye(3) + (k - 1) * np.outer(self.frame[(f, j)][:, 0], self.frame[(f, j)][:, 0])
        self.skin = {q: p if q is None else self.stretch(p, q) for q, p in self.skin.items()}
        self.all_skin, self.some_skin = self.skin, {q: p[::3] for q, p in self.skin.items()}
        return self

    def stretch(self, p, key):
        """Points of the open hand as it was, carried by the bone `key`, where the longer finger has them."""
        return p if key is None or self.long == 1 else (p - self.was[0][key]) @ self.was[1][key].T + self.joint[key]

    # ---- posing
    def _turn(self, fn, j, s):
        """A joint's turn. `s` is the finger's (s1, s2, s3), for the thumb a 4th: which THUMB it
        closes from, and for the trigger finger a 4th: which LIFT."""
        T = self.step[(fn, j)][int(s[j])]
        return self.base[fn][s[3]] @ T if j == 0 and len(s) > 3 else T

    def place(self, closed):
        """{segment: (R, t)} in hand space for closed = {finger: (s1, s2, s3)}, steps 0..STEPS."""
        out = {None: (np.eye(3), np.zeros(3))}
        for fn, _ in FINGERS:
            Rp, tp = np.eye(3), np.zeros(3)
            for j in range(3):
                T, o = self._turn(fn, j, closed[fn]), self.joint[(fn, j)]
                R = Rp @ T
                tp = Rp @ (o - T @ o) + tp
                Rp = R
                out[(fn, j)] = (R, tp)
        return out

    def close(self, fn, solid, seat, cross=None):
        """Close one finger on whatever `solid(points)` says is there. Returns (steps, segments that touched)."""
        if self.fast is not None and self.fast.solid == solid:
            return self.fast.close(fn, seat, cross, STEPS)
        R0, t0 = seat
        at, stop, hit = [0, 0, 0], [False] * 3, set()
        more = () if cross is None else (cross,)

        def sunk(s):
            Rp, tp = np.eye(3), np.zeros(3)
            bad = []
            for j in range(3):
                T, o = self._turn(fn, j, tuple(s) + more), self.joint[(fn, j)]
                tp = Rp @ (o - T @ o) + tp
                Rp = Rp @ T
                p = self.skin[(fn, j)]
                n = int(solid((p @ Rp.T + tp) @ R0.T + t0).sum())
                if n > max(2, SOFT * len(p)):
                    bad.append(j)
            return bad

        now = sunk(at)
        if now:
            return tuple(at) + more, None                              # it starts inside: this seat does not work
        while not all(stop):
            nxt = [a if s else a + 1 for a, s in zip(at, stop)]
            if max(nxt) > STEPS:
                break
            bad = sunk(nxt)
            if bad:
                hit.update(bad)
                for j in range(max(bad) + 1):
                    stop[j] = True
                if max(bad) == 2 and not all(stop):
                    stop = [True] * 3
                continue
            at = nxt
        return tuple(at) + more, hit

    def pad(self, fn, closed, seat):
        """Where the finger's pad (the palm side of its last bone) is, model space."""
        R, t = self.place(closed)[(fn, 2)]
        tip, j = self.open[fn], self.joint[(fn, 2)]
        mid = j + (tip - j) * 0.55
        n = self.frame[(fn, 2)][:, 1]                           # palmward
        reach = max(((self.skin[(fn, 2)] - mid) @ n).max() * 0.9, 0.3)
        return seat[0] @ (R @ (mid + n * reach) + t) + seat[1]

    def seat_on(self, grid, grip, say=lambda *_: None, places=None):
        """Find where the hand sits on a grip and close it. Tries a range of turns and offsets and keeps the best.
        places: [(turn, back, up)] to try instead of the whole range (forge2/qvr.py finds them with Quake VR's solver)."""
        self.seen = {}
        try:
            return self._seat_on(grid, grip, say, places)
        finally:
            self.fast = None

    def _quick(self, solid):
        """The C loops for this weapon and the skin in use now, if there are any (forge2/fast). The same answers, sooner."""
        self.fast = fast.Fast(self, solid, SOFT) if fast.Fast.can(solid) else None

    def _inside(self, p, R, t, solid):
        """How many of these points, turned and moved, are in the weapon."""
        return self.fast.count(p, R, t) if self.fast is not None and self.fast.solid == solid else int(solid(p @ R.T + t).sum())

    def _seat_on(self, grid, grip, say, places=None):
        solid = grid.solid_at
        self.skin = self.some_skin
        self._quick(solid)
        K = _unit(np.asarray(grip.up, float))
        F = np.asarray(grip.ahead, float)
        F = _unit(F - K * (F @ K))
        N = np.cross(K, F)
        base = np.array([F, N, K]).T
        palm = self.skin[None]
        palm = palm[palm[:, 0] > palm[:, 0].min() + 3.5]
        pc = np.median(palm[palm[:, 1] > np.percentile(palm[:, 1], 80)], 0)     # the face of the palm
        best = None
        four = ['middle', 'ring', 'pinky'] + ([] if grip.trigger is not None else ['index'])

        arm = None if grip.arm is None else _unit(np.asarray(grip.arm, float))
        far = 8 if grip.trigger is not None else 4             # what the thumb's side is worth

        def attempt(yaw, back, up, tilt=0):
            nonlocal best
            R = base @ turn((0, 1, 0), tilt) @ turn((0, 0, 1), yaw)
            hold = np.array([back, pc[1], 0.0])                  # `back`: along the hand, from the middle knuckle
            want = np.asarray(grip.at, float) + K * up
            for off in np.arange(-0.5, 5.0, CELL):              # come in until the palm just clears
                t = want - R @ hold - R[:, 1] * off
                if self._inside(palm, R, t, solid) <= PALM_SOFT * len(palm):
                    break
            else:
                return
            seat, got, score = (R, t), {}, -0.8 * off
            if arm is not None:                                 # the forearm runs from the hand back along -x
                if grip.bends:
                    down, back_, off_ = wrist_to(R, arm)
                    score -= 30 * (1 - off_) + 12 * (back_ / 50) ** 2 + 4 * (down / 20) ** 2      # a wrist at its limit is no way to hold anything
                else:
                    score -= 18 * (1 - -R[:, 0] @ arm)
            for fn in four:
                s, hit = self.close(fn, solid, seat)
                if hit is None:
                    return
                got[fn] = s
                score += {0: -4}.get(len(hit), 1.0 + 1.5 * (2 in hit) + 0.8 * (1 in hit) + 0.5 * (0 in hit))
            if grip.trigger is not None:                        # the trigger comes before a comfortable palm
                got['index'], miss = self._to_trigger(solid, seat, np.asarray(grip.trigger, float))
                score -= 9 * max(0, miss - 0.2) + (60 * max(0, miss - .81) if grip.rest is not None else 0)
            if grip.rest is not None:                           # chosen with the thumb, below
                pool.append((score, seat, got, yaw, back, up, tilt))
                return
            if best is not None and score + 2 + far <= best[0]:
                return
            got['thumb'], plus = self._thumb(solid, seat, got, want, far)
            if best is None or score + plus > best[0]:
                best = (score + plus, seat, got, yaw, back, up, tilt)
                self.seen = dict(score=float(score + plus), thumb=plus > -25.0)      # what grips.judge asks about

        pool = []
        lean = (0,) if arm is None else (-60, -45, -30, -15, 0, 15, 30, 45, 60)     # a support hand lies across the barrel
        for yaw, back, up in places or ():
            for tilt in lean:
                attempt(yaw, back, up, tilt)
        for yaw in () if places else range(-60, 31, 10) if arm is None else range(-60, 61, 15):
            for back in np.arange(-5.0, 2.6, 0.75):             # the hollow of the palm .. the first finger bones
                for up in np.arange(grip.slip[0], grip.slip[1] + 0.01, 0.5 if arm is None else 1.5):
                    for tilt in lean:
                        attempt(yaw, back, up, tilt)
        def with_thumb():
            nonlocal best
            pool.sort(key=lambda q: -q[0])
            picked = []
            for q in pool:                                      # the best holds that are not each other's neighbours
                if len(picked) < 60 and all(abs(q[3] - p[3]) > 9 or abs(q[4] - p[4]) > .7 or abs(q[5] - p[5]) > .9 for p in picked) or best is not None:
                    picked.append(q)
            for q in picked:
                s, plus = self.rest_thumb(solid, q[1], q[2], grip.at, grip.rest, True)
                if s is not None and (best is None or q[0] + THUMB_WORTH * plus > best[0]):
                    best = (q[0] + THUMB_WORTH * plus, q[1], dict(q[2], thumb=s), *q[3:])
                    self.seen = dict(score=float(best[0]), thumb=True)
            pool.clear()

        if grip.rest is not None:
            with_thumb()
        if best is not None:
            _, _, _, yaw, back, up, tilt = best
            for dy in (-5, 0, 5):
                for db in (-0.35, 0, 0.35):
                    for du in (-0.25, 0, 0.25):
                        attempt(yaw + dy, back + db, up + du, tilt)
            if grip.rest is not None:
                with_thumb()
        if best is None:
            raise ValueError('no way to seat the hand on this grip')
        score, seat, got, yaw, _, _, _ = best
        self.skin = self.all_skin
        self._quick(solid)
        for fn in got:
            if fn == 'thumb' and grip.rest is not None:
                continue
            if fn != 'index' or grip.trigger is None:
                s = self.close(fn, solid, seat, *got[fn][3:])
                got[fn] = s[0] if s[1] is not None else got[fn]
        say('score %.1f, turned %d degrees, thumb swung %d and opened %d degrees' % ((score, yaw) + THUMB[got['thumb'][3]]))
        return seat, got

    def _thumb(self, solid, seat, got, middle, far=4):
        """The thumb's own rule: it opposes. It swings across the palm, then closes, and takes the swing that lands its
        last bone on the weapon without going through the fingers already there."""
        P = self.place(dict({f: (0, 0, 0) for f, _ in FINGERS}, **got))
        others = cKDTree(np.concatenate([self.skin[k] @ P[k][0].T + P[k][1] for k in P if k and k[0] != 'thumb']))
        best = ((0, 0, 0, 0), -25.0)
        for c in range(56):
            s, hit = self.close('thumb', solid, seat, c)
            if hit is None:
                continue
            Q = self.place(dict({f: (0, 0, 0) for f, _ in FINGERS}, thumb=s))
            mine = np.concatenate([self.skin[('thumb', j)] @ Q[('thumb', j)][0].T + Q[('thumb', j)][1] for j in (1, 2)])
            crowd = (others.query(mine, distance_upper_bound=0.25)[0] < 0.25).mean()
            plus = (2.0 if 2 in hit else 1.2 if hit else 0.0) - 12 * crowd - 0.006 * (abs(THUMB[c][0]) + abs(THUMB[c][1] - 10)) - 0.02 * max(0, max(s[:3]) - 30)
            plus += far * np.clip(self.thumb_across(s, seat, middle) / 1.2, -1, 1)
            if plus > best[1]:
                best = (s, plus)
        return best

    def rest_thumb(self, solid, seat, got, middle, wish, rough=False):
        """Lay the thumb down the way a thumb lies: along `wish` (model space), hardly bent, touching, on the far side of
        what is held. `_thumb` only asks that it closes on something, and that can hurt to look at."""
        full = dict({f: (0, 0, 0) for f, _ in FINGERS}, **got)
        P = self.place(full)
        others = cKDTree(np.concatenate([self.skin[k] @ P[k][0].T + P[k][1] for k in P if k and k[0] != 'thumb']))
        w = seat[0].T @ _unit(np.asarray(wish, float))
        J, tip = [self.joint[('thumb', j)] for j in range(3)], self.open['thumb']
        skin = [self.skin[('thumb', j)] for j in range(3)]
        skin = [p[::max(1, len(p) // 160)] for p in skin]
        near = .28 * np.r_[np.eye(3), -np.eye(3)]
        inside = lambda p: solid(p @ seat[0].T + seat[1])
        best = (None, -1e9)
        S1, S2, S3 = ((0, 12, 24), (0, 10, 22), (0, 10)) if rough else ((0, 6, 12, 18, 24), (0, 5, 10, 16, 22, 30), (0, 5, 10, 16, 22))
        for c in range(56, len(THUMB)):
            sw, op = THUMB[c]
            if rough and (sw % 20 or op % 10):
                continue
            for s1 in S1:
                for s2 in S2:
                    for s3 in S3:
                        if s3 > s2 + 6:
                            continue                             # a last joint does not bend by itself
                        s = (s1, s2, s3, c)
                        R, t, B = np.eye(3), np.zeros(3), []
                        for j in range(3):
                            T = self._turn('thumb', j, s)
                            t = R @ (J[j] - T @ J[j]) + t
                            R = R @ T
                            B.append((R, t))
                        a, b, e = B[1][0] @ J[1] + B[1][1], B[2][0] @ J[2] + B[2][1], B[2][0] @ tip + B[2][1]
                        d1, d2 = _unit(b - a), _unit(e - b)
                        score = 14 * (d2 @ w - 1) + 7 * (d1 @ w - 1) - .025 * max(0, s2 - 10) - .03 * max(0, s3 - 10) - .04 * max(0, s1 - 10)
                        score -= .015 * abs(sw) + .01 * max(0, op - 30) + .03 * max(0, -op)
                        mid = seat[0] @ ((b + e) / 2) + seat[1]
                        score += 7 * float(np.clip((mid - np.asarray(middle, float)) @ seat[0][:, 1] / 1.2, -1, 1))
                        if score + 4 <= best[1]:
                            continue
                        if any(self._inside(p, seat[0] @ r, seat[0] @ u + seat[1], solid) > max(2, k * len(p)) for p, (r, u), k in zip(skin, B, (.105, .07, .045))):      # flesh gives most at its root
                            continue
                        q = [p @ r.T + u for p, (r, u) in zip(skin, B)]
                        for p, worth in ((q[2], 4.0), (q[1], 1.6)):
                            n = max(inside(p + d).mean() for d in near)
                            score += worth * min(1, n / .12)
                        m = np.concatenate(q[1:])
                        score -= 14 * (others.query(m, distance_upper_bound=.25)[0] < .25).mean()
                        if score > best[1]:
                            best = (s, score)
        return best

    def thumb_across(self, s, seat, middle):
        """How far past the middle of the handle the thumb's last bone lies, cm, measured away from the palm. Above zero
        the hand is round the handle; below it the thumb lies along the near side, which is not holding."""
        R, t = self.place(dict({f: (0, 0, 0) for f, _ in FINGERS}, thumb=s))[('thumb', 2)]
        mid = (self.joint[('thumb', 2)] + self.open['thumb']) / 2
        return float((seat[0] @ (R @ mid + t) + seat[1] - np.asarray(middle, float)) @ seat[0][:, 1])

    def _to_trigger(self, solid, seat, trig):
        """The index finger's own rule: its pad on the trigger, through nothing."""
        if self._reach is None:                                 # every way the finger can lie, and where its pad is then, in the hand
            full, c, at = {fn: (0, 0, 0) for fn, _ in FINGERS}, [], []
            keep, self.skin = self.skin, self.some_skin
            for up in range(len(LIFT)):
                for a in range(0, STEPS + 1, 3):
                    for b in range(0, STEPS + 1, 3):
                        full['index'] = q = (a, b, min(STEPS, int(b * 0.7)), up)
                        c.append(q)
                        at.append(self.pad('index', full, (np.eye(3), np.zeros(3))))
            self.skin = keep
            self._reach = c, np.array(at)
        c, at = self._reach
        d = np.linalg.norm(at @ seat[0].T + seat[1] - trig, axis=1)
        far = sorted((float(v + 0.004 * LIFT[q[3]]), float(v), q) for v, q in zip(d, c))
        for _, d, c in far[:60]:                                # the nearest one that goes through nothing
            if self._clear('index', c, solid, seat):
                return c, d
        return (0, 0, 0, 0), 9.0

    def _clear(self, fn, c, solid, seat):
        P = self.place({f: (c if f == fn else (0, 0, 0)) for f, _ in FINGERS})
        for j in range(3):
            p = self.skin[(fn, j)]
            R, t = P[(fn, j)]
            if self._inside(p, seat[0] @ R, seat[0] @ t + seat[1], solid) > max(2, SOFT * 1.5 * len(p)):
                return False
        return True

    def deepest(self, solid, seat, closed):
        """{segment: share of its skin inside the weapon}: the check after the solve."""
        out = {}
        for key, (R, t) in self.place(closed).items():
            p = self.skin[key]
            out[key] = float(solid((p @ R.T + t) @ seat[0].T + seat[1]).mean())
        return out

    def engine_pose(self, name, closed, side='R'):
        """VRHANDPOSE lines: each joint's turn from the open hand, in its own bone frame. The left hand is the mirror."""
        out = []
        for fn, _ in FINGERS:
            for j in range(3):
                T, F = self._turn(fn, j, closed[fn]), self.frame[(fn, j)]
                x, y, z, w = _mat_quat(F.T @ T @ F)
                if side == 'L':
                    x, y = -x, -y
                out.append('rot  %-28s %s  %-6s %d  %+.6f %+.6f %+.6f %+.6f' % (name, side, fn, j + 1, x, y, z, w))
        return out
