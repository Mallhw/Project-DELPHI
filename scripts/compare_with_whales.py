"""Dolphin whistles beside sperm whale codas, same axes and same spectrogram settings -> comparison/.

First run exports three dolphin clips from OpenWhistle (needs the classification download):
    python scripts/compare_with_whales.py data/openwhistle/classification/unbalanced
Later runs need only the WAVs in comparison/audio.
"""
import csv, glob, io, json, sys, wave
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.signal import resample_poly, spectrogram
R=Path(__file__).resolve().parent.parent; O=R/"comparison"; A=O/"audio"
def read(p):
    w=wave.open(str(p)); return np.frombuffer(w.readframes(w.getnframes()),"<i2").astype(float),w.getframerate()
def export(src):
    import pyarrow.parquet as pq, soundfile as sf
    rows=list(csv.DictReader(open(R/"data/whistles.csv"))); pick={}
    for t in ("SW_Luna","SW_Neo","SW_Nana"):
        L=[r for r in rows if r["type"]==t]; st=[r["subtype"] for r in L]; top=max(set(st),key=st.count); L=[r for r in L if r["subtype"]==top]; m=np.median([float(r["duration_s"]) for r in L])
        ok=[r for r in L if abs(float(r["duration_s"])/m-1)<.15 and r["snr_db"]]; b=max(ok,key=lambda r:float(r["snr_db"])); pick[b["whistle_id"]]=b
        print(t,"sub-type",top,"n",len(L),"median s",round(m,2),"->",b["whistle_id"],b["recording"],b["duration_s"],"snr",b["snr_db"])
    meta={}
    for f in glob.glob(src+"/*.parquet"):
        for b in pq.ParquetFile(f).iter_batches(64,columns=["name","onset","whistle_name","audio"]):
            for r in b.to_pylist():
                k=next((k for k in pick if k in (r["whistle_name"],r["name"])),None)
                if k and abs(r["onset"]-float(pick[k]["start_s"]))<.01:
                    x,sr=sf.read(io.BytesIO(r["audio"]["bytes"])); x=x if x.ndim==1 else x[:,0]; y=resample_poly(x-x.mean(),48000//np.gcd(48000,sr),sr//np.gcd(48000,sr)); y=y/np.abs(y).max()*.9
                    n=pick[k]["type"][3:].lower(); w=wave.open(str(A/f"{n}.wav"),"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((y*32767).astype("<i2").tobytes()); w.close(); meta[n]=dict(id=k,recording=pick[k]["recording"],start_s=pick[k]["start_s"],source_rate=sr,seconds=round(len(y)/48000,2))
    print(meta); assert len(meta)==3; json.dump(meta,open(O/"dolphin_clips.json","w"),indent=1)
if len(sys.argv)>1: export(sys.argv[1])
CM=LinearSegmentedColormap.from_list("sea",["#f6fafa","#b9dcdc","#4f9fa8","#12606d","#03222a"])
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Helvetica Neue","Arial","DejaVu Sans"],"font.size":12,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#7d8a8c","text.color":"#12262a","axes.labelcolor":"#3c4d50","xtick.color":"#3c4d50","ytick.color":"#3c4d50"})
P=[("luna","Luna-type whistle"),("1395","1+1+3 coda, a vowel"),("neo","Neo-type whistle"),("1239","1+1+3 coda, i vowel"),("nana","Nana-type whistle"),("1278","5R1 coda, a vowel")]
fig,ax=plt.subplots(3,2,figsize=(12,9.5),sharex=True,sharey=True,layout="constrained")
for a,(k,t) in zip(ax.flat,P):
    x,sr=read(A/f"{k}.wav"); f,tt,S=spectrogram(x,sr,window="hann",nperseg=512,noverlap=448,nfft=1024); d=10*np.log10(S+1e-9); im=a.pcolormesh(tt,f/1000,d-d.max(),cmap=CM,vmin=-45,vmax=0,shading="auto",rasterized=True)
    a.set_title(t,loc="left",fontweight="bold",fontsize=14); a.set_ylim(0,22); a.set_xlim(0,1.7); a.set_yticks([0,5,10,15,20])
fig.get_layout_engine().set(rect=(0,0,1,.95)); fig.text(.06,.965,"Bottlenose dolphins",fontsize=18,fontweight="bold"); fig.text(.53,.965,"Sperm whale",fontsize=18,fontweight="bold")
fig.supylabel("Pitch (kHz)",fontsize=13,color="#3c4d50"); fig.supxlabel("Seconds",fontsize=13,color="#3c4d50")
fig.savefig(O/"dolphins_vs_whale.png",dpi=140,facecolor="white")
