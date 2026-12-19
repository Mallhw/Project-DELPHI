import sys;sys.path.insert(0,'.')
from lib import *;from det import *
from concurrent.futures import ProcessPoolExecutor
P=pairs();P=P[P.ov>.1].reset_index(drop=True)
def job(q):
    r=P.loc[q];x=stitch(r);c,why,TT,pr=count(x,r.k/SR,(r.k+r.nov)/SR);return c,('echo' in why)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex: R=list(ex.map(job,range(len(P)),chunksize=10))
    P[['two_s','echo']]=R;P['pid']=P.index;P['auto']=P.two_s.astype(float)>=.08;P.to_csv('pairs_auto.csv',index=False)
    for t in(.1,.3): print(t,P[P.ov>t].groupby('same').auto.agg(['sum','size','mean']))
    k=pd.read_csv('KEY_do_not_open.csv').merge(pd.read_csv('ratings1.csv'));print(pd.crosstab(k.kind,k.rating),'\noutside',k[k.outside==1].kind.tolist())
    k2=pd.read_csv('KEY2_do_not_open.csv').merge(pd.read_csv('ratings2.csv')).merge(k,on='panel',suffixes=('2','1'));print(pd.crosstab(k2.rating1,k2.rating2))
    from sklearn.metrics import cohen_kappa_score as ck;print(ck(k2.rating1,k2.rating2))
    m=k[k.kind!='C'].merge(P,on='pid');print(pd.crosstab([m.same,m.rating],m.auto))
