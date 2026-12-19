"""Fast re-implementation of the openwhistle-explorer ridge tracker (same logic, numba Viterbi, decimated running median)
plus two burst level curves that do not use the ridge. Works at any sample rate; 5 ms frames."""
import numpy as np, numba as nb
from scipy.ndimage import median_filter,gaussian_filter,uniform_filter1d
import scipy.fft as sft
STEP=.005; FMIN,FMAX=3000.,21500.
@nb.njit(cache=True,fastmath=True)
def vit(E,J,pj):
    T,F=E.shape; back=np.zeros((T,F),np.int16); s=E[0].copy(); n=np.empty(F,np.float32)
    for i in range(1,T):
        for f in range(F):
            b=-1e9;bj=0
            for g in range(max(0,f-J),min(F,f+J+1)):
                v=s[g]-pj*abs(g-f)
                if v>b: b=v;bj=g
            n[f]=b+E[i,f]; back[i,f]=bj
        s[:]=n
    p=np.empty(T,np.int32); p[-1]=s.argmax()
    for i in range(T-1,0,-1): p[i-1]=back[i,p[i]]
    return p
def spec(x,sr,n,T=None):
    "power-dB spectrogram, frames centred on k*5 ms"
    hop=sr*STEP; T=T or int(len(x)/hop)+1; w=np.hanning(n).astype("f4"); X=np.pad(x,n); s=(np.arange(T)*hop).astype(int)+n-n//2
    out=[]
    for a in range(0,T,4000): out.append(20*np.log10(np.abs(sft.rfft(X[s[a:a+4000,None]+np.arange(n)]*w,axis=1))/n+1e-9).astype("f4"))
    return np.fft.rfftfreq(n,1/sr),np.concatenate(out)          # T x F
def contrast(x,sr,detone=True):
    n={96000:2048,44100:1024,48000:1024,192000:4096}[sr]; f,S=spec(x,sr,n); k=(f>=FMIN-1500)&(f<=FMAX+500); f=f[k]; S=gaussian_filter(S[:,k],(1.,.6))
    g=uniform_filter1d(S,5,axis=1)[:,::6]; bg=median_filter(g,size=(1,11),mode="nearest"); j=np.arange(len(f))/6; i0=np.minimum(j.astype(int),bg.shape[1]-2); w=(j-i0).astype("f4")
    C=S-(bg[:,i0]*(1-w)+bg[:,i0+1]*w); k2=(f>=FMIN)&(f<=FMAX); C[:,(f>19800)&(f<20250)]=0
    if detone and len(x)>3*sr: C=C-np.clip(np.percentile(C[::3],70,axis=0),0,None)
    return f[k2],C[:,k2]
def ridge(x,sr,detone=True):
    f,C=contrast(x,sr,detone); df=f[1]-f[0]; p=vit(np.clip(C,0,30).astype("f4"),int(900/df),np.float32(df/100)); T=np.arange(len(p))
    q=np.clip(p,1,len(f)-2); a,b,d=C[T,q-1],C[T,q],C[T,q+1]; den=a-2*b+d; den=np.where(np.abs(den)>1e-6,den,1); de=np.clip(.5*(a-d)/den,-1,1)
    return (f[q]+de*df).astype("f4"),C[T,p].astype("f4")
def levels(x,sr):
    "median dB over 6-18 kHz and over 24-44 kHz (nan if not recorded), 5.3 ms window; narrow tones cannot move a median"
    f,S=spec(x,sr,{96000:512,44100:256,48000:256,192000:1024}[sr]); lo=np.median(S[:,(f>6000)&(f<18000)],1)
    k=(f>24000)&(f<44000); return lo,(np.median(S[:,k],1) if sr>90000 else np.full(len(lo),np.nan,"f4"))
