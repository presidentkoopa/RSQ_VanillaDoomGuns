# Duke Nukem 3D's own surfaces, read off its guns, monsters and pickups (DN3DooM and dukenukem3d v6): speckled black guns, mauve alien metal, safety yellow and burner red, crystal that shrinks and
# crystal that swells, tank steel, striped lizard, pig, brain, slime, egg, boot, denim, ice.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def lumps(h,scale,stretch=(1,1,1),feature='F1'):                        # a voronoi: how far from the middle of its cell, and a number for each cell
    v=h.n('ShaderNodeTexVoronoi',i_Scale=scale,feature=feature);mp=h.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;h.L(h.co,mp.inputs[0]);h.L(mp.outputs[0],v.inputs[0]);return v.outputs[0],(h.rgb(v.outputs[1])[0] if feature=='F1' else None)
@material
def duke_black(h):                                                      # pistol and shotguns: soot-black, peppered with warm grey as if it had been sprayed, brown where a palm has been
    a,b=h.noise(.7,5,.6),h.noise(34,3,.7);c=h.mix(h.rng(a,.3,.7),(.018,.017,.018),(.050,.045,.046));c=h.mix(h.mul(h.rng(b,.50,.70),.70),c,(.105,.092,.090));w=h.rng(h.bend,.06,.36);c=h.mix(h.mul(w,.85),c,(.36,.31,.29));g=grime(h);c=h.mix(h.mul(g,.85),c,(.005,.004,.004))
    h.set(Base_Color=c,Metallic=h.mix_(w,.45,.9),Roughness=h.mix_(w,h.rng(b,.3,.7,.42,.60),.26),Normal=h.bump(b,.30,.005))
@material
def alien_mauve(h):                                                     # what the shrinker and the rocket launcher are made of: grey with violet in it, soft, scuffed pale, never quite clean
    a,b=h.noise(1.0,6,.62),h.noise(18,4,.66);c=h.mix(h.rng(a,.3,.7),(.095,.080,.092),(.215,.185,.205));c=h.mix(h.mul(h.rng(b,.54,.74),.4),c,(.055,.046,.054));w=h.rng(h.bend,.05,.34);c=h.mix(w,c,(.60,.55,.58));g=grime(h);c=h.mix(h.mul(g,.92),c,(.012,.009,.011))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.9,h.mul(g,.6)),Roughness=h.mix_(w,h.rng(b,.3,.7,.36,.52),.24),Normal=h.bump(b,.14,.006))
def enamelled(name,hot,cold,soot,chip=1.0):                             # heavy machine enamel: thick, orange-peeled, knocked down to black iron, sooty or frosted at one end
    h=M(name);a,b,p=h.noise(.8,5,.6),h.noise(5.5,7,.70),h.noise(22,2,.5);c=h.mix(h.rng(a,.3,.7),cold,hot);k=h.add(h.mul(worn(h),.8*chip),h.mul(h.rng(b,.52,.80),.50*chip));e=h.rng(k,.50,.53);c=h.mix(h.mul(h.rng(a,.55,.78),.55),c,soot);c=h.mix(e,c,(.022,.021,.022));c=h.mix(h.rng(k,.66,.72),c,(.30,.29,.29))
    g=grime(h);c=h.mix(h.mul(g,.9),c,(.014,.010,.006));h.set(Base_Color=c,Metallic=h.mul(e,.8),Roughness=h.add(h.mix_(e,.26,.44),h.mul(g,.3)),Coat_Weight=h.mul(h.inv(e),.35),Coat_Roughness=.10,Normal=h.bump(h.inv(e),.8,.012,h.bump(p,.08,.012)));return h.m
LIB.update(burner_olive=lambda:enamelled('burner_olive',(.115,.130,.062),(.062,.072,.034),(.030,.032,.018)),freezer_yellow=lambda:enamelled('freezer_yellow',(.78,.46,.012),(.52,.27,.008),(.16,.085,.012)),burner_red=lambda:enamelled('burner_red',(.72,.090,.008),(.46,.030,.006),(.050,.012,.006),1.2))
def crystal(name,deep,mid,light,power=.95):                             # in the shrinker's cage, and the expander's: alight from its middle, its breaks lit white-hot, dark clouds in it
    h=M(name);d,_=lumps(h,1.5,(.7,1.2,1.2),'DISTANCE_TO_EDGE');vein=h.rng(d,.026,.0);a,b=h.noise(1.1,5,.6,dist=1.2),h.noise(3.4,5,.6);c=h.mix(h.rng(a,.34,.64),deep,mid);c=h.mix(h.mul(h.rng(b,.5,.7),.6),c,light);c=h.mix(vein,c,light);w=h.rng(h.bend,.03,.25);c=h.mix(w,c,light)
    h.set(Base_Color=c,Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=h.mul(h.add(h.rng(a,.30,.70,.18,1.0),h.mul(h.most(vein,w),.9)),power*.55),Normal=h.bump(h.add(h.mul(b,.5),vein),.35,.03));return h.m
LIB.update(shrink_crystal=lambda:crystal('shrink_crystal',(.010,.075,.012),(.035,.300,.020),(.24,.80,.10)),swell_crystal=lambda:crystal('swell_crystal',(.150,.012,.003),(.62,.070,.004),(1.0,.26,.025)))
@material
def tube_steel(h):                                                      # a pipe bomb's body: turned steel, brushed one way, finger-stained
    a,ln=h.noise(.9,5,.6),h.noise(24,4,.6,stretch=(.04,1.3,1.3));c=h.mix(h.rng(ln,.3,.7),(.165,.160,.160),(.340,.330,.325));c=h.mix(h.mul(h.rng(a,.5,.7),.4),c,(.085,.076,.070));w=h.rng(h.bend,.06,.36);c=h.mix(w,c,(.66,.65,.64));g=grime(h);c=h.mix(h.mul(g,.9),c,(.016,.013,.011));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(ln,.3,.7,.26,.38),h.mul(g,.3)),Normal=h.bump(ln,.10,.003))
@material
def hazard(h):                                                          # yellow and black, on the slant, put on with a roller and rubbed since
    s=h.xyz();b=h.noise(6,6,.7);e=h.math('SINE',h.mul(h.add(h.add(s[0],s[2]),h.mul(b,.03)),9.0));k=h.rng(e,-.06,.06);c=h.mix(k,(.014,.013,.012),(.74,.44,.018));o=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.5,.8),.55)),.50,.56);c=h.mix(o,c,(.20,.19,.185));c=h.mix(h.mul(grime(h),.85),c,(.012,.009,.006));h.set(Base_Color=c,Metallic=h.mul(o,.9),Roughness=h.mix_(o,.40,.32),Normal=h.bump(h.inv(o),.4,.006))
@material
def lizard(h):                                                          # the troopers: tan hide banded dark brown like a tiger, pebbled, wet in the creases
    s=h.xyz();d,_=lumps(h,8.5);w_=h.noise(1.3,5,.62,dist=.9);bn=h.math('SINE',h.add(h.mul(s[2],5.2),h.mul(w_,11.0)));k=h.rng(bn,.05,.45);c=h.mix(h.rng(w_,.3,.7),(.30,.150,.062),(.52,.310,.150));c=h.mix(h.mul(k,.90),c,(.052,.022,.012));c=h.mix(h.mul(h.rng(d,.30,.62),.45),c,(.045,.020,.010))
    g=grime(h);c=h.mix(h.mul(g,.9),c,(.050,.008,.005));w=h.mul(worn(h),.5);c=h.mix(w,c,(.66,.46,.27));h.set(Base_Color=c,Roughness=h.rng(d,.1,.6,.26,.50),Normal=h.bump(h.inv(h.rng(d,.0,.6)),.45,.018));h.bs.inputs['Subsurface Weight'].default_value=.08
@material
def pig(h):                                                             # brown-pink, bristled, redder at the snout and the ears, never shaved well
    a,b=h.noise(.9,6,.62,dist=.5),h.noise(16,4,.7,stretch=(1.5,1.5,.45));c=h.mix(h.rng(a,.3,.7),(.235,.098,.052),(.455,.225,.130));c=h.mix(h.mul(h.rng(b,.50,.66),.80),c,(.060,.022,.012));c=h.mix(h.mul(h.rng(h.noise(2.1,6,.7),.54,.68),.6),c,(.105,.036,.022));w=h.rng(h.bend,.02,.35);c=h.mix(h.mul(w,.7),c,(.62,.32,.220));g=grime(h);c=h.mix(h.mul(g,.92),c,(.052,.010,.007))
    h.set(Base_Color=c,Roughness=h.rng(a,.3,.7,.36,.54),Normal=h.bump(b,.75,.020,h.bump(a,.35,.05)));h.bs.inputs['Subsurface Weight'].default_value=.06
@material
def brain(h):                                                           # the floating ones: grey-pink matter, dark red in every fold, slick
    a,b=h.noise(1.2,6,.62),h.noise(4.2,6,.66,dist=1.1);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',b,.5)),.035,.0);c=h.mix(h.rng(a,.3,.7),(.340,.165,.110),(.560,.360,.250));c=h.mix(h.mul(v,.7),c,(.260,.018,.012));k=h.rng(h.bend,.02,-.26);c=h.mix(h.mul(k,.9),c,(.115,.016,.012));g=grime(h);c=h.mix(h.mul(g,.9),c,(.050,.006,.005))
    h.set(Base_Color=c,Roughness=.24,Coat_Weight=.7,Coat_Roughness=.05,Normal=h.bump(b,.22,.015));h.bs.inputs['Subsurface Weight'].default_value=.16
@material
def slime(h):                                                           # a slimer: olive jelly, lighter where it is thin, orange threads in it, dripping wet
    a,b=h.noise(1.0,5,.6,dist=1.3),h.noise(4.6,6,.66,dist=.8);c=h.mix(h.rng(a,.3,.7),(.052,.068,.012),(.235,.265,.052));c=h.mix(h.mul(h.rng(b,.55,.70),.6),c,(.330,.360,.110));th=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(2.4,5,.6,dist=2.0),.5)),.014,.0);c=h.mix(h.mul(th,.8),c,(.42,.120,.018));g=grime(h);c=h.mix(h.mul(g,.9),c,(.018,.024,.005))
    h.set(Base_Color=c,Roughness=.12,Coat_Weight=1.0,Coat_Roughness=.02,Normal=h.bump(h.add(a,h.mul(b,.5)),.50,.04));h.bs.inputs['Subsurface Weight'].default_value=.25
@material
def egg_shell(h):                                                       # leather and stone at once: brown-grey, creased all over, singed near where it glows
    a,b=h.noise(1.6,7,.68,dist=.6),h.noise(7,7,.74);r_=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',b,.5)),.0,.07);c=h.mix(h.rng(a,.3,.7),(.120,.086,.054),(.300,.230,.155));c=h.mix(r_,h.mix(.5,c,(.030,.020,.012)),c);w=h.mul(worn(h),.6);c=h.mix(w,c,(.42,.33,.23));g=grime(h);c=h.mix(h.mul(g,.9),c,(.060,.014,.004));h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.55,.80),Normal=h.bump(h.add(a,h.mul(r_,.5)),.75,.035))
def egg_fire():
    h=M('egg_fire');a=h.noise(2.2,5,.62,dist=1.4);c=h.mix(h.rng(a,.35,.65),(.42,.018,.002),(1.0,.20,.012));h.set(Base_Color=c,Roughness=.30,Emission_Color=c,Emission_Strength=h.rng(a,.3,.7,.20,1.0));return h.m
@material
def boot_leather(h):                                                    # black, spat on and rubbed with a rag, cracked across the toes
    a=h.noise(1.4,6,.62);cr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(4.2,6,.64,stretch=(1.8,.7,1),dist=.9),.5)),.018,.0);c=h.mix(h.rng(a,.3,.7),(.010,.009,.009),(.026,.023,.023));w=h.mul(worn(h),.75);c=h.mix(w,c,(.115,.088,.070));c=h.mix(h.mul(cr,.5),c,(.050,.040,.034));g=grime(h);c=h.mix(h.mul(g,.8),c,(.032,.022,.014))
    h.set(Base_Color=c,Roughness=h.add(h.rng(a,.3,.7,.20,.36),h.mul(g,.4)),Coat_Weight=.35,Coat_Roughness=.10,Normal=h.bump(h.inv(cr),.28,.008,h.bump(h.noise(30,3,.6),.12,.004)))
@material
def denim(h):                                                           # his jeans: twill on the slant, faded on every ridge
    s=h.xyz();tw=h.rng(h.math('SINE',h.mul(h.add(h.add(s[0],s[1]),h.mul(s[2],1.9)),64.0)),-1,1);a=h.noise(1.0,6,.62);c=h.mix(h.rng(a,.3,.7),(.012,.026,.090),(.034,.066,.195));c=h.mix(h.mul(h.rng(tw,.55,.95),.50),c,(.13,.19,.34));w=h.mul(worn(h),.8);c=h.mix(w,c,(.30,.37,.51));g=grime(h);c=h.mix(h.mul(g,.85),c,(.007,.011,.036));h.set(Base_Color=c,Roughness=.86,Normal=h.bump(tw,.45,.006,h.bump(a,.2,.03)),Sheen_Weight=.4)
@material
def frost(h):                                                           # what the freezer leaves: ice, blue in its depth, white and rough on every edge
    a,b=h.noise(1.5,5,.6,dist=.8),h.noise(9,6,.72);c=h.mix(h.rng(a,.3,.7),(.115,.235,.480),(.40,.60,.84));w=h.rng(h.bend,.02,.30);c=h.mix(h.most(w,h.mul(h.rng(b,.56,.70),.7)),c,(.90,.95,1.0));h.set(Base_Color=c,Roughness=h.mix_(w,h.rng(b,.4,.7,.05,.30),.42),Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=(.10,.26,.62),Emission_Strength=.16,Normal=h.bump(b,.22,.012));h.bs.inputs['Subsurface Weight'].default_value=.20
@material
def dish_white(h):                                                      # the expander's dish: moulded, off white, dirty where it was held
    a=h.noise(1.1,5,.6);c=h.mix(h.rng(a,.3,.7),(.46,.42,.42),(.66,.62,.62));c=h.mix(h.mul(worn(h),.4),c,(.80,.77,.76));g=grime(h);c=h.mix(h.mul(g,.85),c,(.062,.048,.046));h.set(Base_Color=c,Roughness=.34,Normal=h.bump(h.noise(30,2,.5),.05,.003))
@material
def fang(h):                                                            # everything here has too many teeth: off-white, brown at the gum
    a=h.noise(2.2,5,.6);c=h.mix(h.rng(a,.3,.7),(.56,.48,.34),(.80,.75,.62));g=grime(h);c=h.mix(h.mul(g,1.0),c,(.115,.030,.014));h.set(Base_Color=c,Roughness=.24,Coat_Weight=.6,Coat_Roughness=.06,Normal=h.bump(h.noise(7,4,.6),.10,.008))
@material
def rubber(h):a=h.noise(26,3,.6);c=h.mix(h.rng(a,.4,.7),(.010,.010,.010),(.034,.032,.031));c=h.mix(h.mul(worn(h),.5),c,(.075,.070,.066));h.set(Base_Color=c,Roughness=.62,Normal=h.bump(a,.25,.005))
@material
def shades_glass(h):h.set(Base_Color=(.004,.004,.006),Metallic=.2,Roughness=.03,Coat_Weight=1.0,Coat_Roughness=.01)
@material
def soda(h):                                                            # a can from nowhere in particular: violet over orange, a cream lightning edge where they meet, printed on aluminium, dented, gone at the rims
    s=h.xyz();b=h.noise(5,6,.7);zz=h.math('PINGPONG',h.mul(s[0],1.0),.62);t=h.add(h.add(s[2],h.mul(s[1],.35)),h.mul(zz,-1.35));w=h.math('PINGPONG',h.add(t,40.0),1.55);k=h.rng(w,.70,.73);ed=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',w,.715)),.085,.070)
    c=h.mix(k,(.72,.170,.008),(.105,.012,.200));c=h.mix(ed,c,(.84,.76,.55));o=h.rng(h.add(h.mul(worn(h),.9),h.mul(h.rng(b,.55,.8),.5)),.50,.56);c=h.mix(o,c,(.60,.60,.61));c=h.mix(h.mul(grime(h),.8),c,(.020,.012,.010))
    h.set(Base_Color=c,Metallic=h.mix_(o,.55,1.0),Roughness=h.mix_(o,.22,.30),Coat_Weight=h.mul(h.inv(o),.5),Coat_Roughness=.06,Normal=h.bump(h.noise(1.6,3,.5),.12,.05))
def lit(name,c,power):h=M(name);a=h.noise(3,3,.5);h.set(Base_Color=c,Roughness=.12,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=h.rng(a,.3,.7,power*.7,power*1.2));return h.m
LIB.update(lamp_red=lambda:lit('lamp_red',(.70,.008,.003),.45),lamp_green=lambda:lit('lamp_green',(.07,.46,.018),.34),lamp_amber=lambda:lit('lamp_amber',(.80,.170,.005),.32),eye_red=lambda:lit('eye_red',(.62,.008,.004),.40),egg_fire=egg_fire)
