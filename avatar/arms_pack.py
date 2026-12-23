"""A test pack patched into a pack that is there (the owner: small changes are patched in, no rebuild).

    python3 avatar/arms_pack.py <the pack as it is> <the new pack> <RSQ_UBQSeries/Avatar> "<the menu's title>"

What changes, and nothing else:
  the kit files (forge/forge2/kit gun.zs, extras.zs, hand.zs: the same change, stamped). Line for line: where the kit is as it was on main the
      pack's own line stays, so the pack's must be main's kit line for line or this stops. hand.zs goes in whole: the pack's had one line the kit
      never got, that Doomguy wears the gloves
  RSQ Avatar's own.zs, handler.zs, armlayer.zs
  the bridge (avatar/bridge), the other hand's wrists on each gun (off_wrists.py), and MODELDEF.vdvrav: the free hand's pictures on the body's hand pieces (dg_hands.kept)
  Doomguy's hands (dg_hands.py): two pictures, the gauntlets' MODELDEF blocks again with them, a sprite frame for each
  every open end of the arms and the gauntlets closed (solid.py)
  the second pistol's wrist lines in RSQAVHND, and the menu's title
The forge's own gun.py does not make Doomguy's hands yet: a set built again from there has to be patched again with this."""
import os, subprocess, sys, zipfile, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); sys.path.insert(0, HERE)
import dg_hands
src, out, av, title = sys.argv[1:5]
assert os.path.abspath(src) != os.path.abspath(out), 'never replace a released pack'
kit = lambda n: open(os.path.join(REPO, 'forge/forge2/kit', n)).read()
was = lambda n: subprocess.run(['git', '-C', REPO, 'show', 'main:forge/forge2/kit/' + n], capture_output=True, text=True, check=True).stdout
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
h = z.read('RSQAVHND.txt').decode()
if 'VDVR_PistolTwin' not in h:           # the second pistol is in the other hand: the same wrist as the first one's, which the avatar mirrors
    add = [l.replace('VDVR_Pistol ', 'VDVR_PistolTwin ').replace(' mainglove ', ' offglove ').replace(' main ', ' off ') for l in h.splitlines() if l.startswith('VDVR_Pistol ')]
    assert len(add) == 2, add
    h = h.rstrip('\n') + '\n// the second pistol, in the other hand (avatar/arms_pack.py)\n' + '\n'.join(add) + '\n'
new['RSQAVHND.txt'] = h.encode()
m = z.read('MENUDEF.txt').decode(); m2 = re.sub(r'Title "VANILLA DOOM VR[^"]*"', 'Title "%s"' % title, m, count=1); assert m2 != m
new['MENUDEF.txt'] = m2.encode()
# Doomguy's hands
md = z.read('MODELDEF.txt').decode(); dg = dg_hands.blocks(md); assert dg
md2 = md.rstrip('\n') + '\n\n// Doomguy\'s own hands: the gauntlets again in his colours, eight frames on (avatar/dg_hands.py)\n' + '\n'.join(dg)
new['MODELDEF.txt'] = md2.encode()
with tempfile.TemporaryDirectory() as d:
    for n in ('models/rsqav/rsqav.png', 'models/rsqavdg/doomguy.png', 'models/rsqavdg/doomguy_blue.png'): open(os.path.join(d, os.path.basename(n)), 'wb').write(z.read(n))
    for o, body in (('rsqav_dg.png', 'doomguy.png'), ('rsqav_dg_blue.png', 'doomguy_blue.png')):
        dg_hands.recolour(os.path.join(d, 'rsqav.png'), os.path.join(d, body), os.path.join(d, o)); new['models/rsqav/' + o] = open(os.path.join(d, o), 'rb').read()
for a, b in dg_hands.sprites(md): new['sprites/%s.png' % b] = z.read('sprites/%s.png' % a)
kp = dg_hands.kept(md2, 'VDXG'); assert len(kp) == 32, len(kp)
new['MODELDEF.vdvrav'] = ('// the free hand\'s own pictures on the body\'s hand pieces: the other hand on a steadied gun (avatar/dg_hands.py kept)\n' + '\n'.join(kp)).encode()
sys.path.insert(0, os.path.join(av, 'tools')); import md3io, off_wrists
new['zscript/vdvr_avatar_wrists.zs'] = off_wrists.zscript(off_wrists.wrists(z, md3io)).encode()
# no looking into a wrist: every open end of the arms and the gauntlets closed (solid.py). After the wrists above: those read the models as they came
import solid
with tempfile.TemporaryDirectory() as d:
    sk = {}
    for k, n in solid.SKIN.items(): sk[k] = os.path.join(d, k + '.png'); open(sk[k], 'wb').write(z.read(n))
    closed = 0; tools = os.path.join(av, 'tools')
    # Doomguy's wrist: on the joint (consts_doomguy.zs ArmL2). The gauntlet's cuff is 4.4 cm in radius and sits up to 1.7 cm off that joint (the pack's
    # models), so 3 cm is what stays inside the cuff from every side: at 4.1 it stood out beside the hand as a ball (the rig, 2026-12-23)
    cz = open(os.path.join(av, 'zscript/rsqav/consts_doomguy.zs')).read()
    l2 = float(re.search(r'return ([\d.]+);', cz[cz.index('double ArmL2('):])[1]); eye = float(re.search(r'EYEHEIGHT = ([\d.]+)', cz)[1])
    DG_CM = 165.0 / eye; LEN_LO = 0.90                                       # tools/armlayer.py: EYE, LO (armlayer.zs has the same)
    for i in z.infolist():
        if not solid.WHICH(i.filename): continue
        data = z.read(i); body = i.filename.split('/')[1]; base = i.filename.split('/')[-1].split('.')[0]
        if body == 'rsqavdg' and base in ('farm_l', 'farm_r', 'arm_fore'):
            u = DG_CM if base == 'arm_fore' else 1.0                         # arm_fore is in centimetres (tools/armlayer.py), the pieces in the body's measure
            data = solid.wrist(data, sk[body], l2 * u * (LEN_LO if base == 'arm_fore' else 1.0), 3.0 / DG_CM * u, tools)
        new[i.filename], n = solid.close(data, sk[body], tools); closed += n
    print('open ends closed:', closed)
B = os.path.join(HERE, 'bridge')
for r, _, fs in sorted(os.walk(B)):
    for f in sorted(fs): new[os.path.relpath(os.path.join(r, f), B).replace(os.sep, '/')] = open(os.path.join(r, f), 'rb').read()
names = {i.filename for i in z.infolist()}
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as o:
    for i in z.infolist():
        if i.is_dir(): continue
        o.writestr(i, new.pop(i.filename) if i.filename in new else z.read(i))
    for n, d in new.items(): assert n not in names, n; o.writestr(n, d)
print(out, os.path.getsize(out))
