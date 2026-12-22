# Forge 2: the one forge every weapon goes through. Runs in Blender with numpy and nothing else, here and on the owner's PC (bridge/f2_studio.py).
#   python studio.py job=<weapon folder> shot=hero|<any of its CAM>|side|other|front|back|top|eye|under  res=900 spp=24 glow=1 hand=1 low=0 out=r.png
#   python studio.py job=<weapon folder> shot=bake size=4096 spp=64 glow=0 out=calm [kind=NORMAL|ROUGHNESS|EMIT] [f2=Metallic|Base_Color] [only=a,b] [split=1]
#   several in one go, Blender starting once:   ... job=<folder> shot=bake ... / shot=hero ...
# The folder holds   weapon.json  {parts: {name: [material, triangles]}, board: [x0,x1,z0,z1], low: {...}}
#                    look.py      only if it has looks of its own: sets MT[part]=material, and may set CAM, SKY, APART (it sees everything below and shelf.py)
#                    parts.npz (the big model), low.npz (the game's), its mask pictures, hand.npz skin.png leather.png (kit/hand.py)
# Every output gets <out>.json beside it: which game mesh, look and forge it was made from.
import bpy,sys,math,json,os,time,hashlib
import numpy as np
from mathutils import Vector,Matrix
KIT=os.path.dirname(os.path.abspath(__file__))+'/'
SHELF=open(KIT+'shelf.py',encoding='utf-8').read()
NEEDS_NODES=bpy.app.version<(6,0,0)
sys.path.insert(0,KIT)
from studio_sha import sha,marks,fresh  # noqa: E402
from packs import material as of_pack  # noqa: E402

def mesh(n,v,f,mat,uv=None,smooth=True,bend=None,nrm=None,**layers):
    me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());me.loops.add(len(f)*3);me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);me.polygons.foreach_set('use_smooth',np.full(len(f),smooth))
    if uv is not None:u=me.uv_layers.new();q=np.array(uv,np.float32).reshape(-1,2);q[:,1]=1-q[:,1];u.data.foreach_set('uv',q.ravel())
    for k,a in layers.items():me.uv_layers.new(name=k).data.foreach_set('uv',np.asarray(a,np.float32).ravel())          # where it sits on a drawing board of its own
    if bend is not None:me.attributes.new('bend','FLOAT','POINT').data.foreach_set('value',np.asarray(bend,np.float32))
    me.update();me.validate()
    if nrm is not None:me.normals_split_custom_set(np.asarray(nrm,np.float32).reshape(-1,3).tolist())
    me.materials.append(mat);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);return o

class M:
    """A material being made: the few words every look is written in."""
    all=[]
    def __init__(s,name):
        M.all.append(s);s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.nt=s.m.node_tree;s.bs=s.nt.nodes['Principled BSDF'];s.co=s.n('ShaderNodeTexCoord').outputs['Object'];s._bend=s._base=0
    def n(s,t,**k):
        n=s.nt.nodes.new(t)
        for a,v in k.items():
            if a.startswith('i_'):n.inputs[a[2:].replace('_',' ')].default_value=v
            else:setattr(n,a,v)
        return n
    def L(s,a,b):s.nt.links.new(a,b)
    def math(s,op,a,b=None,cl=False):
        n=s.n('ShaderNodeMath',operation=op,use_clamp=cl)
        for i,v in enumerate((a,b)):
            if v is None:continue
            if hasattr(v,'links'):s.L(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    mul=lambda s,a,b:s.math('MULTIPLY',a,b)
    add=lambda s,a,b:s.math('ADD',a,b)
    most=lambda s,a,b:s.math('MAXIMUM',a,b)
    inv=lambda s,a:s.math('SUBTRACT',1.0,a,cl=True)
    mix_=lambda s,f,a,b:s.add(s.mul(a,s.inv(f)),s.mul(b,f))                       # two numbers
    def mix(s,f,a,b):
        n=s.n('ShaderNodeMix',data_type='RGBA')
        for i,v in((0,f),(6,a),(7,b)):
            if hasattr(v,'links'):s.L(v,n.inputs[i])
            else:n.inputs[i].default_value=v if i==0 else (*v,1)
        return n.outputs[2]
    def noise(s,scale,detail=5,rough=.55,vec=None,stretch=None,dist=0):
        n=s.n('ShaderNodeTexNoise',i_Scale=scale,i_Detail=detail,i_Roughness=rough,i_Distortion=dist);v=vec or s.co
        if stretch:mp=s.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;s.L(v,mp.inputs[0]);v=mp.outputs[0]
        s.L(v,n.inputs[0]);return n.outputs[0]
    def rng(s,v,a,b,x=0,y=1):n=s.n('ShaderNodeMapRange',i_From_Min=a,i_From_Max=b,i_To_Min=x,i_To_Max=y);s.L(v,n.inputs[0]);return n.outputs[0]
    def set(s,**k):
        for a,v in k.items():
            i=s.bs.inputs[a.replace('_',' ')]
            if hasattr(v,'links'):s.L(v,i)
            else:i.default_value=v if not isinstance(v,tuple) or len(v)!=3 or i.type!='RGBA' else (*v,1)
    def bump(s,h,st,d,nrm=None):
        n=s.n('ShaderNodeBump',i_Strength=st,i_Distance=d);s.L(h,n.inputs['Height']);nrm=nrm or s.base
        if nrm:s.L(nrm,n.inputs['Normal'])
        return n.outputs[0]
    def edge(s,r=.06):                                                  # where a rim has been rubbed bright, felt by looking round the corner (costly, coarse in a bake: `bend` is better where there is one)
        g=s.n('ShaderNodeNewGeometry');b=s.n('ShaderNodeBevel',samples=6);b.inputs[0].default_value=r;d=s.n('ShaderNodeVectorMath',operation='DOT_PRODUCT');s.L(b.outputs[0],d.inputs[0]);s.L(g.outputs['Normal'],d.inputs[1]);return s.rng(d.outputs['Value'],.99,.90)
    def ao(s,d=.35,samples=6):a=s.n('ShaderNodeAmbientOcclusion',samples=samples);a.inputs['Distance'].default_value=d;return a.outputs['AO']
    def xyz(s):q=s.n('ShaderNodeSeparateXYZ');s.L(s.co,q.inputs[0]);return q.outputs
    def pic(s,f,vec=None,color=False,interp='Cubic'):
        t=s.n('ShaderNodeTexImage',image=bpy.data.images.load(W_+f,check_existing=True),interpolation=interp);t.image.colorspace_settings.name='sRGB' if color else 'Non-Color'
        s.L(vec if vec else s.n('ShaderNodeUVMap').outputs[0],t.inputs[0]);return t.outputs[0]
    def rgb(s,v):q=s.n('ShaderNodeSeparateColor');s.L(v,q.inputs[0]);return q.outputs
    @property
    def bend(s):                                                        # the big model's edges and hollows (kit/detail.py bend.png, or the corners' own): -1 hollow, 0 flat, 1 a square edge
        if not s._bend:
            if GAMES and os.path.exists(W_+'bend.png'):
                b=s.n('ShaderNodeMapRange');b.inputs[1].default_value=0;b.inputs[2].default_value=1;b.inputs[3].default_value=-128/127;b.inputs[4].default_value=1;s.L(s.pic('bend.png',interp='Linear'),b.inputs[0]);s._bend=b.outputs[0]
            else:b=s.n('ShaderNodeAttribute');b.attribute_name='bend';s._bend=b.outputs['Fac']
        return s._bend
    @property
    def base(s):                                                        # on the game's copy: which way the big model really faces (detail_n.png). The game adds it itself, so not in a NORMAL bake
        if s._base==0:
            s._base=None
            if GAMES and A.get('kind')!='NORMAL' and os.path.exists(W_+'detail_n.png'):q=s.n('ShaderNodeNormalMap');s.L(s.pic('detail_n.png',interp='Linear'),q.inputs['Color']);s._base=q.outputs[0]
        return s._base

def board(m,b=None):                                                    # where on the drawing board this point of the surface is
    x0,x1,z0,z1=b or SPEC['board'];sp=m.n('ShaderNodeSeparateXYZ');m.L(m.co,sp.inputs[0]);cm=m.n('ShaderNodeCombineXYZ');m.L(m.rng(sp.outputs[0],x0,x1),cm.inputs[0]);m.L(m.rng(sp.outputs[2],z0,z1),cm.inputs[1]);return sp.outputs,cm.outputs[0]
def im(m,uv,f):return m.rgb(m.pic(f,uv))                                # a mask picture's three masks

def aim(o,p,at,roll=0):
    f=(at-p).normalized();r=f.cross(Vector((0,0,1))).normalized();u=r.cross(f);R=Matrix((r,u,-f)).transposed()@Matrix.Rotation(math.radians(roll),3,'Z');m=R.to_4x4();m.translation=p;o.matrix_world=m;return R

def gpu():
    """The RTX card where there is one, else this machine's processor."""
    try:
        p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();on=[d for d in p.devices if d.type=='OPTIX']
        if on:
            for d in p.devices:d.use=d.type=='OPTIX'
            bpy.context.scene.cycles.device='GPU';return on[0].name
    except Exception:pass
    return 'the processor'

def world(sky,ramp,strength):
    """Light from all round for a bake: `ramp` from below to above, times sky(maths, x, y, z)."""
    wd=bpy.data.worlds.new('w');bpy.context.scene.world=wd;wd.use_nodes=True;nt=wd.node_tree;g=nt.nodes.new('ShaderNodeTexCoord');sx=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1
    nt.links.new(g.outputs['Generated'],sx.inputs[0]);nt.links.new(sx.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0])
    def mm(op,a,b_=None):
        n=nt.nodes.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a,b_)):
            if v is None:continue
            if hasattr(v,'links'):nt.links.new(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    kk=sky(mm,*sx.outputs);vm=nt.nodes.new('ShaderNodeVectorMath');vm.operation='SCALE';nt.links.new(cr.outputs[0],vm.inputs[0]);nt.links.new(kk,vm.inputs['Scale']);nt.links.new(vm.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=strength
    e=cr.color_ramp.elements;e[0].position=ramp[0][0];e[0].color=(*ramp[0][1],1);e[1].position=ramp[-1][0];e[1].color=(*ramp[-1][1],1)
    for p,c in ramp[1:-1]:k_=e.new(p);k_.color=(*c,1)

def socket(want):
    """Bake what feeds one socket of every material in place of its look (with kind=EMIT)."""
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        nt=m.node_tree;bs=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'];o=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL']
        if not bs or not o:continue
        s=bs[0].inputs[want];e=nt.nodes.new('ShaderNodeEmission')
        if s.is_linked:nt.links.new(s.links[0].from_socket,e.inputs[0])
        else:v=s.default_value;e.inputs[0].default_value=(v,v,v,1) if isinstance(v,float) else tuple(v)[:3]+(1,)
        nt.links.new(e.outputs[0],o[0].inputs['Surface'])

def bake():
    sc=bpy.context.scene;SZ=int(A.get('size',4096));Lz=np.load(W_+'low.npz');kind=A.get('kind','COMBINED');fine=os.path.exists(W_+'detail_n.png');objs=[];apart=NS.get('APART',{})
    for n,m in MT.items():
        o=mesh(n,Lz[n+'_v'],Lz[n+'_f'],m,Lz[n+'_uv'],bend=Lz[n+'_c'] if n+'_c' in Lz.files else None,nrm=Lz[n+'_n'] if fine else None,**{k:Lz[n+'_'+k].reshape(-1,2) for k in NS.get('LAYERS',()) if n+'_'+k in Lz.files});objs.append(o)
        if not fine:o.data.set_sharp_from_angle(angle=math.radians(38))
        if apart:                                                       # what shuts over something else is baked away from it: its points are moved and remember where they were,
            q=o.data.vertices;c=np.empty(len(q)*3,np.float32);q.foreach_get('co',c);o.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',c)     # because a bake gives every object the first one's place
            q.foreach_set('co',(c.reshape(-1,3)+np.float32(apart.get(n,(0,0,0)))).ravel());o.data.update()
    for m in {id(m):m for m in MT.values()}.values() if apart else ():
        nt=m.node_tree;at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='rest'
        for l in [l for l in nt.links if l.from_node.bl_idname=='ShaderNodeTexCoord' and l.from_socket.name=='Object']:nt.links.new(at.outputs['Vector'],l.to_socket)
    IM=bpy.data.images.new('bake',SZ,SZ,float_buffer=True);IM.colorspace_settings.name='Non-Color' if kind in('NORMAL','ROUGHNESS') else 'Linear Rec.709'
    for m in {id(m):m for m in MT.values()}.values():t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=IM;m.node_tree.nodes.active=t
    world(*NS['SKIES'][NS.get('SKY') or SPEC.get('sky','held')])
    sc.render.engine='CYCLES';dev=gpu();c=sc.cycles;c.samples=int(A.get('spp',48));c.use_denoising=False;c.max_bounces=3 if (NS.get('SKY') or SPEC.get('sky'))=='gun' else 2;c.sample_clamp_indirect=4
    if A.get('f2'):socket(A['f2'].replace('_',' '))
    keep=None
    if A.get('only'):                                                                                   # some parts again, over the picture there is
        f=W_+A['out']+'.npy'
        if os.path.exists(f):keep=np.load(f).astype(np.float32)[::-1];IM.pixels.foreach_set(np.concatenate([keep,np.ones((SZ,SZ,1),np.float32)],-1).ravel())
        objs=[o for o in objs if o.name in A['only'].split(',')]
    if A.get('split')!='1' and len(objs)>1:                                                             # one thing to bake: Blender's own setting up costs 18 s a part at 4096
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:o.select_set(True)
        bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();objs=[bpy.context.view_layer.objects.active]
    for i,o in enumerate(objs):
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.object.bake(type=kind,margin=8,use_clear=i==0 and keep is None)
    a=np.empty(SZ*SZ*4,np.float32);IM.pixels.foreach_get(a);f=W_+A['out']+'.npy';np.save(f,a.reshape(SZ,SZ,4)[::-1,:,:3].astype(np.float16));return f,dev

def hands():
    if not os.path.exists(W_+'hand.npz'):print('STUDIO no hand.npz: the picture has no hand in it (kit/hand.py makes one)');return
    Hz=np.load(W_+'hand.npz')
    s=M('skin');uvn=s.n('ShaderNodeTexCoord').outputs['UV'];t=s.n('ShaderNodeTexImage',image=bpy.data.images.load(W_+'skin.png'),interpolation='Cubic');s.L(uvn,t.inputs[0]);hs=s.n('ShaderNodeHueSaturation',i_Saturation=1.02,i_Value=1.25);s.L(t.outputs[0],hs.inputs['Color']);bw=s.n('ShaderNodeRGBToBW');s.L(t.outputs[0],bw.inputs[0]);por=s.n('ShaderNodeTexVoronoi',i_Scale=30.0);s.L(s.co,por.inputs[0])
    s._base=None;s.set(Base_Color=hs.outputs[0],Roughness=s.rng(s.noise(1.6,6),.3,.7,.38,.54),Subsurface_Weight=.28,Subsurface_Radius=(1.,.34,.17),Subsurface_Scale=.15,Normal=s.bump(por.outputs[0],.18,.012,s.bump(bw.outputs[0],.35,.05)))
    k=M('leather');k._base=None;uvk=k.n('ShaderNodeTexCoord').outputs['UV'];t=k.n('ShaderNodeTexImage',image=bpy.data.images.load(W_+'leather.png'));k.L(uvk,t.inputs[0]);su=k.n('ShaderNodeSeparateXYZ');k.L(uvk,su.inputs[0]);stud=k.math('MULTIPLY',k.math('LESS_THAN',su.outputs[0],.126),k.math('GREATER_THAN',su.outputs[1],.874))
    cn=k.noise(1.0,8,.62);k.set(Base_Color=k.mix(stud,t.outputs[0],(.80,.50,.16)),Metallic=stud,Roughness=k.math('SUBTRACT',.48,k.math('MULTIPLY',stud,.24)),Normal=k.bump(cn,.5,.07))
    for n,m in(('hand',s.m),('cuff',k.m)):
        if n+'_v' not in Hz.files:continue                              # only Castlevania's hand wears the bracer
        o=mesh(n,Hz[n+'_v'],Hz[n+'_f'],m,Hz[n+'_uv'])
        if n=='hand':d=o.modifiers.new('s','SUBSURF');d.levels=d.render_levels=2

PLAIN=dict(side=(0,-1,0),other=(0,1,0),front=(.86,-.45,.24),back=(-.80,-.52,.30),top=(.02,-.25,1),eye=(-.93,.22,.42),under=(.35,-.7,-.62))
def picture():
    sc=bpy.context.scene;res=int(A.get('res',900));out=os.path.abspath(A.get('out','r.png'));CAM=NS.get('CAM',{});V=Vector
    D_=np.load(W_+('low.npz' if GAMES else 'parts.npz'));lo,hi=np.full(3,1e9),np.full(3,-1e9);only=A['only'].split(',') if A.get('only') else list(MT)
    for n,m in MT.items():
        if n not in only or n+'_v' not in D_.files:continue
        v=D_[n+'_v'];mesh(n,v,D_[n+'_f'],m,D_[n+'_uv'] if n+'_uv' in D_.files else None,bend=D_[n+'_c'] if n+'_c' in D_.files else None,nrm=D_[n+'_n'] if n+'_n' in D_.files else None,**{k:D_[n+'_'+k].reshape(-1,2) for k in NS.get('LAYERS',()) if n+'_'+k in D_.files});lo,hi=np.minimum(lo,v.min(0)),np.maximum(hi,v.max(0))
    mid=(lo+hi)/2;ext=float(max(hi-lo));plain=shot in PLAIN and shot not in CAM;st=NS.get('STAGE',{})
    if A.get('hand','0' if plain else '1')=='1':hands()
    if plain:
        if 'at' in A:mid=np.array([float(q) for q in A['at'].split(',')]);ext=float(A.get('span',6))
        d=V(PLAIN[shot]).normalized();cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
        if A.get('ortho')=='1' or shot in('side','other'):cam.data.type='ORTHO';cam.data.ortho_scale=ext*1.06
        else:cam.data.lens=85
        cam.data.clip_end=1000;cam.location=V(mid)+d*(ext*2.55);cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        world(lambda mm,x,y,z:mm('ADD',1.0,0.0),[(0,(.05,.045,.045)),(.52,(.20,.20,.22)),(1,(.55,.60,.70))],.8);sy=1 if d.y<=0 else -1
        for p,en,sz,col in(((8,-34*sy,30),26000,16,(.86,.93,1)),((-30,-22*sy,10),9000,8,(1,.80,.58)),((10,-20*sy,-30),7000,10,(1,.66,.36))):
            l=bpy.data.lights.new('l','AREA');l.energy=en*(ext/28)**2;l.size=sz*ext/28;l.color=col;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=V(mid)+V(p)*ext/28;o.rotation_euler=(V(mid)-o.location).to_track_quat('-Z','Y').to_euler()
        asp=1/float(A.get('ar',.62));h=int(res/asp);w=res;sc.view_settings.view_transform='Standard'
    else:                                                               # the Castlevania studio: a dark wall, a warm key, a cold rim
        way,at,D,roll,asp=CAM[shot][:5] if shot in CAM else ((-.42,-1,.14),tuple(mid),ext*1.95,0,.62);way,at=V(way),V(at);way.normalize()
        cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.lens=70;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.clip_start=.5;sc.collection.objects.link(cam);sc.camera=cam;R=aim(cam,at+way*D,at,roll);rt,up,bk=R.col
        cam.data.dof.use_dof=True;cam.data.dof.focus_distance=D-st.get('nearer',1.5);cam.data.dof.aperture_fstop=st.get('fstop',1.4)
        def light(d,size,pw,co,sy=None):
            q=bpy.data.lights.new('l','AREA');q.size=size*D;q.energy=pw*D*D;q.color=co
            if sy:q.shape='RECTANGLE';q.size_y=sy*D
            o=bpy.data.objects.new('l',q);sc.collection.objects.link(o);aim(o,at+(rt*d[0]+up*d[1]+bk*d[2])*D,at)
        light((-.85,.75,.70),.22,8.5,(1,.84,.66));light((1.0,.15,.45),.16,4.2,(.62,.74,1.0),1.1);light((.45,.85,-.75),.45,13,(.72,.62,1.0));light((-.9,-.35,-.65),.4,8,(1.,.42,.36));light((-.15,.1,1.1),.5,.55,(.85,.88,1));light((.35,-.1,.9),.07,1.6,(1,.97,.92),1.3)
        light((1.05,.35,.12),.55,3.2,(.80,.87,1),1.3);light((-1.1,.1,.25),.4,1.6,(1,.80,.66),1.2)
        wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.030,.026,.045,1);bg.inputs[1].default_value=1.0
        wl=M('wall');wl._base=None;nz=wl.noise(.05,8,.6);wl.set(Base_Color=wl.mix(wl.rng(nz,.3,.7),(.012,.011,.016),(.040,.036,.052)),Roughness=.75,Normal=wl.bump(wl.noise(.35,8,.65),.6,.6))
        ce=at-bk*st.get('wall',34);q=[ce+rt*x*150+up*y*150 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];mesh('wall',np.array(q),[(0,1,2),(0,2,3)],wl.m)
        if A.get('emit'):
            for o in list(bpy.data.objects):
                if o.type=='LIGHT':bpy.data.objects.remove(o)
            bg.inputs[1].default_value=0
        w,h=int(res/asp),res;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(A.get('exp',st.get('exp',.3)))
    if 'pose' in NS:NS['pose'](shot)                                    # look.py's own: open a lid, lift a stopper, let a chain hang
    sc.render.engine='CYCLES';dev=gpu();c=sc.cycles;c.samples=int(A.get('spp',48));c.max_bounces=4 if plain else 5;c.use_denoising=not plain
    if not plain:c.use_adaptive_sampling=True;c.adaptive_threshold=.025;c.sample_clamp_indirect=6;c.denoiser='OPENIMAGEDENOISE'
    sc.render.film_transparent=A.get('clear')=='1';sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=out;bpy.ops.render.render(write_still=True);return out,dev

def run(args):
    global A,W_,SPEC,shot,glow,g1,GAMES,BAKE,MT,NS
    if args.get('skip')=='1' and args.get('out') and fresh(os.path.abspath(args['job']),args):print('STUDIO kept',args.get('shot'),args['out'],flush=True);return    # asked for twice: it is here already
    t0=time.time();A=args;W_=os.path.abspath(A['job'])+'/';SPEC=json.load(open(W_+'weapon.json'));shot=A.get('shot','hero');glow=float(A.get('glow',1));g1=min(glow,1);BAKE=shot=='bake';GAMES=BAKE or A.get('low')=='1';MT={};M.all=[]
    bpy.ops.wm.read_factory_settings(use_empty=True);NS=dict(globals());exec(compile(SHELF,'shelf.py','exec'),NS)
    if os.path.exists(W_+'look.py') and A.get('look')!='0':exec(compile(open(W_+'look.py',encoding='utf-8').read(),W_+'look.py','exec'),NS)
    made={}
    for n,p in SPEC['parts'].items():                                   # a part look.py says nothing of is made of what weapon.json says, off the shelf
        if n not in MT:
            k=of_pack(p[0] if isinstance(p,(list,tuple)) else p,A.get('pack') or SPEC.get('pack','plain'))
            if k not in made:made[k]=NS['LIB'][k]()
            MT[n]=made[k]
    MT={n:MT[n] for n in SPEC['parts']}
    for x in M.all:
        if not x.bs.inputs['Normal'].is_linked and x.base:x.L(x.base,x.bs.inputs['Normal'])
    f,dev=bake() if BAKE else picture()
    json.dump(dict(marks(W_,A),made=time.strftime('%Y-%m-%d %H:%M'),parts=sha(W_+'parts.npz'),on=dev,seconds=round(time.time()-t0,1)),open(f+'.json','w'))
    print('STUDIO done',shot,A.get('out'),round(time.time()-t0,1),'s on',dev,flush=True)
    if shot!='bake' and A.get('keep')!='0':                              # every picture is kept for him (forge2/keep.py); sent to his PC alone, it has no such file and says so
        try:
            sys.path.insert(0,os.path.abspath(os.path.join(KIT,'..','..','..')));from forge2.keep import keep;keep(f,os.path.basename(os.path.normpath(W_))+' '+shot)
        except Exception as e:print('KEEP',repr(e),flush=True)

def main(argv):
    """Runs every line; a line that fails says why and the rest still run. Returns how many failed."""
    import traceback
    runs=[{}]
    for x in argv:
        if x=='/':runs.append({})
        elif '=' in x:k,v=x.split('=',1);runs[-1][k]=v
    bad=0
    for r in runs:
        r.setdefault('job',runs[0].get('job','.'))
        try:run(r)
        except Exception:traceback.print_exc();print('STUDIO FAILED',r,flush=True);bad+=1
    print('STUDIO all %d of %d'%(len(runs)-bad,len(runs)),flush=True);return bad
if __name__=='__main__':sys.exit(main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])>0)
