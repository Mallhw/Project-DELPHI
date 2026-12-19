"""How big a data set would be needed? Power of the label test for a true ratio of 0.83 (thinning bursts that start inside whistles), by number of bursts."""
import sys; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path.insert(0,D); sys.argv=[sys.argv[0],D]
import numpy as np; from o2_test import A,inside
r=np.random.default_rng(0); W={f:d[["t0","t1"]].values for f,d in A[A.k.isin(["W","MW"])].groupby("file")}; B=A[A.k=="BPS"]; F=[f for f in B.file.unique()]
w=lambda f:W.get(f,np.zeros((0,2))); tm=np.arange(0,300,.1); cov=np.array([inside(tm,w(f)).mean() for f in F]); n=B.groupby("file").size().loc[F].values
# between-file scatter from real clumping: shift null variance / Poisson variance
def draws(nb): return sum(inside((np.sort(B.t0[B.file==f].values)[None]+r.uniform(60,240,(nb,1)))%300,w(f)).sum(1) for f in F)
N=draws(4000); od=N.var()/N.mean(); print("expected overlaps",N.mean().round(1),"variance/mean",od.round(2),"mean whistle share in burst files",(cov@n/n.sum()).round(4))
for k in (1,2,5,10,20,40):
    m=N.mean()*k; sd=np.sqrt(od*m); x=.83*m+np.sqrt(.83*od*m)*r.normal(size=200000); print(f"bursts x{k} ({len(B)*k}): power {np.mean(x<m-1.96*sd):.2f}")
