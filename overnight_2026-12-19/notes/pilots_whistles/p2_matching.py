import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from multiprocessing import Pool
j,S=load(); B=2000
BINS=[('0.25-1',.25,1),('1-10',1,10),('10-60',10,60),('60-600',60,600),('600+',600,1e5)]
def same(half,cellcol='cell',B=B,seed=0):
    rng=np.random.default_rng(seed); q=j[j.clean&j.type.isin(MAIN)]
    if half!='all': q=q[q.half==half]
    q=q[q[cellcol].map(q[cellcol].value_counts())>2]
    P=[];cells=[];off=0
    for c,g in q.groupby(cellcol):
        n=len(g); a,b=np.triu_indices(n,1); ix=g.index.to_numpy(); s=S[g.row0]; 
        D=dict(full=np.sqrt(((s[a]-s[b])**2).mean(1)),pitch=abs(g.pitch.to_numpy()[a]-g.pitch.to_numpy()[b]),dur=abs(g.ldur.to_numpy()[a]-g.ldur.to_numpy()[b]))
        z=s-s.mean(1,keepdims=True); D['shape']=np.sqrt(((z[a]-z[b])**2).mean(1))
        sn,co=g.snr.to_numpy(),g.contrast.to_numpy()
        P.append(pd.DataFrame(dict(D,c=len(cells),ia=a,ib=b,adj=(ix[b]-ix[a]==1),lag=g.start.to_numpy()[b]-g.end.to_numpy()[a],dsn=abs(sn[a]-sn[b]),dco=abs(co[a]-co[b]),mco=np.minimum(co[a],co[b]),msn=np.minimum(sn[a],sn[b]),rec=g.recording.iloc[0],type=g.type.iloc[0]))); cells.append(n)
    P=pd.concat(P,ignore_index=True); V=['full','pitch','dur','shape']
    A=demean(P[V+['dsn','dco','mco','msn']].to_numpy(),P.c.to_numpy()); E=np.stack([resid(A[:,k],A[:,4:]) for k in range(4)],1); sd=P[V].mean().to_numpy()
    sel={n:(P.lag.between(l,h,inclusive='left')&(P.adj if h<=10 else True)).to_numpy() for n,l,h in BINS}
    sel['0.25-1 pooled']=sel['0.25-1']
    # index lookup for permuting contours inside cells
    start=np.r_[0,np.cumsum([n*(n-1)//2 for n in cells])]; nn=np.array(cells); c=P.c.to_numpy(); ia,ib=P.ia.to_numpy(),P.ib.to_numpy(); w=np.r_[0,np.cumsum(nn)]
    def idx(a,b): a,b=np.minimum(a,b),np.maximum(a,b); n=nn[c_]; return start[c_]+a*n-a*(a+1)//2+b-a-1
    use=np.flatnonzero(np.any([sel[n] for n,_,_ in BINS[:4]],0)); c_=c[use]; a_,b_=ia[use],ib[use]; ss={n:sel[n][use] for n,_,_ in BINS[:4]}
    def st(Eu): 
        m={n:Eu[ss[n]].mean(0) for n in ss}; return np.stack([m['0.25-1'],m['1-10'],m['10-60'],m['60-600'],m['0.25-1']-m['1-10'],m['1-10']-m['60-600']])
    T=st(E[use]); N=np.empty((B,)+T.shape); cid=np.repeat(np.arange(len(nn)),nn)
    for k in range(B):
        pm=np.argsort(cid+rng.random(len(cid)))-np.repeat(w[:-1],nn); N[k]=st(E[idx(pm[w[c_]+a_],pm[w[c_]+b_])])
    out=[]
    for i,n in enumerate(['0.25-1','1-10','10-60','60-600','fast-minus-slow','1-10 minus 60-600']):
        for k,v in enumerate(V):
            p=(1+(abs(N[:,i,k]-N[:,i,k].mean())>=abs(T[i,k]-N[:,i,k].mean())).sum())/(B+1)
            m=sel[n] if n in sel else (sel['0.25-1'] if i==4 else sel['1-10'])
            out.append(dict(test=n,y=v,half=half,beta=(T[i,k]-N[:,i,k].mean())/sd[k],p=p,n=int(m.sum()),pflip=flip_p(E[m,k],P.rec[m].to_numpy(),rng) if i<4 else np.nan,recs=P.rec[m].nunique()))
    return pd.DataFrame(out),(P,E,sel,V,sd)
def subrep(half,B=5000):
    rng=np.random.default_rng(1); q=j[j.type.isin(MAIN)]; q=q if half=='all' else q[q.half==half]; lab=q['sub'].to_numpy(); ix=pd.Series(np.arange(len(q)),q.index)
    c=pd.factorize(q.tcell)[0]; o=np.argsort(c,kind='stable'); out=[]
    for n,l,h in BINS[:2]+[('fast-minus-slow',0,0)]:
        def sel(l,h): b=q.index[(q.ptype==q.type)&q.gap.between(l,h,inclusive='left')&((q.prev)==(q.index-1))]; return ix[b].to_numpy()
        s=[(sel(l,h),1)] if h else [(sel(.25,1),1),(sel(1,10),-1)]
        f=lambda L:sum(w*(L[b]==L[b-1]).mean() for b,w in s); T=f(lab); N=[]
        for _ in range(B):
            L=np.empty_like(lab); L[o]=lab[np.lexsort((rng.random(len(c)),c))]; N.append(f(L))
        N=np.array(N); out.append(dict(test=n,half=half,obs=T,beta=T-N.mean(),p=(1+(abs(N-N.mean())>=abs(T-N.mean())).sum())/(B+1),n=sum(len(b) for b,_ in s)))
    return pd.DataFrame(out)
def cross(half,cellcol,B=5000):
    """different-type neighbours. rB residual from cell mean; tests: shift of B toward A, of A toward B, and covariation."""
    rng=np.random.default_rng(2); q=j[j.clean&j.type.isin(MAIN)]; q=q if half=='all' else q[q.half==half]; q=q[q[cellcol].map(q[cellcol].value_counts())>1].copy()
    ix=pd.Series(np.arange(len(q)),q.index); c=pd.factorize(q[cellcol])[0]; n=np.bincount(c); o=np.argsort(c,kind='stable'); rec=q.recording.to_numpy(); out=[]
    for y in ['pitch','core']:
        A=demean(q[[y,'snr','contrast']].to_numpy(),c); r=resid(A[:,0],A[:,1:]); r=r*(n/(n-1))[c]; mu=q[y].to_numpy()-A[:,0]
        for bn,l,h in [('0-1',0,1),('1-10',1,10),('10-60',10,60)]:
            b=q.index[(q.ptype!=q.type)&q.gap.between(l,h,inclusive='left')&q.prev.isin(q.index)]; ib=ix[b].to_numpy(); ia=ix[q.prev[b]].to_numpy(); sg=np.sign(mu[ia]-mu[ib])
            f=lambda r:np.array([(sg*r[ib]).mean(),(-sg*r[ia]).mean(),np.corrcoef(r[ia],r[ib])[0,1]]); T=f(r); N=np.empty((B,3))
            for k in range(B):
                z=np.empty_like(r); z[o]=r[np.lexsort((rng.random(len(c)),c))]; N[k]=f(z)
            sc=[sg*r[ib],-sg*r[ia],r[ia]*r[ib]]
            for i,nm in enumerate(['B toward A','A toward B','covary']): out.append(dict(cell=cellcol,test=nm,bin=bn,y=y,half=half,beta=T[i]-N[:,i].mean(),p=max((1+(abs(N[:,i]-N[:,i].mean())>=abs(T[i]-N[:,i].mean())).sum())/(B+1),flip_p(sc[i],rec[ib],rng)),n=len(ib)))
    return pd.DataFrame(out)
def job(a): return (a[0],globals()[a[0]](*a[1:]) if a[0]!='same' else same(*a[1:])[0])
if __name__=='__main__':
    H=['disc','held','all']; J=[('same',h) for h in H]+[('subrep',h) for h in H]+[('cross',h,c) for h in H for c in ['cell','tcell']]
    with Pool(6) as P: R=P.map(job,J,chunksize=1)
    pd.set_option('display.width',250)
    for k,keys in [('same',['test','y']),('subrep',['test']),('cross',['cell','test','bin','y'])]:
        r=pd.concat([x for n,x in R if n==k]); 
        if k=='same': r['p']=r[['p','pflip']].max(axis=1)      # both nulls must agree
        W=combine(r,keys,name='P2 '+k); 
        if k=='subrep': W['obs']=r[r.half=='all'].set_index('test').obs
        print(W.round(4).to_string()); W.to_csv(O+f'/p2_{k}.csv')
    # per type, fast/slow relative distance
    _,(P_,E,sel,V,sd)=same('all',B=2); print('per type: mean relative contour distance change (full RMSE / its mean)')
    print(pd.DataFrame([dict(type=t,**{n:f"{E[sel[n]&(P_.type==t).to_numpy(),0].mean()/sd[0]:.3f} (n={int((sel[n]&(P_.type==t)).sum())})" for n,_,_ in BINS}) for t in MAIN]).to_string()); print('mean RMSE st, |dpitch| st, |dlogdur|, shape:',sd)
