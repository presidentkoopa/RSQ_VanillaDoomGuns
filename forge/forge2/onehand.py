"""The one hand: the detailed hand with its bones in it, for every gun of a set. A grip is where the wrist is and fifteen finger turns.

    write(path, gh, {'rest': [closed], 'rifle': [closed, pulled], ...}, seats={name: (R, t)}, bend={name: degrees})

    rider(path, gh, name, v, n, uv, tris, clip)                    a thing held in one of those grips, riding on the palm

One .iqm holds the hand's shape once and every grip as a named clip of a few numbers. The game plays a clip by name and moves the
fingers from one to the next by itself (forge2/kit/onehand.zs). A clip with two poses or more is a movement: a trigger being pulled.
Any hand made on the same bones wears the same clips. Hand space and finger steps are hand.py's; `seats` put the hand in the gun's or
the controller's space exactly as gun.py does."""
import struct

import numpy as np

from . import gamehand, hand as handmod
from .hand import _mat_quat

BONES = ['seat', 'palm', 'arm'] + ['%s%d' % (f, j + 1) for f, _ in handmod.FINGERS for j in range(3)]
PARENT = [-1, 0, 1] + [1 if j == 0 else 2 + 3 * i + j for i in range(5) for j in range(3)]
KEY = {k: (1 if k is None else 3 + 3 * [f for f, _ in handmod.FINGERS].index(k[0]) + k[1]) for k in gamehand.KEYS}


def skinned(gh):
    """[(name, verts, normals, uv, tris, bones (n, 4), weights (n, 4))] at rest. The arm takes over from the palm across the wrist."""
    def arm(p):
        w = np.clip((-7.6 - p[:, 0]) / 3.2, 0, 1)
        return w * w * (3 - 2 * w)
    out = []
    W = np.zeros((len(gh.v), len(BONES)))
    full = gh.weights()
    for c, k in enumerate(gamehand.KEYS):
        W[:, KEY[k]] += full[:, c]
    a = arm(gh.v)
    W[:, 2] = W[:, 1] * a
    W[:, 1] *= 1 - a
    C = np.zeros((len(gh.cv), len(BONES)))
    C[:, 2] = arm(gh.cv)
    C[:, 1] = 1 - C[:, 2]
    for name, v, t, uv, weld, w in (('hand', gh.v, gh.t, gh.uv, gh.weld, W), ('cuff', gh.cv, gh.ct, gh.cuv, gh.cweld, C))[:2 if gh.cuff else 1]:
        i = np.argsort(-w, 1)[:, :4]
        q = np.take_along_axis(w, i, 1)
        q = q / q.sum(1, keepdims=True)
        b = np.floor(q * 255).astype(int)
        b[:, 0] += 255 - b.sum(1)
        out.append((name, np.asarray(v, float), gh.normals(np.asarray(v, float), t, weld), uv, t, i, b))
    return out


def rests(hand):
    """Where each bone is at rest, from its parent, cm."""
    at = [np.zeros(3), np.zeros(3), np.array([gamehand.WRIST, 0, 0])] + [hand.joint[(f, j)] for f, _ in handmod.FINGERS for j in range(3)]
    return [a - (at[p] if p >= 0 else 0) for a, p in zip(at, PARENT)]


def pose(hand, closed, seat=None, bend=0.0):
    """One grip as numbers: [(place, quaternion x y z w)] a bone."""
    from .contract import turn
    R, t = seat if seat is not None else (np.eye(3), np.zeros(3))
    off = rests(hand)
    down, back = bend if isinstance(bend, tuple) else (bend, 0.0)      # the wrist, as gamehand.bend_wrist
    out = [(np.asarray(t, float), _mat_quat(np.asarray(R, float))), (off[1], (0, 0, 0, 1)), (off[2], _mat_quat(turn((0, 0, 1), back) @ turn((0, 1, 0), -down)))]
    for i, (f, _) in enumerate(handmod.FINGERS):
        for j in range(3):
            out.append((off[3 + 3 * i + j], _mat_quat(hand._turn(f, j, closed[f]))))
    return out


def rider(path, gh, name, v, n, uv, tris, seat):
    """Something in the hand: v, n where it is drawn while the hand is at `seat`. It is drawn with the hand's bones, so it goes where the palm goes."""
    R, t = np.asarray(seat[0], float), np.asarray(seat[1], float)
    i, w = np.zeros((len(v), 4), int), np.zeros((len(v), 4), int)
    i[:, 0], w[:, 0] = 1, 255
    rest = {f: (0, 0, 0) for f, _ in handmod.FINGERS}
    return write(path, gh, {'rest': [rest]}, parts=[(name, (np.asarray(v, float) - t) @ R, np.asarray(n, float) @ R, np.asarray(uv, float), np.asarray(tris, int), i, w)])


def write(path, gh, clips, seats=None, bend=None, rate=35.0, mirror=False, parts=None):
    """clips: {name: [closed, ...]}. mirror: the other hand; grips and seats are still given as the right hand's on a mirrored gun, as
    hand.py solves a left one."""
    seats, bend = seats or {}, bend or {}
    parts = parts or skinned(gh)
    if mirror:
        parts = [(a, v * (1, -1, 1), n * (1, -1, 1), uv, t[:, ::-1], i, w) for a, v, n, uv, t, i, w in parts]
    flat = np.array([1, -1, 1.0]) if mirror else np.ones(3)
    spin = np.array([-1, 1, -1, 1.0]) if mirror else np.ones(4)
    text, at = bytearray(b'\0'), {}

    def s(x):
        if x not in at:
            at[x] = len(text)
            text.extend(x.encode() + b'\0')
        return at[x]
    meshes, V, N, U, T, BI, BW, nv, nt = b'', [], [], [], [], [], [], 0, 0
    for name, v, n, uv, t, i, w in parts:
        meshes += struct.pack('<6I', s(name), s(name), nv, len(v), nt, len(t))
        T.append(np.asarray(t) + nv)
        V.append(v), N.append(n), U.append(uv), BI.append(i), BW.append(w)
        nv, nt = nv + len(v), nt + len(t)
    joints = b''.join(struct.pack('<Ii10f', s(b), p, *(o * flat), 0, 0, 0, 1, 1, 1, 1) for b, p, o in zip(BONES, PARENT, rests(gh.hand)))
    F, anims = [], b''
    for name, poses in clips.items():
        anims += struct.pack('<3IfI', s(name), len(F), len(poses), rate, 0)
        for c in poses:
            F.append([np.r_[p * flat, np.asarray(q) * spin] for p, q in pose(gh.hand, c, seats.get(name), bend.get(name, 0.0))])
    F = np.array(F, float)                                       # frame, bone, 7
    for k in range(1, len(F)):                                   # the near way round between one grip and the next
        far = (F[k, :, 3:] * F[k - 1, :, 3:]).sum(-1) < 0
        F[k, far, 3:] *= -1
    lo, span = F.min(0), F.max(0) - F.min(0)
    poses, live = b'', []
    for b, p in enumerate(PARENT):
        mask = sum(1 << k for k in range(7) if span[b, k] > 1e-7)
        live += [(b, k) for k in range(7) if mask >> k & 1]
        poses += struct.pack('<iI20f', p, mask, *lo[b], 1, 1, 1, *(span[b] / 65535), 0, 0, 0)
    frames = np.stack([np.round((F[:, b, k] - lo[b, k]) / span[b, k] * 65535) for b, k in live], 1).astype('<u2').tobytes() if live else b''
    V, N, U, BI, BW, T = map(np.concatenate, (V, N, U, BI, BW, T))
    tan = np.cross(N, (0, 0, 1.0))
    tan = np.c_[tan / np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-6), np.ones(len(N))]
    arrays = [(0, 7, 3, V.astype('<f4')), (1, 7, 2, U.astype('<f4')), (2, 7, 3, N.astype('<f4')), (3, 7, 4, tan.astype('<f4')), (4, 1, 4, BI.astype('u1')), (5, 1, 4, BW.astype('u1'))]
    bounds = np.tile(np.r_[V.min(0) - 30, V.max(0) + 30, 60, 60], (len(F), 1)).astype('<f4').tobytes()
    while len(text) % 4:
        text.append(0)
    head, body, o = {}, b'', 16 + 27 * 4

    def put(name, data):
        nonlocal body
        body += b'\0' * (-len(body) % 4)
        head[name] = o + len(body)
        body += data
    put('text', bytes(text)), put('meshes', meshes)
    head['va'] = o + len(body)
    off, data, va = head['va'] + 20 * len(arrays), b'', b''
    for kind, fmt, size, a in arrays:
        va += struct.pack('<5I', kind, 0, fmt, size, off + len(data))
        data += a.tobytes()
    put('va', va + data), put('tris', T.astype('<u4').tobytes()), put('joints', joints), put('poses', poses), put('anims', anims), put('frames', frames), put('bounds', bounds)
    h = [2, o + len(body), 0, len(text), head['text'], len(parts), head['meshes'], len(arrays), nv, head['va'], nt, head['tris'], 0, len(BONES), head['joints'], len(BONES), head['poses'],
         len(clips), head['anims'], len(F), len(live), head['frames'], head['bounds'], 0, 0, 0, 0]
    open(path, 'wb').write(b'INTERQUAKEMODEL\0' + struct.pack('<27I', *h) + body)
    return dict(bones=len(BONES), triangles=nt, clips=len(clips), poses=len(F), numbers=len(live), bytes=o + len(body))
