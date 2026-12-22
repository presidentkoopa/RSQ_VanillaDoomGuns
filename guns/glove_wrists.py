"""The glove lines of RSQAVHND.txt (mainglove, offglove), for the avatar's body that wears the set's own gloves (Doomguy): where the open end of each gun's glove is.
gun.py writes them itself since; this adds them to a set that was built before.
    $F2PY examples/vanilla/glove_wrists.py <the set's out folder> <file to write>"""
import importlib.util, os, pickle, sys
import numpy as np
from forge2 import gamehand, hand as handmod, mesh
from forge2.gun import FIST, FREE_BEND, GRIP, HAND, HOLD
IN = -2.0                                                        # cm: his wrist is this far behind the glove's open end (seen in the game: his sleeve begins where the glove stops)
def end(v, palm):
    """the middle of a glove's open end, a little way in: the points farthest behind the palm"""
    d = np.linalg.norm(v - palm, axis=1); far = v[d > d.max() - 2.0].mean(0); ax = (far - palm) / np.linalg.norm(far - palm); k = (v - palm) @ ax; ring = v[k > k.max() - 1.2]; c = (ring.min(0) + ring.max(0)) / 2
    return c - ax * IN


def main():
    W = os.path.join(sys.argv[1], 'work'); S = 'examples/vanilla/set.py'
    sp = importlib.util.spec_from_file_location('vset', S); m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(S)); sp.loader.exec_module(m); s = next(v for v in vars(m).values() if type(v).__name__ == 'Set')
    L = []
    for g in s.guns:
        d = os.path.join(W, g.name.lower())
        if g.works == 'fist': continue
        st = pickle.load(open(os.path.join(d, 'seats.pkl'), 'rb')); k = next(k for k in ('main_thumb', 'main') if k in st); q = st[k]
        seat = next(x for x in (q if isinstance(q, (tuple, list)) else [q]) if isinstance(x, (tuple, list)) and len(x) == 4) if not (isinstance(q, (tuple, list)) and len(q) == 4) else q
        R, t = seat[0]; shift = GRIP - (R @ HOLD + t); shift[1] = 0
        v = np.concatenate([x[1] if np.asarray(x[1]).ndim == 2 else x[1][0] for x in mesh.read_md3(os.path.join(d, 'hand_main.md3')) if x[0] == 'hand'])
        L.append((g.name, 'main', end(np.asarray(v, float), R @ HOLD + t) + shift))
    gh = gamehand.GameHand(handmod.Hand(handmod.SKELETON).lengthen(s.fingers), style=s.hands); v = gh.pose(FIST, FREE_BEND)[0][1] @ HAND.T + GRIP - HAND @ HOLD
    f = end(v, GRIP); L = [('Fist', 'main', f)] + L + [('FreeHand', 'off', f)]
    open(sys.argv[2], 'w').write('// where the open end of the glove on each gun is, for RSQ Avatar: cm, x along the aim, y left, z up, a right hand\n' + ''.join('%s_%s %sglove %.2f %.2f %.2f\n' % (s.prefix, n, h, *w) for n, h, w in L))


if __name__ == '__main__':
    main()
