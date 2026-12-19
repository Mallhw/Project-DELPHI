"""Blind picture check: 15 bursts, 15 trains, 15 isolated groups, 15 decoys (random windows of the same lengths in clips with clicks), shuffled."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
rng=np.random.default_rng(5); R=strict(pd.read_parquet(OUT+"runs.parquet")); G=pd.read_parquet(OUT+"groups.parquet"); G=G[(G.shuf==0)&~G.cid.isin(buzz())].copy()
G["t1"]=G.t0+G.ici.map(sum); c=pd.read_parquet(OUT+"clips.parquet").set_index("cid")
print("buzz clips",len(buzz()),"of",len(c),"strict runs",len(R),R.groupby(["yh"]).size().to_dict())
A=[("burst",R[R.gap<15]),("train",R[R.gap>=15]),("group",G)]; K=[]
for k,d in A:
    e=d.sample(15,random_state=1)
    K+=[(k,r.cid,r.t0,r.t1) for r in e.itertuples()]
    for r in d.sample(5,random_state=2).itertuples():
        q=rng.choice(np.setdiff1d(c.index[(c.npk>15)&(c.dur>4)],list(buzz()))); L=r.t1-r.t0; a=rng.uniform(0,max(1,c.dur[q]*1000-L)); K.append(("decoy-"+k,q,a,a+L))
K=[K[i] for i in rng.permutation(len(K))]; pd.DataFrame(K,columns=["kind","cid","t0","t1"]).to_csv(OUT+"picture_key.csv")
for pg in range(5):
    f,ax=plt.subplots(4,6,figsize=(21,13),gridspec_kw={"height_ratios":[3,1,3,1]})
    for j in range(12):
        n=pg*12+j; k,q,a,z=K[n]; x=load(q); L=max((z-a)*1.6,120); m=(a+z)/2; s=max(0,int((m-L/2)*96)); y=x[s:int((m+L/2)*96)]
        r,cc=divmod(j,6); hop=max(16,len(y)//900); F,T,S=spectrogram(y,96000,nperseg=256,noverlap=256-min(hop,256)); S=10*np.log10(S+1e-14); T=T*1000+s/96
        u=ax[2*r,cc]; u.pcolormesh(T,F/1000,S,vmin=np.percentile(S,30),vmax=np.percentile(S,99.7),cmap="magma",rasterized=True); u.plot([a,z],[47,47],c="cyan",lw=4); u.set_title(f"#{n}  {z-a:.0f} ms")
        from scipy.signal import butter,sosfiltfilt
        h=sosfiltfilt(butter(4,15000,"hp",fs=96000,output="sos"),x)[s:s+len(y)]; v=ax[2*r+1,cc]; v.plot(np.arange(len(h))/96+s/96,h,lw=.4); v.set_xlim(T[0],T[-1]); v.axvline(a,c="c");v.axvline(z,c="c"); v.set_yticks([])
    plt.tight_layout(); plt.savefig(IMG+f"check{pg}.png",dpi=75); plt.close()
