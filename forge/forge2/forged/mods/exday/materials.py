# Extermination Day: its own surfaces. The shops were open. The lights were on. Then it was the whole street, and nobody had turned the sign round.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def day_paint(name,base,chip,under):                                    # GASOLINE, CONTN, UHDRA0, SIGNX0: council paint, over council paint
    h=M(name);a,b=h.noise(1.2,6,.62),h.noise(6,7,.80);r=h.noise(3,6,.7,stretch=(1.8,1.8,.20));w=h.rng(h.add(h.mul(worn(h),.92),h.mul(b,.32)),.56,.61);u=h.rng(h.add(h.mul(worn(h),.92),h.mul(b,.32)),.63,.68);c=h.mix(h.rng(a,.3,.7),tuple(q*.62 for q in base),base);c=h.mix(h.mul(h.rng(r,.52,.70),.40),c,(.130,.055,.020));c=h.mix(w,c,under);c=h.mix(u,c,chip);g=grime(h);c=h.mix(h.mul(g,.94),c,(.012,.009,.006));h.set(Base_Color=c,Metallic=h.mul(u,.75),Roughness=h.mix_(w,.36,.60),Coat_Weight=h.mul(h.inv(w),.45),Coat_Roughness=.12,Normal=h.bump(h.math('SUBTRACT',h.mul(b,.18),h.mul(w,.6)),.40,.012));return h.m
LIB.update(day_red=lambda:day_paint('day_red',(.480,.030,.016),(.340,.320,.290),(.560,.420,.250)),day_yellow=lambda:day_paint('day_yellow',(.720,.440,.024),(.340,.330,.300),(.600,.570,.500)),day_green=lambda:day_paint('day_green',(.040,.150,.070),(.300,.300,.270),(.300,.330,.260)),day_tan=lambda:day_paint('day_tan',(.480,.375,.245),(.300,.290,.270),(.250,.170,.090)))
@material
def day_bin(h):                                                         # UTRSA0: it has been hit by one car, twice
    a,b=h.noise(1.2,6,.66),h.noise(6,7,.80);v=h.n('ShaderNodeTexVoronoi',i_Scale=5.0);h.L(h.co,v.inputs[0]);s=h.n('ShaderNodeSeparateColor');h.L(v.outputs['Color'],s.inputs[0]);c=h.mix(s.outputs[0],(.170,.176,.182),(.340,.348,.356));c=h.mix(h.mul(h.rng(a,.56,.74),.6),c,(.140,.075,.036));c=h.mix(h.mul(worn(h),.8),c,(.580,.580,.575));g=grime(h);c=h.mix(h.mul(g,.95),c,(.014,.012,.009));h.set(Base_Color=c,Metallic=.85,Roughness=h.mix_(s.outputs[1],.34,.54),Normal=h.bump(b,.30,.012))
@material
def day_chrome(h):                                                      # BENCA0, CADYA0: you can see the whole street in it. It is behind you
    a,b=h.noise(1.2,5,.6),h.noise(7,6,.8);c=h.mix(h.mul(h.rng(b,.58,.72),.55),(.560,.562,.565),(.200,.130,.080));g=grime(h);c=h.mix(h.mul(g,.9),c,(.020,.016,.012));h.set(Base_Color=c,Metallic=1.0,Roughness=h.mix_(h.rng(a,.4,.7),.11,.30),Normal=h.bump(b,.06,.004))
@material
def day_brass(h):                                                       # ABAJA0's stem: the bank's. It was chained to the bank
    a,b=h.noise(1.3,5,.6),h.noise(6,6,.8);w=worn(h);c=h.mix(h.rng(a,.3,.7),(.240,.120,.036),(.440,.250,.090));c=h.mix(h.mul(h.rng(b,.56,.72),.55),c,(.080,.050,.026));c=h.mix(h.mul(w,.8),c,(.640,.440,.210));h.set(Base_Color=c,Metallic=.95,Roughness=.28,Normal=h.bump(b,.16,.006))
@material
def day_street(h):                                                      # STREET2, URROAD: the tyre marks go one way
    a,b,f=h.noise(1.2,6,.68),h.noise(8,7,.84),h.noise(26,3,.8);v=h.n('ShaderNodeTexVoronoi',i_Scale=1.3,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);k=h.mul(h.rng(v.outputs[0],.018,.004),h.rng(a,.42,.58));c=h.mix(f,(.020,.020,.022),(.110,.110,.112));c=h.mix(h.mul(h.rng(a,.55,.7),.5),c,(.055,.046,.036));c=h.mix(k,c,(.003,.003,.003));h.set(Base_Color=c,Metallic=0.0,Roughness=.92,Normal=h.bump(h.math('SUBTRACT',h.mul(f,.5),k),.75,.022))
@material
def day_brick(h):                                                       # CITY09, BRICK05: ivy league. Second league
    br=h.n('ShaderNodeTexBrick',i_Scale=2.2);mp=h.n('ShaderNodeSeparateXYZ');h.L(h.co,mp.inputs[0]);cm=h.n('ShaderNodeCombineXYZ');h.L(h.add(mp.outputs[0],mp.outputs[1]),cm.inputs[0]);h.L(mp.outputs[2],cm.inputs[1]);h.L(cm.outputs[0],br.inputs[0])
    for q,val in (('Mortar Size',.022),('Brick Width',.50),('Row Height',.22),('Bias',0.0)):br.inputs[q].default_value=val
    br.inputs['Color1'].default_value=(.200,.050,.030,1);br.inputs['Color2'].default_value=(.340,.115,.070,1);b=h.noise(7,7,.82);k=h.inv(br.outputs['Fac']);c=h.mix(h.mul(h.rng(b,.45,.72),.6),br.outputs['Color'],(.070,.022,.014));c=h.mix(k,(.300,.280,.250),c);c=h.mix(h.mul(h.rng(h.noise(1.2,6,.7),.56,.7),.6),c,(.030,.022,.016));h.set(Base_Color=c,Metallic=0.0,Roughness=.90,Normal=h.bump(h.add(k,h.mul(b,.3)),.70,.024))
@material
def day_wash_tile(h):                                                   # TILES11, DNPLUM: rinse and repeat and repeat
    br=h.n('ShaderNodeTexBrick',i_Scale=2.6,offset=0.0);mp=h.n('ShaderNodeSeparateXYZ');h.L(h.co,mp.inputs[0]);cm=h.n('ShaderNodeCombineXYZ');h.L(h.add(mp.outputs[0],mp.outputs[1]),cm.inputs[0]);h.L(mp.outputs[2],cm.inputs[1]);h.L(cm.outputs[0],br.inputs[0])
    for q,val in (('Mortar Size',.020),('Brick Width',.5),('Row Height',.5),('Bias',0.0)):br.inputs[q].default_value=val
    a,b=h.noise(1.2,6,.66),h.noise(5,6,.76,stretch=(1.6,1.6,.35));k=h.inv(br.outputs['Fac']);c=h.mix(h.rng(a,.3,.7),(.420,.420,.385),(.600,.600,.565));c=h.mix(h.mul(h.rng(b,.52,.72),.65),c,(.260,.165,.070));c=h.mix(k,(.070,.058,.038),c);h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(k,.85,.16),Coat_Weight=h.mul(k,.6),Coat_Roughness=.05,Normal=h.bump(k,.45,.012))
@material
def day_box(h):                                                         # BOX15, UBOXA0: THIS WAY UP. It was not
    ln=h.noise(5,4,.6,stretch=(8,8,.12));a,b=h.noise(1.2,6,.64),h.noise(14,5,.8);c=h.mix(a,(.300,.185,.090),(.440,.300,.165));c=h.mix(h.mul(h.rng(ln,.45,.65),.18),c,(.200,.115,.050));c=h.mix(h.mul(h.rng(h.noise(1.7,5,.7),.58,.66),.55),c,(.130,.070,.030));c=h.mix(h.mul(worn(h),.7),c,(.560,.420,.260));h.set(Base_Color=c,Metallic=0.0,Roughness=.94,Normal=h.bump(h.add(h.mul(ln,.5),h.mul(b,.2)),.25,.008))
@material
def day_camo(h):                                                        # CAMO, TRUCK4: they came through at ten, going the other way
    a,b=h.noise(1.5,2,.5,dist=.4),h.noise(1.9,2,.5,dist=.5);d=h.noise(6,7,.8);c=h.mix(h.rng(a,.50,.52),(.060,.085,.036),(.170,.165,.085));c=h.mix(h.rng(b,.57,.59),c,(.060,.036,.020));c=h.mix(h.rng(h.noise(2.3,2,.5,dist=.3),.62,.64),c,(.012,.013,.010));w=h.rng(h.add(h.mul(worn(h),.94),h.mul(d,.26)),.57,.66);c=h.mix(w,c,(.300,.290,.260));g=grime(h);c=h.mix(h.mul(g,.94),c,(.010,.008,.005));h.set(Base_Color=c,Metallic=h.mul(w,.7),Roughness=.66,Normal=h.bump(d,.24,.010))
def day_glass(name,deep,mid,hot,power):                                 # ABAJA0, FILMA0, ALARA0, DNZCIT: still on. It is on a different bill
    h=M(name);f=h.n('ShaderNodeLayerWeight');f.inputs[0].default_value=.42;n=h.noise(1.6,3,.5);h.set(Base_Color=tuple(q*.45 for q in mid),Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=h.mix(f.outputs[1],h.mix(h.rng(n,.36,.64),mid,hot),deep),Emission_Strength=power,Normal=h.bump(n,.05,.004));return h.m
LIB.update(bank_shade=lambda:day_glass('bank_shade',(.004,.080,.030),(.018,.300,.110),(.110,.560,.240),.34),set_lamp=lambda:day_glass('set_lamp',(.60,.40,.20),(.82,.66,.42),(1.0,.95,.82),.44),bar_tube=lambda:day_glass('bar_tube',(.30,.0,.010),(1.0,.012,.035),(1.0,.20,.16),.66),screen_none=lambda:day_glass('screen_none',(.010,.060,.012),(.030,.360,.055),(.26,.80,.30),.38))
@material
def gum_balls(h):                                                       # CADYA0: one for a quarter. Four for your quarter
    v=h.n('ShaderNodeTexVoronoi',i_Scale=3.6);h.L(h.co,v.inputs[0]);s=h.n('ShaderNodeSeparateColor');h.L(v.outputs['Color'],s.inputs[0]);t=s.outputs[0];c=h.mix(h.rng(t,.22,.23),(.560,.018,.020),(.700,.330,.016));c=h.mix(h.rng(t,.44,.45),c,(.030,.110,.480));c=h.mix(h.rng(t,.64,.65),c,(.640,.620,.560));c=h.mix(h.rng(t,.82,.83),c,(.050,.300,.070));h.set(Base_Color=c,Metallic=0.0,Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.02,Normal=h.bump(h.math('SUBTRACT',1.0,v.outputs[0]),.80,.050))
@material
def day_bun(h):                                                         # FOD2A0: half eaten. By whom has come up
    v=h.n('ShaderNodeTexVoronoi',i_Scale=6.5);h.L(h.co,v.inputs[0]);s=h.n('ShaderNodeSeparateColor');h.L(v.outputs['Color'],s.inputs[0]);k=h.mul(h.rng(v.outputs[0],.060,.045),h.rng(s.outputs[0],.55,.56));a=h.noise(1.3,5,.6);c=h.mix(h.rng(a,.3,.7),(.330,.130,.030),(.560,.280,.085));c=h.mix(k,c,(.720,.600,.400));h.set(Base_Color=c,Metallic=0.0,Roughness=.44,Coat_Weight=.35,Coat_Roughness=.2,Normal=h.bump(h.add(k,h.mul(a,.2)),.40,.016))
@material
def day_leaf_green(h):                                                  # FORPLNT, and the lettuce
    v=h.n('ShaderNodeTexVoronoi',i_Scale=5.0);h.L(h.co,v.inputs[0]);s=h.n('ShaderNodeSeparateColor');h.L(v.outputs['Color'],s.inputs[0]);n=h.noise(5,6,.7);c=h.mix(s.outputs[0],(.030,.110,.014),(.180,.360,.050));c=h.mix(h.mul(n,.4),c,(.010,.040,.006));h.set(Base_Color=c,Metallic=0.0,Roughness=.50,Coat_Weight=.2,Normal=h.bump(h.math('SUBTRACT',s.outputs[2],h.mul(v.outputs[0],2.5)),.60,.026))
@material
def day_tyre(h):                                                        # UTIRA0, TIRES
    a,b=h.noise(1.2,5,.6),h.noise(12,5,.8);c=h.mix(h.rng(b,.3,.7),(.010,.010,.010),(.042,.041,.040));c=h.mix(h.mul(h.rng(a,.52,.7),.55),c,(.120,.100,.075));c=h.mix(h.mul(worn(h),.55),c,(.150,.145,.138));h.set(Base_Color=c,Metallic=0.0,Roughness=.88,Normal=h.bump(b,.45,.010))
@material
def day_patty(h):                                                       # FOD2A0, the middle of it: what is it. What was it
    a,b=h.noise(2.6,6,.74,dist=.5),h.noise(9,7,.84);k=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',a,.5)),.03,.0);c=h.mix(h.rng(b,.3,.7),(.028,.011,.006),(.145,.062,.032));c=h.mix(h.mul(h.rng(a,.56,.70),.6),c,(.230,.115,.060));c=h.mix(h.mul(k,.8),c,(.012,.005,.003));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(h.rng(a,.4,.7),.38,.72),Coat_Weight=.25,Coat_Roughness=.25,Normal=h.bump(h.math('SUBTRACT',b,h.mul(k,.6)),.95,.040))
