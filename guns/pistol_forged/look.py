# Doom's pistol, a 92FS. A sidearm that has been carried, dropped, and spun on a finger for want of anything better to do. Black, and silver where the black has gone.
SB=json.load(open(W_+'stamp.json')) if os.path.exists(W_+'stamp.json') else {}
def matte(name,much=1.0,rust=.4,tone=1.0,bare=None,gloss=0.0):
    """Baked black over steel or alloy: dead flat, a hair brown where it is old, rubbed through to silver where metal and hands have been. bare: 0..1, a place worn bright, worked out from (h, x, y, z, the way it faces)."""
    h=M(name);big,mid,fine=h.noise(.55,4),h.noise(3.4,7,.65),h.noise(38,3,.6)
    c=h.mix(h.rng(mid,.32,.68),tuple(t*tone for t in(.0125,.0125,.0128)),tuple(t*tone for t in(.026,.0262,.0265)));c=h.mix(h.rng(big,.42,.68,0,.55),c,tuple(t*tone for t in(.040,.039,.038)))
    sc=h.mul(h.most(h.rng(h.noise(1.5,2,.5,stretch=(.22,1.2,7.0),dist=.35),.70,.725),h.rng(h.noise(1.8,2,.5,stretch=(1.4,1.2,.20),dist=.5),.715,.74)),h.rng(big,.50,.64));fr=h.mul(h.rng(h.noise(9,8,.74),.62,.70),h.rng(big,.60,.40))
    c=h.mix(h.mul(fr,rust),c,(.080,.045,.026));w=h.most(h.mul(worn(h),h.mul(h.rng(h.add(h.mul(big,.55),h.mul(h.noise(1.7,4),.45)),.40,.60,.18,1.0),much*.80)),h.mul(sc,.35))      # an edge is not worn the same all along it
    if bare:
        n=h.n('ShaderNodeSeparateXYZ');h.L(h.n('ShaderNodeTexCoord').outputs['Normal'],n.inputs[0]);w=h.most(w,h.math('MULTIPLY',bare(h,*h.xyz(),n.outputs),h.rng(h.add(h.mul(big,.6),h.mul(mid,.4)),.36,.60,.10,1.0),cl=True))
    c=h.mix(h.mul(w,.45),c,(.075,.075,.076));c=h.mix(h.rng(w,.38,.80),c,(.43,.43,.43));g=grime(h);c=h.mix(h.mul(g,.75),c,(.010,.009,.007))
    r=h.add(h.rng(mid,.3,.7,.46-gloss,.60-gloss),h.mul(g,.25));r=h.math('SUBTRACT',r,h.mul(w,.22));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),h.mul(fr,.45))),Roughness=r,Normal=h.bump(fine,.14,.0025,h.bump(fr,.3,.004)))
    return h
def ring(h,x,z,cx,cz,rx,rz,a,b):dx,dz=h.math('DIVIDE',h.math('SUBTRACT',x,cx),rx),h.math('DIVIDE',h.math('SUBTRACT',z,cz),rz);return h.rng(h.math('SQRT',h.add(h.mul(dx,dx),h.mul(dz,dz))),a,b)
def stampit(h,L,white=(.30,.29,.255)):
    for k,w in L:
        if k in SB:engraved(h,k,SB[k],w,stand=.022,polish=0,ground=white)
    return h
MT['slide']=stampit(matte('slide',1.25,.35,bare=lambda h,x,y,z,n:h.mul(h.rng(x,11.2,12.1),.62)),(('slider','side'),('slidel','left'))).m
# the front of the grip where fingers close, and the inside of the guard where it is spun
MT['frame']=stampit(matte('frame',1.15,.3,1.15,bare=lambda h,x,y,z,n:h.most(h.mul(h.rng(n[0],.55,.95),h.mul(h.rng(z,-5.7,-6.6),.95)),h.mul(ring(h,x,z,.35,-4.05,2.62,1.36,1.10,1.02),h.mul(h.rng(z,-3.1,-4.8),.90)))),(('framel','left'),)).m
MT['barrel']=matte('barrel',1.0,.15,1.5,gloss=.18,bare=lambda h,x,y,z,n:h.most(h.rng(x,11.9,12.7),h.mul(h.rng(x,2.6,1.6),.42))).m      # silver at the muzzle, thin over the chamber
MT['sights']=matte('sights',.8,.2).m;MT['extractor']=matte('extractor',1.2,.3,1.3).m
MT['hammer']=matte('hammer',1.5,.3,bare=lambda h,x,y,z,n:h.mul(h.rng(z,-.55,-.1),.55)).m;MT['trigger']=matte('trigger',1.3,.2,gloss=.12,bare=lambda h,x,y,z,n:h.mul(h.rng(n[0],.3,.8),.85)).m
for k in('stop','button','safety','bar','takedown'):MT[k]=matte(k,1.45,.3,1.1).m
MT['screws']=matte('screws',1.6,.6,1.2).m
def paint(name,c0,c1,r=.35):h=M(name);n=h.noise(9,3);h.set(Base_Color=h.mix(h.rng(n,.3,.7),c0,c1),Metallic=0.0,Roughness=r);return h.m
MT['reddots']=MT['loaded']=paint('red',(.52,.010,.006),(.72,.020,.010));MT['dots']=paint('white',(.66,.64,.55),(.82,.80,.72))
mg=matte('magazine',1.3,.4,1.35,gloss=.10,bare=lambda h,x,y,z,n:h.mul(h.rng(h.math('ABSOLUTE',n[1]),.6,.95),h.rng(z,-4.0,-1.6,.18,.60)))
for k,w in(('magr','side'),('magl','left')):
    if k in SB:engraved(mg,k,SB[k],w,stand=.020,polish=0,ground=(.30,.29,.26))
MT['magazine']=mg.m
def plastic(name,rub=1.0):
    """Moulded black plastic: grey dust in the chequering, slick and a little brown where the palm lies, a pale scuff on its edges."""
    h=M(name);big,mid,peb=h.noise(.6,4),h.noise(4.5,6,.6),h.noise(34,3,.5);c=h.mix(h.rng(big,.35,.65),(.0125,.0122,.0120),(.026,.0245,.023));c=h.mix(h.rng(mid,.55,.75,0,.4),c,(.040,.036,.032))
    d=h.mul(h.rng(h.bend,-.05,-.35),h.rng(big,.35,.62,.25,.9));c=h.mix(h.mul(d,.45),c,(.075,.068,.058));w=h.mul(worn(h),.75);c=h.mix(w,c,(.100,.094,.086));g=grime(h);c=h.mix(h.mul(g,.45),c,(.014,.012,.010))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(h.rng(big,.42,.66,.56,.38),h.mul(d,.2)),Normal=h.bump(peb,.16,.003));return h
for k,w in(('gripr','side'),('gripl','left')):
    q_=plastic(k)
    if k in SB:engraved(q_,k,SB[k],w,stand=.022,polish=0,ground=(.34,.325,.285))
    MT[k]=q_.m
MT['base']=plastic('base').m
def resin():h=M('resin');n=h.noise(6,4);h.set(Base_Color=h.mix(h.rng(n,.3,.7),(.20,.115,.030),(.40,.27,.10)),Metallic=0.0,Roughness=.22,Coat_Weight=.4,Coat_Roughness=.1);return h.m      # two-part glue, gone yellow
MT['glue']=resin()
CAM=dict(hero=((-.22,-1,.22),(1.7,0,-5.4),27,0,.45),left=((.24,1,.26),(1.7,0,-5.4),27,0,.45),mend=((-.10,-1,.05),(-5.2,0,-9.4),9,0,.9),eye=((-1,.22,.45),(1,0,-1),24,0,.8),top=((-.55,-.55,.9),(1,0,-.5),16,0,.8))
STAGE=dict(fstop=11,wall=60,exp=.55)
APART={k:(0,0,40) for k in('slide','reddots','extractor','loaded','sights','dots')};APART.update(magazine=(0,0,-50),base=(0,0,-50),rod=(0,40,0),spring=(0,55,0),barrel=(0,0,80),cbrass=(0,-60,0),clead=(0,-60,0))
# what turns is baked by itself, so that it leaves no shadow of where it was
APART.update(safety=(0,0,110),hammer=(-60,0,0),stop=(0,120,0),button=(0,150,0),trigger=(60,0,-30))
APART.update({'%s%d'%(k,i):(0,90,0) for k in('brass','lead') for i in range(1,15)})                       # the magazine's rounds wear one picture: out in the light
