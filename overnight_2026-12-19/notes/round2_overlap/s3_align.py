import numpy as np,pandas as pd
w=pd.read_csv('index.csv');A=np.memmap('all.i16','int16','r');p=pd.read_csv('pairs.csv');p=p[p.ov>.1].astype({'k':int,'nov':int})
R=[]
for r in p.itertuples():
    a,b=w.loc[r.i],w.loc[r.j];u=np.array(A[a.pos+r.k:a.pos+r.k+r.nov],float);v=np.array(A[b.pos:b.pos+r.nov],float)
    U=np.fft.rfft(u*np.hanning(len(u)));V=np.fft.rfft(v*np.hanning(len(u)));f=np.fft.rfftfreq(len(u))
    nrm=np.sqrt((abs(U)**2).sum()*(abs(V)**2).sum());X=U*V.conj()
    R.append(max((X*np.exp(-2j*np.pi*f*d)).real.sum()/nrm for d in np.linspace(-1,1,81)))
R=np.array(R);print(np.percentile(R,[0,1,5,50]),(R>.99).mean(),(R>.999).mean())
