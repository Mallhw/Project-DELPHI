import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gate import *
D=pd.read_parquet(O+'index.parquet'); rng=np.random.default_rng(0); GATE=(8,.3,300)
c=pd.read_parquet(O+'confirmed.parquet'); c=c[c.hh==1].sort_values('S',ascending=False)
# drop partner conflicts (keep higher S)
keep=[];
for r in c.itertuples():
    bad=False
    for q in keep:
        for a,b in ((r.i,q.i),(r.j,q.j)):
            if a==b:
                u,v=(r.j,q.j) if a==r.i and r.i==q.i else (r.i,q.i)
                if min(D.end[u],D.end[v])-max(D.start[u],D.start[v])>.5: bad=True
    if not bad: keep.append(r)
c=pd.DataFrame(keep).drop(columns='Index').sort_values(['i','j']).reset_index(drop=True)
cl=[0]
for a,b in zip(c.index[:-1],c.index[1:]): cl.append(cl[-1]+int(abs(c.i[b]-c.i[a])>5 or abs(c.j[b]-c.j[a])>5 or c.y[a]!=c.y[b]))
c['cl']=cl; c.to_parquet(O+'final01.parquet')
t=pd.read_pickle(O+'wh.pkl').merge(c[['i','j','cl']],on=['i','j']); t=t.sort_values(['i','j','t0']).reset_index(drop=True); t['good']=wok(t,GATE)&~t.zl; t.to_pickle(O+'wh2.pkl')
def boot(x,cl,n=2000,f=np.mean):
    u=np.unique(cl); ix=[np.flatnonzero(cl==k) for k in u]; s=np.array([x[k].sum() for k in ix]); m=np.array([len(k) for k in ix]); p=rng.integers(0,len(u),(n,len(u))); v=s[p].sum(1)/m[p].sum(1); return np.quantile(v,[.025,.975]).round(4)
h=halves(t[~t.zl],GATE).merge(c[['i','j','cl']],on=['i','j']); margin=np.quantile(h.d,.99); mset=np.quantile(h.dm,.99)
# out-of-sample false alarm: margin from other clusters (5 folds)
fo=h.cl.values%5; fa=np.zeros(len(h),bool); fs_=fa.copy()
for q in range(5):
    a=fo!=q; fa[~a]=h.d[~a]>VC*h.dt[~a]+np.quantile(h.d[a],.99); fs_[~a]=h.dm[~a]>VC*h.dt[~a]+np.quantile(h.dm[a],.99)
def con(adj):
    o=[]
    for _,q in adj.groupby(['i','j']):
        R=list(q.itertuples())
        for k,a in enumerate(R[:-1]):
            b=R[k+1]
            if not(a.good and b.good) or b.t0<a.t1 or b.t0-a.t0>10: continue
            dt=(b.t0+b.t1-a.t0-a.t1)/2; A=dict(pk=a.pk,pr=a.pr);B=dict(pk=b.pk,pr=b.pr)
            o.append((a.i,a.j,a.cl,a.Index,b.Index,dt,b.t0-a.t1,b.t0-a.t0,abs(a.tau-b.tau),mind(A,B),a.tau,b.tau))
    return pd.DataFrame(o,columns='i j cl a b dt gap ioi d dm ta tb'.split())
if __name__=='__main__':
    print('pairs kept',len(c),'clusters',c.cl.nunique(),'hours',c.n.sum()*.4/3600,'| whistles',len(t),'good',t.good.sum(),'in clips',t[t.good].groupby(['i','j']).ngroups,'clusters',t[t.good].cl.nunique())
    print('halves n',len(h),'margin raw 99%',round(margin,2),'peak-set 99%',round(mset,2))
    print('FALSE ALARM (cross-fitted) raw',fa.mean(),boot(fa,h.cl.values),fa.sum(),'| set',fs_.mean(),boot(fs_,h.cl.values),fs_.sum())
    for nm,adj in (('next detected (dur>=.2)',t[(t.t1-t.t0>=.2)|t.good]),('next accepted',t[t.good])):
        p=con(adj); print('\n==',nm,'n',len(p),'clips',p.groupby(['i','j']).ngroups,'clusters',p.cl.nunique())
        for lab,m,d in (('RAW',margin,p.d),('SET',mset,p.dm)):
            for v in (10,5):
                J=(d>2*v/1.5*p.dt+m).values; T=(2*v/1.5*p.dt+m<17-(-17)).values
                print(lab,'v',v,'jump share',J.mean().round(4),boot(J,p.cl.values),J.sum(),'clusters with jump',p.cl[J].nunique())
                if v==10:
                    for lo,hi in ((0,.3),(.3,.6),(.6,1),(1,1.5),(1.5,2.5),(2.5,12)):
                        k=((p.dt>lo)&(p.dt<=hi)).values; print('   dt',lo,hi,'n',k.sum(),'jumps',J[k].sum(),'share',round(J[k].mean(),3) if k.any() else '')
        if 'detected' in nm: p['J']=(p.d>VC*p.dt+margin); p['JS']=p.dm>VC*p.dt+mset; p.to_pickle(O+'con.pkl')
    g=t[t.good]; print('tau hist',np.histogram(g.tau,np.arange(-22,23,2)))
    print('year',g.groupby('y').size())
