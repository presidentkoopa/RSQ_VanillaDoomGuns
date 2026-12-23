# DBP 9, Legend of the Hidden Tech: its own surfaces. A jungle temple with a television studio built into it, and under both of them something green that was there first.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def cut_block(name,lo,hi,seam,paint=None):                              # RTEX, FBRK, EGYPF: the temple; some of it still has its red on
    h=M(name);a,b,d=h.noise(1.0,7,.70),h.noise(5,7,.80),h.noise(20,4,.7);c=h.mix(h.rng(h.add(h.mul(a,.6),h.mul(b,.4)),.32,.66),lo,hi);c=h.mix(h.mul(h.rng(d,.56,.70),.5),c,tuple(q*.4 for q in lo));w=h.rng(h.add(h.mul(worn(h),.9),h.mul(b,.35)),.52,.70)
    if paint:c=h.mix(h.mul(h.inv(w),h.rng(b,.36,.50)),c,h.mix(a,tuple(q*.55 for q in paint),paint))
    else:c=h.mix(h.mul(w,.7),c,tuple(min(1,q*1.4+.04) for q in hi))
    g=grime(h);c=h.mix(h.mul(g,.98),c,seam);h.set(Base_Color=c,Metallic=0.0,Roughness=.82,Normal=h.bump(h.add(h.add(a,h.mul(b,.8)),h.mul(d,.3)),.80,.036));return h.m
LIB.update(temple_brown=lambda:cut_block('temple_brown',(.115,.066,.032),(.300,.190,.105),(.018,.009,.004)),temple_grey=lambda:cut_block('temple_grey',(.090,.088,.080),(.260,.250,.225),(.014,.013,.010)),temple_red=lambda:cut_block('temple_red',(.130,.080,.044),(.330,.220,.130),(.020,.006,.004),(.330,.020,.014)))
@material
def temple_moss(h):                                                     # UNGRUN, JSVINE: what the jungle has had back
    a,b=h.noise(1.2,7,.74),h.noise(7,7,.82);sp=h.n('ShaderNodeSeparateXYZ');geo=h.n('ShaderNodeNewGeometry');h.L(geo.outputs['Normal'],sp.inputs[0]);k=h.rng(h.add(h.add(h.mul(a,.75),h.mul(b,.35)),h.mul(sp.outputs[2],.14)),.52,.60);s=h.mix(h.rng(b,.3,.7),(.070,.062,.048),(.200,.180,.140));m=h.mix(h.rng(b,.32,.68),(.012,.044,.008),(.070,.190,.030));c=h.mix(k,s,m);g=grime(h);c=h.mix(h.mul(g,.97),c,(.006,.010,.003));h.set(Base_Color=c,Metallic=0.0,Roughness=.90,Normal=h.bump(h.add(h.mul(k,.9),h.mul(b,.6)),.85,.050))
@material
def set_wood(h):                                                        # HBOX, FWOOD07: painted to look like the old kind. It is the new kind
    ln=h.noise(2.6,7,.72,stretch=(1.9,1.9,.14),dist=.7);a=h.noise(1.1,5,.62);c=h.mix(h.rng(ln,.3,.7),(.110,.054,.022),(.330,.190,.090));w=h.mul(worn(h),.85);c=h.mix(w,c,(.520,.380,.230));g=grime(h);c=h.mix(h.mul(g,.95),c,(.012,.005,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=.56,Normal=h.bump(ln,.50,.022))
@material
def show_steel(h):                                                      # SHAWN_40, SPCPNL: everything the audience is not to see
    a,b=h.noise(1.1,5,.62),h.noise(9,6,.74,stretch=(.2,3,1));c=h.mix(h.rng(a,.3,.7),(.200,.205,.215),(.420,.430,.445));c=h.mix(h.mul(h.rng(b,.58,.72),.35),c,(.110,.112,.118));w=h.mul(worn(h),.85);c=h.mix(w,c,(.70,.71,.72));g=grime(h);c=h.mix(h.mul(g,.92),c,(.020,.021,.024));h.set(Base_Color=c,Metallic=.85,Roughness=h.mix_(a,.44,.30),Normal=h.bump(b,.14,.007))
@material
def stage_black(h):                                                     # ONAIR, T01: cases and stands
    a,b=h.noise(1.2,5,.60),h.noise(26,4,.6);c=h.mix(a,(.012,.012,.014),(.034,.034,.038));w=h.mul(worn(h),.75);c=h.mix(w,c,(.190,.190,.200));g=grime(h);c=h.mix(h.mul(g,.9),c,(.002,.002,.002));h.set(Base_Color=c,Metallic=.2,Roughness=.54,Normal=h.bump(b,.25,.005))
@material
def cue_cable(h):                                                       # WIRE1H: under every step
    a=h.noise(1.6,5,.62);c=h.mix(a,(.010,.010,.011),(.036,.036,.040));g=grime(h);c=h.mix(h.mul(g,.9),c,(.001,.001,.001));h.set(Base_Color=c,Metallic=0.0,Roughness=.42,Coat_Weight=.2,Coat_Roughness=.2,Normal=h.bump(h.noise(8,5,.7),.12,.005))
@material
def carpet_red(h):                                                      # FCARP03: for the winners, and there is only one door off it
    a,b=h.noise(1.3,5,.62),h.noise(44,3,.7);X=h.n('ShaderNodeSeparateXYZ');h.L(h.co,X.inputs[0]);w=lambda k,f:h.math('ABSOLUTE',h.math('SINE',h.mul(X.outputs[k],f)));q=h.rng(h.mul(w(0,8.5),w(2,8.5)),.62,.68);c=h.mix(a,(.110,.006,.008),(.280,.018,.018));c=h.mix(h.mul(q,.85),c,(.340,.250,.130));c=h.mix(h.mul(h.rng(b,.40,.66),.45),c,(.030,.002,.003));g=grime(h);c=h.mix(h.mul(g,.95),c,(.012,.002,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=.94,Normal=h.bump(b,.75,.014))
@material
def hidden_tech(h):                                                     # INCTEKF, GRNTEKF: lift the block and this is what it was sitting on
    sp=h.n('ShaderNodeSeparateXYZ');h.L(h.co,sp.inputs[0]);u=h.add(sp.outputs[0],h.mul(sp.outputs[1],.8));z=sp.outputs[2];q=h.n('ShaderNodeTexVoronoi',i_Scale=2.3,distance='CHEBYCHEV');h.L(h.co,q.inputs[0]);sc=h.n('ShaderNodeSeparateColor');h.L(q.outputs['Color'],sc.inputs[0]);bars=lambda t,f,w:h.rng(h.math('ABSOLUTE',h.math('SINE',h.mul(t,f))),w,w*.4)
    up=h.rng(sc.outputs[0],.49,.51);wide=h.rng(sc.outputs[1],.49,.51);k=h.mix_(up,h.mix_(wide,bars(u,18.0,.22),bars(u,9.0,.16)),h.mix_(wide,bars(z,18.0,.22),bars(z,9.0,.16)));k=h.mul(k,h.rng(sc.outputs[2],.24,.26));a=h.noise(1.3,4,.6);b=h.noise(6,5,.7);c=h.mix(b,(.010,.020,.012),(.034,.058,.036));h.set(Base_Color=h.mix(k,c,(.010,.110,.020)),Metallic=.4,Roughness=.40,Emission_Color=h.mix(a,(.004,.32,.030),(.10,1.0,.16)),Emission_Strength=h.mul(h.mul(k,h.rng(a,.30,.62,.25,1.0)),.75),Normal=h.bump(k,.55,.022))
def led(name,edge,mid,power):                                           # LITA, CRED: signs. All of them are on
    h=M(name);X=h.n('ShaderNodeSeparateXYZ');h.L(h.co,X.inputs[0]);k=h.rng(h.math('ABSOLUTE',h.math('SINE',h.mul(X.outputs[2],20.0))),.10,.42,.35,1);n=h.n('ShaderNodeLayerWeight');n.inputs[0].default_value=.35;c=h.mix(n.outputs[1],mid,edge);h.set(Base_Color=tuple(q*.3 for q in edge),Roughness=.22,Coat_Weight=.6,Coat_Roughness=.05,Emission_Color=c,Emission_Strength=h.mul(k,power));return h.m
LIB.update(led_green=lambda:led('led_green',(.004,.19,.018),(.14,1.0,.20),.55),led_red=lambda:led('led_red',(.21,.002,.002),(1.0,.050,.030),.60),led_blue=lambda:led('led_blue',(.010,.014,.24),(.16,.20,1.0),.60))
def soft_lamp(name,edge,mid,power):                                     # FLITE05, SHAWNGN2: a bulb behind milk glass
    h=M(name);n=h.n('ShaderNodeLayerWeight');n.inputs[0].default_value=.40;h.set(Base_Color=tuple(q*.4 for q in mid),Roughness=.30,Coat_Weight=.4,Coat_Roughness=.08,Emission_Color=h.mix(n.outputs[1],mid,edge),Emission_Strength=power,Normal=h.bump(h.noise(20,4,.6),.06,.004));return h.m
LIB.update(studio_white=lambda:soft_lamp('studio_white',(.42,.41,.38),(.92,.90,.84),.46),sun_yellow=lambda:soft_lamp('sun_yellow',(.38,.19,.004),(1.0,.76,.060),.52))
@material
def prize_gold(h):                                                      # NUKAGE1: first prize. It is hot, and it comes up through the floor
    n=h.noise(1.2,5,.66,dist=1.4);v=h.n('ShaderNodeTexVoronoi',i_Scale=1.5,feature='SMOOTH_F1');h.L(h.co,v.inputs[0]);k=h.rng(h.add(h.mul(n,.7),h.mul(v.outputs[0],.5)),.34,.72);c=h.mix(k,(1.0,.66,.080),(.42,.090,.004));h.set(Base_Color=h.mix(k,(.40,.24,.030),(.120,.040,.004)),Roughness=.16,Coat_Weight=.8,Coat_Roughness=.04,Emission_Color=c,Emission_Strength=.50,Normal=h.bump(k,.35,.024))
@material
def scale_green(h):                                                     # SCALE_GU: the wall behind the wall
    v=h.n('ShaderNodeTexVoronoi',i_Scale=5.0);h.L(h.co,v.inputs[0]);b=h.noise(1.3,5,.66);k=h.rng(v.outputs[0],.12,.72);c=h.mix(k,h.mix(b,(.040,.200,.036),(.120,.400,.080)),(.004,.026,.006));w=h.mul(worn(h),.5);c=h.mix(w,c,(.240,.420,.190));h.set(Base_Color=c,Metallic=.15,Roughness=.30,Coat_Weight=.5,Coat_Roughness=.1,Normal=h.bump(h.inv(k),.75,.032))
@material
def black_glass(h):                                                     # FNAT07: what they cut with, before they had a studio
    a,b=h.noise(1.1,5,.66,dist=.8),h.noise(3.2,3,.55);c=h.mix(a,(.004,.005,.006),(.024,.028,.030));w=h.rng(h.add(h.mul(worn(h),.9),h.mul(b,.2)),.58,.72);c=h.mix(w,c,(.150,.165,.165));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,.07,.30),Coat_Weight=.9,Coat_Roughness=.03,Normal=h.bump(b,.40,.030))
@material
def fur_sock(h):                                                        # not on a wall anywhere: every microphone in the place has to have one
    a,b=h.noise(2.0,5,.62),h.noise(34,4,.8,stretch=(.25,1,1));c=h.mix(h.rng(b,.3,.7),(.050,.052,.056),(.240,.245,.255));c=h.mix(h.mul(a,.4),c,(.120,.115,.110));g=grime(h);c=h.mix(h.mul(g,.9),c,(.014,.014,.015));h.set(Base_Color=c,Metallic=0.0,Roughness=.98,Normal=h.bump(b,1.0,.040))
@material
def vine_green(h):                                                      # JSVINE: watered twice a day by a man in a headset
    ln=h.noise(3,6,.7,stretch=(1.5,1.5,.3));a=h.noise(1.4,5,.6);c=h.mix(h.rng(ln,.3,.7),(.020,.060,.010),(.080,.200,.036));c=h.mix(h.mul(h.rng(a,.5,.7),.6),c,(.120,.080,.030));g=grime(h);c=h.mix(h.mul(g,.9),c,(.004,.010,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=.52,Normal=h.bump(ln,.4,.014))
