import os,numpy as np,pandas as pd,glob
from scipy.signal import spectrogram
H=os.path.dirname(os.path.abspath(__file__));_c={}
def seg(f,r,t0,t1,fr=96000):
    """float audio for clip f,r from t0 to t1 s, zero-filled (nan mask) where missing"""
    if f not in _c:
        if len(_c)>3: _c.pop(next(iter(_c)))
        z=np.load(H+f'/work/seg/{f}.npz');_c[f]={k:z[k] for k in z.files}
    n=int(round((t1-t0)*fr));out=np.full(n,np.nan,'f4');a=int(round(t0*fr))
    for k,x in _c[f].items():
        rr,i=map(int,k.split('_'))
        if rr!=r: continue
        s=max(a,i);e=min(a+n,i+len(x))
        if e>s: out[s-a:e-a]=x[s-i:e-i]/32768
    return out
def spec(x,fr=96000,n=1024,hop=256):
    f,t,S=spectrogram(np.nan_to_num(x),fr,window='hann',nperseg=n,noverlap=n-hop,mode='psd');D=10*np.log10(S+1e-13);return f,t,D
from numba import njit
@njit(cache=True)
def medfreq(D,k):
    """remove local median over +-k bins (nan-free)"""
    nf,nt=D.shape;O=np.empty_like(D)
    for t in range(nt):
        for f in range(nf):
            a=max(0,f-k);b=min(nf,f+k+1);O[f,t]=D[f,t]-np.median(D[a:b,t])
    return O
def prom(x,n=1024,hop=256,fmax=30000):
    f,t,D=spec(x,96000,n,hop);m=f<fmax;P=medfreq(D[m].astype('f4'),round(1400/(96000/n)))
    h=np.median(P,1,keepdims=True);h[h<3]=0;return f[m],t,np.clip(P-h,0,15)  # removes steady tones
@njit(cache=True)
def vit(P,lo,hi,s0,s1):
    """best path, freq step per frame within [s0,s1] bins, start in [lo,hi)"""
    nf,nt=P.shape;C=np.full((nt,nf),-1e9,np.float32);B=np.zeros((nt,nf),np.int32)
    for f in range(lo,hi): C[0,f]=P[f,0]
    for t in range(1,nt):
        for f in range(nf):
            for s in range(s0,s1+1):
                g=f-s
                if 0<=g<nf and C[t-1,g]>C[t,f]-P[f,t] and C[t-1,g]+P[f,t]>C[t,f]: C[t,f]=C[t-1,g]+P[f,t];B[t,f]=g
    path=np.empty(nt,np.int64);path[-1]=np.argmax(C[-1]);m=C[-1,path[-1]]/nt
    for t in range(nt-1,0,-1): path[t-1]=B[t,path[t]]
    return m,path
