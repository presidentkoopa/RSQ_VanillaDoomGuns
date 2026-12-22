"""HIS CUFFS, for a hand that is seen up close. The gauntlets flare into four fins that stand up past the wrist: in the eyes of whoever wears him they hide the gun.
The last third of each forearm piece is drawn in to a sleeve that ends just behind the wrist. After bake.py, before wrist.py. (python3 cuff.py <avatar folder>)"""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh
A = sys.argv[1]; t = open(A + '/zscript/rsqav/consts.zs').read(); L = [float(x) for x in re.findall(r'return ([\d.]+);', t[t.index('double ArmL2('):])[:2]]
U = 67.66 / 165.0                                   # model units a centimetre
END, FROM = -.6 * U, 8.0 * U                        # the sleeve ends .6 cm past the wrist joint, and starts drawing in 8 cm before it
WIDE = 4.0 * U                                      # and is this wide there: the glove's own cuff
for side, l in zip('rl', L):
    p = A + '/models/rsqav/farm_%s.md3' % side; s = mesh.join(mesh.read(p), 'farm_' + side); P = s['pos'][0].copy()
    d = -P[:, 2]; r = np.linalg.norm(P[:, :2], axis=1); print(side, 'length', l, [(round(k, 1), round(float(r[(d >= k) & (d < k + 1)].max(initial=0)), 2)) for k in np.arange(-3, 14)])
    k = np.clip((d - (l - FROM)) / FROM, 0, 1); lim = (1 - k) * np.maximum(r, WIDE) + k * WIDE
    ring = d > l - FROM * 1.4; big = float(np.percentile(r[(d > l - FROM * 1.8) & (d <= l - FROM)], 80)) if ((d > l - FROM * 1.8) & (d <= l - FROM)).any() else WIDE * 1.5
    lim = np.minimum(lim, (1 - k) * max(big, WIDE) + k * WIDE); f = np.where(ring, np.minimum(1, lim / np.maximum(r, 1e-6)), 1)
    P[:, :2] *= f[:, None]; P[:, 2] = -np.minimum(d, l - END)
    a, b, c = (P[s['tris'][:, i]] for i in range(3)); n = np.cross(b - a, c - a); keep = np.linalg.norm(n, axis=1) > 1e-4
    old = s['nrm'][0]; w = np.sign((np.cross(b - a, c - a) * old[s['tris'][:, 0]]).sum()); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, s['tris'][:, i], n * w)
    q = np.unique(np.round(P * 64).astype(int), axis=0, return_inverse=True)[1].ravel(); G = np.zeros((q.max() + 1, 3)); np.add.at(G, q, N); N = G[q]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    keep &= P[s['tris']][:, :, 2].max(1) < 1.9            # and the skin over the elbow is the upper arm's piece alone: on this one it stood up in a spike when the arm bends
    s['pos'], s['nrm'], s['tris'] = P[None], np.where((f < 1)[:, None], N, old)[None], s['tris'][keep]; mesh.write(p, [s])
    r = np.linalg.norm(P[:, :2], axis=1); d = -P[:, 2]; print('   now', [(round(k, 1), round(float(r[(d >= k) & (d < k + 1)].max(initial=0)), 2)) for k in np.arange(0, 12)])
