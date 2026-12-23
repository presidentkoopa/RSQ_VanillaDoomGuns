# MetaDoom's own surfaces. It is a museum: every Doom there ever was, on one shelf, so nothing matches. Sinew, demon stone, riveted alien plate, marines' olive, hard chrome, a child's orange plastic, church gold.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def sinew(h):                                                           # the gun with a ribcage: wet muscle laid in cords, plum in its folds, raw red on the backs, pale where it is pulled over bone
    a,cord,b=h.noise(.8,6,.62,dist=1.6),h.noise(3.4,6,.62,stretch=(.16,1.3,1.6),dist=1.1),h.noise(8,5,.65);c=h.mix(h.rng(a,.32,.68),(.050,.010,.022),(.215,.026,.026));c=h.mix(h.mul(h.rng(cord,.52,.68),.75),c,(.40,.085,.070));c=h.mix(h.mul(h.rng(cord,.42,.30),.8),c,(.026,.006,.016))
    w=h.mul(h.rng(h.bend,.06,.40),h.rng(a,.35,.60,.3,1.0));c=h.mix(h.mul(w,.8),c,(.60,.33,.255));g=grime(h);c=h.mix(h.mul(g,.9),c,(.012,.003,.008));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.16,.42),Coat_Weight=.55,Coat_Roughness=.12,Normal=h.bump(h.add(cord,h.mul(b,.25)),.55,.035));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def withered(h):                                                        # the heart they keep time in: dried out, tan and grey, black in every hole, a shine where it is still not dead
    a,b,v=h.noise(1.1,7,.66,dist=.8),h.noise(5,6,.7),h.noise(1.8,6,.62,dist=2.0);c=h.mix(h.rng(a,.30,.66),(.125,.060,.034),(.36,.225,.140));c=h.mix(h.mul(h.rng(b,.55,.72),.55),c,(.55,.45,.36));vein=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',v,.5)),.022,.0);c=h.mix(h.mul(vein,.75),c,(.150,.016,.014))
    g=grime(h);c=h.mix(h.mul(g,.95),c,(.010,.006,.005));w=h.mul(worn(h),.7);c=h.mix(w,c,(.66,.55,.44));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.30,.62),Normal=h.bump(h.add(b,h.mul(vein,.5)),.45,.022));h.bs.inputs['Subsurface Weight'].default_value=.07
@material
def idol_stone(h):                                                      # something with horns was cut out of this: grey-green, lichen on its top, soot under its brows
    a,b=h.noise(.9,7,.64,dist=.7),h.noise(7,7,.72);c=h.mix(h.rng(a,.3,.7),(.052,.060,.040),(.185,.200,.140));li=h.mul(h.rng(h.noise(1.5,7,.7),.52,.62),h.rng(b,.42,.60));c=h.mix(h.mul(li,.7),c,(.235,.265,.120));c=h.mix(h.mul(h.rng(b,.58,.74),.5),c,(.020,.022,.017));w=h.mul(worn(h),.75);c=h.mix(w,c,(.40,.41,.33));g=grime(h);c=h.mix(h.mul(g,.92),c,(.010,.011,.008))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.60,.82),Normal=h.bump(b,.55,.020))
@material
def soul_plate(h):                                                      # the plates of the cube: brown metal nobody can name, rubbed to copper by dead hands, tool marks all one way
    a,ln=h.noise(.9,6,.62,dist=.5),h.noise(7,5,.66,stretch=(1.4,1.4,.10));c=h.mix(h.rng(a,.3,.7),(.048,.022,.009),(.150,.076,.030));c=h.mix(h.mul(h.rng(ln,.52,.70),.55),c,(.020,.010,.005));w=h.mul(h.rng(h.bend,.03,.32),h.rng(a,.30,.60,.45,1.0));c=h.mix(w,c,(.72,.36,.155));g=grime(h);c=h.mix(h.mul(g,.92),c,(.007,.004,.002))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.7)),Roughness=h.mix_(w,h.rng(ln,.3,.7,.42,.62),.27),Normal=h.bump(ln,.25,.010))
@material
def base_olive(h):                                                      # what the base issues: yellow-olive paint, sandblasted by a planet, grey metal under it and red dust in it
    a,b,p=h.noise(.6,5,.6),h.noise(5.5,7,.70),h.noise(26,3,.6);c=h.mix(h.rng(a,.32,.68),(.082,.078,.020),(.175,.160,.042));c=h.mix(h.mul(h.rng(b,.50,.74),.5),c,(.052,.050,.018));k=h.rng(h.add(h.mul(worn(h),.85),h.mul(h.rng(b,.50,.80),.36)),.52,.57);c=h.mix(k,c,(.235,.240,.235));g=grime(h);c=h.mix(h.mul(g,.85),c,(.085,.026,.012))
    h.set(Base_Color=c,Metallic=h.mul(k,.9),Roughness=h.mix_(k,h.rng(a,.3,.7,.50,.64),.34),Normal=h.bump(h.math('SUBTRACT',h.mul(p,.4),k),.45,.010))
@material
def rail_chrome(h):                                                     # the gauss gun: chrome so hard it is only black and white
    a,sw=h.noise(.8,4,.5),h.noise(.5,3,.5,dist=1.8);c=h.mix(h.rng(sw,.44,.50),(.070,.074,.084),(.82,.83,.86));c=h.mix(h.rng(sw,.60,.66),c,(.34,.36,.41));g=h.most(grime(h),h.rng(h.bend,-.06,-.30));c=h.mix(h.mul(g,.95),c,(.004,.004,.006));w=h.mul(worn(h),.9);c=h.mix(w,c,(.98,.98,1.0))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(a,.3,.7,.10,.20),h.mul(g,.4)),Normal=h.bump(a,.04,.02))
@material
def toy_plastic(h):                                                     # a squirt gun: orange plastic a light would shine through, cloudy with small scratches
    a,b=h.noise(.8,4,.5),h.noise(2.6,4,.6,stretch=(.3,2,2));c=h.mix(h.rng(a,.3,.7),(.86,.30,.010),(1.0,.52,.030));c=h.mix(h.mul(h.rng(b,.55,.70),.25),c,(1.0,.80,.42));g=grime(h);c=h.mix(h.mul(g,.6),c,(.42,.085,.004));c=h.mix(h.mul(worn(h),.5),c,(1.0,.86,.52))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.14,.30),Coat_Weight=.5,Coat_Roughness=.06,Emission_Color=c,Emission_Strength=.10);h.bs.inputs['Subsurface Weight'].default_value=.45;h.bs.inputs['Subsurface Radius'].default_value=(.8,.35,.06);h.bs.inputs['Subsurface Scale'].default_value=.35
@material
def altar_gold(h):                                                      # its candlesticks: gold cast thick, orange in its lap, brown in every twist
    a,b=h.noise(1.2,6,.6),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),(.62,.28,.050),(.90,.50,.110));g=h.most(grime(h),h.mul(h.rng(h.bend,-.05,-.35),.9));c=h.mix(h.mul(g,.95),c,(.050,.016,.005));w=h.mul(worn(h),.8);c=h.mix(w,c,(1.0,.84,.46));c=h.mix(h.mul(h.rng(b,.60,.74),.4),c,(.24,.085,.018))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(b,.3,.7,.22,.38),h.mul(g,.35)),Normal=h.bump(b,.22,.012))
@material
def mars_steel(h):                                                      # everything the base makes that is not painted: blue-black with green in it, oil on it
    a,b=h.noise(1.0,6,.6),h.noise(9,6,.7);c=h.mix(h.rng(a,.3,.7),(.018,.030,.034),(.062,.090,.096));c=h.mix(h.mul(h.rng(b,.56,.74),.4),c,(.105,.120,.115));w=h.mul(worn(h),.95);c=h.mix(w,c,(.46,.49,.50));g=grime(h);c=h.mix(h.mul(g,.85),c,(.006,.007,.008));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(a,.3,.7,.28,.46),.20),Normal=h.bump(b,.14,.008))
def orb(name,deep,mid,arc,power,vein=.0028):                             # one of its spheres: deep colour, darker at its rim, and a few hairs of lightning in it that never go out
    h=M(name);v=h.noise(.55,1,.4,dist=.9);w_=h.noise(1.0,2,.5,dist=.8);l=h.most(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',v,.5)),vein*1.6,vein*.4),h.mul(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',w_,.52)),vein*1.3,vein*.3),.55));near=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',v,.5)),.045,.0)
    f=h.n('ShaderNodeLayerWeight',i_Blend=.45);c=h.mix(h.rng(f.outputs['Facing'],.05,.80),mid,deep);c=h.mix(h.mul(near,.30),c,tuple(min(1,x*1.35+.02) for x in mid));c=h.mix(l,c,arc);h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mix_(l,h.mul(h.add(.12,h.mul(near,.35)),power),power*1.3));return h.m
def ember(name,hot,cool,power):                                         # a thing alight right through: wire, wick. No pattern in it
    h=M(name);f=h.n('ShaderNodeLayerWeight',i_Blend=.5);c=h.mix(h.rng(f.outputs['Facing'],.15,.9),hot,cool);h.set(Base_Color=c,Roughness=.25,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(wire_green=lambda:ember('wire_green',(.22,.95,.10),(.02,.34,.02),.75),wick_gold=lambda:ember('wick_gold',(1.0,.76,.28),(1.0,.26,.02),1.5))
LIB.update(argent=lambda:orb('argent',(.22,.0,.0),(.75,.010,.008),(1.0,.62,.55),.8),holy_water=lambda:orb('holy_water',(.010,.10,.17),(.10,.42,.55),(.80,.97,1.0),.5),night_green=lambda:orb('night_green',(.006,.16,.008),(.05,.75,.04),(.70,1.0,.55),.9),plasma_blue=lambda:orb('plasma_blue',(.004,.02,.30),(.02,.16,.90),(.70,.90,1.0),.9))
LIB.update(soul_light=lambda:orb('soul_light',(.60,.16,.004),(1.0,.52,.030),(1.0,.95,.70),1.6))
@material
def red_cylinder(h):                                                    # the red the law says: gloss, chipped where the hook on the wall held it, rust starting there
    a,b=h.noise(.7,4,.5),h.noise(5,7,.72);c=h.mix(h.rng(a,.3,.7),(.34,.006,.006),(.58,.018,.012));k=h.rng(h.add(h.mul(worn(h),.75),h.mul(h.rng(b,.50,.80),.44)),.60,.63);r_=h.rng(h.add(h.mul(worn(h),.75),h.mul(h.rng(b,.50,.80),.44)),.55,.61);c=h.mix(r_,c,(.115,.030,.012));c=h.mix(k,c,(.36,.35,.34));g=grime(h);c=h.mix(h.mul(g,.8),c,(.055,.004,.003))
    h.set(Base_Color=c,Metallic=h.mul(k,.9),Roughness=h.mix_(r_,.16,.55),Coat_Weight=h.mul(h.inv(r_),.8),Coat_Roughness=.05,Normal=h.bump(h.inv(k),.5,.010))
@material
def old_label(h):                                                       # printed paper and yellowed plastic: cream, foxed, lines of something nobody read in time
    a,b=h.noise(1.1,6,.65),h.noise(7,6,.7);z=h.xyz();ln=h.mul(h.rng(h.math('FRACT',h.mul(z[2],4.2)),.55,.60),h.rng(h.noise(3.5,2,.5,stretch=(1,1,.05)),.46,.50));c=h.mix(h.rng(a,.3,.7),(.62,.55,.40),(.80,.76,.64));c=h.mix(h.mul(h.rng(b,.58,.74),.5),c,(.36,.22,.10));c=h.mix(h.mul(ln,.72),c,(.05,.045,.05));g=grime(h);c=h.mix(h.mul(g,.8),c,(.12,.07,.035));h.set(Base_Color=c,Roughness=.52,Normal=h.bump(b,.12,.008))
@material
def fur(h):                                                             # rabbit: grey-brown at the root, nearly white at the tip
    a,b=h.noise(1.6,5,.6),h.noise(17,4,.7,stretch=(1.6,1.6,.16));c=h.mix(h.rng(b,.32,.66),(.150,.105,.070),(.70,.62,.52));c=h.mix(h.mul(h.rng(a,.45,.65),.5),c,(.82,.77,.70));w=h.rng(h.bend,.05,.45);c=h.mix(h.mul(w,.5),c,(.90,.86,.80));g=grime(h);c=h.mix(h.mul(g,.85),c,(.055,.034,.022));h.set(Base_Color=c,Roughness=.88,Normal=h.bump(b,.7,.025),Sheen_Weight=.7,Sheen_Roughness=.4)
@material
def black_wax(h):a=h.noise(3,5,.6);h.set(Base_Color=h.mix(h.rng(a,.3,.7),(.010,.008,.010),(.036,.030,.032)),Roughness=.30,Coat_Weight=.4,Coat_Roughness=.15,Normal=h.bump(a,.15,.02))
