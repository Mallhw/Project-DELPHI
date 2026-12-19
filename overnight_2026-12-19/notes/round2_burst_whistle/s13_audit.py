import sys; from audit import sheets; from common import *
d=index().set_index("cid"); H=pd.read_parquet(OUT+"whistles_lo_0.8.parquet"); H=H[(H.n>=600)&~H.hyd.isin(("2023channel_2","2024channel_0"))&(H.year<2024)]; r=np.random.default_rng(11); L=[]
for y in (2019,2020,2021,2023):
    g=H[H.year==y]; a=g[(g["shape"]=="NSW_1")&g.lk]; u=g[(g["shape"]=="NSW_1")&~g.lk]; a=a.iloc[r.permutation(len(a))[:10]]; L.append(a.assign(kind="case")); L.append(u.iloc[r.permutation(len(u))[:5]].assign(kind="unlinked"))
    for q in a.itertuples(): o=g[(g["shape"]!="NSW_1")&(g.hyd==q.hyd)&((g.d-q.d).abs()<=20)&(g.s>100)]; L.append(o.iloc[[r.integers(len(o))]].assign(kind="control"))
Q=pd.concat(L); Q=Q.iloc[r.permutation(len(Q))].reset_index(drop=True); Q.to_csv(OUT+"audit_key.csv"); cache={}
for c in sorted(set(Q.cid)): x,sr=load(c); q=Q[Q.cid==c]; a=max(0,int((q.s.min()*.005-1.2)*sr)); z=int((q.s.max()*.005+3)*sr); cache[c]=(a,x[a:z].copy(),sr,len(x))
def getx(c):
    a,x,sr,n=cache[c]; y=np.zeros(min(n,a+len(x)),"f4"); y[a:]=x; return y,sr
sheets(Q,"ow",getx); print(Q.kind.value_counts())
