import os,numpy as np,pandas as pd
from scipy.stats import fisher_exact
H=os.path.dirname(os.path.abspath(__file__));rng=np.random.default_rng(1)
def wil(k,n,z=1.96):
    p=k/n;d=1+z*z/n;c=p+z*z/2/n;h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n);return f'{k}/{n}={k/n:.0%} ({max(0,(c-h)/d):.0%}-{min(1,(c+h)/d):.0%})'
print('=== PART 2');K=pd.read_csv(H+'/work/KEY_H_do_not_open.csv',index_col=0);K['r']=pd.read_csv(H+'/ratings_H.csv').rating;K.to_csv(H+'/blind_H_unblinded.csv')
ce=pd.read_pickle(os.path.dirname(H)+'/round3_call/work/allforms.pkl')
def form(q):
    m=ce[(ce.file==q.file)&(ce.row==q.row)&((ce.on1-q.t).abs()<.01)];return m.form.iloc[0] if len(m) else '?'
K['form']=[form(q) if q.kind=='pair' else '' for q in K.itertuples()]
for k,g in K.groupby('kind'): print(k,'clear',wil((g.r==2).sum(),len(g)),'| >=1',wil((g.r>=1).sum(),len(g)),np.bincount(g.r,minlength=3))
f=K[K.kind.str.startswith('fall')];print('falls','clear',wil((f.r==2).sum(),40),'>=1',wil((f.r>=1).sum(),40))
print(pd.crosstab(K[K.kind=='pair'].form,K.r));print('full not 2:',K[(K.kind=='full')&(K.r<2)].index.tolist());print('non-full rated 2:',K[(K.kind!='full')&(K.r==2)][['kind','form']].to_string())
P=pd.read_csv(H+'/work/KEY_R_do_not_open.csv').H;a=K.r.values[P];b=pd.read_csv(H+'/ratings_R.csv').rating.values
O=np.zeros((3,3));np.add.at(O,(a,b),1);w=np.abs(np.subtract.outer(range(3),range(3)));E=np.outer(O.sum(1),O.sum(0))/54;print(O.astype(int).tolist(),'exact',np.trace(O),'/54 weighted kappa',round(1-(w*O).sum()/(w*E).sum(),3))
m=ce[ce.dup_of<0];print('pool sizes unlabelled pairs')
print('=== PART 1');E=pd.read_pickle(H+'/work/events.pkl');k=pd.read_csv(H+'/work/KEY_L_do_not_open.csv',index_col=0);k['code']=pd.read_csv(H+'/ratings_L.csv').rating;E=E.merge(k,on='event',how='left');E.to_pickle(H+'/work/events_rated.pkl')
n=E[(E.type=='NSW_1')];c=E[E.elig&(E.type!='NSW_1')&E.code.notna()].copy();e=n[n.elig].copy()
nk={r:g.anchor.values for r,g in n.groupby('rec')};near=lambda q:q.rec in nk and (np.abs(nk[q.rec]-q.anchor)<.3).any()
c['onNSW']=[near(q) for q in c.itertuples()];print('controls',len(c),'on an NSW_1 event',c.onNSW.sum());print(pd.crosstab([c.onNSW,c.type],c.code))
e.drop(columns=['b1','b2']).to_csv(H+'/labelled_events.csv',index=False)
print('NSW_1 codes',e.code.value_counts().to_dict(),'| no U:',(e.code!='U').sum())
def st(x,s,lab,nb=10000):
    g=x.assign(y=x.code.isin(list(s))).groupby('date').y.agg(['sum','size']);a,b=g['sum'].values,g['size'].values;i=rng.integers(0,len(g),(nb,len(g)));B=a[i].sum(1)/b[i].sum(1);loo=(a.sum()-a)/(b.sum()-b);print(f'  {lab}: {a.sum()}/{b.sum()} = {a.sum()/b.sum():.1%} CI {np.percentile(B,2.5):.0%}-{np.percentile(B,97.5):.0%} | LODO {loo.min():.1%}-{loo.max():.1%} | equal dates {np.mean(a/b):.1%} | dates with >=1: {(a>0).sum()}/{len(g)}, recs {x[x.code.isin(list(s))].rec.nunique()}/{x.rec.nunique()}')
for nm,x in (('all',e),('no U',e[e.code!='U']),('own',e[e.route=='own']),('neighbour',e[e.route=='neighbour']),('lead>=.75',e[e.lead>=.75]),('controls excl NSW_1-overlap',c[~c.onNSW])):
    print(nm)
    for s,l in (('F','full'),('FP','both bursts'),('1','one'),('0','none'),('U','unclear')): st(x,s,l)
t=e.assign(F=e.code=='F',P=e.code=='P',one=e.code=='1',none=e.code=='0',U=e.code=='U').groupby('date')[['F','P','one','none','U']].sum();t['n']=t.sum(1);print(t.to_string());t.to_csv(H+'/by_date.csv')
t2=e.assign(F=e.code=='F',P=e.code=='P',one=e.code=='1',none=e.code=='0',U=e.code=='U').groupby(['date','rec'])[['F','P','one','none','U']].sum();t2['n']=t2.sum(1);t2.to_csv(H+'/by_recording.csv');print(t2[t2.F>0].F.value_counts().to_dict(),'max per date',t.F.max())
fd=pd.to_datetime(sorted(e[e.code=='F'].date.unique()));print('full dates',[str(x.date()) for x in fd],'ISO weeks',len({tuple(x.isocalendar())[:2] for x in fd}),'span',(fd.max()-fd.min()).days)
print('date-level: both burst dates',e[e.code.isin(['F','P'])].date.nunique(),'recs',e[e.code.isin(['F','P'])].rec.nunique())
print('snr/fscore by code',e.groupby('code')[['snr','fscore','lead','ownlead']].median().round(2).to_string())
print('auto vs picture');print(pd.crosstab(e.code,e.auto))
print('auto all types, eligible:');A=E[E.elig];A=A.assign(on=[False if q.type=='NSW_1' else near(q) for q in A.itertuples()]);print(pd.crosstab([A.on,A.type],A.auto))
print('=== selection');d=pd.read_pickle(H+'/work/labels.pkl');L=d[d.type=='NSW_1'].copy();L['dur']=L.end-L.start;L['before']=L.anchor-L.start
n=n.assign(dur=n.end-n.start);print(n.groupby('elig')[['dur','snr','fscore','ownlead']].describe(percentiles=[.5]).T.to_string());print('dates with NSW_1',L.date.nunique(),'recs',L.rec.nunique(),'events',len(n),'dates elig',e.date.nunique(),'recs elig',e.rec.nunique())
x=n.groupby('date').elig.agg(['sum','size']);print('elig share by date: median',(x['sum']/x['size']).median().round(2),'top5 dates share of eligible',round(x['sum'].nlargest(5).sum()/x['sum'].sum(),2));n2=n[~n.elig]
print('ineligible: auto burst2 seen where >=.25 s lead',wil(int(n2[n2.lead.between(.25,.6)].b2.sum()),int(n2.lead.between(.25,.6).sum())),'| eligible b2',wil(int(e.b2.sum()),len(e)));print('lead quantiles ineligible',n2.lead.quantile([.1,.25,.5,.75,.9]).round(2).tolist())
