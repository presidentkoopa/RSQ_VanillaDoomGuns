# the game's dagger: real carved geometry, unwrapped by rule. Run by render.py shot=low
BUD=dict(blade=150000,guard=80000,pommel=26000,grip=30000,wire=10**9,band0=7000,band1=6000,nut=1200)
TEX=26.4;Q=1/TEX;O={}                                                    # 26.4 cm of surface across the picture: 78 dots a cm at 2048
def tri(o,n):
    d=o.modifiers.new('d','DECIMATE');d.ratio=min(1,n/len(o.data.polygons));d.use_collapse_triangulate=True;me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
    v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);f=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',f);return v.reshape(-1,3),f.reshape(-1,3)
# flat things: seen straight on, front face then back face (the back mirrored, so the picture reads as the eye does)
FLAT=dict(blade=(-2.05,2.05,10.2,29.05,(.15,.15),(4.40,.15)),guard=(-4.15,4.15,8.15,12.95,(8.70,.15),(8.70,5.10)),pommel=(-1.38,1.38,-2.42,.88,(17.20,.15),(20.10,.15)))
# turned things: unrolled.  x, y, width, height on the picture; from z to z
SHELF=dict(grip=(8.70,10.10,8.3,7.0,.76,0,7.76),wire=(17.20,10.10,8.3,7.0,.76,0,7.76),band0=(8.70,17.30,8.3,1.0,7.48,0,8.42),band1=(8.70,18.50,8.3,.85,.20,0,.97),nut=(21.0,17.30,3.0,.75,-2.80,0,-2.20))
for n in MT:
    o=bpy.data.objects[n];v,f=tri(o,BUD[n]);p=v[f];nn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    if n in FLAT:
        xa,xb,za,zb,(fx,fy),(bx,by)=FLAT[n];s=nn[:,1]>0;uv=np.stack([(p[...,0]-xa)+fx,(p[...,2]-za)+fy],-1);uv[s]=np.stack([(xb-p[s][...,0])+bx,(p[s][...,2]-za)+by],-1)
    else:
        x,y,w_,h_,za,_,zb=SHELF[n];th=np.arctan2(p[...,1],p[...,0]-c)/(2*np.pi)%1.0;far=(th.max(1)-th.min(1))>.5;th[far]=np.where(th[far]<.5,th[far]+1,th[far]);th=th/1.03;uv=np.stack([x+th*w_,y+(p[...,2]-za)/(zb-za)*h_],-1)
    O[n]=(v,f,uv*Q);print(n,len(f),uv.reshape(-1,2).min(0).round(2),uv.reshape(-1,2).max(0).round(2),flush=True)
Z_={}
for n,(v,f,uv) in O.items():
    me=bpy.data.objects[n].data
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));me.set_sharp_from_angle(angle=math.radians(38));cn=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',cn)
    Z_[n+'_v'],Z_[n+'_f'],Z_[n+'_uv'],Z_[n+'_n']=v,f,uv.astype(np.float32),cn.reshape(-1,3,3)
np.savez(W_+'low.npz',**Z_);print('all',sum(len(Z_[n+'_f']) for n in MT))
