# Heretic Voidwalker's own surfaces, read off its model skins and its things on the floor: phoenix gold, dragon scale, serpent-stone, bow wood, amber skull, ether.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def phoenix_gold(h):                                                    # the Phoenix Rod: thick orange gold, cast, the light sliding down it, brown in every fold
    a,b=h.noise(.8,5,.55,dist=1.2),h.noise(5.5,5,.6);c=h.mix(h.rng(a,.32,.68),(.64,.255,.022),(1.0,.56,.085));c=h.mix(h.mul(h.rng(b,.55,.75),.35),c,(.42,.13,.012));w=h.mul(worn(h),.8);c=h.mix(w,c,(1.0,.82,.38))
    g=grime(h);c=h.mix(h.mul(g,.9),c,(.075,.018,.003));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.35)),Roughness=h.add(h.rng(a,.3,.7,.15,.27),h.mul(g,.35)),Normal=h.bump(b,.10,.02))
@material
def dragon_scale(h):                                                    # the red bracer of the Dragon Claw: scales laid over each other, black where they meet
    q=h.xyz();M_=h.math;u=h.mul(h.add(q[0],h.mul(q[1],.7)),4.4);w_=h.mul(q[2],5.2);row=M_('FLOOR',w_);f=M_('FRACT',w_);r_=M_('PINGPONG',row,1.0);up=M_('SUBTRACT',1.0,f)
    half=lambda o:M_('SUBTRACT',M_('FRACT',h.add(u,h.mul(o,.5))),.5)
    a1=half(M_('SUBTRACT',1.0,r_));tip=h.mul(M_('SQRT',M_('MAXIMUM',M_('SUBTRACT',1.0,h.mul(h.mul(a1,a1),4.0)),0.0)),.66);over=h.rng(M_('SUBTRACT',tip,up),-.01,.01);line=h.mul(h.rng(M_('ABSOLUTE',M_('SUBTRACT',tip,up)),.075,.0),1.0);hi=h.mix_(over,h.mul(up,.45),h.add(.45,h.mul(up,.75)))
    a=h.noise(1.2,5,.6);n_=h.noise(3.1,3,.6);c=h.mix(h.rng(n_,.3,.7),(.115,.004,.004),(.330,.015,.008));c=h.mix(h.mul(h.rng(hi,.75,1.1),.6),c,(.52,.050,.022));c=h.mix(h.mul(h.rng(a,.45,.72),.5),c,(.055,.002,.003));c=h.mix(h.mul(line,.9),c,(.010,.001,.001))
    w=h.mul(worn(h),.55);c=h.mix(w,c,(.60,.14,.075));g=grime(h);c=h.mix(h.mul(g,.85),c,(.008,.001,.001));h.set(Base_Color=c,Metallic=.25,Roughness=h.mix_(line,.27,.6),Coat_Weight=.45,Coat_Roughness=.16,Normal=h.bump(hi,.95,.045))
@material
def shadow_jade(h):                                                     # the Shadowsphere's face: grey-green stone, cloudy, pale on its ridges, soap-smooth
    a,b=h.noise(.8,6,.62,dist=2.2),h.noise(4.2,6,.66,dist=.8);c=h.mix(h.rng(a,.32,.68),(.040,.075,.045),(.135,.195,.125));c=h.mix(h.mul(h.rng(b,.54,.70),.55),c,(.255,.320,.225));w=h.rng(h.bend,.0,.30);c=h.mix(h.mul(w,.75),c,(.40,.47,.34));g=grime(h);c=h.mix(h.mul(g,.95),c,(.008,.018,.010))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.30,.48),Coat_Weight=.25,Coat_Roughness=.22,Normal=h.bump(b,.14,.015));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def bow_wood(h):                                                        # the Ethereal Crossbow: dark red-brown, long open grain, oiled, orange where it has been drawn
    g_=h.noise(1.0,7,.64,stretch=(.10,1.6,1.6),dist=1.3);ln=h.noise(8,5,.65,stretch=(.045,1.5,1.5),dist=.3);c=h.mix(h.rng(g_,.32,.68),(.042,.014,.006),(.215,.080,.028));c=h.mix(h.mul(h.rng(ln,.52,.68),.85),c,(.014,.004,.002));w=h.mul(worn(h),.75);c=h.mix(w,c,(.46,.185,.055))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.008,.003,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(ln,.35,.7,.34,.62),Normal=h.bump(ln,.55,.018,h.bump(g_,.2,.02)),Coat_Weight=.15,Coat_Roughness=.3)
@material
def amber_skull(h):                                                     # the Hellstaff's head: bone cooked to orange-tan, smoke-green down its temples, cracks inked in
    a,b=h.noise(1.0,6,.62,dist=.6),h.noise(6,6,.68);cr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.3,5,.60,dist=1.6),.5)),.010,.0);c=h.mix(h.rng(a,.3,.7),(.300,.120,.036),(.640,.340,.125));c=h.mix(h.mul(h.rng(b,.56,.74),.5),c,(.115,.070,.026));c=h.mix(h.mul(cr,.9),c,(.022,.006,.002))
    g=grime(h);c=h.mix(h.mul(g,.95),c,(.026,.020,.010));w=h.mul(worn(h),.8);c=h.mix(w,c,(.88,.60,.30));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,h.rng(b,.3,.7,.36,.54),.24),Normal=h.bump(h.math('SUBTRACT',b,cr),.26,.012));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def claw_horn(h):                                                       # horn: grown in long threads, cream at the root, grey, slate at the tip
    ln=h.noise(3.0,6,.7,stretch=(1.2,1.2,.16),dist=.6);rg=h.noise(2.2,5,.6);c=h.mix(h.rng(ln,.3,.7),(.165,.135,.100),(.560,.500,.395));c=h.mix(h.mul(h.rng(rg,.42,.66),.55),c,(.085,.078,.074));w=h.mul(worn(h),.7);c=h.mix(w,c,(.76,.70,.58));g=grime(h);c=h.mix(h.mul(g,.95),c,(.014,.010,.008))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,.40,.20),Coat_Weight=.3,Coat_Roughness=.15,Normal=h.bump(ln,.45,.016))
@material
def gauntlet_silver(h):                                                 # the Gauntlets: mirror-bright plate, black in its joints, fine scratches both ways
    a,b=h.noise(.9,5,.6,dist=1.0),h.noise(11,3,.6,stretch=(.08,1.6,1.6));c=h.mix(h.rng(a,.3,.7),(.42,.42,.47),(.82,.82,.88));c=h.mix(h.mul(h.rng(b,.58,.72),.4),c,(.24,.24,.28));g=h.most(grime(h),h.rng(h.bend,-.02,-.24));c=h.mix(h.mul(g,.95),c,(.010,.010,.016));w=worn(h);c=h.mix(w,c,(.96,.96,1.0))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(a,.3,.7,.10,.22),h.mul(g,.4)),Normal=h.bump(b,.08,.004))
@material
def torch_iron(h):                                                      # chandeliers, braziers, hinges: black iron with orange scale coming through
    a,b=h.noise(1.5,7,.64),h.noise(8,6,.72);ru=h.rng(h.noise(1.7,7,.70,dist=.9),.50,.64);c=h.mix(h.rng(a,.3,.7),(.018,.019,.021),(.062,.064,.068));c=h.mix(h.mul(ru,.8),c,h.mix(h.rng(b,.35,.65),(.095,.028,.008),(.270,.090,.022)));w=h.mul(worn(h),.8);c=h.mix(w,c,(.30,.30,.31));g=grime(h);c=h.mix(h.mul(g,.7),c,(.010,.005,.003))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.95,h.mul(ru,.8)),Roughness=h.mix_(w,h.mix_(ru,.46,.78),.26),Normal=h.bump(b,.45,.016))
@material
def tome_hide(h):                                                       # the Tome's cover, the Bag's flap: dark hide, grained, brown at its corners
    a=h.noise(1.2,6,.6);v=h.n('ShaderNodeTexVoronoi',i_Scale=13.0,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);k=h.rng(v.outputs[0],.0,.10);c=h.mix(h.rng(a,.3,.7),(.052,.018,.007),(.175,.066,.024));c=h.mix(h.mul(h.inv(k),.7),c,(.014,.005,.002));w=h.mul(worn(h),.8);c=h.mix(w,c,(.40,.185,.075));g=grime(h);c=h.mix(h.mul(g,.85),c,(.010,.004,.002))
    h.set(Base_Color=c,Roughness=h.rng(a,.3,.7,.40,.60),Normal=h.bump(k,.35,.012))
def ether(name,deep,lit,veins,power=1.0):                                # what lies in its crystals and flasks: clear stone, lit from somewhere inside, a vein of lightning through it
    h=M(name);a=h.noise(1.1,5,.6,dist=2.0);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.6,5,.62,dist=1.8),.5)),.009,.0);c=h.mix(h.rng(a,.3,.7),deep,lit);w=h.mul(worn(h),.5);c=h.mix(w,c,tuple(min(1,x*.6+.35) for x in lit));e=h.mix(v,c,veins)
    h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=e,Emission_Strength=h.mul(h.add(h.rng(a,.35,.75,.05,.40),h.mul(v,.55)),power),Normal=h.bump(a,.05,.02));h.bs.inputs['Specular IOR Level'].default_value=.8;return h.m
LIB.update(ether_green=lambda:ether('ether_green',(.004,.090,.012),(.030,.62,.060),(.45,1.0,.40)),wand_crystal=lambda:ether('wand_crystal',(.20,.055,.004),(.95,.42,.030),(1.0,.80,.30),.8),claw_storm=lambda:ether('claw_storm',(.006,.012,.120),(.050,.150,.80),(.70,.80,1.0)),quartz_violet=lambda:ether('quartz_violet',(.085,.004,.130),(.55,.020,.72),(1.0,.50,1.0),.8))
def eye_fire():
    h=M('eye_fire');a=h.noise(3.0,4,.6);c=h.mix(h.rng(a,.3,.7),(.55,.004,.002),(.95,.030,.004));h.set(Base_Color=c,Roughness=.12,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=.45);return h.m
LIB.update(eye_fire=eye_fire)
def torch_fire():                                                       # a flame you can hold: yellow at its root, red at its tips
    h=M('torch_fire');a=h.noise(1.6,5,.62,stretch=(1.6,1.6,.55),dist=1.0);c=h.mix(h.rng(a,.32,.60),(.95,.040,.002),(1.0,.38,.020));h.set(Base_Color=c,Roughness=.6,Emission_Color=c,Emission_Strength=.8);return h.m
LIB.update(torch_fire=torch_fire)
@material
def hemp_cord(h):                                                       # the rope its skulls hang by: red-brown, twisted, greasy
    b=h.noise(18,4,.7,stretch=(1.4,1.4,.4));c=h.mix(h.rng(b,.3,.7),(.060,.022,.009),(.270,.110,.045));g=grime(h);c=h.mix(h.mul(g,.9),c,(.010,.004,.002));h.set(Base_Color=c,Roughness=.80,Normal=h.bump(b,.6,.015))
