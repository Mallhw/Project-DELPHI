"""Whole-archive scan: falling-whistle line score (F, time-mirrored control Fr) and V template cosine (V, mirrored control Vr). Resumable."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vtemp import *
import vtemp
T=np.load(H+'/work/Vtemplate.npy');Tr=T[::-1].copy()
def pk(o,thr,sep=40):
    i=np.flatnonzero(o>=thr);out=[];o=o.copy()
    for k in i[np.argsort(-o[i])]:
        if o[k]>0: out.append((k*DT,float(o[k])));o[max(0,k-sep):k+sep]=0
    return out
def ev(x):
    """all events of one clip"""
    R=[];Q=prommap(x)
    for nm in ('F','Fr'):
        o=np.zeros(len(Q),'f4')
        for t,f in SETS[nm]: match(Q,t.astype(np.int64),f.astype(np.int64),o)
        R+=[(nm,a,b) for a,b in pk(o,6.)]
    L=lmap(x)[:,FR].copy()
    for nm,t in (('V',T),('Vr',Tr)):
        o=np.zeros(len(L),'f4');c=ncc(L,t);o[-TW[0]:-TW[0]+len(c)]=c;R+=[(nm,a,b) for a,b in pk(o,.15)]
    return R
def do(f):
    tag=('lab_' if 'classification' in f else '')+os.path.basename(f)[:-8];o=H+f'/work/wh/{tag}.csv'
    if os.path.exists(o): return
    p=pq.ParquetFile(f);R=[];r=0
    import pyarrow as pa;pa.set_memory_pool(pa.system_memory_pool())
    for bt in p.iter_batches(batch_size=4,columns=['audio'],use_threads=False):
        c=bt.column(0)
        for i in range(len(c)):
            x,fr=sf.read(io.BytesIO(c[i].as_py()['bytes']),dtype='float32');off=0
            if fr<90000: off=.1;x=np.pad(resample_poly(x,320,147).astype('f4'),9600)
            R+=[(tag,r,n,round(t-off,4),round(v,3)) for n,t,v in ev(x)];r+=1
        del c
    pd.DataFrame(R,columns=['file','row','kind','t','score']).to_csv(o+'.t',index=False);os.replace(o+'.t',o);print(tag,flush=True)
if __name__=='__main__':
    fs=sorted(glob.glob(D+'classification/unbalanced/*.parquet'))+sorted(glob.glob(D+'pretraining/data/*.parquet'))
    with Pool(int(os.environ.get("NW","2")),maxtasksperchild=3) as p: list(p.imap_unordered(do,fs,chunksize=1))
    print('DONE')
