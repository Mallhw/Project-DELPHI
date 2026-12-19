"""Oltremare (Di Nardo 2025): same ridge and level curves, after 192 -> 96 kHz. One npz per five-minute file. Run with python -I."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *; from ridge import *; from scipy.signal import resample_poly
if __name__=="__main__":
    os.makedirs(OUT+"olt",exist_ok=True)
    for f in sorted(glob.glob("/Users/matt/Worker/data/oltremare/wav/*/*.wav"),reverse=bool(os.environ.get("REV"))):
        q=OUT+"olt/"+os.path.basename(f)[:-4]+".npy"
        if os.path.exists(q): continue
        x,sr=sf.read(f,dtype="float32"); assert sr==192000; x=x if x.ndim==1 else x[:,0]; x=resample_poly(x,1,2).astype("f4"); sr=96000; R=[]
        for u in range(0,len(x)-2*sr,60*sr):
            y=x[u:] if len(x)-(u+60*sr)<2*sr else x[u:u+60*sr]; n=len(y)//480; h,c=ridge(y,sr); a,b=levels(y,sr); R.append(np.stack([h[:n],c[:n]*100,a[:n]*100,b[:n]*100]).round().clip(-32000,32000).astype("i2"))
        np.save(q,np.concatenate(R,1)); print(os.path.basename(f),flush=True)
