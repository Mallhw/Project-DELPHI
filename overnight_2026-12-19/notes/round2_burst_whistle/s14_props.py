"""Secondary: properties of linked bursts by year at 96 kHz; other bursts in the same clips and in clips without NSW_1; first burst of the pair; spectrum; decay after the end."""
import sys; sys.argv=["x","lo",".8"]
from s10_tests import *; from pulses import measure; from scipy.signal import welch
A=H[(H["shape"]=="NSW_1")&~H.hyd.isin(FAULT)&(H.n>=600)]; J=[]
for q in A[A.lk].itertuples():
    for a,b,p in bd[q.cid]:
        e=(b-q.s)*5
        if q.ba==(a-q.s)*5 and q.be==e: J.append((q.cid,a,b,p,"linked",q.s))
        elif -520<=e<=-280: J.append((q.cid,a,b,p,"first of pair",q.s))
        elif abs(e)>1500 and not any(abs(b-s)<250 for s in A[A.cid==q.cid].s): J.append((q.cid,a,b,p,"other, same clip",np.nan))
r=np.random.default_rng(0); o=B[~B.cid.isin(A.cid)&B.cid.isin(H[~H.hyd.isin(FAULT)&(H.n>=600)].cid)]; o=o.assign(y=o.cid.map(d.year)); o=o[o.y.isin((2019,2020,2021,2023))].groupby("y").sample(120,random_state=0)
for q in o.itertuples(): J.append((q.cid,q.a,q.b,q.pk,"other clips",np.nan))
J=pd.DataFrame(J,columns="cid a b pk grp s".split()).drop_duplicates(["cid","a"]).sort_values("cid"); R=[]; last=None
for q in J.itertuples():
    if q.cid!=last: x,sr=load(q.cid); last=q.cid
    u,v=q.a*.005,q.b*.005; m=measure(x,sr,u,v) or {}; f,p=welch(x[int(u*sr):int(v*sr)],sr,nperseg=1024); g0=x[int(max(0,u-.25)*sr):int(max(0,u-.05)*sr)]
    n=welch(g0,sr,nperseg=1024)[1] if len(g0)>4096 else None
    def band(l,h): k=(f>l)&(f<h); return 10*np.log10(p[k].mean()) - (10*np.log10(n[k].mean()) if n is not None else np.nan)
    c=p-(n if n is not None else 0); k=(f>2000)&(f<46000); c=np.clip(c,0,None)[k]; m|=dict(cen=(c*f[k]).sum()/c.sum(),pkf=f[k][c.argmax()],**{f"b{l}":band(l*1000,h*1000) for l,h in ((2,6),(6,12),(12,18),(22,30),(30,38),(38,46))}); R.append(m)
J=pd.concat([J.reset_index(drop=True),pd.DataFrame(R)],axis=1); J["year"]=J.cid.map(d.year); J.to_parquet(OUT+"props.parquet")
q=lambda v:f"{v.median():.3g} [{v.quantile(.25):.3g}-{v.quantile(.75):.3g}] {v.notna().sum()}"
J["pps"]=1000/J.ipi; J["acf_pps"]=1000/J.acf_ms; J["machine"]=((J.ipi-10).abs()<.15)|((J.ipi-5).abs()<.05)&(J.cv<.05)
cols="dur ipi pps acf_pps n cv peak_rate cen pkf b2 b6 b12 b22 b30 b38 pk".split()
print(J.groupby("grp")[cols].agg(q).T.to_string()); print("\nlinked by year"); print(J[J.grp=="linked"].groupby("year")[cols].agg(q).T.to_string()); print("\nfirst of pair by year"); print(J[J.grp=="first of pair"].groupby("year")[["dur","pps","n"]].agg(q).to_string())
print("\nloud (>=18 dB) only"); print(J[J.pk>=18].groupby("grp")[cols].agg(q).T.to_string())
iq=lambda v:np.subtract(*np.percentile(np.log(v.dropna()),[75,25])); L=J[J.grp=="linked"]; O=J[J.grp.str.startswith("other")&~J.machine]
for c in ("dur","pps"): 
    b=[iq(L[c].sample(frac=1,replace=True,random_state=i))/iq(O[c].sample(frac=1,replace=True,random_state=i+999)) for i in range(500)]; print("spread ratio",c,round(iq(L[c])/iq(O[c]),2),np.percentile(b,[2.5,97.5]).round(2))
on=(L.set_index(["cid","s"]).a-J[J.grp=="first of pair"].groupby(["cid","s"]).a.max()).dropna()*5; y=on.index.get_level_values(0).map(d.year); print("onset-to-onset of the two bursts, ms:"); print(on.groupby(y).describe().round(0).to_string())
print("share of linked with a found first burst by year",A[A.lk].assign(f=[any(-520<=(b-q.s)*5<=-280 for a,b,_ in bd[q.cid]) for q in A[A.lk].itertuples()]).groupby("year").f.mean().round(2).to_dict())
oth=H[(H["shape"]!="NSW_1")&H.lk]; print("same for other shapes' linked bursts",np.mean([any(-520<=(b-q.s)*5<=-280 for a,b,_ in bd[q.cid]) for q in oth.itertuples()]).round(3),len(oth))
