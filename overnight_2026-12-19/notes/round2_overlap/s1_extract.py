import pyarrow.parquet as pq,glob,io,soundfile as sf,numpy as np,pandas as pd
out=open('all.i16','wb');R=[];pos=0
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    p=pq.ParquetFile(f)
    for g in range(p.num_row_groups):
        t=p.read_row_group(g,columns=['audio','name','onset','offset','whistle_name'])
        for r in t.to_pylist():
            x,sr=sf.read(io.BytesIO(r['audio']['bytes']),dtype='int16'); assert sr==44100 and x.ndim==1
            x.tofile(out);R.append((r['whistle_name'],r['name'],r['onset'],r['offset'],pos,len(x)));pos+=len(x)
        del t
a=pd.DataFrame(R,columns='whistle_id rname onset offset pos n'.split())
w=pd.read_csv('/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv')
print(a.whistle_id.is_unique,w.whistle_id.is_unique)
m=w.merge(a,on='whistle_id',validate='1:1');print(len(m),(m.onset-m.start_s).abs().max(),(m.n/44100-m.duration_s).abs().max(),m.groupby('rname').recording.nunique().max())
m.sort_values(['recording','start_s']).reset_index(drop=True).to_csv('index.csv',index=False)
