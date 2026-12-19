import glob,io,os,sys
import numpy as np,pandas as pd,pyarrow.parquet as pq,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+"/out/"; IMG=HERE+"/img/"
AUD="/Users/matt/Worker/data/openwhistle/pretraining/data/"; LAB="/Users/matt/Worker/data/delphi-labels/"
CLS="/Users/matt/Worker/data/openwhistle/classification/unbalanced/"
EXP="/Users/matt/Worker/projects/openwhistle-explorer/"
FILES=sorted(os.path.basename(f) for f in glob.glob(AUD+"*.parquet"))
sys.dont_write_bytecode=True; sys.path.append(EXP+"src")
def index():
    """one row per 96 kHz clip; cid=shard*1000+row"""
    p=OUT+"index.parquet"
    if os.path.exists(p): return pd.read_parquet(p)
    o=[]
    for i,f in enumerate(FILES):
        d=pq.read_table(AUD+f,columns=["start_time","end_time","duration","year","hydrophone"]).to_pandas(); d["cid"]=i*1000+np.arange(len(d)); o.append(d)
    d=pd.concat(o,ignore_index=True)
    k=pd.read_csv("/Users/matt/Worker/projects/Project-DELPHI/.claude/worktrees/whale-comparison/labelling/clips_key.csv",usecols=["file","row"])
    d["reserved"]=d.cid.isin(set(k.file.map(FILES.index)*1000+k.row))   # another project's blind-test clips: excluded, never shown
    d.to_parquet(p); return d
def dec(b):
    x,sr=sf.read(io.BytesIO(b),dtype="float32"); return (x if x.ndim==1 else x[:,0]),sr
def load(cid):
    i,k=divmod(int(cid),1000); p=pq.ParquetFile(AUD+FILES[i])
    for g in range(p.num_row_groups):
        n=p.metadata.row_group(g).num_rows
        if k<n: return dec(p.read_row_group(g,columns=["audio"]).column("audio")[k].as_py()["bytes"])
        k-=n
def iter_shard(i,want=None):
    k=-1
    for b in pq.ParquetFile(AUD+FILES[i]).iter_batches(4,columns=["audio"]):
        c=b.column("audio")
        for j in range(len(c)):
            k+=1
            if want is None or i*1000+k in want: yield (i*1000+k,)+dec(c[j].as_py()["bytes"])
def meta():
    m=pd.read_parquet(EXP+"cache/labelled_meta.parquet"); return m
