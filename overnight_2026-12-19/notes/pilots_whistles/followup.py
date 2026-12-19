"""Exploratory robustness checks on the survivors/near-misses. Not part of the corrected test families."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import p3_turns as T, p2_matching as M
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import GroupKFold
j,S=load()
print('=== F1 P3 excess under stricter label control (jitter +-5 s, 1000 nulls)')
# contour-only classifier, whole recordings held out; keep units whose own contour supports the label
j2=j[j.type.isin(MAIN)&j.ok&np.isfinite(j.pitch)]; X=np.c_[S[j2.row0][:,::2],20*j2.ldur]; y=j2.type.to_numpy(); P=np.empty(len(y),object); pm=np.zeros(len(y))
for a,b in GroupKFold(5).split(X,y,j2.recording):
    k=KNeighborsClassifier(15,weights='distance').fit(X[a],y[a]); pr=k.predict_proba(X[b]); P[b]=k.classes_[pr.argmax(1)]; pm[b]=pr.max(1)
good=set(j2.index[(P==y)&(pm>.6)]); print('contour kNN acc',(P==y).mean().round(3),'confident-correct units',len(good),'of',len(j2))
conf=pd.crosstab(y,P,normalize='index').round(2); print(conf.to_string())
def build(q):
    R=[]
    for r,g in q.groupby('recording'):
        s,e,t=g.start.to_numpy(),g.end.to_numpy(),g.type.map({t:i for i,t in enumerate(MAIN)}).to_numpy(); run=np.zeros(len(g),int);k=0
        for u in np.unique(t):
            i=np.flatnonzero(t==u); nb=np.r_[True,s[i][1:]-e[i][:-1]>10]; run[i]=k+np.cumsum(nb)-1;k+=nb.sum()
        R.append((s,e,t,run,k,np.ones(len(g),bool),g.half.iloc[0]))
    return R
CF=np.ones((7,7),bool); L=MAIN.index
for a,b in [('SW_Nana','SW_Yosefa'),('SW_Luna','SW_Nikita')]: CF[L(a),L(b)]=CF[L(b),L(a)]=False
q=j[j.type.isin(MAIN)]
sets={'all':(q,np.ones((7,7),bool)),'no Nana-Yosefa/Luna-Nikita':(q,CF),'confident contours':(q[q.index.isin(good)],np.ones((7,7),bool)),'confident + no confusable pairs':(q[q.index.isin(good)],CF),'singles only (no joined loops), confident, no confusable':(q[q.index.isin(good)&(q.n==1)],CF)}
for nm,(qq,mk) in sets.items():
    R=build(qq)
    for J in (5,2.5):
        rng=np.random.default_rng(4)
        for half in ([None,'disc','held'] if J==5 else [None]):
            RR=[r for r in R if half in (None,r[6])]
            o=sum(T.hist(s,e,t,hi,'all') for s,e,t,_,_,hi,_ in RR)[:,mk].sum(1); N=[]
            for _ in range(1000 if half is None else 400):
                h=np.zeros((7,7,7))
                for s,e,t,run,k,hi,_ in RR: d=rng.uniform(-J,J,k)[run]; h+=T.hist(s+d,e+d,t,hi,'all')
                N.append(h[:,mk].sum(1))
            N=np.array(N); f=lambda o:np.r_[o,o[1:4].sum(-1) if o.ndim==1 else 0]
            o1=o[1:4].sum(); N1=N[:,1:4].sum(1); c=(o[0]/o1); cn=N[:,0]/N1
            print(f'{nm} | J={J} {half or "all"}: obs',o.astype(int),'ratio',(o/N.mean(0)).round(2),'z',((o-N.mean(0))/N.std(0)).round(1),f'| 0-1 s: {o1:.0f} vs {N1.mean():.0f}, x{o1/N1.mean():.2f}, p={(1+(N1>=o1).sum())/(len(N1)+1):.4f} | overlap/(0-1) {c:.2f} vs {cn.mean():.2f} p_low={(1+(cn<=c).sum())/(len(cn)+1):.3f}')
print('=== F2 does order matter? directed asymmetry of 0-1 s pairs, sign test by type pair')
O0=sum(T.hist(s,e,t,hi,'all') for s,e,t,_,_,hi,_ in build(q))[1:4].sum(0)
from scipy.stats import binomtest
for a in range(7):
    for b in range(a+1,7):
        n1,n2=int(O0[a,b]),int(O0[b,a])
        if n1+n2>=20: print(MAIN[a],'->',MAIN[b],n1,'reverse',n2,'p',round(binomtest(n1,n1+n2).pvalue,3))
print('=== F3 same-type similarity versus gap, finer bins and controls')
_,(Pz,E,sel,V,sd)=M.same('all',B=2); rng=np.random.default_rng(0)
def show(m,l):
    m=np.asarray(m); 
    if m.sum()<15: return
    e=E[m]/sd; r=Pz.rec[m].to_numpy(); u=np.unique(r); g=[np.flatnonzero(r==x) for x in u]; bs=np.array([e[np.concatenate([g[i] for i in rng.integers(0,len(u),len(u))])].mean(0) for _ in range(500)]); lo,hi=np.percentile(bs,[2.5,97.5],0)
    print(f'{l:38s} n={m.sum():5d} '+' '.join(f'{v}:{a:+.3f}[{x:+.2f},{y:+.2f}]' for v,a,x,y in zip(V,e.mean(0),lo,hi)))
for l,h in [(.25,.5),(.5,1),(1,2),(2,5),(5,10)]: show(Pz['adj']&Pz.lag.between(l,h,inclusive='left'),f'adjacent gap {l}-{h}')
show(~Pz['adj']&Pz.lag.between(1,10),'1-10 s, something in between'); show(Pz.lag.between(10,30),'10-30'); show(Pz.lag.between(30,60),'30-60')
for t in ['SW_Luna','SW_Neo']: show(Pz['adj']&Pz.lag.between(1,10)&(Pz.type==t),t+' adjacent 1-10')
print('=== F4 "first whistle shifts toward the next" (0-1 s): tracker contamination?')
for yy in ['core','pitch']:
    for cellcol in ['cell','tcell']:
        q=j[j.clean&j.type.isin(MAIN)]; q=q[q[cellcol].map(q[cellcol].value_counts())>1]; A=demean(q[[yy,'snr','contrast']].to_numpy(),q[cellcol].to_numpy()); r=pd.Series(resid(A[:,0],A[:,1:]),q.index); mu=q[yy]-A[:,0]
        for nm,l,h,ex in [('0-1',0,1,False),('0-.25',0,.25,False),('.25-1',.25,1,False),('.25-1 confident labels',.25,1,True)]:
            b=q.index[(q.ptype!=q.type)&q.gap.between(l,h)&q.prev.isin(q.index)]; a=q.prev[b].to_numpy()
            if ex: k=np.array([x in good and z in good for x,z in zip(a,b)],bool); a,b=a[k],b[k]
            sc=-np.sign(mu[a].to_numpy()-mu[b].to_numpy())*r[a].to_numpy(); print(yy,cellcol,nm,'n',len(a),'shift of A toward B (st)',sc.mean().round(3),'p',round(flip_p(sc,q.recording[b].to_numpy(),rng),4))
print('=== F5 Neo duration vs gap: loop pieces or real?')
for l in (.25,.5,1,2):
    q=j[(j.type=='SW_Neo')&j.clean&j.gap.between(l,10)]; q=q[q.cell.map(q.cell.value_counts())>1]; A=demean(np.c_[q.ldur,np.log(q.gap),q.snr,q.contrast],q.cell.to_numpy()); a,b=resid(A[:,0],A[:,2:]),resid(A[:,1],A[:,2:]); print('gap>=',l,'n',len(q),'r',(a@b/np.sqrt(a@a*(b@b))).round(3),'slope',(a@b/(b@b)).round(3),'p',flip_p(a*b,q.recording.to_numpy(),rng))
print('=== F6 precision of the P1 nulls: 95% bootstrap CI, all types pooled')
for yy,x,nm in [('pitch','d','prev type differs'),('ldur','d','prev type differs'),('fend','d','prev type differs'),('pitch','p','log position'),('ldur','p','log position')]:
    q=j[j.clean&j.type.isin(MAIN)]; q=q[q.gap.between(.25,10)] if x=='d' else q; q=q[q.cell.map(q.cell.value_counts())>1]; v=(q.ptype!=q.type).astype(float) if x=='d' else np.log(q.pos); A=demean(np.c_[q[yy],v,q.snr,q.contrast]+0.0,q.cell.to_numpy()); a,b=resid(A[:,0],A[:,2:]),resid(A[:,1],A[:,2:]); c=pd.factorize(q.recording)[0]; n_=np.bincount(c,a*b); d_=np.bincount(c,b*b); bs=[]
    for _ in range(4000): i=rng.integers(0,len(n_),len(n_)); bs.append(n_[i].sum()/d_[i].sum())
    print(nm,yy,'n',len(q),'b',(a@b/(b@b)).round(3),'CI',np.percentile(bs,[2.5,97.5]).round(3),'within-cell SD',a.std().round(2), 'cases with a different previous type' if x=='d' else '',int((v>0).sum()))
