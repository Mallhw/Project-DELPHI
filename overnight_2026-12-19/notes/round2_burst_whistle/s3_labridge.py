"""Ridge and burst level curves for the 8,354 labelled 44.1 kHz clips (cut at label onset/offset)."""
from common import *; from ridge import *; from multiprocessing import Pool
def job(a):
    x,sr=a; h,c=ridge(x,sr,False); l,_=levels(x,sr); n=min(len(h),len(l)); return np.stack([h[:n],c[:n]*100,l[:n]*100]).round().astype("i2")
def gen():
    for s in ("train","validation","test"):
        for f in sorted(glob.glob(CLS+s+"-*.parquet")):
            for b in pq.ParquetFile(f).iter_batches(64,columns=["audio"]):
                for a in b.column("audio").to_pylist(): yield dec(a["bytes"])
if __name__=="__main__":
    with Pool(1) as p: np.savez(OUT+"lab.npz",**{str(i):v for i,v in enumerate(p.imap(job,gen(),chunksize=16))})
