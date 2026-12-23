# UJJD's own surfaces: thirty bright planets out of a cheerful computer. Everything in it is lit from the upper left, in four flat bands of colour with a white glint, whichever way it turns. The real shine is kept low: at first it washed the letters and the crate out to cream.
# That light is painted on, here as there: `bands` is it, and every material below is made with it. Nothing is dirty.
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def lit_from(h,way=(-.52,-.42,.74)):                                    # how much a point looks to the upper left: 0..1
    d=h.n('ShaderNodeVectorMath',operation='DOT_PRODUCT');h.L(h.n('ShaderNodeTexCoord').outputs['Normal'],d.inputs[0]);d.inputs[1].default_value=way;return h.rng(d.outputs['Value'],-1.0,1.0)
def bands(h,tones,wobble=.02,edges=(.34,.58,.89),soft=.018):            # tones: dark, middle, light, brightest
    t=h.add(lit_from(h),h.mul(h.math('SUBTRACT',h.noise(1.1,2,.5),.5),wobble*2));c=tones[0]
    for e,k in zip(edges,tones[1:]):c=h.mix(h.rng(t,e-soft,e+soft),c,k)
    return c,t
def toon(name,tones,rough=.30,metal=0.0,glint=.945,coat=.30,mark=None):  # mark(h, colour): a pattern put on before the glint
    h=M(name);c,t=bands(h,tones);c=mark(h,c) if mark else c;c=h.mix(h.mul(grime(h),.75),c,tuple(x*.35 for x in tones[0]));c=h.mix(h.mul(h.rng(h.bend,.16,.42),.55),c,tones[3]);g=h.rng(t,glint,glint+.012);c=h.mix(g,c,(1.0,1.0,1.0));h.set(Base_Color=c,Metallic=metal,Roughness=rough,Coat_Weight=coat,Coat_Roughness=.10,Emission_Color=c,Emission_Strength=.11);return h.m
_x=lambda *v:tuple(tuple(int(q[i:i+2],16)/255 for i in(0,2,4)) for q in v)
_l=lambda t:tuple(tuple(x**2.2 for x in q) for q in t)                  # written as they are on the screen
def tones(*v):return _l(_x(*v))
def plates(h,c):                                                        # cut plates with bright seams
    b=h.n('ShaderNodeTexBrick',i_Scale=1.0,i_Mortar_Size=.022,i_Brick_Width=1.35,i_Row_Height=.72);m=h.n('ShaderNodeMapping');m.inputs['Rotation'].default_value=(math.pi/2,0,0);h.L(h.co,m.inputs[0]);h.L(m.outputs[0],b.inputs[0]);b.inputs[1].default_value=(0,0,0,1);b.inputs[2].default_value=(0,0,0,1);b.inputs[3].default_value=(1,1,1,1);return h.mix(h.mul(b.outputs[0],.9),c,tones('0A1A6A')[0])
def swirl(h,c,second=tones('E8203A','C0102A')):                        # candy: a stripe that goes round it
    s=h.xyz();a=h.math('ARCTAN2',s[1],s[2]);u=h.math('FRACT',h.add(h.mul(s[0],1.05),h.math('DIVIDE',a,2*math.pi)));t=lit_from(h);k=h.mul(h.rng(u,.0,.02),h.rng(u,.50,.48));return h.mix(k,c,h.mix(h.rng(t,.50,.54),second[1],second[0]))
def swirl_up(h,c,second=tones('E8203A','C0102A')):                     # the same for what stands up
    s=h.xyz();a=h.math('ARCTAN2',s[1],s[0]);u=h.math('FRACT',h.add(h.mul(s[2],1.05),h.math('DIVIDE',a,2*math.pi)));t=lit_from(h);k=h.mul(h.rng(u,.0,.02),h.rng(u,.50,.48));return h.mix(k,c,h.mix(h.rng(t,.50,.54),second[1],second[0]))
def slats(h,c):g_=h.noise(1.6,4,.6,stretch=(.10,1.5,2.2),dist=.5);ln=h.rng(h.math('ABSOLUTE',h.math('SUBTRACT',g_,.5)),.030,.012);return h.mix(h.mul(ln,.85),c,tones('A03008')[0])
def flecks(h,c):a=h.noise(3.4,4,.65);return h.mix(h.mul(h.rng(a,.60,.62),.8),h.mix(h.mul(h.rng(a,.40,.38),.7),c,tones('5A2A12')[0]),tones('F0B878')[0])
LIB.update(blaster_blue=lambda:toon('blaster_blue',tones('04104A','0A3A9E','1E6CE0','6CB8FF')),ship_blue=lambda:toon('ship_blue',tones('06107A','1440C8','2A86F0','7CE0FF'),mark=plates),pipe_violet=lambda:toon('pipe_violet',tones('2A0A5A','6A2AB0','A46CE8','E4C8FF')),lab_pink=lambda:toon('lab_pink',tones('6A1450','C04494','F08CC8','FFD8F0')))
LIB.update(sun_gold=lambda:toon('sun_gold',tones('7A2A00','D87400','FFC000','FFEE70'),rough=.24,metal=.30),crate_orange=lambda:toon('crate_orange',tones('8A2404','E05A0A','FF9A1E','FFE05A'),rough=.52,coat=0.0,mark=slats),castle_brown=lambda:toon('castle_brown',tones('4A2010','8E5030','C88454','F0C090'),rough=.60,coat=0.0,mark=flecks))
LIB.update(candy=lambda:toon('candy',tones('9AA0B8','DADFEE','F6F8FF','FFFFFF'),mark=swirl),candy_up=lambda:toon('candy_up',tones('9AA0B8','DADFEE','F6F8FF','FFFFFF'),mark=swirl_up),tv_white=lambda:toon('tv_white',tones('70768A','BCC2D2','ECEFF8','FFFFFF')),tin=lambda:toon('tin',tones('20283C','66748E','B4C2D6','F4FAFF'),rough=.20,metal=.5))
LIB.update(toy_red=lambda:toon('toy_red',tones('6A0008','C80A14','FF3A30','FF9C84')),toy_green=lambda:toon('toy_green',tones('0A4A08','1E9414','5CDC28','C4FF8C')),toy_yellow=lambda:toon('toy_yellow',tones('8A5200','D8A000','FFE01E','FFFCA8')),ink_black=lambda:toon('ink_black',tones('040408','0A0C12','161A24','3A4254'),rough=.6,coat=0.0))
def cut_gem(name,t):                                                    # a stone: every face its own flat shade, one of them white
    h=M(name);k=lit_from(h,(-.70,-.55,.46));c=t[0]
    for e,q in((.22,t[1]),(.46,t[2]),(.66,t[3]),(.86,(1.0,1.0,1.0))):c=h.mix(h.rng(k,e-.004,e+.004),c,q)
    h.set(Base_Color=c,Roughness=.03,Coat_Weight=1.0,Coat_Roughness=.01,Emission_Color=c,Emission_Strength=.22);return h.m
LIB.update(gem_red=lambda:cut_gem('gem_red',tones('38000E','8A0030','E01058','FF80B0')),gem_blue=lambda:cut_gem('gem_blue',tones('02123A','0A3C96','1C86F0','90D8FF')),gem_green=lambda:cut_gem('gem_green',tones('02300C','0A7A2A','22CC58','A4FFC0')))
def bulb(name,t,power=.45):                                             # what is alight: a white middle, its colour, a dark rim
    h=M(name);f=h.n('ShaderNodeLayerWeight',i_Blend=.5).outputs['Facing'];c=h.mix(h.rng(f,.10,.13),tuple((1+3*x)/4 for x in t[2]),t[2]);c=h.mix(h.rng(f,.42,.45),c,t[1]);c=h.mix(h.rng(f,.80,.83),c,t[0]);h.set(Base_Color=c,Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.02,Emission_Color=c,Emission_Strength=h.mul(h.rng(f,.0,.9,1.0,.25),power));return h.m
LIB.update(lamp_yellow=lambda:bulb('lamp_yellow',tones('A04A00','FFB000','FFF040')),lamp_orange=lambda:bulb('lamp_orange',tones('8A1800','FF5A0A','FFB428')),screen_black=lambda:toon('screen_black',tones('020206','06060E','0C0E1C','5A6488'),glint=.93))
LIB.update(letter_red=lambda:toon('letter_red',tones('5A0006','90040A','B80A10','E0201C'),rough=.6,coat=0.0,glint=2.0))      # for letters that stand on gold: toy red went pink there
