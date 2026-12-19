import numpy as np,pandas as pd,os
from nulls import merge
from whdef import whis
def build(D,kind="ridge",thr=9.,B=None):
    "kind: cnn (0.4 s grid) | ridge | both (ridge pieces touching a CNN whistle window)"
    B=pd.read_csv(D+"/out/bursts.csv") if B is None else B; W=pd.read_csv(D+"/out/cnnwh.csv"); W={k:g[["t0","t1"]].values for k,g in W.groupby("cid")}; Z={}; o=[]
    for cid,g in B.groupby("cid"):
        i=cid//1000
        if kind!="cnn":
            if i not in Z: Z={i:dict(np.load(D+f"/out/real/{i:03d}.npz"))}
            w=whis(Z[i][str(cid)],thr)
            if kind=="both" and len(w): w=w[[((W[cid][:,0]<b)&(W[cid][:,1]>a)).any() for a,b in w]]
        else: w=W[cid]
        w=merge(w); L=g["dur"].iloc[0]
        if len(w): o.append(dict(cid=cid,t=np.sort(g.t0.values/1000),w=w,L=L,s=g.yh.iloc[0]))
    return o
