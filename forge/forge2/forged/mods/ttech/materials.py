# Treasure Tech's own surfaces, read off its guns, chests and tutorial walls: toy-bright enamel over old cars, ink in every corner, a white glint on every edge, lilac stone, honey, real gold.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
INK=(.012,.007,.030)                                                    # its outline: never black, always this
def ink(h):return h.math('MAXIMUM',h.rng(h.ao(.7,8),.66,.16),h.rng(h.bend,-.08,-.34,0,.95),cl=True)
def glint(h):return h.rng(h.bend,.07,.30)                               # every edge is caught by the light, chipped or not
def enamel_(name,shade,body,light,rough=.20,flake=0.0,under=(.30,.31,.35),metal=0.0,mud=0.0):
    """A colour the way its artist lays one: a dark, a middle and a light of it in soft patches, a pale edge, ink in the corners, clear coat over all."""
    h=M(name);a,b=h.noise(.75,3,.5,dist=.5),h.noise(6.0,7,.72);c=h.mix(h.rng(a,.30,.48),shade,body);c=h.mix(h.mul(h.rng(a,.56,.74),.55),c,light)
    if flake:f=h.n('ShaderNodeTexVoronoi',i_Scale=26.0);h.L(h.co,f.inputs[0]);s=h.rgb(f.outputs['Color']);c=h.mix(h.mul(h.rng(s[0],.55,1.0),flake),c,light)
    k=h.rng(h.add(h.mul(worn(h),.62),h.mul(b,.52)),.66,.69);e=glint(h);c=h.mix(h.mul(e,.62),c,light);c=h.mix(k,c,under)
    if mud:d=h.noise(1.3,7,.66,dist=.4);x,y,z=h.xyz();m=h.rng(h.add(h.mul(d,1.0),h.mul(b,.30)),.72,.76);c=h.mix(h.mul(m,mud),c,h.mix(h.rng(b,.35,.65),(.085,.045,.020),(.21,.125,.060)));k=h.most(k,h.mul(m,mud))
    i=ink(h);c=h.mix(h.mul(i,.92),c,INK);h.set(Base_Color=c,Metallic=h.mul(h.inv(k),metal),Roughness=h.add(h.mix_(k,rough,.62),h.mul(i,.3)),Coat_Weight=h.mul(h.inv(k),.9),Coat_Roughness=.05,Normal=h.bump(h.inv(k),.5,.006));return h.m
LIB.update(buster_red=lambda:enamel_('buster_red',(.150,.002,.006),(.52,.006,.010),(1.0,.16,.12),.16,.35,metal=.45),kuma_teal=lambda:enamel_('kuma_teal',(.004,.075,.095),(.012,.260,.270),(.36,.86,.80),.20),hornet_amber=lambda:enamel_('hornet_amber',(.38,.095,.004),(.90,.330,.008),(1.0,.74,.20),.20),rally_white=lambda:enamel_('rally_white',(.34,.31,.50),(.70,.69,.78),(.95,.95,1.0),.18,mud=.95))
@material
def ink_steel(h):                                                       # what is not painted: blue-violet steel, dark as its outlines, a lilac edge
    a,b=h.noise(1.2,5,.6),h.noise(7,6,.7);c=h.mix(h.rng(a,.32,.68),(.030,.027,.074),(.082,.079,.175));c=h.mix(h.mul(h.rng(b,.58,.74),.4),c,(.090,.090,.180));e=h.most(h.mul(glint(h),.75),h.mul(worn(h),.8));c=h.mix(e,c,(.46,.45,.62));i=ink(h);c=h.mix(h.mul(i,.85),c,(.006,.004,.016))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.95,h.mul(i,.5)),Roughness=h.mix_(e,h.rng(b,.3,.7,.30,.44),.18),Normal=h.bump(b,.07,.005))
@material
def chrome_trim(h):                                                     # off a real car: mirror, faint blue, bubbled where it lived near the road
    a,b=h.noise(.8,4,.55),h.noise(9,6,.75);p=h.mul(h.rng(b,.66,.70),h.rng(a,.50,.62));c=h.mix(h.rng(a,.3,.7),(.62,.66,.74),(.84,.86,.90));c=h.mix(p,c,(.23,.12,.055));i=ink(h);c=h.mix(h.mul(i,.8),c,(.020,.018,.040));h.set(Base_Color=c,Metallic=h.mul(h.inv(h.mul(p,.8)),.86),Roughness=h.add(h.mix_(p,.20,.62),h.mul(i,.3)),Normal=h.bump(p,.4,.010))
@material
def treasure_gold(h):                                                   # its gold is GOLD: yellow, warm orange in its shade, dented by teeth
    a,b=h.noise(1.6,4,.55),h.noise(5,5,.62);c=h.mix(h.rng(a,.3,.7),(.86,.42,.060),(1.0,.68,.180));e=glint(h);c=h.mix(h.mul(e,.7),c,(1.0,.92,.58));i=ink(h);c=h.mix(h.mul(i,.9),c,(.110,.026,.010));h.set(Base_Color=c,Metallic=1.0,Roughness=h.add(h.rng(b,.3,.7,.13,.26),h.mul(i,.3)),Normal=h.bump(b,.14,.016))
@material
def chest_wood(h):                                                      # planks painted red once: grain, nail stain, lighter where hands lift it
    x,y,z=h.xyz();pl=h.math('FRACT',h.mul(h.add(z,h.mul(y,.7)),1.15));l=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',pl,.5)),.465,.485);g_=h.noise(1.3,7,.64,stretch=(.14,1.7,1.7),dist=.9);ln=h.noise(8,5,.62,stretch=(.06,1.6,1.6));c=h.mix(h.rng(g_,.30,.70),(.105,.016,.007),(.40,.070,.018));c=h.mix(h.mul(h.rng(ln,.50,.68),.7),c,(.050,.008,.006));w=h.mul(worn(h),.8);c=h.mix(w,c,(.60,.27,.10));c=h.mix(l,c,(.014,.004,.010));i=ink(h);c=h.mix(h.mul(i,.85),c,INK)
    h.set(Base_Color=c,Roughness=h.rng(ln,.4,.7,.36,.58),Coat_Weight=.35,Coat_Roughness=.18,Normal=h.bump(h.math('SUBTRACT',h.mul(ln,.4),l),.6,.016))
@material
def lilac_stone(h):                                                     # the tutorial is built of this: soft purple block, pink-white where it is broken, crumbs gone from the edges
    a,b=h.noise(1.1,6,.62,dist=.7),h.noise(8,7,.72);pit=h.rng(h.noise(3.6,3,.5),.64,.67);c=h.mix(h.rng(a,.30,.70),(.190,.075,.265),(.460,.265,.560));c=h.mix(h.mul(h.rng(b,.56,.74),.45),c,(.62,.46,.70));c=h.mix(h.mul(pit,.7),c,(.110,.036,.165));w=h.most(h.mul(glint(h),.7),h.mul(worn(h),.9));c=h.mix(w,c,(.80,.62,.84));i=ink(h);c=h.mix(h.mul(i,.92),c,(.030,.008,.055))
    h.set(Base_Color=c,Roughness=h.rng(b,.3,.7,.66,.84),Normal=h.bump(h.math('SUBTRACT',b,h.mul(pit,1.4)),.55,.024))
@material
def grip_maroon(h):                                                     # every handle: maroon rubber, a pebble in it, blushed pink on the ridges
    a=h.noise(.9,4,.55);v=h.n('ShaderNodeTexVoronoi',i_Scale=9.0,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);p=h.rng(v.outputs[0],.02,.14);c=h.mix(h.rng(a,.3,.7),(.085,.006,.020),(.215,.024,.046));c=h.mix(h.mul(h.inv(p),.6),c,(.028,.003,.014));w=h.most(h.mul(glint(h),.5),h.mul(worn(h),.8));c=h.mix(w,c,(.52,.150,.170));i=ink(h);c=h.mix(h.mul(i,.85),c,INK);h.set(Base_Color=c,Roughness=h.rng(a,.3,.7,.46,.62),Normal=h.bump(p,.55,.014))
@material
def honey(h):                                                           # what the bee guns run on: amber with bubbles hung in it, lit from inside
    a=h.noise(1.0,4,.55,dist=1.2);v=h.n('ShaderNodeTexVoronoi',i_Scale=4.6);h.L(h.co,v.inputs[0]);bub=h.rng(v.outputs[0],.16,.12);rim=h.mul(h.rng(v.outputs[0],.22,.17),h.inv(bub));f=h.n('ShaderNodeLayerWeight',i_Blend=.4);c=h.mix(h.rng(a,.30,.70),(.62,.130,.002),(1.0,.420,.020));c=h.mix(h.mul(rim,.7),c,(1.0,.80,.32));c=h.mix(h.mul(bub,.6),c,(.48,.085,.002))
    h.set(Base_Color=c,Roughness=.06,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=h.mix(h.rng(f.outputs['Facing'],.2,.9),c,(.55,.060,.0)),Emission_Strength=h.rng(a,.3,.7,.25,.65),Normal=h.bump(rim,.3,.02))
def cut_stone(name,deep,body,spark):                                    # a gem as a child draws one: three flat tones and a white star
    h=M(name);v=h.n('ShaderNodeNewGeometry').outputs['Normal'];q=h.n('ShaderNodeSeparateXYZ');h.L(v,q.inputs[0]);t=h.add(h.mul(q.outputs[2],.55),h.mul(q.outputs[0],-.45));c=h.mix(h.rng(t,-.35,-.05),deep,body);c=h.mix(h.rng(t,.30,.52),c,spark);h.set(Base_Color=c,Roughness=.03,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=c,Emission_Strength=.16);h.bs.inputs['Specular IOR Level'].default_value=1.0;return h.m
LIB.update(ruby_cut=lambda:cut_stone('ruby_cut',(.16,.0,.010),(.62,.006,.020),(1.0,.36,.36)),sky_cut=lambda:cut_stone('sky_cut',(.004,.030,.26),(.020,.20,.80),(.55,.86,1.0)),leaf_cut=lambda:cut_stone('leaf_cut',(.002,.075,.018),(.012,.38,.075),(.56,1.0,.56)))
def lampish(name,core,rim,power):
    h=M(name);f=h.n('ShaderNodeLayerWeight',i_Blend=.45);c=h.mix(h.rng(f.outputs['Facing'],.15,.80),core,rim);h.set(Base_Color=rim,Roughness=.12,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=power);return h.m
LIB.update(headlamp=lambda:lampish('headlamp',(1.0,.80,.48),(1.0,.46,.10),1.3),heat=lambda:lampish('heat',(1.0,.20,.035),(.95,.014,.005),.80),pow_pink=lambda:lampish('pow_pink',(1.0,.22,.72),(.95,.012,.38),1.1))
@material
def tooth(h):                                                           # big clean cartoon teeth, a little tea in them
    a,b=h.noise(1.4,5,.6),h.noise(6,5,.65,stretch=(1,1,.3));c=h.mix(h.rng(a,.3,.7),(.62,.52,.36),(.88,.82,.68));c=h.mix(h.mul(h.rng(b,.56,.72),.4),c,(.40,.27,.13));c=h.mix(h.mul(glint(h),.6),c,(.97,.95,.88));i=ink(h);c=h.mix(h.mul(i,.85),c,(.085,.030,.040));h.set(Base_Color=c,Roughness=.24,Coat_Weight=.6,Coat_Roughness=.08,Normal=h.bump(b,.10,.008))
_cut=engraved
def engraved(m,pic,box,lit=None,power=1.1,**k):
    """shelf.py's, and one word more. lit=(r, g, b): what is let in is lit: meters."""
    m=_cut(m,pic,box,**k)
    if lit:kk={a:k[a] for a in ('how','axis','reach') if a in k};uv,face=on_board(m,box,**kk);m.set(Emission_Color=lit,Emission_Strength=m.mul(m.mul(im(m,uv,pic+'_2.png')[0],face),power))
    return m
@material
def parchment(h):                                                       # half a map: tan hide paper, brown at its edges, folded in four
    a,b=h.noise(.9,6,.62),h.noise(9,6,.7);x,y,z=h.xyz();fo=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',h.mul(h.add(x,.02),.215)),.5)),.012,.0);c=h.mix(h.rng(a,.3,.7),(.44,.28,.125),(.72,.54,.32));c=h.mix(h.mul(h.rng(b,.56,.72),.35),c,(.30,.155,.060));c=h.mix(h.mul(fo,.7),c,(.24,.115,.045));w=glint(h);c=h.mix(h.mul(w,.7),c,(.26,.115,.040));i=ink(h);c=h.mix(h.mul(i,.7),c,(.060,.020,.012));h.set(Base_Color=c,Roughness=.82,Normal=h.bump(h.math('SUBTRACT',b,h.mul(fo,1.5)),.30,.012))
