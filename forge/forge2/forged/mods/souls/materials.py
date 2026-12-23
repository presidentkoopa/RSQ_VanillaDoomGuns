# The Golden Souls' own surfaces, both games: toys, sweets, and gold that is warm to the touch. Bright, thick, soft-edged; the wear is a child's, not a war's.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def soul_gold(h):                                                       # not metal so much as sunshine that set: orange in every fold, lit a little from inside, dimpled as if poured
    a,b=h.noise(.9,4,.5,dist=.6),h.noise(2.6,3,.5);deep=h.most(h.rng(h.ao(.8,8),.86,.35),h.rng(h.bend,-.05,-.35));c=h.mix(h.rng(a,.32,.68),(.95,.46,.030),(1.0,.66,.090));c=h.mix(h.mul(deep,.92),c,(.620,.130,.004));c=h.mix(h.rng(h.bend,.12,.55,0,.7),c,(1.0,.90,.42))
    h.set(Base_Color=c,Metallic=.78,Roughness=h.rng(b,.3,.7,.20,.32),Coat_Weight=.6,Coat_Roughness=.08,Emission_Color=h.mix(deep,(1.0,.56,.06),(1.0,.18,.01)),Emission_Strength=.13,Normal=h.bump(b,.30,.05))
def toy(name,colour,deep=None,shine=.13):                               # moulded, thick, dipped twice: a seam of light round it, scuffs at the corners where it was dropped, never chipped to metal
    h=M(name);deep=deep or tuple(x*.50 for x in colour);a,b=h.noise(.6,4,.5),h.noise(5.0,6,.6);f=h.n('ShaderNodeLayerWeight',i_Blend=.32).outputs[1];c=h.mix(h.rng(a,.3,.7,0,.35),colour,deep);c=h.mix(h.mul(h.rng(h.ao(.8,8),.80,.28),.80),c,tuple(x*.30 for x in deep));c=h.mix(h.mul(f,.30),c,tuple(min(1,x*1.4+.10) for x in colour))
    s=h.mul(h.mul(h.rng(h.bend,.22,.62),h.rng(b,.44,.62)),.62);c=h.mix(s,c,tuple(min(1,x*.55+.40) for x in colour));sc=h.mul(h.rng(h.noise(2.0,3,.6,stretch=(.12,2.0,9.0)),.665,.69),h.rng(a,.46,.60));c=h.mix(h.mul(sc,.25),c,tuple(min(1,x*.6+.30) for x in colour));h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(shine,h.mul(h.most(s,sc),.32)),Coat_Weight=.9,Coat_Roughness=.05,Normal=h.bump(h.noise(1.4,3,.5),.05,.03,h.bump(sc,.06,.003)))
    h.bs.inputs['Subsurface Weight'].default_value=.10;return h.m
LIB.update(toy_red=lambda:toy('toy_red',(.720,.012,.012),(.330,.002,.012)),toy_blue=lambda:toy('toy_blue',(.012,.110,.720),(.010,.020,.330)),toy_green=lambda:toy('toy_green',(.030,.460,.030),(.004,.160,.040)),toy_yellow=lambda:toy('toy_yellow',(1.0,.560,.012),(.760,.200,.004)))
LIB.update(toy_violet=lambda:toy('toy_violet',(.210,.018,.360),(.070,.004,.170),.10),toy_white=lambda:toy('toy_white',(.86,.84,.78),(.60,.52,.46)),toy_pink=lambda:toy('toy_pink',(.930,.190,.360),(.560,.040,.180)),piano_black=lambda:toy('piano_black',(.012,.011,.014),(.004,.003,.006),.05))
@material
def candy_stripe(h):                                                    # tent and stick of rock: red and white going round on the slant, a sugar crust
    x,y,z=h.xyz();w=h.add(h.mul(h.add(x,h.mul(y,.6)),1.15),h.add(h.mul(z,1.75),h.mul(h.noise(1.2,3,.5),.16)));s=h.math('SINE',h.mul(w,2.9));c=h.mix(h.rng(s,-.10,.10),(.88,.84,.78),(.780,.006,.035));c=h.mix(h.mul(h.rng(h.ao(.7,6),.80,.30),.6),c,(.340,.020,.045));g=h.noise(26,3,.6)
    h.set(Base_Color=c,Roughness=.20,Coat_Weight=.7,Coat_Roughness=.10,Normal=h.bump(h.rng(g,.45,.7),.16,.006,h.bump(h.rng(s,-.25,.25),.15,.02)));h.bs.inputs['Subsurface Weight'].default_value=.18
@material
def star_jar(h):                                                        # the bottle of star dust: night in a jar, gold in it that will not settle
    v=h.n('ShaderNodeTexVoronoi',i_Scale=7.5);h.L(h.co,v.inputs[0]);u=h.n('ShaderNodeTexVoronoi',i_Scale=2.6);h.L(h.co,u.inputs[0]);sw=h.noise(.9,6,.62,dist=2.8);band=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',sw,.5)),.11,.0);tw=h.mul(h.rng(v.outputs[0],.120,.030),h.rng(band,.05,.55,.12,1.0));big=h.rng(u.outputs[0],.085,.030);p=h.most(tw,big)
    c=h.mix(h.rng(sw,.30,.70),(.020,.004,.090),(.150,.020,.330));c=h.mix(h.mul(band,.45),c,(.420,.110,.500));c=h.mix(p,c,(1.0,.74,.20));h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=h.mix(p,c,(1.0,.70,.22)),Emission_Strength=h.add(h.mul(p,2.6),h.mul(band,.35)))
@material
def rainbow_glass(h):                                                   # what the rail bow is loaded with: seven colours in order, bottom to top, all of them on
    x,y,z=h.xyz();r_=h.n('ShaderNodeValToRGB');e=r_.color_ramp.elements;w=h.math('FRACT',h.add(h.mul(z,.36),h.add(h.mul(x,.05),h.mul(h.noise(.8,3,.5,dist=.6),.10))));cols=((0,(.95,.010,.020)),(.17,(1.0,.230,.004)),(.33,(1.0,.72,.010)),(.50,(.050,.72,.045)),(.66,(.010,.42,.90)),(.82,(.050,.060,.85)),(1.0,(.55,.020,.70)))
    for i,(p,c) in enumerate(cols):
        k=e[0] if i==0 else e[-1] if i==len(cols)-1 else e.new(p);k.position=p;k.color=(*c,1)
    h.L(w,r_.inputs[0]);c=r_.outputs[0];d=h.rng(h.ao(.7,6),.85,.35);c=h.mix(h.mul(d,.45),c,(.030,.010,.050));h.set(Base_Color=c,Roughness=.07,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=.42,Normal=h.bump(h.noise(1.2,3,.5),.10,.03))
@material
def wafer(h):                                                           # baked: pale gold, browned at the edges, airy, crumbs
    a,b=h.noise(1.2,6,.62),h.noise(9,5,.68);v=h.rng(h.noise(13,3,.55),.60,.68);c=h.mix(h.rng(a,.3,.7),(.520,.270,.080),(.780,.520,.220));c=h.mix(h.mul(h.rng(h.bend,.05,.45),.75),c,(.330,.120,.028));c=h.mix(h.mul(v,.70),c,(.250,.100,.026));g=grime(h);c=h.mix(h.mul(g,.65),c,(.200,.070,.018));h.set(Base_Color=c,Roughness=.82,Normal=h.bump(h.math('SUBTRACT',b,v),.55,.016));h.bs.inputs['Subsurface Weight'].default_value=.10
def icing(name,colour,shade):                                           # piped on, still a little wet
    h=M(name);a=h.noise(1.6,4,.5);c=h.mix(h.rng(a,.3,.7),shade,colour);c=h.mix(h.mul(h.rng(h.ao(.6,8),.80,.30),.75),c,tuple(x*.50 for x in shade));h.set(Base_Color=c,Roughness=.26,Coat_Weight=.6,Coat_Roughness=.12,Normal=h.bump(h.noise(3.0,4,.55),.12,.02));h.bs.inputs['Subsurface Weight'].default_value=.35;return h.m
LIB.update(icing=lambda:icing('icing',(.92,.88,.84),(.80,.68,.70)),pink_icing=lambda:icing('pink_icing',(.95,.42,.52),(.82,.22,.38)),chocolate=lambda:icing('chocolate',(.110,.036,.013),(.055,.015,.006)))
@material
def brushed_sky(h):                                                     # the painted level: a night put on in short thick strokes that go round and round, straw yellow where a light is
    w1=h.noise(.42,2,.4,dist=3.2);w2=h.noise(1.3,3,.5,dist=1.6);st=h.math('SINE',h.add(h.mul(w1,58),h.mul(w2,9)));fine=h.noise(11,4,.65,stretch=(.6,1.2,1.2));pick=h.noise(.75,3,.5,dist=1.0);c=h.mix(h.rng(st,-.7,.7),(.010,.030,.130),(.060,.200,.420));c=h.mix(h.mul(h.rng(fine,.48,.62),.45),c,(.230,.480,.560));l=h.rng(pick,.55,.64);y=h.mix(h.rng(st,-.6,.6),(.620,.330,.020),(.960,.800,.280));c=h.mix(l,c,y)
    g=grime(h);c=h.mix(h.mul(g,.7),c,(.006,.010,.035));h.set(Base_Color=c,Roughness=.38,Coat_Weight=.35,Coat_Roughness=.25,Normal=h.bump(h.add(h.rng(st,-1,1),h.mul(fine,.55)),.70,.030))
def plush(name,colour,deep):                                            # a loved bear: short nap, bald where it gets carried
    h=M(name);a,b,n=h.noise(1.0,5,.6),h.noise(30,3,.62),h.noise(6.5,5,.66,dist=.8);c=h.mix(h.rng(n,.32,.68),deep,colour);bald=h.mul(h.rng(a,.56,.70),h.rng(h.bend,.02,.30));c=h.mix(h.mul(bald,.55),c,tuple(min(1,x*.7+.18) for x in colour));g=grime(h);c=h.mix(h.mul(g,.8),c,tuple(x*.35 for x in deep));h.set(Base_Color=c,Roughness=.95,Sheen_Weight=.9,Sheen_Roughness=.45,Sheen_Tint=(*[min(1,x*1.7+.12) for x in colour],1),Normal=h.bump(h.add(b,h.mul(n,.8)),.85,.030));return h.m
LIB.update(bear_plush=lambda:plush('bear_plush',(.300,.130,.045),(.120,.045,.014)),bear_cream=lambda:plush('bear_cream',(.780,.640,.430),(.480,.340,.190)))
def bulb():
    h=M('bulb');f=h.n('ShaderNodeLayerWeight',i_Blend=.4).outputs[1];h.set(Base_Color=(1.0,.70,.30),Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=h.mix(f,(1.0,.80,.40),(1.0,.36,.05)),Emission_Strength=1.3);return h.m
LIB.update(bulb=bulb)
def lit_star():
    h=M('lit_star');f=h.n('ShaderNodeLayerWeight',i_Blend=.5).outputs[1];h.set(Base_Color=(1.0,.50,.04),Roughness=.12,Coat_Weight=1.0,Coat_Roughness=.04,Emission_Color=h.mix(f,(1.0,.52,.06),(1.0,.22,.01)),Emission_Strength=.55);return h.m
def glass_pink():                                                       # the sundae's glass: pressed, tinted, thick at its foot
    h=M('glass_pink');f=h.n('ShaderNodeLayerWeight',i_Blend=.5).outputs[1];c=h.mix(f,(.92,.60,.66),(.40,.10,.20));h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=(.90,.35,.45),Emission_Strength=.10);return h.m
LIB.update(lit_star=lit_star,glass_pink=glass_pink)
