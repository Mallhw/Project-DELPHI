"""Pilot 1. Do inter-click-interval patterns fall into discrete repeated types? Discovery = even shards, held-out = odd shards.
Statistic: share of (discovery, held-out) pairs whose log-ICI vectors agree within 10% rms, divided by the same share for surrogate held-out sets.
Nulls: order = gaps shuffled inside each group; copula = same gap marginals and rank correlations, no clusters; jitter = held-out gaps blurred by 25%.
Positive control = sperm whale codas at the same sample sizes. Also: how small a share of planted types would be seen."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from s2_events import groups
from scipy.stats import norm,rankdata
from scipy.spatial.distance import cdist
from multiprocessing import Pool
def order(X,r): return r.permuted(X,axis=1)
def copula(X,r):
    Z=norm.ppf((np.apply_along_axis(rankdata,0,X)-.5)/len(X)); z=r.multivariate_normal(np.zeros(X.shape[1]),np.corrcoef(Z.T),len(X)); u=norm.cdf(z)
    return np.c_[[np.quantile(X[:,j],u[:,j]) for j in range(X.shape[1])]].T
def jitter(X,r): return X+r.normal(0,.25,X.shape)
N=dict(order=order,copula=copula,jitter=jitter)
def pr(A,B,e=.1): return (cdist(A,B)/np.sqrt(A.shape[1])<e).mean()
def test(A,B,seed=0,nb=200):
    r=np.random.default_rng(seed); o=pr(A,B); d=dict(nA=len(A),nB=len(B),pairs=o)
    for k,f in N.items():
        s=np.array([pr(A,f(B,r)) for _ in range(nb)]); d[k+"_ratio"]=o/max(s.mean(),1e-9); d[k+"_p"]=(1+(s>=o).sum())/(nb+1)
    return d
def jobt(a): name,A,B,nb=a; return dict(set=name,**test(A,B,nb=nb))
def getgroups(q):
    "q = (clip id, dur ms, t, h, hi, lo)"
    cid,du,t,h,hi,lo=q; return [(cid,t[a],b-a+1,np.diff(t[a:b+1]).tolist(),h[a:b+1].mean()) for a,b in groups(t,h,hi,lo,du)]
def codas():
    w=pd.read_csv("/Users/matt/Worker/projects/Sperm-Whale-Codas/data/DominicaCodas.csv",encoding="utf-8-sig"); return w[~w.CodaType.str.contains("NOISE")]
if __name__=="__main__":
    P=pd.read_parquet(OUT+"peaks_scored.parquet"); P=P[P.p>.5]; c=pd.read_parquet(OUT+"clips.parquet").set_index("cid")
    ids,ix=np.unique(P.cid.values,return_index=True); ix=np.r_[ix,len(P)]; t=P.s.values/96; V=[P[k].values for k in ("h","hi","lo")]; du=c.dur.loc[ids].values*1000
    G=[g for i in range(len(ids)) for g in getgroups((ids[i],du[i],t[ix[i]:ix[i+1]],*[v[ix[i]:ix[i+1]] for v in V]))]
    G=pd.DataFrame(G,columns="cid t0 n ici h".split()); G["year"]=G.cid.map(c.year); G["ratio"]=[max(x)/min(x) for x in G.ici]
    S=strict(pd.read_parquet(OUT+"runs.parquet")); G=G[G.year<2022]
    G.to_parquet(OUT+"groups_dolphin.parquet"); print(G.groupby(["n","year"]).size().unstack().to_string()); print("share with max/min gap <1.5 by n",G.groupby("n").ratio.apply(lambda x:(x<1.5).mean()).round(3).to_dict())
    W_=codas(); J=[];rng=np.random.default_rng(1)
    def halves(D): L=np.log(np.array(D.ici.tolist())); k=half(D.cid); return L[k==0],L[k==1]
    for n in (3,4,5,6,7):
        g=G[G.n==n]; A,B=halves(g); J.append((f"dolphin n={n}",A,B,200)); A2,B2=halves(g[g.ratio>=1.5]); J.append((f"dolphin irregular n={n}",A2,B2,200))
        if n>3:
            w=np.log(W_[W_.nClicks==n][[f"ICI{j}" for j in range(1,n)]].values*1000+1e-3); w=w[np.isfinite(w).all(1)&(w.min(1)>0)]; w=w[rng.permutation(len(w))]; a,b=min(len(A),len(w)//2),min(len(B),len(w)//2)
            J.append((f"WHALE n={n}",w[:a],w[a:a+b],200))
            T=[rng.choice(len(A2),5)]; tp=A2[T[0]]
            for f in (.02,.05,.1,.2):
                def plant(M): M=M.copy(); k=rng.random(len(M))<f; M[k]=tp[rng.integers(0,5,k.sum())]+rng.normal(0,.05,(k.sum(),n-1))+rng.normal(0,.05,(k.sum(),1)); return M
                J.append((f"planted {f:.0%} n={n}",plant(A2),plant(B2),100))
        e=g[g.ratio>=1.5]; L=np.log(np.array(e.ici.tolist())); J.append((f"dolphin irregular 2019-20 vs 2021 n={n}",L[e.year<2021],L[e.year==2021],200))
    with Pool(8) as p: R=pd.DataFrame(p.map(jobt,J,chunksize=1))
    R.to_csv(OUT+"rhythm_tests.csv",index=False); print(R.sort_values("set").round(4).to_string())
