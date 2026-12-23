# Doom's shotgun. No gold, no scrollwork: it is a working gun, looked after by the people whose life hung on it.
LIB['orange_polymer']=lambda:polymer('orange_polymer',(.86,.20,.012),(.95,.45,.20))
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
q_=gunblack('receiver',1.35,.8)
if os.path.exists(W_+'stampl_1.png'):
    SB=json.load(open(W_+'stamp.json'))
    for k,w in(('stampr','side'),('stampl','left')):engraved(q_,k,SB[k],w,stand=.03,polish=0,ground=(.010,.009,.008))
MT['receiver']=q_.m;MT['barrel']=gunblack('barrel',.8,.45).m;MT['tube']=gunblack('tube',1.0,.7).m;MT['guard']=MT['clamp']=gunblack('guard',1.25,.6).m
def longwood(name,light=1.0):
    """Walnut with its figure running down the gun, oiled by hands for thirty years: pale where a cheek and a palm have been, black where sweat went in."""
    h=M(name);g_=h.noise(.62,7,.62,stretch=(.16,1.5,1.5),dist=1.3);ln=h.noise(5.0,4,.6,stretch=(.05,1.6,1.6));big=h.noise(.28,4)
    c=h.mix(h.rng(g_,.30,.68),tuple(x*light for x in(.034,.011,.005)),tuple(x*light for x in(.205,.074,.026)));c=h.mix(h.rng(ln,.50,.70,0,.62),c,(.030,.011,.005))
    c=h.mix(h.rng(big,.52,.72,0,.45),c,tuple(x*light for x in(.30,.125,.046)));c=h.mix(h.mul(worn(h),.55),c,(.40,.21,.10));g=grime(h);c=h.mix(h.mul(g,.80),c,(.014,.007,.004))
    dent=h.rng(h.noise(1.9,3,.5),.70,.76);h.set(Base_Color=h.mix(h.mul(dent,.5),c,(.040,.016,.007)),Metallic=0.0,Roughness=h.add(h.rng(ln,.4,.7,.30,.48),h.mul(g,.2)),Coat_Weight=.35,Coat_Roughness=.22,Normal=h.bump(h.math('SUBTRACT',1.0,dent),.5,.03,h.bump(ln,.20,.008)));return h
s=longwood('stock')
MT['stock']=s.m;MT['pump']=longwood('pump',1.12).m
def rubber():
    h=M('rubber');big,peb=h.noise(.7,5),h.noise(26,3,.55);c=h.mix(h.rng(big,.35,.65),(.012,.012,.013),(.030,.029,.028));cr=h.rng(h.noise(3.2,6,.72,dist=1.0),.60,.66);c=h.mix(h.mul(cr,.6),c,(.075,.070,.064))
    _finish(h,c,0.0,h.rng(big,.42,.66,.66,.50),h.bump(peb,.30,.006,h.bump(h.math('SUBTRACT',1.0,cr),.4,.01)),(.10,.095,.09),.7,(.030,.022,.016));return h.m
MT['pad']=rubber()
MT['bolt']=LIB['ground']() if 'ground' in LIB else LIB['steel']()
CAM=dict(hero=((-.10,-1,.24),(18.5,0,-4.2),84,0,.34),left=((.12,1,.26),(18.5,0,-4.2),84,0,.34),work=((-.18,-1,.34),(8,0,-2.6),52,0,.55),tubes=((-.12,1,.34),(34,0,-2.0),62,0,.40),muzzle=((1,-.55,.28),(62,0,-1.0),34,0,.75),butt=((-.10,1,.14),(-17,0,-7),44,0,.62),mend=((-.10,-1,.12),(-20,0,-7.5),40,0,.70),eye=((-.96,.16,.30),(10,0,-1),95,0,.75))
STAGE=dict(fstop=9,wall=60,exp=.55)
APART=dict(bolt=(0,-30,0),sbrass=(0,-60,0),shull=(0,-60,0),hbrass=(0,0,60),hred=(0,0,60),brass1=(0,0,-90),red1=(0,0,-90),follower=(0,0,-90))
# the seven in the tube and the one at the port wear the same picture as brass1, red1 and the one in his fingers: all of them out in the light
APART.update({'%s%d'%(k,i):(0,0,-90) for k in('brass','red') for i in range(1,8)});APART.update(mbrass=(0,0,90),mred=(0,0,90),spring=(0,0,-140))
