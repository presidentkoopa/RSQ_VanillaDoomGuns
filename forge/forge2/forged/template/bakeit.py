SZ=int(A.get('size',4096));Lz=np.load(W_+'low.npz')
for n in MT:
    if n in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[n])
objs=[]
want=(A['only']+','+A.get('with','')).split(',') if A.get('only') else list(MT)                     # with=<parts> keeps neighbours in the scene for their shadows; the rest are left out to save memory
for n,m in MT.items():
    if n not in want:continue
    f=Lz[n+'_f'];uv=Lz[n+'_uv'].reshape(-1,2);o=mesh(n,Lz[n+'_v'],f,m,uv);o.data.set_sharp_from_angle(angle=math.radians(38));objs.append(o)
IM=bpy.data.images.new('bake',SZ,SZ,float_buffer=True);IM.colorspace_settings.name='Linear Rec.709'
for m in {id(m):m for m in MT.values()}.values():t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=IM;m.node_tree.nodes.active=t
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;nt=wd.node_tree;g=nt.nodes.new('ShaderNodeTexCoord');sx=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1
nt.links.new(g.outputs['Generated'],sx.inputs[0]);nt.links.new(sx.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0]);
def mm(op,a,b_=None):
    n=nt.nodes.new('ShaderNodeMath');n.operation=op
    for i,v in enumerate((a,b_)):
        if v is None:continue
        if hasattr(v,'links'):nt.links.new(v,n.inputs[i])
        else:n.inputs[i].default_value=v
    return n.outputs[0]
ay,ax=mm('ABSOLUTE',sx.outputs[1]),mm('ABSOLUTE',sx.outputs[0])                  # bright from both faces, dark along the blade: round things look round
strip=mm('MULTIPLY',mm('SUBTRACT',1.0,mm('MINIMUM',mm('DIVIDE',mm('ABSOLUTE',mm('SUBTRACT',ax,.40)),.13),1.0)),mm('GREATER_THAN',ay,.2))
kk=mm('ADD',mm('ADD',.20,mm('MULTIPLY',mm('POWER',ay,1.6),.80)),mm('MULTIPLY',strip,1.5))
kk=mm('MULTIPLY',kk,mm('SUBTRACT',1.0,mm('MULTIPLY',sx.outputs[0],.60)))                 # and brighter from the left, as the sprite is lit: one bevel bright, one in shade
vm=nt.nodes.new('ShaderNodeVectorMath');vm.operation='SCALE';nt.links.new(cr.outputs[0],vm.inputs[0]);nt.links.new(kk,vm.inputs['Scale']);nt.links.new(vm.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=1.05
e=cr.color_ramp.elements;e[0].position=0;e[0].color=(.10,.08,.13,1);e[1].position=1;e[1].color=(1.35,1.22,1.1,1)
for p,cc in((.36,(.16,.14,.21,1)),(.47,(.60,.58,.68,1)),(.55,(.95,.94,1.0,1)),(.66,(.36,.34,.44,1))):k_=e.new(p);k_.color=cc
loaded=False
if A.get('only'):                                                                  # bake some parts again over the picture we have (one part a run survives a crowded machine)
    if os.path.exists(W_+A['out']+'.npy'):old=np.load(W_+A['out']+'.npy').astype(np.float32)[::-1];IM.pixels.foreach_set(np.concatenate([old,np.ones((SZ,SZ,1),np.float32)],-1).ravel());loaded=True
    objs=[o for o in objs if o.name in A['only'].split(',')]
sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.cycles.sample_clamp_indirect=4
bpy.ops.object.select_all(action='DESELECT')
for i,o in enumerate(objs):
    t0=time.time();bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type=A.get('kind','COMBINED'),margin=8,use_clear=(i==0 and not loaded));print(o.name,round(time.time()-t0,1),'s',flush=True)
a=np.empty(SZ*SZ*4,np.float32);IM.pixels.foreach_get(a);np.save(W_+A['out']+'.npy',a.reshape(SZ,SZ,4)[::-1,:,:3].astype(np.float16))
