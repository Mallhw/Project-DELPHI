"""Simultaneous pitch-track counter. Parameters fixed on synthetic mixtures (s4)."""
import numpy as np
from scipy.signal import stft
from scipy.ndimage import median_filter,uniform_filter1d
SR=44100;HOP=256;NF=1024;DT=HOP/SR
def spec(x):
    f,t,Z=stft(np.asarray(x,float),SR,nperseg=NF,noverlap=NF-HOP,boundary='zeros',padded=True)
    k=(f>=4500)&(f<=21000);S=20*np.log10(np.abs(Z[k])+1e-3);return f[k],t,S
def tracks(x,thr=9.,minlen=10):
    f,t,S=spec(x);S0=S
    N=S-np.median(S,0,keepdims=True)              # removes clicks / broadband bursts
    # background from lower quantile along time so steady whistles survive
    N=N-np.percentile(N,30,axis=1,keepdims=True)
    bg=median_filter(N,(25,1));P=N-bg
    df=f[1]-f[0];nt=S.shape[1];act=[];done=[]
    for j in range(nt):
        c=P[:,j];pk=np.where((c[1:-1]>c[:-2])&(c[1:-1]>=c[2:])&(c[1:-1]>thr))[0]+1
        # strongest within +-200 Hz, at most 12 peaks
        pk=pk[np.argsort(-c[pk])];keep=[]
        for q in pk:
            if all(abs(q-z)>4 for z in keep): keep.append(q)
            if len(keep)==12: break
        cand=[(f[q]+0.0,S0[q,j],c[q]) for q in keep];used=set();pairs=[]
        for a,T in enumerate(act):
            gap=j-T[-1][0];sl=0
            if len(T)>=4: sl=(T[-1][1]-T[-4][1])/(T[-1][0]-T[-4][0])
            pred=T[-1][1]+sl*gap;tol=170+90*gap+0.6*abs(sl)*gap
            for b,cc in enumerate(cand):
                d=abs(cc[0]-pred)
                if d<tol: pairs.append((d/tol+abs(cc[1]-T[-1][2])/40,a,b))
        ua=set()
        for _,a,b in sorted(pairs):
            if a in ua or b in used: continue
            ua.add(a);used.add(b);act[a].append((j,)+cand[b])
        for b,cc in enumerate(cand):
            if b not in used: act.append([(j,)+cc])
        na=[]
        for T in act: (na if j-T[-1][0]<4 else done).append(T)
        act=na
    out=[]
    for T in done+act:
        if len(T)<minlen: continue
        T=np.array(T);
        if len(T)/(T[-1,0]-T[0,0]+1)<.7: continue
        out.append(T)                              # frame, Hz, dB, contrast
    return out
def interp(T,j):
    return np.interp(j,T[:,0],T[:,1],left=np.nan,right=np.nan),np.interp(j,T[:,0],T[:,2],left=np.nan,right=np.nan)
ECH=26 # frames, 150 ms
def explain(A,B,TT):
    """frames where A and B coexist as separate, non-harmonic, non-echo tracks; returns (n, reason)"""
    lo=max(A[0,0],B[0,0]);hi=min(A[-1,0],B[-1,0])
    if hi-lo<7: return np.array([]),'short'
    j=np.arange(lo,hi+1);fa,la=interp(A,j);fb,lb=interp(B,j)
    ok=abs(fa-fb)>250
    r=np.maximum(fa,fb)/np.minimum(fa,fb)
    lw_=np.minimum(fa,fb)
    for q in (2,3,1.5):
        if (abs(r/q-1)<.03).mean()>.6 and np.std(r)<.06*q:
            if q!=1.5: return np.array([]),'harmonic'
            for T in TT:                           # 3:2 is harmonic only if the implied fundamental is present
                g,_=interp(T,j)
                if (abs(g/(lw_/2)-1)<.03).mean()>.4: return np.array([]),'harmonic'
    # echo: at one fixed lag (<=150 ms) the weaker track retraces stronger energy of any other track
    W=A if np.median(la)<np.median(lb) else B
    for W_ in (W,B if W is A else A):
        best=0
        for L in range(1,ECH+1):
            h=np.zeros(len(W_),bool)
            for T in TT:
                if T is W_: continue
                g,l=interp(T,W_[:,0]-L);h|=(abs(g-W_[:,1])<150)&(l>W_[:,2]+(0 if W_ is W else 3))
            best=max(best,h.mean())
        if best>.6: return np.array([]),'echo'
    # pointwise smear: a point where stronger energy sat at the same pitch within the last 150 ms (other track,
    # or the same track 45-150 ms earlier and falling >=80 dB/s = reverberant tail)
    sm=np.zeros(len(j),bool)
    for X in (A,B):
        fw,lw=interp(X,j)
        for T in TT:
            for L in range(8 if T is X else 1,ECH+1):
                g,l=interp(T,j-L);sm|=(abs(g-fw)<120)&(l>lw+(max(4,80*L*DT) if T is X else 1 if X is W else 4))
    # flat decaying tail of either track = reverberation
    for T in (A,B):
        ft,lt=interp(T,j);pk=np.percentile(T[:,2],90)
        ok&=~(lt<pk-18)
    n=(ok&~sm)
    return j[n],'two'
def count(x,s0,s1,thr=9.,minc=10,minlen=10):
    """confirmed seconds of two separate tracks inside [s0,s1] s"""
    TT=tracks(x,thr,minlen);a=s0/DT;b=s1/DT;fr=set();why=[];pr=[]
    for p in range(len(TT)):
        for q in range(p):
            A,B=TT[p],TT[q]
            if np.median(A[:,3])<minc or np.median(B[:,3])<minc: continue
            n,wy=explain(A,B,TT);n=[z for z in n if a<=z<=b]
            why.append(wy)
            if len(n)>=8: fr|=set(n);pr.append((len(n),p,q))
    return len(fr)*DT,why,TT,pr
