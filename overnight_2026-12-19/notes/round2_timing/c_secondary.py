import sys,os;sys.path.insert(0,sys.argv[1]);from core import *
d=load();names=list(pd.Categorical(d.type).categories);keys=sorted(d.recording.unique());recs=recs_of(d);dates=d.groupby('recording').date.first().values
R=run(recs,'bout',nrep=2000)
print('## same / any type under primary null')
for k,n in((0,'cross'),(1,'same')):
    for b in[(0,.25),(.25,.5),(.5,1),(1,1.5),(1.5,2),(2,3)]:print(n,b,summ(R,dates,k,*b))
Ev=run(recs,'event',nrep=2000)
print('## event jitter floor, same & any')
for k in(0,1):
    for b in[(.25,.5),(.5,1),(1,1.5),(1.5,2),(2,3)]:print(['cross','same'][k],b,summ(Ev,dates,k,*b))
for b in[(.25,.5),(.5,1),(1,1.5),(1.5,2),(2,3)]:
    o=win(Ev['HO'],0,*b).sum()+win(Ev['HO'],1,*b).sum();x=win(Ev['HE'],0,*b).sum()+win(Ev['HE'],1,*b).sum();print('any',b,int(o),round(x,1),round(o/x,3))
print('## 0.1 s profile of cross obs/exp (primary)')
for a in np.arange(-1,2,.1):
    r=summ(R,dates,0,a,a+.1);print('%.1f'%a,r['obs'],r['exp'],r['ratio'],r['z'])
print('## leave-one-out')
o=win(R['HO'],0,.5,1);x=win(R['HE'],0,.5,1)
l=(o.sum()-o)/(x.sum()-x);print('LORO range',l.min(),keys[l.argmin()],l.max())
u,inv=np.unique(dates,return_inverse=True);od,xd=np.bincount(inv,o),np.bincount(inv,x);l=(od.sum()-od)/(xd.sum()-xd);print('LODO range',l.min(),u[l.argmin()],l.max())
w=np.random.default_rng(1).multinomial(len(o),np.ones(len(o))/len(o),4000);print('recording bootstrap',np.percentile((w@o)/(w@x),[2.5,97.5]))
ex=o-x;s=np.sort(ex)[::-1];print('excess',ex.sum(),'top5 rec',s[:5].sum().round(1),'top10',s[:10].sum().round(1));j=np.argsort(-ex)[10:];print('without 10 most-excess recs',o[j].sum()/x[j].sum())
rng=np.random.default_rng(0);h=[]
for _ in range(2000):
    m=rng.permutation(len(u))<len(u)//2;h.append([od[m].sum()/xd[m].sum(),od[~m].sum()/xd[~m].sum()])
h=np.array(h);print('random date halves: min-half ratio pctiles 2.5/50',np.percentile(h.min(1),[2.5,50]),'both>1.2:',(h.min(1)>1.2).mean())
for nm,m in(('first 36 dates',np.isin(inv,np.arange(36))),('last 36 dates',~np.isin(inv,np.arange(36))),('odd',inv%2==1),('even',inv%2==0)):
    Q=dict(HO=R['HO'][m],HE=R['HE'][m],HR=np.zeros((2,6,NB)))
    Q2=run([r for r,z in zip(recs,m) if z],'bout',nrep=1000,seed=7);print(nm,summ(Q2,dates[m]),'contrast',contrast(Q2,dates[m]))
print('## type pairs (ordered summed), obs exp')
O=R['PO']+R['PO'].T;X=R['PE']+R['PE'].T;L=[]
for a in range(10):
    for b in range(a+1,10):L.append((names[a]+'/'+names[b],int(O[a,b]),round(X[a,b],1),round(O[a,b]/max(X[a,b],.01),2),round((R['PO'].sum()-O[a,b])/(R['PE'].sum()-X[a,b]),3)))
print(pd.DataFrame(L,columns=['pair','obs','exp','ratio','ratio_without']).sort_values('obs',ascending=False).head(20).to_string(index=False))
print('## drop each type from data entirely; and Nana/Yosefa merged')
for n in names:
    dd=d[d.type!=n];Q=run(recs_of(dd),'bout',nrep=500);dt=dd.groupby('recording').date.first().values;print('no',n,summ(Q,dt),'contrast',contrast(Q,dt))
dd=d.copy();dd.loc[dd.type=='SW_Yosefa','t']=names.index('SW_Nana');Q=run(recs_of(dd),'bout',nrep=500);print('Nana=Yosefa',summ(Q,dates),contrast(Q,dates))
dd=d[~d.type.isin(['SW_Dana'])].copy();dd.loc[dd.type=='SW_Yosefa','t']=names.index('SW_Nana');Q=run(recs_of(dd),'bout',nrep=500);dt=dd.groupby('recording').date.first().values;print('no Dana & Nana=Yosefa',summ(Q,dt),contrast(Q,dt))
print('## join thresholds')
for th in(0,.1,.2,.25,.3,.4,.5,.75,1.):
    Q=run(recs,'bout',nrep=500,thr=th);print(th,summ(Q,dates),'contrast',contrast(Q,dates))
# no join at all
Q=run(recs,'bout',nrep=500,thr=-99.);print('nojoin',summ(Q,dates),contrast(Q,dates))
print('## bin edges')
for a in np.arange(0,1.6,.25):
    for wd in(.25,.5,.75):print(a,a+wd,summ(R,dates,0,a,a+wd))
print('## start-to-start, consecutive')
for a in np.arange(.4,3,.2):print('%.1f'%a,summ(R,dates,2,a,a+.2))
for a in np.arange(.5,3.5,.5):print('%.1f +.5'%a,summ(R,dates,2,a,a+.5))
