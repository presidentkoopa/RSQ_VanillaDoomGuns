# Super Mario Doom's own surfaces, read off its props: moulded toy plastic in four loud colours, letters that go from red to yellow, tin money, castle block, hot goo, turf, honey-coloured logs, cloud.
# Bright, fat, simple; and because it is Doom underneath, every one has been played with hard: chewed corners, scuffs, soot. This runs inside kit/studio.py after shelf.py, so M, LIB, worn and grime are there.
def moulded(name,colour,deep,scuff):                                    # toy plastic: deep and wet-looking, a skin like orange peel, white where it was bent or dropped, felt-pen dark in its corners
    h=M(name);a,b,p=h.noise(.55,4,.5),h.noise(5,7,.7),h.noise(11,2,.4);c=h.mix(h.rng(a,.3,.7),deep,colour);k=h.rng(h.add(h.mul(worn(h),.70),h.mul(h.rng(b,.58,.80),.42)),.54,.66);c=h.mix(h.mul(k,.8),c,scuff);sc=h.rng(h.noise(2.4,3,.6,stretch=(.10,2.0,10.0)),.68,.72);c=h.mix(h.mul(sc,.45),c,scuff)
    g=grime(h);c=h.mix(h.mul(g,.72),c,tuple(x*.10+.004 for x in colour));h.set(Base_Color=c,Roughness=h.add(h.mix_(k,.20,.50),h.mul(g,.25)),Coat_Weight=h.mul(h.inv(k),.75),Coat_Roughness=.05,Normal=h.bump(p,.055,.010,h.bump(h.inv(k),.25,.004)));h.bs.inputs['Subsurface Weight'].default_value=.10;return h.m
LIB.update(toy_red=lambda:moulded('toy_red',(.66,.016,.012),(.40,.006,.006),(.86,.36,.30)),toy_blue=lambda:moulded('toy_blue',(.022,.110,.66),(.010,.045,.38),(.42,.60,.90)),toy_yellow=lambda:moulded('toy_yellow',(.88,.50,.010),(.70,.27,.004),(.96,.84,.46)),toy_green=lambda:moulded('toy_green',(.030,.44,.050),(.010,.24,.024),(.48,.82,.46)))
@material
def sunset(h):                                                          # its letters and numbers: red at the top, through orange, to yellow at the foot, again and again up a long thing
    s=h.xyz();t=h.math('PINGPONG',h.add(s[2],40.0),1.5);t=h.rng(t,.10,1.40);c=h.mix(h.rng(t,.0,.55),(.94,.66,.012),(.90,.190,.006));c=h.mix(h.rng(t,.50,1.0),c,(.60,.006,.006));b=h.noise(5,7,.7);k=h.rng(h.add(h.mul(worn(h),.7),h.mul(h.rng(b,.58,.80),.4)),.54,.62);c=h.mix(h.mul(k,.85),c,(.92,.88,.76))
    g=grime(h);c=h.mix(h.mul(g,.7),c,(.080,.012,.004));h.set(Base_Color=c,Roughness=h.mix_(k,.16,.42),Coat_Weight=.8,Coat_Roughness=.04,Normal=h.bump(h.inv(k),.35,.005))
@material
def tin_money(h):                                                       # a coin you would win: yellow tin, pressed, gone brown between its marks, a white streak where it turns
    a,b=h.noise(1.1,5,.6),h.noise(9,5,.7);c=h.mix(h.rng(a,.3,.7),(.62,.300,.030),(.90,.560,.090));v=h.rng(h.bend,.0,-.20);c=h.mix(h.mul(v,.8),c,(.170,.050,.006));w=h.rng(h.bend,.08,.35);c=h.mix(w,c,(1.0,.92,.62));c=h.mix(h.mul(h.rng(b,.60,.74),.35),c,(.36,.150,.020));c=h.mix(h.mul(grime(h),.8),c,(.055,.018,.003))
    h.set(Base_Color=c,Metallic=.92,Roughness=h.mix_(w,.24,.13),Normal=h.bump(b,.07,.004))
@material
def castle_block(h):                                                    # the fort's stone: grey-blue, dressed fat and round, white along every top edge, black in the cracks, a red stain now and then
    a,b=h.noise(.9,6,.62),h.noise(6,7,.74);c=h.mix(h.rng(a,.3,.7),(.120,.130,.150),(.330,.345,.370));c=h.mix(h.mul(h.rng(b,.50,.66),.6),c,(.095,.100,.115));c=h.mix(h.mul(h.rng(h.noise(.8,5,.6,dist=.8),.60,.68),.6),c,(.250,.022,.014));w=h.rng(h.bend,.05,.34);c=h.mix(w,c,(.66,.67,.68));g=grime(h);c=h.mix(h.mul(g,.95),c,(.012,.013,.018));h.set(Base_Color=c,Roughness=.72,Normal=h.bump(b,.45,.014))
@material
def hot_goo(h):                                                         # the red stuff under the bridges: lumps with a skin on them, black where they part, light coming up from below
    d=h.n('ShaderNodeTexVoronoi',i_Scale=2.1,feature='SMOOTH_F1');mp=h.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,.8);h.L(h.co,mp.inputs[0]);h.L(mp.outputs[0],d.inputs[0]);e=h.rng(d.outputs[0],.16,.52);a,b=h.noise(1.4,5,.62,dist=1.2),h.noise(4.6,5,.62,dist=.6);k=h.add(h.mul(h.inv(e),.7),h.mul(b,.45));c=h.mix(h.rng(k,.25,.75),(.150,.002,.001),(.86,.035,.006));c=h.mix(h.rng(k,.80,.96),c,(1.0,.42,.030))
    h.set(Base_Color=c,Roughness=.16,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=h.mix(h.rng(k,.5,.95),(1.0,.018,.002),(1.0,.36,.020)),Emission_Strength=h.mul(h.rng(k,.42,.95),.95),Normal=h.bump(k,.75,.055))
@material
def turf(h):                                                            # a hill's back: short bright grass in tufts, brown earth where it is worn off its edges
    f=h.noise(17,4,.7,stretch=(1.5,1.5,.45));a,b=h.noise(.9,5,.6),h.noise(4,6,.7);c=h.mix(h.rng(f,.32,.68),(.012,.120,.010),(.110,.520,.045));c=h.mix(h.mul(h.rng(a,.55,.70),.55),c,(.36,.62,.060));w=h.rng(h.add(h.mul(worn(h),.8),h.mul(b,.3)),.55,.66);c=h.mix(w,c,h.mix(h.rng(b,.3,.7),(.150,.062,.022),(.360,.175,.070)));c=h.mix(h.mul(grime(h),.8),c,(.012,.030,.008))
    h.set(Base_Color=c,Roughness=.86,Sheen_Weight=.35,Sheen_Tint=(.55,1.0,.35,1),Normal=h.bump(h.add(f,h.mul(b,.3)),.95,.050))
@material
def honey_log(h):                                                       # its stakes and barrels: wood the colour of toffee, the grain drawn on with a thick pencil
    r_=h.noise(1.3,3,.5,stretch=(1.4,1.4,.16),dist=.7);w=h.math('SINE',h.mul(r_,46.0));k=h.rng(w,.35,.9);a=h.noise(1.0,5,.6);c=h.mix(h.rng(a,.3,.7),(.50,.225,.050),(.80,.455,.135));c=h.mix(h.mul(k,.80),c,(.200,.070,.014));e=h.rng(h.bend,.06,.32);c=h.mix(h.mul(e,.75),c,(.95,.72,.36));g=grime(h);c=h.mix(h.mul(g,.9),c,(.060,.020,.005));h.set(Base_Color=c,Roughness=.42,Coat_Weight=.35,Coat_Roughness=.14,Normal=h.bump(h.inv(k),.30,.014))
@material
def cloud_stuff(h):                                                     # cloud: felt, combed up, blue in its folds
    a,f=h.noise(1.1,5,.55),h.noise(14,5,.72);c=h.mix(h.rng(a,.3,.7),(.74,.80,.90),(.93,.94,.95));v=h.rng(h.bend,.0,-.40);c=h.mix(h.mul(v,.55),c,(.420,.570,.820));c=h.mix(h.mul(h.rng(h.ao(1.2,6),.75,.30),.55),c,(.330,.480,.780));c=h.mix(h.mul(grime(h),.75),c,(.200,.330,.620));h.set(Base_Color=c,Roughness=.95,Sheen_Weight=.8,Sheen_Roughness=.5,Sheen_Tint=(.90,.95,1.0,1),Normal=h.bump(f,.50,.020));h.bs.inputs['Subsurface Weight'].default_value=.25
@material
def picnic(h):                                                          # the floor on the title: a checked cloth, printed plastic, two blues
    s=h.xyz();k=h.n('ShaderNodeTexChecker',i_Scale=1.9);k.inputs[1].default_value=(.90,.91,.92,1);k.inputs[2].default_value=(.140,.380,.800,1);mp=h.n('ShaderNodeMapping');mp.inputs['Location'].default_value=(.013,.017,.011);h.L(h.co,mp.inputs[0]);h.L(mp.outputs[0],k.inputs[0]);a,b=h.noise(1.0,5,.6),h.noise(6,7,.7);c=h.mix(h.mul(h.rng(a,.5,.75),.35),k.outputs[0],(.62,.55,.44));w=h.rng(h.add(h.mul(worn(h),.75),h.mul(h.rng(b,.58,.8),.4)),.54,.62);c=h.mix(w,c,(.40,.36,.30));c=h.mix(h.mul(grime(h),.8),c,(.030,.034,.060));h.set(Base_Color=c,Roughness=.26,Coat_Weight=.6,Coat_Roughness=.08,Normal=h.bump(h.inv(w),.4,.006))
@material
def fuse_black(h):                                                      # a bomb's skin: black rubber paint, a blue shine
    a,b=h.noise(.8,5,.55),h.noise(5,7,.7);c=h.mix(h.rng(a,.3,.7),(.006,.007,.012),(.024,.027,.044));k=h.rng(h.add(h.mul(worn(h),.7),h.mul(h.rng(b,.58,.8),.4)),.56,.66);c=h.mix(h.mul(k,.8),c,(.170,.180,.210));c=h.mix(h.mul(grime(h),.8),c,(.003,.003,.004));h.set(Base_Color=c,Roughness=h.mix_(k,.18,.46),Coat_Weight=.9,Coat_Roughness=.05,Coat_Tint=(.55,.70,1.0,1),Normal=h.bump(b,.05,.004))
@material
def glove(h):                                                           # white cotton, thick, grey at the seams and the finger ends
    s=h.xyz();w=h.mul(h.math('SINE',h.mul(h.add(s[0],s[1]),70.0)),h.math('SINE',h.mul(s[2],70.0)));a=h.noise(1.3,6,.6);c=h.mix(h.rng(a,.3,.7),(.62,.60,.56),(.86,.85,.82));c=h.mix(h.mul(h.rng(a,.60,.75),.5),c,(.36,.31,.25));c=h.mix(h.mul(grime(h),.85),c,(.115,.105,.120));h.set(Base_Color=c,Roughness=.88,Sheen_Weight=.4,Normal=h.bump(h.rng(w,-1,1),.25,.005,h.bump(a,.3,.03)))
def spark(name,low,high,power):
    h=M(name);a=h.noise(1.6,4,.55,dist=.5);c=h.mix(h.rng(h.add(a,h.mul(h.bend,.35)),.36,.66),high,low);h.set(Base_Color=c,Roughness=.4,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(flame=lambda:spark('flame',(1.0,.060,.003),(1.0,.36,.012),.36),glow_white=lambda:spark('glow_white',(1.0,.62,.20),(1.0,.76,.34),.38))
@material
def eye_white(h):h.set(Base_Color=(.86,.86,.84),Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.02)
@material
def tin_grey(h):                                                        # toy tin: bright, thin, dented
    a,b=h.noise(1.3,5,.6),h.noise(8,6,.7);c=h.mix(h.rng(a,.3,.7),(.34,.36,.40),(.62,.64,.68));c=h.mix(h.mul(h.rng(b,.56,.72),.6),c,(.180,.130,.090));w=h.rng(h.bend,.06,.34);c=h.mix(w,c,(.92,.94,.97));c=h.mix(h.mul(grime(h),.9),c,(.030,.028,.034));h.set(Base_Color=c,Metallic=.95,Roughness=h.mix_(w,.28,.15),Normal=h.bump(a,.35,.05,h.bump(b,.08,.004)))
