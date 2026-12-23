# Shadow Warrior's own surfaces, read off its walls and guns: grained black steel, vermilion boards, gold dragon scale, koi, the dojo's blue and ochre stone, indigo cloth, a guardian's green hide,
# paper with a light in it, a ripper's heart, and what runs in the rail gun's tube.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def cells(h,scale,stretch=(1,1,1),feature='F1'):                        # a voronoi: how far from the middle of its cell each point is, and a number for each cell
    v=h.n('ShaderNodeTexVoronoi',i_Scale=scale,feature=feature);mp=h.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;h.L(h.co,mp.inputs[0]);h.L(mp.outputs[0],v.inputs[0])
    return v.outputs[0],(h.rgb(v.outputs[1])[0] if feature=='F1' else None)
@material
def riot_steel(h):                                                      # every gun he owns: near black, a grain like cast sand all over it, and hard white where an edge turns
    a,b=h.noise(.8,6,.6),h.noise(26,3,.66);c=h.mix(h.rng(a,.3,.7),(.016,.017,.019),(.046,.048,.053));c=h.mix(h.mul(h.rng(b,.52,.74),.55),c,(.115,.118,.128));fx=h.mul(h.rng(h.noise(2.6,7,.7),.60,.72),.5);c=h.mix(fx,c,(.060,.030,.016))
    w=h.rng(h.bend,.05,.30);c=h.mix(w,c,(.60,.62,.66));g=grime(h);c=h.mix(h.mul(g,.85),c,(.006,.005,.005));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.6),h.mul(fx,.7))),Roughness=h.mix_(w,h.rng(b,.3,.7,.34,.50),.20),Normal=h.bump(b,.22,.006))
@material
def shrine_boards(h):                                                   # the red of its gates: vermilion brushed on over boards, the grain standing through it, dark where hands have been
    g_=h.noise(1.2,7,.62,stretch=(.10,1.7,1.7),dist=.7);ln=h.noise(7,5,.66,stretch=(.045,1.6,1.6));c=h.mix(h.rng(g_,.32,.68),(.300,.008,.005),(.640,.030,.012));c=h.mix(h.mul(h.rng(ln,.54,.70),.85),c,(.105,.004,.003))
    w=worn(h);c=h.mix(h.rng(w,.25,.55),c,(.085,.030,.014));c=h.mix(h.rng(w,.70,.95),c,(.33,.17,.080));g=grime(h);c=h.mix(h.mul(g,.9),c,(.016,.002,.002))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(ln,.35,.7,.24,.46),Coat_Weight=h.mul(h.inv(h.rng(w,.25,.55)),.55),Coat_Roughness=.14,Normal=h.bump(ln,.40,.010,h.bump(g_,.2,.02)))
@material
def dragon_scale(h):                                                    # its dragons: gold on every scale's back, burnt orange down its sides, red-brown between
    d,k=cells(h,4.6,(.85,1,1.15));e=h.rng(d,.20,.66);a=h.noise(1.1,6,.6);hi=h.mix(k,(1.0,.60,.15),(.92,.42,.075));c=h.mix(e,hi,(.42,.095,.014));c=h.mix(h.rng(e,.80,1.0),c,(.085,.012,.004));c=h.mix(h.mul(h.rng(a,.55,.75),.45),c,(.30,.060,.012))
    w=h.mul(worn(h),.8);c=h.mix(w,c,(1.0,.74,.32));g=grime(h);c=h.mix(h.mul(g,.92),c,(.030,.006,.003));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.6)),Roughness=h.mix_(e,.30,.46),Normal=h.bump(h.inv(e),.38,.022))
@material
def koi(h):                                                             # white fish with ink and orange let into it, every scale edged, wet
    d,k=cells(h,5.6);e=h.rng(d,.10,.60);p=h.noise(.62,3,.5,dist=.5);q=h.noise(.85,3,.5,vec=None,stretch=(1.1,.9,1.3),dist=.7);c=h.mix(k,(.66,.64,.60),(.86,.84,.79));c=h.mix(h.rng(p,.535,.560),c,h.mix(k,(.78,.130,.010),(.90,.240,.022)));c=h.mix(h.rng(q,.585,.605),c,(.014,.015,.020))
    c=h.mix(h.mul(h.rng(e,.55,1.0),.55),c,(.14,.10,.085));g=grime(h);c=h.mix(h.mul(g,.8),c,(.060,.024,.014));h.set(Base_Color=c,Metallic=0.0,Roughness=.24,Coat_Weight=1.0,Coat_Roughness=.05,Normal=h.bump(h.inv(e),.30,.02));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def dojo_stone(h):                                                      # the stone its temples are cut from: blue-grey and ochre in patches as big as a hand, pitted, green in the joints
    a,b,f=h.noise(.95,6,.66,dist=.9),h.noise(2.3,6,.68),h.noise(11,6,.74);c=h.mix(h.rng(a,.40,.60),(.150,.172,.205),(.330,.245,.150));c=h.mix(h.mul(h.rng(b,.52,.66),.75),c,(.105,.110,.115));c=h.mix(h.mul(h.rng(f,.56,.72),.55),c,(.50,.42,.32));pit=h.rng(f,.40,.31);c=h.mix(h.mul(pit,.8),c,(.030,.027,.024))
    g=grime(h);c=h.mix(h.mul(g,.9),c,(.026,.034,.012));w=h.mul(worn(h),.7);c=h.mix(w,c,(.52,.47,.40));h.set(Base_Color=c,Metallic=0.0,Roughness=.84,Normal=h.bump(h.math('SUBTRACT',f,h.mul(pit,.9)),.65,.022))
@material
def indigo(h):                                                          # its banners: cloth in the vat until it was nearly black, white thread coming through at every fold
    s=h.xyz();w1=h.math('SINE',h.mul(h.add(s[0],s[1]),62.0));w2=h.math('SINE',h.mul(s[2],62.0));wv=h.rng(h.mul(w1,w2),-1,1);a=h.noise(1.0,6,.6);c=h.mix(h.rng(a,.3,.7),(.004,.010,.048),(.011,.034,.130));c=h.mix(h.mul(h.rng(wv,.66,.95),.28),c,(.080,.140,.30))
    w=h.mul(worn(h),.75);c=h.mix(w,c,(.24,.31,.46));g=grime(h);c=h.mix(h.mul(g,.85),c,(.003,.005,.016));h.set(Base_Color=c,Roughness=.90,Normal=h.bump(wv,.45,.006,h.bump(a,.2,.03)),Sheen_Weight=.3,Sheen_Roughness=.4,Sheen_Tint=(.30,.45,1.0,1))
@material
def guardian_hide(h):                                                   # what the big ones wear: olive, warted, yellow on the bone, wine-dark in its creases
    d,_=cells(h,3.6);a,b=h.noise(1.0,6,.62,dist=.6),h.noise(6,6,.7);wt=h.mul(h.rng(d,.30,.05),h.rng(a,.42,.58));c=h.mix(h.rng(a,.3,.7),(.036,.058,.013),(.150,.190,.046));c=h.mix(h.mul(h.rng(b,.50,.66),.75),c,(.026,.034,.010));c=h.mix(h.mul(wt,.7),c,(.27,.27,.090))
    g=grime(h);c=h.mix(h.mul(g,.92),c,(.036,.007,.006));w=h.mul(worn(h),.55);c=h.mix(w,c,(.34,.36,.140));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.40,.66),Normal=h.bump(h.add(h.mul(wt,.9),h.mul(b,.8)),.80,.030));h.bs.inputs['Subsurface Weight'].default_value=.10
def paper(name,colour,light,freq=16.0):                                 # a lantern: paper on hoops, thin where it stretches between them, the flame low inside it
    h=M(name);s=h.xyz();rib=h.rng(h.math('ABSOLUTE',h.math('SINE',h.mul(s[2],freq))),.0,.30);fib=h.noise(9,6,.7,stretch=(.5,.5,2.2));a=h.noise(1.4,5,.6);c=h.mix(h.rng(a,.3,.7),tuple(x*.62 for x in colour),colour);c=h.mix(h.mul(h.rng(fib,.55,.75),.45),c,tuple(min(1,x*1.7+.05) for x in colour));c=h.mix(h.mul(h.inv(rib),.80),c,tuple(x*.16 for x in colour))
    c=h.mix(h.mul(grime(h),.7),c,tuple(x*.10 for x in colour));h.set(Base_Color=c,Roughness=.70,Emission_Color=h.mix(h.rng(a,.38,.62),tuple(x*.8 for x in colour),light),Emission_Strength=h.mul(h.mul(rib,h.rng(fib,.3,.7,1.0,.55)),h.rng(a,.30,.70,.10,.62)),Normal=h.bump(h.add(rib,h.mul(fib,.25)),.5,.02));return h.m
LIB.update(red_lantern=lambda:paper('red_lantern',(.56,.010,.006),(1.0,.085,.012)),straw_lantern=lambda:paper('straw_lantern',(.74,.47,.19),(1.0,.50,.14),20.0))
@material
def ripper_heart(h):                                                    # muscle that has not stopped: red in ropes, black between them, yellow fat, wet
    f=h.noise(1.7,6,.62,stretch=(1.5,1.5,.55),dist=1.7);r_=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',f,.5)),.0,.10);b=h.noise(3.6,5,.62);c=h.mix(r_,(.026,.001,.001),h.mix(h.rng(b,.3,.7),(.200,.004,.004),(.430,.018,.013)));fat=h.mul(h.rng(h.noise(1.5,5,.62,dist=.9),.60,.68),.75);c=h.mix(fat,c,(.62,.24,.115))
    w=h.mul(worn(h),.45);c=h.mix(w,c,(.66,.10,.075));g=grime(h);c=h.mix(h.mul(g,.9),c,(.016,.001,.001));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.12,.32),Coat_Weight=.9,Coat_Roughness=.04,Normal=h.bump(h.add(r_,h.mul(b,.3)),.55,.03));h.bs.inputs['Subsurface Weight'].default_value=.12
@material
def rail_arc(h):                                                        # in the rail gun's tube: dark glass, and white fire crawling down it with blue and violet round it
    n=h.noise(1.1,4,.58,stretch=(.42,1.3,1.3),dist=2.1);k=h.math('ABSOLUTE',h.math('SUBTRACT',n,.5));core,halo=h.rng(k,.016,.0),h.rng(k,.060,.0);haze=h.noise(.8,3,.5);e=h.mix(h.rng(haze,.42,.60),(.020,.085,1.0),(.20,.030,.85));e=h.mix(core,e,(.80,.90,1.0))
    h.set(Base_Color=(.004,.008,.034),Roughness=.04,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=e,Emission_Strength=h.add(h.add(h.mul(core,3.6),h.mul(h.math('POWER',halo,2.0),1.3)),.03))
@material
def ray_skin(h):                                                        # what a sword's handle has under its cord: ray, all white beads
    d,k=cells(h,9.0);e=h.rng(d,.12,.55);c=h.mix(k,(.60,.57,.48),(.80,.77,.67));c=h.mix(h.rng(e,.35,1.0),c,(.105,.080,.050));g=grime(h);c=h.mix(h.mul(g,.9),c,(.030,.018,.010));h.set(Base_Color=c,Roughness=.38,Normal=h.bump(h.inv(e),.8,.022))
@material
def temple_bronze(h):                                                   # the scrolled faces on its doors: olive-brown bronze, pink where it is rubbed, green standing in the cuts
    a,b=h.noise(1.2,7,.62),h.noise(6,6,.7);c=h.mix(h.rng(a,.3,.7),(.085,.062,.034),(.200,.140,.078));v=h.mul(h.rng(h.bend,.04,-.24),h.rng(b,.30,.55));c=h.mix(v,c,(.050,.105,.070));w=h.rng(h.bend,.06,.36);c=h.mix(w,c,(.72,.47,.32));g=grime(h);c=h.mix(h.mul(g,.85),c,(.012,.014,.008))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(v,.9),h.mul(g,.6))),Roughness=h.mix_(w,h.rng(b,.3,.7,.40,.58),.22),Normal=h.bump(b,.18,.012))
@material
def sword_steel(h):                                                     # his blade: polished until it is a mirror, a cloud where it was tempered, hair-lines along it
    a=h.noise(.9,5,.6,stretch=(.5,1,2.2),dist=1.0);ln=h.noise(26,3,.6,stretch=(.03,1,1));t=h.rng(a,.42,.58);c=h.mix(t,(.66,.67,.70),(.80,.81,.83));c=h.mix(h.mul(h.rng(ln,.5,.7),.35),c,(.40,.42,.46));g=grime(h);c=h.mix(h.mul(g,.8),c,(.030,.020,.016));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.mix_(t,.24,.32),h.mul(g,.3)),Normal=h.bump(ln,.08,.002))
@material
def cane(h):                                                            # bamboo: straw and orange, long hairs in it, brown at every joint, waxed
    g_=h.noise(2.2,6,.62,stretch=(.07,2.0,2.0));ln=h.noise(14,4,.6,stretch=(.03,1.5,1.5));c=h.mix(h.rng(g_,.32,.68),(.34,.150,.048),(.66,.385,.150));c=h.mix(h.mul(h.rng(ln,.54,.72),.5),c,(.21,.080,.024));c=h.mix(h.mul(h.rng(h.noise(1.3,6,.7),.60,.72),.6),c,(.105,.045,.018));c=h.mix(h.mul(h.rng(h.bend,.05,.25),.55),c,(.23,.095,.034))
    g=grime(h);c=h.mix(h.mul(g,.9),c,(.050,.018,.007));h.set(Base_Color=c,Roughness=h.rng(ln,.35,.7,.26,.42),Coat_Weight=.45,Coat_Roughness=.12,Normal=h.bump(ln,.16,.006))
@material
def black_cord(h):                                                      # braid: silk and lacquer, brown where fingers go
    s=h.noise(15,3,.6,stretch=(1.4,1.4,.5));c=h.mix(h.rng(s,.3,.7),(.004,.004,.004),(.020,.018,.019));c=h.mix(h.mul(worn(h),.6),c,(.060,.044,.034));g=grime(h);c=h.mix(h.mul(g,.8),c,(.002,.002,.002));h.set(Base_Color=c,Roughness=.52,Normal=h.bump(s,.6,.014),Sheen_Weight=.08)
@material
def fan_paper(h):                                                       # black paper, red ink soaked up it from the ribs
    a,f=h.noise(1.6,6,.66,stretch=(1.6,1.6,.5),dist=.6),h.noise(12,5,.7);c=h.mix(h.rng(a,.46,.70),(.016,.010,.010),(.150,.018,.010));c=h.mix(h.mul(h.rng(f,.55,.75),.4),c,(.060,.030,.022));w=h.mul(worn(h),.7);c=h.mix(w,c,(.24,.100,.060));c=h.mix(h.mul(grime(h),.8),c,(.004,.002,.002));h.set(Base_Color=c,Roughness=.72,Normal=h.bump(f,.3,.008))
@material
def tusk(h):                                                            # grown, not carved: yellow at the root, stained in its cracks
    a,b=h.noise(1.6,5,.6),h.noise(8,5,.65,stretch=(1,1,.3));c=h.mix(h.rng(a,.3,.7),(.46,.36,.205),(.78,.71,.55));c=h.mix(h.mul(h.rng(b,.56,.72),.5),c,(.24,.140,.060));g=grime(h);c=h.mix(h.mul(g,.95),c,(.090,.018,.010));h.set(Base_Color=c,Roughness=.28,Coat_Weight=.4,Coat_Roughness=.10,Normal=h.bump(b,.14,.01))
@material
def copper_band(h):                                                     # the band round his bombs: bright copper gone brown
    a,b=h.noise(1.8,6,.62),h.noise(9,5,.7);c=h.mix(h.rng(a,.3,.7),(.20,.055,.022),(.50,.170,.070));w=h.rng(h.bend,.05,.3);c=h.mix(w,c,(1.0,.56,.36));g=grime(h);c=h.mix(h.mul(g,.9),c,(.012,.005,.003));h.set(Base_Color=c,Metallic=1.0,Roughness=h.mix_(w,h.rng(b,.3,.7,.30,.46),.18),Normal=h.bump(b,.10,.008))
@material
def seeker_board(h):                                                    # the card: red lacquer over glass cloth
    a=h.noise(1.5,5,.6);c=h.mix(h.rng(a,.3,.7),(.130,.004,.003),(.300,.014,.008));c=h.mix(h.mul(worn(h),.5),c,(.45,.20,.10));c=h.mix(h.mul(grime(h),.8),c,(.012,.001,.001));h.set(Base_Color=c,Roughness=.22,Coat_Weight=.8,Coat_Roughness=.05,Normal=h.bump(h.noise(20,2,.5),.05,.004))
def demon_eye():
    h=M('demon_eye');a=h.noise(2.6,4,.6);c=h.mix(h.rng(a,.35,.65),(.50,.004,.002),(.95,.030,.006));h.set(Base_Color=c,Roughness=.06,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=.28);return h.m
@material
def cookie(h):                                                          # baked: gold on the curve, brown at its lips, blistered
    a,b=h.noise(1.6,6,.62,dist=.6),h.noise(9,6,.72);c=h.mix(h.rng(a,.32,.68),(.50,.205,.055),(.80,.46,.170));w=h.rng(h.bend,.05,.30);c=h.mix(h.mul(w,.85),c,(.22,.070,.020));c=h.mix(h.mul(h.rng(b,.58,.72),.6),c,(.33,.120,.036));g=grime(h);c=h.mix(h.mul(g,.8),c,(.16,.055,.018));h.set(Base_Color=c,Roughness=.46,Normal=h.bump(b,.35,.014));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def shrine_cord(h):                                                     # red silk braid, knotted
    s=h.noise(15,3,.6,stretch=(1.4,1.4,.5));c=h.mix(h.rng(s,.3,.7),(.140,.004,.004),(.480,.020,.014));c=h.mix(h.mul(worn(h),.4),c,(.62,.120,.080));c=h.mix(h.mul(grime(h),.8),c,(.018,.001,.001));h.set(Base_Color=c,Roughness=.50,Normal=h.bump(s,.45,.012),Sheen_Weight=.5)
@material
def slip_paper(h):f=h.noise(14,5,.7);c=h.mix(h.rng(f,.3,.7),(.52,.48,.39),(.74,.70,.60));h.set(Base_Color=h.mix(h.mul(h.rng(h.noise(3,3,.5,stretch=(1,1,7)),.60,.64),.75),c,(.060,.030,.028)),Roughness=.75,Normal=h.bump(f,.15,.004))          # the fortune: thin, printed on, not to be read from here
@material
def amber_line(h):                                                      # the rail gun's cable: black rubber, an amber ring every finger's width
    s=h.xyz();w=h.math('SINE',h.mul(h.add(h.add(s[0],h.mul(s[1],.9)),h.mul(s[2],.8)),15.0));k=h.rng(w,.25,.45);c=h.mix(k,(.012,.012,.013),(.78,.300,.018));c=h.mix(h.mul(grime(h),.8),c,(.004,.003,.002));h.set(Base_Color=c,Roughness=.34,Normal=h.bump(k,.4,.02))
LIB.update(demon_eye=demon_eye)
