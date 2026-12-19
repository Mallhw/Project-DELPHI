"""Pulse timing inside a burst. Band 5-21 kHz so that 44.1 and 96 kHz audio are treated alike."""
import numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks
from scipy.ndimage import gaussian_filter1d,maximum_filter1d,median_filter
def env(x,sr,lo=5000,hi=21000):
    h=sosfiltfilt(butter(4,[lo,hi],"bp",fs=sr,output="sos"),x); e=gaussian_filter1d(h.astype("f8")**2,sr*1e-4); f=10000; t=np.arange(int(len(x)/sr*f))/f; return np.interp(t,np.arange(len(x))/sr,e),f   # 0.1 ms grid
def pulses(e,f,mind=1.6):
    "pulse times (s): peaks of sqrt energy at least mind ms apart, > 30% of the running 30 ms maximum and > 3x median"
    a=np.sqrt(e); m=maximum_filter1d(a,int(.03*f)); pk,_=find_peaks(a,distance=int(mind*1e-3*f),prominence=.25*np.median(m)); k=a[pk]>np.maximum(.3*m[pk],2*np.median(a)*0+0); return pk[k]/f
def measure(x,sr,a,b):
    e,f=env(x[max(0,int(a*sr)):int(b*sr)],sr); 
    if len(e)<400: return None
    t=pulses(e,f); g=np.diff(t)*1000
    q=np.sqrt(e); q=gaussian_filter1d(q-q.mean(),2); n=2**(int(np.log2(len(q)))+2); ac=np.fft.irfft(np.abs(np.fft.rfft(q,n))**2)[:200]; ac=ac/ac[0]
    L=np.arange(200)/f*1000; k=(L>=1.6)&(L<=15); j=int(np.flatnonzero(k)[ac[k].argmax()])
    return dict(n=len(t),dur=(b-a)*1000,ipi=np.median(g) if len(g)>3 else np.nan,cv=(np.percentile(g,75)-np.percentile(g,25))/np.median(g) if len(g)>5 else np.nan,rate=len(t)/(b-a),acf_ms=L[j],acf=ac[j],
      ipi_first=np.median(g[:len(g)//3]) if len(g)>8 else np.nan,ipi_last=np.median(g[-(len(g)//3):]) if len(g)>8 else np.nan,peak_rate=1000/np.percentile(g,10) if len(g)>8 else np.nan)
def synth(rate,dur=.17,sr=44100,jit=.15,echo=1.0,eg=.6,snr=15,seed=0,tail=0.):
    r=np.random.default_rng(seed); n=int((dur+.02)*sr); x=np.zeros(n); t=.005
    while t<dur:
        A=r.lognormal(0,.3)
        for d,g in ((0,1),(echo*1e-3,eg),(2.7e-3,eg*tail)):
            i=int((t+d)*sr)
            if i<n-20: x[i:i+6]+=A*g*np.array([.3,-.8,1,-.8,.4,-.1])
        t+=max(.3/rate,(1+jit*r.normal())/rate)
    return x+r.normal(size=n)*x.std()/10**(snr/20),sr
if __name__=="__main__":
    print("synthetic check: true rate -> median measured rate from intervals, count, acf | echo 1 ms; echo 1+2.7 ms")
    for R in (100,150,200,300,400,480,550):
        o=[]
        for tail in (0,1):
            for snr in (15,3):
                M=[measure(*synth(R,seed=s,tail=tail,snr=snr),.0,.18) for s in range(40)]; o+=[round(1000/np.median([m["ipi"] for m in M])),round(np.median([m["rate"] for m in M]))*1,round(1000/np.median([m["acf_ms"] for m in M]))]
        print(R,o)
