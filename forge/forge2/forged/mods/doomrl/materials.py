# DoomRL Arsenal's own surfaces: a parts catalogue. Black iron and hard white edges, grey cast canisters with a coloured window, bronze letters, plates with a circuit alight in them, black glass armour, and things that are radioactive.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def receiver_black(h):                                                  # what 221 guns are made of: near black, brushed one way, an edge like chalk
    a,ln=h.noise(.7,5,.6),h.noise(10,4,.6,stretch=(.08,1.5,1.5));c=h.mix(h.rng(a,.3,.7),(.013,.013,.015),(.048,.050,.055));c=h.mix(h.mul(h.rng(ln,.50,.68),.5),c,(.095,.098,.105));w=h.rng(h.bend,.05,.30);c=h.mix(h.mul(w,.92),c,(.60,.61,.63));g=grime(h);c=h.mix(h.mul(g,.9),c,(.004,.004,.005))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(ln,.3,.7,.34,.50),.20),Normal=h.bump(ln,.12,.006))
@material
def canister(h):                                                        # the modpack's case: grey-green casting, sand still in it, one lamp's worth of wear on each corner
    a,b,p=h.noise(.8,5,.6),h.noise(4.5,7,.7),h.noise(20,4,.65);c=h.mix(h.rng(a,.3,.7),(.040,.044,.036),(.108,.112,.090));c=h.mix(h.mul(h.rng(b,.55,.74),.6),c,(.080,.048,.020));k=h.rng(h.add(h.mul(worn(h),.9),h.mul(h.rng(b,.50,.80),.3)),.50,.56);c=h.mix(k,c,(.30,.305,.285));g=grime(h);c=h.mix(h.mul(g,.9),c,(.008,.007,.005))
    h.set(Base_Color=c,Metallic=h.mix_(k,.45,.95),Roughness=h.mix_(k,h.rng(p,.3,.7,.52,.70),.32),Normal=h.bump(p,.55,.012))
@material
def menu_bronze(h):                                                     # its letters: dark brown at the top, bright brass at the bottom, bitten all over
    z=h.xyz()[2];a,b=h.noise(1.6,6,.65),h.noise(8,6,.72);t=h.math('FRACT',h.add(h.mul(z,.34),h.mul(a,.35)));c=h.mix(h.rng(b,.3,.7),(.110,.034,.008),(.250,.095,.020));c=h.mix(h.mul(h.rng(h.bend,.02,.28),.95),c,(.95,.60,.17));c=h.mix(h.mul(h.rng(b,.58,.70),.75),c,(.028,.010,.004));g=grime(h);c=h.mix(h.mul(g,.9),c,(.012,.005,.002))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.rng(b,.3,.7,.26,.52),Normal=h.bump(b,.45,.016))
@material
def nanomachic(h):                                                      # a gun that makes its own bullets: white metal, and a circuit in it that is thinking
    v=h.n('ShaderNodeTexVoronoi',i_Scale=1.15,feature='DISTANCE_TO_EDGE');v.distance='EUCLIDEAN' if hasattr(v,'distance') else None;sn=h.n('ShaderNodeVectorMath',operation='SNAP');sn.inputs[1].default_value=(.11,.11,.11);h.L(h.co,sn.inputs[0]);h.L(sn.outputs[0],v.inputs[0]);ln=h.rng(v.outputs[0],.050,.028)
    a=h.noise(.8,4,.5);c=h.mix(h.rng(a,.3,.7),(.46,.48,.50),(.80,.82,.83));c=h.mix(ln,c,(.010,.075,.085));g=grime(h);c=h.mix(h.mul(g,.8),c,(.030,.040,.045));c=h.mix(h.mul(worn(h),.8),c,(.95,.96,.97));beat=h.rng(h.noise(.5,2,.4),.42,.62)
    h.set(Base_Color=c,Metallic=h.mix_(ln,.95,.2),Roughness=h.mix_(ln,h.rng(a,.3,.7,.16,.28),.4),Normal=h.bump(h.inv(ln),.7,.014),Emission_Color=(.04,.80,.95),Emission_Strength=h.mul(ln,h.mix_(beat,.10,1.3)))
@material
def onyx(h):                                                            # onyx plate: it cannot be broken any more, so nothing has ever marked it. Black, deep, grey bands under the polish
    b=h.noise(.6,5,.55,dist=2.4);s=h.math('SINE',h.mul(b,38.0));c=h.mix(h.rng(s,.55,.98),(.0035,.0035,.0045),(.050,.052,.060));c=h.mix(h.mul(h.rng(h.bend,.05,.4),.35),c,(.16,.165,.18));h.set(Base_Color=c,Metallic=0.0,Roughness=.06,Coat_Weight=1.0,Coat_Roughness=.02,Normal=h.bump(b,.03,.02));h.bs.inputs['Specular IOR Level'].default_value=.9
@material
def magma_plate(h):                                                     # armour out of a lava lake: black skin over something still running
    v=h.noise(1.1,7,.62,dist=1.4);w_=h.noise(3.2,6,.66,dist=.7);t=h.add(h.mul(v,.72),h.mul(w_,.30));cr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',t,.51)),.018,.002);c=h.mix(h.rng(w_,.3,.7),(.020,.005,.003),(.095,.016,.007));c=h.mix(cr,c,h.mix(h.rng(v,.35,.65),(.90,.10,.006),(1.0,.55,.05)));w=h.mul(worn(h),.6);c=h.mix(w,c,(.62,.16,.04))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(cr,h.rng(w_,.3,.7,.50,.80),.35),Normal=h.bump(h.math('SUBTRACT',w_,h.mul(cr,.8)),.75,.035),Emission_Color=h.mix(cr,(.6,.03,.002),(1.0,.34,.03)),Emission_Strength=h.mul(h.math('POWER',cr,1.6),.8))
@material
def rig_leather(h):                                                     # the straps shoulder rigs hang from: brown, cracked across, black at the buckle holes
    a,b,cr=h.noise(1.0,6,.62),h.noise(9,5,.68),h.noise(5,5,.66,stretch=(1.6,.25,1.6));c=h.mix(h.rng(a,.3,.7),(.060,.024,.009),(.170,.078,.030));c=h.mix(h.mul(h.rng(cr,.56,.68),.7),c,(.022,.009,.004));w=h.mul(worn(h),.85);c=h.mix(w,c,(.40,.225,.105));g=grime(h);c=h.mix(h.mul(g,.85),c,(.009,.005,.003));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.40,.62),Normal=h.bump(h.math('SUBTRACT',b,h.mul(cr,.6)),.35,.014))
@material
def fallout_drum(h):                                                    # a barrel nobody should open: pale zinc, rust running from every rib, one bright wet green place
    a,b,run=h.noise(.8,6,.62),h.noise(6,7,.7),h.noise(1.3,6,.62,stretch=(2.0,2.0,.18),dist=.5);c=h.mix(h.rng(a,.3,.7),(.135,.140,.120),(.300,.310,.270));ru=h.mul(h.rng(run,.50,.66),h.rng(b,.36,.60));c=h.mix(h.mul(ru,.9),c,h.mix(h.rng(b,.35,.7),(.150,.050,.014),(.300,.120,.030)));g=grime(h);c=h.mix(h.mul(g,.85),c,(.030,.014,.006));w=h.mul(worn(h),.75);c=h.mix(w,c,(.55,.55,.50))
    h.set(Base_Color=c,Metallic=h.mul(h.inv(ru),.75),Roughness=h.mix_(ru,.42,.78),Normal=h.bump(h.math('SUBTRACT',b,h.mul(ru,.6)),.35,.015))
def lamp(name,colour,power=1.1,stripe=9.0):                             # the window of a modpack: which one it is, you see by its colour from across a room
    h=M(name);z=h.xyz()[2];st=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(z,stripe)),.5)),.05,.20,.62,1.0);f=h.n('ShaderNodeLayerWeight',i_Blend=.4);k=h.rng(f.outputs['Facing'],.0,.8);c=h.mix(k,tuple(min(1,x*.95+.05) for x in colour),colour);c=h.mix(st,tuple(x*.35 for x in colour),c)
    h.set(Base_Color=c,Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mul(h.mul(st,h.rng(f.outputs['Facing'],.0,.8,1.0,.45)),power*.26));return h.m
LIB.update(lamp_agility=lambda:lamp('lamp_agility',(.06,.80,.05)),lamp_bulk=lambda:lamp('lamp_bulk',(.012,.022,.95),1.5),lamp_power=lambda:lamp('lamp_power',(.95,.012,.008),1.3),lamp_technical=lambda:lamp('lamp_technical',(.85,.48,.02)),lamp_sniper=lambda:lamp('lamp_sniper',(.90,.02,.85),1.2),lamp_firestorm=lambda:lamp('lamp_firestorm',(1.0,.30,.05),1.3),lamp_nano=lambda:lamp('lamp_nano',(.72,.78,.80),.9))
@material
def duck_grey(h):                                                       # painted wood, once: a decoy's grey feathers, brown at the breast
    a,b=h.noise(1.2,5,.6),h.noise(6,5,.65,stretch=(.5,2,2));c=h.mix(h.rng(b,.3,.7),(.32,.32,.31),(.66,.66,.64));br=h.rng(a,.50,.62);c=h.mix(h.mul(br,.35),c,(.23,.12,.06));w=h.mul(worn(h),.7);c=h.mix(w,c,(.62,.48,.32));g=grime(h);c=h.mix(h.mul(g,.8),c,(.05,.045,.04));h.set(Base_Color=c,Roughness=.42,Coat_Weight=.3,Coat_Roughness=.2,Normal=h.bump(b,.3,.015))
@material
def duck_green(h):a=h.noise(1.6,5,.6);f=h.n('ShaderNodeLayerWeight',i_Blend=.3);c=h.mix(h.rng(a,.3,.7),(.004,.060,.022),(.018,.200,.070));c=h.mix(h.rng(f.outputs['Facing'],.35,.8),c,(.03,.06,.26));w=h.mul(worn(h),.5);c=h.mix(w,c,(.50,.40,.26));h.set(Base_Color=c,Roughness=.22,Metallic=.35,Coat_Weight=.7,Coat_Roughness=.08)
@material
def duck_bill(h):a=h.noise(2.0,5,.6);c=h.mix(h.rng(a,.3,.7),(.72,.26,.03),(.92,.46,.06));g=grime(h);c=h.mix(h.mul(g,.7),c,(.16,.05,.01));c=h.mix(h.mul(worn(h),.5),c,(.80,.62,.38));h.set(Base_Color=c,Roughness=.35,Coat_Weight=.4,Coat_Roughness=.15,Normal=h.bump(a,.1,.02))
