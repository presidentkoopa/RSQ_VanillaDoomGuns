# Doom's rocket launcher. A tool that burns the ground behind it: soot at the back, rust where the drawing has it, paint that somebody cared enough to put on straight.
SB=json.load(open(W_+'stamp.json')) if os.path.exists(W_+'stamp.json') else {}
X=lambda p:(p-19.0)*1.45
Z=lambda q:(6.5-q)*1.45
D0=X(0)
near=lambda h,a,x,w:h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',a,x)),w,0)                 # 1 at a place along an axis, 0 a way off it
def was(m,k):
    i=m.bs.inputs[k]
    if i.is_linked:return i.links[0].from_socket
    v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
def painton(h,k,how='side',axis=(0,0),reach=None,colour=(.50,.47,.38),wear=1.0,dx=0.0):
    """A stencil: paint on what is there, gone in patches and off the edges."""
    if k not in SB:return h
    b=list(SB[k]);b[0]+=dx;b[1]+=dx;uv,face=on_board(h,b,how,axis,reach);i_=h.mul(im(h,uv,k+'_2.png')[0],face)
    gone=h.most(h.rng(h.noise(3.4,7,.72),.55,.64),h.mul(h.rng(h.noise(1.7,3,.6,stretch=(.2,2.0,7.0)),.63,.68),.9));i_=h.mul(i_,h.inv(h.mul(gone,wear)))
    c=h.mix(h.rng(h.noise(1.2,5),.35,.65),tuple(x*.72 for x in colour),colour)
    h.set(Base_Color=h.mix(h.mul(i_,.93),was(h,'Base Color'),c),Metallic=h.mul(was(h,'Metallic'),h.inv(i_)),Roughness=h.mix_(i_,was(h,'Roughness'),.62));return h
def gunblack(name,much=1.0,rust=.55,place=None,soot=None):
    """The shotgun's blued black, thin to grey on its edges, freckled brown. place(h): 0..1 where the drawing has it rusty. soot(h): 0..1."""
    h=M(name);big,mid,fine=h.noise(.40,4),h.noise(2.6,7,.65),h.noise(55,2,.5,stretch=(.08,1,1))
    c=h.mix(h.rng(mid,.32,.68),(.012,.0130,.015),(.030,.032,.036));c=h.mix(h.rng(big,.42,.68,0,.65),c,(.055,.055,.055))
    sc=h.mul(h.most(h.rng(h.noise(1.1,2,.5,stretch=(.22,1.2,7.0),dist=.35),.70,.725),h.rng(h.noise(1.3,2,.5,stretch=(1.4,1.2,.20),dist=.5),.715,.74)),h.rng(big,.50,.64));fr=h.mul(h.rng(h.noise(7,8,.74),.60,.70),h.rng(big,.60,.40))
    c=h.mix(h.mul(fr,rust),c,(.105,.052,.026));w=h.most(h.mul(worn(h),much),h.mul(sc,.30));c=h.mix(w,c,(.42,.42,.42));ru=h.mul(fr,.45)
    if place:
        n=h.noise(1.5,8,.70,dist=.6);k=h.rng(h.add(h.mul(place(h),.50),h.mul(n,.95)),.70,.92);tone=h.mix(h.rng(h.noise(6,6,.7),.35,.68),(.040,.022,.010),(.135,.062,.021));c=h.mix(h.mul(k,h.inv(h.mul(w,.7))),c,tone);ru=h.most(ru,h.mul(k,.85))
    g=grime(h);c=h.mix(h.mul(g,.75),c,(.011,.009,.007))
    if soot:s_=h.mul(soot(h),h.rng(h.noise(.9,6),.25,.6,.55,1.0));c=h.mix(h.mul(s_,.85),c,(.007,.0065,.006));ru=h.most(ru,h.mul(s_,.7))
    r=h.add(h.rng(mid,.3,.7,.22,.36),h.mul(g,.35));r=h.add(r,h.mul(ru,.42));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),ru),cl=True),Roughness=r,Normal=h.bump(ru,.35,.008,h.bump(fine,.10,.002)))
    return h
# ---- the drum: bare steel, turned, sooty round its mouths, straw and blue where the heat has been, rust in the back edge as the drawing has it
def bare(name,back=True,tone=1.0,rust=.6):
    h=M(name);sp=h.xyz();big,mid=h.noise(.45,5,.6),h.noise(3.0,7,.66);fine=h.noise(46,2,.5,stretch=(.10,1,1))
    c=h.mix(h.rng(mid,.32,.68),tuple(x*tone for x in(.150,.150,.150)),tuple(x*tone for x in(.285,.284,.280)));c=h.mix(h.rng(big,.44,.66,0,.55),c,tuple(x*tone for x in(.105,.103,.100)))
    sc=h.mul(h.most(h.rng(h.noise(1.2,2,.5,stretch=(.25,1.2,6.0),dist=.35),.69,.715),h.rng(h.noise(1.5,2,.5,stretch=(5.0,.3,.3),dist=.4),.70,.725)),h.rng(big,.46,.62));c=h.mix(h.most(h.mul(worn(h),.8),h.mul(sc,.5)),c,(.56,.56,.55))
    ru=h.mul(h.rng(h.noise(2.4,8,.74),.56,.70),rust)
    if back:
        n=h.noise(1.6,8,.7);bk=near(h,sp[0],D0,2.6);k=h.rng(h.add(h.mul(bk,.38),h.mul(n,.9)),.76,.94);ru=h.most(ru,h.mul(k,.9))
        ht=near(h,sp[0],D0+3.4,1.9);c=h.mix(h.mul(ht,.45),c,h.mix(h.rng(h.add(sp[0],h.mul(n,2.2)),D0+3.2,D0+4.8),(.200,.125,.052),(.070,.085,.135)))
    c=h.mix(ru,c,h.mix(h.rng(h.noise(7,6,.7),.35,.68),(.050,.022,.010),(.170,.070,.024)));g=grime(h);c=h.mix(h.mul(g,.8),c,(.012,.010,.008));s_=0.0
    if back:s_=h.mul(near(h,sp[0],D0-.05,1.5),h.rng(h.noise(1.1,6,.6),.36,.68,.05,.85));c=h.mix(h.mul(s_,.80),c,(.009,.008,.0075));ru=h.most(ru,h.mul(s_,.8))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(ru,.8),h.mul(g,.5)),cl=True),Roughness=h.add(h.rng(mid,.3,.7,.27,.40),h.most(h.mul(ru,.38),h.mul(g,.3))),Normal=h.bump(ru,.3,.008,h.bump(fine,.14,.002)));return h
MT['drum']=painton(bare('drum',tone=1.12),'drum','round',reach=6.35,colour=(.66,.62,.52),wear=.5).m
MT['rim']=painton(gunblack('rim',1.0,.5),'rim','round',reach=6.4,colour=(.74,.70,.58),wear=.35).m
MT['shield']=gunblack('shield',1.5,.8,soot=lambda h:h.mul(near(h,h.xyz()[0],-18.0,2.2),.45)).m
MT['arbor']=bare('arbor',tone=.9).m;MT['leaf']=bare('leaf',False,.8,.5).m
def sleeve():                                                            # brass gone brown, and the colours of a fire round its lip
    h=M('sleeve');mid=h.noise(3.0,7,.65);sp=h.xyz();c=h.mix(h.rng(mid,.3,.7),(.300,.172,.052),(.520,.330,.110));k=h.mul(near(h,sp[0],D0,2.8),h.rng(h.noise(1.6,6),.3,.62));c=h.mix(h.mul(k,.75),c,(.055,.030,.020));c=h.mix(h.mul(worn(h),.7),c,(.80,.58,.25))
    g=grime(h);c=h.mix(h.mul(g,.7),c,(.030,.017,.008));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(mid,.3,.7,.24,.40),h.mul(g,.3)));return h.m
MT['sleeve']=sleeve()
# ---- the body. The drawing's rust: a brown panel, a brown neck behind the bulb, a brown lip
def panelrust(h):
    sp=h.xyz();up=h.mul(h.rng(sp[2],Z(5.8),Z(5.3)),h.rng(sp[2],Z(3.5),Z(3.8)));al=h.mul(h.rng(sp[0],X(12.3),X(13)),h.rng(sp[0],X(28),X(23),.25,1));return h.most(h.mul(up,al),h.mul(near(h,sp[0],X(11.2),1.4),.7))
MT['receiver']=painton(painton(gunblack('receiver',1.35,.8,panelrust),'recvr','side',colour=(.56,.42,.13)),'recvl','left',colour=(.56,.42,.13)).m
MT['jacket']=painton(painton(gunblack('jacket',.9,.8,lambda h:h.most(h.mul(near(h,h.xyz()[0],31.0,4.0),h.mul(h.rng(h.xyz()[2],0,3.6),.72)),near(h,h.xyz()[0],46.6,2.6))),'jackr','side',colour=(.52,.49,.41)),'jackl','left',colour=(.52,.49,.41)).m
MT['head']=gunblack('head',1.25,.7,lambda h:h.most(near(h,h.xyz()[0],46.6,2.6),near(h,h.xyz()[0],60.6,3.4)),soot=lambda h:h.mul(near(h,h.xyz()[0],57.6,2.4),h.rng(h.noise(.9,5),.35,.6))).m
MT['sight']=MT['loop']=gunblack('sight',1.6,.5).m;MT['grip']=MT['guard']=gunblack('grip',1.5,.6).m;MT['lugs']=gunblack('lugs',1.5,.7).m
MT['liner']=bare('liner',False,.55,.5).m;MT['frame']=bare('frame',False,1.0,.7).m;MT['ribs']=bare('ribs',False,.85,.6).m;MT['bands']=bare('bands',False,1.25,.8).m
s_=bare('slab',False,1.1,.55)
for k_,w_ in(('slabr','side'),('slabl','left')):
    if k_ in SB:engraved(s_,k_,SB[k_],w_,stand=.025,polish=0,ground=(.012,.010,.009))
MT['slab']=s_.m
def plate():                                                             # what they had: a piece of a green locker door, its paint left on, the rivets bright
    h=M('patch');big,mid=h.noise(.8,5,.6),h.noise(4.2,7,.68);c=h.mix(h.rng(big,.32,.68),(.050,.068,.044),(.085,.110,.070));k=h.add(h.mul(worn(h),.85),h.mul(h.rng(mid,.50,.80),.52));pr,st=h.rng(k,.50,.54),h.rng(k,.60,.65)
    c=h.mix(pr,c,(.120,.050,.024));c=h.mix(st,c,(.33,.33,.32));g=grime(h);c=h.mix(h.mul(g,.85),c,(.014,.010,.007));h.set(Base_Color=c,Metallic=h.mul(st,.95),Roughness=h.add(h.mix_(st,.60,.34),h.mul(g,.2)),Normal=h.bump(h.inv(pr),.8,.010));return h.m
MT['patch']=plate()
def rubber(name,lo=(.013,.013,.013),hi=(.034,.032,.030)):
    h=M(name);big,peb=h.noise(.7,5),h.noise(26,3,.55);c=h.mix(h.rng(big,.35,.65),lo,hi);cr=h.rng(h.noise(3.2,6,.72,dist=1.0),.60,.66);c=h.mix(h.mul(cr,.5),c,(.070,.064,.056))
    _finish(h,c,0.0,h.rng(big,.42,.66,.64,.44),h.bump(peb,.28,.006,h.bump(h.math('SUBTRACT',1.0,cr),.35,.01)),(.105,.098,.088),.8,(.030,.022,.016));return h.m
MT['pads']=rubber('pads');MT['fore']=rubber('fore')
# ---- the rocket (ROCKA0): brown, a tail that was green, red on it. The loaded one wears the same paint, so it asks for the same places
def paintjob(name,x0,z0,lo,hi,extra=None,chips=1.0):
    h=M(name);sp=h.xyz();x=h.math('SUBTRACT',sp[0],x0);big,mid,spot=h.noise(.7,5,.6),h.noise(4.0,7,.66),h.noise(6.5,6,.72);c=h.mix(h.rng(big,.32,.68),lo,hi)
    if extra:c=extra(h,x,c)
    k=h.add(h.mul(worn(h),.85*chips),h.mul(h.rng(spot,.46,.70),.60*chips));sc=h.mul(h.rng(h.noise(2.0,3,.6,stretch=(.12,2.0,10.0)),.655,.69),h.rng(big,.44,.58));k=h.most(k,h.mul(sc,.63))
    pr,st=h.rng(k,.52,.55),h.rng(k,.615,.65);c=h.mix(pr,c,(.205,.060,.030));c=h.mix(st,c,(.36,.355,.34));g=grime(h);c=h.mix(h.mul(g,.8),c,(.020,.013,.008))
    h.set(Base_Color=c,Metallic=h.mul(st,.95),Roughness=h.add(h.mix_(st,h.rng(mid,.3,.7,.40,.54),.32),h.mul(g,.25)),Normal=h.bump(h.math('SUBTRACT',1.0,h.add(h.mul(pr,.6),h.mul(st,.4))),.9,.010,h.bump(mid,.08,.01)));return h
def band(h,x,a,b):n=h.mul(h.math('SUBTRACT',h.noise(5,4),.5),.05);y=h.add(x,n);return h.mul(h.rng(y,a,a+.03),h.rng(y,b,b-.03))
BROWN=((.112,.066,.030),(.205,.128,.062));RED=(.300,.028,.016);CREAM=(.60,.52,.36)
mot=lambda h,x,c:h.mix(band(h,x,5.02,5.34),h.mix(band(h,x,4.0,4.80),c,(.030,.078,.030)),(.56,.40,.07))
for a_,x_,z_ in(('h',D0,0.0),('m',D0+.35,3.85)):
    q_=paintjob(a_+'motor',x_,z_,*BROWN,mot);MT[a_+'motor']=painton(q_,'motor','round',(0,z_),1.80,CREAM,.75,dx=x_).m
    MT[a_+'tail']=paintjob(a_+'tail',x_,z_,(.024,.060,.024),(.048,.110,.044),lambda h,x,c:h.mix(h.mul(h.rng(x,1.6,.2),.55),c,(.030,.022,.014))).m
    n_=M(a_+'nozzle');sp_=n_.xyz();x__=n_.math('SUBTRACT',sp_[0],x_);r__=n_.math('SQRT',n_.add(n_.mul(sp_[1],sp_[1]),n_.mul(n_.math('SUBTRACT',sp_[2],z_),n_.math('SUBTRACT',sp_[2],z_))));m__=n_.noise(4,6,.6)
    cu_=n_.mix(n_.rng(m__,.3,.7),(.30,.150,.070),(.56,.300,.140));cu_=n_.mix(n_.mul(n_.rng(x__,.0,.9),.72),cu_,(.045,.028,.020));d__=n_.mul(n_.rng(r__,.44,.40),n_.rng(x__,1.0,1.2));n_.set(Base_Color=n_.mix(d__,cu_,(.46,.050,.022)),Metallic=n_.inv(d__),Roughness=n_.add(n_.rng(m__,.3,.7,.24,.38),n_.mul(d__,.35)));MT[a_+'nozzle']=n_.m
o_=paintjob('hogive',D0,0,(.190,.112,.044),(.330,.205,.085),lambda h,x,c:h.mix(h.most(band(h,x,11.16,11.62),band(h,x,14.0,14.22)),c,RED));MT['hogive']=painton(o_,'nose','round',(0,0),.60,RED,.6,dx=D0).m
CAM=dict(hero=((-.55,-1,.42),(15,0,-1),108,0,.44),left=((-.40,1,.34),(15,0,-1),108,0,.40),drum=((-1,.42,.62),(-19,0,1.5),40,0,.85),eye=((-1,.13,.36),(6,0,0),86,0,.80),muzzle=((1,-.55,.34),(52,0,0),48,0,.80),work=((-.3,1,.42),(6,0,0),56,0,.60),neck=((-.35,1,.45),(30,0,0),50,0,.60),rocket=((-.35,1,.40),(D0+8.5,0,0),32,0,.55),tail=((-1,.6,.35),(D0+5,0,0),30,0,.75))
STAGE=dict(fstop=11,wall=70,exp=.75)
# baked out in the light: what turns, what lies in what, what is in his hand
APART={k:(-60,0,0) for k in('drum','rim','sleeve')};APART.update(arbor=(-110,0,0),trigger=(0,0,-30),liner=(0,0,-90),mtail=(0,0,60),mnozzle=(0,0,60),mmotor=(0,0,60),pads=(0,0,0))
APART.update({k:(0,0,110) for k in('htail','hnozzle','hmotor','hogive','hfuze','hwire','hseal')})
def pose(shot):
    """For a picture only: a rocket in each chamber, and the one for his hand by itself or not at all."""
    own=[o for o in bpy.data.objects if o.name[0]=='h' and o.name in MT and o.name!='head'];held=shot in('rocket','tail')
    if held:keep_=set(o.name for o in own)|{'wall'}
    for o in list(bpy.data.objects):
        if o.type=='MESH' and (o.name not in keep_ if held else o in own):bpy.data.objects.remove(o)
    for n in() if held else('mtail','mnozzle','mmotor'):
        for k in range(1,5):
            o=bpy.data.objects[n];q=o.copy();bpy.context.scene.collection.objects.link(q);q.rotation_euler=(k*2*math.pi/5,0,0)
