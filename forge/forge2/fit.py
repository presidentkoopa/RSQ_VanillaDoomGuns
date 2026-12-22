"""Hands for guns that already exist:  python -m forge2.fit <out folder> <guns.py>

guns.py has a `guns()` that returns a list of Gun. For each one this writes, for stock QuestZDoom:
  <name>_<grip>.md3       that hand, closed on the gun, IN THE GUN'S OWN MODEL SPACE: drawn with the gun's own MODELDEF
                          placement it lands exactly where it was fitted, with no hook or offset numbers to tune.
                          Main hand: frame 0 finger on the trigger, frame 1 squeezed.
  <name>.modeldef         its blocks, on the gun's own class
  hands.png               the cube hands' one texture
  <name>_check.png        the pictures to look at
"""
import argparse
import importlib.util
import os
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw

from . import contract, grid, hand as handmod, make, mesh, view


@dataclass
class Gun:
    name: str
    cls: str                                    # its weapon class
    md3: str
    place: str                                  # its own placement lines in MODELDEF (Scale, Offset ...)
    grips: dict
    skins: dict = field(default_factory=dict)   # surface name -> picture ('*' for the rest), for the check picture
    hide: tuple = ()                            # surfaces that are not there while it is held
    scale: float = 1.0                          # cm in the hand's size for one model unit
    slots: dict = field(default_factory=dict)   # grip name -> the 4 letter sprite its layer uses


def handle(g, trigger, reach=(-10.5, -1.2), down=(1.6, 8.5), part=None):
    """Find a pistol grip from the trigger alone: the piece of gun behind and below it. Its middle at each height gives
    where it is and how far it leans. Returns (at, up)."""
    c = contract.cells_of(g, part) if part else (np.argwhere(g.part > 0) + g.lo + 0.5) * grid.CELL
    t = np.asarray(trigger, float)
    c = c[(c[:, 0] > t[0] + reach[0]) & (c[:, 0] < t[0] + reach[1]) & (c[:, 2] < t[2] - down[0]) & (c[:, 2] > t[2] - down[1])]
    if len(c) < 200:
        raise ValueError('no handle under and behind the trigger: give this gun its grip by hand')
    zs = np.unique(c[:, 2].round(4))
    mid = np.array([[c[np.abs(c[:, 2] - z) < 1e-3][:, 0].min() / 2 + c[np.abs(c[:, 2] - z) < 1e-3][:, 0].max() / 2, z] for z in zs])
    lean, at0 = np.polyfit(mid[:, 1], mid[:, 0], 1)
    z = t[2] - 2.0
    y = (c[:, 1].min() + c[:, 1].max()) / 2
    return (lean * z + at0, y, z), (lean, 0.0, 1.0)


def drawn_mirrored(place):
    """Whether the engine shows this model in a mirror. It draws a held model's +y to the RIGHT (models.cpp RenderHUDModel
    turns it 90 degrees after a mirrored view) unless its MODELDEF Scale starts with a negative number. Forge 2's +y is the
    gun's LEFT, so a gun placed with a positive Scale is seen mirrored, and was made mirrored to look right."""
    for ln in place.split('\n'):
        b = ln.split()
        if b and b[0].lower() == 'scale' and len(b) > 1:
            return float(b[1]) >= 0
    return True                                                 # no Scale line is Scale 1 1 1


def as_modelled(gr):
    """A grip said as the player sees it (which hand, which way its knuckles and forearm go), for a model that is drawn
    in a mirror: in the model's own space it is the other hand, and every direction's y is turned round. Places (at,
    trigger) were measured on the model and stay where they are."""
    f = lambda v: None if v is None else (v[0], -v[1], v[2])
    return contract.Grip(gr.at, f(gr.up), f(gr.ahead), gr.trigger, 'L' if gr.hand == 'R' else 'R', gr.part, gr.slip, f(gr.arm), gr.wrap)


def run(gun, out, hand, hm):
    surf = mesh.read_md3(gun.md3)
    g = grid.from_md3(gun.name, surf, gun.scale, gun.hide)
    grips = gun.grips(g) if callable(gun.grips) else gun.grips
    report, made = [], {}
    mirrored = drawn_mirrored(gun.place)
    md = ['// Made by Forge 2 (forge2.fit): hands in this gun\'s own model space, so they take the gun\'s own placement.']
    if mirrored:
        md.append('// The Scale here is not negative, so the engine shows this model in a mirror: each hand is made as the OTHER hand in')
        md.append('// the model\'s space, and is the right one on the screen.')
    for gname, gr in grips.items():
        seen = gr.hand
        if mirrored:
            gr = as_modelled(gr)
            report += [(True, '%s: the model is shown mirrored (Scale is not negative): made as a %s hand so it shows as the %s' % (
                gname, 'left' if gr.hand == 'L' else 'right', 'left' if seen == 'L' else 'right'))]
        left = gr.hand == 'L'
        solids, grip = (make.MirrorGrid(g), make.mirror_grip(gr)) if left else (g, gr)
        seat, closed = hand.seat_on(solids, grip)
        deep = max(hand.deepest(solids.solid_at, seat, closed).values())
        over = hand.thumb_across(closed['thumb'], seat, grip.at)
        touch = sum(bool(hand.close(f, solids.solid_at, seat, *closed[f][3:])[1]) for f, _ in handmod.FINGERS)
        report += [(deep < 0.12, '%s: deepest finger %.0f%% inside' % (gname, deep * 100))]
        if grip.wrap:
            report += [(over > 0, '%s: thumb %s' % (gname, 'round the far side' if over > 0 else 'on the near side, %.0f mm short' % (-over * 10)))]
        if grip.arm is not None:
            off = np.degrees(np.arccos(np.clip(-seat[0][:, 0] @ np.asarray(grip.arm) / np.linalg.norm(grip.arm), -1, 1)))
            report += [(off < 35, '%s: forearm %.0f degrees from natural' % (gname, off))]
        poses = [closed]
        if grip.trigger is not None:
            miss = np.linalg.norm(hand.pad('index', closed, seat) - np.array(grip.trigger))
            report += [(miss < 0.7, '%s: finger pad %.1f mm from the trigger' % (gname, miss * 10))]
            c = closed['index']
            poses.append(dict(closed, index=tuple(min(handmod.STEPS, a + b) for a, b in zip(c, (2, 5, 4))) + tuple(c[3:])))
        else:
            report += [(touch >= 4, '%s: %d of 5 fingers touch' % (gname, touch))]
        n, V, N, UV = hm.surface('hand', hand, seat, poses, left)
        f = '%s_%s.md3' % (gun.name, gname)
        mesh.write_md3(os.path.join(out, f), [(n, V / gun.scale, N, UV)], 'hands.png')
        made[gname] = f
        spr = gun.slots.get(gname, 'F2H' + gname[0].upper())
        md += ['Model %s' % gun.cls, '{', '\tPath "models/forge2/hands"', '\tModel 0 "%s"' % f, '\tSkin 0 "hands.png"',
               *['\t' + x for x in gun.place.strip().split('\n')], '\tNoInterpolation',
               *['\tFrameIndex %s %s 0 %d' % (spr, 'AB'[i], i) for i in range(len(poses))], '}', '']
    make.write_text(os.path.join(out, gun.name + '.modeldef'), '\n'.join(md))
    picture(gun, surf, out, made, report)
    print('%-12s %s' % (gun.name, 'ok' if all(a for a, _ in report) else 'LOOK'))
    for ok, what in report:
        print('    %-5s %s' % ('ok' if ok else 'FAIL', what))
    return report


def scene(gun, surf, out, hands):
    ms = []
    for n, V, T, UV in surf:
        p = gun.skins.get(n, gun.skins.get('*'))
        if n not in gun.hide and p:
            ms.append((V * gun.scale, T, UV % 1.0001, np.asarray(Image.open(p).convert('RGB')), None))
    tex = np.asarray(Image.open(os.path.join(out, 'hands.png')))
    for f in hands:
        ms += [(V * gun.scale, T, UV, tex, None) for _, V, T, UV in mesh.read_md3(os.path.join(out, f))]
    return ms


def picture(gun, surf, out, made, report):
    ms = scene(gun, surf, out, made.values())
    if drawn_mirrored(gun.place):                               # look at it as the game shows it
        ms = [(V * (1, -1, 1), T[:, ::-1], UV, tex, tint) for V, T, UV, tex, tint in ms]
    guns = np.concatenate([m[0] for m in ms[:-len(made)]])
    mid, span = (guns.min(0) + guns.max(0)) / 2, max(np.linalg.norm(np.ptp(guns, 0)), 22)
    sheet = Image.new('RGB', (1680, 460 + 40 + 22 * ((len(report) + 2) // 3)), (28, 31, 38))
    for i, (t, way) in enumerate((('left', (0.3, 1, 0.2)), ('right', (0.3, -1, 0.2)), ("player's eye", (-1, 0.3, 0.7)))):
        way = np.array(way) / np.linalg.norm(way)
        im = view.draw(ms, mid + way * span * 1.75, mid, (560, 460))
        ImageDraw.Draw(im).text((10, 8), '%s: %s' % (gun.name, t), fill=(255, 235, 150))
        sheet.paste(im, (560 * i, 0))
    d = ImageDraw.Draw(sheet)
    for i, (ok, what) in enumerate(report):
        d.text((10 + 560 * (i % 3), 470 + 22 * (i // 3)), ('ok    ' if ok else 'FAIL  ') + what, fill=(150, 220, 150) if ok else (255, 120, 110))
    sheet.save(os.path.join(out, gun.name + '_check.png'))
    from .keep import keep
    keep(os.path.join(out, gun.name + '_check.png'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('guns')
    ap.add_argument('--hand', default=handmod.SKELETON, help='another hand skeleton')
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    hand = handmod.Hand(a.hand)
    hm = make.HandMesh(hand)
    mesh.save_texture(os.path.join(a.out, 'hands.png'), hm.tex)
    spec = importlib.util.spec_from_file_location('guns', a.guns)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for g in mod.guns():
        if not a.only or g.name in a.only:
            run(g, a.out, hand, hm)


if __name__ == '__main__':
    main()
