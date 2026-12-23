"""renders/LOOK.md: every kit's pictures on one page, for looking through. python -m forge2.look"""
import re
from pathlib import Path

TOP = Path(__file__).resolve().parents[1]


def main():
    pics = sorted((TOP / 'renders').glob('*/*.jpg'))
    names = {}
    for k in sorted((TOP / 'docs' / 'mods').glob('*/KIT.md')):
        names[k.parent.name] = k.read_text().splitlines()[0].lstrip('# ').split(':')[0] if k.parent.name not in names else ''
    out = ['# Every kit, to look through', '', 'Made by `python -m forge2.look`. The newest picture of each sheet; a `mended` one shows pieces that were redone after it. Click a picture for full size.', '']
    out += ['Go to: ' + ' · '.join(f'[{t}](#{m})' for m, t in names.items()), '']
    for m, t in names.items():
        out += [f'<a id="{m}"></a>', f'## {t}', '']
        mine = [p for p in pics if m in re.split(r'[_.]', p.name)]
        used = 0
        for sheet in ('parts', 'attach', 'carving', 'marks', 'materials'):
            has = [p for p in mine if sheet in p.name]
            whole = [p for p in has if 'mended' not in p.name and '_k_' not in p.name]
            show = whole[-1:] + [p for p in has if p not in whole and (not whole or p.name > whole[-1].name)][-2:]
            for p in show:
                q = p.relative_to(TOP / 'renders').as_posix()
                if f']({q})' not in ''.join(out[-12:]):
                    out += [f'[![{p.stem}]({q})]({q})', '']
                    used += 1
        if not used:
            out += ['No sheet of its own under that name: see `docs/mods/%s/KIT.md`.' % m, '']
    (TOP / 'renders' / 'LOOK.md').write_text('\n'.join(out))
    print(len(names), 'kits', sum(o.startswith('[![') for o in out), 'pictures')
    return [m for m in names if f'mods/{m}/KIT' in '\n'.join(out)]


if __name__ == '__main__':
    print('none:', main())
