"""What ratio would random bursts give through the whole ridge pipeline? Also detection in/out and lag profile for planted bursts."""
import sys,glob; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path.insert(0,D)
import numpy as np; from nulls import *; from whdef import whis
for kind in ("before planting","after planting"):
  for thr in (9.,7.,12.):
    C=[];n=f=0;io=[]
    for p in sorted(glob.glob(D+"/out/plant/*.npz")):
        Z=dict(np.load(p))
        for k in Z:
            if not k.endswith("_a"): continue
            c=k[:-2]; L=float(Z[c+"_l"][0]); wa=merge(whis(Z[c+"_a"],thr)); wb=merge(whis(Z[c+"_b"],thr)); pl=Z[c+"_p"]; d=Z[c+"_d"]
            if len(pl)==0 or len(d)==0: hit=np.zeros(len(pl),bool)
            else: hit=(np.abs(d[:,0]/1000-pl[:,:1])<.06).any(1)
            if len(wa): io+=list(zip(ins(pl[:,0],wa),hit))
            t=np.sort(pl[hit,0]); w=wa if kind[0]=="b" else wb
            if len(t) and len(w): C.append(dict(t=t,w=w,L=L,s=0))
    io=np.array(io); print(kind,"thr",thr,"planted",len(io),"found in whistle",io[io[:,0]==1,1].mean().round(3),(io[:,0]==1).sum(),"outside",io[io[:,0]==0,1].mean().round(3),(io[:,0]==0).sum())
    for nn in ("rotation","whistle_perm"): print("   ",{a:(round(float(b),3) if not isinstance(b,str) else b) for a,b in test(C,nn,500).items()})
