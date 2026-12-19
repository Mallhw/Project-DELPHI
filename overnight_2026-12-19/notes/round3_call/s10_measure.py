"""Fine timing (1 ms) and contours of complete calls; comparison pairs; scaling tests."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from s5_whist import proms
import scipy.fft as sfft
def fine(x,fr=96000):
    """1 ms broadband level: 30th pct over 13 bands 1.5-21 kHz (7 bins each, n=256)... dB"""
    n=256;hop=96;nf=(len(x)-n)//hop+1;P=np.abs(sfft.rfft(x[(np.arange(nf)*hop)[:,None]+np.arange(n)[None]]*np.hanning(n),axis=1))**2
    b=np.arange(4,60).reshape(14,4);L=10*np.log10(np.median(P[:,b],axis=2)+1e-12);return np.percentile(np.apply_along_axis(lambda v:np.convolve(v,np.ones(5)/5,'same'),0,L),30,axis=1)
def edge(L,a,b,floor):
    """a,b approx frame on/off; half-height crossing between floor and plateau"""
    a,b=int(a),int(b);pl=np.median(L[a+8:b-8]) if b-a>24 else L[a:b].max();th=(pl+floor)/2;i=(a+b)//2;j=i;M=L>th
    while i>3 and M[i-4:i].any(): i-=1
    while j<len(L)-4 and M[j+1:j+5].any(): j+=1
    return i,j,pl
def track(x,t0,t1,flo,fhi,s0,s1):
    f,t,P=prom(x,512,96,30000);a=int(t0*1000);b=int(t1*1000);m,p=vit(P[:,a:b],int(flo/187.5),int(fhi/187.5),s0,s1);return m,f[p]/1e3,P[p,np.arange(a,min(b,P.shape[1]))[:len(p)]]
def measure(r):
    pre=.25;x=np.nan_to_num(seg(r.file,r.row,r.on1-pre,r.off2+.9));L=fine(x);ms=lambda t:(t-r.on1+pre)*1000;g0,g1=ms(r.off1)+12,ms(r.on2)-12
    gap=np.median(L[int(g0):int(g1)]) if g1-g0>8 else np.percentile(L,10);pre_f=np.median(L[int(pre*1000)-60:int(pre*1000)-12])
    a1,b1,p1=edge(L,ms(r.on1),ms(r.off1),max(gap,pre_f));a2,b2,p2=edge(L,ms(r.on2),ms(r.off2),gap);c=dict(d1=b1-a1,gap=a2-b1,iv=a2-a1,d2=b2-a2,lev1f=p1-gap,lev2f=p2-gap)
    if not np.isnan(r.dip): c['tdip']=ms(r.dip)-a1
    m,f,s=track(x,b2/1000+.004,b2/1000+.6,9000,15500,-1,0);q=np.convolve(s,np.ones(25)/25,'same');k=np.flatnonzero(q<4);e=int(k[k>20][0]) if (k>20).any() else len(q);c.update(Fm=m,Fdur=e,**{f'F{z}':f[z] if z<e else np.nan for z in (5,50,100,150,200,300,400)},Fend=f[max(0,e-1)]);return c
if __name__=='__main__':
    d=pd.read_pickle(H+'/work/calls.pkl');q=d[d.form=='1V2F'];R=[]
    for i,r in q.sort_values('file').iterrows(): R.append(dict(i=i,**measure(r)))
    M=pd.DataFrame(R).set_index('i');q=q.join(M);q.to_pickle(H+'/work/measured.pkl')
    ok=q[(q.gap.between(80,320))&(q.d1.between(60,260))&(q.d2.between(60,480))];print('measured',len(q),'clean',len(ok))
    rng=np.random.default_rng(1)
    def cv(v): v=np.asarray(v,float);v=v[~np.isnan(v)];return v.std(ddof=1)/v.mean()
    for c in ['d1','gap','iv','tdip','d2','Fdur','F5','F50','F100','F200','F300']:
        v=ok[c].dropna().values;b=[cv(rng.choice(v,len(v))) for _ in range(1000)];print(f'{c:5s} n={len(v)} median {np.median(v):.1f} IQR {np.percentile(v,25):.1f}-{np.percentile(v,75):.1f} CV {cv(v):.3f} [{np.percentile(b,2.5):.3f},{np.percentile(b,97.5):.3f}]')
    print(ok.groupby('year')[['d1','gap','iv','tdip','d2','Fdur','F50','F200']].agg(['median']).round(1),ok.year.value_counts().to_dict())
    from scipy.stats import spearmanr
    k=['d1','gap','d2','Fdur'];print('scaling: spearman (perm within year), log-log slope; 1.0 slope = scale together')
    for a in range(4):
        for b in range(a+1,4):
            z=ok[[k[a],k[b],'year']].dropna();z=z[(z>0).all(axis=1)];s=spearmanr(z[k[a]],z[k[b]]).statistic;nn=[]
            for _ in range(2000):
                y=z[k[b]].groupby(z.year).transform(lambda v:rng.permutation(v.values));nn.append(spearmanr(z[k[a]],y).statistic)
            bs=[spearmanr(*(z.iloc[rng.integers(0,len(z),len(z))][[k[a],k[b]]].values.T)).statistic for _ in range(1000)];lx,ly=np.log(z[k[a]]),np.log(z[k[b]]);print(k[a],k[b],len(z),'rho %.2f [%.2f,%.2f] p %.4f slope %.2f'%(s,*np.percentile(bs,[2.5,97.5]),(1+(np.abs(nn)>=abs(s)).sum())/2001,np.polyfit(lx,ly,1)[0]))
    V=ok[['d1','gap']].var();print('var(iv)',ok.iv.var(),'var d1+var gap',V.sum(),'(sum smaller than parts = compensation to a fixed onset interval)')
    o=pd.read_pickle(H+'/work/pairs.pkl');o=o[(o.d1>=.08)&(o.d1<=.25)&(o.d2>=.08)&(o.gap==1)];print('other adjacent burst pairs, iv 180-500 outside 290-370: CV d1 %.2f d2 %.2f n=%d'%(cv(o[~o.iv.between(290,370)&o.iv.between(180,500)].d1),cv(o[~o.iv.between(290,370)&o.iv.between(180,500)].d2),(~o.iv.between(290,370)&o.iv.between(180,500)).sum()))
    W=pd.read_csv('/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv');print('labelled whistle duration CV',W.groupby('type').duration_s.agg(lambda v:round(cv(v),2)).to_dict())
