"""A mod's own kit on three sheets: what it is made of, what it carves and paints, what it hangs on things.

    python -m forge2.forged.mods.sheet blood <out folder> parts|materials|carving|attach
then  studio.py job=<out>/<sheet> shot=sheet res=1500 spp=48 hand=0 glow=0 out=x.png   and   python -m forge2.forged.samples <out>/<sheet> label x.png"""
import importlib
import json
import os
import re
import sys
import time

import numpy as np

from ..kit.bin import at
from ..kit.solids import Vol, save

HERE = os.path.dirname(os.path.abspath(__file__))


def kit(mod):
    """Its materials, as look.py text: put this first in any look.py that wants them."""
    return "exec(compile(open(%r,encoding='utf-8').read(),'materials.py','exec'),globals())\n" % os.path.join(HERE, mod, 'materials.py').replace('\\', '/')


def wears(n, m, blood, seed):
    s = 'MT[%r] = LIB[%r]()\n' % (n, m)
    return s + ('bloodied(M.all[-1], %g, seed=%d)\n' % (blood, seed) if blood else '')


def camera(across, down, cell):
    mid = ((across - 1) * cell[0] / 2, 0, -(down - 1) * cell[1] / 2 - .15)
    return 'CAM = dict(sheet=((0, -1, 0), %r, %r, 0, %r))\nSTAGE = dict(fstop=22, wall=14)\n' % (mid, down * cell[1] * 1.03 / .514, down * cell[1] / (across * cell[0]))


def parts(mod, out, across=6, cell=(5.4, 4.8), only=None):
    P = importlib.import_module('forge2.forged.mods.%s.parts' % mod)
    across = min(across, max(3, len(only))) if only else across
    got, look, names = {}, kit(mod), []
    for i, (n, (make, mat, blood)) in enumerate((k, v) for k, v in P.SHEET.items() if not only or k in only):
        t = time.time()
        group = [(n, make(), mat, blood)] + [(q, f(), m, 0) for q, f, m in getattr(P, 'WITH', {}).get(n, [])]
        a = np.vstack([g[1][0] for g in group])
        lo, hi = a.min(0), a.max(0)
        k = min(cell[0] * .80 / (hi[0] - lo[0]), cell[1] * .74 / (hi[2] - lo[2]))
        for q, (v, f, b), m, bl in group:
            p = at(at((v - (lo + hi) / 2, f, b), scale=k), turn=(-10, 0, -20))
            got[q] = at(p, ((i % across) * cell[0], 0, -(i // across) * cell[1]))
            look += wears(q, m, bl, i)
        names.append(n)
        print('%-14s %7d triangles %5.1f s' % (n, sum(len(g[1][1]) for g in group), time.time() - t), flush=True)
    finish(out, got, look, names, across, cell)


def attach(mod, out, across=5, cell=(6.4, 5.0), only=None):
    """What this mod can put on a gun (P.ATTACH), each as it would stand on it: x ahead (left to right), seen from its left side, a little from above;
    a sight from behind, where the eye is: from the side it is an edge."""
    P = importlib.import_module('forge2.forged.mods.%s.parts' % mod)
    across = min(across, max(3, len(only))) if only else across
    got, look, names = {}, kit(mod), []
    for i, (n, d) in enumerate((k, v) for k, v in P.ATTACH.items() if not only or k in only):
        group = [('%s_%s' % (n, q), f(), m, b) for q, f, m, b in d['parts']]
        a = np.vstack([g[1][0] for g in group])
        lo, hi = a.min(0), a.max(0)
        k = min(cell[0] * .76 / (hi[0] - lo[0]), cell[1] * .74 / (hi[2] - lo[2]))
        for q, (v, f, b), m, bl in group:
            p = at(at((v - (lo + hi) / 2, f, b), scale=k), turn=(0, 0, 180))          # its left side (+y) comes round to the front
            got[q] = at(at(p, turn=(-14, 0, -58 if 'sight' in d['does'] else 24)), ((i % across) * cell[0], 0, -(i // across) * cell[1]))
            look += wears(q, m, bl, i)
        names.append(n)
    finish(out, got, look, names, across, cell)


def finish(out, got, look, names, across, cell):
    os.makedirs(out, exist_ok=True)
    save(os.path.join(out, 'parts.npz'), got)
    json.dump(dict(parts={n: ['steel', 1000] for n in got}, sky='gun'), open(os.path.join(out, 'weapon.json'), 'w'))
    json.dump([names, across], open(os.path.join(out, 'names.json'), 'w'))
    open(os.path.join(out, 'look.py'), 'w').write(look + camera(across, -(-len(names) // across), cell))


def materials(mod, out, across=6, only=None):
    from ..samples import piece
    s = open(os.path.join(HERE, mod, 'materials.py'), encoding='utf-8').read()
    want = re.findall(r'^@material\ndef (\w+)', s, re.M) + [n for g in re.findall(r'^LIB\.update\((.*?)\)[ \t]*(?:#.*)?$(?=\n\S|\s*\Z)', s, re.M | re.S) for n in re.findall(r'(?:^|[,(])\s*(\w+)=(?:lambda|\w+(?:,|$))', g)]
    want = [n for n in dict.fromkeys(want) if not only or n in only]
    across = min(across, len(want))
    v, f, b = piece()
    got, look = {}, kit(mod)
    for i, n in enumerate(want):
        got[n] = (v + np.array([(i % across) * 3.1, 0, -(i // across) * 2.7], np.float32), f, b)
        look += wears(n, n, 0, 0)
    finish(out, got, look, want, across, (3.1, 2.7))


def carving(mod, out, across=6, only=None):
    from ..kit.ornament import Board
    P = importlib.import_module('forge2.forged.mods.%s.carving' % mod).SHEET
    W, H = 4.0, 4.0
    os.makedirs(out, exist_ok=True)
    v = Vol((-W / 2 - .1, W / 2 + .1), (-.35, .35), (-H / 2 - .1, H / 2 + .1), .03)
    v.add(v.box((-W / 2, W / 2), (-.25, .25), (-H / 2, H / 2), .10))
    a, f, c = v.mesh()
    P = {n: q for n, q in P.items() if not only or n in only}
    across = min(across, len(P))
    got, look, cell = {}, kit(mod), (W + .6, H + .9)
    for i, (n, (draw, metal, blood, more)) in enumerate(P.items()):
        b = Board((-W / 2, W / 2), (-H / 2, H / 2), 160)
        draw(b)
        b.save(os.path.join(out, n))
        o = ((i % across) * cell[0], 0, -(i // across) * cell[1])
        got[n] = (a + np.array(o, np.float32), f, c)
        look += 'MT[%r] = LIB[%r](); m_ = M.all[-1]; engraved(m_, %r, %r, **%r)\n' % (n, metal, n, (o[0] - W / 2, o[0] + W / 2, o[2] - H / 2, o[2] + H / 2), dict(dict(stand=.05), **more)) + ('bloodied(m_, %g, seed=%d)\n' % (blood, i) if blood else '')
    finish(out, got, look, list(P), across, cell)


if __name__ == '__main__':
    from ... import ready
    ready.stop()
    mod, out, which = sys.argv[1:4]
    globals()[which](mod, os.path.join(out, which), only=sys.argv[4].split(',') if len(sys.argv) > 4 else None)
