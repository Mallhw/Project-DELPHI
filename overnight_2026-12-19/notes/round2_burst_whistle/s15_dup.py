"""2023: count each sound once when two hydrophones caught it; linked = linked on either / on a random one. Also drop clips with 100 Hz machine pulses or near-regular 10/20 ms pulses."""
import sys; sys.argv=["x","lo",".8"]
from s10_tests import *
A=H[(H["shape"]=="NSW_1")&~H.hyd.isin(FAULT)&(H.n>=600)&(H.year==2023)].copy(); A["t"]=A.start_time+A.s*.005; A=A.sort_values("t"); A["ev"]=(A.t.diff()>1).cumsum(); g=[]
for ev,x in A.groupby("ev"): g+= [x.iloc[:1]] if x.hydrophone.nunique()>1 else [x]
U=pd.concat(g); ob,z=shift(U); print("2023 unique",len(U),"linked",U.lk.sum(),round(U.lk.mean(),3),"CI",boot(U,0).round(3),"shift",round(z.mean()/len(U),3),"p",pv(ob,z)); print("seen on both hydrophones",(A.groupby("ev").hydrophone.nunique()>1).sum())
M=H[~H.hyd.isin(FAULT)&(H.n>=600)]; J=pd.read_parquet(OUT+"props.parquet"); bad=set(J.cid[((J.ipi-10).abs()<.15)|((J.ipi-5).abs()<.05)&(J.cv<.05)]); print("clips with machine-like pulses in measured bursts",len(bad)); Q=M[(M["shape"]=="NSW_1")&~M.cid.isin(bad)]; print(Q.groupby("year").lk.agg(["size","mean"]).round(3).to_dict("index"))
for nm,q in (("first half of clips",M[M.cid%2==0]),("second half",M[M.cid%2==1])): print(nm,q[q["shape"]=="NSW_1"].groupby("year").lk.agg(["size","mean"]).round(3).to_dict("index"))
ev=pd.read_parquet("/Users/matt/Worker/research/research_notes/OpenWhistle breakthrough methods/pilots_clicks/out/whistles.parquet",columns=["cid"]).cid.map(d.year).value_counts(); O=M[M["shape"]!="NSW_1"]; rate=dict(SW_Luna=.040,SW_Neo=.047,SW_Dana=.026,SW_Nikita=.007,SW_Nana=.0,SW_Yosefa=.0)
for y in (2019,2020,2021,2023):
    g=O[O.year==y]; e=0
    for t,x in g.groupby("shape"): ov=np.mean([any(b>=q.s-30 and b<=q.s+q.d-60 for a,b,_ in bd.get(q.cid,[])) for q in x.sample(min(1500,len(x)),random_state=0).itertuples()]); e+=ev[y]*len(x)/len(g)*ov*rate[t]
    print(y,"false linked NSW_1 expected from bursts pasted on other shapes (shape-specific)",round(e,1),"observed",M[(M.year==y)&(M["shape"]=="NSW_1")].lk.sum())
