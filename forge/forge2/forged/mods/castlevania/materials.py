# Castlevania: Simon's Destiny's own surfaces, read off its walls and its things: cold castle block, tower brick, a cathedral bell gone teal, clock-tower brass, coffin marble, chapel glass, blood.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def castle_stone(h):                                                    # CVBRIC11, CVSTONE4: hewn block, blue in the cold, pale where it was struck, soot low down
    a,b=h.noise(.9,6,.62),h.noise(6,6,.72);p=h.rng(h.noise(2.2,4,.55),.60,.70);c=h.mix(h.rng(a,.3,.7),(.052,.058,.078),(.165,.172,.200));c=h.mix(h.mul(h.rng(b,.52,.72),.5),c,(.250,.255,.275));c=h.mix(h.mul(p,.45),c,(.030,.034,.046));w=h.mul(worn(h),.7);c=h.mix(w,c,(.36,.36,.38));g=grime(h);c=h.mix(h.mul(g,.95),c,(.010,.011,.016))
    h.set(Base_Color=c,Metallic=0.0,Roughness=.86,Normal=h.bump(h.add(b,h.mul(p,-.6)),.62,.030))
@material
def tower_brick(h):                                                     # CVTOW14: the clock tower's dark red brick, every one burnt differently, black joints
    q=h.xyz();M_=h.math;v_=h.mul(q[2],2.6);row=M_('FLOOR',v_);u=h.add(h.mul(h.add(q[0],h.mul(q[1],.8)),1.25),h.mul(M_('PINGPONG',row,1.0),.5));fu,fv=M_('FRACT',u),M_('FRACT',v_)
    e=M_('MINIMUM',h.mul(M_('MINIMUM',fu,M_('SUBTRACT',1.0,fu)),2.08),M_('MINIMUM',fv,M_('SUBTRACT',1.0,fv)));k=h.rng(h.add(e,h.mul(h.noise(5,4,.6),.06)),.075,.125);s=M_('FRACT',h.mul(M_('SINE',h.add(h.mul(M_('FLOOR',u),12.9),h.mul(row,78.2))),437.5));b=h.noise(7,6,.7)
    c=h.mix(s,(.060,.012,.012),(.170,.034,.026));c=h.mix(h.mul(h.rng(b,.5,.72),.5),c,(.260,.075,.055));c=h.mix(h.inv(k),c,(.012,.008,.010));g=grime(h);c=h.mix(h.mul(g,.8),c,(.008,.005,.006));h.set(Base_Color=c,Metallic=0.0,Roughness=.82,Normal=h.bump(h.add(h.mul(k,.8),h.mul(b,.35)),.8,.05))
@material
def bell_teal(h):                                                       # CBLLA0: the cathedral's bell: bronze nobody has rubbed for three hundred years, teal, brown at its lip
    a,b=h.noise(.9,7,.64),h.noise(7,6,.7);st=h.noise(2.4,5,.65,stretch=(1.6,1.6,.16));c=h.mix(h.rng(a,.3,.7),(.018,.090,.105),(.070,.230,.245));c=h.mix(h.mul(h.rng(st,.50,.72),.55),c,(.150,.360,.350));c=h.mix(h.mul(h.rng(b,.58,.74),.6),c,(.050,.032,.016));w=h.mul(worn(h),.9);c=h.mix(w,c,(.56,.34,.13));g=grime(h);c=h.mix(h.mul(g,.9),c,(.006,.018,.020))
    h.set(Base_Color=c,Metallic=h.mix_(w,.45,1.0),Roughness=h.mix_(w,h.rng(b,.3,.7,.46,.68),.24),Normal=h.bump(b,.30,.014))
@material
def clock_brass(h):                                                     # CVCLOK1, CVFGEAR1: the tower's works: yellow brass, oil gone brown in the corners, bright teeth
    a,b=h.noise(1.1,6,.6),h.noise(9,5,.68);c=h.mix(h.rng(a,.3,.7),(.420,.240,.050),(.720,.460,.110));c=h.mix(h.mul(h.rng(b,.55,.72),.45),c,(.180,.085,.020));w=worn(h);c=h.mix(w,c,(1.0,.80,.36));g=grime(h);c=h.mix(h.mul(g,.95),c,(.030,.014,.005))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(b,.3,.7,.30,.50),.16),Normal=h.bump(b,.18,.010))
@material
def cog_steel(h):                                                       # CVFGEAR1's rim, the axe: grey steel, turned, lilac in its shadows
    a,b=h.noise(1.0,6,.6),h.noise(13,3,.6,stretch=(1.6,.1,1.6));c=h.mix(h.rng(a,.3,.7),(.200,.195,.225),(.430,.425,.465));c=h.mix(h.mul(h.rng(b,.56,.72),.4),c,(.120,.115,.150));w=worn(h);c=h.mix(w,c,(.86,.86,.92));g=grime(h);c=h.mix(h.mul(g,.95),c,(.016,.013,.022))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.mix_(w,h.rng(a,.3,.7,.28,.44),.16),Normal=h.bump(b,.12,.006))
@material
def spear_iron(h):                                                      # CVSPEAR3, CVDOOR2: railings: black iron, hammered, rust weeping out of the joints
    a,b=h.noise(1.6,7,.65),h.noise(4.2,3,.5);ru=h.rng(h.noise(1.9,7,.72,dist=.8),.52,.64);c=h.mix(h.rng(a,.3,.7),(.022,.020,.024),(.075,.070,.078));c=h.mix(h.mul(ru,.85),c,(.150,.042,.012));w=h.mul(worn(h),.8);c=h.mix(w,c,(.36,.34,.36));g=grime(h);c=h.mix(h.mul(g,.8),c,(.008,.005,.005))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.95,h.mul(ru,.8)),Roughness=h.mix_(w,h.mix_(ru,.46,.80),.26),Normal=h.bump(h.add(h.mul(b,.9),h.mul(a,.4)),.50,.040))
def marble(name,lo,hi,vein,rough=.16):                                  # the castle's polished stones: clouds, and white cracks that run right across
    h=M(name);a=h.noise(.8,6,.62,dist=1.8);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(.85,6,.62,dist=1.6),.5)),.014,.0);v2=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.9,5,.6,dist=1.2),.5)),.010,.0);c=h.mix(h.rng(a,.3,.7),lo,hi);c=h.mix(h.mul(v,.75),c,vein);c=h.mix(h.mul(v2,.35),c,vein)
    w=h.mul(worn(h),.5);c=h.mix(w,c,vein);g=grime(h);c=h.mix(h.mul(g,.9),c,tuple(x*.12 for x in lo));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(g,rough,.6),Coat_Weight=.5,Coat_Roughness=.08,Normal=h.bump(h.mul(v,-1.0),.10,.006));return h.m
LIB.update(coffin_marble=lambda:marble('coffin_marble',(.006,.040,.026),(.022,.110,.070),(.300,.420,.340)),atrium_marble=lambda:marble('atrium_marble',(.030,.007,.042),(.105,.030,.130),(.420,.300,.470)))
@material
def stage_velvet(h):                                                    # CVDETR1, CVCARPT1: drapes and carpet: deep red pile, light only where it turns away from you
    a=h.noise(.9,5,.6);b=h.noise(38,3,.7);f=h.n('ShaderNodeLayerWeight',i_Blend=.45).outputs[1];c=h.mix(h.rng(a,.3,.7),(.150,.006,.007),(.330,.014,.013));c=h.mix(h.mul(f,.55),c,(.72,.10,.075));g=grime(h);c=h.mix(h.mul(g,.9),c,(.020,.001,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=.92,Normal=h.bump(b,.35,.012))
@material
def crypt_bone(h):                                                      # CVBONES, CVDUNG2: bones built into the walls: brown, dry, cracked, polished by nobody
    a,b=h.noise(1.1,6,.62),h.noise(6,6,.7);cr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.5,5,.62,dist=1.0),.5)),.011,.0);c=h.mix(h.rng(a,.3,.7),(.235,.165,.095),(.520,.420,.275));c=h.mix(h.mul(h.rng(b,.54,.72),.45),c,(.130,.080,.040));c=h.mix(h.mul(cr,.9),c,(.026,.014,.007));w=h.mul(worn(h),.8);c=h.mix(w,c,(.74,.64,.46));g=grime(h);c=h.mix(h.mul(g,.95),c,(.030,.017,.009))
    h.set(Base_Color=c,Metallic=0.0,Roughness=.62,Normal=h.bump(h.math('SUBTRACT',b,cr),.30,.012));h.bs.inputs['Subsurface Weight'].default_value=.06
@material
def gargoyle_slate(h):                                                  # CVDMA0: black slate rained on for centuries, white streaks from the birds
    a,b=h.noise(1.2,6,.64),h.noise(8,6,.7);st=h.rng(h.noise(1.6,5,.62,stretch=(1.5,1.5,.22)),.58,.70);c=h.mix(h.rng(a,.3,.7),(.022,.023,.028),(.078,.080,.090));c=h.mix(h.mul(st,.45),c,(.250,.255,.250));w=h.mul(worn(h),.7);c=h.mix(w,c,(.22,.22,.24));g=grime(h);c=h.mix(h.mul(g,.95),c,(.005,.005,.007));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.48,.72),Normal=h.bump(b,.45,.020))
@material
def gorgon_green(h):                                                    # MEDUA1: skin like a wet leaf: small scales, yellow under the chin
    v=h.n('ShaderNodeTexVoronoi',i_Scale=7.5,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);k=h.rng(v.outputs[0],.0,.13);a=h.noise(1.1,5,.6);c=h.mix(h.rng(a,.3,.7),(.012,.070,.022),(.055,.200,.050));c=h.mix(h.mul(h.rng(a,.60,.78),.6),c,(.260,.300,.070));c=h.mix(h.mul(h.inv(k),.85),c,(.004,.022,.009));w=h.mul(worn(h),.5);c=h.mix(w,c,(.36,.46,.20));g=grime(h);c=h.mix(h.mul(g,.9),c,(.003,.012,.005))
    h.set(Base_Color=c,Metallic=0.0,Roughness=.34,Coat_Weight=.4,Coat_Roughness=.18,Normal=h.bump(k,.45,.018))
@material
def tallow(h):                                                          # CVCLA0: candles: yellow fat, lit from the top, soot in the drips
    a=h.noise(1.4,5,.6);c=h.mix(h.rng(a,.3,.7),(.62,.50,.30),(.84,.74,.52));g=grime(h);c=h.mix(h.mul(g,.8),c,(.26,.15,.06));h.set(Base_Color=c,Metallic=0.0,Roughness=.42,Normal=h.bump(a,.15,.02));h.bs.inputs['Subsurface Weight'].default_value=.25;h.bs.inputs['Subsurface Radius'].default_value=(.5,.25,.10)
@material
def wall_roast(h):                                                      # PORKA0: the meat that waits in the wall: brown crackling, fat shining, burnt on its ridges
    a,b=h.noise(1.2,6,.62,dist=.6),h.noise(7,5,.7);c=h.mix(h.rng(a,.3,.7),(.200,.062,.015),(.500,.205,.050));c=h.mix(h.mul(h.rng(b,.52,.68),.6),c,(.080,.022,.007));w=h.mul(worn(h),.7);c=h.mix(w,c,(.060,.018,.007));g=grime(h);c=h.mix(h.mul(g,.6),c,(.62,.30,.10));h.set(Base_Color=c,Metallic=0.0,Roughness=.26,Coat_Weight=.6,Coat_Roughness=.12,Normal=h.bump(b,.35,.022));h.bs.inputs['Subsurface Weight'].default_value=.08
def glass_(name,deep,lit,power,streak=.0):                              # its glass, in leads and in bottles: colour lying in it, uneven, blown by mouth, the light behind it
    h=M(name);a=h.noise(1.2,4,.55,dist=1.2);bb=h.rng(h.noise(9,2,.5),.70,.76);c=h.mix(h.rng(a,.3,.7),deep,lit);c=h.mix(h.mul(bb,.4),c,tuple(min(1,x+.25) for x in lit));h.set(Base_Color=tuple(x*.6 for x in deep),Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mul(h.rng(a,.25,.75,.45,1.0),power),Normal=h.bump(a,.12,.03));return h.m
LIB.update(chapel_amber=lambda:glass_('chapel_amber',(.60,.170,.008),(1.0,.420,.030),.50),chapel_ember=lambda:glass_('chapel_ember',(.42,.050,.004),(.90,.160,.012),.50),chapel_rose=lambda:glass_('chapel_rose',(.24,.003,.050),(.70,.010,.130),.55),chapel_violet=lambda:glass_('chapel_violet',(.060,.030,.36),(.230,.140,.90),.48),
           blood_glass=lambda:glass_('blood_glass',(.20,.002,.003),(.75,.008,.010),.42),holy_water=lambda:glass_('holy_water',(.004,.050,.42),(.030,.230,1.0),.50))
def candle_fire():                                                      # its flames: orange, three of them always leaning the same way
    h=M('candle_fire');a=h.noise(1.6,4,.6,stretch=(1.6,1.6,.5),dist=.8);c=h.mix(h.rng(a,.32,.66),(1.0,.090,.003),(1.0,.330,.014));h.set(Base_Color=h.mix(.6,c,(.05,.01,.002)),Roughness=.6,Emission_Color=c,Emission_Strength=.50);return h.m
def lamp_pane():                                                        # CVTCA0: the pane of a street lamp in fog: cream
    h=M('lamp_pane');a=h.noise(1.0,3,.5);c=h.mix(h.rng(a,.3,.7),(1.0,.52,.140),(1.0,.70,.280));h.set(Base_Color=(.30,.20,.09),Roughness=.25,Coat_Weight=.6,Coat_Roughness=.1,Emission_Color=c,Emission_Strength=.55);return h.m
LIB.update(candle_fire=candle_fire,lamp_pane=lamp_pane)
