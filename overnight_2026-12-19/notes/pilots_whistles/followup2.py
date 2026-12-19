"""More exploratory checks: selection bias of the confident filter, A-B-A mislabels, Neo duration, caller-like timing."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import p3_turns as T
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import GroupKFold
j,S=load(); rng=np.random.default_rng(0)
j2=j[j.type.isin(MAIN)&j.ok&np.isfinite(j.pitch)]; X=np.c_[S[j2.row0][:,::2],20*j2.ldur]; y=j2.type.to_numpy(); P=np.empty(len(y),object); pm=np.zeros(len(y))
for a,b in GroupKFold(5).split(X,y,j2.recording):
    k=KNeighborsClassifier(15,weights='distance').fit(X[a],y[a]); pr=k.predict_proba(X[b]); P[b]=k.classes_[pr.argmax(1)]; pm[b]=pr.max(1)
j['good']=False; j.loc[j2.index[(P==y)&(pm>.6)],'good']=True; j['pred']=None; j.loc[j2.index,'pred']=P
print('=== G1 share of units whose contour confirms the label, by gap to nearest different-type unit (selection bias check)')
E=[-9,0,.25,.5,1,2,5,10]; q=j[j.type.isin(MAIN)]; near=np.full(len(j),np.nan); NX=[]
for r,g in q.groupby('recording'):
    s,e,t=g.start.to_numpy(),g.end.to_numpy(),g.type.to_numpy(); lag=np.maximum(s[None]-e[:,None],s[:,None]-e[None]); lag[t[:,None]==t[None]]=np.inf; near[g.index]=lag.min(1)
    L=s[None]-e[:,None]; on=s[None]-s[:,None]; a,b=np.nonzero((t[:,None]!=t[None])&(on>=.4)&(L<10)); NX.append(pd.DataFrame(dict(a=g.index[a],b=g.index[b],lag=L[a,b])))
j['near']=near; c=pd.cut(j.near,E+[1e9]); print(j[j.type.isin(MAIN)].groupby(c,observed=True).good.agg(['mean','size']).round(3).T.to_string())
N=pd.concat(NX); N['both']=j.good[N.a].to_numpy()&j.good[N.b].to_numpy(); N['bin']=pd.cut(N.lag,E,right=False); print(N.groupby('bin',observed=True).both.agg(['mean','size']).round(3).T.to_string())
N['swap']=(j.pred[N.b].to_numpy()==j.type[N.a].to_numpy())|(j.pred[N.a].to_numpy()==j.type[N.b].to_numpy()); print('one contour looks like the OTHER type of the pair:',N.groupby('bin',observed=True).swap.mean().round(3).to_dict())
print('=== G2 drop units sandwiched A-B-A within 10 s (possible mislabels inside a train), then redo the excess')
def excess(qq,mask,nm,J=5,B=600):
    R=[]
    for r,g in qq.groupby('recording'):
        s,e,t=g.start.to_numpy(),g.end.to_numpy(),g.type.map({t:i for i,t in enumerate(MAIN)}).to_numpy(); run=np.zeros(len(g),int);k=0
        for u in np.unique(t): i=np.flatnonzero(t==u); nb=np.r_[True,s[i][1:]-e[i][:-1]>10]; run[i]=k+np.cumsum(nb)-1;k+=nb.sum()
        R.append((s,e,t,run,k,np.ones(len(g),bool)))
    o=sum(T.hist(s,e,t,h,'all') for s,e,t,_,_,h in R)[:,mask].sum(1); M=[]
    for _ in range(B):
        h_=np.zeros((7,7,7))
        for s,e,t,run,k,h in R: d=rng.uniform(-J,J,k)[run]; h_+=T.hist(s+d,e+d,t,h,'all')
        M.append(h_[:,mask].sum(1))
    M=np.array(M); w=o[3]+o[4]; wn=M[:,3]+M[:,4]; print(f'{nm} J={J} n units {len(qq)} obs',o.astype(int),'ratio',(o/M.mean(0)).round(2),f'| 0.5-2 s {w:.0f} vs {wn.mean():.0f} x{w/wn.mean():.2f} (null 95% {np.percentile(wn,2.5):.0f}-{np.percentile(wn,97.5):.0f}) p={(1+(wn>=w).sum())/(B+1):.4f}')
CF=np.ones((7,7),bool)
for a,b in [('SW_Nana','SW_Yosefa'),('SW_Luna','SW_Nikita')]: CF[MAIN.index(a),MAIN.index(b)]=CF[MAIN.index(b),MAIN.index(a)]=False
q=j[j.type.isin(MAIN)]; g=q.groupby('recording'); pt,nt=g.type.shift(),g.type.shift(-1); near2=((q.start-g.end.shift())<10)&((g.start.shift(-1)-q.end)<10); sand=(pt==nt)&(pt!=q.type)&near2; print('sandwiched units',sand.sum())
excess(q[~sand],CF,'no sandwiched, no confusable pairs'); excess(q[~sand&q.good],CF,'same + contour-confirmed'); excess(q[~sand&q.good],CF,'same + contour-confirmed',J=1.5)
for h in ('disc','held'): excess(q[~sand&q.good&(q.half==h)],CF,'same + contour-confirmed '+h)
print('=== G3 how concentrated? recordings/dates/type pairs holding the confirmed 0.5-2 s pairs')
Z=N[N.both&N.lag.between(.5,2)]; print('pairs',len(Z),'recordings',j.recording[Z.a].nunique(),'dates',j.date[Z.a].nunique(),'max share of one recording',round(j.recording[Z.a].value_counts(normalize=True).iloc[0],3)); print((j.type[Z.a].to_numpy()+pd.Series(' > '+j.type[Z.b].to_numpy())).value_counts().head(10).to_dict())
print('=== G4 gap shape: same-type vs different-type (clean labels), share of gaps 0-10 s per bin'); 
ed=[0,.25,.5,.75,1,1.5,2,3,5,10]
gs=j.gap[(j.ptype==j.type)&j.gap.between(0,10)]; gd=j.gap[(j.ptype!=j.type)&j.gap.between(0,10)&j.good&j.good.reindex(j.prev).to_numpy()]; print('edges',ed,'\nsame',np.round(np.histogram(gs,ed)[0]/len(gs)/np.diff(ed),3),len(gs),'\ndiff',np.round(np.histogram(gd,ed)[0]/len(gd)/np.diff(ed),3),len(gd))
print('=== G5 Neo duration vs preceding / following gap')
j['gapn']=j.groupby('recording').start.shift(-1)-j.end
for nm,gv,lo,hi,mn in [('previous gap 1-10',j.gap,1,10,0),('previous gap 1-60',j.gap,1,60,0),('previous gap 10-300',j.gap,10,300,0),('prev 1-10, tracked dur>0.6 s',j.gap,1,10,.6),('next gap 1-10',j.gapn,1,10,0)]:
    for t in ['SW_Neo','SW_Luna']:
        for h in ['disc','held','all']:
            m=(j.type==t)&j.clean&gv.between(lo,hi)&(np.exp(j.ldur)>mn)&((j.half==h)|(h=='all')); q=j[m]; v=np.log(gv[m]); k=q.cell.map(q.cell.value_counts())>1; q,v=q[k],v[k]
            A=demean(np.c_[q.ldur,v,q.snr,q.contrast],q.cell.to_numpy()); a,b=resid(A[:,0],A[:,2:]),resid(A[:,1],A[:,2:]); print(nm,t,h,'n',len(q),'r',round(a@b/np.sqrt(a@a*(b@b)),3),'slope',round(a@b/(b@b),3),'p',round(flip_p(a*b,q.recording.to_numpy(),rng),4))
