# Doom's chainsaw. It came to Mars by mistake and has been used ever since: chipped, oiled, sooty, and never quite washed.
BO=json.load(open(W_+'boards.json'))
R_,S_=5.395,1.3
PX=lambda p:(p-9.6)*S_
PZ=lambda q:(16.4-q)*S_
OILY,OLD,FRESH,SOOTY,RUSTY=(.0065,.0052,.0040),(.040,.0050,.0028),(.105,.0070,.0040),(.0060,.0058,.0056),(.120,.048,.018)
def was(m,k):
    i=m.bs.inputs[k]
    if i.is_linked:return i.links[0].from_socket
    v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
def over(m,mask,col,rough=.4,metal=0.0):
    """Something lying on the surface: oil, blood, soot, rust."""
    m.set(Base_Color=m.mix(mask,was(m,'Base Color'),col),Roughness=m.mix_(mask,was(m,'Roughness'),rough),Metallic=m.mix_(mask,was(m,'Metallic'),metal));return m
def spot(m,c,size,ragged=1.0,soft=.45):
    """1 in the middle of a place, nothing outside it, its edge as ragged as a stain's."""
    x,y,z=m.xyz();q=0.0
    for v,a,b in zip((x,y,z),c,size):
        if b:t=m.math('DIVIDE',m.math('SUBTRACT',v,a),b);q=m.add(m.mul(t,t),q)
    d=m.add(m.math('SQRT',q),m.mul(m.math('SUBTRACT',m.noise(.85,7,.66),.5),1.9*ragged));return m.rng(d,1.0,1.0-soft)
def last(x):return M.all[-1]                                            # the M behind a material that was just made
def nooks(m,much=1.0):return m.mul(m.most(m.rng(m.ao(.7,8),.72,.25),m.rng(m.bend,-.04,-.35)),much)
def splashes(m,scale=1.0,a=.63,b=.66,stretch=None):
    """Drops, small and large, thrown one way."""
    v=m.n('ShaderNodeTexVoronoi',i_Scale=scale,feature='SMOOTH_F1');co=m.co
    if stretch:mp=m.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;m.L(co,mp.inputs[0]);co=mp.outputs[0]
    m.L(co,v.inputs[0]);return m.math('MULTIPLY',m.rng(m.add(v.outputs[0],m.mul(m.math('SUBTRACT',m.noise(3.5*scale,5,.6),.5),.5)),.20,.15),m.rng(m.noise(.35*scale,3),a-.12,b),cl=True)

def gunblack(name,much=1.0,rust=.55):
    """The shotgun's black: thin to grey on its edges, scratched, brown freckles that oil has held."""
    h=M(name);big,mid,fine=h.noise(.40,4),h.noise(2.6,7,.65),h.noise(55,2,.5,stretch=(.08,1,1))
    c=h.mix(h.rng(mid,.32,.68),(.011,.0125,.015),(.026,.030,.036));c=h.mix(h.rng(big,.42,.68,0,.60),c,(.045,.046,.047))
    sc=h.mul(h.most(h.rng(h.noise(1.1,2,.5,stretch=(.22,1.2,7.0),dist=.35),.70,.725),h.rng(h.noise(1.3,2,.5,stretch=(1.4,1.2,.20),dist=.5),.715,.74)),h.rng(big,.50,.64));fr=h.mul(h.rng(h.noise(7,8,.74),.60,.70),h.rng(big,.60,.40))
    c=h.mix(h.mul(fr,rust),c,(.105,.052,.026));w=h.most(h.mul(worn(h),much),h.mul(sc,.30));c=h.mix(w,c,(.42,.42,.42));g=grime(h);c=h.mix(h.mul(g,.75),c,(.011,.009,.007))
    r=h.add(h.rng(mid,.3,.7,.20,.33),h.mul(g,.35));r=h.add(r,h.mul(fr,.30));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),h.mul(fr,.45))),Roughness=r,Normal=h.bump(fr,.35,.006,h.bump(fine,.10,.002)))
    return h

# ---- the paint
def orange(name):
    m=last(painted(name,(.60,.135,.010),(.34,.066,.007),primer=(.26,.24,.20),chips=1.42,gloss=.40,under=(.36,.36,.36)))
    over(m,m.mul(m.rng(m.noise(.45,5,.6),.50,.72),.45),(.20,.050,.010),.55)                              # gone brown where the heat and the hands were
    return m
o=orange('orange')
def knocked(m,places,metal=(.40,.395,.385),primer=(.27,.255,.215)):
    """Where it has been put down, leaned and dropped: paint gone in flakes, primer round the bare metal."""
    k=0.0
    for c,size in places:k=m.most(spot(m,c,size,.8,.9),k)
    n=m.add(m.noise(1.7,9,.74),m.mul(k,.17));over(m,m.mul(m.rng(n,.660,.668),m.rng(k,.02,.10)),primer,.66);bare_=m.mul(m.rng(n,.690,.698),m.rng(k,.02,.10));over(m,bare_,metal,.36,1.0)
    m.set(Normal=m.bump(m.math('SUBTRACT',1.0,m.rng(n,.655,.672)),.45,.010,m.bs.inputs['Normal'].links[0].from_socket));return m
knocked(o,(((PX(1.2),0,PZ(20.4)),(4.2,0,3.6)),((PX(13.6),0,PZ(22.0)),(3.4,0,2.2)),((PX(1.0),0,PZ(13.0)),(3.0,0,2.2)),((PX(8),0,PZ(22.6)),(9,0,1.5)),((PX(10.6),0,PZ(14.4)),(1.9,0,1.5))))
over(o,o.mul(nooks(o),.80),OILY,.34)
over(o,o.mul(spot(o,(PX(8.5),0,PZ(22.8)),(9.5,0,2.9)),.90),OILY,.26)                                      # what leaks, leaks downward
over(o,o.mul(spot(o,(PX(8.0),0,PZ(12.4)),(2.6,2.6,1.2)),.75),OILY,.22)                                     # and is spilt round the caps
over(o,o.mul(spot(o,(PX(12.9),0,PZ(15.2)),(3.6,0,5.2)),.62),OLD,.42)
over(o,o.mul(o.mul(splashes(o,.9),spot(o,(PX(10.5),0,PZ(15.5)),(8.5,0,6.5),.6,.6)),.92),OLD,.30)
engraved(o,'stenl',BO['stenl'],'left',stand=.003,polish=0,gold=(.012,.012,.013),paint=True)
MT['casing']=o.m
c=orange('orange2');knocked(c,(((PX(22.1),0,PZ(12.6)),(2.2,0,2.6)),((PX(18.2),0,PZ(20.8)),(2.4,0,2.2)),((PX(17.4),0,PZ(16)),(1.2,0,2.6))));over(c,c.mul(nooks(c),.85),OILY,.30);over(c,c.mul(spot(c,(PX(20.4),0,PZ(21.2)),(3.6,0,3.0)),.90),OILY,.24);over(c,c.mul(spot(c,(PX(22.2),0,PZ(15.8)),(1.9,0,7.5)),.85),OLD,.36);over(c,c.mul(splashes(c,1.1),.9),OLD,.28)
MT['clutch']=c.m
y=last(painted('yellow',(.62,.375,.030),(.42,.225,.020),primer=(.30,.070,.010),chips=1.25,gloss=.42,under=(.36,.36,.36)))
over(y,y.mul(nooks(y),.8),OILY,.34);over(y,y.mul(splashes(y,1.0),.85),OLD,.30);over(y,y.mul(spot(y,(PX(20.5),0,PZ(21.5)),(2.5,0,2.4)),.85),OILY,.26)
MT['trim']=MT['stripe']=y.m
k=last(painted('castblack',(.026,.026,.027),(.013,.013,.014),primer=(.10,.098,.094),chips=1.05,gloss=.44,under=(.34,.335,.33)))   # painted magnesium: grey under the black
over(k,k.mul(nooks(k),.8),OILY,.30);over(k,k.mul(spot(k,(PX(18),0,PZ(23.2)),(8,0,2.8)),.80),OILY,.22);over(k,k.mul(spot(k,(PX(22.2),0,PZ(17)),(1.6,0,6.5)),.80),OLD,.40)
MT['crank']=k.m
s=last(painted('starter',(.026,.026,.027),(.013,.013,.014),primer=(.10,.055,.035),chips=1.2,gloss=.42));over(s,s.mul(nooks(s),.7),(.055,.045,.034),.8);MT['starter']=s.m
f=last(painted('fins',(.040,.039,.038),(.020,.0195,.019),primer=(.105,.100,.094),chips=.95,gloss=.56,under=(.36,.35,.34)))        # black once; the heat has greyed it, and dust sits between
over(f,f.mul(nooks(f),.72),(.030,.023,.016),.85);over(f,f.mul(spot(f,(PX(21.2),0,PZ(8.6)),(3.2,0,5.5)),.70),SOOTY,.80);over(f,f.mul(splashes(f,.8),.8),OLD,.38);MT['engine']=f.m

# ---- the muffler: steel that has been red hot, straw, violet and blue where it cooled, soot round its mouth, rust in its seams
def muffler():
    m=M('muffler');x,yy,z=m.xyz();n=m.noise(.55,5,.6,dist=.8);mid=m.noise(4,7,.66)
    t=m.add(m.rng(x,PX(20.4),PX(26.9)),m.mul(m.math('SUBTRACT',n,.5),.75));r_=m.n('ShaderNodeValToRGB');e=r_.color_ramp.elements
    for i,(p,c) in enumerate(((.05,(.250,.240,.225)),(.27,(.330,.235,.120)),(.43,(.270,.120,.070)),(.55,(.175,.085,.155)),(.68,(.090,.110,.235)),(.86,(.150,.145,.140)))):
        q=e[i] if i<2 else e.new(p);q.position=p;q.color=(*c,1)
    m.L(t,r_.inputs[0]);c=m.mix(m.rng(mid,.35,.7,0,.45),r_.outputs[0],(.070,.060,.052));c=m.mix(m.mul(worn(m),.7),c,(.52,.50,.47))
    m.set(Base_Color=c,Metallic=1.0,Roughness=m.rng(mid,.3,.7,.28,.46),Normal=m.bump(mid,.12,.008))
    ru=m.mul(m.most(nooks(m,.9),m.rng(m.noise(1.1,8,.72),.56,.68)),.80);over(m,ru,m.mix(m.rng(mid,.35,.7),(.050,.018,.008),RUSTY),.85)
    over(m,m.mul(spot(m,(PX(26.9),0,PZ(9.9)),(2.7,3.4,2.5),.7,.75),.96),SOOTY,.92);return m.m
MT['muffler']=muffler()
g=last(iron('gauze',(.060,.055,.052),(.020,.018,.018),(.6,.8)));MT['gauze']=g.m

# ---- bar and chain
def bar():
    m=M('bar');big,mid=m.noise(.30,5,.6),m.noise(2.6,7,.66);ln=m.noise(7,3,.6,stretch=(.03,1,1));x,yy,z=m.xyz();az=m.math('ABSOLUTE',z)
    lg=m.noise(.42,7,.70,stretch=(.16,1,1.5),dist=.35);pt=m.rng(m.add(m.add(lg,m.mul(m.math('SUBTRACT',mid,.5),.30)),m.mul(m.rng(az,1.2,R_-1.0),.085)),.605,.580);rail=m.rng(az,R_-1.75,R_-1.15);tip=m.rng(x,62.0,66.5);pt=m.mul(m.mul(pt,m.inv(m.mul(m.most(rail,tip),m.rng(mid,.25,.55)))),m.inv(m.mul(worn(m),.9)))      # black lacquer (his drawing's bar is black), rubbed off by wood, bone and the chain
    st=m.mix(m.rng(ln,.35,.68),(.165,.166,.168),(.335,.335,.332));st=m.mix(m.rng(big,.45,.70,0,.5),st,(.105,.100,.096));bl=m.mix(m.rng(mid,.3,.7),(.012,.012,.013),(.026,.026,.027))
    sc=m.mul(m.rng(m.noise(1.6,2,.5,stretch=(.10,1,5.0),dist=.4),.69,.715),m.rng(big,.42,.60));pt=m.mul(pt,m.inv(m.mul(sc,.85)))
    m.set(Base_Color=m.mix(pt,m.mix(m.mul(worn(m),.7),st,(.60,.60,.59)),bl),Metallic=m.math('SUBTRACT',1.0,m.mul(pt,.75)),Roughness=m.mix_(pt,m.rng(ln,.3,.7,.24,.40),.36),Normal=m.bump(pt,.35,.006,m.bump(ln,.10,.003)))
    for k,w in(('barr','side'),('barl','left')):engraved(m,k,BO[k],w,stand=.012,polish=0,ground=(.16,.155,.15))
    over(m,m.mul(m.rng(m.noise(1.7,8,.74),.60,.68),m.rng(big,.62,.42,0,.75)),RUSTY,.80)
    old=m.mul(m.rng(m.noise(.62,8,.70,stretch=(.42,1,1.25),dist=.5),.53,.62),m.rng(m.add(x,m.mul(big,22)),36,54));over(m,m.mul(old,.90),m.mix(m.rng(mid,.42,.66),(.066,.0070,.0040),(.018,.0040,.0030)),m.rng(mid,.3,.7,.30,.62))      # dried, layer on layer, thickest toward the nose
    over(m,m.mul(m.mul(splashes(m,1.2,.55,.60,(.55,1,1)),m.rng(x,34,46)),.95),FRESH,.20)
    oil=m.math('MULTIPLY',m.rng(m.add(az,m.mul(m.math('SUBTRACT',m.noise(.8,6,.62,stretch=(.35,1,1)),.5),3.2)),R_-1.7,R_-.6),m.rng(mid,.2,.5,.55,1),cl=True);over(m,m.mul(oil,.86),OILY,.20,.25)                                       # what the chain throws off, all the way round
    over(m,m.mul(m.rng(m.add(x,m.mul(m.noise(.7,6,.6),7)),25,17),.9),OILY,.20,.2);return m.m
MT['bar']=bar()
def link():
    m=M('link');mid=m.noise(6,6,.6);x,yy,z=m.xyz();up=m.math('SUBTRACT',z,R_);c=m.mix(m.rng(mid,.3,.7),(.115,.112,.108),(.215,.210,.203));top=m.rng(up,.48,.74);c=m.mix(m.mul(top,.85),c,m.mix(m.rng(mid,.3,.7),(.46,.455,.44),(.62,.615,.60)))      # the hard chrome of the teeth, the straps dark with oil
    c=m.mix(m.mul(worn(m),.85),c,(.72,.71,.69));m.set(Base_Color=c,Metallic=1.0,Roughness=m.rng(mid,.3,.7,.20,.34),Normal=m.bump(mid,.08,.004))
    over(m,m.mul(nooks(m),.88),OILY,.26,.2)
    b=m.math('MULTIPLY',m.rng(m.add(m.math('ABSOLUTE',m.math('SUBTRACT',up,.42)),m.mul(m.math('SUBTRACT',m.noise(3.2,6,.65),.5),.95)),.30,.14),1.0,cl=True);over(m,m.mul(b,.90),m.mix(m.rng(mid,.4,.6),OLD,FRESH),.32);return m.m
lk=link()
for n in SPEC['parts']:
    if n.startswith('link'):MT[n]=lk

# ---- plain steel, in four states
def bare(name,rust=.5,oil=.5,soot=0.0,tone=1.0):
    m=M(name);mid=m.noise(4,6,.62);big=m.noise(.6,4);t=lambda a:tuple(x*tone for x in a);c=m.mix(m.rng(mid,.3,.7),t((.225,.224,.220)),t((.370,.367,.360)));c=m.mix(m.mul(worn(m),.75),c,(.64,.635,.62))
    m.set(Base_Color=c,Metallic=1.0,Roughness=m.rng(mid,.3,.7,.24,.38),Normal=m.bump(mid,.08,.004));over(m,m.mul(m.rng(m.noise(3.2,8,.74),.58,.68),rust),RUSTY,.82);over(m,m.mul(nooks(m),oil),OILY,.34);return m
d=bare('dogs',.55,.8,tone=.62);over(d,d.mul(d.rng(d.noise(1.3,7,.68),.46,.58),.85),OLD,.36);MT['dogs']=d.m
MT['rivets']=bare('rivets',.5,.8,tone=.85).m;MT['nuts']=bare('nuts',.32,.85,tone=1.25).m;MT['screws']=bare('screws',.55,.8,tone=.80).m;MT['tether']=bare('tether',.6,.5).m;MT['pins']=bare('pins',.2,.6,tone=1.2).m
MT['splint']=bare('splint',1.0,.7,tone=.80).m;MT['clamps']=bare('clamps',.35,.7,tone=1.15).m
t=bare('strap',.18,.7,tone=1.65);MT['strap']=t.m                                                         # the brightest thing on his drawing
a=bare('plate',.0,.6,tone=1.35);engraved(a,'plate',BO['plate'],'side',stand=.010,polish=0,ground=(.010,.0095,.009));over(a,a.mul(spot(a,(PX(16.9),0,PZ(17.7)),(1.2,0,1.2),.6),.70),OILY,.30);over(a,a.mul(splashes(a,1.4),.9),OLD,.30);MT['plate']=a.m

# ---- handles
def rubber(name,tone=1.0,much=.7):
    h=M(name);big,peb=h.noise(.7,5),h.noise(26,3,.55);t=lambda a:tuple(x*tone for x in a);c=h.mix(h.rng(big,.35,.65),t((.012,.012,.0125)),t((.031,.030,.029)));cr=h.rng(h.noise(3.2,6,.72,dist=1.0),.60,.66);c=h.mix(h.mul(cr,.6),c,t((.075,.070,.064)))
    _finish(h,c,0.0,h.rng(big,.42,.66,.62,.44),h.bump(peb,.30,.006,h.bump(h.math('SUBTRACT',1.0,cr),.4,.01)),(.105,.099,.093),much,(.030,.022,.016));return h
h=rubber('handle',1.0,.9);palm=spot(h,(PX(6.6),0,PZ(6.7)),(4.2,0,2.6),.5,.8);over(h,h.mul(palm,.55),(.040,.034,.029),.22);over(h,h.mul(splashes(h,.8),.8),OLD,.30);MT['handle']=h.m      # polished by one palm
s=rubber('sleeve',.95,1.0);over(s,s.mul(spot(s,(PX(25.6),0,PZ(-.4)),(4.0,0,1.6),.5,.8),.50),(.046,.040,.034),.24);MT['sleeve']=s.m
MT['pull']=rubber('pull',1.25,1.0).m;MT['lead']=rubber('lead',.9,.5).m;MT['plug']=rubber('plug',1.6,.6).m
b=gunblack('hoop',1.25,.85);over(b,b.mul(nooks(b),.6),OILY,.30);over(b,b.mul(spot(b,(PX(28),0,PZ(12.6)),(8,0,1.5)),.75),OLD,.36);over(b,b.mul(splashes(b,.8),.85),OLD,.28);MT['hoop']=b.m
r=last(painted('red',(.46,.012,.010),(.27,.007,.006),primer=(.09,.09,.09),chips=1.15,gloss=.32));over(r,r.mul(nooks(r),.7),OILY,.4);MT['trigger']=r.m
def rope():
    m=M('rope');x,yy,z=m.xyz();n=m.noise(9,4,.6);c=m.mix(m.rng(n,.3,.7),(.33,.265,.165),(.50,.42,.285));c=m.mix(m.rng(m.ao(.10,6),.75,.30),c,(.055,.036,.020))
    wet=m.mul(m.rng(m.noise(.55,5,.62),.40,.62),.72);m.set(Base_Color=m.mix(wet,c,(.060,.042,.025)),Metallic=0.0,Roughness=.82,Normal=m.bump(m.noise(30,3,.6),.35,.008));over(m,m.rng(x,-13.85,-13.98),(.030,.020,.012),.3);return m.m      # grease from the wheel it winds on; a melted end
MT['cord']=rope()
def felt():
    m=M('felt');n=m.noise(1.0,5);w=m.noise(24,3,.6);m.set(Base_Color=m.mix(m.rng(n,.34,.66),(.020,.026,.014),(.062,.082,.040)),Metallic=0.0,Roughness=.95,Normal=m.bump(w,.5,.03));over(m,m.mul(m.rng(w,.52,.66),.55),(.10,.085,.060),.95);return m.m
MT['filter']=felt()
q=last(polymer('capblack',(.020,.0205,.021),(.105,.102,.098)));over(q,q.mul(nooks(q),.7),(.040,.030,.020),.6);MT['fuelcap']=q.m
q=last(polymer('capyellow',(.52,.31,.022),(.62,.47,.20)));over(q,q.mul(nooks(q),.85),OILY,.3);over(q,q.mul(spot(q,(PX(9.6),-1.5,PZ(12)),(1.0,.9,1.2)),.6),OILY,.22);MT['oilcap']=q.m
MT['odd']=MT['eye']=LIB['brass']()

CAM=dict(hero=((-.16,-1,.24),(27,0,4.0),112,0,.36),left=((.16,1,.26),(27,0,4.0),112,0,.36),engine=((-.26,-1,.36),(9,0,5.0),74,0,.70),engleft=((.20,1,.34),(9,0,4.0),62,0,.70),nose=((.62,1,.42),(46,0,2.5),62,0,.62),front=((1,-.62,.36),(24,0,7),62,0,.72),cord=((-1,-.42,.34),(-9,0,1),42,0,.72),teeth=((.50,1,.55),(44,0,5.2),17,0,.55),eye=((-.92,.18,.40),(12,0,3),100,0,.75))
STAGE=dict(fstop=9,wall=70,exp=.55)
# each baked out in the light: the cord out of the casing, the links off the bar, the trigger out of its slot
APART=dict(pull=(-40,0,0),cord=(0,0,-60),trigger=(0,-40,0),link0=(0,0,60),link1=(0,0,75))
APART.update({n:(0,0,60) for n in SPEC['parts'] if n.startswith('link') and n not in APART})
