# Blood's own surfaces, read off its levels: red-black planks, veined grave marble, dark brown bronze worn red, purple and yellow church glass, velvet, stitched hide.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def blood_planks(h):                                                    # boards that drank it: near black, rust red where the grain is open
    g_=h.noise(1.1,7,.66,stretch=(.12,1.5,1.7),dist=.8);ln=h.noise(6.5,5,.65,stretch=(.05,1.6,1.6));c=h.mix(h.rng(g_,.36,.70),(.018,.006,.004),(.185,.030,.010));c=h.mix(h.mul(h.rng(ln,.50,.62),.92),c,(.006,.003,.002))
    w=h.mul(worn(h),.6);c=h.mix(w,c,(.30,.105,.048));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(g_,.3,.7,.62,.40),Normal=h.bump(h.math('SUBTRACT',g_,h.rng(ln,.50,.62)),.55,.03))
@material
def grave_marble(h):                                                    # the grey stone every crypt is lined with: cracked, damp at the bottom of every cut
    a=h.noise(.8,7,.62,dist=1.8);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(.7,7,.62,dist=2.6),.5)),.012,.0);fine=h.noise(9,6,.7);c=h.mix(h.rng(a,.3,.7),(.070,.073,.076),(.205,.208,.208));c=h.mix(h.mul(h.mul(v,h.rng(fine,.38,.56)),.85),c,(.020,.020,.022))
    c=h.mix(h.mul(h.rng(fine,.6,.75),.35),c,(.36,.36,.35));g=grime(h);c=h.mix(h.mul(g,.85),c,(.016,.020,.014));w=h.mul(worn(h),.6);c=h.mix(w,c,(.42,.42,.41));h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(.42,h.mul(g,-.18)),Normal=h.bump(h.math('SUBTRACT',fine,h.mul(v,1.5)),.18,.012))
@material
def crypt_bronze(h):                                                    # its seals and door faces: brown-black bronze, foxy red on every high place
    a,b=h.noise(1.4,7,.62),h.noise(6,6,.7);c=h.mix(h.rng(a,.3,.7),(.042,.018,.009),(.120,.050,.022));c=h.mix(h.mul(h.rng(b,.58,.74),.5),c,(.020,.026,.018));w=h.rng(h.bend,.015,.30);c=h.mix(w,c,(.58,.235,.095));g=grime(h);c=h.mix(h.mul(g,.9),c,(.008,.005,.004))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.6)),Roughness=h.mix_(w,h.rng(b,.3,.7,.40,.56),.24),Normal=h.bump(b,.10,.01))
def church_glass(name,tones,lead=1.0):                                  # panes of coloured glass in lead, no two the same shade
    h=M(name);v=h.n('ShaderNodeTexVoronoi',i_Scale=1.7*lead);v.distance='CHEBYCHEV';h.L(h.co,v.inputs[0]);e=h.n('ShaderNodeTexVoronoi',i_Scale=1.7*lead,feature='DISTANCE_TO_EDGE');h.L(h.co,e.inputs[0])
    s=h.n('ShaderNodeSeparateColor');h.L(e.outputs[0],s.inputs[0]) if False else None;w=h.noise(1.7*lead,0,.0);pick=h.noise(.9,2,.5,dist=.4);c=h.mix(h.rng(pick,.40,.46),tones[0],tones[1]);c=h.mix(h.rng(pick,.56,.60),c,tones[2]);swirl=h.noise(4,5,.6,dist=1.5);c=h.mix(h.mul(h.rng(swirl,.5,.8),.35),c,tuple(min(1,x*2+.03) for x in tones[1]))
    l=h.rng(e.outputs[0],.050,.034);c=h.mix(l,c,(.045,.046,.050));h.set(Base_Color=c,Metallic=h.mul(l,.8),Roughness=h.mix_(l,.05,.52),Coat_Weight=h.inv(l),Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mul(h.inv(l),.35),Normal=h.bump(h.add(l,h.mul(swirl,.12)),.8,.03));return h.m
LIB.update(vespers_glass=lambda:church_glass('vespers_glass',((.120,.006,.200),(.62,.40,.045),(.42,.010,.008))),miskatonic_glass=lambda:church_glass('miskatonic_glass',((.010,.060,.180),(.55,.110,.015),(.36,.28,.09)),1.3))
@material
def velvet(h):                                                          # opera-house red: dark straight on, light where it turns away
    a=h.noise(1.3,5,.6);fine=h.noise(60,2,.5);c=h.mix(h.rng(a,.3,.7),(.075,.004,.006),(.150,.009,.012));g=grime(h);c=h.mix(h.mul(g,.8),c,(.012,.002,.003));h.set(Base_Color=c,Roughness=.92,Normal=h.bump(fine,.25,.006),Sheen_Weight=1.0,Sheen_Roughness=.32,Sheen_Tint=(.9,.10,.10,1))
@material
def hide(h):                                                            # tanned skin nobody asks about: yellow-brown, blotched, veined, darker in its creases
    a,b=h.noise(1.2,6,.62),h.noise(3.6,6,.66,dist=.8);cr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(2.4,6,.62,dist=1.2),.5)),.030,.0);c=h.mix(h.rng(a,.3,.7),(.22,.085,.040),(.44,.225,.115));c=h.mix(h.mul(h.rng(b,.52,.68),.8),c,(.20,.036,.024));c=h.mix(h.mul(h.mul(cr,h.rng(a,.44,.58)),.28),c,(.10,.030,.030));c=h.mix(h.mul(h.rng(h.noise(11,4,.6),.66,.72),.6),c,(.12,.045,.022))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.040,.010,.006));w=h.mul(worn(h),.5);c=h.mix(w,c,(.60,.40,.24));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.42,.62),Normal=h.bump(h.math('SUBTRACT',b,h.mul(cr,1.2)),.40,.02));h.bs.inputs['Subsurface Weight'].default_value=.12
@material
def gore(h):                                                            # wet, clotted
    a,b=h.noise(1.6,6,.62,dist=1.1),h.noise(5,6,.66);c=h.mix(h.rng(a,.32,.68),(.030,.001,.001),(.200,.004,.003));h.set(Base_Color=c,Roughness=h.rng(b,.35,.7,.08,.30),Coat_Weight=.6,Coat_Roughness=.05,Normal=h.bump(h.add(a,h.mul(b,.4)),.55,.05))
def bloodied(m,much=.5,wet=.6,seed=0.0):
    """Blood on a thing that is already made: thrown at it, run down it, dried brown at its edges and thick in its corners. m: the M it was made with; much 0..1."""
    p=m.bs.inputs
    def was(k):
        i=p[k]
        if i.is_linked:return i.links[0].from_socket
        v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
    big=m.noise(.55+seed*.013,5,.62,dist=1.3);run=m.noise(1.5+seed*.01,5,.6,stretch=(1.9,1.9,.16),dist=.5);spot=m.noise(4.2+seed*.02,3,.5);t=.70-.24*much
    k=m.most(m.rng(m.add(m.mul(big,.62),m.mul(run,.42)),t,t+.028),m.mul(m.rng(spot,.735-.06*much,.75-.06*much),.95));k=m.most(k,m.mul(grime(m),m.rng(big,.60-.2*much,.72-.2*much)));edge=m.mul(k,m.inv(m.rng(m.add(m.mul(big,.62),m.mul(run,.42)),t+.02,t+.075)))
    c=m.mix(m.mul(edge,.75),m.mix(m.rng(run,.35,.7),(.050,.002,.001),(.170,.005,.003)),(.042,.009,.004));m.set(Base_Color=m.mix(m.mul(k,.94),was('Base Color'),c),Metallic=m.mul(was('Metallic'),m.inv(k)),Roughness=m.mix_(k,was('Roughness'),m.mix_(edge,.42-.34*wet,.60)))
    n=p['Normal'].links[0].from_socket if p['Normal'].is_linked else None;m.set(Normal=m.bump(k,.45,.012,n));return m
@material
def grave_bone(h):                                                      # bone that was in the ground: tea-brown, black in every hole, yellow-white where hands go
    a,b=h.noise(1.3,7,.62),h.noise(7,5,.66,stretch=(1,1,.35));c=h.mix(h.rng(a,.3,.7),(.235,.150,.075),(.52,.40,.245));c=h.mix(h.mul(h.rng(b,.56,.72),.55),c,(.150,.080,.034));g=grime(h);c=h.mix(h.mul(g,.95),c,(.018,.009,.005));w=h.mul(worn(h),.75);c=h.mix(w,c,(.76,.66,.48))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,h.rng(b,.3,.7,.46,.64),.34),Normal=h.bump(b,.28,.012));h.bs.inputs['Subsurface Weight'].default_value=.08
@material
def crypt_iron(h):                                                      # grey-black iron, pitted, foxed with rust in its corners, bright on its edges
    a,b=h.noise(1.7,7,.63),h.noise(9,5,.7);c=h.mix(h.rng(a,.3,.7),(.030,.031,.034),(.085,.086,.090));rust=h.mul(h.rng(h.noise(2.2,6,.66,dist=.7),.52,.68),.65);c=h.mix(rust,c,(.105,.033,.012));g=grime(h);c=h.mix(h.mul(g,.8),c,(.030,.011,.005));w=h.mul(worn(h),.95);c=h.mix(w,c,(.40,.40,.41))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(rust,.9),h.mul(g,.7))),Roughness=h.mix_(w,h.rng(b,.3,.7,.40,.60),.25),Normal=h.bump(b,.30,.012))
@material
def oxblood_glaze(h):                                                   # the glazed clay of its electric things
    a=h.noise(1.2,5,.6);c=h.mix(h.rng(a,.3,.7),(.095,.020,.012),(.175,.045,.024));g=grime(h);c=h.mix(h.mul(g,.85),c,(.010,.005,.004));w=h.mul(worn(h),.45);c=h.mix(w,c,(.34,.17,.11));h.set(Base_Color=c,Roughness=.20,Coat_Weight=.8,Coat_Roughness=.06,Normal=h.bump(h.noise(5,4,.6),.06,.02))
@material
def hemp(h):                                                            # rope, hairy
    a,b=h.noise(1.4,5,.6),h.noise(16,4,.7,stretch=(.25,1.6,1.6));c=h.mix(h.rng(b,.3,.7),(.100,.052,.020),(.38,.235,.110));g=grime(h);c=h.mix(h.mul(g,.9),c,(.022,.010,.004));h.set(Base_Color=c,Roughness=.88,Normal=h.bump(b,.6,.02),Sheen_Weight=.3)
def blood_gem():                                                        # a drop that set hard: black in its middle, lit where the light gets through at the rim, a cloud in it
    h=M('blood_gem');a=h.noise(2.0,4,.6);f=h.n('ShaderNodeLayerWeight',i_Blend=.42).outputs['Facing'];c=h.mix(h.rng(h.add(f,h.mul(a,.55)),.42,.95),(.050,.000,.001),(.62,.014,.010));h.set(Base_Color=c,Roughness=.04,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=.30);return h.m
LIB.update(blood_gem=blood_gem)
@material
def spray_tin(h):                                                       # its spray can: tin plate gone grey, blue-violet paint left in the lee of every rib, rust at the seams
    a,b=h.noise(1.5,7,.63),h.noise(7,5,.7);p=h.rng(h.add(h.mul(a,.75),h.mul(b,.25)),.47,.53);c=h.mix(h.rng(b,.3,.7),(.20,.20,.215),(.33,.33,.345));c=h.mix(p,c,h.mix(h.rng(b,.3,.7),(.040,.046,.120),(.085,.092,.190)));rust=h.mul(h.rng(h.noise(3.1,6,.68,dist=.8),.56,.66),.8);c=h.mix(rust,c,(.150,.050,.018));g=grime(h);c=h.mix(h.mul(g,.85),c,(.020,.012,.010));w=h.mul(worn(h),.9);c=h.mix(w,c,(.60,.60,.61))
    h.set(Base_Color=c,Metallic=h.mul(h.inv(h.most(p,rust)),.9),Roughness=h.mix_(w,h.mix_(rust,h.rng(b,.3,.7,.30,.44),.80),.22),Normal=h.bump(h.math('SUBTRACT',p,h.mul(rust,.5)),.25,.008))
@material
def candle_red(h):                                                      # red wax, run and set: light goes into it
    a=h.noise(1.6,4,.55);c=h.mix(h.rng(a,.3,.7),(.150,.006,.005),(.330,.018,.012));g=grime(h);c=h.mix(h.mul(g,.8),c,(.040,.003,.003));h.set(Base_Color=c,Roughness=.46,Coat_Weight=.15,Coat_Roughness=.30,Normal=h.bump(h.noise(6,4,.6),.10,.01));h.bs.inputs['Subsurface Weight'].default_value=.35
@material
def tnt_paper(h):                                                       # waxed red paper on a stick of dynamite: scuffed to brown card, damp at its ends
    a,b=h.noise(1.4,6,.62),h.noise(8,5,.7,stretch=(.35,1.2,1.2));c=h.mix(h.rng(a,.3,.7),(.260,.018,.010),(.430,.042,.022));c=h.mix(h.mul(h.rng(b,.56,.70),.7),c,(.150,.022,.012));w=h.mul(worn(h),.8);c=h.mix(w,c,(.44,.24,.13));g=grime(h);c=h.mix(h.mul(g,.9),c,(.028,.006,.004));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.42,.62),Normal=h.bump(b,.35,.012))
@material
def fork_ash(h):                                                        # a farm tool's handle: grey-brown ash, black where hands sweated into it
    g_=h.noise(1.2,7,.66,stretch=(.10,1.6,1.6),dist=.7);ln=h.noise(8,5,.66,stretch=(.04,1.6,1.6));c=h.mix(h.rng(g_,.30,.68),(.085,.034,.016),(.270,.130,.062));c=h.mix(h.mul(h.rng(ln,.55,.70),.7),c,(.030,.013,.007));w=h.mul(worn(h),.6);c=h.mix(w,c,(.42,.27,.155));g=grime(h);c=h.mix(h.mul(g,.85),c,(.016,.007,.004));h.set(Base_Color=c,Roughness=h.rng(g_,.3,.7,.66,.46),Normal=h.bump(ln,.40,.015))
@material
def doll_sack(h):                                                       # the doll's skin: coarse sacking stuffed too full, tea brown, something soaked through it
    a,b=h.noise(1.1,5,.6),h.noise(3.4,5,.64,dist=.6);t=h.math('MULTIPLY',h.math('SINE',h.mul(h.xyz()[0],62.0)),h.math('SINE',h.mul(h.xyz()[2],62.0)));c=h.mix(h.rng(a,.3,.7),(.235,.115,.052),(.430,.250,.130));c=h.mix(h.mul(h.rng(t,-.5,.5),.30),c,(.120,.055,.024));c=h.mix(h.mul(h.rng(b,.57,.70),.75),c,(.115,.022,.012));g=grime(h);c=h.mix(h.mul(g,.85),c,(.026,.011,.006));h.set(Base_Color=c,Roughness=.86,Normal=h.bump(h.add(h.mul(t,.5),b),.45,.012),Sheen_Weight=.25)
def burning(name,core,rim,power):                                       # a thing that is only light
    h=M(name);f=h.n('ShaderNodeLayerWeight',i_Blend=.40);c=h.mix(h.rng(f.outputs['Facing'],.10,.75),core,rim);h.set(Base_Color=rim,Roughness=.5,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(taper_flame=lambda:burning('taper_flame',(1.0,.42,.050),(1.0,.11,.006),1.0),arc_light=lambda:burning('arc_light',(.22,.56,1.0),(.03,.20,1.0),1.3),beast_red=lambda:burning('beast_red',(.90,.018,.008),(.30,.001,.002),.45))
