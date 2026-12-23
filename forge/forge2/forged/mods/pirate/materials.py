# Pirate Doom's own surfaces, read off its weapons, crates and bottles: tarred oak, cannon iron gone orange at the lip, brass the sea has been at, lit green grog glass, doubloons.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def salt_oak(h):                                                        # ship's timber: brown underneath, silver where weather got at it, tar in every seam
    g_=h.noise(.9,7,.64,stretch=(.14,1.6,1.8),dist=.7);ln=h.noise(7.5,5,.66,stretch=(.045,1.5,1.5));big=h.noise(.45,4,.55);c=h.mix(h.rng(g_,.30,.68),(.095,.040,.015),(.330,.165,.070));c=h.mix(h.mul(h.rng(big,.40,.66),.60),c,h.mix(h.rng(g_,.3,.7),(.150,.125,.098),(.360,.325,.270)))
    c=h.mix(h.mul(h.rng(ln,.56,.70),.80),c,(.022,.011,.006));w=h.mul(worn(h),.7);c=h.mix(w,c,(.52,.40,.27));g=grime(h);c=h.mix(h.mul(g,.95),c,(.006,.005,.005));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(g,h.rng(ln,.4,.7,.52,.74),.28),Normal=h.bump(ln,.45,.016,h.bump(g_,.2,.02)))
@material
def gun_iron(h):                                                        # cast for a cannon: green-black, sand-pitted, and the sea's orange rust creeping out of the corners
    a,b=h.noise(1.5,7,.63),h.noise(11,4,.7);c=h.mix(h.rng(a,.3,.7),(.012,.020,.022),(.036,.054,.056));r_=h.noise(1.9,7,.68,dist=.9);g=grime(h);rust=h.most(h.rng(r_,.54,.66),h.mul(g,h.rng(r_,.30,.50)));tone=h.mix(h.rng(b,.35,.68),(.120,.030,.008),(.400,.140,.034))
    c=h.mix(h.mul(rust,.88),c,tone);w=h.mul(worn(h),h.math('SUBTRACT',1.0,h.mul(rust,.5)));c=h.mix(w,c,(.36,.38,.38));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.95,h.mul(rust,.85)),Roughness=h.mix_(rust,h.mix_(w,h.rng(a,.3,.7,.36,.52),.24),.86),Normal=h.bump(h.math('SUBTRACT',h.mul(rust,.5),h.rng(b,.58,.74)),.45,.016))
@material
def ship_brass(h):                                                      # blunderbuss brass: olive and brown, sea-green where water sat, gold wherever it is touched
    a,b=h.noise(1.2,7,.62),h.noise(5.5,6,.7);c=h.mix(h.rng(a,.3,.7),(.260,.145,.032),(.560,.350,.085));c=h.mix(h.mul(h.rng(b,.56,.72),.45),c,(.140,.070,.022));g=grime(h);v=h.most(h.mul(g,h.rng(b,.32,.58)),h.mul(h.rng(a,.60,.70),h.rng(b,.46,.60)));c=h.mix(h.mul(g,.7),c,(.030,.018,.008));c=h.mix(h.mul(v,.85),c,h.mix(h.rng(b,.4,.7),(.040,.200,.150),(.170,.420,.330)))
    w=worn(h);c=h.mix(w,c,(1.0,.72,.26));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(v,.9)),Roughness=h.mix_(v,h.mix_(w,h.rng(b,.3,.7,.26,.42),.14),.82),Normal=h.bump(h.add(h.mul(v,.6),h.mul(b,.3)),.22,.012))
@material
def doubloon(h):                                                        # old gold: yellow on top, orange-red down in it, never flat
    a=h.noise(2.2,6,.6);c=h.mix(h.rng(a,.3,.7),(.86,.44,.055),(1.0,.66,.16));g=h.most(grime(h),h.rng(h.ao(.45,6),.80,.35));c=h.mix(h.mul(g,.9),c,(.300,.055,.006));w=worn(h);c=h.mix(w,c,(1.0,.86,.44));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(a,.3,.7,.17,.30),h.mul(g,.22)),Normal=h.bump(a,.20,.02))
def grog(name,deep,bright,fizz,power=.55,bubbles=5.0):                  # thick bad bottle glass with something in it that fizzes and lights the hand holding it
    h=M(name);v=h.n('ShaderNodeTexVoronoi',i_Scale=bubbles);h.L(h.co,v.inputs[0]);bub=h.rng(v.outputs[0],.165,.140);ring=h.mul(bub,h.rng(v.outputs[0],.075,.140));sw=h.noise(1.2,5,.6,dist=2.2);c=h.mix(h.rng(sw,.32,.68),deep,bright);c=h.mix(ring,c,fizz)
    f=h.n('ShaderNodeLayerWeight',i_Blend=.45).outputs[1];c=h.mix(h.mul(f,.75),c,tuple(x*.35 for x in deep));h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mul(h.inv(h.mul(f,.8)),h.add(power,h.mul(ring,1.6))),Normal=h.bump(h.noise(1.6,3,.5),.18,.04));return h.m
LIB.update(grog_glass=lambda:grog('grog_glass',(.006,.075,.008),(.050,.420,.022),(.55,1.0,.20)),lamp_oil=lambda:grog('lamp_oil',(.70,.190,.018),(1.0,.52,.10),(1.0,.92,.55),2.6,2.0))
@material
def spy_lens(h):                                                        # ground by hand: blue one way, amber the other
    f=h.n('ShaderNodeLayerWeight',i_Blend=.55).outputs[1];c=h.mix(f,(.012,.060,.140),(.360,.150,.030));h.set(Base_Color=c,Roughness=.02,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=(.05,.20,.42),Emission_Strength=.16)
@material
def sailcloth(h):                                                       # canvas: you can count the threads, salt has dried on it in rings
    a,b=h.noise(.9,6,.62),h.noise(2.4,6,.6,dist=1.0);x=h.noise(15,2,.5,stretch=(.10,1,1.9));y=h.noise(15,2,.5,stretch=(1.9,1,.10));wv=h.most(x,y);c=h.mix(h.rng(a,.3,.7),(.300,.225,.125),(.560,.460,.300));ring=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',b,.5)),.030,.0);c=h.mix(h.mul(ring,.55),c,(.170,.105,.050));c=h.mix(h.mul(h.rng(wv,.62,.48),.42),c,(.110,.072,.036))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.040,.024,.012));h.set(Base_Color=c,Roughness=.93,Normal=h.bump(wv,.60,.012),Sheen_Weight=.25)
@material
def tarred_rope(h):                                                     # standing rigging: hemp soaked black, brown where it rubs
    a,b=h.noise(1.6,5,.6),h.noise(18,4,.7,stretch=(.3,1.4,1.4));c=h.mix(h.rng(b,.32,.70),(.018,.011,.007),(.115,.062,.028));c=h.mix(h.mul(h.rng(a,.50,.70),.55),c,(.250,.160,.080));g=grime(h);c=h.mix(h.mul(g,.95),c,(.004,.003,.003));h.set(Base_Color=c,Roughness=h.rng(a,.35,.7,.42,.85),Normal=h.bump(b,.65,.02))
def ship_paint(name,colour,deep=None):                                  # what a figurehead wears: thick paint gone to crackle, flaking to grey wood wherever the bow took a sea
    h=M(name);deep=deep or tuple(x*.55 for x in colour);v=h.n('ShaderNodeTexVoronoi',i_Scale=3.6,feature='DISTANCE_TO_EDGE');n=h.noise(3.0,4,.6);w_=h.n('ShaderNodeMapping');w_.inputs['Scale'].default_value=(1,1,.55);h.L(h.co,w_.inputs[0]);h.L(w_.outputs[0],v.inputs[0]);cr=h.rng(v.outputs[0],.022,.0);a,f=h.noise(.8,6,.62),h.noise(2.6,7,.70)
    c=h.mix(h.rng(a,.3,.7),deep,colour);c=h.mix(h.mul(h.rng(f,.55,.75),.35),c,tuple(min(1,x*1.6+.02) for x in colour));fl=h.rng(h.add(h.mul(worn(h),.75),h.mul(f,.62)),.56,.60);gr=h.noise(5,5,.66,stretch=(1.4,1.4,.10));wood=h.mix(h.rng(gr,.35,.66),(.060,.040,.026),(.300,.235,.165));c=h.mix(h.mul(cr,h.mul(h.inv(fl),.75)),c,tuple(x*.18 for x in deep));c=h.mix(fl,c,wood)
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.010,.007,.005));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(fl,h.rng(a,.3,.7,.30,.48),.82),Normal=h.bump(h.math('SUBTRACT',h.inv(h.mul(fl,.8)),h.mul(cr,.35)),.8,.014,h.bump(gr,.10,.01)));return h.m
LIB.update(ship_red=lambda:ship_paint('ship_red',(.480,.022,.012)),captain_green=lambda:ship_paint('captain_green',(.030,.190,.028)),navy_blue=lambda:ship_paint('navy_blue',(.012,.030,.270)),shot_crate=lambda:ship_paint('shot_crate',(.720,.200,.018)),trim_yellow=lambda:ship_paint('trim_yellow',(.800,.430,.035)))
@material
def sea_bone(h):                                                        # a skull that has been under: chalk and drowned green, holes the worms made
    a,b=h.noise(1.1,7,.62),h.noise(6,6,.7);c=h.mix(h.rng(a,.3,.7),(.420,.400,.300),(.720,.690,.560));c=h.mix(h.mul(h.rng(h.noise(2.0,6,.66,dist=.8),.52,.68),.65),c,(.130,.165,.080));p=h.rng(h.noise(15,3,.6),.66,.71);c=h.mix(h.mul(p,.85),c,(.050,.045,.025));g=grime(h);c=h.mix(h.mul(g,.93),c,(.012,.020,.009));w=h.mul(worn(h),.6);c=h.mix(w,c,(.88,.85,.74))
    h.set(Base_Color=c,Metallic=0.0,Roughness=.56,Normal=h.bump(h.math('SUBTRACT',b,p),.35,.014));h.bs.inputs['Subsurface Weight'].default_value=.08
@material
def smoked_clay(h):                                                     # the pipe: brown clay polished by a thumb, burnt black round the bowl's mouth
    a=h.noise(1.6,6,.6,dist=.5);c=h.mix(h.rng(a,.3,.7),(.085,.034,.014),(.260,.125,.055));c=h.mix(h.mul(h.rng(h.noise(3.4,6,.65),.52,.70),.75),c,(.018,.009,.006));g=grime(h);c=h.mix(h.mul(g,.95),c,(.006,.004,.003));w=h.mul(worn(h),.6);c=h.mix(w,c,(.420,.250,.130));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(a,.3,.7,.26,.46),Coat_Weight=.25,Coat_Roughness=.2,Normal=h.bump(a,.08,.015))
