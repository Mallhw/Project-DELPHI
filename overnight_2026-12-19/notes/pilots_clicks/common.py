import glob,io,os,sys
import numpy as np,pandas as pd,pyarrow.parquet as pq,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+"/out/"; IMG=HERE+"/img/"
AUD="/Users/matt/Worker/data/openwhistle/pretraining/data/"; LAB="/Users/matt/Worker/data/delphi-labels/"
W="/Users/matt/Worker/projects/Project-DELPHI/.claude/worktrees/whale-comparison/labelling/"
FILES=sorted(os.path.basename(f) for f in glob.glob(AUD+"*.parquet"))
def reserved():
    "ids (shard*1000+row) of the blind-test clips; only ever used for exclusion, never printed"
    k=pd.read_csv(W+"clips_key.csv",usecols=["file","row"]); return set(k.file.map(FILES.index)*1000+k.row)
def half(cid): return (np.asarray(cid)//1000)%2   # even shards = discovery, odd shards = held-out
def load(cid):
    i,k=divmod(int(cid),1000); p=pq.ParquetFile(AUD+FILES[i])
    for g in range(p.num_row_groups):
        n=p.metadata.row_group(g).num_rows
        if k<n: b=p.read_row_group(g,columns=["audio"]).column("audio")[k].as_py()["bytes"]; break
        k-=n
    x,sr=sf.read(io.BytesIO(b),dtype="float32"); return x if x.ndim==1 else x[:,0]
def buzz():
    "clips carrying the 100 Hz electronic buzz, plus two faulty channels"
    R=pd.read_parquet(OUT+"runs.parquet"); R=R[R.shuf==0]; b=set(R[R.machine].cid)
    P=pd.read_parquet(OUT+"peaks.parquet",columns=["cid","s"]).sort_values(["cid","s"]); g=P.groupby("cid").s.diff()/96
    q=(((g-10).abs()<.06)|((g-20).abs()<.06)).groupby(P.cid).agg(["sum","mean"]); b|=set(q.index[(q["sum"]>=5)&(q["mean"]>.04)])
    c=pd.read_parquet(OUT+"clips.parquet"); b|=set(c.cid[(c.year==2023)&(c.hyd=="channel_2")|(c.year==2024)&(c.hyd=="channel_0")]); return b
def strict(R): return R[(R.shuf==0)&(R.n>=12)&(R.jit<.15)&(R.gap>=2)&~R.cid.isin(buzz())].copy()
