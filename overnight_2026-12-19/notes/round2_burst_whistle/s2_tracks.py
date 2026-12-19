"""Ridge + burst level curves for every 96 kHz clip (<=1800 s); one npz per shard. Never joins the two."""
from common import *
from ridge import *
from multiprocessing import Pool
import time
TR=OUT+"tracks/"
def shard(i):
    p=TR+f"{i:03d}.npz"
    if os.path.exists(p): return i,0
    t=time.time(); o={}
    for cid,x,sr in iter_shard(i):
        if cid in RES or sr!=96000 or len(x)<9600: continue
        Q=60*sr; R=[]
        for u in range(0,max(1,len(x)-2*sr),Q):      # 60 s blocks keep memory small (tail under 2 s joins the last block)
            y=x[u:] if len(x)-(u+Q)<2*sr else x[u:u+Q]; m=len(y)//480+(len(y)==len(x)-u)
            h,c=ridge(y,sr); a,b=levels(y,sr); R.append(np.stack([h[:m],c[:m]*100,a[:m]*100,np.nan_to_num(b[:m])*100]).round().clip(-32000,32000).astype("i2"))
        o[str(cid)]=np.concatenate(R,1)
    np.savez(p,**o); return i,time.time()-t
d=index(); RES=set(d.cid[d.reserved])
if __name__=="__main__":
    os.makedirs(TR,exist_ok=True); L=range(len(FILES)) if len(sys.argv)<2 else [int(a) for a in sys.argv[1:]]
    r=np.random.default_rng(0); L=list(r.permutation(L)); L=L[::-1] if os.environ.get("REV") else L
    with Pool(int(os.environ.get("NP","1")),maxtasksperchild=8) as P:
        for i,t in P.imap_unordered(shard,L): print(i,round(t),flush=True)
