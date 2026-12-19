import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import p3_turns as T
fam={'p1_context':'P1','p1_prevtype':'P1t','p2_same':'P2s','p2_subrep':'P2r','p2_cross':'P2x','p3_bins_J5':'P3b5','p3_bins_J20':'P3b20','p3_pairs_J5':'P3p5','p3_pairs_J20':'P3p20','p4_ratios':'P4','p4_comp':'P4c','p5_drift':'P5','p5_drift_did':'P5d','p5_subshare':'P5s'}
A=[]
for f,n in fam.items():
    d=pd.read_csv(O+f'/{f}.csv'); i=list(d.columns).index('beta_all'); A.append(pd.DataFrame(dict(fam=n,key=d.iloc[:,:i].astype(str).agg('|'.join,axis=1),bd=d.beta_disc,bh=d.beta_held,pd=d.p_disc,ph=d.p_held,pa=d.p_all)))
A=pd.concat(A,ignore_index=True); A['q_disc']=bh(A.pd); s=A.q_disc<.1; k=s.sum(); A['rep']=s&(np.sign(A.bd)==np.sign(A.bh))&(bh(np.where(s,A.ph,np.nan))<.05); A['rep_bonf']=s&(np.sign(A.bd)==np.sign(A.bh))&(A.ph<.05/k)
print('ALL TESTS',len(A),'| disc BH q<.1:',k,'| held BH q<.05 among them:',A.rep.sum(),'| held Bonferroni:',A.rep_bonf.sum()); print(A[s].round(4).to_string()); A.to_csv(O+'/all_tests.csv',index=False)
j,_=load(); rng=np.random.default_rng(11); q=j[j.type.isin(MAIN)]; g=q.groupby('recording'); pt,nt=g.type.shift(),g.type.shift(-1); sand=(pt==nt)&(pt!=q.type)&((q.start-g.end.shift())<10)&((g.start.shift(-1)-q.end)<10)
ix=MAIN.index; CF=np.ones((7,7),bool)
def off(a,b): CF[ix(a),ix(b)]=CF[ix(b),ix(a)]=False
for lab,ps in [('drop Nana-Yosefa, Luna-Nikita',[('SW_Nana','SW_Yosefa'),('SW_Luna','SW_Nikita')]),('also drop Neo-Dana',[('SW_Neo','SW_Dana')]),('also drop NSW_1',[('NSW_1',t) for t in MAIN[:-1]])]:
    for p in ps: off(*p)
    for half in ('disc','held','all'):
        for J in (5,1.5) if half=='all' else (5,):
            R=[(r,*[x.to_numpy() for x in (z.start,z.end,z.type.map(ix))]) for r,z in q[~sand&((q.half==half)|(half=='all'))].groupby('recording')]; RR=[]
            for r,s,e,t in R:
                run=np.zeros(len(s),int);k=0
                for u in np.unique(t): i=np.flatnonzero(t==u); nb=np.r_[True,s[i][1:]-e[i][:-1]>10]; run[i]=k+np.cumsum(nb)-1;k+=nb.sum()
                RR.append((s,e,t,run,k,np.ones(len(s),bool)))
            o=sum(T.hist(s,e,t,h,'all') for s,e,t,_,_,h in RR)[:,CF].sum(1); M=[]
            for _ in range(1000):
                H=np.zeros((7,7,7))
                for s,e,t,run,k,h in RR: d=rng.uniform(-J,J,k)[run]; H+=T.hist(s+d,e+d,t,h,'all')
                M.append(H[:,CF].sum(1))
            M=np.array(M); w,wn=o[3:5].sum(),M[:,3:5].sum(1); print(f'{lab} | {half} J={J}: ratios',(o/M.mean(0)).round(2),'n',o.astype(int),f'| 0.5-2 s {w:.0f} vs {wn.mean():.0f} x{w/wn.mean():.2f} p={(1+(wn>=w).sum())/1001:.4f}')
