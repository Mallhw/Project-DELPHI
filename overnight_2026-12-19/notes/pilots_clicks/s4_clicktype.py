"""Tell dolphin-like clicks from shrimp snaps by waveform alone, so that irregular dolphin click groups can be kept.
Positive = peaks in strict regular runs; negative = peaks in clips with no regular run at all. Trained on discovery shards only."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from s2_events import clean
from multiprocessing import Pool
win=np.hanning(96)
def feat(a):
    i,s0,c0=a; p=pq.ParquetFile(AUD+FILES[i]); k=-1; out=np.full((len(s0),30),np.nan,"f2")
    for b in p.iter_batches(16,columns=["audio"]):
        for r in b.to_pylist():
            k+=1; a,z=np.searchsorted(c0,[i*1000+k,i*1000+k+1])
            if a==z: continue
            x,_=sf.read(io.BytesIO(r["audio"]["bytes"]),dtype="float32"); x=x if x.ndim==1 else x[:,0]
            s=s0[a:z]; xx=np.pad(x,(48,200)); Y=xx[s[:,None]+np.arange(96)]; sp=np.abs(np.fft.rfft(Y*win,axis=1))**2
            q=10*np.log10(sp[:,1:49].reshape(len(s),24,2).mean(2)+1e-13); q-=q.mean(1,keepdims=True)
            Z=np.abs(np.diff(xx[s[:,None]+np.arange(240)],axis=1)); pk=Z[:,40:56].max(1)+1e-9
            w=np.c_[[Z[:,u:v].mean(1)/pk for u,v in ((16,40),(40,46),(50,56),(56,72),(72,120),(120,230))]].T
            out[a:z]=np.c_[q,20*np.log10(w+1e-4)]
    return out
if __name__=="__main__":
    from sklearn.ensemble import HistGradientBoostingClassifier as H; from sklearn.metrics import roc_auc_score as auc
    P=pd.read_parquet(OUT+"peaks.parquet").sort_values(["cid","s"]); P=P[~P.cid.isin(buzz())]
    k=np.concatenate([clean(g.s.values/96,g.h.values) for _,g in P.groupby("cid")]); P=P[k].reset_index(drop=True); sh=P.cid.values//1000
    J=[(i,P.s.values[sh==i],P.cid.values[sh==i]) for i in range(len(FILES))]
    with Pool(8) as p: X=np.concatenate(p.map(feat,J,chunksize=1))
    A=pd.read_parquet(OUT+"runs.parquet"); S=strict(A); lab=np.full(len(P),-1); key=P.cid.values.astype("i8")*10**8+P.s.values
    for r in S.itertuples():
        a,z=np.searchsorted(key,[int(r.cid)*10**8+int(round(r.t0*96)),int(r.cid)*10**8+int(round(r.t1*96))+1]); lab[a:z]=1
    lab[(lab<0)&~P.cid.isin(set(A[A.shuf==0].cid)).values]=0
    print("peaks",len(P),"pos",(lab==1).sum(),"neg",(lab==0).sum()); rng=np.random.default_rng(0)
    tr=np.flatnonzero((lab>=0)&(half(P.cid)==0)); tr=np.r_[rng.permutation(tr[lab[tr]==1])[:60000],rng.permutation(tr[lab[tr]==0])[:60000]]
    m=H(max_iter=200).fit(X[tr],lab[tr]); P["p"]=m.predict_proba(X)[:,1].astype("f4"); P["lab"]=lab; te=(half(P.cid)==1)&(lab>=0)
    print("held-out AUC",auc(lab[te],P.p[te]),{f"p>{q}":(round((P.p[te&(lab==1)]>q).mean(),3),round((P.p[te&(lab==0)]>q).mean(),3)) for q in (.3,.5,.7,.8,.9)})
    c=pd.read_parquet(OUT+"clips.parquet").set_index("cid"); y=P.cid.map(c.year).values
    print("AUC by year",{int(v):round(auc(lab[te&(y==v)],P.p[te&(y==v)]),3) for v in np.unique(y)})
    P.to_parquet(OUT+"peaks_scored.parquet")
