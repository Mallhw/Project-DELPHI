"""Exploratory repair after pictures showed that pool echo of steep whistles fakes 6-18 kHz 'bursts' in Oltremare: require the burst in BOTH bands."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s11_olt import *; from s16_olt_audit import fig
BB,N,T=pickle.load(open(OUT+"olt_b.pkl","rb")); Q=pd.read_parquet(OUT+"olt_whistles.parquet"); R=pd.read_parquet(OUT+"olt_nsw1.parquet")
BO={f:[b for b in BB["lo"][f] if sum(max(0,min(b[1],h[1])-max(b[0],h[0])) for h in BB["hi"][f])>=.5*(b[1]-b[0])] for f in N}; WB={f:W(b,N[f]) for f,b in BO.items()}
print("bursts lo",sum(map(len,BB["lo"].values())),"hi",sum(map(len,BB["hi"].values())),"both",sum(map(len,BO.values()))); D=labels(); bp=D[(D.l=="BPS")]; print("human BPS matched by both-band bursts",np.mean([any(a*.005<q.b and z*.005>q.a for a,z,_ in BO.get(q.f,[])) for q in bp.itertuples() if q.f in N]).round(3),"; by hi",np.mean([any(a*.005<q.b and z*.005>q.a for a,z,_ in BB['hi'].get(q.f,[])) for q in bp.itertuples() if q.f in N]).round(3))
pre=lambda f:f[6:8]<="20" and f[:8]=="20211120" or False
late={f:(f[:8]=="20211121" or f[9:11]>="21") for f in N}; print("both-band bursts before 21:00 / after",sum(len(b) for f,b in BO.items() if not late[f]),sum(len(b) for f,b in BO.items() if late[f]),"files",sum(not v for v in late.values()),sum(late.values()))
ob,z=shift(Q,WB,N); print("all whistles",ob,len(Q),z.mean().round(1),pv(ob,z)); odd=Q.k%2==1; t=[]
for c in range(20):
    a=Q[(Q.cl==c)&odd]; b=Q[(Q.cl==c)&~odd]; o1,z1=shift(a,WB,N); o2,z2=shift(b,WB,N); t.append((c,len(a),o1,z1.mean(),pv(o1,z1),len(b),o2,z2.mean(),pv(o2,z2)))
t=pd.DataFrame(t,columns="cl n_odd link exp p n_even link2 exp2 p2".split()); t["ex"]=(t.link-t.exp)/t.n_odd; print(t.sort_values("ex",ascending=False).round(3).to_string())
for th in (.8,.5):
    g=R[R.p>th]; ob,z=shift(g,WB,N); print("NSW_1-shaped p>",th,ob,len(g),z.mean().round(2),pv(ob,z)); print(g[[WB[f][s] for f,s in zip(g.f,g.s)]].assign(t=lambda x:x.s*.005).to_string())
g=R[R.p>.8]; print("files with NSW_1-shaped",g.f.value_counts().head(8).to_dict())
B=R[(R.p>.5)&np.array([bool(WB[f][s]) for f,s in zip(R.f,R.s)])]; B=B.assign(lk=True); S=Q[[bool(WB[f][s]) for f,s in zip(Q.f,Q.s)]].assign(lk=True); r=np.random.default_rng(0); fig(pd.concat([B,S.iloc[r.permutation(len(S))[:30]]]),"olt_both",(len(B)+min(30,len(S))+4)//5)
from pulses import measure; from scipy.signal import resample_poly; from s16_olt_audit import W as WV
o=[]
for q in B.itertuples():
    for a,b,p in BO[q.f]:
        if a<q.s and -30<=b-q.s<=20: x,sr=sf.read(WV[q.f],start=int((a*.005-.05)*192000),stop=int((b*.005+.05)*192000),dtype="float32"); m=measure(resample_poly(x,1,2),96000,.05,.05+(b-a)*.005); o.append((q.f,round(q.s*.005,1),round(q.p,2),(b-a)*5,(b-q.s)*5,1000/m["ipi"],1000/m["acf_ms"]))
print(pd.DataFrame(o,columns="f t p dur end_ms pps acf_pps".split()).round(0).to_string())
G=R[(R.f=="20211121_064831_192")&(R.p>.5)].sort_values("s").assign(lk=lambda d:[bool(WS_) for WS_ in d.s*0]); fig(G.head(25),"olt_064831",(min(25,len(G))+4)//5)
