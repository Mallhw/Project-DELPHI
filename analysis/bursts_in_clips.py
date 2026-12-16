"""Burst just before each labelled whistle, by type. python analysis/bursts_in_clips.py <data folder>"""
import sys
from common import *
import soundfile as sf
from scipy import signal
from concurrent.futures import ThreadPoolExecutor
DATA=Path(sys.argv[1]);G=DATA/"spectrograms";P={p.stem.split("_")[-1]:p for p in G.glob("*/*/*.wav")}
def burst(i):
    y,sr=sf.read(P[i],dtype="float32");f,t,S=signal.spectrogram(y,sr,nperseg=512,noverlap=512-220)
    L=10*np.log10(S+1e-14);b=(f>3000)&(f<21500);L=L[b]-np.percentile(L[b],25,axis=1,keepdims=True)
    e=np.median(L,0)                       # median over pitch: a whistle touches few bins, a burst touches nearly all
    on=e>7;o=[];s=None
    for k,v in enumerate(np.append(on,False)):
        if v and s is None:s=k
        if not v and s is not None:
            if (k-s)*220/sr>=.05:o.append((s*220/sr,k*220/sr))
            s=None
    return i,len(y)/sr,o
w=whistles()
with ThreadPoolExecutor(4) as e:R=list(e.map(burst,w.whistle_id))
w["bl"]=[r[2] for r in R];w["nb"]=w.bl.map(len);w["bt"]=w.bl.map(lambda o:sum(b-a for a,b in o))
w[["whistle_id","recording","date","type","subtype","nb","bt","bl"]].to_pickle(DATA/"derived/bursts.pkl")
print(w.groupby("type").agg(n=("nb","size"),any=("nb",lambda v:(v>0).mean()),two=("nb",lambda v:(v>1).mean()),dur=("bt",lambda v:v[v>0].median())).round(3))
print("by recordings: share of NSW_1 recordings with any burst",w[w.type=="NSW_1"].groupby("recording").nb.apply(lambda v:(v>0).mean()).describe().round(2).to_dict())
n=w[w.type=="NSW_1"];print(n.groupby("subtype").agg(n=("nb","size"),any=("nb",lambda v:(v>0).mean())).round(2).T.to_string());print(n.groupby(n.date.dt.to_period("M")).nb.agg(["size",lambda v:(v>0).mean()]).round(2))
# same recordings: burst share in NSW_1 vs Luna/Nikita within recordings having both
for o in ("SW_Luna","SW_Nikita","SW_Neo"):
    r=w[w.type.isin(["NSW_1",o])].assign(b=w.nb>0).groupby(["recording","type"]).b.agg(["mean","size"]).unstack();r=r[(r["size"]>=3).all(axis=1)];print("paired",o,len(r),r["mean"].mean().round(2).to_dict())
