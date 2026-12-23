# Final Doomer's own surfaces, by set: every set is another war, and none of these is used outside its own. Runs after shelf.py.
# ---- Plutonia: guns lost in the jungle and picked up again
@material
def jungle_steel(h):
    a,b=h.noise(1.4,7,.65),h.noise(7,7,.72);run=h.noise(2.0,6,.66,stretch=(1.6,1.6,.25));c=h.mix(h.rng(a,.3,.7),(.040,.042,.043),(.105,.108,.106));al=h.mul(h.rng(h.add(h.mul(h.noise(1.0,7,.7,dist=.5),.7),h.mul(b,.3)),.535,.585),.8);c=h.mix(h.mul(h.rng(run,.55,.68),.7),c,(.120,.045,.016));g=grime(h);al=h.most(al,h.mul(g,.85))
    c=h.mix(al,c,h.mix(h.rng(b,.35,.68),(.016,.030,.008),(.075,.120,.028)));w=h.mul(h.mul(worn(h),h.inv(h.mul(al,.7))),.95);c=h.mix(w,c,(.42,.42,.41));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.92,h.mul(al,.85)),Roughness=h.mix_(w,h.mix_(al,h.rng(b,.3,.7,.38,.56),.88),.26),Normal=h.bump(h.add(h.mul(b,.5),h.mul(al,.7)),.42,.018))
@material
def leaf(h):                                                            # what is growing on them: waxy, veined, yellow where it is dying
    a,b=h.noise(1.6,6,.6),h.noise(7,5,.66);c=h.mix(h.rng(a,.3,.7),(.012,.052,.006),(.050,.150,.016));c=h.mix(h.mul(h.rng(h.noise(1.1,5,.62),.56,.70),.8),c,(.215,.170,.020));e=h.rng(h.bend,.05,.4);c=h.mix(h.mul(e,.45),c,(.17,.26,.055));c=h.mix(h.mul(grime(h),.85),c,(.006,.014,.003));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.28,.46),Coat_Weight=.35,Coat_Roughness=.2,Normal=h.bump(b,.25,.012));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def wet_camo(h):                                                        # the ammunition box: three greens sprayed over each other, chipped to steel at the corners
    a,b,k=h.noise(.95,3,.5,dist=.9),h.noise(1.15,3,.5,dist=1.0),h.noise(8,6,.72);c=h.mix(h.rng(a,.49,.515),(.030,.062,.020),(.082,.112,.034));c=h.mix(h.rng(b,.555,.580),c,(.014,.018,.012));c=h.mix(h.mul(h.rng(k,.54,.75),.25),c,(.15,.17,.09));ch=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(k,.55,.8),.4)),.56,.62)
    c=h.mix(ch,c,(.30,.30,.29));c=h.mix(h.mul(grime(h),.85),c,(.014,.011,.006));h.set(Base_Color=c,Metallic=h.mul(ch,.9),Roughness=h.mix_(ch,.62,.34),Normal=h.bump(h.inv(ch),.5,.01,h.bump(k,.10,.004)))
# ---- Ancient Aliens
@material
def idol_blue(h):                                                       # the staff: turquoise stone, darker in every cut, polished by hands that had four fingers
    a,b=h.noise(1.1,7,.63,dist=1.2),h.noise(8,6,.70);c=h.mix(h.rng(a,.3,.7),(.006,.150,.240),(.022,.350,.460));c=h.mix(h.mul(h.rng(b,.56,.74),.45),c,(.004,.080,.130));c=h.mix(h.mul(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(.9,6,.6,dist=2.0),.5)),.012,.0),.6),c,(.004,.040,.060));c=h.mix(h.mul(grime(h),.9),c,(.002,.030,.055));c=h.mix(h.mul(worn(h),.7),c,(.16,.66,.74));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.24,.40),Coat_Weight=.4,Coat_Roughness=.12,Normal=h.bump(b,.22,.012))
@material
def trooper_shell(h):                                                   # the cloaked ones: violet metal that goes magenta where it turns away from you
    a,b=h.noise(1.3,6,.60),h.noise(9,5,.68);l=h.n('ShaderNodeLayerWeight');l.inputs[0].default_value=.42;f=l.outputs[1];c=h.mix(h.rng(a,.3,.7),(.050,.030,.140),(.120,.070,.260));c=h.mix(h.rng(f,.15,.75),c,(.52,.030,.30));c=h.mix(h.mul(grime(h),.85),c,(.010,.004,.022));w=h.mul(worn(h),.8);c=h.mix(w,c,(.62,.56,.72));h.set(Base_Color=c,Metallic=.90,Roughness=h.mix_(w,h.rng(b,.3,.7,.24,.36),.18),Normal=h.bump(b,.12,.006))
def traces(name,line,ground,power=2.2):                                 # black glass with a city's worth of right angles alight under it
    h=M(name);on=None
    for s,r in ((1.7,.030),(3.6,.040)):
        for k in (0,2):
            q=h.xyz()[k];o=h.xyz()[2-k];cell=h.math('FLOOR',h.mul(o,s));j=h.math('FRACT',h.math('SINE',h.add(h.mul(cell,12.9),k*7.7+s)));near=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(o,s)),.5)),r*s*.35,r*s*.18);run=h.rng(h.noise(.9*s,1,.3,stretch=(1,.01,.06) if k==2 else (.06,.01,1)),.50,.52);k_=h.mul(near,run);on=k_ if on is None else h.most(on,k_)
    a=h.noise(2.0,5,.6);c=h.mix(on,ground,line);c=h.mix(h.mul(worn(h),.5),c,(.14,.14,.17));h.set(Base_Color=c,Metallic=.2,Roughness=h.rng(a,.3,.7,.08,.18),Coat_Weight=.8,Coat_Roughness=.03,Emission_Color=line,Emission_Strength=h.mul(on,power+3*glow));return h.m
LIB.update(star_black=lambda:traces('star_black',(.010,.36,.56),(.006,.006,.012)))
def lit(name,c,power=.42):                                              # a lamp's own colour: low, or the picture bleaches it
    h=M(name);a=h.noise(1.4,3,.5);h.set(Base_Color=c,Roughness=.12,Coat_Weight=.8,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=h.mul(h.rng(a,.3,.7,.7,1.2),power*(1+glow)));return h.m
LIB.update(glyph_green=lambda:lit('glyph_green',(.10,.62,.008)))
LIB.update(lamp_magenta=lambda:lit('lamp_magenta',(.90,.004,.16)))
# ---- Japanese Community Project
@material
def shrine_lacquer(h):                                                  # the cannon that is a shrine: many coats of red, black showing through at every corner
    a,b=h.noise(.9,5,.55),h.noise(6,6,.70);k=h.rng(h.add(h.mul(worn(h),.85),h.mul(h.rng(b,.62,.85),.35)),.40,.50);c=h.mix(h.rng(a,.3,.7),(.150,.006,.008),(.300,.014,.012));c=h.mix(k,c,h.mix(h.rng(h.bend,.25,.6),(.012,.008,.008),(.24,.12,.06)));c=h.mix(h.mul(grime(h),.85),c,(.018,.002,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(k,.12,.42),Coat_Weight=h.inv(k),Coat_Roughness=.04,Normal=h.bump(h.inv(k),.35,.008,h.bump(a,.06,.03)))
@material
def seal_paper(h):                                                      # slips of rough paper, yellowed, burnt at one corner
    a,f=h.noise(1.0,6,.62),h.noise(12,5,.66,stretch=(.35,1.4,1.8));c=h.mix(h.rng(a,.3,.7),(.46,.36,.21),(.68,.60,.43));c=h.mix(h.mul(h.rng(f,.55,.70),.35),c,(.36,.26,.14));c=h.mix(h.mul(h.rng(h.noise(.8,5,.6),.60,.72),.55),c,(.20,.10,.040));c=h.mix(h.mul(worn(h),.35),c,(.16,.075,.030));h.set(Base_Color=c,Roughness=.92,Normal=h.bump(f,.45,.012));h.bs.inputs['Subsurface Weight'].default_value=.12
@material
def amber_plate(h):                                                     # the prism gun's yellow: old enamel gone to honey, chipped grey
    a,b=h.noise(1.0,6,.6),h.noise(6.5,7,.72);c=h.mix(h.rng(a,.3,.7),(.33,.155,.010),(.60,.330,.024));k=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.54,.80),.42)),.52,.58);c=h.mix(h.mul(h.rng(b,.50,.72),.4),c,(.150,.062,.008));c=h.mix(k,c,(.24,.24,.25));c=h.mix(h.mul(grime(h),.88),c,(.020,.010,.003));h.set(Base_Color=c,Metallic=h.mul(k,.9),Roughness=h.mix_(k,.30,.38),Coat_Weight=h.mul(h.inv(k),.4),Coat_Roughness=.12,Normal=h.bump(h.inv(k),.55,.012))
@material
def straw_rope(h):                                                      # rice straw, twisted
    b=h.noise(12,4,.7,stretch=(.35,1.6,1.6));a=h.noise(1.4,5,.6);c=h.mix(h.rng(b,.3,.7),(.230,.150,.055),(.62,.470,.230));c=h.mix(h.mul(h.rng(a,.55,.72),.4),c,(.30,.17,.060));c=h.mix(h.mul(grime(h),.88),c,(.050,.026,.008));h.set(Base_Color=c,Roughness=.86,Normal=h.bump(b,.75,.03))
# ---- Alien Vendetta
@material
def vendetta_black(h):                                                  # black hide on black iron: soft in the middle, greasy grey at its edges
    a,b=h.noise(1.2,6,.60),h.noise(26,3,.6);c=h.mix(h.rng(a,.3,.7),(.011,.011,.010),(.030,.030,.028));c=h.mix(h.mul(grime(h),.8),c,(.004,.004,.003));w=h.mul(worn(h),.85);c=h.mix(w,c,(.17,.165,.150));h.set(Base_Color=c,Metallic=h.mul(w,.7),Roughness=h.mix_(w,h.rng(a,.3,.7,.40,.60),.34),Normal=h.bump(b,.22,.006))
@material
def wasp_yellow(h):                                                     # its other colour: mustard, scratched to black
    a,b,s=h.noise(.9,5,.6),h.noise(7,7,.72),h.noise(2.4,3,.6,stretch=(.10,2,11));k=h.most(h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.55,.80),.40)),.50,.55),h.mul(h.rng(s,.655,.690),h.rng(a,.47,.60)));c=h.mix(h.rng(a,.3,.7),(.340,.225,.008),(.560,.400,.020));c=h.mix(k,c,(.016,.015,.012));c=h.mix(h.mul(grime(h),.88),c,(.012,.009,.003));h.set(Base_Color=c,Metallic=h.mul(k,.5),Roughness=h.mix_(k,.40,.55),Normal=h.bump(h.inv(k),.5,.010))
LIB.update(particle_violet=lambda:lit('particle_violet',(.17,.002,.80),.75))
# ---- Whitemare
@material
def frost_plate(h):                                                     # the letters of its name: blue-grey plate, scored, with ice standing in every hollow and along every top edge
    a,b=h.noise(1.2,7,.64),h.noise(7,7,.72);sc=h.rng(h.noise(3,3,.6,stretch=(.12,2,8)),.63,.68);c=h.mix(h.rng(a,.3,.7),(.085,.130,.175),(.200,.275,.335));c=h.mix(h.mul(sc,.5),c,(.36,.44,.50));n=h.n('ShaderNodeSeparateXYZ');h.L(h.n('ShaderNodeTexCoord').outputs['Normal'],n.inputs[0]);up=h.rng(h.add(h.mul(n.outputs[2],.55),h.mul(b,.60)),.56,.70);s=h.most(h.most(h.mul(grime(h),1.0),up),h.mul(h.rng(h.noise(1.6,8,.76,dist=.6),.535,.58),.85))
    c=h.mix(s,c,h.mix(h.rng(b,.4,.65),(.50,.66,.78),(.86,.92,.96)));w=h.mul(h.mul(worn(h),h.inv(s)),.8);c=h.mix(w,c,(.58,.64,.68));h.set(Base_Color=c,Metallic=h.mul(h.inv(s),.80),Roughness=h.mix_(s,h.rng(b,.3,.7,.34,.50),h.rng(b,.45,.6,.18,.72)),Normal=h.bump(h.add(h.mul(s,.9),h.mul(b,.4)),.60,.028));h.bs.inputs['Subsurface Weight'].default_value=.05
@material
def thermo_orange(h):                                                   # what you can see in a snowstorm: orange paint, soot on it, blued by heat towards the ends
    a,b=h.noise(1.0,6,.6),h.noise(7,7,.72);k=h.rng(h.add(h.mul(worn(h),.85),h.mul(h.rng(b,.56,.80),.42)),.52,.57);c=h.mix(h.rng(a,.3,.7),(.42,.075,.008),(.74,.165,.016));so=h.mul(h.rng(h.noise(1.3,7,.68,dist=.8),.55,.68),.85);c=h.mix(so,c,(.022,.013,.010));c=h.mix(k,c,(.26,.27,.29));c=h.mix(h.mul(grime(h),.88),c,(.014,.007,.004));h.set(Base_Color=c,Metallic=h.mul(k,.9),Roughness=h.mix_(k,h.mix_(so,.36,.80),.32),Normal=h.bump(h.inv(k),.5,.010))
@material
def ember(h):                                                           # the heat they carry about with them
    v=h.n('ShaderNodeTexVoronoi',i_Scale=2.6,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);b=h.noise(3.2,6,.66,dist=.8);k=h.mul(h.rng(h.add(v.outputs[0],h.mul(h.math('SUBTRACT',b,.5),.22)),.085,.0),h.rng(h.noise(1.0,4,.55),.36,.60,.15,1));c=h.mix(h.rng(b,.35,.7),(.016,.009,.007),(.060,.030,.020));c=h.mix(k,c,(1.0,.20,.015));h.set(Base_Color=c,Roughness=.85,Normal=h.bump(h.math('SUBTRACT',b,h.mul(k,1.1)),.70,.04),Emission_Color=h.mix(h.rng(k,.4,1),(1.0,.10,.006),(1.0,.48,.10)),Emission_Strength=h.mul(k,3.2+4*glow))
# ---- one each for the other four
@material
def earth_chrome(h):                                                    # Doom II: the big chaingun's mirror finish, finger-marked
    a,b=h.noise(1.2,5,.6),h.noise(9,5,.66);c=h.mix(h.rng(a,.3,.7),(.60,.61,.64),(.80,.81,.84));c=h.mix(h.mul(grime(h),.9),c,(.014,.013,.013));h.set(Base_Color=c,Metallic=.84,Roughness=h.add(h.rng(a,.35,.72,.20,.38),h.mul(grime(h),.4)),Normal=h.bump(b,.04,.004))
@material
def lab_rubber(h):                                                      # TNT: blue-black rubber and coated steel, no shine anywhere to give you away
    a,p=h.noise(.9,5,.6),h.noise(34,2,.5);c=h.mix(h.rng(a,.3,.7),(.010,.011,.018),(.024,.026,.038));c=h.mix(h.mul(grime(h),.7),c,(.003,.003,.005));c=h.mix(h.mul(worn(h),.6),c,(.095,.10,.125));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(a,.35,.65,.70,.52),Normal=h.bump(p,.40,.006))
@material
def saturn_silver(h):                                                   # Back to Saturn X: pale cast alloy, a cold blue in its shade
    a,b=h.noise(1.1,6,.6),h.noise(12,4,.66);c=h.mix(h.rng(a,.3,.7),(.22,.225,.30),(.40,.41,.47));c=h.mix(h.mul(grime(h),.88),c,(.008,.010,.040));w=h.mul(worn(h),.7);c=h.mix(w,c,(.76,.78,.84));h.set(Base_Color=c,Metallic=.85,Roughness=h.mix_(w,h.rng(b,.3,.7,.30,.42),.18),Normal=h.bump(b,.14,.005))
LIB.update(hot_pink=lambda:lit('hot_pink',(.80,.004,.17),.16))
@material
def pit_iron(h):                                                        # Hellbound: iron with old blood dried in its casting, brass-brown on the high places
    a,b=h.noise(1.5,7,.65),h.noise(7,7,.72);c=h.mix(h.rng(a,.3,.7),(.020,.021,.022),(.062,.062,.062));bl=h.mul(h.rng(h.noise(1.2,7,.68,dist=.9),.55,.63),.85);c=h.mix(bl,c,(.070,.010,.005));c=h.mix(h.mul(grime(h),.9),c,(.024,.006,.003));w=h.mul(worn(h),.9);c=h.mix(w,c,(.40,.265,.135));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.95,h.mul(bl,.7)),Roughness=h.mix_(w,h.rng(b,.3,.7,.38,.60),.26),Normal=h.bump(b,.42,.016))
@material
def rime(h):                                                            # Whitemare: ice off its rails: clear, blue inside, white where it froze fast
    a,b=h.noise(1.5,6,.6,dist=1.2),h.noise(6,6,.68);k=h.rng(a,.46,.60);c=h.mix(h.rng(b,.3,.7),(.110,.270,.400),(.320,.540,.670));c=h.mix(h.mul(k,.85),c,(.80,.90,.96));c=h.mix(h.mul(worn(h),.4),c,(.72,.88,.96));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(k,.07,.40),Coat_Weight=.7,Coat_Roughness=.04,Normal=h.bump(h.add(a,h.mul(b,.3)),.40,.03),Emission_Color=(.10,.30,.50),Emission_Strength=.08);h.bs.inputs['Subsurface Weight'].default_value=.25;h.bs.inputs['Subsurface Scale'].default_value=.25
# ---- the lamps of the sets that had none of their own
LIB.update(wasp_lamp=lambda:lit('wasp_lamp',(.34,.60,.004)))            # Alien Vendetta: on its rifle, sour green
LIB.update(night_green=lambda:lit('night_green',(.006,.62,.10)))        # TNT: the eye
LIB.update(pit_red=lambda:lit('pit_red',(.80,.020,.004),.30))           # Hellbound: the telephone, waiting
