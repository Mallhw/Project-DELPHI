"""Real ratios under each whistle definition, null and half; then exclusions and influence"""
import sys; sys.dont_write_bytecode=True; D_=sys.argv[1]; sys.path.insert(0,D_)
import numpy as np,pandas as pd; from nulls import *; from prep import build
B=pd.read_csv(D_+"/out/bursts.csv"); R=[]
def run(tag,wh,nn,B=B,thr=9.,nb=2000,f=lambda c:True,D=None):
    D=[c for c in (D or build(D_,wh,thr,B)) if f(c)]; donors(D)
    for n in nn: R.append(dict(tag=tag,wh=wh,**test(D,n,nb))); print(pd.DataFrame(R[-1:]).round(3).to_string(header=len(R)==1),flush=True)
ALL=list(NULL); GOOD=["whistle_perm","swap"]
for wh in ("cnn","ridge","both"):
    run("all",wh,ALL); run("discovery",wh,ALL,B[(B.cid//1000)%2==0]); run("held-out",wh,ALL,B[(B.cid//1000)%2==1])
for th in (7.,12.): run(f"ridge thr {th}","ridge",GOOD,thr=th)
for wh in ("ridge",):
    for y,g in B.groupby("year"): run(f"year {y}",wh,GOOD,g)
    run("no gap 9.3-10.9",wh,GOOD,B[~B.gap.between(9.3,10.9)]); run("no gap <2.3",wh,GOOD,B[B.gap>2.3]); run("gap 3-8 only",wh,GOOD,B[B.gap.between(3,8)]); run("no machine jit<.01",wh,GOOD,B[B.jit>.01])
    run("one burst per clip (first)",wh,GOOD,B.groupby("cid").head(1)); run("clips <=20 s",wh,GOOD,B[B["dur"]<=20]); run("clips >20 s",wh,GOOD,B[B["dur"]>20])
    dup=B.assign(k=B.year.astype(str)+"_"+B.start.round(1).astype(str)); keep=dup.groupby("k").cid.transform("first")==dup.cid; run("no two-hydrophone copies",wh,GOOD,B[keep|(B.year<2022)])
    for q,(a,b) in enumerate(((0,11),(11,14.5),(14.5,999))): run(f"burst level tercile {q+1}",wh,GOOD,B[(B.h>a)&(B.h<=b)])
pd.DataFrame(R).to_csv(D_+"/out/real_tests.csv",index=False)
# influence: clip contributions with whistle_perm expectation
D=build(D_,"ridge"); r=np.random.default_rng(0); c=[(d["cid"],ins(d["t"],d["w"]).sum(),v.mean()) for d in D if (v:=wperm(d,500,r,D)) is not None]; c=pd.DataFrame(c,columns=["cid","o","e"]); c["d"]=c.o-c.e; c=c.sort_values("d")
for k in (0,5,10,20,40): print("drop",k,"most negative clips and",k,"most positive",round(c.o.iloc[k:len(c)-k].sum()/c.e.iloc[k:len(c)-k].sum(),3),"| drop only negative",round(c.o.iloc[k:].sum()/c.e.iloc[k:].sum(),3))
c["f"]=c.cid//1000; s=c.groupby("f")[["o","e"]].sum(); lo=(c.o.sum()-s.o)/(c.e.sum()-s.e); print("leave-one-file-out range",lo.min().round(3),lo.max().round(3),"files",len(lo))
