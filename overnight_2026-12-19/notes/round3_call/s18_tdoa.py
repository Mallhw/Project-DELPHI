"""Arrival-time difference between hydrophones, per part, with all strong correlation peaks (envelope smoothed 0.3 ms)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from scipy.signal import butter,sosfiltfilt,hilbert,find_peaks
c=pd.read_pickle(H+'/work/allforms.pkl');fi=lambda *b:butter(4,b,'bp',fs=96000,output='sos')
def pk(a,b,mx=4800):
    n=1<<18;X=np.fft.rfft(a,n)*np.conj(np.fft.rfft(b,n));X[len(X)//1:]=0;z=np.fft.irfft(X,n);x=np.r_[z[-mx:],z[:mx+1]];e=np.abs(hilbert(x))/np.sqrt((a*a).sum()*(b*b).sum()+1e-20);j,_=find_peaks(e,distance=40,height=max(.5*e.max(),0.01));o=j[np.argsort(-e[j])][:4];return ['%.2f:%.2f'%((k-mx)/96,e[k]) for k in o]
for r in c[(c.dup_of>=0)].itertuples():
    o=c.loc[r.dup_of]
    if o.hyd==r.hyd or '1V2F' not in (r.form,o.form): continue
    k=r if r.form=='1V2F' else o;a,b=(r,o) if r.hyd=='channel_0' else (o,r)
    sg=lambda q,t0,t1,s:sosfiltfilt(s,np.nan_to_num(seg(q.file,q.row,k.start+t0-q.start,k.start+t1-q.start)))
    x=seg(a.file,a.row,k.start+k.on1-a.start,k.start+k.tf+.3-a.start);y=seg(b.file,b.row,k.start+k.on1-b.start,k.start+k.tf+.3-b.start)
    if np.isnan(x).mean()>.02 or np.isnan(y).mean()>.02 or np.nanstd(x)==0: print('skip',round(k.start+k.on1,1));continue
    print('call at',round(k.start+k.on1,1),'s (ch0-ch1 ms : corr)')
    for nm,t0,t1,s in (('burst1',k.on1,k.off1,fi(4000,40000)),('V',k.off1+.005,k.on2-.005,fi(4500,28000)),('burst2',k.on2,k.off2,fi(4000,40000)),('fall 1st half',k.off2+.01,k.off2+.17,fi(8000,13500)),('fall 2nd half',k.off2+.17,k.off2+.38,fi(7000,11500)),('fall harmonic',k.off2+.01,k.off2+.35,fi(17000,24000))): print('   %-14s'%nm,pk(sg(a,t0,t1,s),sg(b,t0,t1,s)))
