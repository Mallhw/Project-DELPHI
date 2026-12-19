"""Give 2019-20 unlabelled clips a recording/date: match every labelled whistle to unlabelled clips covering the same time-in-recording, by 13-band envelope correlation."""
import os,glob,numpy as np,pandas as pd,pyarrow.parquet as pq
H=os.path.dirname(os.path.abspath(__file__));m=pd.read_csv(H+'/meta.csv');m['file']=m.file.str[:-8];m=m[m.year<=2020]
E={}
for f,g in m.groupby('file'):
    z=np.load(H+f'/work/env/{f}.npz');e=z['E'][:,:13];k=np.r_[0,np.cumsum(z['n'])]
    for r in g.row: E[(f,r)]=e[k[r]:k[r+1]].copy()
L=[]
for fn in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    tag='lab_'+os.path.basename(fn)[:-8];t=pq.read_table(fn,columns=['label','name','onset','offset','whistle_name']).to_pandas();z=np.load(H+f'/work/env/{tag}.npz');k=np.r_[0,np.cumsum(z['n'])];e=z['E']
    for i,r in t.iterrows():
        yr=2019 if '2019' in r['name'] else 2020;A=e[k[i]:k[i+1]].astype('f4');best=(-1,None,None,0);n2=-1
        if len(A)>=20:
            c=m[(m.year==yr)&(m.start_time<=r.onset+.3)&(m.end_time>=r.offset-.3)]
            a=A-A.mean();sa=np.sqrt((a*a).sum())+1e-6
            for _,q in c.iterrows():
                B=E[(q.file,q.row)];j0=int(round((r.onset-q.start_time)/.005));b1=-1
                for j in range(max(0,j0-8),min(len(B)-len(A),j0+8)+1):
                    b=B[j:j+len(A)].astype('f4');b=b-b.mean();v=(a*b).sum()/sa/(np.sqrt((b*b).sum())+1e-6)
                    if v>b1: b1=v;jj=j
                if b1>best[0]: n2=best[0];best=(b1,q.file,q.row,jj*.005)
                elif b1>n2: n2=b1
        L.append((tag,i,r['name'],r.onset,r.offset,r.whistle_name,yr,best[0],n2,best[1],best[2],best[3],len(A)))
d=pd.DataFrame(L,columns='ltag lrow name onset offset type year r r2 file row t_in len'.split());d.to_csv(H+'/work/match.csv',index=False)
print(np.histogram(d.r,np.arange(-1,1.01,.1)));print(np.histogram(d.r2,np.arange(-1,1.01,.1)));g=d[d.r>.9];print(len(g));k=g.groupby(['file','row']).name.nunique();print('clips named',len(k),'of',len(m),'conflict',(k>1).sum())
