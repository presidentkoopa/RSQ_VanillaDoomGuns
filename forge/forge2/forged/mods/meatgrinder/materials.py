# Meatgrinder's own surfaces. It has no places, only guns and what guns do: black iron, hot orange, a butcher's tinned steel, and everything a body is made of, in layers.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there. spatter() throws the mod's own dense speckle at a thing that is made.
def spatter(m,much=.5,colour=(.42,.006,.004),seed=0.0):                 # thousands of small square-ish drops, thick on one side, as its decals are; colour: it also comes blue and green
    p=m.bs.inputs
    def was(k):
        i=p[k]
        if i.is_linked:return i.links[0].from_socket
        v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
    big=m.noise(.42+seed*.011,3,.5,dist=.6);k=0.0
    for sc,cut in((5.5,.30),(11.0,.30),(21.0,.34)):
        v=m.n('ShaderNodeTexVoronoi',i_Scale=sc+seed*.03);v.distance='CHEBYCHEV';m.L(m.co,v.inputs[0]);sp=m.n('ShaderNodeSeparateColor');m.L(v.outputs[1],sp.inputs[0]);some=m.rng(m.add(sp.outputs[0],m.mul(big,1.5)),1.42-.85*much,1.44-.85*much);size=m.mul(sp.outputs[1],cut);k=m.most(k,m.mul(some,m.rng(m.math('SUBTRACT',size,v.outputs[0]),.0,.02)))
    c=m.mix(m.rng(big,.4,.7),tuple(x*.35 for x in colour),colour);m.set(Base_Color=m.mix(m.mul(k,.95),was('Base Color'),c),Metallic=m.mul(was('Metallic'),m.inv(k)),Roughness=m.mix_(k,was('Roughness'),.14));n=p['Normal'].links[0].from_socket if p['Normal'].is_linked else None;m.set(Normal=m.bump(k,.6,.014,n));return m
bloodied=lambda m,much=.5,seed=0.0,**k:spatter(m,much,seed=seed)            # what sheet.py calls for blood on a thing: here it is this mod's speckle, not Blood's runs
@material
def grinder_black(h):                                                   # its guns: black, oily, and orange-lit where the last shot heated them
    a,b,s=h.noise(.8,5,.6),h.noise(8,6,.72),h.noise(1.6,3,.6,stretch=(.10,2,8));c=h.mix(h.rng(a,.3,.7),(.009,.009,.010),(.036,.035,.034));c=h.mix(h.mul(h.rng(s,.62,.68),.5),c,(.16,.155,.15));c=h.mix(h.mul(h.rng(a,.58,.74),.5),c,(.090,.040,.014));w=h.mul(worn(h),.95);c=h.mix(w,c,(.34,.33,.32));g=grime(h);c=h.mix(h.mul(g,.85),c,(.012,.005,.003))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.6)),Roughness=h.mix_(w,h.rng(b,.3,.7,.26,.44),.18),Normal=h.bump(b,.16,.008))
@material
def tinned(h):                                                          # the mincer: cast iron dipped in tin, dull and cloudy, worn to grey iron on its shoulders, never quite washed
    a,b,p=h.noise(1.1,6,.62,dist=.5),h.noise(5,6,.7),h.noise(16,4,.7);c=h.mix(h.rng(a,.3,.7),(.33,.33,.32),(.62,.62,.60));c=h.mix(h.mul(h.rng(b,.56,.74),.5),c,(.22,.21,.20));w=h.mul(worn(h),.8);c=h.mix(w,c,(.17,.165,.16));g=grime(h);c=h.mix(h.mul(g,.95),c,(.070,.010,.006));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.85)),Roughness=h.rng(p,.3,.7,.28,.46),Normal=h.bump(p,.35,.010))
@material
def raw_meat(h):                                                        # cut across the grain a minute ago: wet red, darker where it bled out, threaded with white
    a,g_,f=h.noise(1.0,6,.62,dist=.8),h.noise(4.2,6,.68,stretch=(1.5,1.5,.22),dist=.5),h.noise(1.7,6,.62,dist=1.7);fat=h.mul(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',f,.5)),.020,.006),h.rng(a,.50,.66));c=h.mix(h.rng(a,.3,.7),(.120,.006,.008),(.44,.030,.028));c=h.mix(h.mul(h.rng(g_,.50,.72),.6),c,(.58,.090,.070));c=h.mix(h.mul(h.rng(g_,.42,.28),.7),c,(.060,.002,.004));c=h.mix(h.mul(fat,.85),c,(.82,.60,.48));g=grime(h);c=h.mix(h.mul(g,.85),c,(.030,.001,.002))
    h.set(Base_Color=c,Roughness=h.rng(g_,.3,.7,.10,.32),Coat_Weight=.7,Coat_Roughness=.06,Normal=h.bump(h.add(g_,h.mul(fat,.4)),.60,.030));h.bs.inputs['Subsurface Weight'].default_value=.18;h.bs.inputs['Subsurface Radius'].default_value=(.8,.15,.08);h.bs.inputs['Subsurface Scale'].default_value=.10
@material
def sawn_bone(h):                                                       # bone with the saw's marks still in it: cream, red in every pore, brown at the ends
    a,p,s=h.noise(1.0,5,.6),h.noise(13,5,.75),h.noise(9,3,.6,stretch=(.15,1.8,1.8));c=h.mix(h.rng(a,.3,.7),(.52,.41,.27),(.80,.71,.54));c=h.mix(h.mul(h.rng(p,.53,.66),.85),c,(.32,.040,.024));c=h.mix(h.mul(h.rng(s,.52,.64),.6),c,(.36,.23,.12));g=grime(h);c=h.mix(h.mul(g,.92),c,(.100,.012,.006));w=h.mul(worn(h),.6);c=h.mix(w,c,(.90,.83,.68));h.set(Base_Color=c,Roughness=h.rng(p,.3,.7,.34,.56),Normal=h.bump(h.math('SUBTRACT',s,h.mul(h.rng(p,.58,.70),.8)),.35,.012));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def dead_skin(h):                                                       # a hand that is nobody's any more: grey-pink, mottled, blue at the nails' end
    a,b=h.noise(1.2,6,.62,dist=.6),h.noise(5,6,.68);c=h.mix(h.rng(a,.3,.7),(.40,.215,.155),(.66,.43,.32));c=h.mix(h.mul(h.rng(b,.54,.70),.5),c,(.36,.15,.14));c=h.mix(h.mul(h.rng(a,.62,.78),.4),c,(.33,.29,.33));g=grime(h);c=h.mix(h.mul(g,.9),c,(.080,.012,.008));w=h.mul(worn(h),.4);c=h.mix(w,c,(.76,.56,.44));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.36,.54),Normal=h.bump(b,.35,.014));h.bs.inputs['Subsurface Weight'].default_value=.15
@material
def fresh_brass(h):                                                     # a floor full of it: bright, one side smoked, a dent in most
    a,b=h.noise(1.1,5,.6),h.noise(7,5,.65);c=h.mix(h.rng(a,.3,.7),(.62,.34,.075),(.92,.60,.19));c=h.mix(h.mul(h.rng(a,.60,.74),.75),c,(.125,.062,.026));c=h.mix(h.mul(worn(h),.7),c,(1.0,.82,.46));g=grime(h);c=h.mix(h.mul(g,.85),c,(.060,.022,.006));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(b,.3,.7,.14,.28),h.mul(h.rng(a,.60,.74),.22)),Normal=h.bump(b,.08,.012))
@material
def hull_plastic(h):                                                    # ribbed red plastic of a shell, burnt at its mouth
    a,b=h.noise(1.0,4,.5),h.noise(9,5,.7);c=h.mix(h.rng(a,.3,.7),(.42,.010,.008),(.72,.028,.016));c=h.mix(h.mul(h.rng(b,.60,.74),.5),c,(.16,.010,.006));w=h.mul(worn(h),.7);c=h.mix(w,c,(.90,.30,.22));g=grime(h);c=h.mix(h.mul(g,.8),c,(.050,.004,.003));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.24,.40),Coat_Weight=.3,Coat_Roughness=.12,Normal=h.bump(b,.08,.006))
@material
def torn_steel(h):                                                      # what was bolted to them: camouflage grey-green steel, ripped, bright along the tear
    a,b,r_=h.noise(.75,4,.55),h.noise(6,7,.72),h.noise(2.0,6,.68);c=h.mix(h.rng(a,.47,.50),(.145,.150,.125),(.275,.270,.235));c=h.mix(h.rng(a,.56,.59),c,(.080,.076,.064));c=h.mix(h.mul(h.mul(h.rng(r_,.52,.66),h.rng(b,.4,.6)),.8),c,(.150,.055,.020));w=h.rng(h.bend,.10,.36);c=h.mix(w,c,(.62,.61,.58));g=grime(h);c=h.mix(h.mul(g,.9),c,(.040,.008,.005));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.9,h.mul(g,.6)),Roughness=h.mix_(w,h.rng(b,.3,.7,.42,.60),.24),Normal=h.bump(b,.30,.012))
def heat(name,hot,cool,power):
    h=M(name);a=h.noise(1.3,5,.6,dist=.8);f=h.n('ShaderNodeLayerWeight',i_Blend=.5);k=h.add(h.mul(f.outputs['Facing'],.7),h.rng(a,.35,.65,.55,0.0));c=h.mix(h.rng(k,.1,.95),hot,cool);h.set(Base_Color=c,Roughness=.45,Emission_Color=c,Emission_Strength=h.mul(h.rng(k,.1,.95,1.0,.2),power));return h.m
LIB.update(muzzle_hot=lambda:heat('muzzle_hot',(1.0,.42,.06),(.55,.040,.004),.75),amber_shell=lambda:heat('amber_shell',(.80,.36,.030),(.30,.095,.006),.10))
