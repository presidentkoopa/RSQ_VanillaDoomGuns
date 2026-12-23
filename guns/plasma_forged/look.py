# Doom's plasma rifle. A machine that somebody has kept running: black steel, a grey casting, tan paint over iron, copper and porcelain inside. Its light is blue, and there is little of it.
SB=json.load(open(W_+'stamp.json')) if os.path.exists(W_+'stamp.json') else {}
px=lambda p:(p-8.9)*1.5
pz=lambda q:(6.5-q)*1.5
def _was(h,k):
    i=h.bs.inputs[k]
    if i.is_linked:return i.links[0].from_socket
    v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
def over(h,mask,colour,rough=None,metal=None):
    """Something lying on a material that is already made: soot, ash, a stain."""
    h.set(Base_Color=h.mix(mask,_was(h,'Base Color'),colour))
    if rough is not None:h.set(Roughness=h.mix_(mask,_was(h,'Roughness'),rough))
    if metal is not None:h.set(Metallic=h.mix_(mask,_was(h,'Metallic'),metal))
def gunblack(name,much=1.0,rust=.55,light=1.0):
    """The shotgun's: blued black, thin to grey on its edges, scratched where it has been leaned on walls, brown freckles that oil has held. light: a casting is greyer than a plate."""
    h=M(name);big,mid,fine=h.noise(.40,4),h.noise(2.6,7,.65),h.noise(55,2,.5,stretch=(.08,1,1));L_=lambda *c:tuple(x*light for x in c)
    c=h.mix(h.rng(mid,.32,.68),L_(.011,.0125,.015),L_(.026,.030,.036));c=h.mix(h.rng(big,.42,.68,0,.60),c,L_(.045,.046,.047))
    sc=h.mul(h.most(h.rng(h.noise(1.1,2,.5,stretch=(.22,1.2,7.0),dist=.35),.70,.725),h.rng(h.noise(1.3,2,.5,stretch=(1.4,1.2,.20),dist=.5),.715,.74)),h.rng(big,.50,.64));fr=h.mul(h.rng(h.noise(7,8,.74),.60,.70),h.rng(big,.60,.40))
    c=h.mix(h.mul(fr,rust),c,(.105,.052,.026));w=h.most(h.mul(worn(h),much),h.mul(sc,.30));c=h.mix(w,c,(.42,.42,.42));g=grime(h);c=h.mix(h.mul(g,.75),c,(.011,.009,.007))
    r=h.add(h.rng(mid,.3,.7,.20,.33),h.mul(g,.35));r=h.add(r,h.mul(fr,.30));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),h.mul(fr,.45))),Roughness=r,Normal=h.bump(fr,.35,.006,h.bump(fine,.10,.002)))
    return h
# the shell: burnt round the panel at the back. Soot close to it, and pale ash where the heat stopped
s=gunblack('shell',1.15,.75);sp=s.xyz();n_=s.noise(1.1,6,.62)
near=s.add(s.rng(sp[0],px(-.2),px(-.2)+3.4,0,1),s.mul(s.math('SUBTRACT',n_,.5),.9))
over(s,s.mul(s.mul(s.rng(near,.30,.48),s.rng(near,.85,.55)),.62),(.165,.125,.088),.62,.25);over(s,s.mul(s.rng(near,.40,.18),.88),(.010,.008,.007),.80,.10)
MT['shell']=s.m
f=gunblack('frame',1.5,1.0,2.7)
for k,w in(('stampr','side'),('stampl','left')):
    if k in SB:engraved(f,k,SB[k],w,stand=.03,polish=0,ground=(.012,.010,.009))
MT['frame']=f.m;MT['grip']=gunblack('grip',1.6,.6,2.3).m;MT['guard']=gunblack('guard',1.4,.5,1.2).m;MT['handle']=gunblack('handle',1.7,.6,1.6).m
MT['neck']=MT['neck2']=gunblack('neck',.8,.5).m
h=gunblack('head',1.4,.9,1.8);sp=h.xyz()                                 # four slots breathe through it: their lips are smoked
hot=h.mul(h.rng(h.noise(.9,5,.6),.36,.62),h.rng(sp[2],pz(6.6),pz(3.6)));over(h,h.mul(hot,.35),(.090,.062,.042),.55);MT['head']=h.m
MT['cell']=gunblack('cell',1.35,.5,1.15).m
# ---- tan paint over iron: eight fins
def tan(name):
    painted(name,(.355,.232,.132),(.215,.138,.076),primer=(.070,.074,.040),chips=1.7,gloss=.52,under=(.30,.30,.30));h=M.all[-1];sp=h.xyz();a=h.noise(.8,6,.62);b=h.noise(3.4,6,.65)
    over(h,h.mul(h.mul(h.rng(a,.50,.66),h.rng(b,.35,.62)),.80),(.098,.108,.046),.64)                      # olive in patches: the drawing's
    over(h,h.mul(h.rng(sp[2],-3.0,-6.4),h.rng(a,.30,.60,.15,.70)),(.050,.038,.026),.70)                   # and dirt from below, where it is set down
    st=h.rng(h.noise(1.5,6,.66,stretch=(1,1,.22)),.55,.70);over(h,h.mul(st,.45),(.085,.058,.034),.66)              # what has run down it, and the gaps smoked by what is between
    over(h,h.mul(h.rng(h.ao(1.3,8),.80,.35),.70),(.045,.034,.024),.70);return h.m
t_=tan('fins')
for i in range(1,9):MT['fin%d'%i]=t_
MT['ends']=tan('ends')
# ---- rubber
def rubber(name='rubber',a=(.012,.012,.013),b=(.030,.029,.028),crack=(.075,.070,.064),rub=(.10,.095,.09)):
    h=M(name);big,peb=h.noise(.7,5),h.noise(26,3,.55);c=h.mix(h.rng(big,.35,.65),a,b);cr=h.rng(h.noise(3.2,6,.72,dist=1.0),.60,.66);c=h.mix(h.mul(cr,.6),c,crack)
    _finish(h,c,0.0,h.rng(big,.42,.66,.66,.50),h.bump(peb,.30,.006,h.bump(h.math('SUBTRACT',1.0,cr),.4,.01)),rub,.7,(.030,.022,.016));return h.m
MT['rubber']=MT['heel']=rubber();MT['pad']=LIB['bakelite']()
MT['hoses']=rubber('hoses',(.040,.044,.020),(.085,.092,.046),(.150,.145,.090),(.17,.17,.11));MT['redhose']=rubber('redhose',(.165,.020,.012),(.290,.042,.024),(.36,.12,.08),(.42,.17,.12))
# ---- the panel: a wall sign's green, its letters, and not one of its edges painted
painted('panel',(.150,.185,.135),(.095,.120,.088),primer=(.20,.10,.055),chips=1.15,gloss=.52);p=M.all[-1]
_on=on_board
def on_board(m,box,how='side',axis=(0,0),reach=None):
    if how!='back':return _on(m,box,how,axis,reach)
    sp=m.xyz();nn=m.n('ShaderNodeSeparateXYZ');m.L(m.n('ShaderNodeTexCoord').outputs['Normal'],nn.inputs[0]);cm=m.n('ShaderNodeCombineXYZ')
    m.L(m.rng(m.mul(sp[1],-1.0),box[0],box[1]),cm.inputs[0]);m.L(m.rng(sp[2],box[2],box[3]),cm.inputs[1]);return cm.outputs[0],m.rng(m.mul(nn.outputs[0],-1.0),.35,.60)
if 'sign' in SB:
    uv,fc=on_board(p,SB['sign'],'back');ink=p.mul(p.mul(im(p,uv,'sign_2.png')[0],fc),p.mul(p.rng(p.noise(2.6,7,.7),.62,.44),p.inv(p.mul(worn(p),.9))));over(p,p.mul(ink,.88),(.52,.49,.40),.58,0.0)
a=p.noise(1.3,5,.6);over(p,p.mul(p.rng(a,.52,.70),.5),(.035,.028,.020),.72);MT['panel']=p.m
# ---- metals
def plain(name,a,b,r0,r1,rust=.35,soot=None):
    """Bare steel that has lived out of doors: not bright, brown in its corners."""
    h=M(name);mid,big,fine=h.noise(3.4,7,.64),h.noise(.6,5,.6),h.noise(60,2,.5,stretch=(.12,1,1));c=h.mix(h.rng(mid,.3,.7),a,b);c=h.mix(h.rng(big,.45,.70,0,.5),c,tuple(x*.55 for x in a))
    fr=h.mul(h.rng(h.noise(6,8,.74),.56,.68),h.rng(big,.62,.40));c=h.mix(h.mul(fr,rust),c,(.120,.056,.026));dg=h.rng(h.noise(8,2,.5,stretch=(1,.5,.5)),.74,.80)
    _finish(h,c,h.math('SUBTRACT',1.0,h.mul(fr,.5)),h.add(h.rng(mid,.3,.7,r0,r1),h.mul(fr,.3)),h.bump(fr,.3,.005,h.bump(h.math('SUBTRACT',1.0,dg),.25,.012,h.bump(fine,.10,.002))),(.60,.60,.59),.75,(.020,.015,.011));return h
fc=plain('face',(.150,.152,.155),(.255,.257,.260),.30,.44,.45);sp=fc.xyz();dy=sp[1];dz=fc.math('SUBTRACT',sp[2],3.0);rad=fc.math('SQRT',fc.add(fc.mul(dy,dy),fc.mul(fc.mul(dz,dz),1.7)))
over(fc,fc.mul(fc.rng(fc.add(rad,fc.mul(fc.math('SUBTRACT',fc.noise(1.4,6,.65),.5),2.2)),5.2,2.9),.88),(.024,.019,.016),.76,.30);MT['face']=fc.m                  # what comes out of it leaves its mark
st=plain('bright',(.27,.275,.28),(.42,.42,.42),.24,.36,.30).m
for k in('tabs','treads','trigger','silver','contacts'):MT[k]=st
dk=plain('dull',(.105,.108,.112),(.185,.188,.192),.32,.46,.55).m
for k in('ring','ribs','ribs2','strips','bezels','seats','rods','fittings'):MT[k]=dk
MT['screws']=plain('screws',(.21,.21,.215),(.33,.33,.33),.26,.40,.6).m;MT['clamps']=plain('clamps',(.36,.36,.365),(.54,.54,.54),.20,.32,.15).m
MT['heatsink']=MT['fingers']=MT['collar']=LIB['brass']()
def copper_(name,enamel_=.6):
    h=M(name);a,fine=h.noise(2.4,7,.62),h.noise(9,4,.6);c=h.mix(h.rng(a,.3,.7),(.24,.078,.026),(.46,.175,.068));c=h.mix(h.mul(h.rng(fine,.55,.75),.5),c,(.085,.036,.018));_finish(h,c,1.0,h.rng(a,.3,.7,.22,.36),h.bump(a,.06,.01),(.86,.45,.26),.6,(.018,.011,.007));h.set(Coat_Weight=enamel_,Coat_Roughness=.14);return h
MT['winding']=copper_('winding').m;MT['coil']=MT['tips']=copper_('coil',.2).m
def heated(name):
    """The cage: steel that has been hot every day. Grey at the back, straw, then brown at the front."""
    h=plain(name,(.24,.24,.245),(.38,.38,.38),.22,.34,.12);sp=h.xyz();k=h.add(sp[0],h.mul(h.math('SUBTRACT',h.noise(1.1,5,.6),.5),5.0))
    over(h,h.rng(k,55.0,58.5,0,.75),(.48,.33,.15));over(h,h.rng(k,58.5,62.5,0,.80),(.19,.095,.060));return h.m
MT['cage']=heated('cage')
def porcelain(name):
    h=M(name);a=h.noise(1.6,6,.6);cr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(3.2,5,.6,dist=1.2),.5)),.010,.0);c=h.mix(h.rng(a,.3,.7),(.40,.355,.275),(.60,.555,.460));c=h.mix(h.mul(cr,.7),c,(.12,.075,.040))
    _finish(h,c,0.0,.24,h.bump(cr,-.1,.004),(.66,.62,.54),.4,(.050,.034,.022));h.set(Coat_Weight=.6,Coat_Roughness=.10);sp=h.xyz();over(h,h.mul(h.rng(h.add(sp[0],h.mul(a,3.0)),52.0,54.0),.75),(.040,.030,.024),.6);return h.m
MT['tube']=MT['white']=porcelain('porcelain');MT['iron']=LIB['black_iron']()
b=M('blue');n_=b.noise(3,5);b.set(Base_Color=b.mix(b.rng(n_,.3,.7),(.014,.045,.150),(.030,.085,.240)),Roughness=.18,Coat_Weight=.8,Coat_Roughness=.08);over(b,b.mul(grime(b),.7),(.012,.010,.010));MT['blue']=b.m
painted('spine',(.120,.128,.066),(.076,.083,.042),primer=(.10,.055,.035),chips=.9);MT['spine']=M.all[-1].m;MT['clips']=LIB['bakelite']();MT['boxes']=LIB['black_paint']()
# ---- what gives light. It is the same asleep or awake: a gun has one look, and near white burns out
def glass(name,deep=(.010,.075,.80),pale=(.16,.52,1.0),low=.16,high=1.05,stretch=(2.4,2.4,.30)):
    """The charge: strands of it, standing, in dark blue glass."""
    h=M(name);n1=h.noise(1.5,5,.60,stretch=stretch,dist=1.5);n2=h.noise(.7,3,.5);ve=h.math('POWER',h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',n1,.5)),.110,.0),1.6);k=h.add(h.mul(ve,h.rng(n2,.30,.65,.45,1.0)),h.rng(n2,.35,.75,0,.22));edge=h.rng(h.ao(.5,8),.25,.85)
    h.set(Base_Color=(.008,.022,.085),Metallic=0.0,Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=h.mix(h.rng(k,.15,1.0),deep,pale),Emission_Strength=h.mul(h.rng(k,0,1.1,low,high),h.rng(edge,0,1,.55,1.0)));return h.m
g_=glass('charge')
for i in range(1,11):MT['charge%d'%i]=g_
l_=glass('lamps',(.012,.12,.90),(.14,.55,1.0),.55,1.0,(1.2,1.2,.5))
for i in range(1,8):MT['lamp%d'%i]=l_
MT['pilot']=glass('pilot',(.02,.16,.95),(.24,.62,1.0),.8,1.3)
r=M('lens');sp=r.xyz();mid=r.rng(r.math('ABSOLUTE',r.math('SUBTRACT',sp[0],px(5.5))),1.75,.15);r.set(Base_Color=(.150,.004,.003),Roughness=.12,Coat_Weight=1.0,Coat_Roughness=.05,Emission_Color=r.mix(mid,(.55,.004,.002),(1.0,.030,.014)),Emission_Strength=r.mul(r.rng(mid,0,1,.22,.95),r.rng(r.bend,-.25,.05,.55,1.0)));MT['lens']=r.m
CAM=dict(hero=((-.55,-1,.42),(22,0,-.6),88,0,.46),left=((-.20,1,.22),(27,0,-1),92,0,.32),mouth=((1,-.42,.16),(62,0,1.0),40,0,.70),eye=((-.96,.20,.42),(-1,0,1),62,0,.70),cell=((-.25,-1,-.10),(13.5,0,-5.5),34,0,.62),coil=((-.5,1,.45),(28,0,1),44,0,.55))
STAGE=dict(fstop=11,wall=70,exp=.55)
APART={**{k:(0,0,-70) for k in ['cell','pad','contacts','heel']+['charge%d'%i for i in range(1,11)]},**{k:(0,0,70) for k in('cage','tips')},**{'lamp%d'%i:(0,0,40) for i in range(1,8)},'coil':(0,45,0),'trigger':(0,-45,0)}
