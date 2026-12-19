"""Pilot 2. Is burst/train rate (and duration) one continuum or several modes? Silverman bootstrap test on log median gap; fit/replicate by shard half, year, hydrophone.
Also the heavy-tail null for the rate-curve clusters of s6."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from s2_events import *
from s6_rhythm2 import clus
from multiprocessing import Pool
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
GR=np.linspace(np.log(1.2),np.log(250),600)
def dens(x,h,gr): c=np.histogram(x,gr)[0].astype(float); d=gr[1]-gr[0]; k=np.arange(-int(5*h/d)-1,int(5*h/d)+2)*d; return np.convolve(c,np.exp(-k**2/2/h**2),"same")
def nm(x,h,gr): y=dens(x,h,gr); y=np.where(y<1e-9*y.max(),0,y); return int(((y[1:-1]>y[:-2])&(y[1:-1]>=y[2:])).sum())
def hcrit(x,k,gr):
    a,b=.01,2.
    for _ in range(16):
        m=(a+b)/2
        if nm(x,m,gr)<=k: b=m
        else: a=m
    return b
def silverman(a):
    name,x=a; r=np.random.default_rng(0); out=dict(set=name,n=len(x)); gr=np.linspace(x.min()-.5,x.max()+.5,500)
    for k in (1,2,3):
        h=hcrit(x,k,gr); s=x.std(); B=99; c=0
        for _ in range(B): y=x[r.integers(0,len(x),len(x))]; y=x.mean()+(y-x.mean()+h*r.normal(size=len(x)))/np.sqrt(1+h*h/s/s); c+=nm(y,h,gr)>k
        out[f"p>{k}mode"]=(1+c)/(B+1)
    h=.13; y=dens(x,h,gr); m=np.flatnonzero((y[1:-1]>y[:-2])&(y[1:-1]>=y[2:])&(y[1:-1]>.08*y.max()))+1; out["modes at h=.13"]=np.exp(gr[m]+(gr[1]-gr[0])/2).round(1).tolist(); return out
def rad(a):
    nm_,Z=a; h=np.arange(len(Z))%2; o=clus(Z[h==0],Z[h==1]); r=np.random.default_rng(0); S=[]
    for _ in range(60): d=r.normal(size=Z.shape); Y=d/np.linalg.norm(d,axis=1)[:,None]*np.linalg.norm(Z,axis=1)[:,None]; Y=Y[r.permutation(len(Y))]; S.append(clus(Y[h==0],Y[h==1]))
    S=np.array(S); return nm_,len(Z),"silhouette",round(o[0],3),"null",S[:,0].mean().round(3),"p",(1+(S[:,0]>=o[0]).sum())/61,"gmm gain",round(o[2],3),"null",S[:,2].mean().round(3),"p",(1+(S[:,2]>=o[2]).sum())/61
if __name__=="__main__":
    R=pd.read_parquet(OUT+"runs.parquet"); bz=buzz(); R=R[~R.cid.isin(bz)]; S=R[(R.shuf==0)&(R.n>=12)&(R.jit<.15)&(R.gap>=2)].copy(); S["lg"]=np.log(S.gap); S["ms"]=S.t1-S.t0; J=[]
    S=S.sample(frac=1,random_state=0); one=S.drop_duplicates("cid"); J.append(("all runs",S.lg.values)); J.append(("one run per clip",one.lg.values))
    h=half(one.cid); J+=[("discovery half",one.lg.values[h==0]),("held-out half",one.lg.values[h==1])]
    for k,d in one.groupby("yh"): J.append((k,d.lg.values)) if len(d)>50 else None
    Bu=one[one.gap<15]; J+=[("bursts only (2-15 ms), rate",Bu.lg.values),("bursts, log duration",np.log(Bu.ms.values)),("trains, rate",one[one.gap>=15].lg.values)]
    J+=[("bursts rate 2021",Bu[Bu.year==2021].lg.values),("bursts rate 2019-20",Bu[Bu.year<2021].lg.values),("bursts rate 2023-24",Bu[Bu.year>2021].lg.values)]
    with Pool(8) as p: T=pd.DataFrame(p.map(silverman,J,chunksize=1)); print(T.to_string()); T.to_csv(OUT+"modes.csv",index=False)
    print("burst summary"); print(Bu.assign(rate=1000/Bu.gap).groupby("yh")[["rate","ms","n"]].describe(percentiles=[.1,.5,.9]).loc[:,(slice(None),["count","10%","50%","90%"])].round(0).to_string())
    print("burst spearman rate~duration",Bu[["lg","ms"]].corr("spearman").iloc[0,1],"rate~n",Bu[["lg","n"]].corr("spearman").iloc[0,1]); t=one[one.gap.between(8,20)]; print("share of runs in the 8-20 ms trough by era",one.groupby("yh").gap.apply(lambda g:g.between(8,20).mean()).round(3).to_dict())
    f,a=plt.subplots(1,3,figsize=(16,4.5)); b=np.geomspace(2,200,70)
    for k,d in one.groupby("yh"):
        if len(d)>50: a[0].hist(d.gap,b,histtype="step",density=False,weights=np.full(len(d),1/len(d)),label=f"{k} n={len(d)}")
    a[0].set_xscale("log"); a[0].legend(); a[0].set_title("median gap (ms), one run per clip"); a[1].loglog(one.gap,one.ms,".",ms=2); a[1].set_xlabel("gap ms");a[1].set_ylabel("duration ms"); a[2].hist(np.log10(Bu.ms),50); a[2].set_title("burst log10 duration (ms)"); plt.savefig(IMG+"modes.png",dpi=65)
    C=pd.read_parquet(OUT+"strict_curves.parquet"); X=np.array(C.curve.tolist()); X-=X.mean(1,keepdims=True); from sklearn.decomposition import PCA; K=[]
    for n_,m in (("burst curves",(C.gap<15).values),("train curves",(C.gap>=15).values)): Z=PCA(3).fit_transform(X[m]); Z=Z[np.random.default_rng(1).permutation(len(Z))]; K.append((n_,np.clip(Z/Z.std(0),-4,4)))
    with Pool(2) as p: [print(*r) for r in p.map(rad,K)]
