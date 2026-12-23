# Doom 2's chaingun. No gold, no scrollwork. Black steel, grey frames, brown paint, bright discs: the drawing's own four colours, after some years of it.
def gunblack(name,much=1.0,rust=.55):
    """Blued black, deep and even once (the shotgun's). Now thin to grey on its edges, scratched where it has been leaned on walls, brown freckles that oil has held."""
    h=M(name);big,mid,fine=h.noise(.40,4),h.noise(2.6,7,.65),h.noise(55,2,.5,stretch=(.08,1,1))
    c=h.mix(h.rng(mid,.32,.68),(.011,.0125,.015),(.026,.030,.036));c=h.mix(h.rng(big,.42,.68,0,.60),c,(.045,.046,.047))
    sc=h.mul(h.most(h.rng(h.noise(1.1,2,.5,stretch=(.22,1.2,7.0),dist=.35),.70,.725),h.rng(h.noise(1.3,2,.5,stretch=(1.4,1.2,.20),dist=.5),.715,.74)),h.rng(big,.50,.64));fr=h.mul(h.rng(h.noise(7,8,.74),.60,.70),h.rng(big,.60,.40))
    c=h.mix(h.mul(fr,rust),c,(.105,.052,.026));w=h.most(h.mul(worn(h),much),h.mul(sc,.30));c=h.mix(w,c,(.42,.42,.42));g=grime(h);c=h.mix(h.mul(g,.75),c,(.011,.009,.007))
    r=h.add(h.rng(mid,.3,.7,.20,.33),h.mul(g,.35));r=h.add(r,h.mul(fr,.30));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),h.mul(fr,.45))),Roughness=r,Normal=h.bump(fr,.35,.006,h.bump(fine,.10,.002)));h.heatbase=c
    return h
def greysteel(name,dark=(.070,.069,.067),light=(.165,.163,.158),rub=(.50,.50,.49),rust=.5,rough=(.30,.46),much=1.0,dirt=.78):
    """Cast steel that was never finished finely: grey, blotched by oil, rust begun in its corners, bright where gloves and belts go."""
    h=M(name);big,mid,fine=h.noise(.45,5,.6),h.noise(3.1,7,.66),h.noise(34,3,.6);c=h.mix(h.rng(mid,.30,.70),dark,light);c=h.mix(h.rng(big,.45,.70,0,.45),c,tuple(x*.55 for x in dark))
    ru=h.mul(h.most(h.mul(h.rng(h.ao(.8,6),.70,.25),.8),h.rng(h.noise(4.4,8,.74),.60,.70)),h.rng(big,.62,.42));c=h.mix(h.mul(ru,rust),c,(.120,.052,.021))
    sc=h.mul(h.rng(h.noise(1.2,2,.5,stretch=(.25,1.1,6.0),dist=.4),.70,.73),h.rng(big,.42,.60));c=h.mix(h.most(h.mul(worn(h),much),h.mul(sc,.35)),c,rub);g=grime(h);c=h.mix(h.mul(g,dirt),c,(.013,.010,.008))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.64*dirt),h.mul(ru,.6*rust))),Roughness=h.add(h.rng(mid,.3,.7,*rough),h.most(h.mul(g,.3),h.mul(ru,.3))),Normal=h.bump(ru,.3,.006,h.bump(fine,.14,.004)));return h
def longwood(name,light=1.0):
    """The shotgun's walnut, its figure turned to run down a grip."""
    h=M(name);g_=h.noise(.62,7,.62,stretch=(1.5,1.5,.16),dist=1.3);ln=h.noise(5.0,4,.6,stretch=(1.6,1.6,.05));big=h.noise(.28,4)
    c=h.mix(h.rng(g_,.30,.68),tuple(x*light for x in(.034,.011,.005)),tuple(x*light for x in(.205,.074,.026)));c=h.mix(h.rng(ln,.50,.70,0,.62),c,(.030,.011,.005))
    c=h.mix(h.rng(big,.52,.72,0,.45),c,tuple(x*light for x in(.30,.125,.046)));c=h.mix(h.mul(worn(h),.55),c,(.40,.21,.10));g=grime(h);c=h.mix(h.mul(g,.80),c,(.014,.007,.004))
    dent=h.rng(h.noise(1.9,3,.5),.70,.76);h.set(Base_Color=h.mix(h.mul(dent,.5),c,(.040,.016,.007)),Metallic=0.0,Roughness=h.add(h.rng(ln,.4,.7,.30,.48),h.mul(g,.2)),Coat_Weight=.35,Coat_Roughness=.22,Normal=h.bump(h.math('SUBTRACT',1.0,dent),.5,.03,h.bump(ln,.20,.008)));return h
def even(h,much=.8):
    """What goes round is lit from above in a bake, and would carry its dark side round with it. In the baked look alone, what faces down is painted lighter and what faces up darker by as much as the sky differs."""
    if not(BAKE and A.get('kind','COMBINED')=='COMBINED' and not A.get('f2')):return h.m
    s=h.bs.inputs['Base Color'].links[0].from_socket;q=h.n('ShaderNodeSeparateXYZ');h.L(h.n('ShaderNodeNewGeometry').outputs['Normal'],q.inputs[0]);r=h.n('ShaderNodeValToRGB');e=r.color_ramp.elements
    for i,(p,k) in enumerate(((0,1.0),(1,.25),(.44,1.0),(.56,.46),(.78,.40))):                 # half of how much, as a ramp stops at 1
        x=e[i] if i<2 else e.new(p);x.position=p;x.color=(k,k,k,1)
    h.L(h.rng(q.outputs[2],-1,1),r.inputs[0]);f=h.add(h.mul(h.mul(h.rgb(r.outputs[0])[0],2.0),much),1-much);v=h.n('ShaderNodeVectorMath',operation='SCALE');h.L(s,v.inputs[0]);h.L(f,v.inputs['Scale']);h.L(v.outputs[0],h.bs.inputs['Base Color']);return h.m

MT['wedge']=gunblack('wedge',1.35,.7).m;MT['backplate']=gunblack('backplate',1.3,.5).m;MT['frame']=gunblack('frame',1.1,.9).m;MT['drum']=gunblack('drum',1.15,.7).m;MT['guard']=MT['handle']=MT['grip']=gunblack('holds',1.35,.6).m
MT['ammobox']=greysteel('ammobox',(.030,.031,.030),(.072,.073,.068),(.36,.36,.35),.75).m
MT['housing']=greysteel('housing',much=1.15).m;MT['box']=greysteel('box',much=1.15).m;MT['tray']=greysteel('tray',(.13,.13,.13),(.27,.268,.262),(.62,.62,.61),.35,(.22,.36)).m
MT['louvres']=MT['bridge']=MT['port']=greysteel('fittings',(.15,.149,.146),(.30,.298,.292),(.62,.62,.61),.4,(.26,.40)).m
MT['patch']=greysteel('patch',(.13,.115,.10),(.25,.235,.215),(.55,.54,.52),1.3,(.38,.56)).m
def brown(h):
    """The brown sides: the drawing's one colour. Old ochre paint gone dark with oil, orange towards the front of each box where the weather gets behind it, chipped to rust and then to steel."""
    big,mid,spot=h.noise(.50,5,.6),h.noise(3.6,7,.66),h.noise(5.5,7,.74);x=h.xyz()[0]
    front=h.most(h.mul(h.rng(x,5.2,9.2),h.math('LESS_THAN',x,10.0)),h.rng(x,18.5,24.6));t=h.math('ADD',h.mul(front,.75),h.mul(h.math('SUBTRACT',big,.5),1.8),cl=True)
    c=h.mix(h.rng(big,.30,.70),(.068,.040,.016),(.122,.072,.029));c=h.mix(t,c,(.190,.083,.031));c=h.mix(h.mul(h.rng(mid,.52,.78),.35),c,(.185,.115,.055))
    run=h.rng(h.noise(1.6,4,.6,stretch=(2.4,1,.16),dist=.3),.56,.70);c=h.mix(h.mul(run,.45),c,(.050,.024,.010))
    k=h.add(h.mul(worn(h),.80),h.mul(h.mul(h.rng(spot,.57,.68),h.rng(big,.36,.56)),.70));pr,st=h.rng(k,.50,.54),h.rng(k,.63,.68);c=h.mix(pr,c,(.125,.042,.015));c=h.mix(st,c,(.30,.29,.28));g=grime(h);c=h.mix(h.mul(g,.75),c,(.016,.010,.006))
    h.set(Base_Color=c,Metallic=h.mul(st,.95),Roughness=h.add(h.mix_(pr,h.rng(mid,.3,.7,.40,.56),h.mix_(st,.80,.36)),h.mul(g,.2)),Normal=h.bump(h.math('SUBTRACT',1.0,h.add(h.mul(pr,.6),h.mul(st,.4))),.8,.012,h.bump(mid,.12,.01)));return h.m
MT['sheets']=brown(M('sheets'))
def hot(h,much=1.0):
    """The colours steel takes near the muzzle: straw first, then purple, then blue, and burnt grey at the lip."""
    x=h.add(h.xyz()[0],h.mul(h.math('SUBTRACT',h.noise(.55,4),.5),3.2));r=h.n('ShaderNodeValToRGB');e=r.color_ramp.elements
    for i,(p,c) in enumerate(((.0,(.115,.105,.095)),(1.0,(.120,.112,.105)),(.22,(.230,.155,.072)),(.40,(.125,.058,.072)),(.58,(.034,.055,.150)),(.80,(.060,.092,.140)))):
        k=e[i] if i<2 else e.new(p);k.position=p;k.color=(*c,1)
    h.L(h.rng(x,53.0,67.0),r.inputs[0]);s=h.bs.inputs['Base Color'].links[0].from_socket;h.set(Base_Color=h.mix(h.mul(h.rng(x,52.5,57.0),much),s,r.outputs[0]));return h
for k_ in range(1,6):MT['barrel%d'%k_]=None
b_=even(hot(gunblack('barrels',.9,.5),.60))
for k_ in range(1,6):MT['barrel%d'%k_]=b_
MT['oddbarrel']=even(hot(greysteel('oddbarrel',(.19,.188,.182),(.34,.336,.326),(.66,.66,.65),.25,(.22,.34)),.38))
d_=even(greysteel('discs',(.27,.268,.262),(.47,.467,.458),(.74,.74,.73),.12,(.17,.30),dirt=.34))
for k_ in(1,2,3):MT['disc%d'%k_]=d_
MT['studs']=even(greysteel('studs',(.32,.318,.31),(.50,.497,.488),(.76,.76,.75),.3,(.18,.30)));MT['axle']=greysteel('axle',(.16,.159,.155),(.33,.328,.32),(.64,.64,.63),.4,(.20,.34)).m;MT['bolts']=greysteel('bolts',(.34,.338,.33),(.52,.516,.505),(.78,.78,.77),.15,(.15,.26)).m
MT['drumbolts']=MT['screws']=greysteel('screws',(.075,.074,.072),(.19,.188,.182),(.55,.55,.54),.8,(.28,.42)).m;MT['rivets']=greysteel('rivets',(.17,.165,.158),(.30,.295,.285),(.62,.62,.61),.6).m;MT['trigger']=greysteel('trigger',(.17,.169,.165),(.32,.318,.31),(.66,.66,.65),.2,(.20,.32)).m
@material
def windings(h):                                                        # copper: bare and bright on the bars, brown varnish on the wire, black in the cuts
    x=h.xyz()[0];mid=h.noise(3.0,7,.62);bare=h.math('LESS_THAN',x,-6.8);c=h.mix(h.rng(mid,.3,.7),(.30,.085,.026),(.52,.175,.060));c=h.mix(bare,c,h.mix(h.rng(mid,.3,.7),(.55,.20,.085),(.80,.36,.18)))
    g=grime(h);c=h.mix(h.mul(g,.85),c,(.012,.008,.006));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.add(h.mix_(bare,.36,.22),h.mul(g,.3)))
MT['armature']=LIB['windings']()
MT['scales']=longwood('scales',1.1).m
def rubber():
    h=M('rubber');big,peb=h.noise(.7,5),h.noise(26,3,.55);c=h.mix(h.rng(big,.35,.65),(.012,.012,.013),(.030,.029,.028));cr=h.rng(h.noise(3.2,6,.72,dist=1.0),.60,.66);c=h.mix(h.mul(cr,.6),c,(.075,.070,.064))
    _finish(h,c,0.0,h.rng(big,.42,.66,.66,.50),h.bump(peb,.30,.006,h.bump(h.math('SUBTRACT',1.0,cr),.4,.01)),(.10,.095,.09),.7,(.030,.022,.016));return h.m
MT['sleeve']=MT['cables']=rubber()
p_=M('plate_');
def oldbrass(h):
    mid=h.noise(3.4,7,.64);c=h.mix(h.rng(mid,.3,.7),(.235,.135,.044),(.50,.32,.115));g=grime(h);c=h.mix(h.mul(worn(h),.8),c,(.80,.58,.27));c=h.mix(h.mul(g,.8),c,(.030,.018,.009));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(mid,.3,.7,.24,.40),h.mul(g,.35)),Normal=h.bump(mid,.06,.006));return h
oldbrass(p_)
if os.path.exists(W_+'plate_1.png'):engraved(p_,'plate',json.load(open(W_+'stamp.json'))['plate'],'top',stand=.03,polish=0,ground=(.012,.009,.007))
MT['nameplate']=p_.m;MT['rods']=MT['glands']=MT['brasses']=MT['bead']=oldbrass(M('fitbrass')).m
@material
def slug(h):mid=h.noise(5,6,.6);_finish(h,h.mix(h.rng(mid,.3,.7),(.36,.125,.055),(.58,.24,.115)),1.0,h.rng(mid,.3,.7,.20,.32),h.bump(mid,.05,.004),(.85,.50,.32),.6,(.020,.012,.008))
s_,c_,l_=LIB['slug'](),LIB['brass'](),greysteel('links',(.028,.029,.030),(.075,.076,.076),(.34,.34,.34),.35).m
for k_ in list(range(1,9)):MT['case%d'%k_],MT['ball%d'%k_],MT['link%d'%k_]=c_,s_,l_
for k_ in list(range(1,7)):MT['mcase%d'%k_],MT['mball%d'%k_],MT['mlink%d'%k_]=c_,s_,l_
CAM=dict(hero=((-.30,-1,.30),(25,0,-2.0),124,0,.44),eye=((-.92,.24,.46),(9,0,3),92,0,.80),lid=((-.70,-.34,.72),(8.5,0,6.5),46,0,.72),muzzle=((1,-.55,.28),(60,0,0),56,0,.80))
STAGE=dict(fstop=11,wall=70,exp=.55)
# what comes out, and what is under something that comes off, is lit out in the open; so is what turns behind something that does not
APART={k+str(i):(0,0,90) for k in('case','ball','link') for i in range(1,9)};APART.update({k+str(i):(0,0,90) for k in('mcase','mball','mlink') for i in range(1,7)});APART.update(ammobox=(0,0,-60),armature=(0,50,30),bolts=(0,0,45),disc1=(0,0,150))      # (the three discs wear disc1's picture: it is lit alone, or the front one would wear the shadow between the pair)
