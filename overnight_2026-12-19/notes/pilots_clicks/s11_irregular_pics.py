"""16 random 'truly irregular' groups of dolphin-like clicks (n=4..8), marked clicks in cyan."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
def odd(x):
    x=np.array(x); b=np.median(x[x<1.4*x.min()]); q=x/b; return (np.abs(q-np.round(q))>.2*np.round(q).clip(1)).any() or q.max()>3.5
G=pd.read_parquet(OUT+"groups_dolphin.parquet"); G=G[(G.ratio>=1.5)&G.ici.map(odd)&G.n.between(4,8)].sample(16,random_state=4); f,ax=plt.subplots(2,8,figsize=(24,9))
for a,r in zip(ax.flat,G.itertuples()):
    t=r.t0+np.r_[0,np.cumsum(r.ici)]; x=load(r.cid); p=.25*(t[-1]-t[0])+20; s=max(0,int((t[0]-p)*96)); y=x[s:int((t[-1]+p)*96)]; F,T,S=spectrogram(y,96000,nperseg=256,noverlap=256-min(256,max(16,len(y)//900))); S=10*np.log10(S+1e-14)
    a.pcolormesh(T*1000+s/96,F/1000,S,vmin=np.percentile(S,30),vmax=np.percentile(S,99.7),cmap="magma",rasterized=True); a.plot(t,[46]*len(t),"cv",ms=6); a.set_title(f"n={r.n} {t[-1]-t[0]:.0f} ms")
plt.tight_layout(); plt.savefig(IMG+"irregular.png",dpi=65)
