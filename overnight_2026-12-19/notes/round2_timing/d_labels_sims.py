import sys,os;sys.path.insert(0,sys.argv[1]);from core import *
d=load();names=list(pd.Categorical(d.type).categories);recs=recs_of(d);dates=d.groupby('recording').date.first().values
rng=np.random.default_rng(11)
bins=[(-2,0),(0,.25),(.25,.5),(.5,1),(1,1.5),(1.5,2),(2,3),(3,5),(5,10)]
EV=[events(s,e,t) for s,e,t in recs]
def cnt(S,E,T):
    g=S[1:]-E[:-1];c=T[1:]!=T[:-1];return np.array([((g>=a)&(g<b)&c).sum() for a,b in bins]),np.array([((g>=a)&(g<b)).sum() for a,b in bins])
obs=np.array([cnt(*x)[0] for x in EV]);tot=np.array([cnt(*x)[1] for x in EV])
print('share cross by gap bin:');
for b,o,t in zip(bins,obs.sum(0),tot.sum(0)):print(b,o,t,round(o/t,3))
# label shuffles: A) within recording B) within bout(gap>10) C) bout, then excluding shuffles' impossible same-type<.25 => bins>=.25 only D) run-preserving: shuffle order of same-type runs within bout
def shuf(S,E,T,mode):
    if mode=='rec':return T[rng.permutation(len(T))]
    br=np.r_[0,np.cumsum((S[1:]-np.maximum.accumulate(E)[:-1])>10)];T2=T.copy()
    for b in range(br.max()+1):
        i=np.where(br==b)[0]
        if mode=='bout':T2[i]=T[i][rng.permutation(len(i))]
        else:
            x=T[i];cut=np.r_[0,np.where(np.diff(x)!=0)[0]+1,len(x)];runs=[x[cut[k]:cut[k+1]] for k in range(len(cut)-1)]
            T2[i]=np.concatenate([runs[k] for k in rng.permutation(len(runs))]) if len(runs)>1 else x
    return T2
for mode in('rec','bout','runs'):
    reps=np.array([np.sum([cnt(S,E,shuf(S,E,T,mode))[0] for S,E,T in EV],0) for _ in range(500)])
    o=obs.sum(0);m=reps.mean(0);print('label shuffle',mode)
    for k,b in enumerate(bins):print('  ',b,o[k],round(m[k],1),'ratio',round(o[k]/m[k],3),'z',round((o[k]-m[k])/reps[:,k].std(),2),'p_hi',round((1+(reps[:,k]>=o[k]).sum())/501,4))
    rr=(reps/m);c=(o/m)[3]/np.mean((o/m)[[1,2,4,5]]);cr=rr[:,3]/rr[:,[1,2,4,5]].mean(1);print('   contrast .5-1 vs neighbours',round(c,3),'null 95%',np.percentile(cr,[2.5,97.5]).round(3));
    c=(o/m)[3]/np.mean((o/m)[[4,5,6]]);cr=rr[:,3]/rr[:,[4,5,6]].mean(1);print('   contrast .5-1 vs 1-3',round(c,3),'null 95%',np.percentile(cr,[2.5,97.5]).round(3))
# simulated no-interaction data. Types independent given smooth rate. Chains of same-type labels (runs with gap<3 s) are templates kept rigid.
def sim(sig,avoid):
    out=[]
    for s,e,t in recs:
        u,nu=units(s,e,t,'bout',3.)
        off=rng.normal(0,sig,nu);S=s+off[u];E=e+off[u];o=np.argsort(S);keep=[]
        for i in o:
            if S[i]<0:continue
            if keep and S[i]-S[keep[-1]]<.4:continue
            if avoid and any(t[j]!=t[i] and S[i]<E[j] for j in keep[-4:]):continue
            keep.append(i)
        out.append((S[keep],E[keep],t[keep]))
    return out
print('## simulated no-interaction data through same pipeline (naive event jitter ratio / primary ratio / primary contrast / primary p)')
for sig in(30,10,5,2):
  for avoid in(0,1):
    A=[]
    for r in range(40):
        X=sim(sig,avoid);ok=[k for k,x in enumerate(X) if len(x[0])>0];X=[X[k] for k in ok];dt=dates[ok]
        N=run(X,'event',floor=0.,nrep=100,seed=r);P=run(X,'bout',nrep=200,burn=50,seed=r);a=summ(P,dt,B=10)
        A.append([summ(N,dt,B=10)['ratio'],a['ratio'],contrast(P,dt,B=10)[0],a['p'],a['obs'],(win(P['HO'],0,-2,0)).sum()])
    A=np.array(A,float);print('sigma',sig,'overlap-dropped',avoid,'naive %.2f [%.2f,%.2f] primary %.2f [%.2f,%.2f] contrast %.2f [%.2f,%.2f] p<.01: %.2f obs %.0f overlaps %.0f'%(A[:,0].mean(),*np.percentile(A[:,0],[2.5,97.5]),A[:,1].mean(),*np.percentile(A[:,1],[2.5,97.5]),A[:,2].mean(),*np.percentile(A[:,2],[2.5,97.5]),(A[:,3]<.01).mean(),A[:,4].mean(),A[:,5].mean()),flush=True)
print('## overlap avoidance weight in null')
for th in(-1,-.5,.5,1,2):
    Q=run(recs,'bout',theta=th,nrep=500);print(th,'overlap obs/exp',summ(Q,dates,0,-2,0)['ratio'],summ(Q,dates),contrast(Q,dates))
print('## sandwiches: middle of A-B-A vs A-B-C around the 0.5-1 pairs');
n=dict(ABA=0,tot=0)
for S,E,T in EV:
    for i in range(len(S)-1):
        if T[i]!=T[i+1] and .5<=S[i+1]-E[i]<1:
            n['tot']+=1;near_next=i+2<len(S) and S[i+2]-E[i+1]<1.5 and T[i+2]==T[i];near_prev=i>0 and S[i]-E[i-1]<1.5 and T[i-1]==T[i+1];n['ABA']+=near_next or near_prev
print(n)
print('## label-error simulation: q of labels flipped to another type (freq weighted); excess cross .5-1 pairs created')
fr=np.bincount(d.t,minlength=10)/len(d)
for q in(.01,.02,.05,.1):
    v=[]
    for _ in range(20):
        c=np.zeros(len(bins))
        for s,e,t in recs:
            f=rng.random(len(t))<q;t2=np.where(f,rng.choice(10,len(t),p=fr),t);c+=cnt(*events(s,e,t2))[0]
        v.append(c)
    print(q,dict(zip(map(str,bins),(np.mean(v,0)-obs.sum(0)).round(1))))
