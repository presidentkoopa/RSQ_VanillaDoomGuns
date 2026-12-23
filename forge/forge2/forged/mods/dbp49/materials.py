# DBP 49, Maosoleum Nefarium: its own surfaces. One very large grave, by night: grey marble, green marble where the rain gets in, black iron, and fire that is the wrong colour.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def grave_marble(name,lo,hi,vein,deep):                                 # DB_0000, DB_0119: cut, veined, rained on
    h=M(name);a=h.noise(1.2,7,.68);b=h.noise(5,7,.78);n=h.noise(1.1,5,.60,dist=1.1);k=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',n,.5)),.016,.0);r=h.noise(2.4,6,.7,stretch=(2.4,2.4,.16));c=h.mix(h.rng(a,.3,.7),lo,hi);c=h.mix(h.mul(k,.8),c,vein);c=h.mix(h.mul(h.rng(r,.54,.70),.5),c,deep);w=h.mul(worn(h),.7);c=h.mix(w,c,tuple(min(1,q*1.5+.04) for q in hi));g=grime(h);c=h.mix(h.mul(g,.98),c,tuple(q*.25 for q in deep));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(b,.62,.36),Normal=h.bump(h.math('SUBTRACT',h.add(h.mul(a,.6),h.mul(b,.4)),h.mul(k,.6)),.52,.026));return h.m
LIB.update(marble_ash=lambda:grave_marble('marble_ash',(.120,.122,.126),(.300,.305,.312),(.040,.040,.044),(.050,.050,.052)),marble_moss=lambda:grave_marble('marble_moss',(.100,.120,.060),(.250,.290,.165),(.036,.046,.018),(.036,.050,.016)),marble_night=lambda:grave_marble('marble_night',(.010,.011,.014),(.042,.044,.052),(.150,.155,.170),(.006,.006,.008)))
@material
def gate_iron(h):                                                       # DB_0095, DB_0188: black once, brown where it is touched
    a,b=h.noise(1.4,6,.68),h.noise(6,7,.80);c=h.mix(h.rng(a,.3,.7),(.018,.015,.012),(.058,.047,.036));c=h.mix(h.mul(h.rng(b,.54,.70),.65),c,(.105,.050,.020));w=h.mul(worn(h),.85);c=h.mix(w,c,(.280,.250,.215));g=grime(h);c=h.mix(h.mul(g,.96),c,(.004,.003,.002));h.set(Base_Color=c,Metallic=.74,Roughness=h.mix_(w,.64,.34),Normal=h.bump(b,.46,.018))
@material
def coffin_oak(h):                                                      # DB_0031: lined with lead, and the lead is bent outwards
    ln=h.noise(2.8,7,.74,stretch=(1.9,1.9,.13),dist=.5);a=h.noise(1.2,5,.62);c=h.mix(h.rng(ln,.3,.7),(.022,.013,.008),(.095,.056,.030));c=h.mix(h.mul(h.rng(a,.54,.70),.5),c,(.050,.052,.040));w=h.mul(worn(h),.8);c=h.mix(w,c,(.190,.120,.066));g=grime(h);c=h.mix(h.mul(g,.96),c,(.004,.002,.001));h.set(Base_Color=c,Metallic=0.0,Roughness=.58,Coat_Weight=.15,Normal=h.bump(ln,.55,.024))
@material
def old_lead(h):                                                        # between the panes, under the floor
    a,b=h.noise(1.1,5,.62),h.noise(4,6,.74);c=h.mix(h.rng(a,.3,.7),(.070,.074,.082),(.170,.178,.192));c=h.mix(h.mul(h.rng(b,.55,.70),.45),c,(.270,.275,.270));w=h.mul(worn(h),.7);c=h.mix(w,c,(.380,.395,.420));g=grime(h);c=h.mix(h.mul(g,.94),c,(.012,.012,.014));h.set(Base_Color=c,Metallic=.65,Roughness=.50,Normal=h.bump(b,.32,.018))
@material
def grave_silver(h):                                                    # what they were buried with
    a,b=h.noise(1.2,6,.66),h.noise(7,6,.76);c=h.mix(h.rng(a,.32,.68),(.110,.105,.105),(.360,.355,.350));c=h.mix(h.mul(h.rng(b,.52,.68),.6),c,(.040,.030,.034));w=h.mul(worn(h),.95);c=h.mix(w,c,(.800,.800,.790));g=grime(h);c=h.mix(h.mul(g,.97),c,(.006,.005,.006));h.set(Base_Color=c,Metallic=.95,Roughness=h.mix_(w,.40,.16),Normal=h.bump(b,.25,.010))
@material
def cold_wax(h):                                                        # DB_0257: nobody lit it. Nobody ever does
    n=h.n('ShaderNodeLayerWeight');n.inputs[0].default_value=.5;a=h.noise(1.6,5,.6);c=h.mix(h.rng(a,.3,.7),(.420,.410,.370),(.640,.630,.580));c=h.mix(h.mul(n.outputs[1],.4),c,(.250,.290,.360));g=grime(h);c=h.mix(h.mul(g,.8),c,(.120,.110,.095));h.set(Base_Color=c,Metallic=0.0,Roughness=.38,Subsurface_Weight=.25,Subsurface_Scale=.08,Coat_Weight=.3,Coat_Roughness=.15,Normal=h.bump(a,.14,.012))
@material
def grey_bone(h):                                                       # COL3's frieze, SKUL: rubbed by sleeves
    a,b=h.noise(1.3,6,.66),h.noise(8,6,.76);c=h.mix(h.rng(a,.3,.7),(.190,.185,.175),(.450,.440,.415));c=h.mix(h.mul(h.rng(b,.54,.70),.6),c,(.075,.068,.062));w=h.mul(worn(h),.5);c=h.mix(w,c,(.660,.650,.620));g=grime(h);c=h.mix(h.mul(g,.98),c,(.012,.011,.012));h.set(Base_Color=c,Metallic=0.0,Roughness=.56,Normal=h.bump(b,.42,.014))
@material
def web_dust(h):                                                        # DB_0260: spun, dusted, spun again
    b=h.noise(16,5,.78,stretch=(1,1,.3));a=h.noise(2,5,.6);c=h.mix(h.rng(b,.3,.7),(.170,.172,.180),(.500,.505,.520));c=h.mix(h.mul(a,.4),c,(.090,.088,.090));h.set(Base_Color=c,Metallic=0.0,Roughness=.95,Normal=h.bump(b,.8,.014))
@material
def dead_vine(h):                                                       # MIDVINE1: it climbed out
    ln=h.noise(3,6,.72,stretch=(1.6,1.6,.25));c=h.mix(h.rng(ln,.3,.7),(.030,.024,.017),(.135,.110,.080));w=h.mul(worn(h),.6);c=h.mix(w,c,(.260,.220,.165));g=grime(h);c=h.mix(h.mul(g,.95),c,(.005,.004,.003));h.set(Base_Color=c,Metallic=0.0,Roughness=.84,Normal=h.bump(ln,.65,.022))
@material
def night_grass(h):                                                     # GRASS4: green by day, one hopes
    a,b=h.noise(1.2,6,.7),h.noise(20,6,.82);c=h.mix(h.rng(b,.28,.72),(.006,.016,.005),(.050,.105,.030));c=h.mix(h.mul(h.rng(a,.5,.66),.6),c,(.110,.050,.022));g=grime(h);c=h.mix(h.mul(g,.95),c,(.002,.004,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=.92,Normal=h.bump(b,.95,.034))
@material
def cold_fire(h):                                                       # FIREWALL: blue. Put your hand in, it is quite all right, everybody does
    n=h.noise(1.5,6,.68,stretch=(1.6,1.6,.5),dist=1.3);v=h.n('ShaderNodeLayerWeight');v.inputs[0].default_value=.45;k=h.rng(h.add(h.mul(h.inv(v.outputs[1]),.50),h.mul(n,.62)),.40,.84);c=h.mix(k,(.004,.014,.20),(.14,.42,1.0));c=h.mix(h.rng(k,.80,1.0),c,(.62,.84,1.0));h.set(Base_Color=(.004,.010,.060),Roughness=.45,Emission_Color=c,Emission_Strength=h.rng(k,0,1,.22,.66),Normal=h.bump(n,.22,.020))
def moon_glass(name,deep,mid,power):                                    # DB_0218, 0225, 0232, 0239, 0246: rose windows, and the moon is always behind them
    h=M(name);v=h.n('ShaderNodeTexVoronoi',i_Scale=2.6);h.L(h.co,v.inputs[0]);s=h.n('ShaderNodeSeparateColor');h.L(v.outputs['Color'],s.inputs[0]);a=h.noise(1.2,4,.6);n=h.n('ShaderNodeLayerWeight');n.inputs[0].default_value=.40;k=h.add(h.mul(h.inv(n.outputs[1]),.55),h.mul(a,.45));c=h.mix(h.rng(k,.25,.75),deep,mid);h.set(Base_Color=tuple(q*.30 for q in mid),Roughness=.08,Coat_Weight=.9,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=h.mul(h.rng(s.outputs[0],0,1,.65,1.0),power),Normal=h.bump(h.noise(4,4,.65),.12,.012));return h.m
LIB.update(moon_blue=lambda:moon_glass('moon_blue',(.012,.050,.24),(.035,.22,.95),.46),moon_green=lambda:moon_glass('moon_green',(.050,.110,.012),(.26,.62,.030),.42),moon_ember=lambda:moon_glass('moon_ember',(.24,.050,.004),(1.0,.24,.012),.50),moon_rose=lambda:moon_glass('moon_rose',(.20,.060,.055),(.90,.16,.14),.44),moon_plain=lambda:moon_glass('moon_plain',(.150,.170,.210),(.50,.60,.78),.38))
