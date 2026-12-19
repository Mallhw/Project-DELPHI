"""Data-derived V template (discovery half only): mean line map aligned on the dip, 3 rounds. Score = cosine between slot map and template."""
from s5_whist import *
TW=(-24,44) # frames of 2.5 ms: -60..+110 ms
def lmap(x):
    n=512;hop=240;nf=max(0,(len(x)-n)//hop+1);P=np.empty((nf,NB),'f4');w=np.hanning(n).astype('f4')
    for s in range(0,nf,20000):
        k=np.arange(s,min(nf,s+20000));P[k]=10*np.log10(np.abs(sfft.rfft(x[(k*hop)[:,None]+np.arange(n)[None]]*w,axis=1)[:,:NB])**2+1e-11)
    c=np.cumsum(np.pad(P,((0,0),(9,8)),mode='edge'),1);c=np.pad(c,((0,0),(1,0)));Q=P-(c[:,17:17+NB]-c[:,:NB])/17
    h=np.median(Q[::max(1,len(Q)//2000)],0);Q-=np.where(h>2.5,h+3,0).astype('f4')
    Q=np.clip(Q-3,0,12);Q[:,:16]=0  # below 3 kHz ignored
    Q[:,1:-1]=(Q[:,:-2]+Q[:,1:-1]+Q[:,2:])/3;Q[1:-1]=(Q[:-2]+Q[1:-1]+Q[2:])/3;return Q.astype('f4')
@njit(cache=True,fastmath=True)
def ncc(Q,T):
    """T zero-mean; cosine with window mean removed. index = window start"""
    nt,nf=T.shape;n=len(Q)-nt+1;out=np.zeros(max(n,0),np.float32);tn=np.sqrt((T*T).sum());N=nt*nf
    rs=np.zeros(len(Q)+1);rq=np.zeros(len(Q)+1)
    for i in range(len(Q)): 
        a=0.;b=0.
        for f in range(nf): a+=Q[i,f];b+=Q[i,f]**2
        rs[i+1]=rs[i]+a;rq[i+1]=rq[i]+b
    for i in range(n):
        v=rq[i+nt]-rq[i]-(rs[i+nt]-rs[i])**2/N
        if v<=1e-3: continue
        s=0.
        for k in range(nt):
            for f in range(nf): s+=Q[i+k,f]*T[k,f]
        out[i]=s/np.sqrt(v)/tn
    return out
FR=slice(16,155)
def vscore(x,T):
    """dip-time indexed"""
    Q=lmap(x);o=np.zeros(len(Q),'f4');c=ncc(Q[:,FR].copy(),T);o[-TW[0]:-TW[0]+len(c)]=c;return o
def zm(T): return (T-T.mean()).astype('f4')
