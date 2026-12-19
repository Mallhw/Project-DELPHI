import pandas as pd,numpy as np
d=pd.read_parquet('/Users/matt/Worker/projects/openwhistle-explorer/cache/pretraining_index.parquet');x=d[d.year>=2023].copy()
x['s']=(x.start_time/0.4).round().astype(int); x['e']=(x.end_time/0.4).round().astype(int); x['D']=x.duration
r={}
for k in [0]+[q for q in range(-40,41) if abs(q)>=10]:
    tot={'exact':0,'exact_long12':0,'start_only':0,'end_only':0}; sec=0;ov=0
    for y in (2023,2024):
        a=x[(x.year==y)&(x.hydrophone=='channel_0')&(x.s>0)];b=x[(x.year==y)&(x.hydrophone=='channel_1')&(x.s>0)].copy();b['s']+=k;b['e']+=k
        m=a.merge(b,on=['s','e']);tot['exact']+=len(m);tot['exact_long12']+=(m.D_x>12).sum();sec+=m.D_x.sum()
        m=a.merge(b,on='s');tot['start_only']+=(m.e_x!=m.e_y).sum(); m=a.merge(b,on='e');tot['end_only']+=(m.s_x!=m.s_y).sum()
        H=lambda q:np.histogram(q,bins=8000,range=(0,8000))[0]
        ca=np.zeros(8000);cb=np.zeros(8000)
        np.add.at(ca,a.s.values,1);np.add.at(ca,np.minimum(a.e.values,7999),-1);np.add.at(cb,np.clip(b.s.values,0,7999),1);np.add.at(cb,np.clip(b.e.values,0,7999),-1)
        ov+=(np.cumsum(ca)*np.cumsum(cb)).sum()*.4
    r[k]=dict(tot,exact_sec=sec,overlap_h=ov/3600)
R=pd.DataFrame(r).T; n=R.drop(0); print(pd.DataFrame({'observed':R.loc[0],'shift mean':n.mean(),'shift sd':n.std(),'excess':R.loc[0]-n.mean()}).round(1))
