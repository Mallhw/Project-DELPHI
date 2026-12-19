import numpy as np,pandas as pd
w=pd.read_csv('index.csv');A=np.memmap('all.i16','int16','r')
def clip(i): a=w.loc[i];return np.array(A[a.pos:a.pos+a.n],float)
def pairs(): return pd.read_csv('pairs.csv').astype({'k':int,'nov':int})
def stitch(r):
    x=clip(r.i);y=clip(r.j);e=r.k+len(y)
    return np.concatenate([x,y[len(x)-r.k:]]) if e>len(x) else x
def singles():
    p=pairs();b=set(p.i)|set(p.j);s=w[~w.index.isin(b)].copy()
    # no neighbour within 50 ms either
    g=w.groupby('recording');pe=g.end_s.shift();ns=g.start_s.shift(-1)
    return s[~((s.start_s-pe[s.index]<.05)|(ns[s.index]-s.end_s<.05))]
