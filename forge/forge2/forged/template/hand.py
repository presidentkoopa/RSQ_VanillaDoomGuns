import sys,pickle;import os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.environ.get('F2',os.path.join(HERE,'..','..','..','forge2')))      # Forge2: F2, or a checkout beside this repo
import numpy as np
from forge2 import hand as H,gamehand,bake
from PIL import Image
gh=gamehand.GameHand(H.Hand(H.SKELETON));(R,t),cl=pickle.load(open(os.path.join(HERE,'..','..','vr','seats.pkl'),'rb'))[sys.argv[1]]
o={}
for n,v,nn,uv,tr in gh.pose(cl,24.0):
    w=gh.weld if n=='hand' else gh.cweld;_,fi=np.unique(w,return_index=True);o[n+'_v']=(v@R.T+t)[fi];o[n+'_f']=w[tr];o[n+'_uv']=uv[tr].reshape(-1,2)
np.savez('hand.npz',**o);a=bake.srgb(bake.skin_detail(gh,1024));Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save('skin.png')
l=bake._brass(bake.srgb(bake.leather(gh,512)*1.2));Image.fromarray((np.clip(l,0,1)*255).astype(np.uint8)).save('leather.png');print({k:v.shape for k,v in o.items()},o['hand_v'].min(0),o['hand_v'].max(0),gamehand.STUD_UV)
