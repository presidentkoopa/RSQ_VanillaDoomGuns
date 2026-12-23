"""Every md2/md3 in a pk3, seen from the side and from three quarters, on one picture: a mod made of models has no sprites to look at.

python -I forge2/lookmodels.py <pk3> <out.jpg> <names wanted, regex> <names not wanted, regex>"""
import sys,zipfile,io,struct,re,numpy as np
from PIL import Image,ImageDraw
def pcx(d):
    try:return Image.open(io.BytesIO(d)).convert('RGB')
    except Exception:return None
def md2(d):
    h=struct.unpack('<17i',d[:68]);sw,sh,fs,ns,nv,nst,nt,ng,nf,os_,ost,ot,of=h[2:15]
    st=np.frombuffer(d,'<i2',nst*2,ost).reshape(-1,2)/np.array([sw,sh]);t=np.frombuffer(d,'<i2',nt*6,ot).reshape(-1,6)
    s=np.frombuffer(d,'<f4',6,of);v=np.frombuffer(d,'u1',nv*4,of+40).reshape(-1,4)[:,:3]*s[:3]+s[3:]
    sk=[d[os_+64*i:os_+64*i+64].split(b'\0')[0].decode('latin1') for i in range(ns)]
    return v[t[:,:3]],st[t[:,3:]],sk
def md3(d):
    ns=struct.unpack('<i',d[84:88])[0];o=struct.unpack('<i',d[100:104])[0];V=[];U=[]
    for _ in range(ns):
        nf,nsh,nv,nt,ot,osh,ost,oxyz,oe=struct.unpack('<9i',d[o+72:o+108])
        t=np.frombuffer(d,'<i4',nt*3,o+ot).reshape(-1,3);st=np.frombuffer(d,'<f4',nv*2,o+ost).reshape(-1,2);x=np.frombuffer(d,'<i2',nv*4,o+oxyz).reshape(-1,4)[:,:3]/64
        V.append(x[t]);U.append(st[t]);o+=oe
    return np.concatenate(V),np.concatenate(U),[]
def draw(V,U,im,yaw,W=230,H=190):
    a=np.radians(yaw);p=np.radians(18);R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);R=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])@R
    P=V.reshape(-1,3);P=P-(P.min(0)+P.max(0))/2;P=(P@R.T);k=min(W*.9/max(np.ptp(P[:,0]),1e-3),H*.9/max(np.ptp(P[:,2]),1e-3));P=(P*k).reshape(-1,3,3)
    out=np.full((H,W,3),30,np.uint8);Z=np.full((H,W),1e9)
    T=np.asarray(im) if im is not None else np.full((8,8,3),170,np.uint8)
    for q,u in zip(P,U):
        A=np.array([(x,-z) for x,y,z in q])+[W/2,H/2];x0,y0=np.floor(A.min(0)).astype(int);x1,y1=np.ceil(A.max(0)).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W-1),min(y1,H-1)
        if x1<x0 or y1<y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));e1,e2=A[1]-A[0],A[2]-A[0];D=e1[0]*e2[1]-e1[1]*e2[0]
        if abs(D)<1e-6:continue
        dx,dy=X-A[0,0],Y-A[0,1];b=(dx*e2[1]-dy*e2[0])/D;c=(dy*e1[0]-dx*e1[1])/D;w=1-b-c;m=(b>=-.01)&(c>=-.01)&(w>=-.01)
        z=w*q[0,1]+b*q[1,1]+c*q[2,1];s=Z[y0:y1+1,x0:x1+1];m&=z<s
        if not m.any():continue
        s[m]=z[m];tu=w*u[0,0]+b*u[1,0]+c*u[2,0];tv=w*u[0,1]+b*u[1,1]+c*u[2,1]
        n=np.cross(q[1]-q[0],q[2]-q[0]);l=.75+.9*abs(n[2])/(np.linalg.norm(n)+1e-9)*.6
        col=T[(tv[m]%1*T.shape[0]).astype(int)%T.shape[0],(tu[m]%1*T.shape[1]).astype(int)%T.shape[1]]
        out[y0:y1+1,x0:x1+1][m]=np.clip(col*l*1.25,0,255)
    return Image.fromarray(out)
z=zipfile.ZipFile(sys.argv[1]);N=z.namelist();low={n.lower():n for n in N};want=re.compile(sys.argv[3],re.I);skip=re.compile(sys.argv[4],re.I)
md=''.join(z.read(n).decode('latin1') for n in N if re.search(r'(?i)modeldef',n) and not n.endswith('/'))
tex={}
for b in re.findall(r'(?is)\bmodel\s+\S+\s*\{(.*?)\n\s*\}',md):
    p=(re.findall(r'(?i)path\s+"([^"]*)"',b)+[''])[0].strip('/')
    ms=dict(re.findall(r'(?i)^\s*model\s+(\d)\s+"([^"]+)"',b,re.M));ss=dict(re.findall(r'(?i)^\s*skin\s+(\d)\s+"([^"]+)"',b,re.M))
    for i,m in ms.items():
        if i in ss:tex.setdefault((p+'/'+m).lower(),(p+'/'+ss[i]).lower())
L=[n for n in N if n.lower().endswith(('.md2','.md3')) and want.search(n) and not skip.search(n)]
C=7;cw,ch=464,215;S=Image.new('RGB',(4*cw,((len(L)+3)//4)*ch),(20,20,24));dr=ImageDraw.Draw(S)
for i,n in enumerate(L):
    try:
        d=z.read(n);V,U,sk=(md2 if d[:4]==b'IDP2' else md3)(d);t=low.get(tex.get(n.lower(),''))
        if not t:
            f=n.rsplit('/',1)[0].lower();q=[k for k in low if k.startswith(f+'/') and k.endswith(('.pcx','.png','.jpg','.tga')) and k.count('/')==f.count('/')+1];b=n.rsplit('/',1)[1][:5].lower();q.sort(key=lambda k:b not in k);t=low[q[0]] if q and '/' in f else None
        im=pcx(z.read(t)) if t else None
        for j,y in enumerate((90 if 'v_' in n.lower() else 0,40)):S.paste(draw(V,U,im,y),(i%4*cw+j*232,i//4*ch))
    except Exception as e:t=repr(e)
    dr.text((i%4*cw+4,i//4*ch+198),n[7:]+'  '+str(t)[-38:],fill=(230,230,200))
S.save(sys.argv[2],quality=88);print(len(L),S.size)
