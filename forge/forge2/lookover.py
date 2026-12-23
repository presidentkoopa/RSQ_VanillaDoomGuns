"""Every picture in a mod, page after page, to be looked at: not a sample of them.

    python -m forge2.lookover <mod> [iwad] -o <folder>                all of it: sprites (each one's first frame), walls and signs, graphics
    python -m forge2.lookover <mod> [iwad] -o <folder> --all SHTG     every frame of one sprite
    python -m forge2.lookover <mod> [iwad] -o <folder> --one NAME     one picture, as large as it comes

Pages are 1800 wide, with every picture's name under it; index.txt says what is on which page. The same picture twice is shown once."""
import argparse
import hashlib
import os
import re

import numpy as np
from PIL import Image, ImageDraw

from . import scout


def pages(things, out, kind, cell=150, across=12, down=9):
    """things: [(name, picture)]"""
    os.makedirs(out, exist_ok=True)
    n, idx = across * down, []
    for k in range(0, len(things), n):
        some = things[k:k + n]
        im = Image.new('RGB', (across * cell, -(-len(some) // across) * (cell + 14)), (30, 30, 34))
        d = ImageDraw.Draw(im)
        for i, (nm, q) in enumerate(some):
            q = q.convert('RGBA')
            s = min((cell - 6) / q.width, (cell - 6) / q.height, 4)
            q = q.resize((max(1, round(q.width * s)), max(1, round(q.height * s))), Image.NEAREST if s >= 1 else Image.LANCZOS)
            x, y = i % across * cell, i // across * (cell + 14)
            im.paste(q, (x + (cell - q.width) // 2, y + (cell - q.height) // 2), q)
            d.text((x + 3, y + cell - 2), nm[-22:], fill=(210, 205, 190))
        f = '%s_%02d.png' % (kind, k // n + 1)
        im.save(os.path.join(out, f))
        idx.append('%s: %s' % (f, ' '.join(nm for nm, _ in some)))
    return idx


def main():
    a = argparse.ArgumentParser()
    a.add_argument('mod', nargs='+')
    a.add_argument('-o', '--out', required=True)
    a.add_argument('--all')
    a.add_argument('--one')
    a = a.parse_args()
    f = scout.Files()
    for m in a.mod[1:] + a.mod[:1]:                           # the later one wins, so the mod goes last (the other way round these pages showed Freedoom's pictures for the mod's)
        f.add(m)
    f.index()
    art, seen, under = scout.Art(f), set(), None
    if a.mod[1:] and not (a.all or a.one):                    # what the IWAD has already is not the mod's
        u = scout.Files()
        for m in a.mod[1:]:
            u.add(m)
        u.index()
        under = scout.Art(u)
        under.pal = art.pal

    def new(im):
        if im is None or min(im.size) < 6 or max(im.size) < 14:
            return False
        q = im.convert('RGBA').resize((24, 24))
        x = np.asarray(q)
        if x[..., 3].max() < 40:
            return False
        h = hashlib.sha1((x // 24).tobytes()).digest()
        return not (h in seen or seen.add(h))
    if a.one:
        im = art.sprite(a.one.upper()) or art.wall(a.one)
        im = im[0] if isinstance(im, tuple) else im
        s = max(1, min(8, 1200 // max(im.size)))
        bg = Image.new('RGBA', (im.width * s, im.height * s), (60, 60, 66, 255))
        bg.alpha_composite(im.convert('RGBA').resize(bg.size, Image.NEAREST))
        os.makedirs(a.out, exist_ok=True)
        bg.save(os.path.join(a.out, a.one + '.png'))
        return print(os.path.join(a.out, a.one + '.png'), im.size)
    pic = lambda n: (lambda q: q[0] if isinstance(q, tuple) else q)(art.sprite(n))
    if a.all:
        th = [(n, pic(n)) for n in sorted(art.sprites) if n.startswith(a.all.upper())]
        idx = pages([x for x in th if x[1] is not None], a.out, a.all.lower(), cell=300, across=6, down=4)
    else:
        th = []
        for n in under.sprites if under else ():
            try:
                q = under.sprite(n)
                new(q[0] if isinstance(q, tuple) else q)
            except Exception:
                pass
        for n in sorted(set(under.tex) | {l.name for l in u.all if l.space in ('textures', 'flats', 'hires')}) if under else ():
            try:
                new(under.wall(n))
            except Exception:
                pass
        for s in sorted(art.frames):
            n = sorted(art.frames[s][min(art.frames[s])])[0]
            try:
                q = pic(n)
            except Exception:
                continue
            if new(q):
                th.append((n, q))
        idx = pages(th, a.out, 'sprites')
        names = sorted(set(art.tex) | {l.name for l in f.all if l.space in ('textures', 'flats', 'hires')})
        w = []
        for n in names:
            try:
                q = art.wall(n)
            except Exception:
                continue
            if new(q):
                w.append((n, q))
        idx += pages(w, a.out, 'walls')
        g = []
        for l in f.all:
            if l.space in ('graphics', '') and (l.path.lower().endswith(('.png', '.jpg')) or l.space == 'graphics' or re.match(r'(M_|TITLE|INTER|CREDIT|HELP|WI)', l.name)):
                try:
                    q = scout.picture(l, art.pal)
                    q = q[0] if isinstance(q, tuple) else q
                except Exception:
                    continue
                if new(q):
                    g.append((l.name, q))
        idx += pages(g, a.out, 'graphics')
        print('%d sprites, %d walls and signs, %d graphics' % (len(th), len(w), len(g)))
    open(os.path.join(a.out, 'index.txt'), 'w').write('\n'.join(idx) + '\n')
    print(len(idx), 'pages in', a.out)


if __name__ == '__main__':
    main()
