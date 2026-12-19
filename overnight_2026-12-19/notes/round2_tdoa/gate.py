# merge A-/B-traced copies, restrict to confirmed ch0/ch1 pairs, choose quality gate from WITHIN-whistle halves only, crosstalk flags
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from an0 import *
VC=2*10/1500*1e3   # ms delay change per s, worst case 10 m/s
def merge(t):
    out=[]
    for _,q in t.groupby(['i','j']):
        q=q.sort_values('z',ascending=False); keep=[]
        for r in q.itertuples():
            dup=False
            for g in keep:
                a,b=max(r.t0,g.t0),min(r.t1,g.t1)
                if b-a>.4*min(r.t1-r.t0,g.t1-g.t0):
                    u=np.linspace(a,b,9); fa=np.interp(u,np.linspace(r.t0,r.t1,40),r.cont); fb=np.interp(u,np.linspace(g.t0,g.t1,40),g.cont)
                    rt=np.median(fa/fb)
                    if min(abs(rt-1),abs(rt-2),abs(rt-.5),abs(rt-1.5),abs(rt-.667),abs(rt-3),abs(rt-.333))<.06: dup=True
            if not dup: keep.append(r)
        out+=keep
    return pd.DataFrame(out).drop(columns='Index')
def mind(a,b,fr=.6):                     # distance between arrival sets: smallest difference between any strong peaks (>=fr of main)
    pa=[p for p,r in zip(a['pk'],a['pr']) if r>=fr*a['pr'][0]]; pb=[p for p,r in zip(b['pk'],b['pr']) if r>=fr*b['pr'][0]]
    return min(abs(x-y) for x in pa for y in pb)
def ok(m,G): return m is not None and m['z']>G[0] and m['r']>G[1] and m['bw']>G[2] and abs(m['tau'])<20.5
def wok(t,G): return (t.z>G[0])&(t.r>G[1])&(t.bw>G[2])&(t.tau.abs()<20.5)
def halves(t,G):
    o=[]
    for r in t.itertuples():
        a,b=r.H
        if ok(a,G) and ok(b,G): o.append((r.i,r.j,r.HT[1]-r.HT[0],abs(a['tau']-b['tau']),mind(a,b),a['tau'],b['tau'],r.t0))
    return pd.DataFrame(o,columns='i j dt d dm ta tb t0'.split())
if __name__=='__main__':
    c=pd.read_parquet(O+'confirmed.parquet'); t=load(0); n0=len(t)
    t=t.merge(c[['i','j','hh','y','S','zero']],on=['i','j']); t=t[t.hh==1]; t=merge(t)
    print('tracks',n0,'in confirmed 0/1 merged',len(t),'pairs',t.groupby(['i','j']).ngroups)
    t['zl']=t.tau.abs()<.06
    print('zero-lag whistles',t.zl.sum(),'of',len(t),'| tracks with fs: duration',(t.t1-t.t0).median())
    t.to_pickle(O+'wh.pkl')
    for G in [(4,.2,200),(6,.25,300),(8,.3,300),(8,.35,400),(10,.35,400),(12,.4,400),(15,.4,400)]:
        h=halves(t[~t.zl],G); w=wok(t,G)&~t.zl
        if len(h)<30: continue
        print(G,'whistles',w.sum(),'halves n',len(h),'d med/90/95/99',np.quantile(h.d,[.5,.9,.95,.99]).round(2),'peakset 90/95/99',np.quantile(h.dm,[.9,.95,.99]).round(2),'d>VC*dt',(h.d>VC*h.dt).mean().round(3),'med dt',round(h.dt.median(),2))
