"""The set's glove as a body's own hand, for RSQ Avatar's Doomguy: five poses (open, relax, grip, fist, point) in the controller's own frame, cm, a right hand's.
    $F2PY examples/vanilla/glove_for_avatar.py <out.npz>          (its picture is a built set's models/<set>/open_hand.png)"""
import importlib.util, os, sys
import numpy as np
from forge2 import gamehand, hand as handmod
from forge2.gun import FIST, FREE_BEND, GRIP, HAND, HOLD
sys.path.insert(0, 'examples/vanilla'); from glove_wrists import end
T = lambda c, o: handmod.THUMB.index((c, o))
P = dict(open=dict(thumb=(5, 5, 5, T(15, 10)), index=(7, 9, 7), middle=(9, 12, 8), ring=(11, 13, 9), pinky=(11, 12, 9)),
         relax=dict(thumb=(9, 9, 8, T(15, 10)), index=(13, 16, 12), middle=(16, 19, 14), ring=(18, 20, 15), pinky=(18, 20, 15)),
         grip=dict(thumb=(14, 14, 12, T(30, 0)), index=(20, 24, 16), middle=(24, 28, 22), ring=(26, 29, 23), pinky=(27, 29, 23)),
         fist=FIST, point=dict(FIST, index=(2, 3, 2)))
gh = gamehand.GameHand(handmod.Hand(handmod.SKELETON).lengthen(1.25), style='glove'); V, N = [], []
for k, c in P.items():
    _, v, n, uv, t = gh.pose(c, FREE_BEND)[0]; V.append(v @ HAND.T + GRIP - HAND @ HOLD); N.append(n @ HAND.T)
np.savez_compressed(sys.argv[1], pos=np.array(V, np.float32), nrm=np.array(N, np.float32), uv=np.array(uv, np.float32), tris=np.array(t, np.int32), wrist=end(V[2], GRIP), names=list(P)); print(len(V[0]), 'points', len(t), 'triangles, its open end', end(V[2], GRIP).round(2))
