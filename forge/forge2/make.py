"""Build weapons:  python -m forge2.make <out folder> <design.py> [<design.py> ...]

A design file has a `build()` that returns a contract.Weapon (or a list of them). For each one this writes:
  <name>.md3 / <name>.png            the weapon, one surface per part
  <name>_hands.md3 / _hands.png      the cube hands, seated and closed (frame 0; frame 1 = trigger pulled)
  <name>.modeldef                    MODELDEF blocks
  <name>.vrhandpose                  the same finger poses for the avatar's own hands (VRHANDPOSE lines)
  <name>.parts.zs                    the calls that put each moving part in the player's hand
  <name>_check.png                   the pictures to look at
"""
import argparse
import importlib.util
import json
import os

import numpy as np
from PIL import Image, ImageDraw

from . import contract, grid, hand as handmod, mesh, view
from .contract import Hinge, Slide


def flat(parts):
    return [(n, V[None], N[None], UV) for n, (V, N, UV) in parts.items()]


class MirrorGrid:
    """The weapon seen in a mirror, so one right hand solves both hands."""
    def __init__(self, g):
        self.g = g

    def solid_at(self, p):
        return self.g.solid_at(np.asarray(p) * (1, -1, 1))


def mirror_grip(p):
    f = lambda v: None if v is None else (v[0], -v[1], v[2])
    return contract.Grip(f(p.at), f(p.up), f(p.ahead), f(p.trigger), 'R', p.part, p.slip, f(p.arm), p.wrap, f(p.rest), f(p.thumb), p.bends)


class HandMesh:
    """The cube hand, meshed once; every weapon only moves its pieces."""
    def __init__(self, hand):
        self.pieces, sheets, y = {}, [], 0
        for key, g in hand.grids.items():
            parts, tex = mesh.build(g)
            self.pieces[key] = [parts[g.name], y, tex.shape]
            sheets.append(tex)
            y += tex.shape[0]
        w = max(t.shape[1] for t in sheets)
        h = 64
        while h < y:
            h *= 2
        self.tex = np.zeros((h, w, 3), np.uint8)
        for (key, p), t in zip(self.pieces.items(), sheets):
            self.tex[p[1]:p[1] + t.shape[0], :t.shape[1]] = t
            V, N, UV = p[0]
            self.pieces[key] = (V, N, (UV * (t.shape[1], t.shape[0]) + (0, p[1])) / (w, h))

    def surface(self, name, hand, seat, poses, flip):
        """One MD3 surface with a frame for each pose."""
        VV, NN, UU = [], [], []
        for closed in poses:
            vs, ns = [], []
            at = hand.place(closed)
            for key, (V, N, UV) in self.pieces.items():
                R, t = at[key]
                v, n = (V @ R.T + t) @ seat[0].T + seat[1], (N @ R.T) @ seat[0].T
                if flip:
                    v, n = (v * (1, -1, 1))[:, ::-1], n * (1, -1, 1)
                vs.append(v)
                ns.append(n)
                if len(VV) == 0:
                    UU.append(UV[:, ::-1] if flip else UV)
            VV.append(np.concatenate(vs))
            NN.append(np.concatenate(ns))
        return name, np.array(VV), np.array(NN), np.concatenate(UU)


def write_text(path, s):
    with open(path, 'w', newline='\n') as f:
        f.write(s)


def vec(v):
    return '(%s)' % ', '.join('%.3f' % (x + 0.0) for x in v)


def build(w, out, hand, hmesh, say=print):
    os.makedirs(out, exist_ok=True)
    p = lambda e: os.path.join(out, w.name + e)
    report = contract.check(w)
    still = tuple(n for n in w.grid.parts() if n not in w.moves)
    parts, tex = mesh.build(w.grid, rigid=[still])
    tris = mesh.write_md3(p('.md3'), flat(parts), w.name + '.png')
    mesh.save_texture(p('.png'), tex)
    surfaces, poses, seats = [], [], {}
    for gname, g in w.grips.items():
        left = g.hand == 'L'
        solids, grip = (MirrorGrid(w.grid), mirror_grip(g)) if left else (w.grid, g)
        lines = []
        seat, closed = hand.seat_on(solids, grip, lines.append)
        deep = hand.deepest(solids.solid_at, seat, closed)
        worst = max(deep, key=deep.get)
        report.append((deep[worst] < 0.12, '%s hand: deepest %.0f%% of %s inside' % (
            gname, 100 * deep[worst], 'the palm' if worst is None else '%s joint %d' % (worst[0], worst[1] + 1))))
        frames = [closed, closed]
        over = hand.thumb_across(closed['thumb'], seat, grip.at)
        if grip.wrap:
            report.append((over > 0, '%s hand: thumb %s' % (gname, 'round the far side' if over > 0 else 'along the near side, %.0f mm short' % (-over * 10))))
        if grip.trigger is not None:
            miss = np.linalg.norm(hand.pad('index', closed, seat) - np.array(grip.trigger))
            report.append((miss < 0.7, '%s hand: index pad %.1f mm from the trigger' % (gname, miss * 10)))
            c = closed['index']
            frames[1] = dict(closed, index=tuple(min(handmod.STEPS, a + b) for a, b in zip(c, (2, 5, 4))) + tuple(c[3:]))
        else:
            touch = sum(bool(hand.close(f, solids.solid_at, seat, *closed[f][3:])[1]) for f, _ in handmod.FINGERS)
            report.append((touch >= 4, '%s hand: %d of 5 fingers touch' % (gname, touch)))
        surfaces.append(hmesh.surface('hand_' + gname, hand, seat, frames, left))
        name = ('grip_' if gname == 'main' else 'hold_%s_' % gname) + w.name
        poses += ['// %s: %s' % (name, '; '.join(lines))]
        for s in 'RL':
            poses += hand.engine_pose(name, closed, s)
        if grip.trigger is not None:
            for s in 'RL':
                poses += hand.engine_pose(name + '_fire', frames[1], s)
        fix = np.array([1, -1, 1]) if left else np.ones(3)
        seats[gname] = dict(hand=g.hand, wrist=((seat[0] @ np.array([-9.0, 0, 0]) + seat[1]) * fix).round(3).tolist(),
                            knuckle=(seat[1] * fix).round(3).tolist())
    if surfaces:
        htris = mesh.write_md3(p('_hands.md3'), surfaces, w.name + '_hands.png')
        mesh.save_texture(p('_hands.png'), hmesh.tex)
        write_text(p('.vrhandpose'), '// Made by Forge 2. The hand closed on this weapon, cube by cube.\n' + '\n'.join(poses) + '\n')
    md = ['// Made by Forge 2: cm, x muzzle, y left, z up; one surface per part.', 'Model Forge2_%s' % w.name, '{',
          '\tPath "models/forge2"', '\tModel 0 "%s.md3"' % w.name]
    md += ['\tSurfaceSkin 0 %d "%s.png"   // %s' % (i, w.name, n) for i, n in enumerate(parts)]
    md += ['\tScale 1.0 1.0 1.0', '\tFrameIndex F2WP A 0 0', '}', '']
    write_text(p('.modeldef'), '\n'.join(md))
    zs = ['// Made by Forge 2: put a moving part of %s in a hand (0 main, 1 off). v = where it already is, 0..1.' % w.name]
    for i, (n, mv) in enumerate(w.moves.items()):
        call = "gun.FindModelSurfaceIndex(0, '%s')" % n
        if isinstance(mv, Hinge) and abs(mv.degrees) >= 180:
            zs.append("// '%s' turns %.0f degrees: more than a hand can drive, so script turns it (SetModelSurfaceOffset)" % (n, mv.degrees))
        elif isinstance(mv, Slide):
            zs.append("case '%s': gun.SetModelSurfaceDrive(%d, 0, %s, hand, %s, %.3f, v); break;" % (n, i, call, vec(mv.axis), mv.cm))
        else:
            zs.append("case '%s': gun.SetModelSurfaceDriveHinge(%d, 0, %s, hand, %s, %.1f, %s, v); break;" % (
                n, i, call, vec(mv.axis), mv.degrees, vec(mv.pivot)))
    write_text(p('.parts.zs'), '\n'.join(zs) + '\n')
    write_text(p('.json'), json.dumps(dict(
        kind=w.kind, triangles=tris, texture=list(tex.shape[:2]), surfaces=list(parts),
        moves={n: dict(kind=type(m).__name__, axis=m.axis, amount=m.cm if isinstance(m, Slide) else m.degrees,
                       pivot=getattr(m, 'pivot', None), spring=m.spring) for n, m in w.moves.items()},
        spots=w.spots, hands=seats, checks=[[bool(a), b] for a, b in report]), indent=1))
    picture(w, p, bool(surfaces), report, tris)
    say('%-16s %5d triangles, texture %dx%d, %d parts' % (w.name, tris, tex.shape[1], tex.shape[0], len(parts)))
    for ok, what in report:
        if not ok:
            say('    FAIL ' + what)
    return all(ok for ok, _ in report)


def load(path, tex_path, frame=0):
    tex = np.asarray(Image.open(tex_path).convert('RGB'))
    return [(n, V, T, UV, tex) for n, V, T, UV in mesh.read_md3(path, frame)]


def picture(w, p, hands, report, tris):
    gun = load(p('.md3'), p('.png'))
    allv = np.concatenate([g[1] for g in gun])
    mid, span = (allv.min(0) + allv.max(0)) / 2, np.linalg.norm(np.ptp(allv, 0))
    hs = load(p('_hands.md3'), p('_hands.png')) if hands else []
    plain = [(V, T, UV, x, None) for _, V, T, UV, x in gun]
    withh = plain + [(V, T, UV, x, None) for _, V, T, UV, x in hs]
    opened = []
    for n, V, T, UV, x in gun:
        mv = w.moves.get(n)
        opened.append((contract.moved(mv, V, 1.0) if mv else V, T, UV, x, None))
    d = max(span, 19) * 2.0
    cams = [('the model, left side', plain, (0.25, 1, 0.25), mid), ('every moving part at the end of its travel', opened, (0.25, 1, 0.25), mid)]
    if hands:
        cams += [('held: left side', withh, (0.35, 1, 0.2), mid), ('held: right side', withh, (0.35, -1, 0.2), mid),
                 ('held: from the front', withh, (1, 0.35, 0.1), mid), ("held: the player's eye", withh, (-1, 0.25, 0.75), mid)]
    if not w.moves:
        cams[1] = ('the model, front', plain, (1, 0.12, 0.2), mid)
    tiles = []
    for title, ms, way, at in cams:
        way = np.array(way) / np.linalg.norm(way)
        im = view.draw(ms, at + way * d, at, (560, 460))
        ImageDraw.Draw(im).text((10, 8), title, fill=(255, 235, 150))
        tiles.append(im)
    rows = (len(tiles) + 2) // 3
    sheet = Image.new('RGB', (560 * 3, 460 * rows + 22 * ((len(report) + 2) // 3) + 40), (28, 31, 38))
    for i, im in enumerate(tiles):
        sheet.paste(im, (560 * (i % 3), 460 * (i // 3)))
    dr = ImageDraw.Draw(sheet)
    dr.text((10, 460 * rows + 8), '%s (%s): %d triangles' % (w.name, w.kind, tris), fill=(255, 255, 255))
    for i, (ok, what) in enumerate(report):
        dr.text((10 + 560 * (i % 3), 460 * rows + 30 + 22 * (i // 3)), ('ok    ' if ok else 'FAIL  ') + what,
                fill=(150, 220, 150) if ok else (255, 120, 110))
    sheet.save(p('_check.png'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('designs', nargs='+')
    ap.add_argument('--hand', default=handmod.SKELETON, help='another hand skeleton')
    ap.add_argument('--art', help='the mod its sprites are read from')
    a = ap.parse_args()
    grid.ART = a.art
    hand = handmod.Hand(a.hand)
    hm = HandMesh(hand)
    good = True
    for d in a.designs:
        spec = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(d))[0], d)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        got = mod.build()
        for w in got if isinstance(got, list) else [got]:
            good &= build(w, a.out, hand, hm)
    raise SystemExit(0 if good else 1)


if __name__ == '__main__':
    main()
