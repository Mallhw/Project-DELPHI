"""Find each labelled 44.1 kHz whistle inside the 96 kHz pretraining clips of the same year by waveform correlation.
Band 4-18 kHz, both at 44.1 kHz; peak normalised correlation and position. Gives labels wide-band audio and true surroundings."""
from common import *
from multiprocessing import Pool
from scipy.signal import resample_poly,butter,sosfiltfilt,fftconvolve
SOS=butter(4,[4000,18000],"bp",fs=44100,output="sos")
def ncc(X,c):
    c=c-c.mean(); r=fftconvolve(X,c[::-1],mode="valid"); e=np.cumsum(np.r_[0,X.astype("f8")**2]); n=np.sqrt(np.maximum(e[len(c):]-e[:-len(c)],1e-12)*(c**2).sum()); q=r/n; i=int(np.abs(q).argmax()); return abs(q[i]),i/44100
def job(a):
    cid,x,q=a; X=sosfiltfilt(SOS,resample_poly(x,147,320)).astype("f4"); o=[]
    for i,c in q:
        if len(c)<len(X): o.append((i,cid)+ncc(X,sosfiltfilt(SOS,c).astype("f4")))
        else: o.append((i,cid)+ncc(sosfiltfilt(SOS,c).astype("f4"),X)+()) if len(X)>4410 else None
    return o
if __name__=="__main__":
    from common import *
    d=index(); m=meta(); m["year"]=m.name.str.extract(r"(20\d\d)")[0].astype(float); print(m.name.sample(5,random_state=1).tolist(), m.year.isna().sum())
    m.loc[m.year.isna(),"year"]=2000+m.name[m.year.isna()].str.extract(r"-(\d\d)-\d{4}")[0].astype(float); print(m.year.value_counts(dropna=False))
    clips={}; i=0
    for s in ("train","validation","test"):
        for f in sorted(glob.glob(CLS+s+"-*.parquet")):
            for b in pq.ParquetFile(f).iter_batches(64,columns=["audio"]):
                for a in b.column("audio").to_pylist(): clips[i]=dec(a["bytes"])[0]; i+=1
    e=d[d.year<=2020]; print(len(e),"clips 2019-20")
    def gen():
        for sh,g in e.groupby(e.cid//1000):
            W=g.set_index("cid")
            for cid,x,sr in iter_shard(sh,set(g.cid)):
                r=W.loc[cid]; h=m[(m.year==r.year)&(m.onset>=r.start_time-1.5)&(m.offset<=r.end_time+1.5)]
                if len(h): yield cid,x,[(i,clips[i]) for i in h.index]
    with Pool(6) as p: R=sum(p.imap_unordered(job,gen(),chunksize=2),[])
    R=pd.DataFrame(R,columns=["i","cid","r","t"]); R=R.merge(d[["cid","start_time","duration"]],on="cid"); R["err"]=R.start_time+R.t-m.onset.loc[R.i].values
    R.to_parquet(OUT+"align_all.parquet"); B=R.sort_values("r").groupby("i").tail(1); print(len(B),"with candidates"); print(B.r.describe(),np.histogram(B.r,np.linspace(0,1,21)))
    print(B[B.r>.8].err.describe(), B[B.r<.4].err.abs().describe())
