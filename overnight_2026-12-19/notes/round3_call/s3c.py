"""Interval peak without the jitter-null edge artefact: windows >=150 ms only; and a flank test (obs in 290-370 vs the mean of 200-280 and 380-460)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s3_peak import *
import s3_peak as S
b=pd.read_pickle(H+'/work/b_dedup.pkl');i0=10
def mz(C,n=60):
    h=hist(C);N=np.array([np.convolve(hist(place(C,'B')),K,'valid') for _ in range(n)]);mu=N.mean(0);sd=np.sqrt(np.maximum(N.var(0),1));z=(np.convolve(h,K,'valid')-mu)/sd;return z,mu,np.convolve(h,K,'valid')
for nm,q in (('>=80ms',b[b.off-b.on>=.08]),('all>=40ms',b)):
    C0,C1=clips(q[q.half==0]),clips(q[q.half==1]);s=np.array([mz(synth(C0,0))[0][i0:].max() for _ in range(100)]);z0,m0,o0=mz(C0,200);z1,m1,o1=mz(C1,200);j=i0+z0[i0:].argmax();print(nm,'synthetic max z (100 sets, windows >=150 ms): 95%% %.1f max %.1f'%(np.percentile(s,95),s.max()),'| discovery peak window',edges[j],edges[j]+40,'z %.1f obs %d exp %.0f'%(z0[j],o0[j],m0[j]),'| held-out same window z %.1f obs %d exp %.0f'%(z1[j],o1[j],m1[j]),'own best',edges[i0+z1[i0:].argmax()],flush=True)
rng=np.random.default_rng(0);q=b[b.off-b.on>=.08]
for nm,x in [('discovery',q[q.half==0]),('held-out',q[q.half==1])]+[(str(y),q[q.year==y]) for y in sorted(q.year.unique())]:
    V=[iv(c[0]) for c in clips(x)];A=np.array([[((v>=290)&(v<370)).sum(),(((v>=200)&(v<280))|((v>=380)&(v<460))).sum()/2] for v in V]);r=A.sum(0);bs=[(lambda t:t[0]/max(t[1],.5))(A[rng.integers(0,len(A),len(A))].sum(0)) for _ in range(2000)];print(nm,'290-370: %d vs flanks mean %.1f, ratio %.2f [%.2f,%.2f]'%(r[0],r[1],r[0]/max(r[1],.5),*np.percentile(bs,[2.5,97.5])),'| clips contributing',(A[:,0]>0).sum())
