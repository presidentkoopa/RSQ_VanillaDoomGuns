# Forge 2's shelf: what weapons are made of. studio.py reads this for every weapon, so a material mended here is mended everywhere.
# Lifted from the seven Castlevania weapons (RSQ_Castlevania forge/) and the Webley, colours and all; the arguments are what may be changed.
# In weapon.json a part names one of these. In look.py call one with arguments, or build your own from M:    MT['guard']=folded('guard',gems=..)
# Lengths are cm. glow 0 is asleep, 1 awake; g1 is glow, never over 1.
# Colours a thing can wake in:
HOT,VIO,ICE,EMBER,GREEN=(1.0,.004,.12),(.13,.008,1.0),(.08,.38,1.0),(1.0,.22,.02),(.04,1.0,.18)
lerp=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b))
LIB={}
def material(f):LIB[f.__name__]=lambda f=f:(lambda h:(f(h),h.m)[1])(M(f.__name__));return f        # one with no choices: by name

# ================================================================ the light a bake is lit by: (sky, ramp from below to above, strength)
def _held(mm,x,y,z):                                                    # a held thing seen from both sides: bright faces, one bevel lit and one in shade, a strip that makes round things look round
    ay,ax=mm('ABSOLUTE',y),mm('ABSOLUTE',x);strip=mm('MULTIPLY',mm('SUBTRACT',1.0,mm('MINIMUM',mm('DIVIDE',mm('ABSOLUTE',mm('SUBTRACT',ax,.40)),.13),1.0)),mm('GREATER_THAN',ay,.2))
    k=mm('ADD',mm('ADD',.20,mm('MULTIPLY',mm('POWER',ay,1.6),.80)),mm('MULTIPLY',strip,1.5));return mm('MULTIPLY',k,mm('SUBTRACT',1.0,mm('MULTIPLY',x,.60)))
def _gun(mm,x,y,z):                                                     # a gun: the same from both sides, a low strip along it
    ay=mm('ABSOLUTE',y);k=mm('ADD',.50,mm('MULTIPLY',mm('POWER',ay,1.5),.62))
    return mm('ADD',k,mm('MULTIPLY',mm('MULTIPLY',mm('SUBTRACT',1.0,mm('MINIMUM',mm('DIVIDE',mm('ABSOLUTE',mm('SUBTRACT',z,.52)),.11),1.0)),mm('GREATER_THAN',ay,.25)),2.2))
SKIES=dict(held=(_held,[(0,(.10,.08,.13)),(.36,(.16,.14,.21)),(.47,(.60,.58,.68)),(.55,(.95,.94,1.0)),(.66,(.36,.34,.44)),(1,(1.35,1.22,1.1))],1.05),
           gun=(_gun,[(0,(.16,.13,.115)),(.44,(.26,.24,.235)),(.56,(.72,.74,.80)),(.78,(.80,.84,.93)),(1,(1.25,1.27,1.32))],1.55))

# ================================================================ metals
def metal(n,base,dark,r0,r1,wear=(.95,.94,.92),glint=None):
    """Any plain metal: base colour, the dark in its hollows, roughness from to, the colour of its rubbed edges."""
    m=M(n);ns=m.noise(2.2,7,.6);a=m.n('ShaderNodeAmbientOcclusion',samples=6);a.inputs['Distance'].default_value=.35;co=m.mix(m.rng(ns,.3,.75),base,tuple(x*.62 for x in base));co=m.mix(m.edge(.05),co,wear);co=m.mix(m.rng(a.outputs['AO'],.3,.85),dark,co)
    m.set(Base_Color=co,Metallic=1.0,Roughness=m.rng(ns,.3,.7,r0,r1),Normal=m.bump(ns,.12,.03))
    if glint:m.set(Emission_Color=glint[0],Emission_Strength=glint[1]*glow)
    return m.m
METALS=dict(silver=((.86,.84,.80),(.05,.04,.035),.12,.30),old_silver=((.72,.73,.80),(.016,.016,.030),.16,.36,(.95,.95,.98)),gold=((1.0,.60,.17),(.07,.03,.008),.16,.34,(1.,.86,.52)),old_gold=((.80,.56,.17),(.03,.018,.006),.18,.38,(1.,.90,.62)),
            bright_steel=((.60,.60,.64),(.02,.02,.025),.16,.36),violet_iron=((.30,.26,.36),(.012,.010,.016),.26,.46,(.80,.78,.85)),bronze=((.50,.26,.09),(.02,.01,.006),.24,.42,(.9,.6,.3)),old_brass=((.80,.50,.16),(.03,.015,.006),.20,.38,(1.0,.80,.45)))
for _k,_v in METALS.items():LIB[_k]=lambda k=_k,v=_v:metal(k,*v)

def folded(name,grind=None,groove=None,panel=None,glass=None,lead=None,depth=None,tones=((.045,.014,.085),(.30,.13,.44),(.055,.028,.085)),panels=((.018,.012,.085),(.050,.034,.19)),rubbed=(.74,.70,.80),
           cold=(.90,.93,.96),warm=(.16,.02,.42),wake=(HOT,VIO),between=(0,1),waves=34.0,m=None,sp=None):
    """Folded steel, its layers showing, silver where it is ground, engraving inlaid and alight, panes of glass. Every mask is optional:
    grind (ground bright), groove (engraved), panel (sunk, coloured), glass, lead (the metal between panes), depth (cm in from the edge: the
    layers follow it). wake: the glow's colour at the bottom and top of `between` (z). Dagger, axe, whip, stopwatch."""
    m=m or M(name);sp=sp or m.xyz();O=lambda v:v if v is not None else 0.0
    warp=m.noise(.34,4,.5,dist=1.2);wave=m.math('SINE',m.math('ADD',m.math('MULTIPLY',warp,62.0),m.math('MULTIPLY',O(depth),waves)));dam=m.rng(wave,-.35,.45);mott=m.noise(1.3,7,.6)
    worn=m.math('MULTIPLY',m.edge(.07),.0 if BAKE else 1.0);inlay=lerp(cold,warm,g1);grind,groove,panel,glass,lead=map(O,(grind,groove,panel,glass,lead))
    fg=m.mix(dam,tones[0],tones[1]);fg=m.mix(m.rng(mott,.35,.75),fg,tones[2]);indigo=m.mix(m.rng(m.noise(4.2,6),.3,.75),*panels)
    scr=m.noise(1.0,3,.6,stretch=(34.0,2.2,2.2));silver=m.mix(m.rng(scr,.3,.7),(.84,.85,.89),(.95,.96,.98))
    col=m.mix(panel,fg,indigo);col=m.mix(m.math('MULTIPLY',worn,m.rng(mott,.3,.6),True),col,rubbed);col=m.mix(lead,col,(.70,.68,.74));col=m.mix(grind,col,silver)
    col=m.mix(groove,col,inlay);col=m.mix(glass,col,(.10,.01,.16))
    ao=m.n('ShaderNodeAmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.4;col=m.mix(m.rng(ao.outputs['AO'],.25,.85),(.012,.008,.016),col)
    rgh=m.math('ADD',m.math('MULTIPLY',m.rng(mott,.3,.7,.17,.36),m.math('SUBTRACT',1.0,grind)),m.math('MULTIPLY',m.rng(scr,.3,.7,.17,.25),grind))
    m.set(Base_Color=col,Metallic=m.math('SUBTRACT',1.0,glass),Roughness=m.math('MULTIPLY',rgh,m.math('SUBTRACT',1.0,m.math('MULTIPLY',glass,.7))))
    m.set(Normal=m.bump(m.math('MULTIPLY',mott,m.math('SUBTRACT',1.0,m.math('MAXIMUM',grind,glass))),.10,.04))
    ec=m.mix(m.rng(sp[2],*between),*wake);sw=m.noise(2.4,4,.6,dist=2.0)
    es=m.math('ADD',m.math('MULTIPLY',groove,3.6*glow),m.math('MULTIPLY',glass,m.rng(sw,.3,.7,.30+.6*glow,.8+2.9*glow)));m.set(Emission_Color=ec,Emission_Strength=es);return m.m
LIB['folded']=lambda:folded('folded')

@material
def blued(h):                                                           # blued steel, eighty years old: deep blue black, thin to grey at the edges, freckled
    big,mid,fine=h.noise(.5,4),h.noise(3.2,7,.65),h.noise(60,2,.5,stretch=(.10,1,1))
    c=h.mix(h.rng(mid,.32,.68),(.016,.026,.044),(.032,.050,.080));c=h.mix(h.rng(big,.40,.66,0,.55),c,(.052,.058,.062))
    fr=h.rng(h.noise(9,8,.72),.60,.72);c=h.mix(h.mul(fr,.55),c,(.075,.050,.034))
    w=worn(h);c=h.mix(w,c,(.40,.41,.42));g=grime(h);c=h.mix(h.mul(g,.75),c,(.012,.010,.008))
    r=h.add(h.rng(mid,.3,.7,.26,.38),h.mul(g,.35));r=h.add(r,h.mul(fr,.16));h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.55)),Roughness=r)
    h.set(Normal=h.bump(fr,.25,.004,h.bump(fine,.10,.002)))
@material
def case_hardened(h):                                                   # colour case hardening: steel cooked in bone charcoal, blue, violet, straw and grey in clouds. The best thing that ever happened to a revolver's frame
    a,b=h.noise(.55,5,.62,dist=2.6),h.noise(1.25,6,.60,dist=1.8);t=h.add(h.mul(a,.68),h.mul(b,.42))
    r_=h.n('ShaderNodeValToRGB');e=r_.color_ramp.elements
    for i,(p,c) in enumerate(((.34,(.050,.075,.170)),(.43,(.095,.150,.300)),(.49,(.200,.130,.240)),(.54,(.400,.270,.150)),(.60,(.300,.290,.280)),(.68,(.080,.120,.250)))):
        k=e[i] if i<2 else e.new(p);k.position=p;k.color=(*c,1)
    h.L(t,r_.inputs[0]);c=h.mix(h.mul(worn(h),.8),r_.outputs[0],(.52,.51,.49));g=grime(h);c=h.mix(h.mul(g,.75),c,(.012,.010,.008))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.add(h.rng(h.noise(3.0,6),.3,.7,.20,.32),h.mul(g,.35)),Normal=h.bump(h.noise(60,2,.5,stretch=(.10,1,1)),.06,.002))
@material
def fire_blue(h):                                                       # small parts drawn over a flame: a blue you can see across a room
    mid=h.noise(2.2,5);c=h.mix(h.rng(mid,.3,.7),(.012,.055,.34),(.030,.095,.46));c=h.mix(h.mul(worn(h),.6),c,(.40,.42,.50));g=grime(h);c=h.mix(h.mul(g,.8),c,(.004,.008,.03));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(.16,h.mul(g,.4)))
@material
def gilt(h):                                                            # gold laid over, rubbed through on its edges
    mid=h.noise(3.0,6,.6);c=h.mix(h.rng(mid,.3,.75),(1.0,.62,.20),(.80,.44,.12));c=h.mix(h.mul(worn(h),.35),c,(.62,.60,.56));g=grime(h);c=h.mix(h.mul(g,.8),c,(.05,.025,.008));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(mid,.3,.7,.18,.30),h.mul(g,.4)),Normal=h.bump(mid,.06,.01))
@material
def walnut(h):                                                          # oiled walnut, dark figure running with the grip
    g_=h.noise(1.3,7,.64,stretch=(1.5,1.5,.16),dist=1.1);ln=h.noise(8,4,.6,stretch=(1.4,1.4,.06));c=h.mix(h.rng(g_,.32,.68),(.060,.022,.009),(.235,.098,.036));c=h.mix(h.rng(ln,.50,.72,0,.70),c,(.022,.009,.005))
    c=h.mix(h.mul(worn(h),.55),c,(.40,.21,.10));g=grime(h);c=h.mix(h.mul(g,.75),c,(.014,.007,.004));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(ln,.4,.7,.30,.46),Coat_Weight=.25,Coat_Roughness=.18,Normal=h.bump(ln,.22,.008))
@material
def steel(h):                                                           # worked bare steel
    mid,fine=h.noise(4,6,.6),h.noise(70,2,.5,stretch=(.12,1,1))
    c=h.mix(h.rng(mid,.3,.7),(.27,.275,.285),(.42,.425,.43));g=grime(h);c=h.mix(h.mul(g,.85),c,(.022,.018,.014));c=h.mix(h.mul(worn(h),.7),c,(.62,.62,.62))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.5)),Roughness=h.add(h.rng(mid,.3,.7,.24,.36),h.mul(g,.35)),Normal=h.bump(fine,.12,.002))
@material
def brass(h):
    mid=h.noise(5,6,.6);c=h.mix(h.rng(mid,.3,.7),(.52,.33,.105),(.70,.47,.17));g=grime(h);c=h.mix(h.mul(g,.8),c,(.050,.028,.012));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(.22,h.mul(g,.4)))
@material
def lead(h):mid=h.noise(6,6,.6);h.set(Base_Color=h.mix(h.rng(mid,.3,.7),(.13,.13,.135),(.22,.22,.225)),Metallic=.7,Roughness=.55)
@material
def blade(h):                                                           # a machete's flat: old steel, scratched along, rust freckles
    mid=h.noise(1.6,8,.68);ln=h.noise(14,3,.6,stretch=(.05,1,1));c=h.mix(h.rng(mid,.32,.68),(.115,.125,.150),(.235,.245,.270));c=h.mix(h.rng(ln,.5,.72,0,.45),c,(.40,.41,.43))
    ru=h.rng(h.noise(3.4,9,.75),.58,.70);c=h.mix(h.mul(ru,.7),c,(.115,.052,.024));g=grime(h);c=h.mix(h.mul(g,.7),c,(.020,.015,.012))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(ru,.6)),Roughness=h.add(h.rng(ln,.3,.7,.28,.42),h.mul(ru,.3)),Normal=h.bump(ru,.3,.006,h.bump(ln,.15,.003)))
@material
def ground(h):ln=h.noise(60,2,.5,stretch=(1,1,.08));h.set(Base_Color=h.mix(h.rng(ln,.3,.7),(.60,.62,.66),(.82,.84,.88)),Metallic=1.0,Roughness=.22,Normal=h.bump(ln,.15,.002))          # a freshly whetted edge
def iron(name='iron',base=(.34,.33,.38),dark=(.085,.08,.11),r=(.30,.52),rust=1.0,wearc=(.78,.77,.82),wake=None):
    """Old iron with rust in its joints. wake=(colour in the pits, colour where it is open): the metal itself alight. The whip's chain and star."""
    m=M(name);ns=m.noise(2.6,7,.6);pit=m.noise(9.0,5,.65);a=m.rng(m.ao(.45,4),.25,.9);co=m.mix(m.rng(ns,.3,.72),base,dark);co=m.mix(m.mul(m.edge(.07) if not BAKE else 0.0,.7),co,wearc)
    ru=m.math('MULTIPLY',m.most(m.rng(a,.85,.25),m.rng(m.noise(1.1,6,.7),.56,.74)),rust,True);co=m.mix(ru,co,m.mix(m.rng(pit,.35,.7),(.23,.075,.02),(.07,.025,.012)));co=m.mix(m.rng(a,0,.55),(.012,.008,.014),co)
    m.set(Base_Color=co,Metallic=m.math('SUBTRACT',1.0,m.mul(ru,.75)),Roughness=m.add(m.rng(ns,.3,.7,*r),m.mul(ru,.3)),Normal=m.bump(pit,.25,.03))
    if wake and glow>0:k=m.math('MULTIPLY',m.rng(m.ao(.5,4),.35,.97),m.rng(m.noise(1.6,2,.5),.18,.50),True);m.set(Base_Color=m.mix(g1*.92,co,(.02,.01,.03)),Emission_Color=m.mix(m.math('POWER',k,1.3),*wake),Emission_Strength=m.mul(m.rng(k,0,1,.30,1.25),glow))
    return m.m
LIB['rusty_iron']=lambda:iron('rusty_iron')

# ================================================================ what is laid into a surface, over any material that is already made
def inlay(m,mask,cold=(.90,.93,.96),warm=(.16,.02,.42),wake=VIO,power=3.6,metallic=1.0,rough=.22):
    """Engraving filled with metal (cold), that wakes in a colour. mask: 0..1, a board picture's or a rule's. m: the M a material was made with.
    warm=None: it never wakes (gold or silver wire on a gun)."""
    p=m.bs.inputs
    def was(k):
        i=p[k]
        if i.is_linked:return i.links[0].from_socket
        v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
    m.set(Base_Color=m.mix(mask,was('Base Color'),lerp(cold,warm,g1) if warm else cold))
    m.set(Metallic=m.add(m.mul(was('Metallic'),m.inv(mask)),m.mul(mask,metallic)),Roughness=m.add(m.mul(was('Roughness'),m.inv(mask)),m.mul(mask,rough)))
    if warm:m.set(Emission_Color=wake,Emission_Strength=m.mul(mask,power*glow))
def enamel(m,shade=.35,tones=((.002,.018,.105),(.006,.012,.080)),light=(.018,.140,.430)):
    """The colour of deep enamel over cut metal; shade 0..1 (a mask) is where the cutting shines through. Use with Coat 1, Roughness .06."""
    n=m.noise(2.2,4,.5);return m.mix(shade,m.mix(m.rng(n,.3,.7),*tones),light)

def on_board(m,box,how='side',axis=(0,0),reach=None):
    """Where a point of the surface is on a kit/ornament.py board, and how squarely that board looks at it (0..1).
    side: seen from the right (-y); left: from the left, the board drawn x turned round (-x); top: from above, x along and y up the board;
    round: unrolled round an axis along x at (y, z) = axis, the board's second way 0..1 round it, only further out than `reach` cm."""
    x0,x1,z0,z1=box;sp=m.xyz();nn=m.n('ShaderNodeSeparateXYZ');m.L(m.n('ShaderNodeTexCoord').outputs['Normal'],nn.inputs[0]);cm=m.n('ShaderNodeCombineXYZ')
    if how in('side','left'):
        u=sp[0] if how=='side' else m.mul(sp[0],-1.0);v=sp[2];face=m.mul(nn.outputs[1],-1.0 if how=='side' else 1.0)
    elif how=='top':u,v,face=sp[0],sp[1],nn.outputs[2]
    else:
        dy,dz=m.math('SUBTRACT',sp[1],axis[0]),m.math('SUBTRACT',sp[2],axis[1]);u=sp[0];v=m.add(m.math('DIVIDE',m.math('ARCTAN2',dy,dz),2*math.pi),.5)
        rad=m.math('SQRT',m.add(m.mul(dy,dy),m.mul(dz,dz)));face=m.mul(m.rng(rad,(reach or 0),(reach or 0)+.04),1.0);z0,z1=0.0,1.0
    m.L(m.rng(u,x0,x1),cm.inputs[0]);m.L(m.rng(v,z0,z1),cm.inputs[1]);return cm.outputs[0],(m.rng(face,.35,.60) if how!='round' else face)
def engraved(m,pic,box,how='side',axis=(0,0),reach=None,stand=.014,proud=(.62,.60,.56),polish=.55,ground=(.010,.009,.008),gold=(1.0,.62,.20),wake=None,power=3.6,paint=False):
    """Ornament cut into a material that is already made (m: the M it was made with). pic: the board's name (ornament.Board.save).
    proud, polish: the colour the raised work is rubbed to and how far; ground: what lies sunk; gold: the inlay's metal, or its colour asleep
    if it wakes (wake=a colour of light). stand: how far it stands up, cm. Call it once a side.
    proud='own': the raised work is the material's own colour, rubbed lighter (stone, gold, wood). paint: the inlay is paint, not metal, and lies flat."""
    uv,face=on_board(m,box,how,axis,reach);r_,g_,c_=[m.mul(v,face) for v in im(m,uv,pic+'_1.png')];i_=m.mul(im(m,uv,pic+'_2.png')[0],face);p=m.bs.inputs
    def was(k):
        i=p[k]
        if i.is_linked:return i.links[0].from_socket
        v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else v
    wear=m.rng(m.noise(1.1,5,.6),.30,.70,.55,1.0);rub=m.mul(m.mul(r_,polish),wear);dirt=m.most(m.mul(g_,.93),m.mul(c_,.80))
    if proud=='own':proud=m.mix(.30,was('Base Color'),(.90,.82,.66))
    col=m.mix(rub,was('Base Color'),proud);col=m.mix(dirt,col,ground);col=m.mix(i_,col,lerp(gold,tuple(x*.2 for x in wake),g1) if wake else gold)
    met,rgh=was('Metallic'),was('Roughness');met=m.add(m.mul(met,m.inv(m.mul(dirt,.75))),0.0);met=m.mul(met,m.inv(i_)) if paint else m.most(met,i_)
    rgh=m.add(m.mul(rgh,m.inv(rub)),m.mul(rub,.20));rgh=m.add(m.mul(rgh,m.inv(m.most(dirt,i_))),m.add(m.mul(dirt,.78),m.mul(m.math('SUBTRACT',i_,dirt,cl=True),.50 if paint else .22)))
    h=m.math('SUBTRACT',m.add(m.mul(r_,.9),m.mul(i_,.04 if paint else .25)),m.add(m.mul(g_,.9),m.mul(c_,.55)));nrm=p['Normal'].links[0].from_socket if p['Normal'].is_linked else None
    m.set(Base_Color=col,Metallic=met,Roughness=rgh,Normal=m.bump(h,1.0,stand,nrm))
    if wake:m.set(Emission_Color=wake,Emission_Strength=m.mul(i_,power*glow))
    return m

# ================================================================ glass and stones
def gem(name='gem',colour=(.0,.03,.42),wake=ICE,rest=.22,power=1.0):
    j=M(name);j.set(Base_Color=colour,Roughness=.03,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=wake,Emission_Strength=rest+power*glow);j.bs.inputs['Specular IOR Level'].default_value=1.0;return j.m
LIB.update(sapphire=lambda:gem('sapphire'),ruby=lambda:gem('ruby',(.45,.0,.012),(1.0,.02,.03),.4,5),emerald=lambda:gem('emerald',(.0,.20,.045),GREEN,.2,1.4),amethyst=lambda:gem('amethyst',(.10,.01,.16),VIO,.3,2.9))
def pane(name='pane',colour=(.10,.01,.16),wake=(HOT,VIO),between=(0,1)):
    """Coloured glass with something moving in it."""
    m=M(name);sw=m.noise(2.4,4,.6,dist=2.0);m.set(Base_Color=colour,Roughness=.07,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=m.mix(m.rng(m.xyz()[2],*between),*wake),Emission_Strength=m.rng(sw,.3,.7,.30+.6*glow,.8+2.9*glow));return m.m
LIB['pane']=lambda:pane()
@material
def jet(b):b.set(Base_Color=(.006,.010,.060),Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.03)
@material
def red_lacquer(b):b.set(Base_Color=(.60,.008,.008),Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=(1.0,.03,.008),Emission_Strength=3.5*glow)

# ================================================================ leather, wood, cloth and the rest
@material
def wrap(l):                                                            # black leather, crackled, brown where it is rubbed
    ln_=l.noise(1.6,8,.6);vo=l.n('ShaderNodeTexVoronoi',i_Scale=9.0,feature='DISTANCE_TO_EDGE');l.L(l.co,vo.inputs[0]);cr=l.rng(vo.outputs[0],0,.08);a=l.n('ShaderNodeAmbientOcclusion',samples=6);a.inputs['Distance'].default_value=.3
    co=l.mix(l.rng(ln_,.3,.72),(.010,.008,.009),(.050,.040,.042));co=l.mix(l.math('MULTIPLY',l.edge(.07),.75),co,(.17,.125,.10));co=l.mix(l.rng(a.outputs['AO'],.35,.9),(.003,.002,.002),co);l.set(Base_Color=co,Roughness=l.rng(ln_,.3,.7,.34,.58),Normal=l.bump(cr,.22,.025,l.bump(ln_,.3,.06)))
def leather(name='leather',dark=(.020,.006,.0025),mid=(.075,.024,.008),hi=(.23,.09,.032)):
    """Braided or stitched leather: dark in the joints, light on the backs. The whip's."""
    l=M(name);ns=l.noise(1.6,8,.6);fib=l.noise(16.0,4,.6);co=l.mix(l.rng(ns,.3,.72),dark,mid);top=l.rng(l.ao(.22,4),.80,.99);co=l.mix(l.mul(top,.55),co,hi);co=l.mix(l.rng(l.ao(.30,4),.35,.93),tuple(x*.10 for x in dark),co)
    l.set(Base_Color=co,Roughness=l.rng(ns,.3,.7,.36,.58),Normal=l.bump(fib,.22,.02,l.bump(ns,.3,.05)));return l.m
LIB.update(brown_leather=lambda:leather('brown_leather'),dark_leather=lambda:leather('dark_leather',(.012,.006,.004),(.050,.024,.014),(.20,.11,.06)))
@material
def ebonite(h):                                                         # hard black rubber gone brown where it is handled
    big,mid=h.noise(.6,4),h.noise(7,6,.65);c=h.mix(h.rng(big,.36,.64),(.034,.017,.011),(.092,.040,.023));c=h.mix(h.rng(mid,.45,.75,0,.4),c,(.125,.056,.032))
    c=h.mix(h.mul(worn(h),.55),c,(.20,.100,.062));g=grime(h);c=h.mix(h.mul(g,.7),c,(.007,.006,.005));h.set(Base_Color=c,Metallic=0.0,Specular_IOR_Level=.22,Roughness=h.add(h.rng(mid,.3,.7,.46,.62),h.mul(g,.25)),Normal=h.bump(h.noise(38,3,.6),.20,.004))
@material
def redwood(h):
    g_=h.noise(1.6,6,.62,stretch=(.12,1.6,1.6),dist=.6);ln=h.noise(9,4,.6,stretch=(.05,1.3,1.3));c=h.mix(h.rng(g_,.32,.68),(.105,.022,.008),(.300,.082,.026));c=h.mix(h.rng(ln,.52,.72,0,.75),c,(.040,.010,.005))
    c=h.mix(h.mul(worn(h),.6),c,(.42,.17,.075));g=grime(h);c=h.mix(h.mul(g,.75),c,(.018,.009,.005));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(ln,.4,.7,.42,.60),Normal=h.bump(ln,.35,.010))
@material
def stick(h):g_=h.noise(1.5,7,.65,stretch=(.10,1.5,1.5),dist=.8);c=h.mix(h.rng(g_,.3,.7),(.060,.032,.016),(.210,.125,.066));g=grime(h);c=h.mix(h.mul(g,.8),c,(.014,.009,.006));h.set(Base_Color=c,Metallic=0.0,Roughness=.82,Normal=h.bump(g_,.6,.03))
@material
def rag(h):b=h.noise(1.2,5);wv=h.noise(26,3,.6);c=h.mix(h.rng(b,.34,.62),(.030,.021,.014),(.190,.135,.078));c=h.mix(h.rng(wv,.4,.7,0,.35),c,(.26,.19,.11));g=grime(h);c=h.mix(h.mul(g,.8),c,(.010,.007,.005));h.set(Base_Color=c,Metallic=0.0,Roughness=.92,Normal=h.bump(wv,.5,.02))
@material
def cork(k):
    ns=k.noise(9.,6,.7);co=k.mix(k.rng(ns,.3,.7),(.42,.22,.085),(.62,.40,.19));co=k.mix(k.rng(k.noise(30.,3,.6),.60,.72),co,(.16,.07,.025));co=k.mix(k.rng(k.ao(.08),.2,.9),(.05,.02,.008),co);k.set(Base_Color=co,Roughness=.85,Normal=k.bump(ns,.3,.02))
@material
def wax(w):
    ns=w.noise(5.,5,.6);co=w.mix(w.rng(ns,.3,.7),(.52,.008,.075),(.30,.004,.06));co=w.mix(w.rng(w.ao(.12),.2,.9),(.07,.0,.015),co);w.set(Base_Color=co,Roughness=w.rng(ns,.3,.7,.22,.36),Subsurface_Weight=.35,Subsurface_Radius=(.9,.15,.2),Subsurface_Scale=.12,Coat_Weight=.4,Coat_Roughness=.12)
@material
def silk(s):wv=s.n('ShaderNodeTexWave',i_Scale=22.0,i_Distortion=.6);s.L(s.co,wv.inputs[0]);co=s.mix(wv.outputs[0],(.30,.008,.02),(.60,.03,.05));s.set(Base_Color=s.mix(s.rng(s.ao(.35),.3,.85),(.03,.0,.0),co),Roughness=.38,Sheen_Weight=.6,Normal=s.bump(wv.outputs[0],.2,.01))
@material
def cord(c):c.set(Base_Color=c.mix(c.rng(c.noise(40.,3),.3,.7),(.035,.018,.014),(.12,.07,.05)),Roughness=.75)

# ================================================================ what use does to a surface (needs `bend`: weapons built from solids.py have it)
def worn(s,ease=1.0):                                                   # 0..1: edges, more where a hand or a holster has been
    big=s.noise(.55,4,.55);mid=s.noise(5,5,.6);w=s.mul(s.rng(s.bend,.10,.42),s.rng(big,.34,.62,.25,1.25));return s.math('MULTIPLY',s.rng(s.add(w,s.mul(s.math('SUBTRACT',mid,.5),1.3)),.42,.95),ease,cl=True)
def grime(s):return s.math('MAXIMUM',s.rng(s.ao(.9,8),.62,.12),s.rng(s.bend,-.12,-.45,0,.85),cl=True)

# ================================================================ for the mods' own looks (packs.py): war, marines, graves, ruins
def _finish(h,c,metal,rough,nrm,rub=(.40,.41,.42),much=1.0,dirt=(.012,.010,.008)):
    """What every one of these ends with: rubbed edges, dirt in the hollows."""
    w=h.mul(worn(h),much);g=grime(h);c=h.mix(w,c,rub);c=h.mix(h.mul(g,.8),c,dirt)
    h.set(Base_Color=c,Metallic=h.mul(metal,h.math('SUBTRACT',1.0,h.mul(g,.5))),Roughness=h.add(rough,h.mul(g,.3)),Normal=nrm)
@material
def parkerised(h):                                                      # phosphate on steel: grey with green in it, dead flat, grey steel where it is handled
    mid,fine=h.noise(3.0,7,.65),h.noise(48,3,.6);c=h.mix(h.rng(mid,.3,.7),(.058,.064,.058),(.105,.112,.100));c=h.mix(h.mul(h.rng(fine,.55,.75),.5),c,(.150,.158,.145))
    _finish(h,c,.75,h.rng(mid,.3,.7,.52,.68),h.bump(fine,.35,.004),(.36,.37,.37),.9)
def painted(name,colour,deep=None,primer=(.16,.045,.022),chips=1.0,gloss=.46,under=(.33,.34,.35)):
    """Paint on metal: chipped to primer and then to bright steel at its edges, scratched, faded in patches, dirty in the corners."""
    h=M(name);big,mid,spot=h.noise(.55,5,.6),h.noise(4.0,7,.66),h.noise(7.5,6,.72);deep=deep or tuple(x*.62 for x in colour);c=h.mix(h.rng(big,.32,.68),deep,colour)
    c=h.mix(h.mul(h.rng(mid,.52,.78),.35),c,tuple(min(1,x*1.5+.01) for x in colour));k=h.add(h.mul(worn(h),.75*chips),h.mul(h.rng(spot,.50,.80),.45*chips))
    sc=h.mul(h.rng(h.noise(2.2,3,.6,stretch=(.10,2.0,12.0)),.66,.70),h.rng(big,.48,.62));k=h.most(k,h.mul(sc,.62*chips))
    pr,st=h.rng(k,.52,.55),h.rng(k,.62,.66);c=h.mix(pr,c,primer);c=h.mix(st,c,under);g=grime(h);c=h.mix(h.mul(g,.8),c,(.014,.011,.008))
    h.set(Base_Color=c,Metallic=h.mul(st,.95),Roughness=h.add(h.mix_(pr,h.rng(mid,.3,.7,gloss-.08,gloss+.08),h.mix_(st,.74,.34)),h.mul(g,.25)),Normal=h.bump(h.math('SUBTRACT',1.0,h.add(h.mul(pr,.6),h.mul(st,.4))),.9,.012,h.bump(mid,.10,.01)));return h.m
LIB.update(olive_paint=lambda:painted('olive_paint',(.085,.092,.040)),green_paint=lambda:painted('green_paint',(.040,.085,.046),gloss=.40),grey_paint=lambda:painted('grey_paint',(.150,.160,.170),primer=(.30,.28,.24)),
           white_paint=lambda:painted('white_paint',(.62,.61,.56),(.44,.42,.36),primer=(.09,.10,.11)),orange_paint=lambda:painted('orange_paint',(.62,.150,.012),primer=(.30,.28,.24)),yellow_paint=lambda:painted('yellow_paint',(.62,.36,.020),primer=(.09,.10,.11)),
           red_paint=lambda:painted('red_paint',(.36,.020,.014),primer=(.10,.10,.10)),black_paint=lambda:painted('black_paint',(.020,.021,.023),(.012,.012,.013),primer=(.10,.055,.035)))
def polymer(name,colour,rub):
    """Moulded plastic: a fine pebble, shiny where a palm has been, a pale scuff on its edges."""
    h=M(name);big,peb=h.noise(.7,5),h.noise(42,2,.5);c=h.mix(h.rng(big,.35,.65),tuple(x*.75 for x in colour),colour);pol=h.rng(big,.50,.66)
    _finish(h,c,0.0,h.rng(big,.42,.66,.58,.36),h.bump(peb,.30,.005),rub,.55);return h.m
LIB.update(polymer=lambda:polymer('polymer',(.021,.022,.024),(.085,.087,.090)),olive_polymer=lambda:polymer('olive_polymer',(.060,.064,.034),(.15,.15,.10)),grey_polymer=lambda:polymer('grey_polymer',(.110,.118,.128),(.26,.27,.28)),tan_polymer=lambda:polymer('tan_polymer',(.29,.205,.115),(.46,.36,.25)))
@material
def bakelite(h):                                                        # brown marbled plastic, glossy, from before the war
    a=h.noise(1.5,6,.62,dist=2.6);b=h.noise(3.6,5,.6,dist=1.4);c=h.mix(h.rng(a,.38,.62),(.034,.009,.005),(.110,.028,.010));c=h.mix(h.mul(h.rng(b,.58,.66),.6),c,(.190,.062,.020))
    _finish(h,c,0.0,.20,h.bump(b,.03,.01),(.40,.19,.09),.45);h.set(Coat_Weight=.5,Coat_Roughness=.12)
def timber(name,dark,light,pores,rub):
    """Any other wood, figure along the grip."""
    h=M(name);g_=h.noise(1.2,7,.62,stretch=(1.6,1.6,.15),dist=.9);ln=h.noise(9,4,.6,stretch=(1.4,1.4,.05));c=h.mix(h.rng(g_,.32,.68),dark,light);c=h.mix(h.mul(h.rng(ln,.55,.70),.55),c,pores)
    _finish(h,c,0.0,h.rng(ln,.4,.7,.38,.56),h.bump(ln,.16,.008),rub,.6,(.016,.009,.005));return h.m
LIB.update(beech=lambda:timber('beech',(.225,.098,.036),(.385,.200,.085),(.120,.050,.020),(.52,.33,.18)),ebony=lambda:timber('ebony',(.010,.007,.006),(.030,.020,.016),(.004,.003,.003),(.11,.080,.060)))
@material
def green_bronze(h):                                                    # bronze dug up: green and blue in every hollow, brown on the flats, bright where it is held
    a,b=h.noise(1.0,7,.66),h.noise(5.0,7,.70);c=h.mix(h.rng(a,.3,.7),(.095,.046,.018),(.230,.115,.040));v=h.most(h.rng(h.bend,.02,-.22),h.mul(h.rng(b,.50,.62),h.rng(a,.40,.60)))
    c=h.mix(v,c,h.mix(h.rng(b,.35,.7),(.045,.200,.150),(.150,.360,.300)));w=h.mul(worn(h),h.math('SUBTRACT',1.0,h.mul(v,.6)));c=h.mix(w,c,(.72,.42,.16));g=h.rng(h.ao(.9,8),.50,.10);c=h.mix(h.mul(g,.6),c,(.010,.022,.018))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(v,.92)),Roughness=h.mix_(v,h.rng(a,.3,.7,.26,.42),.80),Normal=h.bump(h.mul(b,v),.45,.02))
@material
def black_iron(h):                                                      # hammered, blacked in the fire
    d=h.n('ShaderNodeTexVoronoi',i_Scale=3.4,feature='SMOOTH_F1');h.L(h.co,d.inputs[0]);mid=h.noise(3.5,7,.65);c=h.mix(h.rng(mid,.3,.7),(.013,.013,.015),(.046,.045,.047))
    c=h.mix(h.mul(h.rng(h.noise(6,7,.7),.62,.72),.7),c,(.110,.045,.018));_finish(h,c,.9,h.rng(mid,.3,.7,.36,.54),h.bump(d.outputs[0],.55,.05,h.bump(mid,.2,.01)),(.34,.34,.35),.85)
def stone(name,dark,light,vein,rough=.78,polish=0.0,scale=1.0):
    """Cut stone: mottled, veined, chipped pale at its edges. polish 1: jade, turned in the hand for a thousand years."""
    h=M(name);a,b=h.noise(1.3*scale,7,.62,dist=1.6),h.noise(7.0*scale,7,.72);vn=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(.9*scale,6,.6,dist=2.2),.5)),.018,.0);c=h.mix(h.rng(a,.32,.68),dark,light);c=h.mix(h.mul(h.rng(b,.55,.75),.4),c,tuple(x*.45 for x in dark));c=h.mix(h.mul(vn,.75),c,vein)
    _finish(h,c,0.0,h.rng(b,.3,.7,rough-.08,rough+.06),h.bump(b,.55*(1-.85*polish),.02),tuple(min(1,x*1.35+.04) for x in light),.8*(1-.6*polish),tuple(x*.16 for x in dark))
    if polish:h.set(Coat_Weight=.55*polish,Coat_Roughness=.08)
    return h.m
LIB.update(sandstone=lambda:stone('sandstone',(.260,.165,.085),(.430,.300,.175),(.170,.080,.036),.86),basalt=lambda:stone('basalt',(.022,.022,.025),(.060,.060,.064),(.11,.11,.11),.74),
           jade=lambda:stone('jade',(.018,.105,.052),(.090,.270,.150),(.30,.43,.30),.24,1.0),turquoise=lambda:stone('turquoise',(.020,.235,.235),(.080,.420,.390),(.060,.036,.018),.34,.8),marble=lambda:stone('marble',(.50,.48,.45),(.74,.72,.69),(.16,.15,.16),.24,1.0,.7))
@material
def bone(h):                                                            # old bone: yellowed, cracked along its length, brown in the cracks
    a=h.noise(1.2,6,.6);cr=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.noise(2.2,5,.6,stretch=(1.8,1.8,.12),dist=.8),.5)),.014,.0);por=h.rng(h.noise(20,4,.6),.64,.72)
    c=h.mix(h.rng(a,.3,.7),(.42,.315,.185),(.66,.565,.400));c=h.mix(h.mul(h.most(cr,por),.85),c,(.085,.042,.018));_finish(h,c,0.0,h.rng(a,.3,.7,.34,.50),h.bump(h.math('SUBTRACT',1.0,h.most(cr,por)),.45,.012),(.80,.73,.58),.5,(.060,.032,.014))
@material
def copper(h):                                                          # worn copper, darkened, pink where it is rubbed
    a=h.noise(2.4,7,.62);c=h.mix(h.rng(a,.3,.7),(.20,.062,.026),(.43,.155,.072));_finish(h,c,1.0,h.rng(a,.3,.7,.24,.40),h.bump(a,.08,.01),(.93,.52,.36),.8,(.016,.012,.008))
LIB.update(blue_paint=lambda:painted('blue_paint',(.022,.075,.290),primer=(.09,.10,.11)),purple_paint=lambda:painted('purple_paint',(.120,.020,.290),primer=(.09,.10,.11)),teal_paint=lambda:painted('teal_paint',(.010,.300,.330),primer=(.09,.10,.11)),night_steel=lambda:painted('night_steel',(.040,.048,.085),(.022,.026,.050),primer=(.10,.105,.13),gloss=.34))
@material
def lacquer(h):                                                         # deep red over black, many coats, rubbed through to the black and then the wood at its edges. It does not light up (red_lacquer does)
    a=h.noise(1.6,6,.6);c=h.mix(h.rng(a,.3,.7),(.150,.006,.004),(.300,.016,.008));w=worn(h);c=h.mix(h.rng(w,.15,.45),c,(.012,.008,.007));c=h.mix(h.rng(w,.60,.85),c,(.26,.13,.055));g=grime(h);c=h.mix(h.mul(g,.8),c,(.010,.004,.003))
    h.set(Base_Color=c,Metallic=0.0,Roughness=h.add(.20,h.mul(g,.4)),Normal=h.bump(a,.03,.01),Coat_Weight=.8,Coat_Roughness=.06)
