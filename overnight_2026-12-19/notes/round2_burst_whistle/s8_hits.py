"""Run the frozen matcher (7 shapes) and the burst finder on every tracked shard; resumable. Matching never sees the level curves."""
from common import *; from clf import *; from burst import bursts; from s5_clf import pp; import pickle,time
TT=pickle.load(open(OUT+"templates.pkl","rb")); MD=pickle.load(open(OUT+"clf.pkl","rb"))
def run(i):
    q=OUT+f"hits/{i:03d}"; 
    if os.path.exists(q+"_b.parquet"): return
    try: Z=np.load(OUT+f"tracks/{i:03d}.npz")
    except Exception: return
    X={t:[] for t in TT}; M={t:[] for t in TT}; B=[]; C=[]
    for k in Z.files:
        a=Z[k]; L,v=prep(a[0],a[1]/100); cid=int(k)
        for t in TT:
            for s,d,c in cand(L,v,TT[t]):
                f=feats(L,v,s,d,c)
                if f is not None: X[t].append(f); M[t].append((cid,s,d,c,onset(L,v,s)))
        n=0
        for nm,row in (("lo",2),("hi",3)):
            l=a[row]/100.
            if l.any():
                for b in bursts(l): B.append((cid,nm)+b)
        C.append((cid,a.shape[1],v.mean(),np.percentile(a[2],20)/100))
    H=[]
    for t in TT:
        h=pd.DataFrame(M[t],columns=["cid","s","d","c","on"]); h["p"]=pp(MD[t],np.array(X[t])) if len(h) else []; h["shape"]=t; H.append(h[h.p>.3])
    pd.concat(H).to_parquet(q+"_h.parquet"); pd.DataFrame(C,columns="cid n voiced ref".split()).to_parquet(q+"_c.parquet"); pd.DataFrame(B,columns="cid band a b pk".split()).to_parquet(q+"_b.parquet")
if __name__=="__main__":
    os.makedirs(OUT+"hits",exist_ok=True)
    while True:
        for i in range(len(FILES)):
            if os.path.exists(OUT+f"tracks/{i:03d}.npz"): t=time.time(); run(i)
        n=len(glob.glob(OUT+"hits/*_b.parquet")); print(n,round(time.time()-t,1),flush=True)
        if n==len(FILES) or len(sys.argv)<2: break
        time.sleep(30)
