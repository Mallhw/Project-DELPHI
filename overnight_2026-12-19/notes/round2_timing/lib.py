import pandas as pd,numpy as np
CSV='/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv'
def load():
    d=pd.read_csv(CSV).sort_values(['recording','start_s']).reset_index(drop=True)
    d['t']=pd.Categorical(d.type).codes.astype(int); return d
def join(s,e,t,thr=.25):
    """returns event id per label (labels sorted by start), joining same-type pieces"""
    ev=np.empty(len(s),int); last={};n=0;end=[]
    for i in range(len(s)):
        k=last.get(t[i])
        if k is not None and s[i]-end[k]<thr: ev[i]=k; end[k]=max(end[k],e[i])
        else: ev[i]=n; last[t[i]]=n; end.append(e[i]); n+=1
    return ev
def events(s,e,t,thr=.25):
    o=np.argsort(s,kind='stable'); s,e,t=s[o],e[o],t[o]
    ev=join(s,e,t,thr); n=ev.max()+1
    S=np.full(n,np.inf);np.minimum.at(S,ev,s);E=np.full(n,-np.inf);np.maximum.at(E,ev,e);T=np.zeros(n,int);T[ev]=t
    return S,E,T
