# Rogue Rebel's own surfaces: white moulded armour with the war on it, crinkle-black guns, blue-grey ship's wall, sand armour, droid red, and everything lit is a white bar.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def scored(m,much=.5,seed=0.0):
    """Blaster burns on a thing that is already made: soot thrown in streaks, a black heart, a brown edge. m: the M it was made with; much 0..1."""
    p=m.bs.inputs
    def was(k):
        i=p[k]
        if i.is_linked:return i.links[0].from_socket
        v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
    a=m.noise(.62+seed*.011,4,.6,dist=.4);s=m.noise(2.6+seed*.02,5,.7,stretch=(.35,1.0,2.4),dist=.3);t=.66-.16*much;k=m.rng(m.add(m.mul(a,.72),m.mul(s,.30)),t,t+.10);h=m.rng(m.add(m.mul(a,.72),m.mul(s,.30)),t+.09,t+.15)
    c=m.mix(m.mul(k,.80),was('Base Color'),(.050,.030,.020));c=m.mix(m.mul(h,.95),c,(.006,.006,.007));m.set(Base_Color=c,Metallic=m.mul(was('Metallic'),m.inv(m.mul(k,.8))),Roughness=m.mix_(k,was('Roughness'),.82));return m
bloodied=lambda m,much=.5,wet=0,seed=0.0:scored(m,much,seed)              # (sheet.py's word for "make it filthy": here nothing bleeds, it burns)
@material
def shell_white(h):                                                     # the troops' armour: cream-white, moulded, glossy, black where it has been rubbed through
    a,b=h.noise(.7,5,.6),h.noise(4.5,6,.66);sc=h.mul(h.rng(h.noise(2.4,3,.6,stretch=(.12,2.2,9.0)),.655,.70),h.rng(a,.42,.62));c=h.mix(h.rng(a,.3,.7),(.52,.52,.49),(.80,.80,.77));c=h.mix(h.mul(h.rng(b,.52,.78),.22),c,(.30,.28,.24));k=h.most(h.mul(worn(h),.80),h.mul(sc,.75));c=h.mix(k,c,(.055,.055,.060))
    g=grime(h);c=h.mix(h.mul(g,.95),c,(.012,.011,.010));h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(h.rng(b,.3,.7,.20,.34),h.mul(h.most(k,g),.30)),Coat_Weight=.5,Coat_Roughness=.12,Normal=h.bump(h.math('SUBTRACT',1.0,k),.5,.008,h.bump(b,.05,.01)))
@material
def crinkle_black(h):                                                   # the guns: black paint baked until it wrinkled, grey steel at every edge a hand has found
    v=h.noise(26,3,.6,dist=1.4);a,b=h.noise(.8,5,.6),h.noise(5,6,.7);c=h.mix(h.rng(a,.3,.7),(.010,.011,.013),(.026,.028,.032));w=h.mul(worn(h),1.05);w=h.math('MINIMUM',w,1.0);c=h.mix(w,c,(.34,.35,.37));d=h.mul(h.rng(b,.60,.74),.30);c=h.mix(d,c,(.095,.088,.078));g=grime(h);c=h.mix(h.mul(g,.8),c,(.004,.004,.004))
    h.set(Base_Color=c,Metallic=h.add(h.mul(w,.9),.05),Roughness=h.mix_(w,h.rng(a,.3,.7,.38,.54),.26),Normal=h.bump(v,.55,.006),Specular_IOR_Level=.6)
@material
def ship_grey(h):                                                       # walls, consoles, crates: blue-grey enamel, streaked down from every seam, chipped to dull tin
    a,b=h.noise(.6,5,.6),h.noise(5,6,.7);st=h.noise(2.4,5,.62,stretch=(2.2,2.2,.12));c=h.mix(h.rng(a,.3,.7),(.080,.092,.115),(.170,.188,.225));c=h.mix(h.mul(h.rng(st,.50,.72),.50),c,(.036,.040,.048));k=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.52,.8),.4)),.50,.56);c=h.mix(k,c,(.36,.37,.38));g=grime(h);c=h.mix(h.mul(g,.85),c,(.012,.013,.016))
    h.set(Base_Color=c,Metallic=h.mul(k,.85),Roughness=h.add(h.mix_(k,.46,.32),h.mul(g,.25)),Normal=h.bump(h.inv(k),.6,.010,h.bump(b,.08,.01)))
@material
def sand_shell(h):                                                      # the shore patrol's: armour the colour of the beach, salt in it, brown in the seams
    a,b=h.noise(.8,6,.62),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),(.33,.235,.125),(.60,.470,.290));c=h.mix(h.mul(h.rng(b,.56,.70),.55),c,(.72,.66,.54));w=h.mul(worn(h),.85);c=h.mix(w,c,(.105,.070,.040));g=grime(h);c=h.mix(h.mul(g,.95),c,(.040,.022,.010));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.46,.68),Normal=h.bump(b,.22,.012))
@material
def assassin_red(h):                                                    # the red droids: deep enamel over steel, bright edges, oil in the joints
    a,b=h.noise(.9,5,.6),h.noise(6,6,.68);c=h.mix(h.rng(a,.3,.7),(.225,.008,.006),(.480,.026,.016));k=h.rng(h.add(h.mul(worn(h),.85),h.mul(h.rng(b,.54,.8),.35)),.46,.54);c=h.mix(k,c,(.42,.41,.40));g=grime(h);c=h.mix(h.mul(g,.92),c,(.010,.005,.004));h.set(Base_Color=c,Metallic=h.mul(k,.95),Roughness=h.add(h.mix_(k,.22,.28),h.mul(g,.35)),Coat_Weight=h.mul(h.inv(k),.7),Coat_Roughness=.07,Normal=h.bump(h.inv(k),.6,.008))
@material
def droid_dark(h):                                                      # probes and seekers: oiled gunmetal, cold, every panel a different dark
    v=h.n('ShaderNodeTexVoronoi',i_Scale=.9);v.distance='CHEBYCHEV';h.L(h.co,v.inputs[0]);p=h.rgb(v.outputs['Color'])[0];b=h.noise(7,6,.7);c=h.mix(p,(.062,.060,.058),(.205,.198,.190));c=h.mix(h.mul(h.rng(b,.58,.72),.4),c,(.110,.080,.055));w=worn(h);c=h.mix(w,c,(.50,.50,.52));g=grime(h);c=h.mix(h.mul(g,.85),c,(.006,.006,.007))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.mix_(w,h.add(h.mul(p,.14),.36),.22),Normal=h.bump(b,.14,.006))
@material
def field_glove(h):                                                     # what the rebels wear: buff glove leather and olive cloth, both used up
    a=h.noise(1.0,6,.62,dist=.6);wr=h.noise(5,5,.7,stretch=(1.6,1.6,.6),dist=.8);c=h.mix(h.rng(a,.3,.7),(.240,.150,.060),(.470,.330,.160));c=h.mix(h.mul(h.rng(wr,.50,.30),.7),c,(.095,.050,.018));w=h.mul(worn(h),.6);c=h.mix(w,c,(.60,.46,.27));g=grime(h);c=h.mix(h.mul(g,.9),c,(.024,.012,.005));h.set(Base_Color=c,Roughness=h.rng(wr,.3,.7,.66,.48),Normal=h.bump(wr,.45,.018))
@material
def hazard_orange(h):                                                   # straps on the mine, stripes, pauldrons: flat orange, sun-bleached
    a,b=h.noise(.9,5,.6),h.noise(5,6,.7);c=h.mix(h.rng(a,.3,.7),(.43,.105,.010),(.70,.225,.030));k=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.54,.8),.4)),.50,.58);c=h.mix(k,c,(.30,.28,.25));g=grime(h);c=h.mix(h.mul(g,.9),c,(.022,.009,.004));h.set(Base_Color=c,Metallic=h.mul(k,.5),Roughness=.56,Normal=h.bump(h.inv(k),.5,.008))
@material
def mine_steel(h):                                                      # turned plate: rings from the lathe, blue-white, thumbed
    q=h.xyz();r=h.math('SQRT',h.add(h.mul(q[0],q[0]),h.mul(q[2],q[2])));ln=h.math('SINE',h.mul(r,95.0));a=h.noise(1.2,5,.6);c=h.mix(h.rng(a,.3,.7),(.30,.31,.33),(.58,.59,.61));c=h.mix(h.mul(h.rng(ln,-.2,1),.14),c,(.22,.23,.25));g=grime(h);c=h.mix(h.mul(g,.9),c,(.018,.017,.016));c=h.mix(h.mul(worn(h),.7),c,(.80,.80,.82))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(a,.3,.7,.20,.38),h.mul(g,.3)),Normal=h.bump(ln,.05,.002))
def lit(name,core,rim,power,swirl=0.0):                                  # things that are light and nothing else: white in the heart, their colour where they turn away
    h=M(name);f=h.n('ShaderNodeLayerWeight');f.inputs[0].default_value=.35;e=h.rng(f.outputs['Facing'],.25,.95);c=h.mix(e,core,rim)
    if swirl:c=h.mix(h.mul(h.rng(h.noise(2.2,5,.6,dist=2.0),.42,.62),swirl),c,rim)
    h.set(Base_Color=rim,Roughness=.12,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(strip_light=lambda:lit('strip_light',(1.0,.97,.90),(1.0,.74,.45),1.5),plasma_red=lambda:lit('plasma_red',(1.0,.075,.030),(1.0,.004,.001),1.15),kyber_fire=lambda:lit('kyber_fire',(1.0,.26,.02),(.90,.035,.002),.5,.8),bacta=lambda:lit('bacta',(.10,.52,.72),(.015,.17,.36),.35,.7),signal_red=lambda:lit('signal_red',(1.0,.045,.012),(.55,.004,.004),.6))
@material
def scope_glass(h):                                                     # a lens: nearly black, violet and amber sliding over it
    f=h.n('ShaderNodeLayerWeight');f.inputs[0].default_value=.45;c=h.mix(h.rng(f.outputs['Facing'],.1,.6),(.006,.006,.030),(.055,.018,.095));c=h.mix(h.rng(f.outputs['Facing'],.55,.95),c,(.20,.085,.010));h.set(Base_Color=c,Roughness=.02,Coat_Weight=1.0,Coat_Roughness=.0,Metallic=.35)
@material
def console_black(h):                                                   # the smooth black between the buttons
    a=h.noise(3,5,.6);g=grime(h);h.set(Base_Color=h.mix(h.mul(worn(h),.5),(.007,.008,.010),(.09,.095,.105)),Roughness=h.add(h.rng(a,.3,.7,.14,.28),h.mul(g,.3)),Coat_Weight=.4,Coat_Roughness=.08)
