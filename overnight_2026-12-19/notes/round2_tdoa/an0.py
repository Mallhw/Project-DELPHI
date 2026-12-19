import pickle,glob,os,numpy as np,pandas as pd
O=os.path.dirname(os.path.abspath(__file__))+'/cache/'
def load(k):
    o=[]
    for f in sorted(glob.glob(f'{O}tab/{k}_*.pkl')): o+=pickle.load(open(f,'rb'))
    t=pd.DataFrame(o); s=pd.read_parquet(f'{O}sgc_{k}.parquet'); s['zs']=s.c*np.sqrt(s.n); return t.merge(s[['i','j','zs']],on=['i','j'])
if __name__=='__main__':
    t=load(0); t['dur']=t.n*.005; print(len(t)); g=t[(t.zs>2)]; b=t[t.zs<1]
    print(g[['dur','snr','fmin','fmax','occ','rough','tau','r','r2','bw','z']].describe().round(2).to_string()); print(b[['r','r2','bw','z','tau']].describe().round(2).to_string())
    for lo,hi in((0,150),(150,400),(400,800),(800,1500),(1500,9000)):
        for zl in (3,5,7,10,15):
            q=g[(g.bw>lo)&(g.bw<=hi)&(g.z>zl)&(g.r>.2)]
            dd=[];fd=[]
            for h,x in zip(q.H,q.X):
                if h[0] and h[1]: dd.append(abs(h[0]['tau']-h[1]['tau']))
                if x[0] and x[1]: fd.append(abs(x[0]['tau']-x[1]['tau']))
            if len(dd)>20: print(lo,hi,zl,len(q),'of null',((b.bw>lo)&(b.bw<=hi)&(b.z>zl)&(b.r>.2)).sum(),'time halves q25/50/75/90',np.quantile(dd,[.25,.5,.75,.9]).round(2),'freq halves',np.quantile(fd,[.25,.5,.75,.9]).round(2))
