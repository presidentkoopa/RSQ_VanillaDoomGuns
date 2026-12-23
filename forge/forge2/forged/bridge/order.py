"""Work for the owner's PC, asked for so that nothing is lost and nothing is done twice.

    python -m forge2.forged.bridge.order <weapon folder> <name> <out folder> [size=4096] [pictures=hero,close]
        looks at which bakes (and pictures) are missing or were made from an older mesh, look or forge; puts what the PC needs into <out folder> and
        writes PUT.json (what goes where) and the request. Put the request LAST.
    python -m forge2.forged.bridge.order take <weapon folder> <folder the results came back to>
        takes what matches what is here now, leaves what does not, and says what is still missing. Then `order` again asks for only that.

The request says skip=1, so sending one twice costs the PC a few seconds: whatever it already made from the same files is kept."""
import json
import os
import shutil
import sys

from ..kit.studio_sha import KIT, fresh, looks, output

BRIDGE = r'E:\DOOMWork\_tools\claude_bridge_UZDXREMA'


def wanted(size=4096, pictures=()):
    b = lambda out, spp, **k: dict(shot='bake', size=str(size), spp=str(spp), out=out, **k)
    return [b('calm', 128), b('n', 4, kind='NORMAL'), b('r', 4, kind='ROUGHNESS'), b('m', 4, kind='EMIT', f2='Metallic'), b('c', 4, kind='EMIT', f2='Base_Color')] + \
           [dict(shot=p, res='1800', spp='400', low='1', hand='0', out='pic_%s.png' % p) for p in pictures if p]


def missing(job, want):
    return [w for w in want if not fresh(job, w)]


def order(job, name, out, size=4096, pictures=()):
    need = missing(job, wanted(size, pictures))
    if not need:
        print('ORDER nothing: all of it is here, made from what is here now')
        return 0
    os.makedirs(out, exist_ok=True)
    put, there = [], BRIDGE + r'\work\forge'
    for f in [os.path.join(job, 'low.npz')] + looks(job):
        if os.path.exists(f):
            put.append((f, there + r'\f2_%s' % name + '\\' + os.path.basename(f)))
    for f in ('stamp.json', 'boards.json', 'paint.json'):      # what a look opens by itself
        if os.path.exists(os.path.join(job, f)) and f in open(os.path.join(job, 'look.py')).read():
            put.append((os.path.join(job, f), there + r'\f2_%s' % name + '\\' + f))
    put += [(os.path.join(KIT, k), there + r'\f2_kit' + '\\' + k) for k in ('studio.py', 'shelf.py', 'packs.py', 'studio_sha.py')]
    put.append((os.path.join(os.path.dirname(os.path.abspath(__file__)), 'f2_studio.py'), BRIDGE + r'\scripts\f2_studio.py'))
    lines = ['blender', 'f2_studio.py', 'f2_' + name]
    for i, w in enumerate(need):
        lines += (['/'] if i else []) + ['%s=%s' % x for x in w.items()] + ['skip=1']
    n = 1
    while os.path.exists(os.path.join(out, 'f2_%s_%d.req' % (name, n))):
        n += 1
    req = os.path.join(out, 'f2_%s_%d.req' % (name, n))
    open(req, 'w', newline='').write('\r\n'.join(lines) + '\r\n')
    put.append((req, BRIDGE + '\\requests\\' + os.path.basename(req)))
    todo = []
    for f, to in put:
        g = os.path.join(out, os.path.basename(f))
        if os.path.abspath(f) != os.path.abspath(g):
            shutil.copyfile(f, g)
        todo.append(dict(stagedPath=g, devicePath=to))
        if os.path.getsize(g) > 25e6 * 1.048:
            print('ORDER: %s is over the 25 MB a file may be on its way there' % os.path.basename(g))
    back = [there + r'\f2_%s' % name + '\\' + os.path.basename(output(job, w)) for w in need]
    json.dump(dict(put=todo, answer=BRIDGE + '\\responses\\' + os.path.basename(req)[:-4] + '.out', back=back + [b + '.json' for b in back]), open(os.path.join(out, 'PUT.json'), 'w'), indent=1)
    print('ORDER %s: %s' % (os.path.basename(req), ', '.join(w['out'] for w in need)))
    return len(need)


def take(job, back):
    took, old = [], []
    for f in sorted(os.listdir(back)):
        if not f.endswith('.json') or not os.path.exists(os.path.join(back, f[:-5])):
            continue
        try:
            a = json.load(open(os.path.join(back, f)))
            args = a['args']
        except (ValueError, KeyError, TypeError):
            continue
        if not isinstance(args, dict) or 'out' not in args:
            continue
        keep = [(os.path.join(job, x), os.path.join(job, x + '.was')) for x in (f[:-5], f) if os.path.exists(os.path.join(job, x))]
        for x, y in keep:
            os.replace(x, y)
        for x in (f[:-5], f):
            shutil.copyfile(os.path.join(back, x), os.path.join(job, x))
        ok = fresh(job, args)
        if not ok:
            for x in (f[:-5], f):
                os.remove(os.path.join(job, x))
        for x, y in keep:
            os.replace(y, x) if not ok else os.remove(y)
        (took if ok else old).append(f[:-5])
    print('TOOK %s%s' % (', '.join(took) or 'nothing', '. Made from something older, left: ' + ', '.join(old) if old else ''))
    return took


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if '=' not in x]
    kv = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x)
    if a and a[0] == 'take':
        take(a[1], a[2])
    elif len(a) == 3:
        order(a[0], a[1], a[2], int(kv.get('size', 4096)), kv.get('pictures', '').split(','))
    else:
        sys.exit(__doc__)
