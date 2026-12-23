# Blade of Agony's own surfaces: a whole war's worth of paint on tired steel, enamelled street signs, poured concrete, a moon base in pale grey, and under all of it a green fire that is not alive.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def works_grey(h):                                                      # the guns: grey war-time steel, tool marks left in it, oil gone brown, bright only where a sleeve rubs
    a,b=h.noise(.8,6,.62),h.noise(5,6,.7);ln=h.noise(30,3,.6,stretch=(.10,1,1));c=h.mix(h.rng(a,.3,.7),(.052,.054,.056),(.135,.137,.138));c=h.mix(h.mul(h.rng(b,.56,.72),.5),c,(.085,.062,.040));w=h.mul(worn(h),.9);c=h.mix(w,c,(.46,.46,.45));g=grime(h);c=h.mix(h.mul(g,.88),c,(.010,.008,.006))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.92,h.mul(g,.5)),Roughness=h.add(h.rng(b,.3,.7,.34,.48),h.mul(g,.3)),Normal=h.bump(ln,.20,.004,h.bump(b,.08,.006)))
@material
def hazard_steel(h):                                                    # the flamer's bottles, the shocker: orange bars painted slantwise on black, burnt and scraped
    q=h.xyz();a,b=h.noise(.9,5,.6),h.noise(5,6,.7);t=h.math('FRACT',h.mul(h.add(h.add(q[0],h.mul(q[2],.9)),h.mul(h.math('SUBTRACT',a,.5),.10)),.95));s=h.mul(h.rng(t,.0,.03),h.rng(t,.50,.47));o=h.mix(h.rng(b,.3,.7),(.46,.130,.012),(.72,.255,.030));c=h.mix(s,h.mix(h.rng(b,.3,.7),(.010,.010,.011),(.026,.025,.024)),o);c=h.mix(h.mul(h.rng(a,.58,.76),.75),c,(.018,.011,.008))
    k=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(b,.50,.78),.45)),.47,.55);c=h.mix(k,c,(.27,.25,.23));g=grime(h);c=h.mix(h.mul(g,.85),c,(.009,.006,.004));h.set(Base_Color=c,Metallic=h.mul(k,.8),Roughness=h.mix_(k,.46,.36),Normal=h.bump(h.inv(k),.6,.009,h.bump(b,.08,.008)))
@material
def ambush_paint(h):                                                    # the tanks in the wood: ochre, red-brown and dark green sprayed over each other, and small dots of light on all three
    a,d=h.noise(.55,3,.5,dist=.6),h.noise(.62,3,.5,dist=.9);b=h.noise(6,6,.7);c=h.mix(h.rng(b,.3,.7),(.270,.185,.075),(.370,.265,.125));c=h.mix(h.rng(a,.52,.57),c,(.050,.066,.026));c=h.mix(h.rng(d,.555,.60),c,(.135,.042,.018));v=h.n('ShaderNodeTexVoronoi',i_Scale=3.6);h.L(h.co,v.inputs[0]);dots=h.rng(v.outputs['Distance'],.20,.15);dark=h.most(h.rng(a,.52,.57),h.rng(d,.555,.60));c=h.mix(dots,c,h.mix(dark,(.085,.075,.030),(.360,.265,.120)))
    k=h.rng(h.add(h.mul(worn(h),.85),h.mul(h.rng(b,.52,.80),.40)),.50,.57);c=h.mix(k,c,(.20,.19,.175));g=grime(h);c=h.mix(h.mul(g,.85),c,(.026,.016,.008));h.set(Base_Color=c,Metallic=h.mul(k,.7),Roughness=h.mix_(k,.68,.40),Normal=h.bump(h.inv(k),.5,.008,h.bump(b,.10,.006)))
@material
def winter_wash(h):                                                     # the winter front: whitewash slapped on with a broom over grey-green, coming off in the wet
    a,b=h.noise(.9,6,.66,dist=.5),h.noise(6,6,.72);br=h.noise(3.0,6,.68,stretch=(.35,2.0,2.0));under=h.mix(h.rng(b,.3,.7),(.062,.075,.060),(.115,.130,.105));k=h.rng(h.add(h.mul(a,.60),h.mul(br,.55)),.50,.60);k=h.mul(k,h.inv(h.mul(worn(h),.95)));c=h.mix(k,under,h.mix(h.rng(br,.3,.7),(.52,.54,.55),(.80,.81,.81)))
    w=h.mul(h.rng(worn(h),.55,.9),.85);c=h.mix(w,c,(.27,.27,.265));g=grime(h);c=h.mix(h.mul(g,.85),c,(.050,.040,.028));h.set(Base_Color=c,Metallic=h.mul(w,.7),Roughness=h.mix_(k,.50,.82),Normal=h.bump(h.mul(k,h.add(.6,h.mul(br,.6))),.6,.012,h.bump(b,.08,.006)))
@material
def moon_hull(h):                                                       # the base on the moon: pale grey plate, seams every so often, grey dust that will not come off
    q=h.xyz();a,b=h.noise(.7,5,.6),h.noise(7,6,.7);s=h.most(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(q[2],.62)),.5)),.022,.010),h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.add(h.mul(q[0],.45),.27)),.5)),.016,.008));c=h.mix(h.rng(a,.3,.7),(.280,.290,.300),(.430,.440,.445));c=h.mix(h.mul(h.rng(b,.54,.72),.4),c,(.170,.165,.155));c=h.mix(h.mul(s,.9),c,(.030,.031,.034));w=h.mul(worn(h),.7);c=h.mix(w,c,(.68,.69,.70));g=grime(h);c=h.mix(h.mul(g,.85),c,(.060,.056,.050))
    h.set(Base_Color=c,Metallic=.42,Roughness=h.add(h.rng(b,.3,.7,.34,.50),h.mul(g,.25)),Normal=h.bump(h.inv(s),.7,.012,h.bump(b,.05,.005)))
@material
def beech_ply(h):                                                       # the late war's stocks: thin sheets of beech glued together, every sheet another brown, red varnish on top
    q=h.xyz();a=h.noise(1.0,5,.6);ln=h.noise(9,5,.64,stretch=(.07,1.5,1.5));y=h.mul(h.add(q[2],h.mul(h.math('SUBTRACT',a,.5),.12)),5.2);f=h.math('FLOOR',y);t=h.math('FRACT',h.mul(h.math('SINE',h.mul(f,12.9)),43.7));c=h.mix(t,(.165,.058,.020),(.430,.195,.072));c=h.mix(h.mul(h.rng(ln,.50,.70),.55),c,(.070,.022,.008));gl=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',y),.5)),.455,.49);c=h.mix(h.mul(gl,.8),c,(.040,.013,.006))
    w=h.mul(worn(h),.65);c=h.mix(w,c,(.60,.38,.18));g=grime(h);c=h.mix(h.mul(g,.85),c,(.018,.008,.004));h.set(Base_Color=c,Roughness=h.rng(ln,.3,.7,.32,.48),Coat_Weight=.30,Coat_Roughness=.16,Normal=h.bump(h.math('SUBTRACT',ln,h.mul(gl,.6)),.22,.010))
@material
def pack_canvas(h):                                                     # packs, pouches, parachute bags: thick brown weave, faded where it folds, stained where it sat
    q=h.xyz();u,v=h.math('SINE',h.mul(h.add(q[0],h.mul(q[1],.8)),70.0)),h.math('SINE',h.mul(h.add(q[2],h.mul(q[1],.3)),70.0));wv=h.math('MULTIPLY',u,v);a,b=h.noise(.8,6,.62),h.noise(4,6,.7);c=h.mix(h.rng(a,.3,.7),(.135,.090,.045),(.280,.205,.115));c=h.mix(h.mul(h.rng(b,.55,.72),.5),c,(.075,.046,.022));c=h.mix(h.mul(h.rng(wv,-.2,-.9),.45),c,(.050,.032,.016));w=h.mul(worn(h),.75);c=h.mix(w,c,(.46,.37,.24));g=grime(h);c=h.mix(h.mul(g,.9),c,(.022,.013,.006))
    h.set(Base_Color=c,Roughness=.86,Normal=h.bump(wv,.38,.006,h.bump(b,.30,.018)),Sheen_Weight=.15)
@material
def mask_rubber(h):                                                     # gas masks, hoses: grey-green rubber, powdered, cracked where it bends
    a,b=h.noise(1.0,6,.62),h.noise(8,6,.7);v=h.n('ShaderNodeTexVoronoi',i_Scale=6.5,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);k=h.mul(h.rng(v.outputs[0],.030,.0),h.rng(a,.50,.66));c=h.mix(h.rng(a,.3,.7),(.040,.046,.030),(.105,.115,.076));c=h.mix(h.mul(h.rng(b,.54,.72),.45),c,(.195,.195,.155));c=h.mix(h.mul(k,.8),c,(.010,.010,.007));w=h.mul(worn(h),.55);c=h.mix(w,c,(.215,.215,.165));g=grime(h);c=h.mix(h.mul(g,.85),c,(.008,.009,.005))
    h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.46,.68),Normal=h.bump(h.math('SUBTRACT',b,k),.25,.008))
@material
def board_concrete(h):                                                  # bunkers: concrete with the grain of the boards it was poured between, streaked, pocked
    q=h.xyz();a,b=h.noise(.7,6,.62),h.noise(6,6,.72);ln=h.noise(5,5,.66,stretch=(.10,1.4,1.4));s=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(q[2],1.05)),.5)),.020,.004);st=h.noise(2.2,5,.62,stretch=(2.4,2.4,.12));c=h.mix(h.rng(a,.3,.7),(.170,.164,.148),(.325,.316,.290));c=h.mix(h.mul(h.rng(ln,.52,.70),.40),c,(.115,.108,.094));c=h.mix(h.mul(h.rng(st,.54,.74),.55),c,(.068,.060,.048));v=h.n('ShaderNodeTexVoronoi',i_Scale=2.6);h.L(h.co,v.inputs[0]);p=h.rng(v.outputs['Distance'],.13,.07);c=h.mix(h.mul(h.most(s,p),.8),c,(.050,.046,.040));g=grime(h);c=h.mix(h.mul(g,.8),c,(.030,.027,.022))
    h.set(Base_Color=c,Roughness=.90,Normal=h.bump(h.math('SUBTRACT',h.add(h.mul(ln,.5),h.mul(b,.3)),h.most(s,p)),.7,.022))
def enamelled(name,dark,light,lip=(.60,.60,.56),chip=.45):
    """Signs, tins, bottles: glass fired on to sheet iron, chipped to rust from its edges in."""
    h=M(name);a,b=h.noise(.8,5,.6),h.noise(4.2,6,.7);c=h.mix(h.rng(a,.3,.7),dark,light);c=h.mix(h.mul(h.rng(h.noise(2.4,5,.62,stretch=(2.2,2.2,.14)),.56,.74),.28),c,(.16,.105,.055));k=h.add(h.mul(worn(h),.75),h.mul(h.rng(b,.50,.80),chip));ch=h.rng(k,.52,.55);ru=h.rng(k,.60,.66);c=h.mix(ch,c,lip);c=h.mix(ru,c,h.mix(h.rng(b,.4,.7),(.150,.050,.017),(.050,.024,.013)));g=grime(h);c=h.mix(h.mul(g,.8),c,(.022,.016,.011))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(h.mix_(ch,.16,.70),h.mul(g,.3)),Coat_Weight=h.mul(h.inv(ch),.6),Coat_Roughness=.05,Normal=h.bump(h.math('SUBTRACT',1.0,h.add(h.mul(ch,.7),h.mul(ru,.3))),.7,.012));return h.m
LIB.update(street_blue=lambda:enamelled('street_blue',(.006,.020,.110),(.012,.042,.200)),minen_red=lambda:enamelled('minen_red',(.300,.008,.008),(.500,.020,.014)),sign_cream=lambda:enamelled('sign_cream',(.560,.535,.460),(.760,.735,.650),(.40,.36,.30)),diver_orange=lambda:enamelled('diver_orange',(.420,.120,.012),(.660,.225,.030),(.36,.30,.24),.52))
@material
def rocket_bronze(h):                                                   # the little Nebelwerfer's tubes: copper-brown steel, blued and blistered by every launch
    a,b=h.noise(.9,6,.62,dist=.8),h.noise(6,6,.72);c=h.mix(h.rng(a,.3,.7),(.130,.055,.026),(.330,.165,.085));c=h.mix(h.mul(h.rng(a,.56,.74),.75),c,(.060,.042,.060));c=h.mix(h.mul(h.rng(b,.58,.74),.6),c,(.030,.016,.010));w=h.mul(worn(h),.9);c=h.mix(w,c,(.68,.42,.24));g=grime(h);c=h.mix(h.mul(g,.9),c,(.010,.005,.003));h.set(Base_Color=c,Metallic=.90,Roughness=h.add(h.rng(b,.3,.7,.30,.48),h.mul(g,.35)),Normal=h.bump(b,.30,.010))
@material
def lantern_copper(h):                                                  # lanterns and compasses: orange copper handled for forty years, green down in the seams
    a,b=h.noise(1.0,6,.6,dist=.6),h.noise(6,6,.7);c=h.mix(h.rng(a,.3,.7),(.360,.140,.052),(.760,.370,.165));c=h.mix(h.mul(h.rng(b,.56,.74),.45),c,(.120,.050,.026));w=h.mul(worn(h),.85);c=h.mix(w,c,(.98,.66,.42));g=grime(h);c=h.mix(h.mul(g,.90),c,h.mix(h.rng(b,.4,.6),(.022,.013,.008),(.045,.110,.075)));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.7)),Roughness=h.add(h.rng(b,.3,.7,.20,.34),h.mul(g,.45)),Normal=h.bump(b,.10,.006))
@material
def bunker_rust(h):                                                     # locks, hinges, spades left out all winter: flaking, red over brown over black
    a,b=h.noise(1.1,7,.66,dist=.5),h.noise(6,7,.75);c=h.mix(h.rng(b,.3,.7),(.052,.022,.012),(.255,.092,.032));c=h.mix(h.rng(a,.52,.60),c,h.mix(h.rng(b,.4,.7),(.050,.047,.045),(.125,.118,.110)));w=h.mul(worn(h),.75);c=h.mix(w,c,(.36,.33,.31));g=grime(h);c=h.mix(h.mul(g,.8),c,(.013,.007,.004));m=h.most(w,h.mul(h.rng(a,.52,.60),.7));h.set(Base_Color=c,Metallic=m,Roughness=h.mix_(m,.88,.46),Normal=h.bump(b,.55,.022))
@material
def crate_green(h):                                                     # ammunition boxes: rough boards, one coat of green, wood showing wherever a rope went round
    q=h.xyz();a,b=h.noise(.9,5,.6),h.noise(5,6,.7);ln=h.noise(5,6,.68,stretch=(.09,1.6,1.6),dist=.4);s=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(q[2],.80)),.5)),.024,.010);c=h.mix(h.rng(a,.3,.7),(.030,.060,.024),(.072,.125,.052));k=h.rng(h.add(h.mul(worn(h),.8),h.mul(h.rng(ln,.50,.74),.50)),.50,.62);c=h.mix(k,c,h.mix(h.rng(ln,.3,.7),(.155,.090,.040),(.330,.215,.110)));c=h.mix(h.mul(s,.92),c,(.012,.010,.006));g=grime(h);c=h.mix(h.mul(g,.85),c,(.018,.013,.007))
    h.set(Base_Color=c,Roughness=.76,Normal=h.bump(h.math('SUBTRACT',ln,h.mul(s,1.2)),.55,.018))
@material
def shell_brass(h):                                                     # the eighty-eight's case: brown brass, water-marked, drawn lines all the way up
    a,b=h.noise(.9,6,.62,dist=.8),h.noise(6,6,.7);ln=h.noise(24,3,.6,stretch=(1,1,.06));c=h.mix(h.rng(a,.3,.7),(.215,.125,.036),(.520,.345,.120));c=h.mix(h.mul(h.rng(b,.56,.72),.5),c,(.085,.042,.018));w=h.mul(worn(h),.85);c=h.mix(w,c,(.88,.66,.32));g=grime(h);c=h.mix(h.mul(g,.9),c,(.016,.009,.004));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(a,.3,.7,.24,.40),h.mul(g,.35)),Normal=h.bump(ln,.10,.003))
@material
def rope_hemp(h):                                                       # rope off the grapnel: three strands, pale, oily
    q=h.xyz();t=h.math('SINE',h.mul(h.add(h.add(q[0],q[1]),h.mul(q[2],1.2)),34.0));a,b=h.noise(1.2,5,.6),h.noise(12,5,.7);c=h.mix(h.rng(a,.3,.7),(.230,.140,.060),(.470,.330,.170));c=h.mix(h.mul(h.rng(t,-.3,-1.0),.8),c,(.060,.030,.012));g=grime(h);c=h.mix(h.mul(g,.85),c,(.024,.012,.005));h.set(Base_Color=c,Roughness=.88,Normal=h.bump(h.add(t,h.mul(b,.4)),.55,.014))
@material
def news_paper(h):                                                      # targets, letters, the front page: cheap paper going yellow, folded once in four
    q=h.xyz();a,b=h.noise(.8,6,.62),h.noise(9,5,.7,stretch=(1.4,1.4,.5));f=h.most(h.rng(h.math('ABSOLUTE',q[0]),.018,.0),h.rng(h.math('ABSOLUTE',q[2]),.018,.0));c=h.mix(h.rng(a,.3,.7),(.500,.420,.270),(.700,.630,.460));c=h.mix(h.mul(h.rng(b,.58,.74),.3),c,(.330,.235,.120));g=grime(h);c=h.mix(h.mul(g,.8),c,(.190,.110,.045));h.set(Base_Color=c,Roughness=.86,Normal=h.bump(b,.14,.005))
@material
def slate_board(h):                                                     # the briefing room's blackboard: wiped a thousand times, the last plan still in it
    a,b=h.noise(.8,6,.66,stretch=(.5,1.4,1.4),dist=.7),h.noise(9,6,.75);c=h.mix(h.rng(a,.34,.72),(.014,.017,.016),(.078,.085,.082));c=h.mix(h.mul(h.rng(b,.58,.75),.25),c,(.17,.18,.175));h.set(Base_Color=c,Roughness=.72,Normal=h.bump(b,.08,.004))
@material
def xray_film(h):                                                       # a plate held up to a lamp: blue-black, shiny, a thumb mark
    a,b=h.noise(1.1,6,.62),h.noise(5,5,.66);c=h.mix(h.rng(a,.3,.7),(.004,.011,.017),(.010,.032,.044));h.set(Base_Color=c,Roughness=h.rng(b,.4,.7,.09,.24),Coat_Weight=.5,Coat_Roughness=.05)
@material
def blue_print(h):                                                      # what they were building: a drawing office's blue, washed out along its folds
    q=h.xyz();a,b=h.noise(.9,6,.64),h.noise(8,5,.7);f=h.most(h.rng(h.math('ABSOLUTE',q[0]),.05,.0),h.rng(h.math('ABSOLUTE',q[2]),.05,.0));c=h.mix(h.rng(a,.3,.7),(.014,.052,.150),(.034,.100,.245));c=h.mix(h.mul(h.rng(b,.56,.74),.3),c,(.120,.190,.300));h.set(Base_Color=c,Roughness=.84,Normal=h.bump(b,.10,.004))
@material
def agony_steel(h):                                                     # the blade the game is named after: old grey steel gone blotched, and its edges smoulder green
    a,b=h.noise(1.0,6,.66,dist=1.0),h.noise(5,6,.72);c=h.mix(h.rng(a,.3,.7),(.048,.050,.055),(.235,.240,.245));c=h.mix(h.mul(h.rng(b,.55,.70),.7),c,(.022,.026,.027));k=h.rng(h.bend,.12,.42);k=h.mul(k,h.rng(h.noise(1.6,5,.62),.40,.58));c=h.mix(k,c,(.030,.52,.33));g=grime(h);c=h.mix(h.mul(g,.85),c,(.006,.014,.012));h.set(Base_Color=c,Metallic=h.mul(h.inv(k),.95),Roughness=h.rng(b,.3,.7,.26,.44),Normal=h.bump(b,.30,.010),Emission_Color=(.010,.80,.42),Emission_Strength=h.mul(k,.8))
@material
def soul_fire(h):                                                       # what is in the dead soldiers: green, colder than fire, white at its heart
    a=h.noise(1.1,5,.62,stretch=(1.3,1.3,.5),dist=1.6);c=h.mix(h.rng(a,.30,.56),(.001,.105,.062),(.004,.420,.235));c=h.mix(h.rng(a,.58,.76),c,(.270,.940,.620));h.set(Base_Color=c,Roughness=.42,Emission_Color=c,Emission_Strength=.45,Normal=h.bump(a,.20,.03));h.bs.inputs['Subsurface Weight'].default_value=.10
@material
def arc_glass(h):                                                       # the Tesla gun's window: smoked violet glass, one thread of lightning that never holds still
    n=h.noise(1.0,6,.66,stretch=(1.7,1.7,.45),dist=1.4);k=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',n,.5)),.016,.002);gl=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',n,.5)),.13,.0);c=h.mix(gl,(.028,.002,.055),(.230,.018,.430));c=h.mix(k,c,(.88,.66,1.0));h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=h.mix(k,(.200,.008,.480),(.82,.55,1.0)),Emission_Strength=h.add(h.mul(gl,.38),h.mul(k,1.5)))
def lamp_(name,heart,rim,power,rough=.12):
    """Lamps: their own colour at the rim, nearly white at the heart."""
    h=M(name);f=h.n('ShaderNodeLayerWeight');f.inputs[0].default_value=.4;e=h.rng(f.outputs['Facing'],.12,.80);c=h.mix(e,heart,rim);h.set(Base_Color=rim,Roughness=rough,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(moon_lamp=lambda:lamp_('moon_lamp',(.070,.95,.040),(.012,.42,.010),.30),alarm_lamp=lambda:lamp_('alarm_lamp',(1.0,.020,.010),(.50,.004,.003),.42),oil_light=lambda:lamp_('oil_light',(1.0,.40,.075),(.85,.170,.012),.62,.3))
