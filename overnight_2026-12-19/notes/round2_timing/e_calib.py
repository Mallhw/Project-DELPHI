import sys,os;sys.path.insert(0,sys.argv[1]);from core import *
from concurrent.futures import ProcessPoolExecutor
d=load();recs=recs_of(d);dates=d.groupby('recording').date.first().values
@nb.njit(cache=False)
def place(idx,perm,iv,st0,S):   # idx members of unit; iv[k] = onset interval k; perm order
    S[idx[0]]=st0
    for k in range(len(perm)):S[idx[k+1]]=S[idx[k]]+iv[perm[k]]
@nb.njit(cache=False)
def ivperm(s0,e0,t,lab_ev,ES,unit,nu,floor,nrep,burn,thin,thr,seed,Hout,Hrec,PW):
    """permute start-to-start intervals inside each type train (unit), first and last onset fixed; floor kept by rejection. lab_ev: event of each label"""
    np.random.seed(seed);n=len(s0);m=len(ES);S=ES.copy();H=np.zeros((6,NB))
    U=[np.where(unit==u)[0] for u in range(nu)];P=[np.arange(len(x)-1) for x in U];IV=[np.diff(ES[x]) for x in U]
    mv=[u for u in range(nu) if len(U[u])>=3]
    s=s0.copy();e=e0.copy();T=np.empty(m);lu=unit[lab_ev]
    for sw in range(burn+nrep*thin):
        for u0 in mv:
            for _ in range(min(10,len(P[u0]))):
                p=P[u0];a=np.random.randint(len(p));b=np.random.randint(len(p))
                if a==b:continue
                p[a],p[b]=p[b],p[a];T[:]=S;place(U[u0],p,IV[u0],ES[U[u0][0]],T);ok=True
                if floor>0:
                    for i in range(n):
                        if lu[i]!=u0:continue
                        si=s0[i]-ES[lab_ev[i]]+T[lab_ev[i]]
                        for j in range(n):
                            if i!=j and abs(s0[j]-ES[lab_ev[j]]+T[lab_ev[j]]-si)<floor-1e-6:ok=False;break
                        if not ok:break
                if ok:S[:]=T
                else:p[a],p[b]=p[b],p[a]
        if sw>=burn and (sw-burn)%thin==0:
            for i in range(n):
                x=S[lab_ev[i]]-ES[lab_ev[i]];s[i]=s0[i]+x;e[i]=e0[i]+x
            H[:]=0;stats(s,e,t,thr,H,PW);r=(sw-burn)//thin
            for a in range(6):
                for b in range(NB):Hout[r,a,b]+=H[a,b];Hrec[a,b]+=H[a,b]
@nb.njit(cache=False)
def rot(s0,e0,t,dur,floor,nrep,thr,seed,Hout,Hrec,PW):
    """circular rotation of each whole type train over the recording; floor not enforced"""
    np.random.seed(seed);H=np.zeros((6,NB));n=len(s0)
    for r in range(nrep):
        o=np.random.uniform(0,dur,NT);s=np.empty(n);e=np.empty(n)
        for i in range(n):s[i]=(s0[i]+o[t[i]])%dur;e[i]=s[i]+e0[i]-s0[i]
        H[:]=0;stats(s,e,t,thr,H,PW)
        for a in range(6):
            for b in range(NB):Hout[r,a,b]+=H[a,b];Hrec[a,b]+=H[a,b]
def run2(X,kind,nrep,seed,floor=.4):
    HO=np.zeros((len(X),6,NB));HE=HO.copy();HR=np.zeros((nrep,6,NB));PO=np.zeros((NT,NT));PE=PO.copy()
    for k,(s,e,t) in enumerate(X):
        stats(s,e,t,.25,HO[k],PO)
        if kind=='rot':rot(s,e,t,max(e.max()+1,60.),0.,nrep,.25,seed*1000+k,HR,HE[k],PE);continue
        ev=join(s,e,t);m=ev.max()+1;ES=np.full(m,np.inf);np.minimum.at(ES,ev,s)
        u,_=units(s,e,t,'all' if kind=='ivrec' else 'bout',{'iv3':3.,'iv10':10.,'iv30':30.,'ivrec':0}[kind]);U=np.zeros(m,int);U[ev]=u
        _,U=np.unique(U,return_inverse=True);ivperm(s,e,t,ev,ES,U,U.max()+1,floor,nrep,20,3,.25,seed*1000+k,HR,HE[k],PE)
    return dict(HO=HO,HE=HE/nrep,HR=HR,PO=PO,PE=PE/nrep)
NULLS={'typeshift5_floor(PRIMARY)':lambda X,n,s:run(X,'bout',nrep=n,burn=50,seed=s),
'typeshift2.5_floor':lambda X,n,s:run(X,'bout',W=2.5,nrep=n,burn=50,seed=s),
'typeshift1.5_floor':lambda X,n,s:run(X,'bout',W=1.5,nrep=n,burn=50,seed=s),
'eventjitter5_nofloor':lambda X,n,s:run(X,'event',floor=0.,nrep=n,burn=5,seed=s),
'eventjitter5_floor':lambda X,n,s:run(X,'event',nrep=n,burn=50,seed=s),
'rotation':lambda X,n,s:run2(X,'rot',n,s),
'intervalperm_rec':lambda X,n,s:run2(X,'ivrec',n,s),
'intervalperm_bout30':lambda X,n,s:run2(X,'iv30',n,s),
'intervalperm_bout10':lambda X,n,s:run2(X,'iv10',n,s),
'intervalperm_bout3':lambda X,n,s:run2(X,'iv3',n,s)}
def floorthin(S,E,t,avoid=False):
    o=np.argsort(S);keep=[]
    for i in o:
        if S[i]<0 or(keep and S[i]-S[keep[-1]]<.4):continue
        if avoid and any(t[j]!=t[i] and S[i]<E[j] for j in keep[-4:]):continue
        keep.append(i)
    return S[keep],E[keep],t[keep]
def gen(model,rng):
    out=[]
    for s,e,t in recs:
        if model.startswith('shared'):            # independent given shared rate varying on sig seconds; own-type timing kept
            sig=float(model[6:].rstrip('v'));u,nu=units(s,e,t,'bout',3.);off=rng.normal(0,sig,nu)[u]
        elif model=='rotated':                    # whole trains rotated: no shared rate at all
            dur=max(e.max()+1,60.);sh=rng.uniform(0,dur,NT)[t];n=(s+sh)%dur;off=n-s
        elif model=='boutswap':                   # each type's own-interval permutation (own bouts kept, order shuffled)
            off=np.zeros(len(s));ev=join(s,e,t);m=ev.max()+1;ES=np.full(m,np.inf);np.minimum.at(ES,ev,s);TE=np.zeros(m,int);TE[ev]=t;N=ES.copy()
            for q in np.unique(t):
                i=np.where(TE==q)[0]
                if len(i)>2:N[i]=ES[i[0]]+np.r_[0,np.cumsum(rng.permutation(np.diff(ES[i])))]
            off=(N-ES)[ev]
        out.append(floorthin(s+off,e+off,t,model.endswith('v')))
    return out
def one(a):
    model,r=a;rng=np.random.default_rng([r,abs(hash(model))%99991 if False else sum(map(ord,model))]);X=gen(model,rng);ok=[k for k,x in enumerate(X) if len(x[0])];X=[X[k] for k in ok];dt=dates[ok];res=[]
    for n,f in NULLS.items():
        R=f(X,300,r+1);q=summ(R,dt,B=400);res.append((model,r,n,q['ratio'],q['p'],q['z'],q['lo']>1,contrast(R,dt,B=400)[1]>1,contrast(R,dt,B=2)[0]))
    return res
if __name__=='__main__':
    print('## every null on the real labels, 0.5-1 s')
    for n,f in NULLS.items():
        R=f(recs,1000,3);print(n,summ(R,dates),'contrast',contrast(R,dates),flush=True)
        if 'interval' in n:
            for b in[(-2,0),(0,.5),(1,1.5),(1.5,2),(2,3)]:print('     ',b,summ(R,dates,0,*b))
    M=['rotated','boutswap','shared30','shared10','shared5','shared3','shared2','shared1','shared5v','shared2v']
    with ProcessPoolExecutor(3) as ex:L=[x for y in ex.map(one,[(m,r) for m in M for r in range(100)]) for x in y]
    L=pd.DataFrame(L,columns='model rep null ratio p z ci_pass contrast_pass contrast'.split());L.to_csv(sys.argv[1]+'/calibration.csv',index=False)
    L['fp05']=(L.p<.05);L['fp01_hi']=(L.p<.01)&(L.ratio>1);L['fp05_hi']=(L.p<.05)&(L.ratio>1);L['prereg']=L.fp01_hi&L.ci_pass
    L['max_ratio']=L.ratio
    g=L.groupby(['model','null'],sort=False).agg(ratio=('ratio','mean'),max_ratio=('max_ratio','max'),fp05=('fp05','mean'),fp05_hi=('fp05_hi','mean'),prereg=('prereg','mean'),contrast=('contrast','mean'),contrast_max=('contrast','max'),contrast_pass=('contrast_pass','mean')).round(3)
    print(g.to_string())
