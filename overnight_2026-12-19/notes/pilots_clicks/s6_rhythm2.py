"""Pilot 1 follow-ups: smooth-drift null, missed-click (2:1) check, burst sequences, shape of the rate curve inside runs."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from s5_rhythm import pr,order,copula,codas
from multiprocessing import Pool
from sklearn.cluster import KMeans; from sklearn.metrics import silhouette_score as sil; from sklearn.mixture import GaussianMixture as GM
def drift(X,r):
    "keep each group's tempo and straight-line drift, permute the residuals"
    u=np.arange(X.shape[1])-(X.shape[1]-1)/2; m=X.mean(1,keepdims=True); b=(X@u/(u@u))[:,None]; return m+b*u+r.permuted(X-m-b*u,axis=1)
def t1(a):
    name,A,B=a; r=np.random.default_rng(0); d=dict(set=name,nA=len(A),nB=len(B),hits=int(round(pr(A,B)*len(A)*len(B))))
    for k,f in (("order",order),("drift",drift)):
        if k=="drift" and A.shape[1]<4: continue
        s=np.array([pr(A,f(B,r)) for _ in range(500)]); o=pr(A,B); d[k]=o/max(s.mean(),1e-9); d[k+"_p"]=(1+(s>=o).sum())/501
    return d
def clus(A,B):
    "best silhouette (fit on A, scored on B) and held-out log-likelihood gain of the BIC-chosen mixture over a single Gaussian"
    s=[]
    for k in range(2,8):
        l=KMeans(k,n_init=3,random_state=0).fit(A).predict(B); s.append(sil(B,l) if len(set(l))>1 else -1)
    g=[GM(k,random_state=0,reg_covar=1e-3).fit(A) for k in range(1,8)]; k=int(np.argmin([m.bic(A) for m in g])); return max(s),int(np.argmax(s))+2,g[k].score(B)-g[0].score(B),k+1
def t2(a):
    name,A,B,nb=a; r=np.random.default_rng(0); o=clus(A,B); S=np.array([clus(copula(A,r),copula(B,r)) for _ in range(nb)])
    return dict(set=name,nA=len(A),nB=len(B),sil=o[0],sil_k=o[1],sil_null=S[:,0].mean(),sil_p=(1+(S[:,0]>=o[0]).sum())/(nb+1),gain=o[2],gmm_k=o[3],gain_null=S[:,2].mean(),gain_p=(1+(S[:,2]>=o[2]).sum())/(nb+1))
if __name__=="__main__":
    G=pd.read_parquet(OUT+"groups_dolphin.parquet"); J=[]
    ir=G[G.ratio>=1.5]
    for n in (3,4,5,6,7,8):
        e=ir[ir.n==n]; L=np.log(np.array(e.ici.tolist())); k=half(e.cid); J.append((f"irregular n={n}",L[k==0],L[k==1]))
    rr=G.ratio.values; b=np.histogram(rr,np.arange(1,4.01,.2))[0]; print("max/min gap ratio histogram 1.0-4.0 step .2:",b.tolist())
    adj=np.concatenate([np.exp(np.abs(np.diff(np.log(x)))) for x in G.ici]); print("adjacent gap ratio, step .1 from 1.0:",np.histogram(adj,np.arange(1,3.51,.1))[0].tolist())
    # burst sequences
    R=pd.read_parquet(OUT+"runs.parquet"); bz=buzz(); Q=R[(R.shuf==0)&(R.gap<15)&(R.gap>=2)&(R.n>=8)&(R.jit<.25)&~R.cid.isin(bz)&(R.year<2022)].sort_values(["cid","t0"])
    sq=[]
    for cid,d in Q.groupby("cid"):
        on=[];end=-1e9
        for r in d.itertuples():
            if r.t0-end>30: on.append(r.t0)
            end=max(end,r.t1)
        on=np.array(on)
        for p in np.split(on,np.flatnonzero(np.diff(on)>2000)+1):
            if len(p)>=3: sq.append((cid,np.diff(p)))
    print("bursts",len(Q),"burst sequences (>=3 bursts, onsets <2 s apart)",len(sq),"by length",pd.Series([len(x)+1 for _,x in sq]).value_counts().sort_index().to_dict())
    T=[(c,np.log(x[i:i+2])) for c,x in sq for i in range(0,len(x)-1,2)]; k=half([c for c,_ in T]); L=np.array([x for _,x in T]); J.append(("burst triplets (2 onset gaps)",L[k==0],L[k==1]))
    w=codas()
    for n in (5,7):
        x=np.log(w[w.nClicks==n][[f"ICI{j}" for j in range(1,n)]].values*1000+1e-3); x=x[(x>0).all(1)]; x=x[np.random.default_rng(2).permutation(len(x))][:400]; J.append((f"WHALE n={n}",x[:200],x[200:]))
    with Pool(8) as p: print(pd.DataFrame(p.map(t1,J)).round(4).to_string())
    # rate curves
    P=pd.read_parquet(OUT+"peaks.parquet").sort_values(["cid","s"]); from s2_events import clean
    S=strict(R); S=S[S.year<2022]; D={c:g for c,g in P[P.cid.isin(set(S.cid))].groupby("cid")}; C=[]
    for r in S.itertuples():
        g=D[r.cid]; t=g.s.values/96; t=t[clean(t,g.h.values)]; t=t[(t>=r.t0-.01)&(t<=r.t1+.01)]; l=np.log(np.diff(t)); l=np.array([np.median(q) for q in np.array_split(l,6)]) if len(l)<24 else np.array([q.mean() for q in np.array_split(l,6)]); C.append(l)
    C=np.array(C); S["curve"]=list(C); S.to_parquet(OUT+"strict_curves.parquet"); sh=C-C.mean(1,keepdims=True); K=[]
    from sklearn.decomposition import PCA
    for nm,m in (("burst",(S.gap<15).values),("train",(S.gap>=15).values)):
        X=sh[m]; h=half(S.cid[m]); pc=PCA(3).fit(X[h==0]); Z=pc.transform(X); Z=Z/Z[h==0].std(0); Z=np.clip(Z,-4,4); print(nm,len(X),"shape PCA var",pc.explained_variance_ratio_.round(2),"share accelerating / flat(+-10%) / slowing",[(round(float(v),3)) for v in ((X[:,5]-X[:,0]<-.1).mean(),(abs(X[:,5]-X[:,0])<=.1).mean(),(X[:,5]-X[:,0]>.1).mean())])
        K.append((nm+" rate-curve shape",Z[h==0],Z[h==1],60))
    for n in (5,7):
        x=w[w.nClicks==n][[f"ICI{j}" for j in range(1,n)]].values; x=np.log(x[(x>0).all(1)]); x=x[np.random.default_rng(3).permutation(len(x))][:1200]; Z=PCA(3).fit_transform(x);Z=np.clip(Z/Z.std(0),-4,4); K.append((f"WHALE n={n}",Z[:len(Z)//2],Z[len(Z)//2:],60))
    for nm,e in (("groups n=4",G[G.n==4]),("groups n=5",G[G.n==5])):
        L=np.log(np.array(e.ici.tolist())); Z=PCA(3).fit_transform(L);Z=np.clip(Z/Z.std(0),-4,4);h=half(e.cid); K.append((nm,Z[h==0],Z[h==1],60))
    with Pool(6) as p: print(pd.DataFrame(p.map(t2,K,chunksize=1)).round(3).to_string())
