import numpy as np,os,re
src=open('tdoa.py').read().split("good=[]")[0]; exec(src)
ML=int(.1*fs0)
def track(x,y,w=int(.4*fs0),h=int(.2*fs0)):
    n=min(len(x),len(y)); o=[]
    for k in range(0,n-w,h):
        t,r,_=cc(x[k:k+w],y[k:k+w],ML); o.append((k/fs0,t,r))
    return np.array(o)
null=[]; 
for q,i in enumerate(ids):
    j=ids[(q+1)%len(ids)]; null.append(track(A[i][0],A[j][1])[:,2])
null=np.concatenate(null); th=np.quantile(null,.99); print('null windows',len(null),'99% r=',round(th,3))
allt=[]
for i in ids:
    T=track(*A[i]); s=T[T[:,2]>th]; allt+=list(s[:,1])
    print(f'{i:2d} windows {len(T)} above-null {len(s)} ({len(s)/len(T):.0%}) ', ' '.join(f'{a:.1f}s:{b:+.1f}' for a,b,_ in s[:45]))
allt=np.array(allt); print('lag range pct 1,5,50,95,99',np.percentile(allt,[1,5,50,95,99]).round(1)); print(np.histogram(allt,bins=np.arange(-100,101,10)))
