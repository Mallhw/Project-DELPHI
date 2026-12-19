"""Labelled set: which forms do NSW_1 clips show, dates/recordings, and neighbours with a within-recording shuffle null."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s7_calls import *
W=pd.read_csv('/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv');mt=pd.read_csv(H+'/work/match.csv')
key={(a,b):w for a,b,w in zip(mt.ltag,mt.lrow,mt.type)};wi=W.set_index('whistle_id');R=[];seen=set()
for tag,r,B,g in groups(lab=True):
    w=key[(tag,r)]
    if w not in wi.index: continue
    q=wi.loc[w];seen.add(w)
    for c in census(B,g('V'),g('F')): R.append(dict(wid=w,type=q.type,rec=q.recording,date=q.date,on=q.start_s,**{**c}))
d=pd.DataFrame(R);d['t1']=d.on+d.on1;d.to_pickle(H+'/work/lab_census.pkl')
tot=W.type.value_counts();k=d.drop_duplicates(['wid','form']);print('forms in labelled clips (share of clips of that type)');x=pd.crosstab(k.type,k.form);print(x);print('n clips',tot.to_dict())
# clips of NSW_1 whose clip has a preceding clip part: full calls deduplicated by time
f=d[d.form.isin(['1V2F','1V2-','-V2F','1-2F','1-2-'])];print(f.groupby('form').agg(n=('wid','nunique'),rec=('rec','nunique'),dates=('date','nunique')))
full=d[d.form=='1V2F'].sort_values(['rec','t1']);full=full[~((full.rec==full.rec.shift())&((full.t1-full.t1.shift()).abs()<.3))];print('distinct full calls',len(full),'recordings',full.rec.nunique(),'dates',full.date.nunique());print(full.groupby('rec').size().sort_values(ascending=False).head(12).to_dict());print(full.type.value_counts().to_dict())
full[['wid','type','rec','date','t1']].to_csv(H+'/work/lab_full.csv',index=False)
g=full.groupby('rec').t1.apply(lambda t:np.diff(np.sort(t)));g=np.concatenate(g.values);print('gaps between full calls in a recording <60 s:',np.sort(g[g<60]).round(1))
# NSW_1 repeats
n=W[W.type=='NSW_1'].sort_values(['recording','start_s']);gg=np.concatenate(n.groupby('recording').start_s.apply(lambda t:np.diff(t.values)).values);print('NSW_1 onset gaps hist 0-60 s by 2 s',np.histogram(gg,np.arange(0,61,2))[0].tolist());print('NSW_1 per recording',n.groupby('recording').size().describe().round(1).to_dict(),'recs',n.recording.nunique(),'top5 share',round(n.groupby('recording').size().nlargest(5).sum()/len(n),2))
# neighbours
rng=np.random.default_rng(0);types=sorted(W.type.unique());S=W.sort_values(['recording','start_s']).reset_index(drop=True)
tc=S.type.values.copy();rec=S.recording.values;st=S.start_s.values;en=S.end_s.values
for win in (5,):
    nx=[(i,i+1) for i in range(len(S)-1) if rec[i]==rec[i+1] and 0<=st[i+1]-en[i]<win] ;nx=np.array(nx);print('adjacent pairs, next starts 0-%d s after end:'%win,len(nx))
    def cnt(t): 
        a=t[nx[:,0]]=='NSW_1';b=t[nx[:,1]]=='NSW_1';return np.array([[(b&(t[nx[:,0]]==y)).sum(),(a&(t[nx[:,1]]==y)).sum()] for y in types])
    o=cnt(tc);N=[];ix=[np.array(v) for v in S.groupby('recording').indices.values()]
    for _ in range(1000):
        t=tc.copy()
        for i in ix: t[i]=t[rng.permutation(i)]
        N.append(cnt(t))
    N=np.array(N);e=N.mean(0);p=(1+np.minimum((N>=o).sum(0),(N<=o).sum(0)))/1001*2
    print(pd.DataFrame(dict(before=o[:,0],exp_b=e[:,0].round(1),p_b=p[:,0].clip(0,1).round(4),after=o[:,1],exp_a=e[:,1].round(1),p_a=p[:,1].clip(0,1).round(4)),index=types))
