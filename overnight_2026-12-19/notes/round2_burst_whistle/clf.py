"""Second stage: judge each template hit from the pitch trace from its start onwards (never from before the start, never from burst level)."""
from match import *
import numpy as np
G=24; POST=30   # 150 ms after the window
MIND=60        # 0.3 s
def feats(L,v,s,d,c):
    k=np.minimum(s+(np.arange(G)*d/(G-1)+.5).astype(int),len(L)-1); w=v[k]>0; y=np.where(w,L[k],np.nan); g=np.arange(G)
    if w.sum()<5: return None
    y=np.interp(g,g[w],y[w]); e=s+d; a=np.arange(e,e+POST,6); ok=a<len(L); po=np.full(len(a),np.nan); po[ok]=np.where(v[a[ok]]>0,L[a[ok]],np.nan); pv=np.zeros(len(a)); pv[ok]=v[a[ok]]
    V=v[s:e]>0; sl=np.diff(y)*(G-1)/d*200
    return np.r_[y,sl,d,c,V.mean(),po,pv,y[-1]-y[0],sl[-6:].min(),sl.max(),np.abs(np.diff(L[s:e][V[:len(L[s:e])]])).mean()]
def cand(L,v,T,thr=.08):
    C,K,D=scan(L,v,T,DUR[DUR>=MIND],.15,.7); return hits(C,D,thr)
