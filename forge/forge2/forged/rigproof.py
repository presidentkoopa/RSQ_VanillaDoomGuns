"""A forged weapon's material maps in the real engine (QuestZDoom 17.3 rig), against the same weapon without them.
    python -m forge2.forged.rigproof <game iwad or ipk3> <the set's pk3> <maps folder from forged.maps> <class> <name> <looks> <out.jpg>
Three pictures each way: nothing lit; the trigger held, so the weapon is awake and carries its own light; a lamp beside it.
Says what the maps add on the metal and on the rest, and fails if they change the weapon with no light near."""
import os
import shutil
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from forge2 import pack  # noqa: E402
from forge2.robot import Robot  # noqa: E402
from PIL import Image  # noqa: E402

LAMP = 'version "4.14"\nclass F2Lamp : PointLightAttenuated { Default { Args 255, 232, 190, 96; } }\n'
CASES = (('nothing lit', 0, ''), ('awake, its own light', 1, ''), ('a lamp beside it', 0, 'spawn F2Lamp 14 -50 40'))


def shoot(iwad, files, cls, trigger, lamp, pose=(-.12, .06, .02, 38, 60)):
    r = Robot(iwad, files)
    r.do(8, 'give ' + cls).do(14, 'right ' + cls)
    P = r.gun(pose[0], pose[1], pose[2], pitch=pose[3], yaw=pose[4])
    r.hand('R', 0, P, trigger=0)
    if trigger:
        r.hand('R', 30, P, trigger=1)
    r.hand('L', 0, (-.35, .9, -.1, 30, 0, 0))
    if lamp:
        r.do(30, lamp)
    log, fr = r.run('forged', 90, pictures=640, slow=.25, secs=560, console='gl_lights 1; gl_light_weapons 1')
    im = np.asarray(Image.open(fr[-1]).convert('RGB')).astype(np.float32)
    shutil.rmtree(os.path.dirname(os.path.dirname(fr[0])), ignore_errors=True)
    for l in sorted(set(l for l in log.split('\n') if any(k in l for k in ('ROBOT no', 'Script error', 'abort', 'hader')))):
        print('      engine: ' + l[:150])
    return im


def main(iwad, setpk, maps, cls, name, looks, out):
    d = tempfile.mkdtemp(prefix='forged_')
    mpk, wpk, lpk = (os.path.join(d, x) for x in ('maps.pk3', 'where.pk3', 'lamp.pk3'))
    pack.zip_up(maps, mpk)
    w = os.path.join(d, 'where', 'models', 'rscv')                # the weapon painted with its own metal map: where the metal is on screen
    os.makedirs(w)
    for i in range(int(looks)):
        Image.open(os.path.join(maps, 'models', 'rscv', name + '_f2_m.png')).convert('RGB').save(os.path.join(w, '%s%d.png' % (name, i)))
        Image.new('L', (4, 4), 0).save(os.path.join(w, '%s%d_b.png' % (name, i)))
    pack.zip_up(os.path.join(d, 'where'), wpk)
    os.makedirs(os.path.join(d, 'lamp'))
    open(os.path.join(d, 'lamp', 'zscript.txt'), 'w').write(LAMP)
    pack.zip_up(os.path.join(d, 'lamp'), lpk)
    lum = lambda a: a @ np.array([.30, .59, .11], np.float32)
    ok, rows = True, []
    where = shoot(iwad, [setpk, lpk, wpk], cls, 0, '')
    plain0 = None
    for word, trig, lamp in CASES:
        a = shoot(iwad, [setpk, lpk], cls, trig, lamp)
        b = shoot(iwad, [setpk, lpk, mpk], cls, trig, lamp)
        if plain0 is None:
            plain0 = a
            gun = np.abs(where - a).max(-1) > 10
            metal = gun & (lum(where) > 120)
            rest = gun & (lum(where) < 50)
            print('  the weapon covers %d pixels: %d of metal, %d of the rest' % (gun.sum(), metal.sum(), rest.sum()))
        add = lum(b) - lum(a)
        top = np.percentile(add[metal], 99)
        line = '%-22s the maps add %+.1f on the metal on average, its brightest hundredth %+.0f; %+.1f on the rest; the whole weapon is %.2f of 255 from itself without maps' % (
            word + ':', add[metal].mean(), top, add[rest].mean(), np.abs(b - a).mean(-1)[gun].mean())
        if word == 'nothing lit':
            good = np.abs(b - a).mean(-1)[gun].mean() <= 2
        else:
            good = top >= 25
        ok &= bool(good)
        print('  %s  %s' % ('ok  ' if good else 'FAIL', line), flush=True)
        ys, xs = np.nonzero(gun)
        y0, y1, x0, x1 = max(ys.min() - 20, 0), ys.max() + 20, max(xs.min() - 20, 0), xs.max() + 20
        rows.append(np.concatenate([a[y0:y1, x0:x1], b[y0:y1, x0:x1]], 1))
    Image.fromarray(np.concatenate(rows, 0).astype(np.uint8)).resize((rows[0].shape[1] * 2, sum(r.shape[0] for r in rows) * 2), Image.LANCZOS).save(out, quality=90)
    shutil.rmtree(d, ignore_errors=True)
    print('FORGED MAPS ok' if ok else 'FORGED MAPS FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:8]))
