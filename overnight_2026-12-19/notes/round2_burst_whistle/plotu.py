from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ridge import spec
def sg(ax,x,sr,t0=0,fmax=22000,n=512):
    n=int(n*sr/44100)//2*2; hop=int(sr*.0025); w=np.hanning(n); X=np.pad(x,n//2); k=np.arange(0,len(x),hop); S=20*np.log10(np.abs(np.fft.rfft(X[k[:,None]+np.arange(n)]*w,axis=1))+1e-9).T; f=np.fft.rfftfreq(n,1/sr); S=S[f<=fmax]
    ax.imshow(S,origin="lower",aspect="auto",extent=(t0,t0+len(x)/sr,0,fmax/1000),cmap="magma",vmin=np.percentile(S,15),vmax=np.percentile(S,99.6))
