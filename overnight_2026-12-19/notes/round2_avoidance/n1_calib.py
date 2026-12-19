"""Calibrate nulls on synthetic no-interaction worlds. usage n1_calib.py D nrep"""
import sys; sys.dont_write_bytecode=True; D_=sys.argv[1]; sys.path.insert(0,D_)
import numpy as np,pandas as pd,os; from nulls import *; from whdef import whis
from prep import build
C0=build(D_,"ridge"); print("clips",len(C0),"bursts",sum(len(c["t"]) for c in C0)); L=np.array([c["L"] for c in C0])
cnn=pd.read_csv(D_+"/out/cnnwh.csv").sort_values(["cid","t0"]); g=(cnn.t0-cnn.groupby("cid").t1.shift()).dropna(); print("within-clip CNN gaps max/quantiles",g.max(),g.quantile([.5,.9,.99]).round(2).tolist(),"coverage CNN",((cnn.t1-cnn.t0).sum()/L.sum()).round(3),"ridge",round(sum((c["w"][:,1]-c["w"][:,0]).sum() for c in C0)/L.sum(),3))
r=np.random.default_rng(11); rel=np.concatenate([np.minimum(c["t"],c["L"]-c["t"]) for c in C0]); BG=[np.diff(c["t"]) for c in C0 if len(c["t"])>1]; BG=np.concatenate(BG)
def clump(n,S):
    "n starts in a clip of usable length S, with spacing as clumpy as real ones, random place"
    for _ in range(50):
        g=r.choice(BG,n-1) if n>1 else np.zeros(0); q=np.r_[0,np.cumsum(g)]
        if q[-1]<S: return A0+(q+r.uniform(0,S))%S
    return A0+r.uniform(0,S,n)
def world(k):
    if k=="clumped": return [dict(c,t=np.sort(clump(len(c["t"]),c["L"]-A0-A1))) for c in C0]
    if k=="edge":   # density depends only on distance to the nearer clip edge, exaggerated: twice the real tilt towards the middle
        o=[]
        for c in C0:
            u=r.uniform(A0,c["L"]-A1,400); d=np.minimum(u,c["L"]-u); p=.3+np.minimum(d,2)/2; o.append(dict(c,t=np.sort(r.choice(u,len(c["t"]),False,p/p.sum()))))
        return o
    # stream: continuous time, shared slow activity, then clips cut from whistle to whistle like the real ones
    o=[]; G=4.; act=np.exp(r.normal(0,1.2,1500)); T=len(act)*20.; rw=lambda f,m: np.sort(np.concatenate([i*20+r.uniform(0,20,r.poisson(m*a)) for i,a in enumerate(f)]))
    wt=rw(act,2.2); wd=r.lognormal(np.log(.5),.5,len(wt)); bt=rw(act if k=="stream_shared" else np.exp(r.normal(0,1.2,1500)),2.); w=merge(np.c_[wt,wt+wd]); cut=np.flatnonzero(w[1:,0]-w[:-1,1]>G); a=np.r_[0,cut+1]; b=np.r_[cut,len(w)-1]
    for i,j in zip(a,b):
        s=np.floor(w[i,0]/.4)*.4; e=np.ceil(w[j,1]/.4)*.4
        if e-s<5: continue
        t=bt[(bt>s+A0)&(bt<e-A1)]-s
        if len(t): o.append(dict(t=t,w=w[i:j+1]-s,L=e-s,s=0))
    return o
R=[]
for k in ("clumped","edge","stream_indep","stream_shared"):
    for i in range(int(sys.argv[2])):
        W=world(k); donors(W)
        for nn in NULL: R.append(dict(world=k,**test(W,nn,200,i,300)))
R=pd.DataFrame(R); R["cover"]=(R.lo<=1)&(R.hi>=1); R["fp"]=R.p<.05; R.to_csv(D_+"/out/calib.csv",index=False); print(R.groupby(["world","null"]).agg(reps=("ratio","size"),n=("n","mean"),ratio=("ratio","mean"),sd=("ratio","std"),fp=("fp","mean"),cover=("cover","mean")).round(3).to_string())
