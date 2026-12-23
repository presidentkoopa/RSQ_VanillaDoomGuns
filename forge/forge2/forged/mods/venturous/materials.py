# Venturous's own surfaces, by the place each comes from. Runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime, _finish are there.
def flaked(name,paint,deep,wall,low,moss=None,holds=.5,size=1.0,line=True):  # paint on plaster on old stone, coming away in sheets, a pale lip round every hole. holds: how much of it is left
    h=M(name);big=h.noise(.85*size,8,.66,dist=.5);fine=h.noise(6.5,6,.70);t=.60-.22*holds;k=h.rng(big,t-.012,t+.012);lip=h.mul(h.rng(big,t-.045,t-.010),h.inv(k))
    s=h.mix(h.rng(h.noise(1.8,7,.64),.3,.7),low,wall);s=h.mix(h.mul(h.rng(fine,.56,.74),.5),s,tuple(x*.4 for x in low));s=h.mix(h.mul(lip,.8),s,tuple(min(1,x*1.7+.05) for x in wall))
    p=h.mix(h.rng(h.noise(1.5,6,.6),.32,.68),deep,paint);p=h.mix(h.mul(h.rng(fine,.52,.72),.28),p,wall)
    if line:p=h.mix(h.mul(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.5*size,6,.6,dist=1.6),.5)),.012,.0),.8),p,tuple(x*.3 for x in low))
    c=h.mix(k,s,p);g=grime(h)
    if moss:q=h.most(h.mul(g,1.0),h.mul(h.rng(h.noise(1.3,7,.70,dist=.4),.58,.66),h.inv(h.mul(k,.6))));c=h.mix(h.mul(q,.85),c,h.mix(h.rng(fine,.35,.7),tuple(x*.45 for x in moss),moss))
    else:c=h.mix(h.mul(g,.8),c,tuple(x*.14 for x in low))
    c=h.mix(h.mul(worn(h),.55),c,tuple(min(1,x*1.5+.04) for x in wall));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(k,.86,h.rng(fine,.3,.7,.52,.70)),Normal=h.bump(h.add(h.mul(k,.55),h.mul(fine,.25)),.75,.03));return h.m
# Mesoamerica (AZTPIL1, P_BRICK31), then two of the Cyclades (GRKWAL17; GRKWAL19 and 27)
LIB.update(ruin_teal=lambda:flaked('ruin_teal',(.030,.235,.215),(.010,.115,.110),(.46,.35,.235),(.24,.165,.10),(.085,.125,.022),.72))
LIB.update(cyclades_blue=lambda:flaked('cyclades_blue',(.040,.085,.52),(.022,.050,.33),(.47,.42,.33),(.24,.21,.16),None,.62))
LIB.update(cyclades_red=lambda:flaked('cyclades_red',(.40,.040,.026),(.24,.020,.014),(.45,.38,.29),(.24,.19,.14),None,.60))
@material
def obsidian(h):                                                        # Mesoamerica, the macuahuitl's teeth: black glass struck off in shells, brown where it is thin
    v=h.n('ShaderNodeTexVoronoi',i_Scale=1.5);h.L(h.co,v.inputs[0]);d=v.outputs[0];w=h.math('SINE',h.mul(d,46.0));a=h.noise(1.1,5,.6,dist=1.5);c=h.mix(h.rng(a,.35,.68),(.006,.006,.008),(.026,.020,.026));e=h.rng(h.bend,.05,.55);c=h.mix(h.mul(e,.8),c,(.150,.105,.085))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(e,h.rng(a,.3,.7,.05,.14),.24),Coat_Weight=.7,Coat_Roughness=.03,Normal=h.bump(h.add(h.mul(w,.30),h.mul(d,1.6)),.42,.03));h.bs.inputs['Specular IOR Level'].default_value=.8
@material
def lapis(h):                                                           # Egypt: E_WALL9 and 13. Night blue, gold threads through it, cloud white in patches
    a,b=h.noise(1.5,7,.63,dist=1.0),h.noise(8,6,.70);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.1,7,.64,dist=2.0),.5)),.016,.002);sp=h.mul(h.rng(b,.66,.70),h.rng(a,.45,.6));gold=h.most(h.mul(v,h.rng(a,.38,.56)),sp)
    c=h.mix(h.rng(a,.3,.7),(.005,.016,.125),(.018,.060,.330));c=h.mix(h.mul(h.rng(h.noise(1.9,7,.68,dist=.8),.60,.76),.55),c,(.30,.36,.50));c=h.mix(gold,c,(.90,.56,.16));g=grime(h);c=h.mix(h.mul(g,.8),c,(.002,.003,.018));c=h.mix(h.mul(worn(h),.30),c,(.16,.24,.55))
    h.set(Base_Color=c,Metallic=h.mul(gold,.95),Roughness=h.add(h.mix_(gold,h.rng(b,.3,.7,.20,.34),.28),h.mul(g,.35)),Coat_Weight=.35,Coat_Roughness=.10,Normal=h.bump(b,.10,.006))
@material
def drowned_bronze(h):                                                  # Atlantis: TRID, ARTC. Sea-green metal, black in its cuts, and the blue it runs on showing through hair cracks
    a,b=h.noise(1.1,7,.64),h.noise(6,7,.70);cr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(.65,5,.58,dist=1.4),.5)),.0045,.0015);cr=h.mul(cr,h.rng(a,.52,.60));c=h.mix(h.rng(a,.3,.7),(.028,.088,.092),(.085,.190,.180));c=h.mix(h.mul(h.rng(b,.54,.72),.55),c,(.020,.045,.050));c=h.mix(h.mul(h.rng(h.noise(2.4,7,.7),.60,.72),.6),c,(.20,.085,.028))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.006,.014,.018));w=h.mul(worn(h),.9);c=h.mix(w,c,(.46,.50,.42));c=h.mix(cr,c,(.05,.35,1.0));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.85,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(b,.3,.7,.38,.60),.26),Normal=h.bump(h.math('SUBTRACT',b,h.mul(cr,1.6)),.30,.014),Emission_Color=(.06,.40,1.0),Emission_Strength=h.mul(cr,3.5+4*glow))
@material
def tide_light(h):                                                      # Atlantis: what is behind its gates (GATE, P_GR20)
    a=h.noise(1.1,4,.55,dist=1.2);k=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',a,.5)),.075,.0);c=h.mix(k,(.002,.030,.26),(.040,.30,1.0));c=h.mix(h.rng(k,.75,1.0),c,(.42,.80,1.0));h.set(Base_Color=c,Roughness=.07,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.rng(k,0,1,.25,1.0+3*glow),Normal=h.bump(a,.35,.03))
@material
def glacier(h):                                                         # Tibet: TIBICE, SNOW6. Blue in its depth, white planes where it cracked, snow lying in every hollow
    a,b=h.noise(.8,6,.6,dist=1.6),h.noise(5,6,.68);v=h.n('ShaderNodeTexVoronoi',i_Scale=.95,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);cr=h.rng(h.add(v.outputs[0],h.mul(h.math('SUBTRACT',b,.5),.10)),.035,.0);plane=h.mul(h.rng(a,.48,.505),.45)
    c=h.mix(h.rng(a,.3,.7),(.050,.180,.330),(.260,.500,.660));c=h.mix(h.most(plane,h.mul(cr,.85)),c,(.74,.86,.93));s=h.most(grime(h),h.mul(h.rng(b,.62,.72),.6));c=h.mix(h.mul(s,.9),c,(.80,.86,.90));c=h.mix(h.mul(worn(h),.6),c,(.70,.86,.95))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(s,h.rng(b,.3,.7,.06,.20),.75),Coat_Weight=.6,Coat_Roughness=.05,Normal=h.bump(h.add(a,h.mul(cr,-.35)),.45,.05),Emission_Color=(.10,.32,.55),Emission_Strength=.10);h.bs.inputs['Subsurface Weight'].default_value=.25;h.bs.inputs['Subsurface Radius'].default_value=(.1,.3,.5);h.bs.inputs['Subsurface Scale'].default_value=.3
def weather_door(name,paint,deep):                                      # Tibet: TIBDOR2, 9, 11. Many coats of paint on boards, split along the grain, grey wood under it
    h=M(name);g_=h.noise(1.6,7,.64,stretch=(1.5,1.5,.13),dist=.5);ln=h.noise(6,5,.68,stretch=(1.6,1.6,.06));big=h.noise(.9,5,.6);k=h.rng(h.add(h.mul(ln,.55),h.mul(big,.45)),.535,.565);wood=h.mix(h.rng(g_,.32,.68),(.070,.042,.026),(.260,.180,.115));p=h.mix(h.rng(big,.3,.7),deep,paint);p=h.mix(h.mul(h.rng(ln,.35,.5,1,0),.6),p,tuple(x*.35 for x in deep))
    k=h.most(k,h.mul(worn(h),.95));c=h.mix(k,p,wood);g=grime(h);c=h.mix(h.mul(g,.85),c,(.016,.009,.006));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(k,.46,.78),Normal=h.bump(h.math('SUBTRACT',ln,h.mul(k,.35)),.60,.022));return h.m
LIB.update(monastery_red=lambda:weather_door('monastery_red',(.47,.022,.012),(.24,.010,.008)),monastery_yellow=lambda:weather_door('monastery_yellow',(.60,.30,.018),(.36,.155,.010)))
@material
def terracotta(h):                                                      # Shenzhou: TERA, TRCT. Fired clay two thousand years under the ground: grey dust in it, a little of its paint
    a,b=h.noise(1.2,7,.62),h.noise(9,6,.72);c=h.mix(h.rng(a,.3,.7),(.165,.070,.036),(.330,.160,.085));c=h.mix(h.mul(h.rng(b,.56,.74),.4),c,(.090,.040,.024));old=h.mul(h.rng(h.noise(1.7,7,.7,dist=.5),.61,.66),.75);c=h.mix(h.mul(h.rng(h.noise(1.0,6,.66),.48,.66),.55),c,(.40,.31,.225));c=h.mix(old,c,h.mix(h.rng(a,.47,.53),(.050,.150,.115),(.36,.055,.030)))
    g=grime(h);c=h.mix(h.mul(g,.75),c,(.30,.245,.185));w=h.mul(worn(h),.5);c=h.mix(w,c,(.50,.29,.175));h.set(Base_Color=c,Metallic=0.0,Roughness=.88,Normal=h.bump(b,.42,.014))
@material
def monsoon_stone(h):                                                   # Borneo: SWA_WL. Grey stone rained on for a thousand years: black runs, mint lichen, moss in its joints
    a,b=h.noise(.9,7,.66,dist=.5),h.noise(7,7,.72);run=h.noise(1.5,6,.66,stretch=(1.4,1.4,.22));c=h.mix(h.rng(b,.3,.72),(.090,.088,.078),(.265,.255,.225));c=h.mix(h.mul(h.rng(run,.45,.60),.88),c,(.024,.025,.022));l=h.rng(a,.545,.575);c=h.mix(h.mul(l,h.rng(b,.30,.55,.45,.9)),c,(.305,.400,.285))
    g=grime(h);c=h.mix(h.mul(g,.9),c,h.mix(h.rng(b,.4,.65),(.018,.028,.008),(.060,.098,.022)));c=h.mix(h.mul(worn(h),.45),c,(.40,.39,.35));h.set(Base_Color=c,Metallic=0.0,Roughness=.90,Normal=h.bump(h.add(b,h.mul(l,.22)),.62,.026))
@material
def saddle(h):                                                          # his jacket, holsters and straps (JACK, BACK, LEATHER): brown hide scuffed pale, cracked where it bends
    a,b=h.noise(1.1,6,.62),h.noise(11,5,.66);v=h.n('ShaderNodeTexVoronoi',i_Scale=7.5,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);cr=h.rng(v.outputs[0],.05,.0);c=h.mix(h.rng(a,.3,.7),(.075,.030,.012),(.200,.092,.038));sc=h.mul(h.rng(h.noise(2.6,7,.70,dist=.6),.57,.70),.7);c=h.mix(sc,c,(.36,.215,.110));c=h.mix(h.mul(cr,.30),c,(.035,.014,.007))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.014,.006,.003));w=h.mul(worn(h),.75);c=h.mix(w,c,(.45,.28,.155));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(h.most(sc,w),h.rng(a,.3,.7,.36,.52),.74),Normal=h.bump(h.math('SUBTRACT',b,h.mul(cr,.5)),.34,.014))
@material
def berber(h,way=0):                                                        # Egypt and Tunis: BERBER2, 3. Camel-hair cloth in stripes across its length (x), no two the same width
    x=h.mul(h.xyz()[way],1.0);r_=h.n('ShaderNodeValToRGB');r_.color_ramp.interpolation='CONSTANT';e=r_.color_ramp.elements;S=((0,(.030,.018,.012)),(.10,(.36,.050,.018)),(.23,(.52,.36,.19)),(.29,(.36,.050,.018)),(.40,(.055,.030,.020)),(.45,(.52,.36,.19)),(.49,(.055,.030,.020)),(.55,(.30,.120,.030)),(.70,(.52,.36,.19)),(.735,(.17,.022,.014)),(.86,(.52,.36,.19)),(.90,(.17,.022,.014)))
    for i,(p,c) in enumerate(S):q=e[i] if i<2 else e.new(p);q.position=p;q.color=(*c,1)
    wob=h.mul(h.math('SUBTRACT',h.noise(2.0,3,.5),.5),.05);h.L(h.math('FRACT',h.add(h.mul(x,.52),h.add(wob,8.13))),r_.inputs[0]);wv=h.noise(22,3,.62,stretch=(1.6,.35,.35));c=h.mix(h.mul(h.rng(wv,.42,.66),.45),r_.outputs[0],(.60,.46,.29));c=h.mix(h.rng(h.noise(.8,5,.6),.35,.7,.35,0),c,(.09,.06,.035));g=grime(h);c=h.mix(h.mul(g,.8),c,(.018,.010,.006));h.set(Base_Color=c,Metallic=0.0,Roughness=.93,Normal=h.bump(wv,.75,.03),Sheen_Weight=.35)
LIB.update(berber_up=lambda:(lambda h:(berber(h,2),h.m)[1])(M('berber_up')))
@material
def diver_brass(h):                                                     # the ship's: DIVI. Orange brass, sea-green round every bolt, spotted by salt
    a,b=h.noise(1.6,7,.64),h.noise(6,7,.70);c=h.mix(h.rng(a,.3,.7),(.34,.140,.028),(.66,.335,.085));c=h.mix(h.mul(h.rng(b,.58,.70),.65),c,(.110,.045,.014));g=grime(h);v=h.most(h.mul(g,1.0),h.mul(h.rng(h.noise(2.1,7,.7,dist=.5),.62,.70),.7));c=h.mix(h.mul(v,.8),c,h.mix(h.rng(b,.4,.65),(.040,.150,.125),(.17,.38,.32)))
    w=h.mul(worn(h),.85);c=h.mix(w,c,(.95,.66,.28));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(v,.8)),Roughness=h.mix_(w,h.mix_(v,h.rng(b,.3,.7,.26,.42),.80),.20),Normal=h.bump(b,.22,.012))
@material
def lamp_flame(h):                                                      # LANT: the light in his lantern, whiter at the wick
    z=h.xyz()[2];a=h.noise(1.6,4,.6,stretch=(1,1,.5),dist=.6);c=h.mix(h.rng(a,.35,.66),(.80,.105,.006),(1.0,.42,.050));h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.rng(a,.3,.7,.45,1.7))
def flag_cloth(name,colour):                                            # Tibet: TIBFLAGS. Thin cotton, bleached by the sun, printed in black (carving.flag_print)
    h=M(name);a,wv=h.noise(1.0,5,.6),h.noise(26,3,.6);c=h.mix(h.rng(a,.35,.68),tuple(x*.55 for x in colour),colour);c=h.mix(h.mul(h.rng(a,.55,.75),.45),c,(.62,.58,.50));c=h.mix(h.mul(h.rng(wv,.45,.65),.20),c,(.08,.07,.06));c=h.mix(h.mul(worn(h),.22),c,(.66,.62,.54));h.set(Base_Color=c,Roughness=.95,Normal=h.bump(wv,.75,.020),Sheen_Weight=.3);return h.m
LIB.update(flag_blue=lambda:flag_cloth('flag_blue',(.025,.110,.42)),flag_white=lambda:flag_cloth('flag_white',(.62,.60,.54)),flag_red=lambda:flag_cloth('flag_red',(.46,.030,.022)),flag_green=lambda:flag_cloth('flag_green',(.030,.205,.075)),flag_gold=lambda:flag_cloth('flag_gold',(.62,.37,.035)))
@material
def junk_lacquer(h):                                                    # Shenzhou, the prow of a junk (TITLE6): red lacquer gone thin on its high places, gold leaf left where nobody rubs
    a,b=h.noise(1.0,5,.55),h.noise(6,6,.70);c=h.mix(h.rng(a,.3,.7),(.200,.010,.006),(.380,.026,.012));g=h.mul(h.rng(h.add(h.mul(h.rng(h.bend,.10,.42),.75),h.mul(b,.42)),.50,.60),.95);c=h.mix(g,c,(.86,.50,.14));d=grime(h);c=h.mix(h.mul(d,.85),c,(.020,.003,.002));h.set(Base_Color=c,Metallic=g,Roughness=h.mix_(g,.18,.26),Coat_Weight=h.inv(g),Coat_Roughness=.06,Normal=h.bump(a,.08,.02))
