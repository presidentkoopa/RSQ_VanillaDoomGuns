"""Material maps, checked against what the thing is made of and against a lamp.   $F2PY tests/run_materials.py [picture.png]
Pass marks are in docs/MATERIALS.md. Makes a bar of every material, four plain balls and a stud, and reads the maps back."""
import hashlib
import math
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge2 import materials, smooth, view  # noqa: E402
from PIL import Image  # noqa: E402

NAMES = ('steel', 'wood', 'olive', 'polymer', 'rubber', 'brass', 'bright', 'leather', 'paper', 'cloth', 'glow', 'beaten')
smooth.MATS['beaten'] = ((.42, .20, .10), .7, .6, (.6, .32, .18), .3, .10)       # a test's own material: beaten copper
smooth.METAL.add('beaten')
smooth.GRAIN['beaten'] = ('hammered', .5, .02)
BALLS = ('brass', 'red', 'leather', 'paper')
lum = lambda a: np.asarray(a, np.float32) @ np.array([.30, .59, .11], np.float32)
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()


def bar(d, maps):
    s = smooth.Shop()
    for i, m in enumerate(NAMES):
        s.box('body', m, i * 4.0, i * 4.0 + 3.4, -1.2, 1.2, -1.0, 1.0)
    pic = os.path.join(d, 'bar.png')
    s.finish(pic, size=1024, samples=8, maps=maps)
    return pic


def balls(d):
    s = smooth.Shop()
    arc = [(3 * math.cos(a), 3 * math.sin(a)) for a in np.linspace(math.pi, 0, 25)]
    for i, m in enumerate(BALLS):
        s.lathe(m, m, arc, at=(i * 10.0, 0, 0), n=40, edge=0)
    pic = os.path.join(d, 'balls.png')
    return s.finish(pic, size=1024, samples=8, maps=True), pic


def stud():
    """Two squares 10 cm across facing -y, one with its picture mirrored, and one normal map: a dome 2 cm across in the middle."""
    k, texel = 256, 10 / 256
    y, x = (np.mgrid[0:k, 0:k] + .5) * texel - 5
    h = np.sqrt(np.clip(1.0 - (x * x + y * y), 0, None)) * .4
    n = materials.normal(h.astype(np.float32), texel)
    mp = dict(n=n, r=np.full((k, k), .45, np.float32), s=np.full((k, k, 3), .5, np.float32))
    tex = np.full((k, k, 3), 120, np.uint8)
    out = []
    for flip, x0 in ((False, -12.0), (True, 2.0)):
        V = np.array([(x0, 0, -5), (x0 + 10, 0, -5), (x0 + 10, 0, 5), (x0, 0, 5)], float)
        U = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float)
        if flip:
            U[:, 0] = 1 - U[:, 0]
        out.append((V, np.array([(0, 2, 1), (0, 3, 2)]), U, tex, None, mp))
    return out, mp, tex


def main(keep=''):
    ok = True

    def mark(good, what):
        nonlocal ok
        ok &= bool(good)
        print('  %s  %s' % ('ok  ' if good else 'FAIL', what), flush=True)
    d = tempfile.mkdtemp(prefix='mat_')
    for x in 'abc':
        os.makedirs(os.path.join(d, x))
    # ---- off is as it always was; 'keep' adds files and leaves the picture alone
    off = bar(os.path.join(d, 'a'), False)
    mark(os.listdir(os.path.join(d, 'a')) == ['bar.png'], 'maps off: one file, the picture')
    keepit = bar(os.path.join(d, 'b'), 'keep')
    mark(sha(off) == sha(keepit), "maps='keep': the picture is the same file as with maps off")
    pic = bar(os.path.join(d, 'c'), True)
    got = materials.read(pic)
    size = np.asarray(Image.open(pic)).shape[:2]
    mark(sorted(got) == ['ao', 'g', 'm', 'n', 'r', 's'] and all(got[k].shape[:2] == size for k in got), 'six maps, each the size of the picture: %s' % ' '.join(sorted(got)))
    n = got['n']
    ln = np.linalg.norm(n, axis=-1)
    mark(abs(ln - 1).max() < .02, 'the normal is one long everywhere (furthest %.3f off)' % abs(ln - 1).max())
    mid, cov, rub, keys, texel = (smooth.LAST[k] for k in ('mid', 'covered', 'rub', 'keys', 'texel'))
    tilt = np.degrees(np.arccos(np.clip(n[..., 2] / np.maximum(ln, 1e-6), -1, 1)))
    row = {}
    print('      a texel is %.3f cm' % texel)
    for m in NAMES:
        w = (mid == keys.index(m)) & cov
        calm = w & (rub < .05)
        row[m] = (got['m'][calm].mean(), got['r'][calm].mean(), np.sqrt((tilt[calm] ** 2).mean()))
        print('      %-8s metal %.2f  rough %.2f  lean %4.1f deg   grain %s' % (m, *row[m], smooth.GRAIN.get(m, '-')))
    mark(all(row[m][0] > .97 for m in ('steel', 'brass', 'bright', 'beaten')), 'steel, brass, bright steel and beaten copper are metal')
    mark(all(row[m][0] < .03 for m in ('wood', 'polymer', 'rubber', 'olive', 'leather', 'paper', 'cloth', 'glow')), 'wood, polymer, rubber, paint, leather, paper, cloth and the glow are not')
    worn = (mid == keys.index('olive')) & cov & (rub > .8)
    if worn.sum() > 20:
        mark(got['m'][worn].mean() > .9, 'paint worn through is metal underneath (%.2f over %d texels)' % (got['m'][worn].mean(), worn.sum()))
    else:
        print('        (not measured here: no paint on this bar is worn through)')
    mark(row['bright'][1] < row['steel'][1] < row['wood'][1] < row['rubber'][1], 'roughness in order: bright steel, steel, wood, rubber')
    mark(row['paper'][2] < .3 and row['steel'][2] < row['leather'][2] and 3 < row['leather'][2] < 30 and row['cloth'][2] > 3 and row['beaten'][2] > 1,
         'grain: paper has none, steel is faint, leather is pebbled, cloth is woven, beaten copper is dished')
    mark(tilt[cov].max() < 65, 'no texel leans past 65 degrees (most %.0f)' % tilt[cov].max())
    g = (mid == keys.index('glow')) & cov
    mark(got['g'][g].min() > .99 and got['g'][~g & cov].max() < .01, 'the glow map is white on the glow and black off it')
    mark(got['ao'][cov].max() > .95, 'ao runs from %.2f to %.2f' % (got['ao'][cov].min(), got['ao'][cov].max()))
    # ---- a grain is the same size on every object: the leather's pebbles, counted on the bar against their size in cm
    w = (mid == keys.index('leather')) & cov & (rub < .05)
    lab = __import__('scipy.ndimage', fromlist=['x'])
    peaks = lab.label((n[..., 2] > .995) & w)[1]
    per = math.sqrt(w.sum() * texel * texel / max(peaks, 1))
    mark(.5 * smooth.GRAIN['leather'][1] < per < 2.5 * smooth.GRAIN['leather'][1], 'the leather has a pebble every %.2f cm; its grain is %.2f cm' % (per, smooth.GRAIN['leather'][1]))
    # ---- the pk3 side
    os.makedirs(os.path.join(d, 'pk', 'models', 'x'))
    for mode, want in (('shine', ('n', 's', 'r', 'm', 'g')), ('pbr', ('n', 'm', 'r', 'ao', 'g')), ('specular', ('n', 's', 'g'))):
        t = materials.place(pic, os.path.join(d, 'pk'), 'models/x/bar.png', mode)
        mark(all(os.path.exists(os.path.join(d, 'pk', 'models', 'x', 'bar_%s.png' % k)) and ('"models/x/bar_%s.png"' % k) in t for k in want) and t.startswith('material texture "models/x/bar.png"'),
             '%s: GLDEFS names %s and the files are beside the skin' % (mode, ' '.join(want)))
    mark(open(os.path.join(d, 'pk', 'shaders', 'f2', 'shine.fp')).read() == materials.SHINE, 'shine: the one shader file is in the pk3')

    # ---- four plain balls, lit from four sides
    parts, bpic = balls(d)
    base = np.asarray(Image.open(bpic).convert('RGB'))
    bm = materials.read(bpic)
    sheet = []
    for i, m in enumerate(BALLS):
        V, _, U, T = parts[m]
        c = np.array([i * 10.0, 0, 0])
        eye = c + (0, -40, 0)
        plain = np.asarray(view.draw([(V, T, U, base, None)], eye, c, (200, 200), 12, flat=True, bg=(0, 0, 0))).astype(np.float32)
        on = lum(plain) > 8
        yy = np.mgrid[0:200, 0:200][0]
        top, bot = plain[on & (yy < 100)].mean(), plain[on & (yy >= 100)].mean()
        mark(abs(top - bot) / max(top, bot) < .02, 'base colour, %s ball: its top half is %.1f and its bottom half %.1f, %.1f%% apart' % (m, top, bot, 100 * abs(top - bot) / max(top, bot)))
        at, rowp = [], []
        for name, off in (('left', (-30, -30, 0)), ('right', (30, -30, 0)), ('above', (0, -30, 30)), ('below', (0, -30, -30))):
            p = np.asarray(view.draw([(V, T, U, base, None, bm)], eye, c, (200, 200), 12, lamp=c + off, bg=(0, 0, 0))).astype(np.float32)
            b = lum(p)
            hot = b >= np.percentile(b[on], 99.5)
            at.append((np.nonzero(hot)[1].mean() - 100, 100 - np.nonzero(hot)[0].mean()))
            rowp.append(p)
        sheet.append(np.concatenate([plain] + rowp, 1))
        if m == 'brass':
            mark(at[0][0] < -15 and at[1][0] > 15 and at[2][1] > 15 and at[3][1] < -15,
                 'brass ball: the highlight goes where the lamp is: left %+.0f, right %+.0f, above %+.0f, below %+.0f pixels' % (at[0][0], at[1][0], at[2][1], at[3][1]))
    # ---- the stud: which way up the normal map is, plain and mirrored
    quads, mp, tex = stud()
    for qi, word in ((0, 'plain'), (1, 'mirrored')):
        V = quads[qi][0]
        c = V.mean(0)
        for name, off, axis in (('above', (0, -25, 40), 0), ('to the left', (-40, -25, 0), 1)):
            p = lum(np.asarray(view.draw([quads[qi]], c + (0, -60, 0), c, (200, 200), 12, lamp=c + off, bg=(0, 0, 0))))
            yy, xx = np.mgrid[0:200, 0:200]
            r = np.hypot(xx - 100, yy - 100)
            dome = r < 17                                      # the dome is 2 cm of the 10 cm square, which fills about 190 pixels
            a, b = (p[dome & (yy < 100)].mean(), p[dome & (yy >= 100)].mean()) if axis == 0 else (p[dome & (xx < 100)].mean(), p[dome & (xx >= 100)].mean())
            mark(a > b + 10, 'stud, %s picture, lamp %s: the side toward the lamp is %.0f and the far side %.0f' % (word, name, a, b))
    if keep:
        Image.fromarray(np.concatenate(sheet, 0).astype(np.uint8)).save(keep)
    print('MATERIALS ok' if ok else 'MATERIALS FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ''))
