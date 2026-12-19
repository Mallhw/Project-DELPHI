"""Whistle presence at onset+lag, relative to chance, for real and planted bursts. Null = whistle_perm / swap / rotation applied to shifted times."""
import sys,glob,pickle; sys.dont_write_bytecode=True; D_=sys.argv[1]; sys.path.insert(0,D_)
import numpy as np,pandas as pd; from nulls import *; from prep import build; from whdef import whis
LG=np.array([-1.5,-1.2,-.9,-.7,-.5,-.4,-.3,-.25,-.2,-.15,-.1,-.06,-.03,0,.03,.06,.1,.15,.2,.3,.4,.5,.7,.9,1.2,1.5])
def shift(C,l):
    o=[]
    for c in C:
        t=c["t"]+l; t=t[(t>=A0)&(t<c["L"]-A1)]
        if len(t): o.append(dict(c,t=t))
    return o
B=pd.read_csv(D_+"/out/bursts.csv"); real=build(D_,"ridge"); both=build(D_,"both"); real7=build(D_,"ridge",7.); real12=build(D_,"ridge",12.)
pa=[];pb=[]
for p in sorted(glob.glob(D_+"/out/plant/*.npz")):
    Z=dict(np.load(p))
    for k in Z:
        if not k.endswith("_a"): continue
        c=k[:-2]; pl=Z[c+"_p"]; d=Z[c+"_d"]
        if len(pl)==0 or len(d)==0: continue
        t=np.sort(pl[(np.abs(d[:,0]/1000-pl[:,:1])<.06).any(1),0]); L=float(Z[c+"_l"][0])
        for S,X in ((pa,"_a"),(pb,"_b")):
            w=merge(whis(Z[c+X]))
            if len(t) and len(w): S.append(dict(cid=int(c),t=t,w=w,L=L,s=0))
R=[]
def go(nm,C,nn,ls,nb=1000):
    for l in ls:
        Q=shift(C,l)
        if nn=="swap": donors(Q)
        R.append(dict(set=nm,lag=l,**test(Q,nn,nb)))
for nn in ("rotation","gap_perm","whistle_perm","swap"):
    go("real",real,nn,[-.06,0]); 
    for h in (0,1): go(("discovery","held-out")[h],[c for c in real if (c["cid"]//1000)%2==h],nn,[-.06])
for nn in ("rotation","whistle_perm"): go("planted, ridge re-measured",pb,nn,[-.06,0]); go("planted, original ridge",pa,nn,[-.06,0])
for nm,C in (("ridge in CNN window",both),("thr 7",real7),("thr 12",real12)): go(nm,C,"whistle_perm",[-.06]); go(nm,C,"swap",[-.06])
def sub(nm,b):
    k={(c,round(t/1000,4)) for c,t in zip(b.cid,b.t0)}; C=[]
    for c in real:
        t=np.array([t for t in c["t"] if (c["cid"],round(t,4)) in k])
        if len(t): C.append(dict(c,t=t))
    go(nm,C,"whistle_perm",[-.06]); go(nm,C,"swap",[-.06])
for y,g in B.groupby("year"): sub(f"year {y}",g)
for q,(a,b) in enumerate(((0,11),(11,14.5),(14.5,999))): sub(f"burst level tercile {q+1}",B[(B.h>a)&(B.h<=b)])
sub("gap 3-8, no 9.3-10.9, no <2.3",B[B.gap.between(3,8)]); sub("first burst per clip",B.groupby("cid").head(1))
T=pd.DataFrame(R); T.to_csv(D_+"/out/lag_tests.csv",index=False); print(T.round(3).to_string()); n=len(R); R.clear()
go("real",real,"whistle_perm",LG,300); go("planted",pb,"whistle_perm",LG,300); L=pd.DataFrame(R); L.to_csv(D_+"/out/lag_curve.csv",index=False); print(L.pivot(index="lag",columns="set",values=["ratio","lo","hi"]).round(2).to_string())
