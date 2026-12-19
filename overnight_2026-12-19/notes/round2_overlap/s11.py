import sys;sys.path.insert(0,'.')
from lib import *;from det import *
P=pd.read_csv('pairs_auto.csv').astype({'k':int,'nov':int});P['pid']=P.index
k1=pd.read_csv('KEY_do_not_open.csv').merge(pd.read_csv('ratings1.csv'));k1=k1[k1.kind!='C'].rename(columns={'pid':'id'})
k3=pd.read_csv('KEY3_do_not_open.csv').merge(pd.read_csv('ratings3.csv'));k3=k3[k3.kind!='syn']
a=pd.concat([k1[['id','rating']],k3[['id','rating']]]).drop_duplicates('id').merge(P,left_on='id',right_on='pid')
for t in(.3,.1):
  b=a[a.ov>t];print(t,'examined',b.groupby(['same','auto']).rating.agg(n='size',two=lambda r:(r=='2').sum()).to_string())
  b=P[P.ov>t];print(b.groupby(['same','auto']).size().to_dict())
a[a.rating=='2'][['pid','recording','ta','tb','lag','ov','auto','two_s']].to_csv('two_track_pairs.csv',index=False)
# similarity: second (shorter) track against the best-lag match with the other track, lag -1.2..1.2 s
def sim(x,s0,s1):
    c,_,TT,pr=count(x,s0,s1);n,u,v=max(pr);U,V=sorted((TT[u],TT[v]),key=len);b=(9e9,0)
    for L in range(-200,201):
        g,_=interp(V,U[:,0]+L);q=~np.isnan(g)
        if q.sum()>=.7*len(U): b=min(b,(np.median(abs(g-U[:,1])[q]),L*DT))
    return b[0],b[1],len(U)*DT
for p in a[(a.rating=='2')&a.same].pid:
    r=P.loc[p];
    try: print(p,r.ta,round(r.lag,2),'medHz %.0f bestlag %.2f s len %.2f'%sim(stitch(r),r.k/SR,(r.k+r.nov)/SR))
    except Exception as e: print(p,e)
