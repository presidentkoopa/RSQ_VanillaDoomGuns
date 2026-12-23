# Doom's fist: forged iron, blacked in the fire and never painted. Bright only where skin has rubbed it for years; brown where sweat got in.
def forged(name):
    h=M(name);x,y,z=h.xyz();big,mid,fine=h.noise(.55,4),h.noise(2.8,7,.66),h.noise(26,4,.6)
    c=h.mix(h.rng(mid,.32,.68),(.026,.025,.026),(.085,.082,.080));c=h.mix(h.rng(big,.44,.68,0,.6),c,(.125,.120,.116))
    flake=h.rng(h.noise(3.4,8,.74),.57,.61);c=h.mix(h.mul(flake,.75),c,(.150,.146,.142))                                   # fire scale: where it has flaked off, greyer iron and a small step
    rust=h.mul(h.rng(h.noise(5.5,8,.74),.56,.68),h.rng(big,.62,.42));c=h.mix(h.mul(rust,.75),c,h.mix(h.rng(fine,.35,.65),(.120,.048,.020),(.050,.022,.012)))
    # the side the fingers and the palm close on (behind a line that runs down through the four fingers) is rubbed smooth and grey
    back=h.math('SUBTRACT',x,h.add(h.mul(z,.39),.02));rub=h.mul(h.rng(h.add(back,h.mul(h.math('SUBTRACT',mid,.5),.8)),.15,-.45),h.rng(big,.30,.60,.55,1.0))
    c=h.mix(h.mul(rub,.80),c,(.27,.262,.255))
    # and the thorns, dragged through things: bright toward their points, scratched along
    tip=h.rng(h.math('SUBTRACT',x,h.add(h.mul(z,.50),1.75)),.50,2.0);ln=h.noise(3.2,4,.6,stretch=(.22,3.0,3.0));pt=h.mul(tip,h.rng(ln,.34,.62,.25,.95));c=h.mix(pt,c,(.29,.285,.28))
    w=h.mul(worn(h),1.15);c=h.mix(w,c,(.42,.41,.40))
    # the heat of the brazing went out into the iron either side of it: straw, then purple, then blue
    d=h.math('SQRT',h.add(h.math('POWER',h.math('SUBTRACT',x,.78),2.0),h.math('POWER',h.math('SUBTRACT',z,2.62),2.0)));d=h.add(d,h.mul(h.math('SUBTRACT',mid,.5),.30))
    c=h.mix(h.mul(h.rng(d,.36,.16),.70),c,(.34,.20,.070));c=h.mix(h.mul(h.mul(h.rng(d,.24,.36),h.rng(d,.52,.40)),.65),c,(.13,.050,.115));c=h.mix(h.mul(h.mul(h.rng(d,.40,.52),h.rng(d,.80,.58)),.60),c,(.045,.075,.150))
    g=grime(h);c=h.mix(h.mul(g,.80),c,(.013,.010,.008));shine=h.most(h.most(h.mul(rub,.8),pt),w)
    r=h.mix_(shine,h.rng(mid,.3,.7,.46,.62),h.rng(ln,.3,.7,.22,.34));r=h.add(h.add(r,h.mul(rust,.18)),h.mul(g,.25))
    pit=h.rng(h.noise(13,5,.66),.60,.70);nr=h.bump(h.math('SUBTRACT',1.0,h.mul(pit,h.inv(h.mul(shine,.7)))),.55,.012,h.bump(flake,.45,.008,h.bump(ln,.12,.004)))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),h.mul(rust,.70))),Roughness=r,Normal=nr);return h.m
MT['iron']=forged('forged')
def brazed():                                                           # poured by hand: dull gold, black glass of old flux along its edges
    h=M('brazed');mid,fine=h.noise(4.5,6,.62),h.noise(22,4,.6);c=h.mix(h.rng(mid,.32,.68),(.36,.205,.062),(.62,.40,.145));c=h.mix(h.mul(h.rng(h.noise(6,7,.7),.58,.68),.7),c,(.120,.062,.026));c=h.mix(h.mul(worn(h),.8),c,(.80,.58,.25))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.020,.012,.008));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.6)),Roughness=h.add(h.rng(mid,.3,.7,.28,.42),h.mul(g,.25)),Normal=h.bump(fine,.25,.006));return h.m
MT['braze']=brazed()
def wet():                                                              # (little coat: baked, the grey sky in it turned it pink; the game's own lights make it shine, through its roughness) fresh: dark red, nearly black where it lies thick, wet as glass
    h=M('wet');a,b=h.noise(1.7,5,.6),h.noise(8,4,.6);c=h.mix(h.rng(a,.32,.66),(.062,.0014,.0009),(.180,.0050,.0030));c=h.mix(h.mul(h.rng(h.bend,.0,-.35),.7),c,(.030,.001,.001))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.08,.16),Specular_IOR_Level=.22,Coat_Weight=.22,Coat_Roughness=.05,Normal=h.bump(a,.20,.010));return h.m
def dried():                                                            # an hour later: brown, dull, crazed, thin places gone to rust colour
    h=M('dried');a,b=h.noise(2.0,6,.62),h.noise(9,6,.68);v=h.n('ShaderNodeTexVoronoi',i_Scale=6.5,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);cr=h.rng(v.outputs[0],.045,.0)
    c=h.mix(h.rng(a,.32,.68),(.026,.0065,.0045),(.070,.0170,.0095));c=h.mix(h.mul(h.rng(b,.54,.70),.6),c,(.105,.034,.017));c=h.mix(h.mul(cr,.75),c,(.012,.005,.004))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.56,.76),Normal=h.bump(h.math('SUBTRACT',1.0,cr),.5,.010,h.bump(b,.25,.006)));return h.m
_w,_d=wet(),dried()
for k in '123':MT['blood'+k],MT['dry'+k]=_w,_d
def ember():                                                            # iron out of the fire: bright red at the point, deep red at the root, black scale crawling over it. It gives its light at any `glow`: the part itself is what is switched
    h=M('ember');x,y,z=h.xyz();a,b=h.noise(1.9,6,.64,dist=.8),h.noise(6.5,6,.70);t=h.rng(h.add(h.math('SUBTRACT',x,h.add(h.mul(z,.50),1.50)),h.mul(h.math('SUBTRACT',a,.5),1.2)),.1,2.5)
    scale=h.mul(h.rng(b,.50,.62),h.rng(t,.95,.25,.15,.95));col=h.mix(t,(.62,.010,.0015),(1.0,.105,.010))
    h.set(Base_Color=h.mix(scale,(.090,.012,.006),(.016,.012,.011)),Metallic=0.0,Roughness=.70,Emission_Color=col,Emission_Strength=h.mul(h.rng(t,0,1,.26,.95),h.inv(h.mul(scale,.88))),Normal=h.bump(b,.3,.008));return h.m
MT['hot']=ember()
CAM=dict(hero=((.85,-.75,.42),(1.2,1.8,-.8),16,0,1.0),bar=((-.85,.75,.35),(.3,1.9,-.8),16,0,1.0),mend=((.05,-.25,1),(.9,2.2,1.9),12,0,1.2),front=((1,-.20,.22),(1.2,1.7,-.8),17,0,.8))
STAGE=dict(fstop=9,wall=40,exp=.55)
# each film is lit by itself, away from the iron and from each other
APART=dict(blood1=(0,60,0),blood2=(0,120,0),blood3=(0,180,0),dry1=(0,-60,0),dry2=(0,-120,0),dry3=(0,-180,0),hot=(0,0,240))
