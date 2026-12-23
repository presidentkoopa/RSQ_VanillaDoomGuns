import sys, math, numpy as np, cv2, os
sys.path.insert(0,'/home/claude/forge2')
from PIL import Image, ImageDraw, ImageFont
from forge2 import view, mesh
M='/tmp/whole/pk3/models/vdvr/'; W,H=1000,720; FOV=46
F=lambda s,w=500,wd=75:(lambda f:(f.set_variation_by_axes([wd,w]) if 0 else f.set_variation_by_axes([w,wd]),f)[1])(ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf',s))
KEEP=dict(shotgun=(5.508,0,2.375),pistol=(3.142,0,3.042),plasma=(2.994,0,5.597))
CAM=dict(shotgun=((-34,15,27),(17,1.5,1)),pistol=((-25,9.5,17),(4,.6,.5)),plasma=((-34,17,33),(19,1.5,6)))
def base(g):
    f='/tmp/holo/%s.png'%g
    if os.path.exists(f): return cv2.imread(f)
    t=np.asarray(Image.open(M+g+'.png').convert('RGB')); ms=[]
    for p in ('body','charge','bolt','lever','mag','spin','trigger','tube','hull'):
        q=M+'%s_%s.md3'%(g,p)
        if not os.path.exists(q) or (g=='shotgun' and p in('mag','hull')): continue
        for n,v,tr,uv in mesh.read_md3(q): ms.append((v.astype(float),tr,uv,t,None))
    ht=np.asarray(Image.open('/tmp/whole/work/%s/hand_main.png'%g).convert('RGB'))
    for n,v,tr,uv in mesh.read_md3('/tmp/whole/work/%s/hand_main.md3'%g): ms.append((v+np.array(KEEP[g]),tr,uv,ht,None))
    e,l=CAM[g]; im=np.asarray(view.draw(ms,e,l,size=(W,H),fov=FOV,over=2,bg=(20,22,27))).astype(np.uint8)[...,::-1].copy()
    cv2.imwrite(f,im); return im
def proj(g,P):
    e,l=map(np.array,CAM[g]); e=e.astype(float); f=(l-e)/np.linalg.norm(l-e); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); k=(H/2)/math.tan(math.radians(FOV)/2)
    c=(np.atleast_2d(P)-e)@np.array([r,u,f]).T; return np.c_[W/2+c[:,0]*k/c[:,2],H/2-c[:,1]*k/c[:,2]].astype(np.float32), r,u
def put(im,g,tex,C,R,U,col,boost=1.0):
    """tex: L mask; C centre, R/U full width/height vectors in cm"""
    C,R,U=[np.array(x,float) for x in(C,R,U)]; h,w=tex.shape
    q,_,_=proj(g,np.array([C-R/2+U/2,C+R/2+U/2,C+R/2-U/2,C-R/2-U/2]))
    A=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q)
    m=cv2.warpPerspective(tex,A,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255*boost
    s=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA); gl=cv2.resize(cv2.GaussianBlur(s,(0,0),3)*.75+cv2.GaussianBlur(s,(0,0),10)*.7,(W,H))
    c=np.float32(col)[::-1]; o=im.astype(np.float32)+(m[...,None]*(c*.72+80)+gl[...,None]*c*.62); return np.clip(o,0,255).astype(np.uint8)
def T(w,h): i=Image.new('L',(w,h),0); return i,ImageDraw.Draw(i)
CY,AM,RD=(90,215,235),(255,170,50),(255,60,40)
def scan(i): a=np.array(i).astype(np.float32); a[::6]*=.62; a[1::6]*=.8; return a.astype(np.uint8)
def shell(d,x,y,w,h,on):
    if on: d.rounded_rectangle((x,y,x+w,y+h*.70),w*.18,fill=205); d.rectangle((x-w*.08,y+h*.76,x+w*1.08,y+h),fill=255)
    else: d.rounded_rectangle((x,y,x+w,y+h*.70),w*.18,outline=95,width=3); d.rectangle((x-w*.08,y+h*.76,x+w*1.08,y+h),outline=95,width=3)
def bullet(d,x,y,w,h,on):
    p=[(x,y+h),(x,y+h*.36),(x+w*.2,y+h*.1),(x+w*.5,y),(x+w*.8,y+h*.1),(x+w,y+h*.36),(x+w,y+h)]
    d.polygon(p,fill=235) if on else d.line(p+[p[0]],fill=95,width=3)
def cell(d,x,y,w,h,on): d.rectangle((x,y,x+w,y+h),fill=235) if on else d.rectangle((x,y,x+w,y+h),outline=95,width=3)
ICON=dict(shotgun=shell,pistol=bullet,plasma=cell); CLIP=dict(shotgun=8,pistol=14,plasma=40); SEG=dict(shotgun=8,pistol=14,plasma=10)
def floater(g,n,spare):
    i,d=T(900,560); C=CLIP[g]; s=SEG[g]; on=math.ceil(n*s/C)
    # brackets, the number, the reserve, and an arc with one mark a round
    for k in range(s):
        a0=112+k*(136/s)+1.6; a1=112+(k+1)*(136/s)-1.6; d.arc((30,30,530,530),a0,a1,fill=255 if (s-1-k)<0 or k<on else 70,width=30 if k<on else 10)
    d.text((330,268),'%d'%n,font=F(330,560),fill=255,anchor='mm'); d.line((520,140,520,410),fill=120,width=4)
    d.text((552,196),'%d'%spare,font=F(120,420),fill=215,anchor='lm'); d.text((552,300),dict(shotgun='SHELLS',pistol='9 MM',plasma='CELLS')[g],font=F(64,400),fill=150,anchor='lm')
    d.text((552,372),'UAC',font=F(44,600),fill=105,anchor='lm'); return scan(i)
def onsteel(g,n):
    i,d=T(1100,300); C=CLIP[g]; s=SEG[g]; on=math.ceil(n*s/C)
    d.text((20,150),'%02d'%n,font=F(290,600),fill=255,anchor='lm'); x0=390; w=(1080-x0)/s
    for k in range(s): 
        if k<on: d.rectangle((x0+k*w,196,x0+(k+1)*w-10,250),fill=230)
        else: d.rectangle((x0+k*w,196,x0+(k+1)*w-10,250),outline=95,width=4)
    d.text((x0,140),dict(shotgun='12 GAUGE',pistol='9 MM',plasma='PLASMA')[g],font=F(84,420),fill=165,anchor='lm'); return scan(i)
def rounds(g,n):
    s=SEG[g]; on=math.ceil(n*s/CLIP[g]); w=dict(shotgun=74,pistol=46,plasma=60)[g]; p=w*1.55; i,d=T(int(p*s)+20,210)
    for k in range(s): ICON[g](d,14+k*p,20,w,170,k<on)
    return scan(i)
eyeRU=lambda g,C,w,h,t=1.0:(lambda q:(q[1]*w,q[2]*h))(proj(g,C))
def shot(g,style,n,spare,label):
    im=base(g).copy(); col=RD if n==0 else AM if n<=CLIP[g]*.3 else CY
    S=dict(pistol=.62).get(g,1.0)
    if style=='float':
        C=dict(shotgun=(9,12.6,8.5),pistol=(1.5,7.8,6.2),plasma=(9,14.6,19.5))[g]; R,U=eyeRU(g,C,13*S,13*S*560/900); im=put(im,g,floater(g,n,spare),C,R,U,col)
    if style=='steel':
        x0,x1,wd,z=dict(shotgun=(2.2,7.6,3.5,None),pistol=(-1.6,6.0,2.1,None),plasma=(-7.5,3.5,6.4,None))[g]
        V=np.concatenate([q[1] for p in('body','charge') if os.path.exists(M+'%s_%s.md3'%(g,p)) for q in mesh.read_md3(M+'%s_%s.md3'%(g,p))]).astype(float)
        top=lambda x:V[(abs(V[:,0]-x)<.7)&(abs(V[:,1])<wd*.42)][:,2]
        za,zb=[np.percentile(top(x),99) for x in(x0,x1)]; L=((x1-x0)**2+(zb-za)**2)**.5
        i,d=T(int(400*wd/3.5),int(400/3.5*L)); w,h=i.size
        d.text((w/2,h*.40),'%d'%n,font=F(int(min(h*.66,w*.86/(1.05 if n>9 else .62))),600),fill=255,anchor='mm')
        s=SEG[g]; on=math.ceil(n*s/CLIP[g]); p=(w-20)/s
        for k in range(s): d.rectangle((10+k*p,h*.80,10+(k+1)*p-max(4,p*.16),h*.93),fill=235 if k<on else 50)
        im=put(im,g,scan(i),((x0+x1)/2,0,(za+zb)/2+.18),(0,-wd,0),(x1-x0,0,zb-za),col)
    if style=='rounds':
        k0=SEG[g]; on=math.ceil(n*k0/CLIP[g]); iw,ih=dict(shotgun=(74,170),pistol=(52,150),plasma=(52,200))[g]; p=iw*1.42
        t,d=T(ih+30,int(p*k0)+20); q=Image.new('L',(int(p*k0)+20,ih+30),0); dq=ImageDraw.Draw(q)
        for k in range(k0): ICON[g](dq,14+k*p,14,iw,ih,k<on)
        t=scan(q.rotate(90,expand=True)); H_=dict(shotgun=13.0,pistol=8.6,plasma=13.0)[g]; C=dict(shotgun=(9,8.8,8.0),pistol=(1.5,4.9,5.6),plasma=(9,11.2,18.6))[g]
        R,U=eyeRU(g,C,H_*t.shape[1]/t.shape[0],H_); im=put(im,g,t,C,R,U,col)
    i=Image.fromarray(im[...,::-1]); ImageDraw.Draw(i).text((22,18),label,font=F(30,500),fill=(235,235,240)); return i
if __name__=='__main__':
    rows=[]
    N=dict(pistol=(11,120),shotgun=(6,42),plasma=(28,300))
    for g in ('shotgun','pistol','plasma'):
        rows.append(np.hstack([np.asarray(shot(g,s,*N[g],t)) for s,t in (('float','1  Hanging in the air beside it'),('steel','2  Lying on the gun'),('rounds','3  Every round, no number'))]))
    Image.fromarray(np.vstack(rows)).save('/tmp/holo/sheet.jpg',quality=92)
    st=[shot('shotgun','float',n,s,t) for n,s,t in ((8,42,'Full'),(2,42,'Low'),(0,42,'Empty'))]
    Image.fromarray(np.hstack([np.asarray(x) for x in st])).save('/tmp/holo/states.jpg',quality=92)
