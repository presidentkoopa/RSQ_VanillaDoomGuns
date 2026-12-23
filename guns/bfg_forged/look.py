# Doom's BFG 9000. Pale paint over cast steel, black under it, brown where it has been hot. It has been carried through all of Deimos by people in a hurry, and it burst once.
def upright(h):n=h.n('ShaderNodeSeparateXYZ');h.L(h.n('ShaderNodeTexCoord').outputs['Normal'],n.inputs[0]);return h.math('SUBTRACT',1.0,h.math('ABSOLUTE',n.outputs[2]),cl=True)
def near(h,at,r,soft=1.2):                                              # 1 at a place, 0 further off than r: for what happened there and nowhere else
    q=h.xyz();d=[h.math('SUBTRACT',q[i],float(at[i])) for i in range(3)];d2=h.add(h.add(h.mul(d[0],d[0]),h.mul(d[1],d[1])),h.mul(d[2],d[2]));return h.rng(h.add(h.math('SQRT',d2),h.mul(h.math('SUBTRACT',h.noise(.9,5,.65),.5),2.4*soft)),r,r*.35)
def stencil(h,pic,how,c,keep=None,much=.92):                            # paint through a cut card: fuzzy where it did not lie flat, rubbed thin in patches
    uv,face=on_board(h,PB[pic],how);k=h.mul(h.mul(im(h,uv,'paint_'+pic+'_2.png')[0],face),h.rng(h.add(h.noise(1.3,5,.62),h.mul(h.noise(9,4,.7),.35)),.42,.58,.50,1.0))
    return h.mix(h.mul(h.mul(k,keep) if keep is not None else k,much),c,(.016,.016,.017))
PB=json.load(open(W_+'paint.json')) if os.path.exists(W_+'paint.json') else {}
def hide(name,light=1.0,chips=1.0,rust=1.0,marks=(),hot=None):
    """The pale paint: thick, yellowed in patches, gone at the corners to a black undercoat and then to steel, rust run down from the bare places, oil where lids open."""
    h=M(name);q=h.xyz();up=upright(h);big,mid,fine=h.noise(.16,5,.6),h.noise(1.1,7,.64),h.noise(8,6,.7)
    c=h.mix(h.rng(big,.36,.64),(.300*light,.298*light,.276*light),(.440*light,.440*light,.420*light));c=h.mix(h.mul(h.rng(mid,.50,.74),.45),c,(.250*light,.240*light,.205*light))
    run=h.mul(h.rng(h.noise(1.5,5,.62,stretch=(1.0,1.0,.09),dist=.25),.55,.70),h.mul(up,h.rng(big,.40,.60)));c=h.mix(h.mul(run,.62),c,(.105,.088,.066))
    for at,r,col,k in marks:c=h.mix(h.mul(near(h,at,r),k),c,col)
    if hot:c=h.mix(h.mul(h.rng(h.add(q[0],h.mul(h.math('SUBTRACT',mid,.5),9.0)),*hot),.55),c,(.075,.062,.050))
    for p,how in PAINT.get(name,()):c=stencil(h,p,how,c,h.rng(q[2],5.9,6.3) if how=='top' else None)
    e=h.add(h.mul(h.rng(h.bend,.10,.46),h.rng(h.noise(.42,5,.62),.40,.62,.10,1.15)),h.mul(h.math('SUBTRACT',fine,.5),1.1));few=h.mul(h.rng(h.noise(.75,7,.72),.635,.665),h.rng(big,.46,.55))
    k=h.math('MULTIPLY',h.most(e,h.mul(few,.62)),chips,cl=True);bare,steel_=h.rng(k,.42,.46),h.rng(k,.60,.66)
    c=h.mix(bare,c,(.030,.028,.027));rs=h.mul(h.rng(h.noise(3.1,7,.72),.46,.62),rust);c=h.mix(steel_,c,h.mix(rs,(.33,.33,.325),(.130,.052,.020)))
    g=h.most(grime(h),h.rng(h.ao(3.2,8),.46,.24));c=h.mix(h.mul(g,.90),c,(.018,.015,.012));h.set(Base_Color=c,Metallic=h.mul(steel_,h.math('SUBTRACT',1.0,h.mul(rs,.8))),Roughness=h.add(h.mix_(steel_,h.rng(mid,.3,.7,.40,.56),.36),h.mul(g,.28)),Normal=h.bump(h.math('SUBTRACT',1.0,h.add(h.mul(bare,.65),h.mul(steel_,.35))),.9,.014,h.bump(h.noise(16,3,.55),.10,.004)));return h
SOOT_,RUST_,OIL_=(.030,.026,.022),(.150,.062,.024),(.060,.050,.038)
PAINT=dict(box=[('right','side'),('left','left')],tail=[('shoulder','top')]) if PB else {}
box_=hide('box',marks=[((-.2,-5.4,.9),8.6,SOOT_,.85),((2.6,-5.4,5.6),4.6,SOOT_,.70),((5.2,-5.4,8.2),3.2,SOOT_,.45),((-14,-5.4,-1.6),3.4,RUST_,.80),((-13.5,5.4,-1.9),3.0,RUST_,.70),((-9,5.4,-1.0),6.0,OIL_,.75),((-9,-5.4,-.6),5.2,OIL_,.75),((2.5,5.4,-2.8),3.6,RUST_,.70),((8.5,5.4,1.5),4.0,OIL_,.45)],hot=(10.5,15.5))
if 'stamp' in PB:engraved(box_,'paint_stamp',PB['stamp'],'left',stand=.03,polish=0,ground=(.014,.012,.010),paint=True)
MT['box']=box_.m
MT['tail']=hide('tail',chips=1.12,marks=[((-34,-7,7.4),5.5,(.215,.195,.160),.55),((-30,7,7.4),6.5,(.215,.195,.160),.55),((-44.6,0,3),4.0,SOOT_,.50),((-20.6,0,7.6),5.6,OIL_,.75),((-36,0,7.6),4.2,SOOT_,.45)]).m
MT['top']=hide('top',1.06,marks=[((14,0,14),6.0,OIL_,.55),((-11,0,12.5),3.4,OIL_,.6)],hot=(18,34)).m;MT['column']=hide('column',1.05,1.1,hot=(26.5,33.5)).m
arm_=hide('arm',.80,1.25,1.5,marks=[((-20,-6.3,4.6),4.5,RUST_,.8)]).m
for k in('h1l','h1r','h2l','h2r','s1l','s1r','s2l','s2r'):MT[k]=arm_
def black(name,much=1.0,rust=.5,hot=None,base=1.0):
    """Blued black as the shotgun's is, but this one was never leaned on walls: no scratches painted, only the marks that are cut in it. Browned toward the mouth by its own fire."""
    h=M(name);q=h.xyz();big,mid,fine=h.noise(.26,4),h.noise(1.9,7,.65),h.noise(50,2,.5,stretch=(.08,1,1));c=h.mix(h.rng(mid,.32,.68),tuple(x*base for x in(.0125,.0130,.0140)),tuple(x*base for x in(.030,.031,.033)));c=h.mix(h.rng(big,.44,.68,0,.60),c,tuple(x*base for x in(.050,.050,.050)))
    fr=h.mul(h.rng(h.noise(5,8,.74),.58,.70),h.rng(big,.62,.40));c=h.mix(h.mul(fr,rust),c,(.092,.046,.022))
    if hot:c=h.mix(h.mul(h.rng(h.add(q[0],h.mul(h.math('SUBTRACT',mid,.5),11.0)),*hot),.72),c,h.mix(h.rng(mid,.35,.65),(.040,.023,.013),(.078,.044,.023)))
    w=h.mul(worn(h),much);c=h.mix(w,c,(.36,.355,.35));g=grime(h);c=h.mix(h.mul(g,.78),c,(.010,.0085,.007));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),h.mul(fr,.45))),Roughness=h.add(h.add(h.rng(mid,.3,.7,.26,.42),h.mul(g,.32)),h.mul(fr,.28)),Normal=h.bump(fr,.35,.006,h.bump(mid,.10,.01,h.bump(fine,.08,.002))));return h.m
MT['head']=black('head',1.05,.55,(36,50),1.25);MT['frame']=black('frame',.95,.7);MT['chamber']=black('chamber',.8,.5,(14,40),1.5);MT['bulkhead']=black('bulkhead',1.3,.8,(30,33),1.9)
MT['guard']=MT['collars']=MT['collars2']=MT['brackets']=MT['hatch']=MT['bezels']=black('fittings',1.25,.45,None,1.1)
def lips():                                                             # what every shot goes past: scaled brown, straw and blue in the metal under it, licked bright on the inside edge
    h=M('lips');a,b=h.noise(.7,6,.65,dist=1.2),h.noise(4.5,7,.7);c=h.mix(h.rng(a,.34,.66),(.034,.019,.011),(.090,.050,.026));c=h.mix(h.mul(h.rng(a,.56,.64),.55),c,(.120,.085,.040));c=h.mix(h.mul(h.rng(a,.42,.34),.60),c,(.030,.034,.050))
    sc=h.rng(b,.52,.62);c=h.mix(h.mul(sc,.6),c,(.014,.011,.009));_finish(h,c,.9,h.rng(b,.3,.7,.34,.56),h.bump(b,.40,.02),(.44,.41,.38),1.15);return h.m
MT['rim']=lips()
def bright(name,base=(.60,.595,.585),dull=(.36,.352,.340),hot=0.0):
    """Bare steel that somebody wipes: a haze on it, water marks, small pits, never a mirror all over."""
    h=M(name);big,mid,pit=h.noise(.45,5,.6),h.noise(2.6,7,.66),h.rng(h.noise(6.5,7,.74),.625,.70);c=h.mix(h.rng(big,.36,.64),dull,base);c=h.mix(h.mul(h.rng(mid,.54,.72),.4),c,tuple(x*.55 for x in dull));c=h.mix(h.mul(pit,.75),c,(.070,.048,.032))
    if hot:c=h.mix(h.mul(h.rng(mid,.44,.62),hot),c,(.200,.150,.090))
    c=h.mix(h.mul(worn(h),.6),c,(.78,.775,.76));g=grime(h);c=h.mix(h.mul(g,.86),c,(.020,.016,.012));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(h.most(g,pit),.5)),Roughness=h.add(h.add(h.rng(big,.35,.65,.38,.20),h.mul(g,.35)),h.mul(pit,.3)),Normal=h.bump(h.math('SUBTRACT',1.0,pit),.4,.008,h.bump(h.noise(60,2,.5,stretch=(1,1,.10)),.08,.002)));return h
MT['pipe']=MT['pipe2']=bright('pipe').m;MT['bands']=bright('bands',hot=.35).m;MT['loops']=MT['socket']=bright('loops').m
for k in('screws','rivets','studs','cage','ring','pins_h','pins_s','trigger'):MT[k]=LIB['steel']() if k=='screws' else MT['screws']
r_=bright('rotor',(.56,.55,.535),(.27,.262,.250),.5);r_.set(Emission_Color=(.05,1.0,.20),Emission_Strength=r_.mul(r_.rng(r_.xyz()[0],27.0,16.7),.22));MT['rotor']=r_.m       # the eye is on it, though it was baked away from the eye
t_=bright('tooth',(.52,.50,.47),(.20,.185,.165),.7);MT.update({'tooth%d'%k:t_.m for k in range(1,7)})
def china():                                                            # insulators: glazed, crazed, smoked
    h=M('china');a,b=h.noise(1.4,6,.6),h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(3.4,4,.6,dist=1.2),.5)),.012,.0);c=h.mix(h.rng(a,.34,.66),(.34,.300,.235),(.60,.560,.470));c=h.mix(h.mul(b,.8),c,(.060,.045,.030));g=h.rng(h.ao(.6,8),.75,.25);c=h.mix(h.mul(g,.85),c,(.030,.023,.017));h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(.18,h.mul(g,.5)),Coat_Weight=.5,Coat_Roughness=.10);return h.m
_c=china();MT.update({'pot%d'%k:_c for k in range(1,7)})
def wound(name,soot=.55):                                               # copper wire, varnished once, cooked since: black in the grooves, violet and straw on the backs
    h=M(name);q=h.xyz();a=h.noise(.55,6,.62,dist=.8);c=h.mix(h.rng(a,.32,.68),(.110,.036,.017),(.330,.125,.058));c=h.mix(h.mul(h.rng(a,.60,.72),.5),c,(.150,.080,.085));c=h.mix(h.mul(h.rng(h.add(q[0],h.mul(h.math('SUBTRACT',a,.5),16.0)),32,50),soot),c,(.028,.018,.012))
    d=h.rng(h.bend,.02,-.30);c=h.mix(h.mul(d,.85),c,(.014,.008,.006));c=h.mix(h.mul(h.rng(h.bend,.22,.55),.45),c,(.62,.30,.17));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(d,.5)),Roughness=h.add(h.rng(a,.3,.7,.28,.46),h.mul(d,.3)));return h.m
MT['coil']=wound('coil');MT['windings']=wound('windings',0.0)
def hazard():                                                           # a piece of a door: stripes, much older than the gun
    h=M('hazard');q=h.xyz();s=h.math('SINE',h.mul(h.add(q[0],h.mul(q[2],1.15)),2.05));big,mid=h.noise(.5,5),h.noise(2.2,7,.68);c=h.mix(h.rng(s,-.06,.06),(.022,.020,.019),h.mix(h.rng(big,.35,.65),(.300,.115,.030),(.430,.180,.050)))
    k=h.add(h.mul(h.rng(h.bend,.10,.45),.9),h.mul(h.rng(mid,.52,.80),.75));c=h.mix(h.rng(k,.38,.42),c,(.120,.050,.021));st=h.rng(k,.62,.68);c=h.mix(st,c,(.30,.295,.285));g=grime(h);c=h.mix(h.mul(g,.8),c,(.016,.012,.009))
    h.set(Base_Color=c,Metallic=h.mul(st,.95),Roughness=h.add(h.mix_(st,.60,.36),h.mul(g,.2)),Normal=h.bump(h.math('SUBTRACT',1.0,h.rng(k,.38,.66)),.8,.012,h.bump(mid,.25,.02)));return h.m
MT['patch']=hazard()
def rubber(name,brown=0.0):
    h=M(name);big,peb=h.noise(.7,5),h.noise(26,3,.55);c=h.mix(h.rng(big,.35,.65),(.013,.013,.0135),(.032,.031,.030));c=h.mix(h.mul(h.rng(big,.46,.66),brown),c,(.085,.050,.028));cr=h.rng(h.noise(3.2,6,.72,dist=1.0),.60,.66);c=h.mix(h.mul(cr,.5),c,(.070,.064,.058))
    _finish(h,c,0.0,h.rng(big,.42,.66,.66,.42),h.bump(peb,.30,.006,h.bump(h.math('SUBTRACT',1.0,cr),.4,.01)),(.115,.105,.095),.8,(.026,.019,.014));return h.m
MT['grip']=rubber('grip',.65);MT['fore']=rubber('fore',.40);_s=rubber('shoe');MT.update({k:_s for k in('h3l','h3r','s3l','s3r')})
# ---- what gives light. It is asleep: the red is banked down, the amber never goes out, and neither does the eye
def lampglass(name,deep,wake,lo,hi):
    h=M(name);q=h.xyz();sw=h.noise(2.4,3,.5);h.set(Base_Color=deep,Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=wake,Emission_Strength=h.mul(h.rng(q[0],-19.0,-14.0,.12,1.0),h.rng(sw,.3,.7,lo,hi)));return h.m
MT['red']=lampglass('red',(.110,.003,.003),(1.0,.014,.006),.16,.34);MT['amber']=lampglass('amber',(.40,.12,.012),(1.0,.34,.045),.45,.85)
def eyeball():
    h=M('eyeball');a=h.noise(1.1,5,.62,dist=2.4);b=h.noise(3.4,4,.6,dist=1.6);v=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',b,.5)),.09,.0);k=h.add(h.rng(a,.36,.66,.10,1.05),h.mul(v,1.5));h.set(Base_Color=(.004,.10,.022),Roughness=.06,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=h.mix(h.rng(k,.5,2.2),(.012,.60,.07),(.40,1.0,.36)),Emission_Strength=h.mul(k,1.35));return h.m
MT['eye']=eyeball()

CAM=dict(hero=((-.34,-1,.36),(2,0,-1),128,0,.52),left=((.30,1,.30),(2,0,-1),128,0,.52),throat=((1,-.20,.10),(38,0,-.4),62,0,.80),shoulder=((-.75,-.42,.70),(-30,-1,5),56,0,.80),mend=((-.05,-1,.14),(-3,-5.4,2.6),44,0,.62),bands=((.16,-1,.20),(22,0,3),46,0,.62),work=((-.95,-.30,.62),(-2,0,6),86,0,.75),floor=((-.42,-1,.42),(0,0,6),165,0,.62))
STAGE=dict(fstop=11,wall=70,exp=.55)
def pose(shot):                                                         # its arms are up or they are folded, not both
    for n in(['pins_h']+[k for k in MT if k[0]=='h' and k[1:2].isdigit()]) if shot=='floor' else (['pins_s']+[k for k in MT if k[0]=='s' and k[1:2].isdigit()]):
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o)
# baked in the light: what turns, what folds, what stands deep in the throat, and the winding out of its cage
APART=dict(rotor=(0,0,160),windings=(0,0,160),coil=(0,0,-160),trigger=(0,0,-50))
APART.update({'%s%d'%(n,k):(0,0,220+30*k) for n in('tooth','pot') for k in range(1,7)})
APART.update({'%s%d%s'%(a,i,s):(-200 if a=='s' else 0,(1 if s=='l' else -1)*(60+30*i),0) for a in'hs' for i in(1,2,3) for s in'lr'})
