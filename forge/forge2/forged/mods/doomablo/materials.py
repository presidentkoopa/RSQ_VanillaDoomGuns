# doomablo's own surfaces. The gun is always the same tired iron; what it IS shows as a colour coming up through it: white, green, blue, violet, gold, cyan, fire (rarities_helper.zs).
# This runs inside kit/studio.py after shelf.py, so M, LIB, worn, grime and the rest are there.
def rarity(name,tint,hot,power):                                       # seven of them: dark iron, the colour in its scratches and along its edges, more of it the rarer it is
    h=M(name);a,b=h.noise(.9,6,.62),h.noise(8,5,.7);c=h.mix(h.rng(a,.3,.7),(.030,.031,.034),(.105,.106,.112));c=h.mix(h.mul(h.rng(b,.55,.72),.5),c,(.012,.011,.011))
    s=h.rng(h.noise(2.0,5,.72,stretch=(.10,2.0,2.4)),.625,.665);f=h.rng(a,.46,.64);t=h.mul(h.add(h.mul(f,.62),h.mul(s,.9)),1.0);c=h.mix(h.rng(t,0,1,0,.85),c,tint);w=worn(h);c=h.mix(w,c,tuple(.30+.65*x for x in hot));g=grime(h);c=h.mix(h.mul(g,.92),c,(.006,.005,.005))
    e=h.mul(h.mul(s,h.inv(g)),power);h.set(Base_Color=c,Metallic=.92,Roughness=h.mix_(w,h.rng(b,.3,.7,.28,.50),.18),Emission_Color=hot,Emission_Strength=e,Normal=h.bump(h.math('SUBTRACT',h.mul(b,.3),s),.35,.012));return h.m
LIB.update(common_iron=lambda:rarity('common_iron',(.20,.20,.20),(.75,.75,.74),.0),uncommon_green=lambda:rarity('uncommon_green',(.012,.150,.020),(.040,.80,.070),.30),rare_sapphire=lambda:rarity('rare_sapphire',(.012,.035,.260),(.040,.14,1.0),.45),epic_violet=lambda:rarity('epic_violet',(.140,.012,.230),(.55,.050,1.0),.50),
           legendary_gold=lambda:rarity('legendary_gold',(.420,.200,.012),(1.0,.52,.050),.35),mythic_cyan=lambda:rarity('mythic_cyan',(.010,.210,.260),(.040,.85,1.0),.50),unique_fire=lambda:rarity('unique_fire',(.330,.022,.006),(1.0,.080,.012),.70))
def brew(name,deep,hot,power):                                         # what is in the flasks and stones: dark in the middle, hot where it is thin
    h=M(name);n=h.n('ShaderNodeLayerWeight');n.inputs[0].default_value=.42;r=h.rng(n.outputs[1],.05,.80);a=h.noise(.9,3,.5,dist=.9);k=h.add(h.mul(r,.62),h.mul(h.rng(a,.38,.64),.38));c=h.mix(k,tuple(x*.30 for x in deep),hot);h.set(Base_Color=tuple(x*.4 for x in deep),Roughness=.07,Coat_Weight=1.0,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=h.mul(h.rng(k,0,1,.25,1.0),power));return h.m
LIB.update(flask_brew=lambda:brew('flask_brew',(.26,.004,.30),(.80,.022,.86),.50),refill_crystal=lambda:brew('refill_crystal',(.006,.11,.17),(.030,.62,.82),.50),relic_glass=lambda:brew('relic_glass',(.24,.003,.004),(.90,.016,.014),.46),sigil_fire=lambda:brew('sigil_fire',(.50,.010,.004),(1.0,.060,.018),.62),kit_green=lambda:brew('kit_green',(.005,.18,.020),(.030,.80,.070),.40),time_blue=lambda:brew('time_blue',(.004,.022,.36),(.030,.32,1.0),.50),loot_beam=lambda:brew('loot_beam',(.55,.20,.006),(1.0,.50,.035),.60))
@material
def revolver_blue(h):                                                   # COLPA0: a revolver blued so deep it has gone violet
    a,b=h.noise(1.0,6,.6),h.noise(11,3,.6,stretch=(.2,1.5,1.5));c=h.mix(h.rng(a,.3,.7),(.045,.038,.105),(.135,.120,.245));w=worn(h);c=h.mix(w,c,(.60,.58,.70));g=grime(h);c=h.mix(h.mul(g,.9),c,(.008,.006,.014));h.set(Base_Color=c,Metallic=1.0,Roughness=h.mix_(w,h.rng(a,.3,.7,.18,.32),.14),Normal=h.bump(b,.10,.005))
@material
def beta_silver(h):                                                     # WBF2A0: the old big gun: bright silver plate with black in every joint
    a,b=h.noise(1.1,6,.62),h.noise(13,3,.6,stretch=(.15,1.5,1.5));c=h.mix(h.rng(a,.3,.7),(.44,.45,.47),(.72,.73,.75));w=worn(h);c=h.mix(w,c,(.95,.95,.97));g=grime(h);c=h.mix(h.mul(g,.98),c,(.012,.012,.014));h.set(Base_Color=c,Metallic=1.0,Roughness=h.rng(b,.3,.7,.17,.32),Normal=h.bump(b,.12,.006))
@material
def plasma_ribs(h):                                                     # PKPLA0: tan ribs that have been hot: scorched in the grooves
    a,b=h.noise(.9,6,.62),h.noise(7,6,.7);c=h.mix(h.rng(a,.3,.7),(.235,.150,.100),(.420,.290,.200));c=h.mix(h.mul(h.rng(b,.52,.72),.5),c,(.090,.050,.032));w=h.mul(worn(h),.7);c=h.mix(w,c,(.66,.55,.46));g=grime(h);c=h.mix(h.mul(g,.95),c,(.018,.010,.007));h.set(Base_Color=c,Metallic=.35,Roughness=h.rng(b,.3,.7,.42,.62),Normal=h.bump(b,.25,.012))
@material
def field_olive(h):                                                     # GLMMA0, SENTA1: green paint, handled down to grey
    a,b=h.noise(.9,6,.62),h.noise(6,6,.72);w=h.rng(h.add(h.mul(worn(h),.8),h.mul(b,.5)),.54,.62);c=h.mix(h.rng(a,.3,.7),(.035,.075,.018),(.090,.150,.040));c=h.mix(w,c,(.24,.24,.23));g=grime(h);c=h.mix(h.mul(g,.9),c,(.008,.010,.005));h.set(Base_Color=c,Metallic=h.mul(w,.9),Roughness=h.mix_(w,.55,.32),Normal=h.bump(h.math('SUBTRACT',h.mul(b,.2),h.mul(w,.6)),.35,.012))
@material
def sentry_tin(h):                                                      # SENBA0, HRADA0's edges: pale grey box paint, chipped, finger-marked
    a,b=h.noise(.9,6,.62),h.noise(6,6,.72);w=h.rng(h.add(h.mul(worn(h),.8),h.mul(b,.5)),.55,.62);c=h.mix(h.rng(a,.3,.7),(.200,.205,.200),(.330,.335,.325));c=h.mix(w,c,(.085,.080,.075));g=grime(h);c=h.mix(h.mul(g,.9),c,(.020,.019,.016));h.set(Base_Color=c,Metallic=.25,Roughness=h.rng(b,.3,.7,.42,.62),Normal=h.bump(h.math('SUBTRACT',h.mul(b,.2),h.mul(w,.6)),.35,.012))
@material
def pack_hide(h):                                                       # BPK3A0: thick saddle leather that has carried other people's things
    a,b=h.noise(.8,6,.65),h.noise(9,6,.75);c=h.mix(h.rng(a,.3,.7),(.115,.036,.012),(.300,.115,.042));c=h.mix(h.mul(h.rng(b,.52,.70),.6),c,(.045,.015,.006));w=h.mul(worn(h),.75);c=h.mix(w,c,(.52,.27,.13));g=grime(h);c=h.mix(h.mul(g,.95),c,(.012,.005,.002));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(b,.3,.7,.48,.72),Normal=h.bump(b,.45,.020))
@material
def crate_plank(h):                                                     # 40BXA0: the box the shells come in: dry brown board
    ln=h.noise(3.4,7,.68,stretch=(.10,1.4,1.4),dist=.5);a=h.noise(.8,5,.6);c=h.mix(h.rng(ln,.3,.7),(.060,.028,.012),(.250,.140,.072));c=h.mix(h.mul(h.rng(a,.5,.7),.4),c,(.090,.055,.034));w=h.mul(worn(h),.6);c=h.mix(w,c,(.40,.27,.16));g=grime(h);c=h.mix(h.mul(g,.95),c,(.010,.005,.003));h.set(Base_Color=c,Metallic=0.0,Roughness=.76,Normal=h.bump(ln,.50,.022))
@material
def shell_forty(h):                                                     # 40MMA0: brass, drawn, a heat tide round it
    a,b=h.noise(1.0,5,.6),h.noise(12,3,.6,stretch=(.2,1.5,1.5));c=h.mix(h.rng(a,.3,.7),(.42,.235,.052),(.72,.46,.130));c=h.mix(h.mul(h.rng(a,.55,.75),.4),c,(.26,.10,.045));w=worn(h);c=h.mix(w,c,(1.0,.80,.40));g=grime(h);c=h.mix(h.mul(g,.9),c,(.022,.010,.003));h.set(Base_Color=c,Metallic=1.0,Roughness=h.rng(b,.3,.7,.20,.38),Normal=h.bump(b,.10,.005))
@material
def tome_hide(h):                                                       # FSTMA0: black book leather, cracked, oiled by hands
    b=h.noise(7,7,.78);a=h.noise(.9,5,.6);c=h.mix(h.rng(b,.3,.7),(.006,.006,.008),(.036,.034,.040));w=h.mul(worn(h),.6);c=h.mix(w,c,(.13,.10,.08));g=grime(h);c=h.mix(h.mul(g,.8),c,(.003,.003,.003));h.set(Base_Color=c,Metallic=0.0,Roughness=h.rng(a,.3,.7,.36,.58),Normal=h.bump(b,.60,.024))
@material
def scroll_slate(h):                                                    # HRADA0: a scroll of something grey that is not paper
    a,b=h.noise(.8,6,.65),h.noise(22,3,.7,stretch=(.3,1,2.2));c=h.mix(h.rng(a,.3,.7),(.150,.155,.140),(.330,.335,.300));c=h.mix(h.mul(h.rng(b,.5,.72),.35),c,(.090,.088,.075));g=grime(h);c=h.mix(h.mul(g,.8),c,(.028,.026,.020));h.set(Base_Color=c,Metallic=0.0,Roughness=.88,Normal=h.bump(b,.30,.010))
