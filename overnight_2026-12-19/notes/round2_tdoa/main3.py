import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from main1 import *
def clean(t):  # whistle, not ambient noise: above 5.5 kHz, smooth contour
    C=np.stack(t.cont.values); f=np.median(C,1); R=np.abs(np.diff(C,2,axis=1)).mean(1)/(t.n/40).clip(lower=1); t=t.copy(); t['fm']=f; t['R']=R
    s=np.sign(np.diff(C,axis=1)); t['rev']=(np.abs(np.diff(s,axis=1))>0).sum(1)
    return t[(f>5500)&(t.rev<=14)&~t.zl]
if __name__=='__main__':
    T=clean(t); print('tracks',len(t),'clean',len(T),'good',T.good.sum(),'rejected good',t.good.sum()-T.good.sum())
    print('rev quantiles good clean',T[T.good].rev.quantile([.5,.9,.99]).tolist(),'noise',t[t.good&(np.array([np.median(c) for c in t.cont])<5500)].shape)
    bins=[0,.5,1,2,3,4.12,6,8,10,15,40]
    for G in ((8,.3,300),(6,.25,300),(4,.2,200)):
        h=halves(T,G).merge(c[['i','j','cl']],on=['i','j']); m=np.quantile(h.d,.99); ms=np.quantile(h.dm,.99); g=T[wok(T,G)].copy(); g['good']=True
        fd=[(abs(a['tau']-b['tau'])) for a,b in g.X if ok(a,G) and ok(b,G)]
        fo=h.cl.values%5; fr=np.zeros(len(h),bool);fs_=fr.copy()
        for q in range(5):
            a=fo!=q; fr[~a]=h.d[~a]>VC*h.dt[~a]+np.quantile(h.d[a],.99); fs_[~a]=h.dm[~a]>VC*h.dt[~a]+np.quantile(h.dm[a],.99)
        print('\n### gate',G,'whistles',len(g),'halves',len(h),'raw med/90/99',np.quantile(h.d,[.5,.9,.99]).round(2),'set 99',round(ms,2),'freq-halves n',len(fd),np.quantile(fd,[.5,.9,.99]).round(2),'rate<=10m/s with no margin',(h.d<=VC*h.dt).mean().round(3),'FA raw',fr.sum(),'set',fs_.sum(),'/',len(h))
        A=T[(T.t1-T.t0>=.2)|wok(T,G)].copy(); A['good']=wok(A,G)
        for nm,adj in (('next detected',A),('next accepted',g)):
            p=con(adj)
            for lab,mm,d in (('RAW',m,p.d),('SET',ms,p.dm)):
                print(nm,lab,'n',len(p),'clusters',p.cl.nunique(),end=' ')
                for v in (10,5,3):
                    J=(d>2*v/1.5*p.dt+mm).values; print(f'| v{v}: {J.sum()} {J.mean():.4f} {boot(J,p.cl.values)} cl{p.cl[J].nunique()}',end=' ')
                print()
            for lo,hi in((-1,.25),(.25,.6),(.6,1.2),(1.2,2.5),(2.5,10)):
                k=p[(p.gap>lo)&(p.gap<=hi)]; print('   gap',lo,hi,len(k),'raw d',np.histogram(k.d,bins)[0],'set',np.histogram(k.dm,bins)[0],'set>v3',(k.dm>4*k.dt+ms).sum())
        x=g.sample(frac=1,random_state=0).drop_duplicates('cl'); tt=x.tau.values; iu=np.triu_indices(len(x),1); rr=abs(tt[:,None]-tt[None])[iu]; print('random clusters share d>8',(rr>8).mean().round(3),'consec dt<2.5 d>8:',((p.d>8)&(p.dt<2.5)).sum(),'of',(p.dt<2.5).sum())
        if G[0]==4: p.to_pickle(O+'con_loose.pkl')
        if G[0]==8: p.to_pickle(O+'con_strict.pkl')
    T.to_pickle(O+'clean.pkl')
    R=np.load(O+'win_0.npy',mmap_mode='r'); ii=np.asarray(R[:,0]); jj=np.asarray(R[:,1]); k=(ii==9897)&(jj==996); r=np.asarray(R[k]); r=r[(abs(r[:,3])<22)&(r[:,4]>.12)]; u=r[:,2]*.4; m0=np.median(r[:,3]); s=abs(r[:,3]-m0)<1; print('drift clip: n',s.sum(),'span s',u[s].min(),u[s].max(),'lag med',m0,'slope ms/100s',np.polyfit(u[s],r[s,3],1)[0]*100)
