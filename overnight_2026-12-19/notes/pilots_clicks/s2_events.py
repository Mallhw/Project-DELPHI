"""Peaks -> (a) runs: bursts and trains with loose regularity, (b) isolated short click groups of any rhythm. Control = gaps shuffled in the clip."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from multiprocessing import Pool
RG,RA=1.8,3.0
def clean(t,h):
    "drop echoes/ringing: a peak within 3 ms after one at least 2.5x louder"
    k=np.ones(len(t),bool)
    for j in range(1,4):
        if len(t)>j: k[j:]&=~((t[j:]-t[:-j]<3)&(h[:-j]>2.5*h[j:]))
    return k
def jit(g): return np.median(np.abs(g-np.median(g)))/np.median(g)
def runs(t,h,nmin=8,rg=RG,gmax=200):
    g=np.diff(t)
    if len(g)<nmin: return []
    ok=(np.maximum(g[1:],g[:-1])/np.minimum(g[1:],g[:-1])<rg)&(np.maximum(h[2:],h[1:-1])/np.minimum(h[2:],h[1:-1])<RA)&(g[1:]<gmax)
    e=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0])).reshape(-1,2)
    return [(a,b+1) for a,b in e if b-a+2>=nmin]
def groups(t,h,hi,lo,dur):
    "n=3..10 clicks, inner gaps 5..500 ms, silence each side >= 2x largest inner gap and >=300 ms, similar loudness and spectrum"
    if len(t)<3: return []
    g=np.r_[t[0],np.diff(t),dur-t[-1]]; out=[]
    br=np.flatnonzero(g>=300)
    for a,b in zip(br[:-1],br[1:]):   # clicks a..b-1
        n=b-a
        if not 3<=n<=10: continue
        q=g[a+1:b]
        if q.min()<5 or min(g[a],g[b])<2*q.max(): continue
        if h[a:b].max()/h[a:b].min()>4 or hi[a:b].std()>4 or lo[a:b].std()>5: continue
        out.append((a,b-1))
    return out
def job(d):
    R=[];G=[];rng=np.random.default_rng(int(d[0][0]))
    for cid,dur,s,h,hi,lo in d:
        t=s/96.; k=clean(t,h); t,h,hi,lo=t[k],h[k],hi[k],lo[k]
        if len(t)<3: continue
        gs=rng.permutation(np.diff(t)); ts=np.r_[t[0],t[0]+np.cumsum(gs)]
        for kind,tt in ((0,t),(1,ts)):
            for a,z in runs(tt,h):
                g=np.diff(tt[a:z+1]); R.append((kind,cid,tt[a],tt[z],z-a+1,np.median(g),jit(g),np.median(h[a:z+1]),h[a:z+1].max(),np.median(hi[a:z+1]),np.median(lo[a:z+1]),g[:3].mean(),g[-3:].mean()))
            for a,z in groups(tt,h,hi,lo,dur*1000):
                G.append((kind,cid,tt[a],z-a+1,np.median(h[a:z+1]),np.median(hi[a:z+1]),np.median(lo[a:z+1]),np.diff(tt[a:z+1]).tolist()))
    return R,G
if __name__=="__main__":
    c=pd.read_parquet(OUT+"clips.parquet").set_index("cid"); P=pd.read_parquet(OUT+"peaks.parquet").sort_values(["cid","s"])
    ids,ix=np.unique(P.cid.values,return_index=True); ix=np.r_[ix,len(P)]; A=[P[k].values for k in ("s","h","hi","lo")]; du=c.dur.loc[ids].values
    L=[(ids[i],du[i],*[a[ix[i]:ix[i+1]] for a in A]) for i in range(len(ids))]
    with Pool(8) as p: Q=p.map(job,[L[i:i+200] for i in range(0,len(L),200)])
    R=pd.DataFrame([r for q in Q for r in q[0]],columns="shuf cid t0 t1 n gap jit h hmax hi lo gfirst glast".split()).join(c[["year","hyd","dur"]],on="cid")
    G=pd.DataFrame([r for q in Q for r in q[1]],columns="shuf cid t0 n h hi lo ici".split()).join(c[["year","hyd","dur"]],on="cid")
    R["yh"]=R.year.astype(str)+"_"+R.hyd.str[-1]; G["yh"]=G.year.astype(str)+"_"+G.hyd.str[-1]
    R["machine"]=R.jit<0.004
    R.to_parquet(OUT+"runs.parquet"); G.to_parquet(OUT+"groups.parquet")
    R["cls"]=np.where(R.gap<15,"burst",  "train")
    print(R.groupby(["cls","yh","shuf"]).size().unstack().to_string()); print("machine-regular",R[R.shuf==0].groupby(["yh","cls"]).machine.agg(["sum","mean"]).to_string())
    m=R[(R.shuf==0)&R.machine]; print(m.gap.round(1).value_counts().head(12))
    print("jit quantiles",R[R.shuf==0].groupby("cls").jit.quantile([.01,.05,.1,.25,.5,.9]).unstack())
    print("groups");print(G.groupby(["yh","shuf"]).size().unstack());print(G.groupby(["n","shuf"]).size().unstack())
