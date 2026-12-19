import sys; sys.path.insert(0,sys.argv[1]); D=sys.argv[1]
import os; os.environ['NUMBA_NUM_THREADS']='1'
from worlds import *; import multiprocessing as mp, pickle
d=load(); t=d.t.to_numpy().astype(np.int64); S=Data(d); rng=np.random.default_rng(0)
ix={s:i for i,s in enumerate(SHORT)}; LK=[('Neo','Dana'),('Dana','Neo'),('Nana','Yosefa'),('Yosefa','Nana'),('Nikita','Luna'),('Luna','Nikita'),('Luna','NSW_1')]; LI=[(ix[a],ix[b]) for a,b in LK]
def links(R): q=bh(R['p'],OFF); return (q<.05)&OFF
def show(R): A=links(R); return ' '.join(f"{SHORT[a]}>{SHORT[b]}({R['obs'][a,b]}/{R['mean'][a,b]:.0f})" for a,b in zip(*np.where(A)))
SIX=['global','date','recording','bout','rec_runs','bout_runs']
@njit
def perrec(kind,t,f,rec,gi,gb,seg,segb,segof,ow,rf,r,rr,n,sd,k,nr,thin):
    np.random.seed(sd); m=np.zeros((nr,k,k)); C=np.zeros((nr,k,k)); tt=t.copy(); tot=np.zeros((k,k)); v=np.zeros((k,k)); z=np.zeros((1,1))
    if kind==1: mcstep(r,seg,gi,gb,ow,segb,segof,50*len(r),z,rf)
    for p in range(n):
        tot[:]=0
        if kind==0:
            shuf(tt,gi,gb)
            for i in range(len(tt)-1):
                if f[i]: m[rec[i],tt[i],tt[i+1]]+=1
        else:
            mcstep(r,seg,gi,gb,ow,segb,segof,thin*len(r),z,rf)
            for i in range(len(r)-1):
                if rf[i]: m[rr[i],r[i],r[i+1]]+=1
    return m/n
def expected(name,n=5000):
    z=np.zeros(1,np.int64); nr=S.rec.max()+1
    if name in S.I: gi,gb,_=S.I[name]; return perrec(0,t,S.f,S.rec,gi,gb,z,z,z,z,np.zeros(1,bool),z,z,n,5,K,nr,3)
    sg=S.bout if name=='bout_runs' else S.rec; last=runs_of(t,sg); seg=sg[last]; gi,gb,ow=grp(seg); sb=gbounds(seg)
    return perrec(1,t,S.f,S.rec,gi,gb,seg,sb,np.repeat(np.arange(len(sb)-1),np.diff(sb)),ow,S.f[last].copy(),t[last].copy(),S.rec[last],n,5,K,nr,3)
def noisy(x,e,r,structured=True):
    y=x.copy(); part={ix['Nana']:['Yosefa','Shy'],ix['Yosefa']:['Nana','Shy'],ix['Shy']:['Nana','Yosefa'],ix['Luna']:['Nikita'],ix['Nikita']:['Luna']}; fr=np.bincount(x,minlength=K)/len(x)
    for i in np.where(r.random(len(x))<e)[0]:
        a=x[i]
        if a in part and (not structured or r.random()<.6):
            c=[ix[q] for q in part[a]]; w=fr[c]; y[i]=r.choice(c,p=w/w.sum())
        elif structured:
            w=fr.copy(); w[a]=0; y[i]=r.choice(K,p=w/w.sum())
    return y
def inject(th,i):           # real recording composition and run skeleton, one favoured link
    np.random.seed(i); seed(i); last=runs_of(t,S.rec); r=t[last].copy(); seg=S.rec[last]; gi,gb,ow=grp(seg); sb=gbounds(seg); so=np.repeat(np.arange(len(sb)-1),np.diff(sb)); rf=S.f[last].copy()
    mcstep(r,seg,gi,gb,ow,sb,so,100*len(r),TH0,rf); mcstep(r,seg,gi,gb,ow,sb,so,200*len(r),th,rf); return np.repeat(r,np.diff(np.r_[-1,last]))
def job(a):
    kind=a[0]
    if kind=='noise_real':
        _,e,i=a; x=noisy(t,e,np.random.default_rng(i)); R=S.null(x,'rec_runs',nperm=2000,sd=i,thin=2); A=links(R); return [dict(kind=kind,e=e,i=i,n=int(A.sum()),**{f'{p}>{q}':int(A[ix[p],ix[q]]) for p,q in LK},**{f'r_{p}>{q}':R['obs'][ix[p],ix[q]]/R['mean'][ix[p],ix[q]] for p,q in LK})]
    if kind=='noise_null':
        _,e,i=a; _,x=make('R_runs',S,d,t,K,30000+i); x=noisy(x,e,np.random.default_rng(i),False); o=[]
        for nl in ['rec_runs','recording','bout_runs']:
            R=S.null(x,nl,nperm=2000,sd=i,thin=2); A=links(R); o.append(dict(kind=kind,null=nl,e=e,i=i,n=int(A.sum()),ny=int(A[5,4]),yn=int(A[4,5]),o_ny=int(R['obs'][5,4]),o_yn=int(R['obs'][4,5]),r_ny=R['obs'][5,4]/R['mean'][5,4],diff=int(R['obs'][5,4]-R['obs'][4,5]),other=int(A.sum()-A[5,4]-A[4,5]))) 
        return o
    if kind=='power':
        _,p,q,m,i=a; th=np.zeros((K,K)); th[ix[p],ix[q]]=np.log(m); x=inject(th,i); o=[]
        for nl in SIX:
            R=S.null(x,nl,nperm=2000,sd=i,thin=2); A=links(R); o.append(dict(kind=kind,pair=f'{p}>{q}',mult=m,i=i,null=nl,hit=int(A[ix[p],ix[q]]),ratio=R['obs'][ix[p],ix[q]]/R['mean'][ix[p],ix[q]],obs=int(R['obs'][ix[p],ix[q]]),others=int(A.sum()-A[ix[p],ix[q]])))
        return o
    if kind=='split':
        _,i=a; r=np.random.default_rng(i); nd=d.day.max()+1
        h=(np.arange(nd)%2==0) if i==0 else np.isin(np.arange(nd),r.permutation(nd)[:nd//2]); o=[]
        for nl in ['rec_runs','recording']:
            A=[]
            for s in (h,~h):
                dd=d[s[d.day]].reset_index(drop=True); A.append(Data(dd).null(dd.t.to_numpy(),nl,nperm=2000,sd=i+1,thin=2))
            for x,y in ((0,1),(1,0)):
                L=links(A[x]); n=int(L.sum()); pr=A[y]['p']; ok=L&(pr*max(n,1)<.05)
                o.append(dict(kind=kind,i=i,null=nl,disc=x,n=n,rep=int(ok.sum()),**{f'd_{p}>{q}':int(L[ix[p],ix[q]]) for p,q in LK},**{f'r_{p}>{q}':int(ok[ix[p],ix[q]]) for p,q in LK},**{f'x_{p}>{q}':A[x]['obs'][ix[p],ix[q]]/max(A[x]['mean'][ix[p],ix[q]],.01) for p,q in LK}))
        return o
if __name__=='__main__':
    print('== variants (real data, 20000 permutations; BH links)')
    V={'primary':{},'overlaps kept':dict(overlap=True),'gap<=2':dict(gap=2),'gap<=5':dict(gap=5),'gap<=10':dict(gap=10),'gap<=30':dict(gap=30),'bout gap 5':dict(boutgap=5),'bout gap 30':dict(boutgap=30)}
    tab=[]
    for v,kw in V.items():
        S2=Data(d,**kw)
        for nl in (['bout','bout_runs'] if v.startswith('bout') else SIX):
            R=S2.null(t,nl,nperm=20000,sd=7); print(f"{v:14s} {nl:10s} pairs {R['obs'].sum()} cross {R['obs'][OFF].sum()} | {show(R)}"); tab.append(dict(variant=v,null=nl,links=int(links(R).sum()),**{f'{SHORT[a]}>{SHORT[b]}':f"{R['obs'][a,b]}/{R['mean'][a,b]:.1f} p{R['p'][a,b]:.4f}" for a,b in LI}))
    pd.DataFrame(tab).to_csv(D+'/variants.csv',index=False); print(pd.DataFrame(tab).to_string())
    print('\n== short-gap check: drop transitions with gap below x (run-keeping within recording)')
    g=np.r_[S.s[1:]-S.e[:-1],9]; f0=S.f.copy()
    for lo in (0,.1,.25,.5,1.):
        S.f=f0&(g>=lo); R=S.null(t,'rec_runs',nperm=20000,sd=8); print(lo,show(R),'| N>Y',R['obs'][5,4],round(R['mean'][5,4],1),'p',round(R['p'][5,4],4),'| N>D',R['obs'][1,6],round(R['mean'][1,6],1),round(R['p'][1,6],4),'| D>N',R['obs'][6,1],round(R['mean'][6,1],1),round(R['p'][6,1],4))
    S.f=f0
    for a,b in LI: 
        m=f0[:-1]&(t[:-1]==a)&(t[1:]==b); print(SHORT[a],SHORT[b],'n',m.sum(),'median gap',round(np.median(g[:-1][m]),2),'share<.25',round((g[:-1][m]<.25).mean(),2),'recs',len(set(S.rec[:-1][m])),'dates',len(set(S.day[:-1][m])),'max one rec',np.bincount(S.rec[:-1][m]).max())
    print('\n== merge confusable types'); M=t.copy(); M[(t==5)|(t==7)]=4; R=S.null(M,'rec_runs',nperm=20000,sd=9); print('Nana/Yosefa/Shy as one:',show(R)); M2=M.copy(); M2[M==2]=0; R=S.null(M2,'rec_runs',nperm=20000,sd=9); print('also Luna/Nikita as one:',show(R))
    print('\n== direction, sign-flip by recording'); nr=S.rec.max()+1; O=np.zeros((nr,K,K)); i=np.where(S.f)[0]; np.add.at(O,(S.rec[i],t[i],t[i+1]),1)
    day=np.zeros(nr,int); day[S.rec]=S.day; rows=[]; sg=rng.choice([-1,1],(20000,nr))
    for a in range(K):
        for b in range(a+1,K):
            x=O[:,a,b]-O[:,b,a]; N=O[:,a,b].sum()+O[:,b,a].sum()
            if N==0: continue
            bs=rng.integers(0,nr,(4000,nr)); A_=O[:,a,b][bs].sum(1); B_=O[:,b,a][bs].sum(1); lo,hi=np.nanpercentile(A_/np.maximum(A_+B_,1),[2.5,97.5])
            xd=np.bincount(day,x); sd_=rng.choice([-1,1],(20000,len(xd)))
            rows.append(dict(pair=f'{SHORT[a]}-{SHORT[b]}',ab=int(O[:,a,b].sum()),ba=int(O[:,b,a].sum()),share=O[:,a,b].sum()/N,lo=lo,hi=hi,p=(1+(abs(sg@x)>=abs(x.sum())).sum())/20001,p_date=(1+(abs(sd_@xd)>=abs(x.sum())).sum())/20001))
    X=pd.DataFrame(rows); X['q']=bh(X.p.to_numpy()); X.to_csv(D+'/direction.csv',index=False); print(len(X),'tests'); print(X.sort_values('p').head(8).round(4).to_string())
    print('\n== bootstrap ratio, leave-one-date-out'); rows=[]
    for nl in ['recording','bout','rec_runs','bout_runs']:
        E=expected(nl)
        for (a,b),(p,q) in zip(LI,LK):
            o=O[:,a,b]; e=E[:,a,b]; br=rng.integers(0,nr,(5000,nr)); r1=np.percentile(o[br].sum(1)/e[br].sum(1),[2.5,97.5]); od=np.bincount(day,o); ed=np.bincount(day,e); bd=rng.integers(0,len(od),(5000,len(od))); r2=np.percentile(od[bd].sum(1)/ed[bd].sum(1),[2.5,97.5]); lo=(od.sum()-od)/(ed.sum()-ed)
            rows.append(dict(null=nl,link=f'{p}>{q}',obs=int(o.sum()),exp=e.sum(),ratio=o.sum()/e.sum(),rec_lo=r1[0],rec_hi=r1[1],date_lo=r2[0],date_hi=r2[1],lodo_min=lo.min(),lodo_max=lo.max()))
    X=pd.DataFrame(rows); X.to_csv(D+'/bootstrap.csv',index=False); print(X.round(2).to_string())
    print('\n== leave one date out, full re-test (rec_runs, BH over 90)',flush=True)
    tot={}
    for y in range(d.day.max()+1):
        dd=d[d.day!=y].reset_index(drop=True); R=Data(dd).null(dd.t.to_numpy(),'rec_runs',nperm=2000,sd=y+1,thin=2)
        for a,b in zip(*np.where(links(R))): tot[f'{SHORT[a]}>{SHORT[b]}']=tot.get(f'{SHORT[a]}>{SHORT[b]}',0)+1
    print('of',d.day.max()+1,tot,flush=True)
    J=[('split',i) for i in range(201)]+[('noise_real',e,i) for e in (.05,.1,.2) for i in range(100)]+[('noise_null',e,i) for e in (0.,.05,.1,.2,.3) for i in range(100)]
    J+=[('power',p,q,m,i) for p,q in [('Neo','Dana'),('Luna','Neo'),('Nana','Yosefa')] for m in (1.5,2.,3.) for i in range(60)]
    with mp.get_context('fork').Pool(2,maxtasksperchild=60) as P: R=[x for y in P.imap_unordered(job,J,chunksize=2) for x in y]
    pickle.dump(R,open(D+'/robust.pkl','wb')); R=pd.DataFrame(R)
    s=R[R.kind=='split']; c=['n','rep']+[x for x in s.columns if x[:2] in('d_','r_') and '>' in x]
    print('\n== alternate-date split'); print(s[s.i==0][['null','disc']+c].to_string()); print('\n== 200 random date splits, means'); print(s[s.i>0].groupby('null')[c].mean().round(3).T.to_string())
    s=R[R.kind=='noise_real']; print('\n== noise added to real labels: share declared, then mean ratio'); print(s.groupby('e')[['n']+[f'{p}>{q}' for p,q in LK]+[f'r_{p}>{q}' for p,q in LK]].mean().round(2).T.to_string())
    s=R[R.kind=='noise_null']; print('\n== confusion in a no-interaction world'); print(s.groupby(['null','e'])[['n','ny','yn','other','o_ny','o_yn','r_ny']].mean().round(3).to_string()); print(s[s.null=='rec_runs'].groupby('e')['diff'].agg(['max',lambda x:x.quantile(.975)]))
    s=R[R.kind=='power']; print('\n== power'); print(s.groupby(['pair','mult','null'])[['hit','ratio','obs','others']].mean().round(2).unstack('null').to_string())
