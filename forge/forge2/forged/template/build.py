import sys,time,math,os
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np,cv2
from design import *
from skimage.measure import marching_cubes
t0=time.time()
def solid(ha,hb,dy=.1,q=2):                                                     # a closed solid from a front and a back height map
    dn=lambda a:cv2.resize(a.astype(np.float32),(W//q,H//q),interpolation=cv2.INTER_AREA)
    a,b=dn(ha),dn(hb);ys=np.arange(-math.ceil(ha.max()/dy)-1,math.ceil(hb.max()/dy)+2)*dy;iy,ix=np.nonzero(np.maximum(a,b)>0);j0,j1,i0,i1=max(iy.min()-2,0),iy.max()+3,max(ix.min()-2,0),ix.max()+3
    a,b=a[j0:j1,i0:i1],b[j0:j1,i0:i1];F_=np.stack([(a if y<0 else b if y>0 else (a+b)/2)-abs(y) for y in ys],1)
    v,f,_,_=marching_cubes(np.pad(F_,((1,1),(0,0),(1,1)),constant_values=-.1),0)
    s=q/S;return np.c_[(v[:,2]-1+i0+.5)*s+X0,v[:,1]*dy+ys[0],(v[:,0]-1+j0+.5)*s+Z0].astype(np.float32),f[:,::-1].astype(np.int32)
P={}
cut=lambda a:np.where(Z>10.35,a,-.05)                                           # the tang is inside the guard: no need to carry it
P['blade']=solid(cut(b1),cut(b2),.05);print('blade',len(P['blade'][1]),time.time()-t0,flush=True)
P['guard']=solid(gh,gh,.1);P['pommel']=solid(ph,ph,.08)
def turned(prof,n=160,fn=None,cx=0,ey=1.0):
    prof=np.array(prof,float);th=np.linspace(0,2*np.pi,n,endpoint=False);z_=prof[:,0][:,None];r_=prof[:,1][:,None]+(fn(z_,th[None]) if fn else 0)*np.ones((1,n))
    v=np.stack([cx+r_*np.cos(th),r_*np.sin(th)*ey,np.broadcast_to(z_,r_.shape)],-1).reshape(-1,3);m=len(prof);i=np.arange(m-1)[:,None]*n;k=np.arange(n)[None];k2=(k+1)%n
    fs=np.stack([i+k,i+k2,i+n+k2,i+n+k],-1).reshape(-1,4);return v.astype(np.float32),np.concatenate([fs[:,[0,1,2]],fs[:,[0,2,3]]]).astype(np.int32)
# ---- the grip: leather over a wooden core, bound with two ropes of twisted silver wire laid side by side, twisted opposite ways
GA,GB_=.78,7.74;PITCH=1.0;BAND=.165                                             # the wire's share of each turn, either side of its middle
rg=lambda z_:1.13+.10*np.sin(np.clip((z_-GA)/(GB_-GA),0,1)*np.pi)**.8          # a slight barrel
def leather(z_,t):
    u=(z_/PITCH-t/(2*np.pi))%1.0;v=np.abs(u-.5);w=np.clip((v-BAND)/(.5-BAND),0,1)
    return np.where(v<BAND,-.025,.062*np.sin(np.pi*w)**.55-.004)+.006*np.sin(t*37+z_*9)*np.sin(z_*31-t*5)*(v>BAND)
P['grip']=turned([(z_,rg(z_)) for z_ in np.linspace(GA,GB_,400)],240,leather)
def rope(off,hand,a=.036,r=.036,tp=.30,ds=.036,sides=6):                        # two strands twisted round each other, wound up the grip
    z0,z1=GA+.12,GB_-.12;th=np.linspace(0,1,4000);zc=z0+(z1-z0)*th;ang=2*np.pi*(zc+off-.5*PITCH)/PITCH
    R=rg(zc)-.025+a+r*.9;C=np.c_[R*np.cos(ang),R*np.sin(ang),zc];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];n=int(s[-1]/ds);si=np.linspace(0,s[-1],n)
    C=np.c_[[np.interp(si,s,C[:,k]) for k in range(3)]].T;T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.c_[C[:,0],C[:,1],0*si];N/=np.linalg.norm(N,axis=1)[:,None];B=np.cross(T,N)
    out=[]
    for k in(0,1):
        ph_=hand*2*np.pi*si/tp+k*np.pi;c=C+a*(np.cos(ph_)[:,None]*N+np.sin(ph_)[:,None]*B);b_=np.linspace(0,2*np.pi,sides,endpoint=False)
        # the strand's own frame: keep N,B (the twist is slow next to the tube), good enough for a wire
        v=(c[:,None]+r*(np.cos(b_)[None,:,None]*N[:,None]+np.sin(b_)[None,:,None]*B[:,None])).reshape(-1,3);i=np.arange(n-1)[:,None]*sides;j=np.arange(sides)[None];j2=(j+1)%sides
        fs=np.stack([i+j,i+j2,i+sides+j2,i+sides+j],-1).reshape(-1,4);out.append((v.astype(np.float32),np.concatenate([fs[:,[0,1,2]],fs[:,[0,2,3]]]).astype(np.int32)))
    return out
def join(L_):
    o=0;V=[];F_=[]
    for v,f in L_:V.append(v);F_.append(f+o);o+=len(v)
    return np.concatenate(V),np.concatenate(F_)
P['wire']=join(rope(-.075,1)+rope(.075,-1))
# ---- silver collars at either end of the grip, and the nut the tang is peened over
def band(z0,z1,r,ri):
    a=np.linspace(0,math.pi,11);w=.11
    return [(z0,ri),(z0,r),*[(z0+w-w*math.cos(k),r+w*math.sin(k)) for k in a],(z0+2.4*w,r-.02),(z1-2.4*w,r-.02),*[(z1-w-w*math.cos(k),r+w*math.sin(k)) for k in a],(z1,r),(z1,ri)]
crosses=lambda z0,z1,n_=8:(lambda z_,t:-.04*((np.abs(z_-(z0+z1)/2)<(z1-z0)*.24)&((np.abs(((t*n_/(2*np.pi))%1)-.5)<.06)|(np.abs(z_-(z0+z1)/2-.02)<.04)&(np.abs(((t*n_/(2*np.pi))%1)-.5)<.19))))
rope_=lambda z0,z1:(lambda z_,t:.022*np.sin(t*26+(z_-z0)*30)*(np.abs(z_-(z0+z1)/2)<(z1-z0)*.26))      # a twisted moulding
dense=lambda p_:[tuple(x) for a,b in zip(p_,p_[1:]) for x in np.linspace(a,b,max(2,int(np.hypot(*np.subtract(b,a))/.03)),endpoint=False)]+[p_[-1]]
P['band0']=turned(dense(band(7.50,8.40,1.36,.6)),220,crosses(7.50,8.40))
P['band1']=turned(dense(band(.22,.95,1.24,.5)),220,rope_(.22,.95))
P['nut']=turned(dense([(PC-PR+.10,.40),(PC-PR-.02,.42),(PC-PR-.10,.36),(PC-PR-.16,.36),(PC-PR-.22,.27),(PC-PR-.34,.24),(PC-PR-.42,.15),(PC-PR-.45,.01)]),48,lambda z_,t:-.03*(np.cos(t*6)>.55)*(z_>PC-PR-.18))
for k_,(v,f) in list(P.items()):                                                # everything the right way out
    a=v[f].astype(float)-v.mean(0);vol=np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()
    if vol<0:P[k_]=(v,f[:,::-1])
np.savez('parts.npz',**{k_+'_v':v for k_,(v,f) in P.items()},**{k_+'_f':f for k_,(v,f) in P.items()})
b=lambda n,*a:cv2.imwrite(n,(np.clip(np.dstack(a[::-1]),0,1)*255).astype(np.uint8)[::-1])
o=np.zeros_like(grind)
b('bm1.png',grind,bg1,fuller);b('bm2.png',grind,bg2,fuller);b('bm3.png',hamon,np.clip(dE/1.0,0,1),L1);b('bm4.png',L2,o,o)
b('gm1.png',ggrind,ggroove,gpanel);b('gm2.png',gglass,np.clip(glead,0,1),np.clip(GD/1.0,0,1));b('pm1.png',o,o,o);b('pm2.png',pglass,np.clip(plead,0,1),np.clip((PR-pr)/1.0,0,1))
n_={k_:len(f) for k_,(v,f) in P.items()};print(n_,sum(n_.values()),'%.0fs'%(time.time()-t0))
for k_,(v,f) in P.items():print(k_,v.min(0).round(2),v.max(0).round(2))
