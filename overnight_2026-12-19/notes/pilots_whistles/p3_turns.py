"""Timing between DIFFERENT types. All ordered pairs (A, B): B onset >=0.4 s after A onset (labelling floor) and <=10 s after A offset.
Null: each same-type run (gaps <10 s) is moved rigidly by uniform +-J s, which keeps each type's own rhythm and the local density."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from multiprocessing import Pool
j,_=load(); q0=j[j.type.isin(MAIN)].copy(); E=[-9,0,.25,.5,1,2,5,10]; LAB=['overlap','0-.25','.25-.5','.5-1','1-2','2-5','5-10']
q0['t']=q0.type.map({t:i for i,t in enumerate(MAIN)})
dsnr=q0.snr.median()
REC=[]
for r,g in q0.groupby('recording'):
    s,e,t=g.start.to_numpy(),g.end.to_numpy(),g.t.to_numpy(); run=np.zeros(len(g),int); k=0
    for u in np.unique(t):
        i=np.flatnonzero(t==u); nb=np.r_[True,s[i][1:]-e[i][:-1]>10]; run[i]=k+np.cumsum(nb)-1; k+=nb.sum()
    REC.append((r,g.half.iloc[0],s,e,t,run,k,(g.snr.to_numpy()>dsnr)))
def hist(s,e,t,hi,mode):
    lag=s[None]-e[:,None]; on=s[None]-s[:,None]; ok=(t[:,None]!=t[None])&(on>=.4)&(lag<10)
    if mode=='quiet': ok&=~hi[None]|~hi[:,None]
    if mode=='loud': ok&=hi[None]&hi[:,None]
    a,b=np.nonzero(ok); h=np.zeros((7,7,7)); np.add.at(h,(np.digitize(lag[a,b],E)-1,t[a],t[b]),1); return h
def job(a):
    J,seed,B=a; rng=np.random.default_rng(seed); N=np.zeros((B,len(REC),7,7,7),np.float32)
    for k in range(B):
        for i,(r,h,s,e,t,run,m,hi) in enumerate(REC):
            d=rng.uniform(-J,J,m)[run]; N[k,i]=hist(s+d,e+d,t,hi,'all')
    return J,N.sum((3,4)),N.sum(1)if False else np.stack([N[:,[x[1]==h for x in REC]].sum(1) for h in('disc','held')],1)
if __name__=='__main__':
    O0=np.stack([hist(s,e,t,hi,'all') for r,h,s,e,t,run,m,hi in REC]); half=np.array([x[1] for x in REC]); res={}
    for J in (5,20):
        with Pool(6) as P: R=P.map(job,[(J,s,100) for s in range(20)])
        Nr=np.concatenate([r[1] for r in R]); Np=np.concatenate([r[2] for r in R]); res[J]=Np; B=len(Nr); rows=[]
        for h in ['disc','held','all']:
            m=half==h if h!='all' else half!=''
            o=O0[m].sum((0,2,3)); n=Nr[:,m].sum(1)
            for i,l in enumerate(LAB): rows.append(dict(bin=l,half=h,beta=np.log(o[i]/n[:,i].mean()),p=(1+(abs(n[:,i]-n[:,i].mean())>=abs(o[i]-n[:,i].mean())).sum())/(B+1),n=o[i],null=n[:,i].mean()))
        r=pd.DataFrame(rows); W=combine(r,['bin'],name=f'P3 gap bins, log(obs/null), jitter {J}s'); W['ratio']=np.exp(W.beta_all); W['null']=r[r.half=='all'].set_index('bin').null; print(W.round(3).to_string()); W.to_csv(O+f'/p3_bins_J{J}.csv')
        rows=[]
        for a in range(7):
            for b in range(7):
                if a==b: continue
                for nm,bb in [('overlap',[0]),('0-1',[1,2,3])]:
                    for h in ['disc','held','all']:
                        m=half==h if h!='all' else half!=''; o=O0[m][:,bb,a,b].sum(); n=(Np[:,['disc','held'].index(h)] if h!='all' else Np.sum(1))[:,bb,a,b].sum(1)
                        rows.append(dict(A=MAIN[a],B=MAIN[b],win=nm,half=h,beta=np.log((o+.5)/(n.mean()+.5)),p=(1+(abs(n-n.mean())>=abs(o-n.mean())).sum())/(B+1),n=o,null=n.mean()))
        r=pd.DataFrame(rows); keep=r[r.half=='all'].query('null>=8')[['A','B','win']]; r=r.merge(keep); W=combine(r,['A','B','win'],name=f'P3 directed pairs (null>=8), jitter {J}s'); W['null']=r[r.half=='all'].set_index(['A','B','win']).null; print(W.round(3).head(16).to_string()); W.to_csv(O+f'/p3_pairs_J{J}.csv')
    # loud vs quiet overlap deficit (masking check), J=5
    rng=np.random.default_rng(9)
    for mode in ['loud','quiet']:
        o=sum(hist(s,e,t,hi,mode) for r,h,s,e,t,run,m,hi in REC).sum((1,2)); N=[]
        for k in range(300): N.append(sum(hist(s+(d:=rng.uniform(-5,5,m)[run]),e+d,t,hi,mode) for r,h,s,e,t,run,m,hi in REC).sum((1,2)))
        N=np.array(N); print(mode,'both/any','obs',o.astype(int),'ratio',(o/N.mean(0)).round(2),'z',((o-N.mean(0))/N.std(0)).round(1))
    # detection-loss simulation: if x% of overlaps were missed labels, what x explains the deficit?
