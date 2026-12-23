# DakkaPoints' own surfaces, read off its guns, its scoreboard and its walls: scrap cold and scrap melting, the minigun's bright dome, the Impaler's green straps, the BFG's white, the Lancer's black
# ribs and cyan breath, red numbers, riveted plate that has stood in the rain since hell came. This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def chips(h,scale,stretch=(1,1,1),wob=0.0):                             # broken into pieces: how near a piece's edge each point is, and three numbers for each piece
    co=h.co
    if wob:
        n=h.n('ShaderNodeTexNoise',i_Scale=2.2,i_Detail=3.0);h.L(h.co,n.inputs[0]);v=h.n('ShaderNodeVectorMath',operation='SCALE');h.L(n.outputs[1],v.inputs[0]);v.inputs[3].default_value=wob;q=h.n('ShaderNodeVectorMath',operation='ADD');h.L(h.co,q.inputs[0]);h.L(v.outputs[0],q.inputs[1]);co=q.outputs[0]
    mp=h.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;h.L(co,mp.inputs[0]);e,f=h.n('ShaderNodeTexVoronoi',i_Scale=scale,feature='DISTANCE_TO_EDGE'),h.n('ShaderNodeTexVoronoi',i_Scale=scale)
    h.L(mp.outputs[0],e.inputs[0]);h.L(mp.outputs[0],f.inputs[0]);return e.outputs[0],h.rgb(f.outputs[1])
@material
def scrap(h):                                                           # what spent ammunition is pressed into: cases, plate, wire, no two bits the same metal, all of it squashed flat
    e,(p,q,r)=chips(h,3.4,(1,1.25,.8),.35);k=h.rng(e,.0,.055);b=h.noise(9,5,.7);c=h.mix(h.rng(p,.30,.32),(.115,.118,.125),(.030,.031,.035));c=h.mix(h.rng(p,.55,.57),c,(.360,.215,.060));c=h.mix(h.rng(p,.72,.74),c,(.260,.085,.036));c=h.mix(h.rng(p,.84,.86),c,(.420,.430,.440));c=h.mix(h.mul(h.rng(b,.52,.70),.55),c,(.110,.040,.014));c=h.mix(h.inv(k),c,(.004,.004,.004))
    w=h.rng(h.bend,.08,.4);c=h.mix(w,c,(.70,.66,.58));c=h.mix(h.mul(grime(h),.85),c,(.006,.004,.003));h.set(Base_Color=c,Metallic=h.mul(k,.95),Roughness=h.mix_(w,h.rng(q,0,1,.24,.60),.18),Normal=h.bump(h.add(h.mul(k,.6),h.mul(r,.9)),.80,.045,h.bump(b,.12,.006)))
@material
def scrap_hot(h):                                                       # the same, out of the barrel: every face its own orange, white where it is thinnest, red cracks between
    e,(p,q,r)=chips(h,1.5,(1,1,1),.12);k=h.rng(e,.0,.05);b=h.noise(3.4,5,.65);t=h.add(h.mul(p,.75),h.mul(b,.40));c=h.mix(h.rng(t,.15,.55),(.20,.010,.001),(.85,.090,.003));c=h.mix(h.rng(t,.55,.95),c,(1.0,.34,.016));c=h.mix(h.inv(k),c,(.180,.006,.001));c=h.mix(h.mul(h.rng(h.bend,.05,.35),.8),c,(1.0,.52,.080))
    h.set(Base_Color=c,Roughness=.42,Emission_Color=c,Emission_Strength=h.mix_(h.rng(t,.25,.95),.08,.62),Normal=h.bump(h.add(h.mul(k,.6),h.mul(r,.8)),.75,.05))
@material
def dome_chrome(h):                                                     # the minigun's nose: ground bright, a hard black sky in it, hair scratches going round, blue at the bores
    a,ln=h.noise(.8,4,.5),h.noise(24,3,.6,stretch=(1,.05,1));c=h.mix(h.rng(a,.3,.7),(.40,.41,.43),(.68,.69,.71));c=h.mix(h.mul(h.rng(ln,.54,.72),.35),c,(.180,.185,.195));t=h.rng(h.bend,-.06,-.34);c=h.mix(h.mul(t,.75),c,(.060,.068,.110));w=h.rng(h.bend,.06,.3);c=h.mix(w,c,(.92,.93,.94));c=h.mix(h.mul(grime(h),.85),c,(.010,.010,.013))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.mul(h.rng(ln,.4,.7),.10),.11),Normal=h.bump(ln,.06,.002,h.bump(a,.05,.04)))
@material
def strap_green(h):                                                     # the straps round the Impaler's three tubes: thick green house paint, brush marks, knocked off at the bolts
    a,b,ln=h.noise(.9,6,.6),h.noise(5,7,.7),h.noise(13,3,.6,stretch=(.06,1,1.4));c=h.mix(h.rng(a,.3,.7),(.022,.040,.012),(.072,.102,.032));c=h.mix(h.mul(h.rng(ln,.5,.7),.4),c,(.120,.155,.058));k=h.rng(h.add(h.mul(worn(h),.85),h.mul(h.rng(b,.56,.80),.42)),.52,.57);c=h.mix(k,c,h.mix(h.rng(b,.3,.7),(.100,.046,.022),(.250,.235,.215)));c=h.mix(h.mul(grime(h),.9),c,(.010,.008,.004))
    h.set(Base_Color=c,Metallic=h.mul(k,.7),Roughness=h.mix_(k,.46,.40),Normal=h.bump(h.inv(k),.95,.016,h.bump(ln,.20,.004)))
@material
def big_white(h):                                                       # the BFG's deck: white enamel over cast plates, black in every joint, brown weeping down from them
    a,b,run=h.noise(.8,6,.6),h.noise(6,7,.72),h.noise(3.4,4,.6,stretch=(2.4,2.4,.14));c=h.mix(h.rng(a,.3,.7),(.48,.49,.50),(.78,.79,.79));c=h.mix(h.mul(h.rng(run,.58,.70),.45),c,(.200,.120,.060));k=h.rng(h.add(h.mul(worn(h),.70),h.mul(h.rng(b,.58,.80),.45)),.55,.60);c=h.mix(k,c,(.120,.122,.130));g=h.most(grime(h),h.rng(h.bend,-.04,-.30));c=h.mix(h.mul(g,.94),c,(.010,.011,.015))
    h.set(Base_Color=c,Metallic=h.mul(k,.7),Roughness=h.mix_(k,.30,.44),Coat_Weight=.3,Coat_Roughness=.10,Normal=h.bump(h.inv(k),.65,.009))
@material
def lancer_black(h):                                                    # the Lancer: matt black, cast with fine slant ribs, grey where they catch
    s=h.xyz();w=h.math('SINE',h.mul(h.add(s[0],h.add(h.mul(s[2],.8),h.mul(s[1],.8))),34.0));k=h.rng(w,-.3,.5);a=h.noise(1.0,6,.6);c=h.mix(h.rng(a,.3,.7),(.008,.009,.011),(.030,.032,.037));c=h.mix(h.mul(k,.35),c,(.075,.080,.090));wr=h.mul(h.rng(h.bend,.08,.4),.9);c=h.mix(wr,c,(.34,.36,.39));c=h.mix(h.mul(grime(h),.8),c,(.003,.003,.004))
    h.set(Base_Color=c,Metallic=.65,Roughness=h.mix_(wr,.44,.24),Normal=h.bump(k,.40,.010))
def burn(name,lo,hi,power,cut=.0):
    h=M(name);a=h.noise(1.8,4,.6,dist=.8);c=h.mix(h.rng(a,.35,.65),lo,hi);h.set(Base_Color=c,Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mul(h.rng(a,.25,.7,.55,1.1),power));return h.m
LIB.update(arc_cyan=lambda:burn('arc_cyan',(.010,.42,.72),(.030,.60,1.0),.34),number_red=lambda:burn('number_red',(.80,.010,.006),(1.0,.014,.006),.45),score_orange=lambda:burn('score_orange',(.90,.120,.004),(1.0,.24,.004),.36),score_blue=lambda:burn('score_blue',(.006,.140,.85),(.010,.24,1.0),.36))
@material
def number_off(h):h.set(Base_Color=(.030,.003,.003),Roughness=.22,Coat_Weight=1.0,Coat_Roughness=.04)      # a segment that is not lit
@material
def rain_plate(h):                                                      # its outposts: squares of brown-black plate, rust in spots, a pale edge
    a,b,f=h.noise(1.0,7,.66),h.noise(5,7,.74),h.noise(17,4,.7);c=h.mix(h.rng(a,.3,.7),(.030,.027,.020),(.090,.076,.048));c=h.mix(h.rng(b,.54,.62),c,(.160,.062,.020));c=h.mix(h.mul(h.rng(f,.58,.70),.8),c,(.070,.090,.110));w=h.mul(worn(h),.9);c=h.mix(w,c,(.300,.240,.170));c=h.mix(h.mul(grime(h),.92),c,(.007,.006,.004));h.set(Base_Color=c,Metallic=h.mix_(h.rng(b,.54,.62),.65,.10),Roughness=h.rng(b,.3,.7,.50,.82),Normal=h.bump(h.add(b,h.mul(f,.4)),.50,.014))
@material
def vampire(h):                                                         # the sphere that feeds you: blood-red glass, thick, a slow light in it
    a,b=h.noise(1.0,4,.55,dist=1.4),h.noise(4,4,.6);c=h.mix(h.rng(a,.35,.65),(.150,.002,.003),(.62,.014,.018));v=h.rng(h.bend,.0,-.20);c=h.mix(v,c,(.030,.000,.001));w=h.rng(h.bend,.08,.35);c=h.mix(h.mul(w,.7),c,(.95,.30,.26));h.set(Base_Color=c,Roughness=.10,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=(1.0,.022,.018),Emission_Strength=h.mul(h.mul(h.rng(a,.46,.70),h.inv(v)),.42),Normal=h.bump(b,.06,.01));h.bs.inputs['Subsurface Weight'].default_value=.20
@material
def belt_brass(h):                                                      # by the thousand: yellow brass, thumbed, sooty at the neck
    a,ln=h.noise(1.5,6,.62),h.noise(20,3,.6,stretch=(.06,1.4,1.4));c=h.mix(h.rng(a,.3,.7),(.34,.170,.036),(.66,.400,.120));c=h.mix(h.mul(h.rng(a,.62,.76),.7),c,(.120,.055,.020));w=h.rng(h.bend,.06,.34);c=h.mix(w,c,(.98,.78,.42));c=h.mix(h.mul(grime(h),.9),c,(.012,.007,.004));h.set(Base_Color=c,Metallic=1.0,Roughness=h.mix_(w,.27,.16),Normal=h.bump(ln,.07,.002))
@material
def hunting_wood(h):                                                    # stocks: brown, dry, dark along the grain, a pale bruise at each corner
    g_=h.noise(1.7,7,.64,stretch=(.09,1.7,1.7),dist=.6);ln=h.noise(12,4,.62,stretch=(.035,1.5,1.5));c=h.mix(h.rng(g_,.32,.68),(.085,.036,.014),(.250,.120,.046));c=h.mix(h.mul(h.rng(ln,.52,.70),.65),c,(.038,.015,.006));w=worn(h);c=h.mix(h.mul(w,.8),c,(.42,.250,.120));c=h.mix(h.mul(grime(h),.9),c,(.012,.005,.002));h.set(Base_Color=c,Roughness=h.rng(ln,.3,.7,.42,.62),Normal=h.bump(ln,.28,.007))
@material
def caution(h):                                                         # the end slats: rust and dun on the slant, more rust than paint
    s=h.xyz();w=h.math('SINE',h.mul(h.math('SUBTRACT',s[0],s[2]),6.4));k=h.rng(w,-.08,.08);b=h.noise(4.5,7,.74);c=h.mix(k,h.mix(h.rng(b,.3,.7),(.036,.026,.018),(.085,.058,.036)),h.mix(h.rng(b,.3,.7),(.260,.130,.050),(.440,.270,.120)));c=h.mix(h.rng(b,.58,.64),c,(.130,.048,.016));c=h.mix(h.mul(worn(h),.8),c,(.33,.29,.24));c=h.mix(h.mul(grime(h),.9),c,(.008,.005,.003));h.set(Base_Color=c,Metallic=.25,Roughness=.62,Normal=h.bump(b,.45,.010))
@material
def soot_steel(h):                                                      # everything else: grey steel, sooted, bright at its corners
    a,b=h.noise(1.1,7,.64),h.noise(28,3,.6);c=h.mix(h.rng(a,.3,.7),(.026,.027,.030),(.120,.122,.128));w=h.rng(h.bend,.06,.36);c=h.mix(w,c,(.60,.61,.63));c=h.mix(h.mul(grime(h),.85),c,(.005,.005,.005));h.set(Base_Color=c,Metallic=.95,Roughness=h.mix_(w,h.rng(a,.3,.7,.28,.52),.20),Normal=h.bump(b,.10,.003))
