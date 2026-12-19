"""Interior bursts only; gap spikes by clip; 2 ms spike; influence at -60 ms"""
import sys; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path.insert(0,D); import numpy as np,pandas as pd; from nulls import *; from prep import build
B=pd.read_csv(D+"/out/bursts.csv"); C=build(D,"ridge"); r=np.random.default_rng(0)
f=lambda nm,Q,nn="whistle_perm":print(nm,{a:(v if isinstance(v,str) else round(float(v),3)) for a,v in test(Q,nn,1000).items()})
def q(C,ok):
    o=[]
    for c in C:
        t=c["t"][ok(c)]-.06
        if len(t): o.append(dict(c,t=t))
    return o
I=q(C,lambda c:(c["t"]-.06>c["w"][0,1])&(c["t"]-.06<c["w"][-1,0])); f("interior bursts only (-60 ms)",I)
Q=q(C,lambda c:c["t"]>.11); z=[(c["cid"],ins(c["t"],c["w"]).sum(),wperm(c,400,r,C).mean()) for c in Q if len(c["w"])>2]; z=pd.DataFrame(z,columns=["c","o","e"]); z["d"]=z.o-z.e; z=z.sort_values("d")
for k in (5,20,40): print("drop",k,"each side",round(z.o.iloc[k:-k].sum()/z.e.iloc[k:-k].sum(),3),"drop most negative only",round(z.o.iloc[k:].sum()/z.e.iloc[k:].sum(),3))
g=z.groupby(z.c//1000)[["o","e"]].sum(); l=(g.o.sum()-g.o)/(g.e.sum()-g.e); print("leave one file out",l.min().round(3),l.max().round(3)); b=g.values[r.integers(0,len(g),(4000,len(g)))].sum(1); print("file bootstrap",np.quantile(b[:,0]/b[:,1],[.025,.975]).round(3))
s=B[B.gap.between(2,2.15)]; print("2.0-2.15 ms bursts",len(s),s.groupby("yh").cid.agg(["size","nunique"]).to_dict(),"jit",s.jit.median()); s=B[B.gap.between(9.9,10.1)]; print("9.9-10.1 ms left",len(s))
