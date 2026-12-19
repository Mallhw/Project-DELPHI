import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from scipy.spatial.distance import cdist
def odd(x):
    x=np.array(x); b=np.median(x[x<1.4*x.min()]); q=x/b; return (np.abs(q-np.round(q))>.2*np.round(q).clip(1)).any() or q.max()>3.5
G=pd.read_parquet(OUT+"groups_dolphin.parquet"); G=G[(G.ratio>=1.5)&G.ici.map(odd)]; G["h2"]=half(G.cid)
for n in (5,6,7,8):
    e=G[G.n==n].reset_index(drop=True); L=np.log(np.array(e.ici.tolist())); D=cdist(L,L)/np.sqrt(n-1)
    for i,j in np.argwhere(D<.1):
        if i<j and e.h2[i]!=e.h2[j]: print(n,e.cid[i],e.cid[j],np.round(e.ici[i],0),np.round(e.ici[j],0))
