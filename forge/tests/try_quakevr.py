"""Quake VR's solver against ours on the UAC rifle's three hands. An experiment, not a test: docs/TURNED_TO_11.md 2b has what it showed.
    QVRHANDS=<UZDXREMA>/libraries/quakevr_hands/bin/libqvrhands.so $F2PY tests/try_quakevr.py"""
import sys,os,time
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,ROOT); os.chdir(ROOT)
import numpy as np, importlib.util
from forge2 import gun,hand as H,smooth,grid,make,hold,grips,contract,gamehand,qvr
hand=H.Hand(H.SKELETON); gh=gamehand.GameHand(hand); Q=qvr.QvrHand(gh)
print('accepted',Q.ok,'channel (hand cm)',[np.round(x,2) for x in Q.channel],'shift',Q.shift.round(2))
def run(nm,G0,gr,tris):
    left=gr.hand=='L'; G,q=(make.MirrorGrid(G0),make.mirror_grip(gr)) if left else (G0,gr); sh=hold.Shape(G0,left)
    tr=tris*((1,-1,1) if left else (1,1,1)); tr=tr[:,::-1] if left else tr
    tr=tr[np.linalg.norm(tr.mean(1)-np.array(q.at),axis=1)<16]
    for how in ('ours','quake'):
        t=time.time()
        try:
            if how=='quake': w,took=Q.places(G,q,tr,starts=(-1.5,0,1.5)); print('     quake: %d turns in %.0f ms, met %s'%(len(w),took*1000,[(x[0],round(x[1],1),round(x[2],1),x[3]) for x in w if x[3]>=4]))
            L=[]; seat,cl=hand.seat_on(G,q,L.append,places=sorted({(x[0],round(x[1]+b,2),round(x[2],1)) for x in w if x[3]>=3 for b in (0,.75,1.5,2.25,3.0,3.75)}) if how=='quake' else None)
        except ValueError as e: print('==',nm,how,'nowhere:',e,'%.2f s'%(time.time()-t)); continue
        dt=time.time()-t; rep,num=grips.judge(hand,G,q,seat,cl,sh.dist)
        print('==',nm,how,'%.2f s'%dt,'PASS' if all(a for a,_ in rep) else 'FAIL','score %.1f'%num['score'],'back/up',np.round(seat[0].T@(np.array(q.at)-seat[1]),1),L[-1:],'; '.join(w_[:80] for a,w_ in rep if not a))
s=gun.load_design('examples/uac_rifle.py'); g=s.guns[0]; shop=smooth.Shop(); g.build(shop); sol=shop.solids()
for k,gr in g.grips.items():
    c=np.array(gr.at,float); own=[(p,v,t) for p,v,t in sol if ((p=='mag') if k=='mag' else p!='shell') and np.all(v.min(0)<c+14) and np.all(v.max(0)>c-14)]
    run('rifle '+k,grid.from_md3('x',[('p%d'%i,v,t,None) for i,(p,v,t) in enumerate(own)]),gr,np.concatenate([v[t] for _,v,t in own]))
