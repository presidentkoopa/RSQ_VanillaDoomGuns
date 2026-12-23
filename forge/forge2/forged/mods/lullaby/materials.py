# Lullaby's own surfaces. One dream, three colours: stone from white to black, one teal, and the brown of the only room with books in it. Nothing shines unless it is teal.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def dream_stone(name,dark,mid,lite,rough=.34,coat=.25,course=.0):        # FLOOR72A/C/D/G, MARBCYX2, ZKMARBG4: one marble in four tempers: soft lumps, fine dark cracks, cut in courses
    h=M(name);a,b=h.noise(1.5,5,.60,dist=.4),h.noise(4.5,7,.72);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.9,6,.66,dist=.7),.5)),.0,.030);c=h.mix(h.rng(a,.34,.64),dark,mid);c=h.mix(h.mul(h.rng(b,.50,.72),.55),c,lite);c=h.mix(h.mul(h.inv(v),.75),c,tuple(x*.30 for x in dark))
    k=0.0
    if course:z=h.xyz()[2];k=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(z,course)),.5)),.47,.492);c=h.mix(k,c,tuple(x*.20 for x in dark))
    w=h.mul(worn(h),.7);c=h.mix(w,c,tuple(min(1,x*1.35+.03) for x in lite));g=grime(h);c=h.mix(h.mul(g,.9),c,tuple(x*.15 for x in dark));t=h.math('SUBTRACT',h.mul(b,.35),h.add(h.inv(v),h.mul(k,1.5)) if course else h.inv(v));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,rough-.08,rough+.14),Coat_Weight=coat,Coat_Roughness=.12,Normal=h.bump(t,.30,.014));return h.m
LIB.update(teal_marble=lambda:dream_stone('teal_marble',(.004,.050,.072),(.008,.135,.185),(.022,.300,.380)),teal_course=lambda:dream_stone('teal_course',(.003,.036,.052),(.006,.090,.125),(.016,.200,.260),course=.72),ash_marble=lambda:dream_stone('ash_marble',(.060,.060,.062),(.150,.150,.152),(.285,.285,.288)),pale_marble=lambda:dream_stone('pale_marble',(.300,.300,.305),(.520,.520,.525),(.780,.780,.780)),night_marble=lambda:dream_stone('night_marble',(.005,.005,.006),(.013,.013,.015),(.036,.036,.040),rough=.26))
def chess(name,a0,a1,b0,b1,f):                                         # DEM2_6CY, DEM6_6, BWPATT: the floors: square and square about, each stone its own
    h=M(name);q=h.xyz();s=[h.math('SINE',h.add(h.mul(q[k],f),(.35,1.1,.35)[k])) for k in(0,1,2)];p=h.math('GREATER_THAN',h.mul(h.mul(s[0],s[1]),s[2]),0.0);n=h.noise(2.2,6,.66,dist=.4);A=h.mix(h.rng(n,.3,.7),a0,a1);B=h.mix(h.rng(n,.3,.7),b0,b1);c=h.mix(p,A,B)
    e=h.math('MINIMUM',h.math('ABSOLUTE',s[0]),h.math('ABSOLUTE',s[2]));j=h.rng(e,.055,.02);c=h.mix(h.mul(j,.85),c,(.004,.005,.006));w=h.mul(worn(h),.6);c=h.mix(w,c,b1);g=grime(h);c=h.mix(h.mul(g,.9),c,(.003,.004,.005));h.set(Base_Color=c,Metallic=0.0,Roughness=.24,Coat_Weight=.35,Coat_Roughness=.08,Normal=h.bump(h.math('SUBTRACT',h.mul(n,.2),j),.25,.012));return h.m
LIB.update(teal_chess=lambda:chess('teal_chess',(.003,.045,.062),(.007,.100,.135),(.010,.190,.250),(.030,.360,.440),4.4),white_chess=lambda:chess('white_chess',(.010,.010,.011),(.040,.040,.042),(.42,.42,.42),(.74,.74,.74),4.4))
@material
def crack_glow(h):                                                      # CRACKCSH, ZKCRACKC: black ground coming apart, and the dream showing through
    n=h.noise(2.2,3,.5);vm=h.n('ShaderNodeVectorMath',operation='ADD');h.L(h.co,vm.inputs[0]);cb=h.n('ShaderNodeCombineXYZ')
    for i in(0,1,2):h.L(h.mul(n,.35),cb.inputs[i])
    h.L(cb.outputs[0],vm.inputs[1]);v=h.n('ShaderNodeTexVoronoi',i_Scale=1.9,feature='DISTANCE_TO_EDGE');h.L(vm.outputs[0],v.inputs[0]);d=v.outputs[0];a=h.rng(d,.050,.016);b=h.rng(d,.17,.02);k=h.noise(6,6,.7);c=h.mix(h.rng(k,.3,.7),(.004,.005,.006),(.020,.024,.027));c=h.mix(h.mul(b,.5),c,(.004,.080,.110));c=h.mix(a,c,(.010,.38,.48))
    h.set(Base_Color=c,Metallic=0.0,Roughness=.62,Emission_Color=h.mix(a,(.002,.09,.13),(.030,.62,.82)),Emission_Strength=h.mul(h.add(h.mul(b,.25),h.mul(a,.75)),.62),Normal=h.bump(h.math('SUBTRACT',h.mul(k,.3),a),.6,.030))
@material
def dream_scale(h):                                                     # FSCALE5, SCALE_CB: scales, wet, one row over the next, going away into the dark
    v=h.n('ShaderNodeTexVoronoi',i_Scale=4.2,feature='F1');mp=h.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,1.7);h.L(h.co,mp.inputs[0]);h.L(mp.outputs[0],v.inputs[0]);d=v.outputs[0];a=h.noise(.8,5,.6);c=h.mix(h.rng(d,.10,.62),(.022,.330,.420),(.003,.030,.042));c=h.mix(h.mul(h.rng(a,.45,.70),.75),c,(.002,.010,.014));w=h.mul(worn(h),.5);c=h.mix(w,c,(.08,.55,.66))
    h.set(Base_Color=c,Metallic=.25,Roughness=.22,Coat_Weight=.5,Coat_Roughness=.10,Normal=h.bump(h.inv(d),.65,.030))
def dreamlit(name,deep,hot,power,rough=.12):                                # PSTAR, LITAA, TEALW: the one light there is: soft at its edge, never white
    h=M(name);n=h.n('ShaderNodeLayerWeight');n.inputs[0].default_value=.45;r=h.rng(n.outputs[1],.0,.85);a=h.noise(1.1,3,.5,dist=1.0);k=h.add(h.mul(h.inv(r),.60),h.mul(h.rng(a,.36,.64),.40));c=h.mix(k,deep,hot);h.set(Base_Color=tuple(x*.4 for x in deep),Roughness=rough,Coat_Weight=.6,Coat_Roughness=.05,Emission_Color=c,Emission_Strength=h.mul(h.rng(k,0,1,.45,1.0),power));return h.m
LIB.update(star_light=lambda:dreamlit('star_light',(.004,.20,.30),(.030,.70,.90),.62),candle_teal=lambda:dreamlit('candle_teal',(.003,.13,.22),(.060,.78,.90),.55),deep_water=lambda:dreamlit('deep_water',(.002,.040,.060),(.010,.23,.30),.42,.05))
@material
def bubble_film(h):                                                     # BUBBA0: a bubble: nothing in the middle, light all round the rim
    n=h.n('ShaderNodeLayerWeight');n.inputs[0].default_value=.55;r=n.outputs[1];e=h.math('POWER',r,3.0);c=h.mix(e,(.002,.016,.022),(.020,.60,.72));h.set(Base_Color=(.002,.016,.020),Roughness=.04,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mul(h.add(e,.10),.60))
@material
def library_oak(h):                                                     # OBOOKA01, A07: the cases: oak, waxed for ever, gone dark round the carving
    ln=h.noise(3.0,7,.68,stretch=(1.4,1.4,.12),dist=.5);a=h.noise(.8,5,.6);c=h.mix(h.rng(ln,.3,.7),(.070,.030,.010),(.260,.130,.048));c=h.mix(h.mul(h.rng(a,.5,.7),.4),c,(.050,.022,.008));w=h.mul(worn(h),.8);c=h.mix(w,c,(.46,.26,.11));g=grime(h);c=h.mix(h.mul(g,.95),c,(.008,.003,.001));h.set(Base_Color=c,Metallic=0.0,Roughness=.38,Coat_Weight=.30,Coat_Roughness=.20,Normal=h.bump(ln,.25,.012))
def binding(name,a0,a1):                                                # the books themselves: cloth and calf, faded on the spine
    h=M(name);a,b=h.noise(.9,5,.6),h.noise(9,7,.75);c=h.mix(h.rng(a,.3,.7),a0,a1);c=h.mix(h.mul(h.rng(b,.52,.70),.4),c,tuple(x*.4 for x in a0));w=h.mul(worn(h),.8);c=h.mix(w,c,tuple(min(1,x*1.7+.05) for x in a1));g=grime(h);c=h.mix(h.mul(g,.9),c,tuple(x*.12 for x in a0));h.set(Base_Color=c,Metallic=0.0,Roughness=.60,Normal=h.bump(b,.40,.014));return h.m
LIB.update(calf_red=lambda:binding('calf_red',(.120,.020,.010),(.270,.055,.026)),calf_green=lambda:binding('calf_green',(.016,.045,.022),(.045,.110,.050)),calf_tan=lambda:binding('calf_tan',(.160,.085,.035),(.340,.200,.090)))
@material
def quiet_page(h):                                                      # BBUCH01: grey pages. Whatever was on them went when you woke
    a,b=h.noise(.8,5,.6),h.noise(26,3,.7,stretch=(.3,1,2));c=h.mix(h.rng(a,.3,.7),(.300,.300,.295),(.480,.480,.470));g=grime(h);c=h.mix(h.mul(g,.8),c,(.060,.058,.055));h.set(Base_Color=c,Metallic=0.0,Roughness=.90,Normal=h.bump(b,.22,.008))
@material
def stud_iron(h):                                                       # SUPAXX_F, SUPPA32B, MIDGOTH4: black iron with a breath of brown-green on it
    a,b=h.noise(1.0,6,.62),h.noise(6,6,.72);r=h.rng(b,.55,.72);c=h.mix(h.rng(a,.3,.7),(.012,.012,.013),(.040,.040,.043));c=h.mix(h.mul(r,.60),c,(.045,.035,.014));w=worn(h);c=h.mix(w,c,(.26,.26,.28));g=grime(h);c=h.mix(h.mul(g,.9),c,(.003,.003,.003));h.set(Base_Color=c,Metallic=.9,Roughness=h.mix_(w,h.rng(b,.3,.7,.36,.62),.24),Normal=h.bump(b,.30,.014))
@material
def rabbit_plush(h):                                                    # BUNYA1: grey plush, loved bald in places
    a,b=h.noise(1.0,5,.6),h.noise(38,4,.8);c=h.mix(h.rng(a,.3,.7),(.085,.085,.088),(.180,.180,.186));c=h.mix(h.mul(h.rng(b,.3,.7),.45),c,(.270,.270,.278));w=h.mul(worn(h),.45);c=h.mix(w,c,(.36,.35,.34));g=grime(h);c=h.mix(h.mul(g,.85),c,(.022,.022,.024));h.set(Base_Color=c,Metallic=0.0,Roughness=.98,Sheen_Weight=.6,Normal=h.bump(b,.85,.030))
@material
def night_leaf(h):                                                      # BSHTRA0, FORGRS3: the tree and the grass, the only green anywhere
    a,b=h.noise(1.6,6,.7),h.noise(13,5,.8);c=h.mix(h.rng(a,.3,.7),(.005,.026,.006),(.026,.105,.018));c=h.mix(h.mul(h.rng(b,.5,.7),.7),c,(.070,.210,.032));g=grime(h);c=h.mix(h.mul(g,.9),c,(.002,.007,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=.72,Normal=h.bump(b,1.0,.060))
