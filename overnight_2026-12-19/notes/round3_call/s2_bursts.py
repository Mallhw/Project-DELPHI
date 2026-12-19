"""Pass 2: bursts from envelopes only. excess = 30th percentile over the 13 bands 1.5-21 kHz of dB above the clip's rolling floor."""
import glob,numpy as np,pandas as pd,os
from scipy.ndimage import median_filter,binary_closing
H=os.path.dirname(os.path.abspath(__file__));
def excess(E):
    e=E[:,:13].astype('f4')/2;n=len(e)
    if n<=4000: fl=np.median(e,0)[None]
    else:
        c=np.arange(1000,n-999,1000);m=np.array([np.median(e[max(0,i-2000):i+2000],0) for i in c]);fl=np.stack([np.interp(np.arange(n),c,m[:,b]) for b in range(13)],1)
    return np.percentile(e-fl,30,axis=1)
def runs(m):
    d=np.diff(np.r_[0,m.astype('i1'),0]);return np.flatnonzero(d==1),np.flatnonzero(d==-1)
def bursts(x,hi=8.,dmin=.04,dmax=.5):
    """plateau = 75th pct inside the run; edge = half the plateau (dB); gaps <=10 ms closed"""
    out=[];s,t=runs(binary_closing(np.r_[0,0,x>hi,0,0],np.ones(3))[2:-2]);last=-1
    for a,b in zip(s,t):
        if b-a<4 or a<last: continue
        pl=float(np.percentile(x[a:b],75));m=x>pl/2
        i,j=a,b
        while i>0 and (m[i-1] or (i>2 and (m[i-2] or m[i-3]))): i-=1
        while j<len(x) and m[j:j+3].any(): j+=1
        while not m[j-1]: j-=1
        while not m[i]: i+=1
        d=(j-i)*.005
        if i<last: continue
        last=j
        if dmin<=d<=dmax: out.append((i*.005,j*.005,pl,float(np.mean(m[i:j])),i<=1,j>=len(x)-1))
    return out
if __name__=='__main__':
    R=[]
    for f in sorted(glob.glob(H+'/work/env/*.npz')):
        z=np.load(f);E=z['E'];k=0;tag=os.path.basename(f)[:-4]
        for r,n in enumerate(z['n']):
            if n>20:
                for b in bursts(excess(E[k:k+n])): R.append((tag,r,n*.005)+b)
            k+=n
    d=pd.DataFrame(R,columns=['file','row','clip_s','on','off','level','fill','cut0','cut1']);d.to_csv(H+'/work/bursts.csv',index=False);print(len(d));print(d.assign(l=d.file.str[:3]).groupby('l').size());print((d.off-d.on).describe());print(d.level.describe())
