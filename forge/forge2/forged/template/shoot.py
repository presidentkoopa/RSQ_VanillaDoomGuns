import subprocess,sys,os,cv2,numpy as np
shot,res,spp,glow,out=sys.argv[1:6];ex=sys.argv[6:]
def go(f,*a):
    p=subprocess.run(['python3',os.path.dirname(os.path.abspath(__file__))+'/render.py','shot='+shot,'glow='+glow,'out='+f,*a,*ex],capture_output=True,text=True);l=[x for x in (p.stdout+p.stderr).splitlines() if x.startswith('render') or 'Error' in x];print(l)
go('_b.png','res='+res,'spp='+spp);a=cv2.imread('_b.png').astype(np.float32)/255
if float(glow)>0:
    go('_e.png','res=%d'%(int(res)//2),'spp=12','emit=1');e=cv2.imread('_e.png').astype(np.float32)/255;e=cv2.resize(np.clip(e-.18,0,1),a.shape[1::-1]);r=int(res)/1000
    g=sum(w*cv2.GaussianBlur(e,(0,0),s*r) for s,w in((5,.45),(18,.55),(60,.8)));a=1-(1-np.clip(a,0,1))*(1-np.clip(g*.85,0,1))
h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];v=1-.42*np.clip(((x/w-.5)**2+(y/h-.5)**2)*2,0,1)[...,None];cv2.imwrite(out,(np.clip(a*v,0,1)*255).astype(np.uint8))
