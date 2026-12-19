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
def feat_S(k): return feat(k).S.values
