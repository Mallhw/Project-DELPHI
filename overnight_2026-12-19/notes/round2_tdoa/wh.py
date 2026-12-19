# whistle contour tracing + matched (time-frequency masked) cross-channel delay
import os,numpy as np,pandas as pd
from scipy.fft import rfft,irfft,fft,ifft,next_fast_len
from scipy.ndimage import maximum_filter1d
from scipy.signal import find_peaks
O=os.path.dirname(os.path.abspath(__file__))+'/cache/'
D=pd.read_parquet(O+'index.parquet'); fs=48000; N=1024; HP=240; DF=fs/N; LO,HI=int(3000/DF),int(20000/DF)
w=np.hanning(N+1)[:-1].astype('float32'); MAXL=.022
def ov(i,j,shift=0):                          # shift in 0.4 s steps applied to B (nulls)
    a,b=D.iloc[int(i)],D.iloc[int(j)].copy(); b['start']+=shift*.4; b['end']+=shift*.4; s=round(max(a.start,b.start)/.4)*.4; e=min(a.end,b.end); o=[]
    n=int(round((e-s)*fs))
    for r in (a,b):
        k=int(round((s-round(r.start/.4)*.4)*fs)); m=min(n,r.n-k)
        x=np.fromfile(O+r.file+'.i16','int16',m,offset=2*int(r.off+k)).astype('float32')/r.scale; o.append(x-x.mean())
    m=min(map(len,o)); return o[0][:m],o[1][:m],s
def stft(x):
    x=np.pad(x,(N//2,N)); n=(len(x)-N)//HP+1; return rfft(x[(np.arange(n)*HP)[:,None]+np.arange(N)]*w,axis=1)
def istft_seg(S,f0,fr):                      # inverse of frames f0..f0+len(S) -> signal starting at sample f0*HP-N/2
    y=np.zeros((len(S)-1)*HP+N,'float32'); z=irfft(S,N,axis=1)*w
    for k in range(len(S)): y[k*HP:k*HP+N]+=z[k]
    return y/( (w**2).sum()/HP)
def snr(S):
    L=20*np.log10(abs(S)+1e-9); L-=np.median(L,0); L-=np.maximum(np.median(L[:,LO:HI],1,keepdims=True),0); return L
def trace(L,th=11,minf=30,gap=5):
    done=[];live=[]
    for t in range(len(L)):
        r=L[t,LO:HI]; p=np.flatnonzero((r[1:-1]>=r[:-2])&(r[1:-1]>r[2:])&(r[1:-1]>th))+1; used=set()
        if len(p)>25: p=p[np.argsort(-r[p])[:25]]
        live.sort(key=lambda q:-len(q))
        for q in live:
            tl,fl,_=q[-1]; dt=t-tl
            sl=(q[-1][1]-q[-6][1])/(q[-1][0]-q[-6][0]) if len(q)>6 else 0
            pr=fl+np.clip(sl,-8,8)*dt; c=[k for k in p if k not in used and abs(k-pr)<=4+1.5*dt]
            if c: k=min(c,key=lambda k:abs(k-pr)-.15*r[k]); used.add(k); q.append((t,k,r[k]))
        live2=[]
        for q in live:
            (live2 if t-q[-1][0]<gap else done).append(q)
        live=live2+[[(t,k,r[k])] for k in p if k not in used]
    o=[]
    for q in done+live:
        q=np.array(q,float)
        if len(q)<minf or len(q)<.7*(q[-1,0]-q[0,0]+1): continue
        t=np.arange(q[0,0],q[-1,0]+1); o.append(dict(t=t.astype(int),f=np.interp(t,q[:,0],q[:,1])+LO,snr=q[:,2].mean()))
    o.sort(key=lambda c:-len(c['t'])*c['snr'])
    k=[]                                     # drop harmonics (2x,3x) and duplicates of stronger tracks
    for c in o:
        bad=False
        for g in k:
            tt,ia,ib=np.intersect1d(c['t'],g['t'],return_indices=True)
            if len(tt)<.5*len(c['t']): continue
            ra=np.median(abs(c['f'][ia]-g['f'][ib])); bad|=ra<6
            for h in (2,3,.5,1.5): bad|=np.median(abs(c['f'][ia]/g['f'][ib]/h-1))<.03
        if not bad: k.append(c)
    return sorted(k,key=lambda c:c['t'][0])
def mdelay(SA,SB,t,f,hw=3,sel=None,full=False):
    """delay (ms; >0: later on A than on B, as X*conj(Y)) of contour (t,f) traced on A. sel: boolean subset of frames."""
    pad=int(MAXL*fs/HP)+1; t0=t[0]-pad; T=np.arange(t0,t[-1]+pad+1); nf=len(T); fb=np.arange(SA.shape[1])
    ok=(T>=0)&(T<min(len(SA),len(SB))); ft=np.full(nf,np.nan); fr=f.copy()
    if sel is not None: fr=np.where(sel,f,np.nan)
    ft[t-t0]=fr
    MA=abs(fb[None]-ft[:,None])<=hw; MA=np.where(np.isnan(ft)[:,None],False,MA)
    MB=maximum_filter1d(MA.astype('uint8'),2*pad+1,axis=0)>0   # contour may appear up to 22 ms earlier/later on B
    X=np.zeros((nf,SA.shape[1]),'complex64');Y=X.copy(); X[ok]=SA[T[ok]]*MA[ok]; Y[ok]=SB[T[ok]]*MB[ok]
    x=istft_seg(X,0,0);y=istft_seg(Y,0,0); n=next_fast_len(2*len(x)); G=fft(x,n)*np.conj(fft(y,n)); P=abs(G[:n//2])
    fq=np.arange(n//2)*fs/n; mu=(P*fq).sum()/P.sum(); bw=np.sqrt((P*(fq-mu)**2).sum()/P.sum())
    G[n//2:]=0; U=4; e=abs(ifft(np.r_[G[:n//2],np.zeros(U*n-n//2,'complex64')]))*2*U; m=int(MAXL*fs*U)
    c=np.r_[e[-m:],e[:m+1]]/np.sqrt((x@x)*(y@y)+1e-20); lg=np.arange(-m,m+1)/fs/U*1e3
    p,_=find_peaks(c,distance=int(.25e-3*fs*U)); 
    if not len(p): return None
    p=p[np.argsort(-c[p])][:5]; res=dict(tau=lg[p[0]],r=c[p[0]],r2=c[p[1]]/c[p[0]] if len(p)>1 else 0,bw=bw,z=c[p[0]]/np.median(c),pk=lg[p],pr=c[p])
    if full: res['c']=c;res['lg']=lg
    return res
