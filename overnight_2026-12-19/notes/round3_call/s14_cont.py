"""Is the whistle one continuous contour that the bursts sit on? f0 before on2 and after off2; ridge inside burst 2 vs a shuffled-burst control."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
q=pd.read_pickle(H+'/work/measured.pkl');rng=np.random.default_rng(6);R=[]
def ridge(P,flo,fhi,s0,s1): 
    m,p=vit(P,int(flo/93.75),int(fhi/93.75),s0,s1);return m,p*.09375
for i,r in q.iterrows():
    x=seg(r.file,r.row,r.on1-.2,r.off2+.3);f,t,P=prom(x,1024,192,30000);k=lambda s:int((s-r.on1+.2)*500)
    a=ridge(P[:,k(r.on2-.045):k(r.on2-.008)],9000,17000,-1,3)          # fundamental just before burst 2 (12-15 kHz expected)
    b=ridge(P[:,k(r.off2+.008):k(r.off2+.045)],9000,16000,-3,1)
    if r.off2-r.on2<.12: continue
    B=P[:,k(r.on2+.01):k(r.off2-.005)];c=ridge(B,9500,17000,-1,1);sh=np.mean([ridge(B[:,rng.permutation(B.shape[1])],9500,17000,-1,1)[0] for _ in range(10)]);lo=ridge(B[::-1],9500,17000,-1,1)[0]
    pre=ridge(P[:,k(r.on1-.05):k(r.on1-.002)],3000,12000,0,6)
    if k(r.on1-.11)>=0: pre0=ridge(P[:,k(r.on1-.11):k(r.on1-.062)],3000,12000,0,6)[0]
    else: pre0=np.nan
    R.append(dict(year=r.year,sa=a[0],fa=a[1][-1],sb=b[0],fb=b[1][0],sc=c[0],sh=sh,cs=c[1][0],ce=c[1][-1],pre=pre[0],pre0=pre0,prise=pre[1][-1]-pre[1][0]))
R=pd.DataFrame(R);print(len(R));g=R[(R.sa>7)&(R.sb>7)];print('both sides traced',len(g),'f before',g.fa.describe()[['25%','50%','75%']].round(1).tolist(),'f after',g.fb.describe()[['25%','50%','75%']].round(1).tolist())
d=(R.sc-R.sh);b=[rng.choice(d,len(d)).mean() for _ in range(2000)];print('ridge inside burst2 minus time-shuffled: %.2f dB [%.2f,%.2f], positive in %d/%d'%(d.mean(),*np.percentile(b,[2.5,97.5]),(d>0).sum(),len(d)))
h=R[(R.sc-R.sh>1.5)];print('clear ridge inside burst 2:',len(h),'start f',h.cs.median().round(1),'end f',h.ce.median().round(1),'| end f minus f after burst: median |diff| %.2f kHz'%(h.ce-h.fb).abs().median(),'shuffled calls %.2f'%np.median([np.abs(h.ce.values-rng.permutation(h.fb.values)).mean() for _ in range(200)]))
d=(R.pre-R.pre0).dropna();b=[rng.choice(d,len(d)).mean() for _ in range(2000)];print('rising lead-in in the 50 ms before burst1 minus the 50 ms before that: %.2f dB [%.2f,%.2f], n=%d; >2 dB in %d'%(d.mean(),*np.percentile(b,[2.5,97.5]),len(d),(d>2).sum()))
R.to_pickle(H+'/work/cont.pkl')
