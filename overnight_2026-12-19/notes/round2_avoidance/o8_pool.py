"""Union of human BPS/FB labels and detector bursts (descriptive, largest sample); plus paired planted ratio with file bootstrap"""
import sys,glob,os; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path.insert(0,D); sys.argv=[sys.argv[0],D]
import numpy as np,pandas as pd; from o2_test import *; from nulls import merge
W={f:merge(d[["t0","t1"]].values) for f,d in A[A.k.isin(["W","MW"])].groupby("file")}; ev={}; P=[]
for f in glob.glob(D+"/out/olt/*.npz"):
    b=os.path.basename(f)[:-4]; z=np.load(f); e=z["ev"]; t=e[e[:,2]<15,0]/1000; ev[b]=list(t); p=z["pl"]
    if len(p): k=p[:,5]==0; P.append([p[k&(p[:,0]==1),4].sum(),p[k&(p[:,0]==0),4].sum(),(k&(p[:,0]==1)).sum(),(k&(p[:,0]==0)).sum()])
for f,d in A[A.k.isin(["BPS","FB"])].groupby("file"): ev.setdefault(f,[]).extend(d.t0)
U={}
for f,t in ev.items():
    t=np.sort(t); 
    if len(t): U[f]=t[np.r_[True,np.diff(t)>.5]]
print(pd.DataFrame(test(U,W,show="union of human and detected bursts"),columns=C).round(3).to_string())
P=np.array(P); b=P[r.integers(0,len(P),(4000,len(P)))].sum(1); s=P.sum(0); print("planted inside/outside",s,(s[0]/s[2])/(s[1]/s[3]),np.quantile((b[:,0]/b[:,2])/(b[:,1]/b[:,3]),[.025,.975]))
