"""Every material on the shelf, on one sheet, each on the same piece: a turned knob on a bevelled block.    python -m forge2.forged.samples <out folder> [name,name...]
Makes <out folder>/parts.npz, weapon.json and look.py; then:  studio.py job=<out folder> shot=sheet res=1100 spp=48 hand=0 glow=0 out=sheet.png, and
`samples <out folder> label sheet.png` writes the names under them."""
import json
import os
import re
import sys

import numpy as np

from .kit.solids import Vol, save


def names():
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit', 'shelf.py')).read()
    n = re.findall(r'^@material\ndef (\w+)', s, re.M) + re.findall(r"(\w+)=lambda:(?:metal|painted|polymer|timber|stone|leather|gem|pane|iron)\(", s) + re.findall(r"^LIB\['(\w+)'\]", s, re.M)
    n += re.findall(r'(\w+)=\(\(', s[s.index('METALS=dict('):s.index('for _k,_v in METALS')])
    return sorted(set(n))


def piece():
    v = Vol((-1.5, 1.5), (-.95, .75), (-1.1, 1.35), .025)
    v.add(v.plate([(-1.25, -.85), (1.25, -.85), (1.25, .15), (.75, .55), (-.75, .55), (-1.25, .15)], .45, r=.07))
    v.add(v.rody(0, -.15, .42, -.80, .5, .07) if hasattr(v, 'rody') else v.capsule((0, -.60, -.15), (0, .3, -.15), .36))
    v.cut(v.capsule((-.9, -.52, -.60), (.9, -.52, -.60), .09), r=.02)
    v.add(v.capsule((-.55, 0, .62), (.55, 0, .62), .30), r=.08)
    return v.mesh()


def label(out, picture):
    """Their names under them."""
    from PIL import Image, ImageDraw, ImageFont
    want, across = json.load(open(os.path.join(out, 'names.json')))
    a = Image.open(picture).convert('RGB')
    d, down, w = ImageDraw.Draw(a), -(-len(want) // across), a.width / across
    for i, n in enumerate(want):
        x, y = (i % across + .5) * w, (i // across + .97) * a.height / down
        d.text((a.width / 2 + (x - a.width / 2) * .97, a.height / 2 + (y - a.height / 2) * .97), n.replace('_', ' '), fill=(225, 220, 210), font=ImageFont.load_default(max(11, a.height // 62)), anchor='ms')
    a.save(picture)


def main(out, only=None, across=8):
    os.makedirs(out, exist_ok=True)
    v, f, b = piece()
    want = only or names()
    parts, down = {}, -(-len(want) // across)
    for i, n in enumerate(want):
        parts[n] = (v + np.array([(i % across) * 3.1, 0, -(i // across) * 2.7]), f, b)
    save(os.path.join(out, 'parts.npz'), parts)
    json.dump(dict(parts={n: [n, 1000] for n in want}, sky='gun'), open(os.path.join(out, 'weapon.json'), 'w'))
    mid = ((across - 1) * 1.55, 0, -(down - 1) * 1.35 - .1)
    open(os.path.join(out, 'look.py'), 'w').write('CAM = dict(sheet=((0, -1, 0), %r, %r, 0, %r))\nSTAGE = dict(fstop=22, wall=12)\n' % (mid, down * 2.7 * 1.03 / .514, down * 2.7 / (across * 3.1)))
    json.dump([want, across], open(os.path.join(out, 'names.json'), 'w'))
    for i in range(0, len(want), across):
        print('  '.join(want[i:i + across]))


if __name__ == '__main__':
    if sys.argv[2:3] == ['label']:
        label(sys.argv[1], sys.argv[3])
    else:
        main(sys.argv[1], sys.argv[2].split(',') if len(sys.argv) > 2 else None)
