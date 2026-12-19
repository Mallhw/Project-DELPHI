"""Build templates on train-split labels only; score on validation+test (recordings disjoint).
NSW_1: start from a hand-drawn downsweep, refine twice by k-medoids on train matches. Other types: k-medoids of whole contours (train)."""
from common import *; from match import *
import pickle
m=meta(); Z=np.load(OUT+"lab.npz"); L={};V={}
for i in range(len(m)):
    a=Z[str(i)]; L[i],V[i]=prep(a[0],a[1]/100)
def seg(i,s,d):
    k=np.clip((s+np.arange(NP)*d/(NP-1)+.5).astype(int),0,len(L[i])-1); y=L[i][k]; w=V[i][k]>0; return np.interp(np.arange(NP),np.flatnonzero(w),y[w]) if w.sum()>8 else None
def medoids(X,k,seed=0):
    X=np.array(X); d=np.sqrt(((X[:,None]-X[None])**2).mean(-1)); r=np.random.default_rng(seed); best=(1e9,None)
    for _ in range(20):
        c=r.choice(len(X),k,replace=False)
        for _ in range(30):
            l=d[:,c].argmin(1); n=np.array([np.flatnonzero(l==j)[d[np.ix_(l==j,l==j)].sum(0).argmin()] if (l==j).any() else c[j] for j in range(k)])
            if (n==c).all(): break
            c=n
        q=np.minimum(d[:,c],.3).sum(); best=min(best,(q,tuple(c)),key=lambda z:z[0])
    return X[list(best[1])].astype("f4")
if __name__=="__main__":
    tr=m.split=="train"; T0=np.log2(np.interp(np.linspace(0,1,NP),[0,.1,.3,.6,.85,1],[13000,11500,10500,9800,8500,6000])).astype("f4")[None]
    T=T0; r=np.random.default_rng(0)
    for it,(k,md,thr) in enumerate([(5,.2,.12),(6,.1,.08)]):
        X=[]
        for i in m.index[tr&(m.label=="NSW_1")]:
            C,K,D=scan(L[i],V[i],T,DUR,md,.7)
            if len(C) and C.min()<thr: s=int(C.argmin()); X.append(seg(i,s,D[s]))
        X=[x for x in X if x is not None]; print("iter",it,"usable NSW_1",len(X)); T=medoids(X,k)
    TT={"NSW_1":T}
    for t in ["SW_Luna","SW_Neo","SW_Nikita","SW_Yosefa","SW_Nana","SW_Dana"]:
        X=[]
        I=m.index[tr&(m.label==t)&(m.snr_db>8)]
        for i in r.permutation(I)[:400]:
            v=np.flatnonzero(V[i]); 
            if len(v)<30: continue
            s,d=v[0],v[-1]-v[0]
            if V[i][s:s+d].mean()>.7 and 50<=d<=200: X.append(seg(i,s,d))
        TT[t]=medoids(X,6); print(t,len(X))
    pickle.dump(TT,open(OUT+"templates.pkl","wb"))
    R=[]
    for i in m.index:
        row=dict(i=i,label=m.label[i],sub=m.whistle_type[i],split=m.split[i],name=m.name[i],snr=m.snr_db[i])
        for t,Tm in TT.items():
            C,K,D=scan(L[i],V[i],Tm,DUR,.1,.7); s=int(C.argmin()); row|={t+"_c":C[s],t+"_s":s,t+"_d":int(D[s]),t+"_on":onset(L[i],V[i],s)}
        R.append(row)
    pd.DataFrame(R).to_parquet(OUT+"lab_scores.parquet")
