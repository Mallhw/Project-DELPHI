"""Controls and timing for the 2019-2024 result (secondary)."""
import sys; sys.argv=["x","lo",".8"]
from s10_tests import *
M=H[~H.hyd.isin(FAULT)&(H.n>=600)].copy(); A=M[M["shape"]=="NSW_1"]
r=np.random.default_rng(1)
print("median burst end - whistle start, clip-bootstrap 95% CI")
for y,g in list(A[A.lk].groupby("year"))+[("pooled",A[A.lk])]:
    G=[x.be.values for _,x in g.groupby("cid")]; b=[np.median(np.concatenate([G[i] for i in r.integers(0,len(G),len(G))])) for _ in range(2000)]; print(" ",y,len(g),g.be.median(),np.percentile(b,[2.5,97.5]))
print("burst ends around the whistle start, per 100 NSW_1 whistles, 50 ms bins -600..+600; then other shapes")
ed=np.arange(-600,601,50); 
def hist(G): 
    h=np.zeros(len(ed)-1)
    for q in G.itertuples(): 
        e=[(b-q.s)*5 for a,b,_ in bd.get(q.cid,[])]; h+=np.histogram(e,ed)[0]
    return h/len(G)*100
print(pd.DataFrame({**{y:hist(g) for y,g in A.groupby("year") if len(g)>5},"other":hist(M[M["shape"]!="NSW_1"].sample(8000,random_state=0))},index=ed[:-1]).round(1).to_string())
# duplicates across hydrophones
d23=A[A.year>=2023].copy(); d23["t"]=d23.start_time+d23.s*.005; D=d23.merge(d23,on="year",suffixes=("","2")); D=D[(D.hydrophone<D.hydrophone2)&((D.t-D.t2).abs()<1)]; print("2023 NSW_1 hits with a same-time partner on another hydrophone",len(D),D[["t","t2","lk","lk2","d","d2"]].round(2).to_string())
u=A[~A.index.isin(d23.merge(D[["cid2","s2"]].rename(columns=dict(cid2="cid",s2="s")),on=["cid","s"],how="inner").index)]
# one per clip; threshold; within clip
one=A.sort_values("p",ascending=False).groupby("cid").head(1); print("one hit per clip:",one.groupby("year").lk.agg(["size","mean"]).round(3).to_dict("index"))
A2=A.assign(blk=A.year.astype(str)+"_"+A.hydrophone+"_"+(A.start_time//60).astype(int).astype(str)); g=A2.groupby("blk"); print("distinct start-minute blocks",g.ngroups,"share of linked hits in the top 5 blocks",g.lk.sum().sort_values(ascending=False).head(5).sum()/A.lk.sum(),"| top-5 clips",A.groupby("cid").lk.sum().sort_values(ascending=False).head(5).sum()/A.lk.sum()); print(" block-bootstrap rate by year",{y:np.percentile([x.sum()/n.sum() for k,c in [(q.groupby("blk").lk.sum().values,q.groupby("blk").size().values)] for ix in r.integers(0,len(k),(1000,len(k))) for x,n in [(k[ix],c[ix])]],[2.5,97.5]).round(3) for y,q in A2.groupby("year") if len(q)>5})
both=[c for c in A.cid.unique() if (M[M.cid==c]["shape"]!="NSW_1").any()]; q=M[M.cid.isin(both)]; print("clips holding both NSW_1 and another shape:",len(both),q.groupby([q["shape"]=="NSW_1"]).lk.agg(["size","mean"]).round(3).to_dict("index"))
y=(q["shape"]=="NSW_1").values; o=q.lk[y].mean()-q.lk[~y].mean(); z=[]
ix=[v for v in q.groupby("cid").indices.values()]
for _ in range(2000):
    w=y.copy()
    for v in ix: w[v]=y[r.permutation(v)]
    z.append(q.lk.values[w].mean()-q.lk.values[~w].mean())
print(" within-clip shape permutation: diff",round(o,3),"p",pv(o,np.array(z)))
# expected artefact: bursts sitting on whistles that are NOT NSW_1 turn ~4.5% of them into linked calls (injection, worst case Neo/Luna)
oth=M[M["shape"]!="NSW_1"]
def over(G): return np.mean([any(b>=q.s-30 and b<=q.s+q.d-60 for a,b,_ in bd.get(q.cid,[])) for q in G.itertuples()])
ev=pd.read_parquet("/Users/matt/Worker/research/research_notes/OpenWhistle breakthrough methods/pilots_clicks/out/whistles.parquet",columns=["cid"]); ev["year"]=ev.cid.map(d.year)
for y,g in oth.groupby("year"):
    s=g.sample(min(3000,len(g)),random_state=0); ov=over(s); n=(ev.year==y).sum(); print(y,"share of other whistles with a burst ending on them",round(ov,4),"| detector whistle events",n,"-> expected false linked NSW_1 (4.7% each)",round(n*ov*.047,1),"observed linked",A[(A.year==y)].lk.sum())
for th in (.5,.7,.9): 
    import subprocess
for th in (.9,.95): print("threshold",th,A[A.p>th].groupby("year").lk.agg(["size","mean"]).round(3).to_dict("index"))
