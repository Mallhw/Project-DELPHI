import numpy as np,pandas as pd,os
O=os.path.dirname(os.path.abspath(__file__)); C='/Users/matt/Worker/projects/openwhistle-explorer/cache/'
MAIN=['SW_Luna','SW_Neo','SW_Nikita','SW_Yosefa','SW_Nana','SW_Dana','NSW_1']
def load():
    j=pd.read_parquet(O+'/joined.parquet'); raw=pd.read_parquet(O+'/raw.parquet')
    X=np.load(C+'labelled_contours64.npy'); f=pd.read_parquet(C+'labelled_contour_features.parquet')
    S=12*np.log2(np.where(np.isfinite(X),X,np.nan)/10000)        # semitones re 10 kHz
    r0=j.row0.to_numpy()
    F=f.iloc[r0].reset_index(drop=True); j['ok']=F.ok.to_numpy()
    s=S[r0]; j['pitch']=s.mean(1); j['core']=s[:,13:51].mean(1); j['fstart']=s[:,:4].mean(1); j['fend']=s[:,-4:].mean(1)
    j['frange']=s.max(1)-s.min(1); j['endslope']=s[:,-4:].mean(1)-s[:,44:48].mean(1)
    j['ldur']=np.log(F.dur.clip(lower=.05)); j['loops']=np.log(j.n); j['contrast']=F.contrast_db.to_numpy()
    j['snr']=j.snr.fillna(j.snr.median()).clip(lower=-10)
    # overlap of a unit with any OTHER unit in the recording
    ov=np.zeros(len(j),bool)
    for _,q in j.groupby('recording'):
        st,en=q.start.to_numpy(),q.end.to_numpy(); M=(st[:,None]<en[None])&(st[None]<en[:,None]); np.fill_diagonal(M,False); ov[q.index]=M.any(1)
    j['ov']=ov; j['clean']=(j.n==1)&j.ok&~ov&np.isfinite(j.pitch)
    g=j.groupby('recording'); j['pend']=g.end.transform(lambda e:e.shift().cummax()); j['gap']=j.start-j.pend
    j['ptype']=g['type'].shift(); j['prev']=np.where(j.ptype.notna(),np.arange(len(j))-1,-1)
    nb=(j.gap.isna())|(j.gap>10); j['bout']=nb.cumsum(); j['pos']=j.groupby('bout').cumcount()+1; j['blen']=j.groupby('bout').type.transform('size')
    j['cell']=j.recording+'|'+j['sub'].astype(str); j['tcell']=j.recording+'|'+j.type
    return j,S
def demean(M,c):
    c=pd.factorize(c)[0]; n=np.bincount(c); M=np.asarray(M,float); M=M[:,None] if M.ndim==1 else M
    return M-np.stack([np.bincount(c,M[:,k])/n for k in range(M.shape[1])],1)[c]
def resid(y,Z):
    return y if Z.shape[1]==0 else y-Z@np.linalg.lstsq(Z,y,rcond=None)[0]
def flip_p(score,cl,rng,B=10000):
    """two-sided sign-flip test on cluster totals; robust to dependence inside a cluster"""
    s=np.bincount(pd.factorize(cl)[0],score); s=s[s!=0]
    if len(s)<8: return np.nan
    T=abs(s.sum()); n=0
    for _ in range(4): n+=(np.abs(rng.choice([-1.,1.],(B//4,len(s)))@s)>=T-1e-12).sum()
    return (n+1)/(B+1)
def bh(p):
    p=np.asarray(p,float); q=np.full(len(p),np.nan); ok=np.isfinite(p); v=p[ok]; o=np.argsort(v); m=len(v)
    a=np.minimum.accumulate((v[o]*m/np.arange(1,m+1))[::-1])[::-1]; r=np.empty(m); r[o]=np.minimum(a,1); q[ok]=r; return q
def combine(R,keys,eff='beta',name=''):
    """R long with 'half' in disc/held/all -> wide, BH in discovery, Holm/Bonferroni in held-out for the discoveries."""
    W=R.pivot_table(index=keys,columns='half',values=[eff,'p','n'],dropna=False); W.columns=[a+'_'+b for a,b in W.columns]; W=W.dropna(subset=['p_disc','p_held'])
    W['q_disc']=bh(W.p_disc); W['q_all']=bh(W.p_all); k=(W.q_disc<.1).sum()
    W['replicated']=(W.q_disc<.1)&(W.p_held<.05/max(k,1))&(np.sign(W[eff+'_disc'])==np.sign(W[eff+'_held']))
    print(f'## {name}: {len(W)} tests; nominal p<.05 disc {(W.p_disc<.05).sum()}, held {(W.p_held<.05).sum()}; disc q<.1: {k}; replicated: {W.replicated.sum()}; all-data q<.05: {(W.q_all<.05).sum()}; sign agreement disc/held {np.mean(np.sign(W[eff+"_disc"])==np.sign(W[eff+"_held"])):.2f}, corr of effects {np.corrcoef(W[eff+"_disc"],W[eff+"_held"])[0,1]:.2f}')
    return W.sort_values('p_all')
