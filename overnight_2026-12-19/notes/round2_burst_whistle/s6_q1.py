"""Q1 / tests C1-C3: labelled NSW_1-linked bursts vs other bursts in the same recordings, 44.1 kHz."""
from common import *; from burst import bursts; from pulses import measure; from v0_nsw1 import get
m=meta(); Z=np.load(OUT+"lab.npz"); M=pd.read_parquet(OUT+"clf_NSW_1.parquet"); M=M[M.y].sort_values("p").groupby("i").tail(1).set_index("i")
def spec_desc(x,sr,a,b):
    from scipy.signal import welch
    f,p=welch(x[int(a*sr):int(b*sr)],sr,nperseg=1024); ref=x[:int(a*sr)] if a>.06 else None
    k=(f>1000)&(f<21500); q=p[k]/p[k].sum(); c=(f[k]*q).sum(); g=lambda l,h:10*np.log10(p[(f>l)&(f<h)].mean()); return dict(centroid=c,hi_lo=g(12000,21000)-g(3000,10000),top=g(18000,21500)-g(6000,18000))
if __name__=="__main__":
    rec=set(m.name[m.label=="NSW_1"]); I=m.index[m.name.isin(rec)]; B=[]
    for i in I:
        l=Z[str(i)][2]/100.; n=len(l)
        for b in bursts(l): B.append((i,)+b+(b[0]<=1 or b[1]>=n-2,M.s.get(i,np.nan),M.p.get(i,np.nan)))
    B=pd.DataFrame(B,columns="i a b pk cut s p".split()); B["label"]=m.label[B.i].values; B["name"]=m.name[B.i].values; B["linked"]=(B.label=="NSW_1")&(B.a<B.s)&((B.b-B.s).between(-30,20))
    C=get(set(B.i)); R=[]
    for q in B.itertuples():
        x,sr=C[q.i]; r=measure(x,sr,q.a*.005,q.b*.005) or {}; r|=spec_desc(x,sr,q.a*.005,q.b*.005); R.append(r)
    B=pd.concat([B,pd.DataFrame(R,index=B.index)],axis=1); B["end_ms"]=(B.b-B.s)*5; B.to_parquet(OUT+"q1_bursts.parquet")
    N1=m.index[m.label=="NSW_1"]; print("recordings with NSW_1",len(rec),"NSW_1 clips",len(N1),"with linked burst",B[B.linked].i.nunique(),"recordings",B[B.linked].name.nunique(),"| other bursts",(~B.linked).sum(), (~B.linked&(B.label!="NSW_1")).sum(),"from other-type clips")
    B["grp"]=np.where(B.linked,"linked",np.where(B.label=="NSW_1","other in NSW_1 clip","in other-type clip")); B["snr_ok"]=B.pk>15
    def desc(d,v):
        x=d[v].dropna(); return f"{x.median():.3g} [{x.quantile(.25):.3g}-{x.quantile(.75):.3g}] n={len(x)}"
    for lab,dd in (("all",B),("loud (>15 dB), not cut by the clip edge",B[~B.cut&B.snr_ok])): print("\n",lab); print(pd.DataFrame({v:{g:desc(d,v) for g,d in dd.groupby("grp")} for v in "dur ipi rate cv n acf_ms peak_rate centroid hi_lo pk end_ms".split()}).T.to_string())
    # primary: duration from bursts not cut; rate from loud bursts of any completeness
    r=np.random.default_rng(0)
    def test(d,f,n=5000):
        "permute linked flag within recording"
        o=f(d); g=d.groupby("name").indices; k=d.linked.values.copy(); z=[]
        for _ in range(n):
            q=k.copy()
            for ix in g.values(): q[ix]=k[r.permutation(ix)]
            z.append(f(d.assign(linked=q)))
        z=np.array(z); z=z[np.isfinite(z)]; c=np.median(z); return o,c,(1+(np.abs(z-c)>=abs(o-c)).sum())/(1+len(z))
    iqr=lambda x:np.subtract(*np.percentile(x,[75,25]))
    D=B[~B.cut&B.dur.notna()].assign(v=lambda d:np.log(d.dur)); E=B[B.snr_ok&(B.ipi>0)].assign(v=lambda d:np.log(1000/d.ipi))
    med=lambda d:d.v[d.linked].median()-d.v[~d.linked].median(); spr=lambda d:iqr(d.v[d.linked])/iqr(d.v[~d.linked])
    for nm,d,f in (("C1 log duration difference",D,med),("C2 log pulse-rate difference",E,med),("C3 spread ratio of log pulse rate",E,spr),("(secondary) spread ratio of log duration",D,spr)):
        o,c,p=test(d,f,2000); rs=d.name.unique(); gi=d.groupby("name").indices; bs=[]
        for _ in range(1000): bs.append(f(d.iloc[np.concatenate([gi[a] for a in r.choice(rs,len(rs))])]))
        print(nm,"obs",round(o,3),"null centre",round(c,3),"95% CI",np.nanpercentile(bs,[2.5,97.5]).round(3),"p",round(p,4),"n linked/other",d.linked.sum(),(~d.linked).sum())
    q=B[(B.label=="NSW_1")&(~B.linked)&(B.b<B.s)&(B.i.isin(B[B.linked].i))].sort_values("b").groupby("i").tail(1).set_index("i"); L=B[B.linked].sort_values("pk").groupby("i").tail(1).set_index("i"); j=q.index.intersection(L.index); on=(L.a[j]-q.a[j])*5
    print("\nclips with linked burst",len(L),"; an earlier burst in same clip",len(j),"onset-to-onset ms quartiles",on.quantile([.1,.25,.5,.75,.9]).tolist(),"gap",((L.a[j]-q.b[j])*5).quantile([.25,.5,.75]).tolist(),"first burst dur",((q.b[j]-q.a[j])*5).quantile([.25,.5,.75]).tolist())
    z=L.assign(room=L.a*5); print("linked clips with >=350 ms before linked burst:",(z.room>=350).sum(),"of which with earlier burst",z.index[z.room>=350].isin(j).sum())
