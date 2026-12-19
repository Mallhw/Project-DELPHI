"""Loose click detector: every impulsive peak above 15 kHz, no regularity demanded. usage: s1_peaks.py [shard stride]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from multiprocessing import Pool
from scipy.signal import butter,find_peaks,sosfiltfilt
SOS=butter(4,15000,"hp",fs=96000,output="sos"); B=12   # 0.125 ms bins
fr=np.fft.rfftfreq(96,1/96000); win=np.hanning(96)
def shard(i):
    p=pq.ParquetFile(AUD+FILES[i]); k=-1; P=[];C=[]; RES=reserved()
    for b in p.iter_batches(16,columns=["audio","start_time","year","hydrophone"]):
        for r in b.to_pylist():
            k+=1; cid=i*1000+k
            if cid in RES: continue
            x,sr=sf.read(io.BytesIO(r["audio"]["bytes"]),dtype="float32")
            if x.ndim>1: x=x[:,0]
            if sr!=96000 or len(x)<9600: continue
            h=sosfiltfilt(SOS,x).astype("f4"); e=np.abs(h); n=len(e)//B; e=e[:n*B].reshape(n,B).max(1); m=np.median(e)+1e-9
            pk,q=find_peaks(e,height=8*m,distance=6,prominence=5*m)
            C.append((cid,r["year"],r["hydrophone"],r["start_time"],len(x)/sr,m,np.abs(x).max(),len(pk)))
            if len(pk)==0: continue
            s=np.array([j*B+np.argmax(np.abs(h[j*B:(j+1)*B])) for j in pk]); 
            xx=np.pad(x,48); sp=np.abs(np.fft.rfft(xx[s[:,None]+np.arange(96)]*win,axis=1))**2
            lo=sp[:,(fr>=3000)&(fr<12000)].mean(1); mid=sp[:,(fr>=15000)&(fr<28000)].mean(1); hi=sp[:,(fr>=30000)&(fr<46000)].mean(1)
            P.append(np.c_[np.full(len(s),cid),s,e[pk]/m,10*np.log10(hi/mid+1e-6),10*np.log10(lo/mid+1e-6)].astype("f8"))
    return C,np.concatenate(P)
if __name__=="__main__":
    st=int(sys.argv[1]) if len(sys.argv)>1 else 1
    with Pool(8) as pool: R=pool.map(shard,range(0,len(FILES),st),chunksize=1)
    c=pd.DataFrame([a for r in R for a in r[0]],columns="cid year hyd start dur med peak npk".split()); c.to_parquet(OUT+"clips.parquet")
    P=np.concatenate([r[1] for r in R]); pd.DataFrame({"cid":P[:,0].astype("i4"),"s":P[:,1].astype("i4"),"h":P[:,2].astype("f4"),"hi":P[:,3].astype("f4"),"lo":P[:,4].astype("f4")}).to_parquet(OUT+"peaks.parquet")
    print(len(c),"clips",c.dur.sum()/3600,"h",len(P),"peaks"); print((c.npk/c.dur).describe())
