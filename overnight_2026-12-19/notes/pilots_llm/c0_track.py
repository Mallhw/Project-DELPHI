"""Pitch-track every unlabelled detection and every labelled clip with the SAME tracker (copy of scripts/contour/track.py,
branch origin/label-2021-2024). Pieces separated by <0.25 s are joined into one unit. One parquet per shard, resumable. 2 workers."""
import os
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS']: os.environ[v]='1'
import glob,io,sys,warnings,numpy as np,pandas as pd,pyarrow.parquet as pq,soundfile as sf
from multiprocessing import Pool
warnings.filterwarnings('ignore')
from track import track,runs
H=os.path.dirname(os.path.abspath(__file__)); OUT=H+'/out/tracks'; os.makedirs(OUT,exist_ok=True)
SR=44100; JOIN=.25; CAP=30
def units(y):
    if len(y)<2048: return []
    R=runs(*track(y[:CAP*SR]))
    G=[]
    for tt,ff in R:
        if G and tt[0]-G[-1][0][-1]<JOIN: G[-1][0]=np.r_[G[-1][0],tt]; G[-1][1]=np.r_[G[-1][1],ff]; G[-1][2]+=1
        else: G.append([tt,ff,1])
    return [dict(on=t[0],off=t[-1],n=n,voiced=len(t)*128/SR/(t[-1]-t[0]),c=np.interp(np.linspace(t[0],t[-1],30),t,f).astype(np.float32)) for t,f,n in G]
def unl(f):
    d=OUT+'/unl_'+os.path.basename(f)
    if os.path.exists(d): return
    rows=[]
    for b in pq.ParquetFile(f).iter_batches(200,columns=['segment','year','hydrophone','seg_start','t0','t1','clip_44k_int16']):
        for r in b.to_pylist():
            y=np.frombuffer(r.pop('clip_44k_int16'),np.int16).astype(np.float32)/32767
            rows+=[dict(r,u=k,**u) for k,u in enumerate(units(y))]
    pd.DataFrame(rows).to_parquet(d+'.tmp'); os.replace(d+'.tmp',d); print(os.path.basename(f),len(rows),flush=True)
def lab(f):
    d=OUT+'/lab_'+os.path.basename(f)
    if os.path.exists(d): return
    rows=[]
    for b in pq.ParquetFile(f).iter_batches(200,columns=['whistle_name','audio']):
        for r in b.to_pylist():
            y,sr=sf.read(io.BytesIO(r['audio']['bytes']),dtype='float32'); y=y if y.ndim==1 else y.mean(1); assert sr==SR,sr
            rows+=[dict(id=r['whistle_name'],u=k,len=len(y)/SR,**u) for k,u in enumerate(units(y))]
    pd.DataFrame(rows).to_parquet(d+'.tmp'); os.replace(d+'.tmp',d); print('LAB',os.path.basename(f),len(rows),flush=True)
def go(a): return (lab if a[0]=='l' else unl)(a[1])
if __name__=='__main__':
    L=[('l',f) for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet'))]
    U=[('u',f) for f in sorted(glob.glob('/Users/matt/Worker/data/delphi-labels/*.parquet'))]
    with Pool(2) as p: list(p.imap_unordered(go,L+U,chunksize=1))
    print('done')
