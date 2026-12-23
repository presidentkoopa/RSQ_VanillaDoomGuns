# Brutal Doom 64's own surfaces. The same dark place as Doom 64, but somebody has been through it: olive boxes and tan gloves, pale cannons torn off with the shoulder still on, and blood over all of it, red from some things and green from others.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
RED_,GREEN_=((.115,.0025,.002),(.33,.007,.005)),((.010,.070,.006),(.040,.200,.018))
def gored(m,much=.5,seed=0.0,green=False,thick=1.0):
    """What a burst leaves on a thing that is already made (BSPLNEW1, BSPLNEW8; GSPLNEW for the green): round drops standing up wet, small ones thick round the big ones, and what was heavy has run down."""
    p=m.bs.inputs
    def was(k):
        i=p[k]
        if i.is_linked:return i.links[0].from_socket
        v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
    hit=m.rng(m.noise(.62+seed*.017,3,.5,dist=.5),.62-.26*much,.80-.26*much);k=None
    for size,lo in((3.4,.30),(8.5,.36),(17.0,.40)):                                                  # drops: how near a cell's middle, and only where it was hit
        jig=m.n('ShaderNodeTexNoise',i_Scale=size*1.3,i_Detail=3.0);m.L(m.co,jig.inputs[0]);sc=m.n('ShaderNodeVectorMath',operation='SCALE');sc.inputs['Scale'].default_value=.30/size;m.L(jig.outputs[1],sc.inputs[0]);ad=m.n('ShaderNodeVectorMath',operation='ADD');m.L(m.co,ad.inputs[0]);m.L(sc.outputs[0],ad.inputs[1])
        q=m.n('ShaderNodeTexVoronoi',i_Scale=size);m.L(ad.outputs[0],q.inputs[0]);r=m.mul(hit,m.add(lo,.16*much));d=m.math('SUBTRACT',r,m.mul(q.outputs[0],1.0));one=m.mul(m.rng(d,.0,.13),m.rng(hit,.02,.12));k=one if k is None else m.most(k,m.mul(one,.8 if size<9 else .6))
    run=m.noise(2.3+seed*.03,4,.55,stretch=(1.5,1.5,.09),dist=.25);streak=m.mul(m.rng(run,.63-.07*much,.70-.07*much),m.rng(m.noise(.62+seed*.017,3,.5,dist=.5),.52-.24*much,.66-.24*much));k=m.most(k,streak);on=m.rng(k,.10,.24)
    lo_,hi_=GREEN_ if green else RED_;c=m.mix(m.rng(k,.2,.9),hi_,lo_);m.set(Base_Color=m.mix(on,was('Base Color'),c),Metallic=m.mul(was('Metallic'),m.inv(on)),Roughness=m.mix_(on,was('Roughness'),.13))
    n=p['Normal'].links[0].from_socket if p['Normal'].is_linked else None;m.set(Normal=m.bump(k,.8,.035*thick,n));return m
bloodied=gored
@material
def box_olive(h):                                                       # its boxes (AMMOA0, BROKA0, RBX2A0): olive paint on tin, thumbed brown, scraped to grey along every edge, oil in the corners
    a,b,f=h.noise(1.1,6,.62,dist=.6),h.noise(5.5,6,.70),h.noise(22,3,.6);c=h.mix(h.rng(a,.32,.68),(.046,.050,.020),(.098,.100,.042));c=h.mix(h.mul(h.rng(b,.55,.70),.5),c,(.120,.088,.040));sc=h.rng(h.noise(7,3,.6,stretch=(.10,1.6,1.6),dist=.2),.63,.68);c=h.mix(h.mul(sc,.6),c,(.170,.165,.110))
    g=grime(h);c=h.mix(h.mul(g,.94),c,(.012,.010,.005));ch=h.rng(h.add(h.bend,h.mul(h.math('SUBTRACT',b,.5),1.1)),.26,.36);c=h.mix(ch,c,(.260,.255,.230));h.set(Base_Color=c,Metallic=h.mul(ch,.85),Roughness=h.mix_(ch,h.rng(b,.3,.7,.52,.72),.34),Normal=h.bump(h.math('SUBTRACT',h.mul(f,.25),h.add(h.mul(ch,.8),h.mul(sc,.3))),.35,.014))
@material
def glove_tan(h):                                                       # his gloves (PISGA0, MP4BA0): tan hide, wrinkled, black in the folds, shiny where it grips
    a,cr=h.noise(1.3,6,.62),h.noise(1.5,4,.52,stretch=(.55,1.2,1.2),dist=.7);w_=h.mul(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',cr,.5)),.020,.002),h.rng(h.noise(.9,4,.55),.44,.58));pore=h.noise(34,3,.7);c=h.mix(h.rng(a,.3,.7),(.190,.088,.026),(.390,.205,.068));c=h.mix(h.mul(w_,.75),c,(.055,.022,.008));c=h.mix(h.mul(h.rng(h.noise(2.6,6,.66),.50,.70),.55),c,(.130,.056,.018));c=h.mix(h.mul(h.rng(pore,.56,.70),.25),c,(.090,.040,.014))
    g=grime(h);c=h.mix(h.mul(g,.94),c,(.014,.006,.003));w=h.mul(h.rng(h.bend,.06,.46),.65);c=h.mix(w,c,(.560,.340,.140));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,.64,.36),Normal=h.bump(h.math('SUBTRACT',h.mul(pore,.18),h.mul(w_,.9)),.70,.026))
@material
def torn_meat(h):                                                       # the end of whatever came off (TRG5A0, BGB2A0): wet red lumps, white fat between, black where it is deep
    v=h.n('ShaderNodeTexVoronoi',i_Scale=3.4,feature='SMOOTH_F1');wb=h.n('ShaderNodeVectorMath',operation='ADD');nz=h.n('ShaderNodeTexNoise',i_Scale=2.6,i_Detail=5.0);h.L(h.co,nz.inputs[0]);h.L(h.co,wb.inputs[0]);sc=h.n('ShaderNodeVectorMath',operation='SCALE');sc.inputs['Scale'].default_value=.42;h.L(nz.outputs[1],sc.inputs[0]);h.L(sc.outputs[0],wb.inputs[1]);h.L(wb.outputs[0],v.inputs[0]);d=v.outputs[0]
    a,f=h.noise(1.6,6,.64,dist=.7),h.noise(9,6,.7);c=h.mix(h.rng(d,.08,.46),(.420,.022,.018),(.070,.003,.004));c=h.mix(h.mul(h.rng(a,.50,.64),.45),c,(.210,.008,.012));fat=h.mul(h.rng(f,.61,.68),h.rng(a,.55,.42));c=h.mix(h.mul(fat,.8),c,(.700,.450,.340));g=grime(h);c=h.mix(h.mul(g,.95),c,(.016,.001,.001))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(f,.3,.7,.12,.32),Coat_Weight=.9,Coat_Roughness=.05,Normal=h.bump(h.math('SUBTRACT',h.add(h.mul(f,.30),h.mul(fat,.25)),h.mul(d,1.4)),1.0,.075));h.bs.inputs['Subsurface Weight'].default_value=.12
@material
def gut_pale(h):                                                        # what was inside (GUTSA0, XSTOA0): grey-pink rope, thin blue lines on it, red lying in its folds
    a,f=h.noise(1.7,6,.60,dist=.6),h.noise(8,5,.66);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(2.1,6,.60,dist=1.9),.5)),.022,.004);c=h.mix(h.rng(a,.3,.7),(.330,.165,.125),(.560,.360,.270));c=h.mix(h.mul(h.rng(f,.54,.70),.4),c,(.420,.110,.090));c=h.mix(h.mul(v,.7),c,(.130,.050,.095));wetr=h.rng(h.add(h.mul(h.inv(h.rng(h.bend,-.30,.25)),.9),h.mul(h.math('SUBTRACT',a,.5),1.6)),.45,.85);c=h.mix(h.mul(wetr,.92),c,(.190,.006,.005));g=grime(h);c=h.mix(h.mul(g,.9),c,(.040,.002,.002))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(wetr,.34,.12),Coat_Weight=.8,Coat_Roughness=.07,Normal=h.bump(h.add(h.mul(f,.5),h.mul(v,.5)),.40,.020));h.bs.inputs['Subsurface Weight'].default_value=.18
@material
def pink_hide(h):                                                       # the pink one's hide (SARGA1, TRG5A0): bald pig skin, bruised purple, wrinkled at every bend
    a,b=h.noise(1.0,6,.60,dist=.5),h.noise(1.7,5,.56,stretch=(.5,1.3,1.3),dist=.8);w_=h.mul(h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',b,.5)),.017,.001),h.rng(h.noise(1.1,4,.55),.42,.58));p_=h.noise(20,4,.7);c=h.mix(h.rng(a,.3,.7),(.250,.075,.095),(.560,.250,.245));c=h.mix(h.mul(h.rng(p_,.55,.70),.35),c,(.640,.350,.310));c=h.mix(h.mul(h.rng(h.noise(2.1,6,.66),.52,.70),.6),c,(.220,.060,.110));c=h.mix(h.mul(w_,.6),c,(.140,.030,.050));g=grime(h);c=h.mix(h.mul(g,.94),c,(.040,.006,.014));w=h.mul(h.rng(h.bend,.1,.5),.4);c=h.mix(w,c,(.720,.430,.380))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(p_,.3,.7,.40,.58),Normal=h.bump(h.math('SUBTRACT',h.mul(p_,.35),h.mul(w_,.8)),.75,.032));h.bs.inputs['Subsurface Weight'].default_value=.14
@material
def graft_steel(h):                                                     # what they bolt on their demons (CYARA0, CYLGA0, CYBRA1): thick dull zinc, pale, hammered, black smears round the bolts
    a,b,s=h.noise(1.0,6,.60),h.noise(4.4,6,.68),h.noise(2.0,5,.60,stretch=(1.7,1.7,.30),dist=.9);v=h.n('ShaderNodeTexVoronoi',i_Scale=2.3,feature='SMOOTH_F1');h.L(h.co,v.inputs[0]);c=h.mix(h.rng(a,.3,.7),(.185,.200,.215),(.370,.385,.395));c=h.mix(h.mul(h.rng(s,.52,.70),.72),c,(.055,.055,.058));c=h.mix(h.mul(h.rng(b,.58,.72),.4),c,(.150,.085,.050));g=grime(h);c=h.mix(h.mul(g,.94),c,(.014,.010,.010));w=h.mul(worn(h),.9);c=h.mix(w,c,(.68,.69,.70))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.88,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(b,.3,.7,.40,.60),.24),Normal=h.bump(h.add(h.mul(b,.35),h.mul(v.outputs[0],.55)),.45,.040))
@material
def cannon_blue(h):                                                     # its own big guns (LZRGA0, BFGGA0, HDLGA0): blue steel with the sky lying along it in bands, near white and near black
    a,b=h.noise(.9,5,.6),h.noise(8,5,.7);l=h.noise(44,2,.5,stretch=(.05,1,1));c=h.mix(h.rng(a,.3,.7),(.080,.105,.165),(.190,.235,.330));c=h.mix(h.mul(h.rng(b,.60,.74),.3),c,(.040,.045,.060));g=grime(h);c=h.mix(h.mul(g,.94),c,(.003,.004,.009));w=h.mul(worn(h),1.0);c=h.mix(w,c,(.66,.74,.88))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.mix_(w,h.add(h.rng(b,.3,.7,.20,.32),h.mul(l,.07)),.13),Normal=h.bump(h.add(h.mul(b,.4),h.mul(l,.5)),.10,.006))
@material
def rocket_tan(h):                                                      # its rockets (RCK2A0, ROCKA0): tan lacquer on brass, turned rings showing through
    a,b=h.noise(1.2,6,.62),h.noise(7,6,.7);l=h.noise(9,2,.5,stretch=(1,.02,.02));c=h.mix(h.rng(a,.3,.7),(.300,.190,.085),(.430,.290,.140));c=h.mix(h.mul(h.rng(l,.5,.7),.12),c,(.230,.120,.050));g=grime(h);c=h.mix(h.mul(g,.94),c,(.022,.010,.005));ch=h.rng(h.add(h.bend,h.mul(h.math('SUBTRACT',b,.5),1.2)),.30,.42);c=h.mix(ch,c,(.700,.470,.200))
    h.set(Base_Color=c,Metallic=h.most(h.mul(ch,.95),.15),Roughness=h.mix_(ch,h.rng(b,.3,.7,.34,.52),.20),Normal=h.bump(h.math('SUBTRACT',h.mul(l,.2),h.mul(ch,.5)),.22,.010))
@material
def band_red(h):                                                        # the red on everything that goes off (RCK2A0's bands, GSLNA0, HDLGA0's tank): deep paint, sun gone, knocked
    a,b=h.noise(1.2,6,.62,dist=.5),h.noise(6,6,.7);c=h.mix(h.rng(a,.3,.7),(.170,.010,.008),(.330,.026,.016));c=h.mix(h.mul(h.rng(b,.56,.70),.35),c,(.120,.014,.014));g=grime(h);c=h.mix(h.mul(g,.94),c,(.016,.003,.003));ch=h.rng(h.add(h.bend,h.mul(h.math('SUBTRACT',b,.5),1.3)),.30,.40);c=h.mix(ch,c,(.300,.300,.310))
    h.set(Base_Color=c,Metallic=h.mul(ch,.9),Roughness=h.mix_(ch,h.rng(b,.3,.7,.30,.50),.28),Coat_Weight=h.mul(h.inv(ch),.3),Coat_Roughness=.18,Normal=h.bump(h.math('SUBTRACT',h.mul(b,.3),h.mul(ch,.6)),.26,.014))
@material
def stake_bone(h):                                                      # skulls on its stakes and in its goblets (A017A0, POL4A0, BON3A0): boiled brown bone, black sutures, a tide of old red
    a,b=h.noise(1.4,6,.62),h.noise(6,6,.7);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(1.2,8,.72,dist=.5),.5)),.012,.002);c=h.mix(h.rng(a,.3,.7),(.260,.135,.048),(.520,.330,.140));c=h.mix(h.mul(h.rng(b,.55,.70),.4),c,(.330,.120,.050));c=h.mix(h.mul(v,.8),c,(.050,.018,.008));c=h.mix(h.mul(h.rng(h.noise(.7,5,.6,dist=.8),.54,.62),.6),c,(.160,.012,.007));g=grime(h);c=h.mix(h.mul(g,.95),c,(.018,.005,.003));w=h.mul(h.rng(h.bend,.05,.45),.7);c=h.mix(w,c,(.760,.560,.300))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(w,h.rng(b,.3,.7,.46,.62),.34),Normal=h.bump(h.math('SUBTRACT',b,h.mul(v,1.2)),.35,.018));h.bs.inputs['Subsurface Weight'].default_value=.06
def pool(name,pair,fresh=0.0):                                          # a pool of it (FHDB01, BFALL; NUKAGE1): dark and skinned over in plates, wet red in the cracks between
    h=M(name);a=h.noise(1.5,6,.62,dist=1.0);lo,hi=pair;skin=h.rng(a,.46,.52);f=h.noise(6,5,.65);c=h.mix(skin,hi,lo);c=h.mix(h.mul(h.rng(f,.55,.70),.3),c,tuple(x*.35 for x in lo));e=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',a,.50)),.018,.003);c=h.mix(h.mul(e,.6),c,tuple(x*.25 for x in lo));h.set(Base_Color=c,Metallic=0.0,Roughness=h.mix_(skin,.05,.20),Coat_Weight=1.0,Coat_Roughness=.03,Normal=h.bump(h.add(h.mul(skin,.6),h.mul(a,1.0)),.55,.040));h.bs.inputs['Subsurface Weight'].default_value=.05;return h.m
LIB.update(pool_red=lambda:pool('pool_red',RED_),pool_green=lambda:pool('pool_green',GREEN_))
def lamp(name,deep,hot,power,grid=0.0,busy=.35):                          # its lights: uneven, brightest in clots, as its fires are; grid: with the scan lines of a screen
    h=M(name);a=h.noise(1.3,4,.55,dist=1.6);t=h.rng(a,.34,.66);c=h.mix(t,deep,hot);e=h.mix_(t,power*(1-busy),power)
    if grid:z=h.math('SINE',h.mul(h.xyz()[2],grid));e=h.mul(e,h.rng(z,-.2,.6,.45,1.0))
    h.set(Base_Color=deep,Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=e);return h.m
LIB.update(sight_green=lambda:lamp('sight_green',(.004,.180,.012),(.05,.85,.08),.75,40.0),charge_red=lambda:lamp('charge_red',(.55,.004,.004),(1.0,.022,.010),.55),cell_blue=lambda:lamp('cell_blue',(.006,.070,.60),(.020,.22,1.0),.55),night_violet=lambda:lamp('night_violet',(.040,.010,.260),(.22,.08,.80),.45),skull_fire=lambda:lamp('skull_fire',(.90,.10,.004),(1.0,.30,.012),.72,0.0,.6))
