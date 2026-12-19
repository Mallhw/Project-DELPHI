"""Are the 2:1 gaps just missed clicks? Look for a quiet click at the exact middle of each doubled gap. Then retest groups without them; plot rate curves."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from s6_rhythm2 import t1
from multiprocessing import Pool
from scipy.signal import butter,sosfiltfilt
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SOS=butter(4,15000,"hp",fs=96000,output="sos")
def mid(a):
    cid,L=a; h=np.abs(sosfiltfilt(SOS,load(cid))); o=[]
    for t0,g,lab in L:     # tolerance 5% of the gap; compare with same-width windows away from the middle
        s=t0*96; w=g*96*.05
        def mx(f): c=s+f*g*96; return h[int(max(c-w,0)):int(c+w)+1].max()
        o.append((lab,mx(.5),np.median([mx(f) for f in (.25,.3,.35,.65,.7,.75)])))
    return o
if __name__=="__main__":
    G=pd.read_parquet(OUT+"groups_dolphin.parquet"); X={}
    for r in G.itertuples():
        g=np.array(r.ici); t=r.t0+np.r_[0,np.cumsum(g)[:-1]]
        for j in range(len(g)):
            if g[j]<20: continue
            nb=[g[q] for q in (j-1,j+1) if 0<=q<len(g)]; q=g[j]/np.median(nb); lab="double" if 1.85<q<2.15 else "equal" if .9<q<1.1 else "x1.35-1.65" if 1.35<q<1.65 else None
            if lab: X.setdefault(r.cid,[]).append((t[j],g[j],lab))
    it=list(X.items()); rng=np.random.default_rng(0); it=[it[i] for i in rng.permutation(len(it))[:700]]
    with Pool(8) as p: O=pd.DataFrame([o for q in p.map(mid,it) for o in q],columns=["lab","mid","off"])
    O["hit"]=O.mid>1.5*O.off; print("quiet click exactly mid-gap (mid window >1.5x the other windows)"); print(O.groupby("lab").hit.agg(["size","mean"]))
    # does any gap sit away from 1x,2x,3x of the group's base gap?
    def odd(x):
        x=np.array(x); b=np.median(x[x<1.4*x.min()]); q=x/b; return (np.abs(q-np.round(q))>.2*np.round(q).clip(1)).any() or q.max()>3.5
    G["odd"]=G.ici.map(odd); G["reg"]=G.ratio<1.5; print(pd.crosstab(G.n,[G.reg,G.odd])); J=[]
    print("share regular, regular-with-missed-click, truly irregular",G.reg.mean(),(~G.reg&~G.odd).mean(),(~G.reg&G.odd).mean(),len(G))
    for n in range(3,9):
        e=G[(G.n==n)&~G.reg&G.odd]; L=np.log(np.array(e.ici.tolist())); k=half(e.cid); J.append((f"truly irregular n={n}",L[k==0],L[k==1]))
    with Pool(6) as p: print(pd.DataFrame(p.map(t1,J)).round(4).to_string())
    S=pd.read_parquet(OUT+"strict_curves.parquet"); C=np.array(S.curve.tolist()); from sklearn.cluster import KMeans; from sklearn.decomposition import PCA
    f,a=plt.subplots(2,3,figsize=(15,9))
    for i,(nm,m) in enumerate((("burst",(S.gap<15).values),("train",(S.gap>=15).values))):
        Y=C[m]-C[m].mean(1,keepdims=True); Z=PCA(3).fit_transform(Y); a[i,0].plot(Z[:,0],Z[:,1],".",ms=2,alpha=.5); a[i,0].set_title(nm+" shape PC1/PC2"); a[i,0].set_xlim(-2,2);a[i,0].set_ylim(-2,2)
        Zs=np.clip(Z/Z.std(0),-4,4); l=KMeans(5,n_init=3,random_state=0).fit_predict(Zs)
        for k in range(5): a[i,1].plot(np.median(Y[l==k],0),label=f"{(l==k).sum()}")
        a[i,1].legend(); a[i,1].set_title("5 k-means centres (log gap)"); a[i,2].hist(Y[:,5]-Y[:,0],np.linspace(-1.5,1.5,90)); a[i,2].set_title("last-first log gap")
    plt.tight_layout(); plt.savefig(IMG+"curves.png",dpi=65)
