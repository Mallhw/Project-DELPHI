# confirm simultaneous pairs: whole-overlap spectrogram correlation (zs) + share of GCC windows whose free (+-100 ms) peak falls inside +-22 ms (bs). Threshold from shifted nulls.
import numpy as np,os,pandas as pd,sys
from scipy.stats import binom
O=os.path.dirname(os.path.abspath(__file__))+'/cache/'
d=pd.read_parquet(O+'index.parquet'); H=d.hyd.str[-1].astype(int).values
def feat(k):
    R=np.load(f'{O}win_{k}.npy'); key=R[:,0].astype(np.int64)*20000+R[:,1].astype(np.int64); u,inv=np.unique(key,return_inverse=True); n=np.bincount(inv); K=np.bincount(inv,abs(R[:,3])<22)
    z0=np.bincount(inv,abs(R[:,6])<.06)/n; rm=np.bincount(inv,R[:,7])/n
    del R; g=pd.DataFrame(dict(i=u//20000,j=u%20000,nw=n,K=K,zero=z0,rm=rm)); g['bs']=-binom.logsf(K-1,n,.225)/np.log(10)
    s=pd.read_parquet(f'{O}sgc_{k}.parquet'); s['zs']=s.c*np.sqrt(s.n); s=s.merge(g,on=['i','j'],how='left').fillna({'bs':0}); s['S']=s.zs+.35*np.minimum(s.bs,12); return s
t=feat(0); nl=[feat(k) for k in (-97,83) if os.path.exists(f'{O}win_{k}.npy')]
print('null sets',len(nl))
for c in (1,1.5,1.75,2,2.25,2.5,3,3.5,4): print(c,(t.S>c).sum(),[int((q.S>c).sum()) for q in nl],'hours',round(t.n[t.S>c].sum()*.4/3600,3),'null h',[round(q.n[q.S>c].sum()*.4/3600,3) for q in nl])
thr=next(c for c in np.arange(1.5,5,.05) if np.mean([(q.S>c).sum() for q in nl])<=.02*(t.S>c).sum())
a=t[t.S>thr].copy(); a['hh']=H[a.i]*10+H[a.j]; a['y']=d.year.values[a.i]
for v in ('start','end'): a['d'+v]=(d[v].values[a.i]-d[v].values[a.j]).round(1)
print('threshold',round(thr,2),'pairs',len(a),'hours',a.n.sum()*.4/3600,'null',[int((q.S>thr).sum()) for q in nl]); print(a.groupby(['y','hh']).n.agg(['size','sum']))
print('identical start+end',((a.dstart==0)&(a.dend==0)).sum(),'one edge same',(((a.dstart==0)|(a.dend==0))).sum(),'zero-lag (crosstalk) pairs',(a.zero>.3).sum(), a[a.zero>.3].n.sum()*.4/3600)
# partner conflicts: same clip matched to two mutually overlapping clips of one channel is impossible
c=0
for x,yy in (('i','j'),('j','i')):
    for _,q in a.groupby(x):
        if len(q)<2: continue
        e=d.iloc[q[yy]]
        for m in range(len(q)):
            for n in range(m): c+= (H[q[yy].iloc[m]]==H[q[yy].iloc[n]]) and min(e.end.iloc[m],e.end.iloc[n])-max(e.start.iloc[m],e.start.iloc[n])>.5
print('partner conflicts',c)
a.to_parquet(O+'confirmed.parquet'); np.save(O+'S_hist.npy',np.array([np.histogram(q.S,np.arange(-3,25,.25))[0] for q in [t]+nl]))
