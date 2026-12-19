"""Is the detected onset the true onset? Broadband level before it; re-test with clean onsets only."""
import sys,glob; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path.insert(0,D); import numpy as np,pandas as pd; from nulls import *; from prep import build
o=[]
for f in sorted(glob.glob(D+"/out/slices/*.npz")):
    z=np.load(f); L=z["LV"].reshape(-1,3,140); ba=np.percentile(L[:,1,:],15,axis=1); lo=np.percentile(L[:,0,:],15,axis=1); o.append(pd.DataFrame(dict(cid=z["cid"],kind=z["kind"],t=z["t"],hp=np.median(L[:,1,80:92],1)-ba,at=np.median(L[:,1,102:110],1)-ba,lp=np.median(L[:,0,80:92],1)-lo)))
o=pd.concat(o); b=o[o.kind=="burst"]; print(o.groupby("kind")[["hp","at","lp"]].quantile([.25,.5,.75]).unstack().round(1)); print("bursts whose sound is already >3 dB up (24-44 kHz) 40-100 ms before onset:",(b.hp>3).mean().round(3),"chance times",(o[o.kind=="chance"].hp>3).mean().round(3))
C=build(D,"ridge"); 
for nm,k in (("clean onset (<=3 dB before)",b[b.hp<=3]),("not clean (>3 dB)",b[b.hp>3]),("very clean (<=1.5 dB)",b[b.hp<=1.5])):
    K={(c,round(t,4)) for c,t in zip(k.cid,k.t)}
    for lag in (-.06,0):
        Q=[]
        for c in C:
            t=np.array([t for t in c["t"] if (c["cid"],round(t,4)) in K])+lag
            if len(t): Q.append(dict(c,t=t))
        for nn in ("whistle_perm","swap"):
            if nn=="swap": donors(Q)
            print(nm,lag,{a:(v if isinstance(v,str) else round(float(v),3)) for a,v in test(Q,nn,1000).items()})
