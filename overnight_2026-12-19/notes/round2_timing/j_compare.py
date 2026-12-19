import sys;sys.path.insert(0,sys.argv[1]);from core import *
d=load();q=pd.read_csv(sys.argv[1]+'/clf.csv');d['ok']=q.ok
def go(dd,n):
    dt=dd.groupby('recording').date.first().values
    for W in(5.,1.5):
        R=run(recs_of(dd),'bout',W=W,nrep=1000,seed=9)
        for k,kn in((0,'next'),(4,'allpairs')):print(n,'W',W,kn,summ(R,dt,k),'contrast',contrast(R,dt,k),[summ(R,dt,k,*b)['ratio'] for b in((0,.5),(1,1.5),(1.5,2))])
go(d,'all');go(d[d.ok],'my classifier confirmed');go(d[d.type!='SW_Dana'],'no Dana');go(d[d.ok&(d.type!='SW_Dana')],'confirmed & no Dana')
go(d[~d.type.isin(['SW_Yosefa','SW_Nikita'])],'no Yosefa/Nikita (removes main confusable pairs)')
# random thinning control: does removing as many Dana-sized counts by chance lose the contrast?
rng=np.random.default_rng(4);c=[]
for r in range(40):
    dd=d[rng.random(len(d))<np.sqrt(160/240)];dt=dd.groupby('recording').date.first().values;R=run(recs_of(dd),'bout',nrep=200,seed=r);c.append((summ(R,dt,B=10)['ratio'],contrast(R,dt,B=10)[0],summ(R,dt,B=10)['obs']))
c=np.array(c,float);print('random thinning to ~160 pairs: ratio, contrast mean',c.mean(0),'5-95% contrast',np.percentile(c[:,1],[5,95]),'ratio',np.percentile(c[:,0],[5,95]))
