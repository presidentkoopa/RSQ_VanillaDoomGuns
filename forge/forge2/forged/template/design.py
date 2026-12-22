"""Simon's throwing dagger, drawn once at 100 dots a cm (x across, z up). Outline off the sprite CVDGB0 (1 pixel = 1.375 cm):
a pale straight blade, a short dark crossguard, a dark grip. Everything inside that outline is mine.
Three flat pieces share this board, each with its own height map (half thickness) and masks:
  blade  b1 (front) b2 (back)   masks grind, hamon, fuller, bg1/bg2 (engraving front/back)
  guard  gh (same both faces)   masks ggrind, gpanel, ggroove, gglass, glead
  pommel ph (same both faces)   masks pglass, plead"""
import numpy as np,cv2,os
from scipy.ndimage import gaussian_filter as G
from PIL import Image,ImageDraw,ImageFont
FONT=next(p for p in('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf','/usr/share/fonts/truetype/liberation2/LiberationSerif-Bold.ttf') if os.path.exists(p))
S=100;X0,X1,Z0,Z1=-4.6,4.6,-3.2,29.6
W,H=int(round((X1-X0)*S)),int(round((Z1-Z0)*S))
px=lambda P:np.round((np.asarray(P,float)-(X0,Z0))*S*16).astype(np.int32)
def spline(P,n=40,closed=False):                     # catmull-rom through the points
    P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]) if not closed else np.vstack([P[-1],P,P[:2]])
    out=[]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        t=np.linspace(0,1,n,endpoint=False)[:,None]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(out+[P[-1:]] if not closed else out)
def fill(P):m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[px(P)],255,cv2.LINE_AA,4);return m
def fills(L):
    m=np.zeros((H,W),np.uint8)
    for P in L:cv2.fillPoly(m,[px(P)],255,cv2.LINE_AA,4)
    return m
def lines(L,w):
    m=np.zeros((H,W),np.uint8)
    for P in L:cv2.polylines(m,[px(P)],False,255,max(1,int(round(w*S))),cv2.LINE_AA,4)
    return m
def hole(m,c,r):cv2.circle(m,tuple(int(v) for v in px(c)),int(r*S*16),0,-1,cv2.LINE_AA,4)
def dist(m):return cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)/S
def sdf(m):return dist(m)-dist(255-m)                # + inside, - outside
def dto(P,closed=False):
    m=np.full((H,W),255,np.uint8);cv2.polylines(m,[px(P)],closed,0,1,cv2.LINE_8,4);return cv2.distanceTransform(m,cv2.DIST_L2,5)/S
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
mir=lambda P:np.asarray(P)*(-1,1)
sym=lambda P:np.vstack([P,mir(P)[::-1]])              # a right half, bottom to top, made whole
x=(np.arange(W)+.5)/S+X0;z=(np.arange(H)+.5)/S+Z0;X,Z=np.meshgrid(x,z);AX=np.abs(X)
flip=lambda a:a[:,::-1]                              # the board is centred on x=0: this is "seen from behind"
def rolled(D,r,k=1.0,base=.05):return base+np.sqrt(np.maximum(0,r*r-(r-np.minimum(D,r))**2))*k+np.maximum(0,D-r)*3
def outside(m,k=.25):return -np.minimum(dist(255-m),.5)*k-.002

# ================================================================ the blade
TIP=28.92
EDGE=spline([(1.72,13.30),(1.80,14.2),(1.91,16.2),(1.89,19.0),(1.80,22.0),(1.64,24.6),(1.37,26.05),(.97,27.25),(.52,28.08),(.20,28.62),(0,TIP)],40)
def nicked(E,nk,sg):                                   # a life of being thrown at stone walls
    n=np.gradient(E,axis=0);n=np.c_[-n[:,1],n[:,0]]/np.linalg.norm(n,axis=1)[:,None]
    if n[len(n)//2,0]*sg>0:n=-n
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))];E=E.copy()
    for c,d,w in nk:E=E+n*(d*np.exp(-((s-c)/w)**2))[:,None]
    return E
ER=nicked(EDGE,((3.9,.045,.05),(8.6,.07,.07),(11.9,.035,.04)),1);EL=nicked(mir(EDGE),((2.2,.035,.04),(6.4,.05,.06),(10.3,.06,.05),(12.6,.03,.04)),-1)
TANG=[(0,9.3),(1.10,9.3),(1.10,10.75),(1.72,10.82),(1.72,13.12)]
bmask=fill(np.vstack([TANG,ER,EL[::-1],mir(TANG)[::-1]]))
for sg in(1,-1):
    hole(bmask,(sg*1.90,13.21),.21)                    # the choil, where the grinding stops
    for zz in(11.55,11.95,12.35):hole(bmask,(sg*1.77,zz),.085)   # file work on the ricasso
BD=G(dist(bmask),1.2);dE=np.minimum(dto(ER),dto(EL))
wl=np.interp(Z,EDGE[:,1],EDGE[:,0])                    # the half width at each height
hf=np.interp(Z,[9,13.3,20,24.5,27,TIP],[.30,.30,.27,.235,.17,.08])   # the flats: a blade thins toward its point
GB=np.minimum(np.interp(Z,[13.3,22.6,24.2,25.7,30],[.50,.50,.58,2.2,2.2]),wl*.97+.02)   # the grind widens until both sides meet in a ridge
grind=(1-ss(GB-.015,GB+.015,dE))*(bmask>127)
bh=np.where(dE<GB,.012+(hf-.012)*np.clip(dE/GB,0,1)**.9,hf)
bh=np.minimum(bh,rolled(BD,.12,1.3,.07))
# the fuller: a deep channel, wide at the guard, narrowing as it runs out
FZ0,FZ1=13.75,24.3;fw=lambda zz:np.interp(zz,[FZ0,FZ1],[.70,.46])
zz=np.linspace(FZ0,FZ1,60);a=np.linspace(0,np.pi,24)[1:-1]
FUL=np.vstack([np.c_[fw(zz),zz],np.c_[fw(FZ1)*np.cos(a),FZ1+fw(FZ1)*np.sin(a)],np.c_[-fw(zz[::-1]),zz[::-1]],np.c_[-fw(FZ0)*np.cos(a),FZ0-fw(FZ0)*np.sin(a)]])
fd=sdf(fill(FUL));fuller=ss(.0,.06,fd)
bh=bh-.58*hf*ss(-.01,.13,fd)
bh=bh-.028*np.exp(-((fd+.15)/.028)**2)*(1-grind)*(Z>13.2)        # a fine line cut round the fuller
FLOOR=ss(.14,.19,fd)                                   # where engraving may go
# ---- engraving: a cross at the root, the word, and a thorned vine growing toward the point
def pattee(c,r,w0=.16,w1=.62):                         # a cross with flared arms
    c=np.asarray(c,float);out=[]
    for k in range(4):
        u=np.array([np.cos(k*np.pi/2),np.sin(k*np.pi/2)]);v=np.array([-u[1],u[0]])
        out.append(np.array([c+v*r*w0/2,c+u*r+v*r*w1/2,c+u*r*.86,c+u*r-v*r*w1/2,c-v*r*w0/2]))
    return out
def lettering(txt,cap,zc,track=.06):                   # reads from the guard toward the point, heads to the left
    FS=220;f1=ImageFont.truetype(FONT,FS);CH=FS*.655;CM=cap/CH;tr=track/CM
    adv=[(CH*.42 if ch=='\u00b7' else f1.getlength(ch))+tr for ch in txt];L=int(sum(adv))+20;im=Image.new('L',(L,int(CH)+120));d=ImageDraw.Draw(im);p=10+tr/2
    for ch,a_ in zip(txt,adv):
        if ch=='\u00b7':c_=p+(a_-tr)/2;d.polygon([(c_,60+CH/2-20),(c_+17,60+CH/2),(c_,60+CH/2+20),(c_-17,60+CH/2)],255)     # a diamond point between the words
        else:d.text((p,60+CH),ch,255,font=f1,anchor='ls')
        p+=a_
    g=cv2.resize(np.asarray(im),(max(1,int(L*CM*S)),max(1,int(im.height*CM*S))),interpolation=cv2.INTER_AREA)
    g=np.rot90(g,1)[::-1];m=np.zeros((H,W),np.uint8);j=int((zc-Z0)*S-g.shape[0]/2);i=int((0-X0)*S-g.shape[1]/2);m[j:j+g.shape[0],i:i+g.shape[1]]=g
    return m/255.,g.shape[0]/S
def vine(za,zb,amp=.17,lam=1.45,first=1):               # a wavy stem with thorns and a curl in the hollow of each bend
    L=[];T=[];zz=np.linspace(za,zb,int((zb-za)*60));am=amp*np.interp(zz,[za,za+.5,zb-.3,zb],[0,1,.75,0]);ph=2*np.pi*(zz-za)/lam
    P=np.c_[first*am*np.sin(ph),zz];L.append(P);tg=np.gradient(P,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]
    for k,zc_ in enumerate(np.arange(za+lam*.25,zb-.35,lam/2)):   # the crests
        i=np.searchsorted(zz,zc_);sd=-np.sign(P[i,0]) or 1;t=np.linspace(0,1,70);size=.34*np.interp(zc_,[za,zb],[1,.7])
        a0=np.arctan2(tg[i,1],tg[i,0])-sd*.9;ang=a0-sd*2*np.pi*1.05*t**1.2;st=size*(1-t)**.6*2.1/70*2.2
        C=np.cumsum(np.c_[np.cos(ang),np.sin(ang)]*st[:,None],axis=0)+P[i];L.append(C)
    for k,zt in enumerate(np.arange(za+.2,zb-.12,.235)):  # thorns, either side in turn
        i=min(np.searchsorted(zz,zt),len(zz)-1);sd=1 if k%2 else -1;u=tg[i];v=np.array([-u[1],u[0]])*sd;b=P[i]
        T.append(np.array([b-u*.045,b+u*.04,b+u*.06+v*.13]))
    T.append(np.array([P[-1]+(-.05,-.1),P[-1]+(0,.16),P[-1]+(.05,-.1)]))   # a bud at the end
    return L,T
def engrave(txt,cap,seed,track=.06):
    word,ln=lettering(txt,cap,15,track);z0=15.22;word,ln=lettering(txt,cap,z0+ln/2,track)
    L,T=vine(z0+ln+.12,FZ1+.12,first=seed);cr=fills(pattee((0,14.45),.40))/255.
    g=np.maximum(G(np.maximum(lines(L,.062)/255.,fills(T)/255.),1.3)*1.2,np.maximum(G(word,1.1),G(cr,1.2))).clip(0,1)
    return g*FLOOR
bg1=engrave('FIAT\u00b7LVX',.60,1);bg2=flip(engrave('ET\u00b7FACTA\u00b7EST\u00b7LVX',.46,-1,.045))    # Genesis 1:3, the two halves on the two faces
bout=outside(bmask)
b1,b2=[np.where(bmask>127,np.maximum(bh-.046*g,.006),bout) for g in(bg1,bg2)]
lit=lambda hm:.5+.5*np.tanh(np.gradient(G(hm,1.6),axis=1)*S/.12)*(bmask>127)      # which way each facet leans: 1 faces the light on the left (for the game picture, which has no light of its own)
L1,L2=lit(b1),lit(b2)
hamon=ss(-.045,.045,dE-(.23+.05*np.sin(Z*2*np.pi/1.3)+.018*np.sin(Z*2*np.pi/.53+1.3)))*grind   # 1 on the body side of the temper line

# ================================================================ the guard: a small double axe, for the family
GZ=9.62
OUTER=[(3.84,8.28),(4.01,8.95),(4.06,GZ),(4.01,10.29),(3.84,10.96)]
GR=np.vstack([[(0,8.34),(1.28,8.34)],spline([(1.28,8.34),(1.78,8.66),(2.45,8.98),(3.05,8.84),(3.52,8.52),(3.84,8.28)],20)[1:],
              spline(OUTER,20)[1:],
              spline([(3.84,10.96),(3.52,10.72),(3.05,10.40),(2.45,10.26),(1.78,10.58),(1.22,10.90)],20)[1:],
              spline([(1.22,10.90),(.96,11.02),(.93,11.55),(.72,12.10),(.38,12.52),(0,12.80)],16)[1:]])
gmask=fill(sym(GR));GD=G(dist(gmask),1.2);gs=sdf(gmask)
ARC=spline(OUTER,20);dT=np.minimum(dto(ARC),dto(mir(ARC)))
arm=.50+.45*ss(1.75,.95,AX)-.07*ss(2.6,3.6,AX)          # thick where the blade goes through, slimmer along the arms
lang=ss(10.72,11.02,Z)                                   # the langet lies on the ricasso
gh=arm*(1-lang)+(.30+.20)*lang
ggrind=(1-ss(.40,.43,dT))*(gmask>127)
gh=np.where(dT<.415,.035+(gh-.035)*np.clip(dT/.415,0,1)**.9,gh)
gh=np.minimum(gh,rolled(GD,.34,1.25,.06)*(1-lang)+rolled(GD,.13,1.5,.34)*lang)
# sunk panels along the arms, a raised rim round them
gpanel=ss(.23,.29,gs)*ss(1.50,1.62,AX)*ss(3.42,3.30,AX)*(1-lang)
pedge=np.minimum(np.minimum(gs-.26,AX-1.56),3.36-AX)
gh=gh-.055*gpanel+.03*np.exp(-((pedge+.07)/.05)**2)*(1-lang)*(1-ggrind)
# a diamond of glass in the middle, in a silver bezel
loz=1-(AX/.50+np.abs(Z-9.60)/.74);gglass=ss(.0,.05,loz);glead=np.exp(-((loz+.10)/.11)**2)*(1-lang)
gh=np.where(loz>0,.80+.20*np.clip(loz,0,1)**.8,gh+.07*glead)
# engraving: a thorned scroll in each panel, a cross on the langet, a line round it
def armvine():
    L=[];T=[];xx=np.linspace(1.72,3.20,80);P=np.c_[xx,GZ+.10*np.sin((xx-1.72)*2*np.pi/1.2)];L.append(P);tg=np.gradient(P,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]
    for xc,sd in((2.02,-1),(2.62,1)):
        i=np.searchsorted(xx,xc);t=np.linspace(0,1,60);a0=np.arctan2(tg[i,1],tg[i,0])+sd*.9;ang=a0+sd*2*np.pi*1.0*t**1.2;st=.27*(1-t)**.6*2.1/60*2.2
        L.append(np.cumsum(np.c_[np.cos(ang),np.sin(ang)]*st[:,None],axis=0)+P[i])
    for k,xt in enumerate(np.arange(1.85,3.15,.21)):
        i=np.searchsorted(xx,xt);sd=1 if k%2 else -1;u=tg[i];v=np.array([-u[1],u[0]])*sd;b=P[i];T.append(np.array([b-u*.04,b+u*.04,b+u*.055+v*.11]))
    return L,T
L,T=armvine();av=np.maximum(lines(L,.06)/255.,fills(T)/255.);av=np.maximum(av,flip(av))
lcross=fills(pattee((0,11.72),.36))/255.;lline=np.exp(-((gs-.14)/.03)**2)*ss(11.15,11.3,Z)
ggroove=np.maximum(G(av,1.3)*1.2*gpanel,np.maximum(G(lcross,1.2),lline*.9)).clip(0,1)*(gmask>127)
gh=gh-.05*ggroove
# the forged skin: hammer marks where nothing else is
from scipy.spatial import cKDTree
rr=np.random.default_rng(7);c=rr.random((2600,2))*(X1-X0,Z1-Z0)+(X0,Z0);cx,cz=np.meshgrid(x[::4],z[::4]);d2=cKDTree(c).query(np.c_[cx.ravel(),cz.ravel()],2)[0]
ham=cv2.resize((d2[:,1]-d2[:,0]).reshape(cx.shape).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
gh=gh-.016*np.exp(-(ham/.10)**2)*(1-gpanel)*(1-ggrind)*(loz<-.25)*(1-lang)*(GD>.2)
gh=np.where(gmask>127,np.maximum(gh,.006),outside(gmask,.4))

# ================================================================ the pommel: a wheel with a rose window in it
PC=-1.02;PR=1.30;pr=np.hypot(X,Z-PC);pth=np.arctan2(Z-PC,X)
pmask=((pr<PR)|((AX<.82)&(Z>PC)&(Z<.80))).astype(np.uint8)*255;pmask=cv2.GaussianBlur(pmask,(0,0),1.0)
WR=.80                                                   # the glass
ring=np.minimum(.60,rolled(PR-pr,.26,1.6,.10))-.030*ss(.35,.85,np.cos(pth*20))*ss(.90,.97,pr)*ss(PR-.02,PR-.10,pr)   # a beaded rim
dome=.36+.17*(1-(pr/WR)**2)
pet=np.min([np.hypot(X-.47*np.cos(a_),Z-PC-.47*np.sin(a_)) for a_ in np.arange(6)*np.pi/3+np.pi/6],axis=0)     # six petals round a boss: a rose
spoke=np.abs(np.sin(3*pth))*pr;trac=np.maximum(np.maximum(ss(.30,.265,pet)*-1+1,ss(.068,.042,spoke)),ss(.17,.14,pr))*(pr<WR)
plead=np.maximum(trac,np.exp(-((pr-WR-.055)/.05)**2));pglass=(pr<WR)*(1-ss(.3,.6,trac))
ph=np.where(pr<WR,dome+.035*trac,np.where(pr<PR,ring+.05*np.exp(-((pr-WR-.055)/.045)**2),0))
neck=np.sqrt(np.maximum(0,.82**2-X**2))*(Z>PC)*(Z<.80);k=.08;ph=np.log(np.exp(ph/k)+np.exp(neck/k))*k
ph=np.where(pmask>127,np.maximum(ph,.006),outside(pmask,.5))

if __name__=='__main__':
    def shade(bb,groove,glowc):
        hh=np.maximum(np.maximum(bb,gh),ph);own=np.where(gh>=np.maximum(bb,ph),1,np.where(ph>bb,2,0));own[hh<0]=-1
        gx,gz=np.gradient(G(hh,.8),1/S)[::-1];nn=np.dstack([-gx,-gz,np.ones_like(hh)]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);l=np.clip(nn@np.array([-.5,.6,.62]),0,1)[...,None]
        im=np.where(grind[...,None]>.5,np.where(hamon[...,None]>.5,(.62,.70,.74),(.93,.96,.98)),(.66,.80,.80));im=np.where(fuller[...,None]>.5,(.10,.20,.25),im)
        im=np.where((own==1)[...,None],np.where(ggrind[...,None]>.5,(.85,.86,.9),(.30,.17,.38)),im);im=np.where((own==2)[...,None],(.40,.38,.45),im);im=im*l*1.25
        gl=np.where(own==1,gglass,np.where(own==2,pglass,0))[...,None];im=np.where(gl>.5,(.75,.15,.8),im)
        gv=np.where(own==0,groove,np.where(own==1,ggroove,0))[...,None];im=im*(1-.8*gv)+gv*np.array(glowc)*.9
        im[own<0]=(.08,.09,.11);return im
    a=shade(b1,bg1,(.9,.93,.97));b=flip(shade(b2,bg2,(.95,.3,1.)))
    cv2.imwrite('design.png',(np.clip(np.hstack([a,b]),0,1)[::-2,::2,::-1]**.6*255).astype(np.uint8))
    for n,im in(('design_a.png',a),('design_b.png',b)):          # on its side, big, to read the engraving
        cr=im[int((7.6-Z0)*S):,int((0-X0-4.3)*S):int((0-X0+4.3)*S)][::-1];cv2.imwrite(n,(np.clip(np.rot90(cr,-1),0,1)[:,:,::-1]**.6*255).astype(np.uint8))
    print(b1.max(),gh.max(),ph.max(),W,H)
