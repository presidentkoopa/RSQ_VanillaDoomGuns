"""A kit's picture sheets, taken on the owner's PC.

    python -m forge2.forged.bridge.sheets bwolf /tmp/kit/bwolf <out folder> parts attach carving materials      after forged.mods.sheet has built them there
        <out>/<mod>_<sheet>.zip each, the request, and PUT.json: what goes where. Put the request LAST. `kit` as a last word sends the studio too (once a session).
    python -m forge2.forged.bridge.sheets take bwolf /tmp/kit/bwolf <folder the pictures came back to> parts attach ...
        names under the things, and kept in renders/<day>/."""
import io
import json
import os
import shutil
import sys
import time
import zipfile

import numpy as np

from ..kit.studio_sha import KIT
from .order import BRIDGE

HERE = os.path.dirname(os.path.abspath(__file__))
THERE = BRIDGE + r'\work\forge\f2_sheets' + '\\'


def pack(job, to):
    """Small enough for the way there (25 MB a file): points to 1/8192, bends to 1/128. look.py carries the mod's materials.py itself, its path means nothing there."""
    b = io.BytesIO()
    z = np.load(os.path.join(job, 'parts.npz'))
    np.savez_compressed(b, **{k: np.round(z[k] * 8192) / np.float32(8192) if k.endswith('_v') else (np.round(z[k] * 128) / 128).astype(np.float16) if k.endswith('_c') else z[k] for k in z.files})
    look = open(os.path.join(job, 'look.py'), encoding='utf-8').read()
    first, rest = look.split('\n', 1)
    if first.startswith('exec(compile(open('):
        look = open(first.split("open('")[1].split("'")[0], encoding='utf-8').read() + '\n' + rest
    with zipfile.ZipFile(to, 'w', zipfile.ZIP_STORED) as o:
        o.writestr('parts.npz', b.getvalue())
        o.writestr('look.py', look)
        for f in sorted(os.listdir(job)):
            if f == 'weapon.json' or f.endswith(('_1.png', '_2.png')):
                o.write(os.path.join(job, f), f)
    mb = os.path.getsize(to) / 1e6
    print('%s %.1f MB%s' % (os.path.basename(to), mb, ' TOO BIG: over 25' if mb > 25 else ''))


def send(mod, kit, out, sheets, studio=False, more=()):
    os.makedirs(out, exist_ok=True)
    put = []

    def goes(f, to):
        g = os.path.join(out, os.path.basename(f))
        if os.path.abspath(f) != os.path.abspath(g):
            shutil.copyfile(f, g)
        put.append(dict(stagedPath=g, devicePath=to))
    if studio:
        for k in ('studio.py', 'shelf.py', 'packs.py', 'studio_sha.py'):
            goes(os.path.join(KIT, k), BRIDGE + r'\work\forge\f2_kit' + '\\' + k)
        goes(os.path.join(HERE, 'f2_sheets.py'), BRIDGE + r'\scripts\f2_sheets.py')
    names = [mod + '_' + s.replace('/', '_') for s in sheets]
    for s, n in zip(sheets, names):
        pack(os.path.join(kit, s), os.path.join(out, n + '.zip'))
        goes(os.path.join(out, n + '.zip'), THERE + n + '.zip')
    r = os.path.join(out, 'f2s_%s_%s.req' % (mod, time.strftime('%H%M%S')))
    open(r, 'w', newline='').write('\r\n'.join(['blender', 'f2_sheets.py', *names, *more]) + '\r\n')
    goes(r, BRIDGE + '\\requests\\' + os.path.basename(r))
    json.dump(dict(put=put, answer=BRIDGE + '\\responses\\' + os.path.basename(r)[:-4] + '.out', back=[THERE + n + '.png' for n in names]), open(os.path.join(out, 'PUT.json'), 'w'), indent=1)
    print(open(os.path.join(out, 'PUT.json')).read())


def take(mod, kit, back, sheets):
    from ...keep import keep
    from ..samples import label
    for s in sheets:
        n = mod + '_' + s.replace('/', '_')
        p = os.path.join(kit, n + '.png')
        shutil.copyfile(os.path.join(back, n + '.png'), p)
        label(os.path.join(kit, s), p)
        print(keep(p, n, 2000))


if __name__ == '__main__':
    from ... import ready
    ready.stop()
    a = [x for x in sys.argv[1:] if '=' not in x]
    if a[0] == 'take':
        take(a[1], a[2], a[3], a[4:])
    else:
        send(a[0], a[1], a[2], [x for x in a[3:] if x != 'kit'], 'kit' in a[3:], [x for x in sys.argv[1:] if '=' in x])
