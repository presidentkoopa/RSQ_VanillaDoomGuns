# What goes on the Vanilla guns (make.py writes this beside each: change look_all.py, not the copy). The same worn black as the guns; the laser box is desert tan polymer.
NAME='stock'
SB=json.load(open(W_+'stamp.json')) if os.path.exists(W_+'stamp.json') else {}
def matte(name,much=1.0,rust=.4,tone=1.0,bare=None,gloss=0.0):
    """Baked black over steel or alloy: dead flat, a hair brown where it is old, rubbed through to silver where metal and hands have been. bare: 0..1, a place worn bright, worked out from (h, x, y, z, the way it faces)."""
    h=M(name);big,mid,fine=h.noise(.55,4),h.noise(3.4,7,.65),h.noise(38,3,.6)
    c=h.mix(h.rng(mid,.32,.68),tuple(t*tone for t in(.0125,.0125,.0128)),tuple(t*tone for t in(.026,.0262,.0265)));c=h.mix(h.rng(big,.42,.68,0,.55),c,tuple(t*tone for t in(.040,.039,.038)))
    sc=h.mul(h.most(h.rng(h.noise(1.5,2,.5,stretch=(.22,1.2,7.0),dist=.35),.70,.725),h.rng(h.noise(1.8,2,.5,stretch=(1.4,1.2,.20),dist=.5),.715,.74)),h.rng(big,.50,.64));fr=h.mul(h.rng(h.noise(9,8,.74),.62,.70),h.rng(big,.60,.40))
    c=h.mix(h.mul(fr,rust),c,(.080,.045,.026));w=h.most(h.mul(worn(h),h.mul(h.rng(h.add(h.mul(big,.55),h.mul(h.noise(1.7,4),.45)),.40,.60,.18,1.0),much*.80)),h.mul(sc,.35))      # an edge is not worn the same all along it
    if bare:
        n=h.n('ShaderNodeSeparateXYZ');h.L(h.n('ShaderNodeTexCoord').outputs['Normal'],n.inputs[0]);w=h.most(w,h.math('MULTIPLY',bare(h,*h.xyz(),n.outputs),h.rng(h.add(h.mul(big,.6),h.mul(mid,.4)),.36,.60,.10,1.0),cl=True))
    c=h.mix(h.mul(w,.45),c,(.075,.075,.076));c=h.mix(h.rng(w,.38,.80),c,(.43,.43,.43));g=grime(h);c=h.mix(h.mul(g,.75),c,(.010,.009,.007))
    r=h.add(h.rng(mid,.3,.7,.46-gloss,.60-gloss),h.mul(g,.25));r=h.math('SUBTRACT',r,h.mul(w,.22));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.most(h.mul(g,.5),h.mul(fr,.45))),Roughness=r,Normal=h.bump(fine,.14,.0025,h.bump(fr,.3,.004)))
    return h
def stampit(h,L,white=(.30,.29,.255)):
    for k,w in L:
        if k in SB:engraved(h,k,SB[k],w,stand=.022,polish=0,ground=white)
    return h
def plastic(name,rub=1.0):
    """Moulded black plastic: grey dust in the chequering, slick and a little brown where the palm lies, a pale scuff on its edges."""
    h=M(name);big,mid,peb=h.noise(.6,4),h.noise(4.5,6,.6),h.noise(34,3,.5);c=h.mix(h.rng(big,.35,.65),(.0125,.0122,.0120),(.026,.0245,.023));c=h.mix(h.rng(mid,.55,.75,0,.4),c,(.040,.036,.032))
    d=h.mul(h.rng(h.bend,-.05,-.35),h.rng(big,.35,.62,.25,.9));c=h.mix(h.mul(d,.45),c,(.075,.068,.058));w=h.mul(worn(h),.75);c=h.mix(w,c,(.100,.094,.086));g=grime(h);c=h.mix(h.mul(g,.45),c,(.014,.012,.010))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(h.rng(big,.42,.66,.56,.38),h.mul(d,.2)),Normal=h.bump(peb,.16,.003));return h
def tan(name):
    """Sand coloured polymer, handled brown, scuffed pale on its edges."""
    h=M(name);big,mid,peb=h.noise(.6,4),h.noise(4.5,6,.6),h.noise(34,3,.5);c=h.mix(h.rng(big,.35,.65),(.235,.165,.088),(.33,.24,.135));c=h.mix(h.rng(mid,.55,.75,0,.5),c,(.17,.115,.06))
    w=h.mul(worn(h),.8);c=h.mix(w,c,(.52,.43,.30));g=grime(h);c=h.mix(h.mul(g,.8),c,(.045,.032,.020));h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(h.rng(big,.42,.66,.62,.46),h.mul(g,.2)),Normal=h.bump(peb,.20,.003));return h
def lens(name):h=M(name);n=h.noise(3,3);h.set(Base_Color=h.mix(h.rng(n,.3,.7),(.010,.020,.050),(.030,.012,.045)),Metallic=0.0,Roughness=.05,Coat_Weight=1.0,Coat_Roughness=.03);return h
TONE=dict(can=1.15,canp=1.15,brake=1.5,stock=1.1).get(NAME,1.0)
bodies=tan('body') if NAME=='laser' else matte('body',1.2,.3,TONE,gloss=.08 if NAME in('can','canp','brake') else 0.0)
MT['body']=stampit(bodies,(('stampr','side'),('stampl','left')),(.08,.06,.04) if NAME=='laser' else (.34,.33,.29)).m
for k in('cap','dial','eyes','hinge'):MT[k]=matte(k,1.4,.3,1.3,gloss=.08).m
for k in('nuts','screws','pin'):MT[k]=matte(k,1.8,.6,1.5,gloss=.12).m
for k in('buttons','pad','handle','knobs'):MT[k]=plastic(k).m
if NAME=='grip':MT['cap']=plastic('cap').m
MT['glass']=lens('glass').m
_c=(-9.55,0.00,-3.74);_r=9.83
CAM=dict(hero=((-.75,.85,.50) if NAME not in('laser','can','canp','brake') else (.75,1,.42),_c,_r*2.35,0,.5),back=((-1,-.55,.45),_c,_r*2.35,0,.5))
STAGE=dict(fstop=14,wall=60,exp=.75)
APART=dict(cap=(0,-40,0),dial=(0,40,0),buttons=(-40,0,0),glass=(40,0,0),knobs=(0,60,0),nuts=(0,90,0),pin=(0,0,60),pad=(-50,0,0),handle=(0,0,-40))
