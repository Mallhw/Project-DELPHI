"""Hosts (burst-free clips matched to burst clips on year-hydrophone and length) and a library of real burst snippets (whistle-free, >3 kHz, in units of source noise median)."""
import sys; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path[:0]=[D,D+"/../pilots_clicks"]; sys.argv=[sys.argv[0],D,"plant","0","1"]
from w1_ridge import *
c=pd.read_parquet(OUT+"clips.parquet",columns=["cid","year","hyd","dur"]); c["yh"]=c.year.astype(str)+"_"+c.hyd.str[-1]; R=pd.read_parquet(OUT+"runs.parquet",columns=["cid","shuf","n"]); W_=pd.read_parquet(OUT+"whistles.parquet",columns=["cid","t0","t1"])
B=pd.read_csv(D+"/out/bursts.csv"); bz=set(pd.read_csv(D+"/out/buzz.csv").cid); bad=set(R.cid[R.shuf==0])|bz; r=np.random.default_rng(5)
b=B.drop_duplicates("cid"); b=b[b["dur"].between(3,40)]; pool=c[~c.cid.isin(bad)&c.cid.isin(W_.cid)&(c.dur<45)]; used=set(); o=[]
for _ in range(2):
    for y,d in zip(b.yh,b["dur"]):
        p=pool[(pool.yh==y)]; p=p.iloc[np.argsort(np.abs(np.log(p.dur.values/d))*1+r.uniform(0,.05,len(p)))[:6]]; p=[q for q in p.cid if q not in used]
        if p: q=r.choice(p); used.add(q); o.append(q)
o=pd.DataFrame({"cid":r.permutation(o)[:1600]}); o.to_csv(D+"/out/hosts.csv",index=False); print("hosts",len(o))
w={k:g[["t0","t1"]].values for k,g in W_.groupby("cid")}; ok=[k for k in B.index if B.t0[k]>60 and B.t1[k]-B.t0[k]<600 and not ((w[B.cid[k]][:,0]<B.t1[k]/1000)&(w[B.cid[k]][:,1]>B.t0[k]/1000)).any()]
S=B.loc[ok]; S=S.loc[r.permutation(S.index)].drop_duplicates("cid").head(260); L={}
for i in sorted(set(S.cid//1000)):
    for cid,x in fetch(i,set(S.cid[S.cid//1000==i])):
        a=S[S.cid==cid].iloc[0]; _,e=env(x); m=np.median(e); s=x[max(0,int(a.t0*96)-200):int(a.t1*96)+200]; s=sosfiltfilt(LO,s)*np.hanning(len(s)).clip(0,.02)/.02/m; L[f"{int(a.year)}_{cid}_{a.h:.1f}"]=s.astype("f4")
np.savez(D+"/out/burstlib.npz",**L); print("snippets",len(L),pd.Series([int(k[:4]) for k in L]).value_counts().to_dict())
