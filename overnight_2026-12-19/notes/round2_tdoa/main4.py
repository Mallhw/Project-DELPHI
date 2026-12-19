import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import main1 as M; from main1 import *; import wh
T=pd.read_pickle(O+'clean.pkl'); rng=np.random.default_rng(3)
for G in ((8,.3,300),(6,.25,300)):
    g=T[wok(T,G)].copy(); g['good']=True; A=T[(T.t1-T.t0>=.2)|wok(T,G)].copy(); A['good']=wok(A,G); h=halves(T,G).merge(c[['i','j','cl']],on=['i','j']); m=np.quantile(h.d,.99); ms=np.quantile(h.dm,.99)
    # power: give every real succession gap two whistles from unrelated recordings
    p=con(A); tau=g[['tau','pk','pr','cl']].to_dict('records'); hit=[];big=[]
    for dt in np.repeat(p.dt.values,5):
        a,b=tau[rng.integers(len(tau))],tau[rng.integers(len(tau))]
        while a['cl']==b['cl']: b=tau[rng.integers(len(tau))]
        d=abs(a['tau']-b['tau']); hit.append(d>VC*dt+m); big.append(d>8)
    pw=np.mean(hit); J=(p.d>VC*p.dt+m).values; ci=boot(J,p.cl.values); 
    k=(p.dt<2.5).values; B=(p.d>8).values[k]; HB=(h.d>8).mean()
    print(G,'margin',round(m,2),'power for unrelated places',round(pw,3),'share',J.mean().round(4),ci,'-> implied share of unrelated-place successions',round(J.mean()/pw,4),(ci/pw).round(4),'| d>8 & dt<2.5:',B.mean().round(4),boot(B,p.cl.values[k]),'n',k.sum(),'unrelated',np.mean(big).round(3),'halves d>8',HB, 'implied',round(B.mean()/np.mean(big),4),(boot(B,p.cl.values[k])/np.mean(big)).round(4))
    g['d1']=1
    o=[]
    for _,q in g.groupby(['i','j']):
        R=list(q.itertuples())
        for x in range(len(R)):
            for y in range(x+1,len(R)):
                a,b=R[x],R[y]; ov_=min(a.t1,b.t1)-max(a.t0,b.t0)
                if ov_>=.1: o.append((a.i,a.j,a.cl,a.Index,b.Index,abs(a.t0+a.t1-b.t0-b.t1)/2,abs(a.tau-b.tau),mind(dict(pk=a.pk,pr=a.pr),dict(pk=b.pk,pr=b.pr))))
    o=pd.DataFrame(o,columns='i j cl a b dt d dm'.split()); J=((o.d>VC*o.dt+m)&(o.dm>VC*o.dt+ms)).values; print('  real overlaps n',len(o),'clips',o.groupby(['i','j']).ngroups,'clusters',o.cl.nunique(),'two places',J.sum(),J.mean().round(3),boot(J,o.cl.values) if len(o) else ''); print(o[J].round(2).to_string()); o['J']=J; o.to_pickle(O+f'ovl_{G[0]}.pkl')
# synthetic overlaps from real whistles of unrelated recordings
G=(6,.25,300); g=T[wok(T,G)&(T.t1-T.t0>.25)&(T.t1-T.t0<1.2)]; res=[]
def snip(r,L):
    x,y,s=wh.ov(r.i,r.j); a=int((((r.t0+r.t1)/2-s)-L/2)*48000); return None if a<0 or a+int(L*48000)>len(x) else (x[a:a+int(L*48000)],y[a:a+int(L*48000)],s+a/48000)
while len(res)<200:
    a,b=[g.iloc[k] for k in rng.integers(0,len(g),2)]
    if a.cl==b.cl or abs(a.tau-b.tau)<6: continue
    L=1.8; u,v=snip(a,L),snip(b,L)
    if u is None or v is None: continue
    sh=int(rng.uniform(-.1,.1)*48000); ea,eb=np.std(u[0])+np.std(u[1]),np.std(v[0])+np.std(v[1]); 
    X=[u[k]+np.roll(v[k],sh) for k in (0,1)]; S=[wh.stft(x.astype('float32')) for x in X]; rec=[False,False]; wrong=0
    for sd in (0,1):
        for tr in wh.trace(wh.snr(S[sd])):
            t_,f_=tr['t'],tr['f']; mm=None
            for q,(r,s0,off) in enumerate(((a,u[2],0),(b,v[2],sh/48000))):
                tt=t_*.005+s0-off; ins=(tt>=r.t0)&(tt<=r.t1)
                if ins.sum()<.4*(r.n) : continue
                if np.median(abs(np.interp(tt[ins],np.linspace(r.t0,r.t1,40),r.cont)/(f_[ins]*wh.DF)-1))>.03: continue
                if mm is None: mm=wh.mdelay(S[sd],S[1-sd],t_,f_)
                if ok(mm,G):
                    ta=(1-2*sd)*mm['tau']
                    if abs(ta-r.tau)<5: rec[q]=True
                    else: wrong+=1
    res.append((sum(rec),wrong,20*np.log10(ea/eb)))
r=np.array(res); print('synthetic overlaps',len(r),'both recovered',(r[:,0]==2).mean(),'one',(r[:,0]==1).mean(),'none',(r[:,0]==0).mean(),'any wrong delay',(r[:,1]>0).mean())
