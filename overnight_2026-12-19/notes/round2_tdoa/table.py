# whistle-by-whistle delay table for candidate pairs (and shifted null pairs); resumable chunks
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wh import *
from multiprocessing import Pool
import pickle,resource
os.makedirs(O+'tab',exist_ok=True)
def feats(a,b,t,f,sg):
    m=mdelay(a,b,t,f)
    if m is None or not np.isfinite(m['tau']): return None
    return dict(tau=sg*m['tau'],r=m['r'],r2=m['r2'],bw=m['bw'],z=m['z'],pk=(sg*m['pk']).tolist(),pr=m['pr'].tolist())
def pair(i,j,k):
    x,y,s=ov(i,j,k); SA,SB=stft(x),stft(y); o=[]
    for sd,(a,b,sg) in enumerate(((SA,SB,1),(SB,SA,-1))):
        TR=trace(snr(a)); occ=np.zeros(len(a)+5,int)
        for c in TR: occ[c['t']]+=1
        for c in TR:
            t,f=c['t'],c['f']; n=len(t)
            if n<30: continue
            if np.median(occ[t])>=5: continue      # burst-pulse harmonic stacks
            q=dict(i=i,j=j,k=k,side=sd,t0=s+t[0]*.005,t1=s+t[-1]*.005,n=n,snr=c['snr'],fmin=f.min()*DF,fmax=f.max()*DF,f0=f[0]*DF,f1=f[-1]*DF,occ=np.median(occ[t]),cont=(np.interp(np.linspace(0,n-1,40),np.arange(n),f)*DF).astype('float32').tolist())
            lv=20*np.log10(abs(a[t,np.round(f).astype(int)])+1e-9); q['lev']=float(lv.mean()); q['rough']=float(np.abs(np.diff(f,2)).mean())
            m=feats(a,b,t,f,sg)
            if m is None: continue
            q.update(m); h=np.arange(n)<n//2
            q['H']=[feats(a,b,t,f,sg) if 0 else feats(a,b,t[v],f[v],sg) for v in (h,~h)]
            q['HT']=[s+t[v].mean()*.005 for v in (h,~h)]
            e=(np.arange(n)//10)%2==0; q['X']=[ (lambda m:None if m is None else dict(tau=sg*m['tau'],r=m['r'],bw=m['bw'],z=m['z'],pk=(sg*m['pk']).tolist(),pr=m['pr'].tolist()))(mdelay(a,b,t,f,sel=v)) for v in (f<np.median(f),f>=np.median(f))]
            o.append(q)
    return o
def job(a):
    fn,L=a
    if os.path.exists(fn): return
    o=[]
    for i,j,k in L: o+=pair(i,j,k)
    pickle.dump(o,open(fn,'wb'))
if __name__=='__main__':
    J=[]
    for k in (0,-97,83):
        g=pd.read_parquet(f'{O}sgc_{k}.parquet'); g=g[(g.c*np.sqrt(g.n)>.8)&(g.n<700)]; L=list(zip(g.i,g.j,g.k)); print(k,len(L))
        J+=[(f'{O}tab/{k}_{q}.pkl',L[q:q+20]) for q in range(0,len(L),20)]
    with Pool(1) as P:
        for _ in P.imap_unordered(job,J): pass
    print('done',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1e9)
