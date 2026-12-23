# Doom 64's own surfaces. Its place is lit in colours, so its metals are not grey: lilac plate with navy dirt, orange rust flecked blue, drab green gone blue, and the other half is bone-bronze and flayed hide.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def lilac_plate(h):                                                     # the base's walls (SPACEAA, SPACEAP): cast plate, lilac and tan in clouds, every seam and rivet run with navy
    a,b,f=h.noise(1.0,7,.64,dist=.5),h.noise(3.4,6,.7),h.noise(19,4,.7);c=h.mix(h.rng(a,.32,.68),(.150,.128,.150),(.300,.258,.240));c=h.mix(h.mul(h.rng(b,.54,.70),.55),c,(.105,.092,.135));c=h.mix(h.mul(h.rng(f,.56,.72),.35),c,(.42,.37,.35))
    run=h.mul(h.rng(h.noise(2.1,5,.62,stretch=(1.8,1.8,.22)),.53,.70),.55);c=h.mix(run,c,(.055,.052,.088));g=grime(h);c=h.mix(h.mul(g,.95),c,(.010,.014,.045));w=h.mul(worn(h),.85);c=h.mix(w,c,(.60,.56,.60))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.82,h.mul(h.most(g,run),.55)),Roughness=h.mix_(w,h.rng(b,.3,.7,.44,.62),.26),Normal=h.bump(h.add(f,h.mul(b,.6)),.30,.014))
@material
def orange_rust(h):                                                     # its frames and girders (SPACEBD, SPACEBB): red lead gone to orange rust, blue scale left in spots
    a,b,f=h.noise(1.3,7,.66,dist=.6),h.noise(4.6,6,.72),h.noise(15,5,.72);c=h.mix(h.rng(a,.3,.7),(.120,.036,.016),(.300,.096,.036));c=h.mix(h.mul(h.rng(f,.55,.70),.6),c,(.40,.155,.062));c=h.mix(h.rng(b,.585,.625),c,(.060,.070,.115))
    g=grime(h);c=h.mix(h.mul(g,.94),c,(.010,.012,.026));w=h.mul(worn(h),.55);c=h.mix(w,c,(.50,.33,.25));h.set(Base_Color=c,Metallic=h.mul(h.most(h.rng(b,.585,.625),w),.7),Roughness=h.mix_(w,h.rng(f,.3,.7,.62,.84),.34),Normal=h.bump(h.add(f,h.mul(a,.5)),.55,.022))
@material
def drab_plate(h):                                                      # the lower decks (SPACEC, SPACECB): olive paint and teal corrosion in blots, chipped to bright steel
    a,b,f=h.noise(1.7,7,.66,dist=.9),h.noise(5.0,6,.7),h.noise(20,3,.6);c=h.mix(h.rng(a,.42,.58),(.060,.062,.030),(.038,.066,.074));c=h.mix(h.mul(h.rng(b,.55,.68),.65),c,(.130,.080,.036));c=h.mix(h.mul(h.rng(f,.58,.72),.3),c,(.16,.17,.12))
    g=grime(h);c=h.mix(h.mul(g,.92),c,(.006,.009,.014));ch=h.rng(h.add(h.bend,h.mul(h.math('SUBTRACT',b,.5),1.4)),.30,.40);c=h.mix(ch,c,(.42,.44,.47));h.set(Base_Color=c,Metallic=h.most(h.mul(ch,.95),.12),Roughness=h.mix_(ch,h.rng(b,.3,.7,.46,.66),.28),Normal=h.bump(h.math('SUBTRACT',b,h.mul(ch,.5)),.24,.014))
@material
def face_bronze(h):                                                     # the faces in its walls (C307, C302): black-green in the deep, olive over the flats, old-bone yellow on every high place
    a,b=h.noise(1.5,7,.64),h.noise(6.5,6,.72);c=h.mix(h.rng(a,.3,.7),(.020,.026,.015),(.072,.080,.046));c=h.mix(h.mul(h.rng(b,.55,.72),.55),c,(.110,.112,.070));w=h.rng(h.add(h.bend,h.mul(h.math('SUBTRACT',b,.5),.5)),.02,.46);c=h.mix(h.mul(w,.92),c,(.46,.42,.285));g=grime(h);c=h.mix(h.mul(g,.96),c,(.004,.007,.004))
    h.set(Base_Color=c,Metallic=h.mix_(g,.72,.1),Roughness=h.mix_(w,h.rng(b,.3,.7,.46,.62),.30),Normal=h.bump(b,.30,.014))
@material
def rib_bronze(h):                                                      # what its hell is built out of (H14, H57, H30): ribs and tendon cast in copper and brown, pale on top
    a,b,s=h.noise(1.2,7,.64),h.noise(7,6,.7),h.noise(5,5,.62,stretch=(.35,1.5,1.5),dist=.7);c=h.mix(h.rng(a,.3,.7),(.070,.030,.016),(.170,.076,.040));c=h.mix(h.mul(h.rng(s,.53,.68),.5),c,(.250,.120,.066));w=h.rng(h.bend,.04,.50);c=h.mix(h.mul(w,.9),c,(.62,.40,.265));g=grime(h);c=h.mix(h.mul(g,.95),c,(.012,.005,.005))
    h.set(Base_Color=c,Metallic=h.mix_(g,.6,.05),Roughness=h.mix_(w,h.rng(b,.3,.7,.42,.58),.24),Normal=h.bump(h.add(s,h.mul(b,.5)),.34,.016))
@material
def flayed(h):                                                          # the skin the laser weapon grew (UNMAA0): wet red muscle in bundles that bend, webs of pale fat over it, blue veins, black where it is folded
    a,s,f=h.noise(1.1,6,.62,dist=.8),h.noise(2.3,5,.58,stretch=(.42,1.25,1.25),dist=2.2),h.noise(10,4,.6,stretch=(.30,1.2,1.2),dist=1.2)
    line=lambda n,w:h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',n,.5)),w,w*.25)
    fat,vein=h.mul(line(h.noise(1.5,5,.60,dist=1.3),.030),h.rng(a,.40,.56)),h.mul(line(h.noise(.95,4,.55,dist=1.9),.013),h.rng(a,.62,.48))
    c=h.mix(h.rng(s,.36,.64),(.105,.004,.008),(.400,.034,.036));c=h.mix(h.mul(h.rng(f,.50,.68),.35),c,(.52,.105,.090));c=h.mix(h.mul(h.rng(a,.56,.70),.55),c,(.200,.030,.060));c=h.mix(h.mul(vein,.85),c,(.060,.022,.085));c=h.mix(h.mul(fat,.85),c,(.66,.43,.30))
    g=grime(h);c=h.mix(h.mul(g,.94),c,(.014,.002,.003));c=h.mix(h.mul(worn(h),.35),c,(.60,.24,.20))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(fat,h.rng(f,.3,.7,.24,.44),.55),Coat_Weight=.60,Coat_Roughness=.12,Normal=h.bump(h.add(h.add(h.mul(s,1.2),h.mul(f,.35)),h.add(h.mul(fat,.5),h.mul(vein,.4))),.85,.050));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def violet_steel(h):                                                    # its big guns (MISGA0, SH2GA0, GCBL): blued so hard it went violet, dusty, lilac where it is rubbed
    a,b=h.noise(1.0,6,.6),h.noise(9,5,.7);l=h.noise(40,2,.5,stretch=(.06,1,1));c=h.mix(h.rng(a,.3,.7),(.058,.056,.118),(.150,.145,.255));c=h.mix(h.mul(h.rng(b,.58,.74),.35),c,(.235,.225,.340));g=grime(h);c=h.mix(h.mul(g,.9),c,(.005,.005,.012));w=h.mul(worn(h),.95);c=h.mix(w,c,(.52,.51,.68))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.mix_(w,h.add(h.rng(b,.3,.7,.32,.46),h.mul(l,.05)),.20),Normal=h.bump(b,.10,.008))
@material
def hell_crust(h):                                                      # its lava floors (HLAVA5): black crust, the fire under it showing in the cracks
    e=h.n('ShaderNodeTexVoronoi',i_Scale=1.5,feature='DISTANCE_TO_EDGE');wob=h.noise(2.2,5,.6);add=h.n('ShaderNodeVectorMath',operation='ADD');sc=h.n('ShaderNodeVectorMath',operation='SCALE');sc.inputs['Scale'].default_value=.45;nz=h.n('ShaderNodeTexNoise',i_Scale=2.4,i_Detail=5);h.L(h.co,nz.inputs[0]);h.L(nz.outputs[1],sc.inputs[0]);h.L(h.co,add.inputs[0]);h.L(sc.outputs[0],add.inputs[1]);h.L(add.outputs[0],e.inputs[0])
    d=h.add(e.outputs[0],h.mul(h.math('SUBTRACT',h.noise(6,5,.7),.5),.06));k=h.rng(d,.070,.012);r=h.noise(5,7,.7);c=h.mix(h.rng(r,.3,.7),(.014,.008,.007),(.070,.032,.022));c=h.mix(h.rng(d,.15,.05),c,(.120,.020,.006));fire=h.mix(h.rng(d,.050,.0),(.90,.030,.001),(1.0,.22,.008));c=h.mix(k,c,fire);h.set(Base_Color=c,Roughness=h.mix_(k,.82,.4),Emission_Color=fire,Emission_Strength=h.mul(k,h.rng(wob,.35,.65,.35,1.3)),Normal=h.bump(h.add(h.rng(d,.0,.16),h.mul(r,.35)),.9,.06))
def lit(name,deep,hot,power=.95):                                       # the light in its lamp strips, switches and jewels: a coloured glass, white-hot in the middle of its face
    h=M(name);lw=h.n('ShaderNodeLayerWeight',i_Blend=.45);t=h.rng(lw.outputs[1],.05,.75);c=h.mix(t,hot,deep);h.set(Base_Color=deep,Roughness=.06,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=h.mix_(t,power,power*.35));return h.m
LIB.update(track_blue=lambda:lit('track_blue',(.002,.045,.80),(.03,.36,1.0)),track_red=lambda:lit('track_red',(.60,.002,.006),(1.0,.055,.045)),track_yellow=lambda:lit('track_yellow',(.60,.30,.002),(1.0,.66,.05)),track_green=lambda:lit('track_green',(.004,.42,.020),(.09,1.0,.09)),key_blue=lambda:lit('key_blue',(.004,.040,.42),(.02,.16,.75),.22),lamp_amber=lambda:lit('lamp_amber',(.75,.13,.002),(1.0,.42,.05),1.25))
def storm_glass():                                                      # the plasma gun's tube (PLSGC0): deep blue glass with a bolt loose inside it
    h=M('storm_glass');n=h.noise(1.1,5,.60,dist=.9);v=h.math('ABSOLUTE',h.math('SUBTRACT',n,.5));bolt=h.rng(v,.009,.0);halo=h.rng(v,.10,.0);c=h.mix(halo,(.001,.022,.22),(.004,.13,.95));c=h.mix(bolt,c,(.35,.85,1.0));h.set(Base_Color=(.002,.03,.25),Roughness=.04,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.add(.45,h.mul(bolt,1.6)));return h.m
LIB.update(storm_glass=storm_glass)
