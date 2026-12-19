import sys;sys.path.insert(0,'.')
from lib import *;from det import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
P=pd.read_csv('pairs_auto.csv').astype({'k':int,'nov':int})
F,ax=plt.subplots(5,2,figsize=(19,24))
for a,p in zip(ax.flat,[810,282,806,501,856,486,509,571,497,346]):
    r=P.loc[p];x=stitch(r);f,t,S=spec(x);S=S-np.median(S,1,keepdims=True);t0=w.start_s[r.i]
    a.imshow(S,origin='lower',aspect='auto',extent=[0,t[-1],f[0]/1e3,f[-1]/1e3],cmap='gray_r',vmin=2,vmax=32)
    n=w[(w.recording==r.recording)&(w.end_s>t0)&(w.start_s<t0+t[-1])]
    for h,(q,z) in enumerate(n.iterrows()): a.plot([max(0,z.start_s-t0),min(t[-1],z.end_s-t0)],[5+.5*h]*2,lw=4);a.text(max(0,z.start_s-t0),5.1+.5*h,z.type,fontsize=11,color='b')
    c,_,TT,pr=count(x,r.k/SR,(r.k+r.nov)/SR)
    for _,u,v in pr:
        for q in(u,v): a.plot(TT[q][:,0]*DT,TT[q][:,1]/1e3+.3,'r',lw=1)
    a.set_title(f'{p} {r.ta} lag {r.lag:.2f} ov {r.ov:.2f}')
plt.tight_layout();plt.savefig('look.png',dpi=70)
