# the set and his RSQ Avatar in one pk3. The avatar's own files keep their place; its root lumps get another ending, which the engine reads beside ours
# with_avatar.py <the set> <RSQ_Avatar.pk3> <out> [--doomguy]      --doomguy: he is the marine you start as (Your Body, Marine changes it)
# Then the pack is DRESSED (avatar/dress.py, all out of the pack itself): Doomguy's own hands, the other hand's wrists on each gun, the hand kept on
# a steadied gun, no looking into a wrist. It takes a set whose kit has the guest (forge/forge2/kit) and an RSQ Avatar from 2026-12-23 on.
import os,sys,zipfile
BRIDGE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','avatar','bridge')      # what joins the two: the arms drawn with the guns
DG='--doomguy' in sys.argv
if DG:sys.argv.remove('--doomguy')
gun,av,out=sys.argv[1:4]
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    g=zipfile.ZipFile(gun);a=zipfile.ZipFile(av);have=set()
    for i in g.infolist():
        if not i.is_dir():z.writestr(i.filename,g.read(i));have.add(i.filename.lower())
    for i in a.infolist():
        if i.is_dir():continue
        n=i.filename
        if '/' not in n:
            if n.lower() in('readme.md',):n='docs/RSQ_Avatar_README.md'
            elif n.lower().endswith('.txt'):n=n[:-4]+'.rsqav'          # one that already has an ending of its own (GLDEFS.rsqavshine) keeps it
        assert n.lower() not in have,n
        d=a.read(i)
        if DG and i.filename=='CVARINFO.txt':
            x=b'rsqav_body       = 0;';assert d.count(x)==1,'this avatar has one body';d=d.replace(x,b'rsqav_body       = 1;')
        z.writestr(n,d);have.add(n.lower())
    for r,_,fs in sorted(os.walk(BRIDGE)):
        for f in sorted(fs):
            n=os.path.relpath(os.path.join(r,f),BRIDGE).replace(os.sep,'/');assert n.lower() not in have,n
            z.writestr(n,open(os.path.join(r,f),'rb').read());have.add(n.lower())
sys.path.insert(0,os.path.join(os.path.dirname(BRIDGE)));import dress
z=zipfile.ZipFile(out)
assert b'_LayerGuest' in z.read('zscript/vdvr_extras.zs'),'this set was built from a kit without the guest: forge/forge2/kit gun.zs, extras.zs, hand.zs have it'
assert b'KeptHand' in z.read('zscript/rsqav/handler.zs'),'this RSQ Avatar is older than 2026-12-23 (RSQ_UBQSeries main 16de01d95): build its pack again'
new=dress.dress(z);z.close();os.replace(out,out+'.plain');dress.rewrite(out+'.plain',out,new);os.remove(out+'.plain')
