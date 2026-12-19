import sys;sys.path.insert(0,'.')
from lib import *;from det import *
from concurrent.futures import ProcessPoolExecutor
V=dict(thr=float(sys.argv[2]),minc=float(sys.argv[3]),minlen=int(sys.argv[4])) if len(sys.argv)>2 else {}
def lead(x):
    """loudest track per frame -> freq array (nan if none), level"""
    TT=tracks(x);n=len(x)//HOP+3;F=np.full(n,np.nan);L=np.full(n,-99.)
    for T in TT:
        if np.median(T[:,3])<12: continue
        j=np.arange(T[0,0],T[-1,0]+1).astype(int);f,l=interp(T,j)
        u=l>L[j];F[j[u]]=f[u];L[j[u]]=l[u]
    return F,(np.percentile(L[L>-99],75) if (L>-99).any() else np.nan)
def mix(x,y,k,g=1.):
    n=max(len(x),k+len(y));z=np.zeros(n);z[:len(x)]+=x;z[k:k+len(y)]+=g*y;return z
def reverb(x,rng,db,tail=True):
    z=x.copy()
    for _ in range(3):
        d=int(rng.uniform(.005,.12)*SR);z[d:]+=10**(rng.uniform(db-6,db)/20)*x[:-d]
    if tail:
        h=rng.standard_normal(int(.15*SR))*np.exp(-np.arange(int(.15*SR))/(.04*SR));h*=10**((db-3)/20)/np.sqrt((h**2).sum())
        z+=np.convolve(x,h)[:len(x)] if len(x)<1000 else np.fft.irfft(np.fft.rfft(x,2*len(x))*np.fft.rfft(h,2*len(x)))[:len(x)]
    return z
def job(a):
    kind,i,j,lag,db,seed=a;rng=np.random.default_rng(seed)
    x=clip(i)
    if kind=='single' or kind=='echo':
        if kind=='echo': x=reverb(x,rng,db)
        L=len(x)/SR;o=min(.45,L*.6);s=rng.uniform(0,L-o);return count(x,s,s+o,**V)[0],np.nan
    y=clip(j)
    if kind=='seq':   # successive whistles, windows running 0.1-0.5 s over a join of two non-overlapping contours
        Fx,_=lead(x);Fy,_=lead(y)
        if np.isnan(Fx).all() or np.isnan(Fy).all(): return np.nan,np.nan
        ex=np.where(~np.isnan(Fx))[0][-1];sy=np.where(~np.isnan(Fy))[0][0]
        k=int((ex-sy)*HOP+rng.uniform(0,.1)*SR);
        if k<0: return np.nan,np.nan
        z=reverb(mix(x,y,k),rng,db);c=ex*DT;return count(z,c-.25,c+.25,**V)[0],0
    k=int(lag*SR);Fx,lx=lead(x);Fy,ly=lead(y);g=10**((db+lx-ly)/20);z=mix(x,y,k,g)
    q=round(k/HOP);m=min(len(Fx)-q,len(Fy))
    tr=np.sum(abs(Fx[q:q+m]-Fy[:m])>250)*DT if m>0 else 0
    e=min(len(x),k+len(y))/SR;return count(z,lag,e,**V)[0],tr
if __name__=='__main__':
    N=int(sys.argv[1]);rng=np.random.default_rng(int(sys.argv[5]) if len(sys.argv)>5 else 5);s=singles();s=s[s.snr_db>8];P=pairs();P=P[P.same&(P.ov>.1)]
    T=[]
    for rec,g in s.groupby('recording'):
        for a in g.index:
            for b in g.index[g.index!=a][:0 if len(g)<2 else None]:
                if rng.random()<.02: T.append((a,b))
    rng.shuffle(T);sm=[t for t in T if w.type[t[0]]==w.type[t[1]]][:N];df=[t for t in T if w.type[t[0]]!=w.type[t[1]]][:N]
    J=[]
    for nm,L in(('same',sm),('diff',df)):
        for a,b in L:
            lag=P.lag.sample(random_state=int(rng.integers(1e9))).item()
            if w.n[a]/SR-lag<.3: lag=max(.1,w.n[a]/SR-rng.uniform(.3,.7))
            for db in(0,-5,-10,-15,-20): J.append((nm,a,b,lag,db,0))
    for a in s.sample(2*N,random_state=1).index: J.append(('single',a,-1,0,0,int(rng.integers(1e9))))
    for db in(-3,-8,-13):
        for a in s.sample(N,random_state=2).index: J.append(('echo',a,-1,0,db,int(rng.integers(1e9))))
        for a,b in sm: J.append(('seq',a,b,0,db,int(rng.integers(1e9))))
    with ProcessPoolExecutor(2) as ex: R=list(ex.map(job,J,chunksize=20))
    d=pd.DataFrame(J,columns='kind i j lag db seed'.split());d[['got','truth']]=R;d.to_csv('syn.csv',index=False)
    d['hit']=d.got>=.08
    v=d[d.kind.isin(['same','diff'])];print('raw',v.groupby(['kind','db']).hit.mean().unstack().round(2));
    v=v[v.truth>=.08];print('given truth>=80ms',v.groupby(['kind','db']).hit.agg(['mean','size']).unstack().round(2).to_string())
    z=d[d.kind.isin(['single','echo','seq'])&d.got.notna()];print(z.groupby(['kind','db']).hit.agg(['mean','sum','size']).round(3))
