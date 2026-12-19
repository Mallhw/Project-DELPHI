"""Does a burst make the pitch matcher say NSW_1? Paste real NSW_1 bursts onto whistles that have none (audio level, 44.1 kHz)."""
from common import *; from ridge import *; from clf import *; from s5_clf import pp; from v0_nsw1 import get; import pickle
m=meta(); TT=pickle.load(open(OUT+"templates.pkl","rb")); MD=pickle.load(open(OUT+"clf.pkl","rb")); B=pd.read_parquet(OUT+"q1_bursts.parquet")
def best(x,sr):
    h,c=ridge(x,sr,False); L,v=prep(h,c); r=[(0,-1,0)]
    for s,d,c in cand(L,v,TT["NSW_1"])[:4]:
        f=feats(L,v,s,d,c)
        if f is not None: r.append((pp(MD["NSW_1"],f[None])[0],s,d))
    return max(r)
if __name__=="__main__":
    r=np.random.default_rng(0); has=set(B.i); G=B[B.linked&(B.pk>20)&~B.cut]; print("donor bursts",len(G)); S={t:list(r.permutation(m.index[(m.label==t)&(m.split!="train")&~m.index.isin(has)&(m.snr_db>8)])[:150]) for t in ("SW_Luna","SW_Neo","SW_Dana","SW_Nikita","NSW_1","SW_Nana","SW_Yosefa")}
    C=get(set(sum(S.values(),[]))|set(G.i)); don=[]
    for q in G.itertuples(): x,sr=C[q.i]; y=x[int(q.a*.005*sr):int(q.b*.005*sr)].copy(); n=int(.005*sr); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); don.append(y)
    for t,I in S.items():
        R=[]
        for i in I:
            x,sr=C[i]; x=np.pad(x,(int(.25*sr),0),mode="reflect") if len(x)>.3*sr else x; p0,s0,d0=best(x,sr); y=don[r.integers(len(don))]; y=y*(10**(22/20)*np.sqrt(np.median(x**2)/np.median(y**2)))
            e=int((s0*.005-.02)*sr) if t=="NSW_1" and s0>0 else int(r.uniform(.25,len(x)/sr-.35)*sr) if len(x)/sr>.65 else int(.25*sr); e=max(e,len(y)); z=x.copy(); z[e-len(y):e]+=y[:len(z[e-len(y):e])]; p1,s1,d1=best(z,sr); R.append((p0,p1,(s1-e/sr/.005)*5))
        R=np.array(R); a,b=R[:,0]>.8,R[:,1]>.8; lk=b&(R[:,2]>-100)&(R[:,2]<150); print(f"{t}: n={len(R)} called NSW_1 without burst {a.mean():.3f}, with burst {b.mean():.3f}; burst-linked calls {lk.mean():.3f}; gained {(b&~a).sum()} lost {(a&~b).sum()}",flush=True)
