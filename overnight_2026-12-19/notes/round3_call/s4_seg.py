"""Save the audio around every close burst pair (iv<600 ms): one int16 segment per merged span, per file. Resumable."""
import os,glob,io,numpy as np,pandas as pd,soundfile as sf,pyarrow.parquet as pq
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));P='/Users/matt/Worker/data/openwhistle/pretraining/data/'
def do(a):
    f,g=a;o=H+f'/work/seg/{f}.npz'
    if os.path.exists(o): return
    p=pq.ParquetFile(P+f+'.parquet');out={};base=0
    for k in range(p.num_row_groups):
        n=p.metadata.row_group(k).num_rows;rows=[r for r in g if base<=r<base+n]
        if rows:
            c=p.read_row_group(k,columns=['audio']).column(0)
            for r in rows:
                x,fr=sf.read(io.BytesIO(c[r-base].as_py()['bytes']),dtype='int16')
                for s,e in g[r]:
                    i=max(0,int((s)*fr));out[f'{r}_{i}']=x[i:int(e*fr)]
            del c
        base+=n
    np.savez(o+'.t.npz',**out);os.replace(o+'.t.npz',o)
if __name__=='__main__':
    p=pd.read_pickle(H+'/work/pairs.pkl');p=p[(p.iv>=90)&(p.iv<600)];J={}
    for (f,r),g in p.groupby(['file','row']):
        s=[]
        for a,b in sorted(zip(g.on1-.7,g.on2+1.8)):
            a=max(a,0)
            if s and a<=s[-1][1]: s[-1][1]=max(b,s[-1][1])
            else: s.append([a,b])
        J.setdefault(f,{})[r]=s
    print(len(p),sum(b-a for g in J.values() for s in g.values() for a,b in s))
    with Pool(2) as q: list(q.imap_unordered(do,J.items()))
