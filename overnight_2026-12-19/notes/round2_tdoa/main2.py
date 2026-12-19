import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from main1 import *
p=pd.read_pickle(O+'con.pkl'); q=con(t[t.good]); bins=[0,.5,1,2,3,4.12,6,8,10,15,40]
print('bins',bins); print('halves raw',np.histogram(h.d,bins)[0],'set',np.histogram(h.dm,bins)[0])
for lo,hi in((0,.6),(.6,1),(1,1.5),(1.5,2.5),(2.5,5),(5,12)):
    k=q[(q.dt>lo)&(q.dt<=hi)]; print('consec dt',lo,hi,len(k),'raw',np.histogram(k.d,bins)[0],'set',np.histogram(k.dm,bins)[0])
G=t[t.good]; r=G.groupby(['i','j']).tau.agg(['size','min','max','std']); r=r[r['size']>=3]; print('clips>=3 whistles',len(r),'range quantiles',(r['max']-r['min']).quantile([.1,.25,.5,.75,.9]).round(2).to_dict())
x=G.drop_duplicates(['cl']).tau.values; rr=abs(x[:,None]-x[None])[np.triu_indices(len(x),1)]; print('different clips',np.histogram(rr,bins)[0]/len(rr))
# overlapping whistles
o=[]
for _,g in G.groupby(['i','j']):
    R=list(g.itertuples())
    for a in range(len(R)):
        for b in range(a+1,len(R)):
            A,B=R[a],R[b]; ovl=min(A.t1,B.t1)-max(A.t0,B.t0)
            if ovl>=.1: o.append((A.i,A.j,A.cl,A.Index,B.Index,abs(A.t0+A.t1-B.t0-B.t1)/2,ovl,abs(A.tau-B.tau),mind(dict(pk=A.pk,pr=A.pr),dict(pk=B.pk,pr=B.pr)),A.tau,B.tau))
o=pd.DataFrame(o,columns='i j cl a b dt ovl d dm ta tb'.split()); o.to_pickle(O+'ovl.pkl'); print('overlapping pairs',len(o),'clusters',o.cl.nunique(),'raw',np.histogram(o.d,bins)[0],'set',np.histogram(o.dm,bins)[0])
for nm,d,m in (('raw',o.d,margin),('set',o.dm,mset)): J=(d>VC*o.dt+m).values; print(nm,'separated by delay',J.sum(),len(J),J.mean().round(3),boot(J,o.cl.values),'clusters',o.cl[J].nunique())
print(q[q.d>VC*q.dt+margin].round(2).to_string()); print(q[(q.d>margin)&(q.dt<1)].round(2).to_string())
