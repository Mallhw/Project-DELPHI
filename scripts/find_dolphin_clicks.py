"""Find regular click trains and burst pulses in the unlabelled 96 kHz OpenWhistle audio.

    python scripts/find_dolphin_clicks.py <pretraining folder> <out.csv> [number of shards]
A run = consecutive sharp peaks above 15 kHz whose spacing and loudness change smoothly. Control: the same peaks with
their gaps shuffled, which keeps how many clicks there are but destroys any train."""
import glob, io, sys
from multiprocessing import Pool
import numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf
from scipy.signal import butter, find_peaks, sosfilt
SOS=butter(4,15000,"hp",fs=96000,output="sos"); B=24   # 0.25 ms bins
def runs(t,h,nmin):
    g=np.diff(t); out=[]; i=0
    if len(g)<nmin: return out
    ok=(np.maximum(g[1:],g[:-1])/np.minimum(g[1:],g[:-1])<1.3)&(np.maximum(h[2:],h[1:-1])/np.minimum(h[2:],h[1:-1])<2)&(g[1:]<.2)
    e=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0])).reshape(-1,2)
    return [(a,b+1) for a,b in e if b-a+2>=nmin]      # peak indexes a..b+1
def shard(f):
    rng=np.random.default_rng(0); R=[]
    p=pq.ParquetFile(f); k=0
    for b in p.iter_batches(16):
        for r in b.to_pylist():
            x,sr=sf.read(io.BytesIO(r["audio"]["bytes"])); k+=1
            if sr!=96000: continue
            e=np.abs(sosfilt(SOS,x)); e=e[:len(e)//B*B].reshape(-1,B).max(1); m=np.median(e)+1e-9; pk,_=find_peaks(e,height=6*m,distance=6)
            if len(pk)<12: continue
            t=pk*.00025; h=e[pk]/m; gs=rng.permutation(np.diff(t)); ts=np.r_[t[0],t[0]+np.cumsum(gs)]
            for kind,tt in (("real",t),("shuffled",ts)):
                for a,z in runs(tt,h,12):
                    g=np.diff(tt[a:z+1]); R.append((kind,f.split("/")[-1],k-1,r["year"],r["hydrophone"],tt[a],tt[z],z-a+1,np.median(g)*1000,np.median(h[a:z+1]),len(x)/sr))
    return R
if __name__=="__main__":
    F=sorted(glob.glob(sys.argv[1]+"/data/*.parquet")); n=int(sys.argv[3]) if len(sys.argv)>3 else 24; F=F[::max(1,len(F)//n)][:n]
    with Pool(10) as p: R=pd.DataFrame([r for s in p.imap_unordered(shard,F) for r in s],columns="kind file row year hydrophone start end clicks gap_ms snr clip_s".split())
    R["group"]=np.where(R.gap_ms<10,"burst pulse",np.where(R.gap_ms<200,"click train","")); print("shards",len(F)); print(R.groupby(["group","kind"]).agg(runs=("clicks","size"),longest=("clicks","max")).to_string())
    R[R.kind=="real"].drop(columns="kind").sort_values(["group","clicks"],ascending=False).to_csv(sys.argv[2],index=False)
    for g,d in R[R.kind=="real"].groupby("group"): print(g); print(d.assign(s=d.clicks.clip(upper=60)*np.log(d.snr)).sort_values("s",ascending=False).head(14).round(3).to_string())
