import bpy,sys,math,numpy as np,time,os
from mathutils import Vector,Matrix
A=dict(x.split('=') for x in sys.argv[1:]);shot=A.get('shot','hero');glow=float(A.get('glow',1));res=int(A.get('res',700));spp=int(A.get('spp',48));out=A.get('out','r.png');withhand=A.get('hand','1')=='1' and A.get('shot','hero') not in('bake','low')
W_=os.path.dirname(os.path.abspath(__file__))+'/';X0,X1,Z0,Z1=-4.6,4.6,-3.2,29.6;c=0.0
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
Pz=np.load(W_+'parts.npz') if shot!='bake' else None                      # the bake needs only low.npz and the mask pictures
def mesh(n,v,f,mat,uv=None,smooth=True):
    me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());me.loops.add(len(f)*3);me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);me.polygons.foreach_set('use_smooth',np.full(len(f),smooth))
    if uv is not None:u=me.uv_layers.new();q=np.array(uv,np.float32);q[:,1]=1-q[:,1];u.data.foreach_set('uv',q.ravel())
    me.update();me.validate();me.materials.append(mat);o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);return o
class M:
    def __init__(s,name):s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.nt=s.m.node_tree;s.bs=s.nt.nodes['Principled BSDF'];s.co=s.n('ShaderNodeTexCoord').outputs['Object']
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
        n=s.n('ShaderNodeBump',i_Strength=st,i_Distance=d);s.L(h,n.inputs['Height'])
        if nrm:s.L(nrm,n.inputs['Normal'])
        return n.outputs[0]
    def edge(s,r=.06):                                                  # where a rim has been rubbed bright
        g=s.n('ShaderNodeNewGeometry');b=s.n('ShaderNodeBevel',samples=6);b.inputs[0].default_value=r;d=s.n('ShaderNodeVectorMath',operation='DOT_PRODUCT');s.L(b.outputs[0],d.inputs[0]);s.L(g.outputs['Normal'],d.inputs[1]);return s.rng(d.outputs['Value'],.99,.90)
def board(m):                                                       # where on the drawing board this point of the surface is
    sp=m.n('ShaderNodeSeparateXYZ');m.L(m.co,sp.inputs[0]);cm=m.n('ShaderNodeCombineXYZ');m.L(m.rng(sp.outputs[0],X0,X1),cm.inputs[0]);m.L(m.rng(sp.outputs[2],Z0,Z1),cm.inputs[1]);return sp.outputs,cm.outputs[0]
def im(m,uv,f):t=m.n('ShaderNodeTexImage',image=bpy.data.images.load(W_+f),interpolation='Cubic');t.image.colorspace_settings.name='Non-Color';m.L(uv,t.inputs[0]);q=m.n('ShaderNodeSeparateColor');m.L(t.outputs[0],q.inputs[0]);return q.outputs
g1=min(glow,1);HOT,VIO=(1.0,.004,.12),(.13,.008,1.0)
inlay=tuple((1-g1)*a+g1*b for a,b in zip((.90,.93,.96),(.16,.02,.42)))
# ---- the blade: bright cold steel, a blued fuller, silver edges with a temper line
h=M('blade');sp,uv=board(h);a1,a2,a3=im(h,uv,'bm1.png'),im(h,uv,'bm2.png'),im(h,uv,'bm3.png');side=h.math('GREATER_THAN',sp[1],0.0)
gro=h.math('ADD',h.math('MULTIPLY',a1[1],h.math('SUBTRACT',1.0,side)),h.math('MULTIPLY',a2[1],side));grind,ful,ham,dE=a1[0],a1[2],a3[0],a3[1]
warp=h.noise(.30,4,.5,dist=1.0);wave=h.math('SINE',h.math('ADD',h.math('MULTIPLY',warp,46.0),h.math('MULTIPLY',sp[2],5.0)))        # the folds, faint under the polish
mott=h.noise(1.4,7,.6);lng=h.noise(1.0,3,.6,stretch=(30,30,.8));crs=h.noise(1.0,3,.6,stretch=(1.6,30,30))
flat=h.mix(h.rng(wave,-.2,.6),(.34,.52,.54),(.52,.72,.73));flat=h.mix(h.rng(lng,.3,.7),flat,(.66,.83,.83))
hard=h.mix(h.rng(crs,.3,.7),(.82,.86,.89),(.94,.96,.98));soft_=h.mix(h.rng(crs,.3,.7),(.46,.55,.60),(.60,.69,.74));silver=h.mix(ham,hard,soft_)
blue=h.mix(h.rng(h.noise(2.6,6),.3,.75),(.010,.034,.052),(.030,.085,.115))
col=h.mix(ful,flat,blue);col=h.mix(grind,col,silver)
if shot=='bake':a4=im(h,uv,'bm4.png');lit=h.math('ADD',h.math('MULTIPLY',a3[2],h.math('SUBTRACT',1.0,side)),h.math('MULTIPLY',a4[0],side));col=h.mix(h.rng(lit,0,1,.50,1.0),(0,0,0),col)     # the picture carries its own light: left facets bright, right in shade, as the sprite
col=h.mix(gro,col,inlay)
ao=h.n('ShaderNodeAmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.3;col=h.mix(h.rng(ao.outputs['AO'],.25,.8),(.010,.014,.018),col)
rgh=h.math('ADD',h.math('MULTIPLY',h.rng(lng,.3,.7,.27,.40),h.math('SUBTRACT',1.0,grind)),h.math('MULTIPLY',h.mix(ham,(.40,.40,.40),(.20,.20,.20)),grind))
rgh=h.math('ADD',rgh,h.math('MULTIPLY',ful,.12))
h.set(Base_Color=col,Metallic=1.0,Roughness=rgh,Normal=h.bump(h.math('ADD',h.math('MULTIPLY',crs,grind),h.math('MULTIPLY',lng,h.math('SUBTRACT',1.0,grind))),.02,.01),Anisotropic=.4)
h.set(Emission_Color=h.mix(h.rng(sp[2],13.6,24.6),HOT,VIO),Emission_Strength=h.math('MULTIPLY',gro,4.4*glow))
# ---- forged purple-black steel with silver edges, engraving and glass: the guard and the pommel
def forged(name,f1,f2,zlo,zhi,wavek=34.0):
    m=M(name);sp,uv=board(m);a1,a2=im(m,uv,f1),im(m,uv,f2);grind,gro,pan=a1;gls,lead,dF=a2
    warp=m.noise(.34,4,.5,dist=1.2);wave=m.math('SINE',m.math('ADD',m.math('MULTIPLY',warp,62.0),m.math('MULTIPLY',dF,wavek)));dam=m.rng(wave,-.35,.45);mott=m.noise(1.3,7,.6)
    worn=m.math('MULTIPLY',m.edge(.07),.0 if shot=='bake' else 1.0)
    fg=m.mix(dam,(.045,.014,.085),(.30,.13,.44));fg=m.mix(m.rng(mott,.35,.75),fg,(.055,.028,.085))
    indigo=m.mix(m.rng(m.noise(4.2,6),.3,.75),(.018,.012,.085),(.050,.034,.19))
    scr=m.noise(1.0,3,.6,stretch=(34.0,2.2,2.2));silver=m.mix(m.rng(scr,.3,.7),(.84,.85,.89),(.95,.96,.98))
    col=m.mix(pan,fg,indigo);col=m.mix(m.math('MULTIPLY',worn,m.rng(mott,.3,.6),True),col,(.74,.70,.80));col=m.mix(lead,col,(.70,.68,.74));col=m.mix(grind,col,silver)
    col=m.mix(gro,col,inlay);col=m.mix(gls,col,(.10,.01,.16))
    ao=m.n('ShaderNodeAmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.4;col=m.mix(m.rng(ao.outputs['AO'],.25,.85),(.012,.008,.016),col)
    rgh=m.math('ADD',m.math('MULTIPLY',m.rng(mott,.3,.7,.17,.36),m.math('SUBTRACT',1.0,grind)),m.math('MULTIPLY',m.rng(scr,.3,.7,.17,.25),grind))
    m.set(Base_Color=col,Metallic=m.math('SUBTRACT',1.0,gls),Roughness=m.math('MULTIPLY',rgh,m.math('SUBTRACT',1.0,m.math('MULTIPLY',gls,.7))))
    m.set(Normal=m.bump(m.math('MULTIPLY',mott,m.math('SUBTRACT',1.0,m.math('MAXIMUM',grind,gls))),.10,.04))
    ec=m.mix(m.rng(sp[2],zlo,zhi),HOT,VIO);sw=m.noise(2.4,4,.6,dist=2.0)
    es=m.math('ADD',m.math('MULTIPLY',gro,3.6*glow),m.math('MULTIPLY',gls,m.rng(sw,.3,.7,.30+.6*glow,.8+2.9*glow)));m.set(Emission_Color=ec,Emission_Strength=es);return m.m
guard=forged('guard','gm1.png','gm2.png',8.95,10.25);pommel=forged('pommel','pm1.png','pm2.png',-1.75,-.30,22.0)
def metal(n,base,dark,r0,r1,wear=(.95,.94,.92)):
    m=M(n);ns=m.noise(2.2,7,.6);a=m.n('ShaderNodeAmbientOcclusion',samples=6);a.inputs['Distance'].default_value=.35;co=m.mix(m.rng(ns,.3,.75),base,tuple(x*.62 for x in base));co=m.mix(m.edge(.05),co,wear);co=m.mix(m.rng(a.outputs['AO'],.3,.85),dark,co)
    m.set(Base_Color=co,Metallic=1.0,Roughness=m.rng(ns,.3,.7,r0,r1),Normal=m.bump(ns,.12,.03));return m.m
steel=metal('steel',(.60,.60,.64),(.02,.02,.025),.16,.36);iron=metal('iron',(.30,.26,.36),(.012,.010,.016),.26,.46,(.80,.78,.85));sil=metal('silver',(.86,.84,.80),(.05,.04,.035),.12,.30)
l=M('wrap');ln_=l.noise(1.6,8,.6);vo=l.n('ShaderNodeTexVoronoi',i_Scale=9.0,feature='DISTANCE_TO_EDGE');l.L(l.co,vo.inputs[0]);cr=l.rng(vo.outputs[0],0,.08);a=l.n('ShaderNodeAmbientOcclusion',samples=6);a.inputs['Distance'].default_value=.3
co=l.mix(l.rng(ln_,.3,.72),(.010,.008,.009),(.050,.040,.042));co=l.mix(l.math('MULTIPLY',l.edge(.07),.75),co,(.17,.125,.10));co=l.mix(l.rng(a.outputs['AO'],.35,.9),(.003,.002,.002),co);l.set(Base_Color=co,Roughness=l.rng(ln_,.3,.7,.34,.58),Normal=l.bump(cr,.22,.025,l.bump(ln_,.3,.06)))
MT=dict(blade=h.m,guard=guard,pommel=pommel,grip=l.m,wire=sil,band0=sil,band1=sil,nut=steel)
for n,m in MT.items():
    if shot!='bake':mesh(n,Pz[n+'_v'],Pz[n+'_f'],m)                # the bake only needs the game mesh: spare the memory
if withhand:
    Hz=np.load(W_+'hand.npz')
    s=M('skin');uvn=s.n('ShaderNodeTexCoord').outputs['UV'];t=s.n('ShaderNodeTexImage',image=bpy.data.images.load(W_+'skin.png'),interpolation='Cubic');s.L(uvn,t.inputs[0]);hs=s.n('ShaderNodeHueSaturation',i_Saturation=1.02,i_Value=1.25);s.L(t.outputs[0],hs.inputs['Color']);bw=s.n('ShaderNodeRGBToBW');s.L(t.outputs[0],bw.inputs[0]);por=s.n('ShaderNodeTexVoronoi',i_Scale=30.0);s.L(s.co,por.inputs[0])
    s.set(Base_Color=hs.outputs[0],Roughness=s.rng(s.noise(1.6,6),.3,.7,.38,.54),Subsurface_Weight=.28,Subsurface_Radius=(1.,.34,.17),Subsurface_Scale=.15,Normal=s.bump(por.outputs[0],.18,.012,s.bump(bw.outputs[0],.35,.05)))
    k=M('leather');uvk=k.n('ShaderNodeTexCoord').outputs['UV'];t=k.n('ShaderNodeTexImage',image=bpy.data.images.load(W_+'leather.png'));k.L(uvk,t.inputs[0]);su=k.n('ShaderNodeSeparateXYZ');k.L(uvk,su.inputs[0]);stud=k.math('MULTIPLY',k.math('LESS_THAN',su.outputs[0],.126),k.math('GREATER_THAN',su.outputs[1],.874))
    cn=k.noise(1.0,8,.62);k.set(Base_Color=k.mix(stud,t.outputs[0],(.80,.50,.16)),Metallic=stud,Roughness=k.math('SUBTRACT',.48,k.math('MULTIPLY',stud,.24)),Normal=k.bump(cn,.5,.07))
    for n,m in(('hand',s.m),('cuff',k.m)):
        o=mesh(n,Hz[n+'_v'],Hz[n+'_f'],m,Hz[n+'_uv'])
        if n=='hand':d=o.modifiers.new('s','SUBSURF');d.levels=d.render_levels=2
if shot=='low':exec(open(W_+'lowmesh.py').read());sys.exit()
if shot=='bake':exec(open(W_+'bakeit.py').read());sys.exit()
# ---- the picture
V=Vector;CAM=dict(hero=(V((-.42,-1,.14)),V((-1.6,0,12.6)),60,28,1.25),back=(V((.36,1,.14)),V((-1.6,0,12.6)),60,-28,1.25),blade=(V((-.30,-1,.22)),V((0,0,18.6)),17,90,.38),hilt=(V((-.55,-1,.02)),V((-.2,0,5.2)),40,-18,1.0),eye=(V((-1.0,-.42,.52)),V((-.5,0,13)),64,-6,1.0),bare=(V((-.36,-1,.16)),V((0,0,13.0)),74,-58,.62))
way,at,D,roll,asp=CAM[shot];way.normalize()
print_=1
def aim(o,p,at,roll=0):
    f=(at-p).normalized();r=f.cross(V((0,0,1))).normalized();u=r.cross(f);R=Matrix((r,u,-f)).transposed()@Matrix.Rotation(math.radians(roll),3,'Z');m=R.to_4x4();m.translation=p;o.matrix_world=m;return R
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.lens=70;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.clip_start=.5;sc.collection.objects.link(cam);sc.camera=cam;R=aim(cam,at+way*D,at,roll);rt,up,bk=R.col
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=D-1.5;cam.data.dof.aperture_fstop=1.4
def light(d,size,pw,co,sy=None):
    q=bpy.data.lights.new('l','AREA');q.size=size*D;q.energy=pw*D*D;q.color=co
    if sy:q.shape='RECTANGLE';q.size_y=sy*D
    o=bpy.data.objects.new('l',q);sc.collection.objects.link(o);aim(o,at+(rt*d[0]+up*d[1]+bk*d[2])*D,at)
light((-.85,.75,.70),.22,8.5,(1,.84,.66));light((1.0,.15,.45),.16,4.2,(.62,.74,1.0),1.1);light((.45,.85,-.75),.45,13,(.72,.62,1.0));light((-.9,-.35,-.65),.4,8,(1.,.42,.36));light((-.15,.1,1.1),.5,.55,(.85,.88,1));light((.35,-.1,.9),.07,1.6,(1,.97,.92),1.3)
light((1.05,.35,.12),.55,3.2,(.80,.87,1),1.3);light((-1.1,.1,.25),.4,1.6,(1,.80,.66),1.2)
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;nt=wd.node_tree;bg=nt.nodes['Background'];bg.inputs[0].default_value=(.030,.026,.045,1);bg.inputs[1].default_value=1.0
# behind it: a dark wall that the window's light falls on
wl=M('wall');nz=wl.noise(.05,8,.6);wl.set(Base_Color=wl.mix(wl.rng(nz,.3,.7),(.012,.011,.016),(.040,.036,.052)),Roughness=.75,Normal=wl.bump(wl.noise(.35,8,.65),.6,.6))
ce=at-bk*34;q=[ce+rt*x*150+up*y*150 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];mesh('wall',np.array(q),[(0,1,2),(0,2,3)],wl.m)
if A.get('emit'):
    for o in list(bpy.data.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o)
    bg.inputs[1].default_value=0
sc.render.engine='CYCLES';c_=sc.cycles;c_.samples=spp;c_.use_adaptive_sampling=True;c_.adaptive_threshold=.025;c_.max_bounces=5;c_.sample_clamp_indirect=6;c_.use_denoising=True;c_.denoiser='OPENIMAGEDENOISE'
sc.render.resolution_x=int(res/asp);sc.render.resolution_y=res;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(A.get('exp',.3))
sc.render.filepath=os.path.abspath(out);t0=time.time();bpy.ops.render.render(write_still=True);print('render',shot,round(time.time()-t0),'s')
