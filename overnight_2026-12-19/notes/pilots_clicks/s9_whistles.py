"""Pilot 3. Burst/train starts relative to whistles. Null 1: rotate the click events within the clip. Null 2: click events from another clip of the same year and similar length.
Reference = snap-like peaks, which no dolphin controls, to expose masking."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from multiprocessing import Pool
E=[-2,-1,-.5,-.25,0]; NB=["pre 2-1s","pre 1-.5","pre .5-.25","pre .25-0","during","post 0-.25","post .25-.5","post .5-1","post 1-2"]
def stat(t,w,solo=True):
    "t event starts; w whistles (t0,t1). Share of events in each bin; pre/post bins exclude times inside any whistle"
    if len(t)==0: return np.zeros(9)
    ins=((t[:,None]>=w[:,0])&(t[:,None]<w[:,1])).any(1); d=w[:,0]-t[:,None]; nx=np.where(d>0,d,99).min(1); e=t[:,None]-w[:,1]; pv=np.where(e>=0,e,99).min(1); o=np.zeros(9); o[4]=ins.sum(); f=~ins
    for j,(a,b) in enumerate(((1,2),(.5,1),(.25,.5),(0,.25))): o[j]=(f&(nx>a)&(nx<=b)).sum()
    for j,(a,b) in enumerate(((0,.25),(.25,.5),(.5,1),(1,2))): o[5+j]=(f&(pv>=a)&(pv<b)).sum()
    return o
def go(a):
    name,D,nb=a   # D: list of (events, whistles, dur, stratum)
    r=np.random.default_rng(0); ob=np.array([stat(t,w) for t,w,_,_ in D]); N1=np.zeros((nb,9));N2=np.zeros((nb,9)); st={}
    for i,d in enumerate(D): st.setdefault(d[3],[]).append(i)
    for b in range(nb):
        for t,w,du,s in D:
            N1[b]+=stat((t+r.uniform(0,du))%du,w); 
        for s,ii in st.items():
            q=r.permutation(ii)
            for i,j in zip(ii,q): N2[b]+=stat(D[j][0]/D[j][2]*D[i][2],D[i][1])
    O=ob.sum(0); n=sum(len(d[0]) for d in D); bs=np.array([ob[r.integers(0,len(ob),len(ob))].sum(0) for _ in range(300)])
    p=lambda N:2*np.minimum((1+(N>=O).sum(0))/(nb+1),(1+(N<=O).sum(0))/(nb+1)).clip(max=.5)
    return pd.DataFrame(dict(set=name,bin=NB,clips=len(D),n=n,obs=O.astype(int),rot=O/N1.mean(0),rot_lo=np.quantile(bs,.025,0)/N1.mean(0),rot_hi=np.quantile(bs,.975,0)/N1.mean(0),p_rot=p(N1),cross=O/N2.mean(0),p_cross=p(N2)))
if __name__=="__main__":
    c=pd.read_parquet(OUT+"clips.parquet").set_index("cid"); wh={}; A=[]
    for i,f in enumerate(FILES):
        d=pd.read_parquet(LAB+f,columns=["segment","t0","t1","det_conf","p_NSW_1"]); s=d.segment.str.split("/",expand=True); rg=[pq.ParquetFile(AUD+f).metadata.row_group(g).num_rows for g in range(pq.ParquetFile(AUD+f).num_row_groups)]; of=np.r_[0,np.cumsum(rg)]
        d["cid"]=i*1000+of[s[1].astype(int).values]+s[2].astype(int).values; A.append(d)
    A=pd.concat(A); A=A[A.cid.isin(c.index)]; print("whistle events",len(A),"clips",A.cid.nunique(),"len median",(A.t1-A.t0).median(),"conf q",A.det_conf.quantile([.05,.5]).tolist()); A=A[(A.t1-A.t0)<6]; A.to_parquet(OUT+"whistles.parquet")
    W_={k:g[["t0","t1"]].values for k,g in A.groupby("cid")}; cov={k:(np.maximum.accumulate(np.r_[w[:,1]]).max()-w[:,0].min())/c.dur[k] for k,w in W_.items()}
    R=pd.read_parquet(OUT+"runs.parquet"); S=strict(R); S["t"]=S.t0/1000
    S=S.sort_values(["cid","t0"]); S=S[~(S.groupby("cid").t0.diff()<250)]   # fragments of one run count once
    S=S[S.t>.05]                                                              # runs already going at clip start have no onset
    P=pd.read_parquet(OUT+"peaks_scored.parquet",columns=["cid","s","h","p","lab"]); P=P[(P.p<.2)&(P.lab==0)]; P=P[P.groupby("cid").cumcount(ascending=False)>=0]; P["t"]=P.s/96000
    def build(d,f=lambda k:True):
        o=[]
        for k,g in d.groupby("cid"):
            if k in W_ and f(k): o.append((np.sort(g.t.values),W_[k],c.dur[k],(c.year[k],int(np.log2(c.dur[k])*2))))
        return o
    bu,tr=S[S.gap<15],S[S.gap>=15]; sn=P[P.cid.isin(P.cid.drop_duplicates().sample(2500,random_state=0))]; sn=sn.groupby("cid").sample(frac=.3,random_state=0)
    med=bu.h.median(); ns={k:g[["t0","t1"]].values for k,g in A[A.p_NSW_1>.9].groupby("cid")}
    J=[("bursts discovery",build(bu[half(bu.cid)==0]),300),("bursts held-out",build(bu[half(bu.cid)==1]),300),("trains discovery",build(tr[half(tr.cid)==0]),300),("trains held-out",build(tr[half(tr.cid)==1]),300),
       ("bursts 2019-21",build(bu[bu.year<2022]),300),("bursts 2023-24",build(bu[bu.year>2022]),300),("bursts quiet half",build(bu[bu.h<=med]),300),("bursts loud half",build(bu[bu.h>med]),300),("SNAPS reference",build(sn),40)]
    x=[]
    for k,g in bu.groupby("cid"):
        if k in ns: x.append((np.sort(g.t.values),ns[k],c.dur[k],(c.year[k],int(np.log2(c.dur[k])*2))))
    J.append(("bursts vs NSW_1 only",x,300)); y=[(a,np.array([q for q in W_[k] if not (ns.get(k,np.zeros((0,2)))==q).all(1).any()]).reshape(-1,2),d,s) for (k,_),(a,_,d,s) in zip([z for z in bu.groupby("cid") if z[0] in W_],build(bu))]; y=[q for q in y if len(q[1])]; J.append(("bursts vs non-NSW_1",y,300))
    with Pool(8) as p: T=pd.concat(p.map(go,J,chunksize=1)); T.to_csv(OUT+"whistle_timing.csv",index=False); print(T.round(3).to_string())
    # does whistle confidence change when a burst overlaps? (detector corruption)
    b={k:g[["t0","t1"]].values/1000 for k,g in bu.groupby("cid")}; A["ov"]=[k in b and bool(((b[k][:,0]<e)&(b[k][:,1]>s)).any()) for k,s,e in zip(A.cid,A.t0,A.t1)]; q=A[A.cid.isin(b)]; print(q.assign(len=q.t1-q.t0).groupby("ov")[["det_conf","len"]].agg(["size","median","mean"]))
