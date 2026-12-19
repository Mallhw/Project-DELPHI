import sys;sys.dont_write_bytecode=True
import numpy as np,pandas as pd
P='/Users/matt/Worker/research/research_notes/OpenWhistle breakthrough methods/'
R=P+'round3_call/'
c=pd.read_csv(R+'candidate_calls.csv');print(c.tier.value_counts().to_dict());a=c[c.tier=='A_all_four']
print('A',len(a),'clips',a.groupby(['file','row']).ngroups,a.year.value_counts().sort_index().to_dict(),'split',a.split.value_counts().to_dict(),'clips by year',a.drop_duplicates(['file','row']).year.value_counts().sort_index().to_dict())
iv=a.fine_onset_interval_ms;print('all fine iv n',iv.notna().sum(),iv.describe().round(1).to_dict())
print('coarse iv all 229',((a.burst2_on_s-a.burst1_on_s)*1000).describe().round(1).to_dict())
print('per split iv',a.groupby('split').fine_onset_interval_ms.describe().round(1))
print('one per clip median iv',a.groupby(['file','row']).fine_onset_interval_ms.median().describe().round(1).to_dict())
w=a.copy();w['abs']=w.clip_start_in_recording_s+w.burst1_on_s
for gap in (15,60,300):
  n={}
  for y,g in w.groupby('year'):
    t=np.sort(g['abs'].values);n[y]=1+int((np.diff(t)>gap).sum())
  print('time-in-recording blocks gap',gap,n,sum(n.values()))
g=[];
for _,x in a.groupby(['file','row']): g+=list(np.diff(np.sort(x.burst1_on_s)))
g=np.array(g);print('gaps',len(g),'median all',np.median(g),'share .9-2',((g>.9)&(g<2)).mean())
k=pd.read_csv(R+'blind_key.csv');r=pd.read_csv(R+'blind_ratings.csv');z=k.copy();z['rating']=r.sort_values('id').rating.values
print(pd.crosstab(z.kind,z.rating))
m=pd.read_csv(R+'meta.csv');m['file']=m.file.str[:-8];z=z.merge(m[['file','row','year']],on=['file','row'],how='left');print(pd.crosstab(z.kind,z.year))
print('expected 2024 at 2023 rate',24/34.92*5.43,'at 2021',145/66.7*5.43)
print('hours',m.duration.sum()/3600, 'clips',len(m))
m['k']=m.duration
bs=pd.read_csv(P+'round2_network/bootstrap.csv');print(bs.head(8).to_string())
print(pd.read_csv(R+'work/lab_full.csv').type.value_counts())
e=pd.read_pickle(P+'round2_tdoa/cache/con.pkl') if __import__('os').path.exists(P+'round2_tdoa/cache/con.pkl') else None
if e is not None: print(len(e),e.J.sum(),e.JS.sum(),e.clusters if hasattr(e,'clusters') else '',e.groupby('cl').ngroups,'dt median',e.dt.median(),e[e.J][['dt','gap','d','ta','tb']])
