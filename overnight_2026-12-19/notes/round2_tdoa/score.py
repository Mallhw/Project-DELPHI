# Time-sweep band-limited cross-correlation: at each 0.4 s grid step only the clips active then are in memory. Resumable blocks.
import sys,os,resource,numpy as np,pandas as pd
from scipy.fft import rfft,ifft
from scipy.ndimage import uniform_filter1d
from multiprocessing import Pool
O=os.path.dirname(os.path.abspath(__file__))+'/cache/'; os.makedirs(O+'blk',exist_ok=True)
d=pd.read_parquet(O+'index.parquet'); fs=48000; W=38400; H=19200
f0,f1=int(3000*W/fs),int(20000*W/fs); NB=f1-f0; M=14000; ER=M*fs/W; ML=int(.1*ER); MS=int(.022*ER)
d['s']=(d.start/.4).round().astype(int); d['e']=d.s+(d.n/H).round().astype(int)
S,E_,Yr,Hy=d.s.values,d.e.values,d.year.values,d.hyd.str[-1].astype(int).values
win=np.hanning(W).astype('float32')
def rd(i,j):
    r=d.iloc[i]; x=np.fromfile(O+r.file+'.i16','int16',W,offset=2*int(r.off+j*H)).astype('float32')/r.scale; return np.pad(x,(0,W-len(x)))
def med(i):
    k=E_[i]-S[i]-1; js=np.unique(np.linspace(0,k-1,min(k,12)).astype(int))
    return uniform_filter1d(np.median([abs(rfft(rd(i,j)*win)[f0:f1]) for j in js],0),200).astype('float32')+1e-9
def block(a):
    b,k=a; fn=f'{O}blk/{k}_{b}.npy'
    if os.path.exists(fn): return 0
    MD={}; out=[]
    def spec(i,j):
        if i not in MD: MD[i]=med(i)
        x=rfft(rd(i,j)*win)[f0:f1]/MD[i]; return (x/np.sqrt((abs(x)**2).sum()+1e-20)).astype('complex64')
    for t in range(b*50,b*50+50):           # grid time of channel A
        for y in (2023,2024):
            act=lambda tt:np.flatnonzero((Yr==y)&(S<=tt)&(tt+2<=E_))
            A=act(t); B=act(t-k)
            A=A[Hy[A]<2]; B=B[Hy[B]>0]
            if not len(A) or not len(B): continue
            X={i:spec(i,t-S[i]) for i in A}; Y={j:(X[j] if k==0 and j in X else spec(j,t-k-S[j])) for j in B}
            P=[(i,j) for i in A for j in B if Hy[j]>Hy[i]]
            for q in range(0,len(P),64):
                p=P[q:q+64]; e=abs(ifft(np.stack([X[i]*np.conj(Y[j]) for i,j in p]),M,axis=1))*M
                L=np.concatenate([e[:,-ML:],e[:,:ML+1]],1); m=L.argmax(1); r=L[np.arange(len(p)),m]
                C=L[:,ML-MS:ML+MS+1]; mc=C.argmax(1); rc=C[np.arange(len(p)),mc]
                out.append(np.c_[np.array(p),np.full(len(p),t),(m-ML)/ER*1e3,r,r/np.sqrt((L**2).mean(1)),(mc-MS)/ER*1e3,rc].astype('float32'))
    np.save(fn,np.concatenate(out) if out else np.zeros((0,8),'float32')); return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9
if __name__=='__main__':
    nb=E_.max()//50+1
    with Pool(1) as P:
        for k in (0,-97,83):
            m=0
            for q,r in enumerate(P.imap_unordered(block,[(b,k) for b in range(nb)])): m=max(m,r)
            R=np.concatenate([np.load(f'{O}blk/{k}_{b}.npy') for b in range(nb)]); np.save(f'{O}win_{k}.npy',R); print(k,len(R),'peak GB/worker',round(m,2),flush=True)
