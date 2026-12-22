"""The marks an output carries: what it was made from. studio.py writes them, and everything that uses an output looks at them. Needs nothing but Python."""
import glob
import hashlib
import json
import os

KIT = os.path.dirname(os.path.abspath(__file__))


def sha(*files):
    h = hashlib.sha1()
    for f in files:
        if os.path.exists(f):
            h.update(open(f, 'rb').read())
    return h.hexdigest()[:12]


def looks(job):
    """Every file that says how it looks: its look, its drawing boards, its bends and carving."""
    j = lambda f: os.path.join(job, f)
    return [j('look.py'), j('weapon.json'), j('grip.json'), j('bend.png'), j('detail_n.png')] + sorted(glob.glob(j('*_1.png')) + glob.glob(j('*_2.png')))


def marks(job, args):
    """Two outputs with the same marks are the same picture."""
    a = {k: str(v) for k, v in args.items() if k not in ('job', 'skip')}
    return dict(args=a, low=sha(os.path.join(job, 'low.npz')), look=sha(*looks(job)), forge=sha(os.path.join(KIT, 'studio.py'), os.path.join(KIT, 'shelf.py'), os.path.join(KIT, 'packs.py')))


def output(job, args):
    return os.path.join(job, args['out'] + ('.npy' if args.get('shot') == 'bake' and not args['out'].endswith('.npy') else ''))


def fresh(job, args):
    """It is there, and made from what is there now."""
    f = output(job, args)
    try:
        was = json.load(open(f + '.json'))
    except (OSError, ValueError):
        return False
    m = marks(job, args)
    was['args'] = {k: v for k, v in was.get('args', {}).items() if k not in ('job', 'skip')}
    return os.path.exists(f) and all(was.get(k) == m[k] for k in m)
