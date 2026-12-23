# Star Wars Doom's own surfaces, read off its levels: hull plate that has flown, squadron paint worn to it, black deck, droid copper, cast ash-grey clutter, walnut, hide, scope glass, tube light.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def plates(h,wide=.62,tall=1.05,gap=.012):
    """Hull plates any way up: rows of uneven height, plates of uneven length, every third or so cut again. (the lines 0..1, a tone for each plate 0..1)."""
    x,y,z=h.xyz();fl=lambda v:h.math('FLOOR',v);fr=lambda v:h.math('FRACT',v)
    def rnd(*v):
        c=h.n('ShaderNodeCombineXYZ')
        for i,q in enumerate(v):h.L(q,c.inputs[i]) if hasattr(q,'links') else setattr(c.inputs[i],'default_value',q)
        w=h.n('ShaderNodeTexWhiteNoise',noise_dimensions='3D');h.L(c.outputs[0],w.inputs[0]);return w.outputs[0]
    near=lambda v,s:h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',fr(v),.5)),.5-gap*s,.5-gap*s*.35)
    zz=h.add(h.mul(h.add(z,h.mul(h.math('SINE',h.mul(z,1.9)),.21)),tall),.31);row=fl(zz);r=rnd(row,3.0,7.0);u=h.add(h.mul(h.add(x,h.mul(h.math('SINE',h.add(h.mul(x,1.7),h.mul(r,6.0))),.24)),h.add(wide*.7,h.mul(r,wide*.8))),h.mul(r,5.0));yy=h.add(h.mul(y,wide*.9),.47);dep=fl(yy);a,b=rnd(fl(u),row,dep),rnd(fl(u),row,h.add(dep,31.0))
    l=h.most(near(u,wide),h.most(near(zz,tall),near(yy,wide*.9)));again=h.most(h.mul(h.math('GREATER_THAN',b,.62),near(h.add(u,.5),wide)),h.mul(h.math('LESS_THAN',b,.24),near(h.add(zz,.42),tall)));return h.most(l,h.mul(again,.8)),a
def flown(h,l,tone):                                                    # what space and hangars do to white plate: soot that streaks down, rust bleeding from the seams
    a,run,fine=h.noise(1.0,6,.62),h.noise(1.5,6,.62,stretch=(3.2,3.2,.22),dist=.5),h.noise(8,6,.72);c=h.mix(tone,(.36,.355,.335),(.60,.59,.55));c=h.mix(h.mul(h.rng(run,.50,.70),.62),c,(.085,.082,.078));c=h.mix(h.mul(h.rng(fine,.56,.74),.35),c,(.17,.165,.155))
    ru=h.mul(h.rng(h.add(h.mul(run,.55),h.mul(fine,.5)),.60,.68),h.rng(a,.45,.60));c=h.mix(h.mul(ru,.85),c,(.42,.115,.025));return h.mix(h.mul(l,.88),c,(.030,.028,.027)),run,fine,ru
@material
def hull_white(h):                                                      # ship's plate, white once
    l,tone=plates(h);c,run,fine,ru=flown(h,l,tone);w=h.mul(worn(h),.85);c=h.mix(w,c,(.27,.275,.285));g=grime(h);c=h.mix(h.mul(g,.9),c,(.022,.020,.019))
    h.set(Base_Color=c,Metallic=h.mul(w,.8),Roughness=h.add(h.rng(fine,.3,.7,.42,.62),h.mul(g,.2)),Normal=h.bump(h.math('SUBTRACT',h.mul(fine,.12),h.add(l,h.mul(w,.3))),.7,.014))
def flight(name,colour):
    """A pilot's colour over hull plate: sun-pale in patches, chipped to white, to grey, to steel."""
    h=M(name);l,tone=plates(h);under,run,fine,ru=flown(h,l,tone);big,spot=h.noise(.7,5,.6),h.noise(6.5,7,.74);c=h.mix(h.rng(big,.30,.70),tuple(x*.55 for x in colour),colour);c=h.mix(h.mul(h.rng(run,.48,.66),.45),c,tuple(x*.22+.01 for x in colour))
    k=h.add(h.mul(worn(h),.75),h.mul(h.rng(h.add(h.mul(spot,.7),h.mul(big,.35)),.54,.72),.7));chip=h.rng(k,.42,.45);c=h.mix(chip,c,under);st=h.rng(k,.74,.78);c=h.mix(st,c,(.30,.305,.315));c=h.mix(h.mul(l,.85),c,(.026,.022,.020));g=grime(h);c=h.mix(h.mul(g,.88),c,(.020,.016,.014))
    h.set(Base_Color=c,Metallic=h.mul(st,.9),Roughness=h.add(h.mix_(chip,h.rng(fine,.3,.7,.36,.52),.60),h.mul(g,.2)),Normal=h.bump(h.math('SUBTRACT',h.inv(h.mul(chip,.6)),l),.75,.012));return h.m
LIB.update(flight_red=lambda:flight('flight_red',(.44,.050,.018)),flight_ochre=lambda:flight('flight_ochre',(.56,.250,.030)),flight_blue=lambda:flight('flight_blue',(.030,.085,.34)))
@material
def deck_black(h):                                                      # the black the whole place is built of, and every blaster in it: blotched, satin, grey-blue where hands and holsters rub
    a,b,fine=h.noise(.9,6,.62,dist=.4),h.noise(4.2,7,.68),h.noise(55,2,.5,stretch=(.14,1,1));c=h.mix(h.rng(a,.34,.66),(.021,.022,.026),(.056,.058,.066));c=h.mix(h.mul(h.rng(b,.56,.74),.6),c,(.098,.100,.108));w=h.mul(worn(h),.92);c=h.mix(w,c,(.26,.275,.305));g=grime(h);c=h.mix(h.mul(g,.6),c,(.010,.007,.005))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.92,h.mul(g,.5)),Roughness=h.mix_(w,h.rng(b,.3,.7,.36,.56),.24),Normal=h.bump(fine,.10,.002,h.bump(b,.10,.008)))
@material
def droid_copper(h):                                                    # a droid's shell: red copper buffed on every swell, brown clouds of oxide, black grease in the joints
    a,b=h.noise(.95,7,.62,dist=.9),h.noise(5,6,.70);sc=h.noise(2.4,3,.6,stretch=(10,.6,2.0));c=h.mix(h.rng(a,.30,.68),(.66,.265,.115),(.30,.092,.036));c=h.mix(h.mul(h.rng(b,.56,.70),.7),c,(.105,.036,.017));c=h.mix(h.mul(h.rng(sc,.64,.70),.35),c,(.86,.48,.28));w=h.mul(worn(h),.7);c=h.mix(w,c,(.95,.58,.36));g=grime(h);c=h.mix(h.mul(g,.95),c,(.010,.007,.006))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',1.0,h.mul(g,.7)),Roughness=h.add(h.mix_(w,h.rng(a,.3,.7,.20,.40),.16),h.mul(g,.35)),Normal=h.bump(b,.07,.008))
@material
def greeble_ash(h):                                                     # cast grey, thick with soot in every slot and dry-brushed bright on every top: what is bolted on
    a,b=h.noise(1.6,6,.62),h.noise(11,5,.72);c=h.mix(h.rng(a,.3,.7),(.070,.071,.074),(.155,.155,.153));c=h.mix(h.mul(h.rng(b,.54,.66),.65),c,(.030,.028,.027));ch=h.rng(h.add(h.mul(worn(h),.6),h.mul(b,.55)),.66,.69);c=h.mix(ch,c,(.42,.425,.44));top=h.rng(h.bend,.02,.30);c=h.mix(h.mul(top,.8),c,(.52,.52,.50));g=h.most(grime(h),h.rng(h.ao(.30,8),.88,.40));c=h.mix(h.mul(g,.93),c,(.012,.011,.010))
    h.set(Base_Color=c,Metallic=h.mul(h.inv(g),h.add(.45,h.mul(ch,.5))),Roughness=h.add(h.mix_(ch,h.rng(b,.3,.7,.46,.64),.28),h.mul(g,.25)),Normal=h.bump(b,.24,.010))
@material
def spacer_hide(h):                                                     # holsters, wraps, bandoliers: orange-brown hide, creased across, black in the creases
    a,cr=h.noise(1.1,7,.63),h.noise(2.4,6,.60,stretch=(1.3,.8,.55),dist=.35);fold=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',cr,.5)),.030,.0);fine=h.noise(24,4,.6);c=h.mix(h.rng(a,.3,.7),(.085,.026,.009),(.285,.105,.036));c=h.mix(h.mul(fold,.38),c,(.050,.015,.006));w=h.mul(worn(h),.8);c=h.mix(w,c,(.50,.25,.115));g=grime(h);c=h.mix(h.mul(g,.9),c,(.012,.005,.003))
    h.set(Base_Color=c,Roughness=h.mix_(w,h.rng(a,.3,.7,.40,.60),.34),Normal=h.bump(h.math('SUBTRACT',h.mul(fine,.35),h.mul(fold,.6)),.45,.012))
@material
def blaster_walnut(h):                                                  # the one warm thing on a black gun: red-brown, straight black grain, gone dark with sweat
    g_=h.noise(1.5,7,.62,stretch=(.16,1.7,1.7),dist=.7);ln=h.noise(8.5,4,.62,stretch=(.05,1.5,1.5));c=h.mix(h.rng(g_,.32,.68),(.050,.014,.006),(.220,.066,.022));c=h.mix(h.mul(h.rng(ln,.52,.66),.85),c,(.012,.005,.003));w=h.mul(worn(h),.6);c=h.mix(w,c,(.40,.17,.07));g=grime(h);c=h.mix(h.mul(g,.8),c,(.010,.005,.003))
    h.set(Base_Color=c,Roughness=h.rng(ln,.4,.7,.28,.46),Coat_Weight=.35,Coat_Roughness=.16,Normal=h.bump(ln,.28,.010))
def lens(name,deep,edge):                                               # black glass with a colour far down in it, and another where it turns away
    h=M(name);f=h.n('ShaderNodeLayerWeight',i_Blend=.35);c=h.mix(h.rng(f.outputs['Facing'],.25,.85),deep,edge);h.set(Base_Color=c,Roughness=.03,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=c,Emission_Strength=.12);h.bs.inputs['Specular IOR Level'].default_value=1.0;return h.m
LIB.update(scope_glass=lambda:lens('scope_glass',(.0008,.016,.006),(.16,.040,.006)),droid_eye=lambda:lens('droid_eye',(.42,.006,.002),(.040,.0,.006)))
def tubelight(name,core,rim,power):                                     # a lit tube behind frosted cover: white in the middle, its colour at the edge
    h=M(name);f=h.n('ShaderNodeLayerWeight',i_Blend=.45);fl=h.noise(1.4,4,.6);c=h.mix(h.rng(f.outputs['Facing'],.15,.75),core,rim);h.set(Base_Color=rim,Roughness=.35,Emission_Color=c,Emission_Strength=h.mul(h.rng(fl,.3,.7,.85,1.1),power));return h.m
LIB.update(deck_light=lambda:tubelight('deck_light',(.62,.82,1.0),(.16,.44,1.0),1.5),ion_light=lambda:tubelight('ion_light',(.10,.32,1.0),(.010,.040,.80),1.35),warn_light=lambda:tubelight('warn_light',(1.0,.045,.015),(.70,.004,.002),.70),bacta=lambda:tubelight('bacta',(.030,.20,.56),(.006,.055,.26),.42))
@material
def red_screen(h):                                                      # a pilot's screen: maroon, a grid of lines, dust on the glass
    x,y,z=h.xyz();ln=lambda v,s:h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(v,s)),.5)),.44,.49);g_=h.most(ln(x,1.7),ln(z,1.7));sc=h.math('MULTIPLY',h.add(h.math('SINE',h.mul(z,150.0)),1.0),.5);c=h.mix(g_,(.055,.004,.003),(.160,.012,.006));d=h.noise(3,6,.7);c=h.mix(h.mul(h.rng(d,.55,.75),.25),c,(.10,.05,.04))
    h.set(Base_Color=c,Roughness=.16,Coat_Weight=1.0,Coat_Roughness=.05,Emission_Color=c,Emission_Strength=h.add(.5,h.mul(sc,.5)))
_cut=engraved
def engraved(m,pic,box,lit=None,power=1.2,**k):
    """shelf.py's, and one word more. lit=(r, g, b): what is let in is a lamp, on all the time (screens, tube lights, numbers)."""
    m=_cut(m,pic,box,**k)
    if lit:
        kk={a:k[a] for a in ('how','axis','reach') if a in k};uv,face=on_board(m,box,**kk);m.set(Emission_Color=lit,Emission_Strength=m.mul(m.mul(im(m,uv,pic+'_2.png')[0],face),power))
    return m
