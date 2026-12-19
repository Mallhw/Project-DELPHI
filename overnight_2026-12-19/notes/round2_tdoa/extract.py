# cache 2023-24 clips as 48 kHz int16 (scaled) memmap + index
import sys,glob,io,os,numpy as np,pandas as pd,pyarrow.parquet as pq,soundfile as sf
from scipy.signal import resample_poly
from multiprocessing import Pool
O=os.path.dirname(os.path.abspath(__file__))+'/cache/'
F=sorted(glob.glob('/Users/matt/Worker/data/openwhistle/pretraining/data/*.parquet'))
def job(f):
    p=pq.ParquetFile(f);b=os.path.basename(f)[:-8];rows=[];au=[];n=0
    for g in range(p.num_row_groups):
        m=p.read_row_group(g,columns=['start_time','end_time','year','hydrophone']).to_pandas()
        k=np.flatnonzero(m.year>=2023)
        if not len(k): continue
        a=p.read_row_group(g,columns=['audio']).column('audio')
        for i in k:
            x,fs=sf.read(io.BytesIO(a[int(i)].as_py()['bytes']),dtype='float32'); assert fs==96000 and x.ndim==1
            pk=float(np.abs(x).max()); rms=float(x.std())
            y=resample_poly(x,1,2); s=32000/(abs(y).max()+1e-12); au.append((y*s).astype('int16'))
            r=m.iloc[i]; rows.append((f'{b}/{g}/{i}',r.start_time,r.end_time,r.year,r.hydrophone,n,len(y),s,pk,rms)); n+=len(y)
    if rows: np.concatenate(au).tofile(O+b+'.i16')
    return pd.DataFrame(rows,columns='segment start end year hyd off n scale peak rms'.split()).assign(file=b)
if __name__=='__main__':
    with Pool(4) as P: d=pd.concat(P.map(job,F,chunksize=1),ignore_index=True)
    d.to_parquet(O+'index.parquet'); print(len(d),d.groupby(['year','hyd']).size()); print(((d.n/48000)-(d.end-d.start)).describe())
