import numpy as np,pandas as pd
w=pd.read_csv('index.csv');A=np.memmap('all.i16','int16','r');R=[]
for rec,g in w.groupby('recording'):
    ix=g.index.values;s=g.start_s.values;e=g.end_s.values
    for i in range(len(g)):
        for j in range(i+1,len(g)):
            if s[j]>=e[i]: break
            R.append((rec,ix[i],ix[j],j-i,s[j]-s[i],min(e[i],e[j])-s[j]))
p=pd.DataFrame(R,columns='recording i j step lag ov'.split())
out=[]
for r in p.itertuples():
    a,b=w.loc[r.i],w.loc[r.j];x=np.array(A[a.pos:a.pos+a.n],float);y=np.array(A[b.pos:b.pos+b.n],float)
    k0=int(round((b.onset-a.onset)*44100));best=(-2,0,0,0)
    for k in range(k0-120,k0+121):
        n=min(len(x)-k,len(y))
        if k<0 or n<200: continue
        u=x[k:k+n];v=y[:n];c=np.corrcoef(u,v)[0,1]
        if c>best[0]: best=(c,k,n,np.abs(u-v).max(),v.std()/u.std())
    out.append(best+(0,)*(5-len(best)))
p[['cc','k','nov','maxdiff','gain']]=out
p['off_ms']=(p.k/44100-p.lag)*1000
p['same']=w.type.values[p.i]==w.type.values[p.j];p['ta']=w.type.values[p.i];p['tb']=w.type.values[p.j]
p.to_csv('pairs.csv',index=False)
q=p[p.ov>.1];print(len(p),len(q));print(q[['cc','off_ms','maxdiff','gain']].describe(percentiles=[.01,.05,.5,.95]));print((q.cc>.999).mean(),(q.maxdiff==0).mean());print(q[q.cc<.99])
for t in(.1,.3): print(t,p[p.ov>t].groupby('same').agg(n=('ov','size'),recs=('recording','nunique'),adj=('step',lambda s:(s==1).sum())))
