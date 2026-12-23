# Zhaork and Vultesh 64 has NO PICTURES: it is a jukebox, 67 songs and four noises of it changing between them. These surfaces are ours, made from what it is: an old set that has been left on.
# Read off its sounds and its song names (docs/mods/zhaork/KIT.md): valves, bakelite, shellac, punched brass, tape, static. The owner has not seen a picture of this place, because there is none. He decides.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def oxblood_bakelite(h):                                                # the cabinet: dark red-brown plastic, marbled in smoke, gone dull where it sat in the sun
    a,b=h.noise(.9,7,.62,dist=2.4),h.noise(4,6,.66,dist=.8);c=h.mix(h.rng(a,.36,.62),(.014,.003,.003),(.110,.018,.010));c=h.mix(h.mul(h.rng(a,.56,.66),.6),c,(.210,.060,.026));d=h.noise(12,4,.7);g=grime(h);c=h.mix(h.mul(g,.8),c,(.010,.006,.004));w=h.mul(worn(h),.55);c=h.mix(w,c,(.300,.120,.070))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,h.rng(d,.3,.7,.14,.30),.42),Coat_Weight=.5,Coat_Roughness=.10,Normal=h.bump(b,.06,.010))
@material
def dial_brass(h):                                                      # its hardware: brass handled every night for years, black in every line, a pink bloom on it
    a,b=h.noise(1.6,7,.62),h.noise(8,5,.7);ln=h.noise(38,2,.5,stretch=(.06,1,1));c=h.mix(h.rng(a,.3,.7),(.210,.105,.028),(.420,.240,.075));c=h.mix(h.mul(h.rng(b,.55,.70),.5),c,(.120,.046,.022));g=grime(h);c=h.mix(h.mul(g,.95),c,(.010,.005,.003));w=h.mul(worn(h),.95);c=h.mix(w,c,(.86,.62,.30))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.6)),Roughness=h.mix_(w,h.add(h.rng(b,.3,.7,.28,.44),h.mul(ln,.06)),.16),Normal=h.bump(h.add(ln,b),.07,.006))
@material
def grille_cloth(h):                                                    # stretched over its loudspeakers: gold thread through brown, sagging, a stain where something got at it
    x=h.xyz();u=h.math('SINE',h.mul(x[0],62.0));v=h.math('SINE',h.mul(x[2],62.0));wv=h.math('MAXIMUM',h.mul(u,h.rng(v,-.1,.1)),h.mul(v,h.rng(u,.1,-.1)));t=h.rng(wv,.1,.8);a=h.noise(1.0,6,.62,dist=.8);c=h.mix(t,(.022,.010,.004),(.205,.115,.040));c=h.mix(h.rng(h.math('SINE',h.mul(x[0],7.0)),.80,.95),c,(.46,.29,.09));c=h.mix(h.mul(h.rng(a,.55,.66),.75),c,(.035,.006,.005))
    h.set(Base_Color=c,Metallic=0.0,Roughness=.82,Sheen_Weight=.4,Normal=h.bump(t,.45,.010))
@material
def shellac(h):                                                         # the records: black, near glass, the groove catching the light in rings
    r=h.n('ShaderNodeVectorMath',operation='LENGTH');h.L(h.co,r.inputs[0]);a=h.noise(2.0,5,.6);sc=h.noise(9,4,.7,stretch=(.12,1,1.4));c=h.mix(h.mul(h.rng(sc,.62,.72),.5),(.007,.006,.007),(.060,.055,.055));w=h.mul(worn(h),.6);c=h.mix(w,c,(.120,.105,.095));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(a,.3,.7,.16,.30),Coat_Weight=.7,Coat_Roughness=.08,Normal=h.bump(sc,.05,.004))
def valve(name,fil,power=1.5):                                          # its valves are what light the room: brown glass, silver at the crown, the wire inside showing through
    h=M(name);z=h.xyz()[2];a=h.noise(1.6,4,.55);lw=h.n('ShaderNodeLayerWeight',i_Blend=.35);t=h.rng(lw.outputs[1],.05,.70);c=h.mix(t,tuple(x*.55 for x in fil),(.020,.010,.007));h.set(Base_Color=c,Roughness=.05,Metallic=0.0,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=h.mix(t,fil,tuple(x*.25 for x in fil)),Emission_Strength=h.mul(h.mul(h.inv(t),h.rng(h.noise(3.4,3,.5,stretch=(1.7,1.7,.10)),.44,.62,.10,1.0)),power));return h.m
def valve_smoke():                                                      # the same glass with the lamp lit behind it: brown to black, a little of the light lying in it
    h=M('valve_smoke');a=h.noise(1.6,4,.55);lw=h.n('ShaderNodeLayerWeight',i_Blend=.35);t=h.rng(lw.outputs[1],.05,.80);c=h.mix(t,h.mix(h.rng(a,.3,.7),(.016,.013,.013),(.034,.027,.026)),(.050,.050,.056));h.set(Base_Color=c,Roughness=.05,Metallic=0.0,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=(1.0,.20,.02),Emission_Strength=h.mul(h.inv(t),.045));return h.m
def hot_wire():
    h=M('hot_wire');h.set(Base_Color=(.8,.25,.05),Roughness=.5,Emission_Color=(1.0,.36,.06),Emission_Strength=1.7);return h.m
LIB.update(valve_smoke=valve_smoke,hot_wire=hot_wire)
LIB.update(valve_amber=lambda:valve('valve_amber',(1.0,.27,.030)),valve_violet=lambda:valve('valve_violet',(.34,.060,1.0),1.3))
def static_glass():                                                     # the tuning eye and the dial, between two stations: grey-green snow in lines, a red band where the voice is
    h=M('static_glass');x=h.xyz();n=h.noise(70,1,.6,stretch=(.35,.35,3.2));m=h.noise(9,3,.6,stretch=(.05,.05,2.2));s=h.mul(h.rng(n,.44,.60),h.rng(m,.30,.62,.25,1.0));c=h.mix(s,(.004,.012,.008),(.32,.60,.40));b=h.rng(h.noise(1.7,2,.5,stretch=(.02,.02,1.5)),.60,.66);c=h.mix(h.mul(b,.8),c,(.85,.030,.018));h.set(Base_Color=(.010,.014,.012),Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=h.add(.10,h.mul(h.most(s,b),.75)));return h.m
LIB.update(static_glass=static_glass)
@material
def magnet_iron(h):                                                     # chassis, magnets, the backs of things: grey hammered paint over iron, dust baked on, rust at every screw
    v=h.n('ShaderNodeTexVoronoi',i_Scale=7.5,feature='SMOOTH_F1');h.L(h.co,v.inputs[0]);a,b=h.noise(1.5,6,.62),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),(.070,.074,.076),(.150,.155,.155));c=h.mix(h.mul(h.rng(b,.58,.70),.6),c,(.150,.080,.038));g=grime(h);c=h.mix(h.mul(g,.9),c,(.022,.013,.008));w=h.mul(worn(h),.9);c=h.mix(w,c,(.46,.45,.44))
    h.set(Base_Color=c,Metallic=h.mix_(g,.75,.1),Roughness=h.mix_(w,.44,.25),Normal=h.bump(v.outputs[0],.40,.022))
@material
def tape(h):                                                            # brown oxide ribbon, shiny on the wound edge
    ln=h.noise(46,3,.6,stretch=(.05,1,1));a=h.noise(1.4,5,.6);c=h.mix(h.rng(a,.3,.7),(.030,.012,.006),(.085,.036,.018));c=h.mix(h.mul(h.rng(ln,.55,.7),.4),c,(.150,.080,.045));h.set(Base_Color=c,Metallic=.25,Roughness=h.rng(ln,.3,.7,.20,.40),Coat_Weight=.4,Normal=h.bump(ln,.15,.004))
@material
def cone_paper(h):                                                      # the loudspeakers' cones: black pulp, foxed, stiff with whatever dried in them
    a,f=h.noise(1.2,6,.62,dist=.6),h.noise(24,5,.75);c=h.mix(h.rng(a,.3,.7),(.022,.018,.016),(.070,.058,.048));c=h.mix(h.mul(h.rng(a,.55,.68),.8),c,(.100,.020,.013));c=h.mix(h.mul(h.rng(f,.60,.74),.4),c,(.170,.145,.120));h.set(Base_Color=c,Roughness=.90,Normal=h.bump(f,.45,.010))
