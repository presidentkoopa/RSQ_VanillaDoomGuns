# Hocus Doom's own surfaces: a wizard's gold, stone light, plum wood, a robe. Things here are lit from inside; where they are not, somebody has been at them with a cloth.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def conjured_gold(h):                                                   # the wand's: yellow and thick, hammered into planes, brown-black in every fold, white along its edges as if it were still being poured
    v=h.n('ShaderNodeTexVoronoi',i_Scale=2.3,feature='SMOOTH_F1');h.L(h.co,v.inputs[0]);a=h.noise(1.5,5,.55);c=h.mix(h.rng(a,.3,.7),(.70,.40,.030),(1.0,.70,.090));d=h.most(h.rng(h.ao(.85,8),.80,.25),h.rng(h.bend,-.04,-.38));c=h.mix(h.rng(d,.0,.55),c,(.420,.170,.010));c=h.mix(h.rng(d,.45,1.0),c,(.030,.012,.003));w=h.rng(h.bend,.10,.42);c=h.mix(w,c,(1.0,.95,.62))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(d,.45)),Roughness=h.mix_(w,h.add(h.rng(a,.3,.7,.22,.34),h.mul(d,.30)),.12),Normal=h.bump(v.outputs[0],.35,.050))
def shard(name,deep,mid,tip,power=.9):                                  # cut from inside a mountain: planes behind planes, dark at the root, nearly white where it comes to a point
    h=M(name);v=h.n('ShaderNodeTexVoronoi',i_Scale=1.15);v.distance='MANHATTAN';h.L(h.co,v.inputs[0]);s=h.rgb(v.outputs['Color'])[0];e=h.n('ShaderNodeTexVoronoi',i_Scale=1.15,feature='DISTANCE_TO_EDGE');h.L(h.co,e.inputs[0]);vein=h.rng(e.outputs[0],.030,.0);sw=h.noise(1.1,5,.6,dist=1.8);t=h.add(h.mul(s,.50),h.mul(sw,.55));c=h.mix(h.rng(t,.30,.58),deep,mid);c=h.mix(h.rng(t,.60,.86),c,tip);c=h.mix(h.mul(vein,.6),c,tip)
    b=h.rng(h.bend,.14,.55);c=h.mix(h.mul(b,.50),c,tip);f=h.n('ShaderNodeLayerWeight',i_Blend=.35).outputs[1];c=h.mix(h.mul(f,.55),c,tuple(x*.4 for x in deep));h.set(Base_Color=c,Roughness=.045,Coat_Weight=1.0,Coat_Roughness=.015,Emission_Color=c,Emission_Strength=h.mul(h.inv(h.mul(f,.7)),h.add(h.mul(h.rng(t,.40,.85),power),h.add(h.mul(vein,.5),.10))));h.bs.inputs['Specular IOR Level'].default_value=.9;return h.m
LIB.update(amethyst_shard=lambda:shard('amethyst_shard',(.050,.004,.200),(.260,.030,.620),(.86,.62,1.0)),ember_shard=lambda:shard('ember_shard',(.420,.010,.002),(1.0,.170,.006),(1.0,.86,.25),1.3),ring_emerald=lambda:shard('ring_emerald',(.002,.090,.012),(.010,.460,.050),(.60,1.0,.55),.55),frost_shard=lambda:shard('frost_shard',(.006,.050,.260),(.050,.320,.820),(.80,.96,1.0)))
@material
def spell_violet(h):                                                    # the blaster's paint: night violet, worn to black in clouds, a colour that hums
    a,b=h.noise(.95,7,.66,dist=.5),h.noise(5.5,7,.72);c=h.mix(h.rng(a,.32,.68),(.028,.002,.190),(.115,.010,.560));k=h.mul(h.rng(b,.50,.64),h.rng(a,.62,.40));c=h.mix(h.mul(k,.88),c,(.006,.002,.018));w=worn(h);c=h.mix(w,c,(.40,.24,.92));g=grime(h);c=h.mix(h.mul(g,.85),c,(.005,.001,.016))
    h.set(Base_Color=c,Metallic=.55,Roughness=h.add(h.mix_(w,.24,.14),h.mul(k,.35)),Coat_Weight=h.mul(h.inv(k),.6),Coat_Roughness=.08,Emission_Color=(.20,.02,1.0),Emission_Strength=h.mul(h.inv(h.most(k,g)),.045),Normal=h.bump(h.math('SUBTRACT',a,h.mul(k,.6)),.20,.012))
@material
def claret_wrap(h):                                                     # the grip: wine leather pulled round and round, creased across, black in the creases
    x,y,z=h.xyz();n=h.noise(1.5,5,.6);p=h.math('SINE',h.add(h.mul(h.add(x,h.mul(z,.35)),15),h.mul(n,8)));cr=h.rng(p,-.55,-.95);fib=h.noise(9,5,.68);c=h.mix(h.rng(n,.3,.7),(.090,.014,.018),(.210,.046,.046));c=h.mix(h.mul(h.rng(p,.2,1.0),.40),c,(.360,.130,.115));c=h.mix(h.mul(cr,.90),c,(.018,.003,.005));w=h.mul(worn(h),.55);c=h.mix(w,c,(.42,.22,.18));g=grime(h);c=h.mix(h.mul(g,.85),c,(.012,.003,.004))
    h.set(Base_Color=c,Roughness=h.rng(fib,.3,.7,.36,.58),Coat_Weight=.15,Coat_Roughness=.3,Normal=h.bump(h.add(h.rng(p,-1,1),h.mul(fib,.25)),.55,.022))
@material
def plum_wood(h):                                                       # the staff's: dark, damson, whorled round knots, polished by somebody's hand
    a=h.noise(.8,5,.55,dist=1.8);g_=h.math('SINE',h.add(h.mul(a,46),h.mul(h.noise(4,4,.6),5)));ln=h.noise(8,5,.68,stretch=(1.5,1.5,.20));c=h.mix(h.rng(g_,-.7,.7),(.040,.008,.016),(.130,.034,.050));c=h.mix(h.mul(h.rng(ln,.55,.72),.6),c,(.012,.003,.006));w=h.mul(worn(h),.65);c=h.mix(w,c,(.330,.150,.140));g=grime(h);c=h.mix(h.mul(g,.85),c,(.008,.003,.005))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(ln,.35,.7,.26,.44),Coat_Weight=.35,Coat_Roughness=.16,Normal=h.bump(h.add(h.mul(h.rng(g_,-1,1),.6),ln),.22,.012))
@material
def moon_steel(h):                                                      # the big gun's: blue-grey, polished silver where the scrolls stand up, soot blue below
    a,b=h.noise(1.2,7,.62),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),(.070,.098,.125),(.200,.262,.305));c=h.mix(h.mul(h.rng(b,.54,.70),.5),c,(.330,.395,.430));g=grime(h);c=h.mix(h.mul(g,.9),c,(.005,.007,.013));w=h.rng(h.bend,.06,.36);c=h.mix(h.mul(w,.95),c,(.62,.74,.82));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(b,.3,.7,.30,.46),.16),Normal=h.bump(b,.14,.008))
@material
def phoenix_plume(h):                                                   # feather that was on fire this morning: yellow at the quill, orange, then soot-red at its edges, barred
    x,y,z=h.xyz();a,b=h.noise(1.3,6,.62),h.noise(22,3,.6,stretch=(1.6,1.0,.35));bar=h.math('SINE',h.add(h.mul(z,8.5),h.mul(a,7)));c=h.mix(h.rng(a,.32,.66),(1.0,.62,.035),(1.0,.250,.010));c=h.mix(h.mul(h.rng(bar,.35,.85),.55),c,(.560,.030,.004));e=h.most(h.rng(h.bend,.10,.42),h.rng(h.ao(.4,6),.70,.25));c=h.mix(h.mul(e,.55),c,(.300,.008,.002));c=h.mix(h.mul(h.rng(b,.58,.70),.5),c,(1.0,.86,.30))
    h.set(Base_Color=c,Roughness=.46,Sheen_Weight=.6,Sheen_Roughness=.3,Sheen_Tint=(1.0,.62,.2,1),Emission_Color=c,Emission_Strength=.16,Normal=h.bump(b,.55,.012))
def felt(name,stars=True):                                              # the hat and the robe: midnight wool with gold stars sewn on, bobbled, a bit moth
    h=M(name);a,b=h.noise(1.0,5,.6),h.noise(34,3,.62);c=h.mix(h.rng(a,.3,.7),(.010,.012,.080),(.028,.030,.185));c=h.mix(h.mul(h.rng(b,.55,.72),.35),c,(.085,.085,.300));g=grime(h);c=h.mix(h.mul(g,.8),c,(.003,.003,.018));met,ro=0.0,.92;n=h.add(b,h.mul(a,.6))
    if stars:
        v=h.n('ShaderNodeTexVoronoi',i_Scale=1.45);h.L(h.co,v.inputs[0]);q=h.n('ShaderNodeVectorMath',operation='SUBTRACT');h.L(h.co,q.inputs[0]);m_=h.n('ShaderNodeVectorMath',operation='SCALE');m_.inputs['Scale'].default_value=1.0;h.L(v.outputs['Position'],m_.inputs[0]);h.L(m_.outputs[0],q.inputs[1]);s=h.n('ShaderNodeSeparateXYZ');h.L(q.outputs[0],s.inputs[0]);X,Z=h.math('ABSOLUTE',s.outputs[0]),h.math('ABSOLUTE',s.outputs[2])
        k=h.add(h.math('POWER',h.add(X,.0001),.55),h.math('POWER',h.add(Z,.0001),.55));st=h.mul(h.rng(k,.52,.50),h.rng(v.outputs[0],.34,.32));c=h.mix(st,c,(.95,.56,.10));met=h.mul(st,.9);ro=h.mix_(st,.92,.30);n=h.add(h.mul(n,h.inv(st)),h.mul(st,1.4))
    h.set(Base_Color=c,Metallic=met,Roughness=ro,Sheen_Weight=.7,Sheen_Roughness=.4,Sheen_Tint=(.35,.38,.95,1),Normal=h.bump(n,.55,.014));return h.m
LIB.update(hat_felt=lambda:felt('hat_felt'),hat_felt_plain=lambda:felt('hat_felt_plain',False))
def brew(name,deep,bright,power=.75):                                   # a potion: layers that will not mix, turning slowly
    h=M(name);x,y,z=h.xyz();s=h.noise(1.0,6,.62,dist=3.0);st=h.math('SINE',h.add(h.mul(z,3.2),h.mul(s,15)));v=h.n('ShaderNodeTexVoronoi',i_Scale=6.0);h.L(h.co,v.inputs[0]);p=h.rng(v.outputs[0],.110,.070);c=h.mix(h.rng(st,-.8,.8),deep,bright);c=h.mix(p,c,tuple(min(1,q*.6+.45) for q in bright));f=h.n('ShaderNodeLayerWeight',i_Blend=.4).outputs[1];c=h.mix(h.mul(f,.7),c,tuple(q*.3 for q in deep))
    h.set(Base_Color=c,Roughness=.04,Coat_Weight=1.0,Coat_Roughness=.015,Emission_Color=c,Emission_Strength=h.mul(h.inv(h.mul(f,.75)),h.add(h.mul(h.rng(st,-.8,.8),power),.18)));return h.m
LIB.update(brew_red=lambda:brew('brew_red',(.260,.002,.012),(1.0,.050,.060)),brew_blue=lambda:brew('brew_blue',(.004,.020,.300),(.060,.420,1.0)),brew_violet=lambda:brew('brew_violet',(.080,.002,.240),(.62,.12,1.0)))
@material
def vellum(h):                                                          # a page or a scroll: calf, foxed, thin enough to glow at its edge
    a,b=h.noise(1.1,6,.62),h.noise(5,6,.68);c=h.mix(h.rng(a,.3,.7),(.480,.330,.160),(.740,.590,.360));c=h.mix(h.mul(h.rng(b,.58,.72),.55),c,(.260,.130,.045));g=grime(h);c=h.mix(h.mul(g,.8),c,(.090,.040,.014));c=h.mix(h.mul(h.rng(h.bend,.1,.5),.5),c,(.330,.170,.060));h.set(Base_Color=c,Roughness=.80,Normal=h.bump(b,.28,.010));h.bs.inputs['Subsurface Weight'].default_value=.18
@material
def toad_skin(h):                                                       # wet, warted, gold in the green
    a,b=h.noise(1.4,6,.62),h.noise(4.0,6,.66);v=h.n('ShaderNodeTexVoronoi',i_Scale=4.6,feature='SMOOTH_F1');h.L(h.co,v.inputs[0]);w=h.rng(v.outputs[0],.34,.12);c=h.mix(h.rng(a,.3,.7),(.045,.085,.014),(.170,.260,.040));c=h.mix(h.mul(h.rng(b,.52,.66),.7),c,(.022,.035,.012));c=h.mix(h.mul(w,.45),c,(.460,.380,.070));g=grime(h);c=h.mix(h.mul(g,.8),c,(.010,.016,.006));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.20,.42),Coat_Weight=.4,Coat_Roughness=.14,Normal=h.bump(h.add(w,h.mul(b,.3)),.55,.030));h.bs.inputs['Subsurface Weight'].default_value=.10
def light(name,core,rim,power):
    h=M(name);f=h.n('ShaderNodeLayerWeight',i_Blend=.45).outputs[1];h.set(Base_Color=core,Roughness=.3,Emission_Color=h.mix(f,core,rim),Emission_Strength=power);return h.m
LIB.update(spark_blue=lambda:light('spark_blue',(.36,.68,1.0),(.03,.16,1.0),1.5),wisp_light=lambda:light('wisp_light',(1.0,.86,.46),(.70,.10,1.0),1.4),toad_eye=lambda:light('toad_eye',(1.0,.42,.02),(.75,.12,.01),.18))
