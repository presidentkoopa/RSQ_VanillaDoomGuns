# Castle Wolfenstein's own surfaces: a prison in blue stone under a castle in grey, a workshop of teal and polished steel, a hoard in yellow gold. Runs after shelf.py.
def hewn(name,dark,light,edge,spark=None,slime=None,rough=.80):         # big hand-dressed blocks: chisel marks, pale broken edges, black in the joints
    h=M(name);a,b=h.noise(1.2,7,.64,dist=.4),h.noise(6.5,7,.72);ch=h.noise(3.2,4,.6,stretch=(.5,1.6,2.2),dist=.8);c=h.mix(h.rng(h.add(h.mul(a,.6),h.mul(b,.4)),.34,.64),dark,light);c=h.mix(h.mul(h.rng(ch,.54,.68),.45),c,tuple(x*.45 for x in dark))
    if spark:c=h.mix(h.mul(h.rng(h.noise(15,3,.6),.70,.75),.8),c,spark)
    g=grime(h);wet=0.0
    if slime:wet=h.most(h.rng(h.add(h.mul(h.noise(1.0,6,.62,stretch=(1.2,1.2,.5),dist=.8),.8),h.mul(b,.2)),.485,.515),h.mul(g,.7));c=h.mix(wet,c,h.mix(h.rng(b,.35,.65),tuple(x*.45 for x in slime),slime))
    else:c=h.mix(h.mul(g,.92),c,tuple(x*.10 for x in dark))
    w=h.mul(h.rng(h.bend,.06,.36),h.rng(b,.36,.60,.25,1));w=h.mul(w,h.inv(wet)) if slime else w;c=h.mix(h.mul(w,.72),c,edge);h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(wet,rough,.20) if slime else rough,Normal=h.bump(h.add(h.mul(b,.7),h.mul(ch,.5)),.70,.035))
    if slime:h.set(Coat_Weight=h.mul(wet,.8),Coat_Roughness=.08)
    return h.m
LIB.update(prison_stone=lambda:hewn('prison_stone',(.004,.008,.110),(.018,.036,.330),(.085,.120,.560),(.30,.40,.95)))
LIB.update(castle_stone=lambda:hewn('castle_stone',(.105,.105,.110),(.300,.300,.305),(.56,.56,.55)))
LIB.update(slimed_stone=lambda:hewn('slimed_stone',(.085,.087,.080),(.240,.240,.230),(.50,.50,.46),None,(.42,.37,.015)))
def swept(name,colour,deep,sheen,rough,metal,chips=.7,under=(.30,.31,.32)):  # sheet steel as the walls draw it: light and dark in broad slanting bands
    h=M(name);xyz=h.xyz();d=h.add(h.mul(xyz[0],.55),h.mul(xyz[2],.75));wob=h.noise(.6,4,.55);band=h.noise(1.0,3,.5,vec=None,stretch=(.55,.2,.75),dist=.2);s=h.math('SINE',h.add(h.mul(d,2.1),h.mul(wob,5.0)));k=h.rng(h.add(h.mul(s,.35),h.mul(band,.9)),.10,.80);ln=h.noise(26,3,.6,stretch=(.10,1,1.6))
    c=h.mix(k,deep,colour);c=h.mix(h.mul(h.rng(k,.66,1.0),.55),c,sheen);spot=h.noise(7.0,6,.72);ch=h.mul(h.rng(h.add(h.mul(worn(h),.85),h.mul(h.rng(spot,.55,.80),.40)),.52,.58),chips);c=h.mix(ch,c,under);g=grime(h);c=h.mix(h.mul(g,.85),c,(.010,.011,.012))
    h.set(Base_Color=c,Metallic=h.most(h.mul(ch,.95),metal),Roughness=h.add(h.mix_(k,rough+.10,rough-.04),h.mul(g,.3)),Normal=h.bump(ln,.10,.003,h.bump(ch,.3,.008)),Coat_Weight=.25,Coat_Roughness=.12);return h.m
LIB.update(teal_steel=lambda:swept('teal_steel',(.010,.300,.300),(.004,.120,.130),(.16,.62,.60),.30,.15))
LIB.update(lift_steel=lambda:swept('lift_steel',(.36,.365,.375),(.090,.092,.098),(.78,.79,.81),.26,.92,.25,(.62,.62,.63)))
LIB.update(cell_steel=lambda:swept('cell_steel',(.070,.072,.078),(.022,.023,.027),(.20,.205,.215),.38,.70,.8,(.34,.34,.35)))
@material
def hoard(h):                                                           # the treasure: yellow, soft, dented, never quite clean in its corners
    a,b=h.noise(1.5,6,.60),h.noise(5.5,5,.66);c=h.mix(h.rng(a,.3,.7),(.86,.50,.070),(1.0,.73,.200));c=h.mix(h.mul(h.rng(b,.60,.76),.4),c,(.52,.24,.030));g=grime(h);c=h.mix(h.mul(g,.9),c,(.085,.030,.004));c=h.mix(h.mul(worn(h),.6),c,(1.0,.88,.52));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(b,.3,.7,.13,.24),h.mul(g,.42)),Normal=h.bump(a,.16,.03))
@material
def hall_panel(h):                                                      # the officers' hall: narrow dark boards, yellow where the light catches the grain
    g_=h.noise(2.4,6,.62,stretch=(1.7,1.7,.09),dist=.4);ln=h.noise(9,5,.66,stretch=(1.8,1.8,.035));x=h.math('FRACT',h.add(h.mul(h.xyz()[0],1.35),7.3));j=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',x,.5)),.460,.485);c=h.mix(h.rng(g_,.30,.68),(.042,.016,.007),(.200,.088,.026));c=h.mix(h.mul(h.rng(ln,.55,.72),.55),c,(.34,.170,.046));c=h.mix(h.mul(j,.92),c,(.007,.003,.002))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.010,.005,.003));c=h.mix(h.mul(worn(h),.5),c,(.40,.22,.085));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(ln,.35,.7,.30,.50),Coat_Weight=.35,Coat_Roughness=.16,Normal=h.bump(h.math('SUBTRACT',ln,h.mul(j,2.0)),.35,.015))
def fired(name,colour,deep,rim=(.018,.016,.016)):                       # enamel fired on iron: signs, lamp shades. Glass-smooth, knocked off in round chips with rust creeping from them
    h=M(name);a=h.noise(1.0,4,.5);spot=h.noise(3.6,6,.70,dist=.3);k=h.add(h.mul(worn(h),.55),h.mul(h.rng(spot,.58,.80),.75));ch=h.rng(k,.60,.62);halo=h.mul(h.rng(k,.42,.60),h.inv(ch));c=h.mix(h.rng(a,.3,.7),deep,colour);c=h.mix(h.mul(halo,.65),c,(.26,.090,.025));c=h.mix(ch,c,h.mix(h.rng(spot,.60,.72),rim,(.110,.042,.018)));g=grime(h);c=h.mix(h.mul(g,.75),c,(.012,.009,.007))
    h.set(Base_Color=c,Metallic=h.mul(ch,.5),Roughness=h.mix_(ch,.10,.72),Coat_Weight=h.inv(ch),Coat_Roughness=.03,Normal=h.bump(h.inv(ch),.9,.018,h.bump(a,.05,.02)));return h.m
LIB.update(lamp_green=lambda:fired('lamp_green',(.012,.300,.045),(.005,.150,.022)))
LIB.update(sign_red=lambda:fired('sign_red',(.330,.012,.010),(.180,.006,.006)))
LIB.update(sign_yellow=lambda:fired('sign_yellow',(.80,.60,.020),(.56,.38,.010)))
LIB.update(score_blue=lambda:fired('score_blue',(.004,.022,.300),(.002,.010,.160)))
LIB.update(lab_white=lambda:fired('lab_white',(.66,.67,.66),(.46,.47,.47)))
@material
def standard(h):                                                        # the banner over the brick: purple cloth on white, in deep folds
    f=h.noise(1.1,4,.55,stretch=(2.4,1,.35),dist=.4);wv=h.noise(26,3,.6);c=h.mix(h.rng(f,.32,.66),(.045,.006,.095),(.200,.032,.330));c=h.mix(h.mul(h.rng(wv,.45,.66),.25),c,(.33,.15,.46));g=grime(h);c=h.mix(h.mul(g,.8),c,(.010,.002,.018));c=h.mix(h.mul(worn(h),.35),c,(.42,.28,.50));h.set(Base_Color=c,Roughness=.88,Normal=h.bump(wv,.5,.014,h.bump(f,.5,.05)),Sheen_Weight=.5)
@material
def bulb(h):                                                            # a lamp behind frosted glass
    a=h.noise(1.2,3,.5);c=h.mix(h.rng(a,.3,.7),(1.0,.52,.14),(1.0,.70,.30));h.set(Base_Color=c,Roughness=.22,Coat_Weight=.6,Coat_Roughness=.06,Emission_Color=c,Emission_Strength=.75+2*glow)
@material
def scope_glass(h):                                                     # WALL2032: a dark screen, a green line on it that never settles
    z,x=h.xyz()[2],h.xyz()[0];w=h.add(h.mul(h.math('SINE',h.mul(x,14.0)),.10),h.mul(h.math('SUBTRACT',h.noise(6.0,2,.5,stretch=(1,.01,.01)),.5),.55));k=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('SUBTRACT',h.math('FRACT',h.add(h.mul(z,.70),.5)),.5),h.mul(w,.5))),.045,.012);gr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(x,3.0)),.5)),.47,.49)
    c=h.mix(h.mul(gr,.25),(.002,.014,.030),(.01,.16,.12));c=h.mix(k,c,(.10,1.0,.16));h.set(Base_Color=c,Roughness=.06,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=(.10,1.0,.16),Emission_Strength=h.mul(k,2.2+3*glow))
def jewel(name,c,e):h=M(name);h.set(Base_Color=c,Roughness=.04,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=e,Emission_Strength=.35);return h.m
LIB.update(crown_ruby=lambda:jewel('crown_ruby',(.42,.004,.010),(.9,.01,.02)))
LIB.update(crown_sapphire=lambda:jewel('crown_sapphire',(.004,.020,.46),(.02,.08,1.0)))
