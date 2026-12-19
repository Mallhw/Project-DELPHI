import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import numba as nb
BW=.05;LO=-2.;NB=240   # gap bins -2..10
NT=10
@nb.njit(cache=False)
def stats(s,e,t,thr,H,PW):
    n=len(s);o=np.argsort(s);last=-np.ones(NT,np.int64)
    S=np.empty(n);E=np.empty(n);T=np.empty(n,np.int64);m=0
    for q in range(n):
        i=o[q];k=last[t[i]]
        if k>=0 and s[i]-E[k]<thr:
            if e[i]>E[k]:E[k]=e[i]
        else:
            S[m]=s[i];E[m]=e[i];T[m]=t[i];last[t[i]]=m;m+=1
    for i in range(m-1):
        c=0 if T[i]!=T[i+1] else 1
        g=S[i+1]-E[i];b=int(np.floor((g-LO)/BW+1e-9))
        if b>=0 and b<NB:H[c,b]+=1
        if c==0 and g>=.5 and g<1:PW[T[i],T[i+1]]+=1
        b=int(np.floor((S[i+1]-S[i]-LO)/BW+1e-9))
        if b>=0 and b<NB:H[2+c,b]+=1
    for i in range(m):
        for j in range(i+1,m):
            g=S[j]-E[i]
            if g>=10:break
            b=int(np.floor((g-LO)/BW+1e-9))
            if b>=0:H[4 if T[i]!=T[j] else 5,b]+=1
@nb.njit(cache=False)
def mcmc(s0,e0,t,unit,nu,W,floor,theta,tmax,nrep,burn,thin,thr,seed,Hout,Hrec,PW):
    """uniform shifts in +-W per unit, hard floor on raw onsets, exp(-theta*#cross-type overlapping label pairs)"""
    np.random.seed(seed);n=len(s0);off=np.zeros(nu);s=s0.copy();e=e0.copy();acc=0;tot=0
    order=np.argsort(unit);cnt=np.zeros(nu+1,np.int64)
    for i in range(n):cnt[unit[i]+1]+=1
    cs=np.cumsum(cnt)
    H=np.zeros((6,NB))
    for sw in range(burn+nrep*thin):
        for _ in range(nu):
            u=np.random.randint(nu);new=np.random.uniform(-W,W);ok=True;dE=0
            for q in range(cs[u],cs[u+1]):
                i=order[q];si=s0[i]+new;ei=e0[i]+new
                if si<0 or si>tmax:ok=False;break
                for j in range(n):
                    if unit[j]==u:continue
                    if floor>0 and abs(s[j]-si)<floor-1e-6:ok=False;break
                    if theta!=0 and t[j]!=t[i]:
                        if s[j]<ei and si<e[j]:dE+=1
                        if s[j]<e[i] and s[i]<e[j]:dE-=1
                if not ok:break
            tot+=1
            if ok and (dE<=0 and theta>=0 or np.random.random()<np.exp(-theta*dE)):
                acc+=1
                for q in range(cs[u],cs[u+1]):
                    i=order[q];s[i]=s0[i]+new;e[i]=e0[i]+new
        if sw>=burn and (sw-burn)%thin==0:
            H[:]=0;stats(s,e,t,thr,H,PW)
            r=(sw-burn)//thin
            for a in range(6):
                for b in range(NB):Hout[r,a,b]+=H[a,b];Hrec[a,b]+=H[a,b]
    return acc/tot
def units(s,e,t,mode,split=10.,thr=.25):
    ev=join(s,e,t,thr)
    if mode=='event':return ev,ev.max()+1
    if mode=='all':
        u=t.copy()
    else:
        u=np.empty(len(s),int);last={};n=0
        for i in range(len(s)):
            k=last.get(t[i])
            if k is None or s[i]-k[1]>=split:last[t[i]]=[n,e[i]];n+=1
            else:k[1]=max(k[1],e[i])
            u[i]=last[t[i]][0]
    _,u=np.unique(u,return_inverse=True);return u,u.max()+1
def run(recs,mode,W=5.,floor=.4,theta=0.,nrep=500,burn=100,thin=5,thr=.25,seed=1,split=10.):
    """recs: list of (s,e,t)."""
    HO=np.zeros((len(recs),6,NB));HE=np.zeros((len(recs),6,NB));HR=np.zeros((nrep,6,NB));PO=np.zeros((NT,NT));PE=np.zeros((NT,NT));acc=[]
    for k,(s,e,t) in enumerate(recs):
        stats(s,e,t,thr,HO[k],PO);u,nu=units(s,e,t,mode,split,thr)
        acc.append(mcmc(s,e,t,u,nu,W,floor,theta,3600.,nrep,burn,thin,thr,seed*1000+k,HR,HE[k],PE))
    return dict(HO=HO,HE=HE/nrep,HR=HR,PO=PO,PE=PE/nrep,acc=np.mean(acc))
def ix(a):return int(round((a-LO)/BW))
def win(H,k,a,b):return H[...,k,ix(a):ix(b)].sum(-1)
def recs_of(d):
    return [(g.start_s.values.copy(),g.end_s.values.copy(),g.t.values.copy()) for _,g in d.groupby('recording')]
def summ(R,dates,k=0,a=.5,b=1.,B=4000,seed=0):
    o=win(R['HO'],k,a,b);x=win(R['HE'],k,a,b);rep=win(R['HR'],k,a,b);O=o.sum();X=x.sum()
    p=min(1,2*min((1+(rep>=O).sum()),(1+(rep<=O).sum()))/(1+len(rep)))
    u,inv=np.unique(dates,return_inverse=True);od=np.bincount(inv,o);xd=np.bincount(inv,x)
    w=np.random.default_rng(seed).multinomial(len(u),np.ones(len(u))/len(u),B)
    ci=np.percentile((w@od)/(w@xd),[2.5,97.5]);return dict(obs=int(O),exp=round(X,1),ratio=round(O/X,3),lo=round(ci[0],3),hi=round(ci[1],3),p=round(p,4),z=round((O-X)/rep.std(),2))
def contrast(R,dates,k=0,B=4000,ref=((0,.5),(1,2))):
    f=lambda a,b,H:win(H,k,a,b)
    u,inv=np.unique(dates,return_inverse=True);D=lambda v:np.bincount(inv,v)
    w=np.random.default_rng(0).multinomial(len(u),np.ones(len(u))/len(u),B);w=np.vstack([np.ones(len(u)),w])
    q=lambda a,b:(w@D(f(a,b,R['HO'])))/(w@D(f(a,b,R['HE'])))
    c=q(.5,1)/np.mean([q(*r) for r in ref],0);return np.round([c[0],*np.percentile(c[1:],[2.5,97.5])],3)
