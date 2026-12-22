"""A forged weapon into the game: its hand, its models, its pictures and maps, as a pk3 that draws it in place of a mod's own sprites.

    python -m forge2.forged.kit.game <weapon folder> <out.pk3> [size=4096] [bright=1.0]

The folder's weapon.py says GAME (the mod's class and which of its frames show which pose), POSES and TURNS (what moves), GRIP_HAND. Its
bakes are beside it: calm.npy (the look) and, if there, n r m c.npy (what it is made of: kit/bakeit.py). Nothing of the mod's is changed
or copied: its class, its frames, its sounds and its numbers stay, and only what is drawn is new."""
import importlib.util
import os
import shutil
import sys
import tempfile
from types import SimpleNamespace

import numpy as np

from ... import contract, gamehand, grid, grips, gun, hand as handmod, hold, materials, mesh, pack
from ...contract import turn
from .surface import corners, pictures


def load(job):
    s = importlib.util.spec_from_file_location('weapon', os.path.join(job, 'weapon.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def main(job, out, size=4096, bright=1.0, hands='glove'):
    W, G = load(job), None
    G = W.GAME
    D = np.load(os.path.join(job, 'low.npz'))
    hand = handmod.Hand(handmod.SKELETON)
    gh = gamehand.GameHand(hand, style=hands)
    # ---- the hand, on the parts near it
    gr = contract.Grip(**W.GRIP_HAND)
    c = np.array(gr.at, float)
    solids = [(k, D[k + '_v'].astype(float), D[k + '_f']) for k in W.MADE]
    near = [(k, v, f, None) for k, v, f in solids if np.linalg.norm(np.clip(c, v.min(0), v.max(0)) - c) < 12 and len(f) > 60]
    g = grid.from_md3('w', near)
    say = []
    seat, closed = hand.seat_on(g, gr, say.append)
    rep, _ = grips.judge(hand, g, gr, seat, closed, hold.Shape(g).dist)
    print('   hand: %s' % say[-1])
    for ok, w in rep:
        if not ok:
            print('   BAD GRIP  ' + w)
    work = os.path.join(job, 'work')
    os.makedirs(work, exist_ok=True)
    gun.hands(SimpleNamespace(loading='', trigger=(W.GRIP_HAND.get('trigger'), 18), wrist={}, name=G['skin']), [(k, v, f) for k, v, f, _ in near], {'main': (seat, closed, False, {})}, work, gh, False)
    shift = gun.GRIP - (seat[0] @ gun.HOLD + seat[1])
    shift[1] = 0                                                  # the fist stays where it always is, and the weapon comes to it
    # ---- the pk3
    d = tempfile.mkdtemp(prefix='forged_')
    path = 'models/forged/' + G['skin']
    M = os.path.join(d, *path.split('/'))
    os.makedirs(M)
    os.makedirs(os.path.join(d, 'sprites'))
    S = []
    for k in W.MADE:
        v, uv, n, f = corners(D[k + '_v'], D[k + '_f'], D[k + '_uv'], D[k + '_n'])
        vs, ns = [], []
        for pose in W.POSES:
            at, ax = W.TURNS.get(k, ((0, 0, 0), (1, 0, 0)))
            R = turn(ax, pose.get(k, 0))
            vs.append((v - at) @ R.T + at + shift)
            ns.append(n @ R.T)
        S.append((k, np.array(vs), np.array(ns), uv, f))
    tris = mesh.write_md3_tris(os.path.join(M, G['skin'] + '.md3'), S, G['skin'] + '.png')
    H = mesh.read_md3(os.path.join(work, 'hand_main.md3'))
    H1 = mesh.read_md3(os.path.join(work, 'hand_main.md3'), 1)
    hs = []
    for (name, v0, f, uv), (_, v1, _, _) in zip(H, H1):
        f = f[:, ::-1]                                            # md3 winds the other way
        vv = [v0 if not p.get('trigger') else v0 + (v1 - v0) * min(1, p['trigger'] / 20) for p in W.POSES]
        weld = gh.weld if name == 'hand' else gh.cweld
        hs.append((name, np.array([v + shift for v in vv]), np.array([gh.normals(v, f, weld) for v in vv]), uv, f))
    mesh.write_md3_tris(os.path.join(M, G['skin'] + '_hand.md3'), hs, 'x')
    skin = os.path.join(M, G['skin'] + '.png')
    maps = pictures(job, skin, size, bright)
    shutil.copy(os.path.join(work, 'hand_main.png'), os.path.join(M, G['skin'] + '_hand.png'))
    if gh.cuff:
        shutil.copy(os.path.join(work, 'cuff.png'), os.path.join(M, 'cuff.png'))
    if maps:
        open(os.path.join(d, 'GLDEFS.f2' + G['skin']), 'w', newline='\n').write(materials.place(skin, d, path + '/' + G['skin'] + '.png', 'shine'))
    md = ['// Written by forge2/forged/kit/game.py: %s, drawn as a model on the class and frames the mod already has.' % G['cls']]
    for spr, l, i in G['frames']:
        md.append(pack.block(path, G['cls'], [(G['skin'] + '.md3', [G['skin'] + '.png'] * len(S)), (G['skin'] + '_hand.md3', [G['skin'] + '_hand.png'] + gh.cuff)], [(spr, l, [i, i])]))
    open(os.path.join(d, 'MODELDEF.f2' + G['skin']), 'w', newline='\n').write('\n'.join(md))
    pack.zip_up(d, out)
    shutil.rmtree(d, ignore_errors=True)
    print('GAME done: %s, %d triangles in %d parts, %d poses, %.0f MB' % (out, tris, len(S), len(W.POSES), os.path.getsize(out) / 1e6))


if __name__ == '__main__':
    kv = dict(a.split('=') for a in sys.argv[3:])
    main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), int(kv.get('size', 4096)), float(kv.get('bright', 1)), kv.get('hands', 'glove'))
