import sys,numpy as np,pandas as pd; D=sys.argv[1]; M=pd.read_csv(D+"/out/mask.csv"); r=np.random.default_rng(0)
def ln(nm,d):
    p=d.pivot_table(index=["cid","q"],columns="ins",values="found",aggfunc="first").dropna().astype(float); c=p.reset_index().groupby("cid")[[0,1]].sum().values; n=len(p); b=c[r.integers(0,len(c),(2000,len(c)))].sum(1); R=b[:,1]/b[:,0]; print(f"{nm:34s} pairs {n:5d} inside {p[1].mean():.3f} outside {p[0].mean():.3f} ratio {p[1].sum()/p[0].sum():.3f} ({np.quantile(R,.025):.2f}-{np.quantile(R,.975):.2f})")
ln("all",M); M["wl"]=M.groupby(["cid","q"]).wc.transform(lambda v:v.max()); wi=M[M.ins==1].set_index(["cid","q"]).wc; M["wi"]=pd.MultiIndex.from_frame(M[["cid","q"]]).map(wi); M["wb"]=pd.qcut(M.wi,3,labels=["faint","mid","loud"]); M["hb"]=pd.cut(M.h,[0,8,11,14.5,999],labels=["<8","8-11","11-14.5",">14.5"])
print("whistle contrast cuts dB",M.wi.quantile([1/3,2/3,.95]).round(1).tolist())
for a in ("faint","mid","loud"): ln("whistle "+a,M[M.wb==a])
for a in ("<8","8-11","11-14.5",">14.5"): ln("burst level "+a,M[M.hb==a])
for a in ("8-11","11-14.5",">14.5"): ln("loudest 10% whistles, burst "+a,M[(M.hb==a)&(M.wi>M.wi.quantile(.9))])
for a in ("<8","8-11","11-14.5",">14.5"): ln("loud whistle, burst "+a,M[(M.hb==a)&(M.wb=="loud")])
