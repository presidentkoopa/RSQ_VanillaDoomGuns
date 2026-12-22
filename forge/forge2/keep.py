"""Every picture the forge makes is kept, by day, in renders/: the owner goes through them (2026-12-22: "lets always be saving renders and output").

    from forge2.keep import keep;  keep('/tmp/x.png', 'blood parts')        renders/2026-12-22/0847_blood_parts.jpg
    python -m forge2.keep a.png b.png ...                                   the same, by hand
    python -m forge2.keep zip <file.zip>                                    all of them in one zip, with a page to look through

A smaller copy (1600 dots, JPG), so the repo stays quick to clone. F2_KEEP=0 turns it off, F2_KEEP=<folder> keeps them elsewhere. It never stops a render."""
import html
import os
import re
import sys
import time

HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders')


def keep(path, label=None, side=1600):
    to = os.environ.get('F2_KEEP') or HOME
    if to == '0':
        return None
    try:
        from PIL import Image
        im = Image.open(path)
        if im.mode != 'RGB':
            im = im.convert('RGBA')
            bg = Image.new('RGBA', im.size, (40, 40, 44, 255))
            bg.alpha_composite(im)
            im = bg.convert('RGB')
        im.thumbnail((side, side))
        name = re.sub(r'[^A-Za-z0-9.-]+', '_', label or os.path.splitext(os.path.basename(path))[0]).strip('_')
        d = os.path.join(to, time.strftime('%Y-%m-%d'))
        os.makedirs(d, exist_ok=True)
        base = out = os.path.join(d, time.strftime('%H%M_') + name)
        n = 2
        while os.path.exists(out + '.jpg'):
            out, n = '%s_v%d' % (base, n), n + 1
        im.save(out + '.jpg', quality=85)
        return out + '.jpg'
    except Exception as e:
        print('KEEP: could not keep %s: %r' % (path, e), flush=True)


def bundle(to, src=None):
    """One zip of everything kept, with LOOK THROUGH.html at its top."""
    import zipfile
    src = src or HOME
    page = ['<!doctype html><meta charset=utf-8><title>Forge2 renders</title><style>body{background:#17171a;color:#ddd;font:14px system-ui;margin:24px}h2{position:sticky;top:0;background:#17171a;padding:8px 0}'
            '.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}a{color:#bbb;text-decoration:none;font-size:12px;word-break:break-word}img{width:100%;height:190px;object-fit:contain;background:#222;display:block}</style>']
    n = 0
    with zipfile.ZipFile(to, 'w', zipfile.ZIP_STORED) as z:
        for d in sorted(os.listdir(src), reverse=True):
            fs = sorted(f for f in os.listdir(os.path.join(src, d)) if f.lower().endswith(('.jpg', '.png'))) if os.path.isdir(os.path.join(src, d)) else []
            if fs:
                page.append('<h2>%s (%d)</h2><div class=g>' % (html.escape(d), len(fs)))
                for f in fs:
                    z.write(os.path.join(src, d, f), 'renders/%s/%s' % (d, f))
                    page.append('<a href="renders/{0}/{1}" target=_blank><img loading=lazy src="renders/{0}/{1}">{1}</a>'.format(html.escape(d), html.escape(f)))
                page.append('</div>')
                n += len(fs)
        z.writestr('LOOK THROUGH.html', ''.join(page))
    return n


if __name__ == '__main__':
    if sys.argv[1:2] == ['zip']:
        print(bundle(sys.argv[2]), 'pictures in', sys.argv[2])
    else:
        for p in sys.argv[1:]:
            print(keep(p))
