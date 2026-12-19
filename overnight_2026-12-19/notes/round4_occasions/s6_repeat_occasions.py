import os,io,numpy as np,pandas as pd,soundfile as sf,pyarrow.parquet as pq
from scipy.stats import fisher_exact
H=os.path.dirname(os.path.abspath(__file__));rng=np.random.default_rng(2);W=pd.read_csv('/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv');E=pd.read_pickle(H+'/work/events_rated.pkl')
n=E[(E.type=='NSW_1')];e=n[n.elig]
print('route: full',fisher_exact([[60,51],[4,13]])[1],'both',fisher_exact([[92,19],[8,9]])[1]);print('worst case full/all events',64/len(n))
for q in E[E.elig&(E.type!='NSW_1')&E.code.isin(['F','P'])].itertuples():
    w=W[(W.recording==q.rec)&(W.end_s>q.anchor-.3)&(W.start_s<q.anchor+.6)];print('control call',q.type,q.code,q.rec,round(q.anchor,2),[(t,round(a,2),round(b,2)) for t,a,b in zip(w.type,w.start_s,w.end_s)])
def merge(W,gap=0.):
    R=[]
    for (r,t),g in W.sort_values('start_s').groupby(['recording','type']):
        a=b=None
        for s,f in zip(g.start_s,g.end_s):
            if a is not None and s<=b+gap: b=max(b,f)
            else:
                if a is not None: R.append((r,t,a,b))
                a,b=s,f
        R.append((r,t,a,b))
    return pd.DataFrame(R,columns=['rec','type','a','b'])
def rep(a,b,o_a,o_b,mode):
    """for events a..b: is there another event o with 1-10 s spacing"""
    if mode=='onset': D=np.abs(np.subtract.outer(a,o_a))
    else: D=np.maximum(np.subtract.outer(a,o_b),np.subtract.outer(o_a,b).T if False else (o_a[None]-b[:,None]))
    return ((D>=1)&(D<=10)).any(1)
def bytype(M,mode):
    o={};crit={}
    for (r,t),g in M.groupby(['rec','type']):
        y=rep(g.a.values,g.b.values,g.a.values,g.b.values,mode);o.setdefault(t,[]).append((y.sum(),len(y)));
        if len(y)>=4: crit.setdefault(t,[]).append(y.mean()>=.75)
    return {t:np.array(v) for t,v in o.items()},crit
def bs(v):
    i=rng.integers(0,len(v),(4000,len(v)));return np.percentile(v[i,0].sum(1)/v[i,1].sum(1),[2.5,97.5])
for gap,mode in ((0,'onset'),(0,'end-start'),(.5,'onset'),(.5,'end-start')):
    M=merge(W,gap);o,crit=bytype(M,mode);S=[]
    for _ in range(200 if gap==0 else 0):
        X=M.copy();X['type']=X.groupby('rec').type.transform(lambda s:rng.permutation(s.values));q,_c=bytype(X,mode);S.append({t:v[:,0].sum()/v[:,1].sum() for t,v in q.items()})
    S=pd.DataFrame(S);print(f'--- merge gap {gap}, {mode}')
    for t,v in o.items():
        lo,hi=bs(v);c=crit.get(t,[]);print(f'  {t}: {v[:,0].sum()}/{v[:,1].sum()} = {v[:,0].sum()/v[:,1].sum():.0%} ({lo:.0%}-{hi:.0%}) shuffled '+(f'{S[t].mean():.0%} ({S[t].quantile(.025):.0%}-{S[t].quantile(.975):.0%})' if len(S) else '')+f' | recs with >=4 and >=75%: {sum(c)}/{len(c)}')
    # rated events
    N=M[M.type=='NSW_1']
    def lab(q): 
        g=N[(N.rec==q.rec)&(N.a-.15<=q.anchor)&(N.b+.05>=q.anchor)];return g.index[0] if len(g) else -1
    z=e.assign(m=[lab(q) for q in e.itertuples()]);code=z[z.m>=0].groupby('m').code.agg(lambda s:'F' if 'F' in set(s) else s.iloc[0]);N=N.assign(code=code)
    for nm,S1,S2 in (('full->full',['F'],['F']),('full->any NSW_1',['F'],None),('both bursts->any NSW_1',['F','P'],None),('one/no burst->any NSW_1',['0','1'],None),('untested->any NSW_1','na',None)):
        v=[];cr=[]
        for r,g in N.groupby('rec'):
            x=g[g.code.isna()] if S1=='na' else g[g.code.isin(S1)];y=g if S2 is None else g[g.code.isin(S2)]
            if len(x): k=rep(x.a.values,x.b.values,y.a.values,y.b.values,mode);v.append((k.sum(),len(k)));cr+= [k.mean()>=.75] if len(x)>=4 else []
        v=np.array(v);lo,hi=bs(v);print(f'  {nm}: {v[:,0].sum()}/{v[:,1].sum()} = {v[:,0].sum()/v[:,1].sum():.0%} ({lo:.0%}-{hi:.0%}) | recs>=4: {sum(cr)}/{len(cr)}')
# anchor based, no merging
print('--- anchor events (fall start), dedupe 0.3 s');v={}
cod={}
for nm,S1 in (('full->any','F'),('one/none->any','01'),('both->any','FP')):
    v=[]
    for r,g in n.groupby('rec'):
        x=g[g.code.isin(list(S1))]
        if len(x): D=np.abs(np.subtract.outer(x.anchor.values,g.anchor.values));k=((D>=1)&(D<=10));v.append((k.any(1).sum(),len(x)));
        if S1=='F' and len(x):
            for c in np.where(k,g.code.astype(object).fillna('untestable').to_numpy(object)[None],'').ravel(): cod[c]=cod.get(c,0)+1
    v=np.array(v);print(nm,v.sum(0),bs(v).round(2))
f=n[n.code=='F'];v=[]
for r,g in f.groupby('rec'): D=np.abs(np.subtract.outer(g.anchor.values,g.anchor.values));v.append((((D>=1)&(D<=10)).any(1).sum(),len(g)))
v=np.array(v);print('full->full',v.sum(0),bs(v).round(2),'neighbours of full calls 1-10 s, by code',cod)
# ---- occasions in unlabelled set
R3=os.path.dirname(H)+'/round3_call';c=pd.read_pickle(R3+'/work/calls.pkl');c=c[c.form=='1V2F'];K=pd.read_csv(H+'/blind_H_unblinded.csv');m=pd.read_csv(R3+'/meta.csv');m['file']=m.file.str[:-8]
C=c.groupby(['file','row']).size().rename('calls').reset_index().merge(m,on=['file','row'])
A={}
def aud(f,r):
    if (f,r) not in A:
        P=pq.ParquetFile(f'/Users/matt/Worker/data/openwhistle/pretraining/data/{f}.parquet');b=0
        for g in range(P.num_row_groups):
            k=P.metadata.row_group(g).num_rows
            if b<=r<b+k: A[(f,r)]=sf.read(io.BytesIO(P.read_row_group(g,columns=['audio']).column(0)[r-b].as_py()['bytes']),dtype='float32')[0][::4].copy();break
            b+=k
    return A[(f,r)]
tot={}
for y,g in C.groupby('year'):
    g=g.sort_values('start_time').reset_index(drop=True);N=len(g);adj=np.zeros((N,N),bool);same=0;cs=[]
    t=np.sort(c[c.year==y]['abs'].values);blocks=1+(np.diff(t)>60).sum()
    for i in range(N):
        for j in range(i+1,N):
            if g.hydrophone[i]!=g.hydrophone[j]: continue
            a,b=max(g.start_time[i],g.start_time[j]),min(g.end_time[i],g.end_time[j])
            if b-a<1.5: continue
            X,Y=aud(g.file[i],g.row[i]),aud(g.file[j],g.row[j]);s=lambda Z,t0:Z[int((a-t0)*24000):int((b-t0)*24000)]
            u,v=s(X,g.start_time[i]),s(Y,g.start_time[j]);L=min(len(u),len(v));u,v=u[:L]-u[:L].mean(),v[:L]-v[:L].mean();k=1<<int(np.ceil(np.log2(2*L)));r=np.abs(np.fft.irfft(np.fft.rfft(u,k)*np.conj(np.fft.rfft(v,k)))).max()/np.sqrt((u@u)*(v@v));cs.append(round(float(r),2))
            if r<.3: adj[i,j]=adj[j,i]=True
            else: same+=1
    best=[]
    def grow(cl,cand):
        global best
        if len(cl)>len(best): best=cl
        for q,x in enumerate(cand):
            if len(cl)+len(cand)-q<=len(best): break
            grow(cl+[x],[z for z in cand[q+1:] if adj[x,z]])
    grow([],list(range(N)));print(y,'calls',g.calls.sum(),'clips',N,'hyd',g.hydrophone.value_counts().to_dict(),'60 s blocks',blocks,'time span s',g.start_time.min(),g.start_time.max(),'overlapping same-hyd pairs',len(cs),'corr',sorted(cs)[-5:],'different-audio pairs',int(adj.sum()//2),'=> min recordings',len(best),[(g.start_time[b],g.end_time[b]) for b in best])
