"""What a pack that carries both this set and RSQ Avatar gets, all of it out of the pack itself (guns/with_avatar.py runs it; avatar/arms_pack.py too).

    dress(pack) -> {name: bytes}     the files to put in, or over the pack's own

  Doomguy's own hands        dg_hands.py: two pictures, the gauntlets' MODELDEF blocks again with them, a sprite frame for each
  the other hand's wrists    off_wrists.py: where the wrist is when the set has that hand on the gun; the bridge's table (zscript/vdvr_avatar_wrists.zs)
  the kept hand              dg_hands.kept: the free hand's pictures on the body's hand pieces (MODELDEF.vdvrav)
  the hand that holds        dg_hands.held: the first body's hand pieces in Doomguy's colours, for a paddle or a cue (MODELDEF.vdvrav; held() below)
  the guns in the holsters   hung() below: avatar/hung (hang.py)
  the second pistol          its wrist lines in RSQAVHND: the first one's, which the avatar mirrors
  no looking into a wrist    solid.py: every open end of the arms and the gauntlets closed, and a wrist in Doomguy's sleeve
The bridge itself (avatar/bridge) is put in by whoever packs. Dressing a pack twice is refused."""
import os, re, sys, tempfile, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dg_hands, off_wrists, solid
def held(z, modeldef):
    """what a hand that holds something needs (RSQ Avatar's Hold; the bridge's HeldHand): -> {name: bytes}. `modeldef`: MODELDEF.vdvrav so far."""
    new = {}
    assert dg_hands.HELD not in modeldef, 'this pack has the hand that holds already'
    hb = dg_hands.held(z.read('MODELDEF.rsqav').decode())
    new['MODELDEF.vdvrav'] = (modeldef.rstrip('\n') + '\n\n// the first body\'s hand in Doomguy\'s colours: what he shows while his hand holds something (avatar/dg_hands.py held)\n' + '\n'.join(hb)).encode()
    with tempfile.TemporaryDirectory() as d:
        for n in ('models/rsqav/rsqav.png', 'models/rsqavdg/doomguy.png', 'models/rsqavdg/doomguy_blue.png'): open(os.path.join(d, os.path.basename(n)), 'wb').write(z.read(n))
        for o, body in zip(dg_hands.HELD_SKINS, ('doomguy.png', 'doomguy_blue.png')):
            dg_hands.recolour(os.path.join(d, 'rsqav.png'), os.path.join(d, body), os.path.join(d, o), dg_hands.HELD_BOX); new['models/rsqav/' + o] = open(os.path.join(d, o), 'rb').read()
    for l in 'ABCDEFGHIJKLMNOP': new['sprites/%s%s0.png' % (dg_hands.HELD, l)] = z.read('sprites/RQAVA0.png')
    return new
def hung(z):
    """the guns as they hang in the holsters on the body: avatar/hung, made by avatar/hang.py (light copies, and rows for the real ones)"""
    top = os.path.join(HERE, 'hung'); new = {}
    for r, _, fs in sorted(os.walk(top)):
        for f in fs: new[os.path.relpath(os.path.join(r, f), top).replace(os.sep, '/')] = open(os.path.join(r, f), 'rb').read()
    return new
def lids(z, only=None):
    """every open end closed -> ({name: bytes}, how many). `only`: these models"""
    new = {}
    # no looking into a wrist. Doomguy's: on the joint (consts_doomguy.zs ArmL2). The gauntlet's cuff is 4.4 cm in radius and sits up to 1.7 cm off that
    # joint, so 3 cm is what stays inside the cuff from every side: at 4.1 it stood out beside the hand as a ball (the rig, 2026-12-23)
    cz = z.read('zscript/rsqav/consts_doomguy.zs').decode()
    l2 = float(re.search(r'return ([\d.]+);', cz[cz.index('double ArmL2('):])[1]); eye = float(re.search(r'EYEHEIGHT = ([\d.]+)', cz)[1])
    DG_CM = 165.0 / eye; LEN_LO = 0.90                                       # RSQ Avatar's tools/armlayer.py: EYE, LO (armlayer.zs has the same)
    with tempfile.TemporaryDirectory() as d:
        sk = {}; closed = 0
        for k, n in solid.SKIN.items(): sk[k] = os.path.join(d, k + '.png'); open(sk[k], 'wb').write(z.read(n))
        for i in z.infolist():
            if not solid.WHICH(i.filename) or (only and i.filename not in only): continue
            data = z.read(i); body = i.filename.split('/')[1]; base = i.filename.split('/')[-1].split('.')[0]
            if body == 'rsqavdg' and base in ('farm_l', 'farm_r', 'arm_fore'):
                u = DG_CM if base == 'arm_fore' else 1.0                     # arm_fore is in centimetres (tools/armlayer.py), the pieces in the body's measure
                data = solid.wrist(data, sk[body], l2 * u * (LEN_LO if base == 'arm_fore' else 1.0), 3.0 / DG_CM * u)
            new[i.filename], n = solid.close(data, sk[body]); closed += n
    return new, closed
def dress(z, say=print):
    names = {i.filename for i in z.infolist()}; new = {}
    assert 'MODELDEF.vdvrav' not in names, 'this pack is dressed already'
    h = z.read('RSQAVHND.txt').decode()
    if 'VDVR_PistolTwin' not in h:           # the second pistol is in the other hand: the same wrist as the first one's, which the avatar mirrors
        add = [l.replace('VDVR_Pistol ', 'VDVR_PistolTwin ').replace(' mainglove ', ' offglove ').replace(' main ', ' off ') for l in h.splitlines() if l.startswith('VDVR_Pistol ')]
        assert len(add) == 2, add
        new['RSQAVHND.txt'] = (h.rstrip('\n') + '\n// the second pistol, in the other hand (avatar/dress.py)\n' + '\n'.join(add) + '\n').encode()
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
    new.update(held(z, new['MODELDEF.vdvrav'].decode()))
    new.update(hung(z))
    new['zscript/vdvr_avatar_wrists.zs'] = off_wrists.zscript(off_wrists.wrists(z)).encode()       # (reads the models as they came, before any lid)
    lid, closed = lids(z); new.update(lid)
    say('dressed: %d blocks for Doomguy\'s hands, %d open ends closed' % (len(dg), closed))
    return new
def rewrite(src, out, new):
    """the pack again with those files in, or over its own"""
    z = zipfile.ZipFile(src); new = dict(new)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as o:
        for i in z.infolist():
            if i.is_dir(): continue
            o.writestr(i, new.pop(i.filename) if i.filename in new else z.read(i))
        for n, d in new.items(): o.writestr(n, d)
