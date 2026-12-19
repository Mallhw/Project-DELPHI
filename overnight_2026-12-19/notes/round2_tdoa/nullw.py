import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gate import *
import main3
d=pd.read_parquet(O+'index.parquet'); H=d.hyd.str[-1].astype(int).values
for k in (-97,83):
    t=load(k); t=t[H[t.i]*10+H[t.j]==1]; t=merge(t); t['zl']=False; t=main3.clean(t)
    for G in ((8,.3,300),(6,.25,300),(4,.2,200)): print('null',k,G,wok(t,G).sum(),'of',len(t),wok(t,G).mean().round(4))
T=pd.read_pickle(O+'clean.pkl')
for G in ((8,.3,300),(6,.25,300),(4,.2,200)): print('true',G,wok(T,G).mean().round(3),len(T)); w=T[wok(T,G)]; print('  |tau| quantiles',w.tau.abs().quantile([.5,.9,.95,.99]).round(1).tolist())
