import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
j,_=load(); raw=pd.read_parquet(O+'/raw.parquet'); B=3000
def seqs(d,s,e,maxgap,loops=False):
    """consecutive same-type events; runs broken when gap>maxgap or labels overlap"""
    d=d[d.type.isin(MAIN)].sort_values(['recording','type',s]); g=d.groupby(['recording','type']); 
    gap=(g[s].shift(-1)-d[e]).to_numpy(); ioi=(g[s].shift(-1)-d[s]).to_numpy(); ok=np.isfinite(gap)&(gap<=maxgap)&(gap>=-.0 if not loops else gap>-9)
    br=np.r_[True,~ok[:-1]]; run=np.cumsum(br); return d.assign(gap=gap,ioi=ioi,ok=ok,run=run,d=(d[e]-d[s]),cell=d.recording+d.type)[lambda x:x.ok]
BN={'1:1':((.4444,.5556),[(.4,.4444),(.5556,.6)]),'1:2':((.3077,.3636),[(.2857,.3077),(.3636,.4)]),'2:1':((.6364,.6923),[(.6,.6364),(.6923,.7143)])}
def ratios(v,a): return v[a]/(v[a]+v[a+1])
def stat(r):
    o=[]
    for k,(on,off) in BN.items():
        x=((r>=on[0])&(r<on[1])).sum()/(on[1]-on[0]); y=sum(((r>=l)&(r<h)).sum()/(h-l) for l,h in off)/2; o.append(np.log((x+1)/(y+1)))
    return np.array(o+[np.abs(r-.5).mean()])
rows=[];comp=[]
for nm,d,s,e,mg,lp in [('repeats',j[~j.ov],'start','end',10,False),('repeats gap>=.5',None,None,None,10,False),('loop pieces',raw,'start_s','end_s',.25,True)]:
    if d is None: Q=seqs(j[~j.ov],'start','end',10); Q=Q[Q.gap>=.5]; Q['run']=(Q.index.to_series().diff().ne(1)|Q.run.diff().ne(0)).cumsum()
    else: Q=seqs(d,s,e,mg,lp)
    for h in ['disc','held','all']:
        q=Q if h=='all' else Q[Q.half==h]; v=q.ioi.to_numpy(); run=q.run.to_numpy(); a=np.flatnonzero(run[:-1]==run[1:]); rng=np.random.default_rng(3); T=stat(ratios(v,a))
        c=pd.factorize(q.cell)[0]; o=np.argsort(c,kind='stable'); gp,du=q.gap.to_numpy(),q.d.to_numpy(); ty=pd.factorize(q.type)[0]; ot=np.argsort(ty,kind='stable')
        def sh(x,c,o): z=np.empty_like(x); z[o]=x[np.lexsort((rng.random(len(c)),c))]; return z
        nul={'ioi in rec x type':[], 'dur,gap in rec x type':[], 'ioi in type':[]}
        for _ in range(B//3):
            nul['ioi in rec x type'].append(stat(ratios(sh(v,c,o),a))); nul['dur,gap in rec x type'].append(stat(ratios(sh(gp,c,o)+sh(du,c,o),a))); nul['ioi in type'].append(stat(ratios(sh(v,ty,ot),a)))
        if lp: nul.pop('dur,gap in rec x type')   # loop pieces overlap (negative gaps), so this null is undefined
        for k,N in nul.items():
            N=np.array(N)
            for i,l in enumerate(['1:1','1:2','2:1','mean|r-.5|']): rows.append(dict(set=nm,null=k,stat=l,half=h,beta=T[i]-N[:,i].mean(),obs=T[i],p=(1+(abs(N[:,i]-N[:,i].mean())>=abs(T[i]-N[:,i].mean())).sum())/(len(N)+1),n=len(a)))
        # does gap compensate duration? label ends vs tracker durations
        A=demean(np.c_[np.log(gp.clip(.01)) if not lp else gp,du],c); k=pd.Series(c).map(pd.Series(c).value_counts()).to_numpy()>1
        comp.append(dict(set=nm,half=h,beta=np.corrcoef(A[k,0],A[k,1])[0,1],p=flip_p(A[:,0]*A[:,1],q.recording.to_numpy(),rng),n=int(k.sum())))
    r,c_=np.histogram(ratios(Q.ioi.to_numpy(),np.flatnonzero(Q.run.to_numpy()[:-1]==Q.run.to_numpy()[1:])),np.arange(0,1.01,.05)); print(nm,'ratio hist .05 bins',r)
    cv=Q.groupby('run').ioi.agg(['mean','std','size','first']); cv=cv[cv['size']>=3]; print('  runs with >=3 IOIs:',len(cv),'median CV',(cv['std']/cv['mean']).median().round(3),'| by type',(Q[Q.run.isin(cv.index)].groupby(['type','run']).ioi.agg(lambda x:x.std()/x.mean()).groupby('type').agg(['median','size'])).round(2).T.to_dict())
pd.set_option('display.width',250)
W=combine(pd.DataFrame(rows),['set','null','stat'],name='P4 ratios'); r=pd.DataFrame(rows); W['obs']=r[r.half=='all'].set_index(['set','null','stat']).obs; print(W.sort_index().round(3).to_string()); W.to_csv(O+'/p4_ratios.csv')
W=combine(pd.DataFrame(comp),['set'],name='P4 gap-duration correlation'); print(W.round(4).to_string()); W.to_csv(O+'/p4_comp.csv')
