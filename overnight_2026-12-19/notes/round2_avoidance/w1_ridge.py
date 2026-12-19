"""Ridge (5 ms frames: Hz, contrast dB x100) for clips. mode real: burst clips. mode plant: burst-free hosts, before and after adding real bursts at random times.
Resumable per shard. usage: w1_ridge.py D real|plant part nparts"""
import sys,os; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path[:0]=[D,D+"/../pilots_clicks"]
from common import *
import ridge_copy as rc
from scipy.signal import butter,sosfiltfilt,find_peaks
from s2_events import clean,runs,jit
mode,part,npt=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); SOS=butter(4,15000,"hp",fs=96000,output="sos"); LO=butter(4,3000,"hp",fs=96000,output="sos"); BN=12
def env(x):
    h=sosfiltfilt(SOS,x).astype("f4"); e=np.abs(h); n=len(e)//BN; return h,e[:n*BN].reshape(n,BN).max(1)
def det(h,e,m,gmax=15):
    "pilot strict burst detector on one envelope; returns list t0,t1 ms, gap, median h"
    pk,_=find_peaks(e,height=8*m,distance=6,prominence=5*m); a=np.abs(h)
    t=np.array([j*BN+np.argmax(a[j*BN:(j+1)*BN]) for j in pk])/96.; H=e[pk]/m
    if len(t)<12: return []
    k=clean(t,H); t,H=t[k],H[k]; o=[]
    for u,v in runs(t,H):
        g=np.diff(t[u:v+1])
        if v-u+1>=12 and jit(g)<.15 and 2<=np.median(g)<gmax: o.append((t[u],t[v],np.median(g),np.median(H[u:v+1])))
    return o
def rdg(x):
    Q=60*96000; R=[]
    for u in range(0,max(1,len(x)-2*96000),Q):
        y=x[u:] if len(x)-(u+Q)<2*96000 else x[u:u+Q]; m=len(y)//480+(len(y)==len(x)-u); h,c=rc.ridge(y,96000); R.append(np.stack([h[:m],c[:m]*100]).round().clip(-32000,32000).astype("i2"))
    return np.concatenate(R,1)
def fetch(i,want):
    "only the wanted clips of a shard, one row group at a time"
    p=pq.ParquetFile(AUD+FILES[i]); k=0
    for g in range(p.num_row_groups):
        n=p.metadata.row_group(g).num_rows; W=[q for q in range(n) if i*1000+k+q in want]
        if W:
            c=p.read_row_group(g,columns=["audio"]).column("audio")
            for q in W:
                x,sr=sf.read(io.BytesIO(c[q].as_py()["bytes"]),dtype="float32"); yield i*1000+k+q,(x if x.ndim==1 else x[:,0])
        k+=n
if __name__=="__main__":
    B=pd.read_csv(D+"/out/bursts.csv"); T=D+f"/out/{mode}/"; os.makedirs(T,exist_ok=True)
    if mode=="real": want=set(B.cid)
    else:
        H=pd.read_csv(D+"/out/hosts.csv"); want=set(H.cid); lib=np.load(D+"/out/burstlib.npz"); LN=[k for k in lib.files]; ly=np.array([int(k.split("_")[0]) for k in LN])
    c=pd.read_parquet(OUT+"clips.parquet",columns=["cid","year"]).set_index("cid").year
    for i in range(part,len(FILES),npt):
        f=T+f"{i:03d}.npz"; w={k for k in want if k//1000==i}
        if os.path.exists(f) or not w: continue
        o={}
        for cid,x in fetch(i,w):
            if mode=="real": o[str(cid)]=rdg(x); continue
            r=np.random.default_rng(cid); h,e=env(x); m=np.median(e)+1e-9; du=len(x)/96000; z=x.copy(); pl=[]; pool=np.flatnonzero((ly<2022)==(c[cid]<2022))
            n=max(1,int(du//5)); U=r.uniform(0,du); ts=[(U+q*du/n)%du for q in range(n)]   # random phase, >=5 s apart: uniform start times, like rotation
            for t in ts:
                nm=LN[r.choice(pool)]; s=lib[nm].astype("f4"); s=s*m; st=int(t*96000)-200
                if st<0 or st+len(s)>len(x): continue
                z[st:st+len(s)]+=s; pl.append((t,t+(len(s)-400)/96000))
            hh,ee=env(z); dd=det(hh,ee,np.median(ee)+1e-9); o[f"{cid}_a"]=rdg(x); o[f"{cid}_b"]=rdg(z); o[f"{cid}_p"]=np.array(pl).reshape(-1,2); o[f"{cid}_d"]=np.array(dd).reshape(-1,4); o[f"{cid}_l"]=np.array([du])
        np.savez(f,**o); print(i,len(w),flush=True)
