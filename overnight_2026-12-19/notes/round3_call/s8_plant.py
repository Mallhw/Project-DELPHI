"""Planted complete calls (real loud discovery-half calls, attenuated) in random host windows; whole chain re-run. Which form comes out?"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s5b_scan import *;from s1_env import env;from s2_bursts import excess,bursts;from s7_calls import census;from lib import seg
from scipy.signal import butter,sosfilt
rng=np.random.default_rng(8)
d=pd.read_pickle(H+'/work/census.pkl');s=d[(d.form=='1V2F')&(d.half==0)&(d.lev1>18)&(d.lev2>18)&(d.vs>.25)&(d.fs>11)].sort_values('lev1',ascending=False).drop_duplicates(['file','row']).head(40);print('sources',len(s),s.year.value_counts().to_dict())
sos=butter(4,1200,'hp',fs=96000,output='sos');S=[]
for _,r in s.iterrows():
    a=r.on1-.06;x=seg(r.file,r.row,a,r.tf+.5)
    if np.isnan(x).any(): continue
    x=sosfilt(sos,x);w=np.ones(len(x));k=480;w[:k]=np.linspace(0,1,k);w[-k:]=w[:k][::-1];S.append((x*w,r.on1-a,r.off1-a,r.dip-a,r.on2-a,r.off2-a,r.tf-a,min(r.lev1,r.lev2)))
print('usable',len(S))
m=pd.read_csv(H+'/meta.csv');fs=sorted(glob.glob(D+'pretraining/data/*.parquet'));R=[]
for f in rng.choice(fs,20,replace=False):
    p=pq.ParquetFile(f);base=0
    g=int(rng.integers(p.num_row_groups));base=sum(p.metadata.row_group(i).num_rows for i in range(g));t=p.read_row_group(g,columns=['audio','year']);c=t.column(0)
    for i in rng.choice(len(c),min(30,len(c)),replace=False):
        x,fr=sf.read(io.BytesIO(c[int(i)].as_py()['bytes']),dtype='float32');x=x[:int(10*fr)].copy()
        y,o1,e1,dp,o2,e2,tf,lv=S[rng.integers(len(S))]
        if len(x)<len(y)+9600*4: continue
        p0=int(rng.integers(19200,len(x)-len(y)-19200+1));att=rng.uniform(0,30);x[p0:p0+len(y)]+=y*10**(-att/20);T0=p0/fr
        e=excess(env(x,fr));lev=np.median(e[int((T0+o2)/.005)+2:int((T0+e2)/.005)-2]);lev1=np.median(e[int((T0+o1)/.005)+2:int((T0+e1)/.005)-2])
        B=np.array([b[:3] for b in bursts(e) if b[1]-b[0]>=.06]).reshape(-1,3);E=ev(x);G=lambda k:np.array([(a,b) for n,a,b in E if n==k]).reshape(-1,2)
        C=census(B,G('V'),G('F'));form='none';det=[]
        near=lambda a,b,tol=.05: not np.isnan(a) and abs(a-T0-b)<tol
        for q in C:
            h=[near(q['on1'],o1,.06),near(q['dip'],dp,.03),near(q['on2'],o2,.06),near(q['tf'],tf,.1)]
            if sum(h)>=1: det.append((sum(h),q['form'],h))
        if det: form=max(det,key=lambda z:z[0])[1]
        R.append((os.path.basename(f)[:-8],base+int(i),t.column(1)[int(i)].as_py(),att,lev1,lev,form))
    del t,c
r=pd.DataFrame(R,columns='file row year att lev1 lev2 form'.split());r.to_csv(H+'/work/planted.csv',index=False);r['bin']=pd.cut(r[['lev1','lev2']].min(axis=1),[-5,4,8,12,16,20,30,60]);print(len(r));print(pd.crosstab(r.form,r.bin))
