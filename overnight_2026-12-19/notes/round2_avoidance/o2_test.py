"""Primary and sensitivity tests on labels. usage: o2_test.py D [event label] [event csv]"""
import sys,numpy as np,pandas as pd
D=sys.argv[1]; LEN=300.; r=np.random.default_rng(1)
A=pd.read_csv(D+"/out/olt_labels.csv"); FS=sorted(A.file.unique())
def inside(t,w): 
    if len(w)==0: return np.zeros(t.shape,bool)
    return ((t[...,None]>=w[:,0])&(t[...,None]<w[:,1])).any(-1)
def test(E,Wm,nb=5000,show=""):
    "E: dict file->starts; Wm: dict file->intervals"
    ob=[];ex={k:[] for k in ("shift60-240","gapperm","local5-30")}
    for f,t in E.items():
        w=Wm.get(f,np.zeros((0,2))); n=len(t); ob.append((inside(t,w).sum(),n))
        s=r.uniform(60,240,(nb,1)); ex["shift60-240"].append(inside((t[None]+s)%LEN,w).sum(1))
        s=r.uniform(5,30,(nb,1))*r.choice([-1,1],(nb,1)); ex["local5-30"].append(inside((t[None]+s)%LEN,w).sum(1))
        g=np.diff(np.r_[0,np.sort(t),LEN]); p=r.permuted(np.tile(g,(nb,1)),axis=1); ex["gapperm"].append(inside(np.cumsum(p,1)[:,:-1],w).sum(1))
    ob=np.array(ob); O=ob[:,0].sum(); out=[]
    for k,v in ex.items():
        v=np.array(v); N=v.sum(0); m=v.mean(1); bi=r.integers(0,len(ob),(4000,len(ob))); R=ob[bi,0].sum(1)/np.maximum(m[bi].sum(1),1e-9)
        p=2*min((1+(N<=O).sum())/(nb+1),(1+(N>=O).sum())/(nb+1)); out.append((show,k,len(E),int(ob[:,1].sum()),O,N.mean(),O/N.mean(),*np.quantile(R,[.025,.975]),*(np.quantile(N,[.025,.975])/N.mean()),min(p,1)))
    return out
C="set null files events obs exp ratio lo hi null_lo null_hi p".split()
if __name__=="__main__":
    W={f:d[["t0","t1"]].values for f,d in A[A.k.isin(["W","MW"])].groupby("file")}; W1={f:d[["t0","t1"]].values for f,d in A[A.k=="W"].groupby("file")}
    P={f:d[["t0","t1"]].values for f,d in A[A.k.isin(["BPS","FB","ECT"])].groupby("file")}
    ev=lambda k:{f:np.sort(d.t0.values) for f,d in A[A.k.isin(k)].groupby("file")}
    T=[]
    T+=test(ev(["BPS"]),W,show="PRIMARY burst starts in W/MW"); T+=test(ev(["BPS"]),W1,show="burst starts in W only")
    T+=test(ev(["FB"]),W,show="feeding buzz starts"); T+=test(ev(["BPS","FB"]),W,show="burst+buzz starts"); T+=test(ev(["ECT"]),W,show="click train starts"); T+=test(ev(["W","MW"]),{f:d[["t0","t1"]].values for f,d in A[A.k=="BPS"].groupby("file")},show="whistle starts in burst")
    T+=test(ev(["NOISE"]),W,show="NOISE starts (annotator control)")
    T=pd.DataFrame(T,columns=C); T.to_csv(D+"/out/olt_label_tests.csv",index=False); print(T.round(3).to_string())
