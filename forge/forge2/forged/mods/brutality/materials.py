# Project Brutality's own surfaces, read off its pickups and its held guns: field green over black, the assault shotgun's black, the R64's burnt copper jacket, the plasma gun's pale shell, worn hazard
# tape, the Unmaker's meat and iron, a BFG's core, ice, and blood that was thrown and ran.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def rub_dirt(h,c,rub,dirt,much=1.0,deep=.88):                           # what each ends with here: rubbed at its edges, black in its corners
    w,g=h.mul(worn(h),much),grime(h);return h.mix(h.mul(g,deep),h.mix(w,c,rub),dirt),w,g
@material
def field_green(h):                                                     # the pistol's slide, the rocket launcher's hump: thin green over black steel, brushed along, gone at every edge
    a,b,ln=h.noise(.8,6,.62),h.noise(5,6,.68),h.noise(16,3,.6,stretch=(.05,1.6,1.6));c=h.mix(h.rng(a,.32,.68),(.040,.052,.018),(.105,.122,.046));c=h.mix(h.mul(h.rng(ln,.52,.72),.45),c,(.165,.180,.082))
    k=h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.56,.80),.45));p=h.rng(k,.50,.56);s=h.rng(k,.74,.84);c=h.mix(p,c,(.012,.013,.012));c=h.mix(s,c,(.40,.41,.39));g=grime(h);c=h.mix(h.mul(g,.9),c,(.008,.007,.004))
    h.set(Base_Color=c,Metallic=h.most(h.mul(p,.55),s),Roughness=h.add(h.mix_(p,.40,.30),h.mul(g,.3)),Coat_Weight=h.mul(h.inv(p),.25),Coat_Roughness=.22,Normal=h.bump(h.inv(p),.7,.010,h.bump(ln,.12,.003)))
@material
def party_black(h):                                                     # the assault shotgun: soot-black, wet-looking on its shoulders, a cold white line wherever it turns
    a,b=h.noise(1.0,6,.6),h.noise(34,3,.6);c=h.mix(h.rng(a,.3,.7),(.007,.008,.010),(.030,.032,.037));w=h.rng(h.bend,.10,.42);c=h.mix(w,c,(.50,.53,.58));g=grime(h);c=h.mix(h.mul(g,.8),c,(.003,.003,.003))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.92,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(a,.3,.7,.22,.42),.16),Normal=h.bump(b,.12,.003))
@material
def r64_copper(h):                                                      # the jacket over the big minigun's motor: orange copper sheet, cooked purple and blue where it got hot, soot in its seams
    a,b,ln=h.noise(.9,6,.6,dist=.6),h.noise(6,7,.7),h.noise(20,3,.6,stretch=(1.4,.06,1.4));c=h.mix(h.rng(a,.3,.62),(.155,.050,.016),(.430,.165,.050));t=h.rng(h.noise(.7,4,.55,dist=1.1),.54,.70);c=h.mix(h.mul(t,.85),c,(.090,.045,.130));c=h.mix(h.mul(h.rng(t,.75,1.0),.8),c,(.030,.070,.180))
    c=h.mix(h.mul(h.rng(b,.54,.72),.6),c,(.055,.020,.010));c,w,g=rub_dirt(h,c,(.95,.58,.32),(.010,.005,.003));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.6)),Roughness=h.mix_(w,h.rng(b,.3,.7,.30,.52),.18),Normal=h.bump(b,.22,.010,h.bump(ln,.10,.002)))
@material
def plasma_shell(h):                                                    # the plasma rifle's moulding: pale blue-grey, smooth as a tooth, grey showing where it is knocked
    a,b=h.noise(.7,5,.55),h.noise(5,7,.7);c=h.mix(h.rng(a,.3,.7),(.250,.330,.400),(.500,.600,.660));k=h.add(h.mul(worn(h),.62),h.mul(h.rng(b,.58,.80),.42));p=h.rng(k,.56,.60);c=h.mix(p,c,(.070,.080,.092));g=grime(h);c=h.mix(h.mul(g,.85),c,(.016,.022,.032))
    h.set(Base_Color=c,Metallic=h.mul(p,.6),Roughness=h.mix_(p,.20,.44),Coat_Weight=h.mul(h.inv(p),.7),Coat_Roughness=.07,Normal=h.bump(h.inv(p),.6,.008,h.bump(a,.12,.02)))
@material
def hazard(h):                                                          # the tape round a mine and along the ammunition crate: ochre and black on the slant, scuffed through in lines
    s=h.xyz();w=h.math('SINE',h.mul(h.add(s[0],h.mul(s[2],1.0)),7.2));k=h.rng(w,-.06,.06);b,ln=h.noise(4.5,7,.7),h.noise(5,4,.65,stretch=(.12,1.2,2.4));c=h.mix(k,(.009,.009,.008),h.mix(h.rng(b,.3,.7),(.300,.165,.012),(.520,.310,.022)))
    f=h.rng(h.add(h.mul(ln,.75),h.mul(b,.35)),.60,.68);c=h.mix(f,c,(.150,.150,.145));c,w_,g=rub_dirt(h,c,(.38,.38,.36),(.010,.008,.005));h.set(Base_Color=c,Metallic=h.mul(h.most(f,w_),.8),Roughness=h.mix_(f,.46,.34),Normal=h.bump(h.inv(f),.45,.006))
@material
def unmaker_meat(h):                                                    # what is inside the last gun: raw, in ropes, lit a little from under itself, wet all the time
    f=h.noise(1.5,6,.62,stretch=(.45,1.6,1.6),dist=1.5);r_=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',f,.5)),.0,.11);b=h.noise(4.0,5,.62);c=h.mix(r_,(.045,.001,.001),h.mix(h.rng(b,.3,.7),(.260,.006,.004),(.580,.026,.012)));v=h.mul(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(2.4,4,.6,dist=.8),.5)),.014,.003),.45);c=h.mix(v,c,(.95,.32,.05))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.020,.001,.001));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.10,.28),Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=(1.0,.045,.008),Emission_Strength=h.add(h.mul(h.mul(h.inv(r_),h.rng(b,.42,.62)),.55),h.mul(v,.5)),Normal=h.bump(h.add(r_,h.mul(b,.3)),.6,.03));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def demon_iron(h):                                                      # grown iron: black with brown in it, ribbed like a windpipe, ember standing in its deepest cracks
    a,b=h.noise(1.1,7,.66,dist=.8),h.noise(9,6,.72);r_=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',a,.5)),.0,.09);c=h.mix(h.rng(b,.3,.7),(.010,.008,.008),(.066,.046,.036));c=h.mix(h.mul(h.inv(r_),.8),c,(.005,.003,.003));w=h.rng(h.bend,.08,.40);c=h.mix(h.mul(w,h.rng(b,.3,.6,.4,1)),c,(.46,.38,.33))
    e=h.mul(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',a,.5)),.010,.0),h.rng(h.noise(.8,3,.5),.50,.62));g=grime(h);c=h.mix(h.mul(g,.8),c,(.006,.002,.002));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.85,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(b,.3,.7,.30,.56),.22),Emission_Color=(1.0,.10,.010),Emission_Strength=h.mul(e,1.1),Normal=h.bump(h.add(r_,h.mul(b,.35)),.75,.020))
@material
def core_green(h):                                                      # the thing in the BFG's throat: a green glass with lightning walking about in it
    n,m=h.noise(.70,4,.6,dist=1.6),h.noise(1.4,4,.6,dist=1.2);k=h.math('MINIMUM',h.math('ABSOLUTE',h.math('SUBTRACT',n,.5)),h.math('ABSOLUTE',h.math('SUBTRACT',m,.52)));core,halo=h.rng(k,.007,.0),h.rng(k,.045,.0);e=h.mix(core,(.045,.90,.030),(.72,1.0,.60))
    h.set(Base_Color=(.004,.060,.008),Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=e,Emission_Strength=h.add(h.add(h.mul(core,3.2),h.mul(h.math('POWER',halo,2.0),.9)),.10))
@material
def frost(h):                                                           # what the cryo rifle leaves: blue-white ice in needles, clear where it is thick, violet under it
    d=h.n('ShaderNodeTexVoronoi',i_Scale=3.4,feature='DISTANCE_TO_EDGE');h.L(h.co,d.inputs[0]);k=h.rng(d.outputs[0],.0,.05);a,b=h.noise(1.1,6,.62),h.noise(8,6,.74,stretch=(1,1,.45));c=h.mix(h.rng(a,.32,.68),(.055,.165,.340),(.360,.600,.760));c=h.mix(h.mul(h.inv(k),.75),c,(.86,.95,1.0));c=h.mix(h.mul(h.rng(b,.54,.68),.85),c,(.80,.90,.97));w=h.mul(worn(h),.8);c=h.mix(w,c,(.92,.97,1.0));c=h.mix(h.mul(grime(h),.8),c,(.070,.055,.230))
    h.set(Base_Color=c,Roughness=h.rng(b,.45,.68,.08,.62),Coat_Weight=.8,Coat_Roughness=.04,Normal=h.bump(h.add(h.mul(k,.5),b),.55,.022));h.bs.inputs['Subsurface Weight'].default_value=.22
@material
def gored(h):                                                           # any steel here after a minute: thrown on in bursts, run down, black where it dried and bright where it did not
    a,b=h.noise(1.2,6,.6),h.noise(26,3,.6);st=h.mix(h.rng(a,.3,.7),(.10,.105,.112),(.26,.27,.28));sp=h.noise(1.5,8,.74,dist=.9);run=h.noise(2.6,4,.62,stretch=(2.6,2.6,.16),dist=.25);k=h.rng(h.most(sp,h.mul(run,.99)),.545,.565);thick=h.rng(h.most(sp,run),.56,.72);c=h.mix(k,st,h.mix(thick,(.130,.003,.002),(.330,.007,.004)));dry=h.mul(k,h.rng(h.noise(3.2,5,.65),.54,.60));c=h.mix(dry,c,(.034,.004,.003))
    w=h.mul(h.rng(h.bend,.12,.45),h.inv(h.mul(k,.6)));c=h.mix(w,c,(.66,.66,.66));g=grime(h);c=h.mix(h.mul(g,.8),c,(.020,.002,.002));h.set(Base_Color=c,Metallic=h.mul(h.inv(k),.95),Roughness=h.mix_(k,.30,h.mix_(dry,.12,.62)),Coat_Weight=h.mul(k,h.inv(dry)),Coat_Roughness=.03,Normal=h.bump(h.add(k,h.mul(thick,.6)),.55,.012,h.bump(b,.10,.002)))
@material
def cell_cyan(h):                                                       # the row of slanted lights down a plasma gun: bars of cyan in smoked glass
    s=h.xyz();w=h.math('SINE',h.mul(h.add(s[0],h.mul(s[2],.55)),13.0));k=h.rng(w,.10,.30);a=h.noise(1.2,3,.5);h.set(Base_Color=h.mix(k,(.006,.010,.014),(.02,.42,.50)),Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=(.050,.80,1.0),Emission_Strength=h.mul(k,h.rng(a,.3,.7,.45,.85)))
@material
def bare_steel(h):                                                      # turned steel, grey, with tool lines round it
    ln,a=h.noise(20,3,.6,stretch=(1.4,.06,1.4)),h.noise(1.6,6,.62);c=h.mix(h.rng(a,.3,.7),(.170,.178,.186),(.360,.370,.380));c=h.mix(h.mul(h.rng(ln,.5,.7),.4),c,(.090,.095,.100));c,w,g=rub_dirt(h,c,(.80,.81,.82),(.012,.010,.009));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.6)),Roughness=h.mix_(w,.34,.18),Normal=h.bump(ln,.12,.003))
@material
def demon_brass(h):                                                     # the face on the quad's latch: old yellow brass, black standing in it like ink
    a,b=h.noise(1.4,6,.62),h.noise(8,6,.7);c=h.mix(h.rng(a,.3,.7),(.190,.105,.028),(.440,.265,.080));v=h.rng(h.bend,.02,-.22);c=h.mix(h.mul(v,.9),c,(.014,.009,.005));w=h.rng(h.bend,.06,.34);c=h.mix(w,c,(.94,.70,.36));g=grime(h);c=h.mix(h.mul(g,.95),c,(.007,.004,.003))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(h.most(g,v),.7)),Roughness=h.mix_(w,h.rng(b,.3,.7,.32,.50),.17),Normal=h.bump(b,.16,.008))
@material
def skullkey_green(h):                                                  # the yellow skull key: bone-yellow metal with sea green eaten into it in maps
    a,b=h.noise(1.7,7,.68,dist=.7),h.noise(11,5,.7);k=h.rng(a,.50,.545);c=h.mix(k,h.mix(h.rng(b,.3,.7),(.34,.255,.085),(.62,.52,.215)),h.mix(h.rng(b,.3,.7),(.040,.150,.095),(.120,.300,.200)));c,w,g=rub_dirt(h,c,(.86,.76,.42),(.016,.018,.008),.9);h.set(Base_Color=c,Metallic=h.mul(h.inv(k),.7),Roughness=h.mix_(k,.34,.70),Normal=h.bump(h.add(h.inv(k),h.mul(b,.4)),.45,.012))
@material
def arm_ridge(h):                                                       # the Mancubus's grown cannon: horn wound round and round itself, brown-grey, pale on each ridge
    a,b=h.noise(1.0,6,.62),h.noise(7,6,.72,stretch=(1,1,1.6));c=h.mix(h.rng(a,.3,.7),(.060,.038,.022),(.180,.120,.070));c=h.mix(h.mul(h.rng(b,.52,.70),.7),c,(.050,.028,.017));w=h.rng(h.bend,.04,.30);c=h.mix(h.mul(w,.85),c,(.40,.30,.19));g=grime(h);c=h.mix(h.mul(g,.95),c,(.024,.008,.005));h.set(Base_Color=c,Roughness=h.mix_(w,.62,.34),Coat_Weight=.15,Normal=h.bump(b,.5,.014))
@material
def mercy_red(h):                                                       # shells and the fire axe: loud red paint, sun-dulled on top, black iron under it
    a,b=h.noise(.9,5,.6),h.noise(5,7,.7);c=h.mix(h.rng(a,.3,.7),(.230,.008,.006),(.500,.022,.014));k=h.add(h.mul(worn(h),.72),h.mul(h.rng(b,.56,.80),.46));p,s=h.rng(k,.54,.58),h.rng(k,.72,.80);c=h.mix(p,c,(.040,.020,.016));c=h.mix(s,c,(.42,.41,.40));g=grime(h);c=h.mix(h.mul(g,.9),c,(.016,.002,.002));h.set(Base_Color=c,Metallic=h.mul(s,.95),Roughness=h.mix_(p,.30,.55),Coat_Weight=h.mul(h.inv(p),.5),Coat_Roughness=.10,Normal=h.bump(h.inv(p),.8,.012))
@material
def card_board(h):                                                      # behind a keycard's window: green glass cloth
    a=h.noise(18,3,.6);h.set(Base_Color=h.mix(h.rng(a,.3,.7),(.004,.040,.010),(.012,.100,.026)),Roughness=.25,Coat_Weight=.7,Coat_Roughness=.05,Normal=h.bump(a,.12,.004))
@material
def black_hose(h):a=h.noise(1.5,5,.6);c=h.mix(h.rng(a,.3,.7),(.010,.011,.013),(.030,.032,.038));c,w,g=rub_dirt(h,c,(.15,.16,.19),(.003,.003,.003),.9);h.set(Base_Color=c,Roughness=h.rng(a,.3,.7,.30,.55),Normal=h.bump(h.noise(30,2,.5),.12,.003))                        # corrugated rubber
@material
def gas_maroon(h):                                                      # the bottle under the nailgun: brown-red enamel, dented, stained where the valve weeps
    a,b=h.noise(.8,6,.62),h.noise(4.5,7,.7);c=h.mix(h.rng(a,.3,.7),(.052,.016,.017),(.150,.046,.046));c=h.mix(h.mul(h.rng(b,.53,.72),.5),c,(.27,.115,.095));c,w,g=rub_dirt(h,c,(.38,.36,.35),(.008,.004,.004));h.set(Base_Color=c,Metallic=h.mul(w,.8),Roughness=h.rng(b,.3,.7,.26,.50),Coat_Weight=.4,Coat_Roughness=.12,Normal=h.bump(a,.35,.05,h.bump(b,.12,.006)))
@material
def fang(h):a,b=h.noise(1.8,5,.6),h.noise(7,5,.65,stretch=(1,1,.3));c=h.mix(h.rng(a,.3,.7),(.42,.33,.17),(.74,.66,.46));c=h.mix(h.mul(h.rng(b,.55,.72),.5),c,(.20,.10,.045));g=grime(h);c=h.mix(h.mul(g,.95),c,(.120,.010,.006));h.set(Base_Color=c,Roughness=.26,Coat_Weight=.4,Coat_Roughness=.08,Normal=h.bump(b,.12,.008))
def lit(name,colour,power=1.0):
    h=M(name);a=h.noise(2.4,3,.5);h.set(Base_Color=tuple(x*.5 for x in colour),Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=colour,Emission_Strength=h.mul(h.rng(a,.3,.7,.6,1.2),power));return h.m
LIB.update(ember_eye=lambda:lit('ember_eye',(1.0,.055,.006),.34),arming_red=lambda:lit('arming_red',(1.0,.008,.006),.30),tritium=lambda:lit('tritium',(.07,1.0,.020),.24),meter_green=lambda:lit('meter_green',(.02,1.0,.03),.20))
@material
def leech_red(h):                                                       # the leech grenade's skin: dark red glass, something moving under it
    a,b=h.noise(1.2,5,.62,dist=1.2),h.noise(5,5,.65);c=h.mix(h.rng(a,.35,.65),(.120,.004,.004),(.480,.020,.014));c,w,g=rub_dirt(h,c,(.70,.20,.14),(.010,.001,.001),.5);h.set(Base_Color=c,Roughness=.14,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=(1.0,.030,.012),Emission_Strength=h.mul(h.rng(a,.52,.68),.35),Normal=h.bump(b,.18,.012))
