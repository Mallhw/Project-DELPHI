"""One pre-specified summary of pilot 3: share of burst/train starts during whistles vs 2000 rotations, as a z score; analytic and light on memory."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
c=pd.read_parquet(OUT+"clips.parquet").set_index("cid"); A=pd.read_parquet(OUT+"whistles.parquet",columns=["cid","t0","t1"]); W_={k:g[["t0","t1"]].values for k,g in A.groupby("cid")}; del A
S=strict(pd.read_parquet(OUT+"runs.parquet")).sort_values(["cid","t0"]); S=S[~(S.groupby("cid").t0.diff()<250)&(S.t0>50)&S.cid.isin(W_)]; r=np.random.default_rng(0)
def z(d,nm,drop=None):
    o=0;E=np.zeros(2000);n=0
    for k,g in d.groupby("cid"):
        w=W_[k]; t=g.t0.values/1000; du=c.dur[k]; f=lambda t:((t[...,None]>=w[:,0])&(t[...,None]<w[:,1])).any(-1); o+=f(t).sum(); n+=len(t); E+=f((t[None]+r.uniform(0,du,(2000,1)))%du).sum(1)
    print(f"{nm}: clips {d.cid.nunique()} events {n} during {o} expected {E.mean():.0f} ratio {o/E.mean():.3f} z {(o-E.mean())/E.std():.2f} p {(1+(E<=o).sum())/2001:.4f}")
key=S.cid.map(c.year).astype(str)+"_"+S.cid.map(c.start).round(1).astype(str); first=S.cid.map(dict(zip(S.cid,key))); keep=S.groupby(first).cid.transform("first")==S.cid
for nm,m in (("bursts",S.gap<15),("trains",S.gap>=15)):
    d=S[m]; z(d,nm+" all"); z(d[half(d.cid)==0],nm+" discovery"); z(d[half(d.cid)==1],nm+" held-out"); z(d[keep[d.index]|(d.year<2022)],nm+" no two-hydrophone copies"); z(d[d.gap<5] if nm=="bursts" else d[d.gap>40],nm+" extreme rates")
    for y,e in d.groupby("year"): z(e,f"{nm} {y}")
