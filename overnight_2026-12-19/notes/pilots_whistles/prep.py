"""Build tables: raw whistles (aligned to contours) and joined whistles (same type, gap<0.25 s)."""
import pandas as pd,numpy as np,os,re
OUT=os.path.dirname(os.path.abspath(__file__))
C='/Users/matt/Worker/projects/openwhistle-explorer/cache/'
csv=pd.read_csv('/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv')
m=pd.read_parquet(C+'labelled_meta.parquet',columns=['label','name','onset','offset','whistle_type','whistle_name','snr_db','recording_duration'])
f=pd.read_parquet(C+'labelled_contour_features.parquet')
X=np.load(C+'labelled_contours64.npy')
m['row']=np.arange(len(m)); m=pd.concat([m,f.add_prefix('f_')],axis=1)
d=csv.merge(m[['row','whistle_name','recording_duration','label','onset']+[c for c in m if c.startswith('f_')]],left_on='whistle_id',right_on='whistle_name',how='left',validate='1:1')
assert d.row.notna().all() and (d.label==d.type).all() and (abs(d.onset-d.start_s)<.002).all()
d['row']=d.row.astype(int); d=d.sort_values(['recording','start_s']).reset_index(drop=True)
# exact/near duplicates: same recording, same type, onset within 20 ms
g=d.groupby('recording')
print('near-dup (onset<50ms):',(g.start_s.diff()<.05).sum())
d['gap']=d.start_s-g.end_s.shift(); d['ptype']=g.type.shift()
print('consecutive pairs',d.gap.notna().sum(),'overlap',(d.gap<0).sum())
same=d.type==d.ptype
print('gap quantiles same',d.gap[same].quantile([.01,.05,.1,.25,.5,.75,.9]).round(2).tolist(),'diff',d.gap[~same&d.gap.notna()].quantile([.01,.05,.1,.25,.5,.75,.9]).round(2).tolist())
print(np.histogram(d.gap[same],[-9,-.5,-.25,-.1,0,.05,.1,.15,.2,.25,.3,.4,.5,.75,1,2,5,10,30,1e4]))
# join: same type piece starting <0.25 s after the latest end of the open whistle OF THAT TYPE (others may intervene)
grp=np.zeros(len(d),int); k=-1
for r,q in d.groupby('recording'):
    op={}
    for i,s,e,t in zip(q.index,q.start_s,q.end_s,q.type):
        if t in op and s-op[t][1]<.25: grp[i]=op[t][0]; op[t][1]=max(op[t][1],e)
        else: k+=1; grp[i]=k; op[t]=[k,e]
d['grp']=grp
G=d.groupby('grp',sort=True)
j=G.agg(recording=('recording','first'),date=('date','first'),type=('type','first'),start=('start_s','min'),end=('end_s','max'),n=('row','size'),
  sub=('subtype','first'),sub_last=('subtype','last'),snr=('snr_db','mean'),row0=('row','first'),row1=('row','last'),
  subs=('subtype',lambda s:'-'.join(map(str,s))),rd=('recording_duration','first')).reset_index(drop=True)
j=j.sort_values(['recording','start']).reset_index(drop=True); j['dur']=j.end-j.start
print('joined',len(j),'pieces hist',j.n.value_counts().to_dict())
print(pd.crosstab(j.type,j.n.clip(upper=4)))
print('recordings',j.recording.nunique(),'dates',j.date.nunique())
print(j.groupby('type').agg(n=('n','size'),recs=('recording','nunique'),dates=('date','nunique'),dur=('dur','median')))
# split: hash-free, seeded, recordings stratified by size
rng=np.random.default_rng(20261219); sz=j.recording.value_counts(); recs=sz.index.to_numpy(); half={}
for a in range(0,len(recs),2):
    p=recs[a:a+2]; o=rng.permutation(2); 
    for r,b in zip(p,o): half[r]='disc' if b==0 else 'held'
j['half']=j.recording.map(half); print(j.half.value_counts(),j.groupby('half').recording.nunique())
d['half']=d.recording.map(half)
j.to_parquet(OUT+'/joined.parquet'); d.to_parquet(OUT+'/raw.parquet')
r=d.groupby('recording').agg(date=('date','first'),n=('row','size'),rd=('recording_duration','first')); print(r.sample(12,random_state=1)); print(r.n.describe()); print(d.groupby('date').recording.nunique().describe())
print(d.groupby('type').subtype.value_counts().groupby(level=0).head(4))
