# GMOTA's own surfaces: a hero's game drawn in few bright colours. Clean, hard-edged, every metal running from white to deep blue, every gem lit. Hardly any dirt: things here shine.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def heroic(name,dark,mid,light,edge,metal,rough,sky=(.55,.62,1.0),coat=.0,ink=(.004,.004,.012),depth=.55):
    """How this mod paints any metal: the under side dark, the middle its colour, the top pale, a bright line on every edge, ink in every corner."""
    h=M(name);q=h.n('ShaderNodeSeparateXYZ');h.L(h.n('ShaderNodeNewGeometry').outputs['Normal'],q.inputs[0]);a=h.noise(.9,4,.5);t=h.add(h.mul(q.outputs[2],.5),h.add(.5,h.mul(h.math('SUBTRACT',a,.5),.35)))
    c=h.mix(h.rng(t,.18,.52),dark,mid);c=h.mix(h.rng(t,.56,.88),c,light);c=h.mix(h.mul(h.rng(q.outputs[2],-.25,-.85),.22),c,sky);w=h.rng(h.bend,.10,.38);c=h.mix(h.mul(w,.85),c,edge);g=h.most(h.rng(h.bend,-.05,-.26),h.mul(grime(h),.85));c=h.mix(h.mul(g,.95),c,ink)
    n=h.noise(6,5,.6);h.set(Base_Color=c,Metallic=h.math('SUBTRACT',metal,h.mul(g,.5*metal)),Roughness=h.add(h.rng(a,.3,.7,rough,rough+.10),h.mul(g,.3)),Normal=h.bump(n,.05,.006),Coat_Weight=coat,Coat_Roughness=.05);return h.m
LIB.update(hero_silver=lambda:heroic('hero_silver',(.070,.090,.200),(.42,.47,.62),(.90,.94,1.0),(1.0,1.0,1.0),1.0,.12))
LIB.update(treasure_gold=lambda:heroic('treasure_gold',(.240,.085,.010),(.78,.46,.060),(1.0,.86,.28),(1.0,.96,.62),1.0,.16,(.80,.35,.10),ink=(.030,.008,.002)))
LIB.update(knight_purple=lambda:heroic('knight_purple',(.030,.010,.090),(.170,.075,.340),(.44,.30,.66),(.74,.64,.92),.55,.22,(.30,.20,.75),.6))
LIB.update(slayer_green=lambda:heroic('slayer_green',(.004,.035,.006),(.022,.165,.022),(.110,.40,.060),(.48,.70,.32),.30,.26,(.05,.25,.15),.6))
LIB.update(wyrm_iron=lambda:heroic('wyrm_iron',(.012,.012,.016),(.090,.092,.100),(.36,.37,.40),(.72,.74,.80),.95,.24,(.14,.16,.30)))
LIB.update(chest_red=lambda:heroic('chest_red',(.090,.004,.004),(.42,.022,.008),(.60,.042,.012),(.95,.20,.07),.10,.24,(.30,.03,.10),.7))
LIB.update(arcane_blue=lambda:heroic('arcane_blue',(.004,.010,.090),(.012,.075,.42),(.020,.150,.74),(.14,.42,1.0),.35,.20,(.10,.10,.70),.7))
LIB.update(bomb_black=lambda:heroic('bomb_black',(.003,.003,.008),(.014,.014,.024),(.085,.090,.130),(.40,.42,.55),.35,.10,(.05,.06,.20),.8))
@material
def saddle_tan(h):                                                      # grips, straps, the hunter's sleeves: orange-brown leather, pale where it is rubbed
    a,b=h.noise(1.0,6,.62),h.noise(8,6,.7);c=h.mix(h.rng(a,.3,.7),(.165,.058,.016),(.400,.170,.055));c=h.mix(h.mul(h.rng(b,.56,.72),.45),c,(.085,.026,.008));w=h.mul(worn(h),.8);c=h.mix(w,c,(.66,.36,.15));g=grime(h);c=h.mix(h.mul(g,.9),c,(.016,.005,.002));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.40,.60),Normal=h.bump(b,.35,.012))
def cut_gem(name,deep,lit,flash,power=.22):
    """A gem in this game is lit from inside, and every face of it a different shade."""
    h=M(name);v=h.n('ShaderNodeTexVoronoi',i_Scale=1.5);h.L(h.co,v.inputs[0]);p=h.rgb(v.outputs['Color'])[0];g=h.n('ShaderNodeNewGeometry');d=h.n('ShaderNodeVectorMath',operation='DOT_PRODUCT');d.inputs[1].default_value=(.42,-.35,.84);h.L(g.outputs['Normal'],d.inputs[0]);t=h.add(h.mul(d.outputs['Value'],.42),h.add(.42,h.mul(p,.22)))
    c=h.mix(h.rng(t,.10,.55),deep,lit);c=h.mix(h.rng(t,.66,.98),c,flash);w=h.rng(h.bend,.12,.40);c=h.mix(h.mul(w,.7),c,flash);h.set(Base_Color=c,Roughness=.03,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=c,Emission_Strength=power);h.bs.inputs['Specular IOR Level'].default_value=.9;return h.m
LIB.update(hero_sapphire=lambda:cut_gem('hero_sapphire',(.004,.020,.30),(.010,.120,.90),(.32,.60,1.0)),hero_ruby=lambda:cut_gem('hero_ruby',(.16,.002,.006),(.85,.010,.010),(1.0,.34,.24)),hero_topaz=lambda:cut_gem('hero_topaz',(.20,.050,.004),(.88,.36,.020),(1.0,.80,.32),.18))
LIB.update(arcane_glass=lambda:cut_gem('arcane_glass',(.10,.16,.30),(.42,.60,.85),(.92,.97,1.0),.05))
def fire(name,root,mid,tip,power):
    """Flames in three flat colours, as they are drawn here."""
    h=M(name);q=h.n('ShaderNodeTexCoord');s=h.n('ShaderNodeSeparateXYZ');h.L(q.outputs['Generated'],s.inputs[0]);t=h.add(s.outputs[2],h.mul(h.math('SUBTRACT',h.noise(1.4,3,.5,dist=.8),.5),.35));c=h.mix(h.rng(t,.28,.36),root,mid);c=h.mix(h.rng(t,.62,.70),c,tip);h.set(Base_Color=c,Roughness=.5,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(spirit_flame=lambda:fire('spirit_flame',(.90,.97,1.0),(.08,.36,1.0),(.012,.045,.80),.85),magma=lambda:fire('magma',(1.0,.72,.14),(1.0,.22,.010),(.70,.020,.002),.9))
@material
def mimic_fur(h):                                                       # the thing inside the chest: blue, wet, short-haired
    b=h.noise(11,5,.7,stretch=(1.6,1.6,.35),dist=.6);a=h.noise(1.2,5,.6);c=h.mix(h.rng(b,.3,.7),(.006,.016,.120),(.030,.120,.52));c=h.mix(h.mul(h.rng(a,.55,.75),.4),c,(.09,.030,.32));w=h.rng(h.bend,.05,.35);c=h.mix(h.mul(w,.5),c,(.16,.38,.90));g=grime(h);c=h.mix(h.mul(g,.9),c,(.002,.003,.020));h.set(Base_Color=c,Roughness=.42,Normal=h.bump(b,.7,.025),Sheen_Weight=.6,Sheen_Tint=(.3,.5,1.0,1))
@material
def candle_white(h):                                                    # wax: lit through, dripped
    a=h.noise(1.4,5,.6);c=h.mix(h.rng(a,.3,.7),(.74,.70,.64),(.92,.90,.86));g=grime(h);c=h.mix(h.mul(g,.8),c,(.34,.20,.16));h.set(Base_Color=c,Roughness=.36,Coat_Weight=.3,Normal=h.bump(a,.12,.02),Emission_Color=(1.0,.72,.45),Emission_Strength=.06);h.bs.inputs['Subsurface Weight'].default_value=.35
def food(name,dark,light,speck,rough,coat=.3,spots=(.60,.70)):
    """What heals you."""
    h=M(name);a,b=h.noise(1.1,5,.6),h.noise(6,5,.68);c=h.mix(h.rng(a,.3,.7),dark,light);c=h.mix(h.mul(h.rng(b,*spots),.8),c,speck);g=grime(h);c=h.mix(h.mul(g,.7),c,tuple(x*.25 for x in dark));h.set(Base_Color=c,Roughness=rough,Coat_Weight=coat,Coat_Roughness=.15,Normal=h.bump(b,.3,.015));h.bs.inputs['Subsurface Weight'].default_value=.12;return h.m
LIB.update(bun=lambda:food('bun',(.48,.17,.025),(.82,.42,.085),(.90,.62,.26),.34),patty=lambda:food('patty',(.065,.020,.008),(.170,.060,.022),(.30,.12,.045),.55),greens=lambda:food('greens',(.040,.22,.010),(.150,.52,.040),(.40,.75,.16),.40),cheese=lambda:food('cheese',(.80,.40,.020),(.95,.60,.060),(1.0,.72,.16),.30))
