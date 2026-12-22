import numpy as np,sys,cv2
def save(a,f,exp=1.0):
    a=np.clip(a*exp,0,None);l=a.max(-1,keepdims=True);a=np.where(l>.8,a*(.8+.2*(1-np.exp(-(l-.8)/.2*.6)))/np.maximum(l,1e-6),a);s=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-8)**(1/2.4)-.055);cv2.imwrite(f,(np.clip(s,0,1)[...,::-1]*255+.5).astype(np.uint8))
if __name__=='__main__':save(np.load(sys.argv[1]+'.npy').astype(np.float32),sys.argv[1]+'.png',float(sys.argv[2]))
