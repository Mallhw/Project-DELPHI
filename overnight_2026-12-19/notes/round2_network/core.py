import os
os.environ.setdefault('NUMBA_NUM_THREADS','1')
import numpy as np, pandas as pd, numba as nb
from numba import njit, prange
SRC='/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv'
TYPES=['SW_Luna','SW_Neo','SW_Nikita','NSW_1','SW_Yosefa','SW_Nana','SW_Dana','SW_Shy','NSW_3','NSW_2']
SHORT=[t.replace('SW_','') if t.startswith('SW_') else t for t in TYPES]
K=10; WIN=5.94
def load(join=True):
    d=pd.read_csv(SRC).sort_values(['recording','start_s','end_s'],kind='stable').reset_index(drop=True)
    d['t']=d.type.map({t:i for i,t in enumerate(TYPES)})
    if join:
        out=[]
        for (r,t),g in d.groupby(['recording','t'],sort=False):
            cur=None
            for s,e,st in zip(g.start_s,g.end_s,g.subtype):
                if cur is not None and s-cur[1]<0.25:
                    cur[1]=max(cur[1],e); cur[5]+=1
                    if e-s>cur[4]: cur[3]=st; cur[4]=e-s
                else:
                    cur=[s,e,t,st,e-s,1,r,g.date.iloc[0]]; out.append(cur)
        d=pd.DataFrame(out,columns=['start_s','end_s','t','subtype','_l','pieces','recording','date'])
        d=d.sort_values(['recording','start_s','end_s'],kind='stable').reset_index(drop=True)
    d['rec']=pd.factorize(d.recording)[0]; d['day']=pd.factorize(d.date,sort=True)[0]
    d['st']=pd.factorize(d.subtype,sort=True)[0]
    return d
def flags(rec,s,e,win=WIN,gap=None,overlap=False):
    f=np.zeros(len(s),bool); same=rec[1:]==rec[:-1]; on=s[1:]-s[:-1]; g=s[1:]-e[:-1]
    ok=(on<win) if gap is None else (g<=gap)
    if not overlap: ok=ok&(g>=0)
    f[:-1]=same&ok; return f
def bouts(rec,s,e,gap=10.):
    b=np.zeros(len(s),np.int64); cur=0; m=e[0]
    for i in range(1,len(s)):
        if rec[i]!=rec[i-1]: cur+=1; m=e[i]
        else:
            if s[i]-m>gap: cur+=1
            m=max(m,e[i])
        b[i]=cur
    return b
@njit
def seed(x): np.random.seed(x)
@njit
def count(t,f,k):
    C=np.zeros((k,k),np.int32)
    for i in range(len(t)-1):
        if f[i]: C[t[i],t[i+1]]+=1
    return C
@njit
def gbounds(g):
    n=len(g); b=[0]
    for i in range(1,n):
        if g[i]!=g[i-1]: b.append(i)
    b.append(n); return np.array(b)
@njit
def shuf(t,idx,b):  # idx sorted by group, b bounds
    for j in range(len(b)-1):
        for i in range(b[j+1]-1,b[j],-1):
            q=b[j]+int(np.random.random()*(i-b[j]+1)); x=idx[i]; y=idx[q]
            t[x],t[y]=t[y],t[x]
@njit
def runs_of(t,seg):
    n=len(t); last=[]
    for i in range(n):
        if i==n-1 or t[i+1]!=t[i] or seg[i+1]!=seg[i]: last.append(i)
    return np.array(last)     # index of the last whistle of every run
@njit
def mcstep(r,seg,idx,b,owner,segb,segof,nprop,theta,rf):
    # swaps within group + reversals within segment; keeps neighbours unequal; optional weights exp(theta*N)
    m=len(r); w=theta.shape[0]>1
    for _ in range(nprop):
        i=int(np.random.random()*m)
        if np.random.random()<0.8:
            j0=owner[i]; n=b[j0+1]-b[j0]
            if n<2: continue
            j=idx[b[j0]+int(np.random.random()*n)]
            if i==j or r[i]==r[j]: continue
            E0=0.
            if w:
                for q in range(4):
                    x=(i-1,i,j-1,j)[q]
                    if (q>=2 and (x==i-1 or x==i)) or x<0 or x>=m-1 or not rf[x]: continue
                    E0+=theta[r[x],r[x+1]]
            r[i],r[j]=r[j],r[i]; ok=True
            for x in (i,j):
                if x>0 and seg[x-1]==seg[x] and r[x-1]==r[x]: ok=False
                if x<m-1 and seg[x+1]==seg[x] and r[x+1]==r[x]: ok=False
            if ok and w:
                E1=0.
                for q in range(4):
                    x=(i-1,i,j-1,j)[q]
                    if (q>=2 and (x==i-1 or x==i)) or x<0 or x>=m-1 or not rf[x]: continue
                    E1+=theta[r[x],r[x+1]]
                if np.random.random()>=np.exp(E1-E0): ok=False
            if not ok: r[i],r[j]=r[j],r[i]
        elif not w:
            s=segof[i]; a=segb[s]; z=segb[s+1]; n=z-a
            if n<2: continue
            p=a+int(np.random.random()*n); q=a+int(np.random.random()*n)
            if p>q: p,q=q,p
            if p==q: continue
            if p>a and r[p-1]==r[q]: continue
            if q<z-1 and r[q+1]==r[p]: continue
            r[p:q+1]=r[p:q+1][::-1].copy()
@njit
def retime(mode,t,s,e,rb,k,J,ns,ne,nt,nr,runid):
    # time-moving nulls. mode 0 rotation per type, 1 run jitter, 2 permute own intervals, 3 each whistle moved
    for j in range(len(rb)-1):
        a=rb[j]; z=rb[j+1]; n=z-a
        s0=s[a]; L=s[z-1]-s0; L=L+ (L/(n-1) if n>1 else 1.)
        tmp=np.empty(n)
        if mode==0:
            off=np.random.random(k)*L
            for i in range(n): tmp[i]=s0+(s[a+i]-s0+off[t[a+i]])%L
        elif mode==1:
            cur=-1; o=0.
            for i in range(n):
                if runid[a+i]!=cur: cur=runid[a+i]; o=(np.random.random()*2-1)*J
                tmp[i]=s[a+i]+o
        elif mode==2:
            for c in range(k):
                ix=[i for i in range(n) if t[a+i]==c]
                if len(ix)==0: continue
                iv=np.array([s[a+ix[q+1]]-s[a+ix[q]] for q in range(len(ix)-1)])
                np.random.shuffle(iv); x=s[a+ix[0]]; tmp[ix[0]]=x
                for q in range(len(iv)): x+=iv[q]; tmp[ix[q+1]]=x
        else:
            for i in range(n): tmp[i]=s0+(s[a+i]-s0+np.random.random()*L)%L
        o2=np.argsort(tmp)
        for i in range(n): ns[a+i]=tmp[o2[i]]; ne[a+i]=tmp[o2[i]]+e[a+o2[i]]-s[a+o2[i]]; nt[a+i]=t[a+o2[i]]
@njit
def rflag(rb,s,e,win,gap,overlap,f):
    f[:]=False
    for j in range(len(rb)-1):
        for i in range(rb[j],rb[j+1]-1):
            g=s[i+1]-e[i]; ok=(s[i+1]-s[i]<win) if gap<0 else g<=gap
            f[i]=ok and (overlap or g>=0)
def grp(g):
    idx=np.argsort(g,kind='stable'); b=gbounds(g[idx]); owner=np.empty(len(g),np.int64)
    for j in range(len(b)-1): owner[idx[b[j]:b[j+1]]]=j
    return idx,b,owner
TH0=np.zeros((1,1))
@njit
def _null(kind,t,f,g_idx,g_b,k,nperm,sd,ret,r,seg,segb,segof,ow,rf,thin,s,e,rb,mode,J,runid,win,gap,overlap,obs):
    np.random.seed(sd)
    ge=np.zeros((k,k),np.int32); gt=np.zeros((k,k),np.int32); m=np.zeros((k,k)); v=np.zeros((k,k))
    keep=np.zeros((nperm if ret else 1,k,k),np.int16)
    if kind==1: mcstep(r,seg,g_idx,g_b,ow,segb,segof,50*len(r),np.zeros((1,1)),rf)
    ns=np.empty(len(s)); ne=np.empty(len(s)); nt=t.copy(); nf=f.copy(); tt=t.copy()
    for p in range(nperm):
        if kind==0: shuf(tt,g_idx,g_b); C=count(tt,f,k)
        elif kind==1:
            mcstep(r,seg,g_idx,g_b,ow,segb,segof,thin*len(r),np.zeros((1,1)),rf); C=count(r,rf,k)
        else:
            retime(mode,t,s,e,rb,k,J,ns,ne,nt,0,runid); rflag(rb,ns,ne,win,gap,overlap,nf); C=count(nt,nf,k)
        for a in range(k):
            for b in range(k):
                c=C[a,b]; m[a,b]+=c; v[a,b]+=c*c
                if c>=obs[a,b]: ge[a,b]+=1
                if c>obs[a,b]: gt[a,b]+=1
        if ret: keep[p]=C
    m/=nperm; v=v/nperm-m*m
    return ge,gt,m,v,keep
LABEL={'global':None,'date':'day','recording':'rec','bout':'bout'}
NULLS=['global','date','recording','bout','global_runs','date_runs','rec_runs','bout_runs','rotation','jitter5','intervals','each_whistle']
NAMES={'global':'Global shuffle','date':'Within date','recording':'Within recording','bout':'Within bout','global_runs':'Global, runs kept','date_runs':'Within date, runs kept',
 'rec_runs':'Within recording, runs kept','bout_runs':'Within bout, runs kept','rotation':'Rotate each type','jitter5':'Jitter runs by up to 5 s','intervals':"Permute each type's intervals",'each_whistle':'Move each whistle'}
class Data:
    """fixed times; labels may be swapped"""
    def __init__(S,d,win=WIN,gap=None,overlap=False,boutgap=10.):
        S.s=d.start_s.to_numpy(float); S.e=d.end_s.to_numpy(float); S.rec=d.rec.to_numpy(np.int64); S.day=d.day.to_numpy(np.int64)
        S.win=win; S.gap=-1. if gap is None else float(gap); S.ov=overlap
        S.f=flags(S.rec,S.s,S.e,win,gap,overlap); S.bout=bouts(S.rec,S.s,S.e,boutgap); S.rb=gbounds(S.rec)
        S.G={'global':np.zeros(len(d),np.int64),'date':S.day,'recording':S.rec,'bout':S.bout}
        S.I={a:grp(b) for a,b in S.G.items()}
    def null(S,t,name,k=K,nperm=2000,sd=0,ret=False,thin=3):
        t=t.astype(np.int64); f=S.f; obs=count(t,f,k); z=np.zeros(1,np.int64); r=z;seg=z;segb=z;segof=z;ow=z;rf=np.zeros(1,bool);runid=z; kind=2;mode=0;gi=z;gb=z
        if name in S.I: kind=0; gi,gb,_=S.I[name]
        elif name.endswith('_runs'):
            kind=1; base={'global_runs':'global','date_runs':'date','rec_runs':'recording','bout_runs':'bout'}[name]
            sg=S.bout if base=='bout' else S.rec
            last=runs_of(t,sg); r=t[last].copy(); seg=sg[last]; rf=f[last].copy()
            if base=='bout': pass
            gi,gb,ow=grp(S.G[base][last]); segb=gbounds(seg); segof=np.repeat(np.arange(len(segb)-1),np.diff(segb))
        else:
            mode={'rotation':0,'jitter5':1,'intervals':2,'each_whistle':3}[name]
            if name=='jitter5':
                last=runs_of(t,S.rec); runid=np.searchsorted(last,np.arange(len(t)))
        ge,gt,m,v,kp=_null(kind,t,f,gi,gb,k,nperm,sd,ret,r,seg,segb,segof,ow,rf,thin,S.s,S.e,S.rb,mode,5.0,runid,S.win,S.gap,S.ov,obs)
        return dict(obs=obs,ge=ge,gt=gt,mean=m,var=v,p=(1+ge)/(1+nperm),keep=kp,n=nperm)
def bh(p,mask=None):
    P=p[mask] if mask is not None else p.ravel(); n=len(P); o=np.argsort(P); q=P[o]*n/np.arange(1,n+1); q=np.minimum.accumulate(q[::-1])[::-1]
    Q=np.empty(n); Q[o]=np.minimum(q,1)
    if mask is None: return Q.reshape(p.shape)
    R=np.ones(p.shape); R[mask]=Q; return R
OFF=~np.eye(K,dtype=bool)
def z_(R): return (R['obs']-R['mean'])/np.sqrt(np.maximum(R['var'],1e-9))
