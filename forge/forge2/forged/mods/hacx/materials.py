# HacX's own surfaces, read off its nine guns: cold white shell with cyan print, nuclear orange, speckle, topographic blue steel, carbon, flaking black, drab, frozen fire.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def _shell(h,c,seam,rough,rub,much=.8,coat=.0,chips=None):
    """How moulded shell ages: panels parted by a dark line, corners scuffed, fingerprints, a chip or two down to what is under it."""
    mid,fine=h.noise(5.5,7,.70),h.noise(46,2,.5);k=h.mul(worn(h),much)
    if chips:s=h.rng(h.add(h.mul(worn(h),.55),h.mul(mid,.62)),.62,.65);c=h.mix(s,c,chips)
    c=h.mix(k,c,rub);g=grime(h);c=h.mix(h.mul(g,.85),c,seam);h.set(Base_Color=c,Roughness=h.add(h.rng(h.noise(1.2,5,.6),.3,.7,rough-.07,rough+.09),h.mul(g,.25)),Normal=h.bump(fine,.10,.002,h.bump(mid,.05,.006)),Coat_Weight=coat,Coat_Roughness=.12)
def tri(h,scale,wide=.03,tilt=0.0):
    """Lines three ways, a net of triangles, on whichever way the surface faces: 0..1."""
    x,y,z=h.xyz();q=h.add(x,h.mul(y,.83));out=None
    for a in(0,60,120):
        a=math.radians(a+tilt);v=h.add(h.mul(q,math.cos(a)*scale),h.mul(z,math.sin(a)*scale));l=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',h.math('FRACT',v),.5)),.5-wide,.5-wide*.4);out=l if out is None else h.most(out,l)
    return out
@material
def cryo_shell(h):                                                      # the cryogun: cold white laminate, faintly blue, every part line grey, frost caught in the corners
    a=h.noise(.9,5,.6);sp=h.noise(30,3,.6);c=h.mix(h.rng(a,.3,.7),(.47,.505,.53),(.66,.685,.70));c=h.mix(h.mul(h.rng(sp,.60,.72),.30),c,(.30,.34,.37));_shell(h,c,(.045,.060,.072),.40,(.33,.35,.37),.45,.25,(.20,.215,.225))
@material
def cryo_print(h):                                                      # the same shell with its print on it, for what is too round to draw on: rows of chevrons and bars in cyan, here and there, scratched, a black hair line where panels meet
    a=h.noise(.9,5,.6);sp=h.noise(30,3,.6);c=h.mix(h.rng(a,.3,.7),(.47,.505,.53),(.66,.685,.70));c=h.mix(h.mul(h.rng(sp,.60,.72),.30),c,(.30,.34,.37))
    x,y,z=h.xyz();q=h.add(x,h.mul(y,.83));fr=lambda v:h.math('FRACT',v);step=lambda v,e:h.rng(v,e-.02,e+.02);V=h.mul(z,1.55);row=fr(V);lift=h.math('ABSOLUTE',h.math('SUBTRACT',row,.5))
    v=h.n('ShaderNodeTexWhiteNoise',noise_dimensions='1D');h.L(h.math('FLOOR',V),v.inputs['W']);r=v.outputs['Value'];inrow=h.mul(step(row,.24),h.inv(step(row,.76)))
    chev=h.inv(step(fr(h.add(h.mul(q,3.4),h.mul(lift,2.2))),.42));w=h.n('ShaderNodeTexWhiteNoise',noise_dimensions='1D');h.L(h.math('FLOOR',h.mul(q,11.0)),w.inputs['W']);bars=step(w.outputs['Value'],.52);kind=step(r,.55)
    where=h.rng(h.add(h.noise(.55,2,.5),h.mul(r,.18)),.57,.585);scr=h.rng(h.noise(2.4,3,.6,stretch=(.12,2.0,11)),.62,.66);p=h.mul(h.mul(h.mul(inrow,where),h.mix_(kind,chev,bars)),h.inv(h.mul(scr,.8)));c=h.mix(h.mul(p,.96),c,(.006,.250,.530))
    line=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',fr(h.mul(q,.31)),.5)),.012,.006);c=h.mix(h.mul(line,.9),c,(.020,.024,.028));_shell(h,c,(.045,.060,.072),.36,(.33,.35,.37),.45,.35,(.20,.215,.225))
@material
def cyan_print(h):                                                      # the print on it: flat cyan, scratched back to white
    a=h.noise(.9,5,.6);sc=h.rng(h.noise(2.4,3,.6,stretch=(.12,2.0,11)),.66,.70);c=h.mix(h.rng(a,.3,.7),(.004,.205,.46),(.010,.300,.600));c=h.mix(h.mul(sc,.55),c,(.55,.62,.66));_shell(h,c,(.004,.022,.045),.34,(.52,.60,.64),.8,.35)
@material
def nuke_orange(h):                                                     # the nuker: heavy enamel, sun-warm, a black panel line, chipped to grey primer
    a=h.noise(.7,5,.62);c=h.mix(h.rng(a,.3,.7),(.64,.115,.006),(.86,.185,.010));_shell(h,c,(.026,.010,.005),.34,(.95,.36,.07),.55,.45,(.075,.076,.080))
@material
def hazard_yellow(h):                                                   # its jaws, and the stripes on everything that bites
    a=h.noise(.8,5,.62);c=h.mix(h.rng(a,.3,.7),(.68,.300,.008),(.88,.430,.020));_shell(h,c,(.030,.016,.004),.40,(.95,.62,.16),.5,.3,(.070,.068,.066))
@material
def speckle(h):                                                         # the reznator's body: blobs of grey on near black, two sizes, thick rubbery paint
    a,b=h.noise(3.1,2,.45,dist=.6),h.noise(6.3,2,.45,dist=.6);k=h.most(h.rng(a,.585,.610),h.mul(h.rng(b,.610,.632),.9));c=h.mix(k,(.021,.022,.024),(.150,.155,.165));fine=h.noise(40,3,.6);w=h.mul(worn(h),.45);c=h.mix(w,c,(.20,.205,.215));g=grime(h);c=h.mix(h.mul(g,.8),c,(.006,.006,.007))
    h.set(Base_Color=c,Roughness=h.mix_(k,.66,.50),Normal=h.bump(h.add(h.mul(k,.6),h.mul(fine,.4)),.35,.008))
@material
def contour(h):                                                         # its electrodes: steel that arcs crawled over until it looks like a map of hills
    n=h.noise(.95,3,.50,dist=1.1);f=h.math('FRACT',h.mul(n,17.0));l=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',f,.5)),.20,.08);thick=h.rng(h.math('FRACT',h.mul(n,4.25)),.80,.86);c=h.mix(h.rng(n,.3,.7),(.36,.40,.56),(.60,.63,.74));c=h.mix(h.mul(l,.80),c,(.060,.125,.52));c=h.mix(thick,c,(.022,.070,.40));w=h.mul(worn(h),.6);c=h.mix(w,c,(.86,.88,.95))
    h.set(Base_Color=c,Metallic=1.0,Roughness=h.mix_(h.most(l,thick),.24,.42),Normal=h.bump(h.math('SUBTRACT',1.0,h.most(l,thick)),.35,.006))
@material
def carbon(h):                                                          # the anti-gun's staff: twill under lacquer, its diagonal showing when it turns
    x,y,z=h.xyz();q=h.add(x,h.mul(y,.9));S=8.0;u,v=h.mul(h.add(q,z),S*.707),h.mul(h.math('SUBTRACT',z,q),S*.707);fl=lambda k:h.math('FLOOR',k);tw=h.math('FLOORED_MODULO',h.add(fl(u),fl(v)),4.0);over=h.math('LESS_THAN',tw,1.5)
    fu,fv=h.math('SUBTRACT',h.math('FRACT',u),.5),h.math('SUBTRACT',h.math('FRACT',v),.5);bow=h.mix_(over,h.math('SUBTRACT',1.0,h.mul(h.mul(fu,fu),4.0)),h.math('SUBTRACT',1.0,h.mul(h.mul(fv,fv),4.0)));c=h.mix(over,h.mix(bow,(.004,.004,.005),(.018,.019,.022)),h.mix(bow,(.010,.010,.012),(.058,.061,.070)));w=h.mul(worn(h),.35);c=h.mix(w,c,(.16,.165,.175))
    h.set(Base_Color=c,Metallic=.25,Roughness=h.mix_(over,.44,.30),Coat_Weight=1.0,Coat_Roughness=.05,Normal=h.bump(bow,.30,.008))
@material
def trigrid(h):                                                         # its grip plates: blue-black polymer scored in triangles
    a=h.noise(1.4,6,.62,dist=.7);l=tri(h,1.15,.022,15);c=h.mix(h.rng(a,.3,.7),(.028,.032,.043),(.070,.078,.098));c=h.mix(h.mul(l,.85),c,(.004,.004,.005));w=h.mul(worn(h),.7);c=h.mix(w,c,(.17,.185,.215));g=grime(h);c=h.mix(h.mul(g,.8),c,(.005,.005,.006));h.set(Base_Color=c,Roughness=h.rng(a,.3,.7,.42,.60),Normal=h.bump(h.inv(l),.55,.010))
@material
def flaked_black(h):                                                    # the photon 'zooka: black that comes off in flakes and shows orange rust under it
    a,b=h.noise(1.3,7,.68,dist=.4),h.noise(7.5,7,.75);k=h.rng(h.add(h.add(h.mul(a,.45),h.mul(b,.50)),h.mul(worn(h),.12)),.555,.580);c=h.mix(h.rng(a,.3,.7),(.020,.020,.022),(.052,.050,.051));c=h.mix(h.mul(k,.92),c,h.mix(h.rng(b,.4,.7),(.090,.030,.010),(.30,.115,.030)));w=h.mul(worn(h),.7);c=h.mix(w,c,(.21,.205,.20));g=grime(h);c=h.mix(h.mul(g,.8),c,(.006,.005,.004))
    h.set(Base_Color=c,Metallic=h.mul(h.inv(k),.7),Roughness=h.mix_(k,.40,.80),Normal=h.bump(h.inv(k),.55,.010))
@material
def rez_drab(h):                                                        # the x-pistol: brown-green phosphate, fine hairline scratches all ways, grey corners
    a,b=h.noise(1.6,7,.66),h.noise(30,3,.6);s1=h.rng(h.noise(3.0,3,.6,stretch=(.10,2.0,10.0)),.665,.70);s2=h.rng(h.noise(3.0,3,.6,stretch=(9.0,2.0,.12)),.67,.70);c=h.mix(h.rng(a,.3,.7),(.030,.028,.017),(.062,.058,.038));c=h.mix(h.mul(h.rng(b,.55,.75),.4),c,(.095,.090,.064));c=h.mix(h.mul(h.most(s1,s2),.7),c,(.006,.006,.004));w=h.mul(worn(h),.95);c=h.mix(w,c,(.27,.262,.225));g=grime(h);c=h.mix(h.mul(g,.8),c,(.008,.007,.005))
    h.set(Base_Color=c,Metallic=h.math('SUBTRACT',.75,h.mul(g,.4)),Roughness=h.mix_(w,h.rng(a,.3,.7,.50,.66),.30),Normal=h.bump(b,.25,.004))
@material
def red_scale(h):                                                       # what is under the anti-gun's fingers: black skin cracked in cells, something red showing through
    v=h.n('ShaderNodeTexVoronoi',i_Scale=5.0,feature='DISTANCE_TO_EDGE');h.L(h.co,v.inputs[0]);e=h.rng(v.outputs[0],.035,.12);n=h.noise(1.6,4,.6);hot=h.mul(h.inv(e),h.rng(n,.40,.62));c=h.mix(e,(.40,.006,.004),h.mix(h.rng(n,.3,.7),(.016,.005,.006),(.060,.010,.010)));h.set(Base_Color=c,Roughness=h.mix_(e,.30,.46),Normal=h.bump(e,.8,.025),Emission_Color=(1.0,.020,.008),Emission_Strength=h.mul(hot,1.4))
@material
def frozen_fire(h):                                                     # the anti-gun's core: an explosion somebody stopped. Ink blue, magenta, yellow-white, slow in the glass
    a=h.noise(.85,4,.58,dist=1.5);r=h.n('ShaderNodeValToRGB');e=r.color_ramp.elements
    for i,(p,c) in enumerate(((.33,(.006,.010,.070)),(.43,(.050,.012,.150)),(.50,(.75,.012,.140)),(.57,(1.0,.130,.030)),(.65,(1.0,.62,.130)))):
        k=e[i] if i<2 else e.new(p);k.position=p;k.color=(*c,1)
    h.L(a,r.inputs[0]);h.set(Base_Color=(.02,.01,.03),Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=r.outputs[0],Emission_Strength=h.rng(a,.32,.66,.35,1.35));return
def screenlight(name,colour,power,lines=0.0):                           # anything of its that is on: a flat glow, scan lines if it is a screen
    h=M(name);x,y,z=h.xyz();c=colour;s=power
    if lines:s=h.mul(h.rng(h.math('SINE',h.mul(z,lines)),-.6,.4,.55,1.0),power)
    f=h.n('ShaderNodeLayerWeight',i_Blend=.4);h.set(Base_Color=tuple(v*.25 for v in colour),Roughness=.18,Coat_Weight=.6,Coat_Roughness=.04,Emission_Color=h.mix(h.rng(f.outputs['Facing'],.0,.5),tuple(min(1,v*.9+.05) for v in colour),colour),Emission_Strength=s);return h.m
LIB.update(photon=lambda:screenlight('photon',(.012,.80,.020),.55),trace=lambda:screenlight('trace',(.004,.30,.040),.16,140.0),rez_red=lambda:screenlight('rez_red',(1.0,.020,.012),.70),cold_light=lambda:screenlight('cold_light',(.14,.50,1.0),1.3))
@material
def dead_glass(h):                                                      # a screen that is off, or a visor nobody is behind
    n=h.noise(2.0,5,.6);h.set(Base_Color=(.004,.007,.008),Roughness=h.rng(n,.3,.7,.04,.14),Coat_Weight=1.0,Coat_Roughness=.02);h.bs.inputs['Specular IOR Level'].default_value=1.0
_cut=engraved
def engraved(m,pic,box,lit=None,power=1.1,**k):
    """shelf.py's, and one word more. lit=(r, g, b): what is let in is on: screens, traces, arcs."""
    m=_cut(m,pic,box,**k)
    if lit:kk={a:k[a] for a in ('how','axis','reach') if a in k};uv,face=on_board(m,box,**kk);m.set(Emission_Color=lit,Emission_Strength=m.mul(m.mul(im(m,uv,pic+'_2.png')[0],face),power))
    return m
