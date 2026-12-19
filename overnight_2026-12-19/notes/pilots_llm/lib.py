"""Shared code: labelled sequences, folds, count models, HMM, small neural nets, bootstrap."""
import os,math,numpy as np,pandas as pd,torch,torch.nn as nn,torch.nn.functional as F
from collections import defaultdict
torch.set_num_threads(2)
H=os.path.dirname(os.path.abspath(__file__)); OUT=H+'/out'
torch.mps.set_per_process_memory_fraction(.12); DEV='mps'; NF=5; SEED=20261219
CSV='/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv'
def labelled(join=.25):
    d=pd.read_csv(CSV).sort_values(['recording','start_s']).reset_index(drop=True)
    grp=np.zeros(len(d),int); k=-1
    for r,q in d.groupby('recording'):
        op={}
        for i,s,e,t in zip(q.index,q.start_s,q.end_s,q.type):
            if t in op and s-op[t][1]<join: grp[i]=op[t][0]; op[t][1]=max(op[t][1],e)
            else: k+=1; grp[i]=k; op[t]=[k,e]
    d['grp']=grp
    j=d.groupby('grp').agg(recording=('recording','first'),date=('date','first'),type=('type','first'),start=('start_s','min'),end=('end_s','max'),n=('type','size'),id0=('whistle_id','first')).sort_values(['recording','start']).reset_index(drop=True)
    j['gap']=j.start-j.groupby('recording').end.cummax().groupby(j.recording).shift()   # silence since everything before it
    T=sorted(j.type.unique()); j['y']=j.type.map({t:i for i,t in enumerate(T)})
    return j,T
def folds(j,by='recording'):
    """recordings (or dates) dealt at random to 5 folds, largest first so that folds have similar sizes"""
    rng=np.random.default_rng(SEED); s=j.groupby(by).size(); s=s.iloc[rng.permutation(len(s))].sort_values(ascending=False,kind='stable')
    f={}
    for a in range(0,len(s),NF):
        for r,k in zip(s.index[a:a+NF],rng.permutation(NF)): f[r]=int(k)
    return j[by].map(f).to_numpy()
def seqs(y,rec):
    ch=np.flatnonzero(np.r_[True,rec[1:]!=rec[:-1]]); return [y[a:b] for a,b in zip(ch,np.r_[ch[1:],len(y)])]
def shuffle_within(y,rec,seed):
    rng=np.random.default_rng(seed); y=y.copy(); ch=np.r_[np.flatnonzero(np.r_[True,rec[1:]!=rec[:-1]]),len(y)]
    for a,b in zip(ch[:-1],ch[1:]): y[a:b]=y[a:b][rng.permutation(b-a)]
    return y
# ---------- count models. All return P [n_items,K] for every position of every sequence (position 0 included)
class NGram:
    """order = number of previous symbols used + 1. kind 'mp': hierarchical Dirichlet back-off (MacKay-Peto) with strength s;
    'kn': interpolated Kneser-Ney with discount s"""
    def __init__(S,order,K,kind='mp',s=5.): S.o,S.K,S.kind,S.s=order,K,kind,s
    def fit(S,Q):
        S.c=[defaultdict(lambda:np.zeros(S.K)) for _ in range(S.o)]
        for q in Q:
            q=[-1]+[int(v) for v in q]                       # -1 = start of sequence
            for i in range(1,len(q)):
                for m in range(S.o):
                    if i-m<0: break
                    S.c[m][tuple(q[i-m:i])][q[i]]+=1
        if S.kind=='kn':                                     # lower orders use continuation counts
            for m in range(S.o-1):
                n=defaultdict(lambda:np.zeros(S.K))
                for h,v in S.c[m+1].items(): n[h[1:]]+=(v>0)
                for h,v in S.c[m].items():
                    if h and h[0]==-1: n[h]=v                # contexts that start at the beginning have no longer context
                S.c[m]=n
        S.c=[dict(c) for c in S.c]; S.memo={}; return S
    def p(S,h):
        if h in S.memo: return S.memo[h]
        b=S.p(h[1:]) if len(h) else np.full(S.K,1/S.K)
        c=S.c[len(h)].get(h)
        if c is None or c.sum()==0: r=b
        elif S.kind=='mp': r=(c+S.s*b)/(c.sum()+S.s)
        else: r=(np.maximum(c-S.s,0)+S.s*(c>0).sum()*b)/c.sum()
        S.memo[h]=r; return r
    def pred(S,Q): return np.concatenate([np.stack([S.p(tuple(([-1]+[int(v) for v in q[:i]])[-(S.o-1):]) if S.o>1 else ()) for i in range(len(q))]) for q in Q])
def cache_pred(Q,pu,alpha,half):
    """what has been heard so far in THIS sequence (exponentially forgotten, half-life in whistles), smoothed to the global rates"""
    d=.5**(1/half); out=[]
    for q in Q:
        c=np.zeros(len(pu))
        for v in q: out.append((c+alpha*pu)/(c.sum()+alpha)); c*=d; c[int(v)]+=1
    return np.array(out)
def repeat_pred(Q,pu,r):
    out=[]
    for q in Q:
        out.append(pu)
        for v in q[:-1]: p=(1-r)*pu.copy(); p[int(v)]+=r; out.append(p)
    return np.array(out)
class HMM:
    def __init__(S,N,K,seed=0,a=.1): S.N,S.K,S.seed,S.a=N,K,seed,a
    def fit(S,Q,it=60):
        g=torch.Generator().manual_seed(S.seed); n,k=S.N,S.K; D=torch.float64
        L=max(map(len,Q)); X=torch.zeros(len(Q),L,dtype=torch.long); M=torch.zeros(len(Q),L,dtype=D)
        for i,q in enumerate(Q): X[i,:len(q)]=torch.tensor(q.astype(int)); M[i,:len(q)]=1
        nz=lambda x:x/x.sum(-1,keepdim=True)
        pi=nz(torch.rand(n,generator=g,dtype=D)+1); A=nz(torch.rand(n,n,generator=g,dtype=D)+torch.eye(n,dtype=D)*n*.5); B=nz(torch.rand(n,k,generator=g,dtype=D)**3+.01)
        for _ in range(it):
            E=B.T[X]; E=torch.where(M[...,None]>0,E,torch.ones_like(E)); al=[];c=[]
            a=pi*E[:,0]; 
            for t in range(L):
                if t: a=(a@A)*E[:,t]
                z=a.sum(1,keepdim=True); a=a/z; al.append(a); c.append(z)
            b=torch.ones(len(Q),n,dtype=D); ga=[None]*L; xi=torch.zeros(n,n,dtype=D)
            for t in range(L-1,-1,-1):
                ga[t]=al[t]*b*M[:,t:t+1]
                if t: 
                    w=E[:,t]*b/c[t]; xi+=((al[t-1]*M[:,t:t+1]).T@w)*A; b=torch.where(M[:,t:t+1]>0,w@A.T,b)
            G=torch.stack([x/x.sum(1,keepdim=True).clamp(min=1e-30) for x in ga],1)*M[...,None]
            pi=nz(G[:,0].sum(0)+S.a); A=nz(xi+S.a); B=nz(torch.zeros(k,n,dtype=D).index_add_(0,X.reshape(-1),G.reshape(-1,n)).T+S.a)
        S.pi,S.A,S.B=pi.numpy(),A.numpy(),B.numpy(); return S
    def pred(S,Q):
        out=[]
        for q in Q:
            a=S.pi
            for v in q: out.append(a@S.B); a=a*S.B[:,int(v)]; a=(a/a.sum())@S.A
        return np.array(out)
# ---------- neural nets, always predicting the symbol after a window of at most `ctx` symbols
class TF(nn.Module):
    def __init__(S,K,d=64,L=2,h=4,drop=.2,ctx=64,nextra=0):
        super().__init__(); S.ctx=ctx; S.e=nn.Embedding(K+2,d); S.pos=nn.Embedding(ctx+1,d); S.x=nn.Linear(nextra,d) if nextra else None
        l=nn.TransformerEncoderLayer(d,h,4*d,drop,'gelu',batch_first=True,norm_first=True); S.t=nn.TransformerEncoder(l,L,enable_nested_tensor=False); S.n=nn.LayerNorm(d); S.o=nn.Linear(d,K); S.dr=nn.Dropout(drop)
        for m in [S.e,S.pos]: nn.init.normal_(m.weight,std=.02)
        S.register_buffer('mask',torch.triu(torch.ones(ctx+1,ctx+1,dtype=torch.bool),1))
    def forward(S,w,x=None):                                  # windows are right-aligned: last column = most recent symbol
        n=w.shape[1]; K=S.e.num_embeddings-2; h=S.e(w)+S.pos(torch.arange(n-1,-1,-1,device=w.device))   # position = distance from target
        if S.x is not None: h=h+S.x(x)
        pad=w==K+1; am=S.mask[:n,:n]; am=am[None]|pad[:,None,:]; am=am&~torch.eye(n,dtype=torch.bool,device=w.device)[None]
        h=S.t(S.dr(h),mask=am.repeat_interleave(S.t.layers[0].self_attn.num_heads,0)); return S.o(S.n(h[:,-1]))
class LSTM(nn.Module):
    def __init__(S,K,d=64,L=1,drop=.2,ctx=64,nextra=0):
        super().__init__(); S.ctx=ctx; S.e=nn.Embedding(K+2,d); S.x=nn.Linear(nextra,d) if nextra else None; S.r=nn.LSTM(d,d,L,batch_first=True); S.dr=nn.Dropout(drop); S.o=nn.Linear(d,K)
    def forward(S,w,x=None):
        h=S.e(w); h=h+S.x(x) if S.x is not None else h
        return S.o(S.dr(S.r(S.dr(h))[0][:,-1]))
class Windows:
    """for every target i: previous symbols in the same sequence. symbols 0..K-1, K = start marker, K+1 = padding"""
    def __init__(S,Q,K,ctx,X=None):
        S.K,S.ctx=K,ctx; y=np.concatenate(Q); ln=np.concatenate([np.arange(len(q)) for q in Q]); S.y,S.n=y.astype(np.int64),ln; N=len(y)
        idx=np.arange(N)[:,None]-np.arange(ctx,0,-1)[None]; ok=np.arange(ctx,0,-1)[None]<=ln[:,None]
        S.W=np.where(ok,y[np.clip(idx,0,None)],K+1).astype(np.int64); S.X=None
        if X is not None: S.X=np.where(ok[...,None],X[np.clip(idx,0,None)],0).astype(np.float32); S.Xn=X     # X[i] = features of item i
    def get(S,ix,k,rng=None,bag=None,swap=None):
        """k: context length per row. bag: None | 'all' | 'butlast' (order of the context permuted)"""
        av=np.minimum(S.n[ix],np.minimum(k,S.ctx))
        if swap: ix=S.donor(ix,av,rng)                            # context taken from a random OTHER sequence of the same recording condition
        W=S.W[ix]; n=W.shape[1]; av=np.minimum(av,S.n[ix]); X=S.X[ix] if S.X is not None else None
        col=n-np.arange(n)[None]; keep=col<=av[:,None]
        if bag:
            r=rng.random(W.shape); r[~keep]=-1                   # padding stays left
            if bag=='butlast': r[:,-1]=np.where(av>0,2,-1)
            o=np.argsort(r,1,kind='stable'); W=np.take_along_axis(np.where(keep,W,S.K+1),o,1)
            if X is not None: X=np.take_along_axis(X,o[...,None],1)
        W=np.where(keep,W,S.K+1); W=np.concatenate([np.full((len(W),1),S.K+1),W],1)
        st=n-av; W[np.arange(len(W)),st]=S.K                      # marker just before the first visible symbol
        m=int(av.max())+1 if len(av) else 1; W=W[:,-m:]
        return W,(np.concatenate([np.zeros((len(W),1,X.shape[2]),np.float32),X],1)[:,-m:] if X is not None else None)
def add_groups(w,grp,seq):
    w.g,w.sq=np.unique(grp,return_inverse=True)[1],seq; w.o={}
    for g in np.unique(w.g): i=np.flatnonzero(w.g==g); i=i[np.argsort(w.n[i],kind='stable')]; w.o[g]=(i,w.n[i])
    def donor(ix,av,rng):
        out=np.empty(len(ix),int)
        for g in np.unique(w.g[ix]):
            m=w.g[ix]==g; i,n=w.o[g]; lo=np.searchsorted(n,av[m],'left'); 
            for _ in range(6):                                    # same length available; redraw if it hit the same sequence
                lo_=np.minimum(lo,len(i)-1); c=i[lo_+(rng.random(m.sum())*(len(i)-lo_)).astype(int)]
                if _==0: r=c
                else: b=w.sq[r]==w.sq[ix[m]]; r=np.where(b,c,r)
            out[m]=r
        return out
    w.donor=donor; return w
def train(net,tr,va,epochs=60,bs=256,lr=2e-3,wd=.05,seed=0,bag=None,pat=8,trunc=.5,steps=None,verbose=False,maxk=None,first=False,bucket=False,swap=None):
    """trunc: share of training windows cut to a random shorter context, so the same net can be scored at every length"""
    torch.manual_seed(seed); rng=np.random.default_rng(seed); net.to(DEV); opt=torch.optim.AdamW(net.parameters(),lr=lr,weight_decay=wd,betas=(.9,.98)); maxk=maxk or net.ctx
    n=len(tr.y); spe=steps or math.ceil(n/bs); tot=epochs*spe; sch=torch.optim.lr_scheduler.LambdaLR(opt,lambda s:min(1,(s+1)/100)*(.5+.5*math.cos(math.pi*min(1,s/tot)))+.02)
    best=(1e9,None,0)
    for ep in range(epochs):
        net.train(); P=rng.permutation(n)
        if bucket:                                            # similar context lengths together (speed only)
            P=np.concatenate([q[np.argsort(tr.n[q],kind='stable')] for q in np.array_split(P,max(1,n//(bs*16)))]); B=[P[a:a+bs] for a in range(0,n,bs)]; P=np.concatenate([B[i] for i in rng.permutation(len(B))])
        for s in range(spe):
            ix=P[s*bs:(s+1)*bs] if (s+1)*bs<=n or s*bs<n else rng.integers(0,n,bs)
            k=np.where(rng.random(len(ix))<trunc,np.floor(np.exp(rng.random(len(ix))*math.log(maxk+1))).astype(int)-(rng.random(len(ix))<.15),maxk); k=np.clip(k,0,maxk)
            W,X=tr.get(ix,k,rng,bag,swap); l=F.cross_entropy(net(torch.tensor(W,device=DEV),None if X is None else torch.tensor(X,device=DEV)),torch.tensor(tr.y[ix],device=DEV))
            opt.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(net.parameters(),1.); opt.step(); sch.step()
        if DEV=='mps': torch.mps.empty_cache()
        p=predict(net,va,maxk,bag,seed=1,swap=swap); v=-np.log2(p[np.arange(len(p)),va.y])[va.n>=(0 if first else 1)].mean()
        if verbose: print('  ep',ep,round(v,4),flush=True)
        if v<best[0]-1e-5: best=(v,{a:b.detach().clone() for a,b in net.state_dict().items()},ep)
        elif ep-best[2]>=pat: break
    net.load_state_dict(best[1]); return best[0],best[2]
@torch.no_grad()
def predict(net,w,k=None,bag=None,seed=0,bs=2048,ix=None,swap=None):
    net.eval(); rng=np.random.default_rng(seed); out=[]; ix=np.arange(len(w.y)) if ix is None else ix; k=net.ctx if k is None else k
    o=np.argsort(np.minimum(w.n[ix],k),kind='stable'); inv=np.argsort(o); ix=ix[o]
    for a in range(0,len(ix),bs):
        W,X=w.get(ix[a:a+bs],np.full(len(ix[a:a+bs]),k),rng,bag,swap); out.append(torch.softmax(net(torch.tensor(W,device=DEV),None if X is None else torch.tensor(X,device=DEV)),-1).cpu().numpy())
    return np.concatenate(out)[inv].astype(np.float64)
# ---------- scoring
def bits(P,y): return -np.log2(np.clip(P[np.arange(len(y)),y],1e-12,1))
def noprev(P,prev):
    Q=P.copy(); Q[np.arange(len(P)),prev]=0; return Q/np.clip(Q.sum(1,keepdims=True),1e-12,None)
def boot(v,unit,B=2000,seed=0):
    """mean of v and 95% interval, resampling whole units (recordings / time blocks)"""
    u,i=np.unique(unit,return_inverse=True); s=np.bincount(i,v); n=np.bincount(i); rng=np.random.default_rng(seed); r=rng.integers(0,len(u),(B,len(u))); m=s[r].sum(1)/n[r].sum(1)
    return v.mean(),*np.quantile(m,[.025,.975])
