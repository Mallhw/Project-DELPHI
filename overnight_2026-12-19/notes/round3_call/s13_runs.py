"""Rates, runs, concentration, whistle continuity through burst 2, flanking sounds."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
c=pd.read_pickle(H+'/work/calls.pkl');m=pd.read_csv(H+'/meta.csv');hrs=m.groupby('year').duration.sum()/3600;f=c[c.form=='1V2F'].copy()
print('full calls per hour of released audio');print((f.groupby('year').size()/hrs).round(2).to_dict(),'95% by clip bootstrap:')
rng=np.random.default_rng(2)
for y,g in f.groupby('year'):
    k=np.zeros((m.year==y).sum());v=g.groupby(['file','row']).size().values;k[:len(v)]=v;b=[rng.choice(k,len(k)).sum()/hrs[y] for _ in range(500)];print(' ',y,len(g),'calls in',len(v),'clips; %.2f [%.2f,%.2f]/h'%(len(g)/hrs[y],*np.percentile(b,[2.5,97.5])),'max per clip',v.max(),'clips with >=2',(v>1).sum())
g=np.concatenate([np.diff(np.sort(x.on1.values)) for _,x in f.groupby(['file','row'])]);print('same-clip spacing s',np.sort(g).round(2))
print('same-clip any >=3-part form spacing',np.sort(np.concatenate([np.diff(np.sort(x['abs'].values)) for _,x in c[c.form.isin(['1V2F','1V2-','-V2F','1-2F'])].groupby(['file','row'])])).round(2)[:80])
# expected number of same-clip repeats if calls were spread over clips by duration
for y,x in f.groupby('year'):
    w=m[m.year==y].duration.values;w=w/w.sum();n=len(x);sims=[(np.bincount(rng.choice(len(w),n,p=w))>1).sum() for _ in range(1000)];print('  ',y,'clips with >=2: obs',(x.groupby(['file','row']).size()>1).sum(),'exp %.2f (97.5%% %.0f)'%(np.mean(sims),np.percentile(sims,97.5)))
# time-in-recording concentration (no recording ids): nearest other call in absolute time, same year
for y,x in f.groupby('year'):
    a=np.sort(x['abs'].values);w=m[m.year==y];d=np.diff(a);sim=[]
    for _ in range(500):
        i=rng.choice(len(w),len(a),p=(w.duration/w.duration.sum()).values);s=np.sort(w.start_time.values[i]+rng.random(len(a))*w.duration.values[i]);sim.append((np.diff(s)<15).sum())
    print('  ',y,'neighbouring calls <15 s apart in time-in-recording: obs',(d<15).sum(),'exp %.1f (97.5%% %.0f)'%(np.mean(sim),np.percentile(sim,97.5)),'start-time spread: 10-min bins',np.histogram(a,np.arange(0,3601,600))[0].tolist())
