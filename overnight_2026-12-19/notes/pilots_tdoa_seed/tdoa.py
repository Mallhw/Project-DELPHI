import numpy as np,soundfile as sf,glob,os
from scipy.fft import next_fast_len
from scipy.signal import butter,sosfiltfilt
fs0=96000; sos=butter(4,[5000,20000],'band',fs=fs0,output='sos')
L=lambda f: sosfiltfilt(sos,sf.read(f)[0])
def cc(x,y,maxlag=960,phat=False):
    n=next_fast_len(len(x)+len(y),real=True); X=np.fft.rfft(x,n);Y=np.fft.rfft(y,n);G=X*np.conj(Y)
    if phat:
        f=np.fft.rfftfreq(n,1/fs0); G=np.where((f>5000)&(f<20000),G/(abs(G)+1e-12),0)
    c=np.fft.irfft(G,n); c=np.r_[c[-maxlag:],c[:maxlag+1]]
    if not phat: c=c/np.sqrt((x@x)*(y@y)+1e-20)
    k=np.argmax(abs(c)); z=abs(c[k])/np.sqrt(np.mean(c**2)); return (k-maxlag)/fs0*1e3,abs(c[k]),z
ids=[i for i in range(24) if os.path.exists(f'aud/{i}_a.wav') and os.path.exists(f'aud/{i}_b.wav')]
A={i:(L(f'aud/{i}_a.wav'),L(f'aud/{i}_b.wav')) for i in ids}
good=[]
for i in ids:
    x,y=A[i];n=min(len(x),len(y)); t,r,z=cc(x[:n],y[:n]); tp,_,zp=cc(x[:n],y[:n],phat=True)
    j=ids[(ids.index(i)+1)%len(ids)]; y2=A[j][1]; n2=min(len(x),len(y2)); _,r0,z0=cc(x[:n2],y2[:n2]); _,_,zp0=cc(x[:n2],y2[:n2],phat=True)
    print(f'{i:2d} dur {n/fs0:5.1f}s xcorr {t:+6.2f}ms r={r:.2f} (mismatched r={r0:.3f}) | PHAT {tp:+6.2f}ms z={zp:.1f} (mismatched z={zp0:.1f})')
    if zp>2*zp0 or r>3*r0: good.append(i)
print('matched-looking',good)
w=int(.25*fs0)
for i in good[:12]:
    x,y=A[i];n=min(len(x),len(y)); out=[]
    e=np.array([x[k:k+w]@x[k:k+w] for k in range(0,n-w,w)]); th=np.median(e)*2
    for q,k in enumerate(range(0,n-w,w)):
        if e[q]<th: continue
        t,_,z=cc(x[k:k+w],y[k:k+w],phat=True)
        if z>7: out.append((round(k/fs0,2),round(t,2)))
    print(i,out[:40])
