"""Spectrograms of consecutive same-type labels that overlap (rebuilt by pasting clips on a shared time axis)."""
import pandas as pd,numpy as np,os,io,glob,soundfile as sf
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import pyarrow.parquet as pq
from scipy.signal import stft
O=os.path.dirname(os.path.abspath(__file__)); d=pd.read_parquet(O+'/raw.parquet')
d['pid']=d.groupby('recording').whistle_id.shift(); d['ps']=d.groupby('recording').start_s.shift()
o=d[(d.type==d.ptype)&(d.gap<-.1)].groupby('type').sample(3,random_state=2,replace=True).drop_duplicates('whistle_id').iloc[:16]
need=set(o.whistle_id)|set(o.pid); au={}
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    for b in pq.ParquetFile(f).iter_batches(128,columns=['whistle_name','audio']):
        n=b.column(0).to_pylist()
        for i,x in enumerate(n):
            if x in need: au[x]=sf.read(io.BytesIO(b.column(1)[i].as_py()['bytes']))
fig,ax=plt.subplots(4,4,figsize=(20,14))
for a,r in zip(ax.flat,o.itertuples()):
    for w,off,lw in ((r.pid,0,0),(r.whistle_id,r.start_s-r.ps,1)):
        x,sr=au[w]; f,t,Z=stft(x,sr,nperseg=1024,noverlap=800); P=20*np.log10(abs(Z)+1e-7)
        a.pcolormesh(t+off,f/1e3,P,vmin=np.percentile(P,30),vmax=np.percentile(P,99.7),shading='auto'); a.axvline(off,color='r'); a.axvline(off+len(x)/sr,color='w' if lw else 'orange')
    a.set_ylim(2,22); a.set_title(f'{r.type} gap {r.gap:.2f}',fontsize=9)
plt.tight_layout(); plt.savefig(O+'/overlap_examples.png',dpi=55)
