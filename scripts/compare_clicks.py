"""Dolphin click train and burst pulse beside a sperm whale coda, at two zoom levels -> comparison/clicks_vs_whale.png.

First run:  python scripts/compare_clicks.py <pretraining folder> <whale DSWP folder>
Later runs need only comparison/audio/{train,burst,coda96}.wav (96 kHz)."""
import io, sys, wave
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.signal import butter, find_peaks, resample_poly, sosfilt, spectrogram, welch
O=Path(__file__).resolve().parent.parent/"comparison"; A=O/"audio"
def save(n,x,sr):
    y=x-x.mean(); y=y/np.abs(y).max()*.9; w=wave.open(str(A/n),"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y*32767).astype("<i2").tobytes()); w.close()
def read(n):
    w=wave.open(str(A/n)); return np.frombuffer(w.readframes(w.getnframes()),"<i2")/32768.,w.getframerate()
if len(sys.argv)>2:
    import pyarrow.parquet as pq, soundfile as sf
    for n,f,row,s,e in (("train","train-00098-of-00142.parquet",123,10.7,12.4),("burst","train-00014-of-00142.parquet",157,5.1,6.2)):
        r=pq.read_table(f"{sys.argv[1]}/data/{f}").slice(row,1).to_pylist()[0]; x,sr=sf.read(io.BytesIO(r["audio"]["bytes"])); assert sr==96000; x=sosfilt(butter(2,1000,"hp",fs=sr,output="sos"),x)[int(s*sr):int(e*sr)]; save(n+".wav",x,sr); save(n+"_play.wav",resample_poly(x,1,2),48000)
    x,sr=sf.read(f"{sys.argv[2]}/1395.wav"); y=resample_poly(x[:,0],4,5); k=np.argmax(np.abs(y)>.2*np.abs(y).max()); y=y[max(0,k-int(.12*96000)):][:int(1.7*96000)]; save("coda96.wav",y,96000)
CM=LinearSegmentedColormap.from_list("sea",["#f6fafa","#b9dcdc","#4f9fa8","#12606d","#03222a"])
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Helvetica Neue","Arial","DejaVu Sans"],"font.size":12,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#7d8a8c","text.color":"#12262a","axes.labelcolor":"#3c4d50","xtick.color":"#3c4d50","ytick.color":"#3c4d50"})
P=[("train","Dolphin click train"),("burst","Dolphin burst pulse"),("coda96","Sperm whale coda (1+1+3)")]
fig,ax=plt.subplots(3,2,figsize=(12,9.5),sharey=True,sharex="col",layout="constrained",gridspec_kw=dict(width_ratios=[1.25,1]))
for (a,b),(n,t) in zip(ax,P):
    x,sr=read(n+".wav"); e=np.abs(sosfilt(butter(4,15000 if n!="coda96" else 2000,"hp",fs=sr,output="sos"),x)); h=sr//4000; v=e[:len(e)//h*h].reshape(-1,h).max(1); d=6 if n=="burst" else 60
    pk,_=find_peaks(v,height=.2*v.max(),distance=d); g=np.diff(pk)/4; q=v[pk].argmax() if n!="burst" else len(pk)//2; c=pk[q]/4000
    f,p=welch(np.concatenate([x[max(0,k*h-48):k*h+144] for k in pk]),sr,nperseg=192); print(n,"clicks",len(pk),"median gap ms",np.median(g).round(2),"range",g.min(),g.max(),"| peak kHz",f[2:][p[2:].argmax()]/1000,"| energy above 24 kHz",(p[f>24000].sum()/p[f>1000].sum()).round(2))
    for z,(w,hp,lo,hi) in zip((a,b),((512,64,0,len(x)/sr),(96,4,c-.004,c+.026))):
        y=x[max(0,int((lo-.002)*sr)):int((hi+.002)*sr)]; t0=max(0,int((lo-.002)*sr))/sr; f,tt,S=spectrogram(y,sr,window="hann",nperseg=w,noverlap=w-hp,nfft=1024); D=10*np.log10(S+1e-13)
        z.pcolormesh(tt+t0 if z is a else (tt+t0-c)*1000,f/1000,D-D.max(),cmap=CM,vmin=-40,vmax=0,shading="auto",rasterized=True)
    a.set_title(t,loc="left",fontweight="bold",fontsize=14); b.set_title("Zoomed in",loc="left",fontsize=13); a.set_xlim(0,1.7); b.set_xlim(-4,26); a.set_ylim(0,48)
ax[2,0].set_xlabel("Seconds"); ax[2,1].set_xlabel("Milliseconds"); ax[1,0].set_ylabel("Pitch (kHz)",fontsize=13)
fig.savefig(O/"clicks_vs_whale.png",dpi=140,facecolor="white")
