import sys; sys.path.insert(0,sys.argv[1]); D=sys.argv[1]
import os; os.environ['NUMBA_NUM_THREADS']='1'
from worlds import *; import multiprocessing as mp
def init():
    global d,t,S; d=load(); t=d.t.to_numpy().astype(np.int64); S=Data(d)
def job(a):
    w,i,nulls,npm,sh=a; S2,x=make(w,S,d,t,K,10000+i,sh); out=[]
    for n in nulls:
        R=S2.null(x,n,nperm=npm,sd=i+1,thin=2); q=bh(R['p'],OFF)
        out.append(dict(world=w,shrink=sh,sim=i,null=n,bh=int(((q<.05)&OFF).sum()),raw=int(((R['p']<.05)&OFF).sum()),strict=int(((R['gt']/R['n']<.05)&(R['obs']>0)&OFF).sum()),
            selfbh=int((np.diag(R['p'])<.05).sum()),zsd=float(np.std(z_(R)[OFF&(R['mean']>=5)])),zmean=float(np.mean(z_(R)[OFF&(R['mean']>=5)])),
            nd=int(q[1,6]<.05),dn=int(q[6,1]<.05),ny=int(q[5,4]<.05)))
    return out
if __name__=='__main__':
    import time; t0=time.time(); init()
    for w in WORLDS: job((w,1,NULLS,5,0.))     # compile once, workers inherit it
    print('compiled',round(time.time()-t0),flush=True)
    J=[('D_iid',i,['global'],5000,0.) for i in range(1000)]+[('D_iid',i,['global'],5000,20.) for i in range(300)]
    J+=[(w,i+5000,NULLS if i<60 else NULLS[:8],2000,0.) for i in range(120) for w in WORLDS]
    first=True
    with mp.get_context('fork').Pool(2,maxtasksperchild=40) as P:
        buf=[]
        for n,y in enumerate(P.imap_unordered(job,J)):
            buf+=y
            if len(buf)>=100 or n==len(J)-1:
                pd.DataFrame(buf).to_csv(D+'/fpr_sims.csv',index=False,mode='w' if first else 'a',header=first); first=False; buf=[]
            if n%100==0: print(n,round(time.time()-t0),flush=True)
    print('finished',flush=True)
