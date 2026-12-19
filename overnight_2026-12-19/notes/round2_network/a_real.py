import sys; sys.path.insert(0,sys.argv[1])
from core import *; import time,pickle
d=load(); t=d.t.to_numpy(); print('joined whistles',len(d),'recs',d.rec.nunique(),'dates',d.day.nunique()); print(dict(zip(SHORT,np.bincount(t,minlength=10))))
S=Data(d); C=count(t,S.f,K); print('transitions',C.sum(),'cross',C[OFF].sum()); print(pd.DataFrame(C,SHORT,SHORT).to_string())
out={}
for n in NULLS:
    t0=time.time(); R=S.null(t,n,nperm=20000,sd=1); q=bh(R['p'],OFF); out[n]={k:v for k,v in R.items() if k!='keep'}; out[n]['q']=q
    L=[f"{SHORT[a]}>{SHORT[b]}({R['obs'][a,b]}/{R['mean'][a,b]:.0f})" for a,b in zip(*np.where((q<.05)&OFF))]
    print(f"\n{n:13s} {time.time()-t0:.0f}s crossNull {R['mean'][OFF].sum():.0f}  BH links {len(L)}  p<.05 {((R['p']<.05)&OFF).sum()} :",' '.join(L))
pickle.dump(out,open(sys.argv[1]+'/real.pkl','wb'))
