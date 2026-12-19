"""Pass 1: per-clip broadband envelope. 5 ms hop, 512-pt FFT, 1.5 kHz bands from 1.5 kHz;
value = MEDIAN bin power in band (a whistle fills ~1-3 of 8 bins, so it cannot drive it). uint8 half-dB. Resumable per file."""
import sys,glob,io,os,numpy as np,soundfile as sf,pyarrow.parquet as pq,scipy.fft as sfft
from multiprocessing import Pool
D='/Users/matt/Worker/data/openwhistle/';OUT=os.path.dirname(os.path.abspath(__file__))+'/work/env/'
def env(x,fr):
    hop=round(fr*.005);n=512 if fr>90000 else 256
    w=np.hanning(n).astype('f4');bw=fr/n;nb=28 if fr>90000 else 13
    idx=[np.arange(int(np.ceil((1500+1500*b)/bw)),int(np.ceil((3000+1500*b)/bw))) for b in range(nb)]
    nf=max(0,(len(x)-n)//hop+1);out=np.empty((nf,nb),'u1')
    for s in range(0,nf,20000):
        k=np.arange(s,min(nf,s+20000));F=x[(k*hop)[:,None]+np.arange(n)[None]]*w
        P=np.abs(sfft.rfft(F,axis=1))**2
        for b,i in enumerate(idx): out[k,b]=np.clip(2*(10*np.log10(np.median(P[:,i],axis=1)+1e-12)+75),0,255)
    return out
def do(f):
    tag=('lab_' if 'classification' in f else '')+os.path.basename(f)[:-8];o=OUT+tag+'.npz'
    if os.path.exists(o): return
    p=pq.ParquetFile(f);E=[];n=[]
    for g in range(p.num_row_groups):
        c=p.read_row_group(g,columns=['audio']).column(0)
        for i in range(len(c)):
            x,fr=sf.read(io.BytesIO(c[i].as_py()['bytes']),dtype='float32');e=env(x,fr);E.append(e);n.append(len(e));del x
        del c
    np.savez(o+'.tmp.npz',E=np.concatenate(E),n=np.array(n));os.replace(o+'.tmp.npz',o);print(tag,len(n),flush=True)
if __name__=='__main__':
    fs=sorted(glob.glob(D+'classification/unbalanced/*.parquet'))+sorted(glob.glob(D+'pretraining/data/*.parquet'))
    with Pool(2,maxtasksperchild=8) as p: list(p.imap_unordered(do,fs))
    print('DONE')
