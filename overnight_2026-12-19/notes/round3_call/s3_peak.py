"""Primary test. Intervals of burst pairs in a clip vs (A) uniform re-placement, (B) +-150 ms jitter. Synthetic calibration."""
import numpy as np,pandas as pd,os,sys,json
H=os.path.dirname(os.path.abspath(__file__));rng=np.random.default_rng(3)
BW=10;edges=np.arange(50,1501,BW);NB=len(edges)-1
def load(dmin=.04):
    m=pd.read_csv(H+'/meta.csv');m['file']=m.file.str[:-8]
    b=pd.read_csv(H+'/work/bursts.csv');b=b[(b.level>=8)&(b.off-b.on>=dmin)]
    b=b[~b.file.str.startswith('lab_')].merge(m[['file','row','start_time','year','hydrophone']],on=['file','row'])
    fs=sorted(m.file.unique());b['half']=b.file.map({f:i%2 for i,f in enumerate(fs)});return b
def dedupe(b):
    """Drop a clip if an earlier-listed clip (same year, overlapping absolute time) contains >=2 of its bursts, >=80%, at the same absolute times (+-30 ms)."""
    b=b.copy();b['abs']=b.start_time+b.on;b['dur']=b.off-b.on;drop=set();why=[]
    for y,g in b.groupby('year'):
        cl=[(k,v.start_time.iloc[0],v.start_time.iloc[0]+v.clip_s.iloc[0],v['abs'].values,v.dur.values) for k,v in g.groupby(['hydrophone','file','row'])]
        cl.sort(key=lambda c:c[1])
        for i,c in enumerate(cl):
            if c[0] in drop: continue
            for j in range(i+1,len(cl)):
                d=cl[j]
                if d[1]>c[2]: break
                if d[0] in drop: continue
                lo,hi=max(c[1],d[1]),min(c[2],d[2]);A=(c[3]>=lo)&(c[3]<=hi);B=(d[3]>=lo)&(d[3]<=hi);a,da,e,de=c[3][A],c[4][A],d[3][B],d[4][B]
                if min(len(a),len(e))<2: continue
                D=(abs(a[:,None]-e[None])<.03)&(abs(da[:,None]-de[None])<.06);k=min(D.any(1).sum(),D.any(0).sum())
                if k>=2 and k/min(len(a),len(e))>=.6:
                    small=d if len(d[3])<=len(c[3]) else c;drop.add(small[0]);why.append((y,c[0][0],d[0][0],c[0][0]==d[0][0]))
                    if small is c: break
    k=pd.MultiIndex.from_frame(b[['hydrophone','file','row']]);return b[~k.isin(list(drop))],why
def iv(on):
    on=np.sort(on);d=(on[None]-on[:,None])[np.triu_indices(len(on),1)]*1000;return d[(d>=50)&(d<1500)]
def clips(b): return [(g.on.values,(g.off-g.on).values,g.clip_s.iloc[0]) for _,g in b.groupby(['file','row'])if len(g)>1]
def hist(C): return np.histogram(np.concatenate([iv(c[0]) for c in C]+[np.empty(0)]),edges)[0]
def place(C,mode,jit=.15):
    out=[]
    for on,d,T in C:
        for _ in range(200):
            n=rng.uniform(0,np.maximum(T-d,.01)) if mode=='A' else np.clip(on+rng.uniform(-jit,jit,len(on)),0,np.maximum(T-d,.01))
            o=np.argsort(n)
            if np.all(n[o][1:]>=n[o][:-1]+d[o][:-1]+.01): break
        else:
            if mode=='B': n=on
        out.append((n,d,T))
    return out
K=np.ones(4)
def stat(h,mu,sd): return (np.convolve(h,K,'valid')-mu)/sd
def test(C,mode,n=400,win=None):
    h=hist(C);N=np.array([hist(place(C,mode)) for _ in range(n)]);W=np.array([np.convolve(x,K,'valid') for x in N]);mu=W.mean(0);sd=np.sqrt(np.maximum(W.var(0),1)) 
    z=stat(h,mu,sd);mx=((W-mu)/sd).max(1);o=dict(h=h,nullmean=N.mean(0),nulllo=np.percentile(N,2.5,0),nullhi=np.percentile(N,97.5,0),z=z,best=int(z.argmax()),zmax=float(z.max()),p=float((1+(mx>=z.max()).sum())/(n+1)))
    if win is not None: o['pwin']=float((1+(W[:,win]>=np.convolve(h,K,'valid')[win]).sum())/(n+1));o['zwin']=float(z[win]);o['obs']=int(np.convolve(h,K,'valid')[win]);o['exp']=float(mu[win])
    return o
def synth(C,frac,iv0=.33,sdv=.015):
    """clustered process without a fixed interval: keep clip lengths/durations/counts, onsets from random cluster centres with exponential-ish spread; frac of clips gets a planted fixed-interval pair"""
    out=[]
    for on,d,T in C:
        c=rng.uniform(0,T);n=np.sort((c+np.cumsum(rng.gamma(1.2,.6,len(on))+np.r_[0,d[:-1]]))%max(T-.5,.5))
        if rng.random()<frac: n[1]=n[0]+rng.normal(iv0,sdv)
        out.append((n,d,T))
    return out
