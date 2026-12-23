"""The kit's scripts, as they are now, into a pack that is built: no rebuild (his rule for small script changes).    python -m forge2.patch <pack.pk3> [new.pk3]
Every kit script the pack has is stamped again with what the pack itself says it was stamped with. A gun's own script (numbers of a design) is not touched."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit')


def main(pk, new=None):
    z = zipfile.ZipFile(pk)
    p = re.search(r'zscript/(\w+?)_gun\.zs', z.read('zscript.txt').decode())[1]
    code = lambda k: z.read('zscript/%s_%s.zs' % (p, k)).decode()
    # what each mark became: line for line where the old text and the kit's differ only by marks
    known, changed = {'@P@': p.upper(), '@p@': p}, []
    for f in sorted(os.listdir(KIT)):
        if not f.endswith('.zs') or 'zscript/%s_%s' % (p, f) not in z.namelist():
            continue
        old = code(f[:-3]).split('\n')
        for l in open(os.path.join(KIT, f)).read().split('\n'):
            marks = [m for m in re.findall(r'@\w+@', l) if m not in known]
            if not marks:
                continue
            q, seen = l, []
            for a, b in known.items():
                q = q.replace(a, b)
            r = ''
            for part in re.split(r'(@\w+@)', q):
                if re.fullmatch(r'@\w+@', part):
                    r += '(?P=%s)' % part.strip('@') if part in seen else '(?P<%s>.*?)' % part.strip('@')
                    seen.append(part)
                else:
                    r += re.escape(part)
            for o in old:
                m = re.fullmatch(r, o)
                if m:
                    known.update({'@%s@' % k: v for k, v in m.groupdict().items()})
                    break
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'zscript'))
        for f in sorted(os.listdir(KIT)):
            name = 'zscript/%s_%s' % (p, f)
            if not f.endswith('.zs') or f in ('items.zs', 'one.zs') or name not in z.namelist():      # (written for each set, not only stamped)
                continue
            t = open(os.path.join(KIT, f)).read()
            for a, b in known.items():
                t = t.replace(a, b)
            left = set(re.findall(r'@\w+@', t))
            assert not left, '%s: what is %s in this pack?' % (f, left)
            if t.strip() != z.read(name).decode().strip():
                open(os.path.join(d, name), 'w').write(t)
                changed.append(name)
        if new:
            shutil.copyfile(pk, new)
        if changed:
            subprocess.check_call(['zip', '-q', os.path.abspath(new or pk), *changed], cwd=d)
    print('patched:', ', '.join(changed) or 'nothing had changed')


if __name__ == '__main__':
    main(*sys.argv[1:])
