import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s5_whist import D;from lib import *;import io,soundfile as sf,pyarrow.parquet as pq,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
rng=np.random.default_rng(1219);c=pd.read_pickle(H+'/work/calls.pkl');p=pd.read_pickle(H+'/work/pairs.pkl');full=c[c.form=='1V2F'].sample(45,random_state=1);part=c[c.form=='1-2F'].sample(15,random_state=1)
al=pd.read_pickle(H+'/work/census.pkl');fo=al[(al.form=='---F')&(al.fs>=11)&(al.tf>.9)&(al.clip_s-al.tf>.9)]
# take same year mix as candidates
def ymix(x,n): 
    w=x.year.map(full.year.value_counts(normalize=True)).fillna(0)/x.year.map(x.year.value_counts());return x.sample(n,weights=w,random_state=2)
fo=ymix(fo,30)
pp=p[(p.d1.between(.08,.25))&(p.d2>=.08)&(p.gap==1)&(p.iv.between(180,260)|p.iv.between(400,590))&(p.on1>.5)&(p.clip_s-p.on2>1.2)];pp=ymix(pp,30)
T=[(r.file,r.row,r.on1,'full') for r in full.itertuples()]+[(r.file,r.row,r.on1,'1-2F') for r in part.itertuples()]+[(r.file,r.row,r.on1,'decoy_pair') for r in pp.itertuples()]+[(r.file,r.row,r.tf-.5,'decoy_F') for r in fo.itertuples()]
T=[T[i] for i in rng.permutation(len(T))];pd.DataFrame(T,columns=['file','row','t','kind']).to_csv(H+'/work/blind_key_DO_NOT_OPEN.csv',index=False);os.makedirs(H+'/blind',exist_ok=True)
def clip(f,r):
    P=pq.ParquetFile(D+f'pretraining/data/{f}.parquet');b=0
    for g in range(P.num_row_groups):
        n=P.metadata.row_group(g).num_rows
        if b<=r<b+n: return sf.read(io.BytesIO(P.read_row_group(g,columns=['audio']).column(0)[r-b].as_py()['bytes']),dtype='float32')[0]
        b+=n
for s in range(0,120,12):
    fig,ax=plt.subplots(3,4,figsize=(24,15))
    for k,a in enumerate(ax.flat):
        f,r,t,_=T[s+k];x=clip(f,r);i=int((t-.3)*96000);n=int(1.4*96000);y=np.zeros(n,'f4');u=x[max(i,0):i+n];y[max(0,-i):max(0,-i)+len(u)]=u
        ff,tt,S=spec(y,96000,1024,192);m=ff<30000;S=S[m];a.imshow(S,origin='lower',aspect='auto',extent=[-.3,1.1,0,30],cmap='magma',vmin=np.percentile(S,35),vmax=np.percentile(S,99.8));a.set_title(f'#{s+k}',fontsize=18)
    plt.tight_layout();plt.savefig(H+f'/blind/sheet{s//12:02d}.png',dpi=55);plt.close()
print('sheets done')
