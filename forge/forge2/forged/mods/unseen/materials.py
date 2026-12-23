# The Unseen Evil's own surfaces: the stuff its walls turned into. Not Doom 64's plate and bronze (that is ../d64): flesh with a fire behind it, tan gut, granite with faces in it, war paint, tallow, cloth, scorched boards.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def ember_flesh(h):                                                     # the skull walls once they catch (D64_FLESHSKULLS3, SKSNAKE2): scorched black-brown on top, the fire showing red-orange wherever it is thin or deep
    a,b=h.noise(1.3,7,.66,dist=.9),h.noise(6.5,6,.72);c=h.mix(h.rng(a,.32,.68),(.020,.007,.004),(.130,.030,.010));c=h.mix(h.mul(h.rng(b,.55,.70),.5),c,(.230,.060,.018));deep=h.rng(h.bend,-.02,-.38);thin=h.mul(h.rng(a,.50,.70),h.rng(b,.40,.64));k=h.most(h.mul(deep,.95),h.mul(thin,.62))
    fire=h.mix(k,(.60,.030,.002),(1.0,.170,.010));h.set(Base_Color=h.mix(k,c,(.42,.080,.012)),Metallic=0.0,Roughness=h.rng(b,.3,.7,.40,.66),Emission_Color=fire,Emission_Strength=h.mul(k,.85),Normal=h.bump(h.add(a,h.mul(b,.5)),.55,.030))
@material
def gut_tan(h):                                                         # the same before (D64_FLESHTENDRILS_0, SKSNAKE1): tan, greasy, wine red where two folds touch
    a,b=h.noise(1.5,7,.64,dist=.8),h.noise(7.5,6,.70);c=h.mix(h.rng(a,.3,.7),(.190,.110,.062),(.400,.275,.165));c=h.mix(h.mul(h.rng(b,.56,.74),.45),c,(.200,.080,.052));g=h.most(grime(h),h.rng(h.bend,-.03,-.30));c=h.mix(h.mul(g,.95),c,(.040,.010,.010));w=h.mul(h.rng(h.bend,.05,.5),.45);c=h.mix(w,c,(.60,.46,.32))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.30,.50),Coat_Weight=.35,Coat_Roughness=.20,Normal=h.bump(h.add(b,h.mul(a,.4)),.35,.018));h.bs.inputs['Subsurface Weight'].default_value=.12
@material
def face_granite(h):                                                    # what its great faces are cut in (D64_MARBLEFACE_BARON): dark grey stone speckled rust and slate blue, grey-white where hands or weather got it
    a,s1,s2=h.noise(1.3,6,.6),h.noise(13,4,.7),h.noise(17,4,.7,dist=.4);c=h.mix(h.rng(a,.3,.7),(.042,.042,.048),(.090,.088,.094));c=h.mix(h.mul(h.rng(s1,.60,.66),.85),c,(.190,.068,.034));c=h.mix(h.mul(h.rng(s2,.60,.66),.85),c,(.070,.095,.175));c=h.mix(h.mul(h.rng(s1,.40,.34),.7),c,(.012,.012,.014))
    w=h.rng(h.add(h.bend,h.mul(h.math('SUBTRACT',s2,.5),.4)),.06,.50);c=h.mix(h.mul(w,.85),c,(.40,.39,.40));g=grime(h);c=h.mix(h.mul(g,.95),c,(.006,.005,.006));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,h.rng(s1,.3,.7,.62,.80),.42),Normal=h.bump(h.add(s1,h.mul(s2,.6)),.30,.012))
def war_painted(m,colour=(.36,.010,.008),much=.55):
    """Red paint slapped over a thing that is made (D64_MARBLEFACE_IOS): wide strokes, worn off everything that sticks out."""
    p=m.bs.inputs
    def was(k):
        i=p[k]
        if i.is_linked:return i.links[0].from_socket
        v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
    big=m.noise(.62,3,.5,dist=.4);br=m.noise(7,5,.7,stretch=(1.6,1.6,.22));k=m.mul(m.rng(m.add(big,m.mul(m.math('SUBTRACT',br,.5),.40)),.70-.36*much,.75-.36*much),m.rng(br,.24,.40));k=m.mul(k,m.inv(m.mul(m.rng(m.bend,.10,.45),.75)))
    m.set(Base_Color=m.mix(m.mul(k,.93),was('Base Color'),m.mix(m.rng(br,.3,.7),tuple(x*.45 for x in colour),colour)),Metallic=m.mul(was('Metallic'),m.inv(k)),Roughness=m.mix_(k,was('Roughness'),.40));return m
LIB.update(war_granite=lambda:(LIB['face_granite'](),war_painted(M.all[-1]).m)[1])
@material
def swamp_iron(h):                                                      # its candlesticks and frames (CBRA, BOSFA): iron gone green-black, a cold blue-grey light along its edges
    a,b=h.noise(1.6,7,.62),h.noise(8,5,.7);c=h.mix(h.rng(a,.3,.7),(.030,.046,.036),(.085,.115,.092));c=h.mix(h.mul(h.rng(b,.56,.70),.5),c,(.120,.098,.060));g=grime(h);c=h.mix(h.mul(g,.9),c,(.005,.006,.004));w=h.mul(worn(h),.95);c=h.mix(w,c,(.36,.43,.45))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.7)),Roughness=h.mix_(w,h.rng(b,.3,.7,.42,.60),.24),Normal=h.bump(b,.22,.010))
@material
def tallow(h):                                                          # the candles: olive yellow, runny, soot in the drips
    a,b=h.noise(1.6,5,.6),h.noise(4.5,5,.62,stretch=(1.6,1.6,.35));c=h.mix(h.rng(a,.3,.7),(.260,.170,.022),(.480,.350,.075));c=h.mix(h.mul(h.rng(b,.58,.74),.55),c,(.150,.085,.012));g=grime(h);c=h.mix(h.mul(g,.85),c,(.050,.028,.006));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.26,.42),Emission_Color=(.80,.30,.02),Emission_Strength=.10,Normal=h.bump(b,.35,.03));h.bs.inputs['Subsurface Weight'].default_value=.30
@material
def scorched_head(h):                                                   # the heads on its poles and spilling from its ceilings (POL3, FSKU): skin cooked onto the bone, wet dark red below
    a,b=h.noise(1.7,7,.64,dist=.7),h.noise(7,6,.7);run=h.noise(1.5,6,.66,stretch=(1.9,1.9,.22),dist=.6);c=h.mix(h.rng(a,.38,.62),(.075,.012,.007),(.300,.120,.052));w=h.rng(h.bend,.10,.50);c=h.mix(h.mul(w,.60),c,(.46,.265,.135));c=h.mix(h.mul(h.rng(run,.47,.56),.88),c,(.120,.006,.005));c=h.mix(h.mul(h.rng(b,.56,.70),.5),c,(.050,.010,.006));g=grime(h);c=h.mix(h.mul(g,.96),c,(.022,.003,.003))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,h.rng(b,.3,.7,.40,.66),.60),Coat_Weight=.12,Coat_Roughness=.25,Normal=h.bump(h.add(h.add(b,h.mul(a,.5)),h.mul(h.noise(20,5,.75),.55)),.85,.032));h.bs.inputs['Subsurface Weight'].default_value=.08
def banner(name,dark,light,trim=(.42,.24,.05)):                          # the cloth on its walls (REDBANNER, BLUEBANNER): coarse, faded in stripes, gold thread along the border where the solid turns up at its edge
    h=M(name);a=h.noise(1.1,5,.6);st=h.noise(3.2,4,.6,stretch=(2.0,2.0,.08));wv=h.noise(55,2,.5);c=h.mix(h.rng(h.add(h.mul(a,.5),h.mul(st,.5)),.34,.66),dark,light);g=grime(h);c=h.mix(h.mul(g,.8),c,tuple(x*.12 for x in dark));w=h.rng(h.bend,.10,.45);c=h.mix(h.mul(w,.85),c,trim);h.set(Base_Color=c,Roughness=.86,Sheen_Weight=.8,Sheen_Roughness=.4,Sheen_Tint=(*light,1),Normal=h.bump(h.add(wv,h.mul(st,.7)),.35,.010));return h.m
LIB.update(red_banner=lambda:banner('red_banner',(.110,.010,.008),(.300,.030,.018)),blue_banner=lambda:banner('blue_banner',(.012,.014,.075),(.050,.055,.200)))
@material
def fence_board(h):                                                     # its doors and fences (D64_WOODSKULL, THICKWOOD): honey boards scorched black down the grain, nail rust
    g_=h.noise(1.2,7,.66,stretch=(1.6,1.6,.12),dist=.7);ln=h.noise(7,5,.7,stretch=(1.7,1.7,.05));c=h.mix(h.rng(g_,.36,.64),(.050,.022,.008),(.330,.165,.050));c=h.mix(h.mul(h.rng(ln,.54,.70),.8),c,(.026,.010,.004));k=h.rng(h.noise(.9,6,.7,dist=1.2),.56,.68);c=h.mix(h.mul(k,.85),c,(.110,.026,.010));g=grime(h);c=h.mix(h.mul(g,.9),c,(.008,.004,.002));w=h.mul(worn(h),.5);c=h.mix(w,c,(.46,.29,.13))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(g_,.3,.7,.76,.52),Normal=h.bump(h.math('SUBTRACT',g_,h.mul(ln,.5)),.45,.020))
@material
def forge_block(h):                                                     # black blocks with the melt still running between them (D64_GLOCK_GREY): yellow in the joints, orange as it cools
    wob=h.noise(1.3,4,.55);x=h.xyz();vx=h.add(x[0],h.mul(h.math('SUBTRACT',wob,.5),.55));w2=h.noise(1.5,4,.55,dist=.3);vz=h.add(x[2],h.mul(h.math('SUBTRACT',w2,.5),.55));cb=h.n('ShaderNodeCombineXYZ');h.L(vx,cb.inputs[0]);h.L(vz,cb.inputs[1])
    br=h.n('ShaderNodeTexBrick',i_Scale=1.0,i_Mortar_Size=.028,i_Mortar_Smooth=.55,i_Brick_Width=1.05,i_Row_Height=.62);h.L(cb.outputs[0],br.inputs[0]);k=h.rng(br.outputs[1],.25,.75);near=h.rng(br.outputs[1],.0,.5);r=h.noise(6,7,.72);c=h.mix(h.rng(r,.3,.7),(.012,.012,.015),(.062,.058,.060));c=h.mix(h.mul(near,.8),c,(.16,.035,.008));f=h.mix(k,(1.0,.10,.004),(1.0,.45,.045))
    h.set(Base_Color=h.mix(k,c,(.8,.3,.04)),Roughness=.74,Emission_Color=f,Emission_Strength=h.mul(near,1.1),Normal=h.bump(h.math('SUBTRACT',h.mul(r,.45),br.outputs[1]),.8,.05))
@material
def warning_yellow(h):                                                  # the shield-shaped sign on its slime rooms (D64_HAZARDSIGN): yellow enamel gone brown in runs
    a=h.noise(1.6,6,.6);run=h.noise(2.6,5,.66,stretch=(2.2,2.2,.12));b=h.noise(9,5,.7);c=h.mix(h.rng(run,.40,.66),(.62,.42,.030),(.300,.170,.014));ch=h.rng(h.add(h.bend,h.mul(h.math('SUBTRACT',b,.5),1.3)),.34,.42);c=h.mix(ch,c,(.095,.040,.018));g=grime(h);c=h.mix(h.mul(g,.85),c,(.030,.016,.004));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(ch,.36,.75),Coat_Weight=.25,Normal=h.bump(h.math('SUBTRACT',a,h.mul(ch,1.2)),.25,.012))
def wet_eye():                                                          # an eyeball without a head to be in: bile white, red threads, wine underneath
    h=M('wet_eye');a=h.noise(1.2,5,.6);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(2.2,6,.64,dist=1.4),.5)),.020,.002);z=h.xyz()[2];c=h.mix(h.rng(a,.3,.7),(.60,.50,.36),(.72,.64,.50));c=h.mix(h.mul(v,.8),c,(.42,.022,.016));g=grime(h);c=h.mix(h.mul(g,.8),c,(.16,.012,.014));h.set(Base_Color=c,Roughness=.09,Coat_Weight=1.0,Coat_Roughness=.03,Normal=h.bump(v,.10,.01));h.bs.inputs['Subsurface Weight'].default_value=.15;return h.m
def coal(name,deep,hot,power):                                          # eyes in stone, flames, the end of a drip
    h=M(name);a=h.noise(2.4,5,.6);c=h.mix(h.rng(a,.35,.65),deep,hot);h.set(Base_Color=deep,Roughness=.35,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(wet_eye=wet_eye,coal_red=lambda:coal('coal_red',(.60,.004,.004),(1.0,.040,.015),1.0),cold_light=lambda:coal('cold_light',(.004,.10,.45),(.06,.55,1.0),1.0),candle_flame=lambda:coal('candle_flame',(1.0,.16,.004),(1.0,.52,.06),1.3))
