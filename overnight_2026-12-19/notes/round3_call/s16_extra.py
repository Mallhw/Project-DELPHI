"""Timing anchors, unit-scaling model, signature-loop comparison, run rhythm, hydrophone duplicates as measurement error, missing burst1 check, conditional neighbours."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from scipy.signal import find_peaks,savgol_filter;import pyarrow.parquet as pq
rng=np.random.default_rng(11);q=pd.read_pickle(H+'/work/measured.pkl');ok=q[(q.gap.between(80,320))&(q.d1.between(60,260))&(q.d2.between(60,480))].copy()
cv=lambda v:np.nanstd(v,ddof=1)/np.nanmean(v)
def rep(nm,z):
    z=z.copy();z['off1']=z.d1;z['on2']=z.iv;z['off2']=z.iv+z.d2;z['end']=z.off2+z.Fdur;print(nm,len(z),'SD (ms): off1 %.0f, on2 %.0f, off2 %.0f, whistle end %.0f | V dip after on1 %.0f, after off1 %.0f, before on2 %.0f'%(z.off1.std(),z.on2.std(),z.off2.std(),z.end.std(),z.tdip.std(),(z.tdip-z.off1).std(),(z.on2-z.tdip).std()))
    b=[]
    for _ in range(2000): b.append((z.d1.values+rng.permutation(z.gap.values)).std(ddof=1))
    print('   SD of onset interval %.1f ms; if burst1 and gap varied independently %.1f [%.1f,%.1f]'%(z.iv.std(),np.mean(b),*np.percentile(b,[2.5,97.5])),'| median end of whistle after on1 %.0f'%z.end.median())
rep('all',ok);L=ok[(ok.lev1f>14)&(ok.lev2f>14)];rep('loud only',L)
# scaling: does log(interval) track other parts?
from scipy.stats import spearmanr
for a,b in (('tdip','iv'),('iv','d2'),('d1','tdip')): 
    z=L[[a,b]].dropna();r=spearmanr(z[a],z[b]);bs=[spearmanr(*z.iloc[rng.integers(0,len(z),len(z))].values.T).statistic for _ in range(1000)];print('  loud rho',a,b,'%.2f [%.2f,%.2f] slope %.2f'%(r.statistic,*np.percentile(bs,[2.5,97.5]),np.polyfit(np.log(z[a]),np.log(z[b]),1)[0]))
z=L.copy();z['rest']=z.iv-z.tdip;z=z.dropna(subset=['rest']);print('  dip-from-on1 vs dip-to-on2 (unit stretch would be positive): rho %.2f n=%d'%(spearmanr(z.tdip,z.rest).statistic,len(z)))
# within vs between clip
g=ok.groupby(['file','row']);k=g.filter(lambda x:len(x)>1);w=np.sqrt(k.groupby(['file','row']).iv.var().mean());print('interval SD within clips %.1f ms (n=%d calls in %d clips), between-clip means %.1f ms'%(w,len(k),k.groupby(['file','row']).ngroups,g.iv.mean().std()))
# signature loops from labelled f0
R=[]
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    t=pq.read_table(f,columns=['label','f0_time','f0_hz','f0_ok']).to_pandas()
    for l,tt,hz,o in t.values:
        hz=np.asarray(hz,float);tt=np.asarray(tt,float)
        if not o or len(hz)<30 or not np.isfinite(hz).all(): continue
        s=savgol_filter(hz,11,2);p,_=find_peaks(-s,prominence=2500)
        for d in np.diff(tt[p]): R.append((l,d*1000))
R=pd.DataFrame(R,columns=['l','d']);nm=['NSW_3','NSW_2','NSW_1','SW_Dana','SW_Luna','SW_Nana','SW_Neo','SW_Nikita','SW_Shy','SW_Yosefa']
print('signature loop spacing (dip to dip, ms):');print(R.groupby('l').d.agg(['size','median',cv]).rename(index=lambda i:nm[i]).round(3)); m=R.groupby('l').d.transform('median');x=R[(R.d>.6*m)&(R.d<1.4*m)];print(' within +-40% of median:',x.groupby('l').d.agg(['size',cv]).rename(index=lambda i:nm[i]).round(3).to_dict())
print(' call onset interval, no trimming needed: CV',round(cv(ok.iv),3),'n',len(ok))
# runs
A=pd.read_pickle(H+'/work/calls.pkl');A=A[A.form.isin(['1V2F','1V2-','-V2F','1-2F'])];d=np.concatenate([np.diff(np.sort(x['abs'].values)) for _,x in A.groupby(['file','row'])]);F=A[A.form=='1V2F'];d4=np.concatenate([np.diff(np.sort(x.on1.values)) for _,x in F.groupby(['file','row'])])
for n2,v in (('full only',d4),('any >=3-part',d)): w=v[(v>.9)&(v<2)];print('run spacing',n2,'n=%d of %d gaps in 0.9-2 s: median %.2f, IQR %.2f-%.2f, SD %.2f'%(len(w),len(v),np.median(w),*np.percentile(w,[25,75]),w.std()))
def runs(X,mx=3.):
    o=[]
    for _,x in X.groupby(['file','row']):
        t=np.sort(x['abs'].values);c=1
        for dd in np.diff(t):
            if dd<mx: c+=1
            else: o.append(c);c=1
        o.append(c)
    return np.bincount(o)
print('run lengths (full calls, gap<3 s) count of runs of length 0,1,2..:',runs(F).tolist(),'| >=3-part forms',runs(A).tolist())
# top clips
v=F.groupby(['file','row']).size().sort_values(ascending=False);print('clips with full calls',len(v),'top 5 clips share %.2f'%(v.head(5).sum()/v.sum()),'top 10 %.2f'%(v.head(10).sum()/v.sum()))
# independent occasions: cluster by year + absolute time within 60 s
for y,x in F.groupby('year'): t=np.sort(x['abs'].values);print('  ',y,'calls',len(t),'clips',x.groupby(['file','row']).ngroups,'time-in-recording clusters (60 s)',1+(np.diff(t)>60).sum())
# are calls in clips near clip start (B1 cut)?
al=pd.read_pickle(H+'/work/calls.pkl');z=al[al.form=='-V2F'];print('-V2F dip times from clip start (s)',np.sort(z.dip.values)[:12].round(2),'n<0.3 s:',(z.dip<.3).sum());
B=pd.read_csv(H+'/work/bursts.csv')
# local energy in the burst1 slot for -V2F
E={};res=[]
from s2_bursts import excess
for r in z.itertuples():
    if r.file not in E: zz=np.load(H+f'/work/env/{r.file}.npz');E={r.file:(zz['E'],np.r_[0,np.cumsum(zz['n'])])}
    e,k=E[r.file];x=excess(e[k[r.row]:k[r.row+1]]);i=int(r.dip/.005);s=x[max(0,i-28):max(1,i-9)];g=x[i-2:i+12];res.append((np.median(s)-np.median(g),np.median(x[int(r.on2/.005)+2:int(r.off2/.005)-2])-np.median(g)))
res=np.array(res);print('-V2F: burst1-slot level minus gap level (dB):',np.percentile(res[:,0],[10,25,50,75,90]).round(1),'burst2',np.percentile(res[:,1],[25,50,75]).round(1),'| slot raised >=3 dB in',(res[:,0]>=3).sum(),'of',len(res))
# conditional neighbours in labelled set
W=pd.read_csv('/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv').sort_values(['recording','start_s']).reset_index(drop=True);t0=W.type.values;rec=W.recording.values;st=W.start_s.values;en=W.end_s.values
W['r']=W.recording;types=[t for t in sorted(W.type.unique()) if t!='NSW_1'];i=np.arange(len(W)-1);adj=i[(rec[i]==rec[i+1])&(st[i+1]-en[i]<5)&(st[i+1]-st[i]>=0)];a=adj[(t0[adj]!='NSW_1')&(t0[adj+1]=='NSW_1')];b=adj[(t0[adj]=='NSW_1')&(t0[adj+1]!='NSW_1')];on={r:g.index.values[g.type.values!='NSW_1'] for r,g in W.groupby('recording')}
def c(t): return np.array([[(t[a]==y).sum(),(t[b+1]==y).sum()] for y in types])
o=c(t0);N=[]
for _ in range(4000):
    t=t0.copy()
    for r in on: j=on[r];t[j]=t[rng.permutation(j)]
    N.append(c(t))
N=np.array(N);e=N.mean(0);p=np.minimum(1,2*(1+np.minimum((N>=o).sum(0),(N<=o).sum(0)))/4001);print('given a non-NSW_1 neighbour within 5 s (NSW_1 positions fixed):');print(pd.DataFrame({'before':o[:,0],'exp_before':e[:,0].round(1),'p_before':p[:,0].round(4),'after':o[:,1],'exp_after':e[:,1].round(1),'p_after':p[:,1].round(4)},index=types))
