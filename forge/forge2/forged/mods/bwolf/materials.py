# Brutal Wolfenstein II's own surfaces, read off its pistol, axe, cells, warheads, prison stone and case files. docs/mods/bwolf/KIT.md says which picture each came from.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
@material
def oxblood_bakelite(h):                                                # the P38's grips: red-brown resin, streaked, shiny where the palm has been
    a,b=h.noise(1.0,6,.62,stretch=(.5,1.3,1.3),dist=1.2),h.noise(6,5,.7);c=h.mix(h.rng(a,.30,.70),(.060,.010,.006),(.240,.040,.020));c=h.mix(h.mul(h.rng(b,.58,.74),.5),c,(.330,.085,.035));g=grime(h);c=h.mix(h.mul(g,.93),c,(.010,.004,.003));w=h.mul(worn(h),.75);c=h.mix(w,c,(.430,.150,.085))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(g,h.rng(a,.3,.7,.20,.36),.75),Coat_Weight=.35,Normal=h.bump(b,.16,.008))
@material
def war_black(h):                                                       # blueing gone thin: black, brown under it, bare on every edge
    a,b=h.noise(1.3,7,.63),h.noise(9,5,.7);c=h.mix(h.rng(a,.3,.7),(.012,.013,.017),(.040,.042,.052));c=h.mix(h.mul(h.rng(h.noise(2.4,6,.66,dist=.7),.55,.70),.65),c,(.085,.050,.026));g=grime(h);c=h.mix(h.mul(g,.9),c,(.006,.005,.004));w=worn(h);c=h.mix(w,c,(.50,.51,.54))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.96,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(a,.3,.7,.30,.50),.20),Normal=h.bump(b,.22,.008))
@material
def knight_turquoise(h):                                                # the throwing axe, torn off a suit of armour: enamel the colour of a swimming pool, gone to black iron at its edges
    a,b=h.noise(1.2,6,.62),h.noise(5,6,.68);c=h.mix(h.rng(a,.30,.70),(.010,.150,.165),(.045,.460,.460));f_=h.rng(h.add(h.mul(worn(h),.80),h.mul(b,.55)),.52,.57);iron=h.mix(h.rng(b,.3,.7),(.020,.024,.028),(.260,.280,.300));c=h.mix(f_,c,iron);g=grime(h);c=h.mix(h.mul(g,.9),c,(.004,.014,.016))
    h.set(Base_Color=c,Metallic=h.mix_(f_,.25,1.0),Roughness=h.mix_(f_,h.rng(a,.3,.7,.22,.36),.40),Normal=h.bump(h.inv(f_),.55,.012,h.bump(b,.12,.008)))
def cell(name,deep,bright,core):                                        # what is in a Tesla cell: a lit tube, white down the middle, never still
    h=M(name);s=h.noise(1.5,5,.66,stretch=(2.2,2.2,.35),dist=2.6);arc=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',s,.5)),.024,.0);f=h.n('ShaderNodeLayerWeight',i_Blend=.42).outputs[1];c=h.mix(h.rng(s,.32,.68),deep,bright);c=h.mix(h.mul(arc,.9),c,core);c=h.mix(h.mul(f,.8),c,tuple(x*.30 for x in deep))
    h.set(Base_Color=c,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mul(h.inv(h.mul(f,.75)),h.add(.42,h.mul(arc,1.5))));return h.m
LIB.update(cell_cyan=lambda:cell('cell_cyan',(.006,.150,.230),(.040,.560,.680),(.70,1.0,1.0)),cell_violet=lambda:cell('cell_violet',(.130,.010,.200),(.560,.090,.640),(1.0,.75,1.0)))
@material
def warhead_grey(h):                                                    # the nose of a Panzerfaust: field paint over pressed sheet, scraped by the crate it came in
    a,b=h.noise(1.0,6,.6),h.noise(4.5,6,.7,stretch=(2.4,.6,.6));c=h.mix(h.rng(a,.3,.7),(.105,.108,.095),(.220,.225,.200));s_=h.rng(h.add(h.mul(worn(h),.8),h.mul(b,.5)),.54,.60);c=h.mix(s_,c,(.40,.40,.41));g=grime(h);r_=h.mul(g,h.rng(b,.36,.60));c=h.mix(h.mul(g,.85),c,(.018,.014,.010));c=h.mix(h.mul(r_,.8),c,(.170,.062,.020))
    h.set(Base_Color=c,Metallic=h.mix_(s_,.05,1.0),Roughness=h.mix_(s_,.62,.34),Normal=h.bump(h.inv(s_),.30,.010,h.bump(a,.10,.02)))
@material
def ammo_olive(h):                                                      # belt boxes: nearly black green, dust in the corners and thumb-shine on the lid
    a,b=h.noise(1.1,6,.6),h.noise(7,5,.7);c=h.mix(h.rng(a,.3,.7),(.022,.032,.014),(.062,.080,.036));w=worn(h);f_=h.rng(h.add(h.mul(w,.8),h.mul(b,.5)),.55,.60);c=h.mix(f_,c,(.30,.30,.28));g=grime(h);c=h.mix(h.mul(g,.85),c,(.130,.100,.062));h.set(Base_Color=c,Metallic=h.mix_(f_,.05,1.0),Roughness=h.mix_(f_,.55,.32),Normal=h.bump(h.inv(f_),.35,.010))
@material
def lid_leather(h):                                                     # brown leather of holsters and the spear's grip, cracked dry
    v=h.n('ShaderNodeTexVoronoi',i_Scale=5.5,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);k=h.rng(v.outputs[0],.05,.0);a=h.noise(1.2,6,.62);c=h.mix(h.rng(a,.3,.7),(.070,.030,.012),(.210,.105,.045));c=h.mix(h.mul(k,.8),c,(.016,.008,.004));w=h.mul(worn(h),.8);c=h.mix(w,c,(.40,.24,.13));g=grime(h);c=h.mix(h.mul(g,.9),c,(.010,.006,.004))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(a,.3,.7,.42,.68),Normal=h.bump(h.inv(k),.40,.012))
@material
def gore_wall(h):                                                       # its red: a wall somebody hit, dried dark in the cracks and still wet on top
    v=h.n('ShaderNodeTexVoronoi',i_Scale=1.7,feature='DISTANCE_TO_EDGE');d=h.noise(1.4,6,.66,dist=1.6);w_=h.n('ShaderNodeVectorMath');w_.operation='ADD';h.L(h.co,w_.inputs[0]);h.L(d,w_.inputs[1]);h.L(w_.outputs[0],v.inputs[0]);k=h.rng(v.outputs[0],.075,.0);c=h.mix(h.rng(d,.3,.7),(.110,.004,.003),(.400,.016,.010));c=h.mix(k,c,(.014,.002,.002));g=grime(h);c=h.mix(h.mul(g,.9),c,(.010,.002,.002))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(k,h.rng(d,.35,.65,.10,.34),.8),Coat_Weight=.5,Normal=h.bump(h.inv(k),.8,.030))
@material
def file_card(h):                                                       # the reports between levels: buff card, tea, rust off a paper clip
    a,b=h.noise(.8,6,.6),h.noise(13,3,.6,stretch=(.4,1,1.6));c=h.mix(h.rng(a,.3,.7),(.400,.320,.200),(.620,.540,.380));r_=h.rng(h.noise(.55,3,.5),.62,.70);c=h.mix(h.mul(r_,.30),c,(.260,.160,.080));g=grime(h);c=h.mix(h.mul(g,.7),c,(.110,.075,.040));h.set(Base_Color=c,Metallic=0.0,Roughness=.88,Normal=h.bump(b,.25,.006))
@material
def ember(h):                                                           # the vent row under a warhead, and the burn behind a rocket
    a=h.noise(2.2,5,.62,dist=1.0);c=h.mix(h.rng(a,.32,.72),(.30,.010,.002),(1.0,.24,.016));h.set(Base_Color=h.mix(.6,c,(.02,.008,.004)),Roughness=.5,Emission_Color=c,Emission_Strength=h.rng(a,.3,.7,.30,.95))
@material
def grey_blocks(h):                                                     # the prison's hewn stone: cold grey, soot at the foot, pale where it is struck
    a,b=h.noise(.9,7,.64),h.noise(5,6,.7);c=h.mix(h.rng(a,.3,.7),(.095,.098,.105),(.300,.305,.315));c=h.mix(h.mul(h.rng(b,.56,.72),.5),c,(.055,.055,.060));w=h.mul(worn(h),.8);c=h.mix(w,c,(.52,.52,.53));g=grime(h);c=h.mix(h.mul(g,.95),c,(.008,.008,.009));h.set(Base_Color=c,Metallic=0.0,Roughness=.86,Normal=h.bump(b,.5,.022,h.bump(a,.3,.03)))
@material
def hull_red(h):                                                        # shotgun shells: waxed red paper, brown at the crimp
    a,b=h.noise(1.4,6,.6),h.noise(9,4,.6,stretch=(2,2,.2));c=h.mix(h.rng(a,.3,.7),(.260,.012,.008),(.520,.040,.022));g=grime(h);c=h.mix(h.mul(g,.8),c,(.070,.018,.008));w=h.mul(worn(h),.6);c=h.mix(w,c,(.62,.22,.16));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(a,.3,.7,.30,.48),Normal=h.bump(b,.15,.006))
@material
def hell_hide(h):                                                       # the hell guard: burnt brown skin, tight, redder where it folds
    a,b=h.noise(1.3,7,.64),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),(.170,.070,.030),(.420,.205,.095));g=grime(h);c=h.mix(h.mul(g,.85),c,(.075,.010,.006));v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.6,5,.6,dist=1.4),.5)),.020,.0);c=h.mix(h.mul(v,.5),c,(.150,.030,.020));w=h.mul(worn(h),.6);c=h.mix(w,c,(.560,.330,.180))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.40,.60),Normal=h.bump(b,.30,.012));h.bs.inputs['Subsurface Weight'].default_value=.06
@material
def rust_ceramic(h):                                                    # the Tesla gun's insulators: brick-red glaze, black in every groove, chalk where it chipped
    a,b=h.noise(1.2,6,.6),h.noise(6,5,.7);c=h.mix(h.rng(a,.3,.7),(.170,.034,.014),(.420,.105,.040));g=grime(h);c=h.mix(h.mul(g,.95),c,(.014,.008,.006));w=h.rng(h.add(h.mul(worn(h),.8),h.mul(b,.5)),.60,.64);c=h.mix(w,c,(.50,.40,.32));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,.16,.8),Coat_Weight=.6,Normal=h.bump(b,.12,.008))
def death_steel(name,lo,hi,edge):                                       # the Leichenfaust's two coats: dark, cold, with a bloom on it like a plum
    h=M(name);a,b=h.noise(.9,7,.62),h.noise(5,6,.68);c=h.mix(h.rng(a,.3,.7),lo,hi);f=h.n('ShaderNodeLayerWeight',i_Blend=.35).outputs[1];c=h.mix(h.mul(f,.5),c,edge);g=grime(h);c=h.mix(h.mul(g,.92),c,(.005,.005,.008));w=worn(h);c=h.mix(w,c,(.45,.50,.56));h.set(Base_Color=c,Metallic=.85,Roughness=h.mix_(w,h.rng(b,.3,.7,.30,.48),.22),Normal=h.bump(b,.14,.008));return h.m
LIB.update(death_blue=lambda:death_steel('death_blue',(.010,.028,.042),(.040,.095,.130),(.100,.260,.330)),death_violet=lambda:death_steel('death_violet',(.030,.006,.036),(.105,.025,.125),(.330,.090,.380)))
@material
def nebel_brown(h):                                                     # the Nebelwerfer's barrels: brown paint cooked by its own fire, black toward the mouths
    a,b=h.noise(1.0,6,.62),h.noise(5,6,.7);c=h.mix(h.rng(a,.3,.7),(.110,.050,.018),(.290,.140,.052));c=h.mix(h.mul(h.rng(b,.50,.68),.7),c,(.022,.014,.010));g=grime(h);c=h.mix(h.mul(g,.9),c,(.008,.006,.005));w=h.mul(worn(h),.9);c=h.mix(w,c,(.42,.40,.37));h.set(Base_Color=c,Metallic=h.mix_(w,.25,1.0),Roughness=h.rng(a,.3,.7,.42,.66),Normal=h.bump(b,.25,.012))
@material
def loot_gold(h):                                                       # treasure: butter yellow, dirty orange in its corners, picked up and counted
    a=h.noise(1.8,6,.6);c=h.mix(h.rng(a,.3,.7),(.72,.42,.060),(.95,.66,.17));g=h.most(grime(h),h.rng(h.ao(.40,6),.80,.35));c=h.mix(h.mul(g,.9),c,(.220,.080,.008));w=worn(h);c=h.mix(w,c,(1.0,.88,.48));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(a,.3,.7,.20,.34),h.mul(g,.25)),Normal=h.bump(a,.20,.02))
@material
def all_blue(h):                                                        # the Blau MP40: dipped whole in one blue, sights and all, rubbed to black on the corners
    a,b=h.noise(1.0,6,.6),h.noise(6,5,.7);c=h.mix(h.rng(a,.3,.7),(.008,.014,.200),(.022,.045,.480));g=grime(h);c=h.mix(h.mul(g,.9),c,(.002,.003,.040));w=h.rng(h.add(h.mul(worn(h),.8),h.mul(b,.45)),.56,.62);c=h.mix(w,c,(.080,.085,.110));h.set(Base_Color=c,Metallic=h.mix_(w,.15,.9),Roughness=h.mix_(w,h.rng(a,.3,.7,.26,.40),.36),Normal=h.bump(h.inv(w),.35,.010))
@material
def plain_card(h):                                                      # buff board of the shell packets and the dials: thumbed, foxed at its edges, no print on it
    a,b=h.noise(.7,5,.6),h.noise(26,4,.7,stretch=(1,1,3));c=h.mix(h.rng(a,.32,.68),(.330,.225,.115),(.450,.330,.185));c=h.mix(h.mul(h.rng(b,.5,.75),.35),c,(.240,.155,.075));g=grime(h);c=h.mix(h.mul(g,.8),c,(.060,.035,.018))
    h.set(Base_Color=c,Metallic=0.0,Roughness=.88,Normal=h.bump(b,.20,.010))
