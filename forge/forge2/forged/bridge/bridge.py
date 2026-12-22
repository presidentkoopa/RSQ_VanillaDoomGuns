# Writes the bridge request files for one weapon: 4 bakes (calm, wake, and what glows in each) and its beauty shots.
#   python3 bridge.py <job> <prefix> shot1,shot2,...   -> /mnt/user-data/outputs/bridge/<job>/req/<prefix>NNN_*.req
import sys,os
job,pre,shots=sys.argv[1],sys.argv[2],sys.argv[3].split(',');extra=sys.argv[4:]
D='/mnt/user-data/outputs/bridge/%s/req/'%job;os.makedirs(D,exist_ok=True);n=[10]
def req(tag,*a):
    f='%s%03d_%s.req'%(pre,n[0],tag);n[0]+=1
    open(D+f,'w',newline='').write('\r\n'.join(['blender','forge_run.py',job,*a,*extra])+'\r\n');return f
out=[req('calm','shot=bake','glow=0','hand=0','spp=64','size=4096','out=calm'),req('wake','shot=bake','glow=1','hand=0','spp=64','size=4096','out=wake'),
     req('emit0','shot=bake','glow=0','hand=0','spp=1','size=4096','kind=EMIT','out=emit0'),req('emit1','shot=bake','glow=1','hand=0','spp=1','size=4096','kind=EMIT','out=emit1')]
for s in shots:
    for g in('1','0'):
        t=s+('' if g=='1' else '0');out+=[req(t,'shot='+s,'glow='+g,'res=2000','spp=320','out=%s_b.png'%t),req(t+'e','shot='+s,'glow='+g,'res=1000','spp=32','emit=1','out=%s_e.png'%t)]
print(' '.join(out))
