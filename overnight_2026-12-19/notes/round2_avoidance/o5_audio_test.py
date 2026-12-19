"""Oltremare: detector events against human whistle labels and against ridge whistles. usage o5 D"""
import sys,glob,os; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path.insert(0,D); sys.argv=[sys.argv[0],D]
import numpy as np,pandas as pd; from o2_test import test,inside,A,C as COL; from whdef import whis; from nulls import merge
E=[];WR={};PL=[];FS=[]
for f in sorted(glob.glob(D+"/out/olt/*.npz")):
    z=np.load(f); b=os.path.basename(f)[:-4]; FS.append(b); e=z["ev"]; E+=[(b,)+tuple(q) for q in e]; R=z["ridge"]; w=whis(R); 
    sd=[np.std(R[0][int(a/.005):int(c/.005)]) for a,c in w]; WR[b]=merge([x for x,s in zip(w,sd) if s>80 and x[1]-x[0]>=.15]); p=z["pl"]; PL+=[(b,)+tuple(q) for q in p]
E=pd.DataFrame(E,columns="file t0 t1 gap h m".split()).sort_values(["file","t0"]); E=E[~(E.groupby("file").t0.diff()<250)]; E["t"]=E.t0/1000; E["jit0"]=0
P=pd.DataFrame(PL,columns="file ins lv t j f base".split()); print("files",len(FS),"events",len(E),"bursts",(E.gap<15).sum(),"whistle labels",A[A.file.isin(FS)].k.isin(["W","MW"]).sum())
g=E.gap[E.gap<15]; h,e=np.histogram(g,np.arange(2,15,.1)); i=np.argsort(-h)[:8]; print("commonest gaps",[(round(e[j],1),int(h[j])) for j in i]); print("top files by bursts",E[E.gap<15].file.value_counts().head(8).to_dict())
P=P[P.base==0]; q=P.pivot_table(index=["file","j","lv","t"],values="f"); print("planted found: inside",P[P.ins==1].f.mean().round(3),"outside",P[P.ins==0].f.mean().round(3),"pairs",(P.ins==1).sum()); print(P.groupby(["lv","ins"]).f.mean().unstack().round(3).to_string())
WL={f:merge(d[["t0","t1"]].values) for f,d in A[A.k.isin(["W","MW"])&A.file.isin(FS)].groupby("file")}; cov=lambda W:sum((w[:,1]-w[:,0]).sum() for w in W.values())/(300*len(FS)); print("coverage labels",round(cov(WL),4),"ridge",round(cov(WR),4))
# agreement and annotator handling
pulse={f:d[["t0","t1"]].values for f,d in A[A.k.isin(["BPS","ECT","FB"])&A.file.isin(FS)].groupby("file")}; B=E[E.gap<15]; db={f:d[["t0","t1"]].values/1000 for f,d in B.groupby("file")}
ov=lambda x,v:len(v) and ((v[:,0]<x[1])&(v[:,1]>x[0])).any()
r=[(bool(ov(x,WL.get(f,[]))),bool(ov(x,pulse.get(f,[]))),bool(ov(x,db.get(f,[])))) for f,w in WR.items() for x in w]; r=pd.DataFrame(r,columns=["labelled","under_pulse_label","under_det_burst"]); print("ridge whistles labelled W, by overlap with pulse label"); print(r.groupby("under_pulse_label").labelled.agg(["mean","size"]),"\n",r.groupby("under_det_burst").labelled.agg(["mean","size"]))
for nm,X in (("bursts",B),("trains",E[E.gap>=15])):
    x=X.copy(); x["wl"]=[bool(ov((a,b),WL.get(f,[]))) for f,a,b in zip(x.file,x.t0/1000,x.t1/1000)]; x["pl"]=[bool(ov((a,b),pulse.get(f,[]))) for f,a,b in zip(x.file,x.t0/1000,x.t1/1000)]; print("detector",nm,"with a human pulse label, by whether they overlap a whistle label"); print(x.groupby("wl").pl.agg(["mean","size"]))
T=[]; ev=lambda x,l=0.:{f:np.sort((d.t.values+l)[(d.t.values+l>0)]) for f,d in x.groupby("file")}
for wn,W in (("labels",WL),("ridge",WR)):
    for l in (0,-.06): T+=test(ev(B,l),W,show=f"det bursts vs {wn} lag {l}"); T+=test(ev(E[E.gap>=15],l),W,show=f"det trains vs {wn} lag {l}")
    T+=test(ev(B[B.gap>=2.3]),W,show=f"det bursts gap>2.3 vs {wn}"); T+=test(ev(B[B.h>B.h.median()]),W,show=f"loud det bursts vs {wn}")
    for k in ("BPS","FB"): T+=test({f:np.sort(d.t0.values) for f,d in A[(A.k==k)&A.file.isin(FS)].groupby("file")},W,show=f"human {k} vs {wn}")
T=pd.DataFrame(T,columns=COL); T.to_csv(D+"/out/olt_audio_tests.csv",index=False); print(T.round(3).to_string())
