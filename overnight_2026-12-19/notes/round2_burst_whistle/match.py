"""Contour matcher: slide time-normalised log2-pitch templates along the ridge. Uses ONLY the ridge (pitch, its contrast), never burst levels."""
import numpy as np,numba as nb
from scipy.ndimage import median_filter
NP=32; DUR=np.unique(np.round(np.geomspace(50,200,12)).astype(int)); TH=9.
def prep(h,c): return np.log2(np.maximum(h,1000.)).astype("f4"),median_filter((c>TH).astype(np.uint8),5).astype(np.uint8)
@nb.njit(cache=True,fastmath=True)
def scan(L,v,T,DUR,maxd,vmin):
    """best cost per start frame: (cost, template, dur). cost = RMS octave error over voiced samples after a free shift limited to +-maxd octave, plus .05*unvoiced share"""
    n=len(L); K=T.shape[0]; P=T.shape[1]; C=np.full(n,9.,np.float32); KK=np.zeros(n,np.int16); D=np.zeros(n,np.int32); y=np.empty(P,np.float32); w=np.empty(P,np.uint8)
    for s in range(n):
        if not v[s]: continue
        for d in DUR:
            if s+d>=n+3: break
            m=0
            for p in range(P):
                i=min(n-1,s+int(p*d/(P-1)+.5)); w[p]=v[i]; y[p]=L[i]; m+=v[i]
            if m<vmin*P: continue
            for k in range(K):
                a=0.;b=0.
                for p in range(P):
                    if w[p]: e=y[p]-T[k,p]; a+=e; b+=e*e
                a/=m; b/=m; a2=min(maxd,max(-maxd,a)); r=np.sqrt(max(0.,b-2*a2*a+a2*a2))+.05*(1-m/P)
                if r<C[s]: C[s]=r;KK[s]=k;D[s]=d
    return C,KK,D
def onset(L,v,s,g=20):
    "share of the g frames (100 ms) before s that are voiced and lie within .25 octave of the pitch at s; nan if < g/2 frames exist"
    a=max(0,s-g); 
    if s-a<g//2: return np.nan
    return float((v[a:s]&(np.abs(L[a:s]-L[s])<.25)).mean())
def offset(L,v,e,g=20):
    b=min(len(L),e+g); 
    if b-e<g//2: return np.nan
    return float((v[e:b]&(np.abs(L[e:b]-L[min(e,len(L)-1)])<.25)).mean())
def hits(C,D,thr):
    "greedy non-overlapping matches below thr"
    o=[]; C=C.copy()
    while True:
        s=int(C.argmin()); 
        if C[s]>=thr: return o
        o.append((s,int(D[s]),float(C[s]))); e=s+D[s]; C[max(0,s-int(.7*D[s])):int(s+.7*D[s])]=9.
