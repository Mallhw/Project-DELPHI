from plotu import *; from v0_nsw1 import get; from burst import bursts; from scipy.signal import butter,sosfiltfilt
Z=np.load("out/lab.npz"); M=pd.read_parquet("out/clf_NSW_1.parquet"); M=M[M.y&(M["rank"]==0)]; r=np.random.default_rng(5)
P=[]
for i,s in zip(M.i,M.s):
    for b in bursts(Z[str(i)][2]/100.):
        if b[0]<s and -30<=b[1]-s<=20 and b[2]>18: P.append((i,s,b))
I=[P[j] for j in r.permutation(len(P))[:8]]; C=get({p[0] for p in I}); f,a=plt.subplots(8,3,figsize=(26,24),gridspec_kw=dict(width_ratios=[1,2,1]))
for k,(i,s,b) in enumerate(I):
    x,sr=C[i]; sg(a[k,0],x,sr); h=sosfiltfilt(butter(4,5000,"hp",fs=sr,output="sos"),x); c=int((b[0]+b[1])/2*.005*sr); w=h[c:c+int(.03*sr)]; a[k,1].plot(np.arange(len(w))/sr*1000,w,lw=.7); a[k,0].set_title(f"#{i} burst {b[0]*5}-{b[1]*5} ms, whistle {s*5}")
    e=np.abs(h[int(b[0]*.005*sr):int(b[1]*.005*sr)]); e=e-e.mean(); n=2**15; ac=np.fft.irfft(np.abs(np.fft.rfft(e,n))**2)[:int(.012*sr)]; a[k,2].plot(np.arange(len(ac))/sr*1000,ac/ac[0]); a[k,2].set_ylim(-.2,.6); a[k,2].grid()
plt.tight_layout(); plt.savefig("img/v2.png",dpi=48)
