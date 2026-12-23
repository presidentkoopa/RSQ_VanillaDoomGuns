# Combined Arms' own surfaces: a console game's armoury. Blue domes, white enamel armour, powder blue lacquer, tan moulded gun, hot orange barrels, a crate, and the blue glass its counters live behind.
# Its one trick: where two shades meet they do not blend, they dither, a chessboard of dots, as every picture of it does (CADCL2, the helmets, the menus).
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def dots(h,t,step=13.0,soft=.16):
    """A smooth 0..1 made into flat steps with a chessboard of dots at each: .0, dots, 1."""
    k=h.n('ShaderNodeTexChecker',i_Scale=step);h.L(h.co,k.inputs[0]);k.inputs[1].default_value=(1,1,1,1);k.inputs[2].default_value=(0,0,0,1);return h.rng(h.add(t,h.mul(h.math('SUBTRACT',k.outputs[0],.5),soft*2)),.49,.51)
def dome(name,deep,mid,light):                                          # a helmet's face: one flat colour, a lighter one dithered in, clear lacquer over it, hair cracks where it was hit
    h=M(name);a=h.noise(.42,2,.4);b=h.noise(.55,2,.4,dist=.3);v=h.n('ShaderNodeTexVoronoi',i_Scale=.95,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);cr=h.mul(h.rng(v.outputs[0],.016,.004),h.rng(h.noise(.6,3,.5),.52,.60))
    c=h.mix(dots(h,h.rng(a,.38,.60)),deep,mid);c=h.mix(dots(h,h.rng(b,.50,.74)),c,light);c=h.mix(h.mul(cr,.85),c,tuple(x*.25 for x in deep));w=h.mul(worn(h),.55);c=h.mix(w,c,tuple(min(1,x*1.5+.12) for x in light))
    h.set(Base_Color=c,Roughness=h.mix_(cr,.10,.55),Coat_Weight=1.0,Coat_Roughness=.03,Metallic=.25,Normal=h.bump(cr,-.5,.02),Emission_Color=c,Emission_Strength=.05);return h.m
LIB.update(visor_blue=lambda:dome('visor_blue',(.006,.010,.36),(.012,.040,.72),(.055,.24,.95)),visor_pink=lambda:dome('visor_pink',(.30,.020,.11),(.62,.070,.26),(.93,.36,.55)))
@material
def monk_white(h):                                                      # the white enamel of its gauntlets and collars: grey dithered into every low place, chipped to black iron
    a,b=h.noise(.7,4,.5),h.noise(6.5,6,.7);c=h.mix(dots(h,h.rng(a,.50,.80),16.0),(.80,.79,.80),(.52,.52,.56));k=h.rng(h.add(h.mul(worn(h),.62),h.mul(h.rng(b,.50,.80),.45)),.60,.63);g=grime(h)
    c=h.mix(h.mul(dots(h,h.mul(g,.95),16.0),.75),c,(.19,.18,.23));c=h.mix(h.mul(h.rng(h.noise(3.0,7,.7),.56,.72),.25),c,(.50,.40,.28));c=h.mix(k,c,(.035,.035,.045))
    h.set(Base_Color=c,Metallic=h.mul(k,.8),Roughness=h.mix_(k,h.rng(a,.3,.7,.20,.32),.45),Coat_Weight=h.mul(h.inv(k),.6),Coat_Roughness=.08,Normal=h.bump(h.inv(k),.6,.012))
@material
def arti_blue(h):                                                       # his guns' powder blue: lacquer over bright metal, silver on every edge
    a,b=h.noise(.6,3,.45),h.noise(7,6,.7);c=h.mix(dots(h,h.rng(a,.36,.60),15.0),(.040,.085,.34),(.115,.215,.62));c=h.mix(h.mul(dots(h,h.rng(a,.62,.84),15.0),.9),c,(.30,.46,.86))
    g=grime(h);c=h.mix(h.mul(dots(h,g,15.0),.75),c,(.012,.018,.070));k=h.rng(h.add(h.mul(worn(h),.85),h.mul(h.rng(b,.52,.80),.30)),.50,.54);c=h.mix(k,c,(.74,.76,.80))
    h.set(Base_Color=c,Metallic=h.mix_(k,.35,1.0),Roughness=h.mix_(k,.24,.18),Coat_Weight=h.mul(h.inv(k),.7),Coat_Roughness=.05,Normal=h.bump(h.inv(k),.5,.010))
@material
def blast_tan(h):                                                       # the big gun's shell: drab moulded plastic over iron, ribbed by its mould, black where it was dropped
    a,p,b=h.noise(.6,5,.6),h.noise(34,2,.5),h.noise(4.5,7,.7);c=h.mix(h.rng(a,.32,.68),(.105,.080,.046),(.225,.180,.105));c=h.mix(h.mul(h.rng(b,.54,.74),.45),c,(.060,.046,.028));g=grime(h);c=h.mix(h.mul(g,.9),c,(.012,.010,.008));w=h.mul(worn(h),.8);c=h.mix(w,c,(.44,.37,.24))
    k=h.rng(h.add(h.mul(worn(h),.6),h.mul(h.rng(h.noise(2.4,6,.7),.5,.8),.5)),.80,.84);c=h.mix(k,c,(.10,.10,.105));h.set(Base_Color=c,Metallic=h.mul(k,.85),Roughness=h.rng(a,.3,.7,.46,.62),Normal=h.bump(p,.28,.006))
@material
def module_orange(h):                                                   # a barrel that has been hot: orange enamel, straw and violet where the heat came through, soot in its slots
    a,b=h.noise(.8,5,.6,dist=.6),h.noise(8,6,.7);heat=h.noise(.5,3,.5,dist=.9);c=h.mix(dots(h,h.rng(a,.34,.62),15.0),(.42,.055,.008),(.86,.180,.020));c=h.mix(h.mul(h.rng(heat,.60,.70),.8),c,(.30,.115,.030));c=h.mix(h.mul(h.rng(heat,.68,.78),.85),c,(.070,.040,.115))
    k=h.rng(h.add(h.mul(worn(h),.80),h.mul(h.rng(b,.50,.80),.38)),.52,.56);c=h.mix(k,c,(.17,.165,.17));g=grime(h);c=h.mix(h.mul(g,.93),c,(.008,.006,.006));h.set(Base_Color=c,Metallic=h.mix_(k,.30,.95),Roughness=h.add(h.mix_(k,.30,.36),h.mul(g,.35)),Coat_Weight=h.mul(h.inv(h.most(k,g)),.45),Coat_Roughness=.10,Normal=h.bump(h.inv(k),.6,.012))
@material
def crate_wood(h):                                                      # what its big guns come in: red-brown boards, coarse, scuffed pale by boots
    g_=h.noise(1.5,7,.66,stretch=(.10,1.5,1.9),dist=.6);ln=h.noise(8,5,.65,stretch=(.05,1.4,1.5));c=h.mix(h.rng(g_,.30,.66),(.085,.022,.010),(.300,.095,.040));c=h.mix(h.mul(h.rng(ln,.52,.70),.85),c,(.026,.008,.004));w=h.mul(worn(h),.85);c=h.mix(w,c,(.52,.26,.13));g=grime(h);c=h.mix(h.mul(g,.85),c,(.012,.005,.003))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(ln,.35,.7,.56,.76),Normal=h.bump(ln,.45,.014))
@material
def hud_glass(h):                                                       # the glass its counters are behind: near-black navy, scan lines alight in it, a bright corner
    z=h.xyz()[2];sc=h.math('FRACT',h.mul(z,7.0));ln=h.mul(h.rng(sc,.30,.42),h.rng(sc,.98,.86));a=h.noise(.7,3,.5);gl=h.mul(ln,h.rng(a,.30,.72,.25,1.0));c=h.mix(ln,(.002,.004,.018),(.004,.022,.105));w=h.mul(worn(h),.8);c=h.mix(w,c,(.30,.44,.60))
    h.set(Base_Color=c,Roughness=.07,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=h.mix(h.rng(a,.4,.7),(.010,.090,.55),(.020,.40,.85)),Emission_Strength=h.mul(gl,.55))
@material
def gunmetal(h):                                                        # everything black on every gun it has: iron, a cold dithered light down it, rubbed to steel
    a,b=h.noise(.8,4,.5),h.noise(9,6,.7);c=h.mix(dots(h,h.rng(a,.44,.72),16.0),(.026,.027,.031),(.075,.078,.088));k=h.rng(h.add(h.mul(worn(h),.95),h.mul(h.rng(b,.5,.8),.30)),.45,.62);c=h.mix(k,c,(.42,.43,.46));g=grime(h);c=h.mix(h.mul(g,.85),c,(.007,.007,.009))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.mix_(k,h.rng(b,.3,.7,.36,.50),.22),Normal=h.bump(b,.10,.008))
def lit(name,colour,power,deep=None):                                   # a thing that is alight: a hot heart that moves about in it, deep colour where it turns away or folds
    h=M(name);deep=deep or tuple(x*.35 for x in colour);f=h.n('ShaderNodeLayerWeight',i_Blend=.55);a=h.noise(.9,4,.5,dist=1.2);k=h.add(h.mul(f.outputs['Facing'],1.1),h.mul(h.rng(a,.34,.66,1.0,0.0),.55));c=h.mix(h.rng(k,.15,1.05),colour,deep);g=grime(h);c=h.mix(h.mul(g,.6),c,tuple(x*.4 for x in deep))
    h.set(Base_Color=c,Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=h.mul(h.rng(k,.15,1.05,1.0,.25),power));return h.m
LIB.update(cell_green=lambda:lit('cell_green',(.35,.95,.05),.42,(.04,.30,.01)),hot_red=lambda:lit('hot_red',(1.0,.075,.020),.60,(.42,.010,.006)),spark=lambda:lit('spark',(.42,.80,1.0),.85,(.03,.22,1.0)))
LIB.update(wick_flame=lambda:lit('wick_flame',(1.0,.74,.26),1.3,(1.0,.22,.015)))
@material
def warn_yellow(h):b=h.noise(6,6,.7);k=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.5,.8),.35)),.50,.54);a=h.noise(.8,4,.5);c=h.mix(dots(h,h.rng(a,.45,.70),16.0),(.86,.46,.020),(.95,.62,.06));c=h.mix(k,c,(.030,.030,.034));h.set(Base_Color=c,Roughness=.36,Coat_Weight=.4,Coat_Roughness=.1,Normal=h.bump(h.inv(k),.4,.008))
