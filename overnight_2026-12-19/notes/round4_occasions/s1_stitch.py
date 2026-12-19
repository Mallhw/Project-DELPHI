"""Stitch labelled clips per recording, score fall/V templates and envelopes on the stitched audio."""
import sys,os,glob,io
H=os.path.dirname(os.path.abspath(__file__));R3=os.path.join(os.path.dirname(H),'round3_call');sys.dont_write_bytecode=True
sys.path.insert(0,R3)
import numpy as np,pandas as pd,soundfile as sf,pyarrow.parquet as pq
from scipy.signal import resample_poly
from multiprocessing import Pool
from s5_whist import scores,peaks
from s1_env import env
FR=44100
def load():
    T=[]
    for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
        p=pq.ParquetFile(f)
        for g in range(p.num_row_groups):
            t=p.read_row_group(g,columns=['audio','name','onset','offset','whistle_name']).to_pylist()
            for r in t:
                x,fr=sf.read(io.BytesIO(r['audio']['bytes']),dtype='int16');assert fr==FR;T.append((r['name'],r['onset'],r['offset'],r['whistle_name'],x))
    return T
def do(a):
    rec,segs=a;out=[]
    for k,(t0,x) in enumerate(segs):
        x=x.astype('f4')/32768;y=np.pad(resample_poly(x,320,147).astype('f4'),9600);s=scores(y);e=env(x,FR)
        np.savez(H+f'/work/seg/{rec}_{k:03d}.npz',x=(x*32768).astype('i2'),t0=t0,e=e)
        for nm in ('F','V'):
            for t,v in peaks(s[nm],.15 if nm=='V' else 3.5): out.append((rec,k,nm,t0+t-.1,v))
    return out
if __name__=='__main__':
    os.makedirs(H+'/work/seg',exist_ok=True);T=load();d=pd.DataFrame(T,columns=['rec','on','off','wid','x']);print(len(d),d.rec.nunique())
    J=[];S=[]
    for rec,g in d.sort_values(['rec','on']).groupby('rec'):
        segs=[];cur=None
        for r in g.itertuples():
            n=len(r.x)
            if cur is not None and r.on<=cur[1]+.005:
                i=int(round((r.on-cur[0])*FR));buf=cur[2];need=i+n
                if need>len(buf): buf=np.r_[buf,np.zeros(need-len(buf),'i2')]
                old=cur[3];new=max(old,i);  # keep earlier audio, append the new part
                if i+n>old: buf[new:i+n]=r.x[new-i:]
                cur=[cur[0],max(cur[1],r.on+n/FR),buf,max(old,i+n)]
            else:
                if cur is not None: segs.append((cur[0],cur[2]))
                cur=[r.on,r.on+n/FR,r.x.copy(),n]
            S.append((r.wid,rec,len(segs),cur[0]))
        segs.append((cur[0],cur[2]));J.append((rec,segs))
    del d,T
    pd.DataFrame(S,columns=['wid','rec','seg','seg_t0']).to_csv(H+'/work/segmap.csv',index=False)
    with Pool(4) as p: R=sum(p.imap_unordered(do,J,chunksize=2),[])
    pd.DataFrame(R,columns=['rec','seg','kind','t','score']).to_csv(H+'/work/peaks.csv',index=False);print('segs',sum(len(s) for _,s in J),'peaks',len(R))
