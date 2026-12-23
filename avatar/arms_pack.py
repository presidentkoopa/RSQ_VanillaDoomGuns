"""A test pack patched into a pack that is there (the owner: small changes are patched in, no rebuild).

    python3 avatar/arms_pack.py <the pack as it is> <the new pack> <RSQ_UBQSeries/Avatar> "<the menu's title>"

What changes, and nothing else:
  the kit files (forge/forge2/kit gun.zs, extras.zs, hand.zs: the same change, stamped). Line for line: where the kit is as it was when 0.99.3 was built the
      pack's own line stays, so the pack's must be that kit line for line or this stops. hand.zs goes in whole: the pack's had one line the kit
      never got, that Doomguy wears the gloves
  RSQ Avatar's own.zs, handler.zs, armlayer.zs
  the bridge (avatar/bridge), the menu's title
  and what every pack with both gets (avatar/dress.py): Doomguy's hands, the other hand's wrists, the kept hand, the lids
A set built again from a kit that has the changes needs none of this: guns/with_avatar.py dresses it (avatar/dress.py)."""
import os, subprocess, sys, zipfile, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); sys.path.insert(0, HERE)
src, out, av, title = sys.argv[1:5]
assert os.path.abspath(src) != os.path.abspath(out), 'never replace a released pack'
kit = lambda n: open(os.path.join(REPO, 'forge/forge2/kit', n)).read()
AS_BUILT = 'a569d46'              # the commit 0.99.3 was built at: its kit is what the pack's scripts are, line for line
was = lambda n: subprocess.run(['git', '-C', REPO, 'show', AS_BUILT + ':forge/forge2/kit/' + n], capture_output=True, text=True, check=True).stdout
z = zipfile.ZipFile(src); new = {}
import difflib
STAMP = {'@P@': 'VDVR', '@p@': 'vdvr', '@SUIT@': 'true', '@S@': 'VD'}
def stamp(l):
    for a, b in STAMP.items(): l = l.replace(a, b)
    assert not re.search(r'@\w+@', l), 'a stamp this does not know: ' + l
    return l
for k in ('gun.zs', 'extras.zs', 'hand.zs'):
    # line for line: where the kit has not changed since main the pack's own line stays, where it has the kit's new lines go in, stamped
    lump = 'zscript/vdvr_' + k; a = was(k).split('\n'); b = kit(k).split('\n'); c = z.read(lump).decode().split('\n')
    assert len(a) == len(c), 'the pack\'s %s is not the kit\'s on main, line for line' % lump
    o = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        o += c[i1:i2] if op == 'equal' else [stamp(l) for l in b[j1:j2]]
    if k == 'hand.zs':
        # the pack's had one line the kit never got (Doomguy wears the gloves: `|| On(p, "rsqav_body")`). He has hands of his own now: the kit's file whole
        assert [i for i in range(len(a)) if stamp(a[i]) != c[i]] == [14], 'the pack\'s hand.zs is not the kit\'s but for its one line'
        o = [stamp(l) for l in b]
    new[lump] = '\n'.join(o).encode()
for f in ('own.zs', 'handler.zs', 'armlayer.zs'): new['zscript/rsqav/' + f] = open(os.path.join(av, 'zscript/rsqav', f), 'rb').read()
m = z.read('MENUDEF.txt').decode(); m2 = re.sub(r'Title "VANILLA DOOM VR[^"]*"', 'Title "%s"' % title, m, count=1); assert m2 != m
new['MENUDEF.txt'] = m2.encode()
import dress
for n, d in dress.dress(z).items(): assert n not in new, n; new[n] = d
B = os.path.join(HERE, 'bridge')
for r, _, fs in sorted(os.walk(B)):
    for f in sorted(fs): new[os.path.relpath(os.path.join(r, f), B).replace(os.sep, '/')] = open(os.path.join(r, f), 'rb').read()
dress.rewrite(src, out, new)
print(out, os.path.getsize(out))
