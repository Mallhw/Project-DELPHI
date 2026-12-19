import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
c=pd.read_parquet(OUT+"clips.parquet").set_index("cid");P=pd.read_parquet(OUT+"peaks.parquet").sort_values(["cid","s"])
P["yh"]=P.cid.map(c.year.astype(str)+c.hyd.str[-1]); g=P.groupby("cid").s.diff()/96; P["g"]=g
print(c.assign(r=c.npk/c.dur).groupby(["year","hyd"])[["r","med","dur"]].median())
f,a=plt.subplots(2,2,figsize=(15,9)); b=np.geomspace(.8,1000,300)
for k,d in P.groupby("yh"):
    a[0,0].hist(d.g.dropna(),b,histtype="step",density=False,weights=np.full(d.g.notna().sum(),1/len(d)),label=f"{k} n={len(d)}"); a[1,0].hist(d.hi,100,range=(-40,15),histtype="step",density=True);a[1,1].hist(d.lo,100,range=(-40,25),histtype="step",density=True)
a[0,0].set_xscale("log");a[0,0].legend();a[0,0].set_title("gap ms");a[1,0].set_title("hi/mid dB");a[1,1].set_title("lo/mid dB")
a[0,1].hist2d(P.hi.clip(-40,15),P.lo.clip(-40,25),100);plt.savefig(IMG+"look.png",dpi=70)
# exact 10/20 ms repeats (mains / electronics)
for lo,hi in ((9.5,9.8),(9.9,10.1),(10.2,10.5),(19.5,19.8),(19.9,20.1),(20.2,20.5)): print(lo,hi,P[P.g.between(lo,hi)].groupby("yh").size().to_dict())
z=pd.read_csv(W+"click_runs_all.csv"); z["cid"]=z.file.map(FILES.index)*1000+z.row; z=z[~z.cid.isin(reserved())]
t=z[z.group=="click train"]; print("old finder trains by gap near 10/20ms",[(a,int(((t.gap_ms-a).abs()<.15).sum())) for a in (9.5,10,10.5,11,19,20,21)],len(t)); print(t.groupby(["year","hydrophone"]).size())
