# Doom 2's super shotgun. Its sister's wood and steel (../shotgun_forged/look.py), treated worse.
@material
def red_hull(h):                                                        # waxed paper and plastic, scuffed pale on the ribs
    big,mid=h.noise(.9,5),h.noise(7,5,.6);c=h.mix(h.rng(big,.35,.65),(.30,.010,.008),(.52,.022,.014));_finish(h,c,0.0,h.rng(mid,.3,.7,.30,.46),h.bump(mid,.08,.006),(.72,.30,.24),.5);h.set(Coat_Weight=.25,Coat_Roughness=.2)
def gunblack(name,much=1.0,rust=.55,marks=None):
    """Blued black, deep and even once. Now thin to grey on its edges, scratched where it has been leaned on walls, brown freckles that oil has held."""
    h=M(name);big,mid,fine=h.noise(.40,4),h.noise(2.6,7,.65),h.noise(55,2,.5,stretch=(.08,1,1))
    c=h.mix(h.rng(mid,.32,.68),(.011,.0125,.015),(.026,.030,.036));c=h.mix(h.rng(big,.42,.68,0,.60),c,(.045,.046,.047))
    sc=h.mul(h.most(h.rng(h.noise(1.1,2,.5,stretch=(.22,1.2,7.0),dist=.35),.70,.725),h.rng(h.noise(1.3,2,.5,stretch=(1.4,1.2,.20),dist=.5),.715,.74)),h.rng(big,.50,.64));fr=h.mul(h.rng(h.noise(7,8,.74),.60,.70),h.rng(big,.60,.40))
    c=h.mix(h.mul(fr,rust),c,(.105,.052,.026));w=h.most(h.mul(worn(h),much),h.mul(sc,.30));c=h.mix(w,c,(.42,.42,.42));g=grime(h);c=h.mix(h.mul(g,.75),c,(.011,.009,.007))
    r=h.add(h.rng(mid,.3,.7,.20,.33),h.mul(g,.35));r=h.add(r,h.mul(fr,.30));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),h.mul(fr,.45))),Roughness=r,Normal=h.bump(fr,.35,.006,h.bump(fine,.10,.002)))
    return h
def longwood(name,light=1.0):
    """Walnut with its figure running down the gun, oiled by hands for thirty years: pale where a cheek and a palm have been, black where sweat went in."""
    h=M(name);g_=h.noise(.62,7,.62,stretch=(.16,1.5,1.5),dist=1.3);ln=h.noise(5.0,4,.6,stretch=(.05,1.6,1.6));big=h.noise(.28,4)
    c=h.mix(h.rng(g_,.30,.68),tuple(x*light for x in(.034,.011,.005)),tuple(x*light for x in(.205,.074,.026)));c=h.mix(h.rng(ln,.50,.70,0,.62),c,(.030,.011,.005))
    c=h.mix(h.rng(big,.52,.72,0,.45),c,tuple(x*light for x in(.30,.125,.046)));c=h.mix(h.mul(worn(h),.55),c,(.40,.21,.10));g=grime(h);c=h.mix(h.mul(g,.80),c,(.014,.007,.004))
    dent=h.rng(h.noise(1.9,3,.5),.70,.76);h.set(Base_Color=h.mix(h.mul(dent,.5),c,(.040,.016,.007)),Metallic=0.0,Roughness=h.add(h.rng(ln,.4,.7,.30,.48),h.mul(g,.2)),Coat_Weight=.35,Coat_Roughness=.22,Normal=h.bump(h.math('SUBTRACT',1.0,dent),.5,.03,h.bump(ln,.20,.008)));return h
def was(h,k):
    i=h.bs.inputs[k]
    if i.is_linked:return i.links[0].from_socket
    v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
def lay(h,k,col,metal=None,rough=None):
    """Something lying on a material that is already made: k says where, 0 to 1."""
    h.set(Base_Color=h.mix(k,was(h,'Base Color'),col))
    if metal is not None:h.set(Metallic=h.mix_(k,was(h,'Metallic'),metal))
    if rough is not None:h.set(Roughness=h.mix_(k,was(h,'Roughness'),rough))
BORE_,BREECH_,MOUTH_=1.98,3.28,48.16
def off(h):                                                             # how far a place is from the middle of its barrel
    p=h.xyz();y=h.math('SUBTRACT',h.math('ABSOLUTE',p[1]),BORE_);return h.math('SQRT',h.add(h.mul(y,y),h.mul(p[2],p[2]))),p
def tubes():
    """Black, gone blue and straw where the last hand's breadth has been hot too often, sooted at the mouth; bare steel at the breech and inside."""
    h=gunblack('tubes',1.05,.6);r,p=off(h);n=h.noise(.9,5,.6);x=h.add(p[0],h.mul(h.math('SUBTRACT',n,.5),7.0))
    out=h.rng(r,1.55,1.62);hot=h.mul(out,h.rng(h.noise(1.7,6,.62),.36,.60))
    lay(h,h.mul(hot,h.mul(h.rng(x,33,38),h.rng(x,42.5,40,0,.75))),(.030,.040,.085))
    lay(h,h.mul(hot,h.mul(h.rng(x,40,42.5),h.rng(x,45.5,43.5,0,.75))),(.085,.040,.060))
    lay(h,h.mul(hot,h.mul(h.rng(x,43.5,45.5),h.rng(x,49.5,47.5,0,.75))),(.150,.095,.045))
    inn=h.rng(r,1.56,1.50);ln=h.noise(30,3,.6,stretch=(.05,1,1));lay(h,inn,h.mix(h.rng(ln,.3,.7),(.075,.073,.070),(.21,.205,.20)),.9,.34)       # inside: bright once, leaded and streaked
    cut=h.mul(h.rng(p[0],MOUTH_-.16,MOUTH_-.09),h.rng(r,1.80,1.70));saw=h.noise(20,2,.5,stretch=(.2,.12,1.6));lay(h,cut,h.mix(h.rng(saw,.35,.65),(.12,.115,.11),(.42,.41,.40)),1.0,.38)      # where the saw went
    lay(h,h.mul(h.rng(p[0],45.6,48.2),h.rng(h.noise(2.4,6,.65),.42,.62,0,.8)),(.010,.009,.009),.15,.75)                                  # soot
    end=h.rng(p[0],BREECH_+.035,BREECH_+.015);lay(h,end,h.mix(h.rng(h.noise(3,6),.3,.7),(.20,.20,.20),(.50,.50,.50)),1.0,.30)
    ring=h.mul(end,h.mul(h.rng(r,1.80,1.25),h.rng(h.noise(3.4,6,.65),.40,.62,0,.85)));lay(h,ring,(.018,.015,.013),.3,.6)
    return h
MT['barrell']=MT['barrelr']=tubes().m
MT['action']=gunblack('action',1.30,.8).m
q_=gunblack('lump',1.25,.8)
gr=q_.rng(q_.add(q_.mul(q_.noise(.45,4,.5),.55),q_.mul(q_.noise(4.5,8,.74),.45)),.455,.475);gr=q_.mul(gr,q_.inv(q_.mul(worn(q_),.9)));gr=q_.mul(gr,q_.rng(q_.xyz()[2],-4.45,-4.35))
lay(q_,q_.mul(gr,.92),q_.mix(q_.rng(q_.noise(2.0,5),.3,.7),(.020,.028,.011),(.036,.047,.018)),.0,.55)                                       # the drawing's green: army paint, most of it gone
if os.path.exists(W_+'stampl_1.png'):
    SB=json.load(open(W_+'stamp.json'))
    for k,w in(('stampr','side'),('stampl','left')):engraved(q_,k,SB[k],w,stand=.03,polish=0,ground=(.010,.009,.008))
MT['lump']=q_.m
MT['guard']=MT['tang']=MT['iron']=MT['bands']=MT['rib']=MT['underrib']=gunblack('fittings',1.30,.6).m
def iron_plate():
    h=gunblack('butt',1.9,1.3);b=h.mul(h.rng(h.noise(.62,6,.65,dist=.8),.54,.62),h.rng(h.bend,.30,-.10));lay(h,h.mul(b,.85),(.045,.0055,.0035),.1,.42);return h.m                # what is brown and will not come off
MT['butt']=iron_plate()
def scrap():
    """Strap iron out of a crate, filed, never finished: grey, brown in its pits."""
    h=M('scrap');big,mid=h.noise(.8,5),h.noise(5,7,.68);ln=h.noise(24,2,.5,stretch=(.06,1,1.0));c=h.mix(h.rng(ln,.3,.7),(.13,.128,.125),(.30,.295,.285));ru=h.mul(h.rng(mid,.50,.66),h.rng(big,.62,.38));c=h.mix(h.mul(ru,.85),c,(.105,.046,.018))
    _finish(h,c,h.math('SUBTRACT',1.0,h.mul(ru,.8)),h.add(h.rng(ln,.3,.7,.30,.44),h.mul(ru,.3)),h.bump(h.math('SUBTRACT',1.0,ru),.4,.010,h.bump(ln,.15,.003)),(.50,.49,.47),.8,(.016,.010,.007));return h.m
MT['straps']=scrap()
s=longwood('stock',.92);b=s.mul(s.rng(s.bend,-.10,-.40),1.0);lay(s,s.mul(b,.75),(.010,.006,.004),0.0,.7);MT['stock']=s.m;MT['forend']=longwood('forend',1.04).m
def standing():
    h=M('standing');ln=h.noise(26,3,.6,stretch=(1,1,.10));r,p=off(h);big=h.noise(2.2,6,.65);c=h.mix(h.rng(ln,.3,.7),(.34,.34,.345),(.58,.58,.59));_finish(h,c,1.0,h.rng(ln,.3,.7,.24,.36),h.bump(ln,.12,.002),(.7,.7,.7),.6)
    burnt=h.mul(h.mul(h.rng(r,.45,.62),h.rng(r,1.95,1.20)),h.rng(big,.36,.60,.15,.92));lay(h,burnt,(.020,.017,.015),.35,.58);return h.m
MT['face']=standing()
CAM=dict(coming=((.70,-1,.30),(9,0,-5.0),74,0,.46),hero=((-.10,-1,.24),(5,0,-5.0),90,0,.40),left=((.12,1,.26),(5,0,-5.0),90,0,.40),work=((-.40,-1,.50),(6,0,-2.0),40,0,.62),eye=((-.92,.18,.42),(6,0,0),44,0,.80),muzzle=((1,-.50,.26),(46,0,-1.0),28,0,.75),butt=((-.25,-1,.16),(-22,0,-8),52,0,.66),broken=((-.72,-.62,.46),(7,0,1),46,0,.70))
STAGE=dict(fstop=9,wall=60,exp=.55)
# shut, the barrels cover the face, the floor and their own chambers: they are lit away from it, all together, and so is everything they eat
APART={k:(0,0,70) for k in('barrell','barrelr','lump','iron','rib','bead','underrib','bands','screwsup','forend')}
APART.update({k:(0,0,150) for k in('hbrass1','hred1','hbrass2','hred2','mbrass1','mred1','mbrass2','mred2')});APART.update(trigger=(0,-30,0))
def pose(shot):                                                         # only for a picture: the pair in his fingers is put away, and `broken` shows it open
    for o in list(bpy.data.objects):
        if o.name in('hbrass1','hred1','hbrass2','hred2'):bpy.data.objects.remove(o)
        elif shot=='broken' and (o.name in APART) and o.name!='trigger':
            H=Matrix.Translation((11.36,0,-5.2));o.matrix_world=H@Matrix.Rotation(math.radians(44),4,'Y')@H.inverted()
