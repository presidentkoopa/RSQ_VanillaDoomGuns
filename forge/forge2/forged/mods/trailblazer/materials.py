# Trailblazer's own surfaces: a hard man's things. Black leather, chrome, pearl, whiskey, fire-coloured steel, and, underneath it all, a demon made of black glass with lava running in him.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def jacket(h):                                                          # the jacket and the gloves: black leather, soft, bright along its creases, grey where the elbows go
    a=h.noise(.9,5,.6,dist=.8);cr=h.noise(2.3,6,.66,stretch=(.7,1.6,1.6),dist=1.6);v=h.n('ShaderNodeTexVoronoi',i_Scale=17.0,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);k=h.rng(v.outputs[0],.0,.09);c=h.mix(h.rng(a,.3,.7),(.006,.006,.008),(.022,.021,.024));w=h.mul(worn(h),.85);c=h.mix(w,c,(.125,.100,.082));g=grime(h);c=h.mix(h.mul(g,.7),c,(.002,.002,.002))
    h.set(Base_Color=c,Roughness=h.add(h.rng(cr,.35,.65,.24,.42),h.mul(w,.18)),Coat_Weight=.35,Coat_Roughness=.18,Normal=h.bump(h.add(h.mul(cr,1.0),h.mul(k,.12)),.42,.03),Specular_IOR_Level=.65)
@material
def gambler_blue(h):                                                    # the old guns: near-black blued steel, straw, plum and blue from the fire still swimming in it, bare at the edges
    a,b=h.noise(.8,5,.6),h.noise(6,6,.68);q=h.noise(.75,6,.62,dist=2.6);r=h.noise(1.1,5,.6,dist=2.0);c=h.mix(h.rng(a,.3,.7),(.010,.013,.022),(.034,.042,.062));c=h.mix(h.mul(h.rng(q,.50,.62),.85),c,(.020,.050,.170));c=h.mix(h.mul(h.rng(q,.60,.68),.80),c,(.110,.030,.120));c=h.mix(h.mul(h.mul(h.rng(q,.66,.73),h.rng(r,.42,.60)),.75),c,(.300,.165,.070));w=h.mul(worn(h),.9);c=h.mix(w,c,(.40,.40,.42));g=grime(h);c=h.mix(h.mul(g,.8),c,(.005,.004,.003))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(b,.3,.7,.18,.30),h.mul(g,.3)),Normal=h.bump(b,.05,.004))
@material
def big_chrome(h):                                                      # chrome out of a pocket: a grey horizon across it, finger marks, softened by handling so that it is still silver in a dark room
    q=h.n('ShaderNodeSeparateXYZ');h.L(h.n('ShaderNodeNewGeometry').outputs['Normal'],q.inputs[0]);a=h.noise(1.3,5,.6,dist=.6);t=h.add(q.outputs[2],h.mul(h.math('SUBTRACT',a,.5),.30));k=h.mul(h.rng(t,-.20,-.04),h.rng(t,.22,.06));c=h.mix(k,(.88,.89,.92),(.60,.615,.65));g=h.most(h.mul(grime(h),.9),h.rng(h.bend,-.08,-.35));c=h.mix(g,c,(.010,.009,.009));f=h.rng(h.noise(3.2,6,.7),.55,.75)
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(.15,h.add(h.mul(f,.12),h.mul(g,.3))),Normal=h.bump(a,.03,.01))
@material
def dealer_pearl(h):                                                    # grips off a gambler's pistol: mother of pearl, pink and green under the milk
    a=h.noise(1.2,5,.58,dist=2.4);b=h.noise(.8,4,.5,dist=1.6);c=h.mix(h.rng(a,.32,.68),(.52,.48,.44),(.86,.84,.78));c=h.mix(h.mul(h.rng(b,.52,.68),.42),c,(.86,.50,.58));c=h.mix(h.mul(h.rng(b,.46,.32),.42),c,(.40,.72,.66));g=grime(h);c=h.mix(h.mul(g,.85),c,(.10,.055,.025));h.set(Base_Color=c,Roughness=.14,Metallic=.12,Coat_Weight=1.0,Coat_Roughness=.03,Normal=h.bump(a,.06,.01));h.bs.inputs['Subsurface Weight'].default_value=.15
@material
def bourbon_wood(h):                                                    # stocks: red-brown, figured, a finger of varnish over it, a ring where a glass stood
    g_=h.noise(1.0,7,.62,stretch=(.13,1.5,1.5),dist=1.8);ln=h.noise(7,5,.62,stretch=(.05,1.4,1.4));c=h.mix(h.rng(g_,.32,.68),(.058,.013,.004),(.330,.098,.024));c=h.mix(h.mul(h.rng(ln,.54,.70),.7),c,(.020,.005,.002));w=h.mul(worn(h),.6);c=h.mix(w,c,(.54,.27,.10));g=grime(h);c=h.mix(h.mul(g,.85),c,(.010,.003,.001));h.set(Base_Color=c,Roughness=h.rng(ln,.35,.7,.22,.38),Coat_Weight=.85,Coat_Roughness=.05,Normal=h.bump(ln,.10,.008))
@material
def issue_olive(h):                                                     # the pistol's slide, the grenade drum: baked olive paint, black polymer showing at the corners
    a,b=h.noise(.8,5,.6),h.noise(34,3,.6);c=h.mix(h.rng(a,.3,.7),(.040,.046,.022),(.092,.100,.052));k=h.mul(worn(h),1.0);c=h.mix(k,c,(.20,.20,.18));g=grime(h);c=h.mix(h.mul(g,.8),c,(.008,.008,.004));h.set(Base_Color=c,Metallic=h.mul(k,.75),Roughness=h.mix_(k,.52,.34),Normal=h.bump(b,.24,.004))
@material
def pipe_iron(h):                                                       # home-made bombs: hammered black iron, scale, weld blue, file marks at the points
    a,b=h.noise(1.3,7,.66,dist=.6),h.noise(6,6,.72);c=h.mix(h.rng(a,.3,.7),(.022,.021,.022),(.085,.080,.078));c=h.mix(h.mul(h.rng(a,.60,.76),.6),c,(.060,.050,.110));c=h.mix(h.mul(h.rng(b,.56,.72),.5),c,(.130,.058,.024));w=worn(h);c=h.mix(w,c,(.56,.56,.57));g=grime(h);c=h.mix(h.mul(g,.8),c,(.006,.004,.003));h.set(Base_Color=c,Metallic=.92,Roughness=h.mix_(w,h.rng(b,.3,.7,.46,.70),.26),Normal=h.bump(b,.55,.020))
@material
def sal_obsidian(h):                                                    # the demon under the floor: black glass, cut and polished, lava still moving in the cuts
    v=h.n('ShaderNodeTexVoronoi',i_Scale=.62,feature='DISTANCE_TO_EDGE');n=h.n('ShaderNodeVectorMath',operation='ADD');h.L(h.co,n.inputs[0]);w_=h.noise(1.6,4,.6);cb=h.n('ShaderNodeCombineXYZ');[h.L(h.mul(h.math('SUBTRACT',w_,.5),.7),cb.inputs[i]) for i in range(3)];h.L(cb.outputs[0],n.inputs[1]);h.L(n.outputs[0],v.inputs[0]);e=v.outputs[0]
    k=h.most(h.rng(e,.016,.005),h.mul(h.rng(h.bend,-.30,-.62),.8));glow_=h.rng(e,.07,.0);c=h.mix(h.rng(h.noise(1.1,5,.6),.3,.7),(.006,.006,.009),(.034,.031,.042));c=h.mix(k,c,(1.0,.24,.015));h.set(Base_Color=c,Roughness=h.mix_(k,.07,.6),Coat_Weight=h.inv(k),Coat_Roughness=.02,Emission_Color=h.mix(k,(.60,.014,.001),(1.0,.20,.010)),Emission_Strength=h.add(h.mul(k,1.2),h.mul(h.mul(glow_,glow_),.30)),Normal=h.bump(h.inv(k),.9,.03))
@material
def smoke_paper(h):                                                     # cigarette paper, and the ash it turns into
    a,b=h.noise(1.6,5,.6),h.noise(9,5,.7,stretch=(1.4,1.4,.35));c=h.mix(h.rng(a,.3,.7),(.62,.60,.56),(.86,.85,.81));c=h.mix(h.mul(h.rng(b,.58,.72),.25),c,(.50,.44,.34));g=grime(h);c=h.mix(h.mul(g,.7),c,(.17,.12,.07));h.set(Base_Color=c,Roughness=.78,Normal=h.bump(b,.12,.006));h.bs.inputs['Subsurface Weight'].default_value=.1
@material
def grey_ash(h):
    b=h.noise(4.5,6,.74,dist=.8);c=h.mix(h.rng(b,.3,.7),(.060,.060,.062),(.46,.45,.44));h.set(Base_Color=c,Roughness=.95,Normal=h.bump(b,.9,.03),Emission_Color=(1.0,.18,.02),Emission_Strength=h.mul(h.rng(b,.40,.30),.7))
@material
def filter_cork(h):
    b=h.noise(5,5,.7);c=h.mix(h.rng(b,.35,.65),(.50,.23,.055),(.76,.44,.150));c=h.mix(h.mul(h.rng(h.noise(3.4,4,.6),.60,.66),.7),c,(.86,.62,.30));h.set(Base_Color=c,Roughness=.66,Normal=h.bump(b,.15,.006))
@material
def fired_brass(h):                                                     # shells: orange-brown brass, smoke-stained at the mouth, stamped at the back
    a,b=h.noise(1.1,5,.6,dist=.8),h.noise(6,5,.66);c=h.mix(h.rng(a,.3,.7),(.42,.215,.052),(.80,.50,.155));c=h.mix(h.mul(h.rng(a,.58,.74),.6),c,(.20,.110,.115));c=h.mix(h.mul(h.rng(b,.60,.74),.4),c,(.12,.055,.018));w=h.mul(worn(h),.8);c=h.mix(w,c,(1.0,.80,.42));g=grime(h);c=h.mix(h.mul(g,.85),c,(.026,.011,.004));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(b,.3,.7,.17,.31),h.mul(g,.35)))
def hull(name,dark,light):
    """A paper or plastic shell case: ribbed, waxy, scuffed pale."""
    h=M(name);a,b=h.noise(.9,5,.6),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),dark,light);w=h.mul(worn(h),.7);c=h.mix(w,c,tuple(min(1,x*.7+.22) for x in light));g=grime(h);c=h.mix(h.mul(g,.8),c,tuple(x*.12 for x in dark));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.30,.46),Coat_Weight=.3,Coat_Roughness=.15,Normal=h.bump(b,.08,.006));return h.m
LIB.update(red_hull=lambda:hull('red_hull',(.20,.004,.004),(.52,.016,.010)),junk_yellow=lambda:hull('junk_yellow',(.42,.30,.012),(.82,.62,.045)))
def glows(name,deep,lit,heart,power,rough=.04,stretch=None):
    """Drink, coils, coals and the round things that give you powers."""
    h=M(name);a=h.noise(1.2,5,.6,stretch=stretch,dist=1.8);f=h.n('ShaderNodeLayerWeight');f.inputs[0].default_value=.4;e=h.rng(f.outputs['Facing'],.15,.85);c=h.mix(h.rng(a,.3,.7),deep,lit);c=h.mix(h.mul(h.inv(e),h.rng(a,.45,.75)),c,heart);h.set(Base_Color=c,Roughness=rough,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=power,Normal=h.bump(a,.04,.01));return h.m
LIB.update(whiskey=lambda:glows('whiskey',(.16,.035,.002),(.62,.200,.012),(.98,.46,.04),.14))
LIB.update(rail_blue=lambda:glows('rail_blue',(.004,.030,.30),(.020,.17,.90),(.45,.75,1.0),.45,.10,(1.4,1.4,.3)))
LIB.update(goggle_green=lambda:glows('goggle_green',(.050,.20,.004),(.20,.70,.010),(.60,1.0,.12),.45))
LIB.update(cherry_red=lambda:glows('cherry_red',(.55,.020,.002),(1.0,.070,.004),(1.0,.42,.04),.85,.7))
LIB.update(power_orb=lambda:glows('power_orb',(.13,.030,.001),(.62,.27,.012),(1.0,.72,.14),.16))
LIB.update(lamp_white=lambda:glows('lamp_white',(.80,.74,.60),(1.0,.96,.86),(1.0,1.0,1.0),1.4,.15))
@material
def bottle_glass(h):                                                    # thick brown-green glass, a bubble here and there
    a=h.noise(1.4,4,.5);c=h.mix(h.rng(a,.3,.7),(.16,.085,.020),(.34,.20,.060));w=h.rng(h.bend,.10,.35);c=h.mix(h.mul(w,.6),c,(.80,.66,.36));h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.0,Normal=h.bump(a,.05,.01));h.bs.inputs['Transmission Weight'].default_value=.45
