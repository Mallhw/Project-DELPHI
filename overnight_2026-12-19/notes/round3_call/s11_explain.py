"""Echo, replay, clipping, pulse structure."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from scipy.signal import butter,sosfiltfilt,welch
rng=np.random.default_rng(4);q=pd.read_pickle(H+'/work/measured.pkl');q=q[(q.lev1>=14)&(q.lev2>=14)].reset_index(drop=True);print('calls loud enough',len(q))
sos=butter(4,[5000,40000],'bp',fs=96000,output='sos');E1=[];E2=[];X1=[];X2=[];S1=[];S2=[];clip=[];FF=[]
for _,r in q.iterrows():
    x=np.nan_to_num(seg(r.file,r.row,r.on1-.1,r.off2+.5));clip.append((np.abs(x)>=.985).sum());y=sosfiltfilt(sos,x);g=lambda a,n:y[int((a-r.on1+.1)*96000):][:n]
    n=int(.08*96000);a=g(r.on1+.015,n);b=g(r.on2+.015,n);bl=g(r.on2,int(.2*96000) if r.off2-r.on2>.2 else int((r.off2-r.on2)*96000))
    X1.append(a);X2.append(bl);FF.append(g(r.off2+.01,int(.25*96000)))
    en=lambda v:(lambda h:h-h.mean())(np.abs(v)[:len(v)//24*24].reshape(-1,24).mean(1));E1.append(en(a));E2.append(en(bl))
    sp=lambda v:10*np.log10(welch(v,96000,nperseg=1024)[1][54:420]+1e-16);S1.append(sp(a));S2.append(sp(b))
def nx(a,b):
    """max |normalised cross-correlation| of a slid inside b"""
    if len(b)<=len(a): b=np.pad(b,(0,len(a)-len(b)+8))
    n=1<<int(np.ceil(np.log2(len(a)+len(b))));c=np.fft.irfft(np.conj(np.fft.rfft(a,n))*np.fft.rfft(b,n),n)[:len(b)-len(a)+1];cs=np.r_[0,np.cumsum(b**2)];e=cs[len(a):]-cs[:-len(a)];return float(np.max(np.abs(c)/np.sqrt((a*a).sum()*np.maximum(e,e.max()*.05)+1e-20)))
N=len(q);yr=q.year.values
def rep(nm,f):
    own=np.array([f(i,i) for i in range(N)]);oth=np.array([np.mean([f(i,j) for j in rng.choice(np.flatnonzero((yr==yr[i])&(np.arange(N)!=i)),min(8,(yr==yr[i]).sum()-1),replace=False)]) if (yr==yr[i]).sum()>1 else np.nan for i in range(N)]);dd=(own-oth)[~np.isnan(oth)]
    b=[rng.choice(dd,len(dd)).mean() for _ in range(2000)];print(f'{nm}: own pair {np.median(own):.3f} (max {own.max():.3f}); burst2 of other calls same year {np.nanmedian(oth):.3f}; diff {dd.mean():.3f} [{np.percentile(b,2.5):.3f},{np.percentile(b,97.5):.3f}]')
rep('waveform xcorr B1 in B2',lambda i,j:nx(X1[i],X2[j]));rep('0.25 ms envelope xcorr',lambda i,j:nx(E1[i],E2[j]))
Z=lambda s:(s-s.mean())/s.std();dt=lambda s:Z(s-np.polyval(np.polyfit(np.arange(len(s)),s,2),np.arange(len(s))));rep('detrended spectrum corr',lambda i,j:float((dt(S1[i])*dt(S2[j])).mean()))
# positive control: simulated echo = delayed copy + noise at the observed level
print('simulated echo (copy + 0 dB noise) waveform xcorr: %.2f'%np.median([nx(X1[i],np.pad(X1[i],(200,800))+rng.normal(0,X1[i].std(),len(X1[i])+1000)) for i in range(min(40,N))]))
print('burst1 vs burst2 duration differ by >30 ms: %d of %d'%((abs(q.d1-q.d2)>30).sum(),N),'| level diff (b2-b1) dB median %.1f IQR %.1f..%.1f, b2 louder in %d'%((q.lev2f-q.lev1f).median(),(q.lev2f-q.lev1f).quantile(.25),(q.lev2f-q.lev1f).quantile(.75),(q.lev2f>q.lev1f).sum()))
for nm,X in (('burst 1',X1),('falling whistle',FF)):
    v=[(nx(X[i][:7000],X[j]),i,j) for i in range(N) for j in range(N) if i!=j];v.sort(reverse=True);a=np.array([z[0] for z in v]);print('replay',nm,'pairs',len(a)//2,'median %.3f 99.9%% %.3f max %.3f'%(np.median(a),np.percentile(a,99.9),a.max()),[(round(z[0],2),int(yr[z[1]]),int(yr[z[2]]),round(abs(q['abs'][z[1]]-q['abs'][z[2]]),1)) for z in v[:4]])
print('calls with any sample at full scale',(np.array(clip)>0).sum(),'of',N)
# pulse structure
def ipi(v):
    e=np.abs(v)[:len(v)//12*12].reshape(-1,12).mean(1);e=e-e.mean();a=np.correlate(e,e,'full')[len(e)-1:];a/=a[0];k=np.arange(len(a))*.125;m=(k>=.6)&(k<=15);j=np.argmax(np.where(m,a,-1));return k[j],a[j]
for nm,X in (('b1',X1),('b2',X2)):
    z=np.array([ipi(v) for v in X]);w=z[z[:,1]>.35];print(nm,'periodic pulses (envelope autocorr peak >0.35): %d of %d; period ms median %.2f IQR %.2f-%.2f'%(len(w),N,*(np.percentile(w[:,0],[50,25,75]) if len(w) else (0,0,0))))
hi=[np.mean(s[-120:])-0 for s in S1];
np.savez(H+'/work/spectra.npz',S1=np.array(S1),S2=np.array(S2),yr=yr)
