"""The material maps in the real engine: QuestZDoom 17.3 in the rig, a lamp beside a held gun.   $F2PY tests/run_materials_rig.py <made>
<made> is the folder `python -m forge2.gun <design> -o <made>` wrote. Pass marks 3, 4 and 5 of docs/MATERIALS.md.
The same gun is run four ways: no maps, PBR, specular, and painted with its own metallic map so the pictures say where the metal is.
In each run: no lamp, then a lamp up and to the right, then one low and to the left."""
import glob
import os
import shutil
import sys
import tempfile
import zipfile

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge2 import materials, pack  # noqa: E402
from forge2.robot import IWAD, Robot  # noqa: E402
from PIL import Image  # noqa: E402

LAMP = '''version "4.14"
class F2Lamp : PointLightAttenuated
{
	Default { Args 255, 232, 190, 96; }
}
'''
SPOTS = ('', 'spawn F2Lamp 14 -50 40', 'spawn F2Lamp 12 80 46')        # no lamp; beside the gun, where a torch in the other hand is; the other side


def variants(made, d):
    src = os.path.join(made, 'pk3')
    work = [w for w in glob.glob(os.path.join(made, 'work', '*')) if os.path.exists(os.path.join(w, 'gun.png'))][0]
    name = os.path.basename(work)
    prefix = os.listdir(os.path.join(src, 'models'))[0]
    skin = 'models/%s/%s.png' % (prefix, name)
    out = {}
    for mode in ('none', 'shine', 'pbr', 'specular', 'where'):
        f = os.path.join(d, mode)
        shutil.copytree(src, f)
        gl = os.path.join(f, 'GLDEFS.txt')
        shutil.rmtree(os.path.join(f, 'shaders'), ignore_errors=True)
        if os.path.exists(gl):
            os.remove(gl)
        for p in [q for k, _ in materials.KINDS for q in glob.glob(os.path.join(f, 'models', prefix, '*_%s.png' % k))]:
            os.remove(p)
        if mode in ('shine', 'pbr', 'specular'):
            open(gl, 'w').write(materials.place(os.path.join(work, 'gun.png'), f, skin, mode))
        if mode == 'where':
            shutil.copy(materials.path(os.path.join(work, 'gun.png'), 'm'), os.path.join(f, *skin.split('/')))
        out[mode] = os.path.join(d, mode + '.pk3')
        pack.zip_up(f, out[mode])
    lamp = os.path.join(d, 'lamp.pk3')
    with zipfile.ZipFile(lamp, 'w') as z:
        z.writestr('zscript.txt', LAMP)
    return out, lamp, '%s_%s' % (prefix.upper(), name.capitalize())


def shoot(pk, lamp, cls, lights=1):
    """The last picture of three runs: no lamp, and each lamp."""
    got, said = [], ''
    for spot in SPOTS:
        r = Robot(IWAD, [pk, lamp])
        r.do(6, 'right ' + cls)
        r.hand('R', 0, r.gun(dx=-.06, dz=-.10, yaw=-28, roll=-12))
        r.hand('L', 0, (-.35, 1.0, -.1, 30, 0, 0))
        if spot:
            r.do(30, spot)
        log, frames = r.run('materials', 70, pictures=640, slow=.25, console='gl_lights %d; gl_light_weapons %d' % (lights, lights))
        got.append(np.asarray(Image.open(frames[-1]).convert('RGB')).astype(np.float32))
        said += log
        shutil.rmtree(os.path.dirname(os.path.dirname(frames[0])), ignore_errors=True)
    return got, said


PLATE = '''version "4.14"
class F2Plate : Actor
{
	Default { +NOGRAVITY +NOBLOCKMAP Radius 8; Height 8; }
	States { Spawn: F2PL A -1; Stop; }
}
class F2Lamp : PointLightAttenuated { Default { Args 255, 232, 190, 110; } }
'''


def stud(keep=''):
    """Which way up the engine reads a normal map: a plate with a dome in its map only, plain and with its picture mirrored, a lamp
    above it and then to its left. [(ok, what)]"""
    from forge2 import mesh
    k, size = 256, 24.0                                        # map units: the plate is 24 across, the dome 5
    y, x = (np.mgrid[0:k, 0:k] + .5) * size / k - size / 2
    h = np.sqrt(np.clip(2.5 ** 2 - (x * x + y * y), 0, None)) * .6
    d = tempfile.mkdtemp(prefix='stud_')
    out, pics = [], {}
    for maps in (False, True):
        f = os.path.join(d, 'pk%d' % maps)
        os.makedirs(os.path.join(f, 'models', 'f2t'))
        os.makedirs(os.path.join(f, 'sprites'))
        Image.fromarray(np.full((k, k, 3), 118, np.uint8)).save(os.path.join(f, 'models', 'f2t', 'plate.png'))
        open(os.path.join(f, 'sprites', 'F2PLA0.png'), 'wb').write(pack.blank())
        S = []
        for name, y0, flip in (('plain', 2.0, False), ('mirror', -26.0, True)):      # the model faces +x; +y is the actor's left
            V = np.array([(0, y0, -12), (0, y0 + 24, -12), (0, y0 + 24, 12), (0, y0, 12)], float)
            U = np.array([(1, 1), (0, 1), (0, 0), (1, 0)], float)                   # seen from +x, +y runs to the viewer's left
            if flip:
                U[:, 0] = 1 - U[:, 0]
            S.append((name, V[None], np.tile([1.0, 0, 0], (1, 4, 1)), U, np.array([(0, 1, 2), (0, 2, 3)])))
        mesh.write_md3_tris(os.path.join(f, 'models', 'f2t', 'plate.md3'), S, 'plate.png')
        open(os.path.join(f, 'MODELDEF.txt'), 'w').write('Model F2Plate\n{\n\tPath "models/f2t"\n\tModel 0 "plate.md3"\n\tSurfaceSkin 0 0 "plate.png"\n\tSurfaceSkin 0 1 "plate.png"\n'
                                                           '\tScale 1 1 1\n\tFrameIndex F2PL A 0 0\n}\n')
        open(os.path.join(f, 'zscript.txt'), 'w').write(PLATE)
        if maps:
            n = materials.normal(h.astype(np.float32), size / k)
            one = np.ones((k, k), np.float32)
            materials.save(os.path.join(f, 'models', 'f2t', 'plate.png'), dict(n=n, r=one * .5, s=np.repeat((one * .4)[..., None], 3, -1)))
            open(os.path.join(f, 'GLDEFS.txt'), 'w').write(materials.place(os.path.join(f, 'models', 'f2t', 'plate.png'), f, 'models/f2t/plate.png', 'shine'))
        pk = os.path.join(d, 'stud%d.pk3' % maps)
        pack.zip_up(f, pk)
        for lampname, spot in (('above', 'spawn F2Lamp 44 0 78'), ('left', 'spawn F2Lamp 44 40 44'), ('right', 'spawn F2Lamp 44 -40 44')):
            r = Robot(IWAD, [pk])
            r.hand('R', 0, (.6, .6, .2, 30, 0, 0))
            r.hand('L', 0, (-.6, .6, .2, 30, 0, 0))
            r.do(8, 'spawn F2Plate 64 0 44')
            r.do(10, spot)
            log, frames = r.run('stud', 40, pictures=640, slow=.25, console='gl_lights 1')
            pics[(maps, lampname)] = np.asarray(Image.open(frames[-1]).convert('RGB')).astype(np.float32)
            for l in sorted(set(l for l in log.split('\n') if 'ROBOT no' in l or 'hader' in l or 'nknown' in l)):
                print('      engine: ' + l[:160])
            shutil.rmtree(os.path.dirname(os.path.dirname(frames[0])), ignore_errors=True)
    lum = lambda a: a @ np.array([.30, .59, .11], np.float32)
    # where the two domes are on screen: with the lamp above, nothing else of the plates changes
    ys, xs = np.nonzero(np.abs(lum(pics[(True, 'above')]) - lum(pics[(False, 'above')])) > 6)
    if len(ys) < 60:
        return [(False, 'stud in the engine: the map changed %d pixels: it is not being read' % len(ys))]
    mid = np.median(xs)
    # each plate from above, and from the side away from it (a lamp close beside a plate washes the whole plate white)
    for word, side, lamps in (("viewer's left, picture mirrored", xs < mid, ('above', 'right')), ("viewer's right, picture plain", xs >= mid, ('above', 'left'))):
        yy, xx = ys[side], xs[side]
        cy, cx = yy.mean(), xx.mean()
        for lampname in lamps:
            dd = (lum(pics[(True, lampname)]) - lum(pics[(False, lampname)]))[yy, xx]
            near = dict(above=yy < cy, left=xx < cx, right=xx >= cx)[lampname]
            a, b = dd[near].mean(), dd[~near].mean()
            out.append((a > b + 8, 'stud in the engine, plate on the %s, lamp %s: the map adds %+.0f on the side toward the lamp and %+.0f on the far side' % (word, lampname, a, b)))
    if keep:
        Image.fromarray(np.concatenate([np.concatenate([pics[(m, l)] for l in ('above', 'left', 'right')], 1) for m in (False, True)], 0).astype(np.uint8)).save(keep)
    shutil.rmtree(d, ignore_errors=True)
    return out


def main(made, keep=''):
    ok = True

    def mark(good, what):
        nonlocal ok
        ok &= bool(good)
        print('  %s  %s' % ('ok  ' if good else 'FAIL', what), flush=True)
    for good, what in stud(keep[:-4] + '_stud.png' if keep else ''):
        mark(good, what)
    if made == 'stud':
        print('MATERIALS IN THE ENGINE ok' if ok else 'MATERIALS IN THE ENGINE FAILED')
        return 0 if ok else 1
    d = tempfile.mkdtemp(prefix='matrig_')
    pks, lamp, cls = variants(made, d)
    pic = {}
    for mode in ('none', 'shine', 'specular', 'pbr', 'where'):
        pic[mode], log = shoot(pks[mode], lamp, cls)
        for l in sorted(set(l for l in log.split('\n') if 'ROBOT no' in l or 'GLDEFS' in l.upper() or 'aterial' in l or 'nknown' in l or 'hader' in l)):
            print('      engine: ' + l[:160])
        print('   %s: done' % mode, flush=True)
    lum = lambda a: a @ np.array([.30, .59, .11], np.float32)
    # where the gun's painted skin is on screen: where painting it with its metallic map changed the picture
    gun = np.abs(pic['where'][0] - pic['none'][0]).max(-1) > 6
    metal = gun & (lum(pic['where'][0]) > 110)
    soft = gun & (lum(pic['where'][0]) < 40)
    mark(gun.sum() > 3000 and metal.sum() > 500 and soft.sum() > 500, 'the gun is in the picture: %d pixels, %d of metal, %d of the rest' % (gun.sum(), metal.sum(), soft.sum()))
    lit = np.abs(pic['none'][1] - pic['none'][0]).max(-1)[gun].mean()
    mark(lit > 4, 'the lamp lights the gun at all, maps or no maps (%.1f of 255 on average)' % lit)
    for mode in ('shine', 'specular', 'pbr'):
        said = (lambda good, what: mark(good, what)) if mode == 'shine' else (lambda good, what: print('        (%s) %s' % ('yes' if good else 'no', what)))
        dark = lum(pic[mode][0]) - lum(pic['none'][0])
        quiet = np.abs(pic[mode][0] - pic['none'][0]).mean(-1)[gun].mean()
        said(abs(dark[soft].mean()) <= 2 and (mode == 'shine' or quiet <= 2), 'no lamp, %s: what is not metal is %+.1f of 255 from the gun without maps; the metal, which shows the room, %+.1f (the whole gun %.2f)' % (mode, dark[soft].mean(), dark[metal].mean(), quiet))
        for i, where in ((1, 'beside the gun'), (2, 'on the other side')):
            add = lum(pic[mode][i]) - lum(pic['none'][i])
            top = np.percentile(add[gun], 99)
            if i == 1:
                said(top >= 25, 'lamp %s, %s: the brightest hundredth of the gun gains %.0f of 255' % (where, mode, top))
            am, asf = np.clip(add, 0, None)[metal].mean(), np.clip(add, 0, None)[soft].mean()
            said(am >= 2 * asf, 'lamp %s, %s: the maps add %.1f on metal and %.1f on the rest; brightest hundredth %.0f on metal, %.0f on the rest'
                 % (where, mode, am, asf, np.percentile(add[metal], 99), np.percentile(add[soft], 99)))
        a, b = (np.clip(lum(pic[mode][i]) - lum(pic['none'][i]), 0, None) * gun for i in (1, 2))
        c = [np.array([(np.indices(x.shape)[k] * x).sum() / max(x.sum(), 1e-6) for k in (1, 0)]) for x in (a, b)]
        said(np.linalg.norm(c[0] - c[1]) >= 10, '%s: the shine moves with the lamp, %.0f pixels' % (mode, np.linalg.norm(c[0] - c[1])))
    if keep:
        rows = [np.concatenate([pic[m][i] for i in range(3)], 1) for m in ('none', 'shine', 'specular', 'pbr', 'where')]
        Image.fromarray(np.concatenate(rows, 0).astype(np.uint8)).save(keep)
    shutil.rmtree(d, ignore_errors=True)
    print('MATERIALS IN THE ENGINE ok' if ok else 'MATERIALS IN THE ENGINE FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ''))
