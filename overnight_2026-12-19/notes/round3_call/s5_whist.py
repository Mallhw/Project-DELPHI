"""Pass 3: matched line scores for the V whistle and the falling whistle over every clip. Score = mean over the path of
(max of 3 bins dB - mean of +-1.5 kHz), clipped 0-15. Local maxima >=3.5 dB saved. Control: same templates mirrored in time."""
import os,glob,io,sys,numpy as np,soundfile as sf,pyarrow.parquet as pq,pandas as pd
import scipy.fft as sfft
from scipy.signal import resample_poly
from numba import njit
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));D='/Users/matt/Worker/data/openwhistle/';DT=.0025;DF=187.5;NB=160
def tm(pts,sh=0,mul=1,piv=0):
    t=np.array([p[0] for p in pts]);f=np.array([p[1] for p in pts]);n=int(round((t[-1]-t[0])/2.5))+1;tt=np.linspace(t[0],t[-1],n);ff=np.interp(tt,t,f);ff=piv+(ff-piv)*mul+sh if piv else ff*mul+sh
    return np.round(tt/2.5).astype(int),np.round(ff/.1875).astype(int)
# V: time 0 = dip centre (ms), strongest (2nd-harmonic) trace, kHz.  FALL: time 0 = start
V=[(-35,16),(-22,9),(-12,6.3),(0,5.8),(12,6.2),(25,8),(45,14),(65,20)]
F=[(0,11.7),(50,11),(100,10.7),(200,10.3),(300,9.8)]
VT=[]
for st in (.8,1,1.25):
    for m in (.85,1,1.15): VT.append(tm([(t*st,f*m) for t,f in V]))
FT=[tm(F,sh,mu,11.7) for sh in np.arange(-1.5,1.81,.3) for mu in (.6,1.1,1.8)]
def rev(T): return [(-t[::-1],f[::-1]) for t,f in T]
SETS={'V':VT,'F':FT,'Vr':rev(VT),'Fr':[(t[::-1]*-1+t.max(),f[::-1]) for t,f in FT]}
def prommap(x):
    n=512;hop=240;nf=max(0,(len(x)-n)//hop+1);P=np.empty((nf,NB),'f4');w=np.hanning(n).astype('f4')
    for s in range(0,nf,20000):
        k=np.arange(s,min(nf,s+20000));P[k]=10*np.log10(np.abs(sfft.rfft(x[(k*hop)[:,None]+np.arange(n)[None]]*w,axis=1)[:,:NB])**2+1e-11)
    return proms(P)
def proms(P):
    c=np.cumsum(np.pad(P,((0,0),(9,8)),mode='edge'),1);m=(np.pad(c,((0,0),(1,0)))[:,17:17+NB]-np.pad(c,((0,0),(1,0)))[:,:NB])/17
    Q=P-m
    h=np.median(Q[::max(1,len(Q)//2000)],0);Q-=np.where(h>2.5,h+3,0).astype('f4')  # steady tones
    Q=np.clip(Q,0,15);Q[:,1:-1]=np.maximum(np.maximum(Q[:,1:-1],Q[:,:-2]),Q[:,2:]);return Q
@njit(cache=True,fastmath=True)
def match(Q,t,f,out):
    n=len(Q);a=-t.min();b=t.max()
    for i in range(a,n-b):
        s=0.
        for k in range(len(t)): s+=Q[i+t[k],f[k]]
        s/=len(t)
        if s>out[i]: out[i]=s
def scores(x):
    Q=prommap(x);r={}
    for nm,T in SETS.items():
        o=np.zeros(len(Q),'f4')
        for t,f in T: match(Q,t.astype(np.int64),f.astype(np.int64),o)
        r[nm]=o
    return r
def peaks(o,thr=3.5,sep=40):
    i=np.flatnonzero(o>=thr);out=[]
    if len(i):
        o2=o.copy()
        for k in i[np.argsort(-o[i])]:
            if o2[k]>0: out.append((k*DT,float(o[k])));o2[max(0,k-sep):k+sep]=0
    return out
def do(f):
    tag=('lab_' if 'classification' in f else '')+os.path.basename(f)[:-8];o=H+f'/work/wh/{tag}.csv'
    if os.path.exists(o): return
    p=pq.ParquetFile(f);R=[];r=0
    for g in range(p.num_row_groups):
        c=p.read_row_group(g,columns=['audio']).column(0)
        for i in range(len(c)):
            x,fr=sf.read(io.BytesIO(c[i].as_py()['bytes']),dtype='float32')
            if fr<90000: x=np.pad(resample_poly(x,320,147).astype('f4'),9600)
            s=scores(x);
            for nm in s:
                for t,v in peaks(s[nm]): R.append((tag,r,nm,round(t-(.1 if fr<90000 else 0),4),round(v,2)))
            r+=1
        del c
    pd.DataFrame(R,columns=['file','row','kind','t','score']).to_csv(o+'.t',index=False);os.replace(o+'.t',o);print(tag,flush=True)
if __name__=='__main__':
    fs=sorted(glob.glob(D+'classification/unbalanced/*.parquet'))+sorted(glob.glob(D+'pretraining/data/*.parquet'))
    with Pool(2,maxtasksperchild=8) as p: list(p.imap_unordered(do,fs))
    print('DONE')
