"""Equal-loudness planted bursts inside vs outside ridge whistles, same clip, by burst level and whistle loudness. Detection only. Hosts whose ridge is done."""
import sys,os; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path[:0]=[D,D+"/../pilots_clicks"]; sys.argv=[sys.argv[0],D,"plant","0","1"]
from w1_ridge import *; from whdef import whis
lib=np.load(D+"/out/burstlib.npz"); K=list(lib.files); H=np.array([float(k.split("_")[2]) for k in K]); lib=[lib[k] for k in K]; P=D+"/out/mask.csv"; done=set(pd.read_csv(P).sh) if os.path.exists(P) else set()
for i in range(len(FILES)):
    f=D+f"/out/plant/{i:03d}.npz"
    if i in done or not os.path.exists(f): continue
    Z=dict(np.load(f)); ids={int(k[:-2]) for k in Z if k.endswith("_a")}; o=[]
    for cid,x in fetch(i,ids):
        r=np.random.default_rng(cid+1); R=Z[f"{cid}_a"]; w=whis(R); n=len(x)
        if not len(w): continue
        _,e=env(x); m=np.median(e)+1e-9; T=np.arange(R.shape[1])*.005; I=((T[:,None]>=w[:,0])&(T[:,None]<w[:,1])).any(1); J=((T[:,None]>=w[:,0]-.4)&(T[:,None]<w[:,1]+.1)).any(1); ok=(T>1.1)&(T<n/96000-2); a=np.flatnonzero(I&ok); b=np.flatnonzero(~J&ok)
        if len(a)==0 or len(b)==0: continue
        for q in range(4):
            s=lib[j:=r.integers(len(lib))]; lv=r.choice([.5,.7,1.,1.5])
            for ins_,p in ((1,r.choice(a)),(0,r.choice(b))):
                st=int(T[p]*96000)-200; y=x[st-96000:st+len(s)+96000].copy(); y[96000:96000+len(s)]+=s*m*lv; ok2=any(abs(d[0]-96200/96)<60 for d in det(*env(y),m)); o.append((i,cid,q,ins_,lv,H[j]*lv,R[1][p:p+20].mean()/100,ok2))
    pd.DataFrame(o,columns="sh cid q ins lv h wc found".split()).to_csv(P,mode="a",header=not os.path.exists(P),index=False)
