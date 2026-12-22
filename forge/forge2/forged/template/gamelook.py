# exactly what the game draws: the baked picture at full light, nothing added
import bpy,sys,os,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from mathutils import Vector as V,Matrix
A=dict(x.split('=') for x in sys.argv[1:]);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;Z=np.load(HERE+'low.npz')
def mat(p):
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);e=nt.nodes.new('ShaderNodeEmission');nt.links.new(t.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]);return m
def mesh(n,v,f,uv,m):
    me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(v).tolist(),[],np.asarray(f).tolist());u=np.array(uv,np.float32).reshape(-1,2);u[:,1]=1-u[:,1];me.uv_layers.new().data.foreach_set('uv',u.ravel());me.materials.append(m);o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
m=mat(A['tex'])
for k in Z.files:
    if k.endswith('_v'):n=k[:-2];mesh(n,Z[k],Z[n+'_f'],Z[n+'_uv'],m)
if A.get('hand','1')=='1':
    H=np.load(HERE+'hand.npz');R=A.get('models',HERE+'../../vr/pk3/models/rscv/')      # the game's own hand pictures; models=<folder> to point elsewhere
    if os.path.exists(R+A.get('name','dagger')+'_hand.png'):mesh('hand',H['hand_v'],H['hand_f'],H['hand_uv'],mat(R+A.get('name','dagger')+'_hand.png'));mesh('cuff',H['cuff_v'],H['cuff_f'],H['cuff_uv'],mat(R+'cuff.png'))
C=dict(side=(V((-.42,-1,.12)),V((-1.5,0,12.8)),76,0),other=(V((.3,1,.12)),V((-1.5,0,12.8)),76,0),eye=(V((-1.0,-.35,.35)),V((-1,0,12.5)),72,0),close=(V((-.3,-1,.15)),V((0,0,14.5)),36,0),tip=(V((.25,1,.1)),V((0,0,21.5)),36,0))[A['shot']]
w,at,D,ro=C;f=-w.normalized();r=f.cross(V((0,0,1))).normalized();u=r.cross(f);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.lens=70;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;q=Matrix((r,u,-f)).transposed().to_4x4();q.translation=at-f*D;cam.matrix_world=q;sc.collection.objects.link(cam);sc.camera=cam
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.02,.022,.03,1)
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.view_settings.view_transform='Standard';sc.render.resolution_x=int(A.get('w',700));sc.render.resolution_y=int(A.get('h',900));sc.render.filepath=HERE+A['out'];bpy.ops.render.render(write_still=True)
