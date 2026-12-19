"""Labelled NSW_1 grid by sub-type (44.1 kHz clips as released)."""
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from common import meta; from contours import track
m=meta(); B=pd.read_parquet(EXP+"cache/labelled_bursts.parquet"); q=m[(m.label=="NSW_1")&(m.snr_db>8)]
def get(want):
    o={};i=0
    for s in ("train","validation","test"):
        for f in sorted(glob.glob(CLS+s+"-*.parquet")):
            for b in pq.ParquetFile(f).iter_batches(64,columns=["audio"]):
                c=b.column("audio")
                for j in range(len(c)):
                    if i in want: o[i]=dec(c[j].as_py()["bytes"])
                    i+=1
    return o
if __name__=="__main__":
    r=np.random.default_rng(1); sub=[71,74,76,75,72,78]; pick=[(s,i) for s in sub for i in r.permutation(q.index[q.whistle_type==s])[:6]]; C=get({i for _,i in pick})
    f,a=plt.subplots(6,6,figsize=(20,17))
    for ax,(s,i) in zip(a.flat,pick):
        x,sr=C[i]; ax.specgram(x,NFFT=512,Fs=sr,noverlap=448,cmap="magma",vmin=np.percentile(20*np.log10(np.abs(np.fft.rfft(x))+1e-9),50)-70-40); ax.images[0].set_clim(*np.percentile(ax.images[0].get_array(),[20,99.7])); t=track(x,sr)
        if t["ok"]: ax.plot(t["t"][t["voiced"]],t["hz"][t["voiced"]],"c.",ms=1)
        ax.set_title(f"{s} #{i} nb={B.nb[i]} {len(x)/sr:.2f}s",fontsize=9)
    plt.tight_layout(); plt.savefig(IMG+"v0_nsw1_subtypes.png",dpi=60)
    print(B[B.label=="NSW_1"].groupby("sub").nb.agg(["size",lambda v:(v>0).mean()]))
