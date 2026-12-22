"""A pack with the arms drawn with the guns, patched into a pack that is there (the owner: small script changes are patched in, no rebuild).

    python3 avatar/arms_pack.py <the pack as it is> <the new pack> <RSQ_UBQSeries/Avatar> "<the menu's title>"

What changes, and nothing else: the two kit files that take a guest's layers (forge/forge2/kit gun.zs, extras.zs: the same change, stamped), RSQ Avatar's own.zs
(ArmPieces says yes to this set) and handler.zs (no second hand on a steadied gun), the bridge (avatar/bridge), the second pistol's wrist lines in RSQAVHND, and the menu's title.
The kit files are patched, not written again: the pack's own must be what the kit was before the change, or this stops."""
import os, subprocess, sys, zipfile, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
src, out, av, title = sys.argv[1:5]
assert os.path.abspath(src) != os.path.abspath(out), 'never replace a released pack'
stamp = lambda t: t.replace('@P@', 'VDVR').replace('@p@', 'vdvr')
z = zipfile.ZipFile(src); new = {}
for kit, lump in (('gun.zs', 'zscript/vdvr_gun.zs'), ('extras.zs', 'zscript/vdvr_extras.zs')):
    was = subprocess.run(['git', '-C', REPO, 'show', 'main:forge/forge2/kit/' + kit], capture_output=True, text=True, check=True).stdout
    now = open(os.path.join(REPO, 'forge/forge2/kit', kit)).read(); old = z.read(lump).decode()
    with tempfile.TemporaryDirectory() as d:
        a, b, c = (os.path.join(d, n) for n in 'abc'); open(a, 'w').write(was); open(b, 'w').write(now); open(c, 'w').write(old)
        diff = subprocess.run(['diff', '-u', a, b], capture_output=True, text=True).stdout
        p = subprocess.run(['patch', '--no-backup-if-mismatch', '-F0', c], input=stamp(diff), capture_output=True, text=True)
        assert p.returncode == 0, p.stdout + p.stderr
        new[lump] = open(c).read().encode()
for f in ("own.zs", "handler.zs"): new["zscript/rsqav/" + f] = open(os.path.join(av, "zscript/rsqav", f), "rb").read()
h = z.read('RSQAVHND.txt').decode()
if 'VDVR_PistolTwin' not in h:           # the second pistol is in the other hand: the same wrist as the first one's, which the avatar mirrors
    add = [l.replace('VDVR_Pistol ', 'VDVR_PistolTwin ').replace(' mainglove ', ' offglove ').replace(' main ', ' off ') for l in h.splitlines() if l.startswith('VDVR_Pistol ')]
    assert len(add) == 2, add
    h = h.rstrip('\n') + '\n// the second pistol, in the other hand (avatar/arms_pack.py)\n' + '\n'.join(add) + '\n'
new['RSQAVHND.txt'] = h.encode()
m = z.read('MENUDEF.txt').decode(); m2 = re.sub(r'Title "VANILLA DOOM VR[^"]*"', 'Title "%s"' % title, m, count=1); assert m2 != m
new['MENUDEF.txt'] = m2.encode()
B = os.path.join(HERE, 'bridge')
for r, _, fs in sorted(os.walk(B)):
    for f in sorted(fs): new[os.path.relpath(os.path.join(r, f), B).replace(os.sep, '/')] = open(os.path.join(r, f), 'rb').read()
names = {i.filename for i in z.infolist()}
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as o:
    for i in z.infolist():
        if i.is_dir(): continue
        o.writestr(i, new.pop(i.filename) if i.filename in new else z.read(i))
    for n, d in new.items(): assert n not in names; o.writestr(n, d)
print(out, os.path.getsize(out))
