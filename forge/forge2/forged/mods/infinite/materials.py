# DOOM Infinite's own surfaces. A run that never ends: green marble with a snake in it, the same marble cursed red, a cold holy place with orange gold, girders under everything, and prizes in glass.
# Guns come in three kinds here: plain, golden (legendary) and dark red (cursed): legend_gold and cursed_steel are for those.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def moss_marble(h):                                                     # green marble that has stood in rain: cloudy, stained brown from the top down, black in every joint
    a,b,s=h.noise(.8,7,.64,dist=1.6),h.noise(6,6,.7),h.noise(1.1,6,.62,stretch=(1.6,1.6,.35),dist=.6);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(.9,6,.6,dist=2.2),.5)),.018,.0);c=h.mix(h.rng(a,.30,.70),(.060,.078,.040),(.225,.250,.140));c=h.mix(h.mul(h.rng(a,.62,.78),.6),c,(.360,.370,.230));c=h.mix(h.mul(h.rng(s,.54,.70),.65),c,(.100,.062,.030));c=h.mix(h.mul(v,.8),c,(.020,.024,.012))
    w=h.mul(worn(h),.65);c=h.mix(w,c,(.46,.47,.33));g=grime(h);c=h.mix(h.mul(g,.9),c,(.010,.013,.006));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.36,.58),Normal=h.bump(h.math('SUBTRACT',b,h.mul(v,1.4)),.28,.014))
@material
def cursed_marble(h):                                                   # the same stone after the curse level goes up: blood red all through, black smoke caught in it
    a,b=h.noise(.8,7,.66,dist=1.9),h.noise(6,6,.7);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.0,7,.62,dist=2.6),.5)),.030,.0);c=h.mix(h.rng(a,.32,.66),(.050,.002,.002),(.400,.008,.006));c=h.mix(h.mul(h.rng(a,.64,.78),.6),c,(.700,.040,.022));c=h.mix(h.mul(v,.92),c,(.010,.001,.001));g=grime(h);c=h.mix(h.mul(g,.9),c,(.008,.001,.001));w=h.mul(worn(h),.55);c=h.mix(w,c,(.85,.16,.10))
    h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.14,.30),Coat_Weight=.5,Coat_Roughness=.08,Normal=h.bump(h.math('SUBTRACT',b,h.mul(v,1.6)),.20,.014),Emission_Color=(.55,.012,.005),Emission_Strength=h.mul(h.rng(a,.58,.80),.28))
@material
def holy_stone(h):                                                      # where the other side lives: pale blue-grey, hammered by somebody patient
    a,b,f=h.noise(1.0,6,.62),h.noise(4.6,7,.74),h.noise(15,4,.7);c=h.mix(h.rng(b,.30,.68),(.165,.195,.225),(.400,.440,.470));c=h.mix(h.mul(h.rng(a,.50,.72),.45),c,(.520,.545,.555));c=h.mix(h.mul(h.rng(f,.60,.74),.6),c,(.070,.085,.105));g=grime(h);c=h.mix(h.mul(g,.85),c,(.022,.024,.030));w=h.mul(worn(h),.7);c=h.mix(w,c,(.68,.70,.70));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.62,.82),Normal=h.bump(h.add(b,h.mul(f,.35)),.60,.022))
@material
def relic_gold(h):                                                      # orange gold beaten thin over wood: every wall of the holy place that is not stone
    a,b=h.noise(1.2,6,.62),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),(.58,.215,.026),(.88,.395,.070));w=h.mul(h.rng(h.bend,.02,.28),h.rng(b,.30,.60,.6,1.0));c=h.mix(w,c,(1.0,.70,.28));g=h.most(grime(h),h.rng(h.bend,-.03,-.30));c=h.mix(h.mul(g,.94),c,(.085,.020,.004));h.set(Base_Color=c,Metallic=.9,Roughness=h.add(h.rng(b,.3,.7,.30,.46),h.mul(g,.3)),Normal=h.bump(b,.28,.014))
@material
def snake_scale(h):                                                     # the endless snake: plates of olive and brown, black between, a wet green light along its back
    v=h.n('ShaderNodeTexVoronoi',i_Scale=5.2,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);w_=h.n('ShaderNodeTexVoronoi',i_Scale=5.2);h.L(h.co,w_.inputs[0]);sp=h.n('ShaderNodeSeparateColor');h.L(w_.outputs[1],sp.inputs[0]);tone=sp.outputs[0];e=h.rng(v.outputs[0],.020,.055);a=h.noise(.8,4,.5)
    c=h.mix(tone,(.050,.066,.026),(.185,.200,.085));c=h.mix(h.mul(h.rng(a,.48,.66),.8),c,h.mix(tone,(.090,.044,.018),(.220,.125,.050)));c=h.mix(h.inv(e),c,(.006,.008,.003));g=grime(h);c=h.mix(h.mul(g,.8),c,(.006,.008,.003));f=h.n('ShaderNodeLayerWeight',i_Blend=.25);c=h.mix(h.mul(h.rng(f.outputs['Facing'],.45,.95),.5),c,(.10,.34,.07))
    h.set(Base_Color=c,Roughness=h.mix_(e,.55,.22),Coat_Weight=h.mul(e,.45),Coat_Roughness=.12,Normal=h.bump(h.rng(v.outputs[0],.0,.11),.85,.035))
@material
def girder(h):                                                          # the works under the arena: brown-black plate, orange rust along each seam, dents
    a,b,r_=h.noise(.8,6,.62),h.noise(7,7,.72),h.noise(1.9,7,.68,dist=.6);c=h.mix(h.rng(a,.3,.7),(.030,.025,.017),(.092,.078,.052));ru=h.mul(h.rng(r_,.52,.66),h.rng(b,.38,.62));c=h.mix(h.mul(ru,.9),c,h.mix(h.rng(b,.3,.7),(.110,.036,.010),(.260,.100,.026)));g=grime(h);c=h.mix(h.mul(g,.85),c,(.045,.017,.006));w=h.mul(worn(h),.85);c=h.mix(w,c,(.28,.26,.22))
    h.set(Base_Color=c,Metallic=h.mul(h.inv(ru),.8),Roughness=h.mix_(ru,h.mix_(w,.50,.32),.82),Normal=h.bump(h.math('SUBTRACT',b,h.mul(ru,.5)),.40,.014))
@material
def black_soul(h):                                                      # polished black stone that shows red where there is nothing red to show
    a=h.noise(.7,4,.5,dist=1.2);f=h.n('ShaderNodeLayerWeight',i_Blend=.30);k=h.rng(f.outputs['Facing'],.30,.95);c=h.mix(h.mul(h.rng(a,.45,.65),k),(.004,.003,.004),(.34,.006,.004));w=h.mul(worn(h),.35);c=h.mix(w,c,(.24,.14,.12));h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=(.8,.012,.004),Emission_Strength=h.mul(h.mul(h.rng(a,.52,.66),k),.5));h.bs.inputs['Specular IOR Level'].default_value=.9
def prize_metal(name,deep,mid,top):                                     # a whole gun turned into one colour: hard bands of light, black where it folds
    h=M(name);a,sw=h.noise(.9,5,.6),h.noise(.6,3,.5,dist=1.6);c=h.mix(h.rng(sw,.40,.52),deep,mid);c=h.mix(h.rng(sw,.58,.68),c,top);w=h.mul(h.rng(h.bend,.03,.30),.9);c=h.mix(w,c,tuple(min(1,x*1.15+.08) for x in top));g=grime(h);c=h.mix(h.mul(g,.94),c,tuple(x*.10 for x in deep));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(a,.3,.7,.16,.30),h.mul(g,.35)),Normal=h.bump(a,.06,.02));return h.m
LIB.update(legend_gold=lambda:prize_metal('legend_gold',(.30,.120,.008),(.72,.36,.030),(1.0,.74,.24)),cursed_steel=lambda:prize_metal('cursed_steel',(.070,.012,.014),(.260,.055,.058),(.62,.26,.26)))
def prize(name,rim,mid,light,power=.18):                                # a power in its bubble: thick bright glass, brightest at the rim
    h=M(name);f=h.n('ShaderNodeLayerWeight',i_Blend=.5);k=f.outputs['Facing'];a=h.noise(1.2,4,.5,dist=1.0);c=h.mix(h.rng(k,.10,.55),mid,rim);c=h.mix(h.rng(k,.62,.90),c,light);c=h.mix(h.mul(h.rng(a,.55,.72),.35),c,light);h.set(Base_Color=c,Roughness=.04,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(prize_green=lambda:prize('prize_green',(.120,.42,.004),(.24,.66,.030),(.62,1.0,.22)),prize_red=lambda:prize('prize_red',(.24,.002,.008),(.62,.010,.016),(1.0,.28,.22)),neon=lambda:prize('neon',(.70,.008,.006),(1.0,.035,.018),(1.0,.36,.22),.42),wave_green=lambda:prize('wave_green',(.012,.42,.03),(.04,.86,.08),(.50,1.0,.45),.34))
@material
def shop_white(h):a,b=h.noise(1.0,5,.6),h.noise(9,5,.7);c=h.mix(h.rng(a,.3,.7),(.66,.65,.61),(.84,.83,.79));c=h.mix(h.mul(h.rng(b,.60,.72),.6),c,(.33,.28,.22));k=h.rng(h.add(h.mul(worn(h),.7),h.mul(h.rng(b,.5,.8),.35)),.60,.63);c=h.mix(k,c,(.12,.10,.09));g=grime(h);c=h.mix(h.mul(g,.8),c,(.10,.055,.026));h.set(Base_Color=c,Roughness=.24,Coat_Weight=.6,Coat_Roughness=.08,Normal=h.bump(h.inv(k),.4,.01))      # enamel: the shop's signs and its coffee
LIB.update(holy_light=lambda:prize('holy_light',(1.0,.66,.20),(1.0,.86,.50),(1.0,.97,.86),.95))
