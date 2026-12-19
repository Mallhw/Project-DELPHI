import sys;sys.argv=['x','1'];from syn import *
src=open('s5_blind.py').read();exec(src[src.index('def sheet'):src.index('sheet(list(range')].replace('segs[i]','segs[i]'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
rng=np.random.default_rng(99);P=pd.read_csv('pairs_auto.csv').astype({'k':int,'nov':int});done=set(pd.read_csv('KEY_do_not_open.csv').query("kind!='C'").pid)
K=[('pos',p,0) for p in P[P.auto].pid]+[('neg',p,0) for p in P[~P.auto&P.same&(P.ov>.3)&~P.pid.isin(done)].sample(24,random_state=4).pid]
d=pd.read_csv('syn_heldout.csv');d=d[(d.kind=='same')&(d.truth>=.08)]
for db in(0,-5,-10,-15,-20): K+=[('syn',i,db) for i in d[d.db==db].sample(12,random_state=int(-db+1)).index]
rng.shuffle(K);segs=[];rows=[]
for n,(k,q,db) in enumerate(K):
    q=int(q)
    if k=='syn':
        r=d.loc[q];x=clip(r.i);y=clip(r.j);_,lx=lead(x);_,ly=lead(y);kk=int(r.lag*SR);z=mix(x,y,kk,10**((r.db+lx-ly)/20));a=kk/SR;b=min(len(x)/SR,a+len(y)/SR)
    else: r=P.loc[q];z=stitch(r);a=r.k/SR;b=a+r.nov/SR
    segs.append((z,a,b));rows.append((n+1,k,q,db))
pd.DataFrame(rows,columns='panel kind id db'.split()).to_csv('KEY3_do_not_open.csv',index=False);print(len(K))
sheet(list(range(len(K))),'blind3',[f'T{i+1}' for i in range(len(K))])
