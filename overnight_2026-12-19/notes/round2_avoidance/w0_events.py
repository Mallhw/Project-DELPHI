"""Pilot burst list rebuilt (read only) with gap-spike audit. Saves out/bursts.csv, out/buzz.csv"""
import sys; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path.insert(0,D+"/../pilots_clicks")
from common import *
R=pd.read_parquet(OUT+"runs.parquet"); c=pd.read_parquet(OUT+"clips.parquet").set_index("cid"); bz=buzz(); pd.Series(sorted(bz),name="cid").to_csv(D+"/out/buzz.csv",index=False)
W_=pd.read_parquet(OUT+"whistles.parquet",columns=["cid","t0","t1"]); S=R[(R.shuf==0)&(R.n>=12)&(R.jit<.15)&(R.gap>=2)&~R.cid.isin(bz)&R.cid.isin(W_.cid)].sort_values(["cid","t0"])
S=S[~(S.groupby("cid").t0.diff()<250)&(S.t0>50)]; B=S[S.gap<15].copy(); B["dur"]=B.cid.map(c.dur); B["start"]=B.cid.map(c.start); B.drop(columns=["shuf"]).to_csv(D+"/out/bursts.csv",index=False); W_[W_.cid.isin(B.cid)].to_csv(D+"/out/cnnwh.csv",index=False)
print(len(B),B.cid.nunique()); print(B.groupby("yh").agg(n=("cid","size"),clips=("cid","nunique"),gap=("gap","median"),jit=("jit","median"),h=("h","median")))
# narrow gap spikes: compare 0.05 ms bin to neighbours
g=B.gap.values; h,e=np.histogram(g,np.arange(2,15.01,.05)); from scipy.ndimage import median_filter,uniform_filter1d
k=np.ones(21)/20;k[10]=0; m=np.convolve(h,k,"same"); z=(h-m)/np.sqrt(m+.5); i=np.argsort(-z)[:10]; print("gap spikes ms,count,expected,z",[(round(e[j],2),int(h[j]),round(m[j],1),round(z[j],1)) for j in i])
print("start_time",c.start.describe().to_dict()); print(c.groupby("year").start.describe())
print("bursts per clip",B.groupby("cid").size().value_counts().sort_index().to_dict())
w=W_.groupby("cid").agg(a=("t0","min"),b=("t1","max")); w["tl"]=w.index.map(c["dur"])-w.b; print("lead/tail silence (CNN)",w.a.quantile([.1,.25,.5,.75,.9]).tolist(),w.tl.quantile([.1,.25,.5,.75,.9]).tolist()); print("dur",c["dur"].quantile([.05,.25,.5,.75,.95]).tolist())
