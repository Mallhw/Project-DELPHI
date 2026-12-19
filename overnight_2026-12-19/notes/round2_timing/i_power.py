import sys;sys.path.insert(0,sys.argv[1]);from e_calib import *
L=pd.read_csv(sys.argv[1]+'/calibration.csv')
o={'typeshift5_floor(PRIMARY)':(1.617,1.334),'typeshift2.5_floor':(1.395,1.318),'typeshift1.5_floor':(1.292,1.304),'eventjitter5_nofloor':(1.953,1.338),'eventjitter5_floor':(1.616,1.337),'intervalperm_bout30':(1.205,1.100),'intervalperm_bout10':(1.068,1.033),'intervalperm_bout3':(1.014,1.005)}
print('## share of no-interaction datasets with ratio / contrast >= observed (100 per model)')
print(pd.DataFrame([dict(null=n,**{m:'%.2f / %.2f'%((g.ratio>=o[n][0]).mean(),(g.contrast>=o[n][1]).mean()) for m,g in L[L.null==n].groupby('model',sort=False)}) for n in o]).to_string(index=False))
K=['typeshift5_floor(PRIMARY)','typeshift1.5_floor','eventjitter5_floor','intervalperm_bout30','intervalperm_bout10','intervalperm_bout3']
def inj(a):
    n,r=a;rng=np.random.default_rng([77,n,r]);X=gen('shared5',rng);cand=[]
    Y=[[s.copy(),e.copy(),t] for s,e,t in X]
    for k,(s,e,t) in enumerate(Y):
        if len(s)<3:continue
        u,nu=units(s,e,t,'bout',3.)
        for q in range(nu):cand.append((k,q))
    U=[units(s,e,t,'bout',3.)[0] if len(s) else None for s,e,t in X];c=0
    for z in rng.permutation(len(cand)):
        if c>=n:break
        k,q=cand[z];s,e,t=Y[k];i=np.where(U[k]==q)[0];s1=s[i].min();j=np.where((t!=t[i[0]])&(np.abs(e-s1)<5))[0]
        if len(j)==0:continue
        d0=e[rng.choice(j)]+rng.uniform(.5,1)-s1;s[i]+=d0;e[i]+=d0;c+=1
    Y=[floorthin(*y) for y in Y];ok=[k for k,x in enumerate(Y) if len(x[0])];Y=[Y[k] for k in ok];dt=dates[ok];res=[]
    for m in K:
        R=NULLS[m](Y,300,r+1);w=summ(R,dt,B=300);res.append((n,m,w['ratio'],w['p']<.05 and w['ratio']>1,contrast(R,dt,B=2)[0],contrast(R,dt,B=300)[1]>1,w['obs']))
    return res
if __name__=='__main__':
    for nm in('ok','pred'):
        q=pd.read_csv(sys.argv[1]+'/clf.csv');dd=d.copy()
        if nm=='ok':dd=dd[q.ok.values]
        else:dd['t']=q.pred.values
        for kk in K[3:]+['typeshift2.5_floor','eventjitter5_floor']:
            dt=dd.groupby('recording').date.first().values;R=NULLS[kk](recs_of(dd),600,5);print('labels',nm,kk,summ(R,dt),'contrast',contrast(R,dt))
    dd=d[d.type!='SW_Dana'];dt=dd.groupby('recording').date.first().values
    for kk in K:R=NULLS[kk](recs_of(dd),600,5);print('no Dana',kk,summ(R,dt),'contrast',contrast(R,dt),flush=True)
    with ProcessPoolExecutor(2) as ex:P=[x for y in ex.map(inj,[(n,r) for n in(60,120,200) for r in range(25)]) for x in y]
    print('## power: injected true 0.5-1 s responders in shared5 data');print(pd.DataFrame(P,columns='n null ratio power contrast contrast_power obs'.split()).groupby(['n','null'],sort=False).mean().round(3).to_string())
