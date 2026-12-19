import pandas as pd,numpy as np,os,io
O=os.path.dirname(os.path.abspath(__file__)); d=pd.read_parquet(O+'/raw.parquet')
g=d.groupby('recording')
d['dt_on']=g.start_s.diff(); d['psub']=g.subtype.shift(); d['pdur']=g.duration_s.shift(); d['psnr']=g.snr_db.shift()
s=d[(d.type==d.ptype)]
o=s[s.gap<0]
print('same-type overlaps',len(o),'by type',o.type.value_counts().to_dict()); print('same subtype frac',(o.subtype==o.psub).mean(),'baseline adj gap .25-2:',(s.subtype==s.psub)[s.gap.between(.25,2)].mean(),' raw gap 0-.25',(s.subtype==s.psub)[s.gap.between(0,.25)].mean())
print('onset diff quantiles',o.dt_on.describe().round(3).to_dict())
for t in ['SW_Luna','SW_Neo','SW_Nikita','SW_Nana','SW_Yosefa','NSW_1']:
    q=s[s.type==t]; print(t,'IOI hist .1 bins to 2.5',np.histogram(q.dt_on,np.arange(0,2.6,.1))[0])
print(o.sample(25,random_state=0)[['recording','start_s','end_s','gap','dt_on','duration_s','pdur','type','psub','subtype','snr_db','psnr']].to_string())
# date / duration heterogeneity
print((o.groupby('date').size()/d.groupby('date').size()).describe())
# simultaneous recordings same start time?
dd=d[(d.type!=d.ptype)&(d.gap<0)]; print('diff overlaps',len(dd)); print(pd.crosstab(dd.ptype,dd.type))
