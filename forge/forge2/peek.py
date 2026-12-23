"""A quick look at a sculpt: its real shapes in flat colours, no studio, a few seconds.    python -m forge2.peek <weapon folder> <out.jpg> [right,left,front,back,top,under,eye] [only=part,part] [hide=part] [at=x,y,z span=cm]
Reads parts.npz (build it coarse for this: weapon.py 2.5). For shape, size and holes. Materials are the studio's business."""
import json
import os
import sys

import numpy as np

WAY = dict(right=(0, -1, .10), left=(0, 1, .10), front=(1, -.12, .12), back=(-1, 0, .25), top=(-.10, -.02, 1), under=(.12, -.4, -1), eye=(-.9, .22, .42), quarter=(-.6, -1, .5))
TONE = dict(walnut=(120, 70, 35), beech=(190, 140, 85), ebonite=(45, 45, 48), blued=(60, 64, 74), steel=(165, 168, 172), ground=(190, 192, 196), brass=(205, 160, 70), lead=(110, 110, 116))


def main(a):
    from PIL import Image, ImageDraw
    from . import view
    job, out = a[0], a[1]
    kv = dict(x.split('=', 1) for x in a[2:] if '=' in x)
    ways = next((x for x in a[2:] if '=' not in x), 'right,left,front,back,top,under').split(',')
    made = json.load(open(os.path.join(job, 'weapon.json')))['parts']
    D, M, i = np.load(os.path.join(job, 'parts.npz')), [], 0
    only, hide = kv.get('only', '').split(',') if kv.get('only') else None, kv.get('hide', '').split(',')
    for n, (mat, _) in made.items():
        if n + '_v' not in D.files or (only and n not in only) or n in hide:
            continue
        c = next((v for k, v in TONE.items() if k in str(mat)), (100 + 37 * (i % 4), 90 + 23 * (i % 5), 80 + 31 * (i % 3)))
        i += 1
        M.append((D[n + '_v'].astype(float), D[n + '_f'], np.zeros((len(D[n + '_v']), 2)), np.full((4, 4, 3), c, np.uint8), None))
    P = np.concatenate([m[0] for m in M])
    lo, hi = P.min(0), P.max(0)
    c = np.array([float(q) for q in kv['at'].split(',')]) if 'at' in kv else (lo + hi) / 2
    r = float(kv.get('span', np.linalg.norm(hi - lo))) / 2
    im = []
    for w in ways:
        q = np.array(WAY[w], float)
        q /= np.linalg.norm(q)
        g = view.draw(M, c + q * r * 2.3, c, size=(900, 560), fov=32, over=1)
        g = g if hasattr(g, 'convert') else Image.fromarray(np.asarray(g).astype(np.uint8))
        ImageDraw.Draw(g).text((8, 6), w, fill=(255, 230, 90))
        im.append(g.convert('RGB'))
    k = 1 if len(im) == 1 else 2
    s = Image.new('RGB', (900 * k, 560 * ((len(im) + k - 1) // k)))
    for j, g in enumerate(im):
        s.paste(g, (j % k * 900, j // k * 560))
    s.save(out, quality=90)
    print(out, s.size)


if __name__ == '__main__':
    main(sys.argv[1:])
