"""Primary tests A (shift) and B (shape) per year, timing, and controls."""
from common import *
LO,HI=-30,20; BAND=sys.argv[1] if len(sys.argv)>1 else "lo"; TH=float(sys.argv[2]) if len(sys.argv)>2 else .8; NS=2000
d=index().set_index("cid"); H=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT+"hits/*_h.parquet"))],ignore_index=True); Ball=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT+"hits/*_b.parquet"))],ignore_index=True); C=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT+"hits/*_c.parquet"))]).set_index("cid")
H=H[H.p>TH].sort_values("p",ascending=False).reset_index(drop=True)
def dedup(g):      # one whistle = the best shape; drop hits overlapping a better one by > half
    k=[]
    for q in g.itertuples():
        if all(min(q.s+q.d,r.s+r.d)-max(q.s,r.s)<.5*min(q.d,r.d) for r in k): k.append(q)
    return [q.Index for q in k]
H=H.loc[sum((dedup(g) for _,g in H.groupby("cid")),[])]
for c in ("year","hydrophone","start_time"): H[c]=H.cid.map(d[c])
H["n"]=H.cid.map(C.n); H["hyd"]=H.year.astype(str)+H.hydrophone; FAULT=("2023channel_2","2024channel_0")
B=Ball[Ball.band==BAND]; bd={k:g[["a","b","pk"]].values for k,g in B.groupby("cid")}
def W(cid,n):
    w=np.zeros(n,bool)
    for a,b,_ in bd.get(cid,[]): w[np.arange(int(max(a+1,b-HI)),int(b-LO)+1)%n]=True
    return w
def add(H):
    H=H.copy(); ws={}; o=[];e=[]
    for q in H.itertuples():
        if q.cid not in ws: ws[q.cid]=W(q.cid,q.n)
        lk=[(b-q.s,a-q.s,p) for a,b,p in bd.get(q.cid,[]) if a<q.s and LO<=b-q.s<=HI]; o.append(bool(lk)); e.append(max(lk,key=lambda z:z[2]) if lk else (np.nan,)*3)
    H["lk"]=o; H[["be","ba","bpk"]]=np.array(e,float); H["be"]*=5; H["ba"]*=5; return H,ws
H,WS=add(H)
def shift(G,ns=NS,seed=0):
    r=np.random.default_rng(seed); z=np.zeros(ns); ob=0
    for cid,g in G.groupby("cid"):
        n=g.n.iloc[0]; w=WS[cid]; ob+=w[g.s.values%n].sum() if w.any() else 0
        if w.any(): 
            dl=r.integers(200,n-200,ns); z+=w[(g.s.values[None]-dl[:,None])%n].sum(1)
    return ob,z
def boot(G,f,nb=1000,seed=0):
    r=np.random.default_rng(seed); g=G.groupby("cid"); k=g.lk.sum().values; n=g.size().values; ix=r.integers(0,len(k),(nb,len(k))); return np.percentile(k[ix].sum(1)/n[ix].sum(1),[2.5,97.5])
def blockperm(G,ns=NS,seed=0):
    r=np.random.default_rng(seed); y=G["shape"].eq("NSW_1"); f=lambda l,y:l[y].mean()-l[~y].mean(); ob=f(G.lk.values,y.values); z=[]; S=[[ (x.lk.values,(x["shape"]=="NSW_1").values) for _,x in g.groupby("cid")] for _,g in G.groupby("hyd")]
    for _ in range(ns):
        L=[];Y=[]
        for s in S: a,b=r.permutation(len(s)),r.permutation(len(s)); L+=[s[i][0] for i in a]; Y+=[s[i][1] for i in b]
        z.append(f(np.concatenate(L),np.concatenate(Y)))
    return ob,np.array(z)
pv=lambda o,z:min(1,2*min((1+(z>=o).sum())/(1+len(z)),(1+(z<=o).sum())/(1+len(z))))
if __name__=="__main__":
    print("band",BAND,"threshold",TH,"clips",len(C),"hours",C.n.sum()*.005/3600); print(H.groupby(["hyd","shape"]).size().unstack(fill_value=0).to_string())
    M=H[~H.hyd.isin(FAULT)&(H.n>=600)]; R=[]
    for y,g in list(M.groupby("year"))+[("all",M)]:
        a=g[g["shape"]=="NSW_1"]; o=g[g["shape"]!="NSW_1"]
        if not len(a): continue
        ob,z=shift(a); oo,zo=shift(o,300); db,zb=blockperm(g,NS if y!="all" else 300); e=a.be.dropna()
        R.append(dict(year=y,n=len(a),clips=a.cid.nunique(),linked=ob,rate=ob/len(a),lo=boot(a,0)[0],hi=boot(a,0)[1],shift_rate=z.mean()/len(a),ratio=ob/max(z.mean(),.01),pA=pv(ob,z),n_other=len(o),rate_other=oo/len(o),other_shift=zo.mean()/len(o),pB=pv(db,zb),end_med=e.median(),q25=e.quantile(.25),q75=e.quantile(.75),start_med=a.ba.median()))
    R=pd.DataFrame(R); print(R.round(3).to_string()); R.to_csv(OUT+f"primary_{BAND}_{TH}.csv",index=False)
    print("\nlinked share by shape and year"); print(M.pivot_table(index="shape",columns="year",values="lk",aggfunc=["mean","size"]).round(3).to_string())
    H.to_parquet(OUT+f"whistles_{BAND}_{TH}.parquet")
