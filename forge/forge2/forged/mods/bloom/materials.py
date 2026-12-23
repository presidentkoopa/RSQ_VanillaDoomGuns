# Bloom's own surfaces: a base that meat is growing through, and everything in it that has been frozen. Nothing here is out of blood/: that game's crypts are its own.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def frozen(m,much=.6,seed=0.0):
    """Rime on a thing that is already made: white where it looks up and on every edge, blue ice in its hollows, the thing itself still seen through it. much 0..1."""
    p=m.bs.inputs
    def was(k):
        i=p[k]
        if i.is_linked:return i.links[0].from_socket
        v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
    q=m.n('ShaderNodeSeparateXYZ');m.L(m.n('ShaderNodeNewGeometry').outputs['Normal'],q.inputs[0]);n=m.noise(1.5+seed*.01,6,.64,dist=.7);f=m.noise(11,5,.72);up=m.rng(m.add(m.mul(q.outputs[2],.34),m.mul(n,1.0)),.86-.42*much,1.02-.42*much);up=m.most(up,m.mul(m.rng(m.bend,.10,.45),.8*much))
    ice=m.mul(m.rng(n,.62-.3*much,.30),.55);c=m.mix(ice,was('Base Color'),(.085,.120,.300));c=m.mix(m.mul(up,.95),c,m.mix(m.rng(f,.3,.7),(.46,.56,.80),(.88,.92,1.0)));o=p['Normal'].links[0].from_socket if p['Normal'].is_linked else None
    m.set(Base_Color=c,Metallic=m.mul(was('Metallic'),m.inv(m.most(up,ice))),Roughness=m.mix_(up,m.mix_(ice,was('Roughness'),.08),.62),Coat_Weight=m.mul(m.inv(up),.7*much),Coat_Roughness=.05,Normal=m.bump(m.mul(m.add(m.mul(f,.5),.5),up),.8,.03,o));return m
bloodied=lambda m,much=.5,wet=0,seed=0.0:frozen(m,much,seed)              # (sheet.py's word for "make it filthy": here it freezes)
@material
def graft_meat(h):                                                      # what is under the walls: raw, pulled in cords, fat between, wet
    a,b=h.noise(1.0,6,.62,dist=1.6),h.noise(2.6,6,.66,stretch=(.45,1.5,1.5),dist=1.2);k=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',b,.5)),.045,.0);c=h.mix(h.rng(a,.3,.7),(.135,.026,.020),(.375,.105,.070));c=h.mix(h.mul(h.rng(b,.54,.70),.7),c,(.56,.305,.205));c=h.mix(h.mul(k,.85),c,(.045,.005,.006))
    g=grime(h);c=h.mix(h.mul(g,.92),c,(.022,.002,.003));w=h.mul(worn(h),.5);c=h.mix(w,c,(.66,.40,.28));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.16,.40),Coat_Weight=.5,Coat_Roughness=.10,Normal=h.bump(h.math('SUBTRACT',b,h.mul(k,.8)),.65,.035));h.bs.inputs['Subsurface Weight'].default_value=.14
@material
def sick_hide(h):                                                       # the crossbreeds' skin: yellow-brown, warted, grey-green in its folds
    a=h.noise(1.1,6,.62);v=h.n('ShaderNodeTexVoronoi',i_Scale=5.5);h.L(h.co,v.inputs[0]);k=h.rng(v.outputs['Distance'],.42,.05);c=h.mix(h.rng(a,.3,.7),(.120,.072,.030),(.350,.235,.115));c=h.mix(h.mul(k,.55),c,(.46,.33,.19));g=grime(h);c=h.mix(h.mul(g,.9),c,(.022,.026,.010));w=h.mul(worn(h),.6);c=h.mix(w,c,(.55,.43,.27))
    h.set(Base_Color=c,Roughness=h.rng(a,.3,.7,.38,.58),Normal=h.bump(h.math('POWER',k,2.0),.7,.03));h.bs.inputs['Subsurface Weight'].default_value=.08
@material
def door_tooth(h):                                                      # teeth as long as a hand, brown at the gum, chipped, never cleaned
    a,b=h.noise(1.6,6,.62),h.noise(5,6,.68,stretch=(1.6,1.6,.22));c=h.mix(h.rng(b,.3,.7),(.330,.185,.070),(.690,.520,.290));c=h.mix(h.mul(h.rng(a,.50,.68),.6),c,(.175,.080,.026));g=grime(h);c=h.mix(h.mul(g,.95),c,(.050,.012,.006));w=h.mul(worn(h),.8);c=h.mix(w,c,(.86,.76,.54));h.set(Base_Color=c,Roughness=h.mix_(w,.34,.18),Coat_Weight=.35,Coat_Roughness=.12,Normal=h.bump(b,.28,.014))
    h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def base_plate(h):                                                      # the base: brown-green wall plate, streaked, paint going, rust following it
    a,b=h.noise(.7,6,.62),h.noise(5,6,.7);st=h.noise(2.6,5,.64,stretch=(2.0,2.0,.10));c=h.mix(h.rng(a,.3,.7),(.078,.082,.050),(.180,.168,.110));c=h.mix(h.mul(h.rng(st,.48,.70),.6),c,(.045,.026,.013));k=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.50,.78),.5)),.46,.54);c=h.mix(k,c,h.mix(h.rng(b,.4,.7),(.150,.052,.018),(.30,.28,.25)));g=grime(h);c=h.mix(h.mul(g,.9),c,(.012,.011,.006))
    h.set(Base_Color=c,Metallic=h.mul(k,.55),Roughness=h.mix_(k,.55,.46),Normal=h.bump(h.inv(k),.6,.012,h.bump(b,.12,.01)))
@material
def cannon_steel(h):                                                    # the arms that were sewn on: pale turned steel in bands, blued by heat, scummed at every joint
    q=h.xyz();a,b=h.noise(1.0,5,.6,dist=1.0),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),(.26,.265,.275),(.62,.62,.62));c=h.mix(h.mul(h.rng(a,.62,.80),.6),c,(.20,.16,.24));c=h.mix(h.mul(h.rng(b,.58,.74),.5),c,(.115,.075,.045));g=h.most(grime(h),h.rng(h.bend,-.03,-.25));c=h.mix(h.mul(g,.92),c,(.020,.010,.006));w=worn(h);c=h.mix(w,c,(.88,.88,.88))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.6)),Roughness=h.add(h.rng(a,.3,.7,.18,.34),h.mul(g,.35)),Normal=h.bump(b,.12,.006))
@material
def uac_black(h):                                                       # the three new guns: smooth black-grey casings, faint brown scale, lit from their own gauges
    a,b=h.noise(.9,6,.6),h.noise(6,6,.7);c=h.mix(h.rng(a,.3,.7),(.022,.023,.025),(.060,.061,.064));c=h.mix(h.mul(h.rng(b,.58,.72),.55),c,(.085,.048,.022));w=h.mul(worn(h),.95);c=h.mix(w,c,(.33,.33,.34));g=grime(h);c=h.mix(h.mul(g,.85),c,(.006,.005,.005));h.set(Base_Color=c,Metallic=h.add(.55,h.mul(w,.4)),Roughness=h.mix_(w,h.rng(b,.3,.7,.36,.52),.24),Normal=h.bump(b,.16,.008))
@material
def tank_red(h):                                                        # the fuel bottle: oxide red over iron, cooked black near the valve
    a,b=h.noise(.8,6,.62),h.noise(5,6,.7);c=h.mix(h.rng(a,.3,.7),(.145,.030,.014),(.330,.080,.034));c=h.mix(h.mul(h.rng(a,.55,.75),.7),c,(.026,.014,.010));k=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.52,.78),.45)),.48,.56);c=h.mix(k,c,(.26,.235,.21));g=grime(h);c=h.mix(h.mul(g,.9),c,(.012,.006,.004));h.set(Base_Color=c,Metallic=h.mul(k,.8),Roughness=h.mix_(k,.48,.36),Normal=h.bump(h.inv(k),.6,.010,h.bump(b,.10,.01)))
@material
def mossed_marble(h):                                                   # hell's green marble, veined, with vine on it
    a,b=h.noise(.8,7,.62,dist=2.4),h.noise(5,6,.68);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.0,7,.64,dist=2.2),.5)),.018,.0);c=h.mix(h.rng(a,.3,.7),(.055,.060,.022),(.190,.200,.090));c=h.mix(h.mul(h.rng(b,.55,.72),.5),c,(.29,.29,.16));c=h.mix(h.mul(v,.8),c,(.016,.020,.007));g=grime(h);c=h.mix(h.mul(g,.95),c,(.008,.020,.004));w=h.mul(worn(h),.6);c=h.mix(w,c,(.40,.40,.26))
    h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.34,.56),Normal=h.bump(h.math('SUBTRACT',b,v),.24,.014))
def alive(name,deep,lit,veins,power,rough=.06,scale=1.6):
    """Lit from inside and moving: ice in a vial, slime, an eye, a jar."""
    h=M(name);a=h.noise(scale,5,.62,dist=1.8);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(scale*1.3,6,.62,dist=1.5),.5)),.011,.0);c=h.mix(h.rng(a,.3,.7),deep,lit);e=h.mix(v,c,veins);h.set(Base_Color=c,Roughness=rough,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=e,Emission_Strength=h.mul(h.add(h.rng(a,.3,.75,.08,.45),h.mul(v,.6)),power),Normal=h.bump(a,.12,.03));return h.m
LIB.update(cryo_glow=lambda:alive('cryo_glow',(.004,.075,.130),(.030,.52,.68),(.65,1.0,1.0),1.25),nuke_slime=lambda:alive('nuke_slime',(.004,.050,.004),(.030,.42,.015),(.45,1.0,.15),1.1,.10,1.9),door_eye=lambda:alive('door_eye',(.42,.004,.004),(.82,.030,.016),(1.0,.05,.02),.40,.03,1.0),jar_brine=lambda:alive('jar_brine',(.012,.060,.012),(.060,.205,.040),(.20,.42,.12),.35,.04,.8))
@material
def grey_brain(h):                                                      # what is in the jars, and on top of the hands
    a,b=h.noise(1.4,6,.62),h.noise(6,5,.66);c=h.mix(h.rng(a,.3,.7),(.340,.190,.150),(.560,.390,.310));g=h.most(grime(h),h.rng(h.bend,.02,-.22));c=h.mix(h.mul(g,.9),c,(.130,.012,.014));c=h.mix(h.mul(h.rng(b,.58,.70),.45),c,(.36,.035,.030));h.set(Base_Color=c,Roughness=.20,Coat_Weight=.7,Coat_Roughness=.06,Normal=h.bump(b,.18,.012));h.bs.inputs['Subsurface Weight'].default_value=.18
@material
def pale_skin(h):                                                       # a dead man's hand: white-pink, bruised at the knuckles, blue under the nails
    a,b=h.noise(.9,6,.62),h.noise(9,5,.7);c=h.mix(h.rng(a,.3,.7),(.34,.200,.135),(.62,.430,.320));c=h.mix(h.mul(h.rng(a,.58,.76),.5),c,(.210,.090,.095));w=h.mul(worn(h),.5);c=h.mix(w,c,(.60,.33,.25));g=grime(h);c=h.mix(h.mul(g,.85),c,(.075,.022,.016));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.38,.54),Normal=h.bump(b,.22,.008));h.bs.inputs['Subsurface Weight'].default_value=.18
def frozen_meat():
    m=LIB['graft_meat']();frozen(M.all[-1],.75,3);return m
LIB.update(frozen_meat=frozen_meat)
