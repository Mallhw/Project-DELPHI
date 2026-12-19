# exploratory, added after seeing results: can Neo/Dana (or Luna/Nikita) confusion fake the links? one process
import sys; sys.path.insert(0,sys.argv[1])
from worlds import *
d=load(); t=d.t.to_numpy().astype(np.int64); S=Data(d); i_=np.arange(1,len(t)-1)
q=lambda R: bh(R['p'],OFF)
print('Dana runs',sum(t[runs_of(t,S.rec)]==6))
for lab,only in (('all single whistles inside another type run',None),('only Dana inside Neo or Neo inside Dana',{1,6})):
    u=t.copy(); m=(S.rec[i_-1]==S.rec[i_+1])&(t[i_-1]==t[i_+1])&(t[i_]!=t[i_-1])&S.f[i_-1]&S.f[i_]
    if only: m&=np.isin(t[i_],list(only))&np.isin(t[i_-1],list(only))
    # drop rather than relabel
    k=np.ones(len(t),bool); k[i_[m]]=False; dd=d[k].reset_index(drop=True); s2=Data(dd)
    for nl in ('rec_runs','bout_runs'):
        R=s2.null(dd.t.to_numpy(),nl,nperm=20000,sd=1); Q=q(R); print(lab,'| dropped',m.sum(),nl,[(SHORT[a],SHORT[b],int(R['obs'][a,b]),round(R['mean'][a,b],1),round(Q[a,b],4)) for a,b in [(1,6),(6,1),(5,4),(2,0),(0,2)]])
for (a,b) in ((1,6),(0,2)):
    for e in (.01,.02,.05,.1):
        hit=[];ob=[];rt=[]
        for i in range(60):
            _,x=make('R_runs',S,d,t,K,50000+i); r=np.random.default_rng(i); f=r.random(len(x))<e; y=x.copy(); y[(x==a)&f]=b; y[(x==b)&f]=a
            R=S.null(y,'rec_runs',nperm=2000,sd=i,thin=2); Q=q(R)<.05; hit.append([Q[a,b],Q[b,a]]); ob.append([R['obs'][a,b],R['obs'][b,a]]); rt.append(R['obs'][a,b]/R['mean'][a,b])
        print('swap',SHORT[a],SHORT[b],'rate',e,'declared',np.mean(hit,0).round(2),'mean obs',np.mean(ob,0).round(1),'max obs',np.max(ob,0),'ratio',round(np.mean(rt),2),flush=True)
