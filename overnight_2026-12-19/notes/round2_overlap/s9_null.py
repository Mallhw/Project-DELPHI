import sys;sys.argv=['x','1'];from syn import *
P=pd.read_csv('pairs_auto.csv').astype({'k':int,'nov':int})
# visually confirmed ids
k1=pd.read_csv('KEY_do_not_open.csv').merge(pd.read_csv('ratings1.csv'));k1=k1[k1.kind!='C'].rename(columns={'pid':'id'})
k3=pd.read_csv('KEY3_do_not_open.csv').merge(pd.read_csv('ratings3.csv'));k3=k3[k3.kind!='syn']
vis=set(k1[k1.rating=='2'].id)|set(k3[k3.rating=='2'].id);P['vis']=P.pid.isin(vis);P['both']=P.vis&P.auto
shares={rec:g.type.value_counts(normalize=True) for rec,g in w.groupby('recording')}
def pexp(r): # chance that partner types match given recording composition (partner = first whistle's type fixed, excluding itself)
    g=w[w.recording==r.recording];n=(g.type==r.ta).sum()-1;return n/(len(g)-1)
P['pm']=[(pexp(r)+pexp(r._replace(ta=r.tb)))/2 for r in P.itertuples()]
rng=np.random.default_rng(1)
def poisbin(p,o,N=200000):
    s=(rng.random((N//20,len(p)))<np.asarray(p)).sum(1);return s.mean(),np.percentile(s,[2.5,97.5]),(np.sum(s>=o)+1)/(len(s)+1)
for t in(.3,.1):
    Q=P[P.ov>t]
    for nm in('all','auto','both','vis'):
        q=Q if nm=='all' else Q[Q[nm]]
        m,ci,p=poisbin(q.pm,q.same.sum());
        # bootstrap recordings for ratio
        a=q.groupby('recording').agg(s=('same','sum'),e=('pm','sum'));b=[(lambda z:z.s.sum()/z.e.sum())(a.iloc[rng.integers(0,len(a),len(a))]) for _ in range(2000)]
        print(f'typemix ov>{t} {nm}: n={len(q)} same={q.same.sum()} expected={m:.1f} {ci} ratio={q.same.sum()/q.pm.sum():.2f} [{np.percentile(b,2.5):.2f},{np.percentile(b,97.5):.2f}] p={p:.4g}')
P.to_csv('pairs_final.csv',index=False)
# timing null: shift same-type runs (gap<0.5 s) as units
w2=w.sort_values(['recording','start_s']);ok=set(singles().index)
def simulate(J,rng):
    R=[]
    for rec,g in w2.groupby('recording'):
        if len(g)<2: continue
        s=g.start_s.values.copy();T=g.type.values;run=np.zeros(len(g),int);last={};c=0
        for i in range(len(g)):
            if T[i] in last and s[i]-last[T[i]][1]<.5: run[i]=last[T[i]][0]
            else: c+=1;run[i]=c
            last[T[i]]=(run[i],g.end_s.values[i])
        sh=rng.uniform(-J,J,c+1) if J<1e4 else rng.uniform(0,s.max(),c+1)-np.array([0]+[s[run==q].min() for q in range(1,c+1)])
        s=s+sh[run];o=np.argsort(s);s=s[o];e=s+g.duration_s.values[o];t=T[o];ix=g.index.values[o];rr=run[o]
        for i in range(len(s)):
            for j in range(i+1,len(s)):
                if s[j]>=e[i]: break
                ov=min(e[i],e[j])-s[j]
                if rr[i]!=rr[j] and s[j]-s[i]>=.4 and ov>.1: R.append((ix[i],ix[j],s[j]-s[i],ov,t[i]==t[j]))
    return pd.DataFrame(R,columns='i j lag ov same'.split())
def run(a):
    i,j,lag=a;x=clip(i);y=clip(j);k=int(lag*SR);z=mix(x,y,k);return count(z,lag,min(len(x),k+len(y))/SR)[0]>=.08
if __name__=='__main__':
    for J in(10,30,1e9):
        S=[simulate(J,np.random.default_rng(q)) for q in range(60)];A=pd.concat(S)
        for t in(.3,.1):
            for sm in(True,False):
                n=np.array([((d.ov>t)&(d.same==sm)).sum() for d in S]);q=A[(A.ov>t)&(A.same==sm)&A.i.isin(ok)&A.j.isin(ok)].sample(250,random_state=1)
                with ProcessPoolExecutor(2) as ex: h=np.mean(list(ex.map(run,q[['i','j','lag']].astype({'i':int,'j':int}).itertuples(index=False,name=None),chunksize=10)))
                print(f'jitter {J} ov>{t} same={sm}: pairs {n.mean():.0f} (sd {n.std():.0f}), P(confirm)={h:.3f}, expected confirmed {n.mean()*h:.1f}',flush=True)
