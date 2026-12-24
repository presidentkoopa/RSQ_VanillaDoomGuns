"""The set and his RSQ Avatar in one pk3, whole: the avatar, RSQ Melee, RSQ ShieldSaw, and how a gun is held (2026-12-24, his word: "i thought we baked all that into avatar? skins can
stay separate"). One command, for a set just built and for a set that has an avatar in it already (then everything of the avatar's is put in new, and nothing of the guns is built again).

  with_avatar.py <the set> <RSQ_Avatar_For_Sets.pk3> <out> [--doomguy] [--forge <RS_Forge2>]
      the avatar     RSQ_UBQSeries main, pk3/RSQ_Avatar_For_Sets.pk3: not RSQ_Avatar.pk3, which has no Melee and no ShieldSaw in it
      --doomguy      he is the marine you start as (Your Body, Marine changes it). A set that has an avatar keeps the one it had
      --forge        where RS Forge is; without it, the folder this is run from, or RS_Forge2 beside this repo

The avatar's files keep their place; its root lumps get another ending, which the engine reads beside ours. Then the pack is DRESSED (avatar/dress.py, all out of the pack itself: Doomguy's
own hands, the other hand's wrists on each gun, the hand kept on a steadied gun, no looking into a wrist) and gets how a gun is held (avatar/hold.py).
A set packed by this is NOT loaded beside RSQ_Avatar, RSQ_Melee, RSQ_ShieldSaw or RSQ_TacticalRig: the game stops at the second one. RSQ_Avatar_Skins.pk3, the painted outfits, is."""
import io,os,re,sys,zipfile
HERE=os.path.dirname(os.path.abspath(__file__));BRIDGE=os.path.join(HERE,'..','avatar','bridge')      # what joins the two: the arms drawn with the guns
sys.path.insert(0,os.path.join(HERE,'..','avatar'));import dress,hold
DG='--doomguy' in sys.argv
if DG:sys.argv.remove('--doomguy')
forge=None
if '--forge' in sys.argv:k=sys.argv.index('--forge');forge=sys.argv[k+1];del sys.argv[k:k+2]
for d in ([forge] if forge else [os.getcwd()]+[os.path.join(HERE,'..','..',x) for x in('RS_Forge2','rs_forge2')]):
    if os.path.exists(os.path.join(d,'forge2','freehand.py')):forge=os.path.abspath(d);break
else:sys.exit('NOT PACKED: say where RS Forge is, --forge <RS_Forge2>')
gun,av,out=sys.argv[1:4]
g=zipfile.ZipFile(gun);a=zipfile.ZipFile(av);G={i.filename for i in g.infolist() if not i.is_dir()};again='zscript/rsqav/handler.zs' in G
if 'zscript/rsqav/signs.zs' not in a.namelist() or 'zscript.rsqml' not in a.namelist() or 'zscript.ssq' not in a.namelist():
    sys.exit('NOT PACKED: %s is the avatar without Melee and ShieldSaw. A set takes pk3/RSQ_Avatar_For_Sets.pk3, from RSQ_UBQSeries main'%os.path.basename(av))
if b'_LayerGuest' not in g.read('zscript/vdvr_extras.zs'):sys.exit('NOT PACKED: this set was built from a kit without the guest: RS_Forge2 forge2/kit has it')
def smaller(old,new):
    """a picture the set's packer made smaller stays, if it is the same picture to the last dot"""
    from PIL import Image
    if len(old)>=len(new):return new
    x,y=Image.open(io.BytesIO(old)),Image.open(io.BytesIO(new));return old if x.size==y.size and x.convert('RGBA').tobytes()==y.convert('RGBA').tobytes() else new
F={n:g.read(n) for n in g.namelist() if n in G};low={n.lower() for n in F};mine=set()
def put(n,d):
    assert again or n.lower() not in low,n
    if again and n in F and n.lower().endswith('.png') and F[n]!=d:d=smaller(F[n],d)
    F[n]=d;mine.add(n)
for i in a.infolist():
    if i.is_dir():continue
    n=i.filename;d=a.read(i)
    if '/' not in n:
        if n.lower() in('readme.md',):n='docs/RSQ_Avatar_README.md'
        elif n.lower().endswith('.txt'):n=n[:-4]+'.rsqav'          # one that already has an ending of its own (GLDEFS.rsqavshine) keeps it
    if i.filename=='CVARINFO.txt':
        x=re.search(rb'rsqav_body\s*=\s*(\d+);',d);b=re.search(rb'rsqav_body\s*=\s*(\d+);',F[n])[1] if again else b'1' if DG else x[1];d=d[:x.start(1)]+b+d[x.end(1):]
    put(n,d)
for r,_,fs in sorted(os.walk(BRIDGE)):
    for f in sorted(fs):n=os.path.relpath(os.path.join(r,f),BRIDGE).replace(os.sep,'/');put(n,open(os.path.join(r,f),'rb').read())
class Pack:                                      # (dress.py reads a zip; this is one that is not written yet)
    def read(s,i):return F[getattr(i,'filename',i)]
    def namelist(s):return list(F)
    def infolist(s):return [zipfile.ZipInfo(n) for n in F]
z=Pack()
if again:                                        # what dressing did to the guns' files is in them; what it did to the avatar's is done again
    F.update(dress.lids(z,mine)[0]);m=F['MODELDEF.vdvrav'].decode()
    if dress.dg_hands.HELD not in m:F.update(dress.held(z,m))
    if 'MODELDEF.vdvrhung' not in F:F.update(dress.hung(z))
else:F.update(dress.dress(z))
hold.hold(F,forge)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as o:
    was={i.filename:i.compress_type for i in g.infolist()}                   # (the forge packs the big models tighter: a file keeps the way it was packed)
    for n,d in F.items():o.writestr(n,d,compress_type=was.get(n,zipfile.ZIP_DEFLATED))
print(out,'%.1f MB'%(os.path.getsize(out)/1e6),'the avatar put in new' if again else 'dressed','with Melee and ShieldSaw',len(F),'files')
if os.path.getsize(out)>419430400:print('OVER 400 MiB: the bridge to his PC does not carry it')
