# compact whitened spectrogram per clip (50 ms x 250 Hz, 3-20 kHz); whole-overlap spectrogram correlation for every candidate pair and 40 time-shifted nulls
import numpy as np,pandas as pd,os,resource
from scipy.fft import rfft
O=os.path.dirname(os.path.abspath(__file__))+'/cache/'
d=pd.read_parquet(O+'index.parquet'); d['s']=(d.start/.4).round().astype(int); d['e']=d.s+(d.n/19200).round().astype(int)
w=np.hanning(1200).astype('float32'); T=8 # frames per 0.4 s
if not os.path.exists(O+'sg.npy'):
    off=np.r_[0,np.cumsum((d.e-d.s).values*T)]; A=np.lib.format.open_memmap(O+'sg.npy','w+','float16',(int(off[-1]),68))
    for i,r in enumerate(d.itertuples()):
        x=np.fromfile(O+r.file+'.i16','int16',r.n,offset=2*r.off).astype('float32'); m=(r.e-r.s)*T; x=np.pad(x,(0,max(0,m*2400+1200-len(x)))); o=[]
        S=np.zeros((m,68),'float32')
        for h in (0,1200):                              # two 25 ms frames averaged -> 50 ms, bins 40 Hz -> max in 250 Hz
            idx=(np.arange(m)*2400+h)[:,None]+np.arange(1200) if m<2000 else None
            for c in range(0,m,1000):
                ii=(np.arange(c,min(m,c+1000))*2400+h)[:,None]+np.arange(1200); P=abs(rfft(x[ii]*w,axis=1))[:,75:75+68*6]; S[c:c+1000]+=P.reshape(len(ii),68,6).max(2)
        S=np.log(S+1e-3); S-=np.median(S,0); S=np.clip(S,0,3); A[off[i]:off[i+1]]=S-S.mean(0)
    A.flush(); np.save(O+'sgoff.npy',off)
off=np.load(O+'sgoff.npy'); A=np.memmap(O+'sg.npy','float16','r',offset=os.path.getsize(O+'sg.npy')-int(off[-1])*136,shape=(int(off[-1]),68)); H=d.hyd.str[-1].astype(int).values
def run(k):
    o=[]
    for y in (2023,2024):
        for a,b in ((0,1),(0,2),(1,2)):
            I=np.flatnonzero((H==a)&(d.year==y)); J=np.flatnonzero((H==b)&(d.year==y)); s2=d.s.values[J]+k; e2=d.e.values[J]+k
            for i in I:
                s,e=d.s[i],d.e[i]; q=np.flatnonzero(np.minimum(e2,e)-np.maximum(s2,s)>=3)
                if not len(q): continue
                Ai=A[off[i]:off[i+1]].astype('float32')
                for z in q:
                    t0=max(s,s2[z]);t1=min(e,e2[z]); X=Ai[(t0-s)*T:(t1-s)*T]; j=J[z]; Y=A[off[j]+(t0-s2[z])*T:off[j]+(t1-s2[z])*T].astype('float32')
                    o.append((i,j,t1-t0,(X*Y).sum()/np.sqrt((X*X).sum()*(Y*Y).sum()+1e-9)))
    return pd.DataFrame(o,columns='i j n c'.split()).assign(k=k)
for k in (0,-97,83,-41,37,-150,61):
    g=run(k); g.to_parquet(f'{O}sgc_{k}.parquet'); z=g.c*np.sqrt(g.n); print(k,len(g),np.quantile(g.c,[.5,.99,.999,.9999]).round(3),{t:int((g.c>t).sum()) for t in (.2,.3,.4,.5)},{t:int((z>t).sum()) for t in (1,1.5,2,3)},flush=True)
print('rss GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9)
