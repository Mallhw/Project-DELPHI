"""Burst events from a level curve (dB, 5 ms frames). Independent of the pitch ridge."""
import numpy as np
from scipy.ndimage import median_filter
def bursts(l,thr=10.,ref=None,mind=12,merge=4):
    """runs where the 45 ms running-median level is > ref+thr for >= mind frames (60 ms); needs pulses denser than about 100/s. Returns (start,end,peak dB over ref)"""
    ref=np.percentile(l,20) if ref is None else ref; e=median_filter(l,9,mode="nearest"); b=e>ref+thr; d=np.flatnonzero(np.diff(np.r_[0,b.astype(int),0])); R=[]
    for a,z in zip(d[::2],d[1::2]):
        if R and a-R[-1][1]<merge: R[-1][1]=z
        else: R.append([a,z])
    o=[]
    for a,z in R:
        if z-a<mind: continue
        pk=np.percentile(e[a:z],75); h=max(ref+thr,pk-12)      # edges where level falls 12 dB below the burst's own level: limits echo tails
        k=np.flatnonzero(e[a:z]>h); a2,z2=a+k[0],a+k[-1]+1
        if z2-a2>=mind: o.append((a2,z2,pk-ref))
    return o
