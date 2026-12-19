import sys,os;sys.path.insert(0,sys.argv[1]);from core import *
import pickle,time
d=load();recs=recs_of(d);dates=d.groupby('recording').date.first().values
bins=[(-2,0),(0,.25),(.25,.5),(.5,1),(1,1.5),(1.5,2),(2,3),(3,5),(5,10)]
out={}
def go(name,nrep=2000,**k):
    t=time.time();R=run(recs,nrep=nrep,**k);out[name]=R
    print('\n##',name,k,'acc %.2f'%R['acc'],'%.0fs'%(time.time()-t))
    print(pd.DataFrame([dict(bin=b,**summ(R,dates,0,*b)) for b in bins]).to_string(index=False))
    print('contrast vs mean of 0-0.5,1-2',contrast(R,dates),' allpairs cross .5-1',summ(R,dates,4),' IOI .5-1.. cross 1-1.5',summ(R,dates,2,1,1.5),flush=True)
go('PRIMARY_typeshift',mode='bout')
go('event_nofloor',mode='event',floor=0.)
go('event_floor',mode='event')
go('typeshift_nofloor',mode='bout',floor=0.)
go('typeshift_split3',mode='bout',split=3.)
go('typeshift_wholetrain',mode='all')
for W in(1.5,2.5,10.,30.):go('typeshift_W%g'%W,mode='bout',W=W,nrep=1000)
pickle.dump(out,open(sys.argv[1]+'/nulls.pkl','wb'))
