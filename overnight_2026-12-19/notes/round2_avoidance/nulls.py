"""Shared null machinery. A clip = dict(t burst starts, w merged whistle intervals, L length, s stratum). Valid starts lie in [A0, L-A1]."""
import numpy as np
A0,A1=.05,.06
def merge(w):
    o=[]
    for a,b in sorted(map(tuple,w)):
        if o and a<=o[-1][1]: o[-1][1]=max(b,o[-1][1])
        else: o.append([a,b])
    return np.array(o,float).reshape(-1,2)
def ins(t,w): return ((t[...,None]>=w[:,0])&(t[...,None]<w[:,1])).any(-1)
def rot(c,nb,r,D): S=c["L"]-A0-A1; return ins(A0+(c["t"][None]-A0+r.uniform(0,S,(nb,1)))%S,c["w"]).sum(1)
def gap(c,nb,r,D):
    g=np.diff(np.r_[A0,np.sort(c["t"]),c["L"]-A1]).clip(0); p=r.permuted(np.tile(g,(nb,1)),axis=1); return ins(A0+np.cumsum(p,1)[:,:-1],c["w"]).sum(1)
def wperm(c,nb,r,D):
    "whistles re-laid: first and last whistle stay put, inner durations and all gaps permuted"
    w=c["w"]; k=len(w)
    if k<3: return None
    d=w[:,1]-w[:,0]; g=w[1:,0]-w[:-1,1]; G=r.permuted(np.tile(g,(nb,1)),axis=1); I=r.permuted(np.tile(d[1:-1],(nb,1)),axis=1)
    a=w[0,1]+np.cumsum(G[:,:-1],1)+np.c_[np.zeros(nb),np.cumsum(I,1)[:,:-1]]; b=a+I; t=c["t"]; m=((t[None,:,None]>=a[:,None])&(t[None,:,None]<b[:,None])).any(2); return (m|ins(t,w[[0,-1]])[None]).sum(1)
def swap(c,nb,r,D):
    "burst times of another clip (same year-hydrophone, length within 15%, whistle share within 0.1), kept at the same distance from the nearer edge"
    don=c["don"]
    if len(don)<3: return None
    P=[]
    for j in don:
        e=D[j]; u=e["t"]; x=np.where(u<e["L"]/2,u,c["L"]-(e["L"]-u)); P.append(ins(x,c["w"]).mean())   # mean share for this donor
    P=np.array(P); n=len(c["t"]); return n*P[r.integers(0,len(P),nb)]
NULL=dict(rotation=rot,gap_perm=gap,whistle_perm=wperm,swap=swap)
def donors(D):
    L=np.array([c["L"] for c in D]); f=np.array([(c["w"][:,1]-c["w"][:,0]).sum()/c["L"] for c in D]); s=np.array([c["s"] for c in D])
    for i,c in enumerate(D): k=(s==c["s"])&(np.abs(np.log(L/c["L"]))<.15)&(np.abs(f-f[i])<.1); k[i]=False; c["don"]=np.flatnonzero(k)
def test(D,which,nb=1000,seed=0,boot=2000):
    r=np.random.default_rng(seed); O=[];E=[];N=np.zeros(nb);n=0;sz=[]
    for c in D:
        v=NULL[which](c,nb,r,D)
        if v is None: continue
        O.append(ins(c["t"],c["w"]).sum()); E.append(v.mean()); N+=v; sz.append(len(c["t"]))
    O=np.array(O,float);E=np.array(E); b=r.integers(0,len(O),(boot,len(O))); R=O[b].sum(1)/E[b].sum(1); o=O.sum(); p=2*min((1+(N<=o).sum())/(nb+1),(1+(N>=o).sum())/(nb+1))
    return dict(null=which,clips=len(O),n=int(sum(sz)),obs=int(o),exp=E.sum(),ratio=o/E.sum(),lo=np.quantile(R,.025),hi=np.quantile(R,.975),p=min(p,1))
