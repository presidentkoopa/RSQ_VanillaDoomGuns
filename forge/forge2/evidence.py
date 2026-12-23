"""Everything a card needs that is not his to say: the one launch (forge2/onelaunch.py), and one sheet of pictures a question for the eyes that will judge them.
Kept in cards/<set>/: read/ is this machine's (models, the log, the mod's own drawings), pictures/ goes with the card."""
import json
import os

import numpy as np

from . import onelaunch
from .robot import IWAD


def launch(s, d):
    f = os.path.join(d, 'read', 'launch.json')
    if os.path.exists(f) and json.load(open(f))['sha'] == s.sha:
        return json.load(open(f))
    got, frames, faults, n = onelaunch.run(s, os.path.join(d, 'read'))
    left, lf, L, stopped = onelaunch.left_handed(s, os.path.join(d, 'read'))
    out = dict(sha=s.sha, tests={k: [[[bool(a), b] for a, b in r], log] for k, (r, log) in got.items()}, frames=frames, faults=faults, launches=n, left=[left, lf, L, stopped])
    json.dump(out, open(f, 'w'))
    return out


def tile(pics, to, cols, size=(360, 360), names=()):
    from PIL import Image, ImageDraw
    pics = [p for p in pics if p is not None]
    if not pics:
        return None
    W = Image.new('RGB', (cols * size[0], (len(pics) + cols - 1) // cols * size[1]))
    for i, p in enumerate(pics):
        im = (Image.open(p) if isinstance(p, str) else p).convert('RGB').resize(size, Image.LANCZOS)
        ImageDraw.Draw(im).text((8, 6), names[i] if i < len(names) else str(i + 1), fill=(255, 235, 90))
        W.paste(im, (i % cols * size[0], i // cols * size[1]))
    W.save(to, quality=88)
    return to


def solid(s, n, tmp):
    """The model the player gets, from six sides."""
    from PIL import Image
    from . import view
    from .mesh import read_md3
    parts = ('body', 'charge', 'spin', 'bolt', 'trigger') + (('heldbody',) if s.g[n]['works'] == 'fist' else ())
    sk = np.asarray(Image.open(s.out(s.skin(n), tmp)).convert('RGB'))
    M = []
    for f in s.model(n, parts):
        for _, V, F, U in read_md3(s.out(f, tmp)):
            M.append((np.asarray(V, float), np.asarray(F).reshape(-1, 3), np.asarray(U, float), sk, None))
    P = np.concatenate([m[0] for m in M])
    c, r = (P.min(0) + P.max(0)) / 2, np.linalg.norm(P.max(0) - P.min(0)) / 2
    out = []
    for name, way, near in (('right side', (0, -1, .08), 1), ('left side', (0, 1, .08), 1), ('from the front, into it', (1, -.10, .10), .55), ('from behind, as he holds it', (-1, 0, .30), .6), ('from above', (-.12, -.02, 1), 1), ('from below', (.12, -.5, -1), 1)):
        w = np.array(way) / np.linalg.norm(way)
        im = view.draw(M, c + w * r * 3.7 * near, c, size=(640, 480), fov=32 if near == 1 else 26, over=2)
        out.append((name, im if hasattr(im, 'convert') else Image.fromarray(np.asarray(im).astype(np.uint8))))
    return out


def gather(s, d):
    read, pic = os.path.join(d, 'read'), os.path.join(d, 'pictures')
    os.makedirs(pic, exist_ok=True)
    print('the launch', flush=True)
    L = launch(s, d)
    pick = lambda f, k: [f[int(i)] for i in np.linspace(0, len(f) - 1, min(k, len(f)))] if f else []
    F = lambda n, t: [p for p in L['frames'].get('%s %s' % (n, t), []) if os.path.exists(p)]
    for n in s.guns:
        q = lambda k: os.path.join(pic, '%s_%s.jpg' % (n.lower(), k))
        v = solid(s, n, read)
        tile([p for _, p in v], q('1_model'), 3, (640, 480), [a for a, _ in v])
        tile(pick(F(n, 'look'), 16), q('2_held_shot_turned'), 4)
        tile(pick(F(n, 'reloading') or F(n, 'firing'), 24), q('3_loaded' if F(n, 'reloading') else '3_used'), 6)
        tile(pick(F(n, 'one_hand') or F(n, 'playing'), 25), q('4_trick'), 5)
        tile(pick(F(n, 'boom'), 12), q('5_blast'), 4)
        i, step = s.guns.index(n), L['left'][2]
        tile([p for p in L['left'][1][20 + i * step + 26:20 + i * step + step - 6:(step - 32) // 8] if os.path.exists(p)], q('6_left_handed'), 4)
        print('  pictures of ' + n, flush=True)
