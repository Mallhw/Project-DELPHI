"""Build unit/detection tables with splits and discrete tokens."""
from lib import *
import glob
from sklearn.cluster import MiniBatchKMeans,KMeans
rng=np.random.default_rng(SEED)
U=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT+'/tracks/unl_*'))],ignore_index=True)
CE='/Users/matt/Worker/data/delphi-models/cmp_cache/'; D=pd.read_parquet(OUT+'/det_index.parquet')
M=pd.read_parquet(CE+'all162k_meta.parquet').iloc[8354:]; assert ((D.segment+'@'+D.t0.round(1).map('{:.1f}'.format)).to_numpy()==M.id.to_numpy()).all()
I=pd.read_parquet('/Users/matt/Worker/projects/openwhistle-explorer/cache/pretraining_index.parquet')
# segment table: end time = last detection end (segment durations from D are enough: overlap only matters where there are detections)
S=D.groupby('segment').agg(year=('year','first'),hyd=('hydrophone','first'),s=('seg_start','first'),e=('t1','max')); S['e']+=S.s
S['block']=S.year.astype(str)+'_'+(S.s//120).astype(int).astype(str)
bl=np.array(sorted(S.block.unique())); u=rng.random(len(bl)); sp=dict(zip(bl,np.where(u<.2,'test',np.where(u<.3,'val','train')))); S['split']=S.block.map(sp)
# the same moment can only appear twice through two hydrophones (2023-24), so purge = overlap in time, same year, DIFFERENT hydrophone.
# segments >60 s in those years may not be test/val (one long segment would purge most of the training data).
long2=(S.year>=2023)&(S.e-S.s>60)&(S.split!='train'); S.loc[long2,'split']='train'
drop=np.zeros(len(S),bool)
for y,g in S.groupby('year'):
    if g.hyd.nunique()<2: continue
    for a,b in [('train','test'),('train','val'),('val','test')]:
        A=g[g.split==a]; B=g[g.split==b]; bs,be,bh=B.s.to_numpy(),B.e.to_numpy(),B.hyd.to_numpy()
        ov=np.array([((bs<e)&(be>s)&(bh!=h)).any() for s,e,h in zip(A.s,A.e,A.hyd)],bool); drop[S.index.get_indexer(A.index[ov])]=True
S['split']=np.where(drop,'drop',S.split); print('long segments moved',long2.sum());print(S.groupby(['year','split']).size().unstack(),'blocks',len(bl))
S.to_parquet(OUT+'/segments.parquet')
for d in (U,D): d['split']=d.segment.map(S.split); d['block']=d.segment.map(S.block); d['grp']=d.year.astype(str)+d.hydrophone.str[-1]
U['a']=U.t0+U.on; U['b']=U.t0+U.off; U['dur']=U.off-U.on; U=U.sort_values(['segment','a']).reset_index(drop=True); U['gap']=U.a-U.groupby('segment').b.shift()
X=np.stack(U.c)/1000; tr=(U.split=='train').to_numpy(); KM={}
for K in (16,64,256):
    km=MiniBatchKMeans(K,n_init=5,random_state=0,batch_size=4096,max_iter=200).fit(X[tr]); U[f'tok{K}']=km.predict(X); KM[K]=km
    print('contour K',K,'rms kHz',np.sqrt(((X-km.cluster_centers_[U[f'tok{K}']])**2).mean()).round(2))
DE=np.array([.3,.6,1.2,2.4]); GE=np.array([.4,.8,1.6,2.5]); U['dbin']=np.digitize(U.dur,DE); U['gbin']=np.where(U.gap.isna(),5,np.digitize(U.gap.fillna(0),GE)); print(U.dbin.value_counts().to_dict(),U.gbin.value_counts().to_dict())
U.drop(columns='c').to_parquet(OUT+'/units.parquet'); np.save(OUT+'/units_c.npy',X.astype(np.float32))
for nm in ['nuis','raw']:
    Z=np.load(CE+f'all162k_pca50_{nm}.npy')[8354:]; tr=(D.split=='train').to_numpy(); km=MiniBatchKMeans(64,n_init=5,random_state=0,batch_size=4096,max_iter=200).fit(Z[tr]); D['emb_'+nm]=km.predict(Z)
D=D.sort_values(['segment','t0']).reset_index(drop=True); D['gap']=D.t0-D.groupby('segment').t1.shift(); D.to_parquet(OUT+'/dets.parquet')
# labelled: one unit per joined whistle, contour over all its tracked pieces
L=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT+'/tracks/lab_*'))],ignore_index=True); d=pd.read_csv(CSV); j,T=labelled()
dd=pd.read_csv(CSV).sort_values(['recording','start_s']).reset_index(drop=True); grp=np.zeros(len(dd),int); k=-1
for r,q in dd.groupby('recording'):
    op={}
    for i,s,e,t in zip(q.index,q.start_s,q.end_s,q.type):
        if t in op and s-op[t][1]<.25: grp[i]=op[t][0]; op[t][1]=max(op[t][1],e)
        else: k+=1; grp[i]=k; op[t]=[k,e]
dd['grp']=grp; first=dd.groupby('grp').whistle_id.first(); L=L.merge(dd[['whistle_id','grp','start_s']],left_on='id',right_on='whistle_id'); L['a']=L.start_s+L.on; L['b']=L.start_s+L.off; rows=[]
for g,q in L.sort_values('a').groupby('grp'):
    t=np.concatenate([np.linspace(a,b,30) for a,b in zip(q.a,q.b)]); c=np.concatenate(list(q.c)); o=np.argsort(t,kind='stable'); rows.append(dict(id0=first[g],ta=t.min(),tb=t.max(),c=np.interp(np.linspace(t.min(),t.max(),30),t[o],c[o])/1000))
J=j.merge(pd.DataFrame(rows),on='id0',how='left'); J['has']=J.ta.notna(); print('labelled joined whistles with a token',J.has.mean(), J.groupby('type').has.mean().round(2).to_dict())
C=np.stack([c if isinstance(c,np.ndarray) else np.full(30,np.nan) for c in J.c])
for K,km in KM.items(): z=np.full(len(J),-1); z[J.has]=km.predict(C[J.has].astype(X.dtype)); J[f'tok{K}']=z
J['dur']=J.tb-J.ta; J.drop(columns='c').to_parquet(OUT+'/lab_units.parquet'); np.save(OUT+'/lab_c.npy',C.astype(np.float32))
def mi(a,b):
    c=pd.crosstab(a,b).to_numpy()/len(a); e=c.sum(1,keepdims=True)*c.sum(0,keepdims=True); m=c>0; return (c[m]*np.log2(c[m]/e[m])).sum()
for c in ['tok16','tok64','tok256']: print(c,'MI with year+hydrophone',mi(U[c],U.grp).round(3),'bits (shuffled',mi(U[c],rng.permutation(U.grp)).round(3),') MI with expert type',mi(J[J.has][c],J[J.has].type).round(3))
for c in ['emb_nuis','emb_raw']: print(c,'MI with year+hydrophone',mi(D[c],D.grp).round(3))
