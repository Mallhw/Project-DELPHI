"""Check: fast ridge on 44.1 kHz labelled clips and on matched 96 kHz audio against the supplied CREPE f0."""
from common import *; from ridge import *; from v0_nsw1 import get
m=meta(); r=np.random.default_rng(0); I=r.permutation(m.index)[:500]; C=get(set(I)); o=[]
for i in I:
    x,sr=C[i]; h,c=ridge(x,sr,False); t=np.arange(len(h))*STEP; ft,fh,fc=map(np.asarray,(m.f0_time[i],m.f0_hz[i],m.f0_conf[i])); k=(fc>.3)&(np.interp(ft,t,(c>9)*1.)>.5)
    if k.sum()>5: d=np.abs(np.interp(ft,t,h)[k]-fh[k]); o.append((i,np.mean(d<500),np.median(d)))
o=pd.DataFrame(o,columns=["i","a","d"]); print(len(o),o.a.mean(),o.d.median())
