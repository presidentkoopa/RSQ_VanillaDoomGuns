"""No looking into a wrist: every open end of the arms and of the gauntlets gets a lid.

The owner, 2026-12-23, Arms Test 2 in his headset: "i can still see inside of my wrists when i move my hands around why aren't the wrists just solid?"
What was open: the set's gauntlets (forge2/suit.py leaves three open ends at the wrist, the cuff 4.4 cm across), which both marines wear on every gun
now; the mouth of both marines' sleeves; and both ends of the upper arms. A held model is drawn one-sided, so through an open end you see the floor.
RSQ Avatar's own wrist.py closes the body's own hands this way; these it never saw.

    close(md3 bytes, skin picture) -> md3 bytes, how many ends were closed
Each lid is one plain colour: the spot of the skin that is nearest the middle colour of its own rim (wrist.py's rule), so it follows every skin the
model wears. Run on a pack by arms_pack.py; the repo's own models are not touched."""
import os, sys, tempfile
import numpy as np
from PIL import Image
def close(data, skin):
    import md3lite as md3io, md3lite as wrist
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'a.md3'); open(p, 'wb').write(data); s = md3io.read_md3(p)
        tex = np.asarray(Image.open(skin).convert('RGB')); n = 0
        for again in range(5):                           # where two ends share a point the first pass finds one of them: go round until none is left
            R = wrist.rims(s)
            if not R: break
            for loop in R: s = wrist.lid(s, loop, wrist.plain(s, loop, tex)[0]); n += 1
        if not n: return data, 0
        q = os.path.join(d, 'b.md3'); md3io.write_md3(q, list(s['pos']), list(s['nrm']), s['uv'], s['tris'], 'rsqav', s['frames'])
        t = md3io.read_md3(q); assert not wrist.rims(t), 'an end is still open'
        return open(q, 'rb').read(), n
def wrist(data, skin, joint, radius):
    """A WRIST IN THE SLEEVE for a body that had none (Doomguy: his own glove ran up inside it, the gauntlet ends at the joint). As RSQ Avatar's
    wrist.py does for the others: a ball on the wrist joint, as thick as the hand's end, in the colour of the sleeve's own mouth. The hand turns about
    that joint, so however far it bends there is wrist between sleeve and hand and not a slit to look through. It is no wider than the gauntlet's cuff.
    joint: how far down the forearm the joint is, in the model's own measure on its first frame's scale (consts ArmL2); radius: the same measure.
    A model with several lengths (arm_fore, the layer's) has the ball on each, as long as that frame is."""
    import md3lite as md3io, md3lite as W
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'a.md3'); open(p, 'wb').write(data); s = md3io.read_md3(p)
        tex = np.asarray(Image.open(skin).convert('RGB')); P0 = s['pos'][0]
        mouth = min(W.rims(s), key=lambda l: P0[l][:, 2].mean())                # the open end farthest down the arm, before it is closed
        uv = W.plain(s, mouth, tex)[0]
        around, down = 12, 7; N = []; T = []
        for j in range(down + 1):
            for i in range(around):
                a, q = np.pi * j / down, 2 * np.pi * i / around; N.append([np.sin(a) * np.cos(q), np.sin(a) * np.sin(q), np.cos(a)])
        N = np.array(N)
        for j in range(down):
            for i in range(around):
                a, b = j * around + i, j * around + (i + 1) % around; T += [(a, a + around, b), (b, a + around, b + around)]
        T = np.array([x for x in T if np.linalg.norm(np.cross(N[x[1]] - N[x[0]], N[x[2]] - N[x[0]])) > 1e-9])
        a, b, c = (P0[s['tris'][:, k]] for k in range(3)); wind = np.sign((np.cross(b - a, c - a) * s['nrm'][0][s['tris'][:, 0]]).sum())
        a, b, c = (N[T[:, k]] for k in range(3))
        if wind * (np.cross(b - a, c - a) * N[T[:, 0]]).sum() < 0: T = T[:, ::-1]
        pos, nrm = [], []
        for f in range(len(s['pos'])):
            Q = s['pos'][f]; k = Q[:, 2].min() / P0[:, 2].min()              # how much longer this frame is than the first
            pos.append(np.vstack([Q, np.array([0, 0, -joint * k]) + N * radius * (1, 1, k)])); n = N / (1, 1, k); nrm.append(np.vstack([s['nrm'][f], n / np.linalg.norm(n, axis=1, keepdims=True)]))
        q = os.path.join(d, 'b.md3'); md3io.write_md3(q, pos, nrm, np.vstack([s['uv'], np.tile(uv, (len(N), 1))]), np.vstack([s['tris'], T + len(P0)]), 'rsqav', s['frames'])
        return open(q, 'rb').read()
# The gauntlets on the guns and the arm pieces: what is drawn HELD, which the engine draws one-sided. NOT the torso, the legs or the feet, though
# every one of them has open ends too (the torso eight to eleven): a piece in the world is drawn from both sides, so through an open end you see its
# own inside, not the floor, and a lid there is a flat patch in one colour that you look down on through the faded torso. Tried on the rig
# 2026-12-23 (both marines' thighs): worse with the lids, the Slayer's two black ovals.
WHICH = lambda n: n.endswith('.md3') and (n.startswith('models/rsqav/vdvr_') or (n.split('/')[1] in ('rsqav', 'rsqavdg') and n.split('/')[-1].split('.')[0] in
        ('farm_l', 'farm_r', 'uarm_l', 'uarm_r', 'arm_fore', 'arm_upper')))
SKIN = {'rsqav': 'models/rsqav/rsqav.png', 'rsqavdg': 'models/rsqavdg/doomguy.png'}
